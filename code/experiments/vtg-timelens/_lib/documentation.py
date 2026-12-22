"""Reconstruct the run specification and measured budget from immutable artifacts."""
from collections import defaultdict,Counter
from statistics import median
import json,os,math
from pathlib import Path
from provenance import *
from runtime import GT,CONF,ABL,HIST,run,out,paths,cohort,decoding
from confidence_analysis import save_csv
NAMES={GT:'Zero-shot · GT-SFT',CONF:'초기 confidence와 추가 관찰',ABL:'관찰 위치 선택과 답변 검증',HIST:'Entropy와 confidence 재분석'}
COMMAND={GT:'sft',CONF:'observe',ABL:'policy',HIST:'entropy'}
def lines(path):
    if not path.is_file():return []
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
def link(p,o,name):
    return f'[{name}]({os.path.relpath(p,o)})'
def triple(values):
    v=[float(x) for x in values if x is not None]
    return ' / '.join(f'{x:.3f}' for x in (min(v),median(v),max(v))) if v else 'NA'
def table(head,rows):
    return '\n'.join('| '+' | '.join(str(x) for x in row)+' |' for row in [head,['---']*len(head),*rows])
def costs(rows):
    t=math.fsum(q['seconds'] for q in rows)
    return [len(rows),sum(r['input_tokens'] for r in rows),sum(r['visual_tokens'] for r in rows),
            sum(len(q['ids']) for q in rows),sum(bool(q['failure']) for q in rows),round(t,3),
            round(len(rows)/t,3) if t else None,round(max((q['peak_gib'] for q in rows),default=0),3)]
def describe(family,n,split):
    r=run(family,n);o=out(family,n)
    cfg=read(r/'metadata/run.json');env=read(r/'metadata/environment.json');base=read(COM/'protocol.json')
    sm=read(run(CONF)/'validation/smoke.json')
    assert cfg['split_sha256']==sha(cohort.MANIFEST) and sm['passed']
    q=split['test'][:n]; stats=split['stats']
    cmd=f"cd /home/irteam/experiments/vtg-timelens\nbash run.sh {COMMAND[family]}\n# 저장된 결과로 보고서와 그림 재생성\nbash run.sh report {family}"
    doc=[f"# 실험 명세서 · {NAMES[family]} · Charades-TimeLens pilot {n} query",
        f"Run ID `{cfg['run_id']}` · {link(o/'REPORT.md',o,'결과 보고서')}",
        "## 공통 평가 조건",
        table(['항목','실행 설정'],[
            ['모델',f"Qwen3-VL-8B-Instruct · `{REV}`"],['모델 파일 SHA-256 목록의 hash',base['model']],
            ['GPU',env['gpu']+' × 1'],['소프트웨어',f"PyTorch {base['torch']} · CUDA {env['cuda']} · transformers {base['transformers']} · FlashAttention {base['flash_attn']}"],
            ['추론','BF16 · eval · inference_mode · batch 1 · seed 42 · 전 어휘 greedy · EOS 또는 64 token'],
            ['입력','video → query · 2 FPS · 원본 종횡비에 근접한 32 배수 동적 해상도 · 목표 100,352 pixels/frame'],
            ['시간','temporal patch size 2 · 각 쌍의 실제 PTS 중심을 0.1초 단위로 표시 · 자동 추출 및 padding 해제'],
            ['공통 manifest hash',cfg['split_sha256']],['추론 설정·코드 hash',cfg['protocol_sha256']]]),
        '공통 TimeLens prompt를 그대로 사용했다. 각 입력에서 decoder cache를 새로 만들었다.',
        '```text\n'+base['prompt']+'\n```',
        '## 고정 split과 기술적 제외',
        f"Charades-TimeLens에서 원본 영상 {stats['source_videos']:,}개 중 {stats['available']:,}개가 적격이었다. "
        f"Train {len(split['train'])}개, val {len(split['val'])}개, test {len(q)}개를 사용한다. "
        f"예비 목록은 {len(split['reserve'])}개다. 영상당 query 하나이고 split 간 video ID와 원본 SHA-256 중복은 모두 0개다.",
        f"test의 선발 출처는 {dict(Counter(s['origin'] for s in q))}이다. 기존 96개 중 추가 예산이 가능한 {stats['baseline96_eligible']}개를 원래 순서로 유지했다. "
        "최초 평가에서 확인한 영상이 포함되므로 이 test는 탐색용 pilot이다. 분리된 미관측 최종 검증셋으로 해석할 수 없다.",
        "영상의 실제 끝 시각은 마지막 원본 PTS에 마지막 프레임 지속시간을 더하고 시작 PTS를 뺀 값이다. 이 기준에서 각 사분구간이 추가 예산을 충족하는지 추론 전에 확인했다. 분할에 confidence·GT 위치·예측 성적을 사용하지 않았다.",
        table(['구분','영상 수','D 초 최소 / 중앙 / 최대','원본 FPS 최소 / 중앙 / 최대','영상 길이 초과 GT'],[
            [k,len(v),triple(x.get('D') for x in v),triple(x.get('source_fps') for x in v),
             sum(x['span'][0][1]>x['D'] for x in v) if k!='제외' else '—'] for k,v in [('train',split['train']),('val',split['val']),('test',q),('제외',split['excluded'])]]),
        '제외 사유별 영상 수는 '+', '.join(f'{key} {value}개' for key,value in stats['exclusions'].items())+'다. 저 FPS 영상의 비중이 달라질 수 있다.',
        'GT와 예측의 교집합 길이를 합집합 길이로 나눈 연속 시간 tIoU를 쓴다. 영상 길이로 자르거나 정수 초로 반올림하지 않는다. EOS 미도달, 파싱 실패, 비정상 구간은 0점이다. 기술 결측은 분모에서 분리한다.']
    if family==GT:
        t=lines(r/'training/GT-SFT.jsonl')
        check=read(r/'validation/checkpoints.json')
        assert len(t)==320 and check['passed']
        doc+=['## GT-SFT 학습',
              '초기 모델에서 LoRA와 optimizer를 새로 만들었다. Decoder 36개 층의 q_proj·v_proj에 rank 8, alpha 16, dropout 0을 적용했다. FP32 학습 파라미터 3,833,856개만 갱신했다. 영상과 prompt를 mask하고 정답 응답 및 EOS 전체에 전 어휘 cross-entropy를 적용했다.',
              'AdamW · 고정 lr 2×10⁻⁵ · warmup 0 · weight decay 0 · clip 1 · microbatch 1 × accumulation 4 · effective batch 4 · 5 epoch × 64 update다. 마지막 epoch만 test에서 평가했다.',
              f"측정한 학습 step 시간의 합은 {sum(x['seconds'] for x in t):,.2f}초, 처리량은 {1280/sum(x['seconds'] for x in t):.3f} query/s, 최대 할당은 {max(x['peak_gib'] for x in t):.2f} GiB다."]
    doc+=['## 입력과 entropy 검산',
          'M = floor(D), N0 = 2M, K = floor(M/2 + 0.5), Nadd = 2K다. 처음과 끝에 잔여 시간을 균등 분배한다. B의 쌍은 0.5초 간격을 목표로 하고, 추가 쌍은 허용된 공백 안의 원본 인접 프레임 두 장이다. 따라서 두 종류의 시간축 간격 차이도 모델 입력에 포함된다.',
          'U는 전역, L1–L4는 각 사분구간의 K개 중심에 가장 가까운 후보를 차례로 할당한다. P는 U와 같은 시각에 가장 가까운 B의 화상 쌍을 반복한다. 시각 표기와 복제 화상의 실제 찍힌 시각이 다르므로 U−P를 순수한 영상 정보의 인과효과로 해석할 수 없다.',
          '기존 zero-shot/_lib/confidence_overlap.py의 full_data와 token_uncertainty_metrics.py의 entropy_top30을 확인했다. 9,404개 중 Qwen3 분석에 쓰인 9,187개는 음수가 아닌 표준 초 표기와 소수 한 자리 이하를 지원했다. 제외된 217개 중 157개는 콜론 표기를 포함한다. 원래 보정은 dataset × GT 길이층의 전체 비중으로 각 분위의 층별 비율을 직접 표준화한 것이다. 예측 confidence를 GT로 보정하지 않는다.',
          '각 정수부 token을 생성하기 직전의 raw FP32 확률 상위 30개를 다시 합이 1이 되게 q로 정규화한다. H₃₀ = −Σ q ln(q)이고 C는 시작·종료 정수부에서 1 − H₃₀ / ln(30)의 최솟값이다. 검산 C_int는 전 어휘 entropy의 시작·종료 정수부 평균을 같은 비중으로 합친 H에 대해 1/(H+10⁻⁸)이다. 시작·종료 자릿수, token offset, 선택 logp, 전 어휘 H, H₃₀ 및 raw top-30을 저장했다. 소수점·소수부·서식·EOS는 제외한다. 전체 logits는 보관하지 않는다.',
          'Qwen3-VL의 첫 token 생성 전에 마지막 prompt 위치의 decoder 최종 hidden state를 B마다 한 개 보관했다. 생성열의 같은 token을 한 칸 이동한 logits로 재계산해 전체 step을 대조했다. BF16 연산 형태에 따른 차이를 함께 기록한다.',
          table(['Smoke 영상','D 초','초기 / 추가 장수','B / U visual token','최대 timestamp 반올림 오차 초','조건별 entropy MAE 최댓값 nat'],
           [[z['video_id'],f"{z['D']:.4f}",f"{z['n0']} / {z['nadd']}",f"{z['visual_tokens']['B']} / {z['visual_tokens']['U']}",f"{z['max_time_rounding']:.6f}",f"{max(y['mean_abs'] for y in z['shift'].values()):.6f}"] for z in sm['videos']])]
    timing=''
    if family==CONF:
        a=read(r/'validation/timestamp.json')
        timing=(f"{a['checked_videos']}개 영상과 실제 입력 {a['input_count']:,}개에서 검증을 통과했다. "
                f"7조건이 모두 있는 영상 {a['all_seven']}개, 기술 결측 {a['missing']}개다. "
                f"최대 원본 PTS 오차 {a['max_decoder_pts_error']:.8f}초, 표시 반올림 오차 {a['max_time_rounding']:.6f}초다.")
        doc.append(timing)
    if family in (CONF,GT):
        rows=lines(r/'evaluation/responses.jsonl')
        groups=defaultdict(list)
        for x in rows:groups[(x['scope'],x['tag'],x['condition'])].append(x)
        cols=['split','model','condition','responses','input_tokens','visual_tokens','generated_tokens','failures','seconds','responses_per_sec','peak_gib']
        data=[dict(zip(cols,[*key,*costs(value)])) for key,value in groups.items()]
        save_csv(r/'metrics/compute.csv',data)
        doc+=['## 추론 비용',
              table(['split','모델','조건','n','입력 token','visual token','생성 token','실패','초','응답/s','peak GiB'],[list(x.values()) for x in data]),
              '초는 각 입력의 GPU 전송부터 추론과 token 통계 저장 준비까지 동기화한 wall time의 합이다. 영상 디코딩과 파일 저장은 제외한다. 최초 두 영상에는 생성열 재입력 검산도 포함한다. 응답/s는 생성 수를 이 시간으로 나눈 값이다. peak는 조건 내 최대 PyTorch GPU 할당량이다. 공통 B는 한 번만 생성해 재사용하므로 여러 표의 시간을 중복 합산하지 않는다.']
    if family==ABL:
        rec=read(r/'metadata/study.json')
        doc+=['## 관찰 정책과 비교기',
             'Qwen은 고정했다. FP32 선택기 S는 Train에서 적합한 PCA 16차원과 B의 공개 특징을 사용한다. 다섯 행동의 기대 ΔtIoU를 최대화하고 argmax 행동을 선택한다. 후속 V/E 학습의 행동은 영상 기준 4-fold out-of-fold다. Val과 test의 행동을 고정한 뒤 선택한 후보만 비교기에 전달한다.',
             '정수부의 생성 직전 logp를 endpoint별로 평균하고 두 평균을 동등하게 결합해 ℓ을 구한다. m(X)=ℓ(ya|X)−ℓ(y0|X)이고 v=m(Xa)−m(Pa)다. 기존 생성의 자기 점수를 재사용하고 교차 후보를 한 번씩 채점한다. E에 필요한 Pa에서 두 후보를 추가 채점한다. 최종 결정 이후에만 선택 위치의 복제 입력 Pa에서 greedy 응답을 확인한다. U 선택은 기존 P를 재사용한다.',
             f"관찰 정책 단계의 실제 경과 시간은 {rec['seconds']:.2f}초다. OOF 학습 가능 영상 {rec['selector_summary']['complete_train']}개, 비교기 유효 영상 {rec['verifier_summary']['eligible']}개다. 지역 선택 후 Pa 진단 대상은 {rec['test_greedy_pa']}개다.",
             'MLP는 CPU FP32에서 학습했다. AdamW lr 0.001, weight decay 0.01, batch 4, clip 1, dropout 0, 5 epoch를 쓰며 매 epoch 영상 순서를 섞는다. V와 E는 입력 마지막 열만 다르고 같은 초기 가중치에서 각각 SmoothL1Loss(β=0.1)로 학습한다.']
    events=lines(r/'metadata/elapsed.jsonl')
    if events:doc+=['## 단계별 wall time',table(['단계','경과 초','기록 시각'],[[e['stage'],round(e['seconds'],2),e['at']] for e in events])]
    doc+=['## 재현 명령과 검증 자료',
          ' · '.join([link(cohort.MANIFEST,o,'고정 split과 제외 목록'),link(COM/'protocol.json',o,'입력 및 코드 hash'),link(r/'metadata/environment.json',o,'실행 환경'),link(run(CONF)/'validation/smoke.json',o,'smoke test'),link(run(GT)/'logs/campaign.log',o,'전체 로그')]),
          '```bash\n'+cmd+'\n```']
    write(o/'SPECIFICATION.md','\n\n'.join(doc)+'\n')
    return dict(run_id=cfg['run_id'],n=n,samples=q,stats=stats,excluded=split['excluded'],
                confidence_formula=decoding.FORMULA,confidence_source=decoding.SOURCE,command=cmd,time_validation=timing)

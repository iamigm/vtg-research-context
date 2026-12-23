"""Generate the experiment sheet from measured logs. Works during training and after scoring."""
from provenance import *
import csv,math,statistics,io,collections
from importlib import metadata

R=ART/'runs/charades-timelens/zero-shot-gt-sft/pilot/256'
M=R/'metadata'
V=R/'validation'
OUT=ROOT/'results/charades-timelens/zero-shot-gt-sft/pilot/256'

def rows(path):
    if not path.exists():return []
    return [json.loads(s) for s in path.read_bytes().split(b'\n')[:-1] if s]
def delta(a,b):return (datetime.datetime.fromisoformat(b)-datetime.datetime.fromisoformat(a)).total_seconds()
def version(p):
    try:return metadata.version(p)
    except metadata.PackageNotFoundError:return 'unavailable'
def describe():
    cfg,env,proto,sm=[read(x) for x in (M/'run.json',M/'environment.json',COM/'protocol.json',V/'train_smoke.json')]
    split=read(COM/'split_manifest.json');st=split['stats']
    a=read(V/'split.json')
    assert a['passed'] and a['split_sha256']==cfg['split_sha256']==sha(COM/'split_manifest.json')
    updates=rows(R/'training/GT-SFT.jsonl')
    assert updates and all(r['step']==i for i,r in enumerate(updates,1))
    duration=sum(r['seconds'] for r in updates)
    rate=len(updates)*4/duration
    peak=max(r['peak_gib'] for r in updates)
    ready=(M/'scored.json').exists()
    status='Test 채점 완료' if ready else f"작성 시점 GT-SFT {len(updates)}/320 update · 진행 중"
    end=next((r['at'] for r in rows(R/'logs/events.jsonl') if r['event']=='Test scored once'),updates[-1]['timestamp'])
    started=env['started']
    up=read(V/'reuse.json')['reused'] if (V/'reuse.json').exists() else None
    timing=rows(M/'elapsed.jsonl')
    smoke='\n'.join(f"| {x['video_id']} | {x['D']:.4f} | {x['n0']} + {x['nadd']} | {x['visual_tokens']['B']} → {x['visual_tokens']['U']} | {x['max_decoder_pts_error']:.8f} | {x['max_time_rounding']:.5f} | {max(z['mean_abs'] for z in x['replay'].values()):.6f} |" for x in sm['videos'])
    ledger='\n'.join(f"| {e['stage']} | {e['seconds']:.2f} |" for e in timing if e['stage'].startswith('GT-SFT'))
    pkg={k:version(k) for k in ('torch','transformers','tokenizers','torchvision','flash-attn','av','decord','numpy','scipy','matplotlib','safetensors')}
    history=read(COM/'history.json')
    actual=dict(status=status,run_id=cfg['run_id'],started=started,through=end,wall_seconds=delta(started,end),training_updates=len(updates),
               update_seconds=duration,train_queries_per_second=rate,train_peak_gib=peak,packages=pkg,
               retry_rows=len(rows(R/'logs/retries.jsonl')),reused_base=up,elapsed=timing)
    if ready:
        rec=read(M/'scored.json')
        actual.update(counts=rec['counts'],additional_pa=rec['additional_pa'],basic_responses=rec['basic_responses'])
        actual['training_exposures']=read(V/'checkpoints.json')['training_exposures']
        costs=[]
        for scope in ('train','val','test'):
            group=rows(R/'evaluation'/scope/'responses.jsonl')
            for tag,cond in sorted({(r['tag'],r['condition']) for r in group}):
                g=[r for r in group if r['tag']==tag and r['condition']==cond]
                sec=sum(x['seconds'] for x in g)
                costs.append(dict(scope=scope,tag=tag,condition=cond,n=len(g),seconds=sec,rate=len(g)/sec,
                     peak_gib=max(x['peak_gib'] for x in g),input_tokens=sum(x['input_tokens'] for x in g),
                     output_tokens=sum(len(x['ids']) for x in g),forwards=sum(len(x['ids']) for x in g)))
        buf=io.StringIO();w=csv.DictWriter(buf,fieldnames=list(costs[0]));w.writeheader();w.writerows(costs)
        write(R/'metrics/generation_cost.csv',buf.getvalue())
        detail=f"기본 응답 {rec['basic_responses']:,}개, 이전 실행에서 신원을 확인한 원본 응답 {up}개. 조건별 원본 기록 시간과 호출 수는 `metrics/generation_cost.csv`에 있다. 이전 응답을 가져온 경우와 smoke의 teacher replay가 포함된 경우를 별도로 구분해 실제 경과 시간은 단계 로그를 사용한다."
        freeze=f"설정 잠금 `{sha(M/'evaluation_lock.json')}` · 예측 잠금 `{sha(M/'predictions_frozen.json')}`."
    else:
        detail="계획량은 Train 256×6, Val 96×13, Test 256×9로 기본 greedy 응답 5,088개다."
        freeze="Val 측정과 checkpoint 검산을 마치면 평가 설정을 잠근다. 현재 Test 지표는 없다."
    save(M/'measurements.json',actual)
    text=f"""# Charades-TimeLens 자체 분할 실험 명세서

**{status}** · pilot · Test 256 query · `{cfg['run_id']}`

이 실험은 영상 속 행동을 설명하는 문장을 보고 그 행동의 시작과 끝을 초 단위로 맞추는 과제다. 같은 영상에서 원본 모델(Zero-shot)과 GT 구간으로 학습한 모델(GT-SFT)을 비교한다. 이 문서는 두 모델의 학습과 평가를 재현하기 위한 설정을 담았다. [평가 결과와 그림](REPORT.md) · [계산식과 검증 기록](APPENDIX.md)

## 데이터와 분할

학습·검증·평가에 서로 다른 영상을 쓴 자체 분할이다. 원본 `charades-timelens.json`의 {st['source_videos']:,}개 영상과 {st['source_queries']:,}개 질의를 사용했다. 문장과 GT의 시작 시각과 종료 시각 모두 같은 파일에서 읽었다. Charades-STA는 과거 노출 대조용 파일 ID와 SHA만 확인했다. 영상 길이 초과 GT {st['gt_over_duration']}개를 원본 그대로 보존했다.

| 구분 | 영상 수 | 질의 수 | 사용 범위 |
|---|---:|---:|---|
| Train | 256 | 256 | GT-SFT 및 고정 관찰 조건 |
| Val | 96 | 96 | 기존 Pilot의 적격 원질의 {st['prior96_eligible']}개와 탐색 영상 {96-st['prior96_eligible']}개 |
| Test | 256 | 256 | epoch 5 고정 후 한 번 |
| Train 보관분 | {st['train_reserve']} | {st['train_reserve']} | 추후 확장용 선정 질의, 이번 실행 제외 |

영상 ID 및 원본 SHA-256으로 묶고 모든 질의를 같은 그룹에 배치했다. 제외 {st['excluded']}개({100*st['excluded']/st['source_videos']:.2f}%)는 사분구간 중 적어도 한 곳에서 필요한 추가 프레임 쌍을 확보하지 못했다. 이 중 기존 Pilot 영상은 {st['prior96_excluded']}개다. 결측 파일 {st['missing_videos']}개, ID가 다른 중복 영상 {st['duplicate_sha_videos']}개, 분할 간 ID·SHA 교집합은 모두 0개다.

seed 42로 `SHA256("42|purpose|stable_id")`를 정렬했다. 질의 ID가 없는 원본은 1부터 센 행 번호를 썼다. Test에서 과거 직접 학습·사례 검토 {st['test_prohibited_overlap']}개, 탐색 Pilot 900 {st['test_history']['pilot900']}개, 직전 실험의 Train·Val·Test 모두 0개다. 전체 9,404개 분석에는 Test 전부가 포함됐다. 완전 미노출이 입증된 부분집합은 0개다. 이 차이는 새 분할 내 비교로 해석한다. 노출 기록 원문 {len(history['sources'])}개를 대조했다.

분할 SHA-256은 `{cfg['split_sha256']}`이다. 원본 주석 SHA-256은 `{split['annotation_sha256']}`이다. 동일 실행 목록은 `artifacts/common/charades_timelens/split_manifest.json`, 그룹·과거 노출과 fold 정보는 같은 폴더의 `groups.json`, `exposure.csv`, `folds.json`에 있다.

## 환경과 GT-SFT 학습

| 항목 | 설정 |
|---|---|
| 백본 | Qwen3-VL-8B-Instruct · `{cfg['revision']}` |
| 환경 | {env['gpu']} × {env['gpu_count']} · CUDA {env['cuda']} · Python {env['python'].split()[0]} · PyTorch {proto['torch']} · Transformers {proto['transformers']} · FlashAttention {proto['flash_attn']} |
| 추론 | BF16 · batch 1 · greedy · 최대 64 token · EOS · 단일 beam · video → query |
| 영상 | 초기 2 FPS · 추가 50%를 인접 2장 단위로 반올림 · 100,352 pixels/frame 목표 · bicubic · 동일 영상 내 H×W 공통 · crop·추가 padding 없음 |
| GT-SFT | 원본에 새 LoRA · 언어층 36개 q_proj·v_proj · rank 8 · alpha 16 · dropout 0 · 3,833,856개 학습 파라미터 |
| GT-SFT 최적화 | 5 epoch · microbatch 1 × 4회 누적 · AdamW FP32 · lr 2e−5 · weight decay 0 · warm-up 0 · clip 1 · 총 320 update |
| 손실 | 응답 전체와 EOS의 전 어휘 CE를 질의 단위 평균 · prompt와 영상의 label은 −100 · causal shift 1회 · 6,000 token 초과 입력이 있으면 누적 묶음 전체에 non-reentrant checkpointing |

모든 조건에서 같은 지시문을 사용했다. 문장 자리에는 영상마다 정해 둔 문장을 넣었다.

> {proto['prompt']}

예를 들어 30초 영상에서는 기본 60장을 뽑는다. 화면을 더 보는 조건에서는 시각 15곳에 두 장씩 더 넣어 총 90장을 쓴다. 같은 장수여도 한 구간에 몰아 넣을 수 있어 초당 3장은 영상 전체의 평균이다. PTS는 원본에서 각 화면이 재생되는 시각이다.

영상 길이가 D초일 때 M=floor(D), N₀=2M, K=floor(M/2+0.5)로 둔다. 각 초의 0.25·0.75초에 중앙 정렬 offset을 더해 원본 PTS가 가장 가까운 두 장을 고른다. U는 전체, L1~L4는 각 사분구간에 2K장을 추가한다. 복제 대조에서는 추가 쌍의 시각에 가장 가까운 초기 프레임 쌍을 복제한다. temporal patch size는 2이고, 모델에 입력하는 시간은 실측 쌍 중심을 0.1초 단위로 표시한다. 실제 frame ID, PTS와 시간 token, H×W, grid, visual token 수는 `inputs/<sample_key>/<condition>.json`에서 확인할 수 있다. 입력별 KV cache는 공유하지 않는다.

## 추정과 해석

첫 답의 점수(I0)와 프레임을 더한 후의 점수는 같은 영상에서 계산한다. 확신도(confidence)는 모델이 시각을 생성할 때 숫자 후보 중 하나를 얼마나 강하게 선호했는지 나타낸다. 점수가 같은 영상끼리도 확신도에 따라 프레임을 더 본 효과가 달라지는지 살폈다.

tIoU는 초 단위 교집합 길이를 합집합 길이로 나눈 값이다. clipping과 반올림을 적용하지 않는다. EOS·파싱 실패와 유효하지 않은 구간은 0점이며 기술 결측은 따로 센다. mIoU는 평균 tIoU × 100, R@τ는 tIoU ≥ τ의 비율 × 100으로 높을수록 좋다. 실패율은 실패 수 / 평가 수로 낮을수록 좋다. 교정·훼손은 0.5 기준 상향·하향 전환이며 각각 처음에 기준에 미달한 영상 수와 처음에 기준을 충족한 영상 수로 나눈다.

이전 9,404개 중 9,187개 분석에 쓴 `confidence_overlap.py`와 `token_uncertainty_metrics.py`의 주 지표를 고정했다. {proto['confidence']}이다. 보조 C_int는 전 어휘 FP32 entropy를 각 경계의 정수부에서 평균한 Hs, He로부터 1 / ((Hs+He)/2 + 1e−8)로 구한다. 값이 클수록 불확실성이 작다. 과거 GT 길이 구간의 직접 표준화와 구별해 이번에는 미리 지정한 M2를 주 분석으로 쓴다.

ΔU=IU−I0, x=2×(평균 순위−0.5)/n−1이다. M0는 x만, M1은 I0, 0.3·0.5·0.7의 선형 spline, I0=0·1 지시변수를 더하고 M2는 log(D)를 추가한다. x 계수는 confidence 75백분위와 25백분위의 기대 개선량 차이다. 음수면 저신뢰군의 개선량이 크다. 영상 단위 paired bootstrap 2,000회, seed 42, percentile 95% 구간이며 순위는 고정하고 회귀를 매번 재적합한다. 한 학습 seed에서의 영상 간 불확실성이다.

## Train smoke 검증

| 영상 | D(초) | 초기 + 추가 | visual token | 최대 PTS 오차(초) | 시간 표기 오차(초) | 최대 조건별 entropy MAE(nat) |
|---|---:|---:|---:|---:|---:|---:|
{smoke}

14개 응답과 동일 시퀀스 재채점, 교차 채점, GT 교체 및 LoRA smoke를 합쳐 {sm['elapsed']:.2f}초가 걸렸다. 생성과 재채점 구간은 초당 {sm['checked_responses_per_second']:.3f}응답이다. 검증용 optimizer 1회 갱신의 loss는 {sm['smoke_optimizer']['loss']:.5f}, gradient norm은 {sm['smoke_optimizer']['grad_norm']:.5f}다. 검증 상태를 버린 후 원본 답과 hidden state가 재현됐고 새 optimizer로 시작했다. 수치별 허용 오차는 `validation/train_smoke.json`에 기록했다.

## 측정 시간과 실행량

원래 전체 실행은 KST {started}부터 {end}까지 {actual['wall_seconds']:.1f}초가 걸렸다. 현재 비교 범위에서 제외한 작업도 포함한 시간이다. 아래 단계별 표는 GT-SFT 전용 구간만 집계했다. 학습 로그에 기록된 {len(updates)}회 update 시간 합은 {duration:.1f}초이며 초당 {rate:.3f}질의를 처리했다. 학습 peak는 {peak:.2f} GiB다. update 시간에는 입력 대기가 포함되며 checkpoint 저장은 빠진다. GPU peak는 PyTorch의 최대 할당량이다.

{detail}

{freeze}

| 단계 | 경과 초 |
|---|---:|
{ledger or '| GT-SFT 진행 중 | — |'}

## 재현과 재개

```bash
cd /home/irteam/experiments/fine-tuning
source env.sh
"$PY" -B _lib/cohort.py
python3 launch.py report
tail -f artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/logs/campaign.log
```

저장된 응답에서 표·그림·보고서를 다시 생성한다. 기존 실행의 가중치, 분할, 평가 잠금 및 원본 응답은 유지한다.

출력은 `artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256/` 아래에 있다. `adapters/`에 GT-SFT 가중치를, `training/`과 `logs/`에 학습 상태·단계 로그를, `evaluation/`에 원본 예측을 저장한다. `metadata/`에는 환경, 실제 실행량, 설정과 예측 잠금이 있다. `validation/`은 누수·입력·학습 검산 기록이다. `metrics/`와 `figures/`에 분석 CSV와 PNG·PDF를 둔다.
"""
    write(OUT/'SPECIFICATION.md',text)
    return actual
if __name__=='__main__':print(encode(describe()))

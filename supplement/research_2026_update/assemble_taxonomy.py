import collections, csv, json, shutil, sys
from pathlib import Path

root=Path(__file__).parent
folder=root/'taxonomy'
qa=folder/'qa'
output=root.parent/'outputs/catalogue'
catalogue=json.loads((root/'catalogue.json').read_text())
records=catalogue['records']
classes=[r for f in ['vision.json','ml.json','other.json','journals.json'] for r in json.loads((folder/f).read_text())]
assert len(classes)==278
lookup={r['id']:r for r in classes}
assert len(lookup)==278
for r in records:
    assert lookup[r['id']]['title']==r['title'],r['id']
    for key in ['training_paradigm','methodological_taxonomy','training_basis','method_basis','evidence_level','source_urls']:
        assert lookup[r['id']].get(key),(r['id'],key)

# Apply findings from independent evidence review.
r=lookup['D031']
r['training_paradigm']='Advantage-weighted reasoning-trace imitation (AW-BC) → reasoning-trace RL (GRPO)\nVision encoder 고정, LLM full-parameter update.'
r['training_basis']='원문 §3.3·§3.5와 Appendix B: constructed reasoning에 대한 advantage-weighted behavioral cloning warm-up 1 epoch 후 self-exploration GRPO 2 epochs. Vision encoder는 모든 단계에서 고정, LLM 전체 파라미터 업데이트.'
r=lookup['S005']
r['training_paradigm']='Pretrained-VLM zero-shot inference\nStrict no-test-tuning. Task/auxiliary-module 학습 여부 미확인.'
r['unresolved']='Zero-shot 평가 및 test-set tuning 금지는 확인. 모든 보조 모듈이 학습되지 않았는지는 초록만으로 확인 불가.'
r=lookup['S011']
r['training_paradigm']='Video-LLM SFT (LoRA)\nImage encoder·LLM base 고정. Fusion/BiLSTM/projection 및 LoRA 학습.'
r['unresolved']='Image/video Q-Former는 사전학습 checkpoint 초기화 확인. Q-Former 자체의 업데이트 범위는 추가 확인 필요.'
r=lookup['D052']
r['unresolved']='Thinking-mode inference는 명시. 별도 reasoning-trace 학습 여부는 미확인. Retrieval/localization/rejection outcome rewards의 GRPO로 분류.'
r=lookup['D058']
r['evidence_level']='full-text'
r['training_basis']='원문 Appendix A: CLIP retrieval 후 frozen Video-LLM grounder를 사용하는 minimal training-free hybrid라고 명시. 새로운 방법론 기여가 아니라 hour-scale grounding의 검색 병목을 진단하는 도구.'
r['method_basis']=r['training_basis']
r['source_urls']=['https://aclanthology.org/2026.emnlp-main.2112.pdf']
r['unresolved']=''
r=lookup['S016']
r['training_paradigm']='Video-LLM multitask SFT\nModality encoders·text embedding 고정. LLM decoder·fusion·projector 공동 학습.'
r['training_basis']='Appendix F: single-stage autoregressive CE로 grounding/captioning joint SFT. Modality encoders와 text embedding을 고정하고 나머지 SynAV 및 fusion/projector adapter layers를 학습. C.6은 학습 전략 ablation.'
r['method_basis']=r['training_basis']
r=lookup['R060']
r['training_paradigm']='Benchmark + Video-LLM SFT → reasoning-trace RL (GRPO)\nOutcome·format reward. 업데이트 범위 미확인.'
r['training_basis']+=' Appendix B.2는 reasoning과 JSON answer를 포함한 completion의 GRPO 최적화를 명시.'

for r in classes:
    r['checked_at']='2026-11-03'
    r.setdefault('review_scope','학습·방법 관련 원문 부분, 공식 초록 또는 출판 메타데이터 검토. evidence_level별 차이를 구분하며 전체 원문 통독을 의미하지 않음.')
    # Keep unknown parameter scope visible in the new column, not only in its note.
    if r['id'] in {x['id'] for x in json.loads((folder/'journals.json').read_text())}:
        t=r['training_paradigm'].lower()
        if not any(x in t for x in ['unknown','unverified','frozen','freeze','n/a','training-free','survey']):
            r['training_paradigm']+='\nBackbone 업데이트 범위: 미확인'
    r['training_paradigm']=r['training_paradigm'].replace('Backbone update scope: 미확인','Backbone 업데이트 범위: 미확인').replace('Update scope: 미확인','업데이트 범위: 미확인')

ordered=[lookup[r['id']] for r in records]
stats={'records':len(ordered),'evidence_levels':dict(collections.Counter(r['evidence_level'] for r in ordered)),'training_unverified':sum(r['training_paradigm'].startswith(('Unknown','미확인')) for r in ordered),'checked_at':'2026-11-03'}
(folder/'classifications.json').write_text(json.dumps(ordered,ensure_ascii=False,indent=2))
(folder/'stats.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2))
print(json.dumps(stats,ensure_ascii=False))

if '--commit' in sys.argv:
    for p in [root/'catalogue.json',output/'VTG_MR_HD_2026_catalogue.json',output/'VTG_MR_HD_2026.csv']:
        backup=qa/(p.name+'.pre_taxonomy')
        if not backup.exists():shutil.copy2(p,backup)
    for r in records:
        c=lookup[r['id']]
        r['training_paradigm']=c['training_paradigm']
        r['methodological_taxonomy']=c['methodological_taxonomy']
        r['taxonomy_evidence']={k:v for k,v in c.items() if k not in ['id','title','training_paradigm','methodological_taxonomy']}
    catalogue['taxonomy_checked_at']='2026-11-03'
    catalogue['taxonomy_definitions']={
      'Training Paradigm':'제안 방법의 학습 목표·단계·업데이트 대상을 분류. 기존 backbone의 사전학습과 본 논문의 추가 학습을 구분.',
      'Methodological Taxonomy':'모델 구조, 시간 구간/프레임/토큰을 다루는 방식 및 핵심 기술. 여러 기여는 복수 태그.',
      'from_scratch':'전체 대상 모델의 무작위 초기화가 확인된 경우만 해당. 신규 head나 projector 초기화는 전체 모델 from-scratch pretraining이 아님.',
      'frozen':'Vision encoder, LLM base, projector 등 동결 대상을 명시. LLM base frozen + LoRA는 adapter가 학습되는 PEFT.',
      'RL':'Reasoning/output/tool-use RL과 frame/token selector policy RL을 구분. Reasoning annotation 자체는 RL의 근거가 아님.',
      'zero_shot':'평가 설정으로 training-free와 동의어가 아님. Benchmark/N/A는 고유 학습법이 없는 평가 기여.',
      'evidence':'Training Paradigm 셀 메모 및 taxonomy_evidence에 원문/초록/메타데이터 근거와 미확인 범위를 기록.'}
    for p in [root/'catalogue.json',output/'VTG_MR_HD_2026_catalogue.json']:
        p.write_text(json.dumps(catalogue,ensure_ascii=False,indent=2))
    csvpath=output/'VTG_MR_HD_2026.csv'
    with csvpath.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f); headers=reader.fieldnames; rows=list(reader)
    newcols=['Training Paradigm','Methodological Taxonomy']
    headers=[h for h in headers if h not in newcols]
    i=headers.index('title')+1
    headers[i:i]=newcols
    for row in rows:
        c=lookup[row['id']];row[newcols[0]]=c['training_paradigm'];row[newcols[1]]=c['methodological_taxonomy']
    with csvpath.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=headers);writer.writeheader();writer.writerows(rows)
    (output/'VTG_MR_HD_2026_분류근거.json').write_text(json.dumps({'definitions':catalogue['taxonomy_definitions'],'stats':stats,'records':ordered},ensure_ascii=False,indent=2))

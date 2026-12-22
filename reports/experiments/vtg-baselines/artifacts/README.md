# Charades pilot 공통 자료

`common/charades_pilot/protocol.json`의 `shared`가 비교 기준이다. `files`에는 원본 split, epoch별 query 순서와 초기 LoRA 파일의 프로젝트 기준 경로 및 SHA-256이 들어 있다. `evaluation.json`은 별도 Dev와 평가 계획을 가리킨다. `input_hashes.json`은 query별 입력 메타데이터를 검증한다. 공통 프레임은 `common/frames/`에 있다.

완료된 GT-SFT의 run은 `runs/grounding/gt_sft/pilot/96/`에 있다. `evaluation/Base.jsonl`과 `evaluation/GT-SFT.jsonl`에서 각 96개 응답을 읽는다. `evaluation/dev/`의 576개 응답은 Dev 분석에만 쓴다. `web/sources.json`은 원본 JSONL과 영상 경로, 점수 요약, 파일 hash를 담는다. 원본 예측과 영상은 새로 복사하지 않는다.

## 같은 조건의 방법 등록

새 실험은 `runs/grounding/<method_slug>/pilot/96/`를 사용한다. 학습 시작 시점부터 실제 사용한 설정을 `metadata/config.json`에 기록한다. 공통 `protocol.shared`의 모든 필드를 포함하고 방법별 설정을 추가한다. 학습 이력에는 실제 query 순서와 노출 수, checkpoint, optimizer step, 학습·rollout 시간과 메모리를 기록해 후속 보고서에서 확인한다.

Pilot 평가는 기존 `_lib/eval_baselines.py`와 동일한 JSONL 형식을 쓴다. 각 행의 `condition`은 등록 ID, `scope`는 `Pilot`이다. query 순서는 달라도 된다. 총 96개 고유 `sample_key`로 짝지으며 영상, query, GT, duration, 입력 tensor hash와 token 수가 일치해야 한다. 저장된 생성 token을 다시 디코딩하고 EOS, 파싱, tIoU를 검증한다.

평가가 완료된 방법에만 아래 형식의 `metadata/comparison.json`을 기록한다. `predictions`는 해당 run 기준의 상대 경로다. `protocol_sha256`은 실제 사용한 protocol 파일의 SHA-256이고 `init_sha256`은 실제 초기 가중치의 `protocol.initial_weights_sha256` 값이다.

```json
{
  "id": "<method_id>",
  "label": "<표시 이름>",
  "predictions": "evaluation/<method_id>.jsonl",
  "protocol_sha256": "<protocol SHA-256>",
  "init_sha256": "<initial weights SHA-256>",
  "epoch": 5,
  "steps": 320,
  "greedy": true
}
```

등록 파일이 없는 미완료 방법은 목록에 넣지 않는다. 등록 파일이 있고 검증을 통과하지 못하면 비교 게시를 중단한다. 학습 조건의 일치는 설정과 참조 파일을 대조한 결과다. 후속 학습 실행의 실제 이력은 해당 run에서 별도로 검증한다. [게시 명령](../README.md)을 실행하면 모든 등록 방법을 같은 기준으로 선택할 수 있다.

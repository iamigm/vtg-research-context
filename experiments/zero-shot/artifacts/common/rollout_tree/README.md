<!-- rollout collection -->
## Rollout tree 사용법

입력별 폴더의 input.json에 모델, 가중치 식별값, 프롬프트와 전처리 조건이 있다. queries.csv는 질의 순서와 입력 텐서 해시, history.csv는 작업별 추가량과 누적 노드 수를 기록한다. 입력 조건이나 동일 키의 입력 해시가 바뀌면 새 폴더를 쓴다.

데이터셋의 .jsonl.xz를 번호 순으로 열어 한 줄씩 읽는다. q는 sample_key이고 tree는 루트의 다음 토큰 분포다. 각 키는 토큰 문자열이며 충돌하는 키는 #토큰ID다. 값이 [p, children]이면 p는 이 가지의 조건부 확률이고 children은 다음 분포다. 숫자만 있으면 그 아래 분포가 저장되지 않았다. 누락된 확률을 0으로 채우거나 남은 질량을 정규화하지 않는다. 입력 폴더마다 input.json의 probability.significant_digits를 확인한다. baseline_precision_9 전환을 검증한 트리는 FP32를 복원할 수 있는 9자리 원본을 쓴다. 이전 4자리 원본은 전환 전 Git 이력에 남아 있다. 나머지 측정값은 원래 정밀도를 유지한다.

```python
import json, lzma
from pathlib import Path
def read_queries(folder, dataset):
    for path in sorted(Path(folder).glob(dataset + ".*jsonl.xz")):
        with lzma.open(path, "rt", encoding="utf-8") as lines:
            for line in lines:
                row = json.loads(line)
                yield row["q"], row["tree"]

def probabilities(tree, token_path):
    for key in token_path:
        edge = tree[key]
        p, tree = edge if isinstance(edge, list) else (edge, {})
        yield p
```

[생성기](../../../_lib/rollout_tree/build.py)와 [리더](../../../_lib/rollout_tree/__init__.py)를 참조한다. 후보 참조표의 token_path는 JSON 배열이다. sample_key로 찾은 루트에서 배열 순서대로 따라간다. 방법별 ordinal과 판정, 구간은 실험 폴더에 남긴다. 후보 경로는 종료 토큰까지 검증한다.

새 가지는 동일 입력과 기존 접두사를 대조한 뒤 서버 트리에만 붙인다. 90,000,000바이트를 넘는 데이터셋은 서버에서 질의 경계로 나눈다. 파일명은 dataset.001.jsonl.xz부터 시작한다. 모든 질의와 해시 검사를 통과하고 history.csv를 확정한 작업만 한 번 게시한다. 뷰어와 보고서가 직접 읽는 자료는 유지한다.

### 입력별 출처 및 검증 집계

가지는 저장된 토큰 간선, 노드는 루트를 포함한 분포 수, 말단은 하위 분포가 없는 간선 수로 센다.

#### [qwen3vl8b-instruct_fps2_px100352_video-query](qwen3vl8b-instruct_fps2_px100352_video-query/)

rollout/deterministic/pilot/900 · search/probability_budget/pilot/900 · search/temporal_mode_search/pilot/900/capped_rollouts · rollout/rollout_tree/pilot/900 · baseline_precision_9

| 데이터셋 | 질의 | 가지 | 노드 | 말단 | XZ 바이트 |
|---|---:|---:|---:|---:|---:|
| activitynet-timelens | 300 | 24209217 | 4528447 | 19681070 | 83341780 |
| charades-timelens | 300 | 3595764 | 981502 | 2614562 | 13236428 |
| qvhighlights-timelens | 300 | 23065843 | 4158916 | 18907227 | 85587316 |

Probability Budget 900 · 후보 320,917행 · 질의별 토큰 ID 경로 합계 120,028개 (무효 판정 포함)

### 현재 파일 목록에서 대체한 자료

| 원래 경로 | 대신하는 트리 | 날짜 (KST) | 후보 참조 |
|---|---|---|---|
| experiments/zero-shot/artifacts/runs/rollout/probability_budget/pilot/900/analyses/measured_candidates.csv.gz | [experiments/zero-shot/artifacts/common/rollout_tree/qwen3vl8b-instruct_fps2_px100352_video-query/](qwen3vl8b-instruct_fps2_px100352_video-query/) | 2026-12-30 | [후보 순서와 토큰 경로](../../runs/search/probability_budget/pilot/900/analyses/candidate_paths.csv.gz) |
<!-- /rollout collection -->

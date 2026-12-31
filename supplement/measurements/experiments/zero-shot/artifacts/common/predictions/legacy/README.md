# 기존 기준선 경로 호환성

이 디렉터리는 이전 실험이 사용하는 고정 기준선이다. **새 전체 실행과 새 재사용 자료는 [산출물 저장소 안내](../../../README.md)**를 따른다. 여기의 기존 파일을 새 응답으로 덮어쓰지 않는다.

| 경로 | 기존 실행 |
|---|---|
| `qwen3/<dataset>/<sample_key>/video_query/answer.json` | Qwen3 기본 순서 |
| `qwen3/<dataset>/<sample_key>/query_video/answer.json` | Qwen3 역순 변형 |
| `qwen25/predictions/<sample_key>../../../../../../../..$HOME/experiments/zero-shot/artifacts/common/predictions/legacy/.json` | Qwen2.5 pilot 기준선 |
| `qwen3/samples.json` | 전체 샘플 목록 |
| `cohorts/pilot_300/` | 공통 pilot 선정 기록 |
| `index.jsonl` | 기존 실행의 경로·SHA-256 인덱스 |

`../../../../../../../..$HOME/experiments/zero-shot/artifacts/common/predictions/legacy/timelens_store.iter_predictions`와 `read_prediction`은 계속 이 기존 실행만 읽는다. 특히 이 loader의 Qwen2.5 범위는 pilot이며 현재 전체 결과를 자동으로 섞지 않는다. 전체 결과는 `../../../../../../../..$HOME/experiments/zero-shot/artifacts/common/predictions/legacy/artifact_store.iter_records`로 실행 버전을 선택해 읽는다.

기존 파일의 공통 필드는 `answer`, `generated_ids`, `timestamps`, `iou`다. Qwen3의 `token_ids`는 EOS를 제외하므로 비교에는 `generated_ids`를 사용한다. 입력 metadata와 확장 프롬프트도 원래 위치에 유지한다.

[기존 무결성 검증](validation.json) · [기존 zero-shot 평가](../../../../results/baseline/input_order/REPORT.md)

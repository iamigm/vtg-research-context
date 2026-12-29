# 영상 데이터셋 FPS·해상도 처리 참고

기록일: 2026-11-02. Charades-STA, ActivityNet-Captions, QVHighlights를 대상으로 조사한 주요 학회 논문의 공식 공개 코드 기준이다. 공개 코드의 기본값·평가 스크립트를 확인한 결과이며 논문 성능을 재실행한 검증은 아니다. 저장소와 의존성이 바뀔 수 있으므로 재현 시 commit과 버전을 기록한다.

## 공식 구현별 설정

| 구현·학회 | 샘플링 | 해상도·입력 처리 |
|---|---|---|
| TimeLens · CVPR 2026 | 세 데이터셋의 TimeLens 수정판에 공통 2 FPS | 공식 평가 스크립트는 `min_tokens=64`, `total_tokens=14336`. 영상 길이·원본 크기에 따라 동적 해상도. Python 평가 진입점의 기본값은 16·3584이므로 실행 스크립트의 override를 확인한다. |
| GroundVTS · CVPR 2026 | Qwen 평가 경로에서 Charades·ActivityNet 1 FPS, QVHighlights 2 FPS | `min_pixels=36*28*28`, `max_pixels=64*28*28`로 프레임 면적 28,224–50,176픽셀. 종횡비를 유지하고 높이·너비를 28의 배수로 맞춘다. 정사각형 환산 168×168–224×224이며 실제 출력 크기가 항상 정사각형인 것은 아니다. `num_frames=8`은 InternVL 경로에 전달되는 별도 설정이다. |
| TRACE · ICLR 2025 | 영상 전체에서 128장 균등 추출 | CLIP ViT-L/14-336 백본, 336×336 입력. 고정 FPS가 아니므로 영상 길이에 따라 시간 간격이 달라진다. |
| NumPro-FT · CVPR 2025 | 원본에서 2초마다 1장, 0.5 FPS. 기본 `all` 디코더는 최대 240장으로 제한하고 초과 시 균등 추출 | 336×336으로 직접 resize한 뒤 프레임 번호를 그림. 종횡비가 변할 수 있다. MR·HD 전처리의 저장 FPS가 다를 수 있으므로 원본 시간과 프레임 번호의 대응을 확인한다. 이 설정을 NumPro의 모든 백본·평가 경로에 일반화하지 않는다. |
| Time-R1 · NeurIPS 2025 | Charades·ActivityNet 2 FPS | 동적 해상도. 평가 코드의 영상 전체 예산은 `total_pixels=3584*28*28`. 고정 해상도로 해석하지 않는다. |
| CausalVTG · NeurIPS 2025 | 미리 추출된 feature 사용. InternVideo2 설정에서 Charades `fps=1`, ActivityNet·QVHighlights `fps=0.5` | 각각 feature 1초·2초 간격을 뜻한다. 학습·평가 로더에서 이미지 resize를 하지 않으므로 원자료 추출 FPS·해상도는 별도로 확인한다. |

## 공통 구현과 해석 예시

- 고정 FPS와 고정 프레임 수는 서로 다르다. 2 FPS는 30초 영상에서 약 60장, 150초 영상에서 약 300장을 사용한다. 128장 고정이면 두 영상에서 평균 시간 간격은 각각 약 0.23초와 1.17초다.
- 저장된 feature의 시간 간격은 원본 추출 FPS와 다를 수 있다. 예를 들어 CLIP·SlowFast 같은 복합 추출기는 내부 sampling을 확인한다.
- 현재 공통 입력 구현 [timelens_inputs.py](timelens/_lib/timelens_inputs.py)의 `prepare_pair`는 기본 2 FPS, `min_tokens=64`, `total_tokens=14336`을 사용한다. 상위 TimeLens 입력 구성은 Qwen3-VL에 32, Qwen2.5-VL에 28을 사용해 토큰 예산을 픽셀 예산으로 변환한다. 별도 실행에서 override했는지 확인한다.

## 공식 코드 출처

- TimeLens: https://github.com/TencentARC/TimeLens/blob/main/scripts/eval_timelens_bench.sh · https://github.com/TencentARC/TimeLens/blob/main/evaluation/utils.py · https://github.com/TencentARC/TimeLens/blob/main/evaluation/eval_dataloader.py
- GroundVTS: https://github.com/Florence365/GroundVTS/blob/main/eval/infer_auto.py · https://github.com/Florence365/GroundVTS/blob/main/eval/infer_qvhighlights.py · https://github.com/Florence365/GroundVTS/blob/main/eval/dataset/utils.py
- TRACE: https://github.com/gyxxyg/TRACE/blob/main/trace/eval/eval.sh · https://github.com/gyxxyg/TRACE/blob/main/trace/mm_utils.py · https://github.com/gyxxyg/TRACE/blob/main/scripts/train/sft-128.sh
- NumPro-FT: https://github.com/yongliang-wu/NumPro/blob/main/eval/numpro_ft_mr.py · https://github.com/yongliang-wu/NumPro/blob/main/eval/numpro_ft_hd.py
- Time-R1: https://github.com/xiaomi-research/time-r1/blob/main/evaluate.py · https://github.com/xiaomi-research/time-r1/blob/main/src/utils/vision_process.py
- CausalVTG: https://github.com/MxLearner/CausalVTG/tree/main/configs · https://github.com/MxLearner/CausalVTG/blob/main/datasets/new_grounding.py
- 연결된 feature 추출 구현: https://github.com/line/lighthouse/blob/main/lighthouse/feature_extractor/vision_encoder.py · https://github.com/line/lighthouse/tree/main/lighthouse/frame_loaders

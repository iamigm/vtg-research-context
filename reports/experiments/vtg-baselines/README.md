# VTG Baselines

[통합 실험 목록](../index.html)에서 **VTG Baselines → Video temporal grounding → Zero-shot · GT-SFT baseline**을 연다.

- [샘플별 결과](results/grounding/gt_sft/viewer.html)는 같은 영상의 GT와 두 조건의 예측 구간을 비교한다. 기본 기준은 Zero-shot이고 비교 대상은 GT-SFT epoch 5다.
- [보고서](results/grounding/gt_sft/viewer.html?view=pilot%2F96%2FREPORT.md)는 전체 지표와 paired bootstrap 구간, 경계 오차, 사례 및 Dev 결과를 담는다. 보고서의 appendix 메뉴에서 [실험 명세서](results/grounding/gt_sft/viewer.html?view=pilot%2F96%2FSPECIFICATION.md)와 [부록](results/grounding/gt_sft/viewer.html?view=pilot%2F96%2FAPPENDIX.md)을 연다.

주 평가는 **Charades-TimeLens pilot 96 query**다. Zero-shot의 원자료 ID는 `Base`다. 학습에는 Charades-STA train 256개를 썼다. 학습 중 측정한 Charades-STA Dev 96개는 별도로 해석한다.

## 결과 비교

기준과 비교 방법을 고르면 전체 96개 query의 mIoU, R@0.3, R@0.5, R@0.7과 차이가 갱신된다. Δ는 비교 방법에서 기준을 뺀 값이다. 상단 표는 %와 %p, 개별 query의 IoU와 ΔIoU는 0~1 척도를 사용한다. 검색과 필터는 목록 및 CSV에만 적용된다. 상세 필터로 IoU 0.5 기준 교정·훼손과 영상 길이 초과를 찾는다. 같은 query에서 기준을 바꾸면 영상의 재생 위치와 해당 query를 유지한다. 대표 뷰 주소를 복사하면 query와 비교 조건을 함께 다시 열 수 있다.

## 결과 갱신

프로젝트 디렉터리에서 다음 명령으로 완료된 평가만 다시 검증하고 게시한다. 학습과 rollout을 실행하지 않는다. 포트 8780의 통합 서버가 중지된 경우 공통 명령 `python3 ../_lib/refresh_result_servers.py`로 시작한다.

```bash
cd /home/irteam/experiments/vtg-baselines
PY=../_shared/timelens/.venv_recovered/bin/python
"$PY" -B _lib/baseline_report.py
"$PY" -B _lib/test_baseline_pairs.py -v
"$PY" -B _lib/baseline_publish.py
```

`baseline_publish.py`는 입력 및 응답 검증 후 공통 `build_index.py`로 이 프로젝트의 목록과 대표 뷰를 갱신하고, 브라우저에서 결과와 보고서를 확인한다. 기록은 `artifacts/runs/grounding/gt_sft/pilot/96/validation/viewer.json`에 남긴다. 등록 정보만 새로 읽을 때는 `python3 ../_lib/build_index.py --project vtg-baselines`를 사용한다.

## 후속 방법 추가

[공통 자료와 등록 형식](artifacts/README.md)을 따른다. 후속 실험의 고유 보고서와 상세 분석은 각각 `results/grounding/<method_slug>/pilot/96/REPORT.md`와 `detail.html`로 생성한다. 원자료와 검증 기록은 같은 상대 경로의 `artifacts/runs/`에 보관한다. 기준 실험과 동일한 cohort에서 검증된 방법만 기존 샘플별 결과의 선택지에 들어간다. 후속 방법의 보고서에서 다음 주소 형식을 쓰면 같은 query의 두 비교를 바로 열 수 있다.

```text
../../../gt_sft/viewer.html?view=pilot%2F96%2Fdetail.html#sample=<sample_key>&ref=GT-SFT&vs=<method_id>
../../../gt_sft/viewer.html?view=pilot%2F96%2Fdetail.html#sample=<sample_key>&ref=Base&vs=<method_id>
```

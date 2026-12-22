# Thinking/Instruct와 FPS

고정pilot300 ×두 입력순서. 2fps Thinking600회, 8fps 두모델1,200응답·trace1,200개 완료 보고. 8fps mIoU Instruct VQ48.49/QV36.96%, Thinking49.24/46.43%; 2fps대비 +.27/+1.08/+.62/−1.48pp. Decoding·토큰예산·공간해상도·768frame cap이 함께 영향을 준다.

## 실행별 보고서·관련 코드

### zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/thinking_vs_instruct_v1

[REPORT.md](../reports/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/results/thinking_vs_instruct_v1/REPORT.md)

현재 관련 코드 9개. 정확한 파일목록과 설정·상태 evidence는 [실행별 manifest](../EXPERIMENTS.json)에 연결했다.

## 관련 실험 대화

- [Qwn3-VL-Thinking으로 pilot 샘플들에 대해서 inference를 돌려보려고 해. 이때, reasoning trace를 함께 저장할 거야. 그런데 attention을 추출해보려면 어떤 토큰의 atten](../conversations/01a1715b-f50f-7c52-83e4-6d235e825199.md) — deleted
- [Qwen3-vl-Instruct/Thinking 각각 8fps로 pilot 샘플에 대해 zero-shot 측정해봐](../conversations/01a1806c-2311-77a0-888a-04546017331f.md) — deleted
- [지금까지 단순히 fps만 바꿔가며 수행한 실험이 있었나?](../conversations/01a19bb6-3014-7f63-b648-622dd1487d58.md) — deleted
- [Timelens 1fps zero-shot 실행 여부 확인](../conversations/01a29e47-b2fb-7d03-abdf-7a991f62921d.md) — active
- [우리가 timelens set에서 1fps zero-shot을 해본 적 있어?](../conversations/01a29e48-466e-7fb2-b532-802c23bde3cc.md) — active
- [우리가 timelens set에서 1fps zero-shot을 해본 적 있어?](../conversations/01a29e4c-8318-74f1-814d-185a6862494f.md) — active
- [우리가 timelens set에서 1fps zero-shot을 해본 적 있어?](../conversations/01a29e4c-8e92-7841-891f-9e51250728ad.md) — active
- [우리가 timelens set에서 1fps zero-shot을 해본 적 있어?](../conversations/01a29e4c-9955-75f1-8930-fccfbe30e6ed.md) — active
## 코드 백업

아래는 현재 구현의 연결이다. 역사적 실행 revision의 증명은 아니다. 공용 dependency는 [shared](shared.md)를 참조한다.

- [attention/_lib/summarize_thinking_pilot.py](../code/experiments/attention/_lib/summarize_thinking_pilot.py)
- [attention/_lib/thinking_live_benchmark.py](../code/experiments/attention/_lib/thinking_live_benchmark.py)
- [attention/_lib/thinking_pilot.py](../code/experiments/attention/_lib/thinking_pilot.py)
- [attention/_lib/thinking_pilot_live.py](../code/experiments/attention/_lib/thinking_pilot_live.py)
- [attention/artifacts/runs/input_order/timelens_thinking/pilot/300/code/source.py](../code/experiments/attention/artifacts/runs/input_order/timelens_thinking/pilot/300/code/source.py)
- [attention/results/input_order/timelens_thinking/viewer.html](../code/experiments/attention/results/input_order/timelens_thinking/viewer.html)
- [zero-shot/_lib/compare_thinking_instruct.py](../code/experiments/zero-shot/_lib/compare_thinking_instruct.py)
- [zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/compare_thinking_instruct.py](../code/experiments/zero-shot/artifacts/maintenance/grouping_20261104/source_backup/zero-shot/_lib/compare_thinking_instruct.py)
- [zero-shot/results/baseline/thinking_vs_instruct/viewer.html](../code/experiments/zero-shot/results/baseline/thinking_vs_instruct/viewer.html)

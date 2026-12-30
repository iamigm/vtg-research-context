# Token uncertainty appendix · pilot · 300 queries

**모델이 처음 틀린 숫자를 고를 때 직전보다 더 망설였을까?**

질문 300개에서 두 모델이 사건의 시작 시각과 종료 시각을 쓰는 과정을 따로 살폈다. 더는 정답 시각으로 완성할 수 없는 첫 숫자와 그 직전 숫자를 같은 답 안에서 비교했다.

두 모델 × 세 데이터셋 × 시작과 종료로 나눈 12개 집단 모두 처음 틀릴 때 평균 불확실성이 높았다. 아래 링크는 같은 질문을 후보 확률, 자릿수, 최종 오차 등 서로 다른 관점에서 살펴본 자료다.

아래 분석은 같은 응답을 서로 다른 기준으로 다시 평가했다. sample 시각화는 [통합 결과](report.html) 하나에서 제공한다.

- [TimeLens pilot: full-head autoregressive top-30 · pilot · 300 queries](TOKEN_DISTRIBUTION.md)
- [반올림 기준 자릿수별 불확실성 · pilot · 300 queries](digit_correctness/REPORT.md)
- [Appendix · 정답 가능성을 유지한 숫자 단계: 세 축 분석 · pilot · 300 queries](digit_correctness/blue_analysis/APPENDIX.md)
- [정답 가능성을 유지한 숫자 단계: 세 축 분석 · pilot · 300 queries](digit_correctness/blue_analysis/REPORT.md)
- [Within-path 상세 결과 · pilot · 300 queries](digit_correctness/within_path/APPENDIX.md)
- [Within-path entropy 비교 · pilot · 300 queries](digit_correctness/within_path/REPORT.md)
- [Entropy 상승과 최초 오류 · pilot · 300 queries](entropy_error/REPORT.md)
- [Zero-shot entropy와 IoU의 관계 · pilot · 300 queries](entropy_iou/REPORT.md)
- [세 entropy 분석 통합: 읽기 쉬운 순서 · pilot · 300 queries](integrated/REPORT.md)
- [자릿수·토큰 역할별 entropy: 반대쪽 시각 GT 고정](integrated/digit_role_entropy/REPORT.md)
- [반대쪽 시각을 GT로 고정한 endpoint별 entropy](integrated/endpoint_gt_entropy/REPORT.md)
- [숫자 생성과 나머지 토큰의 불확실성 · pilot · 300 queries](numeric_uncertainty/REPORT.md)
- [정답 가능성을 처음 잃는 생성 단계의 entropy · pilot · 300 queries](prefix_entropy/REPORT.md)
- [Top-30 renormalized entropy · pilot · 300 queries](top30_renormalized/REPORT.md)

## 다른 생성 방식으로 답한 기록

원래 계열·실제 query 범위의 appendix로 연결하며 현재 scope와 합산하지 않는다.

- [다른 decoding 경로 · deterministic pilot 900](../../../../rollout/deterministic/viewer.html?view=pilot%2F900%2FAPPENDIX_ENTROPY.md)
- [고정 prefix 영상 perturbation · pilot 60](../../../../intervention/oracle_switch_controls/viewer.html?view=pilot%2F60%2FAPPENDIX_ENTROPY.md)

# Token uncertainty appendix · full · 9,404 queries

**모델이 처음 틀린 숫자를 고를 때 직전보다 더 망설였을까?**

질문 9,404개에서 두 모델이 사건의 시작 시각과 종료 시각을 쓰는 과정을 따로 살폈다. 더는 정답 시각으로 완성할 수 없는 첫 숫자와 그 직전 숫자를 같은 답 안에서 비교했다.

두 모델 × 세 데이터셋 × 시작과 종료로 나눈 12개 집단 모두 처음 틀릴 때 평균 불확실성이 높았다. 아래 링크는 같은 질문을 후보 확률, 자릿수, 최종 오차 등 서로 다른 관점에서 살펴본 자료다.

신뢰도에 따라 전체 답의 오류가 어떻게 달라지는지, 한 답에서 어느 자리가 먼저 틀렸는지로 나눠 읽을 수 있다. sample 시각화는 [통합 결과](report.html) 하나에서 제공한다.

- [Confidence와 오류의 세부 비교 · full · 9,404 queries](confidence_error/APPENDIX.md)
- [Confidence와 시간 구간 오류 · full · 9,404 queries](confidence_error/REPORT.md)
- [반올림 기준 자릿수별 불확실성 · full · 9,404 queries](digit_correctness/REPORT.md)
- [Appendix · 정답 가능성을 유지한 숫자 단계: 세 축 분석 · full · 9,404 queries](digit_correctness/blue_analysis/APPENDIX.md)
- [정답 가능성을 유지한 숫자 단계: 세 축 분석 · full · 9,404 queries](digit_correctness/blue_analysis/REPORT.md)
- [최초 오류의 entropy와 GT 거리 · full · 9,404 queries](digit_correctness/first_error_distance/REPORT.md)
- [Within-path 상세 결과 · full · 9,404 queries](digit_correctness/within_path/APPENDIX.md)
- [Within-path entropy 비교 · full · 9,404 queries](digit_correctness/within_path/REPORT.md)
- [Entropy 상승과 최초 오류 · full · 9,404 queries](entropy_error/REPORT.md)
- [Top-30 renormalized entropy · full · 9,404 queries](top30_renormalized/REPORT.md)

## 다른 생성 방식으로 답한 기록

원래 계열·실제 query 범위의 appendix로 연결하며 현재 scope와 합산하지 않는다.

- [다른 decoding 경로 · deterministic pilot 900](../../../../rollout/deterministic/viewer.html?view=pilot%2F900%2FAPPENDIX_ENTROPY.md)
- [고정 prefix 영상 perturbation · pilot 60](../../../../intervention/oracle_switch_controls/viewer.html?view=pilot%2F60%2FAPPENDIX_ENTROPY.md)

# 완성한 답을 다시 검토한 효과 · pilot 300·600·900 query

**영상 속 행동의 시작과 끝을 한 번 답한 뒤 후보들을 다시 검토하면 더 정확해질까?** 최대 32개에서 검토할 답을 추린 뒤 모델이 장면과 경계를 채점한 방식의 평균 겹침 점수(mIoU)는 300개 질문에서 0.4907점, 600개에서 0.5244점, 900개에서 0.5254점이었다. 세 수치는 같은 방법에 서로 다른 수의 질문을 넣은 결과다.

900개 안에 앞의 600개가, 600개 안에 앞의 300개가 포함된다. 가장 큰 범위를 보려면 900개 보고서를 선택하면 된다. 세 단계의 점수가 달라진 것은 평가한 질문 구성이 달라졌기 때문이다. 이 실험에서 모델을 다시 학습하지 않았다.

표 왼쪽의 재검토 보고서와 오른쪽의 원래 답 생성 기록을 같은 표본 크기에서 대조할 수 있다.

| 범위 | 보고서 | deterministic trajectory |
|---|---|---|
| pilot300 · 300 queries | [Reconsideration](../../300/reconsideration/REPORT.md) | [Deterministic rollout](../../300/viewer.html) |
| pilot600 · 600 queries | [Reconsideration](../../600/reconsideration/REPORT.md) | [Deterministic rollout](../../600/viewer.html) |
| pilot900 · 900 queries | [Reconsideration](../../900/reconsideration/REPORT.md) | [Deterministic rollout](../../900/viewer.html) |

300개 재검토 결과는 600개 기록의 앞부분을 참조한다. 900개 재검토 결과도 위 표의 마지막 행에서 확인할 수 있다.

[Deterministic rollout 통합 뷰](../../../viewer.html)

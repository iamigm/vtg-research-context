# Appendix · 완성한 답을 다시 검토한 효과 · pilot 900 query

**영상 속 행동의 시작과 끝을 한 번 답한 뒤 후보들을 다시 검토하면 더 정확해질까?** Charades-TimeLens, ActivityNet-TimeLens, QVHighlights-TimeLens에서 각각 300개씩 뽑은 900개 질문으로 비교했다. 각 질문에서 모델은 문장에 나온 행동이 영상의 몇 초부터 몇 초까지인지 답했다. 평균 겹침 점수(mIoU)는 0부터 1까지이고 높을수록 좋다.

**첫 답의 평균 점수는 0.5193점, 후보를 최대 8개 모아 한 번 다시 답한 점수는 0.5333점이었다.** 최대 32개를 모아 모델이 장면과 시간 경계를 채점하면 0.5254점이었다. 같은 후보 범위에서 모델을 다시 호출하지 않고 후보끼리의 겹침과 생성 확률로 고르면 0.5369점이었다.

한 질문의 답 후보 중 처음 8개 또는 32개를 모았다. 이 범위를 pool8, pool32라고 쓴다. 단순히 한 번 다시 답하는 방식(direct), 모델이 확인할 후보를 스스로 고르는 방식(agent), 장면과 경계를 채점하는 방식(verifier), 두 후보씩 대결시키는 방식(tts)을 비교했다.

이 부록은 후보를 만드는 과정과 결과를 해석하는 데 필요한 세부 조건을 다룬다. 후보를 최대 32개 모았을 때, 모델이 검사 순서를 직접 정하면 0.5146점, 장면과 경계를 채점하면 0.5254점, 최대 8개를 두 개씩 겨루면 0.5166점이었다. 세 값은 같은 질문을 쓴 각 방법의 평균이다. 재검토 비용이 큰 방법일수록 정확하다는 경향은 보이지 않았다.

[핵심 보고서](REPORT.md)

표의 한 행이 질문 한 개에 해당하는지, 같은 질문에서 새로 만든 여러 답에 해당하는지 확인해야 한다. 질문 수와 후보 수는 서로 다른 분모다.

<!-- report-part:1:begin -->
<!-- rollout-methods:begin -->

## 시간 구간을 숫자로 쓰는 과정

여기서 토큰은 모델이 한 번에 쓰는 문자나 단어 조각이다. 예를 들어 종료 시각이 ‘1’로 시작하면 다음 한 글자에 따라 1초대가 될 수도, 10초 이상이 될 수도 있다.

모델은 시작 시각을 먼저 쓰고 그 뒤에 종료 시각을 쓴다. 앞에서 어떤 토큰을 썼느냐에 따라 다음에 쓸 토큰의 확률이 바뀐다. 이 방식을 자기회귀 생성(autoregressive decoding)이라고 한다.

가령 시작 시각의 첫 글자가 `1`일 때 다음 글자가 `.`이면 1초대가 된다. `4`라면 14초이거나 더 긴 숫자의 일부일 수 있다. 시작 시각이 달라졌다면 뒤에 오는 종료 시각도 다시 생성해야 한다.

매번 확률이 가장 높은 토큰을 고르면 greedy 방식이다. 한 자리에서만 다른 토큰을 강제로 넣고 나머지는 다시 greedy로 쓰면 그 선택으로 시간이 얼마나 바뀌는지 알 수 있다. 숫자로 읽은 구간이 같아도 실제로 쓴 토큰이 다르면 서로 다른 생성 경로다.

아래는 이 설명의 정확한 기호와 계산식이다. 뒤의 방법별 토글도 실제 실행 코드에 대응한다. 논문 알고리즘을 변형한 부분은 해당 토글에 적었으며, snake_case 문자열은 저장된 실험 식별자다.

### 수식에 나오는 기호

표에서 입력과 이미 쓴 답을 먼저 구분한다. 같은 숫자를 쓰더라도 앞에서 생성한 문장이 다르면 다음 숫자의 확률이 달라진다.

| 기호·용어 | 이 문서에서의 의미 |
|---|---|
| $x=(V,q)$ | 모델에 실제 입력한 영상 frame들과 query. 원본 영상 전체를 모두 보았다는 뜻은 아니다. |
| $D$ | annotation의 영상 길이, 단위 seconds. |
| $c$ | 영상·query·instruction·해당 방법의 review prompt와 history를 포함한 model context. |
| $y_{<t}$ | 현재 응답에서 이미 선택한 정확한 token ID의 순서. 숫자로 변환한 시각만으로 대체하지 않는다. |
| $z_t(a),\ p_\theta(a\mid c,y_{<t})$ | 다음 token $a$의 logit과 전체 vocabulary softmax 확률. 모델 parameter $\theta$는 고정이다. |
| $y=(y_1,\ldots,y_T)$ | 한 token 경로. 완성 응답의 sequence log-likelihood를 비교할 때는 EOS를 포함하며, grammar 종료를 사용하는 conditional budget 실험은 별도로 구분한다. |
| $I_i=[s_i,e_i]$ | 응답에서 parsing한 시작·종료 시각. 동일한 $I_i$라도 서로 다른 token 경로일 수 있다. |
| $G$ | GT interval. 생성·분기·선택 prompt에 넣지 않고 평가와 oracle 계산에만 사용한다. |
| greedy decoding | 매 generation step에서 가장 확률이 높은 token을 선택하는 생성 방법. 완성 응답의 확률을 전역 최대화한다는 보장은 없다. |
| teacher forcing | 계산하려는 token 경로를 입력으로 고정하고 각 위치의 확률을 평가하는 방법. 새 응답을 자유롭게 생성하는 과정과 구분한다. |

확률은 다음과 같이 계산한다. $\mathcal V$는 전체 vocabulary이고, $\ell$은 자연로그를 사용한다.

$$
p_\theta(a\mid c,y_{<t})=\frac{\exp z_t(a)}{\sum_{b\in\mathcal V}\exp z_t(b)},\qquad
P_\theta(y_{1:j}\mid c)=\prod_{t=1}^{j}p_\theta(y_t\mid c,y_{<t}).
$$

$$
\ell_\theta(y\mid c)=\sum_{t=1}^{T}\log p_\theta(y_t\mid c,y_{<t}),\qquad
y_t^{\mathrm{greedy}}=\operatorname*{arg\,max}_{a\in\mathcal V}p_\theta(a\mid c,y_{<t}).
$$

start를 나타내는 token이 달라지면 separator를 거쳐 end를 생성할 때의 prefix도 달라진다. 따라서 여러 start에 같은 end distribution을 재사용하지 않는다. 각 부분이 token 경계에서 나뉘는 표기의 경우 다음 조건부 확률로 쓸 수 있다.

$$
P_\theta(y^{s},y^{\mathrm{sep}},y^{e},y^{\mathrm{tail}}\mid c)
=P_\theta(y^{s}\mid c)\,
P_\theta(y^{\mathrm{sep}},y^{e},y^{\mathrm{tail}}\mid c,y^{s}).
$$

여기서 $y^s$는 start를 나타내는 token들, $y^{\mathrm{sep}}$는 그 뒤 구분자, $y^e$는 end를 나타내는 token들, $y^{\mathrm{tail}}$은 뒤 문구와 EOS다. 예를 들어 같은 `1` 다음에도 `.`·`4`·`1`을 선택하면 서로 다른 시각과 이후 end distribution으로 이어질 수 있다. **백의 자리·십의 자리 같은 decimal place는 완성된 숫자를 해석할 때 정해진다.** 처음 나온 `1`만 보고 백의 자리라고 확정하지 않는다. token 하나가 숫자 여러 자리나 구분자를 함께 포함하면 그 token을 쪼개지 않고 전체 token ID prefix를 조건으로 사용한다.

일반 timestamp 응답에는 seconds 형식을 요청했지만 별도 형식으로 강제 변환한 뒤 token distribution을 측정하지 않았다. parsing에서 `MM:SS`·`HH:MM:SS` 예외를 처리하는 계열도, 분포는 실제로 생성된 원래 token prefix에서 계산한다. 동일 시각의 표기만 같다고 context를 합치지 않는다. JSON proposal은 별도의 prompt를 추가한 model operation이므로 원래 timestamp 응답과 context 및 distribution이 다르다.

### 어느 후보를 분모에 넣은 확률인가

전체 어휘에서의 확률과 몇 개 후보만 남겨 다시 합계를 1로 맞춘 확률은 크기가 다르다. 예를 들어 두 후보에 각각 0.10과 0.05를 줬다면 그 둘만 비교한 첫 후보의 몫은 0.10 ÷ 0.15, 약 67%다.

다음 세 값은 분모가 다르다. 전체 vocabulary에서 한 token이 나올 확률, 두 응답만 비교한 조건부 확률, 유한한 interval 후보 목록 안에서의 조건부 확률을 섞지 않는다.

$$
b_c(\mathrm{Yes})=
\frac{p_\theta(\mathrm{Yes}\mid c)}{p_\theta(\mathrm{Yes}\mid c)+p_\theta(\mathrm{No}\mid c)},\qquad
m_c=p_\theta(\mathrm{Yes}\mid c)+p_\theta(\mathrm{No}\mid c).
$$

$b_c$는 Yes/No 안에서 정규화한 값이고 $m_c$는 그 두 token의 원래 확률 합이다. 이 값이 높다고 사건이 실제로 정답일 확률이 그만큼이라고 보장되지는 않는다. A/B 비교도 같은 방식이다. 각 선택지가 단일 token인 것은 실행 시 확인한다.

후보 목록 $\mathcal C$에서 sequence log-likelihood를 정규화할 때는 다음을 쓴다. 이는 목록 밖의 interval을 제외한 분포이며, 영상의 모든 가능한 사건에 대한 posterior가 아니다.

$$
q_i=\frac{\exp(\ell_i-\ell_{\max})}{\sum_{j\in\mathcal C}\exp(\ell_j-\ell_{\max})},\qquad
\ell_{\max}=\max_{j\in\mathcal C}\ell_j.
$$

### 정답과의 겹침 및 계산 비용

정답을 아는 채점자가 가장 좋은 후보를 골랐을 때의 점수와 실제로 모델이 선택한 답의 점수를 나란히 본다. 계산량에는 후보를 만들어 놓고 버린 비용도 포함될 수 있다.

query 수를 $N$, 해당 query의 평가 IoU를 $u_n$이라고 하면 $\mathrm{mIoU}=N^{-1}\sum_n u_n$, $R@\tau=N^{-1}\sum_n\mathbf1[u_n\ge\tau]$이며 $\tau\in\{0.3,0.5,0.7\}$이다. mIoU와 R은 높을수록 좋다. 둘 다 기본 범위는 0–1이며, 기존 표에서 %로 표시한 값은 100을 곱한 값이다. $\Delta R$의 pp는 $100(R_{\mathrm{method}}-R_{\mathrm{reference}})$다. 실패 응답의 처리와 interval 유효성은 각 계열의 실제 정책을 아래에 따로 명시한다.

후보 집합 $\mathcal C_K$에 대한 oracle은 $\max_{i\in\mathcal C_K}\mathrm{IoU}(I_i,G)$다. GT를 보고 고른 상한이므로 실제 selector의 성능과 분리한다. endpoint MAE는 $(\lvert s-s_G\rvert+\lvert e-e_G\rvert)/2$ seconds이며 낮을수록 좋다. 유효 응답만의 조건부 평균이면 그 분모를 따로 표시한다.

후보 수, node expansion 수, model operation 수, decoder input token 수는 서로 다른 예산이다. token 수에는 새 prompt 처리·prefix replay·생성 token의 실제 입력 처리를 구분해 기록하고, 영상 prefill은 별도로 표시한다. 같은 token 상한이 같은 FLOPs나 latency를 보장하지 않는다. exact cache reuse로 실제 실행이 줄어든 경우에도, 각 방법을 독립 배치할 때 필요한 비용과 실제 실행 비용을 구분한다.

## 다시 영상을 볼 후보를 추린 방법

처음 만든 후보를 전부 다시 평가하는 대신 중복되는 구간을 걸러냈다. 후보를 모을 수 있는 최대 개수와 실제로 다시 평가한 개수가 다를 수 있다.

고정 pilot300·600·900은 같은 질문 순서의 중첩 cohort로 관리한다. 각 범위의 완료 여부는 보고서 상단의 상태를 따른다. 같은 Qwen3-VL-8B-Instruct와 기존 frame·input hash를 재사용한다. 앞선 deterministic rollout에서 이미 완성한 8개 또는 32개 경로를 읽고, 그 후보를 근거로 **새 model context에서 추가 추론**한다. 원래 token tree를 다시 열어 미탐색 prefix를 확장한 실험은 아니다.

review 대화는 원래 greedy 응답 token과 EOS 뒤에 새 user turn을 붙인다. 따라서 모든 접근이 원래 greedy 답을 볼 수 있다. inspector는 같은 영상과 원래 greedy 응답은 보지만 controller의 review history 전체를 보지는 않는다. 다른 backbone의 독립 verifier를 사용하지 않았다.

후보를 표시하거나 비교할 때는 exact interval 중복을 제거하고 greedy 후보를 먼저 고른다. 이후 이미 선택한 집합 $S$와 가장 다른 후보를 순차 선택한다.

$$
i^*=\operatorname*{arg\,max}_{i\notin S}\left[1-\max_{j\in S}\mathrm{IoU}(I_i,I_j)\right].
$$

동률은 높은 원래 sequence log-likelihood, 작은 candidate index 순이다. 이는 farthest-first selection이다. ledger, 즉 prompt에 넣는 후보 목록은 최대 8개 대표를 보여준다. pool32라도 prompt에서 32개를 모두 나열한 것은 아니다. 각 후보의 실제 interval·원래 log-likelihood와, pool 안에 있는 parent/child 분기 probe의 token 확률을 함께 제공한다.

모든 접근은 마지막에 candidate ledger와 각 접근의 관찰·비교 결과를 받아 greedy timestamp regeneration을 한 번 한다. 최대 64 token이며 기존 후보에서만 고르도록 제한하지 않으므로 **최종 답이 pool 밖의 interval일 수 있다.** grammar-constrained decoding·rounding·clipping은 하지 않았다. seconds를 요청하되 `MM:SS`·`HH:MM:SS` 예외를 parsing하고, EOS 미도달·parsing 실패·$s<0$ 또는 $e\le s$는 0점이다. 실패 시 greedy fallback은 없다. duration 초과는 원래 deterministic 정책처럼 flag한다.

agent·verifier·test-time scaling은 서로 배타적인 이론 분류가 아니다. 여기서는 아래와 같이 **실제 수행 절차와 계산량 배분**으로 구분했다. direct regeneration은 추가 review를 하지 않는 control이다.

## 무엇을 다시 검토하고 몇 번 계산했나

후보에 점수를 매기는 단계와 최종 시각을 답하는 단계를 나누어 본다. 좋은 후보를 고르고도 마지막에 다른 시각을 답할 수 있기 때문이다.
<details id="method-direct-regeneration">
<summary>Direct regeneration — 후보 목록만 주고 답을 다시 생성</summary>

실험 식별자: `direct_pool8`, `direct_pool32`. 후보 목록 $L_K$를 새 user prompt에 넣은 뒤 바로 답을 생성한다.

$$
\hat y=\operatorname{greedy}_\theta(c_{\mathrm{original\ answer}}\oplus L_K),\qquad K\in\{8,32\}.
$$

별도 inspection·binary critic·pairwise comparison이 없다. 추가 model evaluation은 마지막 generation 1회다. 단순히 후보를 다시 보여주고 reasoning 기회를 한 번 준 것의 효과를 비교한다.

</details>

<details id="method-agent-review">
<summary>Agent with tool use — controller와 visual inspection 반복</summary>

실험 식별자: `agent_pool8`은 최대 3회, `agent_pool32`는 최대 7회 action-observation round다. controller·inspector 모두 같은 frozen VLM이다. $h_r$는 지금까지 review history, $a_r$는 inspection action, $o_r$는 inspector 관찰이다.

$$
a_r=\operatorname{greedy}_\theta(c_{\mathrm{controller}},L_K,h_{<r}),\qquad
o_r=\operatorname{greedy}_\theta(c_{\mathrm{inspector}},a_r),\qquad
h_r=h_{r-1}\oplus(a_r,o_r).
$$

controller는 `event(a,b)`로 두 후보가 서로 어떤 occurrence인지 비교하거나 `boundary(a)`로 한 후보의 onset·offset을 검사하거나 `done`을 고른다. 관찰이 한 번 이상 있으면 early stop할 수 있다. 잘못되거나 반복된 action은 아직 안 본 boundary, 그다음 event pair 순서로 fallback한다. 계획과 관찰은 각각 최대 48 token이다.

마지막에는 $L_K,h_r$로 timestamp를 다시 생성한다. model evaluation 상한은 $2r+1$이므로 7회/15회다. 모델이 어디를 더 볼지 고르는 점이 고정 verifier와 다르다. observation은 새 frame을 더 추출하는 도구가 아니라 같은 video input의 VLM 재검토다. 새 policy 학습은 없다. [Language Agent Tree Search](https://arxiv.org/abs/2310.04406)는 참고 방향이다.

</details>

<details id="method-verifier-review">
<summary>Pointwise verification — event와 boundary를 각각 평가</summary>

실험 식별자: `verifier_pool8`은 대표 최대 3개, `verifier_pool32`는 최대 7개를 검증한다. 각 후보에 대해 event가 맞는지와 boundary가 맞는지를 두 별도 Yes/No prompt로 묻는다.

$$
S_i=b_{c_i^{\mathrm{event}}}(\mathrm{Yes})\ b_{c_i^{\mathrm{boundary}}}(\mathrm{Yes}),\qquad
i^*=\operatorname*{arg\,max}_i S_i.
$$

점수가 같으면 작은 candidate index를 고른다. 질문을 따로 했다고 두 판단이 통계적으로 독립인 것은 아니며 위 곱은 heuristic ranking이다. raw Yes/No probability 합도 저장했다. 모든 점수와 preferred candidate를 final regeneration prompt에 전달하므로 최종 답이 반드시 $I_{i^*}$인 것은 아니다.

추가 model evaluations는 후보당 2회+마지막 generation 1회, 최대 7회/15회다. 같은 VLM의 자기 평가를 사용했으며 학습한 verifier·GT likelihood·external ground truth를 사용하지 않았다.

</details>

<details id="method-tts-review">
<summary>Test-time scaling — 모델 비교에 쓰는 연산을 4개에서 8개로 확대</summary>

실험 식별자: `tts_pool8_select4`, `tts_pool8_select8`, `tts_pool32_select4`, `tts_pool32_select8`. $K\in\{8,32\}$는 원래 rollout pool, $m\in\{4,8\}$은 그 안에서 모델로 비교할 farthest-first 대표 수다. 이 2×2 구성이 proposal compute와 selection compute의 효과를 나누어 본다.

후보 쌍 $i,j$에 대해 A/B 중 어느 interval이 더 정확한지를 두 presentation order로 평가한다. $b_{i,j}(A)$는 A=$i$, B=$j$일 때 두 선택지 안에서 정규화한 A의 확률이다.

$$
\pi_{i,j}=\tfrac12\{b_{i,j}(A)+b_{j,i}(B)\},\qquad
i\text{ wins iff }\pi_{i,j}\ge0.5.
$$

knockout tournament를 반복하고 홀수 후보는 다음 round로 바로 올린다. 비교 기록과 winner를 final regeneration에 전달한다. 후보가 충분하면 pairwise model evaluations는 $2(m-1)$회이고 마지막 generation까지 $2m-1$회, 즉 7회/15회다. 마지막 답이 tournament winner와 같도록 강제하지 않는다.

이 TTS는 단순 maximum likelihood 후처리가 아니다. **동일한 rollout pool 안에서도 4→8개로 모델 비교 연산을 늘리는 축**을 갖는다. 모든 pair를 비교한 ranking·여러 무작위 answer의 self-consistency·학습된 reward model의 best-of-N은 아니다. [Test-time compute scaling 연구](https://arxiv.org/abs/2408.03314)는 관련 맥락이며 해당 논문의 학습·추론법 전체를 재현하지 않았다.

</details>

<details id="method-probability-replay">
<summary>Counterfactual probability evaluation — 분기 판단이 바뀌었는지 사후 측정</summary>

최종 review context를 만든 후, 원래 token prefix를 같은 위치까지 teacher forcing하여 바뀐 token distribution을 측정했다. 이 분석은 **위 네 접근의 선택 과정에 다시 넣지 않는 별도 diagnostic**이다. 원래 pool32에서 GT 없이 종류별 최대 1개 probe를 고정했다.

- event probe: parent/alternative의 IoU<0.1이고 interval 중심 차이가 $\max(2,0.05D)$ seconds보다 큰 분기.
- boundary probe: IoU≥0.5, endpoint 최대 이동량이 양수이고 $\max(2,0.1\times\text{parent duration})$ seconds 이하인 분기.

각 종류에서 alternative token의 원래 raw probability가 가장 큰 것을 고른다. low pool에 없는 probe는 review prompt에는 보이지 않고 사후 평가에만 사용했다. 고정 prefix에서 원래 token $a$와 대체 token $b$의 log-odds 변화는 다음과 같다.

$$
\Delta\log\mathrm{odds}=
\log\frac{p_\theta(b\mid c_{\mathrm{review}},y_{<j})}{p_\theta(a\mid c_{\mathrm{review}},y_{<j})}
-\log\frac{p_\theta(b\mid c_{\mathrm{original}},y_{<j})}{p_\theta(a\mid c_{\mathrm{original}},y_{<j})}.
$$

양수면 review 이후 대체 token을 상대적으로 더 선호한다. full-vocabulary Jensen–Shannon divergence는 $M=(P+Q)/2$에서 $\mathrm{JS}(P,Q)=\tfrac12\mathrm{KL}(P\Vert M)+\tfrac12\mathrm{KL}(Q\Vert M)$다. 두 token을 각각 선택한 뒤의 child distribution과 원래 두 완성 경로의 EOS 포함 log-likelihood도 같은 review context에서 다시 측정했다.

확률이 바뀌었다는 사실과 실제 새로운 tree path를 탐색했다는 사실은 다르다. 이 실험은 전자는 측정하지만 그 변화로 원래 token tree를 다시 확장하지 않았다. temporal cluster 간 이동은 occurrence의 proxy이며 semantic identity의 GT가 아니다. clustering은 모든 기존 member와 IoU≥0.5인 group에 순차 배정하는 complete-linkage criterion을 사용하고 threshold 0.3/0.5/0.7 민감도를 함께 보고했다.

</details>

<!-- rollout-methods:end -->
<!-- report-part:1:end -->
<!-- report-part:6:begin -->
## 다른 장면으로 바뀌었다고 보는 기준을 바꾸면

두 예측이 시간상 덜 겹치면 서로 다른 장면을 가리킬 수 있다. 실제 영상 속 행동이 달라졌는지는 이 수치로 확정할 수 없다.

두 답이 모두 유효한 질문만 비교했다. 시간대가 바뀌었다고 분류하는 기준을 0.3, 0.5, 0.7로 바꿔 분류가 얼마나 달라지는지 확인한다.

| method | n | switch @.3 | switch @.5 | switch @.7 |
|---|---:|---:|---:|---:|
| greedy | 900 | 0.0000 | 0.0000 | 0.0000 |
| max_probability_pool8 | 900 | 0.1044 | 0.1411 | 0.1944 |
| probability_weighted_medoid_pool8 | 900 | 0.0889 | 0.1256 | 0.1789 |
| direct_pool8 | 900 | 0.0222 | 0.0311 | 0.0378 |
| agent_pool8 | 900 | 0.0189 | 0.0311 | 0.0533 |
| verifier_pool8 | 900 | 0.0167 | 0.0167 | 0.0256 |
| tts_pool8_select4 | 900 | 0.0189 | 0.0244 | 0.0444 |
| tts_pool8_select8 | 900 | 0.0167 | 0.0256 | 0.0467 |
| direct_pool32 | 900 | 0.0356 | 0.0578 | 0.0956 |
| agent_pool32 | 900 | 0.0400 | 0.0600 | 0.0967 |
| verifier_pool32 | 900 | 0.0278 | 0.0500 | 0.0933 |
| tts_pool32_select4 | 900 | 0.0244 | 0.0422 | 0.0778 |
| tts_pool32_select8 | 900 | 0.0267 | 0.0511 | 0.0844 |
| max_probability_pool32 | 900 | 0.1289 | 0.1711 | 0.2544 |
| probability_weighted_medoid_pool32 | 900 | 0.1267 | 0.1778 | 0.2633 |
| oracle_pool8 | 900 | 0.1611 | 0.2278 | 0.3389 |
| oracle_pool32 | 900 | 0.2433 | 0.3756 | 0.5189 |

<!-- report-part:6:end -->
<!-- report-part:7:begin -->
## 고른 후보와 마지막에 다시 쓴 답이 같았나

selected는 모델이 골랐던 후보이고 final은 마지막에 실제로 출력한 답이다. 두 열의 차이는 답을 다시 쓰면서 얻거나 잃은 점수다.

verifier/TTS가 실제로 선택한 기존 candidate의 IoU와 final regeneration의 IoU를 구분한다. agent의 inspection 대상은 선택 결과로 간주하지 않는다.

| method | n selected | selected mIoU | final mIoU | model order disagreement |
|---|---:|---:|---:|---:|
| verifier_pool8 | 900 | 0.5238 | 0.5262 | — |
| tts_pool8_select4 | 900 | 0.5268 | 0.5285 | 0.3088344469190794 |
| tts_pool8_select8 | 900 | 0.5243 | 0.5298 | 0.37791727023981975 |
| verifier_pool32 | 900 | 0.5243 | 0.5254 | — |
| tts_pool32_select4 | 900 | 0.5247 | 0.5215 | 0.2364513734224202 |
| tts_pool32_select8 | 900 | 0.5241 | 0.5166 | 0.31323763955342904 |

<!-- report-part:7:end -->
<!-- report-part:8:begin -->
## 다른 시간대로 옮긴 경우와 비슷한 시간대에서 경계를 고친 경우

처음과 나중에 예측한 구간의 겹침을 기준으로 두 경우를 나눴다. 장면에 붙인 별도의 정답 표시는 없다.

temporal clustering은 semantic event identity gold가 아닌 proxy다. switch는 valid 두 응답의 cluster 변경, event recovery는 greedy IoU<0.1에서 switch 후 IoU≥0.5가 된 경우다. same-cluster boundary 지표는 greedy IoU≥0.5인 paired-valid query에 조건부이며 분모를 별도로 표시한다. endpoint MAE는 두 endpoint의 절대오차 평균(seconds), 낮을수록 좋다.

| method | switch / paired-valid | beneficial / switch | event recovery / greedy IoU<.1 | harmful / greedy IoU≥.5 | same-cluster boundary n | MAE before → after | ΔIoU |
|---|---:|---:|---:|---:|---:|---|---:|
| greedy | 0/900 | 0/0 | 0/174 | 0/491 | 491 | 1.890 → 1.890 | +0.0000 |
| max_probability_pool8 | 127/900 | 49/127 | 15/174 | 28/491 | 463 | 1.895 → 1.978 | -0.0071 |
| probability_weighted_medoid_pool8 | 113/900 | 49/113 | 14/174 | 22/491 | 469 | 1.843 → 1.872 | -0.0045 |
| direct_pool8 | 28/900 | 22/28 | 10/174 | 4/491 | 489 | 1.894 → 1.982 | -0.0024 |
| agent_pool8 | 28/900 | 16/28 | 4/174 | 8/491 | 487 | 1.853 → 1.811 | -0.0014 |
| verifier_pool8 | 15/900 | 10/15 | 4/174 | 2/491 | 489 | 1.887 → 1.835 | +0.0015 |
| tts_pool8_select4 | 22/900 | 16/22 | 7/174 | 4/491 | 490 | 1.892 → 1.920 | -0.0016 |
| tts_pool8_select8 | 23/900 | 19/23 | 8/174 | 4/491 | 488 | 1.898 → 1.928 | -0.0012 |
| direct_pool32 | 52/900 | 27/52 | 8/174 | 12/491 | 479 | 1.897 → 1.894 | -0.0067 |
| agent_pool32 | 54/900 | 19/54 | 4/174 | 20/491 | 470 | 1.882 → 1.940 | -0.0051 |
| verifier_pool32 | 45/900 | 25/45 | 5/174 | 8/491 | 479 | 1.894 → 1.910 | -0.0033 |
| tts_pool32_select4 | 38/900 | 23/38 | 7/174 | 11/491 | 479 | 1.901 → 1.930 | -0.0076 |
| tts_pool32_select8 | 46/900 | 19/46 | 6/174 | 16/491 | 477 | 1.904 → 1.933 | -0.0085 |
| max_probability_pool32 | 154/900 | 59/154 | 16/174 | 34/491 | 453 | 1.801 → 1.895 | -0.0104 |
| probability_weighted_medoid_pool32 | 160/900 | 65/160 | 14/174 | 19/491 | 456 | 1.879 → 1.888 | -0.0068 |
| oracle_pool8 | 205/900 | 204/205 | 50/174 | 0/491 | 472 | 1.831 → 0.944 | +0.0726 |
| oracle_pool32 | 338/900 | 336/338 | 65/174 | 0/491 | 418 | 1.749 → 0.622 | +0.0949 |

<!-- report-part:8:end -->
<!-- report-part:9:begin -->
## 숫자별 확률과 완성한 답의 확률

중간 숫자 한 개의 확률과 전체 답이 생성될 확률은 서로 다른 값이다. 최종적으로 영상에 맞는 답인지 판단할 때는 GT와의 겹침을 사용한다.

같은 token prefix를 review context에서 재평가했다. 아래 positive log-odds Δ는 원래 선택에 비해 대체 token을 더 선호하게 됐다는 뜻이다. GT에 가까운지와는 별도다. JS divergence는 전체 어휘 분포 차이이며0이면 같다.

| method | axis | n probes | mean JS divergence | mean alternative probability Δ | mean log-odds Δ | alternative full-path preference Δ |
|---|---|---:|---:|---:|---:|---:|
| direct_pool8 | event | 343 | 0.151103 | -0.096713 | -4.2205 | -5.6902 |
| direct_pool8 | boundary | 900 | 0.171895 | -0.183278 | -2.9275 | -3.4794 |
| agent_pool8 | event | 343 | 0.191634 | -0.116718 | -9.4319 | -10.7143 |
| agent_pool8 | boundary | 900 | 0.224541 | -0.204763 | -6.3962 | -6.7824 |
| verifier_pool8 | event | 343 | 0.174542 | -0.118029 | -5.5729 | -7.0818 |
| verifier_pool8 | boundary | 900 | 0.195051 | -0.207490 | -3.7950 | -4.3364 |
| tts_pool8_select4 | event | 343 | 0.156358 | -0.107682 | -4.3338 | -5.8087 |
| tts_pool8_select4 | boundary | 900 | 0.177264 | -0.191607 | -3.0522 | -3.6516 |
| tts_pool8_select8 | event | 343 | 0.157558 | -0.111616 | -4.2835 | -5.7525 |
| tts_pool8_select8 | boundary | 900 | 0.171540 | -0.186685 | -2.8740 | -3.4726 |
| direct_pool32 | event | 343 | 0.154808 | -0.055481 | -3.1421 | -4.9471 |
| direct_pool32 | boundary | 900 | 0.183076 | -0.173616 | -2.7672 | -3.1705 |
| agent_pool32 | event | 343 | 0.205430 | -0.084138 | -7.8728 | -9.6508 |
| agent_pool32 | boundary | 900 | 0.239134 | -0.180249 | -6.1750 | -6.6926 |
| verifier_pool32 | event | 343 | 0.192123 | -0.074466 | -4.6953 | -6.4414 |
| verifier_pool32 | boundary | 900 | 0.203467 | -0.182333 | -3.3937 | -3.7456 |
| tts_pool32_select4 | event | 343 | 0.167628 | -0.058536 | -3.4486 | -5.2531 |
| tts_pool32_select4 | boundary | 900 | 0.186861 | -0.177428 | -2.8835 | -3.3509 |
| tts_pool32_select8 | event | 343 | 0.168545 | -0.060849 | -3.5332 | -5.3102 |
| tts_pool32_select8 | boundary | 900 | 0.184371 | -0.177921 | -2.8393 | -3.3184 |

<!-- report-part:9:end -->
<!-- report-part:10:begin -->
## 추가 분석

[dataset·video duration·GT ratio·교차표](STRATA.md). [video별 paired bootstrap 원자료](../../../../../../artifacts/runs/rollout/deterministic/pilot/900/reconsideration/metrics/paired_video_bootstrap.json). 동일 video query를 묶어400회 재표집했다.

선택만의 이득과 regeneration의 이득은 interactive detail에서 verifier/TTS selected candidate와 final answer를 비교한다. agent의 마지막 inspection 대상은 최종 선택 후보라고 간주하지 않는다. qvhighlights-timelens_00507은 이 고정 cohort에 포함되어 정상 평가했다.

<!-- reconsideration-viewer:start -->
<!-- report-part:10:end -->

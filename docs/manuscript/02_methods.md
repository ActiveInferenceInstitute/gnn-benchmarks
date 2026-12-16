# Methods

## Asymmetric observation and transport

Draw $X$ with probability 0.4 of state one. The first report $I$ is correct with probability 0.8. Independently, a copy indicator $C$ has probability 0.65 of being one. Given $C=1$, set $J=I$. Otherwise draw $J$ independently given $X$ using the same accuracy. A flag $T$ can indicate a copy, a fresh report or a missing entry. We observe the missing category. Its probability depends on both the state and the copy mechanism.

| Environment and state | Correct flag if present | Missing on copy | Missing on fresh |
|:--|--:|--:|--:|
| Source, zero | 0.88 | 0.25 | 0.08 |
| Source, one | 0.93 | 0.10 | 0.25 |
| Shifted, zero | 0.12 | 0.08 | 0.55 |
| Shifted, one | 0.30 | 0.62 | 0.09 |

Let $e_x(i)$ be report accuracy evaluated at output $i$, $r$ the copy rate and $h_{xc}(t)$ the flag probabilities obtained from the table. The conditional mass of an observed triple is

$$
L_x(i,j,t)=e_x(i)\left[r\,\mathbf{1}_{i=j}h_{x1}(t)+(1-r)e_x(j)h_{x0}(t)\right].
$$ {#eq:shifted-likelihood}

To ignore the flag, sum over all three outcomes in [@eq:shifted-likelihood]. To transport the decoder, compute the posterior with the source table regardless of the data-generating environment. The oracle uses the actual table. It knows the environment, while the realized state and copy indicator remain hidden. The fresh-only reader replaces the bracket by $e_x(j)$. Each reader returns a posterior probability $q$ for state one. We average logarithmic loss over the true joint law and score the same rules on independently seeded worlds.

::: {#prop:quadratic-transport .proposition title="Cost of posterior displacement"}
Under conditional probability $p$ the expected quadratic loss of a forecast $q$ exceeds that of $p$ by the square of their difference.
:::

Expansion gives the identity used in [@prop:quadratic-transport],

$$
p(1-q)^2+(1-p)q^2-p(1-p)=(q-p)^2 .
$$ {#eq:quadratic-transport}

Hence an observer discarding the tag can have lower conditional quadratic risk than a transported observer whenever its estimate is closer to the true posterior. With unit false-alarm cost and a miss costing two, the decision switches to positive above one third. At equality it stays negative. The Lean module verifies both the conditional risk comparison and the general threshold for a nonnegative miss cost.

## Numerical and channel controls

The following earlier tests hold the reporting mechanism fixed or introduce symmetric corruption. They isolate arithmetic, price and postprocessing from the calibration shift.

## Frozen decision and filter controls

In cases 01–03, the prior $\pi(s)$ over a binary state $S$ already conditions on a positive report. Each sensing action $a$ specifies a live positive rate $u_{as}$ and a state-independent missing rate $m_a$. For repeat, an independent copying event with probability $c_a$ reproduces the earlier positive report. Fresh uses $c_a=0$. The normalized report channel is

$$
\begin{aligned}
P(+\mid s,a)&=c_a+(1-c_a)(1-m_a)u_{as},\\
P(-\mid s,a)&=(1-c_a)(1-m_a)(1-u_{as}),\\
P(\varnothing\mid s,a)&=(1-c_a)m_a.
\end{aligned}
$$ {#eq:mc0cec57afbe2}

Stop yields a single uninformative outcome and has zero cost. With $J_a(s,o)=\pi(s)P(o\mid s,a)$ and sampling cost $k_a$, the benchmark evaluates

$$
N(a)=\sum_{s,o:\,J_a(s,o)>0}J_a(s,o)
  \log\frac{J_a(s,o)}{\pi(s)\sum_t J_a(t,o)}-k_a.
$$ {#eq:mdf1d3a6d9e00}

The separate comparison computes information gain as $H(O\mid a)-\sum_s\pi(s)H(O\mid S=s,a)$. Both calculations use natural logarithms. The primary calculation preserves rational probability masses up to float conversion for the weighted logarithms. Net values are in nats and use neutral outcome preferences.

For cases 04–10, the first observation is positive and the second is negative. Write $e(s)$ for the positive emission probability and $T(t\mid s)$ for the transition from state $s$ to $t$. The first forward mass is $\alpha_1(s)=\pi(s)e(s)$. The predictive mass is $\beta_2(t)=\sum_s T(t\mid s)\alpha_1(s)$ and the second forward mass is $\alpha_2(t)=(1-e(t))\beta_2(t)$. The evaluator reports $\alpha_1(+)/\sum_s\alpha_1(s)$, $\beta_2(+)/\sum_s\alpha_1(s)$, $\alpha_2(+)/\sum_s\alpha_2(s)$ and $\sum_s\alpha_2(s)$. Exact rational arithmetic handles the four paths. The internal reference preserves undefined conditional results as null when a conditioning observation has zero mass. The ten frozen v1 receipts have defined values throughout.

## Copy sweeps and loss attribution

The sensitivity analysis fixes every parameter except the repeat copy probability and evaluates $c=i/1000$ for integer $i=0,\ldots,1000$. It selects $a^*(c)$ by maximizing expected net information gain under the true channel and $a_0$ under a channel that sets $c=0$. Exact score ties prefer stop, then repeat, then fresh.

For a predictive posterior $q$ and chosen action $a$, expected log loss plus cost under the true distribution is

$$
L(a,q)=k_a-\sum_{s,o:\,J_a(s,o)>0} J_a(s,o)\log q(s\mid o,a).
$$ {#eq:ma1622e335525}

The choice penalty is $L(a_0,p)-L(a^*,p)$, where $p$ supplies the true posterior for the respective action. The belief penalty is $L(a_0,q_0)-L(a_0,p)$, where $q_0$ supplies the copy-blind posterior. Each term uses the true distribution generated by the action in that term, so the belief comparison holds the action and distribution fixed. The belief increment equals $\mathbb E_{O\mid a_0} D_{\mathrm{KL}}(p(\cdot\mid O,a_0)\Vert q_0(\cdot\mid O,a_0))$ [@gneiting2007]. The sum is the excess expected objective of choosing and updating with the copy-blind model.

## Sensitivity to fresh sampling cost

In a separate grid we use copy probabilities $i/100$ for $i=0$ through 100. We multiply the frozen fresh cost by 0, 1, 2 or 4 and hold the repeat cost, prior and both observation channels fixed except for repeat copying. Let $I_F$ be gross fresh information and let $N_R(c)$ be net repeat information at copy probability $c$, both measured in nats. The fresh price ceiling is $I_F - \max(0,N_R(c))$. At that price, fresh ties its best alternative, and the existing tie rule favors stop or repeat. A negative ceiling means that even free fresh evidence loses to repeat. We count the optimal action at every grid point and report the ceiling separately at each model's frozen copy probability.

## Acceptance checks

The evaluator compares each observed field with the stated expected identity and each observed metric with the independent reference at absolute tolerance $10^{-12}$. Input classes were assessed against all frozen controls and one alteration per negative-control run. The evaluator saves the status of every case before returning an exit code. In checkout mode it also compares byte hashes with the frozen source digest and the selected files with their committed versions. An optional caller-supplied receipt is scored separately and bound by its raw byte digest.

## Retrospective test of the passive filters

Fix the first observation at positive and denote that event by $D$. Let $q_s=P(S_1=s\mid D)$. To find how a later observation $y$ changes belief about the earlier state, first average the second emission law over transitions and then condition backwards.

$$
b_s(y)=\sum_t T(t\mid s)P(y\mid t),\qquad
P(S_1=s\mid D,y)=\frac{q_s b_s(y)}{\sum_u q_u b_u(y)}.
$$ {#eq:m3dc2bc0d2902}

We average over both possible second observations under $P(y\mid D)$, including neither a posterior nor a loss contribution for an impossible outcome. Write $I_j=I(S_j;Y_2\mid D)$ in nats. Because the emission depends on $S_1$ only through $S_2$, the entropy chain rule gives

$$
I_2-I_1=I(S_2;Y_2\mid S_1,D)\geq 0.
$$ {#eq:m0e84cd859c89}

The implementation computes $I_1$ by the expected decrease in first-state entropy and $I_2$ by the difference between predictive and emission entropies. It uses rational masses before logarithms. An identity transition implies equality. A control setting both transition rows to the same distribution removes all first-state information from the next report. Each case runs under the frozen transition and this reset. Differences below the benchmark tolerance count as numerical ties.

## Observable provenance of a repeat

::: {#def:tagged-repeat .definition title="Repeat report with a copy flag"}
In the repeat channel, a Bernoulli variable $C$ with parameter $c$ is independent of the hidden state $X$. If $C=1$, the output $Y$ repeats the known positive report. If $C=0$, it is drawn from a live ternary channel with positive, negative and missing outcomes. A tagged repeat reveals $(Y,C)$ and an ordinary repeat reveals $Y$.
:::

The tagged repeat has four possible outputs under [@def:tagged-repeat]. The ordinary repeat is its projection that merges copied and live positive outcomes. We construct both joint tables from rational probabilities. Evaluating the logarithms produces nats, and the projection is cross-checked against the independent benchmark's repeat score. Let $G_0$ be the mutual information in a live repeat. By the chain rule,

$$
I(X;Y,C)=(1-c)G_0,
\qquad
I(X;Y,C)-I(X;Y)=I(X;C\mid Y).
$$ {#eq:copy-flag-information}

For the first identity, $I(X;C)=0$. Conditional on a copy, $Y$ is constant and contributes zero. For the second identity, reversing the order in the chain rule isolates what the flag adds after the output is known. Negative and missing outcomes determine $C=0$, so only positive reports can contribute to $I(X;C\mid Y)$.

::: {#prop:copy-flag-price .proposition title="Price ceiling for an optional copy flag"}
Let $u$ be the ordinary repeat's cost-adjusted value, $g=I(X;C\mid Y)$ and $v$ the larger net value of stopping and sampling fresh. The most an agent can pay in nats for the flag when adding tagged repeat to the menu is $\max(v,u+g)-\max(v,u)$. The unpriced new action raises the best value to $\max(v,u+g)$. The menu with the flag charged at price $f$ evaluates to $\max(v,u,u+g-f)$, which strictly improves on the old menu precisely when $f$ is below the positive ceiling. The ceiling is at most $g$.
:::

The matched calculation retains the prior, fresh channel and prices. It evaluates the copy probability on the same 101-point grid and at the frozen setting. The grid measures sensitivity to a model assumption. It does not sample the uncertainty of a fitted parameter.

## Fallible provenance

We apply a binary symmetric channel independently to the flag $C$ without changing the report $Y$. Given $C$, the observed flag $B_e$ equals $C$ with probability $1-e$ and its complement with probability $e$. We keep no metadata about the sampled flip. For each frozen decision case, we cross the original rational joint table with flip rates of 0, 0.10, 0.25, 0.50, 0.75, 0.90 and 1. The six output columns keep both flagged possibilities for each of the positive, negative and missing reports. Merging the two flag columns for each report recovers the same ordinary repeat table. We compute the best option and the optional flag's price ceiling with the frozen prices, using the same decision comparison as [@prop:copy-flag-price].

::: {#prop:noisy-copy-flag .proposition title="Independent corruption reduces flag information"}
For $0\leq e_1<e_2\leq 1/2$, a second independent flip with probability $(e_2-e_1)/(1-2e_1)$ converts the tag at $e_1$ into the tag at $e_2$. This post-processing cannot increase information about $X$. At $e=1/2$ the fair tag can be generated from the retained report using a new independent coin; the two channels have equal information. Reversing the output flag identifies the channels at $e$ and $1-e$ up to a relabeling.
:::

[@prop:noisy-copy-flag] predicts monotonic loss as the usable tag approaches a fair coin and equal information at reflected error rates. The loss from corruption concerns the calibrated joint channel. Ignoring known error when updating would introduce a separate misspecification cost.

## Independent simulation protocol

The validation protocol separates the aims, data-generating mechanisms, estimands, methods and performance measures [@morris2019simulation]. A second implementation draws each world. Both policies receive the same admissible observations. A second evaluator reconstructs charges and recovery from the realized decisions. The experiment shares model assumptions and policy definitions with the earlier study.

Let $g_{ic}$ be the score gain for world $i$ in condition $c$, oriented so a benefit is positive. Each label is reused across the mechanism and stress conditions. The unit of uncertainty is the paired world. For $n=512$ we estimate the change in effect and its Monte Carlo variance by

$$
d_i = g_{i,S}-g_{i,M}, \qquad
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}d_i, \qquad
\widehat{\mathrm{Var}}(\widehat{\Delta}) =
\frac{\sum_{i=1}^{n}(d_i-\widehat{\Delta})^2}{n(n-1)}.
$$ {#eq:m5e24285ad9e2}

This estimator retains within-label dependence. Differences between settings can combine several changes to the world law. Sensitivity checks using development labels isolate particular changes. Uncertainty about a real population or a misspecified simulator is outside this calculation.

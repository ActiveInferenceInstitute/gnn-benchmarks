# Methods

## Design at a glance

The paper reports four evidence streams built on ten frozen controls: numerical receipt checks, a twenty-study paired audit, decision and channel sweeps, and a held-out transport test. [Table @tbl:design] states their questions, units, comparators, information boundaries, outcomes, pairing rules, sample sizes and uncertainty. [Figure @fig:protocol] summarizes how the streams draw on separate frozen records and where the evidence boundary lies. All inputs are synthetic and all numerical constants are declared in the repository; no stream estimates a real-world prevalence.

| Design element | Specification across the evidence streams |
|:--|:--|
| Question | Do frozen numerical receipts agree with an independent finite-law calculation? Do paired policies reproduce declared gains, posteriors and ties? What do copy-blind beliefs cost, what is a provenance flag worth, and does source calibration survive an observation-law shift? |
| Unit of analysis | Case × metric for the ten frozen controls (37 metrics); matched synthetic world (seed label) for twenty paired studies; copy-probability point for the decision grids (3 × 1,001 and 3 × 101); passive filter for the seven retrospective controls; held-out world for the four transport readers. |
| Arms and policies | Independent reference versus frozen fixture or supplied receipt; proposal versus baseline in twenty prospective studies; stop, repeat and fresh actions under the true or copy-blind model; ordinary versus tagged repeat; fresh-only, flag-blind baseline, transported proposal and recalibrated oracle. |
| Information boundary | The evaluator reads recorded outcomes and declared inputs without importing policy code; paired policies receive the same admissible observations while retaining separate action histories; only reports and flags are observed; the recalibrated oracle is given the shifted channel; passive analyses condition on an initial positive observation. |
| Primary outcome | Absolute metric deviation against tolerance $10^{-12}$; paired stress mean gain in study units; choice and belief penalties in nats; flag-only information and price ceiling in nats; held-out log loss in nats per decision (lower preferred); earlier- and current-state mutual information with their gap in nats. |
| Pairing | Shared declared case parameters and fixed channel; shared seed labels across mechanism, stress and restoration settings within each study; shared true distribution within each penalty term; shared first positive event across the two passive targets; matched worlds for readers with paired subtraction `transported − ignore_flag`. |
| Sample sizes | 10 frozen cases, 37 metrics and 1,001 copy-probability points per decision case (3,003 total); 20 prospective studies × 512 labels = 10,240 labels, 20,480 mechanism-and-stress pairs, 40 main settings (60 with restoration); 3 × 101 flag-grid points; 7 passive filters; 64 development and 128 held-out worlds. |
| Uncertainty | Exact rational arithmetic up to floating-point logarithms in the frozen controls (observed maximum deviation $4.257\times10^{-13}$); paired standard errors over world differences in the prospective studies; deterministic enumeration with no sampling interval in the grids and filters; paired standard error 0.01829 for the held-out contrast, with 66 better and 62 worse worlds; across the twenty prospective studies, 7,918 ties overall (six of forty settings all-tie). |

: Design at a glance: questions, units, comparators, information boundaries, outcomes, pairing, sample sizes and uncertainty. {#tbl:design}

![Audit design and information boundary: frozen arithmetic controls, prospective paired studies, decision and channel sweeps, and the held-out transport test.](figures/protocol.png){#fig:protocol width=96% fig-alt="Audit design schematic with four streams. Frozen arithmetic controls: 10 cases, 37 metrics, tolerance 1e-12, max deviation 4.257e-13, 9 altered receipts rejected. Prospective paired audit: 20 studies, 40 main settings, 20480 pairs, 7918 ties, 2340 changed ties, 60 settings with restored, 120 posterior rows, 18 categorical probes, 27 corruption classes rejected. Decision and channel sweeps: 3003 copy-grid points, 3 flag cases, 7 filters. Held-out transport: 128 worlds, contrast +0.04717 with SE 0.01829. Boundary: synthetic models only, no field validation or producer attestation."}

## Asymmetric observation and transport

Draw $X$ with probability 0.4 of state one. The first report $I$ is correct with probability 0.8. Independently, a copy indicator $C$ has probability 0.65 of being one. Given $C=1$, set $J=I$. Otherwise draw $J$ independently given $X$ using the same accuracy. A flag $T$ can indicate a copy, a fresh report or a missing entry. We observe the missing category. Its probability depends on both the state and the copy mechanism.

| Environment and state | Correct flag if present | Missing on copy | Missing on fresh |
|:--|--:|--:|--:|
| Source, zero | 0.88 | 0.25 | 0.08 |
| Source, one | 0.93 | 0.10 | 0.25 |
| Shifted, zero | 0.12 | 0.08 | 0.55 |
| Shifted, one | 0.30 | 0.62 | 0.09 |

: Source and shifted flag and missingness laws for the transported-provenance experiment. {#tbl:environment}

Let $e_x(i)$ be report accuracy evaluated at output $i$, $r$ the copy rate and $h_{xc}(t)$ the flag probabilities obtained from [Table @tbl:environment]. The conditional mass of an observed triple is

$$
L_x(i,j,t)=e_x(i)\left[r\,\mathbf{1}_{i=j}h_{x1}(t)+(1-r)e_x(j)h_{x0}(t)\right].
$$ {#eq:shifted-likelihood}

To ignore the flag, sum over all three outcomes in [@eq:shifted-likelihood]. To transport the decoder, compute the posterior with the source table regardless of the data-generating environment. The oracle uses the actual table. It knows the environment, while the realized state and copy indicator remain hidden. The fresh-only reader replaces the bracket by $e_x(j)$. Each reader returns a posterior probability $q$ for state one. We average logarithmic loss over the true joint law and score the same rules on independently seeded worlds.

::: {#prop:quadratic-transport .proposition title="Cost of posterior displacement"}
Under conditional probability $p$ the expected quadratic loss of a forecast $q$ exceeds that of $p$ by the square of their difference.
:::

Expansion gives the identity used in [@prop:quadratic-transport] and [@eq:quadratic-transport],

$$
p(1-q)^2+(1-p)q^2-p(1-p)=(q-p)^2 .
$$ {#eq:quadratic-transport}

Hence an observer discarding the tag can have lower conditional quadratic risk than a transported observer whenever its estimate is closer to the true posterior. The Lean module verifies both this conditional risk comparison (`calibration_regret`, `ignore_tag_iff`) and the general decision threshold in [@prop:action-threshold] (`asymmetric_action`). With unit false-alarm cost and a miss costing two, the decision switches to positive above one third; at equality it stays negative.

::: {#prop:action-threshold .proposition title="Posterior threshold for a costly positive decision"}
Let $p\in[0,1]$ be the posterior probability of state one. Suppose acting positive incurs unit cost on a false alarm when the state is zero, while declining incurs cost $m\ge 0$ on a missed state one. Then acting positive is strictly better than declining exactly when $p>1/(1+m)$; at equality the decision is unchanged. In particular, $m=2$ gives the threshold $p>1/3$.
:::

The threshold in [@prop:action-threshold] depends only on the relative costs and the posterior probability, so a shifted observation law can change the preferred action without changing either cost. That is the finite mechanism behind the transport reversal examined below.

## Frozen decision and filter controls

The earlier numerical tests hold the reporting mechanism fixed or introduce symmetric corruption. They isolate arithmetic, price and postprocessing from the calibration shift. In cases 01–03, the prior $\pi(s)$ over a binary state $S$ already conditions on a positive report. Each sensing action $a$ specifies a live positive rate $u_{as}$ and a state-independent missing rate $m_a$. For repeat, an independent copying event with probability $c_a$ reproduces the earlier positive report. Fresh uses $c_a=0$. The normalized report channel in [@eq:report-channel] is

$$
\begin{aligned}
P(+\mid s,a)&=c_a+(1-c_a)(1-m_a)u_{as},\\
P(-\mid s,a)&=(1-c_a)(1-m_a)(1-u_{as}),\\
P(\varnothing\mid s,a)&=(1-c_a)m_a.
\end{aligned}
$$ {#eq:report-channel}

Stop yields a single uninformative outcome and has zero cost. With $J_a(s,o)=\pi(s)P(o\mid s,a)$ and sampling cost $k_a$, the benchmark evaluates the net value in [@eq:net-value],

$$
N(a)=\sum_{s,o:\,J_a(s,o)>0}J_a(s,o)
  \log\frac{J_a(s,o)}{\pi(s)\sum_t J_a(t,o)}-k_a.
$$ {#eq:net-value}

The separate comparison computes information gain as $H(O\mid a)-\sum_s\pi(s)H(O\mid S=s,a)$. Both calculations use natural logarithms. The primary calculation preserves rational probability masses up to float conversion for the weighted logarithms. Net values are in nats and use neutral outcome preferences. When two actions tie exactly, the benchmark prefers stop, then repeat, then fresh.

For cases 04–10, the first observation is positive and the second is negative. Write $e(s)$ for the positive emission probability and $T(t\mid s)$ for the transition from state $s$ to $t$. The first forward mass is $\alpha_1(s)=\pi(s)e(s)$. The predictive mass is $\beta_2(t)=\sum_s T(t\mid s)\alpha_1(s)$ and the second forward mass is $\alpha_2(t)=(1-e(t))\beta_2(t)$. The evaluator reports $\alpha_1(+)/\sum_s\alpha_1(s)$, $\beta_2(+)/\sum_s\alpha_1(s)$, $\alpha_2(+)/\sum_s\alpha_2(s)$ and $\sum_s\alpha_2(s)$. Exact rational arithmetic handles the four paths. The internal reference preserves undefined conditional results as null when a conditioning observation has zero mass. The ten frozen v1 receipts have defined values throughout.

## Copy sweeps and loss attribution

The sensitivity analysis fixes every parameter except the repeat copy probability and evaluates $c=i/1000$ for integer $i=0,\ldots,1000$. It selects $a^*(c)$ by maximizing expected net information gain under the true channel and $a_0$ under a channel that sets $c=0$. Exact score ties prefer stop, then repeat, then fresh. This makes the comparison a deterministic one-step policy: the copy-blind baseline differs from the true policy only in the channel used to value and update the repeat action.

For a predictive posterior $q$ and chosen action $a$, expected log loss plus cost under the true distribution is

$$
L(a,q)=k_a-\sum_{s,o:\,J_a(s,o)>0} J_a(s,o)\log q(s\mid o,a).
$$ {#eq:expected-log-loss}

The choice penalty is $L(a_0,p)-L(a^*,p)$, where $p$ supplies the true posterior for the respective action. The belief penalty is $L(a_0,q_0)-L(a_0,p)$, where $q_0$ supplies the copy-blind posterior. Each term uses the true distribution generated by the action in that term, so the belief comparison holds the action and distribution fixed. The belief increment equals $\mathbb E_{O\mid a_0} D_{\mathrm{KL}}(p(\cdot\mid O,a_0)\Vert q_0(\cdot\mid O,a_0))$ [@gneiting2007]. The sum is the excess expected objective of choosing and updating with the copy-blind model in [@eq:expected-log-loss]; both additive terms are nonnegative because the posterior is Bayes-optimal for its own action and the true action maximizes net entropy gain.

## Sensitivity to fresh sampling cost

In a separate grid we use copy probabilities $i/100$ for $i=0$ through 100. We multiply the frozen fresh cost by 0, 1, 2 or 4 and hold the repeat cost, prior and both observation channels fixed except for repeat copying. Let $I_F$ be gross fresh information and let $N_R(c)$ be net repeat information at copy probability $c$, both measured in nats. The fresh price ceiling in [@eq:fresh-price-ceiling] is

$$
C_F(c)=I_F-\max\{0,N_R(c)\}.
$$ {#eq:fresh-price-ceiling}

At the price $C_F(c)$, fresh ties its best alternative, and the existing tie rule favors stop or repeat. A negative ceiling means that even free fresh evidence loses to repeat. We count the optimal action at every grid point and report the ceiling separately at each model's frozen copy probability. The grid is a deterministic sensitivity analysis, not a confidence region for a fitted copying rate.

## Acceptance checks

The evaluator compares each observed field with the stated expected identity and each observed metric with the independent reference at absolute tolerance $10^{-12}$. Input classes were assessed against all frozen controls and one alteration per negative-control run. The evaluator saves the status of every case before returning an exit code. In checkout mode it also compares byte hashes with the frozen source digest and the selected files with their committed versions. An optional caller-supplied receipt is scored separately and bound by its raw byte digest. These checks establish agreement with the declared arithmetic; they do not establish that a supplied receipt was freshly produced.

## Retrospective test of the passive filters

Fix the first observation at positive and denote that event by $D$. Let $q_s=P(S_1=s\mid D)$. To find how a later observation $y$ changes belief about the earlier state, first average the second emission law over transitions and then condition backwards using [@eq:passive-backward].

$$
b_s(y)=\sum_t T(t\mid s)P(y\mid t),\qquad
P(S_1=s\mid D,y)=\frac{q_s b_s(y)}{\sum_u q_u b_u(y)}.
$$ {#eq:passive-backward}

We average over both possible second observations under $P(y\mid D)$, including neither a posterior nor a loss contribution for an impossible outcome. Write $I_j=I(S_j;Y_2\mid D)$ in nats. Because the emission depends on $S_1$ only through $S_2$, the entropy chain rule gives the nonnegative gap in [@eq:passive-gap],

$$
I_2-I_1=I(S_2;Y_2\mid S_1,D)\geq 0.
$$ {#eq:passive-gap}

::: {#prop:passive-gap .proposition title="Nonnegative information gap for the earlier state"}
Condition on the first observation $D=\{S_1=+\}$ in a two-state hidden Markov model whose second emission depends on $S_1$ only through $S_2$. For the second observation $Y_2$, $I(S_2;Y_2\mid D)-I(S_1;Y_2\mid D)=I(S_2;Y_2\mid S_1,D)\ge 0$. Equality (zero gap) holds when $S_2$ and $Y_2$ are conditionally independent given $(S_1,D)$; in particular, under an identity transition $S_2=S_1$, the state $S_2$ is determined by $S_1$. If both transition rows are equal, then $S_1$ and $S_2$ are independent given $D$ and $I(S_1;Y_2\mid D)=0$.
:::

[@prop:passive-gap] makes the two limiting controls explicit. The implementation computes $I_1$ by the expected decrease in first-state entropy and $I_2$ by the difference between predictive and emission entropies. It uses rational masses before logarithms. An identity transition implies equality; a control setting both transition rows to the same distribution removes all first-state information from the next report. Each case runs under the frozen transition and this reset. Differences below the benchmark tolerance count as numerical ties.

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

For the first identity in [@eq:copy-flag-information], $I(X;C)=0$. Conditional on a copy, $Y$ is constant and contributes zero. For the second identity, reversing the order in the chain rule isolates what the flag adds after the output is known. Negative and missing outcomes determine $C=0$, so only positive reports can contribute to $I(X;C\mid Y)$. The assumptions are those of a finite channel law; no claim about empirical calibration is made here.

::: {#prop:copy-flag-price .proposition title="Price ceiling for an optional copy flag"}
Let $u$ be the ordinary repeat's cost-adjusted value, $g=I(X;C\mid Y)$ and $v$ the larger net value of stopping and sampling fresh. The most an agent can pay in nats for the flag when adding tagged repeat to the menu is $\max(v,u+g)-\max(v,u)$. The unpriced new action raises the best value to $\max(v,u+g)$. The menu with the flag charged at price $f$ evaluates to $\max(v,u,u+g-f)$, which strictly improves on the old menu precisely when $f$ is below the positive ceiling. The ceiling is at most $g$.
:::

Writing the ceiling as $W$ in [@eq:flag-price-ceiling],

$$
W=\max(v,u+g)-\max(v,u),\qquad 0\le W\le g.
$$ {#eq:flag-price-ceiling}

The upper bound in [@eq:flag-price-ceiling] follows from the chain-rule identity in [@eq:copy-flag-information]. The matched calculation retains the prior, fresh channel and prices. It evaluates the copy probability on the same 101-point grid and at the frozen setting. The grid measures sensitivity to a model assumption. It does not sample the uncertainty of a fitted parameter.

## Fallible provenance

We apply a binary symmetric channel independently to the flag $C$ without changing the report $Y$. Given $C$, the observed flag $B_e$ equals $C$ with probability $1-e$ and its complement with probability $e$. We keep no metadata about the sampled flip. For each frozen decision case, we cross the original rational joint table with flip rates of 0, 0.10, 0.25, 0.50, 0.75, 0.90 and 1. The six output columns keep both flagged possibilities for each of the positive, negative and missing reports. Merging the two flag columns for each report recovers the same ordinary repeat table. We compute the best option and the optional flag's price ceiling with the frozen prices, using the same decision comparison as [@prop:copy-flag-price] and [@eq:flag-price-ceiling].

::: {#prop:noisy-copy-flag .proposition title="Independent corruption reduces flag information"}
For $0\leq e_1<e_2\leq 1/2$, a second independent flip with probability $(e_2-e_1)/(1-2e_1)$ converts the tag at $e_1$ into the tag at $e_2$. This post-processing cannot increase information about $X$. At $e=1/2$ the fair tag can be generated from the retained report using a new independent coin; the two channels have equal information. Reversing the output flag identifies the channels at $e$ and $1-e$ up to a relabeling.
:::

[@prop:noisy-copy-flag] predicts monotonic loss as the usable tag approaches a fair coin and equal information at reflected error rates. It is the finite statement checked by `additional_tag_noise_information` and `reproducible_tag_information` in `formal/Domain.lean`. The loss from corruption concerns the calibrated joint channel. Ignoring known error when updating would introduce a separate misspecification cost.

## Independent simulation protocol

The validation protocol separates the aims, data-generating mechanisms, estimands, methods and performance measures [@morris2019simulation]. A second implementation draws each world. Both policies receive the same admissible observations. A second evaluator reconstructs charges and recovery from the realized decisions. The experiment shares model assumptions and policy definitions with the earlier study, and the protocol and scoring rules were committed before labels were drawn, following the logic of preregistration [@nosek2018].

::: {#def:paired-world .definition title="Matched world contrast and information boundary"}
A matched world $i$ has an exogenous condition $z_i$ fixed before any action and shared by two policies $P$ and $B$. Each policy receives only the observations admissible to it at the time of its action; evaluator-only truth and unreleased reports are excluded. With raw arm scores $S_{i,P}$ and $S_{i,B}$, where orientation $\sigma$ equals one for maximization and is negated for minimization, the paired contrast is $D_i=\sigma(S_{i,P}-S_{i,B})$, with positive values favoring $P$. Differences are formed within world before averaging; successive actions and nested readouts are not treated as independent replications.
:::

Let $g_{ic}$ be the score gain for world $i$ in condition $c$, oriented so a benefit is positive. Each label is reused across the mechanism and stress conditions. By [@def:paired-world], the unit of uncertainty is the paired world. For $n=512$ we estimate the change in effect and its Monte Carlo variance by

$$
d_i = g_{i,S}-g_{i,M}, \qquad
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}d_i, \qquad
\widehat{\mathrm{Var}}(\widehat{\Delta}) =
\frac{\sum_{i=1}^{n}(d_i-\widehat{\Delta})^2}{n(n-1)}.
$$ {#eq:paired-contrast-variance}

The estimator in [@eq:paired-contrast-variance] retains within-label dependence. Differences between settings can combine several changes to the world law. Sensitivity checks using development labels isolate particular changes; the exploratory two-factor interactions are reported separately and are not multiplicity-adjusted. Uncertainty about a real population or a misspecified simulator is outside this calculation.

## Held-out transport comparators

The transported-provenance experiment separates the source environment (64 development worlds) from a shifted environment (128 held-out worlds). Every reader sees the same pair of reports and tag; the readers differ only in the channel law used to form their posterior. The flag-blind baseline ignores the tag, the transported proposal applies the source law regardless of the actual environment, the fresh-only comparator ignores copying, and the recalibrated oracle uses the shifted law. The preassigned contrast is the paired mean log loss of `transported` minus `ignore_flag` in nats per decision, with lower loss preferred; positive values therefore favor the baseline. Paired standard errors use the world-level differences. The oracle represents a reference available only when the shifted channel parameters are known; an operating system would have to estimate them from separate data. The frozen-control health check compares the entropy and log-loss decompositions on every copy-grid point, while the held-out contrast tests transport under one specified shift rather than a distribution of shifts.

# Discussion

The exact reversal has a practical diagnostic. If the marginal distribution of report pairs stays stable, a check restricted to those pairs cannot detect this shift. A site needs a second observation of whether a repeat really was copied. Informative absence belongs in that check. A missing flag can itself distinguish states even though its text gives no instruction.

An empirical test would take a permissioned archive of duplicate reports with independently adjudicated origin and outcome. Split by institution and time, holding out entire institutions. Estimate flag availability and confusion by state and origin on the training institutions. Freeze all readers before opening the holdout. Report a paired logarithmic score, decision loss and calibration by missingness stratum, with uncertainty clustered by originating record. Compare the transported reader with the observer discarding the tag. If these differ only in copied records, stratification can expose that dependence. The oracle in the table remains a theoretical reference until the shifted parameters can be estimated from separate data.

A ranking by information about the current state changes when the target is retrospective. Transit offered more current-state information than transients, while transients offered more information about the preceding state. The later observation in the transit model resolves substantial uncertainty introduced by the transition itself. In the static causal and precedent controls there is no new transition uncertainty to resolve. These labels identify parameter sets, so the ranking says nothing about the relative difficulty of real transport or astronomical inference. A measured observation channel or a non-Markov dependency could alter the comparison.

The decision controls illustrate two distinct ways copied evidence can raise expected loss. In swarm choice, the frozen repeat and fresh net values differed by only about 0.0066 nats, while the copy-blind posterior carried an additional 0.129 nats of log loss on the repeat action. In replication, selecting repeat was the larger part of the frozen penalty. In proof repair, the same misspecification changed the valuation of repeat while leaving the realized choice and posterior unchanged. These differences show why a policy-choice metric and a posterior-quality metric both matter when evaluating assumptions about copied evidence.

The grid counts describe a uniform parameter grid over fixed models. They do not estimate real copying frequencies, independent replications or statistical confidence. The action policy here is a deterministic one-step maximizer. Selection under soft policy distributions, unknown copy probabilities, informative missingness, longer horizons or nonneutral preferences would require different controls. Loss comparisons hold input model parameters and the two sensing options fixed. Absolute tolerance is a software acceptance threshold specific to these outputs. The cost comparison shows how a higher price can first favor repeat and then make stopping optimal for sufficiently uninformative repeats. An empirical comparison could estimate the report channel and express fresh sampling cost in the same decision units. A price estimate crossing the reported ceiling would change the expected recommendation at the corresponding copy probability.

The receipt audit can detect a plausible posterior disagreement, identity drift and malformed data. An evaluator that receives a copied checked-in value can confirm its numeric agreement, and the digest binds those exact bytes. Establishing execution requires independent producer provenance. The shared inputs also allow a scientific model error to pass both implementations. The passive controls use just two observations and do not establish adequacy for any of the seven named domains.

The perfect-tag analysis measures information the ordinary repeat lacks under a correctly specified model. The noisy-tag analysis shows how that information can fall below the advantage that fresh sampling already has after costs. Replication and proof repair exhibit the same distinction with the perfect tag. A known nominal error above one half produces a tag that can be decoded by reversing it. Unknown or state-dependent errors, unequal false copy and false live rates, and errors correlated with message missingness would require different likelihoods and could change the preferred action.

## Failure modes in a paired replay

The paired design compares decision rules under common exogenous conditions. Its validity depends on the unit retained through generation, observation, action, and scoring. The unit may be a whole campaign, a synthetic deployment decision, a proof goal, or a transit replay. Readouts and checks within an episode are generally dependent, and earlier decisions may alter which observations each policy obtains. Separate policy histories are therefore necessary even when both histories come from the same potential world. The experiment on delayed follow-up is motivated by work on adaptive target-of-opportunity schedules [@almualla2020]. Its history must distinguish an attempted observation, a released measurement, and a missed opportunity. The same principle applies to a proof check that has timed out and a replication report stalled by its audit.

Several failures can change a contrast without changing a decision rule. A shared seed passed through action-dependent random draws can silently change later weather or demand across arms. An observation can reveal a paid report before its action releases it. A scheduler can condition on evaluator-only truth, or an evaluator can drop a hard world for one arm while retaining its mate. A fixed seed and deterministic output do not detect these problems by themselves. The replay should identify exogenous variables before the first action, freeze availability rules, and record the denominator before either policy runs. An unresolved episode remains a scored outcome under the study's declared rule.

## Paired precision and its limits

Let $Y_{i,P}$ and $Y_{i,B}$ be two scores from matched world $i$, where higher scores denote improved performance after applying the declared direction. With independent worlds and $D_i=Y_{i,P}-Y_{i,B}$, the mean contrast and its Monte Carlo variance are
$$
\widehat\Delta=\frac{1}{n}\sum_{i=1}^{n}D_i,
\qquad
\widehat{\operatorname{Var}}(\widehat\Delta)
=
\frac{1}{n(n-1)}\sum_{i=1}^{n}(D_i-\widehat\Delta)^2.
$$ {#eq:m18171ecf0611}
For a worked calculation, suppose both arm scores have variance four and their covariance is three under a shared demand shock. The difference has variance $4+4-2(3)=2$, whereas an independent-arm calculation would use eight. The latter gives double the Monte Carlo standard error for the same number of worlds. A different coupling that makes covariance negative reverses the precision advantage. Common worlds help when common events induce aligned changes in the two scores. They do not justify treating successive actions or nested outcomes as independent replications.

## Controls that distinguish mechanisms

Matched evaluation seeds should be held outside development, and conditions should be reported separately when they reuse the same evaluation seed set. A useful dispatch control removes only the current-scope diagnostic while preserving the same candidate inventory and work charges. A retrieval control shuffles clues across queries with the initial lexical scores held fixed. For funding, independently varying audit delay and price would identify a feasibility threshold separately from a valuation threshold, a distinction consistent with decision-theoretic approaches to allocating replication resources [@isager2023]. Before interpreting any mean contrast, replay a sample of matched worlds with altered evaluator-only fields to confirm policy invariance. Then reconcile timeout, abstention, and nonarrival counts, compute uncertainty from complete world-level differences, and inspect how much the mean depends on a few worlds. These checks address precision under the stipulated simulator. Generalization still requires independent empirical units and a validation protocol that matches the mechanism being claimed.

## Comparing magnitudes under shared random seeds

The mechanism and stress simulations reuse the same seed labels. Write $g_{i,c}$ for the oriented advantage of the proposal over the comparator at label $i$ under condition $c$. For each seed the vector $z_i$ contains the change in this advantage and the corresponding change in the raw recovery contrast. Reweight the seed labels jointly by a uniform draw on the simplex. The weighted mean has conditional expectation $\bar z$ and covariance

$$
\frac{\sum_i (z_i-\bar z)(z_i-\bar z)^\top}{n(n+1)}.
$$ {#eq:m8c3440cc4911}

The formula follows from the second moments of the unit-shape Dirichlet distribution. It keeps score and recovery together. Rearranging the stress labels can change the dispersion even when both marginal means stay fixed. We test that failure mode with a reversal that preserves the two marginal distributions.

A vectorized JAX calculation [@jaxteam] reproduces the analytic moments. For the separate win, tie and loss model we also compare the two beta posteriors with RxInfer message passing [@bagaev2023]. The pipeline checks the counts against independently reconstructed score differences. No test treats a change in the digest of a policy’s internal record as proof of a changed physical action.

# What the independent runs establish

The audit reconstructs orientation, uncertainty, aligned changes and posterior predictions directly from the paired ledgers. It verifies each label against the frozen study identity. When both policies have exactly the same opportunity set, a positive smoothed win probability can reflect prior mass alone.

| Domain | I mechanism | I stress | II mechanism | II stress |
|:---|---:|---:|---:|---:|
| Bees | 438 | 420 | 4 | 22 |
| Replication design | 420 | 512 | 512 | 294 |
| Proof repair | 98 | 16 | 132 | 212 |
| Music | 0 | 0 | 14 | 13 |
| Supply chains | 0 | 512 | 0 | 512 |
| Astronomy | 323 | 512 | 0 | 2 |
| Ants | 5 | 8 | 0 | 0 |
| Causal discovery | 435 | 435 | 1 | 0 |
| Transit | 411 | 495 | 0 | 0 |
| Case law | 187 | 233 | 512 | 251 |

Each entry counts score ties among 512 matched pairs. I and II denote distinct studies within the same domain. Comparing raw effect magnitudes between domains would mix incompatible units. In the scheduling example the two arms agree across all 16,384 stress histories. A numerical tie in one sample carries a weaker interpretation.

A denominator of 450 makes a difference of 45 a boundary case at a tenth. Floating-point subtraction rejected three eligible samples. Integer comparisons reduced fallbacks from 37 to 34 and increased squared error from 0.04623 to 0.04786. A constant zero estimate has error 0.04 in this controlled design, illustrating how a favorable comparison can still miss a simpler benchmark.

# Prospective replication and sensitivity

We committed each protocol and the executable scoring rules to the public repository before drawing any labels for this replication. We used 512 fresh labels per study. Each label defines a matched comparison under the mechanism and stress settings. A diagnostic run restores one factor in the stress setting to its mechanism value. It shares that label and contributes no extra independent observation.

The primary estimate is the mean gain under stress. A positive gain favors the proposed policy in the study’s own units. Write $g_i(s)$ for the signed gain on label $i$ in setting $s$. If $r$ restores a single factor of the stress setting $s$, the paired sensitivity estimate and its Monte Carlo standard error are

$$
d_i = g_i(r)-g_i(s), \qquad
\bar d=\frac{1}{n}\sum_i d_i, \qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:pairedrestore}

The effect in [@eq:pairedrestore] measures how the policy comparison changes. A positive value can arise even when both policies deteriorate. Parentheses below give paired standard errors. A tie means equal utility on one label. The last column counts ties on which the full reference outputs differ, including differences in reported probabilities.

## Which discrepancies matter

The audit recomputes each paired contrast before rounding. The distinction matters when two large scores differ by less than their displayed precision. We test numeric preservation, study identity, order of matching, observation digests and counts separately. A zero utility difference need not mean that the records supplied to the scorer were identical.

Among 20,480 primary pairs, 7,918 had equal scores. Of these, 2,340 had different recorded outputs. Across the 40 main settings, 6 yielded ties throughout. Restoring one factor reversed the sign of the estimated stress gain in 4 studies. This count is descriptive. It gives the same weight to a small uncertain crossing and a large change.

The table gives the primary stress gain and the change after restoring one factor. The two rows for each domain follow the order of its two protocols. Values have domain-specific units and cannot be added across rows.

| Domain | Study | Stress (SE) | Change (SE) | Ties |
|:--|:--|--:|--:|--:|
| Bees | I | 0.02563 (0.00703) | 0.00708 (0.002885) | 419 |
| Bees | II | 0.4573 (0.01499) | 0.02953 (0.01182) | 10 |
| Replication design | I | 0 (0) | 0 (0) | 512 |
| Replication design | II | 0.4504 (0.02791) | −0.4717 (0.02776) | 268 |
| Proof repair | I | 0.3668 (0.01143) | −0.0668 (0.009519) | 22 |
| Proof repair | II | 0.163 (0.01075) | −0.01667 (0.009029) | 231 |
| Music | I | 0.7376 (0.02539) | 0.04909 (0.01107) | 0 |
| Music | II | 0.1003 (0.008685) | 0.09294 (0.007281) | 19 |
| Supply chains | I | 0 (0) | 0 (0) | 512 |
| Supply chains | II | 0 (0) | 0 (0) | 512 |
| Astronomy | I | 0 (0) | 0 (0) | 512 |
| Astronomy | II | 0.006412 (0.0009172) | 0.005858 (0.0008402) | 4 |
| Ants | I | 0.06072 (0.00752) | 0.009565 (0.00625) | 5 |
| Ants | II | 0.5837 (0.00095) | −0.2116 (0.0006262) | 0 |
| Causal discovery | I | −0.01758 (0.01691) | 0.1074 (0.02557) | 437 |
| Causal discovery | II | 0.2514 (0.00306) | −0.3015 (0.004412) | 0 |
| Transit | I | 4.336 (1.164) | 7.041 (2.04) | 493 |
| Transit | II | −1618 (225.1) | 140.9 (168.6) | 0 |
| Case law | I | 1.465 (0.1439) | 0.8965 (0.08403) | 245 |
| Case law | II | 0.1523 (0.06377) | −1.664 (0.0566) | 243 |

## Interpreting reversals

In the encouragement model, removing outcome confounding makes the direct comparison more competitive while the instrument remains weak. In the legal archive, clearing delays leaves missing records untouched. The observed graph then favors a different policy than the full history might support. In transit, a narrower headway distribution still comes with longer total passenger time. These examples motivate separate audits of observation access, decisions and final utility.


# Exploratory sensitivity of the comparisons

We chose the following diagnostics after examining the registered outcomes. All calculations reuse the public labels. The comparisons describe what happens inside the simulators and supply no independent replication.

## Changing two assumptions together

Write $g_i(a,b)$ for the oriented gain on label $i$. The registered parameter moves from the stressed value $a_0$ to the restored value $a_1$. We repeat that comparison after changing a second parameter from $b_0$ to $b_1$. For each label we calculate

$$
I_i = [g_i(a_1,b_1)-g_i(a_0,b_1)]-[g_i(a_1,b_0)-g_i(a_0,b_0)].
$$ {#eq:twofactors}

The interaction in [@eq:twofactors] has the units of gain. We average it over 512 labels and calculate the standard error from the paired interactions. A small interaction can coexist with different gains throughout the grid. In a sequential simulation the same random stream can yield a different event sequence after the first parameter change.

The design covers 180 cells in twenty studies and 92,160 paired evaluations. The table reports each interaction and its standard error in the corresponding paper’s own units. The two study columns refer to different outcomes.

| Domain | Study I | Study II |
|:---|---:|---:|
| Bees | −0.003418 (0.0026728) | 0 (0.0078773) |
| Replication | 0.0021094 (0.0070203) | 0.36387 (0.026153) |
| Proof repair | 0.051953 (0.0084845) | −0.043394 (0.0085796) |
| Music | −0.048975 (0.011873) | −0.05485 (0.0059153) |
| Supply | 0.50391 (0.71229) | 0 (0) |
| Astronomy | 0 (0) | −0.0036691 (0.00058523) |
| Ants | 0.038686 (0.010148) | 0.017972 (0.0018912) |
| Causality | 0.0097656 (0.027989) | 0.007996 (0.0038957) |
| Transit | −5.127 (1.6782) | −2133.8 (45.054) |
| Case law | −0.27539 (0.055233) | 0.26953 (0.030212) |

An independent checker should compare the observation records before diagnosing an invariant gain. In astronomical scheduling, earlier release changes 366 observation records at the original capacity. Twelve pairs of scores change. The gain does not change for any label. Enumeration of finite paths checks whether sampling missed a decision disagreement. A new observational process would require a new enumeration.

## What is recovery worth?

Let $g$ denote mean gain and $r$ the proposed policy’s mean recovery loss minus the baseline’s. A nonnegative weight $t$ converts recovery units into score units. For this hypothetical tradeoff,

$$
U(t)=g-tr,\qquad
(\forall t\geq 0,\ U(t)>0)\ \Longleftrightarrow\ (g>0\ \land\ r\leq 0).
$$ {#eq:recoverysign}

The equivalence in [@eq:recoverysign] follows by testing zero and allowing arbitrarily large weights. Recovery may already contribute to the primary score. The weight measures an additional preference and needs a separate justification before practical use.

## How concentrated is a strict lead?

Orient individual contributions $x_i$ toward the leading arm. For any threshold $z\geq 0$, removing a set $D$ of at most $k$ labels discards a total bounded by

$$
\sum_{i\in D} x_i\ \leq\ kz+\sum_i\max(0,x_i-z).
$$ {#eq:omitpairs}

Each term is at most its capped part plus the positive excess. Sorting contributions from largest to smallest attains the worst removal. We report the smallest prefix that can erase the lead while retaining at least one label. A zero denotes an initial tie. If every pair favors one policy, no such prefix exists. The bound in [@eq:omitpairs] holds regardless of the probability that a particular pair goes missing.

The cover reports these omission counts under the mechanism setting. The label “all” marks a comparison in which every contribution favors the same arm.

For a strict sample lead, rank the paired contributions from most to least favorable to the leading arm. Removing that prefix gives the smallest number of omissions capable of erasing the lead. Among 50 strict score comparisons, 47 admit such an omission while retaining at least one pair. In three, every pair favors the same arm. This diagnostic measures concentration in the released ledgers. It does not estimate a probability of failure.

These calculations take the stored binary floating-point scores as exact rationals. In the telescope scheduling comparison, removing six selected pairs leaves a mean lead of about $10^{-19}$, negligible at the precision of the original arithmetic. The exact count of seven should be read with that qualification.

The accompanying Lean development proves the conditional inequalities and checks recorded comparisons. The proofs do not establish field validity or the appropriateness of any recovery weight.

## What a sample of ties can exclude

A setting with no decisive pair leaves two questions at different stages of inference. The frequency of a decisive pair can be bounded under a sampling model. The winner conditional on such a pair has never been observed. In the terminology of simulation design [@morris2019simulation], these are separate estimands even when they share a single row of results.

Suppose fresh labels are independent draws from a fixed generator, with a common probability of any nonzero score difference. The probability of seeing only ties is the single-label tie probability raised to the sample size. Equating this probability to five percent gives a one-sided upper bound of about 0.58 percent on the decisive fraction for one setting with 512 ties. This descriptive calculation assumes the scoring rule and numerical tolerance were fixed in advance. It gives no bound on the magnitude of a rare loss, carries no simultaneous coverage guarantee across settings, and does not apply to repeated versions of the same label counted as independent.

A future benchmark could hide sparse disagreements in an independently prepared challenge set. Include a prediction change that leaves the action unchanged, an action change that leaves the score unchanged, and a single incorrect outcome. Score detection at the first affected stage and record false alarms on intact controls. An outcome-only reader should miss the first two when its input bytes are identical. Apparent success on those pairs would expose a leak through some other input. Keep this deliberately enriched challenge set separate from draws used to estimate natural disagreement rates.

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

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
$$
For a worked calculation, suppose both arm scores have variance four and their covariance is three under a shared demand shock. The difference has variance $4+4-2(3)=2$, whereas an independent-arm calculation would use eight. The latter gives double the Monte Carlo standard error for the same number of worlds. A different coupling that makes covariance negative reverses the precision advantage. Common worlds help when common events induce aligned changes in the two scores. They do not justify treating successive actions or nested outcomes as independent replications.

## Controls that distinguish mechanisms

Matched evaluation seeds should be held outside development, and conditions should be reported separately when they reuse the same evaluation seed set. A useful dispatch control removes only the current-scope diagnostic while preserving the same candidate inventory and work charges. A retrieval control shuffles clues across queries with the initial lexical scores held fixed. For funding, independently varying audit delay and price would identify a feasibility threshold separately from a valuation threshold, a distinction consistent with decision-theoretic approaches to allocating replication resources [@isager2023]. Before interpreting any mean contrast, replay a sample of matched worlds with altered evaluator-only fields to confirm policy invariance. Then reconcile timeout, abstention, and nonarrival counts, compute uncertainty from complete world-level differences, and inspect how much the mean depends on a few worlds. These checks address precision under the stipulated simulator. Generalization still requires independent empirical units and a validation protocol that matches the mechanism being claimed.

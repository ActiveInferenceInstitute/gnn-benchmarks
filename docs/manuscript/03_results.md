# Results

## Primary contrast: the held-out reader reverses in the shifted environment

The preassigned held-out contrast compares `transported` with the `ignore_flag` baseline on the same 128 worlds, subtracting the baseline mean from the transported mean within each world. The transported reader has a higher mean log loss by $+0.04717$ nats per decision (paired SE $0.01829$; an interval of about two standard errors around the contrast lies above zero). It has lower loss than the baseline in 66 worlds and higher loss in 62, with no ties. The 62 adverse differences are larger on average than the 66 favorable ones, so the more frequent favorable outcomes do not translate into a lower mean. [Table @tbl:readers] and [Figure @fig:panel7] display the four readers and this paired contrast; [@ex:heldout-reversal] records the exact source and shifted values alongside the held-out counts.

| Reader | Source, exact | Shifted, exact | Held-out simulation |
|:--|--:|--:|--:|
| Both reports treated as fresh | 0.51794 | 0.51794 | 0.45330 |
| Copy model, flag ignored | 0.45923 | 0.45923 | 0.41744 |
| Original calibration | 0.44522 | 0.52756 | 0.46461 |
| Calibration for the actual environment | 0.44522 | 0.39698 | 0.38300 |

: Reader losses in nats per decision under source and shifted exact enumeration and on the 128 held-out worlds. Lower values are preferred. {#tbl:readers}

![Mean nats per decision across the 128 held-out worlds. Lower values are preferred; whiskers show ±1 SE and the first two rows form the paired comparison.](figures/panel-7.png){#fig:panel7 width=94% fig-alt="Held-out reader losses in nats per decision over 128 worlds with +/-1 SE: ignore flag 0.41744 (SE 0.04723); transported 0.46461 (SE 0.05835); fresh only 0.45330 (SE 0.07823); recalibrated 0.38300 (SE 0.05106). Paired transported minus ignore_flag contrast +0.04717 nats/decision (SE 0.01829; better in 66 worlds, worse in 62, ties 0)."}

::: {#ex:heldout-reversal .example title="A more frequent win that loses on average"}
In the held-out shifted sample ($n=128$), the transported reader has lower loss than the flag-blind reader in 66 worlds and higher loss in 62, yet its paired mean excess is $+0.04717$ nats per decision (SE $0.01829$). Exact enumeration gives transported and flag-blind losses of 0.44522 and 0.45923 nats per decision in the source environment, and 0.52756 and 0.45923 in the shifted environment; the shifted oracle reaches 0.39698. Thus the sign of the source-calibration comparison changes with the environment, while the flag-blind and fresh-only exact losses are unchanged by the flag shift.
:::

The development sample ($n=64$) gives a small favorable difference for transport: $-0.00190$ nats per decision with SE $0.02154$ against ignoring the flag. Exact enumeration establishes the small source advantage, whereas the held-out shifted sample reverses it. Recovery outcomes are secondary. For the same held-out worlds, mean decision costs are 0.25000 for the transported reader, 0.203125 for the flag-blind reader and 0.19531 for the recalibrated oracle. The corresponding Brier losses are 0.14902, 0.12955 and 0.11864. Different scoring rules can weight different parts of the forecast distribution, even on a shared set of worlds.

## Frozen numerical controls and receipt audit

The frozen fixtures passed for all ten cases and 37 metrics. The largest absolute deviation was $4.257\times10^{-13}$ for the last posterior in case 06, well inside the tolerance of $10^{-12}$. The ten pre-change local receipt records were also scored with both supported Python interpreters. Nine deliberate receipt corruptions yielded one missing receipt, two incompatible identities, five invalid envelopes and one numerical failure. The wrong but plausible posterior was 0.5 in case 10, with expected value 0.1376811594. It appeared after nine successes in case order and still produced a failing exit status.

The two information formulas agreed across all 3,003 grid points of the three decision sweeps. The maximum absolute difference over the three actions and three sweeps was $2.78\times10^{-16}$ nats. The copy-blind choice was repeat throughout the swarm and replication sweeps, and fresh throughout the proof-repair sweep. The copy-aware choice first ranked fresh highest at grid points 0.600 and 0.073 for swarm and replication, respectively, and preferred fresh across the proof-repair grid. These are exact enumerations of a deterministic grid, so the discrepancies measure model disagreement rather than sampling noise.

The copy probability is fixed in each row of [Table @tbl:penalties]. Disputes count grid points where the actions differ; the last three columns give optimal loss plus cost, then loss plus cost for the naive action paired with the true or the naive belief.

| Case | Copy | Disputes | Optimal | True belief | Naive belief |
| --- | ---: | ---: | ---: | ---: | ---: |
| Swarm choice | 0.63 | 401 | 0.529687 | 0.536331 | 0.664852 |
| Replication | 0.48 | 928 | 0.550230 | 0.626468 | 0.670419 |
| Proof repair | 0.80 | 0 | 0.301826 | 0.301826 | 0.301826 |

: Frozen copy-blind choice and belief penalties and combined loss-plus-cost at the frozen copy probability, in nats. {#tbl:penalties}

Loss and cost entries in [Table @tbl:penalties] use nats. At the frozen settings, the choice and belief penalties were 0.006644 and 0.128521 nats in swarm choice and 0.076238 and 0.043951 nats in replication. The largest combined penalty across each grid was 0.328975, 0.271769 and 0 nats, respectively. Proof repair still exhibited a change in the repeat action's estimated utility: its copy-blind repeat net value was 0.107904 nats, while its true repeat net value was $-0.000410$ nats. Both approaches selected fresh, whose posterior channel excludes copying in the simulation. The opening plates [@fig:panel1]–[@fig:panel4] visualize the disagreement counts, frozen penalties, belief decomposition and grid maxima.

## Which state does the later report identify?

Information about the earlier state fell short of information about the current state in 5 of 7 filters, consistent with [@prop:passive-gap]. The largest gap was 0.176181 nats in transit. Both identity transitions produced equal gains within tolerance. Replacing the transition rows by the same distribution reduced the earlier-state gain to zero for every filter. [Table @tbl:filters] reports the paired values and [Figure @fig:filter-gap] displays the same earlier–current contrast directly.

| Passive control | Earlier state (nats) | Current state (nats) | Gap (nats) |
|---|---:|---:|---:|
| Ensemble music | 0.134819 | 0.226460 | 0.091641 |
| Supply chains | 0.093928 | 0.178763 | 0.084836 |
| Transients | 0.232171 | 0.255640 | 0.023470 |
| Ant labor | 0.064574 | 0.149093 | 0.084519 |
| Causal discovery | 0.048806 | 0.048806 | 0 |
| Transit | 0.104698 | 0.280879 | 0.176181 |
| Precedent | 0.105400 | 0.105400 | 0 |

: Earlier-state and current-state information gains from the second observation, in nats, across seven passive filters. {#tbl:filters}

![Earlier-state and current-state information from the second observation across seven passive filters; the gap is nonnegative and vanishes under an identity transition.](figures/filter-gap.png){#fig:filter-gap width=94% fig-alt="Earlier-state versus current-state information in nats across 7 passive filters, conditioned on an initial positive observation: Ensemble music earlier 0.134819, current 0.226460, gap 0.091641; Supply chains earlier 0.093928, current 0.178763, gap 0.084836; Transients earlier 0.232171, current 0.255640, gap 0.023470; Ant labor earlier 0.064574, current 0.149093, gap 0.084519; Causal discovery earlier 0.048806, current 0.048806, gap 0.000000; Transit earlier 0.104698, current 0.280879, gap 0.176181; Precedent earlier 0.105400, current 0.105400, gap 0.000000. Strict gap in 5 of 7 filters; largest gap 0.176181 nats in transit."}

The gap in [Table @tbl:filters] uses unrounded inputs. In the transit control a negative second observation moved belief in the earlier positive state from 0.702479 to 0.463035. The table averages over both observation outcomes, and the reset control removes all earlier-state information in every filter.

## How much a copy flag can be worth

The first three numerical columns of [Table @tbl:flag-values] give the information in an ordinary repeat, a tagged repeat and the flag alone. The fourth gives the optional flag price ceiling; all four use nats. The last column counts grid points where the action changes.

| Control | Ordinary | Tagged | Flag | Ceiling | Changes |
|---|---:|---:|---:|---:|---:|
| Swarm choice | 0.068623 | 0.099938 | 0.031315 | 0.024671 | 13 of 101 |
| Replication | 0.057280 | 0.079690 | 0.022410 | 0 | 5 of 101 |
| Proof repair | 0.013590 | 0.024381 | 0.010791 | 0 | 0 of 101 |

: Ordinary and tagged repeat information, flag-only information and the optional flag price ceiling in nats, with action changes across 101 copy probabilities. {#tbl:flag-values}

The information columns and ceiling in [Table @tbl:flag-values] use frozen parameter values; the ceiling is the bound in [@prop:copy-flag-price] and [@eq:flag-price-ceiling]. The grid column compares the optimum with and without a free flag at each copy probability. The flag changes the selected action on copy probabilities 0.60–0.72 for swarm choice and 0.08–0.12 for replication; proof repair never changes. Within the tested grid, the flag's information peaks at copy probabilities 0.40, 0.41 and 0.39 in the three controls respectively. At both endpoints the flag is constant, so its conditional information is zero by [@eq:copy-flag-information]. [Figure @fig:panel6] shows the ordinary and flag-only components at the frozen settings.

![At frozen settings, a copy flag disambiguates the repeated positive outcome.](figures/panel-6.png){#fig:panel6 width=94% fig-alt="Information in a copy flag at frozen settings in nats per repeat (ordinary + flag-only = tagged): Swarm flag-only 0.031315 (ordinary 0.068623, tagged 0.099938, ceiling 0.024671); Replication flag-only 0.022410 (ordinary 0.057280, tagged 0.079690, ceiling 0.000000); Proof repair flag-only 0.010791 (ordinary 0.013590, tagged 0.024381, ceiling 0.000000)."}

The comparison in [@ex:copy-flag-choice] makes this ceiling concrete.

::: {#ex:copy-flag-choice .example title="The less expensive repeat wins after disambiguation"}
At the frozen copy probability of 0.63, the swarm choice repeat becomes preferable to fresh sampling when it carries a free flag. The tag recovers 0.031315 nats per repeat, yet the researcher can pay at most 0.024671 nats before the fresh alternative becomes at least as attractive. The difference comes from the advantage of fresh sampling over the ordinary repeat in [@prop:copy-flag-price] and [@eq:flag-price-ceiling].
:::

The probability grid, maximizing actions and ceilings in [Table @tbl:flag-values] are recorded in the tagged-channel evidence (`evidence/extension.json`). These values are conditional on the frozen binary channels and rational costs; they are not estimates of real provenance prices.

## When flag noise changes the action

In swarm choice the perfect tag adds 0.031315 nats per repeat, the 10% error tag adds 0.016736 nats, and the 25% error tag adds 0.005634 nats. The first two favor repeat and the third favors fresh. Replication and proof repair prefer fresh sampling at all seven rates even though their repeat channels benefit from a sufficiently accurate tag. Every case has zero information gain at 50% error and equal gains at reflected rates, agreeing with [@prop:noisy-copy-flag]. The sampled rates bracket a switch in the swarm case. They do not identify its exact location.

## Sensitivity to fresh-source price

The four-multiplier sensitivity grid in [Table @tbl:cost-counts] counts fresh and stop choices at the original, doubled and quadrupled fresh-source cost, with the fresh price ceiling at each frozen copy probability. [Figure @fig:panel5] isolates the original-versus-doubled comparison, and [Figure @fig:sensitivity] displays the full action sequence across copying and price for all three cases.

| Case | Fresh (1x) | Double (2x) | Stop (4x) | Ceiling (nats) |
| --- | ---: | ---: | ---: | ---: |
| Swarm choice | 41 | 10 | 8 | 0.0666 |
| Replication | 93 | 32 | 17 | 0.1782 |
| Proof repair | 101 | 101 | 0 | 0.4361 |

: Counts out of 101 copy probabilities selecting fresh at the original and doubled fresh cost and stop at four times cost, with the fresh price ceiling in nats. {#tbl:cost-counts}

Counts in [Table @tbl:cost-counts] are out of 101 copy probabilities per cost setting. At the original cost, fresh is chosen on 41, 93 and 101 points; doubling the price changes those counts to 10, 32 and 101. At four times the original price, fresh is never optimal for swarm choice or replication, while stopping appears on 8 and 17 points respectively and repeat is chosen at the remaining grid points. Proof repair favors fresh across all 101 copy probabilities even at four times the frozen cost. The ceiling in [@eq:fresh-price-ceiling] equals the gross fresh information minus the positive repeat value, so raising the fresh price shifts the preferred action away from fresh at lower copy probabilities wherever repeat is competitive.

![Each pair shows the number of copy probabilities favoring fresh at its original and doubled price.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="Number of the 101 copy probabilities selecting fresh at original and doubled fresh-source price: Swarm 1x 41; Swarm 2x 10; Replication 1x 93; Replication 2x 32; Proof repair 1x 101; Proof repair 2x 101."}

![Preferred action across 101 repeat copy probabilities and four fresh-source price multipliers for the three frozen decision cases.](figures/sensitivity.png){#fig:sensitivity width=94% fig-alt="Categorical action heatmap over 101 copy probabilities and four fresh-price multipliers for three frozen decision cases. Swarm choice: 0x fresh 65/101 repeat 36 stop 0, 1x fresh 41/101 repeat 60 stop 0, 2x fresh 10/101 repeat 91 stop 0, 4x fresh 0/101 repeat 93 stop 8; Replication: 0x fresh 101/101 repeat 0 stop 0, 1x fresh 93/101 repeat 8 stop 0, 2x fresh 32/101 repeat 69 stop 0, 4x fresh 0/101 repeat 84 stop 17; Proof repair: 0x fresh 101/101 repeat 0 stop 0, 1x fresh 101/101 repeat 0 stop 0, 2x fresh 101/101 repeat 0 stop 0, 4x fresh 101/101 repeat 0 stop 0."}

The grid counts describe deterministic fixture sensitivities with fixed repeat cost and observation channels. They do not estimate real copying frequencies, independent replications or statistical confidence.

## What the evidence supports—and what it does not

The evidence supports several precise statements under the declared finite models and frozen inputs:

- **Arithmetic and conditioning agreement.** The independent calculation reproduces the 37 frozen metrics within $10^{-12}$, the two information formulas agree on all 3,003 copy-grid points to $2.78\times10^{-16}$ nats, and deliberately altered receipts are rejected with the expected failure class.
- **Copy-blind penalties are measurable and decompose.** Ignoring copying can cost both a wrong action and a worse posterior even when the action is fixed; the penalties are positive in two frozen cases and zero when both policies already select fresh.
- **A provenance flag has a bounded information value.** The flag adds nonnegative information, changes the preferred action on a subset of copy probabilities in two cases, and loses information monotonically as symmetric error rises toward one half.
- **The held-out sign reversal is a property of this specified shift.** Source calibration is slightly favorable in exact source enumeration and unfavorable on the 128 held-out shifted worlds, with a paired standard error that excludes zero for this contrast under the paired-world model.
- **Passive targets differ in the expected direction.** The next observation carries at least as much information about the current state as about the earlier state; the gap is positive in five filters and zero in the two static or identity limits.

The evidence does not establish that these parameters describe any real domain, that a supplied receipt was freshly executed, that an unknown observation law would be estimated accurately, or that the results generalize beyond the stated worlds, flag-error model and one-step policies. The exploratory interactions and omission diagnostics in the Discussion are post hoc descriptions of the same synthetic labels; they are not independent replication. Formal identities in Lean and exact enumeration bound the arithmetic, not the empirical adequacy of the model.

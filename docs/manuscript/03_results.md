# Results

## The sign changes when the decoder travels

| Reader | Source, exact | Shifted, exact | Held-out simulation |
|:--|--:|--:|--:|
| Both reports treated as fresh | 0.51794 | 0.51794 | 0.45330 |
| Copy model, flag ignored | 0.45923 | 0.45923 | 0.41744 |
| Original calibration | 0.44522 | 0.52756 | 0.46461 |
| Calibration for the actual environment | 0.44522 | 0.39698 | 0.38300 |

The table reports nats per decision. Marginalizing the flag leaves the first two exact losses unchanged. Source calibration matches the oracle on its own channel. The development sample alone gives a difference of −0.00190 with standard error 0.02154 against ignoring the flag. Exact enumeration establishes the small advantage in that regime. The held-out sample reverses the comparison with an excess of 0.04717 and standard error 0.01829. The transported reader wins in 66 worlds and loses in 62. The losses when it fails outweigh its more frequent small gains.

For the same held-out worlds the mean decision costs were 0.25000 for the transported reader, 0.203125 for the flag-blind reader and 0.19531 for the oracle. The corresponding Brier losses were 0.14902, 0.12955 and 0.11864. Different scoring rules can distinguish different parts of the forecast distribution, even on a shared set of inputs.

The frozen fixtures passed for all ten cases and 37 metrics. The largest absolute deviation was $4.257\times10^{-13}$ for the last posterior in case 06. The ten pre-change local receipt records were also scored with both supported Python interpreters. Nine deliberate receipt corruptions yielded one missing receipt, two incompatible identities, five invalid envelopes and one numerical failure. The wrong but plausible posterior was 0.5 in case 10, with expected value 0.1376811594. It appeared after nine successes in case order and still produced a failing exit status.

The two information formulas agreed across all 3,003 grid points. The maximum absolute difference over the three actions and three sweeps was $2.78\times10^{-16}$ nats. The copy-blind choice was repeat throughout the swarm and replication sweeps, and fresh throughout the proof-repair sweep. The copy-aware choice first ranked fresh highest at grid points 0.600 and 0.073 for swarm and replication, respectively, and preferred fresh across the proof-repair grid.

The copy probability is fixed in each row. Disputes count grid points where the actions differ. The last three columns give optimal loss plus cost, then loss plus cost for the naive action paired with the true or the naive belief.

| Case | Copy | Disputes | Optimal | True belief | Naive belief |
| --- | ---: | ---: | ---: | ---: | ---: |
| Swarm choice | 0.63 | 401 | 0.529687 | 0.536331 | 0.664852 |
| Replication | 0.48 | 928 | 0.550230 | 0.626468 | 0.670419 |
| Proof repair | 0.80 | 0 | 0.301826 | 0.301826 | 0.301826 |

Loss and cost entries use nats. At the frozen settings, the choice and belief penalties were 0.006644 and 0.128521 nats in swarm choice and 0.076238 and 0.043951 nats in replication. The largest combined penalty across each grid was 0.328975, 0.271769 and 0 nats, respectively. Proof repair still exhibited a change in the repeat action's estimated utility. Its copy-blind repeat net value was 0.107904 nats, while its true repeat net value was −0.000410 nats. Both approaches selected fresh, whose posterior channel excludes copying in the simulation.

The counts identify fresh sampling at the original and doubled cost and stopping at four times cost. The final column gives the price ceiling for a fresh sample at the specified copy probability, in nats.

| Case | Fresh | Double | Stop | Ceiling |
| --- | ---: | ---: | ---: | ---: |
| Swarm choice | 41 | 10 | 8 | 0.0666 |
| Replication | 93 | 32 | 17 | 0.1782 |
| Proof repair | 101 | 101 | 0 | 0.4361 |

Counts are out of 101 copy probabilities per cost setting. At four times the original price, fresh was never optimal for swarm choice or replication. Stopping appeared in both cases, with repeat chosen at the remaining grid points. Proof repair favored fresh across all 101 copy probabilities even at four times the frozen cost.

## Which state does the later report identify?

Information about the earlier state fell short of information about the current state in 5 of 7 filters. The largest gap was 0.176181 nats in transit. Both identity transitions produced equal gains within tolerance. Replacing the transition rows by the same distribution reduced the earlier-state gain to zero for every filter.

| Passive control | Earlier state (nats) | Current state (nats) | Gap (nats) |
|---|---:|---:|---:|
| Ensemble music | 0.134819 | 0.226460 | 0.091641 |
| Supply chains | 0.093928 | 0.178763 | 0.084836 |
| Transients | 0.232171 | 0.255640 | 0.023470 |
| Ant labor | 0.064574 | 0.149093 | 0.084519 |
| Causal discovery | 0.048806 | 0.048806 | 0 |
| Transit | 0.104698 | 0.280879 | 0.176181 |
| Precedent | 0.105400 | 0.105400 | 0 |

The gap uses unrounded inputs. In the transit control a negative second observation moved belief in the earlier positive state from 0.702479 to 0.463035. The table averages over both observation outcomes.

![Each pair shows the number of copy probabilities favoring fresh at its original and doubled price.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="copy-grid points. Swarm 1x 41, Swarm 2x 10, Replication 1x 93, Replication 2x 32, Proof repair 1x 101, Proof repair 2x 101."}

## How much a copy flag can be worth

The first three numerical columns give the information in an ordinary repeat, a tagged repeat and the flag alone. The fourth gives the optional flag price ceiling. All four use nats. The last column counts grid points where the action changes.

| Control | Ordinary | Tagged | Flag | Ceiling | Changes |
|---|---:|---:|---:|---:|---:|
| Swarm choice | 0.068623 | 0.099938 | 0.031315 | 0.024671 | 13 of 101 |
| Replication | 0.057280 | 0.079690 | 0.022410 | 0 | 5 of 101 |
| Proof repair | 0.013590 | 0.024381 | 0.010791 | 0 | 0 of 101 |

The information columns and ceiling use frozen parameter values. The grid column compares the optimum with and without a free flag at each copy probability. Within the tested grid, the flag's information peaks at copy probabilities 0.40, 0.41 and 0.39 in the three controls respectively. At both endpoints the flag is constant, so its conditional information is zero by [@eq:copy-flag-information].

::: {#ex:copy-flag-choice .example title="The less expensive repeat wins after disambiguation"}
At the frozen copy probability of 0.63, the swarm choice repeat becomes preferable to fresh sampling when it carries a free flag. The tag recovers 0.031315 nats per repeat, yet the researcher can pay at most 0.024671 nats before the fresh alternative becomes at least as attractive. The difference comes from the advantage of fresh sampling over the ordinary repeat in [@prop:copy-flag-price].
:::

The probability grid, maximizing actions and ceilings are recorded in the tagged-channel evidence (`evidence/extension.json`).

![At frozen settings, a copy flag disambiguates the repeated positive outcome.](figures/panel-6.png){#fig:panel6 width=94% fig-alt="nats per repeat. Swarm 0.031315, Replication 0.02241, Proof repair 0.010791."}

## When flag noise changes the action

In swarm choice the perfect tag adds 0.031315 nats per repeat, the 10% error tag adds 0.016736 nats, and the 25% error tag adds 0.005634 nats. The first two favor repeat and the third favors fresh. Replication and proof repair prefer fresh sampling at all seven rates even though their repeat channels benefit from a sufficiently accurate tag. Every case has zero information gain at 50% error and equal gains at reflected rates, agreeing with [@prop:noisy-copy-flag]. The sampled rates bracket a switch in the swarm case. They do not identify its exact location.

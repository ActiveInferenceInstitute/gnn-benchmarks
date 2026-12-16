# Transporting provenance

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

The exact reversal has a practical diagnostic. If the marginal distribution of report pairs stays stable, a check restricted to those pairs cannot detect this shift. A site needs a second observation of whether a repeat really was copied. Informative absence belongs in that check. A missing flag can itself distinguish states even though its text gives no instruction.

An empirical test would take a permissioned archive of duplicate reports with independently adjudicated origin and outcome. Split by institution and time, holding out entire institutions. Estimate flag availability and confusion by state and origin on the training institutions. Freeze all readers before opening the holdout. Report a paired logarithmic score, decision loss and calibration by missingness stratum, with uncertainty clustered by originating record. Compare the transported reader with the observer discarding the tag. If these differ only in copied records, stratification can expose that dependence. The oracle in the table remains a theoretical reference until the shifted parameters can be estimated from separate data.

## Small independent check

For opposite reports the copy component is zero. Ignoring the flag, the two state likelihoods both equal 0.8 × 0.2 × 0.35. The posterior is therefore the prior, 0.4. Enumerate both states, both reports and three flag values to reproduce the exact scores. For the separate ten-application check, run python3.15 scripts/independent_v2.py .. from a complete sibling restoration. It checks selected small quantities only. No producer module or shared numerical implementation is imported.

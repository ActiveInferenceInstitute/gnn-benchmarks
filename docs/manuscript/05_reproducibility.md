# Reproducibility and provenance

## Held-out comparison and figure map

The preassigned contrast in [@fig:panel7] subtracts the mean for `ignore_flag` from the mean for `transported` within matched worlds. The endpoints measure nats per decision, lower values are preferred, and the paired difference is positive when the transported reader has higher loss. The ordered ledgers retain ties and the scores of the alternative policies. Apparent differences across the opening plates, the copy-sweep figures and this held-out comparison reflect different environments, units or outcome definitions rather than interchangeable estimates. [Figure @fig:panel7] appears in the Results section with the other primary displays; [@fig:panel1]–[@fig:panel4] are the frontmatter plates, and [@fig:panel5], [@fig:panel6], [@fig:sensitivity], [@fig:filter-gap] and [@fig:protocol] complete the in-text evidence displays.

## Evidence and proof scope

Use Python 3.14 or 3.15 from the repository root. Run `sh run.sh quick` for receipt integrity and two world replays. Run `sh run.sh evidence` to evaluate both transport environments, the earlier controls, the copy sweeps, the cost grid, the passive filters, the report market and the integration checks. The independent examples and proposed field checks are documented in `docs/generative.md`. Paired contrasts and their denominators are stored in `evidence/generative.json`. Join the two trial files on phase and seed. Each scenario defines a controlled population. The results cannot estimate variability across choices of simulator.

The versioned GNN reader [@gnnsoftware], ontology export [@ontologyvfive] and finite-law routines [@fepsoftware] are authenticated locally. Here the imported tools check the shared infrastructure. The experimental object is an audit process or observation channel rather than an application graph. The Lean module `formal/Domain.lean` states the assumptions of the mathematical results; its proofs cover the stated identities and implications, and `formal/PairedRisk.lean` and `formal/ReportMarket.lean` cover paired risk and priced postprocessed reports. Simulation accuracy, implementation fidelity and correspondence with observations require separate checks.

The separate comparison of experiments [@blackwell1953] prices a degraded report for logarithmic prediction. Its units are nats. Policy rankings under other losses require their own evaluation. The companion guide gives derivations and separate proofs. The implementation of each control remains in this repository. A local rendering environment and the separate proof environment are required only for those additional checks.

## Evidence file map and generators

[Table @tbl:evidence] maps the frozen evidence files to their generators, commands and principal uses in the manuscript. Every generator reads declared inputs and writes deterministic JSON or JSONL; the rendering wrapper runs `git diff --exit-code -- evidence data docs/manuscript` after regeneration and refuses to publish a discrepant record.

| Evidence file | Generator or command | Principal use |
|:--|:--|:--|
| `evidence/pilot.json` | `python3.15 scripts/paper_data.py`; also run by `sh run.sh evidence` | Frozen controls, negative controls, copy sweeps, plates and penalty tables |
| `evidence/robustness.json` | `sh run.sh robustness` or `python3.15 scripts/robustness.py` | Four fresh-price multipliers, action counts, [@fig:panel5] and [@fig:sensitivity] |
| `evidence/extension.json` | `python3.15 scripts/extension.py` | Tagged repeat information, price ceilings, [@fig:panel6] |
| `evidence/domain-check.json` | `python3.15 scripts/domain_check.py` | Known symmetric flag error across seven flip rates |
| `evidence/model-study.json` | `sh run.sh model` or `python3.15 scripts/model_study.py` | Earlier versus current state information, [@fig:filter-gap] |
| `evidence/generative.json`, `evidence/trials.jsonl`, `evidence/evaluator.jsonl` | `python3.15 -m gnn_research.simulation` (with `--record` to replace after review) | Held-out transport readers, paired contrast and [@fig:panel7] |
| `evidence/integration.json` | `python3.15 -I -S scripts/integration.py` | GNN integration checks (when integration inputs are present) |
| `evidence/report-market.json` | `python3.15 -I -S scripts/report_market.py` | Priced report and decoder comparison |
| `evidence/public-summary.json`, `evidence/public-audit.json` | `python3.15 scripts/independent_public.py ..` | Twenty-study paired audit, ties, posteriors and corruption classes |
| `evidence/inference.json`, `evidence/validation-summary.json` | Paired inference and validation paths described in `docs/paired.md` and `docs/validation.md` | Arm order, predictive summaries and validation digests |

: Evidence file map from frozen records to generators, commands and manuscript uses. {#tbl:evidence}

## Posterior replay

The paired inference record (`evidence/inference.json`) preserves the arm order, phase counts, predictive probabilities and seed-level shift summaries. The shared implementation uses the Python standard library. The distribution includes separately audited JAX and RxInfer runs, together with their software versions and numerical tolerances. The split posterior summaries include identified and unidentified conditional cases: an all-tie setting leaves the conditional win probability at its prior mass rather than supplying a point estimate.

## Reproducing the independent comparison

The validation summary records the study identifiers and content digests of the underlying ledgers. Run `python3.15 -B scripts/independent_v3.py ..` from this repository after restoring all twelve siblings to check the signed gains, shifts, tie counts, action changes and posterior summaries without importing the study implementations. Run `python3.15 -B paired.py ..` for the paired receipt audit described in `docs/paired.md`, and `python3.15 scripts/independent_public.py ..` for the public protocol audit. The evidence archive includes the source of each validator. These checks bind inspected bytes and recompute arithmetic on recorded endpoints; they do not authenticate producer execution or replay every unrounded effect.

## Public protocol and evidence

Access the [public repository](https://github.com/ActiveInferenceInstitute/gnn-benchmarks). The paper uses simulated observations. The original controls, independent validation and prospective replication have different draw records and must be analyzed separately. Results include ties and adverse comparisons. The DOI on the cover identifies this preprint. The public repository retains a dated copy of the original reservation.

The registration index links the twenty protocols to their public commits. Use the independent public checker in the benchmark repository to recompute the summaries from the domain ledgers. Keep recovery differences in their original units and use the common seed order when computing uncertainty. The registration commit precedes the first draw; Git ancestry supports ordering claims but does not by itself prove wall-clock timing or prove that no investigator saw a label earlier [@nosek2018].

## Sensitivity analysis, figures and source access

Use [the versioned source](https://github.com/ActiveInferenceInstitute/gnn-benchmarks/tree/v2026.12.23) to reproduce the figures. The `exploratory` directory records the additional analysis, and `exploratory/README.md` describes its role. Regenerate the figures and the graphical abstract deterministically with the pinned renderer environment:

```sh
export TEMPLATE_ROOT=/path/to/pinned/template
"$TEMPLATE_ROOT/.venv/bin/python" scripts/illustrate.py
python3.15 scripts/number_equations.py --check
```

Registry entries in `docs/manuscript/figures/figure_registry.json` bind each image file to its label, caption, generator and alternative text; all plotted values are read from the evidence JSON by `scripts/illustrate.py`. The [formal checks](https://github.com/ActiveInferenceInstitute/gnn-research/tree/v2026.12.23.1/formal/recovery-check) separate calculations on recorded scores from conditional statements proved in Lean. The earlier experiments retain their own labels, protocols and numerical checks. The manuscript build requires the pinned Template tree and can be exercised from a clean revision with `sh run.sh paper` once `TEMPLATE_ROOT` and `PYTHON` are set as described in `docs/manuscript/README.md`.

## Authorship and AI assistance

Daniel Ari Friedman is the named author. Codex and Sol assisted with code, numerical analysis, formalization, literature review, figures and writing. This is a preprint. The computational checks do not constitute independent peer review, and no result in this revision has been externally replicated or validated on field data.

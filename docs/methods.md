# Methods and report reference

## Scope and frozen inputs

The evaluator compares v1 synthetic outputs with an independent calculation using the shared declared inputs in [cases.json](../cases.json). That file binds each repository and case ID to the exact SHA-256 of its frozen GNN source and a checked-in output fixture. Absolute numerical tolerance is 10⁻¹² on each metric individually. The evaluator preserves the case names, digest bindings and scalar metric sets.

Cases 01–03 use a static binary state with a prior conditioned on a positive first report. The repeat action can copy that report. The likelihood mixes a positive copy with live positive, negative and missing reports. Copy probability and live missingness are state independent. The evaluator forms a rational joint table for each repeat and fresh action, sums the mutual information using natural logarithms and subtracts each action's sampling cost. An entropy-based implementation separately computes information gain as outcome entropy minus expected outcome entropy conditional on the state. Stop has zero net value. Decision outputs use nats.

Cases 04–10 use one passive transition. The evaluator sums four exact rational hidden state path masses for a positive observation, one transition and a negative observation. It reports the first posterior, one-step prediction, last posterior and sequence probability in probability units. Conditioning on a zero-mass observation is undefined and the internal calculator returns null for that conditional result. A sequence probability of zero remains zero. The frozen v1 cases have finite values, and their receipt format requires finite numbers.

## Evaluation and provenance

| Command options | Report mode | Compared external input | Source of case-level receipt digest |
| --- | --- | --- | --- |
| None | fixtures | None | Null |
| --siblings | checkout | Git-bound source and checked-in example | Raw tests/expected.json bytes |
| --receipts | receipts | Supplied file per repository | Raw NAME.json bytes |
| --siblings and --receipts | checkout_and_receipts | Both external input sets | Raw NAME.json bytes |

All modes check fixtures. Cases use ascending case-ID order, and the process exits with code 1 when any required comparison is incomplete or fails. Use --report PATH for the full gnn-benchmarks/evaluation-v1 JSON report, or --report - for JSON on stdout with the text summary on stderr. The legacy fixture-only command prints the count on stdout.

The report records the evaluator version, available Git revision and dirty state, observation time in UTC, mode and frozen tolerance. Every case row carries repository, case, source_sha256, expected_identity, observed_identity, checkout_revision, checkout_dirty and receipt_sha256. The observed identity and main metric table come from the supplied receipt if requested, otherwise from the checked-in checkout example if requested, otherwise from the fixture. The metrics record expected and observed numeric values, absolute deviation and tolerance. Unavailable or invalid numeric values have null report entries. Each input layer has its own result, and the first failed layer in fixture, checkout, receipt order sets the case status and reason. A missing file or unparseable receipt still leaves a row with the expected identity and values.

The checkout comparison validates the on-disk source SHA-256, compares source and example bytes with the recorded Git revision, and reports the dirty flag separately. A dirty tree can contain the same committed reference files. For provenance that requires a wholly unchanged checkout, require the dirty flags to be false. Supplied files use exact raw-byte hashes, so changing whitespace changes the digest. UTF-8 decoding, duplicate-key rejection and finite binary64 validation occur before acceptance. Extra files in the receipt directory have no effect, and all ten named files are required. The v1 envelope has six required keys. The [schema](../schemas/reference-v1.schema.json) describes structure and the evaluator enforces the per-case pairings and value checks.

| Outcome | Meaning | Example reason |
| --- | --- | --- |
| success | All requested checks passed for the case | Null |
| missing | A required input file was absent | receipt: envelope file is missing |
| incompatible | An identity or checked file differs | receipt: identity mismatch: source_sha256 |
| invalid | An input could not be parsed or scored | receipt: duplicate JSON key 'case' |
| numerical_failure | A valid expected metric differs beyond tolerance | receipt: absolute deviation exceeds tolerance: last_posterior |

The result records receipt agreement and input provenance observations only. A caller can supply checked-in bytes to receipt mode, so a separate producer record is needed to attest to execution freshness. No domain module is imported or executed by the benchmark.

## Copy sensitivity and log-loss replay

Run python3 scripts/paper_data.py to regenerate [evidence/pilot.json](../evidence/pilot.json). The script recomputes 1,001 points from copy probability zero to one for each decision case. At each grid point it compares the direct and entropy-based information formulas, selects the optimal and copy-blind actions, and computes three expected objectives under the true environment. These are the optimal action with its true posterior, the copy-blind action with its true posterior, and that same action with the copy-blind posterior. The objective adds explicit sampling cost to expected negative log posterior mass on the latent state. Differences between adjacent objectives give the choice and belief penalties respectively. This calculation is exact over the enumerated outcomes up to floating-point operations and makes no stochastic draws.

The controls cover shared synthetic inputs and two narrow generative structures. The copy sweep is anchored to fixed priors, sensing costs and a known one-step model. Absolute errors indicate arithmetic compatibility within those constraints. External replication, scientific validity, and whether a reported receipt was generated afresh need separate evidence.

## Passive controls with two inference targets

Run `python3.15 scripts/model_study.py`. The forward reference computes the current latent belief for a positive then negative sequence. The backward analysis changes the target to the earlier state and integrates over both possible second observations. It leaves the receipt definition unchanged. Compare the direct and retrospective gains in `evidence/model-study.json` using the conditional law after the first positive observation.

When entering the positive state is just as likely as staying in it, the later reading cannot teach us about the earlier hidden state. With an identity transition the two labels denote the same random variable. These limiting cases catch index reversals that can survive an otherwise plausible posterior. The tests also enumerate all eight state and second-emission combinations. No domain simulator is imported.

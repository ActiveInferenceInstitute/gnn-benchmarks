# Independent audit of paired GNN receipts

Run from the benchmark checkout using Python 3.14 or newer.

```sh
python3.15 -B paired.py ../
PYTHONPATH=. python3.15 -B -m unittest discover -s tests -p test_paired.py
```

The positional argument is the directory that contains the sibling domain repositories. The audit uses this project's [registry](../registry-v2.json) and requires the 20 registered primary and second study receipts. A complete comparison writes one JSON report to stdout. An audit failure exits with status 2 and identifies the first failing study on stderr.

The evaluator reads, hashes, and checks the identity of each domain stamp, study binding, GNN model, parsed model record, operator source, settings, and vendored study engine. It checks the GNN edges and the four declared variable roles, including the observation-only route into decisions. The static `SPEC` data is read from the operator AST without importing or executing the study. This checks both arm labels and their declared direction against the bound source. The evaluator reconstructs the plan fingerprint and checks each receipt, phase row checksum, exact seed roster, finite endpoint values, and paired arm set. The receipt checksum in the report identifies the audited bytes.

Each paired phase contributes the mean proposal-minus-baseline score difference, its sample standard error, direction-aware favorable and adverse counts, ties, and the two arm means. The evaluator checks these against the reported summary. The recovery section separately recomputes means, the signed difference and its standard error, and positive, negative and tied counts in the recovery metric's own units. The report carries the study's recovery definition. It does not infer a favorable recovery direction from the direction of the primary score. The action change count compares within-world action digests. Identical action digests within a world must have identical outcomes.

## Comparator budgets and interpretation

Every pair shares the same seed, input fingerprint, condition parameters and number of arm calls in the supplied record. This is a check of matched allocations and declared parameters. Study mechanisms can change realized spending or information access. The legal retrieval pair declares a shared reading cap, the telescope pair a shared exposure cap and per-exposure price, and the procedural proof repair pair a shared work allowance with explicit action charges. The supply timing arms can each purchase at most one report at a shared price, while one may decline it. The replication audit evaluates the value of access to a paid audit and the ant-route study makes fresh route reports part of its mechanism. For these comparisons, realized resource equality cannot be inferred from the common settings or from action hashes.

Plan and row digests detect inconsistent or stale artifacts. This audit recalculates arithmetic on the recorded paired endpoints. It does not replay simulators, prove that a world was correctly scored, measure actual spending, authenticate an author, or provide a signature against coordinated rewriting of a receipt and its checksums. Read individual results in their own units and scope. This suite does not aggregate unrelated outcomes into a global performance estimate.

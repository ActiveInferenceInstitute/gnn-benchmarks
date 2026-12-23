# Independent checks for generative models under changing observation laws

[Read the paper](paper/gnn-benchmarks.pdf) · [Manuscript source](docs/manuscript/) · [Reproduce the work](docs/release.md) · [Evidence](evidence/) · [Contribute](docs/HANDOFF.md) · [Source on main](https://github.com/ActiveInferenceInstitute/gnn-benchmarks/tree/main)

Daniel Ari Friedman · Active Inference Institute · [daniel@activeinference.institute](mailto:daniel@activeinference.institute)

**Preprint** · [DOI 10.5281/zenodo.25580284](https://doi.org/10.5281/zenodo.25580284) · [Concept DOI 10.5281/zenodo.25247819](https://doi.org/10.5281/zenodo.25247819) · [Source release v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-benchmarks/tree/v2026.12.23) · [Zenodo record 25580284](https://zenodo.org/records/25580284) · [alphaXiv AI Track discussion](https://www.alphaxiv.org/abs/2612.independent-checks-generative-models-observation-laws) · [Exploratory analysis](exploratory/) · [Offline HTML](paper/gnn-benchmarks.html)

For software citations, use the [GNN release index](https://github.com/ActiveInferenceInstitute/.github/blob/main/standards/gnn-releases.md) and the [core archive](https://doi.org/10.5281/zenodo.25306355). For an exact replay, follow the original engine revisions recorded with each result. The calendar date groups releases and does not override those pins.

The benchmark reconstructs scores and checks the evidence behind twenty [domain studies](https://github.com/ActiveInferenceInstitute/gnn-research). Each study defines its own observation rules and units. The independent calculations help detect errors in pairing, scoring and aggregation. Agreement on synthetic worlds cannot establish how well a model describes a real population.

[Study registry](registry-v2.json) · [Paired methods](docs/paired.md) · [Report fields](docs/methods.md)

## Run the offline checks

Use Python 3.14 or 3.15, Git and a POSIX shell. Run the commands from the repository root. Only execute trusted local study components.

```sh
export PYTHON=python3.15
sh run.sh quick
sh run.sh check
PYTHON=python3.14 sh run.sh check
```

## Reconstruct the registered results

Keep full sibling clones of all twelve repositories. Run `python3.15 scripts/independent_public.py ..` to reproduce the [audit](evidence/public-audit.json) without importing the study implementations. It checks the registration ancestry, settings, label separation, paired scores, intervention contrasts, posterior summaries and exact smoothing probes. Run `sh run.sh round verify --all` in each domain for a separate replay of the actions and raw scores. [Reader qualification](interop/) compares three snapshots of the upstream notation tools.

## Audit the earlier studies

```sh
python3.15 benchmark.py
python3.15 paired.py ..
python3.15 scripts/independent_v2.py ..
```

The first command evaluates local fixtures. The other commands use the sibling domain repositories. To score separately produced receipts, supply a fresh output path and explicit inputs.

```sh
python3.15 benchmark.py --siblings /path/to/repos --receipts /path/to/receipts --report /path/to/report.json
```

The [validation summary](evidence/validation-summary.json) covers the previous validation round. Checking the original internal registration commits also requires the original archive. The public baseline preserves the published files independently of that private history.

## Earlier controls and reproduction notes

[Study protocol](docs/generative.md) · [Shared methodology](vendor/gnn_research/METHODS.md) · [Claims](docs/claims.md) · [Build the paper](docs/manuscript/README.md) · [License](LICENSE)

The original controls retain their historical model names and file identifiers. The new study protocols use separate records. The [developer guide](docs/README.md) covers the original fixtures.

### Model analysis

How much can the next observation teach us about the earlier hidden state?

Information about the earlier state fell short of information about the current state in 5 of 7 filters. The largest gap was 0.176181 nats in transit. Both gains condition on an initial positive observation under the frozen binary channels.

Run `python3.15 scripts/model_study.py` and inspect the [retrospective filters](evidence/model-study.json). [Tests](tests/test_model_study.py) verify the complete path sum and both transition limits.

### Follow-up analysis

How does the price of fresh evidence change the preferred action as repeat copying rises?

Doubling fresh-source cost changed fresh choices from 41 to 10 in swarm, 93 to 32 in replication and 101 to 101 in proof repair across 101 copy probabilities per case. Grid counts are deterministic fixture sensitivities with fixed repeat cost and observation channels.

Regenerate just this [analysis](evidence/robustness.json) with `sh run.sh robustness`. The [calculation](scripts/robustness.py) and [tests](tests/test_robustness.py) accompany the results. Run `sh run.sh evidence` for both the original pilot and the follow-up. Use `git diff --exit-code -- evidence` to check the regenerated records.

Reproduce the model comparison with `sh run.sh model`. Use `sh run.sh robustness` for sensitivity analysis. The [extension](evidence/extension.json), [integration checks](evidence/integration.json) and [assumption checks](evidence/domain-check.json) record different parts of the audit. Read the [public baseline and citation notes](docs/release.md) before interpreting them.

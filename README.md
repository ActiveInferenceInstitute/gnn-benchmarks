# Independent checks for generative models under changing observation laws

**gnn-benchmarks** · 10.5281/zenodo.25247820 (reserved) · daniel@activeinference.institute

[Manuscript source](docs/manuscript/) · [Reproduction](docs/release.md) · [Evidence](evidence/) · [Methods hub](https://github.com/ActiveInferenceInstitute/gnn-research)

This public baseline preserves the earlier synthetic experiments. Use `PYTHON=python3.15 sh run.sh check` from this directory. The same checks support Python 3.14. Numerical replay and full Lean verification have separate dependency requirements.

## Historical results and design notes

Earlier names and branch identifiers describe the original controls. Current work uses [main](https://github.com/ActiveInferenceInstitute/gnn-benchmarks) and the [contribution guide](docs/HANDOFF.md).


## Independent validation

Edition 9 retains the earlier studies and adds independent generation and evaluation. The [summary](evidence/validation-summary.json) lists every new estimate and the source ledgers. Each stress observation shares a random label with its mechanism observation. All evidence is synthetic. The PDF identifiers remain reserved and unpublished.

From a complete restore, run `python3.15 scripts/independent_v3.py ..` to recompute all validation summaries.


## Inference edition

[Posterior and shift estimates](evidence/inference.json) · [Shared method](vendor/gnn_research/METHODS.md)

The paired model estimates win, tie and loss probabilities and jointly reweights score and recovery. Mechanism and stress share random seeds. The separate inference distribution contains JAX and RxInfer adapters, retained receipts and audits. The reference replay remains independent of either numerical runtime.

## Domain edition

[Registry](registry-v2.json) · [Paired methods](docs/paired.md) · [Manuscript](docs/manuscript/README.md)

Run `PYTHON=python3.15 sh run.sh check`. The v1 registry and prompts are preserved for historical receipt verification.

Run `python3.15 paired.py ..` and `python3.15 scripts/independent_v2.py ..` against the complete peer directory. Standalone tests require no siblings.

## Earlier controls and provenance

The following historical descriptions retain initial study identifiers and proposals. No publication or remote deployment is implied.

Independent GNN research benchmarks

## Generative edition

Read the [study protocol](docs/generative.md) and [shared methods](vendor/gnn_research/METHODS.md). Run `sh run.sh quick` for a local integrity check and two replays. Use `sh run.sh evidence` for the full experiment and tests on Python 3.14 or 3.15. The independent study, reserved DOI and synthetic evidence are unpublished. The earlier controls below remain available.


Check numerical receipts for the ten research projects. The first three controls enumerate a joint probability table for mutual information. Seven passive hidden Markov controls enumerate exact rational path masses. The frozen names, inputs, source digests and fixtures are in [cases.json](cases.json).

Run the offline gate with Python 3.14 or later.

~~~sh
PYTHON=python3.14 sh run.sh
python3 benchmark.py
~~~

To score independently produced receipts, supply a directory with files named by repository, such as gnn-swarm-choice.json. Add the parent directory of the Git checkouts to bind committed sources and examples as well.

~~~sh
python3 benchmark.py --siblings /path/to/repos \
  --receipts /path/to/receipts --report /path/to/report.json
~~~

Use only --receipts to score supplied files without sibling checkouts. Use only --siblings to verify committed examples. The fixture-only command is an offline control. The evaluator reads data and Git metadata. Reports record the comparison mode, all case outcomes and the exact bytes of any supplied receipt.

[Methods and report fields](docs/methods.md) · [Receipt schema](schemas/reference-v1.schema.json) · [Codex handoff](docs/HANDOFF.md) · Program standards

## Model analysis

How much can the next observation teach us about the earlier hidden state?

Information about the earlier state fell short of information about the current state in 5 of 7 filters. The largest gap was 0.176181 nats in transit. Both gains condition on an initial positive observation under the frozen binary channels.

Run `python3.15 scripts/model_study.py` and inspect the [retrospective filters](evidence/model-study.json). [Tests](tests/test_model_study.py) verify the complete path sum and both transition limits.

## Follow-up analysis

How does the price of fresh evidence change the preferred action as repeat copying rises?

Doubling fresh-source cost changed fresh choices from 41 to 10 in swarm, 93 to 32 in replication and 101 to 101 in proof repair across 101 copy probabilities per case. Grid counts are deterministic fixture sensitivities with fixed repeat cost and observation channels.

Regenerate just this [analysis](evidence/robustness.json) with `sh run.sh robustness`. The [calculation](scripts/robustness.py) and [tests](tests/test_robustness.py) accompany the results. Run `sh run.sh evidence` for both the original pilot and the follow-up. Use `git diff --exit-code -- evidence` to check the regenerated records.

## Independent research edition

**Independent numerical controls for copied evidence and passive filtering**

All ten frozen controls agree within tolerance, and ignoring copying raises expected log loss plus cost in two of the three frozen decision cases. The results concern shared synthetic inputs, a static one-step decision model and two-observation passive filters.

[Methods](docs/methods.md) · [Read or build the manuscript](docs/manuscript/README.md) · [Measured inputs](evidence/pilot.json) · [Future deposit](docs/release.md)

```sh
mkdir -p output
sh run.sh check
sh run.sh evaluate --report output/fixture-checks.json
sh run.sh evidence
# After setting up the pinned renderer
sh run.sh paper
```

This is a local draft. Organization links to planned projects describe destinations. No sibling checkout is required for the local study.

## Publication review

[Manuscript source and build](docs/manuscript/README.md) · [Model experiment](scripts/model_study.py) · [Detailed results](evidence/model-study.json)

How much can the next observation teach us about the earlier hidden state?

Information about the earlier state fell short of information about the current state in 5 of 7 filters. The largest gap was 0.176181 nats in transit. Both gains condition on an initial positive observation under the frozen binary channels.

Regenerate the model analysis with `sh run.sh model`. Run `sh run.sh evidence` to rebuild the study records and `sh run.sh check` for the independent checks. Both reading editions use the same numbered displays. See [release notes](docs/release.md) before citing this unreleased draft.

## Publication edition and independent checks

The additional experiment is **Information in a copy flag**. [Read the claim register](docs/claims.md) alongside the [machine-readable measurements](evidence/extension.json). The sixth figure displays this comparison. Use the following commands from the repository root with Python 3.14 or 3.15.

```sh
python3 scripts/extension.py
python3 -I -S scripts/integration.py
PYTHON=python3 sh run.sh check
```

[Integration evidence](evidence/integration.json) is derived from the [locked extracts](integration/sources.json). The included sources and licenses permit the numerical checks without a network connection. The original v1 measurements continue to use their frozen reader. The publication checks apply a separate, explicit annotation overlay. Unmapped local roles stay visible. The program’s separate Lean package documents the exact statements, dependency setup and proof audit.

Equations use stable labels, and the renderer assigns numbers to labeled definitions, propositions and examples. Refer to their labels in prose. The PDF and portable HTML are checked together before delivery. All images originate from the study's drawing code on white canvases.

### Rebuilding the validated renderer

Use a dedicated checkout of docxology/template at `12312ca8697d00a375b902d3e7a8867c4e3e3781`. Before running the render commands, apply `scripts/validation.patch` from this repository with `git apply --index` in that checkout and commit the staged changes locally. The paper builder checks for source tree `a926c272c2ecc1e93a66f886ad8de2033c505ce7`. The patch adds exact numbered-block lookup and retains the sign of typographical minus characters during evidence checks. This copy is sufficient regardless of upstream acceptance. Never apply this patch to the study itself.

## Domain assumptions and independent checks

Run `python3 scripts/domain_check.py` to regenerate [the domain study](evidence/domain-check.json). Read [the proof notes](formal/README.md) with [the claim register](docs/claims.md). Run `sh run.sh evidence` to recompute the full set of reports, run the tests and compare the working tree with the stored evidence using `git diff --exit-code -- evidence`.

Run `python3 -I -S scripts/report_market.py` to compare a final observation with a corrupted copy. The [finite comparisons](evidence/report-market.json) give exact decision errors and witnesses for the channel comparison. Logarithmic losses use floating point. See the manuscript for the assumptions that separate this exercise from the main comparison.

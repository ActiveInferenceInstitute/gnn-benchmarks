# Developer guide

[Project entry](../README.md) · [Methods](methods.md) · [Codex handoff](HANDOFF.md) · [Working agreement](../AGENTS.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md)

The offline gate is standard-library Python 3.12 or later. Run sh run.sh, with PYTHON=python3.12 or PYTHON=python3.13 to select a runtime. Tests exercise all ten isolated receipts, the frozen fixture mode, checkout binding, malformed inputs, the independent entropy calculation and impossible conditioning events. Local Git is used for the checkout-binding test. No credentials, network or sibling clones are required.

The [manuscript](manuscript/01_introduction.md) documents the setup and synthetic results. To reproduce the [paper evidence](../evidence/pilot.json), run python3 scripts/paper_data.py from the root. To evaluate a separate set of receipts, review the mode and fields in the [report reference](methods.md#evaluation-and-provenance).

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)

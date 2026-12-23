# Developer guide

[Project entry](../README.md) · [Methods](methods.md) · [Contribute](HANDOFF.md) · [Working agreement](../AGENTS.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md)

Run the offline checks from the root with `PYTHON=python3.15 sh run.sh check` and `PYTHON=python3.14 sh run.sh check`. Git and a POSIX shell are required. The reference path works from this checkout alone. See [the paper](../paper/gnn-benchmarks.pdf) and [the build guide](manuscript/README.md) for the separate rendering prerequisites. Local tests cover malformed inputs, checkout binding and impossible conditioning events. Use a separate audit with sibling checkouts for cross-repository claims.

The [manuscript](manuscript/01_introduction.md) documents the setup and synthetic results. To reproduce the [paper evidence](../evidence/pilot.json), run python3.15 scripts/paper_data.py from the root. To evaluate a separate set of receipts, review the mode and fields in the [report reference](methods.md#evaluation-and-provenance).

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)

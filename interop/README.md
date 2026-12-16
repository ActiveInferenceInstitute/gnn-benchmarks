# Reader, vocabulary and sensing qualification

[The receipt](qualified.json) compares three source snapshots of [Generalized Notation Notation](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation), the [Active Inference Ontology](https://github.com/ActiveInferenceInstitute/Active_Inference_Ontology) and [FEP Formal](https://github.com/ActiveInferenceInstitute/fep_formal). This optional live check runs separately from portable evidence verification.

Run from the benchmark repository using a Python 3.14 interpreter with the versions of NumPy, jsonschema and the GNN reader environment recorded for this edition. Point the command at a local directory containing the three named Git repositories and their pinned commits.

```sh
python3.14 -I -B interop/check.py --repos .. --public /path/to/ActiveInferenceInstitute/Public --check
```

The default study directory is `Domain-Repositories` under the edition root. Use `--repos /path/to/repositories` to select another directory containing the ten domain repositories and the `gnn-research` registry. The command uses local Git archives in temporary directories. Each reader runs in a separate process. The checker verifies imported module paths and the stored receipt, including runtime versions and floating-point residuals. Omit `--check` to inspect a separate run on a different platform. Each numerical run independently requires absolute errors below one trillionth. No network connection or credential is needed.

## Model records and vocabulary

The reference records retain the installed reader at `65363ced`. Archived source imports have no installed VCS identity. The checker validates that distinction and compares the entire JSON representation after substituting only the reader identity. The receipt records all three archived revisions separately, including [the new reader](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/tree/736e74491ccecaa41101e4b117582be36122f09c). Each must reproduce every historical record and yield the same ontology and sensing results. The graph declarations establish role names, permitted edges and typed model structure. They do not verify the bodies of the study operators.

The ontology snapshot at `4891a211` regenerates the v5 export and vocabulary bridge from the source and the reviewed labels. A deliberately altered count must fail the cross-document contract. The bridge bytes match the earlier ontology pin carried by the readers. HiddenState, Observation and Action resolve to canonical identifiers in each study. The remaining 20 Outcome annotations have status `not_declared`. The canonical ontology contains a term called Outcome with identifier `term-outcome`, but this term describes an observation of a generative process. The studies use the fourth role for an evaluator score. A lexical match alone would not justify assigning the term to this role. The bridge separately records unresolved labels in the broader declared vocabulary.

## Value of one binary report

Consider two equally likely states, two permissible actions and a symmetric binary report correct with probability $a$. The terminal state is the pair of hidden state and chosen action, with deterministic transition and identity emission. Each of the four terminal preference logits equals the negative of the corresponding loss. Normalizing them adds the same log partition constant to the fixed and contingent preference costs. Their difference therefore recovers the reduction in expected loss.

For each signed integer loss table with entries from −2 through 2, the checker tests accuracies 4/8 through 8/8. It computes the costs of all four deterministic decision rules by rational arithmetic. For action gaps $g_0$ and $g_1$ defined as action one loss minus action zero loss within each state, the predicted saving is

$$
\frac{1}{4}\max\{0,(2a-1)|g_1-g_0|-|g_1+g_0|\}.
$$

This is the gap formula in [BinaryObservation.lean](https://github.com/ActiveInferenceInstitute/fep_formal/blob/be32b8e6daf0eeed1972381a26e863d8ae6eb629/specs/mathematical-foundations/BinaryObservation.lean). The check also calls that revision's companion Python enumerator. Lean compilation is a separate verification step.

The GNN preference gain matches the saving. The terminal expected free energy gain subtracts the mutual information between the state and the initial report because the terminal observation reveals the entire state for each fixed action. This relationship depends on the chosen terminal mapping. General multi-step studies have different utilities and information constraints. Neither numerical agreement nor the binary theorem licenses an inference about their empirical performance.

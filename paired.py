"""Audit compiled paired-study receipts without importing any domain runtime."""

import argparse
import ast
import hashlib
import json
import math
import re
import sys
from pathlib import Path

PHASES = ("development", "mechanism", "stress")
KEYS = ("primary", "second")
ENDPOINTS = ("score", "recovery")
ROLES = ("HiddenState", "Observation", "Action", "Outcome")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def object_from_pairs(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


def reject_constant(value):
    raise ValueError(f"nonfinite JSON constant {value}")


def decode_json(data):
    return json.loads(data, object_pairs_hook=object_from_pairs, parse_constant=reject_constant)


def read_json(path):
    return decode_json(path.read_bytes())


def encode(value):
    return (json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                       separators=(",", ":")) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(value):
    return digest(encode(value))


def hex_digest(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value) is not None


def numeric(value):
    return type(value) in (int, float) and math.isfinite(value)


def decode_spec(node):
    # AST inspection binds arm semantics and the recovery description to source.
    # Separate the static data from executable imports and module-level calls.
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id == "dict" and not node.args
            and all(keyword.arg is not None for keyword in node.keywords)):
        pairs = [(keyword.arg, decode_spec(keyword.value)) for keyword in node.keywords]
        return object_from_pairs(pairs)
    return ast.literal_eval(node)


def read_spec(path):
    tree = ast.parse(path.read_bytes(), filename=str(path))
    assignments = [node.value for node in tree.body if isinstance(node, ast.Assign)
                   and any(isinstance(target, ast.Name) and target.id == "SPEC"
                           for target in node.targets)]
    require(len(assignments) == 1, "expected one static SPEC assignment")
    return decode_spec(assignments[0])


def bound_plan(root, entry, key):
    require(read_json(root / "domain.json") == entry, "domain stamp differs from registry")
    study = root / "studies" / key
    files = dict(model=study / "model.gnn.md", record=study / "model.record.json",
                 operator=study / "operators.py", settings=root / "settings" / f"{key}.json")
    binding = read_json(study / "binding.json")
    identity = f"{entry['id']}.{key}"
    require(binding["schema"] == "gnn-study/v1" and binding["id"] == identity
            and binding["key"] == key, "incorrect study binding identity")
    require(binding["files"] == {name: digest(path.read_bytes()) for name, path in files.items()},
            "study binding file checksum differs")

    design = read_json(study / "design.json")
    require(design == read_spec(files["operator"]), "design differs from bound operator SPEC")
    baseline, proposal = design["baseline"], design["proposal"]
    require(all(isinstance(arm, str) and arm for arm in (baseline, proposal))
            and baseline != proposal and design["direction"] in ("min", "max")
            and isinstance(design["recovery"], str) and bool(design["recovery"].strip()),
            "invalid arm declaration or recovery endpoint")
    record = read_json(files["record"])
    reader = binding["reader"]
    require(record["schema"] == "gnn-model-record/v1" and record["compliant"] is True
            and record["parse"]["success"] is True and record["typecheck"]["valid"] is True
            and record["source"]["sha256"] == f"sha256:{binding['files']['model']}"
            and record["gnn"] == reader and isinstance(reader["commit"], str)
            and re.fullmatch("[0-9a-f]{40}", reader["commit"]),
            "GNN qualification or reader provenance differs")
    model = record["model"]
    nodes = [design[name] for name in ("latent", "observation", "action")] + ["outcome"]
    require(len(set(nodes)) == 4 and model["ontology"] == dict(zip(nodes, ROLES, strict=True))
            and sorted(variable["name"] for variable in model["variables"]) == sorted(nodes),
            "GNN variables differ from declared study")
    edges = [(row["sources"], row["targets"]) for row in model["connections"]
             if row["type"] == "directed"]
    expected = [([nodes[i]], [nodes[j]]) for i, j in ((0, 1), (1, 2), (2, 3), (0, 3))]
    require(len(edges) == len(model["connections"]) and sorted(edges) == sorted(expected),
            "GNN graph differs from the observation-only decision contract")
    base = {item["name"]: item["value"] for item in model["parameters"]}
    settings = read_json(files["settings"])
    require(len(base) == len(model["parameters"]) and all(map(numeric, base.values()))
            and base == design["parameters"] and settings == design["settings"]
            and set(settings) == set(PHASES), "design parameters or settings differ from binding")
    require(all(patch.keys() <= base.keys() and all(map(numeric, patch.values()))
                for patch in settings.values()), "non-numeric or unbound phase setting")
    merged = {phase: base | settings[phase] for phase in PHASES}
    require(len({encode(row) for row in merged.values()}) == len(PHASES),
            "duplicate merged phase settings")
    engine = digest((root / "vendor" / "gnn_execute" / "study.py").read_bytes())
    plan = dict(binding=binding, nodes=nodes, parameters=base, settings=settings, engine=engine)
    return fingerprint(plan), design, merged


def mean(values):
    return math.fsum(values) / len(values)


def standard_error(values, average):
    return math.sqrt(math.fsum((value - average) ** 2 for value in values)
                     / (len(values) * (len(values) - 1)))


def describe_difference(values):
    average = mean(values)
    return dict(delta=average, se=standard_error(values, average),
                positive=sum(value > 0 for value in values),
                negative=sum(value < 0 for value in values),
                ties=values.count(0))


def summarize_rows(rows, baseline, proposal, direction):
    if not rows or len(rows) < 2:
        raise ValueError("need at least two paired rows")
    scores = {arm: {metric: [] for metric in ENDPOINTS} for arm in (baseline, proposal)}
    action_differences = 0
    for row in rows:
        require(set(row) == {"seed", "inputs", "arms"} and hex_digest(row["inputs"])
                and set(row["arms"]) == set(scores), "malformed or unpaired evidence row")
        outcomes = row["arms"]
        for arm, endpoints in outcomes.items():
            require(set(endpoints) == {"action", *ENDPOINTS} and hex_digest(endpoints["action"])
                    and all(numeric(endpoints[m]) for m in ENDPOINTS),
                    "malformed action digest or endpoint")
            for metric in ENDPOINTS:
                scores[arm][metric].append(endpoints[metric])
        if outcomes[baseline]["action"] == outcomes[proposal]["action"]:
            require(outcomes[baseline] == outcomes[proposal],
                    "the same action has different outcomes in a matched world")
        else:
            action_differences += 1

    means = {arm: {metric: mean(values) for metric, values in endpoints.items()}
             for arm, endpoints in scores.items()}
    effects = {metric: describe_difference([b - a for a, b in zip(scores[baseline][metric],
                                                                  scores[proposal][metric], strict=True)])
               for metric in ENDPOINTS}
    main = effects["score"]
    positive, negative = main["positive"], main["negative"]
    runtime_summary = dict(n=len(rows), delta=main["delta"], se=main["se"], ties=main["ties"],
                           favorable=negative if direction == "min" else positive,
                           adverse=positive if direction == "min" else negative, means=means)
    recovery = effects["recovery"] | {"means": {arm: values["recovery"]
                                                for arm, values in means.items()}}
    return runtime_summary, recovery, action_differences


def agreement(observed, recalculated):
    if isinstance(recalculated, dict):
        return (isinstance(observed, dict) and observed.keys() == recalculated.keys()
                and all(agreement(observed[key], value) for key, value in recalculated.items()))
    if isinstance(recalculated, int):
        return type(observed) is int and observed == recalculated
    # The engine rounds its summaries to 11 significant digits.
    return numeric(observed) and math.isclose(observed, recalculated, rel_tol=6e-11, abs_tol=1e-13)


def verify_phase(blob, phase, design):
    require(set(blob) == {"sha256", "rows", "summary"}, "malformed evidence phase")
    rows = blob["rows"]
    first, size = (10000, 64) if phase == "development" else (60000, 128)
    require(isinstance(rows, list) and len(rows) == size
            and all(type(row["seed"]) is int and row["seed"] == index + first
                    for index, row in enumerate(rows)), "phase seed roster differs")
    require(blob["sha256"] == fingerprint(rows), "row checksum differs")
    summary, recovery, action_differences = summarize_rows(
        rows, design["baseline"], design["proposal"], design["direction"])
    require(agreement(blob["summary"], summary), "reported summary differs from paired rows")
    return dict(score=summary, recovery=recovery, action_differences=action_differences)


def audit_study(root, entry, key):
    plan, design, settings = bound_plan(root, entry, key)
    receipt_path = root / "evidence" / f"{key}.json"
    payload = receipt_path.read_bytes()
    result = decode_json(payload)
    require(set(result) == {"schema", "study", "plan_sha256", "phases"}
            and result["schema"] == "gnn-study-result/v1"
            and result["study"] == f"{entry['id']}.{key}"
            and result["plan_sha256"] == plan and set(result["phases"]) == set(PHASES),
            "receipt identity, plan checksum or phase set differs")
    phases = {}
    for phase in PHASES:
        try:
            phases[phase] = verify_phase(result["phases"][phase], phase, design)
        except (KeyError, TypeError, ValueError, ArithmeticError, AttributeError) as exc:
            raise ValueError(f"{phase}: {exc}") from exc
        phases[phase]["shared_parameters"] = settings[phase]
    return dict(study=result["study"], repository=entry["repository"], name=design["name"],
                direction=design["direction"], unit=design["unit"], baseline=design["baseline"],
                proposal=design["proposal"], recovery_definition=design["recovery"],
                receipt_sha256=digest(payload), plan_sha256=plan, phases=phases)


def evaluate(siblings, registry_path):
    registry = read_json(registry_path)
    require(registry["schema"] == "gnn-registry/v2", "invalid registry schema")
    results = []
    entries = registry["repositories"]
    for field in ("id", "repository"):
        require(len({entry[field] for entry in entries}) == len(entries),
                f"registry has duplicate {field}")
    for entry in entries:
        if not entry["studies"]:
            continue
        repository = entry["repository"]
        require(re.fullmatch("gnn-domain-[a-z][a-z0-9-]*", repository)
                and re.fullmatch("[0-9]{2}", entry["id"])
                and entry["studies"] == list(KEYS), "invalid registered study roster")
        root = siblings / repository
        require(root.resolve().is_relative_to(siblings.resolve()), "unsafe registry repository path")
        for key in entry["studies"]:
            try:
                results.append(audit_study(root, entry, key))
            except (OSError, ValueError, TypeError, KeyError, AttributeError, SyntaxError,
                    ArithmeticError, RecursionError) as exc:
                raise ValueError(f"{repository}/{key}: {exc}") from exc
    require(len(results) == 20, "registry does not contain the complete 20-study roster")
    return dict(schema="gnn-paired-benchmark/v1", studies=results,
                studies_checked=len(results), paired_rows=sum(s["phases"][p]["score"]["n"]
                                                              for s in results for p in PHASES),
                budget_check="Shared phase parameters and arm rosters verified. Realized spend is not encoded in action digests.",
                recovery_check="Paired recovery means, signed deltas and sampling errors independently recalculated.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("siblings", type=Path, help="parent directory of the registered repositories")
    args = parser.parse_args(argv)
    try:
        report = evaluate(args.siblings, Path(__file__).resolve().with_name("registry-v2.json"))
        print(json.dumps(report, sort_keys=True, allow_nan=False))
    except (OSError, KeyError, TypeError, ValueError, ArithmeticError, AttributeError,
            RecursionError) as exc:
        print(f"paired audit failed: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

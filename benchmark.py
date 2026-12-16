"""Score frozen synthetic controls without executing a domain implementation."""

import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from datetime import UTC, datetime
from fractions import Fraction
from itertools import product
from pathlib import Path

BASE = Path(__file__).resolve().parent
CASES = json.loads((BASE / "cases.json").read_text(encoding="utf-8"))
ENVELOPE_SCHEMA = "gnn-research/reference-v1"
REPORT_SCHEMA = "gnn-benchmarks/evaluation-v1"
EVALUATOR_VERSION = "1.0.0"
TOLERANCE = 1e-12
SHA256 = re.compile(r"[0-9a-f]{64}")
IDENTITY_FIELDS = ("schema", "repository", "case", "stage", "source_sha256")

type Metrics = dict[str, float | Fraction | None]


def filter_reference(p: dict[str, Fraction]) -> Metrics:
    """Enumerate the four hidden paths for observations yes, then no."""
    states = ("yes", "no")
    prior = {"yes": p["prior_yes"], "no": 1 - p["prior_yes"]}
    emission = {state: p["emission_" + state] for state in states}
    transition_yes = {"yes": p["stay_yes"], "no": p["enter_yes"]}
    first = {state: prior[state] * emission[state] for state in states}
    first_total = sum(first.values(), Fraction(0))
    predicted = {state: Fraction(0) for state in states}
    for before, after in product(states, repeat=2):
        probability = transition_yes[before]
        predicted[after] += first[before] * (probability if after == "yes" else 1 - probability)
    last = {state: predicted[state] * (1 - emission[state]) for state in states}
    last_total = sum(last.values(), Fraction(0))
    return {
        "first_posterior": first["yes"] / first_total if first_total else None,
        "prediction": predicted["yes"] / first_total if first_total else None,
        "last_posterior": last["yes"] / last_total if last_total else None,
        "sequence_probability": last_total,
    }


def reference(inputs: dict[str, int | float]) -> Metrics:
    p = {key: Fraction(str(value)) for key, value in inputs.items()}
    if "copy_probability" not in p:
        return filter_reference(p)
    yes = p["prior_yes"]
    values: Metrics = {"stop_net": 0}
    for action in ("repeat", "fresh"):
        copy = p["copy_probability"] if action == "repeat" else 0
        missing = p[action + "_missing"]
        joints = []
        for state, mass in (("yes", yes), ("no", 1 - yes)):
            probability = p[action + "_" + state]
            live = mass * (1 - copy)
            joints.append([mass * copy + live * (1 - missing) * probability,
                           live * (1 - missing) * (1 - probability), live * missing])
        gain = math.fsum(float(joint) * math.log(joint / (mass * sum(column)))
                         for column in zip(*joints, strict=True)
                         for joint, mass in zip(column, (yes, 1 - yes), strict=True) if joint)
        values[action + "_net"] = gain - float(p[action + "_cost"])
    return values


def strict_json(payload: bytes) -> object:
    def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key {key!r}")
            result[key] = value
        return result

    def reject_constant(token: str) -> None:
        raise ValueError(f"non-finite JSON constant {token}")

    try:
        return json.loads(payload.decode("utf-8"), object_pairs_hook=unique_object,
                          parse_constant=reject_constant)
    except RecursionError as error:
        raise ValueError("receipt JSON is too deeply nested") from error
    except UnicodeDecodeError as error:
        raise ValueError("receipt is not UTF-8") from error
    except json.JSONDecodeError as error:
        raise ValueError(f"malformed JSON at line {error.lineno}, column {error.colno}") from error


def finite_number(value: object) -> float | None:
    if type(value) not in (float, int):
        return None
    try:
        number = float(value)
    except OverflowError:
        return None
    return number if math.isfinite(number) else None


def expected_identity(name: str) -> dict[str, str]:
    return {
        "schema": ENVELOPE_SCHEMA,
        "repository": name,
        "case": CASES[name]["case"],
        "stage": "synthetic",
        "source_sha256": CASES[name]["sha256"],
    }


def describe_fields(observed: dict, expected: set[str]) -> str | None:
    messages = []
    if missing := expected - observed.keys():
        messages.append("missing fields: " + ", ".join(sorted(missing)))
    if extra := observed.keys() - expected:
        messages.append("unexpected fields: " + ", ".join(sorted(extra)))
    return ". ".join(messages) or None


def score_record(identity: dict[str, str], expected: Metrics, record: object) -> dict:
    observed_identity = None
    observed_metrics = None
    if isinstance(record, dict):
        observed_identity = {
            key: record[key] for key in IDENTITY_FIELDS if isinstance(record.get(key), str)
        }
        if isinstance(record.get("metrics"), dict):
            observed_metrics = record["metrics"]

    metrics = {}
    for key, value in sorted(expected.items()):
        known = float(value) if value is not None else None
        observed = finite_number(observed_metrics.get(key)) if observed_metrics is not None else None
        deviation = abs(observed - known) if observed is not None and known is not None else None
        metrics[key] = {
            "expected": known, "observed": observed, "deviation": deviation,
            "tolerance": TOLERANCE,
        }

    status = "success"
    reason = None
    if not isinstance(record, dict):
        status, reason = "invalid", "envelope must be a JSON object"
    elif error := describe_fields(record, set(IDENTITY_FIELDS) | {"metrics"}):
        status, reason = "invalid", error
    elif len(observed_identity) != len(IDENTITY_FIELDS):
        wrong = [key for key in IDENTITY_FIELDS if key not in observed_identity]
        status, reason = "invalid", "identity fields must be strings: " + ", ".join(wrong)
    elif not SHA256.fullmatch(observed_identity["source_sha256"]):
        status, reason = "invalid", "source_sha256 must be 64 lowercase hexadecimal characters"
    elif differences := [key for key in IDENTITY_FIELDS if observed_identity[key] != identity[key]]:
        status, reason = "incompatible", "identity mismatch: " + ", ".join(differences)
    elif observed_metrics is None:
        status, reason = "invalid", "metrics must be a JSON object"
    elif error := describe_fields(observed_metrics, set(expected)):
        status, reason = "invalid", "metrics have " + error
    elif wrong := [key for key, value in metrics.items() if value["observed"] is None]:
        status, reason = "invalid", "each metric must be a finite JSON number: " + ", ".join(wrong)
    elif absent := [key for key, value in metrics.items() if value["expected"] is None]:
        status, reason = "incompatible", "undefined reference metrics outside v1: " + ", ".join(absent)
    elif wrong := [key for key, value in metrics.items() if value["deviation"] > TOLERANCE]:
        status, reason = "numerical_failure", "absolute deviation exceeds tolerance: " + ", ".join(wrong)

    return {"status": status, "reason": reason, "observed_identity": observed_identity,
            "metrics": metrics}


def check(name: str, record: object) -> None:
    """Preserve the direct v1 record-checking interface."""
    result = score_record(expected_identity(name), reference(CASES[name]["parameters"]), record)
    if result["status"] != "success":
        raise ValueError(result["reason"])


def file_error(identity: dict[str, str], expected: Metrics, status: str, reason: str) -> dict:
    result = score_record(identity, expected, None)
    return dict(result, status=status, reason=reason, sha256=None)


def score_file(path: Path, identity: dict[str, str], expected: Metrics) -> dict:
    try:
        payload = path.read_bytes()
    except FileNotFoundError:
        return file_error(identity, expected, "missing", "envelope file is missing")
    except OSError as error:
        return file_error(identity, expected, "invalid", f"unable to read envelope: {error.strerror}")
    digest = hashlib.sha256(payload).hexdigest()
    try:
        record = strict_json(payload)
    except ValueError as error:
        return dict(file_error(identity, expected, "invalid", str(error)), sha256=digest)
    return dict(score_record(identity, expected, record), sha256=digest)


def git_output(folder: Path, *arguments: str) -> bytes | None:
    try:
        run = subprocess.run(
            ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", str(folder), *arguments],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=False,
        )
    except OSError:
        return None
    return run.stdout if run.returncode == 0 else None


def checkout_state(folder: Path) -> tuple[str | None, bool | None]:
    prefix = git_output(folder, "rev-parse", "--show-prefix")
    if prefix != b"\n":
        return None, None
    revision = git_output(folder, "rev-parse", "--verify", "HEAD")
    status = git_output(folder, "status", "--porcelain", "--untracked-files=normal")
    return revision.decode("ascii").strip() if revision else None, bool(status) if status is not None else None


def score_checkout(folder: Path, identity: dict[str, str], expected: Metrics) -> dict:
    source_path = "models/reference.gnn.md"
    example_path = "tests/expected.json"
    revision, dirty = checkout_state(folder)
    example = score_file(folder / example_path, identity, expected)
    source_hash = None
    try:
        source = (folder / source_path).read_bytes()
    except FileNotFoundError:
        status, reason = "missing", f"{source_path} is missing"
    except OSError as error:
        status, reason = "invalid", f"unable to read {source_path}: {error.strerror}"
    else:
        source_hash = hashlib.sha256(source).hexdigest()
        if source_hash != identity["source_sha256"]:
            status, reason = "incompatible", f"{source_path} digest differs from frozen source_sha256"
        elif revision is None or dirty is None:
            status, reason = "invalid", "unable to identify Git checkout"
        elif source != git_output(folder, "show", f"{revision}:{source_path}"):
            status, reason = "incompatible", f"{source_path} differs from checkout revision"
        else:
            status, reason = example["status"], example["reason"]
            if example["sha256"] is not None:
                tracked_example = git_output(folder, "show", f"{revision}:{example_path}")
                if (tracked_example is None
                        or hashlib.sha256(tracked_example).hexdigest() != example["sha256"]):
                    status, reason = "incompatible", f"{example_path} differs from checkout revision"
    return {"revision": revision, "dirty": dirty, "source_sha256": source_hash,
            "status": status, "reason": reason, "example": example}


def current_checkout(root: Path, historical: str) -> Path:
    # Locations can change. The scientific reference identity cannot.
    entries = json.loads((BASE / "registry-v2.json").read_bytes())["repositories"]
    name = next(item["repository"] for item in entries if item["historical"] == historical)
    if not re.fullmatch(r"gnn-[a-z0-9]+(?:-[a-z0-9]+)*", name):
        raise ValueError("Unsafe checkout name")
    if (root / name).exists() and name != historical and (root / historical).exists():
        raise ValueError("Ambiguous historical alias")
    return root / name if (root / name).exists() else root / historical


def evaluate(*, siblings: Path | None = None, receipts: Path | None = None) -> dict:
    if len(CASES) != 10:
        raise ValueError("Incomplete reference suite")
    modes = {
        (False, False): "fixtures", (True, False): "checkout",
        (False, True): "receipts", (True, True): "checkout_and_receipts",
    }
    revision, dirty = checkout_state(BASE)
    report = {
        "schema": REPORT_SCHEMA,
        "evaluator_version": EVALUATOR_VERSION,
        "evaluator_revision": revision,
        "evaluator_dirty": dirty,
        "observed_at": datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "mode": modes[siblings is not None, receipts is not None],
        "tolerance": TOLERANCE,
        "cases": [],
    }
    for name, case in sorted(CASES.items(), key=lambda entry: entry[1]["case"]):
        identity = expected_identity(name)
        expected = reference(case["parameters"])
        fixture = score_record(identity, expected, case["fixture"])
        checkout = score_checkout(current_checkout(siblings, name), identity, expected) if siblings is not None else None
        receipt = score_file(receipts / f"{name}.json", identity, expected) if receipts is not None else None
        compared = receipt if receipt is not None else checkout["example"] if checkout is not None else fixture
        receipt_digest = compared.get("sha256")
        failure = next(
            ((layer, result) for layer, result in (
                ("fixture", fixture), ("checkout", checkout), ("receipt", receipt)
            ) if result is not None and result["status"] != "success"),
            None,
        )
        status, reason = "success", None
        if failure is not None:
            layer, result = failure
            status, reason = result["status"], f"{layer}: {result['reason']}"
        report["cases"].append({
            "case": identity["case"],
            "repository": name,
            "source_sha256": identity["source_sha256"],
            "expected_identity": identity,
            "observed_identity": compared["observed_identity"],
            "status": status,
            "reason": reason,
            "metrics": compared["metrics"],
            "checkout_revision": checkout["revision"] if checkout is not None else None,
            "checkout_dirty": checkout["dirty"] if checkout is not None else None,
            "receipt_sha256": receipt_digest,
            "fixture": fixture,
            "checkout": checkout,
            "receipt": receipt,
        })
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--siblings", type=Path, help="Directory of local model checkouts")
    parser.add_argument("--receipts", type=Path, help="Directory of supplied NAME.json records")
    parser.add_argument("--report", type=Path, metavar="PATH",
                        help="Write the full JSON report to PATH (use - for stdout)")
    args = parser.parse_args()

    report = evaluate(siblings=args.siblings, receipts=args.receipts)
    if args.report is not None:
        payload = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
        if args.report == Path("-"):
            sys.stdout.write(payload)
        else:
            args.report.write_text(payload, encoding="utf-8")
    good = 0
    stream = sys.stderr if args.report == Path("-") else sys.stdout
    for row in report["cases"]:
        if row["status"] == "success":
            good += 1
        else:
            print(f"{row['case']} {row['status']}: {row['reason']}", file=stream)
    mode = {
        "fixtures": "from fixtures", "checkout": "from checked-in examples",
        "receipts": "with supplied receipts", "checkout_and_receipts": "with checkouts and supplied receipts",
    }
    print(f"Matched {good} synthetic controls {mode[report['mode']]}", file=stream)
    return 0 if good == len(report["cases"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())

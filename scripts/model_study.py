"""Retrospective state information in the seven passive controls."""
import json
import math
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def entropy(p):
    return -math.fsum(float(v) * math.log(float(v)) for v in (p, 1 - p) if v)


def smooth(inputs):
    p = {k: Fraction(str(v)) for k, v in inputs.items()}
    if not all(0 <= v <= 1 for v in p.values()):
        raise ValueError("Invalid probability")
    prior = p["prior_yes"]
    yes, no = p["emission_yes"], p["emission_no"]
    normalizer = yes * prior + no * (1 - prior)
    if not normalizer:
        raise ValueError("First positive observation impossible")
    q = yes * prior / normalizer
    a, b = p["stay_yes"], p["enter_yes"]
    predicted = q * a + (1 - q) * b
    # Integrate over the second state before applying the backward likelihood.
    u = no + (yes - no) * a
    v = no + (yes - no) * b
    row = {"first": float(q)}
    residual = 0.0
    for label, t, f in (("positive", u, v), ("negative", 1 - u, 1 - v)):
        mass = q * t + (1 - q) * f
        posterior = q * t / mass if mass else None
        if posterior is not None:
            residual += float(mass) * entropy(posterior)
        row[label] = {"mass": float(mass), "smoothed_first": float(posterior) if mass else None}
    row["gain_nats"] = entropy(q) - residual
    row["direct_gain_nats"] = (
        entropy(q * u + (1 - q) * v)
        - float(predicted) * entropy(yes) - float(1 - predicted) * entropy(no)
    )
    return row


def recompute() -> bytes:
    registry = json.loads((ROOT / "cases.json").read_bytes())
    rows = {name: smooth(case["parameters"]) for name, case in registry.items()
            if "emission_yes" in case["parameters"]}
    for name, row in rows.items():
        row["gap_nats"] = row["direct_gain_nats"] - row["gain_nats"]
        row["case"] = registry[name]["case"]
        p = registry[name]["parameters"]
        row["reset_gain_nats"] = smooth(p | {"enter_yes": p["stay_yes"]})["gain_nats"]
    maximum = max(rows, key=lambda k: rows[k]["gap_nats"])
    largest = rows[maximum]
    strict = sum(v["gap_nats"] > 1e-12 for v in rows.values())
    output = {
        "question": "How much can the next observation teach us about the earlier hidden state?",
        "finding": (f"Information about the earlier state fell short of information about the current state "
                    f"in {strict} of {len(rows)} filters. The largest gap was {largest['gap_nats']:.6f} nats "
                    f"in {maximum.removeprefix('gnn-').replace('-', ' ')}."),
        "limitation": "Both gains condition on an initial positive observation under the frozen binary channels.",
        "filter_count": len(rows), "strict_gap_count": strict, "largest_gap": maximum, "filters": rows,
    }
    return (json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    (ROOT / "evidence/model-study.json").write_bytes(recompute())

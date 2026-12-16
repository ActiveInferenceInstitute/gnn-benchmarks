"""Measure what an observed copy indicator adds to a repeat report."""

import json
import math
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from benchmark import CASES, TOLERANCE, reference


def mutual_information(joint):
    """Score a two-row exact probability table, converting only for logarithms."""
    rows = tuple(map(sum, joint))
    return math.fsum(
        float(mass) * math.log(mass / (prior * sum(column)))
        for column in zip(*joint, strict=True)
        for mass, prior in zip(column, rows, strict=True)
        if mass
    )


def tagged_channel(parameters, copy):
    """Joint X × (copied yes, live yes, live no, live missing)."""
    p = {key: Fraction(str(value)) for key, value in parameters.items()}
    prior = p["prior_yes"]
    missing = p["repeat_missing"]
    return tuple(
        tuple(weight * mass for mass in (copy, live * cond, live * (1 - cond), (1 - copy) * missing))
        for weight, cond in ((prior, p["repeat_yes"]), (1 - prior, p["repeat_no"]))
        for live in ((1 - copy) * (1 - missing),)
    )


def evaluate(parameters, copy):
    joint = tagged_channel(parameters, copy)
    hidden = tuple((copied + yes, no, missing) for copied, yes, no, missing in joint)
    tagged = mutual_information(joint)
    untagged = mutual_information(hidden)
    baseline = reference(parameters | {"copy_probability": float(copy)})
    repeat_cost = parameters["repeat_cost"]
    uncopied = mutual_information(tagged_channel(parameters, Fraction(0)))
    if max(abs(untagged - repeat_cost - baseline["repeat_net"]),
           abs(tagged - float(1 - copy) * uncopied)) > TOLERANCE:
        raise ValueError("Channel enumeration disagrees with a matched control")
    hidden_options = {"stop": 0, "fresh": baseline["fresh_net"], "repeat": untagged - repeat_cost}
    visible_options = hidden_options | {"repeat": tagged - repeat_cost}
    hidden_action = max(hidden_options, key=hidden_options.__getitem__)
    visible_action = max(visible_options, key=visible_options.__getitem__)
    return {
        "copy": str(copy),
        "untagged_information_nats": untagged,
        "tagged_information_nats": tagged,
        "tag_only_information_nats": max(0.0, tagged - untagged),
        "untagged_action": hidden_action,
        "tagged_action": visible_action,
        "tag_price_ceiling_nats": max(0.0, visible_options[visible_action] - hidden_options[hidden_action]),
    }


def build():
    grid = [Fraction(i, 100) for i in range(101)]
    cases = {}
    labels = ("Swarm", "Replication", "Proof repair")
    for control in sorted(CASES.values(), key=lambda case: case["case"]):
        parameters = control["parameters"]
        if "copy_probability" not in parameters:
            continue
        trials = [evaluate(parameters, copy) for copy in grid]
        cases[control["case"]] = {
            "frozen": evaluate(parameters, Fraction(str(parameters["copy_probability"]))),
            "grid": trials,
            "action_changes": sum(row["tagged_action"] != row["untagged_action"] for row in trials),
            "maximum_tag_information": max(trials, key=lambda row: row["tag_only_information_nats"]),
        }
    return {
        "question": "What is the value of observing the provenance of a repeat report?",
        "cases": cases,
        "plot": {
            "title": "Information in a copy flag",
            "unit": "nats per repeat",
            "labels": list(labels),
            "values": [case["frozen"]["tag_only_information_nats"] for case in cases.values()],
            "caption": "At frozen settings, a copy flag disambiguates the repeated positive outcome.",
        },
    }


def recompute():
    return (json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/extension.json").write_bytes(recompute())

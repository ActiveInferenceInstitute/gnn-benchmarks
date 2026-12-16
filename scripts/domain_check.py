"""Enumerate a fallible provenance flag on the frozen repeat channels."""

import json
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from benchmark import CASES, reference
from scripts.extension import mutual_information, tagged_channel

FLIP_RATES = tuple(map(Fraction, ("0", "1/10", "1/4", "1/2", "3/4", "9/10", "1")))


def noisy_tag(joint, flip):
    """Keep the report itself and flip its binary copy flag independently."""
    if not 0 <= flip <= 1:
        raise ValueError("Flag flip rate must lie between zero and one")
    return tuple(
        (copy * (1 - flip) + yes * flip, copy * flip + yes * (1 - flip),
         no * flip, no * (1 - flip), missing * flip, missing * (1 - flip))
        for copy, yes, no, missing in joint
    )


def measure(parameters, flip_rates=FLIP_RATES):
    copy = Fraction(str(parameters["copy_probability"]))
    tagged = tagged_channel(parameters, copy)
    hidden = tuple((copy + yes, no, missing) for copy, yes, no, missing in tagged)
    hidden_info = mutual_information(hidden)
    options = {"stop": 0.0, "fresh": reference(parameters)["fresh_net"],
               "repeat": hidden_info - parameters["repeat_cost"]}
    baseline = max(options, key=options.__getitem__)
    rows = []
    for flip in flip_rates:
        joint = noisy_tag(tagged, flip)
        information = mutual_information(joint)
        visible = options | {"repeat": information - parameters["repeat_cost"]}
        selected = max(visible, key=visible.__getitem__)
        rows.append({
            "flip_rate": str(flip),
            "joint": [[str(mass) for mass in row] for row in joint],
            "information_nats": information,
            "information_above_hidden_nats": information - hidden_info,
            "selected": selected,
            "price_ceiling_nats": max(visible.values()) - options[baseline],
        })
    return {"hidden_action": baseline, "hidden_information_nats": hidden_info, "rates": rows}


def build():
    cases = {
        control["case"]: measure(control["parameters"])
        for control in sorted(CASES.values(), key=lambda row: row["case"])
        if "copy_probability" in control["parameters"]
    }
    swarm = cases["01-swarm-choice"]["rates"]
    return {
        "question": "How does a known symmetric flag error change the value of repeat sampling?",
        "finding": (
            f"In swarm choice a perfect flag selects {swarm[0]['selected']}, a 1/10 flip selects "
            f"{swarm[1]['selected']}, and a 1/4 flip selects {swarm[2]['selected']}. An even-odds "
            "flag leaves the report information unchanged. A known inversion recovers the perfect-flag information."
        ),
        "limitation": "Flag errors are independent and known. The exercise makes no estimate of their prevalence and uses fixed synthetic report channels and costs.",
        "measures": {"joint_columns": ["yes tagged copy", "yes tagged live", "no tagged copy",
                    "no tagged live", "missing tagged copy", "missing tagged live"], "cases": cases},
    }


def recompute():
    return (json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/domain-check.json").write_bytes(recompute())

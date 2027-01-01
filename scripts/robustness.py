"""Map the preferred sampling action over copying and fresh-source price."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from benchmark import CASES, reference  # noqa: E402

STEPS = 100
MULTIPLIERS = (0, 1, 2, 4)
ACTIONS = ("stop", "repeat", "fresh")
LABELS = ("Swarm", "Replication", "Proof repair")


def choose(repeat_net: float, fresh_gain: float, fresh_cost: float) -> str:
    """Break exact ties in the same action order as the original analysis."""
    return max(ACTIONS, key=dict(zip(ACTIONS, (0, repeat_net, fresh_gain - fresh_cost), strict=True)).__getitem__)


def analyze(parameters: dict) -> dict:
    grid = [index / STEPS for index in range(STEPS + 1)]
    fresh_cost = parameters["fresh_cost"]
    # Remove the fresh cost to obtain the gross gain in the same units as the price.
    net = [reference(parameters | {"copy_probability": c, "fresh_cost": 0}) for c in grid]
    repeat_net = [point["repeat_net"] for point in net]
    fresh_gain = net[0]["fresh_net"]
    if any(point["fresh_net"] != fresh_gain for point in net):
        raise ValueError("The fresh channel must be independent of the repeat copy probability")
    scenarios = []
    for multiplier in MULTIPLIERS:
        price = multiplier * fresh_cost
        actions = [choose(value, fresh_gain, price) for value in repeat_net]
        scenarios.append({
            "fresh_cost_multiplier": multiplier, "fresh_cost_nats": round(price, 12),
            "counts": {name: actions.count(name) for name in ACTIONS},
            "actions": actions,
        })
    frozen = reference(parameters | {"fresh_cost": 0})
    return {
        "parameters": parameters,
        "fresh_information_nats": round(fresh_gain, 12),
        "frozen_copy_price_ceiling_nats": round(fresh_gain - max(0, frozen["repeat_net"]), 12),
        "repeat_net_nats_by_copy": [round(value, 12) for value in repeat_net],
        "scenarios": scenarios,
    }


def measure() -> dict:
    projects = [
        control for control in sorted(CASES.values(), key=lambda control: control["case"])
        if "copy_probability" in control["parameters"]
    ]
    results = {project["case"]: analyze(project["parameters"]) for project in projects}
    counts = [[result["scenarios"][i]["counts"]["fresh"] for i in (1, 2)] for result in results.values()]
    return {
        "question": "How does the price of fresh evidence change the preferred action as repeat copying rises?",
        "finding": (
            f"Doubling fresh-source cost changed fresh choices from {counts[0][0]} to {counts[0][1]} in swarm, "
            f"{counts[1][0]} to {counts[1][1]} in replication and {counts[2][0]} to {counts[2][1]} in proof repair "
            f"across {STEPS + 1} copy probabilities per case."
        ),
        "limitation": "Grid counts are deterministic fixture sensitivities with fixed repeat cost and observation channels.",
        "panel": {
            "title": "Fresh choices at two sampling prices", "unit": "copy-grid points",
            "labels": [f"{label} {multiplier}x" for label in LABELS for multiplier in (1, 2)],
            "values": [count for case_counts in counts for count in case_counts],
            "caption": "Each pair shows the number of copy probabilities favoring fresh at its original and doubled price.",
        },
        "inputs": {"copy_probabilities": [i / STEPS for i in range(STEPS + 1)],
                   "fresh_cost_multipliers": list(MULTIPLIERS), "action_tie_order": list(ACTIONS)},
        "cases": results,
    }


def recompute() -> bytes:
    """Recompute the follow-up without changing the saved evidence."""
    result = measure()
    return (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "evidence/robustness.json"
    target.write_bytes(recompute())

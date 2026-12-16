"""Regenerate the independent benchmark paper data from the frozen cases."""

import json
import math
import sys
import tempfile
from itertools import pairwise
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from benchmark import CASES, TOLERANCE, evaluate, reference  # noqa: E402

TITLE = "Independent numerical controls for copied evidence and passive filtering"
STEPS = 1000
ACTIONS = ("stop", "repeat", "fresh")

type Parameters = dict[str, float]
type Channel = list[list[float]]


def action_channel(p: Parameters, action: str, copy: float) -> Channel:
    """Return P(report | state, action), with yes state first."""
    if action == "stop":
        return [[1.0], [1.0]]
    if action == "fresh":
        copy = 0.0
    dropout = (1 - copy) * p[f"{action}_missing"]
    channel = []
    for state in ("yes", "no"):
        observed_no = (1 - copy - dropout) * (1 - p[f"{action}_{state}"])
        channel.append([1 - dropout - observed_no, observed_no, dropout])
    return channel


def entropy(probabilities: list[float]) -> float:
    return -math.fsum(probability * math.log(probability)
                      for probability in probabilities if probability > 0)


def observation_masses(prior: list[float], channel: Channel) -> list[float]:
    return [math.fsum(weight * likelihood for weight, likelihood in zip(prior, column, strict=True))
            for column in zip(*channel, strict=True)]


def entropy_gain(prior: list[float], channel: Channel) -> float:
    """Independent mutual information via H(O) minus H(O|S)."""
    return entropy(observation_masses(prior, channel)) - math.fsum(
        weight * entropy(row) for weight, row in zip(prior, channel, strict=True)
    )


def expected_log_loss(prior: list[float], actual: Channel, belief: Channel) -> float:
    """Marginalize true joint mass and score the assigned posterior probability."""
    belief_masses = observation_masses(prior, belief)
    penalties = []
    for state, weight in enumerate(prior):
        for outcome, probability in enumerate(actual[state]):
            joint = weight * probability
            if joint == 0:
                continue
            belief_joint = weight * belief[state][outcome]
            if belief_joint == 0:
                return math.inf
            penalties.append(-joint * math.log(belief_joint / belief_masses[outcome]))
    return math.fsum(penalties)


def sweep_point(p: Parameters, copy: float) -> dict:
    prior = [p["prior_yes"], 1 - p["prior_yes"]]
    actual = {action: action_channel(p, action, copy) for action in ACTIONS}
    naive = {action: action_channel(p, action, 0.0) for action in ACTIONS}
    costs = {"stop": 0.0, "repeat": p["repeat_cost"], "fresh": p["fresh_cost"]}
    true_net = {action: entropy_gain(prior, actual[action]) - costs[action] for action in ACTIONS}
    naive_net = {action: entropy_gain(prior, naive[action]) - costs[action] for action in ACTIONS}
    true_action = max(ACTIONS, key=true_net.__getitem__)
    naive_action = max(ACTIONS, key=naive_net.__getitem__)
    optimal = expected_log_loss(prior, actual[true_action], actual[true_action]) + costs[true_action]
    wrong_action = expected_log_loss(prior, actual[naive_action], actual[naive_action]) + costs[naive_action]
    wrong_belief = expected_log_loss(prior, actual[naive_action], naive[naive_action]) + costs[naive_action]
    direct = reference(dict(p, copy_probability=copy))
    error = max(abs(float(direct[action + "_net"]) - true_net[action]) for action in ACTIONS)
    if error > TOLERANCE:
        raise ValueError(f"Mutual information calculations disagree at copy={copy}")
    if abs(entropy(prior) - true_net[true_action] - optimal) > TOLERANCE:
        raise ValueError(f"Entropy and expected log-loss calculations disagree at copy={copy}")
    if min(wrong_action - optimal, wrong_belief - wrong_action) < -TOLERANCE:
        raise ValueError(f"Negative penalty at copy={copy}")
    return {
        "copy": copy,
        "true_action": true_action,
        "naive_action": naive_action,
        "true_action_net": true_net,
        "naive_action_net": naive_net,
        "optimal_loss_plus_cost": optimal,
        "naive_choice_true_posterior_loss_plus_cost": wrong_action,
        "naive_choice_naive_posterior_loss_plus_cost": wrong_belief,
        "choice_penalty": wrong_action - optimal,
        "belief_penalty": wrong_belief - wrong_action,
        "total_penalty": wrong_belief - optimal,
        "entropy_crosscheck_max_deviation": error,
    }


def measure_sweep(p: Parameters) -> dict:
    points = [sweep_point(p, step / STEPS) for step in range(STEPS + 1)]
    return {
        "frozen": sweep_point(p, p["copy_probability"]),
        "zero_copy": points[0],
        "full_copy": points[-1],
        "grid_points": len(points),
        "choice_disagreements": sum(point["true_action"] != point["naive_action"] for point in points),
        "true_action_switches": [
            {"copy": current["copy"], "from": previous["true_action"], "to": current["true_action"]}
            for previous, current in pairwise(points)
            if current["true_action"] != previous["true_action"]
        ],
        "max_entropy_crosscheck_deviation": max(point["entropy_crosscheck_max_deviation"] for point in points),
        "max_choice_penalty": max(point["choice_penalty"] for point in points),
        "max_belief_penalty": max(point["belief_penalty"] for point in points),
        "max_total_penalty": max(point["total_penalty"] for point in points),
    }


def rejected_receipts() -> dict[str, dict]:
    cases = sorted(CASES, key=lambda name: CASES[name]["case"])
    raw = {name: json.dumps(CASES[name]["fixture"], sort_keys=True) for name in cases}
    first, second, last = cases[0], cases[1], cases[-1]
    controls = {
        "missing receipt": (first, None),
        "stale digest": (first, raw[first].replace(CASES[first]["sha256"], "0" * 64)),
        "swapped case": (first, raw[second]),
        "missing field": (first, raw[first].replace(', "stage": "synthetic"', "")),
        "numeric string": (first, raw[first].replace("0.063266388121", '"0.063266388121"')),
        "NaN": (first, raw[first].replace("0.063266388121", "NaN")),
        "duplicate key": (first, raw[first].replace('{"case":', '{"case":"other","case":')),
        "truncated JSON": (first, raw[first][:-1]),
        "plausible posterior": (last, raw[last].replace("0.13768115942", "0.5")),
    }
    results = {}
    with tempfile.TemporaryDirectory() as directory:
        folders = Path(directory)
        for name, data in raw.items():
            (folders / f"{name}.json").write_text(data, encoding="utf-8")
        for control, (name, corruption) in controls.items():
            path = folders / f"{name}.json"
            if corruption is None:
                path.unlink()
            else:
                path.write_text(corruption, encoding="utf-8")
            report = evaluate(receipts=folders)
            rejected = [row for row in report["cases"] if row["status"] != "success"]
            if len(rejected) != 1 or rejected[0]["repository"] != name:
                raise ValueError(f"Expected one rejected receipt in {control}")
            results[control] = {key: rejected[0][key] for key in ("case", "status", "reason")}
            path.write_text(raw[name], encoding="utf-8")
    return results


def build_evidence() -> dict:
    report = evaluate()
    if any(row["status"] != "success" for row in report["cases"]):
        raise ValueError("Frozen reference disagreement")
    cases = {
        row["case"]: {key: row[key] for key in ("repository", "source_sha256", "metrics", "status")}
        for row in report["cases"]
    }
    sweep = {
        row["case"]: measure_sweep(CASES[row["repository"]]["parameters"])
        for row in report["cases"] if "copy_probability" in CASES[row["repository"]]["parameters"]
    }
    labels = [case[3:] for case in sweep]
    mismatches = [entry["choice_disagreements"] for entry in sweep.values()]
    frozen_choice = [entry["frozen"]["choice_penalty"] for entry in sweep.values()]
    frozen_belief = [entry["frozen"]["belief_penalty"] for entry in sweep.values()]
    max_total = [entry["max_total_penalty"] for entry in sweep.values()]
    panels = [
        {"title": "Copy-blind action disagreements", "unit": "grid points", "labels": labels,
         "values": mismatches,
         "caption": "Accounting for copying changes the selected action in two cases and leaves the strong fresh option preferred in proof repair."},
        {"title": "Frozen action-choice penalty", "unit": "nats", "labels": labels,
         "values": frozen_choice,
         "caption": "Correcting beliefs after a copy-blind choice leaves a positive action penalty in two of the three frozen cases."},
        {"title": "Frozen posterior belief penalty", "unit": "nats", "labels": labels,
         "values": frozen_belief,
         "caption": "Copy-blind beliefs add expected log loss when the copy-blind policy selects repeat."},
        {"title": "Maximum combined penalty", "unit": "nats", "labels": labels,
         "values": max_total,
         "caption": "The largest combined penalty across the grid reflects both the sampling decision and the ensuing beliefs."},
    ]
    return {
        "title": TITLE,
        "short": "Independent controls",
        "question": "How can we audit synthetic GNN outputs and quantify the penalties of treating copied evidence as fresh?",
        "findings": "All ten frozen controls agree within tolerance, and ignoring copying raises expected log loss plus cost in two of the three frozen decision cases.",
        "limits": "The results concern shared synthetic inputs, a static one-step decision model and two-observation passive filters.",
        "panels": panels,
        "tolerance": TOLERANCE,
        "evaluator_version": report["evaluator_version"],
        "cases": cases,
        "negative_controls": rejected_receipts(),
        "copy_sweeps": sweep,
    }


def main() -> None:
    payload = build_evidence()
    output = BASE / "evidence/pilot.json"
    output.write_text(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
                      encoding="utf-8")
    print(f"{len(payload['cases'])} controls, {len(payload['negative_controls'])} rejections, "
          f"{sum(entry['grid_points'] for entry in payload['copy_sweeps'].values())} copy-grid points")


if __name__ == "__main__":
    main()

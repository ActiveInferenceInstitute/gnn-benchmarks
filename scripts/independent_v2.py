"""Reference expectations derived directly from ten hand-checkable constructions.

Inputs are JSON receipts only. No producer imports, shared inference, test fixtures
or summary values participate in calculating the expectations.
"""

from fractions import Fraction as F
from math import isclose
import json
from pathlib import Path


def expectations():
    one = F(1)
    shared = F(4, 100)
    scout = F(1, 100)
    fresh = F(225, 10000)
    transfer = 550 - 30
    delay = 19 * 30
    accurate = F(4, 5)
    hit = accurate * F(85, 100) + (1 - accurate) * F(15, 100)
    clear = F(2, 5) * F(3, 4)
    prob = F(3, 4)
    return {
        "swarm-choice": dict(
            copy_variance_change=0,
            distinct_variance=one / (25 + 2 / (shared + scout + fresh)),
            revisit_variance=one / (25 + one / (shared + scout + fresh / 2)),
            same_tick_winners=sum(n >= 2 for n in [2, 2]),
        ),
        "replication": dict(
            half_overlap_marginal=(F(58, 100) + F(78, 100)) / 2,
            half_overlap_covariance=F(20, 100) * F(10, 100),
            missing_total_variation=0,
        ),
        "proof-repair": dict(
            stale_filtered_preserves_first=int("old" != "current"),
            stale_unfiltered_demotes_first=int(-1 < 0),
            fresh_demotes_first=int(-1 < 0),
            foreign_receipt_accepted=int(("old", True) == ("current", True)),
        ),
        "ensemble-music": dict(
            emission_dated_probability=prob * accurate + (1 - prob) / 2,
            delivery_dated_probability=accurate,
            corrected_spread_ms=20 * prob * accurate,
        ),
        "supply-chains": dict(
            receipt_position=(8 + 4) + (7 - 4) - 3, lagged_high=F(1, 5) + F(3, 5) * prob
        ),
        "transients": dict(clear_after_outage=clear, retry_value=clear * F(3, 10)),
        "ant-labor": dict(copied_high=F(8, 8 + 2), queue_after_service=max(0, 3 + 4 - 5)),
        "causal-discovery": dict(
            passive_gap=0, intervention_gap=F(3, 5) * (accurate - F(1, 2)), fair_audit_gap=0
        ),
        "transit": dict(
            gain_ready_at_door=transfer - delay,
            gain_ready_after_door=-delay,
            recovery_extra_seconds=8 * 300 + 2 * 600,
        ),
        "precedent": dict(
            issue_probability_after_clue=accurate,
            matched_follow_net_credits=4 * hit - 1,
            cutoff_tokens_withheld=int(10 >= 10),
        ),
    }


def verify(lookup):
    rows = []
    registry = json.loads((Path(__file__).resolve().parents[1] / "registry-v2.json").read_bytes())
    by_case = {row["case"].split("-", 1)[1]:row for row in registry["repositories"] if row["studies"]}
    for name, values in expectations().items():
        repo = by_case[name]["historical"]
        reported = lookup(repo)
        if set(values) != set(reported):
            raise ValueError("different quantities " + repo)
        for key, value in values.items():
            given = reported[key]
            if type(given) not in (float, int) or not isclose(
                given, float(value), abs_tol=1e-10, rel_tol=1e-10
            ):
                raise ValueError(repo + " " + key)
            rows.append(dict(repository=repo, quantity=key, expected=str(value), actual=given))
    return rows


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("siblings", type=Path)
    root = parser.parse_args().siblings
    roster = json.loads((Path(__file__).resolve().parents[1] / "registry-v2.json").read_bytes())
    locations = {r["historical"]: r["repository"] for r in roster["repositories"]}
    print(
        json.dumps(
            verify(
                lambda name: json.loads((root / locations[name] / "evidence/generative.json").read_bytes())[
                    "microcase"
                ]
            ),
            indent=2,
        )
    )

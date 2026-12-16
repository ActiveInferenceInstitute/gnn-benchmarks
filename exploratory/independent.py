"""Reconstruct policy margins and interaction means without loading model code."""

from fractions import Fraction as F
from pathlib import Path
from math import isclose
import json
import sys

HERE = Path(__file__).resolve().parent


def require(ok, where):
    if not ok:
        raise ValueError(where)


def load(p):
    return json.loads(p.read_bytes())


def omissions(values):
    """How many of the worst observations must be retained for the sign to change?

    Keep the least favorable observations first. The longest prefix whose sum is
    nonpositive gives the smallest omission that can erase the original lead.
    """
    total = sum(values)
    if total == 0:
        return 0
    acc = 0
    for index, v in enumerate(sorted(values if total > 0 else (-v for v in values))):
        acc += v
        if acc > 0:
            return len(values) - index if index else None
    raise ValueError("nonzero sum but no strict majority in signed contribution")


def interaction(cells, levels, contexts):
    require(
        len(contexts) == len(set(contexts)) == 2 and len(levels) == len(set(levels)) >= 2,
        "grid shape",
    )
    lookup = {(x["context"], x["value"]): x["gain"][0] for x in cells}
    require(len(lookup) == len(cells) == 2 * len(levels), "incomplete grid")
    baseline, alternate = contexts
    first, last = levels[0], levels[-1]
    return (lookup[alternate, last] - lookup[baseline, last]) - (
        lookup[alternate, first] - lookup[baseline, first]
    )


def audit(parent):
    weights = load(HERE / "margins.json")
    pairs = load(HERE / "interactions.json")
    require(len(pairs) == 10 and pairs.keys() == weights.keys(), "roster")
    for kind, expected in (("interactions", pairs), ("margins", weights)):
        require(load(parent / "gnn-research" / "exploratory" / (kind + ".json")) == expected, kind)
    cells = 0
    seen = set()
    for name, studies in weights.items():
        require(name.startswith("gnn-domain-") and Path(name).name == name, "domain")
        domain = parent / name
        require(studies == load(domain / "exploratory/margins.json"), name)
        for key in ("primary", "second"):
            study = studies[key]
            grid = load(domain / "exploratory" / (key + ".json"))
            ref = load(domain / "evidence" / ("public-" + key + ".json"))
            require(
                grid["n"] == 512
                and grid["labels"] == ref["labels"]
                and grid["exploratory"] is True
                and not grid["smoke"],
                "sample",
            )
            require(
                study["study"] == grid["study"] == ref["study"] and ref["study"] not in seen, "id"
            )
            seen.add(ref["study"])
            require(grid["interaction"] == pairs[name][key], "interaction export")
            value = interaction(grid["cells"], grid["levels"], grid["contexts"])
            require(
                isclose(value, grid["interaction"][0], abs_tol=1e-12, rel_tol=1e-12), "interaction"
            )
            cells += len(grid["cells"])
            for phase in ("stress", "mechanism", "restored"):
                rows = ref["phases"][phase]["rows"]
                require(len(rows) == len({r["seed"] for r in rows}) == 512, "pairs")
                x = study["phases"][phase]
                for measure, part in (("gain", "scores"), ("recovery", "recoveries")):
                    sign = -1 if measure == "gain" and grid["direction"] == "min" else 1
                    q = [sign * (F(r[part][1]) - F(r[part][0])) for r in rows]
                    require(sum(q) / len(q) == F(x[measure]), measure)
                    field = "deletion" if measure == "gain" else "recovery_deletion"
                    require(omissions(q) == x[field]["count"], "deletion bound")
    require(cells == 180 and len(seen) == 20, "coverage")
    return dict(
        studies=len(seen), cells=cells, paired_evaluations=cells * 512, margin_checks=len(seen) * 6
    )


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1]).resolve()), sort_keys=True))

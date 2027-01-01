"""Audit the Validation Edition without importing an experiment or its analysis code."""
import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paired import bound_plan, hex_digest, numeric, read_json, require

N = 512
PHASES = ["mechanism", "stress"]
KEYS = ["primary", "second"]
DOMAIN = ["bees", "replication-design", "proof-repair", "music", "supply-chains",
          "astronomy", "ants", "causal-discovery", "transit", "case-law"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(actual, expected, label="summary"):
    if isinstance(expected, dict):
        require(type(actual) is dict and actual.keys() == expected.keys(), label+" fields")
        for k in expected:
            verify(actual[k], expected[k], label+"."+k)
    elif isinstance(expected, list):
        require(type(actual) is list and len(actual) == len(expected), label+" length")
        for a, b in zip(actual, expected, strict=True):
            verify(a, b, label)
    elif type(expected) is float:
        require(numeric(actual) and math.isclose(actual, expected, abs_tol=1e-11, rel_tol=6e-11), label)
    else:
        require(type(actual) is type(expected) and actual == expected, label)


def stats(x):
    m = math.fsum(x)/len(x)
    return [m, math.sqrt(math.fsum((v-m)**2 for v in x)/(len(x)*(len(x)-1)))]


def posterior(w, losses, t, a):
    n = w + losses
    d = Fraction(n + a, n + t + 2 * a)
    q = Fraction(w + a, n + 2 * a)
    return dict(
        conditional=list(map(float, (w + a, losses + a))),
        decisive=list(map(float, (n + a, t + a))),
        predictive=list(map(float, (d * q, 1 - d, d * (1 - q)))),
        conditional_identified=bool(n),
    )


def labels(identity, salt):
    require(isinstance(salt, str) and re.fullmatch("[0-9a-f]{64}", salt), "invalid draw")
    return [int(hashlib.sha256(f"{identity}:{salt}:{i}".encode()).hexdigest()[:16], 16)
            for i in range(N)]


def phase(rows, seeds, direction):
    verify([r["seed"] for r in rows], seeds, "seed roster")
    require(len(set(seeds)) == len(seeds) and min(seeds) > 60127, "draw overlap")
    names = rows[0]["components"].keys()
    for r in rows:
        require(set(r) == {"actions", "observation", "seed", "components", "score", "gain",
                           "changed", "delta_recovery"}, "row fields")
        a, b = r["actions"]
        require(all(map(hex_digest, (a, b, r["observation"]))) and r["changed"] is (a != b),
                "action digest disagreement")
        x, y = r["score"]
        require(r["components"].keys() == names and all(map(numeric, (
            x, y, r["delta_recovery"], r["gain"], *r["components"].values()))), "numeric endpoint")
        gain = y-x if direction == "max" else x-y
        # Scores, gains and component differences are independently rounded to 11 digits.
        require(abs(gain-r["gain"]) <= 1e-11+6e-11*(abs(x)+abs(y)+abs(gain)), "gain sign/value")
    g = [r["gain"] for r in rows]
    w, losses, t = sum(x>0 for x in g), sum(x<0 for x in g), g.count(0)
    return dict(wins=w, losses=losses, ties=t, n=len(g), gain=stats(g),
                actions_changed=sum(r["changed"] for r in rows),
                recovery=stats([r["delta_recovery"] for r in rows]),
                means=[math.fsum(c)/len(g) for c in zip(*(r["score"] for r in rows), strict=True)],
                endpoints={k: stats([r["components"][k] for r in rows]) for k in names},
                posterior={a: posterior(w, losses, t, Fraction(a)) for a in ("0.5", "1")})


def git(root, *args):
    return subprocess.check_output(["git", "-C", root, *args])


def diagnostics(identity, values):
    targets = {
        "06.primary": dict(mechanism_paths=16384, mechanism_gain=.00023059008,
                           stress_distinct=0., development_distinct=0.),
        "02.primary": dict(paths=64, development_fixed_source=.01088, development_priced_audit=.01848,
                           stress_fixed_source=.0106, stress_priced_audit=.0106),
        "02.second": dict(mechanism_distinct=0.),
        "05.second": dict(delta_discarded=.7890625, delta_recovery=-4.15625,
                          stress_unequal_order_states=0, development_unequal_order_states=0),
        "08.second": dict(boundary_tests=12, corrected_seeds=3, corrected_fallbacks=34,
                          corrected_mse=.04785908048670324),
        "10.second": dict(**{"lag0_missing0.0_graph_error":0., "lag0_missing0.0_recency_error":0.})}
    for k, v in targets.get(identity, {}).items():
        verify(values[k], v, identity+" "+k)
    return targets.get(identity, {})


def audit(repo, entry, key, used):
    plan, design, _ = bound_plan(repo, entry, key)
    sid = entry["id"]+"."+key
    path = repo/"studies"/key
    methods = repo/"vendor/gnn_research"
    frozen = read_json(path/"freeze.json")
    verify(frozen, dict(schema="gnn-independent/v1", study=sid, plan=plan,
           metric=design["unit"], recovery=design["recovery"], orientation=design["direction"],
           arms=[design["baseline"], design["proposal"]], phases=PHASES, n=N,
           primary_contrast="paired signed gain within mechanism, stress and stress minus mechanism",
           inference="mean, paired Monte Carlo SE, symmetric beta shapes 0.5 and 1",
           design=sha(path/"design.json"), runner=sha(methods/"validation.py"),
           statistics=sha(methods/"paired_inference.py"), validator=sha(path/"validation.py"),
           preregistration=sha(path/"validation.md")), sid+" freeze")
    draw = read_json(path/"draw.json")
    ch = draw["registration_commit"]
    require(set(draw)=={"registration_commit","salt","frozen"} and
            re.fullmatch("[0-9a-f]{40}", ch) and draw["frozen"]==sha(path/"freeze.json"), "draw")
    baseline = read_json(repo/"baseline.json")
    for rel in (f"studies/{key}/freeze.json", f"studies/{key}/draw.json", f"evidence/validation-{key}.json"):
        require(sha(repo/rel)==baseline["files"][rel], "historical evidence changed")
    if subprocess.run(["git","-C",repo,"cat-file","-e",ch+"^{commit}"],capture_output=True).returncode==0:
        git(repo, "merge-base", "--is-ancestor", ch, "HEAD")
        require(git(repo, "show", ch+f":studies/{key}/freeze.json") == (path/"freeze.json").read_bytes()
                and not git(repo,"ls-tree",ch,"--",f"studies/{key}/draw.json",f"evidence/validation-{key}.json"),
                "registration history")
    roster = labels(sid, draw["salt"])
    require(used.isdisjoint(roster), "cross-study draw collision")
    used.update(roster)
    file = repo/"evidence"/f"validation-{key}.json"
    data = read_json(file)
    require(data["study"]==sid and data["freeze"]==draw["frozen"] and
            data["draw"]==sha(path/"draw.json") and set(data["phases"])==set(PHASES), "ledger binding")
    ties, gains = [], []
    for name in PHASES:
        payload = data["phases"][name]
        rows = payload["rows"]
        expected = phase(rows, roster, design["direction"])
        verify(payload["summary"], expected, sid+" "+name)
        gains.append([r["gain"] for r in rows])
        if expected["ties"] == N:
            ties.append(name)
    verify(data["shift"], stats([b-a for a, b in zip(*gains, strict=True)]), sid+" shift")
    side = repo/"evidence"/f"diagnostics-{key}.json"
    return dict(study=sid, ledger_sha256=sha(file), diagnostics_sha256=sha(side),
                controls=diagnostics(sid, read_json(side)), all_ties=ties, shift=data["shift"])


def run(root):
    registry = read_json(root/"gnn-benchmarks"/"registry-v2.json")
    verify(read_json(root/"gnn-research"/"registry-v2.json"), registry, "registry mismatch")
    roster = registry["repositories"]
    domains = {e["id"]: e for e in roster if e["studies"]}
    require(len(roster)==12 and len(domains)==10 and registry["schema"]=="gnn-registry/v2", "registry")
    used, results = set(), []
    for i, slug in enumerate(DOMAIN, 1):
        entry = domains[f"{i:02}"]
        require(entry["repository"]=="gnn-domain-"+slug and entry["studies"]==KEYS, "registry identity")
        for key in KEYS:
            results.append(audit(root/entry["repository"], entry, key, used))
    return dict(schema="gnn-independent-audit/v1", studies=results, unique_seeds=len(used),
                phases=2*len(results), paired_rows=2*len(used), posteriors=4*len(results),
                tied_phases=sum(len(x["all_ties"]) for x in results))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    print(json.dumps(run(parser.parse_args().root), sort_keys=True, allow_nan=False))

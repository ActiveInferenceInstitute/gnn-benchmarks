"""Audit the public paired ledgers using only the standard library and local Git.

Run with the parent of the twelve full sibling clones as the sole argument.
No study, inference engine or shared method is imported. Recorded observations,
decisions and scores are inputs to this audit. Use engine replay to check how
they were generated. Git ancestry checks ordering, not wall time or randomness.
"""

import argparse
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys

REGISTRY = "9ccaa66fd2f33e745021feb582c0b8785ea39e1e122dce92bac34b46beb1ddfb"
DOMAINS = (
    "bees",
    "replication-design",
    "proof-repair",
    "music",
    "supply-chains",
    "astronomy",
    "ants",
    "causal-discovery",
    "transit",
    "case-law",
)
KEYS = ("primary", "second")
PHASES = ("mechanism", "stress", "restored")
N = 512
PRIORS = (0.5, 1.0)


class Mismatch(ValueError):
    """An independently derived fact disagreed with the release."""


def check(ok, where):
    if not ok:
        raise Mismatch(where)


def number(x):
    return type(x) in (float, int) and math.isfinite(x)


def hex_id(x, size=64):
    return (
        isinstance(x, str)
        and len(x) == size
        and re.fullmatch("[0-9a-f]+", x) is not None
    )


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return (
        json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            allow_nan=False,
            separators=(",", ":"),
        )
        + "\n"
    ).encode()


def parse(raw):
    def unique(pairs):
        result = dict(pairs)
        check(len(result) == len(pairs), "duplicate JSON key")
        return result

    def finite(s):
        x = float(s)
        check(math.isfinite(x), "nonfinite JSON value")
        return x

    return json.loads(
        raw.decode(),
        object_pairs_hook=unique,
        parse_float=finite,
        parse_constant=finite,
    )


def data(root, rel):
    p = root / rel
    check(
        p.is_relative_to(root) and p.resolve() == p and p.is_file(),
        f"missing or indirect file {rel}",
    )
    return p.read_bytes()


def git(repo, *args):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", repo, *args], stderr=subprocess.PIPE
    )


class Snapshot:
    """Compare bytes against a tree independently of the worktree index."""

    def __init__(self, repo, commit):
        self.repo = repo
        check(hex_id(commit, 40), "commit id")
        git(repo, "merge-base", "--is-ancestor", commit, "HEAD")
        self.blobs = {}
        for entry in git(repo, "ls-tree", "-r", "-z", commit).split(b"\0"):
            if entry:
                meta, name = entry.decode().split("\t", 1)
                mode, kind, obj = meta.split()
                self.blobs[name] = (mode, kind, obj)
        for k in KEYS:
            for rel in [
                f"studies/{k}/public-draw.json",
                f"evidence/public-{k}.json",
                *(f"evidence/rx-{k}-{a}.json" for a in PRIORS),
            ]:
                check(rel not in self.blobs, f"premature evidence {rel}")
        self.bound = {}

    def read(self, rel):
        raw = data(self.repo, rel)
        check(rel in self.blobs, f"unregistered file {rel}")
        mode, kind, obj = self.blobs[rel]
        content = b"blob %d\0" % len(raw) + raw
        check(
            mode in ("100644", "100755")
            and kind == "blob"
            and hashlib.sha1(content, usedforsecurity=False).hexdigest() == obj,
            f"source drift {rel}",
        )
        self.bound[rel] = sha(raw)
        return raw

    def json(self, rel):
        return parse(self.read(rel))

    def locks(self):
        engine = self.json("round.lock.json")
        methods = self.json("methods.lock.json")
        for prefix, files in (
            ("", engine["files"]),
            ("vendor/gnn_research/", methods["files"]),
            ("formal/", methods["lean"]),
        ):
            for path, h in files.items():
                check(sha(self.read(prefix + path)) == h, f"locked source {path}")


def model_plan(snap, key, sid, design):
    folder = f"studies/{key}/"
    files = dict(
        model=folder + "model.gnn.md",
        record=folder + "model.record.json",
        operator=folder + "operators.py",
        settings=f"settings/{key}.json",
    )
    binding = snap.json(folder + "binding.json")
    hashes = {k: sha(snap.read(path)) for k, path in files.items()}
    check(
        binding["schema"] == "gnn-study/v1"
        and binding["files"] == hashes
        and binding["id"] == sid
        and binding["key"] == key,
        "binding",
    )
    record = snap.json(files["record"])
    check(
        record["schema"] == "gnn-model-record/v1"
        and record["source"]["sha256"] == "sha256:" + hashes["model"]
        and record["gnn"] == binding["reader"]
        and record["compliant"] is True
        and record["parse"]["success"] is True,
        "model record",
    )
    model = record["model"]
    variables = [v["name"] for v in model["variables"]]
    roles = model["ontology"]
    inverse = {role: name for name, role in roles.items()}
    check(
        len(variables) == len(inverse) == 4 and set(variables) == set(roles),
        "model roles",
    )
    nodes = [inverse[k] for k in ("HiddenState", "Observation", "Action", "Outcome")]
    edges = model["connections"]
    expected = [
        dict(type="directed", sources=[nodes[i]], targets=[nodes[j]])
        for i, j in ((0, 1), (1, 2), (2, 3), (0, 3))
    ]
    check(len(edges) == 4 and all(e in edges for e in expected), "information flow")
    params = {p["name"]: p["value"] for p in model["parameters"]}
    settings = snap.json(files["settings"])
    check(
        len(params) == len(model["parameters"])
        and all(map(number, params.values()))
        and params == design["parameters"]
        and settings == design["settings"],
        "settings",
    )
    allocation = binding.get(
        "allocation",
        dict(development=[10000, 64], mechanism=[60000, 128], stress=[60000, 128]),
    )
    return dict(
        binding=binding,
        nodes=nodes,
        parameters=params,
        settings=settings,
        allocation=allocation,
        engine=snap.bound["public_core/gnn_execute/study.py"],
    )


def protocol(snap, key, sid, reg):
    folder = f"studies/{key}/"
    design = snap.json(folder + "design.json")
    plan = model_plan(snap, key, sid, design)
    restore = snap.json(folder + "intervention.json")
    factor = restore["factor"]
    default, stress = [
        (plan["parameters"] | plan["settings"][phase])[factor] for phase in PHASES[:2]
    ]
    check(
        default != stress and design["direction"] in ("min", "max"),
        "intervention or direction",
    )
    paths = [
        folder + f
        for f in (
            "binding.json",
            "design.json",
            "intervention.json",
            "validation.py",
            "jax_policy.py",
        )
    ]
    if (snap.repo / folder / "channel.py").exists():
        paths.append(folder + "channel.py")
    paths.extend(
        (
            "docs/registration.md",
            "scripts/generative.py",
            "round.lock.json",
            "methods.lock.json",
            "run.sh",
        )
    )
    paths.extend(
        str(p.relative_to(snap.repo))
        for p in (snap.repo / "src").rglob("*.py")
        if p.is_file()
    )
    spec = dict(
        schema="gnn-preregistration/v2",
        study=sid,
        plan=sha(canonical(plan)),
        n=N,
        scenarios=list(PHASES),
        inputs={rel: sha(snap.read(rel)) for rel in paths},
        intervention=dict(restore, stress=stress, restored=default),
        **{
            name: design[name]
            for name in (
                "question",
                "unit",
                "direction",
                "baseline",
                "proposal",
                "recovery",
            )
        },
    )
    raw = snap.read(folder + "protocol.json")
    check(raw == canonical(spec), "protocol reconstruction")
    check(
        reg
        == dict(
            repository=snap.repo.name,
            commit=reg["commit"],
            protocol=sha(raw),
            factor=factor,
            question=restore["question"],
        ),
        "catalogue entry",
    )
    return spec


def read_labels(snap, sid, key, reg):
    raw = data(snap.repo, f"studies/{key}/public-draw.json")
    draw = parse(raw)
    salt = draw["salt"]
    check(hex_id(salt), "draw salt")
    check(datetime.fromisoformat(draw["recorded"]).tzinfo is not None, "draw timestamp")
    prefix = f"public-v2/{sid}/{salt}/"
    labels = [int(sha((prefix + str(i)).encode())[:16], 16) for i in range(N)]
    check(len(set(labels)) == N and min(labels) > 60127, "duplicate or reserved labels")
    check(
        draw
        == dict(
            study=sid,
            commit=reg["commit"],
            protocol=reg["protocol"],
            salt=salt,
            labels=sha(canonical(labels)),
            recorded=draw["recorded"],
        ),
        "draw record",
    )
    old = snap.json(f"evidence/validation-{key}.json")
    previous = [r["seed"] for r in old["phases"]["mechanism"]["rows"]]
    check(
        previous == [r["seed"] for r in old["phases"]["stress"]["rows"]]
        and len(set(previous)) == len(previous) == N,
        "previous labels",
    )
    return labels, previous, sha(raw)


def match(actual, expected, label, *, native=False):
    """Exact discrete fields. Permit only roundoff for derived real moments."""
    if isinstance(expected, dict):
        check(
            type(actual) is dict and actual.keys() == expected.keys(), label + " keys"
        )
        for k, v in expected.items():
            match(actual[k], v, label + "." + k, native=native)
    elif isinstance(expected, list):
        check(type(actual) is list and len(actual) == len(expected), label + " length")
        for i, (x, y) in enumerate(zip(actual, expected, strict=True)):
            match(x, y, f"{label}[{i}]", native=native)
    elif type(expected) is float:
        check(
            number(actual)
            and math.isclose(
                actual,
                expected,
                rel_tol=0.0 if native else 1e-12,
                abs_tol=1e-12 if native else 1e-14,
            ),
            label,
        )
    else:
        check(type(actual) is type(expected) and actual == expected, label)


def moments(values):
    n = len(values)
    center = math.fsum(values) / n
    return [
        center,
        math.sqrt(math.fsum((x - center) ** 2 for x in values) / (n * (n - 1))),
    ]


def posterior(wins, ties, losses, prior):
    # First fit decisive vs tied. The win fraction uses only decisive pairs.
    decisive = (wins + losses + prior) / (wins + ties + losses + 2 * prior)
    return dict(
        decisive=[wins + losses + prior, ties + prior],
        conditional=[wins + prior, losses + prior],
        conditional_identified=bool(wins + losses),
        predictive=[
            decisive * (wins + prior) / (wins + losses + 2 * prior),
            (ties + prior) / (wins + ties + losses + 2 * prior),
            decisive * (losses + prior) / (wins + losses + 2 * prior),
        ],
    )


def analyze(rows, labels, direction):
    check(type(rows) is list and len(rows) == len(labels), "phase size")
    deltas = []
    rec = []
    changed = changed_ties = 0
    for row, seed in zip(rows, labels, strict=True):
        check(
            set(row)
            == {
                "seed",
                "inputs",
                "actions",
                "changed",
                "scores",
                "recoveries",
                "gain",
                "recovery",
            },
            "row fields",
        )
        check(type(row["seed"]) is int and row["seed"] == seed, "label order")
        actions = row["actions"]
        check(
            hex_id(row["inputs"])
            and type(actions) is list
            and len(actions) == 2
            and all(map(hex_id, actions)),
            "trace hashes",
        )
        diff = actions[0] != actions[1]
        check(row["changed"] is diff, "action flag")
        for name in ("scores", "recoveries"):
            pair = row[name]
            check(
                type(pair) is list and len(pair) == 2 and all(map(number, pair)),
                "arm values",
            )
        # Integer-ratio subtraction preserves the order of adjacent large scores.
        left, right = row["scores"]
        p, q = left.as_integer_ratio()
        r, s = right.as_integer_ratio()
        num = (r * q - p * s) * (1 if direction == "max" else -1)
        den = q * s
        delta = num // den if num % den == 0 else num / den
        recovery = row["recoveries"][1] - row["recoveries"][0]
        check(number(row["gain"]) and row["gain"] == delta, "oriented gain")
        check(
            number(row["recovery"]) and row["recovery"] == recovery,
            "recovery difference",
        )
        check(
            diff or (delta == recovery == 0),
            "different outcomes under identical actions",
        )
        changed += diff
        changed_ties += diff and delta == 0
        deltas.append(delta)
        rec.append(recovery)
    wins = sum(d > 0 for d in deltas)
    ties = deltas.count(0)
    losses = len(deltas) - wins - ties
    summary = dict(
        n=len(rows),
        wins=wins,
        ties=ties,
        losses=losses,
        changed=changed,
        changed_ties=changed_ties,
        gain=moments(deltas),
        recovery=moments(rec),
        priors={str(a): posterior(wins, ties, losses, a) for a in PRIORS},
    )
    return summary, deltas


def analyze_ledger(ledger, spec, labels):
    check(
        set(ledger)
        == {"schema", "study", "labels", "protocol", "phases", "shift", "restoration"}
        and ledger["schema"] == "gnn-public-pairs/v2"
        and ledger["study"] == spec["study"]
        and ledger["labels"] == sha(canonical(labels))
        and ledger["protocol"] == sha(canonical(spec)),
        "evidence binding",
    )
    check(set(ledger["phases"]) == set(PHASES), "phase names")
    summaries = {}
    gains = []
    for name in PHASES:
        phase = ledger["phases"][name]
        check(set(phase) == {"rows", "summary"}, "phase keys")
        summaries[name], values = analyze(phase["rows"], labels, spec["direction"])
        match(phase["summary"], summaries[name], name)
        gains.append(values)

    def paired(before, after):
        return moments([a - b for b, a in zip(before, after, strict=True)])

    shift = paired(gains[0], gains[1])
    restoration = paired(gains[1], gains[2])
    match(ledger["shift"], shift, "shift")
    match(ledger["restoration"], restoration, "restoration")
    return dict(phases=summaries, shift=shift, restoration=restoration)


def channels(design, spec):
    """Reconstruct only the six controlled categorical models in the registry."""
    sid = spec["study"]
    binary = {
        "05.primary": ("purchased-at-snapshot", "accuracy", [0]),
        "06.primary": ("released-first-exposure", "accuracy", [1]),
        "07.primary": ("detected-weak-contact", "weak_noisy", [1, 0]),
        "10.primary": ("opened-opinion-clues", "clue_accuracy", [1, 1]),
    }
    output = []
    for phase in sorted(PHASES):
        state = "stress" if phase == "restored" else phase
        p = design["parameters"] | design["settings"][state]
        if phase == "restored":
            intervention = spec["intervention"]
            p[intervention["factor"]] = intervention["restored"]
        stay = p["persistence"] if sid == "07.primary" else 1.0
        if sid in binary:
            label, parameter, obs = binary[sid]
            a = p[parameter]
            law = [[a, 1 - a], [1 - a, a]]
        elif sid == "02.second":
            label, obs = "registered-track-zero", [2, 0]
            law = [[], [], []]
            for q in (0.5 - p["signal"], 0.5 + p["signal"]):
                plus, minus = q * p["publish_positive"], (1 - q) * p["publish_negative"]
                for row, value in zip(
                    law, [plus, minus, 1 - plus - minus], strict=True
                ):
                    row.append(value)
        elif sid == "08.primary":
            label, obs = "actual-compliance", [3, 1]
            law = []
            a = p["accuracy"]
            c = p["compliance"]
            for audit in (0, 1):
                absent = (1 - c) * ((1 - a) if audit else a)
                present = c * (a if audit else (1 - a))
                for sign in (-1, 1):
                    law.append(
                        [
                            absent * 0.5 + present * 0.5,
                            absent * 0.5 + present * (0.5 + sign * p["strength"]),
                        ]
                    )
        else:
            return []
        output.append(
            dict(
                generated_model=f"{sid}/{phase}/{label}",
                prior=[0.5, 0.5],
                likelihood=law,
                observations=obs,
                transition=[[stay, 1 - stay], [1 - stay, stay]],
            )
        )
    return output


def enumerate_posteriors(case):
    """Direct finite-state path summation for prefixes and the complete sequence."""
    import itertools

    obs = case["observations"]

    def distribution(t, stop):
        mass = [0.0, 0.0]
        for path in itertools.product((0, 1), repeat=stop):
            likelihood = math.prod(
                case["likelihood"][obs[i]][path[i]] for i in range(stop)
            )
            prior = case["prior"][path[0]]
            for i in range(1, stop):
                prior *= case["transition"][path[i]][path[i - 1]]
            mass[path[t]] += likelihood * prior
        return [v / sum(mass) for v in mass]

    return dict(
        generated_model=case["generated_model"],
        worker_posteriors=[distribution(t, t + 1) for t in range(len(obs))],
        smoothed_posteriors=[distribution(t, len(obs)) for t in range(len(obs))],
    )


def verify_native(snap, key, spec, analysis, ledger_hash):
    sid = spec["study"]
    cases = channels(snap.json(f"studies/{key}/design.json"), spec)
    check(
        bool(cases) == (f"studies/{key}/channel.py" in spec["inputs"]),
        "channel coverage",
    )
    checks = [enumerate_posteriors(case) for case in cases]
    for a in PRIORS:
        raw = data(snap.repo, f"evidence/rx-{key}-{a}.json")
        rx = parse(raw)
        rows = []
        fits = []
        for ph in sorted(PHASES):
            stats = analysis["phases"][ph]
            rows.append(
                dict(
                    study=sid,
                    phase=ph,
                    shape=a,
                    **{k: stats[k] for k in ("wins", "losses", "ties")},
                )
            )
            fit = stats["priors"][str(a)]
            fits.append(
                dict(
                    study=sid,
                    phase=ph,
                    **{k: fit[k] for k in ("conditional", "decisive", "predictive")},
                )
            )
        check(
            rx["ledger"] == ledger_hash
            and rx["study"] == sid
            and rx["sample"] == "registered"
            and rx["backend"] == "rxinfer"
            and rx["prior"] == a,
            "RxInfer evidence binding",
        )
        check(
            rx["worker"] == snap.bound["vendor/gnn_research/rx/worker.jl"]
            and rx["project"] == snap.bound["vendor/gnn_research/rx/Manifest.toml"],
            "RxInfer project",
        )
        check(
            rx["input_sha256"] == sha(canonical(dict(rows=rows, filters=cases))),
            "RxInfer input binding",
        )
        match(rx["result"]["results"], fits, "RxInfer posterior")
        match(rx["result"]["filters"], checks, "RxInfer channels", native=True)
    return len(cases)


def corruption_tests(ledger, spec, labels):
    """Exercise the checker with single in-memory faults in verified evidence."""
    rejected = []

    def reject(name, operation, *args):
        try:
            operation(*args)
        except Mismatch:
            rejected.append(name)
        else:
            raise Mismatch("undetected corruption: " + name)

    def mutate(target, key, value, name):
        old = target[key]
        try:
            target[key] = value
            reject(name, analyze_ledger, ledger, spec, labels)
        finally:
            target[key] = old

    row = ledger["phases"]["mechanism"]["rows"][0]
    summary = ledger["phases"]["mechanism"]["summary"]
    mutate(ledger, "protocol", "0" * 64, "protocol")
    mutate(ledger, "labels", "0" * 64, "draw digest")
    mutate(row, "seed", labels[1], "mispaired row")
    mutate(row, "changed", not row["changed"], "changed action")
    mutate(row, "inputs", "short", "observation digest")
    mutate(row, "gain", row["gain"] + 1, "gain")
    mutate(row["scores"], 0, row["scores"][0] + 1, "score")
    mutate(row["recoveries"], 1, row["recoveries"][1] + 1, "recovery")
    mutate(row["scores"], 0, True, "boolean score")
    mutate(summary, "ties", summary["ties"] + 1, "ties")
    mutate(summary, "changed_ties", summary["changed_ties"] + 1, "changed ties")
    for name in ("gain", "recovery"):
        mutate(summary[name], 1, summary[name][1] + 1, name + " SE")
    for name in ("shift", "restoration"):
        for k in (0, 1):
            mutate(ledger[name], k, ledger[name][k] + 1, f"{name}[{k}]")
    for a, prior in summary["priors"].items():
        for field in ("decisive", "conditional", "predictive"):
            mutate(prior[field], 0, prior[field][0] + 1, a + " " + field)
        mutate(
            prior,
            "conditional_identified",
            not prior["conditional_identified"],
            a + " identified",
        )
    reject("nonfinite", parse, b'{"x":1e400}')
    reject("duplicate key", parse, b'{"x":0,"x":1}')
    # Independent hand-calculated controls, including a tie after an action change.
    trial = dict(
        row,
        actions=["0" * 64, "1" * 64],
        changed=True,
        scores=[2**55, 2**55 + 1],
        recoveries=[0, 1],
        recovery=1,
        gain=-1,
    )
    tie = dict(trial, seed=labels[1], scores=[0, 0], gain=0)
    control, values = analyze([trial, tie], labels[:2], "min")
    check(
        values == [-1, 0]
        and control["gain"] == [-0.5, 0.5]
        and control["changed_ties"] == 1,
        "precision and ties control",
    )
    check(not posterior(0, N, 0, 0.5)["conditional_identified"], "all-tie control")
    return rejected


def audit(root):
    root = root.resolve()
    for repo in ("gnn-benchmarks", "gnn-research"):
        raw = data(root, f"{repo}/registrations.json")
        check(sha(raw) == REGISTRY, "registered catalogue drift")
    catalog = parse(raw)
    check(
        set(catalog)
        == {f"{i:02d}.{k}" for i in range(1, len(DOMAINS) + 1) for k in KEYS},
        "catalogue roster",
    )
    studies = {}
    used = set()
    previous = set()
    probes = 0
    sources = 0
    rejected = []
    for i, domain in enumerate(DOMAINS, 1):
        idx = f"{i:02d}"
        repo = root / ("gnn-domain-" + domain)
        check(
            repo.resolve() == repo and (repo / ".git").exists(),
            repo.name + " requires a Git checkout",
        )
        revision = catalog[idx + ".primary"]["commit"]
        snapshot = Snapshot(repo, revision)
        meta = snapshot.json("domain.json")
        check(
            meta["id"] == idx
            and meta["repository"] == repo.name
            and meta["studies"] == list(KEYS),
            "domain metadata",
        )
        snapshot.locks()
        for key in KEYS:
            sid = idx + "." + key
            try:
                reg = catalog[sid]
                check(reg["commit"] == revision, "registration revision")
                spec = protocol(snapshot, key, sid, reg)
                labels, old, draw_hash = read_labels(snapshot, sid, key, reg)
                check(
                    used.isdisjoint(labels) and previous.isdisjoint(old),
                    "overlapping labels",
                )
                used.update(labels)
                previous.update(old)
                blob = data(repo, f"evidence/public-{key}.json")
                ledger = parse(blob)
                stats = analyze_ledger(ledger, spec, labels)
                probes += verify_native(snapshot, key, spec, stats, sha(blob))
                if not rejected:
                    rejected = corruption_tests(ledger, spec, labels)
                studies[sid] = dict(
                    repository=repo.name,
                    commit=revision,
                    protocol=reg["protocol"],
                    ledger=sha(blob),
                    draw=draw_hash,
                    labels=ledger["labels"],
                    **stats,
                )
            except (
                ValueError,
                TypeError,
                KeyError,
                IndexError,
                ArithmeticError,
            ) as exc:
                raise Mismatch(f"{sid}: {exc}") from exc
        sources += len(snapshot.bound)
    check(used.isdisjoint(previous), "reused validation label")
    size = len(studies)
    return dict(
        schema="gnn-public-audit/v1",
        ok=True,
        registry=REGISTRY,
        studies=studies,
        domains=len(DOMAINS),
        study_count=size,
        paired_rows=2 * len(used),
        ablation_rows=len(used),
        unique_labels=len(used),
        previous_labels=len(previous),
        settings=size * len(PHASES),
        posteriors=size * len(PHASES) * len(PRIORS),
        categorical_probes=probes,
        source_files=sources,
        rejected_corruptions=rejected,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("siblings", type=Path)
    args = parser.parse_args()
    try:
        result = audit(args.siblings)
    except subprocess.CalledProcessError:
        result = dict(
            ok=False,
            error="Git ancestry check failed. Use full clones with protocol history.",
        )
    except (
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        ArithmeticError,
        OSError,
    ) as exc:
        result = dict(ok=False, error=str(exc))
    sys.stdout.buffer.write(canonical(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

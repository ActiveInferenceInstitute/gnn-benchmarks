"""Offline, isolated crosswalk of the published readers, bridge and binary sensing law."""
import argparse
from fractions import Fraction
from hashlib import sha256
from importlib.metadata import version
from itertools import product
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
CORE = "Generalized_Notation_Notation"
ONTOLOGY = "Active_Inference_Ontology"
FEP = "fep_formal"
READERS = (
    "7a50479c0f899f95022b224432092f01a789c354",
    "7849ea84edc5abe82a988590a6cf39d62f5fa559",
    "736e74491ccecaa41101e4b117582be36122f09c",
)
ORIGINAL = "65363ceda82a1ee5e048e307bef96078de625829"
PIN = "4891a2110c355c7581cf171f9724423d4bf561fc"
PROOF = "be32b8e6daf0eeed1972381a26e863d8ae6eb629"


def require(condition, label):
    if not condition:
        raise ValueError(label)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def archive(repository, commit, dest, paths):
    dest.mkdir()
    options = ["git", "--no-optional-locks", "-C", repository, "archive", "--format=tar", commit, "--"]
    with subprocess.Popen(options + paths, stdout=subprocess.PIPE) as proc:
        with tarfile.open(fileobj=proc.stdout, mode="r|") as tar:
            tar.extractall(dest, filter="data")
        require(proc.wait()==0, "git archive failed")


def check_ontology(base):
    import jsonschema
    import ontology
    require(Path(ontology.__file__).resolve() == base/"scripts/ontology.py", "ontology origin")
    config = ontology.load_config()
    paths = ontology.configured_paths(config)
    b = read(paths["gnn_terms"])
    src, exported = read(paths["source"]), read(paths["export"])
    schema = read(paths["gnn_terms_schema"])
    jsonschema.Draft202012Validator(schema).validate(b)
    require(ontology.build_export(src, config, paths["source"]) == exported, "export drift")
    require(ontology.gnn_terms_document(src, config, paths)==b, "bridge regeneration")
    require(not ontology.gnn_terms_contract_errors(b, src, exported, paths), "bridge mismatch")
    # A schema-valid but inaccurate count must fail cross-document validation.
    wrong = b | {"counts":b["counts"] | {"terms": b["counts"]["terms"]+1}}
    require(bool(ontology.gnn_terms_contract_errors(wrong, src, exported, paths)), "undetected count edit")
    return dict(commit=PIN, release=b["release"], counts=b["counts"],
                bridge=digest(paths["gnn_terms"]), validator=digest(Path(ontology.__file__)),
                source=digest(paths["source"]), export=digest(paths["export"]),
                schema=digest(paths["gnn_terms_schema"]), negative_control=True)


def records(source, repos, bridge):
    from gnn import model_record
    require(Path(model_record.__file__).resolve() == source/"src/gnn/model_record.py", "reader origin")
    ref = read(source/"src/gnn/ontology/ontology-pin.json")
    require(ref["sha256"] == bridge["bridge"] == digest(source/ref["copy"]) and
            ref["sourceSha256"] == bridge["source"] and ref["exportSha256"] == bridge["export"],
            "source bridge provenance")
    vocab = read(source/ref["copy"])
    vocabulary = vocab["terms"]
    by_id = {term["id"]: name for name, term in vocabulary.items()}
    entries = read(repos/"gnn-research/registry-v2.json")["repositories"]
    labels, rows = {}, []
    for entry in entries:
        for study in entry["studies"]:
            slot = repos/entry["repository"]/"studies"/study
            old = read(slot/"model.record.json")
            live = json.loads(json.dumps(model_record.read_model(slot/"model.gnn.md"), allow_nan=False))
            name = entry["id"]+"."+study
            require(old["gnn"] == {"commit": ORIGINAL, "version": "2026.12.12"} and
                    live["gnn"] == {"commit":None, "version": old["gnn"]["version"]}, "distribution")
            require(live | {"gnn":old["gnn"]} == old and live["compliant"] and
                    live["source"]["sha256"] == "sha256:"+digest(slot/"model.gnn.md"), name)
            resolved = live["ontology_resolution"]
            require(resolved["verified"] and resolved["sha256"] == bridge["bridge"] and
                    set(resolved["labels"]) == {"HiddenState", "Observation", "Action", "Outcome"}, name)
            for role, rec in resolved["labels"].items():
                if role == "Outcome":
                    require(role not in vocab["declared"] and vocabulary[role]["id"] == "term-outcome"
                            and rec == dict(status="not_declared", identifier=None, ontology_term=None),
                            "unexpected Outcome resolution")
                    labels[role] = None
                    continue
                require(rec["status"]=="resolved" and by_id[rec["identifier"]] == rec["ontology_term"], role)
                labels[role] = rec["identifier"]
            rows.append(dict(study=name, source=digest(slot/"model.gnn.md"), reference=digest(slot/"model.record.json")))
    require(len(rows)==len({r["study"] for r in rows})==20, "study count")
    return dict(records=rows, roles=labels, declared_resolved=60, not_declared=20,
                canonical_candidate=dict(Outcome="term-outcome"), historical_commit=ORIGINAL,
                historical_bridge=ref["commit"], version="2026.12.12")


def sensing(source, proof):
    from gnn.analysis import finite_energy
    from check_binary_observation import check
    require(Path(finite_energy.__file__).resolve()==source/"src/gnn/analysis/finite_energy.py", "sensing origin")
    require(Path(sys.modules[check.__module__].__file__).resolve()==proof/"check_binary_observation.py", "FEP origin")
    # One terminal state for each (initial bit, action) with identity emission.
    transition = [[[int(2*s+u==z) for u in (0,1)] for s in (0,1)] for z in range(4)]
    errors = dict(preference=0., terminal_efe=0., costs=0., channel=0.)
    count = useful = informative_zero = 0
    for table in product(range(-2,3),repeat=4):
        log_z = math.log(sum(math.exp(-n) for n in table))
        for i in range(4,9):
            a = Fraction(i,8)
            check(table,a)
            paths = [sum(table[2*s+policy[y]]*(a if s==y else 1-a)/2
                         for s,y in product((0,1),repeat=2))
                     for policy in product((0,1),repeat=2)]
            fixed = min(paths[0],paths[-1])
            value = fixed-min(paths)
            d0, d1 = table[1]-table[0],table[3]-table[2]
            formula = max(0,(2*a-1)*abs(d1-d0)-abs(d1+d0))/4
            require(value==formula,"rational disagreement")
            q = float(a)
            report = [[q,1-q],[1-q,q]]
            out = finite_energy.evaluate_sensing(report,transition,[.5,.5],[-t for t in table])
            mi = sum(r*math.log(2*r) for r in report[0] if r)
            errors["preference"] = max(errors["preference"],abs(out.preference.gain-float(value)))
            errors["terminal_efe"] = max(errors["terminal_efe"],abs(out.efe.gain+mi-float(value)))
            errors["channel"] = max(errors["channel"],abs(out.mutual_information-mi))
            errors["costs"] = max(errors["costs"],abs(out.preference.fixed-log_z-float(fixed)),
                                  abs(out.preference.observed-log_z-float(min(paths))))
            count += 1
            useful += int(value>0)
            informative_zero += int(a>Fraction(1,2) and value==0)
    require(count==3125 and max(errors.values())<1e-12,"binary crosswalk")
    return dict(combinations=count, policies_per_case=4, positive=useful,
                informative_zero=informative_zero, max_abs_error=errors,
                sensing_sha256=digest(Path(finite_energy.__file__)), fep_commit=PROOF,
                formula_sha256=digest(proof/"BinaryObservation.lean"),
                enumeration_sha256=digest(proof/"check_binary_observation.py"))


def child(base, repos):
    source = base/"core"
    proof = base/"proof/specs/mathematical-foundations"
    sys.path[:0] = [str(source/"src"),str(base/"ontology/scripts"),str(proof)]
    bridge = check_ontology(base/"ontology")
    outcome = dict(ontology=bridge, crosswalk=records(source,repos,bridge),
                   sensing=sensing(source,proof), reader_sha256=digest(source/"src/gnn/model_record.py"))
    for name, module in sys.modules.items():
        if name=="gnn" or name.startswith("gnn."):
            loc = getattr(module, "__file__", None)
            if loc:
                require(Path(loc).resolve().is_relative_to(source/"src/gnn"),"mixed GNN imports")
    print(json.dumps(outcome, sort_keys=True, allow_nan=False))


def run(public, repos):
    require(sys.version_info[:2]==(3,14), "use Python 3.14")
    receipts = []
    for revision in READERS:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            archive(public/CORE,revision,base/"core",["src/gnn","pyproject.toml"])
            archive(public/ONTOLOGY,PIN,base/"ontology",["GNN","ontology.json","ontology.source.json",
                                                        "ontology.toml","scripts","schemas"])
            archive(public/FEP,PROOF,base/"proof",["specs/mathematical-foundations"])
            cmd = [sys.executable,"-I","-B",__file__,"--child",base,"--repos",repos.resolve()]
            raw = subprocess.check_output(cmd, cwd=base, env=dict(os.environ,OPENBLAS_NUM_THREADS="1"))
            receipts.append(json.loads(raw) | {"commit":revision})
    a = receipts[0]
    for other in receipts[1:]:
        for key in ("ontology", "crosswalk", "sensing"):
            require(a[key] == other[key], f"core disagreement {key} at {other['commit']}")
    return dict(schema="gnn-reader-qualification/v1", python=sys.version.split()[0],
                numpy=version("numpy"), jsonschema=version("jsonschema"), checker=digest(Path(__file__)),
                readers=[{k:r[k] for k in ("commit","reader_sha256")} for r in receipts],
                ontology=a["ontology"], crosswalk=a["crosswalk"], sensing=a["sensing"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public",type=Path)
    parser.add_argument("--repos",type=Path,default=HERE.parents[1]/"Domain-Repositories")
    parser.add_argument("--child",type=Path,help=argparse.SUPPRESS)
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    if args.child:
        child(args.child,args.repos)
    elif args.public:
        result = run(args.public,args.repos)
        if args.check:
            require(result==read(HERE/"qualified.json"),"retained evidence differs")
            print(f"Verified {len(READERS)} readers, 20 records each, 60 resolved roles, 20 undeclared outcomes and 3125 binary cases each.")
        else:
            print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    else:
        parser.error("--public is required")

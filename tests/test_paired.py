import copy
import tempfile
import unittest
from pathlib import Path

import paired


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(paired.encode(value))


class PairedAuditTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.entry = dict(id="07", repository="gnn-domain-test", studies=["primary", "second"])
        write_json(self.root / "domain.json", self.entry)
        self.prepare_study("primary")
        self.prepare_study("second")

    def prepare_study(self, key):
        study = self.root / "studies" / key
        study.mkdir(parents=True)
        model = study / "model.gnn.md"
        model.write_text(f"Test model {key}\n")
        operator = study / "operators.py"
        design = dict(name="Variable doses", direction="min", baseline="usual",
                      proposal="candidate", latent="world", observation="prompt", action="choice",
                      unit="loss", recovery="Absolute error", parameters=dict(cap=3),
                      settings=dict(development=dict(cap=1), mechanism={}, stress=dict(cap=2)))
        operator.write_text(f'SPEC = {design!r}\nraise RuntimeError("never import")\n')
        write_json(study / "design.json", design)
        settings = self.root / "settings" / f"{key}.json"
        write_json(settings, design["settings"])
        engine = self.root / "vendor" / "gnn_execute" / "study.py"
        engine.parent.mkdir(parents=True, exist_ok=True)
        engine.write_text("raise RuntimeError('never import engine')\n")
        record = study / "model.record.json"
        nodes = ["world", "prompt", "choice", "outcome"]
        reader = dict(commit="a" * 40, version="example")
        write_json(record, dict(
            schema="gnn-model-record/v1", compliant=True, parse=dict(success=True),
            typecheck=dict(valid=True), source=dict(sha256="sha256:" + paired.digest(model.read_bytes())),
            gnn=reader, model=dict(
                variables=[dict(name=node) for node in nodes], ontology=dict(zip(nodes, paired.ROLES, strict=True)),
                connections=[dict(type="directed", sources=[nodes[i]], targets=[nodes[j]])
                             for i, j in [(0, 1), (1, 2), (2, 3), (0, 3)]],
                parameters=[dict(name="cap", value=3)])))
        binding = dict(schema="gnn-study/v1", key=key, id=f"07.{key}", reader=reader,
                       files={name: paired.digest(file.read_bytes()) for name, file in
                              dict(model=model, record=record, operator=operator,
                                   settings=settings).items()})
        write_json(study / "binding.json", binding)
        plan = dict(binding=binding, nodes=nodes, parameters=design["parameters"],
                    settings=design["settings"], engine=paired.digest(engine.read_bytes()))
        phases = {}
        for phase in paired.PHASES:
            first, n = (10000, 64) if phase == "development" else (60000, 128)
            rows = [
                dict(seed=first + i, inputs="d" * 64, arms=dict(
                    usual=dict(action="a" * 64, score=3, recovery=1),
                    candidate=dict(action="b" * 64, score=2, recovery=3)))
                for i in range(n)
            ]
            summary = dict(n=n, se=0, delta=-1, favorable=n, adverse=0, ties=0,
                           means=dict(usual=dict(score=3, recovery=1),
                                      candidate=dict(score=2, recovery=3)))
            phases[phase] = dict(rows=rows, sha256=paired.fingerprint(rows), summary=summary)
        write_json(self.receipt(key), dict(schema="gnn-study-result/v1", study=f"07.{key}",
                                           plan_sha256=paired.fingerprint(plan), phases=phases))

    def receipt(self, key="primary"):
        return self.root / "evidence" / f"{key}.json"

    def audit(self):
        return paired.audit_study(self.root, self.entry, "primary")

    def test_independent_recalculation_and_recovery_tradeoff(self):
        study = self.audit()
        phase = study["phases"]["stress"]
        self.assertEqual(phase["score"]["delta"], -1)
        self.assertEqual(phase["score"]["favorable"], 128)
        self.assertEqual(phase["recovery"]["delta"], 2)
        self.assertEqual(phase["recovery"]["positive"], 128)
        self.assertEqual(phase["shared_parameters"], {"cap": 2})

    def test_reject_study_and_arm_switches(self):
        original = self.receipt().read_bytes()
        self.receipt().write_bytes(self.receipt("second").read_bytes())
        with self.assertRaisesRegex(ValueError, "receipt identity"):
            self.audit()
        self.receipt().write_bytes(original)
        result = paired.read_json(self.receipt())
        phase = result["phases"]["mechanism"]
        for row in phase["rows"]:
            row["arms"]["usual"], row["arms"]["candidate"] = row["arms"]["candidate"], row["arms"]["usual"]
        phase["sha256"] = paired.fingerprint(phase["rows"])
        write_json(self.receipt(), result)
        with self.assertRaisesRegex(ValueError, "summary differs"):
            self.audit()

    def test_row_damage_manifest_and_summary(self):
        result = paired.read_json(self.receipt())
        phase = result["phases"]["stress"]
        phase["rows"][1]["arms"]["usual"]["recovery"] = 0
        write_json(self.receipt(), result)
        with self.assertRaisesRegex(ValueError, "row checksum"):
            self.audit()
        phase["sha256"] = paired.fingerprint(phase["rows"])
        write_json(self.receipt(), result)
        with self.assertRaisesRegex(ValueError, "summary differs"):
            self.audit()
        phase["rows"][1]["seed"] = phase["rows"][0]["seed"]
        write_json(self.receipt(), result)
        with self.assertRaisesRegex(ValueError, "seed roster"):
            self.audit()

    def test_same_action_requires_same_outcome_and_invalid_boolean_rejected(self):
        row = dict(seed=0, inputs="d" * 64, arms=dict(
            usual=dict(action="a" * 64, score=3, recovery=1),
            candidate=dict(action="a" * 64, score=2, recovery=1)))
        with self.assertRaisesRegex(ValueError, "same action"):
            paired.summarize_rows([row, copy.deepcopy(row)], "usual", "candidate", "min")
        row["arms"]["candidate"]["score"] = True
        with self.assertRaisesRegex(ValueError, "malformed action digest or endpoint"):
            paired.summarize_rows([row, copy.deepcopy(row)], "usual", "candidate", "min")

    def test_binding_and_design_edits_are_rejected(self):
        design_path = self.root / "studies/primary/design.json"
        design = paired.read_json(design_path)
        changed = design | dict(proposal=design["baseline"], baseline=design["proposal"])
        write_json(design_path, changed)
        with self.assertRaisesRegex(ValueError, "design differs"):
            self.audit()
        write_json(design_path, design)
        engine = self.root / "vendor/gnn_execute/study.py"
        engine.write_text("different engine")
        with self.assertRaisesRegex(ValueError, "plan checksum"):
            self.audit()
        settings = self.root / "settings/primary.json"
        settings.write_text("{}")
        with self.assertRaisesRegex(ValueError, "binding file checksum"):
            self.audit()

    def test_paired_standard_error_is_within_world_and_max_counts_are_correct(self):
        rows = []
        for before, after in [(100, 103), (20, 19), (5, 6)]:
            rows.append(dict(seed=0, inputs="d" * 64, arms=dict(
                usual=dict(action="a" * 64, score=before, recovery=0),
                candidate=dict(action="b" * 64, score=after, recovery=0))))
        summary, recovery, changes = paired.summarize_rows(rows, "usual", "candidate", "max")
        self.assertAlmostEqual(summary["se"], (4 / 3) ** 0.5)
        self.assertEqual((summary["delta"], summary["favorable"], summary["adverse"]), (1, 2, 1))
        self.assertEqual((recovery["ties"], changes), (3, 3))

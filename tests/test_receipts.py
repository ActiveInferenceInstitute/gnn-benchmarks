import hashlib
import json
import subprocess
import sys
import unittest
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

import benchmark as b

NAMES = sorted(b.CASES, key=lambda name: b.CASES[name]["case"])


class TestReceipts(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.receipts = self.root / "receipts"
        self.receipts.mkdir()
        for name in NAMES:
            self.write(name, b.CASES[name]["fixture"])

    def write(self, name: str, record: object) -> Path:
        path = self.receipts / f"{name}.json"
        path.write_text(json.dumps(record), encoding="utf-8")
        return path

    def record(self, name: str) -> dict:
        return deepcopy(b.CASES[name]["fixture"])

    def row(self, name: str) -> dict:
        report = b.evaluate(receipts=self.receipts)
        return next(row for row in report["cases"] if row["repository"] == name)

    def test_ten_isolated_receipts_and_raw_digest(self) -> None:
        for name in NAMES:
            with self.subTest(name=name):
                row = self.row(name)
                self.assertEqual(row["status"], "success")
                self.assertEqual(row["observed_identity"], row["expected_identity"])
                payload = (self.receipts / f"{name}.json").read_bytes()
                self.assertEqual(row["receipt_sha256"], hashlib.sha256(payload).hexdigest())
                for metric in row["metrics"].values():
                    self.assertLessEqual(metric["deviation"], b.TOLERANCE)

    def test_missing_and_incompatible_receipts(self) -> None:
        name, other = NAMES[:2]
        (self.receipts / f"{name}.json").unlink()
        self.assertEqual(self.row(name)["status"], "missing")
        stale = self.record(name)
        stale["source_sha256"] = "0" * 64
        self.write(name, stale)
        row = self.row(name)
        self.assertEqual(row["status"], "incompatible")
        self.assertIn("source_sha256", row["reason"])
        self.write(name, self.record(other))
        row = self.row(name)
        self.assertEqual(row["status"], "incompatible")
        self.assertIn("repository", row["reason"])
        self.assertIn("case", row["reason"])

    def test_missing_extra_fields_and_nonnumeric_values(self) -> None:
        name = NAMES[0]
        record = self.record(name)
        del record["stage"]
        self.write(name, record)
        self.assertIn("missing fields: stage", self.row(name)["reason"])
        for value in ("0.4", True, None, 10**500):
            with self.subTest(value=value):
                record = self.record(name)
                record["metrics"]["repeat_net"] = value
                self.write(name, record)
                row = self.row(name)
                self.assertEqual(row["status"], "invalid")
                self.assertIn("repeat_net", row["reason"])
        record = self.record(name)
        record["extra"] = False
        self.write(name, record)
        self.assertIn("unexpected fields: extra", self.row(name)["reason"])

    def test_malformed_json_and_duplicate_keys(self) -> None:
        name = NAMES[0]
        raw = json.dumps(self.record(name))
        path = self.receipts / f"{name}.json"
        cases = {
            "duplicate root": (raw.replace('{"case":', '{"case":"other","case":'), "duplicate JSON key"),
            "duplicate metric": (raw.replace('"metrics": {', '"metrics": {"fresh_net":0,'), "duplicate JSON key"),
            "truncated": (raw[:-1], "malformed JSON"),
            "NaN": (raw.replace("0.063266388121", "NaN"), "non-finite JSON constant"),
            "overflow exponent": (raw.replace("0.063266388121", "1e400"), "finite JSON number"),
        }
        for label, (payload, reason) in cases.items():
            with self.subTest(label=label):
                path.write_text(payload, encoding="utf-8")
                row = self.row(name)
                self.assertEqual(row["status"], "invalid")
                self.assertIn(reason, row["reason"])

    def test_deeply_nested_receipt_is_rejected(self) -> None:
        name = NAMES[0]
        path = self.receipts / f"{name}.json"
        path.write_text("[" * 2000 + "]" * 2000, encoding="utf-8")
        self.assertEqual(self.row(name)["status"], "invalid")

    def test_plausible_late_posterior_disagreement_yields_nonzero(self) -> None:
        name = NAMES[-1]
        record = self.record(name)
        record["metrics"]["last_posterior"] = 0.5
        self.write(name, record)
        output = self.root / "report.json"
        run = subprocess.run(
            [sys.executable, str(b.BASE / "benchmark.py"), "--receipts", self.receipts,
             "--report", output], capture_output=True, text=True, check=False,
        )
        report = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(run.returncode, 1)
        self.assertEqual(report["mode"], "receipts")
        self.assertEqual([row["repository"] for row in report["cases"]], NAMES)
        self.assertEqual(report["cases"][0]["status"], "success")
        row = report["cases"][-1]
        self.assertEqual(row["status"], "numerical_failure")
        self.assertIn("last_posterior", row["reason"])
        metric = row["metrics"]["last_posterior"]
        self.assertEqual(metric["observed"], 0.5)
        self.assertAlmostEqual(metric["deviation"], 0.36231884057971014)

    def test_fixture_provenance_cannot_assert_receipt_bytes(self) -> None:
        report = b.evaluate()
        self.assertEqual(report["mode"], "fixtures")
        self.assertEqual(report["schema"], "gnn-benchmarks/evaluation-v1")
        self.assertEqual(len(report["cases"]), 10)
        for row in report["cases"]:
            self.assertIsNone(row["receipt_sha256"])
            self.assertIsNone(row["checkout_revision"])

    def test_missing_checkout_never_becomes_fixture_success(self) -> None:
        report = b.evaluate(siblings=self.root / "absent", receipts=self.receipts)
        self.assertEqual(report["mode"], "checkout_and_receipts")
        self.assertEqual({row["status"] for row in report["cases"]}, {"missing"})
        self.assertEqual({row["receipt"]["status"] for row in report["cases"]}, {"success"})

    def test_extreme_observations_preserve_null(self) -> None:
        self.assertEqual(
            b.reference({"prior_yes": 0.3, "emission_yes": 0, "emission_no": 0,
                         "stay_yes": 1, "enter_yes": 0}),
            {"first_posterior": None, "prediction": None, "last_posterior": None,
             "sequence_probability": Fraction(0)},
        )
        self.assertEqual(
            b.reference({"prior_yes": 0.3, "emission_yes": 1, "emission_no": 1,
                         "stay_yes": 1, "enter_yes": 0}),
            {"first_posterior": Fraction(3, 10), "prediction": Fraction(3, 10),
             "last_posterior": None, "sequence_probability": Fraction(0)},
        )

    def test_checkout_binding_requires_committed_reference_bytes(self) -> None:
        name = NAMES[0]
        identity = b.expected_identity(name)
        expected = b.reference(b.CASES[name]["parameters"])
        folder = self.root / "checkout"
        source_path = folder / "models/reference.gnn.md"
        source_path.parent.mkdir(parents=True)
        source_path.write_bytes(b"synthetic checkout plumbing test\n")
        identity["source_sha256"] = hashlib.sha256(source_path.read_bytes()).hexdigest()
        sample_path = folder / "tests/expected.json"
        sample_path.parent.mkdir()
        sample = self.record(name)
        sample["source_sha256"] = identity["source_sha256"]
        sample_path.write_text(json.dumps(sample), encoding="utf-8")
        for command in (
            ("init", "--quiet"),
            ("add", "."),
            ("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "commit", "--quiet", "-m", "Freeze synthetic example"),
        ):
            subprocess.run(["git", "-C", folder, *command], check=True, capture_output=True)
        checkout = b.score_checkout(folder, identity, expected)
        self.assertEqual(checkout["status"], "success")
        self.assertFalse(checkout["dirty"])
        self.assertEqual(len(checkout["revision"]), 40)
        sample_path.write_text(json.dumps(sample) + "\n", encoding="utf-8")
        checkout = b.score_checkout(folder, identity, expected)
        self.assertEqual(checkout["status"], "incompatible")
        self.assertIn("differs from checkout revision", checkout["reason"])
        self.assertTrue(checkout["dirty"])
        self.assertEqual(checkout["example"]["status"], "success")

    def test_schema_covers_each_fixture_metric_set(self) -> None:
        schema_path = b.BASE / "schemas/reference-v1.schema.json"
        schema = b.strict_json(schema_path.read_bytes())
        actions = set(schema["if"]["properties"]["repository"]["enum"])
        repositories = set(schema["properties"]["repository"]["enum"])
        self.assertEqual(repositories, set(NAMES))
        self.assertEqual(set(schema["properties"]["case"]["enum"]), {b.CASES[n]["case"] for n in NAMES})
        for name in NAMES:
            fixture = self.record(name)
            self.assertEqual(set(schema["required"]), set(fixture))
            category = "actionMetrics" if name in actions else "filterMetrics"
            self.assertEqual(set(fixture["metrics"]), set(schema["$defs"][category]["required"]))

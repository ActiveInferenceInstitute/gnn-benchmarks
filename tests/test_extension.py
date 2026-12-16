import json
import unittest
from pathlib import Path

from scripts.extension import recompute


class CopyFlagStudyTests(unittest.TestCase):
    def test_decomposition_and_extremes(self):
        raw = recompute()
        evidence = json.loads(raw)
        self.assertEqual(len(evidence["cases"]), 3)
        for case in evidence["cases"].values():
            self.assertEqual(len(case["grid"]), 101)
            for row in case["grid"]:
                self.assertGreaterEqual(row["tagged_information_nats"] + 1e-12,
                                        row["untagged_information_nats"])
                self.assertAlmostEqual(row["tagged_information_nats"] - row["untagged_information_nats"],
                                       row["tag_only_information_nats"])
                self.assertLessEqual(row["tag_price_ceiling_nats"], row["tag_only_information_nats"] + 1e-12)
            self.assertAlmostEqual(case["grid"][0]["tag_only_information_nats"], 0)
            self.assertAlmostEqual(case["grid"][-1]["tagged_information_nats"], 0)
        self.assertEqual(raw, Path("evidence/extension.json").read_bytes())

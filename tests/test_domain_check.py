import unittest
from fractions import Fraction

from benchmark import CASES
from scripts.domain_check import ROOT, build, noisy_tag, recompute
from scripts.extension import tagged_channel


class DomainCheckTests(unittest.TestCase):
    def test_channel_preserves_observations(self):
        for case in CASES.values():
            params = case["parameters"]
            if "copy_probability" not in params:
                continue
            joint = tagged_channel(params, Fraction(str(params["copy_probability"])))
            for flip in map(Fraction, ("0", "1/9", "1/2", "1")):
                for old, new in zip(joint, noisy_tag(joint, flip), strict=True):
                    copy, yes, no, missing = old
                    self.assertEqual((sum(new[:2]), sum(new[2:4]), sum(new[4:])),
                                     (copy + yes, no, missing))
            fair = noisy_tag(joint, Fraction(1, 2))
            self.assertTrue(all(row[0::2] == row[1::2] for row in fair))

    def test_reflection_monotonicity_and_action(self):
        cases = build()["measures"]["cases"]
        for case in cases.values():
            rates = case["rates"]
            info = [row["information_nats"] for row in rates]
            for a, b in zip(info, reversed(info), strict=True):
                self.assertAlmostEqual(a, b, places=14)
            self.assertEqual(info[:4], sorted(info[:4], reverse=True))
            self.assertAlmostEqual(info[3], case["hidden_information_nats"], places=14)
            self.assertEqual(rates[3]["selected"], case["hidden_action"])
            self.assertAlmostEqual(rates[3]["price_ceiling_nats"], 0, places=14)
        swarm = cases["01-swarm-choice"]["rates"]
        self.assertEqual((swarm[0]["selected"], swarm[1]["selected"], swarm[2]["selected"]),
                         ("repeat", "repeat", "fresh"))

    def test_saved_evidence(self):
        self.assertEqual(recompute(), (ROOT / "evidence/domain-check.json").read_bytes())

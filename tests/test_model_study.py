"""Verify backward inference by complete hidden path enumeration."""
import json
import math
import unittest
from fractions import Fraction as F
from itertools import product

from benchmark import CASES, reference
from scripts.model_study import ROOT, recompute, smooth


class SmoothingTests(unittest.TestCase):
    def test_joint_paths_and_forward_control(self):
        cases = json.loads(recompute())["filters"]
        self.assertEqual(len(cases), 7)
        for name, row in cases.items():
            params = CASES[name]["parameters"]
            p = {k: F(str(v)) for k, v in params.items()}
            def bern(rate, bit):
                return rate if bit else 1 - rate
            def emit(state, _p=p):
                return _p["emission_yes" if state else "emission_no"]
            paths = {
                (x, y, z): bern(p["prior_yes"], x) * emit(x)
                * bern(p["stay_yes" if x else "enter_yes"], y) * bern(emit(y), z)
                for x, y, z in product(range(2), repeat=3)
            }
            for bit, label in enumerate(("negative", "positive")):
                den = sum(m for (_, _, z), m in paths.items() if z == bit)
                num = sum(m for (x, _, z), m in paths.items() if x and z == bit)
                self.assertAlmostEqual(row[label]["smoothed_first"], float(num / den))
                self.assertAlmostEqual(row[label]["mass"], float(den / sum(paths.values())))
                if not bit:
                    self.assertEqual(den, reference(params)["sequence_probability"])
            self.assertLessEqual(row["gain_nats"], row["direct_gain_nats"] + 1e-13)

    def test_two_transition_limits(self):
        p = CASES["gnn-transit"]["parameters"]
        reset = smooth(p | {"stay_yes": 0.3, "enter_yes": 0.3})
        self.assertAlmostEqual(reset["gain_nats"], 0)
        identity = smooth(p | {"stay_yes": 1, "enter_yes": 0})
        self.assertAlmostEqual(identity["gain_nats"], identity["direct_gain_nats"])
        self.assertAlmostEqual(identity["negative"]["smoothed_first"],
                               float(reference(p | {"stay_yes": 1, "enter_yes": 0})["last_posterior"]))

    def test_expected_divergence_and_saved_record(self):
        output = recompute()
        self.assertEqual(output, (ROOT / "evidence/model-study.json").read_bytes())
        for row in json.loads(output)["filters"].values():
            q = row["first"]
            gain = 0
            for key in ("positive", "negative"):
                r = row[key]["smoothed_first"]
                gain += row[key]["mass"] * (
                    r * math.log(r / q) + (1-r) * math.log((1-r) / (1-q))
                )
            self.assertAlmostEqual(gain, row["gain_nats"])

    def test_impossible_first_and_deterministic_second(self):
        p = CASES["gnn-transit"]["parameters"]
        with self.assertRaises(ValueError):
            smooth(p | {"emission_yes": 0, "emission_no": 0})
        self.assertIsNone(smooth(p | {"emission_yes": 1, "emission_no": 1})["negative"]["smoothed_first"])

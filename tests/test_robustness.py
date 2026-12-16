import json
import unittest

from scripts.paper_data import action_channel, entropy_gain
from scripts.robustness import ROOT, choose, measure


class PriceSensitivityTests(unittest.TestCase):
    def test_entropy_difference_reconstructs_every_count(self):
        result = measure()
        self.assertEqual(result, json.loads((ROOT / "evidence" / "robustness.json").read_bytes()))
        self.assertEqual(result["panel"]["values"], [41, 10, 93, 32, 101, 101])
        for case in result["cases"].values():
            p = case["parameters"]
            prior = [p["prior_yes"], 1 - p["prior_yes"]]
            fresh_gain = entropy_gain(prior, action_channel(p, "fresh", 0))
            for scenario in case["scenarios"]:
                price = p["fresh_cost"] * scenario["fresh_cost_multiplier"]
                fresh_value = fresh_gain - price
                expected = dict.fromkeys(("stop", "repeat", "fresh"), 0)
                for copy in result["inputs"]["copy_probabilities"]:
                    repeat_value = entropy_gain(prior, action_channel(p, "repeat", copy)) - p["repeat_cost"]
                    if fresh_value > max(0, repeat_value):
                        expected["fresh"] += 1
                    elif repeat_value > 0:
                        expected["repeat"] += 1
                    else:
                        expected["stop"] += 1
                self.assertEqual(expected, scenario["counts"])

    def test_zero_value_and_repeat_ties(self):
        self.assertEqual(choose(-0.2, 0.25, 0.25), "stop")
        self.assertEqual(choose(0.125, 0.25, 0.125), "repeat")
        self.assertEqual(choose(-0.2, 0.25, 0.125), "fresh")
        self.assertEqual(choose(-0.2, 0.25, 0.5), "stop")

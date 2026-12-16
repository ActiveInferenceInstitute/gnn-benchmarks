import unittest

from benchmark import CASES, TOLERANCE
from scripts.paper_data import (
    action_channel,
    entropy_gain,
    expected_log_loss,
    measure_sweep,
    sweep_point,
)


class TestPaperCalculations(unittest.TestCase):
    def test_copy_at_one_reduces_repeat_information_to_zero(self) -> None:
        case = CASES["gnn-swarm-choice"]["parameters"]
        prior = [case["prior_yes"], 1 - case["prior_yes"]]
        self.assertEqual(action_channel(case, "repeat", 1), [[1, 0, 0], [1, 0, 0]])
        self.assertEqual(entropy_gain(prior, action_channel(case, "repeat", 1)), 0)
        point = sweep_point(case, 1)
        self.assertAlmostEqual(point["true_action_net"]["repeat"], -case["repeat_cost"])
        self.assertAlmostEqual(point["total_penalty"], point["choice_penalty"] + point["belief_penalty"])

    def test_zero_copy_produces_identical_actions_and_forecasts(self) -> None:
        for case in CASES.values():
            inputs = case["parameters"]
            if "copy_probability" in inputs:
                with self.subTest(case=case["case"]):
                    point = sweep_point(inputs, 0)
                    self.assertEqual(point["true_action"], point["naive_action"])
                    self.assertEqual(point["total_penalty"], 0)

    def test_impossible_report_and_zero_assigned_state(self) -> None:
        self.assertAlmostEqual(expected_log_loss([0.5, 0.5], [[1, 0], [1, 0]], [[1, 0], [1, 0]]),
                               0.6931471805599453)
        self.assertEqual(expected_log_loss([0.5, 0.5], [[1, 0], [0, 1]], [[0, 1], [1, 0]]),
                         float("inf"))

    def test_entropy_formula_matches_each_complete_copy_sweep(self) -> None:
        expected = {"01-swarm-choice": 401, "02-replication": 928, "03-proof-repair": 0}
        for case in CASES.values():
            if case["case"] in expected:
                with self.subTest(case=case["case"]):
                    sweep = measure_sweep(case["parameters"])
                    self.assertEqual(sweep["grid_points"], 1001)
                    self.assertEqual(sweep["choice_disagreements"], expected[case["case"]])
                    self.assertLess(sweep["max_entropy_crosscheck_deviation"], TOLERANCE)

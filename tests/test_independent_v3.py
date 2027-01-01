"""Small standalone controls for the holdout audit."""
import math
import unittest
from copy import deepcopy
from fractions import Fraction

from scripts import independent_v3 as audit


def sample():
    return [dict(actions=["a"*64, "b"*64], observation="c"*64, seed=seed, components={"fee":0},
                 score=[2, proposed], gain=2-proposed, changed=True, delta_recovery=0)
            for seed, proposed in zip((70001, 70002, 70003), (1, 2, 4), strict=True)]


class ValidationTests(unittest.TestCase):
    labels = [70001, 70002, 70003]

    def test_orientation_and_counts(self):
        stats = audit.phase(sample(), self.labels, "min")
        self.assertEqual([stats[k] for k in ["wins","ties","losses"]], [1, 1, 1])
        self.assertAlmostEqual(stats["gain"][0], -1/3)
        self.assertAlmostEqual(stats["gain"][1], math.sqrt(7)/3)
        with self.assertRaises(ValueError):
            audit.phase(sample(), self.labels, "max")

    def test_corruption(self):
        for update in (dict(changed=False), dict(seed=70002), dict(gain=0), dict(actions=["bad"]*2),
                       dict(score=[True,1]), dict(delta_recovery=math.inf), dict(components={})):
            with self.subTest(update=update), self.assertRaises(ValueError):
                rows = sample()
                rows[0].update(update)
                audit.phase(rows, self.labels, "min")

    def test_conditional_unidentified(self):
        x = audit.posterior(0, 0, 2, Fraction(1,2))
        self.assertFalse(x["conditional_identified"])
        self.assertEqual(x["predictive"], [1/12, 5/6, 1/12])
        y = deepcopy(x)
        y["conditional_identified"] = 0
        with self.assertRaises(ValueError):
            audit.verify(y, x)

    def test_draw_binding(self):
        a, b = (audit.labels(identity, "1"*64) for identity in ("01.primary", "01.second"))
        self.assertTrue(set(a).isdisjoint(b))
        self.assertEqual(len(set(a)), 512)
        with self.assertRaises(ValueError):
            audit.labels("01.primary", "f"*63)

    def test_reference_control(self):
        with self.assertRaises(ValueError):
            audit.diagnostics("02.second", dict(mechanism_distinct=.1))

import unittest
from itertools import product

from scripts import generative as m
from scripts.independent_v2 import expectations, verify


class ProvenanceBenchmark(unittest.TestCase):
    def test_total_mass(self):
        for x, setting in product(m.BITS, m.SETTINGS):
            self.assertAlmostEqual(
                sum(
                    m.likelihood(x, i, j, t, setting) for i, j, t in product(m.BITS, m.BITS, m.TAGS)
                ),
                1,
            )

    def test_disagreement(self):
        self.assertAlmostEqual(m.forecast(1, 0, "copy", "source")["ignore_flag"], 0.4)

    def test_selective_missingness(self):
        p = m.forecast(1, 0, "unknown", "shifted")
        self.assertNotEqual(p["ignore_flag"], p["recalibrated"])

    def test_shift_reverses_order(self):
        dev, test = map(m.exact, m.SETTINGS)
        self.assertLess(dev["transported"], dev["ignore_flag"])
        self.assertGreater(test["transported"], test["ignore_flag"])
        self.assertLess(test["recalibrated"], test["ignore_flag"])
        self.assertAlmostEqual(dev["fresh_only"], test["fresh_only"])

    def test_exogenous_pairing(self):
        for i in range(30):
            a, b = (m.world(i, s) for s in m.SETTINGS)
            self.assertEqual(a["truth"], b["truth"])
            self.assertEqual(a["public"]["reports"], b["public"]["reports"])

    def test_missing_keys_and_corruption(self):
        self.assertEqual(len(expectations()), 10)

        def lookup(repo):
            return {k: float(v) for k, v in expectations()[repo[4:]].items()}

        self.assertGreater(len(verify(lookup)), 20)
        with self.assertRaises(ValueError):
            verify(lambda n: {})
        with self.assertRaises(ValueError):
            verify(lambda n: {k: float(v) + 0.01 for k, v in lookup(n).items()})

    def test_decision(self):
        self.assertEqual(m.loss(1 / 3, 1)[1], 2)
        self.assertEqual(m.loss(0.34, 0)[1], 1)

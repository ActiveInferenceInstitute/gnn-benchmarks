from unittest import TestCase

from scripts.independent_public import Mismatch, match, moments, posterior


class AuditTests(TestCase):
    def test_small_sample(self):
        self.assertEqual(moments([4, -2]), [1, 3])

    def test_no_decisive_pair(self):
        a = posterior(0, 512, 0, 0.5)
        self.assertFalse(a["conditional_identified"])
        self.assertEqual(a["conditional"], [0.5, 0.5])
        self.assertAlmostEqual(sum(a["predictive"]), 1)

    def test_sign_symmetry(self):
        a = posterior(29, 71, 4, 1.0)
        b = posterior(4, 71, 29, 1.0)
        self.assertEqual(a["predictive"], b["predictive"][::-1])

    def test_native_tolerance(self):
        for observed in [1.0 + 2e-12, float("nan"), True, float("inf")]:
            with self.assertRaises(Mismatch):
                match(observed, 1.0, "native", native=True)
        match(1.0 + 5e-13, 1.0, "native", native=True)

    def test_discrete_types(self):
        with self.assertRaises(Mismatch):
            match(True, 1, "win")

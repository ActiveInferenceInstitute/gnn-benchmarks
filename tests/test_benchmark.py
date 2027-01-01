import unittest
from copy import deepcopy

import benchmark as b


class TestReference(unittest.TestCase):
    def test_controls(self):
        self.assertEqual(len(b.CASES), 10)
        for name, case in b.CASES.items():
            b.check(name, case["fixture"])

    def test_corruption(self):
        for name, case in b.CASES.items():
            for k in ("source_sha256", "case", "stage", "repository", "schema"):
                wrong = dict(case["fixture"], **{k:"wrong"})
                with self.assertRaises(ValueError):
                    b.check(name, wrong)
            for bad in (float("nan"), True, 10.0):
                wrong = deepcopy(case["fixture"])
                wrong["metrics"][next(iter(wrong["metrics"]))] = bad
                with self.assertRaises(ValueError):
                    b.check(name, wrong)

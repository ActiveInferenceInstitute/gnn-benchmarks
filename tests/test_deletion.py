import unittest
from itertools import combinations, product

from exploratory.independent import interaction, omissions


class Counts(unittest.TestCase):
    def test_against_all_subsets(self):
        for n in range(1, 6):
            for seq in product((-2, 0, 1), repeat=n):
                best = next(
                    (
                        n - m
                        for m in range(n, 0, -1)
                        if any(sum(seq) * sum(k) <= 0 for k in combinations(seq, m))
                    ),
                    None,
                )
                self.assertEqual(omissions(seq), best)

    def test_context_order(self):
        cells = [
            dict(value=a, context=b, gain=[3 * a + 4 * b + 2 * a * b, 0])
            for a, b in product([0, 1], repeat=2)
        ]
        self.assertEqual(interaction(cells, [0, 1], [1, 0]), -2)
        with self.assertRaises(ValueError):
            interaction(cells[1:], [0, 1], [0, 1])

"""Recalculate the numbers in notes/probability/axioms_of_probability.md."""

import unittest
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, e, factorial

import numpy as np
from load import load
from scipy.optimize import linprog

note = load("probability/axioms_of_probability")


# The four kinds of weekend: (rain on Saturday, rain on Sunday).
KINDS = list(product([0, 1], repeat=2))


class Weekend(unittest.TestCase):
    def extreme_overlap(self, sign):
        """Smallest (sign 1) or largest (sign -1) P(both) over all probability models, by linear programming."""
        cost = [sign * a * b for a, b in KINDS]
        equal = [[1] * 4, [a for a, _ in KINDS], [b for _, b in KINDS]]
        return linprog(cost, A_eq=equal, b_eq=[1, 0.7, 0.6], bounds=(0, None))

    def test_bounds(self):
        self.assertAlmostEqual(self.extreme_overlap(1).fun, 0.3)
        self.assertAlmostEqual(-self.extreme_overlap(-1).fun, 0.6)
        self.assertEqual(note.overlap_bounds(F(7, 10), F(6, 10)), (F(3, 10), F(6, 10)))
        self.assertEqual(F(7, 10) + F(6, 10) - F(2, 10), F(11, 10))

    def test_forty_percent(self):
        model = {(1, 1): F(4, 10), (1, 0): F(3, 10), (0, 1): F(2, 10), (0, 0): F(1, 10)}
        self.assertEqual(sum(model.values()), 1)
        self.assertEqual(sum(p for (a, _), p in model.items() if a), F(7, 10))
        self.assertEqual(sum(p for (_, b), p in model.items() if b), F(6, 10))
        self.assertEqual(sum(p for k, p in model.items() if any(k)), F(9, 10))

    def test_sure_win(self):
        for both, expected in [(20, [110, 10, 10]), (40, [90, -10, -10])]:
            seen = {a + b: 70 + 60 - both - 100 * a - 100 * b + 100 * a * b for a, b in KINDS}
            self.assertEqual([seen[i] for i in range(3)], expected)
            self.assertEqual([100 * v for v in note.profits(F(both, 100)).values()], expected)


class Unions(unittest.TestCase):
    def test_die_and_cards(self):
        self.assertEqual(F(1, 6) + F(1, 6), F(1, 3))
        self.assertEqual(5 * F(1, 10) + F(1, 2), 1)
        deck = list(product(range(1, 14), "cdhs"))
        self.assertEqual(F(sum(r == 12 or s == "h" for r, s in deck), 52), F(4, 13))

    def test_inclusion_exclusion_on_random_sets(self):
        rng = np.random.default_rng(3)
        sets = [set(np.flatnonzero(rng.random(60) < 0.4)) for _ in range(5)]
        total = sum(
            (-1) ** (k + 1) * len(set.intersection(*group))
            for k in range(1, 6)
            for group in combinations(sets, k)
        )
        self.assertEqual(total, len(set.union(*sets)))
        for m in range(1, 9):
            self.assertEqual(sum((-1) ** (k + 1) * comb(m, k) for k in range(1, m + 1)), 1)

    def test_hats(self):
        for n, hits, quoted in [(3, 4, 0.6667), (5, 76, 0.6333), (8, 25_487, 0.6321)]:
            # Second route: the recursion for the number of orders without a fixed point.
            none = [1, 0]
            for k in range(2, n + 1):
                none.append((k - 1) * (none[-1] + none[-2]))
            self.assertEqual(factorial(n) - none[n], hits)
            self.assertEqual(note.hat_sums(n)[-1], F(hits, factorial(n)))
            self.assertEqual(note.hats_by_listing(n), F(hits, factorial(n)))
            self.assertAlmostEqual(hits / factorial(n), quoted, 4)
        self.assertEqual(F(76, 120), F(19, 30))
        self.assertAlmostEqual(1 - 1 / e, 0.632, 3)
        for k in range(1, 9):
            self.assertEqual(F(comb(8, k) * factorial(8 - k), factorial(8)), F(1, factorial(k)))
        orders = list(permutations(range(8)))
        self.assertEqual(sum(o[0] == 0 and o[1] == 1 for o in orders), factorial(6))
        sums, final = note.hat_sums(8), note.hat_sums(8)[-1]
        self.assertEqual([s > final for s in sums[:-1]], [True, False] * 3 + [True])

    def test_simple_bound(self):
        self.assertEqual(20 * F(1, 1000), F(2, 100))


class Continuity(unittest.TestCase):
    def test_first_six(self):
        for n, quoted in [(4, 0.518), (10, 0.838), (25, 0.990)]:
            pieces = sum(F(5, 6) ** (k - 1) / 6 for k in range(1, n + 1))
            self.assertEqual(note.six_within(n), pieces)
            self.assertAlmostEqual(float(pieces), quoted, 3)
        rolls = list(product(range(1, 7), repeat=4))
        self.assertEqual(note.six_within(4), F(sum(6 in r for r in rolls), len(rolls)))
        # NumPy integers once overflowed here and pushed the last bar of the figure above 1.
        self.assertEqual(note.six_within(np.int64(25)), note.six_within(25))


class Questions(unittest.TestCase):
    def test_divisibility(self):
        self.assertEqual(sum(n % 2 == 0 or n % 3 == 0 or n % 5 == 0 for n in range(1, 1001)), 734)
        self.assertEqual([1000 // d for d in (2, 3, 5, 6, 10, 15, 30)], [500, 333, 200, 166, 100, 66, 33])
        self.assertEqual(500 + 333 + 200 - 166 - 100 - 66 + 33, 734)

    def test_three_devices(self):
        kinds = list(product([0, 1], repeat=3))
        equal = [[1] * 8] + [[k[i] for k in kinds] for i in range(3)]
        for sign, quoted in [(1, 0.7), (-1, 0.9)]:
            best = linprog([sign * min(k) for k in kinds], A_eq=equal, b_eq=[1, 0.9, 0.9, 0.9])
            self.assertAlmostEqual(sign * best.fun, quoted)
        self.assertAlmostEqual(0.9**3, 0.729)


if __name__ == "__main__":
    unittest.main()

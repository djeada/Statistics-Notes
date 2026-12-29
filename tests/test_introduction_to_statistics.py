"""Recalculate the numbers quoted in notes/foundations/introduction_to_statistics.md."""

import unittest
from itertools import combinations, product
from statistics import fmean, pvariance

import numpy as np
from load import load

note = load("foundations/introduction_to_statistics")

VISITS = np.repeat(range(6), note.MEMBERS)  # one entry per member
DOOR = np.repeat(VISITS, VISITS)  # one entry per visit


class Gym(unittest.TestCase):
    def test_table_and_means(self):
        self.assertEqual(note.MEMBERS.tolist(), [1600, 1000, 600, 400, 200, 200])
        self.assertEqual(np.bincount(DOOR).tolist(), [0, 1000, 1200, 1200, 800, 1000])
        self.assertEqual((len(VISITS), len(DOOR)), (4000, 5200))
        self.assertEqual(DOOR.sum(), 15200)
        self.assertAlmostEqual(VISITS.mean(), 1.3)
        self.assertAlmostEqual(DOOR.mean(), 2.92, delta=0.005)
        self.assertAlmostEqual(VISITS.var(), 2.11)
        self.assertAlmostEqual(1.3 + 2.11 / 1.3, DOOR.mean())
        self.assertAlmostEqual(DOOR.mean() - VISITS.mean(), 1.62, delta=0.005)
        self.assertAlmostEqual(4000 * 2.9, 11600)

    def test_shares_in_the_figure(self):
        self.assertEqual((np.bincount(VISITS) / 40).tolist(), [40, 25, 15, 10, 5, 5])
        self.assertEqual((np.bincount(DOOR) / 52).round().tolist(), [0, 19, 23, 23, 15, 19])

    def test_typical_miss(self):
        # Finite population: exact standard deviation of the mean of n names.
        for n, quoted in ((10, 0.46), (40, 0.23), (160, 0.11)):
            exact = np.sqrt(VISITS.var() / n * (4000 - n) / 3999)
            self.assertAlmostEqual(exact, quoted, delta=0.005)

    def test_example_sample(self):
        rng = np.random.default_rng(1)
        sample = rng.choice(
            np.repeat([0, 1, 2, 3, 4, 5], [1600, 1000, 600, 400, 200, 200]), 10, replace=False
        )
        self.assertEqual(sample.tolist(), [0, 1, 3, 0, 4, 1, 0, 2, 4, 0])
        self.assertEqual(sample.mean(), 1.5)

    def test_repair_by_weights(self):
        people = (1 / DOOR).sum()
        self.assertAlmostEqual(people, 2400)
        self.assertAlmostEqual(len(DOOR) / people, 2.17, delta=0.005)

    def test_non_response(self):
        answers = np.where(VISITS > 0, 0.8, 0.3)
        self.assertAlmostEqual(answers[VISITS > 0].sum(), 1920)
        self.assertAlmostEqual(answers[VISITS == 0].sum(), 480)
        self.assertAlmostEqual(np.average(VISITS, weights=answers), 1.73, delta=0.005)

    def test_strata(self):
        basic, premium = np.repeat(range(6), note.BASIC), np.repeat(range(6), note.PREMIUM)
        self.assertEqual((len(basic), len(premium)), (2400, 1600))
        self.assertAlmostEqual(basic.mean(), 0.61, delta=0.005)
        self.assertAlmostEqual(premium.mean(), 2.34, delta=0.005)
        variance = 0.6**2 * basic.var() / 24 + 0.4**2 * premium.var() / 16
        self.assertAlmostEqual(np.sqrt(variance), 0.19, delta=0.005)
        self.assertEqual(round(VISITS.var() / variance), 61)

    def test_postcodes(self):
        self.assertAlmostEqual(fmean([10115, 80331, 50667]), 47037.7, delta=0.05)


class Experiment(unittest.TestCase):
    def difference(self, chosen):
        chosen = set(chosen)
        plan = [y + 2 for i, y in enumerate(note.WITHOUT_PLAN) if i in chosen]
        return fmean(plan) - fmean(y for i, y in enumerate(note.WITHOUT_PLAN) if i not in chosen)

    def test_self_selection(self):
        self.assertEqual(note.WITHOUT_PLAN.tolist(), [1, 2, 3, 4, 6, 8, 10, 14])
        self.assertEqual(fmean([8, 10, 12, 16]), 11.5)
        self.assertEqual(fmean([1, 2, 3, 4]), 2.5)
        self.assertEqual(self.difference([4, 5, 6, 7]), 9)

    def test_all_assignments(self):
        d = [self.difference(c) for c in combinations(range(8), 4)]
        self.assertEqual(len(d), 70)
        self.assertAlmostEqual(fmean(d), 2)
        self.assertEqual((min(d), max(d)), (-5, 9))
        self.assertAlmostEqual(np.std(d), 3.1, delta=0.05)
        # Exact variance of the difference of two halves of N units: S^2 * N / (n1 n2).
        for copies, quoted in ((1, 3.1), (100, 0.29)):
            y = np.tile(note.WITHOUT_PLAN, copies)
            sd = np.sqrt(y.var(ddof=1) * len(y) / (len(y) / 2) ** 2)
            self.assertAlmostEqual(sd, quoted, delta=0.05 if copies == 1 else 0.005)


class Questions(unittest.TestCase):
    def test_courses(self):
        sizes = [10, 10, 10, 90]
        self.assertEqual((fmean(sizes), pvariance(sizes)), (30, 1200))
        self.assertEqual(sum(s * s for s in sizes) / sum(sizes), 70)

    def test_poll(self):
        self.assertAlmostEqual(np.sqrt(0.48 * 0.52 / 500), 0.022, delta=0.0005)

    def test_pairs(self):
        base = note.WITHOUT_PLAN.reshape(4, 2)
        d = []
        for coins in product((0, 1), repeat=4):
            d.append(fmean(pair[c] + 2 - pair[1 - c] for pair, c in zip(base, coins)))
        self.assertEqual((len(d), fmean(d), min(d), max(d)), (16, 2, 0, 4))


if __name__ == "__main__":
    unittest.main()

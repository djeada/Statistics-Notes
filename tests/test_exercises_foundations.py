"""Recalculate the numbers in the solutions of exercises/foundations."""

import statistics as st
import unittest
from fractions import Fraction as F
from itertools import combinations
from math import sqrt

import numpy as np
from scipy import stats


class IntroductionToStatistics(unittest.TestCase):
    def test_2_stretched_tape(self):
        self.assertAlmostEqual(150 / 1.02, 147.1, 1)

    def test_3_pulse(self):
        exercise = np.repeat([64, 72], [80, 20])
        none = np.repeat([66, 74], [20, 80])
        self.assertAlmostEqual(exercise.mean(), 65.6)
        self.assertAlmostEqual(none.mean(), 72.4)
        self.assertAlmostEqual(none.mean() - exercise.mean(), 6.8)
        self.assertAlmostEqual(none.mean() - exercise.mean() - 2, 4.8)

    def test_4_silent_people(self):
        self.assertEqual((260 / 400, 260 / 1000, (260 + 600) / 1000, 21 / 60), (0.65, 0.26, 0.86, 0.35))
        self.assertEqual((260 + F(21, 60) * 600) / 1000, F("0.47"))

    def test_5_register(self):
        register = np.arange(1000) % 20 == 0  # True for the first of each class
        shares = [register[start::20].mean() for start in range(20)]
        self.assertEqual(shares, [1.0] + 19 * [0.0])
        self.assertAlmostEqual(np.mean(shares), register.mean())
        self.assertEqual(register.mean(), 0.05)

    def test_6_plots(self):
        river = {0, 1, 2, 3}
        draws = [river & set(c) for c in combinations(range(12), 6)]
        self.assertEqual(len(draws), 924)
        self.assertEqual(sum(len(d) == 4 for d in draws), 28)
        self.assertEqual(sum(len(d) in (0, 4) for d in draws), 56)
        self.assertAlmostEqual(56 / 924, 0.061, 3)
        self.assertAlmostEqual(924 / 56, 16, delta=0.6)
        self.assertEqual(sum(len(d) == 2 for d in draws), 420)

    def test_7_bus(self):
        minutes = (np.arange(200_000) + 0.5) / 10_000  # a fine grid over 20 minutes
        wait = np.where(minutes < 5, 5 - minutes, 20 - minutes)
        self.assertAlmostEqual(wait.mean(), 6.25, 6)
        mu, variance = st.fmean([5, 15]), st.pvariance([5, 15])
        self.assertEqual((mu, variance), (10, 25))
        self.assertAlmostEqual((mu + variance / mu) / 2, 6.25)
        self.assertAlmostEqual(3 / 4 * 7.5 + 1 / 4 * 2.5, 6.25)


class DescriptiveStatistics(unittest.TestCase):
    def test_1_ratings(self):
        ratings = [3, 4, 2, 3, 5, 4, 3, 2, 4, 3, 5, 3]
        counts = np.bincount(ratings, minlength=6)[1:]
        self.assertEqual(counts.tolist(), [0, 2, 5, 3, 2])
        np.testing.assert_allclose(counts / 12 * 100, [0, 16.7, 41.7, 25, 16.7], atol=0.05)
        np.testing.assert_allclose(counts.cumsum() / 12 * 100, [0, 16.7, 58.3, 83.3, 100], atol=0.05)
        self.assertEqual((st.median(ratings), st.multimode(ratings), sum(ratings)), (3, [3], 41))
        self.assertAlmostEqual(st.fmean(ratings), 3.42, 2)

    def test_2_missing_numbers(self):
        # All sorted lists of five whole numbers with mean 8, median 6 and single mode 5.
        found = [
            (a, b, 6, d, 40 - a - b - 6 - d)
            for a in range(-60, 7)
            for b in range(a, 7)
            for d in range(6, 60)
            if 40 - a - b - 6 - d >= d and st.multimode([a, b, 6, d, 40 - a - b - 6 - d]) == [5]
        ]
        self.assertEqual({x[:3] for x in found}, {(5, 5, 6)})
        self.assertEqual((min(x[4] for x in found), max(x[4] for x in found)), (13, 17))

    def test_3_averages(self):
        self.assertAlmostEqual(np.average([80, 90, 70], weights=[5, 3, 2]), 81)
        self.assertAlmostEqual(1.10 * 0.95 * 1.20, 1.254)
        self.assertAlmostEqual(stats.gmean([1.10, 0.95, 1.20]), 1.0784, 4)
        self.assertAlmostEqual(st.fmean([1.10, 0.95, 1.20]), 1.0833, 4)
        self.assertAlmostEqual(1.0833**3, 1.271, 3)
        self.assertAlmostEqual(stats.hmean([1.60, 2.00]), 80 / 45)
        self.assertAlmostEqual(80 / 45, 1.78, 2)
        self.assertAlmostEqual((40 * 1.6 + 40 * 2) / 80, 1.80)

    def test_4_fence(self):
        old = [12, 15, 11, 18, 20, 14, 16, 13, 19]
        self.assertEqual(np.quantile(old, [0.25, 0.5, 0.75]).tolist(), [13, 15, 18])
        self.assertEqual((13 - 1.5 * 5, 18 + 1.5 * 5), (5.5, 25.5))
        for new, flagged in ((40, True), (26, False)):
            q1, median, q3 = np.quantile([*old, new], [0.25, 0.5, 0.75])
            self.assertEqual((q1, median, q3), (13.25, 15.5, 18.75))
            self.assertEqual(q3 + 1.5 * (q3 - q1), 27)
            self.assertEqual(new > 27, flagged)

    def test_5_zeros_and_hundreds(self):
        x = [0, 100] * 5
        self.assertEqual((st.fmean(x), st.pvariance(x), st.pstdev(x)), (50, 2500, 50))
        self.assertAlmostEqual(st.stdev(x), 52.7, 1)
        for tenths in range(1, 10):
            x = [100] * tenths + [0] * (10 - tenths)
            self.assertAlmostEqual(st.pvariance(x), 100**2 * tenths / 10 * (1 - tenths / 10))
        self.assertAlmostEqual(st.pstdev([100] + [0] * 9), 30)

    def test_6_bars(self):
        counts, widths = np.array([20, 30, 40]), np.array([10, 10, 40])
        self.assertEqual((counts * widths).tolist(), [200, 300, 1600])
        self.assertEqual((counts / widths).tolist(), [2, 3, 1])
        self.assertEqual(counts.sum(), 90)

    def test_7_two_groups(self):
        def group(n, mean, s):
            x = np.random.default_rng(n).normal(size=n)
            return mean + s * (x - x.mean()) / x.std(ddof=1)

        a, b = group(10, 20, 3), group(15, 25, 4)
        both = np.concatenate([a, b])
        self.assertAlmostEqual(both.mean(), 23)
        self.assertAlmostEqual(((a - 23) ** 2).sum(), 171)
        self.assertAlmostEqual(((b - 23) ** 2).sum(), 284)
        self.assertAlmostEqual(both.var(ddof=1), 18.96, 2)
        self.assertAlmostEqual(both.std(ddof=1), 4.35, 2)
        self.assertEqual((81 + 224, 90 + 60), (305, 150))

    def test_8_firm(self):
        x = np.array([30, 32, 35, 36, 38, 400])
        self.assertEqual((x.sum(), np.median(x)), (571, 35.5))
        self.assertAlmostEqual(x.mean(), 95.2, 1)
        self.assertAlmostEqual(x[:-1].mean(), 34.2)
        chain = [
            abs(x.mean() - 35.5),
            np.abs(x - 35.5).mean(),
            np.abs(x - x.mean()).mean(),
            sqrt(((x - x.mean()) ** 2).mean()),
        ]
        np.testing.assert_allclose(chain, [59.7, 62.8, 101.6, 136.4], atol=0.05)


if __name__ == "__main__":
    unittest.main()

"""Recompute the numbers quoted in the note on covariance."""

import unittest
from fractions import Fraction as F
from itertools import product

import numpy as np
from load import load
from scipy.optimize import minimize_scalar

note = load("joint_distributions_and_covariance/covariance")
X, Y = [2, 5, 6, 8, 9], [9, 4, 7, 3, 2]
CAFE = {(0, 0): F(4, 10), (0, 1): F(1, 10), (1, 0): F(2, 10), (1, 1): F(3, 10)}


class Kiosk(unittest.TestCase):
    def test_data_and_table(self):
        self.assertEqual((note.ICE.tolist(), note.UMBRELLAS.tolist()), (X, Y))
        self.assertEqual([a + b for a, b in zip(X, Y)], [11, 9, 13, 11, 11])
        products = [(a - 6) * (b - 5) for a, b in zip(X, Y)]
        self.assertEqual(products, [-16, 1, 0, -4, -9])
        self.assertEqual(sum(products), -28)
        self.assertEqual(sum(a * b for a, b in zip(X, Y)), 122)
        self.assertEqual(122 - 5 * 6 * 5, -28)

    def test_against_numpy(self):
        S = np.cov(X, Y)
        np.testing.assert_allclose(S, [[7.5, -7], [-7, 8.5]])
        self.assertAlmostEqual(note.covariance(note.ICE, note.UMBRELLAS), -7)
        self.assertAlmostEqual(np.var(np.add(X, Y), ddof=1), 2)
        self.assertAlmostEqual(S.sum(), 2)
        self.assertAlmostEqual(np.corrcoef(X, Y)[0, 1], -0.877, places=3)
        self.assertAlmostEqual(np.sqrt(7.5 * 8.5), 7.98, places=2)
        np.testing.assert_allclose([np.var(X), np.var(Y)], [6.0, 6.8])
        self.assertAlmostEqual(-7 / np.sqrt(6.0 * 6.8), -1.10, places=2)
        self.assertAlmostEqual(np.cov(np.multiply(X, 10), np.multiply(Y, 10))[0, 1], -700)

    def test_slope(self):
        slope, _ = np.polyfit(X, Y, 1)
        self.assertAlmostEqual(slope, -7 / 7.5)
        self.assertAlmostEqual(slope, -0.93, places=2)
        left_over = np.var(Y - slope * np.array(X), ddof=1)
        self.assertAlmostEqual(left_over, 1.97, places=2)

    def test_mixtures(self):
        for cov, share, variance in ((-7, 0.52, 0.49), (0, 0.53, 4.0), (7, 0.75, 7.4)):
            fit = minimize_scalar(lambda w, cov=cov: 7.5 * w**2 + 8.5 * (1 - w) ** 2 + 2 * w * (1 - w) * cov)
            self.assertAlmostEqual(fit.x, note.best_share(7.5, 8.5, cov), places=6)
            self.assertAlmostEqual(fit.fun, note.mixture_variance(fit.x, 7.5, 8.5, cov))
            self.assertAlmostEqual(fit.x, share, delta=0.005)
            self.assertAlmostEqual(fit.fun, variance, delta=0.05)

    def test_mixture_of_the_data(self):
        w = 15.5 / 30
        mixed = w * np.array(X) + (1 - w) * np.array(Y)
        self.assertAlmostEqual(np.var(mixed, ddof=1), 0.49, places=2)

    def test_festival_day(self):
        self.assertAlmostEqual(np.cov([*X, 30], [*Y, 30])[0, 1], 94.4)
        self.assertAlmostEqual(note.with_extra_day(note.ICE, note.UMBRELLAS), 94.4)


class Means(unittest.TestCase):
    def test_equal_correlation(self):
        for n, rho in ((10, 0.2), (50, 0.5), (7, 0.0)):
            S = np.full((n, n), rho) + (1 - rho) * np.eye(n)
            weights = np.full(n, 1 / n)
            self.assertAlmostEqual(weights @ S @ weights, note.variance_of_mean(n, rho))
        self.assertAlmostEqual(note.variance_of_mean(10, 0.2), 0.28)
        self.assertAlmostEqual(1 / 0.28, 3.6, places=1)
        self.assertAlmostEqual(note.variance_of_mean(10**9, 0.2), 0.2)


class Cafe(unittest.TestCase):
    def test_covariance(self):
        def mean(g):
            return sum(q * g(x, y) for (x, y), q in CAFE.items())

        cov = mean(lambda x, y: x * y) - mean(lambda x, y: x) * mean(lambda x, y: y)
        self.assertEqual(cov, F(1, 10))

    def test_two_customers(self):
        """All 16 ordered samples of two customers."""
        expected, plus, minus = F(0), F(0), F(0)
        for (a, p), (b, q) in product(CAFE.items(), repeat=2):
            mx, my = F(a[0] + b[0], 2), F(a[1] + b[1], 2)
            s = (a[0] - mx) * (a[1] - my) + (b[0] - mx) * (b[1] - my)  # divided by n - 1 = 1
            self.assertEqual(s, F((a[0] - b[0]) * (a[1] - b[1]), 2))
            self.assertIn(s, (0, F(1, 2), F(-1, 2)))
            expected += p * q * s
            plus += p * q * (s > 0)
            minus += p * q * (s < 0)
        self.assertEqual((expected, expected / 2), (F(1, 10), F(1, 20)))
        self.assertEqual((plus, minus), (F(24, 100), F(4, 100)))


class ZeroAndQuestions(unittest.TestCase):
    def test_parabola(self):
        x = np.arange(-2, 3)
        self.assertEqual((x * (x**2 - 2)).tolist(), [-4, 1, 0, -1, 4])

    def test_sum_and_difference(self):
        x, y = np.array(X), np.array(Y)
        self.assertAlmostEqual(np.cov(x, x + y)[0, 1], 0.5)
        self.assertAlmostEqual(np.cov(x + y, x - y)[0, 1], -1)

    def test_offset(self):
        tau2, sigma2, n = 3.0, 2.0, 6
        S = tau2 * np.ones((n, n)) + sigma2 * np.eye(n)
        self.assertAlmostEqual(S.mean(), tau2 + sigma2 / n)
        d = np.array([1, -1, 0, 0, 0, 0])
        self.assertAlmostEqual(d @ S @ d, 2 * sigma2)

    def test_three_variables(self):
        def smallest(c):
            return np.linalg.eigvalsh(np.full((3, 3), c) + (1 - c) * np.eye(3))[0]

        self.assertAlmostEqual(3 + 6 * -0.6, -0.6)
        self.assertLess(smallest(-0.6), 0)
        self.assertAlmostEqual(smallest(-0.5), 0)


if __name__ == "__main__":
    unittest.main()

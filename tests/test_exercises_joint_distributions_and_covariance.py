"""Recalculate the numbers in the solutions of exercises/joint_distributions_and_covariance."""

import unittest
from fractions import Fraction as F
from itertools import product
from math import comb, pi, sqrt

import numpy as np
from scipy import integrate, optimize, stats


class JointDistributions(unittest.TestCase):
    def test_1_books(self):
        p = np.array([[0.10, 0.15, 0.05], [0.10, 0.20, 0.40]])
        x_margin, y_margin = p.sum(axis=1), p.sum(axis=0)
        np.testing.assert_allclose(x_margin, [0.3, 0.7])
        np.testing.assert_allclose(y_margin, [0.20, 0.35, 0.45])
        rows = p / p.sum(axis=1, keepdims=True)
        np.testing.assert_allclose(rows, [[1 / 3, 1 / 2, 1 / 6], [1 / 7, 2 / 7, 4 / 7]])
        means = rows @ [0, 1, 2]
        np.testing.assert_allclose(means, [5 / 6, 10 / 7])
        np.testing.assert_allclose(means, [0.83, 1.43], atol=0.005)
        self.assertAlmostEqual(means @ x_margin, 1.25)
        self.assertAlmostEqual(y_margin @ [0, 1, 2], 1.25)
        self.assertAlmostEqual(x_margin[0] * y_margin[0], 0.06)

    def test_2_trucks(self):
        late = integrate.quad(lambda t: (t - 20) / 120**2, 20, 120)[0]
        self.assertAlmostEqual(2 * late, 25 / 36)
        self.assertAlmostEqual(25 / 36, 0.694, 3)
        self.assertAlmostEqual(1 - 25 / 36, 0.306, 3)
        even = optimize.brentq(lambda d: ((120 - d) / 120) ** 2 - 0.5, 0, 120)
        self.assertAlmostEqual(even, 35.1, 1)

    def test_3_tilted_density(self):
        def mean(g, upper=1):
            return integrate.dblquad(lambda y, x: g(x, y) * (x + y), 0, upper, 0, upper)[0]

        self.assertAlmostEqual(mean(lambda x, y: 1), 1)
        self.assertAlmostEqual(mean(lambda x, y: x), 7 / 12)
        self.assertAlmostEqual(mean(lambda x, y: 1, upper=0.5), 1 / 8)
        self.assertAlmostEqual(mean(lambda x, y: x * y), 1 / 3)
        self.assertAlmostEqual(mean(lambda x, y: (x - 7 / 12) * (y - 7 / 12)), -1 / 144)

    def test_4_die_and_coins(self):
        joint = {}
        for x in range(1, 7):
            for coins in product((0, 1), repeat=x):
                key = x, sum(coins)
                joint[key] = joint.get(key, 0) + F(1, 6 * 2**x)
        self.assertTrue(all(p == F(comb(x, y), 6 * 2**x) for (x, y), p in joint.items()))
        self.assertEqual(sum(y * p for (_, y), p in joint.items()), F(7, 4))
        silent = sum(p for (_, y), p in joint.items() if y == 0)
        self.assertEqual(silent, F(63, 384))
        self.assertAlmostEqual(float(silent), 0.164, 3)
        self.assertEqual(joint[1, 0] / silent, F(32, 63))
        self.assertAlmostEqual(32 / 63, 0.508, 3)

    def test_5_instructor(self):
        self.assertAlmostEqual(stats.norm(-1, sqrt(0.75)).sf(-2), 0.876, 3)
        self.assertAlmostEqual(sqrt(0.75), 0.866, 3)
        self.assertAlmostEqual(1 / sqrt(0.75), 1.155, 3)
        self.assertAlmostEqual(7 / 8, 0.876, 2)

    def test_6_disk(self):
        self.assertAlmostEqual(integrate.quad(lambda x: 2 / pi * sqrt(1 - x * x), -1, 1)[0], 1)
        self.assertAlmostEqual(sqrt(1 - 0.6**2), 0.8)
        self.assertGreater(0.9**2 + 0.9**2, 1)


class Covariance(unittest.TestCase):
    def test_1_pupils(self):
        x, y = np.array([2, 4, 6, 8]), np.array([1, 5, 4, 10])
        self.assertAlmostEqual(np.cov(x, y)[0, 1], 26 / 3)
        self.assertAlmostEqual(np.cov(x + 100, y)[0, 1], 26 / 3)
        self.assertAlmostEqual(np.cov(x, 3 * y)[0, 1], 26)
        self.assertAlmostEqual(x.var(ddof=1), 6.67, 2)
        self.assertAlmostEqual(y.var(ddof=1), 14)
        self.assertAlmostEqual((x + y).var(ddof=1), 38)

    def test_2_rules(self):
        s = np.array([[4, 3], [3, 9]])
        variances = [np.array(a) @ s @ np.array(a) for a in ((1, 1), (1, -1), (2, -3))]
        self.assertEqual(variances, [19, 7, 61])
        self.assertEqual(np.array([2, 0]) @ s @ np.array([0, 3]), 18)
        self.assertEqual(np.array([1, 0]) @ s @ np.array([-3 / 4, 1]), 0)

    def test_3_reports(self):
        self.assertGreater(10, 2 * 4)
        self.assertAlmostEqual(0.9 * 100 * 1000, 90_000)
        x = np.array([-1, 0, 1])
        self.assertEqual((x * x**2).mean() - x.mean() * (x**2).mean(), 0)

    def test_4_patients(self):
        paired = np.array([1, -1]) @ np.array([[100, 80], [80, 100]]) @ np.array([1, -1]) / 20
        self.assertEqual((paired, 100 / 20 + 100 / 20, 200 / paired), (2, 10, 100))

    def test_5_die(self):
        for n in (1, 2, 4):
            throws = np.array(list(product(range(1, 7), repeat=n)))
            ones, sixes = (throws == 1).sum(axis=1), (throws == 6).sum(axis=1)
            table = np.cov(ones, sixes, ddof=0)
            np.testing.assert_allclose(table, np.array([[5, -1], [-1, 5]]) * n / 36)
            self.assertAlmostEqual(np.corrcoef(ones, sixes)[0, 1], -1 / 5)

    def test_6_direction(self):
        values, vectors = np.linalg.eigh([[4, 3], [3, 9]])
        np.testing.assert_allclose(values, [2.59, 10.41], atol=0.006)
        self.assertAlmostEqual(values[1], (13 + sqrt(61)) / 2)
        np.testing.assert_allclose(abs(vectors[:, 1]), [0.42, 0.91], atol=0.005)
        self.assertAlmostEqual(vectors[1, 1] / vectors[0, 1], 2.14, 1)
        self.assertAlmostEqual(values[1] / 13, 0.80, 2)

    def test_7_mean_and_deviation(self):
        n = 5
        mean = np.full(n, 1 / n)
        for i in range(n):
            self.assertAlmostEqual(mean @ (np.eye(n)[i] - mean), 0)


class Correlation(unittest.TestCase):
    def test_1_judges(self):
        first, second = [1, 2, 3, 4, 5], [2, 1, 4, 3, 5]
        self.assertAlmostEqual(stats.pearsonr(first, second)[0], 0.8)
        self.assertAlmostEqual(stats.spearmanr(first, second)[0], 0.8)
        self.assertAlmostEqual(stats.kendalltau(first, second)[0], 0.6)

    def test_2_far_points(self):
        x, y = np.arange(1, 7), np.array([1, 2, 3, 4, 5, 30])
        self.assertEqual((x.mean(), y.mean()), (3.5, 7.5))
        np.testing.assert_allclose(np.cov(x, y) * 5, [[17.5, 77.5], [77.5, 617.5]])
        self.assertAlmostEqual(stats.pearsonr(x, y)[0], 0.746, 3)
        self.assertAlmostEqual(stats.spearmanr(x, y)[0], 1)
        a, b = np.array([0, 0, 1, 1, 10]), np.array([0, 1, 0, 1, 10])
        self.assertAlmostEqual(stats.pearsonr(a[:4], b[:4])[0], 0)
        np.testing.assert_allclose(np.cov(a, b) * 4, [[73.2, 72.2], [72.2, 73.2]])
        self.assertAlmostEqual(stats.pearsonr(a, b)[0], 0.986, 3)

    def test_3_cars(self):
        s = np.array([[4, -16], [-16, 100]])  # covariance -0.8 * 2 * 10
        slopes = s[0, 1] / s[0, 0], s[0, 1] / s[1, 1]
        self.assertEqual(slopes, (-4, -0.16))
        self.assertAlmostEqual(slopes[0] * slopes[1], 0.8**2)
        self.assertAlmostEqual(slopes[1] * -4, 0.64)

    def test_4_gain(self):
        for rho in (0, 0.5, -0.3):
            turn = np.array([[1, 0], [-1, 1]])  # (X, Y) to (X, Y - X)
            s = turn @ np.array([[1, rho], [rho, 1]]) @ turn.T
            self.assertAlmostEqual(s[0, 1] / sqrt(s[0, 0] * s[1, 1]), -sqrt((1 - rho) / 2))
        self.assertAlmostEqual(-1 / sqrt(2), -0.71, 2)

    def test_5_noise(self):
        s = np.array([[1, 0.8], [0.8, 1]]) + np.eye(2) / 4
        self.assertAlmostEqual(s[0, 1] / s[0, 0], 0.64)
        self.assertAlmostEqual(1 / 1.25, 0.8)
        self.assertAlmostEqual(0.64 / sqrt(0.8 * 0.8), 0.8)

    def test_6_sample_size(self):
        def p_value(n, r=0.3):  # exact distribution of r for rho = 0
            return 2 * stats.beta(n / 2 - 1, n / 2 - 1, loc=-1, scale=2).sf(r)

        self.assertEqual(min(n for n in range(5, 100) if p_value(n) < 0.05), 44)
        self.assertAlmostEqual(4 * 0.91 / 0.09, 40.4, 1)
        for n, t, quantile in ((43, 2.014, 2.020), (44, 2.038, 2.018)):
            self.assertAlmostEqual(0.3 * sqrt((n - 2) / 0.91), t, 3)
            self.assertAlmostEqual(stats.t(n - 2).ppf(0.975), quantile, 3)
        z = np.arctanh(0.3)
        self.assertAlmostEqual(z, 0.310, 3)
        self.assertAlmostEqual(1 / sqrt(41), 0.156, 3)
        for n, limits in ((44, (0.00, 0.55)), (400, (0.21, 0.39))):
            found = np.tanh(z + np.array([-1.96, 1.96]) / sqrt(n - 3))
            np.testing.assert_allclose(found, limits, atol=0.005)


if __name__ == "__main__":
    unittest.main()

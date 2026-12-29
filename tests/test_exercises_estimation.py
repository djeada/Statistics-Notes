"""Recalculate the numbers in the solutions of exercises/estimation."""

import unittest
from math import exp, log, sqrt

import numpy as np
from scipy import optimize, stats


def best(log_likelihood, low, high):
    return optimize.minimize_scalar(
        lambda x: -log_likelihood(x), bounds=(low, high), method="bounded", options={"xatol": 1e-10}
    ).x


class PointEstimation(unittest.TestCase):
    def test_2_scales(self):
        def variance(w):
            return np.array([w, 1 - w]) @ np.diag([1, 4]) @ np.array([w, 1 - w])

        self.assertEqual(variance(0.5), 1.25)
        found = optimize.minimize_scalar(variance)
        self.assertAlmostEqual(found.x, 0.8)
        self.assertAlmostEqual(found.fun, 0.8)
        self.assertAlmostEqual(1 / found.fun, 1 + 1 / 4)

    def test_3_mails(self):
        mails = [2, 0, 3, 1, 4, 2]
        self.assertEqual(sum(mails), 12)
        self.assertAlmostEqual(best(lambda m: stats.poisson(m).logpmf(mails).sum(), 0.1, 9), 2, 5)
        self.assertAlmostEqual(sqrt(2 / 6), 0.58, 2)
        self.assertAlmostEqual(stats.poisson(2).pmf(0), 0.135, 3)
        self.assertAlmostEqual(1 / 6, 0.167, 3)
        self.assertAlmostEqual(sqrt(2 / 200), 0.1)
        self.assertGreater(200 / 6, 30)
        self.assertAlmostEqual(sqrt(200 / 6), 6, delta=0.3)

    def test_4_lamps(self):
        failed = [150, 380, 610, 860]
        self.assertEqual((sum(failed) / 4, sum(failed) + 6 * 1000), (500, 8000))

        def log_likelihood(mean):
            lamp = stats.expon(scale=mean)
            return lamp.logpdf(failed).sum() + 6 * lamp.logsf(1000)

        self.assertAlmostEqual(best(log_likelihood, 100, 20_000), 2000, 1)

    def test_5_fish(self):
        self.assertEqual((8 / 40, 50 * 40 / 8), (0.2, 250))
        self.assertAlmostEqual(51 * 41 / 9 - 1, 231, 0)
        likelihood = {n: stats.hypergeom(n, 50, 40).pmf(8) for n in range(90, 1500)}
        self.assertIn(max(likelihood, key=likelihood.get), (249, 250))
        self.assertGreater(stats.hypergeom(90, 50, 40).pmf(0), 0)
        # The rule is too large on average, even without the samples in which it is infinite.
        x = np.arange(1, 41)
        p = stats.hypergeom(250, 50, 40).pmf(x)
        self.assertGreater((2000 / x) @ p / p.sum(), 250)

    def test_6_divisor(self):
        def error(divisor, n=10, sigma2=4):  # exact, through the chi-square distribution
            q = stats.chi2(n - 1, scale=sigma2)
            return q.expect(lambda v: (v / divisor - sigma2) ** 2)

        self.assertAlmostEqual(error(9), 3.56, 2)
        self.assertAlmostEqual(error(10), 3.04, 2)
        self.assertAlmostEqual(error(11), 32 / 11, 4)
        self.assertAlmostEqual(32 / 11, 2.91, 2)
        self.assertEqual(min(range(5, 20), key=error), 11)
        self.assertAlmostEqual(2 * 9 * 16 / 100, 2.88)

    def test_7_information(self):
        def information(log_probabilities, rate, step=1e-4):  # variance of the score
            p = np.exp(log_probabilities(rate))
            score = (log_probabilities(rate + step) - log_probabilities(rate - step)) / (2 * step)
            return p @ score**2

        def empty(m):
            return np.array([-m, log(1 - exp(-m))])

        for rate, full, short in ((2, 0.5, 0.157), (0.1, 10, 9.5)):
            self.assertAlmostEqual(information(lambda m: stats.poisson(m).logpmf(range(60)), rate), full, 3)
            self.assertAlmostEqual(information(empty, rate), 1 / (exp(rate) - 1), 3)
            self.assertAlmostEqual(1 / (exp(rate) - 1), short, delta=0.02 if rate < 1 else 0.0005)
        self.assertAlmostEqual(0.5 * (exp(2) - 1), 3.2, 1)


if __name__ == "__main__":
    unittest.main()

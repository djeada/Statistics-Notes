"""Recalculate the numbers in notes/random_variables_and_distributions/statistical_moments.md."""

import unittest
from fractions import Fraction as F

import numpy as np
import pandas as pd
import sympy as sp
from load import load
from scipy import integrate, optimize, stats

note = load("random_variables_and_distributions/statistical_moments")


def moments(values, probabilities):
    """Mean, variance, skewness and kurtosis with numpy arrays."""
    x, p = np.asarray(values, float), np.asarray(probabilities, float)
    mean = x @ p
    var = (x - mean) ** 2 @ p
    z = (x - mean) / var**0.5
    return mean, var, z**3 @ p, z**4 @ p


class Games(unittest.TestCase):
    def test_all_four(self):
        for name, values, probabilities, skew, kurt in (
            ("coin", (-30, 30), (0.5, 0.5), 0, 1),
            ("ticket", (-10, 90), (0.9, 0.1), 2.67, 8.11),
            ("insurer", (-90, 10), (0.1, 0.9), -2.67, 8.11),
            ("quiet", (-90, 0, 90), (1 / 18, 16 / 18, 1 / 18), 0, 9),
        ):
            m, v, g, k = moments(values, probabilities)
            self.assertAlmostEqual(m, 0, 9)
            self.assertAlmostEqual(v, 900, 9)
            self.assertAlmostEqual(g, skew, 2)
            self.assertAlmostEqual(k, kurt, 2)
            exact = note.shape(note.GAMES[name])
            self.assertAlmostEqual(float(exact[0]), g, 9)
            self.assertAlmostEqual(float(exact[1]), k, 9)

    def test_plugged_in(self):
        self.assertAlmostEqual(0.9 * 100, 90)
        self.assertAlmostEqual(0.1 * 90**2, 810)
        self.assertAlmostEqual(0.1 * 90**3 - 0.9 * 10**3, 72_000)
        self.assertEqual(F(72_000, 27_000), F(8, 3))
        self.assertEqual(round(16 / 18, 2), 0.89)
        self.assertEqual(F(3**4, 9), 9)

    def test_price_moves_nothing(self):
        raw = [F(1, 10) * 100**k for k in (1, 2, 3)]
        self.assertEqual(raw, [10, 1000, 100_000])
        self.assertEqual(raw[1] - raw[0] ** 2, 900)
        self.assertEqual(-3 * raw[0] * raw[1], -30_000)
        self.assertEqual(raw[2] - 3 * raw[0] * raw[1] + 2 * raw[0] ** 3, 72_000)
        for a in (-20, 5, 40):  # E(X - a)^2 = variance + (mean - a)^2
            self.assertEqual(sum(p * (x - a) ** 2 for x, p in note.GAMES["ticket"].items()), 900 + a * a)


class Kurtosis(unittest.TestCase):
    def test_areas(self):
        root = 3**0.5
        for x, quoted in (
            (stats.uniform(-root, 2 * root), 1.8),
            (stats.norm(), 3),
            (stats.laplace(scale=0.5**0.5), 6),
        ):
            self.assertAlmostEqual(float(x.var()), 1, 9)
            area = 2 * integrate.quad(lambda z, x=x: z**4 * x.pdf(z), 0, 40, points=[root], limit=200)[0]
            self.assertAlmostEqual(area, quoted, 6)

    def test_normal_tail_share(self):
        z = np.random.default_rng(3).standard_normal(4_000_000)
        far = abs(z) > 2
        self.assertAlmostEqual((z[far] ** 4).sum() / (z**4).sum(), 0.55, 2)
        self.assertEqual(round(100 * 2 * stats.norm.sf(2), 2), 4.55)

    def test_flat_top(self):
        rng = np.random.default_rng(4)
        x = rng.uniform(-1, 1, 4_000_000)
        rare = rng.random(x.size) < 0.01
        x[rare] = rng.choice([-10, 10], rare.sum())
        self.assertAlmostEqual(stats.kurtosis(x, fisher=False), 57, delta=1)
        variance, fourth = 0.99 / 3 + 1, 0.99 / 5 + 100
        self.assertEqual(round(fourth / variance**2), 57)

    def test_chebyshev(self):
        self.assertEqual(sum(p for x, p in note.GAMES["quiet"].items() if abs(x) >= 90), F(1, 9))
        self.assertEqual(round(2 * stats.norm.sf(3), 4), 0.0027)
        self.assertEqual(round(3 / 81, 3), 0.037)


class Data(unittest.TestCase):
    x = np.array([26, 34, 21, 55, 23, 28, 40, 18, 31, 24])

    def test_deliveries(self):
        np.testing.assert_array_equal(self.x, note.DELIVERIES)
        d = [int(v) - 30 for v in self.x]
        sums = [sum(v**k for v in d) for k in (1, 2, 3, 4)]
        self.assertEqual(sums, [0, 1072, 13_602, 432_148])
        self.assertEqual(25**4, 390_625)
        self.assertEqual(round(390_625 / 432_148, 2), 0.90)
        self.assertEqual(round(1360.2 / 107.2**1.5, 2), 1.23)
        self.assertEqual(round(43_214.8 / 107.2**2, 2), 3.76)

    def test_corrections(self):
        g1, g2, n = 1360.2 / 107.2**1.5, 43_214.8 / 107.2**2 - 3, 10
        self.assertEqual(round(g2, 2), 0.76)
        corrected = g1 * (n * (n - 1)) ** 0.5 / (n - 2), (n - 1) / ((n - 2) * (n - 3)) * ((n + 1) * g2 + 6)
        self.assertEqual(tuple(round(v, 2) for v in corrected), (1.45, 2.31))
        series = pd.Series(self.x)
        self.assertAlmostEqual(series.skew(), corrected[0], 9)
        self.assertAlmostEqual(series.kurt(), corrected[1], 9)
        self.assertAlmostEqual(stats.kurtosis(self.x), g2, 9)
        self.assertAlmostEqual(corrected[1] / g2, 3, 1)

    def test_correction_unbiased_for_normal_data(self):
        z = np.random.default_rng(5).standard_normal((200_000, 10))
        self.assertAlmostEqual(stats.kurtosis(z, axis=1, bias=False).mean(), 0, delta=0.02)
        self.assertLess(stats.kurtosis(z, axis=1).mean(), -0.5)

    def test_largest_skewness_of_ten_values(self):
        limit = (10 - 2) / (10 - 1) ** 0.5
        self.assertAlmostEqual(limit, 8 / 3, 12)
        rng = np.random.default_rng(6)
        best = max(
            -optimize.minimize(lambda x: -stats.skew(x), rng.standard_exponential(10) ** 3, method="BFGS").fun
            for _ in range(8)
        )
        self.assertLessEqual(best, limit + 1e-9)
        self.assertAlmostEqual(best, limit, 3)

    def test_lognormal_samples(self):
        self.assertEqual(round((np.e + 2) * (np.e - 1) ** 0.5, 2), 6.18)
        rng = np.random.default_rng(7)
        for n, low, high in ((10, 1.1, 1.3), (100, 2.7, 3.1), (10_000, 5.0, 5.7)):
            skew = stats.skew(np.exp(rng.standard_normal((800, n))), axis=1)
            self.assertTrue(low < np.median(skew) < high, (n, np.median(skew)))
            if n == 10_000:
                self.assertGreater((skew < 6.18).mean(), 0.65)


class Generating(unittest.TestCase):
    t = sp.symbols("t", real=True)

    def test_ticket(self):
        m = sp.Rational(9, 10) + sp.exp(100 * self.t) / 10
        first, second = (sp.diff(m, self.t, k).subs(self.t, 0) for k in (1, 2))
        self.assertEqual((first, second, second - first**2), (10, 1000, 900))

    def test_exponential(self):
        m = 1 / (1 - self.t)
        for k in range(1, 6):
            self.assertEqual(sp.diff(m, self.t, k).subs(self.t, 0), sp.factorial(k))
            self.assertAlmostEqual(
                integrate.quad(lambda x, k=k: x**k * np.exp(-x), 0, 80)[0], float(sp.factorial(k)), 6
            )
        self.assertEqual(6 - 3 * 2 + 2, 2)
        self.assertAlmostEqual(float(stats.expon(scale=7).stats("s")), 2)

    def test_log_mgf_gives_cumulants(self):
        """Fourth derivative of ln M at 0 is mu_4 - 3 sigma^4, third is mu_3 (for the ticket)."""
        log_m = sp.log(sp.Rational(9, 10) * sp.exp(-10 * self.t) + sp.exp(90 * self.t) / 10)
        values = [sp.diff(log_m, self.t, k).subs(self.t, 0) for k in (1, 2, 3, 4)]
        self.assertEqual(values, [0, 900, 72_000, 6_570_000 - 3 * 900**2])
        mu, s = sp.symbols("mu sigma", positive=True)
        normal = mu * self.t + s**2 * self.t**2 / 2
        self.assertEqual([sp.diff(normal, self.t, k) for k in (3, 4)], [0, 0])

    def test_hundred_tickets(self):
        wins = stats.binom(100, 0.1)  # the total is a straight line in the number of wins
        self.assertAlmostEqual(float(wins.stats("s")), 0.267, 3)
        self.assertAlmostEqual(100 * wins.std(), 300)
        self.assertEqual(round(100 * 72_000 / 300**3, 3), 0.267)
        self.assertAlmostEqual(float(wins.stats("k")), (73 / 9 - 3) / 100, 9)

    def test_simulated_mgf(self):
        rng = np.random.default_rng(9)
        at = np.array([np.exp(0.9 * rng.exponential(size=10_000)).mean() for _ in range(1500)])
        self.assertAlmostEqual((at < 10).mean(), 0.9, 1)
        self.assertAlmostEqual(np.median(at), 7, delta=0.5)
        self.assertAlmostEqual(1 / (1 - 0.9), 10)


class Questions(unittest.TestCase):
    def test_bound(self):
        rng = np.random.default_rng(10)
        for _ in range(300):
            _, _, g, k = moments(rng.normal(size=4), rng.dirichlet(np.ones(4)))
            self.assertGreaterEqual(k, 1 + g * g - 1e-9)
        self.assertAlmostEqual(1 + (8 / 3) ** 2, 8.11, 2)

    def test_zero_skewness(self):
        x, p = (-4, 1, 5), (F(1, 3), F(1, 2), F(1, 6))
        self.assertEqual(sum(p), 1)
        self.assertEqual(sum(a * b for a, b in zip(x, p, strict=True)), 0)
        self.assertEqual(sum(a**3 * b for a, b in zip(x, p, strict=True)), 0)

    def test_gamma_fit(self):
        fitted = stats.gamma(2, scale=1 / 0.5)
        self.assertAlmostEqual(fitted.mean(), 4)
        self.assertAlmostEqual(fitted.var(), 8)
        self.assertAlmostEqual(float(fitted.stats("s")), 1.41, 2)

    def test_insurer(self):
        claims = stats.binom(400, 0.1)  # result = 10 (400 - N) - 90 N = 4000 - 100 N
        self.assertAlmostEqual(4000 - 100 * claims.mean(), 0)
        self.assertAlmostEqual(100 * claims.std(), 600)
        self.assertAlmostEqual(-float(claims.stats("s")), -0.13, 2)
        self.assertLess(claims.sf(58), 0.005)
        self.assertEqual((400 * 30, 400 * 90), (12_000, 36_000))


if __name__ == "__main__":
    unittest.main()

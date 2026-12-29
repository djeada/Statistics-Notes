"""Recalculate the numbers in notes/random_variables_and_distributions/continuous/log_normal_distribution.md."""

import unittest
from fractions import Fraction as F
from math import comb, exp, log, sqrt

import numpy as np
from load import load
from scipy import stats
from scipy.integrate import quad

note = load("random_variables_and_distributions/log_normal_distribution")
INCOME = note.incomes()
PHI = stats.norm.cdf


class Savers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Exact fractions: value and probability for each number of good years."""
        cls.result = [(F(3, 2) ** g * F(3, 5) ** (20 - g), F(comb(20, g), 2**20)) for g in range(21)]

    def test_mean_and_median(self):
        mean = sum(v * p for v, p in self.result)
        self.assertEqual(mean, F(105, 100) ** 20)
        self.assertAlmostEqual(float(mean), 2.65, 2)
        self.assertEqual(self.result[10][0], F(9, 10) ** 10)
        self.assertAlmostEqual(0.9**10, 0.35, 2)
        self.assertLess(sum(p for _, p in self.result[:10]), F(1, 2))
        self.assertGreater(sum(p for _, p in self.result[:11]), F(1, 2))

    def test_who_has_the_money(self):
        lost = [(v, p) for v, p in self.result if v < 1]
        self.assertEqual(len(lost), 12)  # 0 to 11 good years
        self.assertAlmostEqual(float(1 - sum(p for _, p in lost)), 0.25, 2)
        mean = float(F(105, 100) ** 20)
        self.assertAlmostEqual(float(sum(v * p for v, p in lost)) / mean, 0.09, 2)
        self.assertAlmostEqual(float(sum(p for _, p in self.result[14:])), 0.06, 2)
        self.assertAlmostEqual(float(sum(v * p for v, p in self.result[14:])) / mean, 0.66, 2)
        self.assertAlmostEqual(float(sum(p for v, p in self.result if v > mean)), 0.13, 2)

    def test_logarithms(self):
        up, down = log(1.5), log(0.6)
        self.assertAlmostEqual(up, 0.405, 3)
        self.assertAlmostEqual(down, -0.511, 3)
        self.assertAlmostEqual(np.mean([up, down]), -0.053, 3)
        self.assertAlmostEqual(np.std([up, down]), 0.458, 3)
        mu, sigma = 20 * np.mean([up, down]), sqrt(20) * np.std([up, down])
        self.assertAlmostEqual(mu, -1.05, 2)
        self.assertAlmostEqual(sigma, 2.05, 2)
        self.assertAlmostEqual(mu, -1.054, 3)
        self.assertAlmostEqual(sigma, 2.049, 3)
        self.assertAlmostEqual(exp(mu + sigma**2 / 2), 2.84, 2)
        self.assertAlmostEqual(exp(5 * mu + 5 * sigma**2 / 2), 186, 0)
        self.assertAlmostEqual(1.05**100, 132, -1)
        self.assertEqual(round(1.05**100), 132)

    def test_survey_of_hundred(self):
        value = np.array([float(v) for v, _ in self.result])
        good = np.random.default_rng(70).binomial(20, 0.5, size=(50_000, 100))
        self.assertAlmostEqual(np.mean(value[good].mean(axis=1) < 1.05**20), 0.63, 2)

    def test_paths_in_the_figure(self):
        good = np.random.default_rng(21).random((12, 20)) < 0.5
        final = np.prod(np.where(good, 1.5, 0.6), axis=1)
        self.assertEqual(np.sum(final > 1.05**20), 3)


class Formulas(unittest.TestCase):
    def test_moments_by_integration(self):
        mu, sigma = 0.3, 0.7
        for m in (1, 2, 3):
            direct = quad(lambda y, m=m: exp(m * y) * stats.norm.pdf(y, mu, sigma), -10, 15, limit=200)[0]
            self.assertAlmostEqual(direct, exp(m * mu + m**2 * sigma**2 / 2), 6)
        x = stats.lognorm(sigma, scale=exp(mu))
        self.assertAlmostEqual(x.var(), (exp(sigma**2) - 1) * exp(mu + sigma**2 / 2) ** 2)
        self.assertAlmostEqual(note.summary(mu, sigma)[2], x.std())
        t = 1.7
        density = exp(-((log(t) - mu) ** 2) / (2 * sigma**2)) / (t * sigma * sqrt(2 * np.pi))
        self.assertAlmostEqual(density, x.pdf(t))
        self.assertAlmostEqual(PHI((log(t) - mu) / sigma), x.cdf(t))

    def test_money_is_shifted(self):
        mu, sigma = 0.3, 0.7
        x = stats.lognorm(sigma, scale=exp(mu))
        money = quad(lambda t: t * x.pdf(t), 0, 2)[0] / x.mean()
        self.assertAlmostEqual(money, PHI((log(2) - mu - sigma**2) / sigma))

    def test_shapes(self):
        self.assertAlmostEqual(sqrt(exp(0.01) - 1), 0.1003, 4)
        for sigma, mean in ((0.5, 1.13), (1, 1.65)):
            self.assertAlmostEqual(stats.lognorm(sigma).mean(), mean, 2)
        x = np.linspace(0.01, 3, 30_000)
        self.assertAlmostEqual(x[stats.lognorm(1).pdf(x).argmax()], 0.37, 2)
        self.assertAlmostEqual(exp(-1), 0.37, 2)


class Incomes(unittest.TestCase):
    def setUp(self):
        self.m, self.s = np.log(INCOME).mean(), np.log(INCOME).std(ddof=1)

    def test_data(self):
        self.assertEqual(len(INCOME), 235)
        self.assertEqual((round(INCOME.mean()), round(np.median(INCOME))), (982, 884))
        self.assertAlmostEqual(np.mean(INCOME < INCOME.mean()), 0.65, 2)
        self.assertAlmostEqual(self.m, 6.7862, 4)
        self.assertAlmostEqual(self.s, 0.4400, 4)
        self.assertEqual((round(INCOME.std(ddof=1)), round(INCOME.max())), (519, 4958))

    def test_model(self):
        self.assertEqual(round(exp(6.7862)), 886)
        self.assertAlmostEqual(exp(0.44**2 / 2), 1.102, 3)
        self.assertEqual(round(exp(6.7862 + 0.44**2 / 2)), 976)
        self.assertAlmostEqual(886 * 1.102, 976, 0)
        model = stats.lognorm(self.s, scale=exp(self.m))
        self.assertEqual((round(model.median()), round(model.mean())), (886, 976))
        for q, observed, expected in [
            (0.05, 452, 429),
            (0.25, 639, 658),
            (0.75, 1164, 1191),
            (0.95, 1939, 1826),
        ]:
            self.assertEqual(round(np.quantile(INCOME, q)), observed)
            self.assertEqual(round(exp(self.m + self.s * stats.norm.ppf(q))), expected)

    def test_factor(self):
        self.assertAlmostEqual(exp(0.440), 1.55, 2)
        low, high = exp(self.m - self.s), exp(self.m + self.s)
        self.assertEqual((round(low), round(high)), (570, 1375))
        self.assertEqual((round(exp(6.7862 - 0.44)), round(exp(6.7862 + 0.44))), (570, 1375))
        self.assertAlmostEqual(np.mean((INCOME > low) & (INCOME < high)), 0.67, 2)
        self.assertAlmostEqual(PHI(-982 / 519), 0.03, 2)

    def test_richest(self):
        z = (log(INCOME.max()) - self.m) / self.s
        self.assertAlmostEqual(z, 3.9, 1)
        self.assertAlmostEqual(235 * PHI(-z), 0.01, 2)


class Questions(unittest.TestCase):
    def test_share_price(self):
        price = stats.lognorm(0.1)
        self.assertAlmostEqual(price.mean(), 1.005, 3)
        self.assertAlmostEqual(price.var(), 0.0102, 4)
        self.assertAlmostEqual(log(0.9) / 0.1, -1.054, 3)
        self.assertAlmostEqual(log(1.1) / 0.1, 0.953, 3)
        self.assertAlmostEqual(price.cdf(0.9), 0.146, 3)
        self.assertAlmostEqual(price.sf(1.1), 0.170, 3)
        self.assertAlmostEqual(1 / 1.1, 0.909, 3)

    def test_part_of_the_money(self):
        self.assertEqual(F(5, 4) * F(4, 5), 1)
        self.assertAlmostEqual(1.125 * 0.9, 1.0125)
        self.assertAlmostEqual(sqrt(1.0125) - 1, 0.006, 3)
        self.assertAlmostEqual((1.125 + 0.9) / 2, 1.0125)
        f = np.linspace(0, 1, 10_001)
        self.assertAlmostEqual(f[((1 + 0.5 * f) * (1 - 0.4 * f)).argmax()], 0.25, 3)

    def test_machines(self):
        price = stats.lognorm(0.8, scale=exp(5))
        self.assertEqual((round(price.median()), round(price.mean())), (148, 204))
        self.assertGreater(1 - 148 / 204, 0.25)

    def test_richest_tenth(self):
        self.assertAlmostEqual(stats.norm.ppf(0.9), 1.282, 3)
        self.assertAlmostEqual(1 - PHI(1.282 - 0.44), 0.20, 2)
        self.assertAlmostEqual(1 - PHI(1.282 - 2.05), 0.78, 2)
        top = np.sort(INCOME)[-24:].sum() / INCOME.sum()
        self.assertAlmostEqual(top, 0.22, 2)
        x = np.sort(np.random.default_rng(2).lognormal(0, 0.44, 1_000_000))
        self.assertAlmostEqual(x[-100_000:].sum() / x.sum(), 0.20, 2)


if __name__ == "__main__":
    unittest.main()

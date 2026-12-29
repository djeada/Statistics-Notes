"""Recalculate the numbers in notes/time_series/stationarity.md."""

import unittest
import warnings
from fractions import Fraction as F
from math import log

import numpy as np
import statsmodels.api as sm
from load import load
from scipy import stats
from statsmodels.tsa.arima_process import ArmaProcess
from statsmodels.tsa.stattools import acf, adfuller, kpss

note = load("time_series/stationarity")
MACRO = sm.datasets.macrodata.load_pandas().data
NILE = sm.datasets.nile.load_pandas().data.set_index("year")["volume"]


def adf(x, terms="c", **options):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return adfuller(x, regression=terms, **options)


def level_test(x, terms="c", nlags="auto"):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return kpss(x, regression=terms, nlags=nlags)


class FirstOrder(unittest.TestCase):
    def test_start(self):
        """Mean and variance from the weights of the shocks instead of the recursion."""
        phi = F(4, 5)
        mean = [sum(phi**k for k in range(t)) for t in range(6)]
        variance = [sum(phi ** (2 * k) for k in range(t)) for t in range(6)]
        self.assertEqual([float(m) for m in mean[:5]], [0, 1, 1.8, 2.44, 2.952])
        self.assertEqual([round(float(v), 2) for v in variance[:5]], [0, 1, 1.64, 2.05, 2.31])
        m, v = note.mean_and_variance(5)
        np.testing.assert_allclose(m, [float(x) for x in mean])
        np.testing.assert_allclose(v, [float(x) for x in variance])

    def test_limits(self):
        gamma = ArmaProcess([1, -0.8], [1]).acovf(11)
        self.assertAlmostEqual(1 / (1 - 0.8), 5)
        self.assertAlmostEqual(gamma[0], 2.78, 2)
        self.assertAlmostEqual(gamma[1], 2.22, 2)
        self.assertAlmostEqual(gamma[10] / gamma[0], 0.11, 2)
        self.assertAlmostEqual(log(0.5) / log(0.8), 3.1, 1)
        explosive = sum(1.05 ** (2 * k) for k in range(60))
        self.assertAlmostEqual(explosive, 3400, delta=10)

    def test_question_one(self):
        x = ArmaProcess([1, 0.5], [1])
        self.assertTrue(x.isstationary)
        self.assertEqual(3 / (1 + 0.5), 2)
        self.assertAlmostEqual(3 * x.acovf(2)[0], 4)
        self.assertAlmostEqual(x.acf(2)[1], -0.5)

    def test_simulated_paths(self):
        x = note.ar1(50_000, 40, 0.8, np.random.default_rng(77), constant=1.0)
        self.assertAlmostEqual(x[:, -1].mean(), 5, 1)
        self.assertAlmostEqual(x[:, -1].var(), 2.78, 1)


class Counterexamples(unittest.TestCase):
    def test_coin_and_normal(self):
        self.assertEqual((np.mean([1, -1]), np.var([1, -1])), (0, 1))
        self.assertEqual(stats.norm.stats(), (0, 1))

    def test_wave_with_random_start(self):
        t = np.arange(40)
        waves = np.cos(2 * np.pi * (t + np.arange(12)[:, None]) / 12)
        np.testing.assert_allclose(waves.mean(axis=0), 0, atol=1e-12)
        cov = waves.T @ waves / 12
        for h in range(12):
            np.testing.assert_allclose(np.diag(cov, h), np.cos(2 * np.pi * h / 12) / 2, atol=1e-12)


class Remedies(unittest.TestCase):
    def test_differenced_noise(self):
        once, twice = np.array([1, -1]), np.array([1, -2, 1])
        self.assertEqual((once @ once, once[1:] @ once[:-1]), (2, -1))
        self.assertEqual((twice @ twice, twice[1:] @ twice[:-1]), (6, -4))
        self.assertEqual(F(-4, 6), F(-2, 3))

    def test_figure(self):
        line, walk = note.remedies()
        self.assertAlmostEqual(acf(line[2], nlags=1)[1], -0.53, 2)
        self.assertAlmostEqual(acf(walk[1], nlags=1)[1], 0.95, 2)
        self.assertLess(abs(acf(line[1], nlags=1)[1]), 0.1)
        self.assertLess(abs(acf(walk[2], nlags=1)[1]), 0.1)


class UnitRootTests(unittest.TestCase):
    def test_statistics_agree_with_statsmodels(self):
        x = np.random.default_rng(12).normal(size=(3, 100)).cumsum(axis=1)
        for row, a, k in zip(x, note.dickey_fuller(x), note.kpss_statistic(x), strict=True):
            self.assertAlmostEqual(a, adf(row, maxlag=0, autolag=None)[0])
            self.assertAlmostEqual(k, level_test(row, nlags=4)[0])
        for n in (100, 400):
            limit = adf(np.random.default_rng(1).normal(size=n + 1), maxlag=0, autolag=None)[4]["5%"]
            self.assertAlmostEqual(note.critical_value(n), limit, 3)

    def test_distribution(self):
        ratio = note.ratios()
        self.assertAlmostEqual(np.quantile(ratio, 0.05), -2.89, delta=0.04)
        self.assertAlmostEqual(note.critical_value(100), -2.89, 2)
        self.assertAlmostEqual(stats.t.ppf(0.05, 97), -1.66, 2)
        self.assertAlmostEqual(np.mean(ratio < -1.66), 0.45, 2)
        self.assertAlmostEqual(np.mean(ratio < 0), 0.95, 2)
        self.assertAlmostEqual(np.median(ratio), -1.5, delta=0.1)

    def test_real_series(self):
        product = 100 * np.log(MACRO["realgdp"])
        for x, terms, a, a_rejects, k, k_rejects in (
            (NILE.loc[1899:], "c", -6.91, True, 0.12, False),
            (product, "ct", -2.38, False, 0.21, True),
            (NILE, "c", -4.05, True, 0.87, True),
            (MACRO["unemp"], "c", -2.54, False, 0.23, False),
            (product.diff().dropna(), "c", -6.97, True, 0.32, False),
        ):
            first, second = adf(x, terms), level_test(x, terms)
            self.assertAlmostEqual(first[0], a, 2)
            self.assertAlmostEqual(second[0], k, 2)
            self.assertEqual(first[0] < first[4]["5%"], a_rejects)
            self.assertEqual(second[0] > second[3]["5%"], k_rejects)
            self.assertEqual(second[3]["5%"], {"c": 0.463, "ct": 0.146}[terms])
            self.assertTrue(0.01 <= second[1] <= 0.1)
        self.assertEqual(len(MACRO), 203)

    def test_table(self):
        """Repeated with other random numbers; tolerance about three standard errors."""
        quoted = {
            (0.5, 100): (100, 9),
            (0.8, 100): (87, 25),
            (0.9, 100): (34, 44),
            (0.95, 100): (13, 61),
            (1.0, 100): (5, 82),
            (0.5, 400): (100, 9),
            (0.8, 400): (100, 28),
            (0.9, 400): (100, 54),
            (0.95, 400): (87, 79),
            (1.0, 400): (5, 99),
        }
        for (phi, n), values in quoted.items():
            rates = [100 * r for r in note.rejection_rates(phi, n, 3000, seed=123)]
            for rate, value in zip(rates, values, strict=True):
                margin = 3.3 * np.sqrt(value * (100 - value) * (1 / 3000 + 1 / 5000)) + 0.6
                self.assertAlmostEqual(rate, value, delta=margin)


if __name__ == "__main__":
    unittest.main()

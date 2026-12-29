"""Recalculate the numbers in notes/time_series/statistical_moments_and_time_series.md."""

import unittest
from fractions import Fraction as F
from math import sqrt

import numpy as np
import pandas as pd
import statsmodels.api as sm
from load import load
from statsmodels.stats.sandwich_covariance import cov_hac
from statsmodels.tsa.stattools import acf

note = load("time_series/statistical_moments_and_time_series")
SEA = sm.datasets.elnino.load_pandas().data.set_index("YEAR")
MACRO = sm.datasets.macrodata.load_pandas().data


class Sea(unittest.TestCase):
    def setUp(self):
        self.months = (SEA - SEA.mean()).stack().to_numpy()

    def test_simple_formula(self):
        self.assertEqual((SEA.size, SEA.index[0], SEA.index[-1]), (732, 1950, 2010))
        self.assertAlmostEqual(SEA.stack().mean(), 23.09, 2)
        s = self.months.std(ddof=1)
        self.assertAlmostEqual(s, 1.08, 2)
        self.assertAlmostEqual(s / sqrt(732), 0.04, 3)
        self.assertAlmostEqual(s / sqrt(120), 0.10, 2)
        np.testing.assert_allclose(note.without_season(note.sea()), self.months + SEA.stack().mean())

    def test_decades(self):
        decades = SEA.loc[1950:2009].stack().groupby(lambda key: key[0] // 10).mean()
        np.testing.assert_allclose(decades, [22.83, 22.77, 22.87, 23.31, 23.60, 23.21], atol=0.0051)
        self.assertAlmostEqual(decades.std(), 0.33, 2)
        self.assertGreater(decades.iloc[3:].min(), decades.iloc[:3].max())

    def test_autocorrelations(self):
        r = acf(self.months, nlags=12)
        self.assertAlmostEqual(r[1], 0.91, 2)
        self.assertLess(abs(r[12]), 0.05)
        self.assertAlmostEqual(0.91**12, 0.32, 2)
        factor = (1 + r[1]) / (1 - r[1])
        self.assertEqual((round(factor), round(732 / factor)), (22, 33))

    def test_corrected_error(self):
        """Second route: the HAC covariance of a regression on a constant."""
        fit = sm.OLS(self.months, np.ones(732)).fit()
        for lags, bracket in ((24, 7.9), (12, 7.5), (48, 6.2)):
            variance = cov_hac(fit, nlags=lags, use_correction=False).item()
            factor = variance * 732 / self.months.var()
            self.assertAlmostEqual(factor, bracket, 1)
            self.assertAlmostEqual(note.estimated_inflation(self.months, lags), factor, 6)
            if lags == 24:
                self.assertAlmostEqual(sqrt(variance), 0.11, 2)
                self.assertEqual(round(732 / factor), 93)
                self.assertAlmostEqual(self.months.std() * sqrt(factor / 120), 0.28, 2)

    def test_years(self):
        years = SEA.mean(axis=1)
        self.assertEqual(len(years), 61)
        self.assertAlmostEqual(years.std(), 0.89, 2)
        self.assertAlmostEqual(acf(years, nlags=1)[1], 0.04, 2)
        self.assertAlmostEqual(years.sem(), 0.11, 2)
        printed = f"{self.months.std(ddof=1) / np.sqrt(732):.2f} {years.std() / np.sqrt(61):.2f}"
        self.assertEqual(printed, "0.04 0.11")


class Formula(unittest.TestCase):
    def test_four_values(self):
        r = F(4, 5)
        grid = [[r ** abs(i - j) for j in range(4)] for i in range(4)]
        total = sum(map(sum, grid))
        self.assertEqual(total, F(12384, 1000))
        self.assertEqual(4 + 2 * (3 * r + 2 * r**2 + r**3), total)
        self.assertEqual([float(v) for v in grid[0]], [1, 0.8, 0.64, 0.512])
        self.assertAlmostEqual(float(total / 16), 0.774, 3)
        self.assertAlmostEqual(sqrt(total / 16), 0.88, 2)
        self.assertAlmostEqual(float(16 / total), 1.3, 1)
        self.assertAlmostEqual(4 / 3 * (1 - 0.774), 0.30, 2)

    def test_by_simulation(self):
        rng = np.random.default_rng(6)
        grid = 0.8 ** np.abs(np.subtract.outer(np.arange(4), np.arange(4)))
        x = rng.normal(size=(400_000, 4)) @ np.linalg.cholesky(grid).T
        self.assertAlmostEqual(x.mean(axis=1).var(), 0.774, 2)
        self.assertAlmostEqual(x.var(axis=1, ddof=1).mean(), 0.30, 2)

    def test_rule_of_thumb(self):
        for phi, bracket, worth in (
            (F(-1, 2), F(1, 3), 300),
            (F(0), 1, 100),
            (F(1, 2), 3, 33),
            (F(4, 5), 9, 11),
            (F(9, 10), 19, 5),
            (F(19, 20), 39, 3),
        ):
            self.assertEqual((1 + phi) / (1 - phi), bracket)
            self.assertEqual(round(100 / float(bracket)), worth)
            grid = float(phi) ** np.abs(np.subtract.outer(np.arange(2000), np.arange(2000)))
            self.assertAlmostEqual(grid.sum() / 2000 / float(bracket), 1, 1)
            self.assertAlmostEqual(note.inflation(float(phi) ** np.arange(2000.0), 2000), grid.sum() / 2000)

    def test_question_one(self):
        total = 3 + 4 * F(1, 2)
        self.assertEqual(total / 9, F(5, 9))
        self.assertAlmostEqual(5 / 9, 0.56, 2)
        self.assertEqual(3 / (total / 3), F(9, 5))

    def test_walk(self):
        cov = np.minimum.outer(np.arange(1, 101), np.arange(1, 101))
        self.assertAlmostEqual(sqrt(cov.mean()), 5.8, 1)
        self.assertAlmostEqual(cov.mean() / (100 / 3), 1, 1)


class Thermometers(unittest.TestCase):
    def test_constant_error(self):
        means = note.sensors(4000, 1000, np.random.default_rng(15)).mean(axis=1)
        self.assertAlmostEqual(means.std(), sqrt(0.25 + 1 / 1000), 1)
        x = note.sensors(200_000, 2, np.random.default_rng(16))
        self.assertAlmostEqual(np.cov(x.T)[0, 1], 0.25, 2)


class Rolling(unittest.TestCase):
    def test_growth(self):
        g = 100 * np.log(MACRO["realgdp"]).diff()
        before = g[MACRO["year"] < 1984].dropna()
        after = g[MACRO["year"].between(1984, 2007)]
        self.assertAlmostEqual(before.mean(), 0.86, 2)
        self.assertAlmostEqual(after.mean(), 0.78, 2)
        self.assertAlmostEqual(before.std(), 1.09, 2)
        self.assertAlmostEqual(after.std(), 0.51, 2)
        values = g.dropna().to_numpy()
        for width in (8, 20):
            expected = pd.Series(values).rolling(width).std().dropna()
            np.testing.assert_allclose(note.rolling(values, width, note.sample_sd), expected)

    def test_errors(self):
        self.assertAlmostEqual(1 / sqrt(14), 0.27, 2)
        self.assertAlmostEqual(1 / sqrt(38), 0.16, 2)
        self.assertAlmostEqual(1 / sqrt(12), 0.29, 2)
        self.assertAlmostEqual(11 / 12, 0.92, 2)
        x = np.random.default_rng(4).normal(size=(20_000, 20))
        s = x.std(axis=1, ddof=1)
        self.assertAlmostEqual(s.std(), 0.16, 2)

    def test_overlap(self):
        noise = np.random.default_rng(9).normal(size=400_000)
        r = acf(note.rolling(noise, 12, np.mean), nlags=12)
        np.testing.assert_allclose(r, 1 - np.arange(13) / 12, atol=0.02)


if __name__ == "__main__":
    unittest.main()

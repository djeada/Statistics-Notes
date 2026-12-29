"""Recalculate the numbers in notes/time_series/seasonality_and_trends.md."""

import unittest
from fractions import Fraction as F

import numpy as np
import pandas as pd
import statsmodels.api as sm
from load import load
from statsmodels.tsa.seasonal import STL, seasonal_decompose
from statsmodels.tsa.stattools import acf

note = load("time_series/seasonality_and_trends")
SALES = [22, 38, 52, 24, 27, 47, 66, 30, 35, 58, 79, 37]


class IceCream(unittest.TestCase):
    def setUp(self):
        self.trend = {
            t: (F(SALES[t - 2], 2) + sum(SALES[t - 1 : t + 2]) + F(SALES[t + 2], 2)) / 4 for t in range(2, 10)
        }

    def test_trend(self):
        printed = [34.6, 36.4, 39.3, 41.8, 43.5, 45.9, 48.9, 51.4]
        np.testing.assert_allclose([float(v) for v in self.trend.values()], printed, atol=0.0501)
        self.assertEqual(self.trend[2] * 4, F(1385, 10))
        self.assertEqual(note.SALES.tolist(), SALES)
        three = pd.Series(SALES).rolling(3).mean().dropna()
        np.testing.assert_allclose(three[:6], [37.3, 38.0, 34.3, 32.7, 46.7, 47.7], atol=0.051)
        self.assertAlmostEqual((3 + 2 / 4) / 16, 0.22, 2)

    def test_added(self):
        rest = {t: SALES[t] - v for t, v in self.trend.items()}
        for t, printed in zip(range(2, 10), [17.4, -12.4, -12.3, 5.3, 22.5, -15.9, -13.9, 6.6], strict=True):
            self.assertAlmostEqual(float(rest[t]), printed, delta=0.0501)
        means = [
            (rest[4] + rest[8]) / 2,
            (rest[5] + rest[9]) / 2,
            (rest[2] + rest[6]) / 2,
            (rest[3] + rest[7]) / 2,
        ]
        np.testing.assert_allclose([float(m) for m in means], [-13.1, 5.9, 19.9, -14.1], atol=0.051)
        self.assertAlmostEqual(float(sum(means)), -1.3, 1)
        effects = [m - sum(means) / 4 for m in means]
        np.testing.assert_allclose([float(e) for e in effects], [-12.7, 6.3, 20.3, -13.8], atol=0.051)
        left = {t: rest[t] - effects[t % 4] for t in rest}
        for t, printed in ((2, -2.9), (6, 2.2), (3, 1.4), (7, -2.1)):
            self.assertAlmostEqual(float(left[t]), printed, 1)
        self.assertAlmostEqual(float(sum(v * v for v in left.values()) / 8) ** 0.5, 1.67, 2)

    def test_multiplied(self):
        parts = seasonal_decompose(np.array(SALES, float), period=4, model="multiplicative")
        np.testing.assert_allclose(parts.seasonal[:4], [0.70, 1.13, 1.51, 0.66], atol=0.0051)
        self.assertEqual(str(parts.trend[2:6]), "[34.625 36.375 39.25  41.75 ]")
        self.assertEqual(str(parts.seasonal[:4].round(2)), "[0.7  1.13 1.51 0.66]")
        remainder = (np.array(SALES) - parts.trend * parts.seasonal)[2:10]
        self.assertAlmostEqual(np.sqrt(np.mean(remainder**2)), 0.35, 2)
        self.assertLess(np.abs(remainder).max(), 0.7)
        self.assertAlmostEqual(1.67 / 0.35, 5, delta=0.3)
        self.assertAlmostEqual(float(52 / self.trend[2]), 1.50, 2)
        self.assertAlmostEqual(float(66 / self.trend[6]), 1.52, 2)
        printed = [31.3, 33.7, 34.4, 36.5, 38.4, 41.6, 43.7, 45.6, 49.8, 51.4, 52.3, 56.3]
        np.testing.assert_allclose(np.array(SALES) / parts.seasonal, printed, atol=0.051)

    def test_script_agrees_with_statsmodels(self):
        for multiplicative, model in ((False, "additive"), (True, "multiplicative")):
            trend, effects, _ = note.decompose(note.SALES, multiplicative=multiplicative)
            parts = seasonal_decompose(note.SALES, period=4, model=model)
            np.testing.assert_allclose(trend, parts.trend)
            np.testing.assert_allclose(effects, parts.seasonal[:4])

    def test_differences(self):
        x = pd.Series(SALES)
        self.assertEqual(x.diff(4).dropna().tolist(), [5, 9, 14, 6, 8, 11, 13, 7])
        ratio = (x / x.shift(4)).dropna()
        np.testing.assert_allclose(ratio, [1.23, 1.24, 1.27, 1.25, 1.30, 1.23, 1.20, 1.23], atol=0.0051)

    def test_questions(self):
        self.assertAlmostEqual(41 / note.decompose(note.SALES, multiplicative=True)[1][0], 58, delta=0.5)
        self.assertEqual(round(41 / 35, 2), 1.17)
        effects = np.array([-10, 8, 24, -10])
        self.assertEqual((effects.sum(), (effects - 3).tolist()), (12, [-13, 5, 21, -13]))
        t = np.arange(40)
        x = 5 + 2 * t + np.resize([3, -1, 4, -6], 40)
        self.assertEqual(set(x[4:] - x[:-4]), {8})
        self.assertEqual(set(np.diff(x[4:] - x[:-4])), {0})
        week = np.resize([0, 0, 0, 0, 1, 5, 3], 140)
        for width, flat in ((7, True), (14, True), (10, False)):
            self.assertEqual(np.ptp(np.convolve(week, np.ones(width) / width, "valid")) < 1e-9, flat)

    def test_spencer(self):
        weights = [-3, -6, -5, 3, 21, 46, 67, 74, 67, 46, 21, 3, -5, -6, -3]
        self.assertEqual(sum(weights), 320)
        for power in (1, 2, 3):
            for centre in (0, 5):
                smooth = F(
                    sum(w * (centre + j) ** power for j, w in zip(range(-7, 8), weights, strict=True)), 320
                )
                self.assertEqual(smooth, centre**power)
        self.assertAlmostEqual(sum(w * w for w in weights) / 320**2, 0.19, 2)
        self.assertAlmostEqual(1 / 15, 0.07, 2)


class CarbonDioxide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x = sm.datasets.co2.load_pandas().data["co2"].resample("MS").mean().interpolate()
        cls.parts = STL(cls.x, period=12, robust=True).fit()

    def test_stl(self):
        table = self.parts.seasonal.to_frame("s")
        table["year"] = table.index.year
        swing = table.groupby("year")["s"].max() - table.groupby("year")["s"].min()
        self.assertAlmostEqual(swing.loc[1959:1963].mean(), 5.4, 1)
        self.assertAlmostEqual(swing.loc[1997:2001].mean(), 6.2, 1)
        self.assertAlmostEqual((self.x["2001"].mean() - self.x["1991"].mean()) / 10, 1.53, 2)
        self.assertAlmostEqual((self.x["1969"].mean() - self.x["1959"].mean()) / 10, 0.86, 2)
        self.assertAlmostEqual(self.parts.resid.std(), 0.25, 2)
        self.assertAlmostEqual(acf(self.parts.resid, nlags=1)[1], 0.39, 2)

    def test_typo(self):
        wrong = self.x.copy()
        wrong["1980-06-01"] += 10
        a, b = seasonal_decompose(self.x, period=12), seasonal_decompose(wrong, period=12)
        shift = (b.trend - a.trend).abs()
        self.assertAlmostEqual(shift.max(), 0.83, 2)
        self.assertEqual((shift > 0.4).sum(), 13)
        june = (b.seasonal - a.seasonal)[self.x.index.month == 6]
        np.testing.assert_allclose(june, 0.21, atol=0.005)
        robust = STL(wrong, period=12, robust=True).fit()
        self.assertLess((robust.seasonal - self.parts.seasonal).abs().max(), 0.025)
        self.assertLess((robust.trend - self.parts.trend).abs().max(), 0.025)
        self.assertAlmostEqual(robust.resid["1980-06-01"], 10.1, 1)

    def test_polynomials(self):
        """Second route: Chebyshev polynomials fitted by least squares."""
        y = (self.x - seasonal_decompose(self.x, period=12).seasonal).to_numpy()
        known = self.x.index.year < 1986
        t = np.arange(len(y))
        for degree, inside, outside in ((1, 1.23, 5.9), (2, 0.43, 3.9), (8, 0.40, 1366)):
            fit = np.polynomial.Chebyshev.fit(t[known], y[known], degree)
            error = fit(t) - y
            self.assertAlmostEqual(np.sqrt(np.mean(error[known] ** 2)), inside, 2)
            after = np.sqrt(np.mean(error[~known] ** 2))
            self.assertAlmostEqual(after, outside, delta=0.05 if degree < 8 else 1)
        self.assertEqual(self.x.index[-1].year, 2001)

    def test_differences(self):
        year, both = self.x.diff(12).dropna(), self.x.diff(12).diff().dropna()
        self.assertAlmostEqual(year.mean(), 1.29, 2)
        self.assertAlmostEqual(both.std(), 0.41, 2)
        self.assertAlmostEqual(both.mean(), 0, 2)
        r = acf(both, nlags=12)
        self.assertAlmostEqual(r[1], -0.30, 2)
        self.assertAlmostEqual(r[12], -0.41, 2)
        weights = np.zeros(14)
        weights[[0, 1, 12, 13]] = [1, -1, -1, 1]
        self.assertEqual(weights @ weights, 4)
        for h in (1, 12):
            self.assertEqual(weights[h:] @ weights[:-h] / 4, -0.5)


if __name__ == "__main__":
    unittest.main()

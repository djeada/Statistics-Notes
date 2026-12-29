"""Recalculate the numbers quoted in the note on the autocorrelation function."""

import math
import unittest
import warnings
from fractions import Fraction

import numpy as np
import statsmodels.api as sm
from load import ROOT, load
from statsmodels.tsa.arima_process import ArmaProcess
from statsmodels.tsa.stattools import pacf

NOTE = (ROOT / "notes/time_series/autocorrelation_function.md").read_text()
note = load("time_series/autocorrelation_function")
X = np.array([3, 5, 4, 6, 8, 7, 5, 2])
FLOW = sm.datasets.nile.load_pandas().data["volume"].to_numpy()
SPOTS = sm.datasets.sunspots.load_pandas().data["SUNACTIVITY"].to_numpy()


def acf(x, lags):
    """Second route: the ACF of statsmodels."""
    return sm.tsa.acf(x, nlags=lags)


def setUpModule():
    """statsmodels 0.15 announces a new return type for acf with limits."""
    warnings.filterwarnings("ignore", category=FutureWarning)


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


class EightDays(Quoted):
    def test_by_hand(self):
        z = [int(v) - 5 for v in X]
        self.assertEqual(sum(z), 0)
        self.assertEqual(sum(v * v for v in z), 28)
        self.assertEqual(sum(z[t] * z[t + 1] for t in range(7)), 8)
        self.assertEqual(sum(z[t] * z[t + 3] for t in range(5)), -13)
        r = acf(X, 7)
        for h, text in ((1, "0.29"), (2, "-0.18"), (3, "-0.46")):
            self.quoted(r[h], text)
        np.testing.assert_allclose(note.acf(X, 7), r, atol=1e-12)
        self.quoted(np.corrcoef(X[:-1], X[1:])[0, 1], "0.35")
        self.quoted(1.96 / math.sqrt(8), "0.69")

    def test_sum_is_minus_one_half(self):
        self.assertIn("$(8-5-13-9-1+0+6)/28=-14/28=-0.5$", NOTE)
        self.assertEqual(Fraction(8 - 5 - 13 - 9 - 1 + 0 + 6, 28), Fraction(-1, 2))
        self.assertAlmostEqual(acf(FLOW, 99)[1:].sum(), -0.5)


class Nile(Quoted):
    def test_flow(self):
        r = acf(FLOW, 20)
        for h, text in ((1, "0.50"), (2, "0.38"), (3, "0.33"), (4, "0.24")):
            self.quoted(r[h], text)
        self.assertTrue(np.all(r[1:] > 0))
        self.assertEqual(np.sum(np.abs(r[1:14]) > 0.196), 11)
        self.assertGreater(FLOW.max(), 2 * np.sort(FLOW)[2])

    def test_two_levels(self):
        early, late = FLOW[:28], FLOW[28:]
        self.quoted(early.mean(), "1098")
        self.quoted(late.mean(), "850")
        r = acf(np.r_[early - early.mean(), late - late.mean()], 20)
        self.quoted(r[1], "0.16")
        self.assertLess(np.abs(r[1:]).max(), 0.196)
        # The drop is large compared with the standard error of the difference.
        se = math.sqrt(early.var(ddof=1) / 28 + late.var(ddof=1) / 72)
        self.assertGreater((early.mean() - late.mean()) / se, 6)

    def test_bartlett(self):
        r = acf(FLOW, 8)
        limits = [1.96 * math.sqrt((1 + 2 * sum(r[1:h] ** 2)) / 100) for h in range(1, 9)]
        self.quoted(limits[0], "0.196")
        self.quoted(limits[1], "0.24")
        self.quoted(limits[4], "0.29")
        self.assertTrue(all(r[h] < limits[h - 1] for h in range(4, 9)))
        with_band = sm.tsa.acf(FLOW, nlags=8, alpha=0.05)[1]
        np.testing.assert_allclose(with_band[1:, 1] - r[1:], limits, rtol=1e-3)

    def test_changes(self):
        r = acf(np.diff(FLOW), 24)
        self.quoted(r[1], "-0.40")
        outside = np.flatnonzero(np.abs(r[1:]) > 1.96 / math.sqrt(99)) + 1
        self.assertEqual(list(outside), [1, 8])


class Band(Quoted):
    def test_white_noise(self):
        single, any_lag = note.false_alarms()
        self.assertIn("half had at least one of 20 lags outside", NOTE)
        self.assertAlmostEqual(any_lag, 0.5, delta=0.02)
        rng = np.random.default_rng(99)
        series = [acf(rng.uniform(size=100), 20)[1:] for _ in range(2000)]
        self.assertAlmostEqual(np.mean([np.any(np.abs(r) > 0.196) for r in series]), 0.5, delta=0.04)
        self.assertAlmostEqual(np.std([r[0] for r in series]), 0.1, delta=0.005)
        self.assertAlmostEqual(20 * single, 1, delta=0.35)

    def test_question_400(self):
        self.quoted(1.96 / math.sqrt(400), "0.098")
        self.assertEqual(0.05 * 40, 2)


class Shapes(Quoted):
    def test_carbon_dioxide(self):
        x = sm.datasets.co2.load_pandas().data["co2"].resample("MS").mean().interpolate()
        self.assertEqual((x.index[0].year, x.index[-1].year), (1958, 2001))
        r = acf(x, 24)
        self.quoted(r[1], "0.99")
        self.quoted(r[24], "0.87")

    def test_pacific(self):
        data = sm.datasets.elnino.load_pandas().data
        self.assertEqual((data["YEAR"].min(), data["YEAR"].max()), (1950, 2010))
        sea = data.drop(columns="YEAR")
        self.quoted(acf(sea.to_numpy().ravel(), 12)[12], "0.74")
        self.quoted(acf((sea - sea.mean()).to_numpy().ravel(), 12)[12], "-0.04")

    def test_sunspot_period(self):
        r = acf(SPOTS, 48)
        self.assertEqual(int(np.argmax(r[5:16])) + 5, 10)
        self.assertEqual(int(np.argmax(r[16:28])) + 16, 21)
        self.assertGreater(r[10], r[21])


class Partial(Quoted):
    def test_lag_two(self):
        r = acf(SPOTS, 2)
        self.quoted(r[1], "0.820")
        self.quoted(r[2], "0.451")
        self.quoted(r[1] ** 2, "0.673")
        self.quoted((0.451 - 0.673) / (1 - 0.673), "-0.68")
        partial = pacf(SPOTS, nlags=12, method="ywm")
        self.quoted(partial[2], "-0.68")
        self.quoted(partial[3], "-0.15")
        band = 1.96 / math.sqrt(309)
        self.quoted(band, "0.11")
        self.assertEqual(list(np.flatnonzero(np.abs(partial) > band)), [0, 1, 2, 3, 6, 7, 8, 9])
        self.assertTrue(np.all((partial[6:10] > 0.165) & (partial[6:10] < 0.25)))
        np.testing.assert_allclose(note.pacf_from_acf(note.acf(SPOTS, 12)), partial)

    def test_as_correlation_of_residuals(self):
        """The definition: correlate what the years in between cannot predict."""
        long = ArmaProcess([1, -1.2, 0.5], [1])
        x = long.generate_sample(200_000, distrvs=np.random.default_rng(3).normal)
        now, between, before = x[2:], x[1:-1], x[:-2]
        u = now - np.polyval(np.polyfit(between, now, 1), between)
        v = before - np.polyval(np.polyfit(between, before, 1), between)
        rho = long.acf(3)
        self.assertAlmostEqual(
            np.corrcoef(u, v)[0, 1], (rho[2] - rho[1] ** 2) / (1 - rho[1] ** 2), delta=0.01
        )
        self.assertAlmostEqual(np.corrcoef(u, v)[0, 1], -0.5, delta=0.01)

    def test_models_in_the_figure(self):
        for phi, theta in ((0.7, 0), (0, 0.8), (0.7, 0.8)):
            process = ArmaProcess([1, -phi], [1, theta])
            rho = note.theoretical_acf(phi, theta, 12)
            np.testing.assert_allclose(rho, process.acf(13), atol=1e-8)
            np.testing.assert_allclose(note.pacf_from_acf(rho), process.pacf(13), atol=1e-8)


class Questions(Quoted):
    def test_straight_line(self):
        z = np.arange(1, 11) - 5.5
        self.quoted(z @ z, "82.5")
        self.quoted(z[:-1] @ z[1:], "57.75")
        self.assertAlmostEqual(acf(np.arange(1, 11), 1)[1], 0.7)
        self.assertAlmostEqual(acf(3 - 20 * np.arange(1, 11), 1)[1], 0.7)

    def test_lag_two(self):
        coefficients = np.linalg.solve([[1, 0.6], [0.6, 1]], [0.6, 0.1])
        self.quoted(coefficients[1], "-0.41")


if __name__ == "__main__":
    unittest.main()

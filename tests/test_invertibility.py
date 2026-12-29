"""Recalculate the numbers quoted in the note on invertibility."""

import math
import re
import unittest

import numpy as np
from load import ROOT, load
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.arima_process import ArmaProcess

NOTE = (ROOT / "notes/time_series/invertibility.md").read_text()
note = load("time_series/invertibility")


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


class TwoBrooks(Quoted):
    def test_same_autocovariances(self):
        quick = ArmaProcess([1], [1, 0.5]).acovf(4)
        slow = 0.25 * ArmaProcess([1], [1, 2]).acovf(4)
        np.testing.assert_allclose(quick, [1.25, 0.5, 0, 0], atol=1e-12)
        np.testing.assert_allclose(slow, quick, atol=1e-12)
        self.assertEqual(note.acovf(note.QUICK), note.acovf(note.SLOW))

    def test_general_pair(self):
        for theta in (-3, -0.7, 0.2, 4):
            np.testing.assert_allclose(
                theta**2 * ArmaProcess([1], [1, 1 / theta]).acovf(3),
                ArmaProcess([1], [1, theta]).acovf(3),
                atol=1e-12,
            )

    def test_skewed_rain(self):
        """With skewed shocks a third moment tells the direction: quick rises fast, slow announces itself."""
        w = np.random.default_rng(2).exponential(size=1_000_001) - 1
        quick, slow = w[1:] + 0.5 * w[:-1], 0.5 * w[1:] + w[:-1]
        quick_sign, slow_sign = (np.mean(x[:-1] ** 2 * x[1:] - x[:-1] * x[1:] ** 2) for x in (quick, slow))
        self.assertAlmostEqual(quick_sign, 0.5, delta=0.1)
        self.assertAlmostEqual(slow_sign, -0.5, delta=0.1)


class Reconstruction(Quoted):
    def test_errors(self):
        self.assertEqual([(-0.5) ** k for k in range(4)], [1, -0.5, 0.25, -0.125])
        self.quoted(0.5**10, "0.001")
        self.quoted(2**10, "1024")
        rain = np.random.default_rng(1).normal(size=40)
        for brook, factor in ((note.QUICK, -0.5), (note.SLOW, -2)):
            found = note.reconstruct(note.level(rain, brook, before=0.0), brook, guess=1.0)
            np.testing.assert_allclose((found - rain)[:20], factor ** np.arange(1.0, 21), rtol=1e-6)

    def test_backward_in_time(self):
        rain = np.random.default_rng(3).normal(size=60)
        x = 0.5 * rain[1:] + rain[:-1]
        guess = 0.0
        for value in x[::-1]:
            guess = value - 0.5 * guess
        self.assertAlmostEqual(guess, rain[0], places=10)

    def test_forecast_from_levels(self):
        deviation = [2, 0, -0.5, 1, -0.5]
        weights = -ArmaProcess([1], [1, 0.5]).arma2ar(6)[1:]
        np.testing.assert_allclose(weights, [0.5, -0.25, 0.125, -0.0625, 0.03125])
        self.assertAlmostEqual(10 + weights @ deviation[::-1], 9.5)

    def test_days(self):
        for theta, days in ((0.5, 7), (0.9, 44), (0.95, 90)):
            self.assertLess(theta**days, 0.01)
            self.assertGreater(theta ** (days - 1), 0.01)
        self.assertIn("after 7 days, with $\\theta=0.9$ after 44", NOTE)
        self.quoted(0.9**20, "0.12")
        self.quoted(0.95**60, "0.046")
        self.quoted(0.95**7, "0.70")


class LongerModels(Quoted):
    def test_two_lags(self):
        self.quoted(math.sqrt(0.3), "0.548")
        zeros = np.abs(np.roots([0.3, 0.5, 1]))
        self.quoted(zeros[0], "1.826")
        model = ArmaProcess([1], [1, 0.5, 0.3])
        self.assertTrue(model.isinvertible)
        for value, text in zip(model.arma2ar(5)[1:], ("-0.5", "-0.05", "0.175", "-0.0725"), strict=True):
            self.quoted(value, text)
        np.testing.assert_allclose(note.inverse_weights([0.5, 0.3], 9), model.arma2ar(9))
        self.assertTrue(ArmaProcess([1], [1, 1.2, 0.5]).isinvertible)
        self.assertFalse(ArmaProcess([1], [1, 0.2, -0.9]).isinvertible)

    def test_four_models(self):
        rows = re.findall(r"^\| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| (.*) \| (yes|no) \|$", NOTE, re.MULTILINE)
        self.assertEqual(len(rows), 4)
        first = ArmaProcess([1], [1, 0.9, 0.2]).acovf(4)
        for a, b, variance, roots, invertible in rows:
            model = ArmaProcess([1], [1, float(a), float(b)])
            np.testing.assert_allclose(float(variance) * model.acovf(4), first, atol=1e-9)
            self.assertEqual(model.isinvertible, invertible == "yes")
            stated = sorted(float(r.replace("−", "-")) for r in roots.split(" and "))
            np.testing.assert_allclose(sorted(np.roots([1, float(a), float(b)])), stated, atol=1e-9)
        found = sorted(tuple(np.round([*theta, noise], 6)) for theta, noise in note.equivalents([0.9, 0.2]))
        self.assertEqual(found, sorted((float(r[0]), float(r[1]), float(r[2])) for r in rows))

    def test_complex_pair(self):
        self.assertEqual(len(note.equivalents([0.5, 0.3])), 2)


class Fit(Quoted):
    def test_slow_brook(self):
        w = np.random.default_rng(7).normal(size=5001)
        fit = ARIMA(0.5 * w[1:] + w[:-1], order=(0, 0, 1)).fit()
        for value, text in zip(fit.params, ("-0.03", "0.51", "0.99"), strict=True):
            self.quoted(value, text)
        self.quoted(np.corrcoef(fit.resid[1:], w[2:])[0, 1], "0.51")
        self.quoted(np.corrcoef(fit.resid[1:], w[1:-1])[0, 1], "0.75")

    def test_exact_correlations(self):
        """The shocks are (0.5 + B) / (1 + 0.5 B) applied to the rain."""
        weights = ArmaProcess([1, 0.5], [1, 2]).arma2ma(60) * 0.5
        self.assertAlmostEqual(weights[0], 0.5)
        self.assertAlmostEqual(weights[1], 0.75)
        self.assertAlmostEqual(np.sum(weights**2), 1)

    def test_forecast_error(self):
        """Error variance of the best linear forecast from 40 past values, from the covariances alone."""
        g = np.r_[1.25, 0.5, np.zeros(60)]
        matrix = np.array([[g[abs(i - j)] for j in range(40)] for i in range(40)])
        self.assertAlmostEqual(g[0] - g[1:41] @ np.linalg.solve(matrix, g[1:41]), 1, places=6)


class Questions(Quoted):
    def test_minus_three(self):
        np.testing.assert_allclose(
            9 * ArmaProcess([1], [1, -1 / 3]).acovf(3), ArmaProcess([1], [1, -3]).acovf(3), atol=1e-9
        )

    def test_roots(self):
        self.quoted(abs(np.roots([1, 1.2, 0.5])[0]), "0.71")
        low, high = sorted(np.roots([1, 0.2, -0.9]))
        self.quoted(high, "0.85")
        self.quoted(low, "-1.05")
        self.assertAlmostEqual(0.04 + 3.6, 3.64)


if __name__ == "__main__":
    unittest.main()

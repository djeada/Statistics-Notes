"""Recalculate the numbers quoted in the note on the autocovariance function."""

import math
import re
import unittest
from fractions import Fraction

import numpy as np
import statsmodels.api as sm
from load import ROOT, load
from scipy import stats
from statsmodels.tsa.arima_process import ArmaProcess
from statsmodels.tsa.stattools import acovf

NOTE = (ROOT / "notes/time_series/autocovariance_function.md").read_text()
note = load("time_series/autocovariance_function")
X = np.array([3, 5, 4, 6, 8, 7, 5, 2])


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


def model(n, phi=0.7):
    """Covariance matrix from the ARMA code of statsmodels, scaled to the variance 4."""
    g = ArmaProcess([1, -phi], [1]).acovf(n) * 4 * (1 - phi**2)
    return np.array([[g[abs(i - j)] for j in range(n)] for i in range(n)])


class Matrix(Quoted):
    def test_model(self):
        row = model(7)[0]
        for h, text in ((1, "2.8"), (2, "1.96"), (3, "1.37"), (6, "0.5")):
            self.quoted(row[h], text)
        np.testing.assert_allclose(note.covariance_matrix(7), model(7))

    def test_random_walk(self):
        # Partial sums L w with a triangle of ones: covariance L L'.
        triangle = np.tril(np.ones((7, 7)))
        walk = triangle @ triangle.T
        self.assertEqual([walk[i, i + 1] for i in range(6)], [1, 2, 3, 4, 5, 6])
        self.assertEqual(walk[2, 5], 3)

    def test_impossible(self):
        gamma = [1, 0.8, 0]
        a = [1, -1, 1]
        value = sum(a[i] * a[j] * gamma[abs(i - j)] for i in range(3) for j in range(3))
        self.quoted(value, "-0.2")


class Estimate(Quoted):
    def rows(self, name):
        line = re.search(rf"^\| {re.escape(name)} \|(.*)\|$", NOTE, re.MULTILINE).group(1)
        return [float(cell.replace("−", "-")) for cell in line.split("|")]

    def test_table(self):
        self.assertEqual(X.mean(), 5)
        z = [Fraction(int(v) - 5) for v in X]
        sums = [sum(z[t] * z[t + h] for t in range(8 - h)) for h in range(8)]
        self.assertEqual(self.rows("Sum of products"), sums)
        self.assertEqual(self.rows("Pairs"), [8 - h for h in range(8)])
        np.testing.assert_allclose(self.rows("Divided by $n$"), acovf(X), atol=1e-12)
        np.testing.assert_allclose(self.rows("Divided by $n-h$"), acovf(X, adjusted=True), atol=6e-4)
        self.quoted(6 / 3.5, "1.71")

    def test_eigenvalues(self):
        for adjusted, text in ((False, "1.08"), (True, "-2.90")):
            g = acovf(X, adjusted=adjusted)
            matrix = [[g[abs(i - j)] for j in range(8)] for i in range(8)]
            self.quoted(min(np.linalg.eigvalsh(matrix)), text)

    def test_shifted_rows(self):
        z = X - 5.0
        rows = np.array([np.r_[np.zeros(i), z, np.zeros(7 - i)] for i in range(8)])
        np.testing.assert_allclose((rows @ rows.T / 8)[0], acovf(X), atol=1e-12)

    def test_bias_and_error_by_simulation(self):
        rng = np.random.default_rng(77)
        x = rng.multivariate_normal(np.zeros(50), model(50), size=20_000)
        z = x - x.mean(axis=1, keepdims=True)
        for h in (1, 7, 30):
            sums = (z[:, : 50 - h] * z[:, h:]).sum(axis=1)
            truth = 4 * 0.7**h
            for pairs, divisor in ((False, 50), (True, 50 - h)):
                estimate = sums / divisor
                mean, error = note.moments_of_estimate(50, h, pairs)
                self.assertAlmostEqual(estimate.mean(), mean, delta=0.04)
                self.assertAlmostEqual(math.sqrt(np.mean((estimate - truth) ** 2)), error, delta=0.03)
        for pairs in (False, True):
            self.assertAlmostEqual(note.moments_of_estimate(50, 1, pairs)[0], 2.3, delta=0.07)
            self.assertGreater(note.moments_of_estimate(50, 6, pairs)[0], 0)
            self.assertTrue(all(note.moments_of_estimate(50, h, pairs)[0] < 0 for h in range(7, 41)))
        self.quoted(note.moments_of_estimate(50, 30, False)[1], "0.55")
        self.quoted(note.moments_of_estimate(50, 30, True)[1], "1.37")
        self.quoted(note.moments_of_estimate(50, 40, True)[1], "1.8")
        self.quoted(note.moments_of_estimate(50, 40, False)[1], "0.4")


class Mean(Quoted):
    def test_thirty_days(self):
        self.quoted(2 / math.sqrt(30), "0.37")
        variance = model(30).sum() / 900
        self.quoted(variance, "0.686")
        self.quoted(30 * variance, "20.6")
        self.quoted(math.sqrt(variance), "0.83")
        self.quoted(4 / variance, "5.8")
        self.quoted(1.7 / 0.3, "5.67")
        self.assertAlmostEqual(0.5 / 1.5, 1 / 3)
        self.assertAlmostEqual(note.variance_of_mean(5000) * 5000 / 4, 1.7 / 0.3, delta=0.01)
        self.assertAlmostEqual(note.variance_of_mean(5000, -0.5) * 5000 / 4, 1 / 3, delta=0.001)

    def test_coverage(self):
        x = np.random.default_rng(5).multivariate_normal(np.zeros(30), model(30), size=20_000)
        low, high = stats.t.interval(0.95, 29, x.mean(axis=1), stats.sem(x, axis=1))
        inside = np.mean((low < 0) & (high > 0))
        self.assertAlmostEqual(inside, 0.58, delta=0.012)
        y = note.months()
        own = np.mean(np.abs(y.mean(axis=1)) < stats.t.ppf(0.975, 29) * stats.sem(y, axis=1))
        self.assertEqual(round(100 * own), 58)
        self.assertIn("58%", NOTE)

    def test_nile(self):
        flow = sm.datasets.nile.load_pandas().data["volume"]
        self.assertEqual((round(flow.mean()), len(flow)), (919, 100))
        self.quoted(stats.sem(flow), "16.9")
        for m, text in ((4, "27.2"), (10, "34.4"), (20, "42.0")):
            fit = sm.OLS(flow, [1] * 100).fit(cov_type="HAC", cov_kwds={"maxlags": m})
            self.quoted(fit.bse.iloc[0], text)
            self.assertAlmostEqual(fit.bse.iloc[0], math.sqrt(note.long_run(flow, m) / 100))
        g = acovf(flow)
        self.assertAlmostEqual(g[0] + 2 * g[1:].sum(), 0, places=6)


class Questions(Quoted):
    def test_change(self):
        a = np.array([1, -1])
        variance = a @ model(2) @ a
        self.quoted(variance, "2.4")
        self.quoted(math.sqrt(variance), "1.55")
        self.quoted(math.sqrt(8), "2.83")

    def test_every_fifth_day(self):
        self.quoted(0.7**5, "0.168")
        every = model(150)[::5, ::5]
        self.quoted(math.sqrt(every.sum() / 900), "0.43")

    def test_alternating_sum(self):
        def variance(n):
            a = (-1.0) ** np.arange(n)
            return a @ (np.eye(n) + 0.6 * (np.eye(n, k=1) + np.eye(n, k=-1))) @ a

        self.quoted(variance(3), "0.6")
        self.assertGreaterEqual(variance(6), -1e-12)
        self.quoted(variance(7), "-0.2")

    def test_fahrenheit(self):
        self.quoted(1.8**2 * 2.8, "9.07")
        self.quoted(1.8 * math.sqrt(model(30).sum() / 900), "1.49")


if __name__ == "__main__":
    unittest.main()

"""Recompute the numbers quoted in notes/sampling_and_sampling_distributions/student_t_distribution.md."""

import contextlib
import io
import math
import re
import unittest
from statistics import NormalDist, covariance, mean, stdev, variance

import numpy as np
from load import ROOT, load
from scipy import integrate, optimize, stats

note = load("sampling_and_sampling_distributions/student_t_distribution")
TEXT = (ROOT / "notes/sampling_and_sampling_distributions/student_t_distribution.md").read_text()
SAVED = [1, 4, 2, -1, 4]
PHI = NormalDist().cdf


def density(t, df):
    """The density as it is printed in the note."""
    front = math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2))
    return front * (1 + t * t / df) ** (-(df + 1) / 2)


def beyond(t, df):
    """P(|T| > t) by integrating the printed density."""
    return 1 - 2 * integrate.quad(density, 0, t, args=(df,))[0]


def quantile(df, p=0.975):
    return optimize.brentq(lambda t: beyond(t, df) - 2 * (1 - p), 0.1, 50)


class Tyres(unittest.TestCase):
    def test_table(self):
        rows = {
            name: [int(x.replace("−", "-")) for x in cells.split("|")]
            for name, cells in re.findall(
                r"^\| (Old tyres|New tyres|Shortened by) \|(.*)\|$", TEXT, re.MULTILINE
            )
        }
        self.assertEqual(rows["Old tyres"], list(note.OLD))
        self.assertEqual(rows["New tyres"], list(note.NEW))
        self.assertEqual(rows["Shortened by"], SAVED)
        self.assertEqual([a - b for a, b in zip(note.OLD, note.NEW, strict=True)], SAVED)

    def test_statistic(self):
        s, se = stdev(SAVED), stdev(SAVED) / math.sqrt(5)
        self.assertEqual(mean(SAVED), 2)
        self.assertAlmostEqual(s, 2.12, delta=0.005)
        self.assertAlmostEqual(se, 0.949, delta=0.0005)
        t = 2 / se
        self.assertAlmostEqual(t, 2.11, delta=0.005)
        self.assertAlmostEqual(2 * (1 - PHI(t)), 0.035, delta=0.0005)
        self.assertAlmostEqual(beyond(t, 4), 0.103, delta=0.0005)
        self.assertAlmostEqual(quantile(4) * se, 2.63, delta=0.005)
        self.assertAlmostEqual(2 - 1.96 * se, 0.14, delta=0.005)
        self.assertAlmostEqual(2 + 1.96 * se, 3.86, delta=0.005)
        self.assertAlmostEqual(t * t, 4.44, delta=0.005)
        self.assertAlmostEqual(stats.f(1, 4).sf(t * t), beyond(t, 4))

    def test_pairing(self):
        a, b = variance(note.OLD), variance(note.NEW)
        self.assertEqual((a, b, covariance(note.OLD, note.NEW)), (60.5, 47, 51.5))
        self.assertAlmostEqual(variance(SAVED), 4.5)
        self.assertAlmostEqual(math.sqrt(a / 5 + b / 5), 4.64, delta=0.005)
        self.assertEqual((min(note.OLD), max(note.OLD)), (38, 57))

    def test_prediction(self):
        margin = quantile(4) * stdev(SAVED) * math.sqrt(1.2)
        self.assertAlmostEqual(margin, 6.45, delta=0.005)
        self.assertAlmostEqual(2 - margin, -4.5, delta=0.05)
        self.assertAlmostEqual(2 + margin, 8.5, delta=0.05)
        x = np.random.default_rng(1).normal(size=(200_000, 6))
        s = x[:, :5].std(axis=1, ddof=1)
        inside = np.abs(x[:, 5] - x[:, :5].mean(axis=1)) <= 2.7764 * s * math.sqrt(1.2)
        self.assertAlmostEqual(inside.mean(), 0.95, delta=0.002)

    def test_code_in_the_note(self):
        code, output = re.search(r"```python\n(.*?)```\s+```text\n(.*?)```", TEXT, re.DOTALL).groups()
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exec(code, {})  # noqa: S102
        self.assertEqual(printed.getvalue(), output)


class Law(unittest.TestCase):
    def test_simulated_samples(self):
        x = np.random.default_rng(2).normal(size=(400_000, 5))
        s = x.std(axis=1, ddof=1)
        t = np.abs(x.mean(axis=1)) / (s / math.sqrt(5))
        self.assertAlmostEqual(100 * np.mean(t > 1.96), 12.2, delta=0.2)
        self.assertAlmostEqual(100 * beyond(1.96, 4), 12.2, delta=0.05)
        self.assertAlmostEqual(np.mean(t > 2.776), 0.05, delta=0.0015)
        self.assertAlmostEqual(np.mean(s < 1), 0.59, delta=0.006)
        low, high = np.quantile(s, [0.025, 0.975])
        self.assertAlmostEqual(low, 1 / 3, delta=0.02)
        self.assertAlmostEqual(high, 1.7, delta=0.04)
        # Outside the cone nearly all samples have a small s.
        self.assertGreater(np.mean(s[t > 1.96] < 1), 0.9)

    def test_share_in_the_figure(self):
        x = np.random.default_rng(11).normal(size=(2000, 5))
        t = np.abs(x.mean(axis=1)) / (x.std(axis=1, ddof=1) / math.sqrt(5))
        self.assertAlmostEqual(100 * np.mean(t > 1.959964), 13.8, delta=0.05)

    def test_tails_and_variance(self):
        self.assertAlmostEqual(2 * (1 - PHI(4)), 0.00006, delta=0.000005)
        self.assertAlmostEqual(beyond(4, 4), 0.016, delta=0.0005)
        self.assertAlmostEqual(beyond(4, 4) / (2 * (1 - PHI(4))), 250, delta=10)
        for df in (5, 9):
            value = 2 * integrate.quad(lambda t, df=df: t * t * density(t, df), 0, np.inf)[0]
            self.assertAlmostEqual(value, df / (df - 2), places=6)
        self.assertAlmostEqual(density(1.3, 1e2), stats.norm.pdf(1.3), delta=0.002)
        self.assertAlmostEqual(density(1.3, 1), stats.cauchy.pdf(1.3))

    def test_table_of_quantiles(self):
        cells = [
            [float(x) for x in re.findall(r"[\d.]+", row)]
            for row in re.findall(r"^\| (?:\$t_.*?\$|True coverage with 1\.96) \|(.*)\|$", TEXT, re.MULTILINE)
        ]
        self.assertEqual([len(row) for row in cells], [6, 6])
        for n, printed, share in zip((2, 3, 5, 10, 30, 100), *cells, strict=True):
            self.assertAlmostEqual(quantile(n - 1), printed, delta=0.0051)
            self.assertAlmostEqual(100 * (1 - beyond(1.959964, n - 1)), share, delta=0.051)


class TwoGroups(unittest.TestCase):
    def test_welch(self):
        result = stats.ttest_ind_from_stats(120, 8, 20, 130, 10, 25, equal_var=False)
        self.assertAlmostEqual(result.statistic, -3.73, delta=0.005)
        self.assertAlmostEqual(result.pvalue, 0.0006, delta=0.00005)
        statistic, df, error = note.welch(8, 20, 10, 25, -10)
        self.assertAlmostEqual(statistic, result.statistic)
        self.assertAlmostEqual(df, 43.0, delta=0.05)
        self.assertAlmostEqual(error, 2.68, delta=0.005)
        self.assertAlmostEqual(quantile(df), 2.017, delta=0.0005)
        self.assertAlmostEqual(-10 - quantile(df) * error, -15.4, delta=0.05)
        self.assertAlmostEqual(-10 + quantile(df) * error, -4.6, delta=0.05)

    def test_pooled_is_exact_for_equal_variances(self):
        rng = np.random.default_rng(4)
        x, y = rng.normal(size=(100_000, 4)), rng.normal(size=(100_000, 7))
        pooled = (3 * x.var(axis=1, ddof=1) + 6 * y.var(axis=1, ddof=1)) / 9
        t = (x.mean(axis=1) - y.mean(axis=1)) / np.sqrt(pooled * (1 / 4 + 1 / 7))
        self.assertAlmostEqual(np.mean(np.abs(t) > quantile(9)), 0.05, delta=0.0025)


class SkewedData(unittest.TestCase):
    def test_coverage(self):
        rng = np.random.default_rng(5)
        for n, expected in ((5, 88), (30, 93), (100, 94)):
            x = rng.exponential(size=(40_000, n))
            low, high = stats.t.interval(0.95, n - 1, x.mean(axis=1), stats.sem(x, axis=1))
            self.assertAlmostEqual(100 * np.mean((low <= 1) & (high >= 1)), expected, delta=0.8)


class Questions(unittest.TestCase):
    def test_ten_cars(self):
        se = stdev(SAVED) / math.sqrt(10)
        self.assertAlmostEqual(se, 0.67, delta=0.005)
        self.assertAlmostEqual(2 / se, 2.98, delta=0.005)
        self.assertAlmostEqual(beyond(2 / se, 9), 0.015, delta=0.0005)
        self.assertAlmostEqual(quantile(9), 2.262, delta=0.0005)
        self.assertAlmostEqual(quantile(9) * se, 1.52, delta=0.005)
        self.assertAlmostEqual(beyond(2 / se, 4), 0.041, delta=0.0005)

    def test_level(self):
        self.assertAlmostEqual(NormalDist().inv_cdf(0.9995), 3.29, delta=0.005)
        self.assertAlmostEqual(beyond(3.29, 29), 0.0026, delta=0.00005)

    def test_two_readings(self):
        for readings, half, margin in (((10.1, 10.3), 0.1, 1.27), ((10.19, 10.21), 0.01, 0.13)):
            se = stdev(readings) / math.sqrt(2)
            self.assertAlmostEqual(mean(readings), 10.2)
            self.assertAlmostEqual(se, half)
            self.assertAlmostEqual(quantile(1) * se, margin, delta=0.005)


if __name__ == "__main__":
    unittest.main()

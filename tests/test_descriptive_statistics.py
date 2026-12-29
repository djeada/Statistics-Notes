"""Recalculate the numbers quoted in notes/foundations/descriptive_statistics.md."""

import contextlib
import io
import re
import statistics as st
import unittest
from fractions import Fraction as F

import numpy as np
import pandas as pd
from load import ROOT, load
from scipy import stats

note = load("foundations/descriptive_statistics")
TEXT = (ROOT / "notes/foundations/descriptive_statistics.md").read_text()
X = sorted(int(v) for v in note.MINUTES)


class Deliveries(unittest.TestCase):
    def test_list_and_table(self):
        self.assertEqual(X, [18, 21, 23, 24, 26, 28, 31, 34, 40, 55])
        self.assertEqual(note.MINUTES.tolist(), [26, 34, 21, 55, 23, 28, 40, 18, 31, 24])
        self.assertEqual((sum(X), sum(v < 30 for v in X)), (300, 6))
        counts = [sum(low <= v < low + 10 for v in X) for low in range(10, 60, 10)]
        self.assertEqual(counts, [1, 5, 2, 1, 1])

    def test_centre(self):
        self.assertEqual((st.mean(X), st.median(X)), (30, 27))
        grid = [F(k, 10) for k in range(150, 600)]
        squares = {c: sum((v - c) ** 2 for v in X) for c in grid}
        plain = {c: sum(abs(v - c) for v in X) for c in grid}
        self.assertEqual((min(squares, key=squares.get), min(squares.values())), (30, 1072))
        best = [c for c in grid if plain[c] == min(plain.values())]
        self.assertEqual((best[0], best[-1], plain[F(27)], plain[F(30)]), (26, 28, 76, 80))

    def test_other_averages(self):
        self.assertEqual(st.mean(note.LUNCH.tolist()), 21.5)
        self.assertEqual(sorted([*note.LUNCH, *note.EVENING]), X)
        self.assertAlmostEqual(st.fmean(note.EVENING.tolist()), 35.67, delta=0.005)
        self.assertAlmostEqual((21.5 + 214 / 6) / 2, 28.58, delta=0.005)
        self.assertAlmostEqual((86 + 214) / 10, 30)
        self.assertAlmostEqual(stats.gmean([1.5, 0.5]), 0.866, delta=0.0005)
        self.assertAlmostEqual(100 * (1 - 0.75**0.5), 13.4, delta=0.05)
        self.assertAlmostEqual(stats.hmean([30, 15]), 20)
        self.assertAlmostEqual(12 / (6 / 30 + 6 / 15), 20)

    def test_spread(self):
        self.assertEqual([(v - 30) ** 2 for v in X], [144, 81, 49, 36, 16, 4, 1, 16, 100, 625])
        self.assertEqual(st.pvariance(X), 107.2)
        self.assertAlmostEqual(st.variance(X), 119.1, delta=0.05)
        self.assertAlmostEqual(st.stdev(X), 10.9, delta=0.05)
        distances = sorted(abs(v - 27) for v in X)
        self.assertEqual(distances, [1, 1, 3, 4, 4, 6, 7, 9, 13, 28])
        self.assertEqual(st.median(distances), 5)
        self.assertAlmostEqual(5 / stats.norm.ppf(0.75), 7.4, delta=0.05)

    def test_n_minus_1_is_unbiased(self):
        # All 1,000 samples of three drawn with replacement from the ten values.
        samples = np.stack(np.meshgrid(X, X, X), -1).reshape(-1, 3)
        self.assertAlmostEqual(samples.var(axis=1, ddof=1).mean(), 107.2)
        self.assertAlmostEqual(samples.var(axis=1).mean(), 107.2 * 2 / 3)

    def test_quantiles(self):
        table = {
            "linear": (23.25, 33.25, 41.5),
            "inverted_cdf": (23, 34, 40),
            "median_unbiased": (22.83, 34.5, 49.5),
            "weibull": (22.5, 35.5, 53.5),
        }
        alphabeta = {"linear": (1, 1), "median_unbiased": (1 / 3, 1 / 3), "weibull": (0, 0)}
        for method, quoted in table.items():
            np.testing.assert_allclose(np.quantile(X, [0.25, 0.75, 0.9], method=method), quoted, atol=0.005)
            if method in alphabeta:
                a, b = alphabeta[method]
                other = stats.mstats.mquantiles(X, [0.25, 0.75, 0.9], alphap=a, betap=b)
                np.testing.assert_allclose(other, quoted, atol=0.005)
        self.assertEqual(st.quantiles(X, n=10)[8], 53.5)
        self.assertEqual(st.quantiles(X, n=10, method="inclusive")[8], 41.5)
        self.assertAlmostEqual(pd.Series(X).quantile(0.9), 41.5)

    def test_conventions_agree_for_400_values(self):
        month = note.month(np.random.default_rng(3))
        values = [np.quantile(month, 0.9, method=m) for m in table_methods()]
        self.assertLess(max(values) - min(values), 0.1)

    def test_shape(self):
        cubes = [(v - 30) ** 3 for v in X]
        self.assertEqual((cubes[-1], sum(cubes[:-1]), sum(cubes)), (15625, -2023, 13602))
        self.assertAlmostEqual(1360.2 / 107.2**1.5, 1.23, delta=0.005)
        self.assertAlmostEqual(stats.skew(X, bias=False), 1.45, delta=0.005)
        self.assertAlmostEqual(pd.Series(X).skew(), 1.45, delta=0.005)

    def test_lookalikes(self):
        g1 = {"the deliveries": 1.23, "their mirror image": -1.23, "two groups": 0}
        g1["nine alike, one far off"] = 2.53
        for name, x in note.lookalikes().items():
            self.assertAlmostEqual(x.mean(), 30)
            self.assertAlmostEqual(st.stdev(x), 10.9, delta=0.05)
            self.assertAlmostEqual(stats.skew(x), g1[name], delta=0.005)
        self.assertEqual((x < 30).sum(), 9)


class Outliers(unittest.TestCase):
    def test_replaced_value(self):
        for last, mean, s in ((35, 28, 6.9), (550, 79.5, 165.4)):
            y = X[:-1] + [last]
            self.assertEqual((st.mean(y), st.median(y)), (mean, 27))
            self.assertAlmostEqual(st.stdev(y), s, delta=0.05)
            self.assertEqual(stats.iqr(y), 10)
        self.assertAlmostEqual((550 - 79.5) / st.stdev(y), 2.84, delta=0.005)
        self.assertEqual(round((550 - 27) / 7.413), 71)

    def test_rules(self):
        self.assertEqual((23.25 - 15, 33.25 + 15), (8.25, 48.25))
        self.assertAlmostEqual((55 - 30) / st.stdev(X), 2.29, delta=0.005)
        self.assertAlmostEqual(28 / 7.413, 3.78, delta=0.005)
        self.assertAlmostEqual(9 / 10**0.5, 2.85, delta=0.005)
        self.assertAlmostEqual(stats.zscore([0] * 9 + [1], ddof=1)[-1], 9 / 10**0.5)

    def test_false_alarms(self):
        for dist, quoted in ((stats.norm(), 0.7), (stats.expon(), 4.8)):
            q1, q3 = dist.ppf([0.25, 0.75])
            low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
            self.assertAlmostEqual(100 * (dist.cdf(low) + dist.sf(high)), quoted, delta=0.05)


class CodeAndQuestions(unittest.TestCase):
    def test_code_in_the_note(self):
        code, output = re.search(r"```python\n(.*?)```\n\n```text\n(.*?)```", TEXT, re.DOTALL).groups()
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exec(code, {})  # noqa: S102
        self.assertEqual(printed.getvalue(), output)
        self.assertNotEqual(np.std(X), pd.Series(X).std())

    def test_shift_and_scale(self):
        y = [60 * (v + 5) for v in X]
        self.assertEqual((st.mean(y), st.median(y), stats.iqr(y)), (2100, 1920, 600))
        self.assertAlmostEqual(st.stdev(y), 655, delta=0.5)
        self.assertAlmostEqual(stats.skew(y), 1.23, delta=0.005)

    def test_standardized_times(self):
        self.assertEqual((53 - 60) / 4, -1.75)
        self.assertAlmostEqual((175 - 240) / 30, -2.17, delta=0.005)

    def test_richest_household(self):
        incomes = np.r_[
            np.quantile(np.random.default_rng(0).lognormal(0, 0.5, 99999), np.linspace(0, 1, 999))
        ]
        incomes = np.r_[incomes / np.median(incomes), 100]
        fall = incomes.mean() - incomes[:-1].mean()
        self.assertTrue(0.095 < fall < 0.1)
        self.assertLess(np.median(incomes) - np.median(incomes[:-1]), 0.002)

    def test_largest_standard_deviation(self):
        self.assertAlmostEqual(st.stdev([0, 1]), 0.71, delta=0.005)
        self.assertAlmostEqual(st.stdev([0, 1] * 50), 0.5, delta=0.005)
        for n in range(2, 40, 2):
            self.assertAlmostEqual(st.stdev([0, 1] * (n // 2)), (n / (4 * (n - 1))) ** 0.5)


def table_methods():
    return re.findall(r"^\| `(\w+)`", TEXT, re.MULTILINE)


if __name__ == "__main__":
    unittest.main()

"""Recompute the numbers quoted in notes/sampling_and_sampling_distributions/f_distribution.md."""

import contextlib
import io
import math
import re
import unittest
from statistics import mean, variance

import numpy as np
from load import ROOT, load
from scipy import integrate, optimize, special, stats

note = load("sampling_and_sampling_distributions/f_distribution")
TEXT = (ROOT / "notes/sampling_and_sampling_distributions/f_distribution.md").read_text()
OLD = [251, 248, 254, 247, 250, 256]
NEW = [250, 249, 252, 250, 249]


def density(x, d1, d2):
    """The density as it is printed in the note."""
    front = (d1 / d2) ** (d1 / 2) / special.beta(d1 / 2, d2 / 2)
    return front * x ** (d1 / 2 - 1) * (1 + d1 / d2 * x) ** (-(d1 + d2) / 2)


def upper(x, d1, d2):
    """P(F > x) by integrating the printed density."""
    return integrate.quad(density, x, np.inf, args=(d1, d2))[0]


def quantile(p, d1, d2):
    return optimize.brentq(lambda x: upper(x, d1, d2) - (1 - p), 1e-3, 100)


class Machines(unittest.TestCase):
    def test_table(self):
        self.assertEqual((list(note.OLD_MACHINE), list(note.NEW_MACHINE)), (OLD, NEW))
        for name, data, center, squares, var in (("old", OLD, 251, 60, 12), ("new", NEW, 250, 6, 1.5)):
            row = re.search(rf"^\| {name} \| ([\d, ]+) \| (\d+) \| (\d+) \|", TEXT, re.MULTILINE).groups()
            self.assertEqual([int(x) for x in row[0].split(",")], data)
            self.assertEqual((int(row[1]), int(row[2])), (center, squares))
            self.assertEqual((mean(data), sum((x - center) ** 2 for x in data)), (center, squares))
            self.assertEqual(variance(data), var)

    def test_ratio(self):
        self.assertAlmostEqual(upper(8, 5, 4), 0.033, delta=0.0005)
        self.assertAlmostEqual(2 * upper(8, 5, 4), 0.066, delta=0.0005)
        low, high = quantile(0.025, 5, 4), quantile(0.975, 5, 4)
        self.assertAlmostEqual(low, 0.135, delta=0.0005)
        self.assertAlmostEqual(high, 9.36, delta=0.005)
        self.assertAlmostEqual(8 / high, 0.85, delta=0.005)
        self.assertAlmostEqual(8 / low, 59.1, delta=0.05)
        self.assertAlmostEqual(quantile(0.975, 4, 5), 7.39, delta=0.005)
        self.assertAlmostEqual(1 / quantile(0.975, 4, 5), low, places=6)

    def test_share(self):
        self.assertAlmostEqual(60 / 66, 0.91, delta=0.001)
        self.assertAlmostEqual(40 / 44, 60 / 66)
        self.assertAlmostEqual(1 - special.betainc(2.5, 2, 40 / 44), upper(8, 5, 4))

    def test_simulated_ratio(self):
        rng = np.random.default_rng(3)
        x, y = rng.normal(size=(300_000, 6)), rng.normal(size=(300_000, 5))
        ratio = x.var(axis=1, ddof=1) / y.var(axis=1, ddof=1)
        self.assertAlmostEqual(np.mean(ratio >= 8), 0.033, delta=0.0015)
        share = 5 * ratio / (5 * ratio + 4)
        total = 5 * x.var(axis=1, ddof=1) + 4 * y.var(axis=1, ddof=1)
        self.assertAlmostEqual(np.corrcoef(share, total)[0, 1], 0, delta=0.01)

    def test_bags_needed(self):
        for ratio, needed in ((4, 11), (2, 35)):
            self.assertLess(2 * upper(ratio, needed - 1, needed - 1), 0.05)
            self.assertGreater(2 * upper(ratio, needed - 2, needed - 2), 0.05)

    def test_code_in_the_note(self):
        code, output = re.search(r"```python\n(.*?)```\s+```text\n(.*?)```", TEXT, re.DOTALL).groups()
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exec(code, {})  # noqa: S102
        self.assertEqual(printed.getvalue(), output)


class Shape(unittest.TestCase):
    def test_moments(self):
        for d1, d2 in ((5, 10), (3, 12)):
            first, second = (
                integrate.quad(lambda x, r=r, a=d1, b=d2: x**r * density(x, a, b), 0, np.inf)[0]
                for r in (1, 2)
            )
            self.assertAlmostEqual(first, d2 / (d2 - 2), places=6)
            formula = 2 * d2**2 * (d1 + d2 - 2) / (d1 * (d2 - 2) ** 2 * (d2 - 4))
            self.assertAlmostEqual(second - first**2, formula, places=5)
        self.assertAlmostEqual(integrate.quad(lambda x: x * density(x, 5, 4), 0, np.inf)[0], 2, places=5)
        self.assertEqual(stats.f(5, 4).var(), math.inf)

    def test_relations(self):
        self.assertAlmostEqual(upper(2.5**2, 1, 20), 2 * stats.t(20).sf(2.5))
        self.assertAlmostEqual(upper(8 / 3, 3, 1e6), stats.chi2(3).sf(8), places=5)
        x, y = [1.0, 3, 5, 4], [4.0, 5, 9]
        self.assertAlmostEqual(stats.f_oneway(x, y).pvalue, stats.ttest_ind(x, y).pvalue)

    def test_regression(self):
        # Under the simple model the p-values of the F test are uniform.
        rng = np.random.default_rng(6)
        full = np.column_stack([np.ones(12), rng.normal(size=(12, 3))])
        y = 2 + rng.normal(size=(40_000, 12))

        def sse(design):
            q = np.linalg.qr(design)[0]
            return np.sum(y**2, axis=1) - np.sum((y @ q) ** 2, axis=1)

        f = ((sse(full[:, :1]) - sse(full)) / 3) / (sse(full) / 8)
        self.assertAlmostEqual(np.mean(f > stats.f(3, 8).ppf(0.95)), 0.05, delta=0.004)


class Varieties(unittest.TestCase):
    def test_by_hand(self):
        groups = [(1, 3, 5), (4, 5, 6), (5, 8, 8)]
        self.assertEqual([tuple(g) for g in note.GROUPS], groups)
        self.assertEqual([mean(g) for g in groups], [3, 5, 7])
        self.assertEqual([2 * variance(g) for g in groups], [8, 2, 6])
        self.assertAlmostEqual(3 * variance([3, 5, 7]) / (16 / 6), 4.5)
        result = stats.f_oneway(*groups)
        self.assertAlmostEqual(result.statistic, 4.5)
        self.assertAlmostEqual(result.pvalue, 0.064)
        self.assertAlmostEqual(2.5**-3, 0.064)
        self.assertAlmostEqual(note.anova(groups)[2], 4.5)

    def test_closed_form(self):
        for x, d2 in ((4.5, 6), (1.7, 11)):
            self.assertAlmostEqual(upper(x, 2, d2), (1 + 2 * x / d2) ** (-d2 / 2))


class FalseAlarms(unittest.TestCase):
    def test_exponential_data(self):
        rng = np.random.default_rng(8)
        repetitions = 20_000
        four_standard_errors = 4 * 100 * math.sqrt(0.05 * 0.95 / repetitions)
        for n, ratio_rate in ((5, 18), (200, 32)):
            x = rng.exponential(size=(3, repetitions, n))
            tested = x[0].var(axis=1, ddof=1) / x[1].var(axis=1, ddof=1)
            tail = stats.f(n - 1, n - 1).sf(np.maximum(tested, 1 / tested))
            self.assertAlmostEqual(100 * np.mean(2 * tail < 0.05), ratio_rate, delta=1.5)
            rate = 100 * np.mean(stats.f_oneway(*x, axis=1).pvalue < 0.05)
            self.assertGreater(rate, 4 - four_standard_errors)
            self.assertLess(rate, 5 + four_standard_errors)

    def test_rates_in_the_figure(self):
        rng = np.random.default_rng(13)
        rates = [
            note.false_alarms(rng, lambda r, size: r.exponential(size=size), n)
            for n in (5, 10, 20, 50, 100, 200)
        ]
        self.assertAlmostEqual(100 * rates[0][0], 18, delta=0.5)
        self.assertAlmostEqual(100 * rates[-1][0], 32, delta=0.5)
        self.assertTrue(all(0.04 < anova < 0.05 for _, anova in rates))


class Questions(unittest.TestCase):
    def test_larger_on_top(self):
        x = np.random.default_rng(9).normal(size=(2, 200_000, 8))
        a, b = x.var(axis=2, ddof=1)
        rate = np.mean(np.maximum(a / b, b / a) > quantile(0.95, 7, 7))
        self.assertAlmostEqual(rate, 0.10, delta=0.003)

    def test_known_variance(self):
        self.assertAlmostEqual(stats.gamma(2.5, scale=2).sf(40), 0.00000015, delta=0.000000005)

    def test_fields(self):
        ratio = 20 / 30
        self.assertAlmostEqual(2 * (1 - upper(ratio, 14, 11)), 0.47, delta=0.005)
        self.assertAlmostEqual(ratio / quantile(0.975, 14, 11), 0.20, delta=0.005)
        self.assertAlmostEqual(ratio / quantile(0.025, 14, 11), 2.06, delta=0.005)

    def test_small_f(self):
        self.assertAlmostEqual(1 - (1 + 0.02 / 6) ** -3, 0.01, delta=0.0001)
        self.assertAlmostEqual(stats.f(2, 6).cdf(0.01), 0.01, delta=0.0001)


if __name__ == "__main__":
    unittest.main()

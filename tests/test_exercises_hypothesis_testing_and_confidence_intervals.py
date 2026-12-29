"""Recalculate the numbers in the solutions of exercises/hypothesis_testing_and_confidence_intervals."""

import contextlib
import io
import math
import re
import unittest
from collections import Counter
from itertools import combinations, permutations, product
from math import sqrt

import numpy as np
from load import ROOT
from scipy import integrate, stats
from statsmodels.stats.multitest import multipletests

FOLDER = ROOT / "exercises/hypothesis_testing_and_confidence_intervals"
PHI = stats.norm.cdf
CODE = re.compile(r"```python\n(.*?)```\n\n```text\n(.*?)```", re.DOTALL)


class Case(unittest.TestCase):
    def near(self, value, printed, digits):
        """The value rounds to the printed number."""
        self.assertLessEqual(abs(value - printed), 0.5001 * 10**-digits, (value, printed))

    def run_code(self, name):
        blocks = CODE.findall((FOLDER / f"{name}.md").read_text())
        self.assertTrue(blocks)
        for code, printed in blocks:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                exec(code, {})  # noqa: S102
            self.assertEqual(out.getvalue(), printed)


class NullHypothesis(Case):
    def test_1_pillow(self):
        wins = Counter(sum(c) for c in product((0, 1), repeat=11))
        self.assertEqual((wins[9], wins[10], wins[11]), (55, 11, 1))
        self.near(67 / 2048, 0.033, 3)
        self.near(stats.binomtest(9, 11).pvalue, 0.065, 3)

    def test_2_series(self):
        self.assertEqual(next(n for n in range(1, 20) if 0.5**n <= 0.05), 5)
        self.assertEqual(next(n for n in range(1, 20) if 0.5**n <= 0.01), 7)
        self.assertEqual(next(n for n in range(1, 20) if 2 * 0.5**n <= 0.05), 6)
        self.near(0.8**5, 0.33, 2)

    def test_3_lottery(self):
        self.near((6 / 49) ** 4, 0.00022, 5)
        self.near(49 * 49 * (6 / 49) ** 4, 0.54, 2)

    def test_4_dogs(self):
        hits = Counter(sum(a == b for a, b in enumerate(p)) for p in permutations(range(6)))
        self.assertEqual([hits[k] for k in (3, 4, 5, 6)], [40, 15, 0, 1])
        self.near(56 / 720, 0.078, 3)
        self.near(stats.binom.sf(2, 6, 1 / 6), 0.062, 3)

    def test_5_stopping(self):
        self.near(stats.binom.sf(8, 12, 0.5), 0.073, 3)
        self.assertEqual(1 + 12 + 66 + 220, 299)
        self.near(299 / 4096, 0.073, 3)
        self.assertAlmostEqual(stats.nbinom.sf(8, 3, 0.5), 67 / 2048)

    def test_6_true_nulls(self):
        self.assertEqual(16 / 0.5, 32)
        self.assertAlmostEqual(32 * 0.05, 1.6)
        self.near(1.6 / 9, 0.18, 2)

    def test_7_two_studies(self):
        c = 0.08 * 0.07
        self.assertAlmostEqual(c, 0.0056)
        self.near(c * (1 - math.log(c)), 0.035, 3)
        self.near(stats.combine_pvalues([0.08, 0.07]).pvalue, 0.035, 3)
        self.near(integrate.quad(lambda u: min(1, c / u), 0, 1, points=[c])[0], 0.035, 3)


class HypothesisTesting(Case):
    def test_2_courier(self):
        se = 1.5 / sqrt(12)
        self.near(se, 0.433, 3)
        self.near(-0.8 / se, -1.85, 2)
        self.near(stats.t(11).cdf(-0.8 / se), 0.046, 3)
        self.near(2 * stats.t(11).cdf(-0.8 / se), 0.092, 3)
        self.near(stats.t(11).ppf(0.975), 2.201, 3)
        self.near(9.2 - 2.201 * se, 8.25, 2)
        self.near(9.2 + 2.201 * se, 10.15, 2)

    def test_3_clicks(self):
        pooled, a, b = 75 / 380, 45 / 200, 30 / 180
        se = sqrt(pooled * (1 - pooled) * (1 / 200 + 1 / 180))
        self.near(b, 0.167, 3)
        self.near(pooled, 0.197, 3)
        self.near(se, 0.041, 3)
        self.near((a - b) / se, 1.43, 2)
        table = stats.chi2_contingency([[45, 155], [30, 150]], correction=False)
        self.near(table.pvalue, 0.15, 2)
        own = sqrt(a * (1 - a) / 200 + b * (1 - b) / 180)
        self.near(own, 0.041, 3)
        self.near(a - b - 1.96 * own, -0.02, 2)
        self.near(a - b + 1.96 * own, 0.14, 2)

    def test_4_two_p_values(self):
        self.near(6 / 2.4, 2.5, 1)
        self.near(2 * PHI(-6 / 2.4), 0.012, 3)
        self.near(3.5 / 2.4, 1.46, 2)
        self.near(2 * PHI(-3.5 / 2.4), 0.14, 2)
        se = 2.4 * sqrt(2)
        self.near(se, 3.4, 1)
        self.near(2.5 / se, 0.74, 2)
        self.near(2 * PHI(-2.5 / se), 0.46, 2)
        self.near(2.5 - 1.96 * se, -4.2, 1)
        self.near(2.5 + 1.96 * se, 9.2, 1)

    def test_5_worst_pupils(self):
        cut = stats.norm.ppf(0.1)
        below = -integrate.quad(lambda z: z * stats.norm.pdf(z), -10, cut)[0] / 0.1
        self.near(10 * below, 17.5, 1)
        self.near(6 * below, 10.5, 1)
        self.near(4 * below, 7.0, 1)

    def test_6_ranks(self):
        a, b = [14, 15, 90], [3, 5, 6, 8]
        self.near(stats.ttest_ind(a, b, equal_var=False).pvalue, 0.31, 2)
        sums = [sum(c) for c in combinations(range(1, 8), 3)]
        self.assertEqual((len(sums), sums.count(18), sums.count(6)), (35, 1, 1))
        self.near(2 / 35, 0.057, 3)
        self.near(stats.mannwhitneyu(a, b, method="exact").pvalue, 0.057, 3)
        self.assertEqual((math.comb(6, 3), math.comb(8, 4)), (20, 70))
        self.near(2 / 70, 0.029, 3)

    def test_7_effect(self):
        d = 1.51 / sqrt(15 / 2)
        self.near(d, 0.55, 2)
        self.near(2 * stats.t(28).sf(1.51), 0.14, 2)
        needed = next(n for n in range(5, 99) if d * sqrt(n / 2) > stats.t(2 * n - 2).ppf(0.975))
        self.assertEqual(needed, 27)
        self.near(2 * 2**2 / 0.55**2, 26, 0)


class MultipleComparisons(Case):
    def test_1_doping(self):
        self.near(1 - 0.998**500, 0.63, 2)
        self.assertAlmostEqual(500 * 0.002, 1)
        self.assertAlmostEqual(0.05 / 500, 0.0001)
        self.near(1 - 0.95 ** (1 / 500), 0.0001026, 7)

    def test_2_five_methods(self):
        p = [0.003, 0.012, 0.018, 0.040, 0.30]
        for method, count, adjusted in (
            ("bonferroni", 1, [0.015, 0.060, 0.090, 0.200, 1]),
            ("holm", 2, [0.015, 0.048, 0.054, 0.080, 0.300]),
            ("fdr_bh", 4, [0.015, 0.030, 0.030, 0.050, 0.300]),
        ):
            reject, values, *_ = multipletests(p, 0.05, method)
            self.assertEqual(reject.sum(), count)
            np.testing.assert_allclose(values, adjusted, atol=1e-9)

    def test_3_funds(self):
        self.near(stats.binom.sf(8, 10, 0.5), 0.011, 3)
        self.near(200 * 11 / 1024, 2.1, 1)
        self.near(1 - (1 - 11 / 1024) ** 200, 0.88, 2)

    def test_4_advertisements(self):
        self.run_code("multiple_comparisons")
        self.near(sqrt(0.05 * 0.95 / 1000), 0.0069, 4)
        largest = 20 * integrate.quad(lambda z: z * stats.norm.pdf(z) * PHI(z) ** 19, -8, 8)[0]
        self.near(largest, 1.87, 2)
        self.near(0.05 + largest * sqrt(0.05 * 0.95 / 1000), 0.063, 3)

    def test_6_padding(self):
        study = [0.001, 0.004, 0.006, 0.012, 0.026, 0.028, 0.041, 0.09, 0.35, 0.72]
        padded = [1e-7] * 90 + study
        self.assertEqual(multipletests(study, 0.05, "fdr_bh")[0].sum(), 6)
        self.assertEqual(multipletests(padded, 0.05, "fdr_bh")[0][90:].sum(), 7)
        self.assertEqual(multipletests(padded, 0.05, "holm")[0][90:].sum(), 3)
        self.near(97 * 0.05 / 100, 0.0485, 4)

    def test_7_worst_case(self):
        u = (np.arange(200_000) + 0.5) / 200_000
        p = (u[:, None] + np.arange(10) / 10) % 1
        self.assertAlmostEqual((p <= 0.005).any(axis=1).mean(), 0.05)
        self.assertEqual((p <= 0.005).sum(axis=1).max(), 1)
        np.testing.assert_allclose((p <= 0.3).mean(axis=0), 0.3, atol=1e-5)


class TypeIAndTypeIIErrors(Case):
    def test_2_reading(self):
        se = 15 / sqrt(36)
        self.assertEqual(se, 2.5)
        for alpha, sides, limit, power in (
            (0.05, 1, 104.1, 0.64),
            (0.05, 2, 104.9, 0.52),
            (0.01, 2, 106.4, 0.28),
        ):
            border = stats.norm(100, se).isf(alpha / sides)
            self.near(border, limit, 1)
            self.near(stats.norm(105, se).sf(border), power, 2)
        self.near(stats.norm(95, se).sf(stats.norm(100, se).isf(0.05)), 0.0001, 4)

    def test_3_bulbs(self):
        def reject(n, limit, p):
            return 1 - sum(math.comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(limit))

        for n, limit, alpha, power in ((20, 2, 0.060, 0.82), (40, 3, 0.046, 0.95)):
            self.near(reject(n, limit, 0.02), alpha, 3)
            self.near(reject(n, limit, 0.15), power, 2)
        self.near(0.98**20, 0.668, 3)
        self.near(20 * 0.02 * 0.98**19, 0.272, 3)
        self.near(0.85**20, 0.039, 3)
        self.near(20 * 0.15 * 0.85**19, 0.137, 3)

    def test_4_forty(self):
        se = 10 * sqrt(2 / 40)
        self.near(se, 2.24, 2)
        self.near((stats.norm.ppf(0.975) + stats.norm.ppf(0.8)) * se, 6.3, 1)
        self.near(3 / se - 1.96, -0.62, 2)
        self.near(PHI(3 / se - 1.96), 0.27, 2)
        self.near(2 * 7.85 * 100 / 9, 174.4, 1)

    def test_5_informative(self):
        se = 12 * sqrt(2 / 50)
        self.assertAlmostEqual(se, 2.4)
        self.near(2 * PHI(-2 / se), 0.40, 2)
        self.near(2 - 1.96 * se, -2.7, 1)
        self.near(2 + 1.96 * se, 6.7, 1)
        self.near(PHI(8 / se - 1.96), 0.92, 2)
        self.near(PHI(3 / se - 1.96), 0.24, 2)

    def test_6_unequal(self):
        self.assertAlmostEqual(sqrt(2 / 50), 0.20)
        self.assertAlmostEqual(sqrt(1 / 80 + 1 / 20), 0.25)
        self.assertAlmostEqual(100 * (0.25 / 0.20) ** 2, 156.25)
        best = min(range(1, 100), key=lambda m: 1 / m + 1 / (100 - m))
        self.assertEqual(best, 50)

    def test_7_looks(self):
        self.run_code("type_i_and_type_ii_errors")
        for tosses in range(10, 101, 10):
            single = sum(
                stats.binom.pmf(k, tosses, 0.5)
                for k in range(tosses + 1)
                if stats.binomtest(k, tosses).pvalue <= 0.05
            )
            self.assertLessEqual(single, 0.05)


class ConfidenceIntervals(Case):
    def test_1_petition(self):
        se = sqrt(0.39 * 0.61 / 800)
        self.assertEqual(312 / 800, 0.39)
        self.near(se, 0.0172, 4)
        self.near(1.96 * se, 0.034, 3)
        self.near(0.39 - 1.96 * se, 0.356, 3)
        self.near(0.39 + 1.96 * se, 0.424, 3)
        self.assertEqual(math.ceil(1.96**2 * 0.39 * 0.61 / 0.01**2), 9140)
        self.assertEqual(round(1.96**2 * 0.25 / 0.01**2, 6), 9604)

    def test_2_commute(self):
        law = stats.t(15)
        self.near(law.ppf(0.975), 2.131, 3)
        self.near(6 / 2.131, 2.82, 2)
        self.near(3 / (6 / 2.131), 1.07, 2)
        self.near(2 * law.sf(2.131 / 2), 0.30, 2)

    def test_3_none_of_300(self):
        self.near(1 - 0.05 ** (1 / 300), 0.0099, 4)
        self.near(math.log(0.05), -3.0, 1)
        self.near(0.999**300, 0.74, 2)

    def test_4_laboratories(self):
        a, b = 0.6 / 1.96, 0.3 / 1.96
        weights = np.array([1 / a**2, 1 / b**2])
        np.testing.assert_allclose(weights / weights.sum(), [0.2, 0.8])
        self.assertAlmostEqual(weights @ [10.2, 9.6] / weights.sum(), 9.72)
        self.near(1.96 / sqrt(weights.sum()), 0.27, 2)
        self.near(sqrt(0.6**2 + 0.3**2) / 2, 0.34, 2)
        self.assertAlmostEqual((10.2 + 9.6) / 2, 9.9)
        self.near(0.6 / sqrt(0.6**2 + 0.3**2), 0.89, 2)

    def test_5_discs(self):
        self.near(math.pi * 9.8**2, 301.7, 1)
        self.near(math.pi * 10.2**2, 326.9, 1)
        self.near(math.pi * 100, 314.2, 1)
        self.near(math.pi * 101, 317.3, 1)
        radii = np.random.default_rng(1).normal(10, 1, 400_000)
        self.assertAlmostEqual(np.mean(math.pi * radii**2), 317.3, delta=0.5)

    def test_6_split(self):
        z = stats.norm.ppf
        self.near(z(0.96), 1.751, 3)
        self.near(z(0.99), 2.326, 3)
        self.near(z(0.96) + z(0.99), 4.08, 2)
        self.near((z(0.96) + z(0.99)) / (2 * z(0.975)), 1.04, 2)
        lengths = {a: z(1 - a) + z(0.95 + a) for a in np.arange(0.001, 0.05, 0.001)}
        self.assertAlmostEqual(min(lengths, key=lengths.get), 0.025)

    def test_7_stopping(self):
        self.run_code("confidence_intervals")


class AnalysisOfCategoricalData(Case):
    def chi2(self, table):
        """The statistic from its definition."""
        o = np.array(table, dtype=float)
        e = o.sum(axis=1, keepdims=True) * o.sum(axis=0) / o.sum()
        return ((o - e) ** 2 / e).sum(), e

    def test_1_satisfaction(self):
        table = [[40, 60, 50], [30, 70, 50], [20, 40, 90]]
        value, expected = self.chi2(table)
        np.testing.assert_allclose(expected, [[30, 56.7, 63.3]] * 3, atol=0.05)
        self.near(value, 31.7, 1)
        cells = (np.array(table) - expected) ** 2 / expected
        for got, printed in zip(cells.ravel(), (3.3, 0.2, 2.8, 0, 3.1, 2.8, 3.3, 4.9, 11.2), strict=True):
            self.near(got, printed, 1)
        self.near(stats.chi2(4).ppf(0.95), 9.49, 2)
        self.near((90 - 190 / 3) / sqrt(190 / 3), 3.35, 2)
        self.near(sqrt(value / (450 * 2)), 0.19, 2)

    def test_2_headline(self):
        self.assertAlmostEqual((30 / 100) / (20 / 200), 3)
        self.near(30 * 180 / (70 * 20), 3.86, 2)
        self.near(0.39 / 0.61 / (0.10 / 0.90), 5.8, 1)
        self.near((3 / 997) / (1 / 999), 3.006, 3)

    def test_3_goals(self):
        counts = [34, 33, 20, 9, 4]
        self.assertEqual((sum(counts), sum(k * c for k, c in enumerate(counts))), (100, 116))
        expected = [100 * math.exp(-1.16) * 1.16**k / math.factorial(k) for k in range(3)]
        expected.append(100 - sum(expected))
        for got, printed in zip(expected, (31.3, 36.4, 21.1, 11.2), strict=True):
            self.near(got, printed, 1)
        value = sum((o - e) ** 2 / e for o, e in zip((34, 33, 20, 13), expected, strict=True))
        self.near(value, 0.88, 2)
        self.near(math.exp(-value / 2), 0.64, 2)
        self.near(stats.chi2(3).sf(value), 0.83, 2)

    def test_4_hospitals(self):
        self.assertEqual((18 / 20, 64 / 80, 32 / 80, 6 / 20), (0.9, 0.8, 0.4, 0.3))
        self.assertEqual((18 + 32, 64 + 6), (50, 70))
        value, _ = self.chi2([[50, 50], [70, 30]])
        self.near(value, 8.33, 2)
        self.near(stats.chi2(1).sf(value), 0.004, 3)
        self.assertAlmostEqual((0.9 + 0.4) / 2, 0.65)
        self.assertAlmostEqual((0.8 + 0.3) / 2, 0.55)

    def test_5_shortcut(self):
        def short(a, b, c, d):
            return (a + b + c + d) * (a * d - b * c) ** 2 / ((a + b) * (c + d) * (a + c) * (b + d))

        for table in ((18, 42, 30, 30), (3, 9, 11, 2), (40, 1, 7, 80)):
            self.assertAlmostEqual(short(*table), self.chi2([table[:2], table[2:]])[0])
        self.assertEqual(18 * 30 - 42 * 30, -720)
        self.assertAlmostEqual(short(18, 42, 30, 30), 5)
        self.assertAlmostEqual(short(4, 0, 0, 4), 8)
        self.near(stats.chi2(1).sf(8), 0.005, 3)
        self.near(stats.fisher_exact([[4, 0], [0, 4]]).pvalue, 0.029, 3)

    def test_6_order(self):
        yes = np.array([20, 24, 28, 32, 36])
        value, expected = self.chi2([yes, 200 - yes])
        self.assertAlmostEqual(expected[0, 0], 28)
        self.near(value, 6.64, 2)
        self.near(stats.chi2(4).sf(value), 0.16, 2)
        steps = np.array([-2, -1, 0, 1, 2])
        self.assertEqual(steps @ yes, 40)
        variance = 200 * 0.14 * 0.86 * (steps**2).sum()
        self.near(variance, 240.8, 1)
        self.near(40 / sqrt(variance), 2.58, 2)
        self.near(stats.chi2(1).sf(1600 / variance), 0.010, 3)
        self.assertAlmostEqual(1600 / variance, value)


if __name__ == "__main__":
    unittest.main()

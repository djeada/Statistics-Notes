"""Recalculate the numbers in the solutions of exercises/sampling_and_sampling_distributions."""

import contextlib
import io
import math
import re
import unittest
from fractions import Fraction as F
from itertools import accumulate, combinations, product
from math import sqrt
from statistics import fmean, pvariance, stdev, variance

import numpy as np
from load import ROOT
from scipy import integrate, optimize, stats

FOLDER = ROOT / "exercises/sampling_and_sampling_distributions"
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


class CentralLimitTheorem(Case):
    def test_1_elevator(self):
        mean, sd = 16 * 75, 15 * sqrt(16)
        self.assertEqual((mean, sd), (1200, 60))
        self.near((1250 - mean) / sd, 0.83, 2)
        self.near(1 - PHI((1250 - mean) / sd), 0.20, 2)

    def test_2_rounding(self):
        sd = sqrt(integrate.quad(lambda x: x * x / 5, -2.5, 2.5)[0])
        self.near(sd, 1.443, 3)
        self.assertAlmostEqual(sd * sqrt(1200), 50)
        self.assertAlmostEqual(1.96 * 50, 98)
        self.assertEqual(1200 * 2.5 / 100, 30)
        self.assertEqual([round(p / 5) * 5 - p for p in (99, 199, 1299)], [1, 1, 1])

    def test_3_tulips(self):
        self.assertAlmostEqual(sqrt(400 * 0.9 * 0.1), 6)
        self.near(sum(math.comb(400, k) * 0.9**k * 0.1 ** (400 - k) for k in range(350, 401)), 0.956, 3)
        self.near(PHI(10 / 6), 0.952, 3)
        self.near(PHI(10.5 / 6), 0.960, 3)
        self.assertLess(stats.binom.cdf(200, 400, 0.9), 1e-50)

    def test_4_visits(self):
        self.near(4 - 1.96 * 6, -7.8, 1)
        self.near(4 + 1.96 * 6, 15.8, 1)
        self.assertAlmostEqual(6 / sqrt(40_000), 0.03)
        self.near(4 - 1.96 * 0.03, 3.94, 2)
        self.near(4 + 1.96 * 0.03, 4.06, 2)

    def test_5_policies(self):
        p, sd = 0.002, sqrt(1000 * 0.002 * 0.998)
        self.near(sd, 1.413, 3)
        self.near(2 + 3 * sd, 6.24, 2)
        self.near(1 - sum(math.comb(1000, k) * p**k * (1 - p) ** (1000 - k) for k in range(7)), 0.0045, 4)
        self.near(1 - PHI(3), 0.0013, 4)
        self.near(float(stats.binom(1000, p).stats("s")), 0.70, 2)
        n = 9.96**2 / (p * (1 - p))
        self.near(n, 49_700, -2)
        self.assertAlmostEqual(float(stats.binom(49_700, p).stats("s")), 0.1, 4)
        self.near(n * p, 100, -1)

    def test_6_poisson(self):
        self.near(PHI(-0.9), 0.1841, 4)
        self.near(math.exp(-25) * sum(25**k / math.factorial(k) for k in range(21)), 0.1855, 4)
        self.assertAlmostEqual(float(stats.poisson(0.25).stats("s")), 2)
        self.assertAlmostEqual(float(stats.poisson(25).stats("s")), 0.2)
        self.near(math.exp(-0.25), 0.78, 2)

    def test_7_coins(self):
        totals = sorted(sum(s * F(1, 2**k) for k, s in enumerate(c, 1)) for c in product((-1, 1), repeat=3))
        self.assertEqual(totals, [F(k, 8) for k in range(-7, 8, 2)])
        self.assertAlmostEqual(sum(0.25**k for k in range(1, 60)), 1 / 3)
        self.assertEqual(F(1, 4) / F(1, 3), F(3, 4))


class ChiSquareDistribution(Case):
    def test_1_robot(self):
        outside = integrate.quad(lambda r: r / 0.01 * math.exp(-r * r / 0.02), 0.25, 3)[0]
        self.near(outside, 0.044, 3)
        self.near(math.exp(-3.125), 0.044, 3)
        self.near(2 * PHI(-2.5), 0.012, 3)
        self.near(0.1 * sqrt(stats.chi2(2).ppf(0.99)), 0.30, 2)

    def test_2_flowers(self):
        self.assertAlmostEqual(64 / 20 + 36 / 40 + 4 / 20, 4.3)
        self.near(stats.chisquare([28, 34, 18], [20, 40, 20]).pvalue, 0.12, 2)
        self.assertTrue(8 < math.exp(2.15) < 9)
        merged = stats.chisquare([62, 18], [60, 20])
        self.near(merged.statistic, 0.27, 2)
        self.near(merged.pvalue, 0.61, 2)

    def test_3_buses(self):
        law = stats.chi2(20)
        self.assertEqual(20 * 25 / 16, 31.25)
        self.near(law.ppf(0.95), 31.41, 2)
        self.near(law.sf(31.25), 0.052, 3)
        self.near(law.ppf(0.025), 9.59, 2)
        self.near(law.ppf(0.975), 34.17, 2)
        self.near(sqrt(500 / 34.17), 3.8, 1)
        self.near(sqrt(500 / 9.59), 7.2, 1)

    def test_4_difference(self):
        self.assertEqual(stats.chi2(3).var() + stats.chi2(4).var(), 14)
        self.assertEqual((stats.chi2(1).mean(), stats.chi2(1).var()), (1, 2))

    def test_5_calls(self):
        calls = [3, 7, 2, 9, 4, 5, 1, 9]
        self.assertEqual((sum(calls), fmean(calls)), (40, 5))
        self.assertEqual([(x - 5) ** 2 for x in calls], [4, 4, 9, 16, 1, 0, 16, 16])
        result = stats.chisquare(calls)
        self.assertAlmostEqual(result.statistic, 13.2)
        self.near(result.pvalue, 0.067, 3)
        self.near(13.2 / 7, 1.9, 1)

    def test_6_error_of_s(self):
        self.near(1.96**2 / 0.02, 192, 0)
        self.near(1 / sqrt(193), 0.072, 3)
        exact = math.exp(math.lgamma(193 / 2) - math.lgamma(192 / 2)) * sqrt(2 / 192)
        self.near(sqrt(1 - exact**2), 0.051, 3)
        inside = stats.chi2(192).cdf(192 * 1.21) - stats.chi2(192).cdf(192 * 0.81)
        self.near(inside, 0.95, 2)

    def test_7_coverage(self):
        for law, factor, reach, coverage in (
            (stats.expon, 2, 0.98, 0.673),
            (stats.laplace, 1.58, 1.24, 0.785),
            (stats.uniform, 0.63, 3.10, 0.998),
        ):
            kurtosis = float(law.stats(moments="k")) + 3
            f = sqrt((kurtosis - 1) / 2)
            self.near(f, factor, 2)
            self.near(1.96 / f, reach, 2)
            self.near(2 * PHI(1.96 / f) - 1, coverage, 3)


class FDistribution(Case):
    def share(self, q):
        return 1 - 3 * q**2 + 2 * q**3

    def test_1_fertilizers(self):
        self.assertEqual((48 / 2) / (270 / 27), 2.4)
        self.near(stats.f(2, 27).sf(2.4), 0.11, 2)
        self.assertAlmostEqual((1 + 4.8 / 27) ** -13.5, stats.f(2, 27).sf(2.4))
        self.near(13.5 * (0.05 ** (-1 / 13.5) - 1), 3.35, 2)
        self.near(stats.f(2, 27).ppf(0.95), 3.35, 2)

    def test_2_routes(self):
        a, b = [22, 30, 25, 35, 28], [27, 29, 28, 26, 30]
        self.assertEqual((fmean(a), fmean(b), variance(a), variance(b)), (28, 28, 24.5, 2.5))
        self.near(98 / 108, 0.907, 3)
        self.near(self.share(98 / 108), 0.024, 3)
        self.near(2 * stats.f(4, 4).sf(9.8), 0.048, 3)
        self.assertGreater(2 * stats.f(4, 4).sf(24.5 / variance([27, 29, 28, 26, 40])), 0.05)

    def test_3_median(self):
        self.assertAlmostEqual(stats.f(5, 5).median(), 1)
        self.assertAlmostEqual(stats.f(5, 5).mean(), 5 / 3)
        self.assertEqual((4 + 1 / 4) / 2, 2.125)

    def test_4_lime(self):
        self.near(stats.f(1, 20).sf(6.25), 0.021, 3)
        self.near(stats.t(20).sf(2.5), 0.011, 3)
        self.near(stats.t(20).sf(-2.5), 0.989, 3)

    def test_5_pretest(self):
        self.near(stats.f(4, 4).ppf(0.975), 9.60, 2)
        self.near(9.60 / 4, 2.40, 2)
        self.near(2.4 / 3.4, 0.706, 3)
        self.near(self.share(2.4 / 3.4), 0.21, 2)
        self.near(stats.f(4, 4).cdf(1 / 9.60 / 4), 0.002, 3)

    def test_6_flats(self):
        self.assertEqual((60 / 2) / (200 / 25), 3.75)
        self.near(stats.f(2, 25).sf(3.75), 0.038, 3)
        self.assertAlmostEqual(1.3**-12.5, stats.f(2, 25).sf(3.75))
        self.near(55 / 8, 6.9, 1)

    def test_7_machines(self):
        self.run_code("f_distribution")
        self.assertEqual(math.comb(6, 2), 15)


class SamplingDistributions(Case):
    def test_1_bridge(self):
        chance = [0.0] * 6
        for votes in product((0, 1), repeat=5):
            chance[sum(votes)] += math.prod(0.4 if v else 0.6 for v in votes)
        for value, printed in zip(chance, (0.078, 0.259, 0.346, 0.230, 0.077, 0.010), strict=True):
            self.near(value, printed, 3)
        self.near(sum(chance[3:]), 0.317, 3)
        self.near(sqrt(0.24 / 5), 0.22, 2)
        self.near(sqrt(0.24 / 101), 0.049, 3)
        self.near(stats.binom.sf(50, 101, 0.4), 0.02, 2)

    def test_2_clinic(self):
        self.near(15 / sqrt(200), 1.06, 2)

    def test_3_tickets(self):
        squares = [F((a - b) ** 2, 2) for a, b in product((1, 2, 3), repeat=2)]
        self.assertEqual([squares.count(v) for v in (0, F(1, 2), 2)], [3, 4, 2])
        self.assertEqual(sum(squares) / 9, F(2, 3))
        self.assertEqual(pvariance([F(1), F(2), F(3)]), F(2, 3))
        self.near(fmean(sqrt(v) for v in squares), 0.63, 2)
        self.near(sqrt(2 / 3), 0.82, 2)

    def test_4_blocks(self):
        self.near(3.1 / sqrt(10), 0.98, 2)

    def test_5_taxis(self):
        self.assertEqual(F(6, 5) * 60 - 1, 71)
        self.assertEqual(2 * fmean([4, 9, 12, 20, 60]) - 1, 41)
        for size in (6, 9):
            draws = list(combinations(range(1, size + 1), 5))
            self.assertAlmostEqual(fmean(1.2 * max(d) - 1 for d in draws), size)
            self.assertAlmostEqual(fmean(2 * fmean(d) - 1 for d in draws), size)

    def test_6_bulbs(self):
        for n in (1, 100, 1000):
            first = [integrate.quad(lambda x, k=k: x**k * math.exp(-x), 0, 60)[0] for k in (1, 2)]
            self.assertAlmostEqual(first[0], 1)
            self.assertAlmostEqual(sqrt(first[1] - first[0] ** 2), 1)
            self.assertAlmostEqual(stats.expon(scale=1 / n).sf(0.7 / n), stats.expon.sf(0.7 / n) ** n)

    def test_7_median(self):
        self.run_code("sampling_distributions")
        exact = sqrt(sum(1 / j**2 for j in range(13, 26)))  # the 13th smallest of 25
        self.assertAlmostEqual(exact, 0.203, delta=0.003)
        self.assertEqual(1 / sqrt(2 * 20_000), 1 / 200)
        self.near(math.log(2), 0.69, 2)


class StandardErrorAndLln(Case):
    def test_1_roulette(self):
        mean = F(18 - 19, 37)
        self.near(float(mean), -0.027, 3)
        self.near(sqrt(1 - mean**2), 1, 2)
        self.near(100 * float(mean), -2.70, 2)
        self.near(10_000 * float(mean), -270, 0)
        self.near(stats.binom.sf(50, 100, 18 / 37), 0.36, 2)
        self.near(stats.binom.sf(5000, 10_000, 18 / 37), 0.003, 3)

    def test_2_instruments(self):
        self.assertEqual(((3 / 0.25) ** 2, (1 / 0.25) ** 2 * 5), (144, 80))

    def test_3_polls(self):
        one, two = 0.36 * 0.64 / 900, 0.38 * 0.62 / 900
        self.assertAlmostEqual(sqrt(one), 0.016)
        self.near(sqrt(one + two), 0.023, 3)
        self.near(0.02 / sqrt(one + two), 0.88, 2)
        self.assertAlmostEqual(2 / 1.6, 1.25)
        self.near(2 * PHI(-0.02 / sqrt(one + two)), 0.38, 2)

    def test_4_stopping(self):
        expected = F(0)
        shares = {}
        for tosses in product("HT", repeat=3):
            lead = accumulate(1 if x == "H" else -1 for x in tosses)
            stop = next((i for i, v in enumerate(lead, 1) if v > 0), 3)
            shares["".join(tosses[:stop])] = F(tosses[:stop].count("H"), stop)
            expected += F(1, 8) * F(tosses[:stop].count("H"), stop)
        self.assertEqual(shares, {"H": 1, "THH": F(2, 3), "THT": F(1, 3), "TTH": F(1, 3), "TTT": 0})
        self.assertEqual(expected, F(2, 3))

    def test_5_villages(self):
        for m, villages, interviews, effect, worth in (
            (1, 27, 27, 1, 27),
            (5, 20, 100, 1.2, 83),
            (10, 15, 150, 1.45, 103),
            (20, 10, 200, 1.95, 103),
            (50, 5, 250, 3.45, 72),
        ):
            self.assertEqual(3000 // (100 + 10 * m), villages)
            self.assertEqual(villages * m, interviews)
            same = np.kron(np.eye(villages), np.ones((m, m)))
            covariance = 0.05 * same + 0.95 * np.eye(interviews)
            self.near(interviews**2 / covariance.sum(), worth, 0)
            self.assertAlmostEqual(covariance.sum() / interviews, effect)

    def test_6_chebyshev(self):
        self.assertEqual(2 * F(1, 8), pvariance([F(-1), F(1)] + [F(0)] * 6))

    def test_7_pi(self):
        self.assertAlmostEqual(4 * 0.79, 3.16)
        error = 4 * sqrt(0.79 * 0.21 / 10_000)
        self.near(error, 0.016, 3)
        self.near((3.16 - math.pi) / error, 1.1, 1)
        self.near(16 * math.pi / 4 * (1 - math.pi / 4) / 0.001**2 / 1e6, 2.7, 1)


class StudentTDistribution(Case):
    def test_1_report(self):
        law = stats.t(15)
        self.near(law.ppf(0.975), 2.131, 3)
        self.near(law.ppf(0.995), 2.947, 3)
        self.near(4.3 / 2.131, 2.0, 1)
        self.near(52 - 2.131 * 2, 47.7, 1)
        self.near(52 + 2.131 * 2, 56.3, 1)
        self.near(2 * law.sf(1), 0.33, 2)
        self.near(52 - 2.947 * 2, 46.1, 1)
        self.near(52 + 2.947 * 2, 57.9, 1)

    def test_2_three_values(self):
        result = stats.ttest_1samp([12, 14, 19], 10)
        self.near(sqrt(13 / 3), 2.08, 2)
        self.near(result.statistic, 2.40, 2)
        self.near(result.statistic**2, 5.77, 2)
        self.near(result.pvalue, 0.14, 2)
        for t in (0.5, 2.4, 9):
            self.assertAlmostEqual(1 - t / sqrt(2 + t * t), 2 * stats.t(2).sf(t))
            self.assertAlmostEqual((2 + t * t) ** -1.5, stats.t(2).pdf(t))
        self.near(2 * PHI(-result.statistic), 0.016, 3)

    def test_3_outlier(self):
        one, two = stats.ttest_1samp([4, 5, 6, 5, 5], 0), stats.ttest_1samp([4, 5, 6, 5, 50], 0)
        self.near(one.statistic, 15.8, 1)
        self.near(one.pvalue, 0.0001, 4)
        self.near(sqrt(0.5 / 5), 0.32, 2)
        self.near(variance([4, 5, 6, 5, 50]), 405.5, 1)
        self.near(stdev([4, 5, 6, 5, 50]) / sqrt(5), 9.0, 1)
        self.near(two.statistic, 1.55, 2)
        self.near(two.pvalue, 0.20, 2)
        self.near(sqrt(405.5 / 0.5), 28, 0)
        self.assertAlmostEqual(stats.ttest_1samp([4, 5, 6, 5, 1e7], 0).statistic, 1, 4)

    def test_4_patients(self):
        four = stats.ttest_1samp([1, 6, 3, 10], 0)
        self.near(four.statistic, 2.55, 2)
        self.near(four.pvalue, 0.084, 3)
        self.near(sqrt(46 / 3 / 4), 1.96, 2)
        rows = stats.ttest_1samp(np.repeat([1, 6, 3, 10], 5), 0)
        self.near(rows.statistic, 6.4, 1)
        self.near(rows.pvalue, 0.000004, 6)

    def test_5_welch(self):
        pooled = stats.ttest_ind_from_stats(5, 10, 5, 0, 2, 50)
        welch = stats.ttest_ind_from_stats(5, 10, 5, 0, 2, 50, equal_var=False)
        self.near(596 / 53, 11.2, 1)
        self.near(pooled.statistic, 3.18, 2)
        self.near(5 / pooled.statistic, 1.57, 2)
        self.near(pooled.pvalue, 0.002, 3)
        self.near(welch.statistic, 1.12, 2)
        self.near(5 / welch.statistic, 4.48, 2)
        self.near(welch.pvalue, 0.33, 2)
        self.near(20.08**2 / (20**2 / 4 + 0.08**2 / 49), 4.03, 2)

    def test_6_cars(self):
        def reach(n, sd=3):
            return stats.t(n - 1).ppf(0.975) * sd / sqrt(n)

        self.near((1.96 * 3) ** 2, 34.6, 1)
        for df, quantile in ((34, 2.032), (36, 2.028), (37, 2.026)):
            self.near(stats.t(df).ppf(0.975), quantile, 3)
        self.near(reach(35), 1.03, 2)
        self.near(reach(37), 1.0002, 4)
        self.near(reach(38), 0.986, 3)
        self.assertEqual(next(n for n in range(2, 99) if reach(n) <= 1), 38)
        self.near(reach(38, 4), 1.31, 2)

    def test_7_angle(self):
        self.near(1 / math.tan(math.radians(4.5)), 12.71, 2)
        root = optimize.brentq(lambda t: stats.t(1).cdf(t) - 0.975, 1, 50)
        self.assertAlmostEqual(root, 1 / math.tan(math.radians(4.5)), 6)
        for a, b in ((3.0, 5.0), (-1.0, 0.4)):
            t = fmean([a, b]) / (stdev([a, b]) / sqrt(2))
            self.assertAlmostEqual(t, (a + b) / abs(a - b))


if __name__ == "__main__":
    unittest.main()

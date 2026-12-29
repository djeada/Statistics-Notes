"""Recompute the numbers quoted in the note on the analysis of variance."""

import unittest

import numpy as np
import statsmodels.api as sm
from load import load
from scipy.stats import f, f_oneway, t, ttest_ind, tukey_hsd

note = load("regression/analysis_of_variance")
NONE = np.array([52, 60, 61, 67, 70])
HOMEWORK = np.array([61, 66, 70, 72, 81])
PEERS = np.array([66, 71, 76, 80, 82])
ALL = (NONE, HOMEWORK, PEERS)


def close(actual, expected, digits):
    """Equal after rounding to so many decimals (one number of digits, or one per entry)."""
    error = np.abs(np.asarray(actual, float) - expected)
    np.testing.assert_array_less(error, 0.501 * 10.0 ** -np.asarray(digits, float))


class Table(unittest.TestCase):
    def test_sums(self):
        for mine, theirs in zip(ALL, note.GROUPS.values()):
            np.testing.assert_array_equal(mine, theirs)
        y = np.concatenate(ALL)
        self.assertEqual([g.mean() for g in ALL], [62, 70, 75])
        self.assertEqual(y.mean(), 69)
        self.assertEqual([int(np.sum((g - g.mean()) ** 2)) for g in ALL], [194, 222, 172])
        self.assertEqual((np.sum((y - 69) ** 2), 430 + 588), (1018, 1018))
        self.assertEqual((np.var([62, 70, 75], ddof=1), 5 * 43, 588 / 12), (43, 215, 49))
        close([g.std(ddof=1) for g in ALL], [7.0, 7.4, 6.6], 1)

    def test_f(self):
        result = f_oneway(*ALL)
        close([result.statistic, result.pvalue], [4.388, 0.0371], [3, 4])
        close(f.ppf(0.95, 2, 12), 3.89, 2)
        np.testing.assert_allclose(note.anova(ALL), [430, 588, 2, 12, *result])

    def test_spread(self):
        values = [f_oneway(*note.with_spread(ALL, c)) for c in (0.5, 1, 2)]
        close([v.statistic for v in values], [17.55, 4.39, 1.10], 2)
        close([v.pvalue for v in values], [0.0003, 0.037, 0.365], [4, 3, 3])

    def test_regression(self):
        y = np.concatenate(ALL)
        X = np.column_stack([np.ones(15), np.repeat([0, 1, 0], 5), np.repeat([0, 0, 1], 5)])
        fit = sm.OLS(y, X).fit()
        close(fit.params, [62, 8, 13], 6)
        close([fit.ssr, fit.fvalue, fit.rsquared], [588, 4.39, 0.42], [6, 2, 2])
        close(fit.bse[1:], 4.43, 2)
        contrast = fit.t_test([0, 0.5, 0.5])
        close([contrast.effect[0], contrast.sd[0, 0], contrast.tvalue[0, 0]], [10.5, 3.83, 2.74], [6, 2, 2])
        close(contrast.pvalue, 0.018, 3)

    def test_expected_ssb(self):
        rng = np.random.default_rng(12)
        sizes, means = (4, 6, 10), (1, 2, 4)
        groups = [rng.normal(m, 3, (100_000, n)) for m, n in zip(means, sizes)]
        grand = np.concatenate(groups, axis=1).mean(axis=1)
        ssb = sum(n * (g.mean(axis=1) - grand) ** 2 for g, n in zip(groups, sizes))
        mu = np.average(means, weights=sizes)
        expected = 2 * 9 + sum(n * (m - mu) ** 2 for m, n in zip(means, sizes))
        self.assertAlmostEqual(ssb.mean() / expected, 1, delta=0.01)


class Pairs(unittest.TestCase):
    def test_table(self):
        tukey = tukey_hsd(*ALL)
        rows = ((2, 0, 13, 2.94, 0.012, 0.037, 0.031), (1, 0, 8, 1.81, 0.096, 0.288, 0.209))
        for i, j, d, statistic, single, bonferroni, hsd in (*rows, (2, 1, 5, 1.13, 0.281, 0.842, 0.515)):
            self.assertAlmostEqual(ALL[i].mean() - ALL[j].mean(), d)
            value = d / (7 * np.sqrt(2 / 5))
            p = 2 * t.sf(value, 12)
            close([value, p, 3 * p, tukey.pvalue[i, j]], [statistic, single, bonferroni, hsd], [2, 3, 3, 3])
        ci = tukey.confidence_interval()
        close([ci.low[2, 0], ci.high[2, 0], ci.low[2, 1], ci.high[2, 1]], [1.2, 24.8, -6.8, 16.8], 1)
        close(13 - ci.low[2, 0], 11.8, 1)

    def test_false_alarms(self):
        close([note.any_false_alarm(3, 12), note.any_false_alarm(10, 40)], [0.116, 0.59], [3, 2])
        close(1 - 0.95**3, 0.143, 3)
        self.assertEqual(10 * 9 // 2, 45)
        rng = np.random.default_rng(6)
        g = rng.normal(size=(200_000, 3, 5))
        m, s2 = g.mean(axis=2), g.var(axis=2, ddof=1).mean(axis=1)
        largest = np.ptp(m, axis=1) / np.sqrt(s2 * 2 / 5)
        self.assertAlmostEqual(np.mean(largest > t.ppf(0.975, 12)), 0.116, delta=0.003)


class NotRejected(unittest.TestCase):
    def test_other_study(self):
        statistic = (98.4 / 2) / (723.8 / 38)
        close([723.8 / 38, statistic, f.sf(statistic, 2, 38)], [19.05, 2.58, 0.089], [2, 2, 3])
        se = np.sqrt(19.05 * 2 / 14)
        close([se, t.ppf(0.975, 38) * se], [1.65, 3.3], [2, 1])

    def test_power(self):
        close([note.power(5), note.power(10)], [0.64, 0.95], 2)
        rng = np.random.default_rng(8)
        samples = [rng.normal(m, 7, (20_000, 5)) for m in (62, 70, 75)]
        rejected = f_oneway(*samples, axis=1).pvalue < 0.05
        self.assertAlmostEqual(rejected.mean(), 0.64, delta=0.012)

    def test_effect_size(self):
        close([430 / 1018, 2 / 14, (430 - 98) / (1018 + 49)], [0.42, 0.14, 0.31], 2)
        null = np.random.default_rng(9).normal(size=(50_000, 3, 5))
        grand = null.mean(axis=(1, 2), keepdims=True)
        eta = 5 * ((null.mean(axis=2, keepdims=True) - grand) ** 2).sum(axis=(1, 2))
        self.assertAlmostEqual(np.mean(eta / ((null - grand) ** 2).sum(axis=(1, 2))), 1 / 7, delta=0.002)


class Assumptions(unittest.TestCase):
    def test_table(self):
        rows = (
            ((5, 5, 5), (7, 7, 21), 8, 5),
            ((5, 10, 20), (21, 7, 7), 24, 6),
            ((5, 10, 20), (7, 7, 21), 1, 5),
        )
        for sizes, sds, classical, welch in rows:
            close(100 * np.array(note.rejection_rates(sizes, sds)), [classical, welch], 0)

    def test_welch_for_the_marks(self):
        close(f_oneway(*ALL, equal_var=False).pvalue, 0.054, 3)

    def test_against_scipy(self):
        rng = np.random.default_rng(10)
        groups = [rng.normal(0, sd, (n, 20_000)) for n, sd in ((5, 21), (10, 7), (20, 7))]
        self.assertAlmostEqual(np.mean(f_oneway(*groups).pvalue < 0.05), 0.24, delta=0.012)


class Questions(unittest.TestCase):
    def test_two_groups(self):
        result = ttest_ind(PEERS, NONE)
        F = f_oneway(NONE, PEERS)
        close([366 / 8, np.sqrt(45.75 * 2 / 5), result.statistic], [45.75, 4.28, 3.04], 2)
        close([10 * 6.5**2, F.statistic, F.pvalue], [422.5, 9.23, 0.016], [6, 2, 3])
        self.assertAlmostEqual(result.statistic**2, F.statistic)
        self.assertAlmostEqual(result.pvalue, F.pvalue)

    def test_small_f(self):
        close(f.cdf(0.05, 2, 12), 0.05, 2)

    def test_ten_per_group(self):
        close([430 / 49, f.sf(430 / 49, 2, 27), 7 * np.sqrt(0.2)], [8.78, 0.001, 3.13], [2, 3, 2])


if __name__ == "__main__":
    unittest.main()

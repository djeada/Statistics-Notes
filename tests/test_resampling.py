"""Recalculate the numbers quoted in notes/resampling_and_model_assessment/resampling.md."""

import contextlib
import io
import re
import unittest
from collections import Counter
from itertools import combinations, product
from math import comb, exp, sqrt

import numpy as np
from load import ROOT, load
from scipy import stats

note = load("resampling_and_model_assessment/resampling")
TEXT = (ROOT / "notes/resampling_and_model_assessment/resampling.md").read_text()
X = [1, 2, 2, 3, 3, 4, 5, 6, 8, 11, 17, 34]
INTERVALS = {}


class Principle(unittest.TestCase):
    def test_sample(self):
        self.assertEqual(note.DAYS.tolist(), X)
        self.assertEqual((np.mean(X), np.median(X)), (8, 4.5))
        self.assertAlmostEqual(np.std(X, ddof=1), 9.37, delta=0.005)
        self.assertAlmostEqual(stats.sem(X), 2.71, delta=0.006)
        self.assertAlmostEqual(sqrt(11 / 12), 0.957, delta=0.0005)
        self.assertAlmostEqual(np.std(X) / sqrt(12), 2.59, delta=0.005)
        self.assertAlmostEqual(15 / sqrt(30), 2.74, delta=0.005)
        self.assertAlmostEqual(12**12 / 1e12, 8.9, delta=0.05)

    def test_three_numbers(self):
        counts = Counter(tuple(sorted(c)) for c in product((1, 2, 6), repeat=3))
        rows = re.findall(r"^\| (\d), (\d), (\d) \| (\d) \| ([\d.]+) \|", TEXT, re.MULTILINE)
        self.assertEqual(len(rows), len(counts))
        for *resample, number, mean in rows:
            key = tuple(int(v) for v in resample)
            self.assertEqual(counts[key], int(number))
            self.assertAlmostEqual(np.mean(key), float(mean), delta=0.005)
        means = [np.mean(c) for c in product((1, 2, 6), repeat=3)]
        self.assertAlmostEqual(np.mean(means), 3)
        self.assertAlmostEqual(np.var(means), 1.56, delta=0.005)
        self.assertAlmostEqual(np.var([1, 2, 6]), 4.67, delta=0.005)


class Bootstrap(unittest.TestCase):
    def scipy(self, statistic, method):
        rng = np.random.default_rng(99)
        return stats.bootstrap((X,), statistic, n_resamples=60_000, method=method, rng=rng)

    def test_standard_errors(self):
        self.assertAlmostEqual(self.scipy(np.mean, "percentile").standard_error, 2.6, delta=0.05)
        self.assertAlmostEqual(self.scipy(np.median, "percentile").standard_error, 1.9, delta=0.05)

    def test_intervals(self):
        for statistic, method, low, high in (
            (np.mean, "percentile", 3.8, 13.8),
            (np.mean, "basic", 2.2, 12.2),
            (np.mean, "BCa", 4.5, 16.2),
            (np.median, "percentile", 2.5, 9.5),
            (np.median, "basic", -0.5, 6.5),
        ):
            interval = self.scipy(statistic, method).confidence_interval
            np.testing.assert_allclose(interval, (low, high), atol=0.15)
        t = stats.ttest_1samp(X, 0).confidence_interval()
        np.testing.assert_allclose(t, (2.0, 14.0), atol=0.051)

    def test_bootstrap_t(self):
        rng = np.random.default_rng(8)
        r = rng.choice(X, (200_000, 12))
        t = stats.ttest_1samp(r, 8, axis=1).statistic
        low, high = 8 - np.quantile(t, [0.975, 0.025]) * stats.sem(X)
        self.assertAlmostEqual(low, 3.8, delta=0.06)
        self.assertAlmostEqual(high, 24, delta=0.5)

    def test_bca_numbers(self):
        rng = np.random.default_rng(8)
        m = rng.choice(X, (400_000, 12)).sum(1)
        below = np.mean(m < 96) + np.mean(m == 96) / 2
        self.assertAlmostEqual(below, 0.538, delta=0.003)
        self.assertAlmostEqual(stats.norm.ppf(0.538), 0.096, delta=0.001)
        d = np.array(X) - 8
        self.assertEqual((np.sum(d**3), np.sum(d**2)), (17208, 966))
        a = 17208 / (6 * 966**1.5)
        self.assertAlmostEqual(a, 0.0955, delta=0.00005)
        self.assertAlmostEqual(a, stats.skew(X) / (6 * sqrt(12)))
        for z, p in ((-1.96, 0.069), (1.96, 0.996)):
            w = 0.096 + z
            self.assertAlmostEqual(stats.norm.cdf(0.096 + w / (1 - a * w)), p, delta=0.0005)

    def test_number_of_resamples(self):
        rng = np.random.default_rng(8)
        for boots, quoted in ((1000, 0.06), (10_000, 0.02)):
            errors = [rng.choice(X, (boots, 12)).mean(1).std() for _ in range(300)]
            self.assertAlmostEqual(np.std(errors), quoted, delta=0.01)

    def test_coverage(self):
        # Own loop with scipy's intervals would be slow; t and percentile are recalculated here,
        # the others with the function of the script and another seed.
        rng = np.random.default_rng(2)
        table = {(0, 12): (91, 88, 85, 89, 94), (0, 50): (94, 93, 92, 93, 95), (1, 12): (95, 91, 91, 91, 95)}
        for (normal, n), quoted in table.items():
            draw = (
                (lambda size: rng.normal(1, 1, size)) if normal else (lambda size: rng.exponential(1, size))
            )
            np.testing.assert_allclose(100 * note.coverage(draw, 1, n, rng), quoted, atol=1.5)
            y = draw((3000, n))
            half = stats.t.ppf(0.975, n - 1) * stats.sem(y, axis=1)
            self.assertAlmostEqual(100 * np.mean(np.abs(y.mean(1) - 1) <= half), quoted[0], delta=2)
            ends = [np.quantile(rng.choice(v, (600, n)).mean(1), [0.025, 0.975]) for v in y]
            inside = [low <= 1 <= high for low, high in ends]
            self.assertAlmostEqual(100 * np.mean(inside), quoted[1], delta=2)
        self.assertAlmostEqual(stats.t.ppf(0.975, 11), 2.20, delta=0.005)
        self.assertAlmostEqual(1.96 * sqrt(11 / 12) / 2.201, 0.85, delta=0.005)


class Failures(unittest.TestCase):
    def test_maximum(self):
        x = note.waits(np.random.default_rng(1))
        self.assertEqual(len(x), 50)
        self.assertAlmostEqual(x.max(), 9.81, delta=0.005)
        self.assertAlmostEqual((49 / 50) ** 50, 0.364, delta=0.0005)
        self.assertAlmostEqual(1 - exp(-1), 0.632, delta=0.0005)
        self.assertAlmostEqual(0.05 ** (1 / 50), 0.942, delta=0.0005)
        self.assertAlmostEqual(x.max() / 0.05 ** (1 / 50), 10.41, delta=0.005)
        longest = np.random.default_rng(3).uniform(0, 10, (100_000, 50)).max(1)
        self.assertAlmostEqual(np.mean(longest / 0.05 ** (1 / 50) >= 10), 0.95, delta=0.003)

    def test_dependent_series(self):
        phi, n = 0.7, 100
        covariance = phi ** np.abs(np.subtract.outer(range(n), range(n))) / (1 - phi**2)
        self.assertAlmostEqual(sqrt(covariance.mean()), 0.33, delta=0.005)
        x = np.random.default_rng(4).multivariate_normal(np.zeros(n), covariance, 3000)
        plain = x.std(axis=1) / 10
        blocks = np.lib.stride_tricks.sliding_window_view(x, 10, axis=1).mean(-1).std(1) / sqrt(10)
        self.assertAlmostEqual(plain.mean(), 0.14, delta=0.006)
        self.assertAlmostEqual(blocks.mean(), 0.26, delta=0.006)
        self.assertAlmostEqual(100 * np.mean(np.abs(x.mean(1)) < 1.96 * plain), 57, delta=2.5)
        self.assertAlmostEqual(100 * np.mean(np.abs(x.mean(1)) < 1.96 * blocks), 85, delta=2)

    def test_regression(self):
        rng = np.random.default_rng(6)
        x = np.linspace(1, 7, 50) ** 2
        for sigma, quoted in (
            (np.full(50, 5.0), (0.049, 0.049, 0.048, 0.048, 0.047)),
            (0.3 * x, (0.096, 0.069, 0.068, 0.090, 0.089)),
        ):
            hat = np.linalg.pinv(np.c_[np.ones(50), x])
            estimates = []
            for _ in range(1000):
                y = 3 + 2 * x + sigma * rng.normal(size=50)
                fit = stats.linregress(x, y)
                e = y - fit.intercept - fit.slope * x
                i = rng.integers(0, 50, (200, 50))
                xs, ys = x[i], y[i]
                cases = np.mean((xs - xs.mean(1, keepdims=True)) * ys, axis=1) / xs.var(1)
                exact = (np.std(e) * np.linalg.norm(hat[1]), np.linalg.norm(hat[1] * e))
                estimates.append((fit.stderr, exact[0], cases.std(), exact[1]))
            self.assertAlmostEqual(np.linalg.norm(hat[1] * sigma), quoted[0], delta=0.0005)
            np.testing.assert_allclose(np.mean(estimates, 0), quoted[1:], atol=0.002)


class PermutationAndJackknife(unittest.TestCase):
    def test_permutation(self):
        self.assertEqual((note.ANN.tolist(), note.BEN.tolist()), ([1, 2, 2, 3, 4, 6], [3, 5, 8, 11, 17, 34]))
        self.assertEqual((note.ANN.mean(), note.BEN.mean()), (3, 13))
        divisions = [96 - 2 * sum(X[i] for i in c) for c in combinations(range(12), 6)]
        self.assertEqual(len(divisions), 924)
        self.assertEqual(sum(d >= 60 for d in divisions), 9)
        self.assertEqual(sum(abs(d) >= 60 for d in divisions), 18)
        self.assertAlmostEqual(18 / 924, 0.019, delta=0.0005)
        self.assertAlmostEqual(
            stats.ttest_ind(note.BEN, note.ANN, equal_var=False).pvalue, 0.085, delta=0.0005
        )
        with_34 = [34 + sum(X[i] for i in c) for c in combinations(range(11), 5)]
        self.assertGreater(np.mean([v > 48 for v in with_34]), 0.95)

    def test_jackknife(self):
        x = np.array(X)
        self.assertAlmostEqual(x.var(), 80.5)
        left_out = np.array([np.delete(x, i).var() for i in range(12)])
        self.assertAlmostEqual(left_out.mean(), 79.83, delta=0.005)
        self.assertAlmostEqual(11 * (left_out.mean() - 80.5), -7.3, delta=0.05)
        self.assertAlmostEqual(80.5 - 11 * (left_out.mean() - 80.5), x.var(ddof=1))
        self.assertAlmostEqual(x.var(ddof=1), 87.8, delta=0.05)
        medians = [np.median(np.delete(x, i)) for i in range(12)]
        self.assertEqual(medians, [5] * 6 + [4] * 6)
        self.assertAlmostEqual(sqrt(11 / 12 * 12 * 0.25), 1.66, delta=0.005)
        means = np.array([np.delete(x, i).mean() for i in range(12)])
        self.assertAlmostEqual(sqrt(11 / 12 * np.sum((means - 8) ** 2)), stats.sem(x))

    def test_questions(self):
        self.assertAlmostEqual((11 / 12) ** 12, 0.352, delta=0.0005)
        self.assertAlmostEqual(12 * 0.648, 7.8, delta=0.05)
        self.assertEqual((2 / comb(6, 3), round(2 / comb(8, 4), 3)), (0.1, 0.029))
        self.assertAlmostEqual(4.5**2 / 9.5, 2.1, delta=0.05)
        self.assertAlmostEqual(4.5**2 / 2.5, 8.1)

    def test_code_in_the_note(self):
        code, output = re.search(r"```python\n(.*?)```\n\n```text\n(.*?)```", TEXT, re.DOTALL).groups()
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exec(code, {})  # noqa: S102
        self.assertEqual(printed.getvalue(), output)


if __name__ == "__main__":
    unittest.main()

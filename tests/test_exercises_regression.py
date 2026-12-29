"""Recalculate the numbers in the solutions of exercises/regression."""

import contextlib
import io
import math
import re
import unittest
from itertools import product
from math import sqrt

import numpy as np
from load import ROOT
from scipy import optimize, stats

FOLDER = ROOT / "exercises/regression"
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


class AnalysisOfVariance(Case):
    def test_1_coffee_stain(self):
        self.assertEqual((420 - 300, 120 / 3, 300 / 20), (120, 40, 15))
        self.near(40 / 15, 2.67, 2)
        self.near(stats.f(3, 20).sf(40 / 15), 0.076, 3)
        self.near(stats.f(3, 20).ppf(0.95), 3.10, 2)
        self.near(120 / 420, 0.29, 2)
        self.near((120 - 45) / 435, 0.17, 2)

    def test_2_bread(self):
        result = stats.f_oneway([5, 7, 9], [8, 10, 12], [11, 13, 15])
        self.assertAlmostEqual(result.statistic, 6.75)
        self.near(result.pvalue, 0.029, 3)
        self.assertAlmostEqual((1 + 2 * 6.75 / 6) ** -3, result.pvalue)
        self.near(54 / 78, 0.69, 2)
        self.near((54 - 8) / 82, 0.56, 2)

    def test_3_unequal(self):
        self.assertEqual((4 * 10 + 12 * 14) / 16, 13)
        self.assertEqual(4 * 3**2 + 12 * 1**2, 48)
        self.assertEqual(4 * 2**2 + 12 * 2**2, 64)
        self.assertEqual(64, 48 + 16 * (12 - 13) ** 2)

    def test_4_classes(self):
        classes = [[60, 68], [66, 74], [71, 75]]
        result = stats.f_oneway(*classes)
        self.assertAlmostEqual(result.statistic, 1.75)
        self.near(result.pvalue, 0.31, 2)
        pattern = np.arange(20) - 9.5
        pattern *= 10 / np.std(pattern, ddof=1)
        pupils = stats.f_oneway(*[np.concatenate([m + pattern for m in pair]) for pair in classes])
        self.near(pupils.statistic, 7.7, 1)
        self.near(pupils.pvalue, 0.0008, 4)

    def test_5_expected(self):
        for n, ratio in ((5, 2.25), (10, 3.5), (16, 5)):
            self.assertEqual((64 + n * (16 + 0 + 16) / 2) / 64, ratio)

    def test_6_wine(self):
        points = np.array([[4, 6, 8], [2, 4, 6], [7, 8, 12], [3, 6, 6]])
        simple = stats.f_oneway(*points.T)
        self.near(simple.statistic, 3.13, 2)
        self.near(simple.pvalue, 0.093, 3)
        self.assertEqual(((points - 6) ** 2).sum(), 78)
        self.assertEqual(4 * ((points.mean(axis=0) - 6) ** 2).sum(), 32)
        self.assertEqual(3 * ((points.mean(axis=1) - 6) ** 2).sum(), 42)
        rest = points - points.mean(axis=0) - points.mean(axis=1)[:, None] + 6
        self.assertAlmostEqual((rest**2).sum(), 4)
        self.assertAlmostEqual((32 / 2) / (4 / 6), 24)
        self.near(stats.f(2, 6).sf(24), 0.0014, 4)

    def test_7_extremes(self):
        self.run_code("analysis_of_variance")
        exact = stats.studentized_range(10, 90).sf(sqrt(2) * stats.t(90).ppf(0.975))
        self.near(exact, 0.61, 2)
        self.assertEqual(math.comb(10, 2), 45)


class MultipleRegression(Case):
    def test_1_beds(self):
        x = np.array([[1, 0, 0], [1, 0, 1], [1, 1, 0], [1, 1, 1]])
        y = np.array([3, 5, 6, 10])
        b = np.linalg.solve(x.T @ x, x.T @ y)
        np.testing.assert_allclose(b, [2.5, 4, 3])
        rest = y - x @ b
        np.testing.assert_allclose(rest, [0.5, -0.5, -0.5, 0.5], atol=1e-12)
        self.assertAlmostEqual(rest @ rest, 1)
        self.assertEqual(((y - 6) ** 2).sum(), 26)
        self.near(1 - 1 / 26, 0.96, 2)

    def test_2_fire(self):
        self.assertEqual(-5 + 20 * 0.5, 5)
        rng = np.random.default_rng(1)
        engines = rng.uniform(1, 9, 1000)
        noise = rng.normal(size=1000)
        noise -= np.polyval(np.polyfit(engines, noise, 1), engines)
        size = 1 + 0.5 * engines + noise
        self.assertAlmostEqual(np.polyfit(engines, 10 - 5 * engines + 20 * size, 1)[0], 5)

    def test_3_adjusted(self):
        def adjusted(r2, k, n=20):
            return 1 - (1 - r2) * (n - 1) / (n - k - 1)

        self.near(adjusted(0.60, 5), 0.46, 2)
        self.near(adjusted(0.61, 6), 0.43, 2)
        f = (0.60 / 5) / (0.40 / 14)
        self.near(f, 4.2, 1)
        self.near(stats.f(5, 14).sf(f), 0.015, 3)
        last = 0.01 / (0.39 / 13)
        self.near(last, 0.33, 2)
        self.near(sqrt(last), 0.58, 2)
        self.near(stats.f(1, 13).sf(last), 0.57, 2)

    def test_4_interaction(self):
        for x1, x2 in product((0, 1, 2.5), (0, 4, 7)):
            value = 2 + 3 * x1 + x2 + 0.5 * x1 * x2
            self.assertAlmostEqual(value, 6 + 5 * x1 + (x2 - 4) + 0.5 * x1 * (x2 - 4))

    def test_5_pages(self):
        for pages in (100, 240):
            sheets = pages / 2
            self.assertEqual(
                {40 + 5 * pages, 40 + 10 * sheets, 40 + 1000 * pages - 1990 * sheets}, {40 + 5 * pages}
            )
        self.assertEqual((40 + 5 * 100, 40 + 10 * 100, 40 + 1000 * 100 - 1990 * 100), (540, 1040, -98960))

    def test_6_inflation(self):
        for r, vif, root in ((0.5, 1.33, 1.15), (0.95, 10.3, 3.2), (0.99, 50.3, 7.1)):
            inverse = np.linalg.inv([[1, r], [r, 1]])
            self.near(inverse[0, 0], vif, 1 if vif > 2 else 2)
            self.near(sqrt(inverse[0, 0]), root, 1 if vif > 2 else 2)
            self.assertAlmostEqual(inverse.sum(), 2 / (1 + r))
        self.near(2 / 1.95, 1.03, 2)
        self.near(np.linalg.inv([[1, 0.95], [0.95, 1]])[0, 1], -9.7, 1)
        self.near(2 / 0.05, 40, 0)

    def test_7_restaurants(self):
        open_ones = [(place, food) for place, food in product((0, 1), repeat=2) if place or food]
        good_place = [food for place, food in open_ones if place]
        bad_place = [food for place, food in open_ones if not place]
        self.assertEqual((np.mean(good_place), np.mean(bad_place)), (0.5, 1))
        self.assertAlmostEqual(np.corrcoef(np.array(open_ones).T)[0, 1], -0.5)


def logistic(z):
    return 1 / (1 + math.exp(-z))


def maximum(x, y):
    """Coefficients and log-likelihood by direct maximization."""
    x, y = np.asarray(x, float), np.asarray(y, float)

    def loss(b):
        eta = b[0] + b[1] * x
        return -np.sum(y * eta - np.logaddexp(0, eta))

    best = optimize.minimize(loss, [0, 0], tol=1e-10)
    return best.x, -best.fun


class LogisticRegression(Case):
    def test_1_seeds(self):
        p = {x: logistic(-3 + 0.5 * x) for x in (2, 3, 6, 7, 8)}
        self.assertEqual(p[6], 0.5)
        self.near(p[8], 0.73, 2)
        self.near(p[7] - p[6], 0.12, 2)
        self.near(p[3] - p[2], 0.06, 2)
        self.near(math.log(9), 2.20, 2)
        self.near(2 * math.log(9) / 0.5, 8.8, 1)

    def test_2_two_by_two(self):
        (b0, b1), _ = maximum([1] * 100 + [0] * 100, [1] * 30 + [0] * 70 + [1] * 10 + [0] * 90)
        self.near(b0, -2.197, 3)
        self.near(b1, 1.350, 3)
        self.near(30 / 70, 0.429, 3)
        self.near(math.exp(b1), 3.86, 2)
        x = np.column_stack([np.ones(200), [1] * 100 + [0] * 100])
        w = np.array([0.3 * 0.7] * 100 + [0.1 * 0.9] * 100)
        se = sqrt(np.linalg.inv(x.T @ (w[:, None] * x))[1, 1])
        self.near(se, 0.398, 3)
        self.assertAlmostEqual(se, sqrt(1 / 30 + 1 / 70 + 1 / 10 + 1 / 90))
        self.near(math.exp(1.350 - 1.96 * 0.398), 1.8, 1)
        self.near(math.exp(1.350 + 1.96 * 0.398), 8.4, 1)

    def test_3_age(self):
        self.near(math.exp(0.05), 1.05, 2)
        self.near(math.exp(2), 7.4, 1)
        p = 0.02 / 0.98 * math.exp(2)
        self.near(p / (1 + p), 0.13, 2)
        self.near(p / (1 + p) / 0.02, 6.5, 0)
        self.near(math.exp(0.7), 2.0, 1)

    def test_4_likelihood(self):
        def loglik(b0, b1):
            p = [logistic(b0 + b1 * x) for x in range(4)]
            return sum(math.log(q if y else 1 - q) for q, y in zip(p, (0, 1, 0, 1), strict=True))

        for z, printed in ((-1, 0.269), (0, 0.5), (1, 0.731), (2, 0.881)):
            self.near(logistic(z), printed, 3)
        self.near(loglik(-1, 1), -2.447, 3)
        self.near(loglik(0, 0), -2.773, 3)
        (b0, b1), best = maximum([0, 1, 2, 3], [0, 1, 0, 1])
        self.near(b0, -1.362, 3)
        self.near(b1, 0.908, 3)
        self.near(best, -2.347, 3)
        self.near(2 * (best - loglik(0, 0)), 0.85, 2)
        self.near(stats.chi2(1).sf(2 * (best - loglik(0, 0))), 0.36, 2)

    def test_5_average(self):
        rng = np.random.default_rng(3)
        x = rng.normal(size=100)
        y = np.array([1] * 62 + [0] * 38)
        (b0, b1), _ = maximum(x, y)
        self.assertAlmostEqual(np.mean([logistic(b0 + b1 * v) for v in x]), 0.62, 5)

    def test_6_failing(self):
        self.near(70 / 90, 0.78, 2)
        self.near((70 / 30) / (90 / 10), 0.26, 2)
        self.assertAlmostEqual((70 / 30) / (90 / 10), 7 / 27)

    def test_7_tutoring(self):
        x, y = np.arange(1, 11), [0, 0, 0, 1, 0, 1, 0, 1, 1, 1]
        (b0, b1), _ = maximum(x, y)
        printed = (0.05, 0.09, 0.16, 0.27, 0.42, 0.58, 0.73, 0.84, 0.91, 0.95)
        for hours, value in zip(x, printed, strict=True):
            self.near(logistic(b0 + b1 * hours), value, 2)

        def cost(limit):
            helped = [logistic(b0 + b1 * h) < limit for h in x]
            missed = sum(not h and not passed for h, passed in zip(helped, y, strict=True))
            needless = sum(h and passed for h, passed in zip(helped, y, strict=True))
            return sum(helped), missed, needless, 4 * missed + needless

        self.assertEqual(cost(0.5), (5, 1, 1, 5))
        self.assertEqual(cost(0.8), (7, 0, 2, 2))


class SimpleLinearRegression(Case):
    X, Y = np.arange(1, 6), np.array([2, 4, 5, 4, 5])

    def test_1_typing(self):
        fit = stats.linregress(self.X, self.Y)
        self.assertAlmostEqual(fit.slope, 0.6)
        self.assertAlmostEqual(fit.intercept, 2.2)
        rest = self.Y - 2.2 - 0.6 * self.X
        np.testing.assert_allclose(rest, [-0.8, 0.6, 1.0, -0.6, -0.2], atol=1e-12)
        self.assertAlmostEqual(rest @ rest, 2.4)
        self.assertAlmostEqual(fit.rvalue**2, 0.6)
        self.near(sqrt(2.4 / 3), 0.894, 3)
        self.near(fit.stderr, 0.283, 3)
        self.near(fit.slope / fit.stderr, 2.12, 2)
        self.near(fit.pvalue, 0.12, 2)
        self.near(0.6 - 3.182 * 0.283, -0.30, 2)
        self.near(0.6 + 3.182 * 0.283, 1.50, 2)

    def test_2_units(self):
        days, centred = stats.linregress(7 * self.X, self.Y), stats.linregress(self.X - 3, self.Y)
        weeks = stats.linregress(self.X, self.Y)
        self.near(days.slope, 0.0857, 4)
        self.near(days.stderr, 0.0404, 4)
        self.assertAlmostEqual(days.pvalue, weeks.pvalue)
        self.assertAlmostEqual(days.intercept, 2.2)
        self.assertAlmostEqual(centred.intercept, 4)
        self.near(centred.intercept_stderr, 0.40, 2)
        self.near(weeks.intercept_stderr, 0.94, 2)

    def test_3_far_point(self):
        x, y = np.append(self.X, 10), np.append(self.Y, 5)
        fit = stats.linregress(x, y)
        self.near(fit.slope, 0.23, 2)
        self.near(fit.intercept, 3.20, 2)
        self.near(fit.rvalue**2, 0.40, 2)
        self.near(1 / 6 + (10 - x.mean()) ** 2 / ((x - x.mean()) ** 2).sum(), 0.84, 2)
        self.near(5 - fit.intercept - 10 * fit.slope, -0.52, 2)
        self.assertAlmostEqual(5 - 2.2 - 6, -3.2)
        self.near(3.2 * (1 - 0.836), 0.52, 2)

    def test_4_change(self):
        z = np.random.default_rng(1).normal(size=(2, 200))
        fit = stats.linregress(z[0], z[1] - z[0])
        self.assertAlmostEqual(fit.slope, stats.linregress(z[0], z[1]).slope - 1)
        self.near(-1 / sqrt(2), -0.71, 2)
        self.near((0.7 - 1) / sqrt(2 - 2 * 0.7), -0.39, 2)

    def test_5_averages(self):
        b2 = 0.05 / 0.95
        self.near(b2, 0.0526, 4)
        self.near(b2 / (b2 + 1), 0.05, 2)
        self.near(b2 / (b2 + 0.01), 0.84, 2)

    def test_6_origin(self):
        b = (self.X @ self.Y) / (self.X @ self.X)
        self.assertAlmostEqual(b, 1.2)
        rest = self.Y - b * self.X
        np.testing.assert_allclose(rest, [0.8, 1.6, 1.4, -0.8, -1.0], atol=1e-12)
        self.assertAlmostEqual(rest.sum(), 2)
        self.assertAlmostEqual(rest @ rest, 6.8)
        self.assertAlmostEqual(rest @ self.X, 0)


if __name__ == "__main__":
    unittest.main()

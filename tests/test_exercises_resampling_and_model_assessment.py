"""Recalculate the numbers in the solutions of exercises/resampling_and_model_assessment."""

import contextlib
import io
import itertools
import math
import re
import unittest
from math import sqrt

import numpy as np
from load import ROOT
from scipy import stats
from sklearn import metrics

FOLDER = ROOT / "exercises/resampling_and_model_assessment"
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


class Metrics(Case):
    def test_1_screening(self):
        truth = [1] * 50 + [0] * 150
        says = [1] * 40 + [0] * 10 + [1] * 20 + [0] * 130
        self.assertEqual(metrics.accuracy_score(truth, says), 0.85)
        self.near(metrics.precision_score(truth, says), 0.67, 2)
        self.assertEqual(metrics.recall_score(truth, says), 0.8)
        self.near(metrics.recall_score(truth, says, pos_label=0), 0.87, 2)
        self.near(metrics.f1_score(truth, says), 0.73, 2)

    def test_2_branches(self):
        errors = np.array([4.0] * 100 + [8.0] * 300)
        self.near(sqrt(np.mean(errors**2)), 7.2, 1)
        self.assertEqual((100 * 4 + 300 * 8) / 400, 7)
        self.assertEqual((100 * 3 + 300 * 5) / 400, 4.5)

    def test_3_temperatures(self):
        self.near(1 - 1.8**2 / 8**2, 0.95, 2)
        self.near(1 - 1.8**2 / 2**2, 0.19, 2)

    def test_4_mark_everything(self):
        for positives, printed in ((500, 0.67), (100, 0.18), (10, 0.02)):
            truth = [1] * positives + [0] * (1000 - positives)
            value = metrics.f1_score(truth, [1] * 1000)
            self.near(value, printed, 2)
            share = positives / 1000
            self.assertAlmostEqual(value, 2 * share / (1 + share))
            self.near(
                metrics.f1_score(truth, [0] * (1000 - positives) + [1] * positives, zero_division=0), 0, 0
            )

    def test_5_restaurants(self):
        truth = np.array([1, 1, 1, 1, 0, 0, 0, 0])
        a = np.array([0.90, 0.80, 0.35, 0.25, 0.70, 0.50, 0.30, 0.20])
        b = np.array([0.80, 0.70, 0.60, 0.50, 0.95, 0.30, 0.20, 0.10])
        self.near(metrics.roc_auc_score(truth, a), 0.69, 2)
        self.assertEqual(metrics.roc_auc_score(truth, b), 0.75)
        self.assertEqual([truth[np.argsort(-s)[:2]].sum() for s in (a, b)], [2, 1])
        self.assertEqual([truth[np.argsort(-s)[:5]].sum() for s in (a, b)], [3, 4])

    def test_6_rain(self):
        rain = [1] * 6 + [0] + [1] + [0] * 2
        sharp = [0.9] * 7 + [0.3] * 3
        self.near(metrics.brier_score_loss(rain, [0.7] * 10), 0.21, 2)
        self.near(metrics.brier_score_loss(rain, sharp), 0.154, 3)
        self.near(metrics.brier_score_loss(rain, [1.0] * 10), 0.30, 2)
        self.near(6 / 7, 0.86, 2)
        self.near(1 / 3, 0.33, 2)

    def test_7_percent(self):
        def percent(c):
            return 100 * np.mean([abs(y - c) / y for y in (50, 150)])

        for c, printed in ((50, 33), (100, 67), (150, 100)):
            self.near(percent(c), printed, 0)
        self.assertEqual(min(range(1, 300), key=percent), 50)
        self.assertAlmostEqual(np.mean([abs(math.log(100 / 50)), abs(math.log(50 / 100))]), math.log(2))


class Resampling(Case):
    def test_1_goals(self):
        resamples = list(itertools.product((0, 0, 3), repeat=3))
        means = [sum(r) / 3 for r in resamples]
        self.assertEqual([means.count(m) for m in (0, 1, 2, 3)], [8, 12, 6, 1])
        self.near(np.std(means), 0.82, 2)
        self.assertAlmostEqual(np.std((0, 0, 3), ddof=1) / sqrt(3), 1)
        self.assertEqual(sum(np.median(r) == 3 for r in resamples), 7)
        self.near(7 / 27, 0.26, 2)

    def test_2_correlation(self):
        self.near(2 * 0.9 - 0.97, 0.83, 2)
        self.near(2 * 0.9 - 0.60, 1.20, 2)
        z = [math.atanh(r) for r in (0.60, 0.90, 0.97)]
        for value, printed in zip(z, (0.693, 1.472, 2.092), strict=True):
            self.near(value, printed, 3)
        self.near(math.tanh(2 * z[1] - z[2]), 0.69, 2)
        self.near(math.tanh(2 * z[1] - z[0]), 0.98, 2)

    def test_3_tomatoes(self):
        treated, others = (12, 15, 17), (9, 10, 11, 13)
        plants = treated + others
        sums = [sum(c) for c in itertools.combinations(plants, 3)]
        self.assertEqual(len(sums), 35)
        self.assertEqual(sum(s >= 44 for s in sums), 2)
        gaps = [s / 3 - (87 - s) / 4 for s in sums]
        actual = np.mean(treated) - np.mean(others)
        self.near(actual, 3.92, 2)
        self.assertEqual(sum(abs(g) >= actual - 1e-9 for g in gaps), 3)
        self.near(3 / 35, 0.086, 3)
        self.near(30 / 3 - 57 / 4, -4.25, 2)

    def test_4_pairs(self):
        gains = np.array([3, 5, 2, 4, 6, -1])
        sums = [np.dot(signs, abs(gains)) for signs in itertools.product((1, -1), repeat=6)]
        self.assertEqual(gains.sum(), 19)
        self.assertEqual(sum(abs(s) >= 19 for s in sums), 4)
        self.near(4 / 64, 0.06, 2)
        self.near(2 / 64, 0.03, 2)

    def test_5_no_defects(self):
        self.near(1 - 0.05 ** (1 / 20), 0.139, 3)
        self.near(0.861**20, 0.05, 2)

    def test_7_consumption(self):
        km, litres = np.array([100, 200, 300]), np.array([8, 12, 22])
        self.assertAlmostEqual(100 * litres.sum() / km.sum(), 7)
        left = np.array([100 * np.delete(litres, i).sum() / np.delete(km, i).sum() for i in range(3)])
        for value, printed in zip(left, (6.80, 7.50, 6.67), strict=True):
            self.near(value, printed, 2)
        self.near(left.mean(), 6.99, 2)
        self.near(sqrt(2 / 3 * ((left - left.mean()) ** 2).sum()), 0.52, 2)
        self.near(np.mean(100 * litres / km), 7.11, 2)


class ValidationAndModelSelection(Case):
    def test_1_by_hand(self):
        y = np.array([3, 5, 10])
        rest = np.array([y[i] - np.delete(y, i).mean() for i in range(3)])
        np.testing.assert_allclose(rest, [-4.5, -1.5, 6])
        self.near(np.mean((y - 6) ** 2), 8.67, 2)
        self.assertEqual(np.mean(rest**2), 19.5)
        self.assertAlmostEqual(19.5 / np.mean((y - 6) ** 2), 9 / 4)

    def test_2_criteria(self):
        fits = {}
        for name, sse, k in (("small", 120, 4), ("large", 104, 7)):
            base = 50 * math.log(sse / 50)
            fits[name] = (
                base + 2 * k,
                base + 2 * k + 2 * k * (k + 1) / (50 - k - 1),
                base + k * math.log(50),
            )
        for name, printed in (("small", (51.8, 52.7, 59.4)), ("large", (50.6, 53.3, 64.0))):
            for value, number in zip(fits[name], printed, strict=True):
                self.near(value, number, 1)
        self.near(math.log(50), 3.91, 2)
        self.near(120 * math.exp(-6 / 50), 106.4, 1)

    def test_3_experts(self):
        self.assertEqual(64 * 0.5**6, 1)
        self.near(1 - (63 / 64) ** 64, 0.635, 3)

    def test_4_lines(self):
        a, b = np.array([4.1, 5.0, 3.9, 5.4, 4.6]), np.array([4.0, 4.7, 3.8, 5.2, 4.3])
        self.assertAlmostEqual(a.mean(), 4.6)
        self.assertAlmostEqual(b.mean(), 4.4)
        self.near(np.std(b, ddof=1) / sqrt(5), 0.25, 2)
        self.assertTrue((a > b).all())
        self.near(np.std(a - b, ddof=1) / sqrt(5), 0.045, 3)

    def test_7_majority(self):
        ill = [1] * 10 + [0] * 10
        right = 0
        for i, truth in enumerate(ill):
            others = ill[:i] + ill[i + 1 :]
            right += (sum(others) > len(others) / 2) == truth
        self.assertEqual(right, 0)


if __name__ == "__main__":
    unittest.main()

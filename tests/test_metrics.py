"""Recalculate the numbers quoted in notes/resampling_and_model_assessment/metrics.md."""

import contextlib
import io
import re
import unittest
from fractions import Fraction as F
from itertools import product
from math import log, sqrt

import numpy as np
from load import ROOT, load
from scipy import stats
from sklearn import metrics

note = load("resampling_and_model_assessment/metrics")
TEXT = (ROOT / "notes/resampling_and_model_assessment/metrics.md").read_text()
Y = np.array([26, 34, 21, 55, 23, 28, 40, 18, 31, 24])
A = np.array([25, 32, 22, 31, 24, 27, 36, 20, 30, 25])
B = np.array([20, 40, 27, 48, 17, 34, 34, 24, 37, 18])
LABEL = np.r_[np.ones(5, int), np.zeros(5, int)]
SCORE = np.array([0.95, 0.85, 0.60, 0.40, 0.15, 0.70, 0.30, 0.25, 0.10, 0.05])


class Regression(unittest.TestCase):
    def test_data_agree_with_script_and_table(self):
        for name, values in (("actual $y_i$", Y), ("app A predicts", A), ("app B predicts", B)):
            row = re.search(rf"^\| {re.escape(name)} \|(.*)\|$", TEXT, re.MULTILINE).group(1)
            self.assertEqual([int(v) for v in row.split("|")], values.tolist())
        np.testing.assert_array_equal(note.MINUTES, Y)
        np.testing.assert_array_equal(note.APPS["A"], A)
        np.testing.assert_array_equal(note.APPS["B"], B)

    def test_apps(self):
        for p, total, squares, mae, rmse, r2, mean in (
            (A, 38, 606, 3.8, 7.8, 0.43, 2.8),
            (B, 61, 373, 6.1, 6.1, 0.65, 0.1),
        ):
            self.assertEqual((np.abs(Y - p).sum(), ((Y - p) ** 2).sum()), (total, squares))
            self.assertAlmostEqual(metrics.mean_absolute_error(Y, p), mae)
            self.assertAlmostEqual(metrics.root_mean_squared_error(Y, p), rmse, delta=0.05)
            self.assertAlmostEqual(metrics.r2_score(Y, p), r2, delta=0.005)
            self.assertAlmostEqual((Y - p).mean(), mean)
            self.assertAlmostEqual(np.abs(Y - p).var(), squares / 10 - (total / 10) ** 2)
        self.assertEqual(sorted(np.abs(Y - A))[-2:], [4, 24])
        self.assertEqual(24**2, 576)

    def test_constants(self):
        for c, rmse, mae in ((30, 10.4, 8.0), (27, 10.8, 7.6)):
            self.assertAlmostEqual(np.abs(Y - c).mean(), mae)
            self.assertAlmostEqual(sqrt(np.mean((Y - c) ** 2)), rmse, delta=0.05)
        self.assertEqual((Y.sum(), 10 * np.median(Y)), (300, 270))

    def test_quiet_evening(self):
        y = np.array([22, 25, 27, 24, 22])
        self.assertEqual((y.mean(), ((y - 30) ** 2).sum(), ((y - 24) ** 2).sum()), (24, 198, 18))
        self.assertAlmostEqual(metrics.r2_score(y, np.full(5, 30)), -10)
        self.assertAlmostEqual(sqrt(198 / 5), 6.3, delta=0.05)

    def test_adjusted_r2_hurdle(self):
        self.assertAlmostEqual(2 * stats.norm.sf(1), 1 / 3, delta=0.02)
        rng = np.random.default_rng(0)
        for _ in range(30):
            x = np.c_[np.ones(20), rng.normal(size=(20, 2))]
            y = x[:, 1] + rng.normal(size=20)
            sse = [np.linalg.lstsq(x[:, :k], y)[1][0] for k in (2, 3)]
            t2 = (sse[0] - sse[1]) / (sse[1] / 17)
            self.assertEqual(sse[1] / 17 < sse[0] / 18, t2 > 1)


class Classification(unittest.TestCase):
    def test_threshold_table(self):
        np.testing.assert_array_equal(np.r_[note.SPAM, note.GOOD], SCORE)
        rows = re.findall(
            r"^\| (0\.\d) \| (\d) \| (\d) \| ([\d.]+) \| ([\d.]+) \| (\d+) \|$", TEXT, re.MULTILINE
        )
        self.assertEqual(len(rows), 4)
        for threshold, tp, fp, recall, precision, cost in rows:
            _, fp_, fn, tp_ = metrics.confusion_matrix(LABEL, SCORE >= float(threshold)).ravel()
            self.assertEqual((tp_, fp_, 9 * fp_ + fn), (int(tp), int(fp), int(cost)))
            self.assertAlmostEqual(tp_ / 5, float(recall))
            self.assertAlmostEqual(tp_ / (tp_ + fp_), float(precision), delta=0.005)

    def test_threshold_one_half(self):
        marked = SCORE >= 0.5
        self.assertEqual(metrics.confusion_matrix(LABEL, marked).tolist(), [[4, 1], [2, 3]])
        self.assertEqual(metrics.accuracy_score(LABEL, marked), 0.7)
        self.assertEqual(metrics.accuracy_score(LABEL, SCORE >= 0.8), 0.7)
        self.assertAlmostEqual(metrics.f1_score(LABEL, marked), 0.67, delta=0.005)
        self.assertLess(metrics.f1_score(LABEL, SCORE >= 0.8), 0.6)

    def test_averages(self):
        self.assertAlmostEqual((0.9 + 0.2) / 2, 0.55)
        self.assertAlmostEqual((0.9 * 90 + 0.2 * 10) / 100, 0.83)

    def test_best_threshold(self):
        p = np.linspace(0, 1, 1001)
        better = p[9 * (1 - p) < p - 1e-12]
        self.assertAlmostEqual(better[0], 0.9, delta=0.0011)

    def test_areas(self):
        pairs = [s > g for s, g in product(SCORE[:5], SCORE[5:])]
        self.assertEqual((sum(pairs), len(pairs)), (20, 25))
        self.assertAlmostEqual(metrics.roc_auc_score(LABEL, SCORE), 0.8)
        self.assertAlmostEqual((1 + 1 + 0.75 + 0.8 + 0.625) / 5, 0.835)
        self.assertAlmostEqual(metrics.average_precision_score(LABEL, SCORE), 0.835)

    def test_prevalence(self):
        for share, quoted in ((F(1, 2), 0.9), (F(1, 10), 0.5), (F(1, 100), 0.083)):
            caught, wrong = F(9, 10) * share, F(1, 10) * (1 - share)
            self.assertAlmostEqual(float(caught / (caught + wrong)), quoted, delta=0.0005)
        self.assertEqual(1 - F(9, 108), F(11, 12))
        self.assertAlmostEqual(stats.norm.sf(note.SHIFT / 2), 0.1)
        rng = np.random.default_rng(1)
        x = np.r_[rng.normal(note.SHIFT, 1, 40_000), rng.normal(0, 1, 40_000)]
        self.assertAlmostEqual(metrics.roc_auc_score(np.repeat([1, 0], 40_000), x), 0.965, delta=0.002)


class Probabilities(unittest.TestCase):
    def test_ten_mails(self):
        self.assertAlmostEqual(metrics.log_loss(LABEL, SCORE), 0.55, delta=0.005)
        self.assertAlmostEqual(metrics.brier_score_loss(LABEL, SCORE), 0.19, delta=0.005)
        self.assertAlmostEqual(log(2), 0.69, delta=0.005)
        self.assertAlmostEqual(-log(0.001), 6.9, delta=0.05)

    def test_honesty_is_the_best_policy(self):
        p = np.linspace(0.001, 0.999, 999)
        for q in (0.1, 0.6):
            self.assertAlmostEqual(p[np.argmin(-q * np.log(p) - (1 - q) * np.log(1 - p))], q)
            self.assertAlmostEqual(p[np.argmin(q * (1 - p) ** 2 + (1 - q) * p**2)], q)
            self.assertIn(p[np.argmin(q * (1 - p) + (1 - q) * p)], (p[0], p[-1]))

    def test_calibration(self):
        q, y = note.many_mails(np.random.default_rng(7))
        self.assertEqual(len(q), 20_000)
        extreme = 1 / (1 + ((1 - q) / q) ** 3)
        self.assertAlmostEqual(metrics.log_loss(y, q), 0.50, delta=0.005)
        self.assertAlmostEqual(metrics.log_loss(y, extreme), 0.71, delta=0.005)
        self.assertAlmostEqual(metrics.roc_auc_score(y, q), metrics.roc_auc_score(y, extreme), places=6)
        for low, high, says, was in ((0, 0.1, 0.02, 0.16), (0.9, 1.01, 0.98, 0.83)):
            chosen = (extreme >= low) & (extreme < high)
            self.assertAlmostEqual(extreme[chosen].mean(), says, delta=0.005)
            self.assertAlmostEqual(y[chosen].mean(), was, delta=0.005)

    def test_interval_for_recall(self):
        low, high = stats.beta.ppf(0.025, 3, 3), stats.beta.ppf(0.975, 4, 2)
        self.assertAlmostEqual(low, 0.15, delta=0.005)
        self.assertAlmostEqual(high, 0.95, delta=0.005)

    def test_code_in_the_note(self):
        code, output = re.search(r"```python\n(.*?)```\n\n```text\n(.*?)```", TEXT, re.DOTALL).groups()
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exec(code, {})  # noqa: S102
        self.assertEqual(printed.getvalue(), output)


class Questions(unittest.TestCase):
    def test_precision_in_use(self):
        self.assertAlmostEqual(70 / 90, 0.78, delta=0.005)
        self.assertAlmostEqual(70 / (70 + 0.2 * 10_000), 0.034, delta=0.0005)

    def test_shifted_app(self):
        e = Y - (B + 6)
        self.assertAlmostEqual(e.mean(), -5.9)
        self.assertAlmostEqual(e.var(), 37.29)
        self.assertAlmostEqual(np.mean(e**2), 72.1)

    def test_constant_probability(self):
        y = np.r_[np.ones(1), np.zeros(99)]
        self.assertAlmostEqual(np.mean((y - 0.01) ** 2), 0.0099)

    def test_bread(self):
        demand = np.random.default_rng(2).poisson(50, 40_000)
        cost = {c: np.mean(np.where(demand > c, 3 * (demand - c), c - demand)) for c in range(30, 80)}
        self.assertEqual(min(cost, key=cost.get), np.quantile(demand, 0.75, method="inverted_cdf"))


if __name__ == "__main__":
    unittest.main()

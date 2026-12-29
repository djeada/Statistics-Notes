"""Recalculate the numbers quoted in notes/time_series/state_space_models.md."""

import contextlib
import io
import math
import re
import unittest

import numpy as np
import statsmodels.api as sm
from load import ROOT, load
from scipy import optimize
from statsmodels.stats.diagnostic import acorr_ljungbox

NOTE = (ROOT / "notes/time_series/state_space_models.md").read_text()
note = load("time_series/state_space_models")
DATA = sm.datasets.nile.load_pandas().data
YEAR, FLOW = DATA.year.to_numpy(int), DATA.volume.to_numpy(float)
Q, R = 1470, 15100


def joint(y, q=Q, r=R):
    """Second route: the levels and flows are jointly normal with a vague start.

    Returns function(t, last): mean and variance of the level t given all flows up to `last`."""
    n, vague = len(y), 1e10
    index = np.arange(n)
    levels = vague + q * np.minimum.outer(index, index)

    def given(t, last):
        seen = [i for i in range(last + 1) if not np.isnan(y[i])]
        cov = levels[np.ix_(seen, seen)] + r * np.eye(len(seen))
        weights = np.linalg.solve(cov, levels[seen, t])
        center = np.mean([y[i] for i in seen])
        return center + weights @ (y[seen] - center), levels[t, t] - weights @ levels[seen, t]

    return given


class Note(unittest.TestCase):
    def says(self, phrase, *values):
        """The recalculated values, formatted into the phrase, stand in the note."""
        text = phrase.format(*values)
        self.assertTrue(text in NOTE, f"not in the note: {text}")


class Rule(Note):
    def test_best_weight(self):
        p, r = 16570.0, 15100.0
        best = optimize.minimize_scalar(
            lambda k: (1 - k) ** 2 * p + k**2 * r, bounds=(0, 1), method="bounded"
        )
        level, variance, gain = note.combine(1120, p, 1160, r)
        self.assertAlmostEqual(best.x, gain, places=4)
        self.assertAlmostEqual(best.fun, variance, places=2)
        self.assertAlmostEqual(1 / variance, 1 / p + 1 / r)
        self.says("=16570/(16570+15100)={:.3f}$", gain)
        self.says("={:.1f}$ and its variance $(1-0.523)\\cdot16570={:.0f}$", level, variance)
        self.says(
            "standard deviation {:.0f} and the measurement 1160 with {:.0f} combine to {:.0f} with {:.0f}",
            math.sqrt(p),
            math.sqrt(r),
            level,
            math.sqrt(variance),
        )
        self.says(
            "by about {:.0f} units a year, and a single year deviates from it by about {:.0f}",
            math.sqrt(Q),
            math.sqrt(R),
        )


class Filter(Note):
    @classmethod
    def setUpClass(cls):
        cls.predicted, cls.before, cls.gains, cls.level, cls.after = note.kalman(FLOW)
        cls.given = staticmethod(joint(FLOW))

    def test_data(self):
        block = re.search(r"```text\n([\d ]+)\n([\d ]+)\n```", NOTE)
        self.assertEqual([int(v) for v in block.group(1).split()], YEAR[:7].tolist())
        self.assertEqual([float(v) for v in block.group(2).split()], FLOW[:7].tolist())

    def test_filter_is_the_conditional_mean(self):
        for t in (1, 2, 6, 28, 98, 99):
            mean, variance = self.given(t, t)
            self.assertAlmostEqual(self.level[t], mean, delta=0.02)
            self.assertAlmostEqual(self.after[t], variance, delta=1)

    def test_first_years(self):
        self.says("$7900+1470={:.0f}$", self.before[2])
        self.says("=9370/(9370+15100)={:.3f}$", self.gains[2])
        self.says("(963-1140.9)={:.1f}$", self.level[2])

    def test_dry_year(self):
        error = FLOW[6] - self.predicted[6]
        self.says("The flow was {:.0f} below", -error)
        self.says("falls from {:.0f} to {:.0f}.", self.predicted[6], self.level[6])
        f = self.before[6] + R
        self.says(
            "${:.0f}+15100={:.0f}$, which gives a standard deviation of {:.0f}",
            self.before[6],
            f,
            math.sqrt(f),
        )
        self.says("/144={:.1f}$ standard deviations", error / math.sqrt(f))
        self.assertEqual(FLOW[7], 1230)

    def test_balance(self):
        p, gain, filtered = note.steady()
        self.assertAlmostEqual(p * R / (p + R) + Q, p)
        self.says("$P={:.0f}$ and $K=5503/(5503+15100)={:.3f}$", p, gain)
        self.assertAlmostEqual(self.gains[-1], gain, places=6)
        self.says("falls from {:.3f} to {:.3f} and stays", self.gains[1], self.gains[-1])
        self.says(
            "weight would be {:.3f}, and if it were ten times larger, {:.3f}",
            note.steady(147)[1],
            note.steady(14700)[1],
        )
        theta = sm.tsa.ARIMA(FLOW, order=(0, 1, 1)).fit().params[0]
        self.says("$\\hat\\theta={:.3f}$", theta)
        self.assertAlmostEqual(theta, gain - 1, delta=0.002)
        self.says("Var}}={:.0f}+1470h+15100", filtered)

    def test_missing(self):
        gap = FLOW.copy()
        gap[(YEAR > 1890) & (YEAR <= 1910)] = np.nan
        self.assertEqual(np.isnan(gap).sum(), 20)
        given = joint(gap)
        mean, variance = given(39, 39)
        *_, level, after = note.kalman(gap)
        self.assertAlmostEqual(level[39], mean, delta=0.02)
        self.says(
            "grows from {:.0f} to {:.0f} during the gap", math.sqrt(given(19, 19)[1]), math.sqrt(variance)
        )
        self.says("prediction is 34,903")
        self.says(
            "{:.0f}/({:.0f}+15100)={:.3f}$ instead",
            variance + Q,
            after[39] + Q,
            (variance + Q) / (variance + Q + R),
        )

    def test_forecast(self):
        self.says("is the last level, {:.0f}", self.level[-1])
        ends = []
        for h in (1, 10):
            sd = math.sqrt(self.after[-1] + h * Q + R)
            ends += [self.level[-1] - 1.96 * sd, self.level[-1] + 1.96 * sd]
        self.says(
            "is {:.0f} for 1971, so the 95% interval runs from {:.0f} to {:.0f}",
            math.sqrt(4033 + Q + R),
            *ends[:2],
        )
        self.says("For 1980 it runs from {:.0f} to {:.0f}", *ends[2:])


class Smoother(Note):
    def test_smoother_is_the_conditional_mean(self):
        *_, level, after = note.kalman(FLOW)
        s, v = note.smooth(level, after)
        given = joint(FLOW)
        for t in (10, 27, 49, 98):
            mean, variance = given(t, 99)
            self.assertAlmostEqual(s[t], mean, delta=0.02)
            self.assertAlmostEqual(v[t], variance, delta=1)
        self.says(
            "s_{{1970}}=a_{{1970}}={:.1f}$. For 1969 the filter had {:.1f} with the variance {:.0f}",
            s[99],
            level[98],
            after[98],
        )
        self.says("$C=4033/5503={:.3f}$", after[98] / (after[98] + Q))
        self.says("(798.4-819.6)={:.1f} .", s[98])
        self.says("0.733^2\\cdot4033={:.0f}$", v[98])
        self.says("standard deviation is {:.0f} instead of {:.0f}", math.sqrt(v[49]), math.sqrt(after[49]))
        self.says("In 1898 the smoothed level is already down at {:.0f}", s[27])
        self.assertGreater(FLOW[26:28].min(), 1000)


class Likelihood(Note):
    def test_estimates(self):
        self.says("finds $Q={:.0f}$ and $R={:.0f}$", *note.estimate(FLOW))
        # The likelihood of the errors equals that of the yearly differences, which need no start.
        cov = 2 * R * np.eye(99) + Q * np.eye(99) - R * (np.eye(99, k=1) + np.eye(99, k=-1))
        d = np.diff(FLOW)
        value = -0.5 * (99 * math.log(2 * math.pi) + np.linalg.slogdet(cov)[1] + d @ np.linalg.solve(cov, d))
        self.assertAlmostEqual(note.log_likelihood(FLOW, Q, R), value, places=6)

    def test_standardized_errors(self):
        predicted, before, *_ = note.kalman(FLOW)
        z = ((FLOW - predicted) / np.sqrt(before + R))[1:]
        self.assertEqual(YEAR[1:][np.abs(z) > 2].tolist(), [1877, 1899, 1913, 1916])
        self.assertEqual(round(99 * 0.0455), 5)
        self.assertGreater(acorr_ljungbox(z, lags=[10]).lb_pvalue.iloc[0], 0.1)
        self.assertAlmostEqual(z.var(), 1, delta=0.05)
        self.says("The error of 1899 is ${:.1f}$ standard deviations", z[27])

    def test_step(self):
        self.says("average of {:.0f} to one of {:.0f}", FLOW[YEAR < 1899].mean(), FLOW[YEAR >= 1899].mean())
        plain = sm.tsa.UnobservedComponents(FLOW, "local level").fit(disp=False)
        self.says("ours, {:.0f} and {:.0f}, because", plain.params[1], plain.params[0])
        step = sm.tsa.UnobservedComponents(FLOW, "local level", exog=(YEAR >= 1899).astype(float)).fit(
            disp=False
        )
        self.says("estimates a fall of {:.0f}", -step.params[2])
        self.assertLess(step.params[1], 1)
        self.says("from ${:.1f}$ to ${:.1f}$", plain.llf, step.llf)


class General(Note):
    def test_matrix_form(self):
        """The matrix formulas of the note with T = Z = 1 repeat the filter; AR(2) reproduces itself."""
        a, p = np.array([FLOW[0]]), np.array([[float(R)]])
        t = z = np.eye(1)
        for y in FLOW[1:]:
            a, p = t @ a, t @ p @ t.T + Q
            k = p @ z.T @ np.linalg.inv(z @ p @ z.T + R)
            a, p = a + k @ (np.array([y]) - z @ a), p - k @ z @ p
        self.assertAlmostEqual(a[0], note.kalman(FLOW)[3][-1])
        phi = np.array([[0.5, 0.3], [1, 0]])
        np.testing.assert_allclose(phi @ [2, 1], [0.5 * 2 + 0.3 * 1, 2])
        np.testing.assert_allclose(np.array([[1, 1], [0, 1]]) @ [10, 2], [12, 2])


class Questions(Note):
    def test_thermometers(self):
        level, variance, gain = note.combine(20.0, 0.25, 21.2, 1.0)
        self.says("$0.5^2/(0.5^2+1.0^2)={:.1f}$", gain)
        self.says(
            "={:.2f}$. The variance is $0.8\\cdot0.25={:.2f}$ and the standard deviation {:.2f}",
            level,
            variance,
            math.sqrt(variance),
        )

    def test_limits(self):
        y = np.array([3.0, 7, 1, 9, 4])
        *_, gains, level, _ = note.kalman(y, q=0, r=5)
        np.testing.assert_allclose(gains[1:], [1 / 2, 1 / 3, 1 / 4, 1 / 5])
        np.testing.assert_allclose(level, y.cumsum() / np.arange(1, 6))
        np.testing.assert_allclose(note.kalman(y, q=5, r=0)[3], y)

    def test_second_gauge(self):
        _, variance, gain = note.combine(0, note.steady()[2], 0, 2 * R)
        self.says("4033/(4033+30200)={:.3f}$", gain)
        self.says("$0.882\\cdot4033={:.0f}$", variance)


class Code(unittest.TestCase):
    def test_snippets(self):
        pairs = re.findall(r"```python\n(.*?)```\n\n```text\n(.*?)```", NOTE, re.DOTALL)
        self.assertEqual(len(pairs), NOTE.count("```python"))
        for code, printed in pairs:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                exec(code, {})  # noqa: S102
            self.assertEqual(out.getvalue(), printed)


if __name__ == "__main__":
    unittest.main()

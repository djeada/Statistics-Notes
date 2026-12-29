"""Recalculate the numbers quoted in notes/time_series/financial_time_series_models.md."""

import contextlib
import io
import math
import re
import unittest

import numpy as np
from load import ROOT, load
from scipy import optimize, stats
from statsmodels.tsa.stattools import acf

NOTE = (ROOT / "notes/time_series/financial_time_series_models.md").read_text()
note = load("time_series/financial_time_series_models")


def recursion(shocks, a0, a1, b1, start):
    """The equation of the note, day by day."""
    h = [start]
    for e in shocks:
        h.append(a0 + a1 * e * e + b1 * h[-1])
    return np.array(h)


class Note(unittest.TestCase):
    def says(self, phrase, *values):
        """The recalculated values, formatted into the phrase, stand in the note."""
        text = phrase.format(*values)
        self.assertTrue(text in NOTE, f"not in the note: {text}")


class Returns(Note):
    def test_log_returns(self):
        down, up = 100 * math.log(90 / 100), 100 * math.log(99 / 90)
        self.says(
            "it is {:.2f}% and +{:.2f}% with the sum {:.2f}%",
            down,
            up,
            down + up,
        )
        self.assertAlmostEqual(down + up, 100 * math.log(0.99))
        self.says("a log return of {:.2f}%", 100 * math.log(1.02))
        self.assertAlmostEqual(0.9 * 1.1, 0.99)


class Hand(Note):
    def test_recursion(self):
        h = recursion([0.5, -4.0, 1.0, -0.3], 0.02, 0.10, 0.88, 1.0)
        self.says("0.88\\cdot1={:.3f} .", h[1])
        self.says("0.02+1.6+{:.3f}={:.3f} .", 0.88 * h[1], h[2])
        self.says("$\\sqrt{{2.434}}={:.2f}$ percent", math.sqrt(h[2]))
        np.testing.assert_allclose(note.variances([0.5, -4.0, 1.0, -0.3], 0.02, 0.10, 0.88, 1.0), h)

    def test_arch(self):
        h = recursion([-4.0, 1.0], 0.5, 0.5, 0.0, 1.0)
        self.says("$0.5+0.5\\cdot16={:.1f}$", h[1])
        self.says("$0.5+0.5\\cdot1={:.0f}$", h[2])

    def test_expansion(self):
        """Constant plus geometric weights on the past squares gives the same variance."""
        e = np.random.default_rng(1).normal(size=400)
        h = recursion(e, 0.02, 0.10, 0.88, 1.0)[-1]
        series = 0.02 / 0.12 + 0.10 * sum(0.88**j * e[-1 - j] ** 2 for j in range(400))
        self.assertAlmostEqual(h, series)

    def test_long_run_and_tails(self):
        self.assertAlmostEqual(0.02 / (1 - 0.98), 1)
        self.assertAlmostEqual(note.long_run(0.02, 0.10, 0.88), 1)
        # Fourth moment from E[h^2]: h' = a0 + h (a1 z^2 + b1), E z^4 = 3, E h = 1.
        second = (0.02**2 + 2 * 0.02 * 0.98) / (1 - (3 * 0.1**2 + 2 * 0.1 * 0.88 + 0.88**2))
        self.says("Here this is {:.1f}.", 3 * second)
        self.assertAlmostEqual(note.kurtosis(), 3 * second)


class Forecast(Note):
    def test_by_iteration(self):
        h, path = 2.434, []
        for _ in range(250):
            path.append(h)
            h = 0.02 + 0.98 * h
        np.testing.assert_allclose(note.variance_forecast(2.434, 250), path)
        self.says("0.98^{{10}}\\cdot1.434={:.2f}$", path[10])
        self.says("left after $\\log0.5/\\log0.98={:.0f}$ days", math.log(0.5) / math.log(0.98))
        total = sum(path[:10])
        self.says(
            "add up, to {:.1f}, and the standard deviation is $\\sqrt{{23.1}}={:.1f}$ percent",
            total,
            math.sqrt(total),
        )
        self.says("$\\sqrt{{10}}={:.1f}$ percent. The common", math.sqrt(10))
        self.says("$1.56\\cdot\\sqrt{{10}}={:.1f}$ percent", math.sqrt(2.434 * 10))

    def test_by_simulation(self):
        rng = np.random.default_rng(2)
        h, total = np.full(200_000, 2.434), np.zeros(200_000)
        for _ in range(10):
            e = np.sqrt(h) * rng.normal(size=len(h))
            total += e
            h = 0.02 + 0.10 * e**2 + 0.88 * h
        self.assertAlmostEqual(total.std(), 4.8, delta=0.05)
        self.assertAlmostEqual(h.mean(), 2.17, delta=0.03)


class Simulated(Note):
    @classmethod
    def setUpClass(cls):
        cls.r, cls.h = note.simulate()
        cls.e = cls.r - cls.r.mean()
        cls.fit = note.fit_garch(cls.r)
        cls.model = recursion(cls.e, *cls.fit, cls.r.var())[:-1]

    def test_features(self):
        self.assertEqual(len(self.r), 2000)
        band = 1.96 / math.sqrt(2000)
        plain, squares = acf(self.r, nlags=40)[1:], acf(self.e**2, nlags=40)[1:]
        self.assertEqual((np.sum(np.abs(plain) > band), np.sum(squares > band)), (4, 40))
        self.assertEqual(40 * 0.05, 2)
        self.assertTrue(0.08 < squares.min() and squares.max() < 0.36)
        z = self.e / self.r.std()
        self.assertEqual(np.sum(np.abs(z) > 4), 6)
        self.says("would give {:.2f} such days", 2000 * 2 * stats.norm.sf(4))
        self.says("is {:.1f} instead of 3", np.mean(z**4))

    def test_most_samples_have_a_smaller_kurtosis(self):
        smaller = [
            stats.kurtosis(note.simulate(seed=s)[0], fisher=False) < note.kurtosis() for s in range(100, 160)
        ]
        self.assertGreater(np.mean(smaller), 0.7)

    def test_fit(self):
        """A second optimizer with its own code for the likelihood finds the same maximum."""

        def loss(v):
            h = recursion(self.e, *v, self.r.var())[:-1]
            return -np.sum(stats.norm.logpdf(self.e, 0, np.sqrt(h)))

        best = optimize.minimize(
            loss, [0.05, 0.08, 0.85], method="L-BFGS-B", bounds=[(1e-4, 1), (1e-4, 0.5), (0.3, 0.999)]
        )
        np.testing.assert_allclose(best.x, self.fit, atol=0.002)
        self.says("$\\hat\\alpha_0={:.3f}$, $\\hat\\alpha_1={:.3f}$ and $\\hat\\beta_1={:.3f}$", *self.fit)

    def test_uncertainty(self):
        for days, text in (
            (2000, "lies between {:.2f} and {:.2f} in the middle 90%"),
            (250, "one year, it lies between {:.2f} and {:.2f}"),
        ):
            fits = note.many_fits(days)
            self.assertEqual(len(fits), 150)
            self.says(text, *np.quantile(fits[:, 1] + fits[:, 2], [0.05, 0.95]))

    def test_standardized(self):
        z = self.e / np.sqrt(self.model)
        self.assertLess(np.abs(acf(z**2, nlags=5)[1:]).max(), 0.03)
        self.says("and the kurtosis is {:.1f}. In real", stats.kurtosis(z, fisher=False))

    def test_limits(self):
        self.says("$\\mu-{:.2f}\\sqrt{{h_t}}$", -stats.norm.ppf(0.01))
        wild = self.model > np.quantile(self.model, 0.8)
        for name, sd in (("constant variance", np.full(2000, self.r.std())), ("GARCH", np.sqrt(self.model))):
            hit = self.r < stats.norm.ppf(0.01, self.r.mean(), sd)
            row = [100 * np.mean(part) for part in (hit, hit[~wild], hit[wild])]
            printed = re.search(
                rf"^\| {name} \| ([\d.]+)% \| ([\d.]+)% \| ([\d.]+)% \|$", NOTE, re.MULTILINE
            ).groups()
            for value, text in zip(row, printed, strict=True):
                self.assertAlmostEqual(value, float(text), delta=0.0501)

    def test_direction_and_worst_day(self):
        self.says("same day is {:.2f}.", abs(np.corrcoef(self.r, self.model)[0, 1]))
        worst = np.argmin(self.r)
        self.says("{:.1f}%, was less of a surprise", self.r[worst])
        self.says("expected standard deviation of {:.1f}%", math.sqrt(self.model[worst]))


class Break(Note):
    def test_false_memory(self):
        returns, sd = note.broken()
        self.assertEqual((sd[999], sd[1000]), (0.7, 1.6))
        _, a1, b1 = note.fit_garch(returns)
        self.says("$\\hat\\alpha_1+\\hat\\beta_1={:.2f}$", a1 + b1)
        for half in (returns[:1000], returns[1000:]):
            self.assertLess(note.fit_garch(half)[1], 0.005)
            self.assertLess(np.abs(acf(half**2, nlags=3)[1:]).max(), 0.1)
        h = recursion(returns - returns.mean(), *note.fit_garch(returns), returns.var())
        self.assertGreater(np.argmax(np.sqrt(h[1000:]) > 1.55), 100)


class Questions(Note):
    def test_half(self):
        self.says(
            "$100\\log0.5={:.1f}$ percent and $100\\log1.5=+{:.1f}$ percent",
            100 * math.log(0.5),
            100 * math.log(1.5),
        )
        self.says("sum $100\\log0.75={:.1f}$ percent", 100 * math.log(0.75))

    def test_other_parameters(self):
        self.assertAlmostEqual(0.05 / (1 - 0.95), 1)
        h = recursion([3.0], 0.05, 0.15, 0.80, 1.0)[1]
        self.says("0.80\\cdot1={:.2f}$, a standard deviation of {:.2f}%", h, math.sqrt(h))

    def test_calm(self):
        h, path = 0.25, []
        for _ in range(35):
            path.append(h)
            h = 0.02 + 0.98 * h
        self.says("0.98^{{34}}\\cdot0.75={:.2f}$", path[34])
        self.says("0.25}}={:.1f}$ percent", math.sqrt(34 * 0.25))
        self.says("gives {:.1f}, or {:.1f}%", sum(path[:34]), math.sqrt(sum(path[:34])))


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

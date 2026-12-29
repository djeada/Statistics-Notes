"""Recalculate the numbers quoted in notes/time_series/regression_with_arma_errors.md."""

import contextlib
import io
import math
import re
import unittest
from fractions import Fraction as F
from itertools import pairwise

import numpy as np
import statsmodels.api as sm
from load import ROOT, load
from scipy import stats
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.stats.stattools import durbin_watson

NOTE = (ROOT / "notes/time_series/regression_with_arma_errors.md").read_text()
note = load("time_series/regression_with_arma_errors")
DEPTH = [int(v) for v in re.search(r"```text\n([\d ]+)\n```", NOTE).group(1).split()]
T = np.arange(1, 10)


class Note(unittest.TestCase):
    def says(self, phrase, *values):
        """The recalculated values, formatted into the phrase, stand in the note."""
        text = phrase.format(*values)
        self.assertTrue(text in NOTE, f"not in the note: {text}")


class Well(Note):
    def setUp(self):
        self.fit = sm.OLS(DEPTH, sm.add_constant(T)).fit()

    def test_line(self):
        self.assertEqual(list(note.DEPTH), DEPTH)
        self.says("with $p={:.3f}$", self.fit.pvalues[1])
        np.testing.assert_allclose(self.fit.params, [30, 2])
        np.testing.assert_allclose(self.fit.resid, [2, -3, -5, -3, 6, 6, 5, -2, -6], atol=1e-9)
        ours = note.ols(T, np.array(DEPTH, float))
        np.testing.assert_allclose(ours[:3], [30, 2, self.fit.bse[1]])
        self.assertEqual(0.5 * -2, -1)
        self.assertEqual(-6 - -1, -5)

    def test_durbin_watson(self):
        e = [2, -3, -5, -3, 6, 6, 5, -2, -6]
        steps = [b - a for a, b in pairwise(e)]
        self.says("$" + ",".join(map(str, steps)) + "$ with the squares")
        self.says("$" + "+".join(str(s * s) for s in steps) + f"={sum(s * s for s in steps)}$")
        self.assertEqual((sum(s * s for s in steps), sum(v * v for v in e)), (180, 184))
        self.says("$d=180/184={:.2f}$", durbin_watson(self.fit.resid))
        products = [a * b for a, b in pairwise(e)]
        self.says("$" + "+".join(map(str, products)).replace("+-", "-") + f"={sum(products)}$")
        self.assertEqual(sum(v * v for v in e[:-1]), 148)
        self.assertEqual(F(sum(products), 148), F(1, 2))
        # Exact identity behind d = 2 (1 - r).
        self.assertAlmostEqual(180 / 184, 2 * (1 - 74 / 184) - (4 + 36) / 184)

    def test_chance_of_the_statistic(self):
        """Second route: the statistic is a ratio of quadratic forms with the same residual maker."""
        x = sm.add_constant(T)
        m = np.eye(9) - x @ np.linalg.inv(x.T @ x) @ x.T
        d = np.diff(np.eye(9), axis=0)
        form = m @ d.T @ d @ m - 180 / 184 * m
        weights = np.linalg.eigvalsh(form)
        z = np.random.default_rng(77).chisquare(1, size=(400_000, 9))
        chance = np.mean(z @ weights <= 0)
        self.assertAlmostEqual(chance, 0.009, delta=0.0006)
        self.assertAlmostEqual(note.small_statistic(180 / 184), chance, delta=0.0008)
        self.says("probability of just {:.1f}%", 100 * chance)

    def test_cochrane_orcutt(self):
        rows = re.findall(r"^\| \$[xy]_t-0.5[xy]_\{t-1\}\$ \| (.*) \|$", NOTE, re.MULTILINE)
        x = [float(v) for v in rows[0].split("|")]
        y = [float(v) for v in rows[1].split("|")]
        self.assertEqual(x, [T[i] - T[i - 1] / 2 for i in range(1, 9)])
        self.assertEqual(y, [DEPTH[i] - DEPTH[i - 1] / 2 for i in range(1, 9)])
        line = stats.linregress(x, y)
        sxx = np.var(x) * 8
        self.says(
            "${:.2f}/{:.1f}={:.2f}$ with the standard error {:.2f}",
            line.slope * sxx,
            sxx,
            line.slope,
            line.stderr,
        )
        self.says(
            "intercept is {:.2f}, so $\\hat\\beta_0={:.2f}/0.5={:.1f}$",
            line.intercept,
            line.intercept,
            line.intercept / 0.5,
        )
        self.says("t statistic is {:.2f}", line.slope / line.stderr)
        again = sm.GLSAR(np.array(DEPTH, float), sm.add_constant(T), rho=[0.5]).fit()
        np.testing.assert_allclose(again.params, [line.intercept / 0.5, line.slope])
        ours = note.quasi_difference_fit(T, np.array(DEPTH, float), 0.5, first=False)
        self.assertAlmostEqual(ours[1][1], line.stderr)

    def test_generalized_least_squares(self):
        gaps = np.abs(np.subtract.outer(T, T))
        gls = sm.GLS(DEPTH, sm.add_constant(T), sigma=0.5**gaps).fit()
        self.says(
            "slope is {:.2f} with a standard error of {:.2f}, and $p={:.2f}$",
            gls.params[1],
            gls.bse[1],
            gls.pvalues[1],
        )
        coef, se = note.quasi_difference_fit(T, np.array(DEPTH, float), 0.5)
        np.testing.assert_allclose(coef, gls.params)
        np.testing.assert_allclose(se, gls.bse)
        low, high = gls.conf_int()[1]
        self.assertTrue(low < 0 and 3 < high)
        self.says("$\\sqrt{{1-\\phi^2}}={:.3f}$", math.sqrt(0.75))
        a, b = gls.params
        self.says("GLS line the first forecast is {:.1f}", a + 10 * b + 0.5 * (DEPTH[-1] - a - 9 * b))

    def test_newey_west(self):
        for lags in (1, 3):
            hac = self.fit.get_robustcov_results("HAC", maxlags=lags, use_correction=False)
            self.assertAlmostEqual(note.newey_west(T, self.fit.resid, lags), hac.bse[1])
        hac = self.fit.get_robustcov_results("HAC", maxlags=1, use_correction=False)
        self.says("gives {:.2f}, less than the usual {:.2f}", hac.bse[1], self.fit.bse[1])
        self.assertGreater(note.inflation(T, 0.5), 1)

    def test_forecast(self):
        self.says("=50+0.5\\cdot(-6)={:g}", 30 + 20 + 0.5 * -6)
        self.says("=52+0.25\\cdot(-6)={:g}", 30 + 22 + 0.25 * -6)


class Memory(Note):
    def test_factor(self):
        self.assertAlmostEqual(1.6 / 0.4, 4)
        x = np.arange(100) - 49.5
        cov = sm.tsa.ArmaProcess([1, -0.6], [1]).acovf(100) * (1 - 0.36)
        factor = sum(x[s] * x[t] * cov[abs(s - t)] for s in range(100) for t in range(100)) / (x @ x)
        self.says("gives {:.2f}, because", factor)
        self.assertAlmostEqual(note.inflation(np.arange(100), 0.6), factor)
        a, phi = 0.7, 0.8
        series = 1 + 2 * sum((a * phi) ** h for h in range(1, 200))
        self.assertAlmostEqual(series, (1 + a * phi) / (1 - a * phi))

    def simulate(self, phi, n, x, repeats=3000, seed=21):
        """False alarms of OLS, HAC with 4 lags and GLS: a loop with statsmodels fits on every series."""
        rng = np.random.default_rng(seed)
        shares = np.zeros(2)
        for _ in range(repeats):
            u = sm.tsa.arma_generate_sample([1, -phi], [1], n, distrvs=rng.standard_normal, burnin=100)
            pred = np.arange(n) if x == "trend" else rng.normal(size=n)
            fit = sm.OLS(u, sm.add_constant(pred)).fit()
            hac = fit.get_robustcov_results("HAC", maxlags=4, use_correction=False)
            shares += [fit.pvalues[1] < 0.05, hac.pvalues[1] < 0.05]
        return shares / repeats

    def test_false_alarms(self):
        usual, hac = self.simulate(0.6, 100, "trend")
        self.assertAlmostEqual(usual, 0.32, delta=0.025)
        self.assertAlmostEqual(hac, 0.16, delta=0.02)
        ours = note.false_alarms("trend", 0.6)
        self.says("does so in {:.0f}% of them", 100 * ours[0])
        self.says("from {:.0f}% to {:.0f}%", 100 * ours[0], 100 * ours[1])
        high = note.false_alarms("trend", 0.9)
        self.says("rises to {:.0f}%, HAC to {:.0f}% and GLS to {:.0f}%", *(100 * v for v in high))
        self.says(
            "gives {:.0f}% false alarms at $\\phi=0.8$ and {:.0f}% at",
            100 * note.false_alarms("trend", 0.8)[2],
            100 * high[2],
        )
        # Normal approximation: the true standard error is sqrt(3.78) times the usual one.
        self.assertAlmostEqual(2 * stats.norm.sf(1.96 / math.sqrt(3.78)), 0.32, delta=0.01)

    def test_white_noise_predictor(self):
        self.assertAlmostEqual(self.simulate(0.8, 100, "noise")[0], 0.05, delta=0.015)
        for phi in (0.3, 0.9):
            for share in note.false_alarms("noise", phi):
                self.assertAlmostEqual(share, 0.05, delta=0.03)

    def test_more_lags(self):
        self.says("with $L=12$ it is {:.0f}%", 100 * note.hac_false_alarms(0.6, 100, 12))
        self.assertAlmostEqual(note.hac_false_alarms(0.6, 500, 12, repeats=5000), 0.1, delta=0.012)

    def test_estimated_memory(self):
        self.says("it averages {:.2f}", note.mean_estimated_phi(0.9, 100))
        self.assertAlmostEqual(note.mean_estimated_phi(0.5, 9), 0, delta=0.05)

    def test_efficiency(self):
        """Exact variances with the known phi = 0.8."""
        cov = 0.8 ** np.abs(np.subtract.outer(np.arange(100), np.arange(100)))
        inverse = np.linalg.inv(cov)

        def ratio(x):
            x = sm.add_constant(x)
            bread = np.linalg.inv(x.T @ x)
            return np.linalg.inv(x.T @ inverse @ x)[1, 1] / (bread @ x.T @ cov @ x @ bread)[1, 1]

        self.says("is {:.0f}% of that", 100 * ratio(np.arange(100.0)))
        rng = np.random.default_rng(2)
        noise = np.mean([ratio(rng.normal(size=100)) for _ in range(300)])
        self.assertAlmostEqual(noise, 0.24, delta=0.02)


class Nile(Note):
    def setUp(self):
        data = sm.datasets.nile.load_pandas().data
        self.year, self.flow = data.year.to_numpy(), data.volume.to_numpy()

    def test_line_and_step(self):
        step = (self.year >= 1899).astype(float)
        line = sm.OLS(self.flow, sm.add_constant(self.year)).fit()
        jump = sm.OLS(self.flow, sm.add_constant(step)).fit()
        hac = line.get_robustcov_results("HAC", maxlags=4, use_correction=False)
        joint = sm.tsa.ARIMA(self.flow, exog=self.year - 1870, order=(1, 0, 0)).fit()
        self.says(
            "is {:.2f} by the usual formula, {:.2f} with HAC and {:.2f} with AR(1)",
            line.bse[1],
            hac.bse[1],
            joint.bse[1],
        )
        self.assertLess(max(line.pvalues[1], hac.pvalues[1], joint.pvalues[1]), 0.05)
        self.assertEqual({round(-line.params[1], 1), round(-joint.params[1], 1)}, {2.7})
        chance = acorr_ljungbox(joint.resid[1:], lags=[10]).lb_pvalue.iloc[0]
        self.says("($p={:.2f}$ for ten lags)", chance)
        before, after = self.flow[self.year < 1899].mean(), self.flow[self.year >= 1899].mean()
        self.says("average of {:.0f} to one of {:.0f}", before, after)
        self.says("{:.0f}% smaller than the line", 100 * (1 - jump.ssr / line.ssr))
        self.says("rises from {:.2f} to {:.2f}", durbin_watson(line.resid), durbin_watson(jump.resid))
        r = [np.sum(e[1:] * e[:-1]) / np.sum(e * e) for e in (line.resid, jump.resid)]
        self.says("falls from {:.2f} to {:.2f}", *r)


class Questions(Note):
    def test_monthly_mean(self):
        self.says("$3/\\sqrt{{30}}={:.2f}$", 3 / math.sqrt(30))
        cov = 0.8 ** np.abs(np.subtract.outer(np.arange(30), np.arange(30)))
        factor = cov.sum() / 30
        self.says("factor {:.2f} and a standard error of {:.2f}", factor, 3 * math.sqrt(cov.sum()) / 30)
        self.says("large, {:.1f} degrees", 3 * 3 / math.sqrt(30))
        self.assertEqual(round(30 / factor), 4)

    def test_every_second_year(self):
        self.says("$1.36/0.64={:.1f}$", 1.36 / 0.64)
        self.says("$\\sqrt{{2.1}}={:.2f}$ instead of 2", math.sqrt(1.36 / 0.64))
        self.says("worth {:.1f} independent ones", 50 / (1.36 / 0.64))

    def test_alternating_errors(self):
        self.assertAlmostEqual(1 - 3.4 / 2, -0.7)
        self.says("$0.3/1.7={:.2f}$", 0.3 / 1.7)
        self.says("only {:.2f} times", math.sqrt(0.3 / 1.7))

    def test_one_sided_transformation(self):
        y = [DEPTH[i] - DEPTH[i - 1] / 2 for i in range(1, 9)]
        slope = np.polyfit(T[1:], y, 1)[0]
        self.says("it is {:.2f} instead of {:.2f}", slope, 2 * slope)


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

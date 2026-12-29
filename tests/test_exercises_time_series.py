"""Recalculate the numbers in the solutions of exercises/time_series."""

import contextlib
import io
import re
import unittest
from fractions import Fraction as F
from itertools import pairwise, permutations, product
from math import comb, exp, log, sqrt

import numpy as np
from load import ROOT
from scipy import signal, stats
from statsmodels.datasets import nile
from statsmodels.tsa.arima_process import ArmaProcess
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.stattools import acf

FOLDER = ROOT / "exercises/time_series"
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


class Foundations(Case):
    def test_1_ball(self):
        heights = 0.64 ** np.arange(1, 200)
        self.near(1 + 2 * heights.sum(), 4.56, 2)
        falls = np.sqrt(2 * heights / 9.81)
        self.near(sqrt(2 / 9.81), 0.452, 3)
        self.near(sqrt(2 / 9.81) + 2 * falls.sum(), 4.06, 2)
        self.assertAlmostEqual(1 + 2 * 0.8 / 0.2, 9)

    def test_2_loan(self):
        def months(payment):
            debt, count = 200_000, 0
            while debt > 0:
                debt, count = 1.003 * debt - payment, count + 1
            return count

        self.assertEqual((months(1000), months(1000) - months(1100)), (306, 42))
        self.near(1000 / 0.003, 333_333, 0)
        self.near(1100 / 0.003, 366_667, 0)
        self.assertAlmostEqual(1100 / 0.003 / (1100 / 0.003 - 200_000), 2.2)
        self.near(log(2.5) / log(1.003), 305.9, 1)
        self.near(log(2.2) / log(1.003), 263.2, 1)
        self.near(42 / 306, 0.14, 2)

    def test_3_bakery(self):
        self.near(3007 / 2800 - 1, 0.074, 3)
        self.assertEqual((2800 / 28, 3007 / 31), (100, 97))
        self.near(3007 / 29, 103.7, 1)

    def test_4_wave(self):
        x = [2, 5]
        for _ in range(10):
            x.append(x[-1] - x[-2])
        self.assertEqual(x[:8], [2, 5, 3, -2, -5, -3, 2, 5])
        root = np.roots([1, -1, 1])[0]
        self.assertAlmostEqual(abs(root), 1)
        self.assertAlmostEqual(abs(np.degrees(np.angle(root))), 60)
        echo = [1, 1]
        while len(echo) < 60:
            echo.append(echo[-1] - echo[-2])
        self.assertEqual(echo[:6], [1, 1, 0, -1, -1, 0])
        self.assertEqual(sum(e * e for e in echo), 40)

    def test_5_gap(self):
        # covariance of a walk observed at hours 2, 4 and 8, conditioned on hour 8
        hours = np.array([2, 4, 8])
        cov = 0.25 * np.minimum.outer(hours, hours)
        guess = 20 + cov[:2, 2] / cov[2, 2] * 3
        left = np.diag(cov)[:2] - cov[:2, 2] ** 2 / cov[2, 2]
        np.testing.assert_allclose(guess, [20.75, 21.5])
        np.testing.assert_allclose(left, [0.375, 0.5])
        self.near(sqrt(left[0]), 0.61, 2)
        self.near(sqrt(left[1]), 0.71, 2)
        self.assertEqual((23 - 20) / 8, 0.375)

    def test_6_noise(self):
        nodes, weights = np.polynomial.hermite_e.hermegauss(12)
        weights = weights / weights.sum()
        even = (nodes**2 - 1) / sqrt(2)
        for value, wanted in ((even, 0), (even**2, 1), (nodes * even, 0), (nodes**4, 3)):
            self.assertAlmostEqual(weights @ value, wanted)
        self.near(-1 / sqrt(2), -0.71, 2)

    def test_7_nitrate(self):
        def needed(step):
            """Smallest n for which the exact variance of the mean is small enough."""
            n = 60
            while True:
                h = np.arange(1, n)
                bracket = 1 + 2 * np.sum((1 - h / n) * 0.6 ** (step * h))
                if 4 / n * bracket <= 0.25**2:
                    return n
                n += 1

        self.assertLessEqual(abs(needed(1) - 256), 4)  # the rule of thumb is for long records
        self.assertLessEqual(abs(needed(3) - 100), 1)
        self.assertAlmostEqual((2 / 0.25) ** 2 * 1.6 / 0.4, 256)
        self.near(0.6**3, 0.216, 3)
        self.near(1.216 / 0.784, 1.55, 2)
        self.near(64 * 1.216 / 0.784, 99.3, 1)
        self.assertEqual((256 * 80, 100 * 80, 99 * 3 + 1), (20_480, 8_000, 298))

    def test_8_urn(self):
        n = 7
        chance = {}
        for path in product((0, 1), repeat=n):
            p, red, balls = F(1), 1, 2
            for x in path:
                p *= F(red if x else balls - red, balls)
                red, balls = red + x, balls + 1
            chance[path] = p
        for i in range(n):
            self.assertEqual(sum(p for x, p in chance.items() if x[i]), F(1, 2))
            for j in range(i):
                both = sum(p for x, p in chance.items() if x[i] and x[j])
                self.assertEqual((both - F(1, 4)) / F(1, 4), F(1, 3))
        for k in range(n + 1):
            self.assertEqual(sum(p for x, p in chance.items() if sum(x) == k), F(1, n + 1))
        variance = sum(p * F(sum(x), n) ** 2 for x, p in chance.items()) - F(1, 4)
        self.assertEqual(variance, F(1, 12) + F(1, 6 * n))

    def test_9_shares(self):
        for t, loss in ((1, 0.40), (4, 0.31), (16, 0.16), (25, 0.11)):
            self.near(PHI(0, 0.05 * t, 0.2 * sqrt(t)), loss, 2)
        year, long = (stats.norm(0.05 * t, 0.2 * sqrt(t)).ppf(0.05) for t in (1, 16))
        self.near(year, -0.279, 3)
        self.near(long, -0.516, 3)
        self.near(1 - exp(year), 0.24, 2)
        self.near(1 - exp(long), 0.40, 2)

    def test_10_step(self):
        flow = nile.load_pandas().data["volume"].to_numpy()
        early, late = flow[:28], flow[28:]
        self.near(early.mean(), 1098, 0)
        self.near(late.mean(), 850, 0)
        within = (28 * early.var() + 72 * late.var()) / 100
        self.near(within, 15_975, 0)
        step = 0.28 * 0.72 * 248**2
        self.near(step, 12_399, 0)
        self.near(step / (step + 15_975), 0.44, 2)
        rho = acf(flow, nlags=5)
        self.near(rho[1], 0.50, 2)
        self.near(rho[5], 0.23, 2)
        self.near(0.5**5, 0.03, 2)


class DependenceAndIdentification(Case):
    def test_1_valley(self):
        c, noise = 20 * (1 - 0.6), 25 * (1 - 0.6**2)
        self.assertAlmostEqual(c, 8)
        self.assertAlmostEqual(noise, 16)
        low, high = stats.norm(c + 0.6 * 30, sqrt(noise)).interval(0.95)
        self.near(low, 18.2, 1)
        self.near(high, 33.8, 1)
        self.near(stats.norm.ppf(0.975) * 5, 9.8, 1)
        self.assertAlmostEqual(sqrt(1 - 0.6**2), 0.8)

    def test_2_canteen(self):
        x = np.array([100] * 5 + [30] * 2) - 80
        self.assertEqual((x.sum(), (x**2).mean()), (0, 1000))
        products = [int(x @ np.roll(x, h)) for h in range(1, 8)]
        self.assertEqual(products[:2], [2100, -2800])
        rho = np.array(products) / (x @ x)
        np.testing.assert_allclose(rho, [0.3, -0.4, -0.4, -0.4, -0.4, 0.3, 1])

    def test_3_stationary(self):
        t = np.radians(30 * np.arange(1, 40))
        only, both = np.outer(np.cos(t), np.cos(t)), np.cos(np.subtract.outer(t, t))
        full = only + np.outer(np.sin(t), np.sin(t))
        np.testing.assert_allclose(full, both, atol=1e-12)
        self.assertAlmostEqual(only[2, 2], 0)
        self.assertAlmostEqual(only[5, 5], 1)

    def test_4_bayes(self):
        self.near(95 / (95 + 66), 0.59, 2)
        self.near(34 / (34 + 5), 0.87, 2)
        table = (ROOT / "notes/time_series/stationarity.md").read_text()
        self.assertIn("| 0.9 | 34% |", table)
        self.assertIn("| 1 | 5% |", table)

    def test_5_impossible(self):
        self.near((0.5 - 0.81) / 0.19, -1.63, 2)

        def smallest(r2):
            return np.linalg.eigvalsh([[1, 0.9, r2], [0.9, 1, 0.9], [r2, 0.9, 1]])[0]

        self.assertLess(smallest(0.5), 0)
        self.assertLess(smallest(0.6199), 0)
        self.assertGreater(smallest(0.6201), 0)
        self.assertGreater(smallest(0.9999), 0)

    def test_6_total(self):
        def acovf(theta):
            return np.convolve([1, theta], [theta, 1])[1:]

        total = acovf(0.5) + acovf(-0.5)
        np.testing.assert_allclose(acovf(0.5), [1.25, 0.5])
        np.testing.assert_allclose(total, [2.5, 0])

    def test_7_errors(self):
        phi = 0.48 / 0.60
        share = 0.60 / phi
        self.assertAlmostEqual(phi, 0.8)
        self.assertAlmostEqual(share, 0.75)
        self.assertAlmostEqual(share * phi**3, 0.384)
        self.near(0.6**5, 0.08, 2)
        self.near(0.8**5, 0.33, 2)

    def test_8_averages(self):
        def correlation(days):
            walk = np.tril(np.ones((3 * days, 3 * days)))  # each price as a sum of steps
            means = walk.reshape(3, days, -1).mean(axis=1)
            first, second = np.diff(means, axis=0)
            return first @ second / (first @ first), first @ first

        rho, variance = correlation(2)
        self.assertAlmostEqual(rho, 1 / 6)
        self.assertAlmostEqual(variance, 1.5)
        self.near(correlation(21)[0], 0.249, 3)

    def test_9_echo(self):
        self.near(0.8**20, 0.012, 3)
        self.near(0.8**21, 0.009, 3)
        self.assertEqual(21 * 0.5, 10.5)
        self.assertTrue(9 < 1.25**10 < 10)
        voice = np.random.default_rng(1).normal(size=60)
        heard = voice[1:] + 1.25 * voice[:-1]
        guess = 1.0  # a wrong end
        for t in range(59, 0, -1):
            guess = (heard[t - 1] - guess) / 1.25
        self.assertLess(abs(guess - voice[0]), 1e-4)

    def test_10_changes(self):
        for phi in (0, 0.3, 0.7, 0.9):
            gamma = phi ** np.arange(3) if phi else np.array([1, 0, 0])
            cov = np.array([[gamma[abs(i - j)] for j in range(3)] for i in range(3)])
            d = np.array([[0, -1, 1], [-1, 1, 0]])
            both = d @ cov @ d.T
            self.assertAlmostEqual(both[0, 1] / both[0, 0], -(1 - phi) / 2)
        self.assertAlmostEqual(1 + 2 * -0.05, 0.9)

    def test_11_heads(self):
        model = ArmaProcess(ar=[1, 0, -0.6], ma=[1])
        np.testing.assert_allclose(model.acf(7), [1, 0, 0.6, 0, 0.36, 0, 0.216], atol=1e-9)
        np.testing.assert_allclose(model.pacf(5), [1, 0, 0.6, 0, 0], atol=1e-9)
        self.assertAlmostEqual(1 / model.acovf(1)[0], 0.64)


class ArimaAndSeasonality(Case):
    def test_1_inflation(self):
        self.near(106 / 100 - 1, 0.060, 3)
        self.near(107 / 104 - 1, 0.029, 3)
        x = np.zeros(14)
        x[[0, 1, 12, 13]] = 100, 104, 106, 107
        self.assertEqual((x[12:] - x[:2]).tolist(), [6, 3])
        self.assertEqual(np.diff(x[12:] - x[:2])[0], -3)

    def test_2_easter(self):
        self.near(128 / 100 - 1, 0.28, 2)
        self.near(104 / 130 - 1, -0.20, 2)
        self.assertEqual((100 + 130, 128 + 104), (230, 232))
        self.near(232 / 230 - 1, 0.009, 3)

    def test_3_strike(self):
        x = np.zeros(20)
        x[9] = -40  # year 3, second quarter
        parts = seasonal_decompose(x, period=4, model="additive")
        np.testing.assert_allclose(parts.trend[7:12], [-5, -10, -10, -10, -5])
        np.testing.assert_allclose(parts.seasonal[:4], [2.5, -7.5, 2.5, 2.5])
        self.assertEqual(np.isfinite(parts.trend).sum(), 16)

    def test_4_operators(self):
        mean, difference = np.ones(4) / 4, np.array([1, 0, 0, 0, -1])
        self.assertEqual((mean @ mean, difference @ difference), (0.25, 2))
        np.testing.assert_allclose(np.convolve([1, -1], 4 * mean), difference)

    def test_5_traces(self):
        self.near(2.8**2 / 2.0**2, 2, 1)
        self.near(0.62**2, 0.40, 1)
        roots = sorted(np.roots([0.42, 1, 0.42]))
        self.near(roots[1], -0.54, 2)
        self.near(roots[0], -1.84, 2)
        ma = np.convolve([1, -0.5], np.r_[1, np.zeros(11), -0.5])
        rho = ArmaProcess(ar=[1], ma=ma).acf(15)
        np.testing.assert_allclose(rho[[1, 11, 12, 13]], [-0.4, 0.16, -0.4, 0.16])
        self.assertAlmostEqual(np.abs(np.delete(rho, [0, 1, 11, 12, 13])).max(), 0)
        self.near(1.96 / 12, 0.16, 2)

    def test_6_futures(self):
        z = stats.norm.ppf(0.975)
        self.near(z * 3, 5.9, 1)
        self.near(z * 3 * sqrt(25), 29, 0)
        weights = np.cumsum(np.ones(25))
        self.assertEqual((weights**2).sum(), 5525)
        self.near(3 * sqrt(5525), 223, 0)
        self.near(z * 3 * sqrt(5525), 437, 0)
        self.assertEqual(130 + 25 * 4, 230)

    def test_7_surprise(self):
        for theta, big, wanted in ((-0.9, -0.2, (10, 90, 18)), (-0.2, -0.9, (80, 90, 88))):
            ma = np.convolve([1, theta], np.r_[1, np.zeros(11), big])
            ar = np.convolve([1, -1], np.r_[1, np.zeros(11), -1])
            psi = signal.lfilter(ma, ar, np.r_[1, np.zeros(13)])
            np.testing.assert_allclose(100 * psi[[1, 12, 13]], wanted)

    def test_8_december(self):
        self.near(sqrt(2 / 1.1), 1.35, 2)
        steps = np.tril(np.ones((11, 11)))  # value of each year as a sum of steps
        error = steps[10] - steps[:10].mean(axis=0)
        self.assertAlmostEqual(error @ error, 3.85)
        np.testing.assert_allclose(error[1:], np.arange(1, 11) / 10)
        self.near(sqrt(3.85), 1.96, 2)

    def test_9_slope(self):
        self.assertEqual((278 - 200) / 39, 2)
        se = 6 / sqrt(39)
        self.near(se, 0.96, 2)
        self.near(sqrt(360), 19.0, 1)
        self.near((10 * se) ** 2, 92, 0)
        self.near(sqrt(360 + (10 * se) ** 2), 21.3, 1)


class ModelingAndDiagnostics(Case):
    def test_1_packets(self):
        x = np.array([503, 497, 505, 498, 502, 495, 504, 496])
        self.assertEqual(np.median(x), 500)
        self.near(stats.spearmanr(x, np.arange(8))[0], -0.33, 2)
        signs = [s for s in product((0, 1), repeat=8) if sum(s) == 4]
        runs = [1 + sum(a != b for a, b in pairwise(s)) for s in signs]
        self.assertEqual((len(signs), runs.count(8), runs.count(2)), (70, 2, 2))
        self.near(2 / 70, 0.029, 3)
        self.near(4 / 70, 0.057, 3)
        steps = np.sign(np.diff(np.array(list(permutations(range(8)))), axis=1))
        self.assertEqual(len(steps), 40_320)
        self.assertEqual(np.all(steps[:, 1:] != steps[:, :-1], axis=1).sum(), 2770)
        self.near(2770 / 40_320, 0.069, 3)
        self.assertEqual((x[::2].mean(), x[1::2].mean()), (503.5, 496.5))

    def test_2_reservoir(self):
        self.near(1 - 6.9**2 / 40**2, 0.970, 3)
        self.near(1 - 7.0**2 / 40**2, 0.969, 3)
        self.near(1 - 6.9**2 / 7.0**2, 0.028, 3)
        self.near(1 - 6.9 / 7.0, 0.014, 3)

    def test_3_spike(self):
        q = 120 * 122 * 0.3**2 / 108
        self.near(q, 12.2, 1)
        self.near(stats.chi2(12).sf(11 + q), 0.026, 3)
        self.near(stats.chi2(24).sf(23 + q), 0.065, 3)
        self.near(stats.chi2(1).sf(q), 0.0005, 4)

    def test_4_outlier(self):
        self.near(-5.9 / 8.1, -0.73, 2)
        size = np.linalg.lstsq(np.array([[1.0], [-0.7]]), np.array([8.1, -5.9]), rcond=None)[0][0]
        self.near(size, 8.2, 1)

    def test_5_currencies(self):
        rng = np.random.default_rng(3)
        y = rng.normal(4.6, 0.3, 50)
        logs = -2 * stats.norm(4.6, 0.3).logpdf(y).sum()
        levels = -2 * stats.lognorm(0.3, scale=exp(4.6)).logpdf(np.exp(y)).sum()
        self.assertAlmostEqual(levels, logs + 2 * y.sum())
        self.assertAlmostEqual(-61 + 2 * 50 * 4.6, 399)
        self.assertEqual((412 - -61, 412 - 399), (473, 13))

    def test_6_price(self):
        n = 230
        self.near(sqrt(1 - exp(-2 / n)), 0.093, 3)
        self.near(sqrt(2 / n), 0.093, 3)
        self.near(sqrt(log(n) / n), 0.154, 3)
        self.near(1.96 / sqrt(n), 0.129, 3)
        self.near(2 * PHI(-sqrt(2)), 0.157, 3)
        self.near(20 * 2 * PHI(-sqrt(2)), 3, 0)

    def test_7_intervals(self):
        restless = sqrt(2 - 0.5**2)
        self.near(restless, 1.32, 2)
        self.near(1.96 / 0.5, 3.92, 2)
        self.near(1.96 / restless, 1.48, 2)
        calm, wild = (1 - 2 * PHI(-1.96 / s) for s in (0.5, restless))
        self.near(calm, 0.9999, 4)
        self.near(wild, 0.86, 2)
        self.near((calm + wild) / 2, 0.93, 2)

    def test_8_search(self):
        self.run_code("modeling_and_diagnostics")
        self.near(1 - 0.95**12, 0.46, 2)

    def test_9_last(self):
        z = 0.9 * sqrt(8)
        self.near(1 / sqrt(8), 0.354, 3)
        self.near(z, 2.55, 2)
        self.near(2 * PHI(-z), 0.011, 3)
        self.near(1 - (1 - 2 * PHI(-z)) ** 15, 0.15, 2)
        self.assertEqual(120 / 8, 15)


class ForecastingAndEvaluation(Case):
    def test_1_orders(self):
        for alpha, days, spread, tomorrow in ((0.2, 14, 1.7, 5.3), (0.5, 5, 2.9, 5.8)):
            level, count = 100.0, 0
            while abs(120 - level) >= 1:
                level, count = level + alpha * (120 - level), count + 1
            self.assertEqual(count, days)
            weights = alpha * (1 - alpha) ** np.arange(200)
            self.assertAlmostEqual(weights @ weights, alpha / (2 - alpha))
            self.near(5 * sqrt(weights @ weights), spread, 1)
            self.near(5 * sqrt(1 + weights @ weights), tomorrow, 1)

    def test_2_part(self):
        demand = np.array([0, 0, 0, 5, 0, 0, 0, 0, 10, 0])
        self.assertEqual((demand.mean(), np.median(demand)), (1.5, 0))
        for guess, mae, rmse in ((0, 1.5, 3.54), (1.5, 2.4, 3.20)):
            self.assertAlmostEqual(np.abs(demand - guess).mean(), mae)
            self.near(sqrt(((demand - guess) ** 2).mean()), rmse, 2)

    def test_3_loaves(self):
        demand = stats.norm(200, 30)
        self.assertAlmostEqual(1.4 / 2.0, 0.7)
        self.near(stats.norm.ppf(0.7), 0.524, 3)
        self.near(demand.ppf(0.7), 216, 0)
        x = np.linspace(-100, 500, 60_001)
        density = demand.pdf(x) * (x[1] - x[0])

        def cost(q):
            return density @ np.where(x > q, 1.4 * (x - q), 0.6 * (q - x))

        self.near(cost(200), 23.9, 1)
        self.near(cost(demand.ppf(0.7)), 20.9, 1)
        self.near(2 * 30 * stats.norm.pdf(0), 23.9, 1)
        self.near(cost(200) - cost(216), 3.1, 1)
        self.near(365 * (cost(200) - cost(216)), 1100, -2)
        self.assertEqual(min(range(190, 240), key=cost), 216)

    def test_5_revisions(self):
        self.assertTrue(np.all(np.diff([100, 104, 107, 111, 113]) > 0))
        phi, x, w = 0.8, 5.0, 1.3
        for steps in (2, 5):
            revision = phi ** (steps - 1) * (phi * x + w) - phi**steps * x
            self.assertAlmostEqual(revision, phi ** (steps - 1) * w)

    def test_6_intervals(self):
        self.near(stats.binom(20, 0.95).cdf(17), 0.075, 3)
        self.near(stats.binom(20, 0.85).sf(17), 0.40, 2)
        for coverage, misses, sd in ((0.95, 10, 3), (0.85, 30, 5)):
            self.assertAlmostEqual(200 * (1 - coverage), misses)
            self.near(stats.binom(200, coverage).std(), sd, 0)

    def test_7_partner(self):
        def sd(a, rho):
            return sqrt(9 * (1 - a) ** 2 + 16 * a**2 + 2 * a * (1 - a) * 12 * rho)

        self.assertAlmostEqual(sd(0.5, 0), 2.5)
        self.near(sd(0.5, 0.5), 3.04, 2)
        self.assertLess(sd(1e-4, 0.749), 3)
        self.assertGreater(sd(1e-4, 0.751), 3)

    def test_8_break(self):
        def mse(j, jump, m=4):
            return (j * jump / (m + j)) ** 2 + 1 / (m + j)

        for jump, row in ((2, (0.25, 1.13, 2.82)), (0.5, (0.25, 0.19, 0.22))):
            for j, printed in zip((0, 4, 20), row, strict=True):
                self.near(mse(j, jump), printed, 2)
        self.near(sqrt(1 + 1 / 4), 1.12, 2)
        for m in (4, 9):
            limit = sqrt(1 + 1 / m)
            self.assertAlmostEqual(mse(1, limit, m), mse(0, limit, m))


class DynamicRegression(Case):
    def test_1_electricity(self):
        last = 278 - (300 - 8 * 5)
        self.assertEqual(last, 18)
        self.assertAlmostEqual(300 - 8 * 2 + 0.6 * last, 294.8)
        self.near(sqrt(10**2 + (8 * 1.5) ** 2), 15.6, 1)
        self.near(144 / 244, 0.59, 2)

    def test_2_promotion(self):
        self.assertEqual((30 - 12 - 10, 12 + 10), (8, 22))
        promo = np.zeros(52)
        promo[25] = 1
        sales = np.convolve(promo, [30, -12, -10])[:52]
        alone = np.polyfit(promo, sales, 1)[0]
        self.assertTrue(30 < alone < 31)

    def test_3_desk(self):
        self.assertEqual([lag - delay for lag, delay in ((3, 1), (2, 2), (0, -6))], [2, 0, 6])

    def test_4_programs(self):
        step = signal.lfilter([2], [1, -0.8], np.ones(200))
        np.testing.assert_allclose(step[:3], [2, 3.6, 4.88])
        self.assertAlmostEqual(step[-1], 10)
        # program A without u: the same filter with the extra term -1.6
        np.testing.assert_allclose(signal.lfilter([2, -1.6], [1, -0.8], np.ones(50)), 2)

    def test_5_law(self):
        t = np.arange(1, 25)
        accidents = 100 - 2 * t
        self.assertEqual(accidents[0], 98)
        self.assertEqual((accidents[:12].mean(), accidents[12:].mean()), (87, 63))
        columns = np.column_stack([np.ones(24), t, t > 12])
        fit = np.linalg.lstsq(columns, accidents, rcond=None)[0]
        np.testing.assert_allclose(fit, [100, -2, 0], atol=1e-9)

    def test_6_heating(self):
        outside = np.array([-5, 0, 5, 10])
        heating = 20 - outside
        self.assertEqual(heating.tolist(), [25, 20, 15, 10])
        self.assertAlmostEqual(np.polyfit(heating, outside + heating, 1)[0], 0)
        self.assertAlmostEqual(np.corrcoef(heating, outside)[0, 1], -1)

    def test_7_middle(self):
        sigma = 0.5 ** np.abs(np.subtract.outer(np.arange(3), np.arange(3)))
        solved = np.linalg.solve(sigma, np.ones(3))
        np.testing.assert_allclose(solved / solved.sum(), [0.4, 0.2, 0.4])
        self.assertAlmostEqual(1 / solved.sum(), 0.6)
        self.near(sigma.sum() / 9, 0.611, 3)
        self.near(sqrt(sigma.sum() / 9), 0.78, 2)
        self.near(sqrt(1 / 3), 0.58, 2)
        long = 0.5 ** np.abs(np.subtract.outer(np.arange(9), np.arange(9)))
        weights = np.linalg.solve(long, np.ones(9))
        np.testing.assert_allclose(weights[1:-1] / weights[0], 0.5)

    def test_8_price(self):
        weeks = np.arange(40)
        cov = 100 * 0.7 ** np.abs(np.subtract.outer(weeks, weeks))
        usual = 100 / 20 + 100 / 20
        self.near(sqrt(usual), 3.16, 2)
        for price, factor, digits, se in ((weeks >= 20, 4.5, 1, 6.7), (weeks % 2 == 1, 0.19, 2, 1.4)):
            c = np.where(price, 1 / 20, -1 / 20)
            self.near(c @ cov @ c / usual, factor, digits)
            self.near(sqrt(c @ cov @ c), se, 1)
            signs = np.where(price, 1, -1)
            r = [signs[h:] @ signs[: 40 - h] / 40 for h in range(1, 20)]
            pattern = [
                1 - 3 * h / 40 if price[39] == price[38] else (-1) ** h * (1 - h / 40) for h in range(1, 20)
            ]
            np.testing.assert_allclose(r, pattern)
        self.near(0.7 / 0.3, 2.33, 2)
        self.near(0.7 / 0.3**2, 7.78, 2)
        self.near(-0.7 / 1.7, -0.412, 3)
        self.near(-0.7 / 1.7**2, -0.242, 3)


class Multivariate(Case):
    def test_1_shops(self):
        a, c = np.array([[0.5, 0.2], [0.3, 0.4]]), np.array([8, 12])
        np.testing.assert_allclose(np.linalg.solve(np.eye(2) - a, c), [30, 35])
        np.testing.assert_allclose(sorted(np.linalg.eigvals(a)), [0.2, 0.7])
        first = c + a @ [40, 35]
        np.testing.assert_allclose(first, [35, 38])
        np.testing.assert_allclose(c + a @ first, [33.1, 37.7])

    def test_2_snow(self):
        a = np.array([[0, 0, 0], [0.8, 0.5, 0], [0, 0.5, 0.6]])  # snow, lake, stream
        self.assertEqual(a[2, 0], 0)
        self.assertAlmostEqual((a @ a)[2, 0], 0.4)
        self.assertAlmostEqual((a @ a)[2, 1], 0.6 * 0.5 + 0.5 * 0.5)

    def test_3_foxes(self):
        a = np.array([[0.8, -0.4], [0.4, 0.8]])
        path = [np.array([10.0, 0.0])]
        for _ in range(6):
            path.append(a @ path[-1])
        printed = [[8, 4], [4.8, 6.4], [1.28, 7.04], [-1.79, 6.14]]
        np.testing.assert_allclose(path[1:5], printed, atol=0.0051)
        self.assertEqual(np.argmax(np.array(path)[:, 1]), 3)
        root = np.linalg.eigvals(a)[0]
        self.near(abs(root), 0.894, 3)
        self.near(1 - abs(root), 0.11, 2)
        angle = abs(np.degrees(np.angle(root)))
        self.near(angle, 26.6, 1)
        self.near(360 / angle, 13.6, 1)

    def test_4_leader(self):
        def settle(prices, react_a, react_b, days=300):
            path = [np.array(prices, dtype=float)]
            for _ in range(days):
                gap = path[-1][0] - path[-1][1]
                path.append(path[-1] + np.array([-react_a, react_b]) * gap)
            return np.array(path)

        up = settle([108, 100], 0, 0.25)
        np.testing.assert_allclose(up[1:3, 1], [102, 103.5])
        np.testing.assert_allclose(up[-1], [108, 108])
        np.testing.assert_allclose(settle([100, 108], 0, 0.25)[-1], [100, 100])
        self.near(log(0.5) / log(0.75), 2.4, 1)
        np.testing.assert_allclose(settle([109, 100], 0.2, 0.1)[-1], [103, 103])
        np.testing.assert_allclose(settle([100, 109], 0.2, 0.1)[-1], [106, 106])

    def test_5_walks(self):
        towns = np.array([[1, -1, 0], [0, 1, -1], [1, 0, -1]])
        self.assertEqual(np.linalg.matrix_rank(towns), 2)
        self.assertEqual(np.linalg.matrix_rank(np.array([[1, 1, -1]])), 1)

    def test_6_credit(self):
        sigma = np.array([[1, 0.5], [0.5, 1]])
        x_first = np.linalg.cholesky(sigma)
        np.testing.assert_allclose(x_first[1] ** 2, [0.25, 0.75])
        y_first = np.linalg.cholesky(sigma[::-1, ::-1])
        np.testing.assert_allclose(y_first[0] ** 2, [1, 0])  # the surprise of y is its own

    def test_7_pairs(self):
        self.assertEqual(stats.binom(45, 0.05).mean(), 2.25)
        self.near(0.05 / 45, 0.001, 3)

    def test_8_filled(self):
        w = np.random.default_rng(5).normal(size=(200_000, 3))
        y, x = w.ravel(), np.repeat(w.mean(axis=1), 3)
        self.assertLess(abs(np.corrcoef(x[:-1], y[1:])[0, 1] ** 2 - 4 / 27), 0.004)
        self.assertLess(abs(np.corrcoef(y[:-1], y[1:])[0, 1]), 0.005)
        self.assertEqual(F(2, 9) ** 2 / F(1, 3), F(4, 27))
        self.near(4 / 27, 0.15, 2)


def update(level, variance, y, r):
    """One step of the scalar filter: combine a prediction with a measurement."""
    gain = variance / (variance + r)
    return level + gain * (y - level), (1 - gain) * variance, gain


def balance(q, r):
    """Variances before and after the update in the long run, by iteration."""
    before = 1.0
    for _ in range(5_000):
        before = update(0, before, 0, r)[1] + q
    return before, update(0, before, 0, r)[1]


class StateSpace(Case):
    def test_1_ship(self):
        place, variance = 50.0, 0.5**2
        for _ in range(3):
            place, variance = place + 20, variance + 1
        self.assertEqual((place, variance), (110, 3.25))
        after, left, gain = update(place, variance, 107, 4)
        self.near(gain, 0.448, 3)
        self.near(after, 108.7, 1)
        self.near(left, 1.79, 2)
        self.near(sqrt(left), 1.34, 2)
        self.near(sqrt(variance), 1.80, 2)
        self.near(1 - sqrt(left / variance), 0.26, 2)

    def test_2_likelihood(self):
        e = np.array([1, -2, 3, -1])
        self.assertEqual(e @ e, 15)

        def total(f):
            return np.sum(np.log(f) + e**2 / f)

        for f, first, second, printed in ((1, 0, 15, 15.0), (4, 5.5, 3.75, 9.3), (25, 12.9, 0.6, 13.5)):
            self.near(4 * log(f), first, 1)
            self.assertAlmostEqual(15 / f, second)
            self.near(total(f), printed, 1)
        grid = np.linspace(1, 10, 9_001)
        self.assertAlmostEqual(grid[np.argmin([total(f) for f in grid])], 3.75)

    def test_3_changes(self):
        r = 1.2
        q = 3.0 - 2 * r
        self.assertAlmostEqual(q, 0.6)
        before, _ = balance(q, r)
        self.assertAlmostEqual(before, 1.2)
        self.assertAlmostEqual(before / (before + r), 0.5)
        # change = w_t + v_t - v_(t-1), written with the shocks (w1, w2, v0, v1, v2)
        a, b = np.array([1, 0, -1, 1, 0]), np.array([0, 1, 0, -1, 1])
        cov = np.diag([q, q, r, r, r])
        self.assertAlmostEqual(a @ cov @ a, 3.0)
        self.assertAlmostEqual(a @ cov @ b, -1.2)

    def test_4_alpha(self):
        for gain, ratio, step in ((0.2, 0.05, 0.22), (0.8, 3.2, 1.8)):
            self.assertAlmostEqual(gain**2 / (1 - gain), ratio)
            self.near(sqrt(ratio), step, 2 if step < 1 else 1)
            before, _ = balance(ratio, 1)
            self.assertAlmostEqual(before / (before + 1), gain)

    def test_5_asleep(self):
        values = np.r_[np.full(100, 50.0), np.full(20, 60.0)]
        level, variance, errors = values[0], 1.0, []
        for y in values[1:]:
            errors.append(y - level)
            level, variance, gain = update(level, variance, y, 1)
        self.near(level, 51.7, 1)
        self.near(sqrt(variance), 0.09, 2)
        self.near(60 - level, 8.3, 1)
        self.assertGreater((60 - level) / sqrt(variance), 90)
        self.assertLess(gain, 0.01)
        self.assertTrue(8 < min(errors[99:]) and max(errors[99:]) <= 10 and len(errors[99:]) == 20)
        self.near(10 * 0.8**20, 0.1, 1)

    def test_6_tank(self):
        move, see = np.array([[1, 1], [0, 1]]), np.array([1, 0])
        p = move @ np.eye(2) @ move.T
        np.testing.assert_allclose(p, [[2, 1], [1, 1]])
        gain = p @ see / (see @ p @ see + 2)
        np.testing.assert_allclose(gain, [0.5, 0.25])
        np.testing.assert_allclose(np.array([10, 1]) + gain * (13 - 10), [11.5, 1.75])
        self.assertAlmostEqual((p - np.outer(gain, see @ p))[1, 1], 0.75)

    def test_7_gauges(self):
        before, after = balance(1, 4)
        self.near(before, 2.56, 2)
        self.near(after, 1.56, 2)
        before, after = balance(4, 1)
        self.near(before, 4.83, 2)
        self.near(after, 0.83, 2)
        self.near(after + 1.5, 2.33, 2)
        self.assertLess(abs(balance(0.01, 4)[1] - 0.195), 0.0015)
        self.assertLess(abs(balance(0.04, 1)[1] + 0.015 - 0.195), 0.0015)

    def test_8_locked(self):
        before, _ = balance(0.5, 1)
        self.assertAlmostEqual(before, 1)
        self.near(3 * sqrt(2), 4.2, 1)
        skipped = 0
        while 20 > 3 * sqrt(before + 1):
            before, skipped = before + 0.5, skipped + 1
        self.assertEqual(skipped, 85)
        self.near(((20 / 3) ** 2 - 2) / 0.5, 84.9, 1)


class FrequencyAndVolatility(Case):
    def test_1_record(self):
        self.assertEqual((30 * 24, 720 / 24, 28 * 24, 672 / 168, 672 / 24), (720, 30, 672, 4, 28))
        self.near(720 / 168, 4.29, 2)
        hours = np.arange(672)
        busy = (hours // 24 % 7 < 5) * (1 + np.sin(2 * np.pi * hours / 24))
        power = np.abs(np.fft.rfft(busy - busy.mean())) ** 2
        self.assertTrue(set(np.flatnonzero(power > 1e-6 * power.max())) >= {4, 24, 28, 32})

    def test_2_wheel(self):
        frames = np.arange(48) / 24
        for turns, seen in ((1.9, -0.1), (2.0, 0.0), (2.1, 0.1)):
            spokes = np.exp(2j * np.pi * 12 * turns * frames)
            np.testing.assert_allclose(spokes, np.exp(2j * np.pi * 12 * seen * frames), atol=1e-9)
        self.assertAlmostEqual(12 * 1.9 - 24, -1.2)

    def test_3_line(self):
        x = np.arange(8) - 3.5
        power = np.abs(np.fft.rfft(x)) ** 2 / 8 * np.array([1, 2, 2, 2, 1])
        self.assertEqual(x @ x, 42)
        for k, printed in ((1, 27.3), (2, 8), (3, 4.7), (4, 2)):
            self.near(power[k], printed, 1)
        self.near(power[1] / 42, 0.65, 2)
        t = np.arange(8)
        self.assertAlmostEqual(x @ np.cos(np.pi * t) / 8, -0.5)
        self.assertAlmostEqual(x @ np.cos(np.pi * t / 2) / 4, -1)
        self.assertAlmostEqual(x @ np.sin(np.pi * t / 2) / 4, -1)

    def test_4_peak(self):
        self.near(exp(-5), 0.0067, 4)
        self.near(1 - (1 - exp(-5)) ** 50, 0.29, 2)
        self.near(-log(1 - 0.95 ** (1 / 50)), 6.9, 1)
        self.assertAlmostEqual(stats.chi2(2).sf(2 * 5), exp(-5))

    def test_5_smoother(self):
        x = np.array([5, 3, 5, 3, 5, 3, 5])
        plain = np.convolve(x, np.ones(3) / 3, "valid")
        self.near(plain[0], 4.33, 2)
        self.near(plain[1], 3.67, 2)
        np.testing.assert_allclose(np.convolve(x, [0.25, 0.5, 0.25], "valid"), 4)
        t = np.arange(30)
        for f in (0.01, 0.2, 1 / 3, 0.45, 0.5):
            wave = np.cos(2 * np.pi * f * t)
            for weights, factor in (
                (np.ones(3) / 3, (1 + 2 * np.cos(2 * np.pi * f)) / 3),
                ([0.25, 0.5, 0.25], (1 + np.cos(2 * np.pi * f)) / 2),
            ):
                out = np.convolve(wave, weights, "valid")
                np.testing.assert_allclose(out, factor * wave[1:-1], atol=1e-12)

    def test_6_funds(self):
        self.near(100 * 1.01**10, 110.5, 1)
        self.near(100 * (1.21 * 0.81) ** 5, 90.4, 1)
        self.near(sqrt(1.21 * 0.81) - 1, -0.01, 3)
        self.near(log(1.21), 0.191, 3)
        self.near(log(0.81), -0.211, 3)
        self.near((log(1.21) + log(0.81)) / 2, -0.010, 3)
        self.near((0.21**2 + 0.19**2) / 2, 0.04, 3)

    def test_7_weather(self):
        variance = 0.9 * 1 + 0.1 * 9
        self.near(sqrt(variance), 1.34, 2)
        self.near(3 * (0.9 + 0.1 * 81) / variance**2, 8.3, 1)
        limit = 4 * sqrt(variance)
        self.near(limit, 5.37, 2)
        self.near(limit / 3, 1.79, 2)
        self.near(2 * PHI(-limit / 3), 0.074, 3)
        share = 0.9 * 2 * PHI(-limit) + 0.1 * 2 * PHI(-limit / 3)
        self.near(share, 0.0074, 4)
        self.near(2500 * share, 18, 0)
        self.near(2 * PHI(-4), 0.000063, 6)
        self.near(2500 * 2 * PHI(-4), 0.16, 2)

    def test_8_limits(self):
        self.near(stats.binom(250, 0.01).sf(4), 0.11, 2)
        self.near(1 - comb(246, 5) / comb(250, 5), 0.08, 2)

    def test_9_news(self):
        def after(shock):
            return 0.05 + 0.05 * shock**2 + 0.10 * shock**2 * (shock < 0) + 0.85

        self.assertAlmostEqual(after(3), 1.35)
        self.assertAlmostEqual(after(-3), 2.25)
        self.near(sqrt(1.35), 1.16, 2)
        self.assertEqual(sqrt(2.25), 1.5)
        rng = np.random.default_rng(6)
        h, r = np.ones(4000), np.empty((300, 4000))  # 4,000 series, 300 days
        for day in r:
            day[:] = np.sqrt(h) * rng.normal(size=4000)
            h = 0.05 + (0.05 + 0.10 * (day < 0)) * day**2 + 0.85 * h
        self.assertLess(abs((r[100:] ** 2).mean() - 0.05 / (1 - 0.95)), 0.05)
        self.assertLess(np.corrcoef(r[100:-1].ravel(), r[101:].ravel() ** 2)[0, 1], -0.03)


if __name__ == "__main__":
    unittest.main()

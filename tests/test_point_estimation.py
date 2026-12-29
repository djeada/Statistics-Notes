"""Recompute the numbers quoted in notes/estimation/point_estimation.md."""

import contextlib
import io
import math
import re
import unittest
from fractions import Fraction
from itertools import product
from statistics import mean, median

import numpy as np
from load import ROOT, load
from scipy import integrate, optimize, stats

note = load("estimation/point_estimation")
TEXT = (ROOT / "notes/estimation/point_estimation.md").read_text()
DAYS = [3, 11, 1, 6, 4]


def average(function, n, rate=1.0):
    """E[function(Y)] for the total Y of n exponential intervals, by numerical integration."""
    law = stats.gamma(n, scale=1 / rate)
    return integrate.quad(lambda y: function(y) * law.pdf(y), 0, np.inf)[0]


class Pump(unittest.TestCase):
    def test_data(self):
        printed = [int(x) for x in re.search(r"```text\n([\d ]+)\n```", TEXT).group(1).split()]
        self.assertEqual(printed, DAYS)
        self.assertEqual(list(note.DAYS), DAYS)
        self.assertEqual((sum(DAYS), mean(DAYS), median(DAYS)), (25, 5, 4))
        self.assertEqual([c / 25 for c in (5, 4, 3)], [0.2, 0.16, 0.12])

    def test_table_of_estimators(self):
        rows = re.findall(
            r"^\| \$(\d)/Y\$ \| (.*?) \| \$(.*?)\\lambda\^2\$ \| \$(.*?)\\lambda\^2\$ \|$", TEXT, re.MULTILINE
        )
        self.assertEqual([row[0] for row in rows], ["5", "4", "3"])
        for c, bias, variance, mse in rows:
            c, printed_bias = int(c), 0.0 if bias == "0" else float(bias.replace("\\lambda", "").strip("$"))
            center = average(lambda y, c=c: c / y, 5)
            spread = average(lambda y, c=c, m=center: (c / y - m) ** 2, 5)
            error = average(lambda y, c=c: (c / y - 1) ** 2, 5)
            self.assertAlmostEqual(center - 1, printed_bias, places=6)
            self.assertAlmostEqual(spread, float(variance), delta=0.00051)
            self.assertAlmostEqual(error, float(mse), delta=0.00051)
            np.testing.assert_allclose(note.rate_errors(c, 5), (center - 1, spread, error), atol=1e-6)

    def test_simulated_estimators(self):
        totals = np.random.default_rng(1).exponential(5, size=(400_000, 5)).sum(axis=1)
        for c, center in ((5, 0.25), (4, 0.2), (3, 0.15)):
            self.assertAlmostEqual(np.mean(c / totals), center, delta=0.001)

    def test_variance_of_the_unbiased_rule(self):
        for n in (5, 12, 50):
            self.assertAlmostEqual(average(lambda y, n=n: ((n - 1) / y - 1) ** 2, n), 1 / (n - 2), places=6)

    def test_single_interval_has_no_average(self):
        # E[1/Y] over y > cut grows by log(10) with every further decade: it has no limit.
        parts = [integrate.quad(lambda y: math.exp(-y) / y, 10.0**-k, 1)[0] for k in (4, 5, 6)]
        np.testing.assert_allclose(np.diff(parts), math.log(10), rtol=1e-3)


class Shares(unittest.TestCase):
    def test_likelihood_at_the_edge(self):
        p = np.linspace(0, 1, 1001)
        for s, best in ((0, 0), (3, 0.3), (10, 1)):
            self.assertAlmostEqual(p[np.argmax(p**s * (1 - p) ** (10 - s))], best)

    def test_errors_by_listing(self):
        n = 10

        def errors(p):
            law = stats.binom(n, p).pmf(range(n + 1))
            s = np.arange(n + 1)
            return np.sum(law * (s / n - p) ** 2), np.sum(law * ((s + 2) / (n + 4) - p) ** 2)

        for p in (0.05, 0.3, 0.5):
            np.testing.assert_allclose(errors(p), note.mse_of_shares(p, n))
        raw, pulled = errors(0.5)
        self.assertAlmostEqual(pulled / raw, 0.5, delta=0.02)
        crossing = optimize.brentq(lambda p: errors(p)[0] - errors(p)[1], 0.01, 0.5)
        self.assertAlmostEqual(crossing, 0.19, delta=0.005)
        crossing = optimize.brentq(lambda p: errors(p)[0] - errors(p)[1], 0.5, 0.99)
        self.assertAlmostEqual(crossing, 0.81, delta=0.005)
        self.assertGreater(errors(0.05)[1], 3 * errors(0.05)[0])


class Variance(unittest.TestCase):
    def test_sums_of_squares(self):
        self.assertEqual([(x - 5) ** 2 for x in DAYS], [4, 36, 16, 1, 1])
        self.assertEqual(sum((x - 5) ** 2 for x in DAYS), 58)
        self.assertEqual(sum((x - 7) ** 2 for x in DAYS), 78)
        self.assertEqual(58 / 4, 14.5)

    def test_all_samples_exactly(self):
        office = [10, 15, 20, 25, 80]
        samples = list(product(office, repeat=3))
        self.assertEqual(len(samples), 125)
        total = sum(sum((x - Fraction(sum(s), 3)) ** 2 for x in s) for s in samples)
        self.assertEqual(total / 125 / 2, 650)
        self.assertAlmostEqual(float(total / 125 / 3), 433.3, delta=0.05)

    def test_normal_values(self):
        expected_s = stats.chi(4).mean() / 2
        self.assertAlmostEqual(1 - expected_s, 0.06, delta=0.005)
        x = np.random.default_rng(2).normal(size=(400_000, 5))
        squares = 5 * x.var(axis=1)
        self.assertAlmostEqual(np.mean(np.sqrt(squares / 4)), expected_s, delta=0.002)
        for divisor, printed in ((4, 0.5), (5, 0.36), (6, 0.33)):
            exact = stats.chi2(4).expect(lambda q, d=divisor: (q / d - 1) ** 2)
            self.assertAlmostEqual(exact, printed, delta=0.0051)
            self.assertAlmostEqual(np.mean((squares / divisor - 1) ** 2), exact, delta=0.01)

    def test_code_in_the_note(self):
        code, output = re.search(r"```python\n(.*?)```\s+```text\n(.*?)```", TEXT, re.DOTALL).groups()
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exec(code, {})  # noqa: S102
        self.assertEqual(printed.getvalue(), output)


class Recipes(unittest.TestCase):
    def test_moments(self):
        rate = 5 / 11.6
        self.assertAlmostEqual(np.var(DAYS), 11.6)
        self.assertAlmostEqual(rate, 0.43, delta=0.005)
        self.assertAlmostEqual(5 * rate, 2.16, delta=0.005)
        np.testing.assert_allclose(note.gamma_by_moments(DAYS), (5 * rate, rate))
        self.assertEqual(2 * mean([2, 3, 13]), 12)

    def test_likelihood(self):
        def likelihood(rate):
            return math.prod(rate * math.exp(-rate * x) for x in DAYS)

        best = optimize.minimize_scalar(lambda r: -likelihood(r), bounds=(0.01, 1), method="bounded").x
        self.assertAlmostEqual(best, 0.2, places=4)
        self.assertAlmostEqual(likelihood(0.2) / likelihood(0.1), 2.6, delta=0.05)
        self.assertAlmostEqual(likelihood(0.2) / likelihood(0.4), 4.6, delta=0.05)
        self.assertAlmostEqual(math.exp(-1.4), 0.25, delta=0.005)

    def test_gamma_likelihood(self):
        shape, _, scale = stats.gamma.fit(DAYS, floc=0)
        self.assertAlmostEqual(shape, 1.97, delta=0.005)
        self.assertAlmostEqual(1 / scale, 0.39, delta=0.005)
        np.testing.assert_allclose(note.gamma_by_likelihood(DAYS), (shape, 1 / scale), rtol=1e-3)


class Information(unittest.TestCase):
    def test_score_of_the_pump(self):
        # The score is n - Y for rate 1: mean 0, variance n, covariance 1 with the unbiased estimator.
        n = 5
        self.assertAlmostEqual(average(lambda y: n - y, n), 0, places=6)
        self.assertAlmostEqual(average(lambda y: (n - y) ** 2, n), n, places=5)
        self.assertAlmostEqual(average(lambda y: (n - y) * (n - 1) / y, n), 1, places=6)

    def test_score_of_a_proportion(self):
        n, p = 10, 0.3
        s = np.arange(n + 1)
        law = stats.binom(n, p).pmf(s)
        score = s / p - (n - s) / (1 - p)
        self.assertAlmostEqual(np.sum(law * score**2), n / (p * (1 - p)))

    def test_intervals(self):
        self.assertAlmostEqual(0.2 / math.sqrt(5), 0.089, delta=0.0005)
        self.assertAlmostEqual(0.2 - 1.96 * 0.0894, 0.02, delta=0.005)
        self.assertAlmostEqual(0.2 + 1.96 * 0.0894, 0.38, delta=0.005)
        low, high = stats.chi2(10).ppf([0.025, 0.975]) / 50
        self.assertAlmostEqual(low, 0.06, delta=0.0051)
        self.assertAlmostEqual(high, 0.41, delta=0.005)
        # Exact: the total is as short or as long as 25 days with probability 0.025 at the two limits.
        self.assertAlmostEqual(stats.gamma(5, scale=1 / low).cdf(25), 0.025, places=6)
        self.assertAlmostEqual(stats.gamma(5, scale=1 / high).sf(25), 0.025, places=6)

    def test_bus(self):
        waits = np.random.default_rng(3).uniform(0, 15, size=(400_000, 8))
        longest = waits.max(axis=1)
        for estimate, printed, exact in (
            (2 * waits.mean(axis=1), 3.1, 1 / 24),
            (longest, 2.2, 2 / 90),
            (9 / 8 * longest, 1.7, 1 / 80),
        ):
            self.assertAlmostEqual(15 * math.sqrt(exact), printed, delta=0.05)
            self.assertAlmostEqual(np.sqrt(np.mean((estimate - 15) ** 2)), 15 * math.sqrt(exact), delta=0.01)


class Questions(unittest.TestCase):
    def test_shrinking(self):
        for mu, printed in ((2, 0.80), (10, 4.64)):
            self.assertAlmostEqual(stats.norm(mu, 1).expect(lambda x, mu=mu: (0.8 * x - mu) ** 2), printed)

    def test_no_defects(self):
        limit = optimize.brentq(lambda p: (1 - p) ** 20 - 0.05, 0.01, 0.5)
        self.assertAlmostEqual(limit, 0.139, delta=0.0005)

    def test_mean_interval(self):
        # Information about mu = 1/lambda as the variance of the score, for mu = 5.
        score = average(lambda y: (-5 / 5 + y / 25) ** 2, 5, rate=0.2)
        self.assertAlmostEqual(score, 5 / 25, places=6)
        self.assertAlmostEqual(5 / math.sqrt(5), 2.2, delta=0.05)


if __name__ == "__main__":
    unittest.main()

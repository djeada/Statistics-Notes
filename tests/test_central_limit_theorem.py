"""Recompute the numbers quoted in notes/sampling_and_sampling_distributions/central_limit_theorem.md."""

import contextlib
import io
import math
import re
import unittest
from itertools import product
from statistics import NormalDist

import numpy as np
from load import ROOT, load
from scipy import integrate, stats

note = load("sampling_and_sampling_distributions/central_limit_theorem")
TEXT = (ROOT / "notes/sampling_and_sampling_distributions/central_limit_theorem.md").read_text()
PHI = NormalDist().cdf


def poisson_cdf(k, mean):
    """P(at most k events), summed term by term."""
    return math.fsum(math.exp(i * math.log(mean) - mean - math.lgamma(i + 1)) for i in range(k + 1))


def exact_tail(n, z):
    """P(Z_n > z) for exponential values: n calls take longer than t if fewer than n events occur by t."""
    t = n + z * math.sqrt(n)
    return poisson_cdf(n - 1, t) if t > 0 else 1.0


class HelpDesk(unittest.TestCase):
    def test_total(self):
        self.assertEqual((note.MEAN_CALL, note.CALLS, note.SHIFT), (6, 50, 360))
        sd = 6 * math.sqrt(50)
        self.assertAlmostEqual(sd, 42.4, delta=0.05)
        self.assertAlmostEqual(60 / sd, 1.414, delta=0.0005)
        self.assertAlmostEqual(1 - PHI(60 / sd), 0.079, delta=0.0005)
        self.assertAlmostEqual(poisson_cdf(49, 60), 0.084, delta=0.0005)

    def test_code_in_the_note(self):
        code, output = re.search(r"```python\n(.*?)```\s+```text\n(.*?)```", TEXT, re.DOTALL).groups()
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exec(code, {})  # noqa: S102
        self.assertEqual(printed.getvalue(), output)

    def test_table(self):
        rows = re.findall(
            r"^\| (\d+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|$", TEXT, re.MULTILINE
        )
        self.assertEqual([int(row[0]) for row in rows], [5, 20, 50, 100, 400])
        for n, skewness, middle, upper, lower in rows:
            n = int(n)
            z = NormalDist().inv_cdf(0.95)
            self.assertAlmostEqual(2 / math.sqrt(n), float(skewness), delta=0.0051)
            self.assertAlmostEqual(exact_tail(n, 0), float(middle), delta=0.00051)
            self.assertAlmostEqual(exact_tail(n, z), float(upper), delta=0.00051)
            self.assertAlmostEqual(1 - exact_tail(n, -z), float(lower), delta=0.00051)
            self.assertAlmostEqual(note.tail(n, z), exact_tail(n, z))
        self.assertAlmostEqual(0.5 - exact_tail(100, 0), 0.013, delta=0.0005)
        self.assertAlmostEqual(0.5 - exact_tail(400, 0), 0.007, delta=0.0005)

    def test_far_tail(self):
        self.assertAlmostEqual(1 - PHI(4), 0.00003, delta=0.000002)
        self.assertAlmostEqual(exact_tail(50, 4), 0.00026, delta=0.000005)
        self.assertAlmostEqual(exact_tail(50, 4) / (1 - PHI(4)), 8, delta=0.5)

    def test_berry_esseen(self):
        third = integrate.quad(lambda x: abs(x - 1) ** 3 * math.exp(-x), 0, 60, points=[1])[0]
        self.assertAlmostEqual(0.48 * third / math.sqrt(50), 0.16, delta=0.005)
        grid = np.linspace(-5, 5, 2001)
        error = max(abs(exact_tail(50, z) - (1 - PHI(z))) for z in grid)
        self.assertAlmostEqual(error, 0.019, delta=0.0005)
        self.assertAlmostEqual(note.largest_error(50), error, places=4)

    def test_very_skewed_population(self):
        self.assertAlmostEqual(stats.gamma(0.1).stats(moments="s"), 6.3, delta=0.05)
        # The total of 30 values is gamma with shape 3: mean 3, variance 3, integer shape again.
        limit = 3 - NormalDist().inv_cdf(0.95) * math.sqrt(3)
        self.assertAlmostEqual(1 - poisson_cdf(2, limit), 0.0005, delta=0.00005)
        self.assertAlmostEqual(note.tail(30, -1.644854, 0.1), poisson_cdf(2, limit), places=6)


class Moments(unittest.TestCase):
    def test_powers_of_sums(self):
        # A small skewed population, all samples of four: exact third and fourth moments of Z_n.
        w = np.array([0.0, 0.0, 1.0, 5.0])
        w = (w - w.mean()) / w.std()
        z = np.array([sum(s) / 2 for s in product(w, repeat=4)])
        self.assertAlmostEqual(np.mean(z**3), np.mean(w**3) / 2)
        self.assertAlmostEqual(np.mean(z**4), 3 + (np.mean(w**4) - 3) / 4)

    def test_normal_moments(self):
        self.assertAlmostEqual(stats.norm.moment(4), 3)
        self.assertAlmostEqual(stats.norm.moment(6), 15)
        self.assertAlmostEqual(stats.expon.stats(moments="s"), 2)


class Counts(unittest.TestCase):
    def test_three_dice(self):
        sums = [sum(s) for s in product(range(1, 7), repeat=3)]
        errors = [
            abs(np.mean([s <= k for s in sums]) - PHI((k + 0.5 - 10.5) / math.sqrt(35 / 4)))
            for k in range(3, 19)
        ]
        self.assertLess(max(errors), 0.01)
        values, probabilities = note.dice_sum(3)
        self.assertAlmostEqual(probabilities[values == 10][0], np.mean(np.array(sums) == 10))
        self.assertEqual(sum(a + b == 7 for a, b in product(range(1, 7), repeat=2)), 6)

    def test_rare_failures(self):
        self.assertAlmostEqual(0.99**30, 0.74, delta=0.005)
        self.assertAlmostEqual(PHI(-0.3 / math.sqrt(30 * 0.01 * 0.99)), 0.29, delta=0.005)

    def test_heads(self):
        exact = sum(math.comb(100, k) for k in range(45, 56)) / 2**100
        self.assertAlmostEqual(exact, 0.729, delta=0.0005)
        self.assertAlmostEqual(PHI(1) - PHI(-1), 0.683, delta=0.0005)
        self.assertAlmostEqual(PHI(1.1) - PHI(-1.1), 0.729, delta=0.0005)


class HeavyTails(unittest.TestCase):
    def test_cauchy_is_stable(self):
        # Density of the mean of two hits, by convolution, against the density of one hit.
        for x in (0.0, 1.0, 4.0):
            sum_density = integrate.quad(
                lambda y, s=2 * x: stats.cauchy.pdf(y) * stats.cauchy.pdf(s - y), -np.inf, np.inf
            )[0]
            self.assertAlmostEqual(2 * sum_density, stats.cauchy.pdf(x), places=6)
        for t in (0.5, 2.0):
            value = 2 * integrate.quad(stats.cauchy.pdf, 0, np.inf, weight="cos", wvar=t)[0]
            self.assertAlmostEqual(value, math.exp(-t), places=6)
        self.assertAlmostEqual(1 - 2 * math.atan(10) / math.pi, 0.063, delta=0.0005)

    def test_mean_of_many_hits(self):
        means = note.lamp(np.random.default_rng(8), (20_000, 500)).mean(axis=1)
        self.assertAlmostEqual(np.mean(np.abs(means) > 10), 0.063, delta=0.006)
        self.assertAlmostEqual(np.mean(np.abs(means) > 1), 0.5, delta=0.015)

    def test_infinite_variance(self):
        self.assertAlmostEqual(stats.pareto(1.5).mean(), 3)
        self.assertEqual(stats.pareto(1.5).var(), math.inf)
        rng = np.random.default_rng(9)

        def spread(n):
            means = [(rng.random((200, n)) ** (-1 / 1.5)).mean(axis=1) for _ in range(30)]
            return np.subtract(*np.percentile(means, [75, 25]))

        # Eight times the data only halve the error: 8**(1/3) = 2, while sqrt(8) = 2.83.
        self.assertAlmostEqual(spread(1000) / spread(8000), 2, delta=0.2)


class Questions(unittest.TestCase):
    def test_plants(self):
        for n, se, z, probability in ((16, 0.75, 1.33, 0.818), (64, 0.375, 2.67, 0.992)):
            law = NormalDist(15, 3 / math.sqrt(n))
            self.assertAlmostEqual(law.stdev, se)
            self.assertAlmostEqual(law.zscore(16), z, delta=0.005)
            self.assertAlmostEqual(law.cdf(16) - law.cdf(14), probability, delta=0.0005)

    def test_incomes(self):
        law = NormalDist(67_000, 3_800)
        self.assertAlmostEqual(law.zscore(70_000), 0.79, delta=0.005)
        self.assertAlmostEqual(1 - law.cdf(70_000), 0.21, delta=0.006)

    def test_shift(self):
        self.assertAlmostEqual(NormalDist(300, 6 * math.sqrt(50)).inv_cdf(0.95), 370, delta=0.5)
        self.assertAlmostEqual(poisson_cdf(49, 373 / 6), 0.05, delta=0.0006)

    def test_median_of_hits(self):
        self.assertAlmostEqual(math.pi / 200, 0.016, delta=0.0005)
        medians = np.median(note.lamp(np.random.default_rng(10), (4000, 1001)), axis=1)
        self.assertAlmostEqual(medians.std() * math.sqrt(1001), math.pi / 2, delta=0.08)


if __name__ == "__main__":
    unittest.main()

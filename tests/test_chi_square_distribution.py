"""Recompute the numbers quoted in notes/sampling_and_sampling_distributions/chi_square_distribution.md."""

import contextlib
import io
import math
import re
import unittest
from collections import Counter
from fractions import Fraction
from itertools import product

import numpy as np
from load import ROOT, load
from scipy import integrate, stats

note = load("sampling_and_sampling_distributions/chi_square_distribution")
TEXT = (ROOT / "notes/sampling_and_sampling_distributions/chi_square_distribution.md").read_text()


def density(q, k):
    """The density as it is printed in the note."""
    return q ** (k / 2 - 1) * math.exp(-q / 2) / (2 ** (k / 2) * math.gamma(k / 2))


def upper(x, k):
    """P(Q >= x) by integrating the printed density."""
    return integrate.quad(density, x, np.inf, args=(k,))[0]


def exact_die(rolls):
    """Exact distribution of the statistic, by listing the partitions of the rolls into six counts."""
    result = Counter()

    def fill(left, faces, largest, counts):
        if faces == 0:
            if left == 0:
                orders = math.factorial(6)
                for repeated in Counter(counts).values():
                    orders //= math.factorial(repeated)
                ways = math.factorial(rolls)
                for c in counts:
                    ways //= math.factorial(c)
                result[Fraction(6 * sum(c * c for c in counts), rolls) - rolls] += orders * ways
            return
        for c in range(min(left, largest), -1, -1):
            if c * faces < left:
                break
            fill(left - c, faces - 1, c, [*counts, c])

    fill(rolls, 6, rolls, [])
    return {value: Fraction(ways, 6**rolls) for value, ways in result.items()}


class Bags(unittest.TestCase):
    def test_data(self):
        printed = [int(x) for x in re.search(r"```text\n([\d ]+)\n```", TEXT).group(1).split()]
        self.assertEqual(printed, list(note.BAGS))
        self.assertEqual(sum(printed), 6 * 251)
        self.assertEqual([(x - 251) ** 2 for x in printed], [0, 9, 9, 16, 1, 25])
        self.assertAlmostEqual(math.sqrt(12), 3.5, delta=0.05)

    def test_probability_and_interval(self):
        self.assertAlmostEqual(upper(15, 5), 0.0104, delta=0.00005)
        self.assertAlmostEqual(upper(12.83, 5), 0.025, delta=0.0001)
        self.assertAlmostEqual(1 - upper(0.83, 5), 0.025, delta=0.0002)
        low, high = note.sd_interval(note.BAGS)
        self.assertAlmostEqual(low, 2.16, delta=0.005)
        self.assertAlmostEqual(high, 8.50, delta=0.005)
        self.assertAlmostEqual(low**2, 4.68, delta=0.005)
        self.assertAlmostEqual(high**2, 72.2, delta=0.05)
        self.assertAlmostEqual(math.sqrt(10), 3.2, delta=0.05)

    def test_rotation(self):
        first, second = (251 - 248) / math.sqrt(2), (251 + 248 - 2 * 254) / math.sqrt(6)
        self.assertAlmostEqual(first, 2.12, delta=0.005)
        self.assertAlmostEqual(second, -3.67, delta=0.005)
        self.assertAlmostEqual(first**2, 4.5)
        self.assertAlmostEqual(second**2, 13.5)
        np.testing.assert_allclose(note.new_directions([251, 248, 254]), [math.sqrt(3) * 251, first, second])
        self.assertAlmostEqual(np.sum(note.new_directions(note.BAGS)[1:] ** 2), 60)
        rows = np.array([note.new_directions(unit) for unit in np.eye(6)])
        np.testing.assert_allclose(rows @ rows.T, np.eye(6), atol=1e-12)

    def test_precision_of_the_variance(self):
        self.assertAlmostEqual(math.sqrt(2 / 5), 0.63, delta=0.005)

        def within(n):
            law = stats.chi2(n - 1)
            return law.cdf(1.1**2 * (n - 1)) - law.cdf(0.9**2 * (n - 1))

        needed = next(n for n in range(100, 300) if within(n) >= 0.95)
        self.assertAlmostEqual(needed, 190, delta=5)

    def test_code_in_the_note(self):
        code, output = re.search(r"```python\n(.*?)```\s+```text\n(.*?)```", TEXT, re.DOTALL).groups()
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exec(code, {})  # noqa: S102
        self.assertEqual(printed.getvalue(), output)


class Law(unittest.TestCase):
    def test_moments(self):
        for k in (3, 5, 10):
            self.assertAlmostEqual(upper(0, k), 1)
            for r, expected in ((1, k), (2, k * (k + 2)), (-1, 1 / (k - 2))):
                value = integrate.quad(lambda q, k=k, r=r: q**r * density(q, k), 0, np.inf)[0]
                self.assertAlmostEqual(value, expected, places=6)
                self.assertAlmostEqual(2**r * math.gamma(k / 2 + r) / math.gamma(k / 2), expected)
            self.assertAlmostEqual(stats.chi2(k).stats(moments="s"), math.sqrt(8 / k))
            generating = integrate.quad(lambda q, k=k: math.exp(0.2 * q) * density(q, k), 0, 200)[0]
            self.assertAlmostEqual(generating, (1 - 0.4) ** (-k / 2), places=6)
        self.assertAlmostEqual(density(3, 2), stats.expon(scale=2).pdf(3))

    def test_two_values(self):
        # P(Z1^2 + Z2^2 > 3) and P((Z1 - Z2)^2 / 2 > 3) against one and two degrees of freedom.
        z = np.random.default_rng(1).normal(size=(400_000, 2))
        self.assertAlmostEqual(np.mean(np.sum(z**2, axis=1) > 3), upper(3, 2), delta=0.003)
        self.assertAlmostEqual(np.mean((z[:, 0] - z[:, 1]) ** 2 / 2 > 3), upper(3, 1), delta=0.003)


class NotNormal(unittest.TestCase):
    def test_variance_of_the_sample_variance(self):
        # All samples of size 3 from a small population, drawn with replacement.
        values = np.array([0.0, 0.0, 1.0, 5.0])
        variances = [np.var(s, ddof=1) for s in product(values, repeat=3)]
        sigma2 = values.var()
        kurtosis = np.mean((values - values.mean()) ** 4) / sigma2**2
        self.assertAlmostEqual(np.var(variances), sigma2**2 * (2 / 2 + (kurtosis - 3) / 3))

    def test_coverage(self):
        self.assertAlmostEqual(stats.expon.stats(moments="k") + 3, 9)
        self.assertAlmostEqual(stats.uniform.stats(moments="k") + 3, 1.8)
        self.assertAlmostEqual(100 * note.coverage_limit(9), 67, delta=0.5)
        self.assertGreater(100 * note.coverage_limit(1.8), 99)
        rng = np.random.default_rng(3)
        for n, expected in ((6, 81), (1000, 67)):
            data = rng.exponential(size=(10_000, n))
            ss = np.sum((data - data.mean(axis=1, keepdims=True)) ** 2, axis=1)
            low, high = stats.chi2(n - 1).ppf([0.025, 0.975])
            self.assertAlmostEqual(100 * np.mean((ss >= low) & (ss <= high)), expected, delta=1.6)


class Die(unittest.TestCase):
    def test_statistic(self):
        self.assertEqual(sum(note.ROLLS), 60)
        self.assertEqual([(o - 10) ** 2 for o in note.ROLLS], [4, 1, 9, 9, 4, 1])
        self.assertAlmostEqual(upper(2.8, 5), 0.73, delta=0.005)

    def test_exact_distribution(self):
        exact = exact_die(60)
        self.assertEqual(sum(exact.values()), 1)
        self.assertEqual(sum(value * p for value, p in exact.items()), 5)
        self.assertAlmostEqual(
            float(sum(p for v, p in exact.items() if v >= Fraction(28, 10))), 0.75, delta=0.005
        )
        self.assertAlmostEqual(
            float(sum(p for v, p in exact.items() if v <= Fraction(2, 10))), 0.0021, delta=0.00005
        )
        values, probabilities = note.die_statistic(60)
        self.assertAlmostEqual(probabilities[values <= 0.2 + 1e-9].sum(), 0.0021, delta=0.00005)

    def test_six_rolls(self):
        exact = exact_die(6)
        self.assertEqual(len(exact), 9)
        self.assertAlmostEqual(float(sum(p for v, p in exact.items() if v >= 6)), 0.41, delta=0.005)
        self.assertAlmostEqual(upper(6, 5), 0.31, delta=0.005)

    def test_two_categories(self):
        first, total, p = 37, 90, 0.3
        left = (first - total * p) ** 2 / (total * p)
        left += (total - first - total * (1 - p)) ** 2 / (total * (1 - p))
        self.assertAlmostEqual(left, (first - total * p) ** 2 / (total * p * (1 - p)))

    def test_covariance_is_a_projection(self):
        p = np.array([0.5, 0.2, 0.2, 0.1])
        counts = np.diag(p) - np.outer(p, p)  # covariance of the counts, per roll
        cov = counts / np.sqrt(np.outer(p, p))
        np.testing.assert_allclose(np.diag(cov), 1 - p)
        np.testing.assert_allclose(np.sort(np.linalg.eigvalsh(cov)), [0, 1, 1, 1], atol=1e-12)
        np.testing.assert_allclose(cov @ np.sqrt(p), 0, atol=1e-12)


class Questions(unittest.TestCase):
    def test_two_days(self):
        self.assertAlmostEqual(upper(25, 10), 0.0053, delta=0.00005)

    def test_known_mean(self):
        self.assertEqual([(x - 250) ** 2 for x in note.BAGS], [1, 4, 16, 9, 0, 36])
        self.assertEqual(66 / 4, 16.5)
        self.assertAlmostEqual(upper(16.5, 6), 0.011, delta=0.0005)

    def test_more_rolls(self):
        self.assertAlmostEqual(upper(11.07, 5), 0.05, delta=0.0001)
        self.assertLess(3 * 2.8, 11.07)
        self.assertGreater(4 * 2.8, 11.07)

    def test_too_good(self):
        self.assertAlmostEqual(1 - upper(0.2, 5), 0.0009, delta=0.00005)


if __name__ == "__main__":
    unittest.main()

"""Recompute the numbers quoted in notes/sampling_and_sampling_distributions/sampling_distributions.md."""

import contextlib
import io
import math
import re
import unittest
from fractions import Fraction
from itertools import combinations, product
from statistics import median

import numpy as np
from load import ROOT, load
from scipy import integrate, stats

note = load("sampling_and_sampling_distributions/sampling_distributions")
TEXT = (ROOT / "notes/sampling_and_sampling_distributions/sampling_distributions.md").read_text()
OFFICE = [10, 15, 20, 25, 80]


def distribution(statistic, n):
    """Exact probabilities of a statistic over all samples without replacement."""
    samples = list(combinations(OFFICE, n))
    result = {}
    for sample in samples:
        value = Fraction(statistic(sample))
        result[value] = result.get(value, 0) + Fraction(1, len(samples))
    return result


def moments(exact):
    center = sum(value * p for value, p in exact.items())
    return center, sum((value - center) ** 2 * p for value, p in exact.items())


def fraction_mean(sample):
    return Fraction(sum(sample), len(sample))


class Office(unittest.TestCase):
    def test_population(self):
        self.assertEqual(list(note.MINUTES), OFFICE)
        self.assertEqual(sum(OFFICE), 150)
        self.assertAlmostEqual(np.std(OFFICE), 25.5, delta=0.05)

    def test_pairs(self):
        exact = distribution(fraction_mean, 2)
        self.assertEqual(exact[Fraction(35, 2)], Fraction(2, 10))
        self.assertEqual(len(exact), 9)
        self.assertEqual(sum(p == Fraction(1, 10) for p in exact.values()), 8)
        self.assertEqual(sorted(map(float, exact)), [12.5, 15, 17.5, 20, 22.5, 45, 47.5, 50, 52.5])
        center, variance = moments(exact)
        self.assertEqual((center, variance), (30, Fraction(24375, 100)))
        # The same variance from the formula with the finite population correction.
        self.assertEqual(variance, Fraction(650, 2) * Fraction(5 - 2, 5 - 1))
        self.assertAlmostEqual(math.sqrt(variance), 15.6, delta=0.05)

    def test_all_sample_sizes(self):
        for n, count, sd in ((1, 5, 25.5), (2, 10, 15.61), (3, 10, 10.41), (4, 5, 6.37), (5, 1, 0)):
            self.assertEqual(math.comb(5, n), count)
            center, variance = moments(distribution(fraction_mean, n))
            self.assertEqual(center, 30)
            self.assertAlmostEqual(math.sqrt(variance), sd, delta=0.005)
            means = note.without_replacement(np.mean, n)
            self.assertAlmostEqual(means.std(), math.sqrt(variance))
        # One or two people: most means too small. Four people: most too large.
        self.assertEqual(
            [(note.without_replacement(np.mean, n) < 30).mean() for n in (1, 2, 4)], [0.8, 0.6, 0.2]
        )

    def test_with_replacement(self):
        means = [Fraction(a + b, 2) for a, b in product(OFFICE, repeat=2)]
        self.assertEqual((len(means), min(means), max(means)), (25, 10, 80))
        self.assertEqual(sum(means) / 25, 30)
        self.assertAlmostEqual(np.std([float(m) for m in means]), 18.0, delta=0.05)
        self.assertEqual(sum(OFFICE[:4]) / 4, 17.5)

    def test_three_statistics(self):
        center, variance = moments(distribution(median, 3))
        self.assertEqual(center, 20)
        self.assertAlmostEqual(math.sqrt(variance), 3.9, delta=0.05)
        exact = {int(v): float(p) for v, p in distribution(median, 3).items()}
        self.assertEqual(exact, {15: 0.3, 20: 0.4, 25: 0.3})
        exact = distribution(max, 3)
        self.assertEqual({int(v): float(p) for v, p in exact.items()}, {20: 0.1, 25: 0.3, 80: 0.6})
        self.assertEqual(moments(exact)[0], Fraction(115, 2))
        means = distribution(fraction_mean, 3)
        self.assertEqual(min(means), 15)
        self.assertAlmostEqual(float(max(means)), 41.7, delta=0.05)

    def test_question_1_and_4(self):
        exact = distribution(min, 2)
        self.assertEqual({int(v): float(p) for v, p in exact.items()}, {10: 0.4, 15: 0.3, 20: 0.2, 25: 0.1})
        self.assertEqual(moments(exact)[0], 15)
        self.assertEqual(sum(80 not in s for s in combinations(OFFICE, 3)), 4)


class Bus(unittest.TestCase):
    def test_average_and_correction(self):
        self.assertEqual((note.THETA, note.WAITS), (15, 8))
        law = stats.beta(8, 1, scale=15)  # the largest of n uniform variables
        self.assertAlmostEqual(law.mean(), 13.3, delta=0.05)
        self.assertAlmostEqual(law.mean() * 9 / 8, 15)
        self.assertAlmostEqual(law.cdf(11), (11 / 15) ** 8)
        self.assertAlmostEqual(integrate.quad(lambda m: m * 8 * m**7 / 15**8, 0, 15)[0], law.mean())

    def test_gap_becomes_exponential(self):
        for x in (0.5, 1, 3):
            self.assertAlmostEqual((1 - x / 1e6) ** 1e6, math.exp(-x), places=4)

    def test_question_3(self):
        self.assertAlmostEqual(9 / 8 * 12.6, 14.2, delta=0.05)
        self.assertAlmostEqual(stats.beta(8, 1, scale=15).cdf(12.6), 0.25, delta=0.005)
        self.assertAlmostEqual(stats.beta(8, 1, scale=20).cdf(12.6), 0.025, delta=0.0005)


class Methods(unittest.TestCase):
    def test_number_of_samples(self):
        self.assertGreater(math.comb(500, 20), 10**35)
        self.assertLess(math.comb(500, 20), 10**36)

    def test_simulation_error(self):
        self.assertAlmostEqual(stats.binom(1000, 0.5).std() / 1000, 0.016, delta=0.0005)

    def test_coverage_of_two_tosses(self):
        self.assertEqual(note.coverage_of_two_tosses(0.5), 0.5)

    def test_simulation_agrees_with_the_list(self):
        means = note.simulated_means(np.random.default_rng(5), 2, 50_000)
        self.assertAlmostEqual(np.mean(means == 17.5), 4 / 25, delta=0.01)
        self.assertAlmostEqual(np.mean(means == 80), 1 / 25, delta=0.005)

    def test_code_in_the_note(self):
        code, output = re.search(r"```python\n(.*?)```\s+```text\n(.*?)```", TEXT, re.DOTALL).groups()
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exec(code, {})  # noqa: S102
        self.assertEqual(printed.getvalue(), output)


if __name__ == "__main__":
    unittest.main()

"""Recalculate the numbers in notes/random_variables_and_distributions/discrete/binomial_distribution.md."""

import unittest
from fractions import Fraction as F
from itertools import product
from math import comb, exp, factorial, sqrt

import numpy as np
from load import load
from scipy.stats import binom, hypergeom, norm

note = load("random_variables_and_distributions/binomial_distribution")


def listing(probabilities):
    """Distribution of the count, by going through all stories."""
    result = [F(0)] * (len(probabilities) + 1)
    for story in product([0, 1], repeat=len(probabilities)):
        weight = F(1)
        for came, p in zip(story, probabilities, strict=True):
            weight *= p if came else 1 - p
        result[sum(story)] += weight
    return result


def mean_and_variance(distribution):
    mean = sum(k * p for k, p in enumerate(distribution))
    return mean, sum((k - mean) ** 2 * p for k, p in enumerate(distribution))


class Minibus(unittest.TestCase):
    def test_four_tickets(self):
        found = [float(p) for p in listing([F(4, 5)] * 4)]
        np.testing.assert_allclose(found, [0.0016, 0.0256, 0.1536, 0.4096, 0.4096])
        np.testing.assert_allclose(found, [note.pmf(k, 4, 0.8) for k in range(5)])
        self.assertAlmostEqual(0.8**3 * 0.2, 0.1024)

    def test_ten_tickets(self):
        bus = listing([F(4, 5)] * 10)
        self.assertEqual(sum(bus), 1)
        self.assertAlmostEqual(float(bus[9]), 0.268, 3)
        self.assertAlmostEqual(0.8**9 * 0.2, 0.02684, 5)
        self.assertAlmostEqual(float(bus[10]), 0.107, 3)
        self.assertAlmostEqual(float(bus[9] + bus[10]), 0.3758, 4)
        self.assertAlmostEqual(note.tail(8, 10, 0.8), float(bus[9] + bus[10]))
        self.assertEqual(mean_and_variance(bus), (8, F(16, 10)))
        self.assertAlmostEqual(sqrt(1.6), 1.26, 2)
        self.assertEqual(max(range(11), key=lambda k: bus[k]), 8)

    def test_code_in_the_note(self):
        comes = np.random.default_rng(3).random((100_000, 10)) < 0.8
        self.assertEqual(f"{np.mean(comes.sum(axis=1) > 8):.3f}", "0.376")

    def test_skewness(self):
        for n, p in [(10, 0.8), (100, 0.1)]:
            self.assertAlmostEqual(float(binom.stats(n, p, moments="s")), (1 - 2 * p) / sqrt(n * p * (1 - p)))

    def test_uncertain_p(self):
        self.assertAlmostEqual(sqrt(0.8 * 0.2 / 100), 0.04)
        self.assertAlmostEqual(10 * 0.76**9 * 0.24 + 0.76**10, 0.27, 2)
        self.assertAlmostEqual(10 * 0.84**9 * 0.16 + 0.84**10, 0.51, 2)


class Coach(unittest.TestCase):
    def test_tickets(self):
        self.assertEqual(note.best_coach(), 106)
        self.assertAlmostEqual(binom.sf(100, 106, 0.9), 0.040, 3)
        self.assertAlmostEqual(binom.sf(100, 107, 0.9), 0.081, 3)
        self.assertAlmostEqual(0.8**9, 0.13, 2)
        self.assertEqual(binom(10, 0.8).cdf(8.7), binom(10, 0.8).cdf(8))

    def test_approximations(self):
        exact = sum(comb(106, k) * 0.1**k * 0.9 ** (106 - k) for k in range(6))
        self.assertAlmostEqual(exact, 0.040, 3)
        sd = sqrt(106 * 0.1 * 0.9)
        self.assertAlmostEqual(sd, 3.09, 2)
        normal = norm.cdf((5.5 - 10.6) / sd)
        poisson = sum(exp(-10.6) * 10.6**k / factorial(k) for k in range(6))
        self.assertAlmostEqual(normal, 0.049, 3)
        self.assertEqual(f"{poisson:.3f}", "0.048")
        for value in (normal, poisson):
            self.assertTrue(1.15 < value / exact < 1.26)

    def test_couples(self):
        self.assertAlmostEqual(binom.sf(50, 53, 0.9), 0.090, 3)


# n, p, then the largest error: normal with correction, normal without, Poisson
TABLE = [
    (20, 0.5, 0.001, 0.088, 0.089),
    (20, 0.1, 0.037, 0.177, 0.014),
    (100, 0.5, 0.0003, 0.040, 0.085),
    (100, 0.1, 0.017, 0.083, 0.014),
    (100, 0.01, 0.058, 0.236, 0.002),
    (1000, 0.1, 0.006, 0.027, 0.013),
    (1000, 0.01, 0.020, 0.083, 0.001),
]


class Errors(unittest.TestCase):
    @staticmethod
    def errors(n, p):
        """The three errors with sums of logarithms instead of scipy's distributions."""
        k = np.arange(3 * n + 1)
        log_factorial = np.concatenate([[0], np.cumsum(np.log(k[1:]))])
        inside = k[: n + 1]
        logs = log_factorial[n] - log_factorial[inside] - log_factorial[n - inside]
        exact = np.ones(3 * n + 1)
        exact[: n + 1] = np.cumsum(np.exp(logs + inside * np.log(p) + (n - inside) * np.log(1 - p)))
        poisson = np.cumsum(np.exp(-n * p + k * np.log(n * p) - log_factorial))
        sd = sqrt(n * p * (1 - p))
        return [
            np.abs(norm.cdf((inside + 0.5 - n * p) / sd) - exact[: n + 1]).max(),
            np.abs(norm.cdf((inside - n * p) / sd) - exact[: n + 1]).max(),
            np.abs(poisson - exact).max(),
        ]

    def test_table(self):
        for n, p, *quoted in TABLE:
            found = self.errors(n, p)
            for value, q in zip(found, quoted, strict=True):
                self.assertLessEqual(abs(value - q), 0.00005 if q < 0.001 else 0.00051, (n, p, value, q))
            plain, corrected, poisson = note.largest_errors(n, p)
            np.testing.assert_allclose([corrected, plain, poisson], found, atol=1e-9)

    def test_rules_of_thumb(self):
        self.assertAlmostEqual(0.8 / 3, 0.27, 2)
        self.assertAlmostEqual(0.27 / 15, 0.018, 3)
        for n, p in [(100, 0.05), (100, 0.1), (100, 0.2), (1000, 0.01), (1000, 0.1), (20, 0.2), (100, 0.01)]:
            skewness = (1 - 2 * p) / sqrt(n * p * (1 - p))
            normal, _, poisson = self.errors(n, p)
            self.assertTrue(0.85 < normal / (skewness / 15) < 1.1, (n, p, normal, skewness / 15))
            if n * p >= 2:
                self.assertTrue(0.85 < poisson / (p / 7) < 1.15, (n, p, poisson))

    def test_rule_of_five(self):
        worst = max(self.errors(n, 5 / n)[0] for n in (10, 12, 15, 20, 30, 50, 100, 300, 1000))
        self.assertAlmostEqual(worst, 0.03, 2)

    def test_crossing(self):
        def gap(p):
            normal, _, poisson = self.errors(100, p)
            return normal - poisson

        self.assertGreater(gap(0.10), 0)
        self.assertLess(gap(0.12), 0)


class BrokenAssumptions(unittest.TestCase):
    def test_four_buses(self):
        same = listing([F(4, 5)] * 10)
        mixed = listing([F(95, 100)] * 5 + [F(65, 100)] * 5)
        couples = [F(0)] * 11
        couples[::2] = listing([F(4, 5)] * 5)
        good, bad = listing([F(95, 100)] * 10), listing([F(65, 100)] * 10)
        days = [(a + b) / 2 for a, b in zip(good, bad, strict=True)]
        quoted = [(1.6, 0.38), (1.375, 0.36), (3.2, 0.33), (3.625, 0.50)]
        for mine, (name, theirs), (variance, risk) in zip(
            (same, mixed, couples, days), note.four_buses().items(), quoted, strict=True
        ):
            np.testing.assert_allclose([float(p) for p in mine], theirs, atol=1e-12, err_msg=name)
            mean, found = mean_and_variance(mine)
            self.assertEqual(mean, 8)
            self.assertAlmostEqual(float(found), variance)
            self.assertAlmostEqual(float(mine[9] + mine[10]), risk, 2)
        self.assertAlmostEqual(0.8**5, 0.33, 2)

    def test_formulas(self):
        self.assertAlmostEqual(5 * 0.95 * 0.05 + 5 * 0.65 * 0.35, 1.375)
        self.assertAlmostEqual(10 * 0.15**2, 0.225)
        self.assertAlmostEqual(4 * 5 * 0.16, 3.2)
        self.assertAlmostEqual(1.6 + 90 * 0.0225, 3.625)

    def test_without_replacement(self):
        self.assertAlmostEqual((10**6 - 1000) / (10**6 - 1), 0.999, 3)
        self.assertAlmostEqual(10 / 19, 0.53, 2)
        self.assertAlmostEqual(hypergeom(20, 8, 10).var(), 10 * 0.4 * 0.6 * 10 / 19)


class Questions(unittest.TestCase):
    def test_audit(self):
        audit = listing([F(9, 10)] * 10)
        self.assertAlmostEqual(float(audit[7]), 0.0574, 4)
        self.assertAlmostEqual(float(sum(audit[8:])), 0.930, 3)
        self.assertAlmostEqual(float(sum(audit[:5])), 0.00015, 5)
        self.assertAlmostEqual(binom(10, 0.9).sf(7), float(sum(audit[8:])))
        self.assertAlmostEqual(binom(10, 0.9).cdf(4), float(sum(audit[:5])))

    def test_stories(self):
        self.assertAlmostEqual(0.8**8 * 0.2**2, 0.0067, 4)
        self.assertAlmostEqual(45 * 0.8**8 * 0.2**2, 0.302, 3)

    def test_cards(self):
        self.assertAlmostEqual(comb(26, 2) * comb(26, 3) / comb(52, 5), 0.3251, 4)

    def test_two_lines(self):
        _, variance = mean_and_variance(
            np.convolve(binom.pmf(range(11), 10, 0.8), binom.pmf(range(11), 10, 0.6))
        )
        self.assertAlmostEqual(variance, 4.0)
        self.assertAlmostEqual(20 * 0.7 * 0.3 - 20 * 0.1**2, 4.0)

    def test_penalties(self):
        self.assertAlmostEqual(sum(comb(10, k) * 0.6**k * 0.4 ** (10 - k) for k in range(8, 11)), 0.17, 2)
        self.assertAlmostEqual(
            sum(comb(100, k) * 0.6**k * 0.4 ** (100 - k) for k in range(80, 101)), 0.00002, 5
        )
        self.assertAlmostEqual(sqrt(100 * 0.24), 4.9, 1)


if __name__ == "__main__":
    unittest.main()

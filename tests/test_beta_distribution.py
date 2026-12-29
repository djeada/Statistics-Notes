"""Recalculate the numbers in notes/random_variables_and_distributions/continuous/beta_distribution.md."""

import unittest
from fractions import Fraction as F
from math import comb, log, prod, sqrt

import numpy as np
from load import load
from scipy import stats
from scipy.integrate import quad
from scipy.special import beta as beta_function
from scipy.special import gamma

note = load("random_variables_and_distributions/beta_distribution")
RATE = stats.beta(7, 3)


class Packet(unittest.TestCase):
    def test_seventh_of_nine(self):
        numbers = np.sort(np.random.default_rng(4).random((200_000, 9)), axis=1)[:, 6]
        self.assertGreater(stats.kstest(numbers, RATE.cdf).pvalue, 0.001)
        self.assertEqual(9 * comb(8, 6), 252)
        self.assertAlmostEqual(1 / beta_function(7, 3), 252)
        x = np.linspace(0.01, 0.99, 50)
        np.testing.assert_allclose(252 * x**6 * (1 - x) ** 2, RATE.pdf(x))
        np.testing.assert_allclose(note.order_density(x, 7, 9), RATE.pdf(x))

    def test_promise(self):
        at_most_six = sum(comb(9, j) * F(9, 10) ** j * F(1, 10) ** (9 - j) for j in range(7))
        self.assertAlmostEqual(float(at_most_six), 0.053, 3)
        self.assertAlmostEqual(quad(lambda x: 252 * x**6 * (1 - x) ** 2, 0.9, 1)[0], float(at_most_six))
        self.assertAlmostEqual(note.order_tail(0.9, 7, 9), float(at_most_six))
        np.testing.assert_allclose(RATE.ppf([0.025, 0.975]), [0.40, 0.93], atol=0.005)

    def test_moments(self):
        mean = quad(lambda x: x * 252 * x**6 * (1 - x) ** 2, 0, 1)[0]
        variance = quad(lambda x: (x - 0.7) ** 2 * 252 * x**6 * (1 - x) ** 2, 0, 1)[0]
        self.assertAlmostEqual(mean, 0.7)
        self.assertAlmostEqual(variance, 21 / 1100)
        self.assertAlmostEqual(variance, 0.0191, 4)
        self.assertAlmostEqual(sqrt(variance), 0.14, 2)
        x = np.linspace(0, 1, 10_001)
        self.assertAlmostEqual(x[RATE.pdf(x).argmax()], 6 / 8)

    def test_beta_function(self):
        for a, b in ((0.5, 0.5), (2.3, 4.1), (7, 3)):
            # x = sin(t)^2 removes the singularities at both ends
            direct = quad(
                lambda t, a=a, b=b: 2 * np.sin(t) ** (2 * a - 1) * np.cos(t) ** (2 * b - 1), 0, np.pi / 2
            )[0]
            self.assertAlmostEqual(direct, gamma(a) * gamma(b) / gamma(a + b))

    def test_code_in_the_note(self):
        rng = np.random.default_rng(9)
        p = rng.random(1_000_000)
        kept = p[rng.binomial(8, p) == 6]
        self.assertEqual(
            f"{kept.mean():.3f} {np.mean(kept > 0.9):.3f} {len(kept) / 1e6:.3f}", "0.700 0.053 0.111"
        )
        self.assertEqual(str(RATE.ppf([0.025, 0.975]).round(2)), "[0.4  0.93]")
        for k in range(9):
            self.assertAlmostEqual(quad(lambda x, k=k: stats.binom.pmf(k, 8, x), 0, 1)[0], 1 / 9)

    def test_more_seeds(self):
        self.assertAlmostEqual(stats.beta(61, 21).std(), 0.048, 3)
        self.assertAlmostEqual(stats.beta(601, 201).std(), 0.015, 3)
        self.assertLess(stats.beta(61, 21).sf(0.9), 0.0001)


class Gardener(unittest.TestCase):
    def test_update_on_a_grid(self):
        x = (np.arange(200_000) + 0.5) / 200_000
        weight = x**17 * (1 - x) * comb(8, 6) * x**6 * (1 - x) ** 2
        weight /= weight.sum()
        self.assertAlmostEqual(np.sum(x * weight), 24 / 28)
        self.assertAlmostEqual(24 / 28, 0.86, 2)
        self.assertAlmostEqual(weight[x > 0.9].sum(), 0.28, 2)
        prior = stats.beta(18, 2)
        self.assertAlmostEqual(prior.mean(), 0.9)
        self.assertAlmostEqual(prior.std(), 0.065, 3)
        self.assertAlmostEqual(prior.sf(0.9), 0.58, 2)
        self.assertEqual(note.after(6, 8, 18, 2), (24, 4))

    def test_nearly_agree_after_eighty(self):
        self.assertLess(abs(stats.beta(61, 21).mean() - stats.beta(78, 22).mean()), 0.04)


class Forecast(unittest.TestCase):
    def test_next_eight(self):
        self.assertAlmostEqual(0.7**8, 0.058, 3)
        exact = F(prod(range(7, 15)), prod(range(10, 18)))
        self.assertAlmostEqual(float(exact), 0.124, 3)
        self.assertAlmostEqual(quad(lambda x: x**8 * RATE.pdf(x), 0, 1)[0], float(exact))
        k = np.arange(9)
        p = np.array([quad(lambda x, j=j: stats.binom.pmf(j, 8, x) * RATE.pdf(x), 0, 1)[0] for j in k])
        np.testing.assert_allclose(p, stats.betabinom(8, 7, 3).pmf(k))
        self.assertAlmostEqual(np.sum((k - 5.6) ** 2 * p), 2.7, 1)
        self.assertAlmostEqual(8 * 0.7 * 0.3, 1.7, 1)


class Ranks(unittest.TestCase):
    def test_nine_measurements(self):
        self.assertAlmostEqual(0.8**9, 0.13, 2)
        self.assertAlmostEqual(stats.beta(9, 1).cdf(0.8), 0.8**9)
        self.assertAlmostEqual(stats.beta(9, 1).mean(), 0.9)
        self.assertAlmostEqual(stats.beta(5, 5).std(), 0.15, 2)

    def test_any_distribution(self):
        sample = np.sort(np.random.default_rng(6).exponential(size=(100_000, 9)), axis=1)
        below = 1 - np.exp(-sample[:, 4])
        self.assertGreater(stats.kstest(below, stats.beta(5, 5).cdf).pvalue, 0.001)

    def test_two_kinds_of_packets(self):
        fresh, old = 28 * 0.9**6 * 0.1**2, 28 * 0.4**6 * 0.6**2
        self.assertAlmostEqual(fresh, 0.149, 3)
        self.assertAlmostEqual(old, 0.041, 3)
        share = fresh / (fresh + old)
        self.assertAlmostEqual(share, 0.78, 2)
        self.assertAlmostEqual(0.9 * share + 0.4 * (1 - share), 0.79, 2)


class Questions(unittest.TestCase):
    def test_batches(self):
        self.assertAlmostEqual(2 / 7, 0.286, 3)
        self.assertAlmostEqual(stats.beta(2, 5).var(), 0.0255, 4)
        self.assertAlmostEqual(0.286 * 0.714 / 0.0255 - 1, 7, 1)
        np.testing.assert_allclose(note.by_moments(2 / 7, 10 / 392), (2, 5))
        self.assertAlmostEqual(stats.beta(2, 5).sf(0.5), 7 / 64)
        self.assertAlmostEqual(7 / 64, 0.11, 2)

    def test_no_seed(self):
        self.assertAlmostEqual(stats.beta(1, 9).mean(), 0.1)
        self.assertAlmostEqual(stats.beta(1, 9).ppf(0.95), 0.28, 2)
        self.assertAlmostEqual(1 - 0.05 ** (1 / 9), 0.28, 2)

    def test_largest_measurement(self):
        self.assertAlmostEqual(log(0.05) / log(0.95), 58.4, 1)
        self.assertEqual(next(n for n in range(1, 100) if 0.95**n <= 0.05), 59)
        self.assertAlmostEqual(1 - 0.95**9, 0.37, 2)

    def test_two_packets(self):
        a, b = stats.beta(9, 1), stats.beta(76, 6)
        self.assertEqual((round(a.mean(), 2), round(b.mean(), 2)), (0.90, 0.93))
        self.assertEqual((round(a.std(), 2), round(b.std(), 2)), (0.09, 0.03))
        self.assertAlmostEqual(quad(lambda x: b.pdf(x) * a.sf(x), 0.5, 1)[0], 0.48, 2)
        self.assertAlmostEqual(75 / 80, 0.94, 2)


if __name__ == "__main__":
    unittest.main()

"""Recalculate the numbers in notes/random_variables_and_distributions/discrete/poisson_distribution.md."""

import unittest
from math import comb, exp, factorial, sqrt

import numpy as np
from load import load
from scipy.stats import binom, chi2, expon, norm, poisson

note = load("random_variables_and_distributions/poisson_distribution")


class EmergencyRoom(unittest.TestCase):
    def test_probabilities(self):
        self.assertAlmostEqual(exp(-5), 0.00674, 5)
        self.assertAlmostEqual(125 / 6, 20.83, 2)
        self.assertAlmostEqual(poisson(5).pmf(3), 0.140, 3)
        self.assertEqual(factorial(7), 5040)
        self.assertAlmostEqual(poisson(5).sf(7), 0.133, 3)
        self.assertAlmostEqual(note.tail(7, 5), poisson(5).sf(7))
        for k in range(20):
            self.assertAlmostEqual(note.pmf(k, 5), poisson(5).pmf(k))

    def test_table_of_pieces(self):
        for n, none, three, many in [
            (10, 0.0010, 0.1172, 0.0547),
            (60, 0.0054, 0.1389, 0.1241),
            (3600, 0.0067, 0.1404, 0.1332),
        ]:
            p = 5 / n
            self.assertAlmostEqual((1 - p) ** n, none, 4)
            self.assertAlmostEqual(comb(n, 3) * p**3 * (1 - p) ** (n - 3), three, 4)
            self.assertAlmostEqual(1 - sum(comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(8)), many, 4)
        self.assertAlmostEqual(poisson(5).pmf(0), 0.0067, 4)
        self.assertAlmostEqual(poisson(5).pmf(3), 0.1404, 4)
        self.assertAlmostEqual(poisson(5).sf(7), 0.1334, 4)

    def test_moments(self):
        k = np.arange(100)
        p = poisson(5).pmf(k)
        self.assertAlmostEqual(np.sum(k * p), 5)
        self.assertAlmostEqual(np.sum(k * (k - 1) * p), 25)
        self.assertAlmostEqual(np.sum((k - 5) ** 2 * p), 5)
        self.assertAlmostEqual(sqrt(5), 2.2, 1)
        self.assertAlmostEqual(np.sum(np.exp(0.3 * k) * p), exp(5 * (exp(0.3) - 1)))
        self.assertAlmostEqual(np.sum((k - 5) ** 3 * p) / 5**1.5, 1 / sqrt(5))

    def test_normal_approximation(self):
        for lam, quoted in ((5, 0.029), (20, 0.015), (100, 0.007)):
            k = np.arange(4 * lam)
            exact = np.cumsum(poisson(lam).pmf(k))
            error = np.abs(norm.cdf((k + 0.5 - lam) / sqrt(lam)) - exact).max()
            self.assertAlmostEqual(error, quoted, 3)
            self.assertAlmostEqual(error * 15 * sqrt(lam), 1, 1)

    def test_simulated_shift(self):
        times = note.arrivals(np.random.default_rng(8), 8)
        self.assertEqual(list(np.histogram(times, bins=np.arange(9))[0]), [3, 11, 5, 9, 7, 3, 4, 4])
        self.assertGreater(np.diff(times).max(), 0.5)

    def test_gaps(self):
        gap = expon(scale=1 / 5)
        self.assertAlmostEqual(gap.mean() * 60, 12)
        self.assertAlmostEqual(gap.cdf(2 / 60), 0.15, 2)
        self.assertAlmostEqual(gap.sf(0.5), 0.08, 2)

    def test_code_in_the_note(self):
        arrivals = np.random.default_rng(2).exponential(1 / 5, size=(200_000, 40)).cumsum(axis=1)
        patients = (arrivals < 1).sum(axis=1)
        found = f"{patients.mean():.2f} {patients.var():.2f} {np.mean(patients > 7):.3f}"
        self.assertEqual(found, "5.00 5.01 0.133")


class SumsAndParts(unittest.TestCase):
    def test_sum(self):
        k = np.arange(40)
        total = np.convolve(poisson(5).pmf(k), poisson(3).pmf(k))[:40]
        np.testing.assert_allclose(total, poisson(8).pmf(k), atol=1e-12)

    def test_split_is_independent(self):
        for a in range(8):
            for b in range(8):
                joint = poisson(5).pmf(a + b) * binom(a + b, 0.4).pmf(a)
                self.assertAlmostEqual(joint, poisson(2).pmf(a) * poisson(3).pmf(b))

    def test_town(self):
        self.assertAlmostEqual(90_000 * 0.00003, 2.7)
        self.assertAlmostEqual(10_000 * 0.00023, 2.3)
        bound = 90_000 * 0.00003**2 + 10_000 * 0.00023**2
        self.assertAlmostEqual(bound, 0.0006, 4)
        k = np.arange(60)
        exact = np.convolve(binom(90_000, 0.00003).pmf(k), binom(10_000, 0.00023).pmf(k))[:60]
        self.assertLess(np.abs(exact - poisson(5).pmf(k)).sum() / 2, bound)


class ChangingRate(unittest.TestCase):
    def test_mixture(self):
        k = np.arange(100)
        p = (poisson(2).pmf(k) + poisson(8).pmf(k)) / 2
        self.assertAlmostEqual(np.sum(k * p), 5)
        self.assertAlmostEqual(np.sum((k - 5) ** 2 * p), 14)
        self.assertAlmostEqual(np.sum(p[8:]), 0.27, 2)

    def test_ten_hours(self):
        x = np.array([2, 9, 1, 6, 12, 3, 4, 8, 0, 5])
        self.assertEqual(tuple(x), note.COUNTS)
        self.assertEqual((x.mean(), np.sum((x - 5) ** 2)), (5, 130))
        self.assertAlmostEqual(x.var(ddof=1), 14.4, 1)
        self.assertAlmostEqual(chi2(9).sf(26), 0.002, 3)
        np.testing.assert_allclose(note.dispersion(x), (26, chi2(9).sf(26)))
        # The chi-square distribution is only approximate: compare with a simulation.
        sample = np.random.default_rng(1).poisson(5, size=(200_000, 10))
        mean = np.maximum(sample.mean(axis=1), 1e-9)
        self.assertAlmostEqual(np.mean(9 * sample.var(axis=1, ddof=1) / mean >= 26 - 1e-9), 0.002, 3)


class Questions(unittest.TestCase):
    def test_shift(self):
        self.assertAlmostEqual(exp(-5) * 18.5, 0.125, 3)
        self.assertAlmostEqual(exp(-2.5), 0.082, 3)
        self.assertAlmostEqual(sqrt(40), 6.3, 1)
        self.assertAlmostEqual(sum(poisson(40).pmf(k) for k in range(28, 53)), 0.95, 2)

    def test_football(self):
        self.assertAlmostEqual(exp(-2.5) * 1.5, 0.123, 3)
        win = draw = loss = 0
        for i in range(40):
            for j in range(40):
                p = note.pmf(i, 1.5) * note.pmf(j, 1.0)
                win, draw, loss = win + p * (i > j), draw + p * (i == j), loss + p * (i < j)
        self.assertEqual((round(win, 2), round(draw, 2), round(loss, 2)), (0.49, 0.26, 0.25))

    def test_rule_of_three(self):
        self.assertAlmostEqual(-np.log(0.05), 3.0, 1)

    def test_two_patients(self):
        self.assertAlmostEqual((50 / 60) ** 2, 0.69, 2)
        first, second = np.random.default_rng(3).uniform(0, 60, size=(2, 1_000_000))
        self.assertAlmostEqual(np.mean(np.abs(first - second) < 10), 0.31, 2)

    def test_crossroads(self):
        self.assertAlmostEqual(6 / 32, 0.19, 2)
        self.assertAlmostEqual(sum(binom(5, 0.5).pmf(k) for k in (0, 1, 4, 5)), 0.375)
        given_five = poisson(0.7).pmf(1) * poisson(0.7).pmf(4) / poisson(1.4).pmf(5)
        self.assertAlmostEqual(given_five, 5 / 32)


if __name__ == "__main__":
    unittest.main()

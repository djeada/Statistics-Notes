"""Recalculate the numbers in notes/random_variables_and_distributions/continuous/uniform_distribution.md."""

import unittest
from fractions import Fraction as F
from statistics import NormalDist

import numpy as np
import sympy as sp
from load import load
from scipy import integrate, stats

note = load("random_variables_and_distributions/uniform_distribution")


class Basics(unittest.TestCase):
    def test_lengths(self):
        error, game = stats.uniform(-0.5, 1), stats.uniform(2, 2)
        self.assertAlmostEqual(error.cdf(0.1) - error.cdf(-0.1), 0.2)
        self.assertAlmostEqual(game.cdf(2.5), 0.25)
        self.assertAlmostEqual(game.pdf(2.2), 0.5)

    def test_moments_symbolic(self):
        a, b = sp.symbols("a b", real=True)
        x, t = sp.symbols("x t", real=True)
        first, second = (sp.integrate(x**k, (x, a, b)) / (b - a) for k in (1, 2))
        self.assertEqual(sp.simplify(first - (a + b) / 2), 0)
        self.assertEqual(sp.simplify(second - first**2 - (b - a) ** 2 / 12), 0)
        mgf = (sp.exp(t * 4) - sp.exp(t * 2)) / (t * 2)
        self.assertEqual(sp.limit(mgf, t, 0), 1)
        self.assertEqual(sp.limit(sp.diff(mgf, t), t, 0), 3)

    def test_values(self):
        self.assertEqual(round(12**-0.5, 3), 0.289)
        for a, b, mean, var, sd in ((-0.5, 0.5, 0, 1 / 12, 0.289), (2, 4, 3, 1 / 3, 0.577)):
            x = stats.uniform(a, b - a)
            self.assertAlmostEqual(x.mean(), mean)
            self.assertAlmostEqual(x.var(), var)
            self.assertEqual(round(x.std(), 3), sd)
            self.assertAlmostEqual(note.mean(a, b), mean)
            self.assertAlmostEqual(note.variance(a, b), var)
        self.assertAlmostEqual(float(stats.uniform().stats("k")) + 3, 1.8)

    def test_scipy_trap(self):
        wrong = stats.uniform(2, 4)
        self.assertEqual(wrong.support(), (2, 6))
        self.assertEqual(wrong.mean(), 4)
        self.assertEqual(round(wrong.std(), 3), 1.155)
        self.assertEqual(wrong.sf(4), 0.5)


class Bill(unittest.TestCase):
    def test_normal_approximation(self):
        sd = (100 / 12) ** 0.5
        self.assertEqual(round(sd, 2), 2.89)
        self.assertEqual(round(1.96 * sd, 2), 5.66)
        self.assertEqual(round(6 / sd, 2), 2.08)
        far = 2 * NormalDist(0, sd).cdf(-6)
        self.assertEqual(round(far, 3), 0.038)
        self.assertEqual(round(1 / far), 27)
        self.assertEqual(round((10_000 / 12) ** 0.5), 29)
        self.assertEqual(10_000 * 0.5, 5000)

    def test_exact_distribution(self):
        """The sum of 100 uniform errors by repeated convolution on a fine grid."""
        step = 0.01
        one = np.full(100, 0.01)  # errors at -0.495, -0.485, ..., 0.495
        total = one
        for _ in range(99):
            total = np.convolve(total, one)
        values = (np.arange(total.size) - (total.size - 1) / 2) * step
        self.assertAlmostEqual(total.sum(), 1, 9)
        self.assertAlmostEqual(total[abs(values) > 6].sum(), 0.038, delta=0.001)
        self.assertAlmostEqual(total[abs(values) <= 5.66].sum(), 0.95, 2)

    def test_code_block(self):
        rng = np.random.default_rng(1)
        totals = rng.uniform(-0.5, 0.5, (20_000, 100)).sum(axis=1)
        printed = f"sd {totals.std():.2f}, more than 6: {np.mean(abs(totals) > 6):.3f}, largest {abs(totals).max():.1f}"
        self.assertEqual(printed, "sd 2.88, more than 6: 0.037, largest 12.1")

    def test_price_endings(self):
        for ending, total in ((99, 1), (49, -49)):
            errors = [F(round(F(100 * e + ending, 100))) - F(100 * e + ending, 100) for e in range(1, 101)]
            self.assertEqual(sum(errors), total)
            self.assertEqual(round(100 * note.rounding_error(300 + ending)), total)


class Speed(unittest.TestCase):
    def test_two_uniforms(self):
        rng = np.random.default_rng(2)
        time = 100 / rng.uniform(50, 100, 2_000_000)
        self.assertAlmostEqual((time > 1.5).mean(), 1 / 3, 2)
        self.assertEqual(round(100 / 1.5, 1), 66.7)
        self.assertAlmostEqual((100 / 1.5 - 50) / 50, 1 / 3)
        self.assertEqual(stats.uniform(1, 1).sf(1.5), 0.5)
        # the curves in the figure are the right densities
        self.assertAlmostEqual(integrate.quad(lambda t: 2 / t**2, 1.5, 2)[0], 1 / 3)
        self.assertAlmostEqual(integrate.quad(lambda v: 100 / v**2, 50, 100 / 1.5)[0], 0.5)


class Transform(unittest.TestCase):
    def test_waiting_times(self):
        x = stats.expon(scale=10)
        for u, quoted in ((0.5, 6.9), (0.9, 23.0)):
            self.assertEqual(round(x.ppf(u), 1), quoted)
            self.assertAlmostEqual(float(note.wait_from_uniform(u)), x.ppf(u), 9)

    def test_both_directions(self):
        rng = np.random.default_rng(3)
        waits = -10 * np.log(1 - rng.random(100_000))
        self.assertGreater(stats.kstest(waits, stats.expon(scale=10).cdf).pvalue, 0.01)
        heights = rng.normal(68.3, 1.8, 100_000)
        self.assertGreater(stats.kstest(stats.norm(68.3, 1.8).cdf(heights), "uniform").pvalue, 0.01)

    def test_relatives(self):
        u = np.random.default_rng(4).random((200_000, 5))
        self.assertGreater(stats.kstest(u.max(axis=1), stats.beta(5, 1).cdf).pvalue, 0.01)
        self.assertGreater(stats.kstest(-np.log(1 - u[:, 0]), "expon").pvalue, 0.01)
        self.assertGreater(stats.kstest(u[:, 0] + u[:, 1], stats.triang(0.5, 0, 2).cdf).pvalue, 0.01)
        for x in (0.2, 0.7):
            self.assertAlmostEqual(stats.beta(1, 1).pdf(x), 1)

    def test_discrete(self):
        for n in (2, 6, 13):
            faces = range(1, n + 1)
            mean = F(sum(faces), n)
            self.assertEqual(mean, F(n + 1, 2))
            self.assertEqual(F(sum(k * k for k in faces), n) - mean**2, F(n * n - 1, 12))
        self.assertEqual(F(36, 12) - F(1, 12), F(35, 12))


class Questions(unittest.TestCase):
    def test_monster(self):
        game = stats.uniform(2, 2)
        self.assertAlmostEqual(game.sf(3.5) / game.sf(2.5), 1 / 3)
        self.assertAlmostEqual(game.sf(3.5), 1 / 4)
        for x in (2.5, 3, 3.9):
            self.assertAlmostEqual(game.pdf(x) / game.sf(x), 1 / (4 - x))

    def test_ages(self):
        ages = np.random.default_rng(5).normal(40, 12, (50_000, 100))
        error = np.floor(ages).mean(axis=1) - ages.mean(axis=1)
        self.assertAlmostEqual(error.mean(), -0.5, 2)
        self.assertAlmostEqual(error.std(), 0.029, 3)
        nearest = np.round(ages).mean(axis=1) - ages.mean(axis=1)
        self.assertAlmostEqual(nearest.mean(), 0, 2)

    def test_two_lines(self):
        waits = np.random.default_rng(6).uniform(0, 10, (1_000_000, 2)).min(axis=1)
        self.assertAlmostEqual(waits.mean(), 3.33, 1)
        self.assertAlmostEqual(integrate.quad(lambda t: t / 5 * (1 - t / 10), 0, 10)[0], 10 / 3)
        self.assertAlmostEqual(integrate.quad(lambda t: t / 5, 0, 10)[0], 10)


if __name__ == "__main__":
    unittest.main()

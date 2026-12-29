"""Recalculate the numbers in notes/time_series/series.md."""

import unittest
from fractions import Fraction as F
from math import e, log, pi, sqrt

import numpy as np
import sympy as sp
from load import load
from scipy.signal import lfilter

note = load("time_series/series")
R = F(3, 5)


class Tablets(unittest.TestCase):
    def setUp(self):
        self.level = [F(8)]
        while len(self.level) < 40:
            self.level.append(self.level[-1] * R + 8)  # day by day, not by the formula

    def test_first_days(self):
        self.assertEqual([float(8 * R**k) for k in range(5)], [8, 4.8, 2.88, 1.728, 1.0368])
        self.assertEqual([float(x) for x in self.level[:5]], [8, 12.8, 15.68, 17.408, 18.4448])
        np.testing.assert_allclose(note.amounts(note.geometric, 40), [float(x) for x in self.level])

    def test_tolerance(self):
        for tolerance, day in ((1, 6), (F(1, 100), 15)):
            near = [20 - x < tolerance for x in self.level]
            self.assertEqual(near.index(True) + 1, day)
            self.assertTrue(all(near[day - 1 :]))
            self.assertEqual(note.first_day_within(float(tolerance)), day)

    def test_formula(self):
        n, r = sp.symbols("n r", positive=True)
        self.assertEqual(sp.simplify(sp.expand((1 - r) * sum(r**k for k in range(6))) - (1 - r**6)), 0)
        self.assertEqual(8 / (1 - F(3, 2)), -16)
        self.assertEqual(20 - self.level[4], F(15552, 10_000))
        self.assertEqual(8 * R**5 / (1 - R), F(15552, 10_000))
        self.assertEqual(sp.limit((1 - F(1, 2) ** n) / (1 - F(1, 2)), n, sp.oo), 2)

    def test_terms(self):
        self.assertTrue(0.6**10 < 0.01 < 0.6**9)
        self.assertTrue(0.99**459 < 0.01 < 0.99**458)
        self.assertGreater(0.99**50, 0.5)

    def test_dose_and_split(self):
        self.assertEqual(12 / (1 - R), 30)
        self.assertEqual(20 * R + 8, 20)
        level = 0.0
        for _ in range(200):
            level = level * sqrt(0.6) + 4
        self.assertAlmostEqual(level, 17.7, 1)
        self.assertAlmostEqual(level * sqrt(0.6), 13.7, 1)
        self.assertAlmostEqual(sqrt(0.6), 0.775, 3)
        self.assertEqual(20 * R, 12)


class OtherSeries(unittest.TestCase):
    def test_harmonic(self):
        for n, quoted in ((100, 41), (1000, 60), (10_000, 78)):
            exact = 8 * (log(n) + np.euler_gamma + 1 / (2 * n))
            self.assertLess(abs(exact - quoted), 0.6)
            self.assertAlmostEqual(note.amounts(note.harmonic, n)[-1], exact, 3)
        self.assertEqual(round(8 * log(10)), 18)
        for k in range(1, 8):  # each block of the grouping is more than one half
            self.assertGreater(sum(F(1, i) for i in range(2**k + 1, 2 ** (k + 1) + 1)), F(1, 2))
        self.assertEqual(note.harmonic(99), 0.01)

    def test_squares_and_area(self):
        k, x = sp.symbols("k x", positive=True)
        self.assertEqual(sp.summation(1 / k**2, (k, 1, sp.oo)), sp.pi**2 / 6)
        self.assertAlmostEqual(8 * pi**2 / 6, 13.2, 1)
        self.assertAlmostEqual(pi**2 / 6, 1.64, 2)
        self.assertEqual(sp.integrate(x**-3, (x, 1, sp.oo)), sp.Rational(1, 2))
        self.assertEqual(sp.integrate(1 / x, (x, 1, sp.oo)), sp.oo)

    def test_order_matters(self):
        n = np.arange(1, 400_001)
        self.assertAlmostEqual(np.sum(np.where(n % 2, 1, -1) / n), 0.693, 3)
        odd, even = iter(range(1, 10**7, 2)), iter(range(2, 10**7, 2))
        total = 0.0
        for _ in range(100_000):
            total += 1 / next(odd) - 1 / next(even) - 1 / next(even)
        self.assertAlmostEqual(total, 0.347, 3)
        self.assertAlmostEqual(total, log(2) / 2, 4)

    def test_table(self):
        n = sp.symbols("n", positive=True, integer=True)
        self.assertEqual(sp.limit((n**2 + 1) / (n**4 + 3) * n**2, n, sp.oo), 1)
        ratio = 1000**1000 / 1001**1000
        self.assertAlmostEqual(ratio, 1 / e, 3)
        self.assertAlmostEqual(1 / e, 0.37, 2)
        self.assertEqual([2 * k + 3 for k in (1, 2, 3)], [5, 7, 9])

    def test_nines(self):
        self.assertEqual(F(9, 10) / (1 - F(1, 10)), 1)


class RandomInput(unittest.TestCase):
    def test_variance(self):
        self.assertEqual(1 / (1 - F(36, 100)), F(15625, 10_000))
        self.assertEqual(sqrt(1.5625), 1.25)
        self.assertEqual(1 / (1 - R), F(5, 2))
        impulse = np.zeros(200)
        impulse[0] = 1
        weights = lfilter([1], [1, -0.6], impulse)
        self.assertAlmostEqual(weights.sum(), 2.5)
        self.assertAlmostEqual((weights**2).sum(), 1.5625)
        self.assertAlmostEqual((weights[4:] ** 2).sum(), 0.36**4 / 0.64)

    def test_printed_code(self):
        rng = np.random.default_rng(1)
        x = np.zeros(20_000)
        for _ in range(40):
            x = 8 + 0.6 * x + rng.normal(0, 1, 20_000)
        self.assertEqual(f"{x.mean():.2f} {x.std():.2f}", "20.00 1.24")

    def test_days_for_variance(self):
        self.assertTrue(0.36**5 < 0.01 < 0.36**4)
        self.assertTrue(0.9801**230 < 0.01 < 0.9801**229)

    def test_inverse(self):
        theta, n = 0.6, 7
        w = np.random.default_rng(2).normal(size=50)
        x = w[1:] + theta * w[:-1]
        partial = sum((-theta) ** k * x[-1 - k] for k in range(n + 1))
        self.assertAlmostEqual(w[-1], partial + (-theta) ** (n + 1) * w[-1 - n - 1])

    def test_square_root_weights(self):
        k = np.arange(100_000)
        self.assertGreater((1 / np.sqrt(k + 1)).sum(), 600)
        np.testing.assert_allclose((1 / np.sqrt(k + 1)) ** 2, note.harmonic(k))


if __name__ == "__main__":
    unittest.main()

"""Recompute the numbers quoted in the note on joint distributions."""

import unittest
from fractions import Fraction as F

import numpy as np
import sympy as sp
from load import load
from scipy.stats import multivariate_normal, norm

note = load("joint_distributions_and_covariance/joint_distributions")
P = {(0, 0): F(4, 10), (0, 1): F(1, 10), (1, 0): F(2, 10), (1, 1): F(3, 10)}


def mean(g):
    return sum(q * g(x, y) for (x, y), q in P.items())


class Cafe(unittest.TestCase):
    def test_table_in_script(self):
        for cell, q in P.items():
            self.assertAlmostEqual(note.CAFE[cell], float(q))
        self.assertEqual(sum(P.values()), 1)

    def test_events_and_margins(self):
        self.assertEqual(P[0, 1] + P[1, 0] + P[1, 1], F(6, 10))
        self.assertEqual(mean(lambda x, y: x), F(1, 2))
        self.assertEqual(mean(lambda x, y: y), F(4, 10))
        px, py = note.marginals(note.CAFE)
        np.testing.assert_allclose(px, [0.5, 0.5])
        np.testing.assert_allclose(py, [0.6, 0.4])

    def test_same_margins(self):
        for q in (0, 0.2, 0.3, 0.4):
            p = note.table_with_overlap(q)
            self.assertTrue((p > -1e-12).all())
            np.testing.assert_allclose(p.sum(axis=1), [0.5, 0.5])
            np.testing.assert_allclose(p.sum(axis=0), [0.6, 0.4])
        for q in (-0.01, 0.41):
            self.assertTrue((note.table_with_overlap(q) < 0).any())
        np.testing.assert_allclose(note.table_with_overlap(0.2), np.outer([0.5, 0.5], [0.6, 0.4]))

    def test_conditionals(self):
        self.assertEqual(P[1, 1] / (P[0, 1] + P[1, 1]), F(3, 4))
        self.assertEqual(P[0, 1] / (P[0, 1] + P[1, 1]), F(1, 4))
        self.assertEqual(P[1, 1] / (P[1, 0] + P[1, 1]), F(6, 10))
        self.assertEqual(P[0, 1] / (P[0, 0] + P[0, 1]), F(2, 10))
        self.assertEqual(F(3, 4) * F(4, 10) / F(1, 2), F(6, 10))
        self.assertEqual(F(2, 10) * F(1, 2) + F(6, 10) * F(1, 2), F(4, 10))

    def test_receipt(self):
        first = mean(lambda x, y: 3 * x + 4 * y)
        square = mean(lambda x, y: (3 * x + 4 * y) ** 2)
        self.assertEqual((first, square, square - first**2), (F(31, 10), F(181, 10), F(849, 100)))
        self.assertEqual(9 * F(1, 4) + 16 * F(4, 10) * F(6, 10), F(609, 100))
        self.assertEqual(mean(lambda x, y: x * y) - F(1, 2) * F(4, 10), F(1, 10))

    def test_cdf(self):
        self.assertEqual(P[0, 0] + P[0, 1], F(1, 2))


class Arrivals(unittest.TestCase):
    x, y = sp.symbols("x y", positive=True)

    def test_probability_and_margins(self):
        x, y = self.x, self.y
        quarter = sp.Rational(1, 4)
        apart = sp.integrate(2, (y, 0, x - quarter), (x, quarter, 1))
        self.assertEqual(1 - apart, sp.Rational(7, 16))
        self.assertEqual(float(sp.Rational(7, 16)), 0.4375)
        self.assertEqual(sp.integrate(2, (y, 0, x), (x, 0, 1)), 1)
        self.assertEqual(sp.integrate(2 * x**2, (x, 0, 1)), sp.Rational(2, 3))
        self.assertEqual(sp.integrate(2 * y * (1 - y), (y, 0, 1)), sp.Rational(1, 3))
        self.assertEqual(sp.integrate(y / x, (y, 0, x)), x / 2)
        product = sp.integrate(2 * x * y, (y, 0, x), (x, 0, 1))
        self.assertEqual(product, quarter)
        self.assertEqual(product - sp.Rational(2, 9), sp.Rational(1, 36))

    def test_cdf_and_rectangle(self):
        for a, b in ((0.75, 0.5), (0.5, 0.25), (0.9, 0.9)):
            s = self.y
            area = 2 * sp.integrate(a - s, (s, 0, b))
            self.assertAlmostEqual(float(area), note.arrival_cdf(a, b))
        corners = [note.arrival_cdf(*c) for c in ((0.75, 0.5), (0.5, 0.5), (0.75, 0.25), (0.5, 0.25))]
        np.testing.assert_allclose(corners, [0.5, 0.25, 0.3125, 0.1875])
        self.assertAlmostEqual(note.rectangle(note.arrival_cdf, 0.5, 0.75, 0.25, 0.5), 2 / 16)

    def test_simulation(self):
        times = np.random.default_rng(1).random((400_000, 2))
        self.assertAlmostEqual(np.mean(np.ptp(times, axis=1) < 0.25), 0.4375, delta=0.004)
        self.assertAlmostEqual(np.cov(times.max(axis=1), times.min(axis=1))[0, 1], 1 / 36, delta=0.0005)

    def test_question_densities(self):
        x, y = self.x, self.y
        self.assertEqual(sp.integrate(4 * x * y, (y, 0, 1)), 2 * x)
        self.assertEqual(sp.integrate(8 * x * y, (y, 0, x), (x, 0, 1)), 1)
        self.assertEqual(sp.integrate(8 * x * y, (y, 0, x)), 4 * x**3)
        self.assertEqual(sp.expand(sp.integrate(8 * x * y, (x, y, 1)) - 4 * y * (1 - y**2)), 0)


class Normal(unittest.TestCase):
    def test_density_formula(self):
        exact = multivariate_normal([0, 0], [[1, 0.6], [0.6, 1]])
        for u, v in ((0, 0), (1, -0.5), (2, 1.2)):
            formula = norm.pdf(u) * norm.pdf(v, 0.6 * u, 0.8)
            self.assertAlmostEqual(exact.pdf([u, v]), formula, places=12)

    def test_marks(self):
        self.assertEqual(note.conditional_normal(80), (72, 8))
        self.assertAlmostEqual(norm.sf(2), 0.023, places=3)
        self.assertAlmostEqual(norm.sf(80, 72, 8), 0.159, places=3)

    def test_uncorrelated_but_dependent(self):
        rng = np.random.default_rng(2)
        u = rng.normal(size=200_000)
        v = u * rng.choice([-1, 1], size=u.size)
        self.assertLess(abs(np.corrcoef(u, v)[0, 1]), 0.02)
        np.testing.assert_array_equal(abs(u), abs(v))


if __name__ == "__main__":
    unittest.main()

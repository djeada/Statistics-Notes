"""Recalculate the numbers in notes/probability/geometric_probability.md."""

import unittest
from fractions import Fraction as F
from math import acos, asin, cos, pi, sin, sqrt

import numpy as np
import sympy as sp
from load import load
from scipy.integrate import dblquad, quad

note = load("probability/geometric_probability")
QUARTER = F(1, 4)


class Meeting(unittest.TestCase):
    def test_uniform(self):
        # Integrate the length of the band over the first arrival instead of subtracting triangles.
        x = sp.symbols("x")
        quarter = sp.Rational(1, 4)
        band = (
            sp.integrate(x + quarter, (x, 0, quarter))
            + sp.integrate(2 * quarter, (x, quarter, 1 - quarter))
            + sp.integrate(1 - x + quarter, (x, 1 - quarter, 1))
        )
        self.assertEqual(band, sp.Rational(7, 16))
        self.assertEqual(note.meeting(QUARTER), F(7, 16))
        self.assertAlmostEqual(7 / 16, 0.438, 2)
        self.assertAlmostEqual(1 - sqrt(0.5), 0.293, 3)
        self.assertAlmostEqual(60 * (1 - sqrt(0.5)), 17.6, 1)

    def test_triangular_density(self):
        def f(x):
            return 4 * x if x < 0.5 else 4 * (1 - x)

        grid = [(0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1)]
        volume = sum(
            dblquad(lambda y, x: f(x) * f(y), a, b, lambda x: x, lambda x: min(1, x + 0.25), epsabs=1e-10)[0]
            for a, b in grid
        )
        self.assertAlmostEqual(2 * volume, 115 / 192, 6)
        self.assertEqual(note.meeting_triangular(QUARTER), F(115, 192))
        self.assertAlmostEqual(115 / 192, 0.599, 3)

    def test_three_friends(self):
        # The range of n uniform numbers has the distribution function n w^(n-1) - (n-1) w^n.
        w = QUARTER
        self.assertEqual(3 * w**2 - 2 * w**3, F(5, 32))
        self.assertEqual(3 * F(3, 4) * w**2 + w**3, F(9, 64) + F(1, 64))
        self.assertEqual(2 * w - w**2, F(7, 16))
        self.assertEqual(2 * F(3, 4) * w + F(1, 16), F(7, 16))
        self.assertAlmostEqual(5 / 32, 0.156, 3)


class Corner(unittest.TestCase):
    def area(self, r):
        top = [sqrt(r * r - 1)] if 1 < r < sqrt(2) else None
        return quad(lambda x: min(1, sqrt(max(r * r - x * x, 0))), 0, min(r, 1), points=top)[0]

    def test_against_integral(self):
        for r in (0.3, 0.8, 1.0, 1.1, 1.2, 1.3, 1.41):
            self.assertAlmostEqual(note.near_corner(r), self.area(r), 6)
            if r > 1:  # the form of the older version of this note
                older = r * r * (asin(1 / r) - pi / 4) + sqrt(r * r - 1)
                self.assertAlmostEqual(note.near_corner(r), older, 12)
        self.assertEqual(note.near_corner(1.5), 1)
        self.assertAlmostEqual(note.near_corner(1.4142135), 1, 6)

    def test_quoted(self):
        self.assertAlmostEqual(0.16 * pi, 0.503, 3)
        self.assertAlmostEqual(pi / 4, 0.785, 3)
        self.assertAlmostEqual(sqrt(0.44), 0.6633, 4)
        self.assertAlmostEqual(acos(1 / 1.2), 0.5857, 4)
        self.assertAlmostEqual(pi / 2 - 2 * acos(1 / 1.2), 0.3994, 4)
        self.assertAlmostEqual(0.72 * (pi / 2 - 2 * acos(1 / 1.2)), 0.2876, 4)
        self.assertAlmostEqual(self.area(1.2), 0.951, 3)


class Needle(unittest.TestCase):
    def test_probability(self):
        for needle in (0.5, 5 / 6, 1.0, 2.0):
            share = quad(lambda a, k=needle: min(k / 2 * sin(a), 0.5), 0, pi / 2, limit=200)[0] / (pi / 4)
            self.assertAlmostEqual(note.buffon(needle), share, 6)
        self.assertAlmostEqual(note.buffon(1), 0.637, 3)
        self.assertAlmostEqual(note.buffon(2), 0.837, 3)
        self.assertAlmostEqual(4 / pi, 1.27, 2)

    def test_mean_number_of_crossings(self):
        rng = np.random.default_rng(6)
        n = 400_000
        for needle in (0.7, 2.0):
            center, angle = rng.uniform(0, 1, n), rng.uniform(0, pi, n)
            reach = needle / 2 * np.sin(angle)
            crossings = np.floor(center + reach) - np.floor(center - reach)
            self.assertAlmostEqual(crossings.mean() * pi / (2 * needle), 1, 2)
            self.assertAlmostEqual(np.mean(crossings > 0), note.buffon(needle), 2)

    def test_needles_in_the_figure(self):
        _, cy, _, dy, hit = note.floor_needles()
        nearest = np.abs(cy - np.round(cy))
        self.assertEqual((np.sum(dy >= nearest), hit.sum(), hit.size), (39, 39, 60))

    def test_simulation_in_the_text(self):
        distance, angle = note.throw_needles(10_000, 3)
        hits = int(np.sum(distance < 0.5 * np.sin(angle)))
        self.assertEqual(hits, 6437)
        self.assertAlmostEqual(20_000 / hits, 3.107, 3)
        # Standard error of the estimate, by repeating the experiment.
        counts = np.random.default_rng(9).binomial(10_000, 2 / pi, 20_000)
        self.assertAlmostEqual(np.std(20_000 / counts), 0.024, 3)

    def test_lazzarini(self):
        self.assertEqual(F(5, 3) * F(3408, 1808), F(355, 113))
        self.assertAlmostEqual(355 / 113, 3.1415929, 7)
        self.assertLess(abs(355 / 113 - pi), 3e-7)
        self.assertAlmostEqual(note.buffon(5 / 6), 0.53, 2)
        counts = np.random.default_rng(9).binomial(3408, 5 / (3 * pi), 20_000)
        self.assertAlmostEqual(np.std(5680 / counts), 0.05, 2)
        self.assertAlmostEqual(5680 / 1807 - 5680 / 1808, 0.002, 3)


class Chords(unittest.TestCase):
    def test_exact(self):
        side, radius = 1 / 2, sqrt(3) / 2  # chords are longer if the distance is below these
        laws = {
            "two random endpoints": (lambda t: 2 / pi * asin(t), 1 / 3, 0.667),
            "random point on a radius": (lambda t: t, 1 / 2, 0.866),
            "random midpoint": (lambda t: t * t, 1 / 4, 0.750),
        }
        rng = np.random.default_rng(12)
        for method, (law, longer_side, longer_radius) in laws.items():
            self.assertAlmostEqual(law(side), longer_side)
            self.assertAlmostEqual(note.CHORDS[method], longer_side)
            self.assertAlmostEqual(law(radius), longer_radius, 3)
            distance, _ = note.random_chords(method, 200_000, rng)
            for t in (0.2, side, radius):
                self.assertAlmostEqual(np.mean(distance < t), law(t), 2)
        self.assertAlmostEqual(2 * sqrt(1 - side**2), sqrt(3))
        self.assertAlmostEqual(2 * sqrt(1 - radius**2), 1)

    def test_endpoints_directly(self):
        a, b = np.random.default_rng(13).uniform(0, 2 * pi, (2, 300_000))
        length = np.hypot(np.cos(a) - np.cos(b), np.sin(a) - np.sin(b))
        self.assertAlmostEqual(np.mean(length > sqrt(3)), 1 / 3, 2)
        self.assertAlmostEqual(np.mean(length > 1), 2 / 3, 2)

    def test_straws(self):
        # Long straws on a floor of side 20, circle of radius 1 anywhere near the middle.
        rng = np.random.default_rng(14)
        x, y = rng.uniform(-10, 10, (2, 600_000))
        angle = rng.uniform(0, pi, x.size)
        for center in ((0, 0), (1.5, -1)):
            distance = np.abs((x - center[0]) * np.sin(angle) - (y - center[1]) * np.cos(angle))
            close = np.hypot(x - center[0], y - center[1]) < 8
            hits = distance[close & (distance < 1)]
            self.assertAlmostEqual(np.mean(hits < 0.5), 1 / 2, 1)
        self.assertAlmostEqual(cos(pi / 3), 0.5)


if __name__ == "__main__":
    unittest.main()

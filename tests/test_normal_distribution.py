"""Recalculate the numbers in notes/random_variables_and_distributions/continuous/normal_distribution.md."""

import unittest
from statistics import NormalDist

import numpy as np
import sympy as sp
from load import load
from scipy import integrate, stats

note = load("random_variables_and_distributions/normal_distribution")
Z = NormalDist()  # the standard library as a second route to scipy


class Derivation(unittest.TestCase):
    def test_only_the_square_gives_circles(self):
        """f(x) f(y) at (r, 0) and at 45 degrees agree for the normal curve only."""
        for power, equal in ((1, False), (2, True), (4, False)):
            diagonal = 1 / np.sqrt(2)
            on_axis, turned = 1.0, 2 * diagonal**power
            self.assertEqual(bool(np.isclose(on_axis, turned)), equal)

    def test_symbolic(self):
        x, t = sp.symbols("x t", real=True)
        s = sp.symbols("sigma", positive=True)
        m = sp.symbols("mu", real=True)
        whole = (x, -sp.oo, sp.oo)
        self.assertEqual(sp.integrate(sp.exp(-(x**2) / 2), whole), sp.sqrt(2 * sp.pi))
        f = sp.exp(-((x - m) ** 2) / (2 * s**2)) / (s * sp.sqrt(2 * sp.pi))
        self.assertEqual(sp.simplify(sp.integrate(f, whole)), 1)
        self.assertEqual(sp.simplify(sp.integrate(x * f, whole)), m)
        self.assertEqual(sp.simplify(sp.integrate((x - m) ** 2 * f, whole)), s**2)
        phi = f.subs({m: 0, s: 1})
        self.assertEqual(sp.integrate(x**4 * phi, whole), 3)
        self.assertEqual(sp.simplify(sp.integrate(sp.exp(t * x) * phi, whole)), sp.exp(t**2 / 2))
        self.assertEqual(sp.simplify(sp.diff(phi, x, 2) - (x**2 - 1) * phi), 0)

    def test_constants(self):
        self.assertEqual(round((2 * np.pi) ** 0.5, 3), 2.507)
        self.assertEqual(round(Z.pdf(0), 3), 0.399)
        self.assertEqual(round(Z.pdf(1) / Z.pdf(0), 2), 0.61)
        self.assertEqual(round(Z.pdf(2) / Z.pdf(0), 2), 0.14)
        for x in (-3, 0.4, 7):
            self.assertAlmostEqual(note.density(x, 2, 1.5), NormalDist(2, 1.5).pdf(x), 12)
            self.assertAlmostEqual(note.cdf(x, 2, 1.5), NormalDist(2, 1.5).cdf(x), 12)


class Coffee(unittest.TestCase):
    def test_too_light(self):
        self.assertEqual(round(NormalDist(505, 4).cdf(500), 4), 0.1056)
        self.assertEqual((500 - 505) / 4, -1.25)

    def test_needed_mean(self):
        self.assertEqual(round(Z.inv_cdf(0.01), 3), -2.326)
        for sd, quoted in ((4, 509.31), (2, 504.65)):
            self.assertEqual(round(note.needed_mean(sd), 2), quoted)
            self.assertAlmostEqual(NormalDist(quoted, sd).cdf(500), 0.01, 4)
        self.assertEqual(round(509.31 - 504.65, 2), 4.66)  # 4.653 unrounded
        saving = note.needed_mean(4) - note.needed_mean(2)
        self.assertEqual(round(saving, 2), 4.65)
        self.assertEqual(round(saving * 100_000 / 1000), 465)

    def test_box(self):
        self.assertEqual(round(4 * 10**0.5, 1), 12.6)
        self.assertEqual(round(5000 + 2.326 * 12.65), 5029)
        self.assertAlmostEqual(NormalDist(5029.4, 4 * 10**0.5).cdf(5000), 0.01, 3)
        bags = np.random.default_rng(3).normal(505, 4, (200_000, 10)).sum(axis=1)
        self.assertAlmostEqual(bags.std(), 12.65, 1)


class Simulation(unittest.TestCase):
    def test_code_block(self):
        rng = np.random.default_rng(2)
        r = np.sqrt(-2 * np.log(1 - rng.random(200_000)))
        angle = 2 * np.pi * rng.random(200_000)
        x, y = r * np.cos(angle), r * np.sin(angle)
        printed = (x.std(), np.corrcoef(x, y)[0, 1], np.mean(abs(x) < 1), np.mean(r < 1))
        self.assertEqual([f"{v:.3f}" for v in printed], ["1.002", "0.002", "0.683", "0.394"])
        self.assertGreater(stats.kstest(x, "norm").pvalue, 0.01)

    def test_exact_shares(self):
        self.assertEqual(round(2 * Z.cdf(1) - 1, 2), 0.68)
        inside = integrate.quad(lambda r: r * np.exp(-r * r / 2), 0, 1)[0]
        self.assertEqual(round(inside, 2), 0.39)
        # R^2 is chi-square with 2 degrees of freedom, R^2 / 2 is exponential with rate 1
        for r in (0.5, 1, 2):
            self.assertAlmostEqual(stats.chi2(2).sf(r * r), np.exp(-r * r / 2), 12)
            self.assertAlmostEqual(stats.expon.sf(r * r / 2), np.exp(-r * r / 2), 12)


class Tails(unittest.TestCase):
    def test_table(self):
        heavy = stats.t(3)
        for k, normal, student in ((2, 22, 25), (3, 370, 72), (4, 16_000, 160), (5, 1_700_000, 310)):
            self.assertAlmostEqual(1 / (2 * stats.norm.sf(k)) / normal, 1, delta=0.03)
            tail = 2 * integrate.quad(heavy.pdf, k * 3**0.5, np.inf)[0]
            self.assertAlmostEqual(1 / tail / student, 1, delta=0.02)
        self.assertAlmostEqual(heavy.var(), 3)

    def test_five(self):
        self.assertGreater(stats.t(3).sf(5 * 3**0.5) / stats.norm.sf(5), 5000)
        years = 1 / (2 * stats.norm.sf(5)) / 365.25
        self.assertTrue(4600 < years < 5000)

    def test_negative_values(self):
        self.assertEqual(round(NormalDist(10, 10).cdf(0), 2), 0.16)


class Questions(unittest.TestCase):
    def test_scores(self):
        self.assertEqual(round(1 - NormalDist(70, 10).cdf(85), 3), 0.067)
        self.assertEqual(round(1 - NormalDist(70, 10).cdf(100), 4), 0.0013)
        self.assertEqual(round(1 - NormalDist(90, 10).cdf(100), 2), 0.16)

    def test_two_bags(self):
        difference = NormalDist(505, 4) - NormalDist(505, 4)
        self.assertEqual(round(difference.stdev, 2), 5.66)
        self.assertEqual(round(10 / difference.stdev, 2), 1.77)
        self.assertEqual(round(2 * difference.cdf(-10), 3), 0.077)

    def test_two_machines(self):
        first, second = NormalDist(500, 4), NormalDist(520, 4)
        share = (first.cdf(512) - first.cdf(508) + second.cdf(512) - second.cdf(508)) / 2
        self.assertEqual(round(share, 3), 0.021)
        sd = (4**2 + 10**2) ** 0.5
        self.assertEqual(round(sd, 1), 10.8)
        self.assertEqual(round(2 / sd, 3), 0.186)
        normal = 2 * Z.cdf(2 / sd) - 1
        self.assertEqual(round(normal, 2), 0.15)
        self.assertAlmostEqual(normal / share, 7, 0)


if __name__ == "__main__":
    unittest.main()

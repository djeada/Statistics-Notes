"""Recalculate the numbers quoted in the note on difference equations."""

import cmath
import math
import unittest
import warnings

import numpy as np
import statsmodels.api as sm
import sympy as sp
from load import ROOT, load
from scipy.signal import lfilter
from statsmodels.tsa.arima_process import ArmaProcess

NOTE = (ROOT / "notes/time_series/difference_equations.md").read_text()
note = load("time_series/difference_equations")


def setUpModule():
    """statsmodels 0.15 announces a new return type for yule_walker."""
    warnings.filterwarnings("ignore", category=FutureWarning)


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


def push(phi, steps):
    """Response to a single push, from the filter code of scipy."""
    return lfilter([1], np.r_[1, -np.asarray(phi)], np.eye(1, steps)[0])


class Push(Quoted):
    def test_values(self):
        x = push((1.5, -0.75), 24)
        for t, text in enumerate(("1", "1.5", "1.5", "1.125", "0.563", "0", "-0.422", "-0.633", "-0.633")):
            self.quoted(x[t], text)
        self.quoted(x[9], "-0.475")
        self.quoted(x[10], "-0.237")
        np.testing.assert_allclose(x[[5, 11, 17, 23]], 0, atol=1e-12)
        t = np.arange(24)
        closed = 0.75 ** (t / 2) * np.sin(np.radians(30 * (t + 1))) / 0.5
        np.testing.assert_allclose(x, closed, atol=1e-12)
        np.testing.assert_allclose(note.recursion((1.5, -0.75), (0, 1), 25)[1:], x, atol=1e-12)


class FirstOrder(Quoted):
    def test_medicine(self):
        x = [10.0]
        for _ in range(3):
            x.append(0.7 * x[-1] + 2)
        self.quoted(x[1], "9")
        self.quoted(x[2], "8.3")
        self.quoted(x[3], "7.81")
        self.quoted(2 / 0.3, "6.67")
        self.assertAlmostEqual(x[3], 20 / 3 + 0.7**3 * (10 - 20 / 3))
        self.quoted(0.7**10, "0.03")


class SecondOrder(Quoted):
    def solve(self, phi1, phi2, x0, x1):
        """Solution found by sympy as a function of t."""
        t, y = sp.Symbol("t", integer=True), sp.Function("y")
        rule = y(t + 2) - phi1 * y(t + 1) - phi2 * y(t)
        return t, sp.rsolve(rule, y(t), {y(0): x0, y(1): x1})

    def test_real_roots(self):
        t, solution = self.solve(5, -6, 4, 10)
        self.assertEqual(sp.simplify(solution - 2 * 2**t - 2 * 3**t), 0)
        self.assertEqual(solution.subs(t, 2), 26)

    def test_double_root(self):
        half = sp.Rational(1, 2)
        t, solution = self.solve(1, -half * half, 1, 1)
        self.assertEqual(sp.simplify(solution - (1 + t) * half**t), 0)
        self.assertEqual([float(solution.subs(t, k)) for k in range(5)], [1, 1, 0.75, 0.5, 0.3125])

    def test_complex_roots(self):
        r = (1.5 + cmath.sqrt(1.5**2 - 4 * 0.75)) / 2
        size, angle = cmath.polar(r)
        self.quoted(r.imag, "0.433")
        self.quoted(size, "0.866")
        self.assertAlmostEqual(math.degrees(angle), 30)
        self.assertAlmostEqual(note.polar((1.5, -0.75))[2], 12)

    def test_unstable(self):
        self.quoted(max(abs(np.roots([1, -0.5, -0.6]))), "1.06")
        x = push((0.5, 0.6), 60)
        self.assertAlmostEqual(x[-1] / x[-2], 1.064, delta=0.001)


class Autocorrelations(Quoted):
    def test_example(self):
        rho = ArmaProcess([1, -1.5, 0.75], [1]).acf(37)
        for h, text in (
            (1, "0.857"),
            (2, "0.536"),
            (3, "0.161"),
            (4, "-0.161"),
            (5, "-0.362"),
            (6, "-0.422"),
        ):
            self.quoted(rho[h], text)
        np.testing.assert_allclose(note.acf_ar2((1.5, -0.75), 36), rho, atol=1e-9)
        closed, b = note.acf_closed((1.5, -0.75), 36)
        self.quoted(b, "0.247")
        np.testing.assert_allclose(closed, rho, atol=1e-9)

    def test_simulated_cycle(self):
        gaps = np.diff(note.upward_crossings(note.simulate((1.5, -0.75), 200, seed=2)))
        self.assertEqual((gaps.min(), gaps.max()), (5, 15))

    def test_sunspots(self):
        spots = sm.datasets.sunspots.load_pandas().data["SUNACTIVITY"]
        r = sm.tsa.acf(spots, nlags=11)
        self.quoted(r[1], "0.820")
        self.quoted(r[2], "0.451")
        phi = sm.regression.linear_model.yule_walker(spots, order=2, method="mle")[0]
        self.quoted(phi[0], "1.375")
        self.quoted(phi[1], "-0.677")
        root = np.roots([1, -phi[0], -phi[1]])[0]
        self.quoted(abs(root), "0.823")
        self.quoted(math.degrees(abs(np.angle(root))), "33.3")
        self.quoted(2 * math.pi / abs(np.angle(root)), "10.8")
        self.quoted(ArmaProcess([1, -phi[0], -phi[1]], [1]).acf(12)[11], "0.12")
        self.quoted(r[11], "0.65")


class Questions(Quoted):
    def test_golden_ratio(self):
        x = [2, 3]
        while len(x) < 8:
            x.append(x[-1] + x[-2])
        self.assertEqual(x, [2, 3, 5, 8, 13, 21, 34, 55])
        self.quoted(55 / 34, "1.6176")
        self.quoted((1 + math.sqrt(5)) / 2, "1.618")
        self.quoted((1 - math.sqrt(5)) / 2, "-0.618")

    def test_strong_damping(self):
        root = np.roots([1, -0.6, 0.2])[0]
        angle = abs(np.angle(root))
        self.quoted(abs(root), "0.447")
        self.quoted(math.cos(angle), "0.671")
        self.quoted(math.degrees(angle), "47.9")
        self.quoted(2 * math.pi / angle, "7.5")
        self.quoted(abs(root) ** (2 * math.pi / angle), "0.002")

    def test_dose(self):
        self.quoted(8 * 0.3, "2.4")
        x = 2.4
        for _ in range(5):
            x = 0.7 * x + 2.4
        self.quoted(x - 8, "-0.94")

    def test_design(self):
        phi1, phi2 = 2 * 0.95 * math.cos(2 * math.pi / 7), -(0.95**2)
        self.quoted(phi1, "1.185")
        self.quoted(phi2, "-0.9025")
        self.quoted(math.cos(2 * math.pi / 7), "0.6235")
        self.quoted(360 / 7, "51.4")
        self.quoted(2 * math.cos(2 * math.pi / 7), "1.247")
        self.assertAlmostEqual(note.polar((phi1, phi2))[2], 7)


if __name__ == "__main__":
    unittest.main()

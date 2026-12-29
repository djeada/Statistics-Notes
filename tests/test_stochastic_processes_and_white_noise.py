"""Recalculate the numbers in notes/time_series/stochastic_processes_and_white_noise.md."""

import re
import unittest
from fractions import Fraction as F
from itertools import product

import numpy as np
import statsmodels.api as sm
import sympy as sp
from load import ROOT, load
from scipy import integrate, stats
from statsmodels.tsa.stattools import acf

NAME = "time_series/stochastic_processes_and_white_noise"
note = load(NAME)


def mean(values):
    values = [F(v) for v in values]
    return sum(values) / len(values)


class Cafe(unittest.TestCase):
    def setUp(self):
        self.rows = [(a, a + b, a + b + c) for a, b, c in product([1, -1], repeat=3)]

    def test_table_in_the_note(self):
        text = (ROOT / "notes" / f"{NAME}.md").read_text().replace("−", "-").replace("*", "")
        lines = re.findall(
            r"^\| ([+-]1), ([+-]1), ([+-]1) \| (-?\d) \| (-?\d) \| (-?\d) \|$", text, re.MULTILINE
        )
        printed = [tuple(int(v) for v in line) for line in lines]
        errors = list(product([1, -1], repeat=3))
        self.assertEqual(printed, [e + r for e, r in zip(errors, self.rows, strict=True)])
        self.assertEqual(note.balances(note.histories()).tolist(), [list(r) for r in self.rows])

    def test_moments(self):
        days = list(zip(*self.rows, strict=True))
        self.assertEqual([mean(d) for d in days], [0, 0, 0])
        self.assertEqual([mean(v * v for v in d) for d in days], [1, 2, 3])
        products = [b * c for _, b, c in self.rows]
        self.assertEqual(products, [6, 2, 0, 0, 0, 0, 2, 6])
        self.assertEqual(mean(products), 2)
        self.assertEqual(self.rows[1], (1, 2, 1))
        self.assertAlmostEqual(float(mean(self.rows[1])), 1.33, 2)

    def test_conditions(self):
        after = [r[2] for r in self.rows if r[:2] == (1, 2)]
        self.assertEqual((sorted(after), mean(after)), ([1, 3], 2))
        plus = [r[2] for r in self.rows if r[0] == 1]
        self.assertEqual(plus, [3, 1, 1, -1])
        self.assertEqual((mean(plus), mean((v - 1) ** 2 for v in plus)), (1, 2))

    def test_question_three(self):
        joint = {}
        for a, b, c in product([1, -1], repeat=3):
            joint[a * b, b * c] = joint.get((a * b, b * c), 0) + F(1, 8)
        self.assertEqual(set(joint.values()), {F(1, 4)})
        self.assertEqual(len(joint), 4)


class ThreeNoises(unittest.TestCase):
    def test_product(self):
        normal = [stats.norm.moment(k) for k in range(5)]
        self.assertAlmostEqual(normal[4], 3)
        second_moment = normal[2] * normal[4] * normal[2]
        variance_of_square = normal[4] ** 2 - 1
        self.assertAlmostEqual(second_moment, 3)
        self.assertAlmostEqual(variance_of_square, 8)
        self.assertAlmostEqual((second_moment - 1) / variance_of_square, 0.25)
        x = note.product_noise(1_000_000, np.random.default_rng(21))
        self.assertAlmostEqual(x.var(), 1, 1)
        self.assertAlmostEqual(np.corrcoef(x[1:], x[:-1])[0, 1], 0, 2)
        self.assertAlmostEqual(np.corrcoef(x[1:] ** 2, x[:-1] ** 2)[0, 1], 0.25, 1)

    def test_rule(self):
        values = [sp.Rational(3, 10)]
        for _ in range(5):
            values.append(2 * values[-1] ** 2 - 1)
        self.assertEqual([round(float(v), 3) for v in values], [0.3, -0.82, 0.345, -0.762, 0.162, -0.948])
        np.testing.assert_allclose(note.rule_noise(6), [float(v) for v in values])
        # with y = cos(a) the rule doubles the angle: no correlation at any distance
        for h in range(1, 7):
            area = integrate.quad(lambda a, k=2**h: np.cos(a) * np.cos(k * a), 0, np.pi, limit=200)[0]
            self.assertAlmostEqual(area, 0, 9)
            area = integrate.quad(lambda a, k=2**h: np.cos(a) ** 2 * np.cos(k * a) ** 2, 0, np.pi, limit=200)[
                0
            ]
            self.assertAlmostEqual(area / np.pi, 0.25, 9)  # the squares are uncorrelated too

    def test_simulated_series(self):
        band = 1.96 / np.sqrt(2000)
        for name, x, _ in note.noises():
            np.testing.assert_allclose(note.autocorrelations(x, 6), acf(x, nlags=6)[1:])
            self.assertLess(abs(acf(x, nlags=1)[1]), band)
            square = acf(x**2, nlags=1)[1]
            if name.startswith("product"):
                self.assertAlmostEqual(square, 0.25, 2)
            else:
                self.assertLess(abs(square), band)

    def test_false_alarms(self):
        self.assertAlmostEqual(note.outside_band(note.independent_noise), 0.05, delta=0.01)
        self.assertAlmostEqual(note.outside_band(note.product_noise), 0.26, delta=0.01)
        # theory: the standard deviation is sqrt(3/n) instead of sqrt(1/n)
        self.assertAlmostEqual(2 * stats.norm.sf(1.96 / np.sqrt(3)), 0.26, 2)


class Nile(unittest.TestCase):
    def test_autocorrelations(self):
        data = sm.datasets.nile.load_pandas().data.set_index("year")["volume"].loc[1899:]
        r = acf(data, nlags=10)[1:]
        self.assertEqual(len(data), 72)
        self.assertEqual(round(data.mean()), 850)
        printed = [0.18, 0.02, -0.08, -0.30, -0.14, 0.05, -0.01, 0.21, -0.04, -0.06]
        np.testing.assert_allclose(r, printed, atol=0.0051)
        self.assertAlmostEqual(1.96 / np.sqrt(72), 0.23, 2)
        self.assertEqual(np.sum(np.abs(r) > 1.96 / np.sqrt(72)), 1)


if __name__ == "__main__":
    unittest.main()

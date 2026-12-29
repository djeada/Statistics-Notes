"""Recalculate the numbers quoted in the note on the backward shift operator."""

import re
import unittest

import numpy as np
import pandas as pd
import statsmodels.api as sm
import sympy as sp
from load import ROOT, load
from statsmodels.tsa.arima_process import ArmaProcess

NOTE = (ROOT / "notes/time_series/backward_shift_operator.md").read_text()
note = load("time_series/backward_shift_operator")
B = sp.Symbol("B")
CO2 = sm.datasets.co2.load_pandas().data["co2"].resample("MS").mean().interpolate()


def coefficients(expression):
    return [float(c) for c in reversed(sp.Poly(sp.expand(expression), B).all_coeffs())]


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


class SmallSeries(Quoted):
    def row(self, name):
        cells = re.search(rf"^\| {re.escape(name)} \|(.*)\|$", NOTE, re.MULTILINE).group(1).split("|")
        return [float(c.replace("−", "-")) for c in cells if c.strip()]

    def test_table(self):
        x = pd.Series(self.row("$x_t$"))
        self.assertEqual(list(x), [8, 10, 13, 12, 15])
        for name, z in (
            ("$Bx_t$", x.shift(1)),
            ("$(1-B)x_t$", x.diff()),
            ("$(1-B)^2x_t$", x.diff().diff()),
            ("$(1-B^2)x_t$", x.diff(2)),
        ):
            self.assertEqual(self.row(name), list(z.dropna()))
        np.testing.assert_allclose(note.apply(note.times([1, -1], [1, -1]), x), x.diff().diff().dropna())

    def test_products(self):
        self.assertEqual(coefficients((1 - B) ** 2), [1, -2, 1])
        self.assertEqual(sp.expand((1 - B) * (1 + B)), 1 - B**2)
        both = coefficients((1 - B) * (1 - B**12))
        self.assertEqual(both, [1, -1] + [0] * 10 + [-1, 1])
        self.assertEqual(list(note.times([1, -1], note.seasonal(12))), both)
        year = sum(B**k for k in range(12))
        self.assertEqual(sp.expand((1 - B) * year), 1 - B**12)


class CarbonDioxide(Quoted):
    def test_december(self):
        now, month, year, both = (CO2[d].iloc[0] for d in ("2001-12", "2001-11", "2000-12", "2000-11"))
        for value, text in ((now, "371.02"), (month, "369.375"), (year, "369.440"), (both, "368.125")):
            self.quoted(value, text)
        self.quoted(now - month, "1.645")
        self.quoted(year - both, "1.315")
        self.quoted(now - month - year + both, "0.330")

    def test_transformations(self):
        for z, text in (
            (CO2, "17.1"),
            (CO2.diff(), "1.19"),
            (CO2.diff(12), "0.67"),
            (CO2.diff(12).diff(), "0.41"),
            (CO2.diff(12).diff(12), "0.93"),
        ):
            self.quoted(z.std(), text)
        rise = CO2.diff(12)
        self.quoted(rise["1960":"1969"].mean(), "0.86")
        self.quoted(rise["1992":"2001"].mean(), "1.53")
        self.quoted(rise.min(), "-0.4")
        self.quoted(rise.max(), "3.8")
        np.testing.assert_allclose(
            note.apply(note.times([1, -1], note.seasonal(12)), CO2), CO2.diff(12).diff().dropna(), atol=1e-9
        )

    def test_noise(self):
        w = np.random.default_rng(8).normal(size=400_000)
        self.assertAlmostEqual(np.var(np.diff(w)), 2, delta=0.03)
        self.assertAlmostEqual(np.var(np.diff(w, 2)), 6, delta=0.1)


class Division(Quoted):
    def test_factors(self):
        self.assertEqual(
            sp.nsimplify(sp.expand((1 - sp.Rational(8, 10) * B) * (1 + sp.Rational(3, 10) * B))),
            1 - B / 2 - sp.Rational(24, 100) * B**2,
        )
        zeros = sorted(np.roots([-0.24, -0.5, 1]))
        self.quoted(zeros[1], "1.25")
        self.quoted(zeros[0], "-3.33")

    def test_weights(self):
        process = ArmaProcess([1, -0.5, -0.24], [1])
        self.assertTrue(process.isstationary)
        weights = process.arma2ma(5)
        for k, text in ((1, "0.5"), (2, "0.49"), (3, "0.365"), (4, "0.3001")):
            self.quoted(weights[k], text)
        np.testing.assert_allclose(note.inverse([1, -0.5, -0.24], 5), weights)

    def test_intercept(self):
        self.assertAlmostEqual((1 - 0.5 - 0.24) * 100, 26)

    def test_adding_up(self):
        self.assertEqual(8 + 2 + 3 - 1 + 3, 15)


class Questions(unittest.TestCase):
    def test_week(self):
        self.assertEqual(coefficients((1 - B) * (1 - B**7)), [1, -1, 0, 0, 0, 0, 0, -1, 1])
        sales = pd.Series(np.tile([5, 3, 3, 4, 6, 9, 0], 5) + 2.0 * np.repeat(range(5), 7))
        z = sales.diff(7).diff()
        self.assertEqual(z.isna().sum(), 8)
        self.assertTrue((z.dropna() == 0).all())

    def test_rolling_average(self):
        x = pd.Series(np.random.default_rng(1).normal(size=30))
        change = x.rolling(4).mean().diff().dropna()
        np.testing.assert_allclose(change, (x.diff(4) / 4).dropna(), atol=1e-12)

    def test_common_factor(self):
        for phi in (0.5, 0.9):
            np.testing.assert_allclose(
                ArmaProcess([1, -phi], [1, -phi]).arma2ma(6), [1, 0, 0, 0, 0, 0], atol=1e-12
            )

    def test_square(self):
        t = sp.Symbol("t")
        self.assertEqual(sp.expand(t**2 - 2 * (t - 1) ** 2 + (t - 2) ** 2), 2)


if __name__ == "__main__":
    unittest.main()

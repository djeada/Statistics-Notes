"""Recalculate the numbers quoted in the note on the Yule-Walker equations."""

import contextlib
import io
import math
import re
import unittest
import warnings
from fractions import Fraction

import numpy as np
import statsmodels.api as sm
from load import ROOT, load
from statsmodels.regression.linear_model import yule_walker
from statsmodels.tsa.ar_model import AutoReg
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.arima_process import ArmaProcess
from statsmodels.tsa.stattools import levinson_durbin, pacf

NOTE = (ROOT / "notes/time_series/yule_walker_equations.md").read_text()
note = load("time_series/yule_walker_equations")
SPOTS = sm.datasets.sunspots.load_pandas().data["SUNACTIVITY"].to_numpy()


def setUpModule():
    """statsmodels 0.15 announces a new return type; the first two results stay where they are."""
    warnings.filterwarnings("ignore", category=FutureWarning)


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


class Example(Quoted):
    def test_forward(self):
        process = ArmaProcess([1, -0.6, 0.2], [1])
        rho = process.acf(4)
        for h, text in ((1, "0.5"), (2, "0.1"), (3, "-0.04")):
            self.quoted(rho[h], text)
        self.quoted(process.acovf(1)[0], "1.39")
        self.quoted(1 / process.acovf(1)[0], "0.72")

    def test_recursion_by_hand(self):
        rho = [Fraction(1), Fraction(1, 2), Fraction(1, 10), Fraction(-4, 100)]
        first, share = rho[1], 1 - rho[1] ** 2
        self.assertEqual(share, Fraction(3, 4))
        second = (rho[2] - first * rho[1]) / share
        self.assertEqual(second, Fraction(-1, 5))
        corrected = first - second * first
        self.assertEqual(corrected, Fraction(3, 5))
        share *= 1 - second**2
        self.assertEqual(share, Fraction(72, 100))
        self.assertEqual(rho[3] - corrected * rho[2] - second * rho[1], 0)

    def test_code_block(self):
        block = next(b for b in re.findall(r"```python\n(.*?)```", NOTE, re.DOTALL) if "def levinson" in b)
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exec(block, {})  # noqa: S102
        self.assertIn("2 [ 0.6 -0.2] 0.72", printed.getvalue())


class Sunspots(Quoted):
    def test_one_and_two_lags(self):
        r = sm.tsa.acf(SPOTS, nlags=2)
        self.quoted(r[1], "0.820")
        self.quoted(r[2], "0.451")
        self.quoted(r[1] ** 2, "0.673")
        self.quoted(SPOTS.var(), "1631")
        self.quoted(SPOTS.var() * (1 - r[1] ** 2), "534")
        for order, text in ((1, "23.1"), (2, "17.0")):
            result = yule_walker(SPOTS, order=order, method="mle")
            phi = result[0]
            self.quoted(result[1], text)
        self.quoted(phi[0], "1.375")
        self.quoted(phi[1], "-0.677")
        self.quoted((0.451 - 0.673) / (1 - 0.673), "-0.68")
        self.quoted(0.820 * 1.68, "1.38")

    def test_recursion(self):
        r = note.acf(SPOTS, 15)
        steps = note.levinson(r)
        for k in (1, 4, 9):
            self.assertAlmostEqual(steps[k - 1][1] * SPOTS.var(), levinson_durbin(SPOTS - SPOTS.mean(), k)[0])
            np.testing.assert_allclose(steps[k - 1][0], np.linalg.solve(*self.system(r, k)))
        newest = [phi[-1] for phi, _ in steps]
        np.testing.assert_allclose(newest, pacf(SPOTS, nlags=15, method="ywm")[1:])
        self.assertTrue(all(0.165 < value < 0.25 for value in newest[5:9]))
        self.assertTrue(all(abs(value) < 0.1115 for value in newest[9:]))
        self.quoted(SPOTS.std(), "40.4")
        self.quoted(SPOTS.std() * math.sqrt(steps[8][1]), "15.3")

    @staticmethod
    def system(r, k):
        return [[r[abs(i - j)] for j in range(k)] for i in range(k)], r[1 : k + 1]

    def test_methods(self):
        rows = {
            name: [float(v.replace("−", "-")) for v in values]
            for name, *values in re.findall(
                r"^\| ([A-Z][\w -]+) \| ([\d.]+) \| (−[\d.]+) \|$", NOTE, re.MULTILINE
            )
        }
        self.assertEqual(len(rows), 3)
        fits = {
            "Yule-Walker": yule_walker(SPOTS, order=2, method="mle")[0],
            "Least squares": AutoReg(SPOTS, 2).fit().params[1:],
            "Maximum likelihood": ARIMA(SPOTS, order=(2, 0, 0)).fit().params[1:3],
        }
        for name, values in fits.items():
            np.testing.assert_allclose(rows[name], values, atol=5.1e-4)
        np.testing.assert_allclose(note.least_squares(SPOTS, 2), fits["Least squares"])
        for error in AutoReg(SPOTS, 2).fit().bse[1:]:
            self.quoted(error, "0.04")

    def test_padding_with_zeros(self):
        z = np.r_[0, 0, SPOTS - SPOTS.mean(), 0, 0]
        fit = sm.OLS(z[2:], np.column_stack([z[1:-1], z[:-2]])).fit()
        np.testing.assert_allclose(fit.params, yule_walker(SPOTS, order=2, method="mle")[0])


class Simulation(Quoted):
    def test_short_series(self):
        self.quoted(2 * 0.95 * math.cos(math.radians(30)), "1.645")
        self.quoted(-(0.95**2), "-0.9025")
        result = note.compare(50)
        self.quoted(result["Yule-Walker"][:, 1].mean(), "-0.76")
        self.quoted(result["least squares"][:, 1].mean(), "-0.88")
        self.assertAlmostEqual(result["Burg"][:, 1].mean(), result["least squares"][:, 1].mean(), delta=0.005)
        size = {name: np.array([note.largest_root(phi) for phi in v]) for name, v in result.items()}
        self.quoted(size["Yule-Walker"].mean(), "0.87")
        self.assertEqual((np.sum(size["Yule-Walker"] >= 1), np.sum(size["Burg"] >= 1)), (0, 0))
        self.assertAlmostEqual(np.mean(size["least squares"] >= 1), 0.01, delta=0.005)

    def test_never_unstable(self):
        rng = np.random.default_rng(0)
        for _ in range(300):
            x = np.cumsum(rng.normal(size=rng.integers(5, 30))) * np.exp(rng.normal())
            phi, _ = note.solve(note.acf(x, 3), 3)
            self.assertLess(note.largest_root(phi), 1)


class Questions(Quoted):
    def test_two_correlations(self):
        phi = np.linalg.solve([[1, 0.6], [0.6, 1]], [0.6, 0.5])
        self.quoted(phi[1], "0.219")
        self.quoted(phi[0], "0.469")
        self.quoted(1 - phi @ [0.6, 0.5], "0.609")

    def test_impossible(self):
        for phi1, phi2, rho in ((3, 2, -3), (0.5, 2, -0.5)):
            self.assertAlmostEqual(phi1 / (1 - phi2), rho)
            self.assertGreater(note.largest_root((phi1, phi2)), 1)
        self.quoted(note.largest_root((3, 2)), "3.56")
        self.quoted(0.5 * -0.5 + 2, "1.75")

    def test_eight_days(self):
        x = np.array([3, 5, 4, 6, 8, 7, 5, 2.0])
        self.quoted(yule_walker(x, order=1, method="mle")[0][0], "0.29")
        self.quoted(np.polyfit(x[:-1], x[1:], 1)[0], "0.40")

    def test_sensitivity(self):
        def fit(r2):
            return np.linalg.solve([[1, 0.99], [0.99, 1]], [0.99, r2])

        change = (fit(0.981) - fit(0.980)).round(3)
        self.assertAlmostEqual(change[1], 0.05, delta=0.001)
        self.assertAlmostEqual(change[0], -0.05, delta=0.001)
        self.quoted(0.99**2, "0.9801")


if __name__ == "__main__":
    unittest.main()

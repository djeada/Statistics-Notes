"""Recalculate the numbers quoted in the note on moving average models."""

import math
import unittest

import numpy as np
import statsmodels.api as sm
from load import ROOT, load
from scipy.optimize import brentq, minimize_scalar
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.arima_process import ArmaProcess

NOTE = (ROOT / "notes/time_series/moving_average_models.md").read_text()
note = load("time_series/moving_average_models")
FLOW = sm.datasets.nile.load_pandas().data["volume"].to_numpy()


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


class Brook(Quoted):
    def test_levels_and_reconstruction(self):
        rain = [2, -1, 0, 1, -1]
        level = [10 + w + 0.5 * before for w, before in zip(rain, [0, *rain], strict=False)]
        self.assertIn("12, 10, 9.5, 11 and 9.5", NOTE)
        self.assertEqual(level, [12, 10, 9.5, 11, 9.5])
        self.assertEqual(list(note.moving_average(rain, [0.5], 10)), level)
        shocks = [0.0]
        for x in level:
            shocks.append(x - 10 - 0.5 * shocks[-1])
        self.assertEqual(shocks[1:], rain)
        self.assertEqual(10 + 0.5 * rain[-1], 9.5)
        self.quoted(math.sqrt(1.25), "1.12")

    def test_covariances(self):
        for theta, texts in (([0.5], ("1.25", "0.5")), ([0.7, -0.35], ("1.6125", "0.455", "-0.35"))):
            exact = ArmaProcess([1], np.r_[1, theta]).acovf(5)
            for value, text in zip(exact, texts, strict=False):
                self.quoted(value, text)
            np.testing.assert_allclose(exact[len(theta) + 1 :], 0, atol=1e-12)
            np.testing.assert_allclose(note.acovf(theta, 4), exact, atol=1e-12)
        w = np.random.default_rng(3).normal(size=400_002)
        x = w[2:] + 0.7 * w[1:-1] - 0.35 * w[:-2]
        self.assertAlmostEqual(np.mean(x[1:] * x[:-1]), 0.455, delta=0.01)


class Limit(Quoted):
    def test_half(self):
        theta = np.linspace(-20, 20, 40_001)
        rho = theta / (1 + theta**2)
        self.assertAlmostEqual(rho.max(), 0.5)
        self.assertAlmostEqual(theta[np.argmax(rho)], 1)
        self.assertAlmostEqual(note.rho1(0.5), 0.4)
        self.assertAlmostEqual(note.rho1(2), 0.4)


class Nile(Quoted):
    def test_estimates(self):
        x = np.diff(FLOW)
        self.assertEqual(len(x), 99)
        r = sm.tsa.acf(x, nlags=1)[1]
        self.quoted(r, "-0.40")
        self.quoted(brentq(lambda t: t / (1 + t * t) - r, -1, 0), "-0.50")

        def squares(theta):
            total, w = 0.0, 0.0
            for value in x:
                w = value - theta * w
                total += w * w
            return total

        self.quoted(minimize_scalar(squares, bounds=(-0.99, 0.5), method="bounded").x, "-0.75")
        self.assertAlmostEqual(squares(-0.6), note.squares(x, -0.6), delta=1e-3)
        fit = ARIMA(x, order=(0, 0, 1), trend="n").fit()
        self.quoted(fit.params[0], "-0.73")
        self.assertEqual(round(fit.params[1], -2), 20600)
        self.assertEqual(FLOW[-1], 740)
        self.quoted(740 + fit.forecast(1)[0], "798")
        self.quoted(fit.forecast(1)[0], "58.4")
        self.quoted(1 + fit.params[0], "0.27")
        np.testing.assert_allclose(fit.forecast(3)[1:], 0, atol=1e-9)
        # The level model gives nearly the same forecast, and it stays there.
        level = ARIMA(FLOW, order=(0, 1, 1)).fit().forecast(3)
        np.testing.assert_allclose(level, 740 + fit.forecast(1)[0], atol=0.3)

    def test_exponential_smoothing(self):
        """The same forecast as simple exponential smoothing with weight 1 + theta."""
        theta = ARIMA(np.diff(FLOW), order=(0, 0, 1), trend="n").fit().params[0]
        level = FLOW[0]
        for value in FLOW[1:]:
            level += (1 + theta) * (value - level)
        self.assertAlmostEqual(level, 798.4, delta=0.1)

    def test_simulation(self):
        by_rho, usable, by_squares = note.compare_estimators()
        self.quoted(by_squares.std(), "0.08")
        self.assertTrue(1.7 < by_rho.std() / by_squares.std() < 2)
        self.assertAlmostEqual(1 - usable, 1 / 3, delta=0.02)
        self.assertGreater(by_rho.mean(), -0.65)
        # Asymptotic standard error of the maximum likelihood estimate.
        self.assertAlmostEqual(by_squares.std(), math.sqrt((1 - 0.73**2) / 99), delta=0.015)


class Smoother(Quoted):
    def test_nine_values(self):
        rho = ArmaProcess([1], np.ones(9)).acf(12)
        np.testing.assert_allclose(rho[:10], 1 - np.arange(10) / 9, atol=1e-12)
        self.quoted(rho[1], "0.89")
        np.testing.assert_allclose(rho[9:], 0, atol=1e-12)


class Questions(Quoted):
    def test_first_autocorrelation(self):
        n = 6
        a = (-1.0) ** np.arange(n)
        matrix = np.eye(n) + 0.62 * (np.eye(n, k=1) + np.eye(n, k=-1))
        self.assertLess(a @ matrix @ a, 0)

    def test_week(self):
        rho = ArmaProcess([1], np.ones(7)).acf(9)
        self.quoted(rho[1], "0.86")
        self.assertAlmostEqual(rho[7], 0)

    def test_equal_weights(self):
        gamma = ArmaProcess([1], [1, 0.4, 0.4]).acovf(4)
        self.quoted(gamma[0], "1.32")
        self.quoted(gamma[1], "0.56")
        self.quoted(gamma[1] / gamma[0], "0.424")
        self.quoted(gamma[2] / gamma[0], "0.303")

    def test_operator(self):
        w = np.random.default_rng(6).normal(size=200_000)
        setting, deviation = 0.0, []
        for value in w:
            deviation.append(setting + value)
            setting -= deviation[-1]
        x = np.array(deviation)
        np.testing.assert_allclose(x[1:], w[1:] - w[:-1], atol=1e-9)
        self.assertAlmostEqual(x.var(), 2, delta=0.02)
        self.assertAlmostEqual(np.corrcoef(x[:-1], x[1:])[0, 1], -0.5, delta=0.01)


if __name__ == "__main__":
    unittest.main()

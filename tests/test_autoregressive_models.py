"""Recalculate the numbers quoted in the note on autoregressive models."""

import math
import re
import unittest

import numpy as np
import statsmodels.api as sm
from load import ROOT, load
from scipy.signal import lfilter
from statsmodels.tsa.ar_model import AutoReg
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.arima_process import ArmaProcess

NOTE = (ROOT / "notes/time_series/autoregressive_models.md").read_text()
note = load("time_series/autoregressive_models")
SPOTS = sm.datasets.sunspots.load_pandas().data["SUNACTIVITY"].to_numpy()


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


class OneLag(Quoted):
    def test_moments(self):
        self.assertAlmostEqual(1.5 / 0.3, 5)
        process = ArmaProcess([1, -0.7], [1])
        self.assertAlmostEqual(2.04 * process.acovf(1)[0], 4)
        self.assertAlmostEqual(note.variance_ar1(0.7, 2.04), 4)
        np.testing.assert_allclose(process.acf(6), 0.7 ** np.arange(6))
        x = lfilter([1], [1, -0.7], np.random.default_rng(4).normal(0, math.sqrt(2.04), 400_000))
        self.assertAlmostEqual(x.var(), 4, delta=0.05)
        self.quoted(math.log(0.5) / math.log(0.7), "1.9")
        self.quoted(math.log(0.5) / math.log(0.95), "13.5")

    def test_forecasts(self):
        x = [2.0]
        for _ in range(3):
            x.append(1.5 + 0.7 * x[-1])
        self.quoted(x[1], "2.9")
        self.quoted(x[2], "3.53")
        self.quoted(x[3], "3.97")
        np.testing.assert_allclose(note.forecast_ar1(2, 3), x[1:])
        w = np.random.default_rng(9).normal(0, math.sqrt(2.04), (400_000, 2))
        self.quoted(math.sqrt(2.04), "1.43")
        two = (0.7 * w[:, 0] + w[:, 1]).std()
        self.assertAlmostEqual(two, note.error_sd(0.7, 2.04, 2)[1], delta=0.01)
        self.quoted(note.error_sd(0.7, 2.04, 2)[1], "1.74")
        self.assertAlmostEqual(note.error_sd(0.7, 2.04, 60)[-1], 2)


class TwoLags(Quoted):
    def test_triangle_against_roots(self):
        for phi1 in np.linspace(-2.45, 2.45, 50):
            for phi2 in np.linspace(-1.45, 1.45, 30):
                fades = np.abs(np.roots([1, -phi1, -phi2])).max() < 1
                self.assertEqual(note.stationary((phi1, phi2)), fades, (phi1, phi2))

    def test_periods_in_the_figure(self):
        for phi, low, high in (((1.5, -0.75), 11.99, 12.01), ((-1, -0.6), 2.7, 2.8)):
            angle = np.angle(np.roots([1, -phi[0], -phi[1]])[0])
            self.assertTrue(low < 2 * math.pi / abs(angle) < high)

    def test_variance(self):
        process = ArmaProcess([1, -1.5, 0.75], [1])
        self.quoted(process.acovf(1)[0], "8.6")
        rho = process.acf(3)
        self.quoted(rho[1], "0.857")
        self.quoted(rho[2], "0.536")
        self.quoted(1.5 * rho[1], "1.286")
        self.quoted(0.75 * rho[2], "0.402")
        self.quoted(1 / process.acovf(1)[0], "0.116")
        self.assertAlmostEqual(note.variance_ar2((1.5, -0.75), 1), process.acovf(1)[0])


class Estimation(Quoted):
    def test_eight_days(self):
        x = np.array([3, 5, 4, 6, 8, 7, 5, 2])
        fit = sm.OLS(x[1:], sm.add_constant(x[:-1])).fit()
        self.quoted(fit.params[0], "3.10")
        self.quoted(fit.params[1], "0.40")
        self.quoted(fit.bse[1], "0.48")

    def test_bias(self):
        for n, text in ((30, "0.59"), (300, "0.69")):
            self.quoted(note.estimates(n).mean(), text)
        # Second route: other noise, fitted one by one.
        rng = np.random.default_rng(21)
        slopes = []
        for _ in range(4000):
            x = lfilter([1], [1, -0.7], rng.normal(size=130))[100:]
            slopes.append(np.polyfit(x[:-1], x[1:], 1)[0])
        self.assertAlmostEqual(np.mean(slopes), 0.59, delta=0.01)
        self.quoted(-(1 + 3 * 0.7) / 30, "-0.10")
        self.quoted(-(1 + 3 * 0.7) / 300, "-0.01")

    def test_two_constants(self):
        fit = AutoReg(SPOTS, 2).fit().params
        for value, text in zip(fit, ("14.91", "1.39", "-0.69"), strict=True):
            self.quoted(value, text)
        exact = ARIMA(SPOTS, order=(2, 0, 0)).fit().params
        for value, text in zip(exact, ("49.75", "1.39", "-0.69", "274.73"), strict=True):
            self.quoted(value, text)

    def test_order_table(self):
        rows = re.findall(r"^\| (\d+) \| ([\d.]+) \| (\d+) \| (\d+) \|$", NOTE, re.MULTILINE)
        self.assertEqual([int(r[0]) for r in rows], [1, 2, 3, 8, 9, 10])
        aic, bic = {}, {}
        y = SPOTS[12:]
        for lags in range(1, 13):
            columns = np.column_stack([SPOTS[12 - k : len(SPOTS) - k] for k in range(1, lags + 1)])
            fit = sm.OLS(y, sm.add_constant(columns)).fit()
            # The noise variance counts as one more parameter.
            aic[lags], bic[lags] = fit.aic + 2, fit.bic + math.log(len(y))
            for row in rows:
                if int(row[0]) == lags:
                    self.quoted(math.sqrt(fit.ssr / len(y)), row[1])
                    self.quoted(aic[lags], row[2])
                    self.quoted(bic[lags], row[3])
        self.assertEqual(min(aic, key=aic.get), 9)
        self.assertEqual(min(bic, key=bic.get), 9)


class Sunspots(Quoted):
    def forecast(self, lags, k):
        """Least squares and step by step forecasting without AutoReg."""
        x = SPOTS[:k]
        rows = np.column_stack([np.ones(k - lags)] + [x[lags - j : k - j] for j in range(1, lags + 1)])
        beta = np.linalg.lstsq(rows, x[lags:], rcond=None)[0]
        path = list(x)
        for _ in range(20):
            path.append(beta[0] + sum(beta[j] * path[-j] for j in range(1, lags + 1)))
        return np.array(path[k:])

    def test_from_1988(self):
        later = SPOTS[289:]
        self.assertEqual(len(later), 20)
        for lags, text in ((9, "15"), (2, "30")):
            guess = self.forecast(lags, 289)
            np.testing.assert_allclose(guess, note.sunspot_forecast(lags)[0], rtol=1e-6)
            self.assertIn(f"{text} with {'nine lags' if lags == 9 else 'two'}", NOTE)
            self.assertEqual(round(math.sqrt(np.mean((guess - later) ** 2))), int(text))
        self.assertEqual(round(math.sqrt(np.mean((SPOTS[:289].mean() - later) ** 2))), 53)
        self.assertEqual(round(note.sunspot_forecast(9)[1].min()), -54)

    def test_many_starts(self):
        errors = {lags: [] for lags in (0, 2, 9)}
        for k in range(201, 290):
            for lags in (2, 9):
                errors[lags].append(self.forecast(lags, k) - SPOTS[k : k + 20])
            errors[0].append(SPOTS[:k].mean() - SPOTS[k : k + 20])
        rmse = {lags: math.sqrt(np.mean(np.square(e))) for lags, e in errors.items()}
        self.assertEqual([round(rmse[lags]) for lags in (9, 2, 0)], [34, 48, 52])
        self.assertIn("34 with nine lags, 48 with two, and 52 for the mean", NOTE)
        by_step = np.sqrt(np.mean(np.square(errors[9]), axis=0))
        self.assertEqual((round(by_step[0]), round(by_step[-1])), (18, 39))
        self.assertIn("from 18 after one year to 39 after twenty", NOTE)

    def test_rise_and_fall(self):
        change = np.diff(SPOTS)
        self.assertEqual((np.sum(change > 0), np.sum(change < 0)), (127, 180))
        self.assertIn("127 years and down in 180", NOTE)


class Questions(Quoted):
    def test_two_lags(self):
        x = [5, 10]
        for _ in range(3):
            x.append(3 + 0.6 * x[-1] - 0.2 * x[-2])
        np.testing.assert_allclose(x[2:], [8, 5.8, 4.88])
        self.assertAlmostEqual(3 / 0.6, 5)
        self.assertTrue(np.iscomplex(np.roots([1, -0.6, 0.2])).all())

    def test_pairs(self):
        self.assertEqual(
            [ArmaProcess([1, -a, -b], [1]).isstationary for a, b in ((0.4, 0.5), (0.7, 0.4), (-1.2, -0.5))],
            [True, False, True],
        )

    def test_nile(self):
        flow = sm.datasets.nile.load_pandas().data["volume"].to_numpy()
        c, phi = AutoReg(flow, 1).fit().params
        self.quoted(c, "452.8")
        self.quoted(phi, "0.504")
        self.quoted(c / (1 - phi), "913")
        self.assertEqual(flow[-1], 740)
        self.quoted(flow[28:].mean(), "850")

    def test_every_second_day(self):
        self.quoted(2.04 * 1.49, "3.04")
        self.assertAlmostEqual(2.04 * 1.49 / (1 - 0.49**2), 4)


if __name__ == "__main__":
    unittest.main()

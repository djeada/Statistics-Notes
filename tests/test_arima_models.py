"""Recalculate the numbers quoted in the note on ARIMA models."""

import math
import re
import unittest
import warnings

import numpy as np
from load import ROOT, load
from statsmodels.datasets import co2
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.arima_process import ArmaProcess
from statsmodels.tsa.statespace.sarimax import SARIMAX

NOTE = (ROOT / "notes/time_series/arima_models.md").read_text()
note = load("time_series/arima_models")

FULL = co2.load_pandas().data["co2"].resample("MS").mean()["1965":]
TRAIN, LATER = FULL[:"1991"], FULL["1992":].to_numpy()
AIRLINE = SARIMAX(TRAIN, order=(0, 1, 1), seasonal_order=(0, 1, 1, 12)).fit(disp=0)
THETA, SEASONAL, VARIANCE = AIRLINE.params


def rmse(e):
    return math.sqrt(np.mean(np.square(e)))


def correlation(z, h):
    d = z - z.mean()
    return (d[h:] @ d[:-h]) / (d @ d)


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


class Differences(Quoted):
    def test_record(self):
        self.assertEqual((len(TRAIN), len(LATER), FULL.isna().sum()), (324, 120, 0))
        by_month = TRAIN.groupby(TRAIN.index.month).mean()
        self.assertEqual((by_month.idxmax(), by_month.idxmin()), (5, 10))

    def test_four_months(self):
        dec, jan = FULL["1990-12-01"], FULL["1991-01-01"]
        dec2, jan2 = FULL["1991-12-01"], FULL["1992-01-01"]
        for value, text in ((dec, "354.14"), (jan, "354.68"), (dec2, "355.02"), (jan2, "355.90")):
            self.quoted(value, text)
        for value, text in ((jan2 - dec2, "0.88"), (jan2 - jan, "1.22"), (jan - dec, "0.54")):
            self.quoted(value, text)
        self.quoted((jan2 - dec2) - (jan - dec), "0.34")

    def test_table(self):
        both = TRAIN.diff().diff(12)
        columns = [TRAIN, TRAIN.diff(), TRAIN.diff(12), both, both.diff()]
        spread = re.search(r"^\| standard deviation \(ppm\) \|(.*)\|$", NOTE, re.MULTILINE)[1]
        lag = re.search(r"^\| autocorrelation at lag 1 \|(.*)\|$", NOTE, re.MULTILINE)[1]
        for z, s, r in zip(columns, spread.split("|"), lag.split("|"), strict=True):
            z = z.dropna().to_numpy()
            self.assertAlmostEqual(z.std(ddof=1), float(s.strip(" *")), delta=0.0051)
            self.assertAlmostEqual(correlation(z, 1), float(r.strip(" $")), delta=0.0051)

    def test_too_many_differences(self):
        w = np.random.default_rng(1).normal(size=200_000)
        self.assertAlmostEqual(np.diff(w).var(), 2, delta=0.03)
        self.assertAlmostEqual(correlation(np.diff(w), 1), -0.5, delta=0.01)
        walk = np.random.default_rng(2).normal(size=300).cumsum()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            theta = ARIMA(np.diff(walk, 2), order=(0, 0, 1), trend="n").fit().params[0]
        self.assertLess(theta, -0.95)


class Mixture(Quoted):
    def test_arma(self):
        process = ArmaProcess([1, -0.7], [1, 0.2])
        for value, text in zip(process.arma2ma(4), ("1", "0.9", "0.63", "0.441"), strict=True):
            self.quoted(value, text)
        for value, text in zip(process.acovf(2), ("2.588", "2.012"), strict=True):
            self.quoted(value, text)
        for value, text in zip(process.acf(4)[1:], ("0.777", "0.544", "0.381"), strict=True):
            self.quoted(value, text)

    def test_measured_with_error(self):
        # Autocovariances of x_t - phi x_{t-1} from those of an AR(1) plus noise.
        phi, noise = 0.8, 0.5
        gamma = phi ** np.arange(6) / (1 - phi**2) + noise * (np.arange(6) == 0)
        z = [(1 + phi**2) * gamma[h] - phi * (gamma[h + 1] + gamma[abs(h - 1)]) for h in range(5)]
        self.assertAlmostEqual(z[1], -phi * noise)
        np.testing.assert_allclose(z[2:], 0, atol=1e-12)

    def test_redundant(self):
        np.testing.assert_allclose(ArmaProcess([1, -0.5], [1, -0.5]).arma2ma(6), [1, 0, 0, 0, 0, 0])


class Model(Quoted):
    def test_coefficients(self):
        for value, text in zip(AIRLINE.params, ("-0.3847", "-0.8332", "0.0925"), strict=True):
            self.quoted(value, text)
        self.quoted(math.sqrt(VARIANCE), "0.304")
        self.quoted(1 + THETA, "0.615")
        self.quoted(THETA * SEASONAL, "0.321")

    def test_autocorrelations(self):
        z = TRAIN.diff().diff(12).dropna().to_numpy()
        for lag, text in ((1, "0.29"), (11, "0.21"), (12, "0.43"), (13, "0.06")):
            self.quoted(abs(correlation(z, lag)), text)
        band = 1.96 / math.sqrt(len(z))
        self.assertEqual([h for h in range(1, 26) if abs(correlation(z, h)) > band], [1, 11, 12])
        ma = np.polymul([1, *[0] * 11, SEASONAL][::-1], [THETA, 1])[::-1]
        theory = ArmaProcess([1], ma).acf(20)
        one, twelve = THETA / (1 + THETA**2), SEASONAL / (1 + SEASONAL**2)
        expected = np.zeros(20)
        expected[[0, 1, 11, 12, 13]] = 1, one, one * twelve, twelve, one * twelve
        np.testing.assert_allclose(theory, expected, atol=1e-12)
        np.testing.assert_allclose(
            note.moving_average_acf(note.moving_average(THETA, SEASONAL), 19), theory, atol=1e-12
        )

    def test_next_value(self):
        w = AIRLINE.resid
        now, year, before = w["1991-12-01"], w["1991-01-01"], w["1990-12-01"]
        for value, text in ((now, "0.052"), (year, "-0.467"), (before, "0.272")):
            self.quoted(value, text)
        self.quoted(355.02 + 354.68 - 354.14, "355.56")
        self.quoted(SEASONAL * year, "0.39")
        self.quoted(355.56 - 0.385 * 0.052 + 0.833 * 0.467 + 0.321 * 0.272, "356.02")
        self.quoted(AIRLINE.forecast(1).iloc[0], "356.02")


class Widening(Quoted):
    def test_first_order(self):
        self.quoted(0.8**2 * 5, "3.2")
        self.quoted(3.2 - 1.96 * math.sqrt(1.64), "0.69")
        self.quoted(3.2 + 1.96 * math.sqrt(1.64), "5.71")
        self.quoted(1 / (1 - 0.64), "2.78")
        # Two steps of the process started at 5, simulated.
        w = np.random.default_rng(5).normal(size=(2, 400_000))
        x = 0.8 * (0.8 * 5 + w[0]) + w[1]
        self.assertAlmostEqual(x.mean(), 3.2, delta=0.01)
        self.assertAlmostEqual(x.var(), 1.64, delta=0.02)

    def test_other_models(self):
        w = np.random.default_rng(6).normal(size=(200_000, 11))
        # ARIMA(0,1,1) with theta = -0.6, ten steps, all noise before the origin zero.
        steps = w[:, 1:] - 0.6 * np.c_[np.zeros(len(w)), w[:, 1:-1]]
        self.assertAlmostEqual(steps.sum(axis=1).var(), 1 + 9 * 0.4**2, delta=0.05)
        self.assertAlmostEqual(note.standard_errors(note.impulse([1], [1, -0.6], 10), 1)[-1] ** 2, 2.44)
        np.testing.assert_allclose(note.impulse([2, -1], [1], 6), [1, 2, 3, 4, 5, 6])

    def test_co2(self):
        se = AIRLINE.get_forecast(120).se_mean.to_numpy()
        self.quoted(se[0], "0.304")
        self.quoted(se[1], "0.357")
        self.quoted(se[11], "0.69")
        self.quoted(0.304 * math.sqrt(1 + 11 * 0.615**2), "0.69")
        self.quoted(se[119], "3.7")
        weights = note.impulse(note.AIRLINE_AR, note.moving_average(THETA, SEASONAL), 120)
        np.testing.assert_allclose(weights[1:12], 1 + THETA)
        self.quoted(weights[12], "0.782")
        self.quoted(0.615 + 1 - 0.833, "0.782")
        np.testing.assert_allclose(note.standard_errors(weights, math.sqrt(VARIANCE)), se, rtol=1e-4)


class Orders(Quoted):
    def test_table(self):
        rows = re.findall(
            r"^\| \$\((\d),1,(\d)\)\((\d),1,(\d)\)_\{12\}\$ \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|$",
            NOTE,
            re.MULTILINE,
        )
        self.assertEqual(len(rows), 4)
        for p, q, big_p, big_q, aic, pvalue, error in rows:
            order = (int(p), 1, int(q)), (int(big_p), 1, int(big_q), 12)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                model = ARIMA(TRAIN, order=order[0], seasonal_order=order[1]).fit()
            self.assertAlmostEqual(model.aic, float(aic), delta=0.11)
            used = sum(map(int, (p, q, big_p, big_q)))
            found = acorr_ljungbox(model.resid.iloc[13:], lags=[24], model_df=used).lb_pvalue.iloc[0]
            self.assertAlmostEqual(found, float(pvalue), delta=0.51 * 10.0 ** -len(pvalue.partition(".")[2]))
            e = LATER - model.forecast(120).to_numpy()
            self.assertAlmostEqual(rmse(e), float(error), delta=0.012)
            if p == big_p == "1" and q == "0":
                self.quoted(e[-1], "4.5")
        self.assertEqual(round(233.1 - 162.7), 70)

    def test_constant(self):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            y = np.random.default_rng(8).normal(0.5, 1, 400).cumsum()
            plain = ARIMA(y, order=(1, 1, 0)).fit()
            self.assertEqual(plain.param_names, ["ar.L1", "sigma2"])
            far = plain.forecast(50)
            self.assertAlmostEqual(far[-1], far[-2], delta=1e-6)
            slope = ARIMA(y, order=(0, 1, 0), trend="t").fit().params[0]
            self.assertAlmostEqual(slope, np.diff(y).mean(), delta=0.001)
            x = 10 + ArmaProcess([1, -0.5], [1]).generate_sample(
                2000, distrvs=np.random.default_rng(9).normal
            )
            self.assertAlmostEqual(ARIMA(x, order=(1, 0, 0)).fit().params[0], x.mean(), delta=0.05)


class TenYears(Quoted):
    def test_one_origin(self):
        ahead = AIRLINE.get_forecast(120)
        e = LATER - ahead.predicted_mean.to_numpy()
        self.quoted(rmse(e), "0.87")
        self.assertEqual(np.sum(np.abs(e) > 1.96 * ahead.se_mean.to_numpy()), 0)
        self.quoted(-e.min(), "1.6")
        self.quoted(e.max(), "1.8")
        self.assertEqual(round(1.96 * ahead.se_mean.iloc[-1]), 7)
        rise = (TRAIN["1991"].mean() - TRAIN["1981"].mean()) / 10
        self.quoted(rise, "1.56")
        rival = np.concatenate([TRAIN["1991"].to_numpy() + k * rise for k in range(1, 11)])
        self.quoted(rmse(LATER - rival), "1.07")
        self.assertAlmostEqual(1 - 0.867 / 1.074, 1 / 5, delta=0.01)

    def test_many_origins(self):
        one, year = [], []
        for origin in range(324, 444):
            ahead = AIRLINE.apply(FULL.iloc[:origin]).forecast(12).to_numpy()
            one.append(FULL.iloc[origin] - ahead[0])
            if origin + 11 < 444:
                year.append(FULL.iloc[origin + 11] - ahead[11])
        self.quoted(rmse(one), "0.28")
        self.quoted(rmse(year), "0.81")
        inside = np.mean(np.abs(year) < 1.96 * AIRLINE.get_forecast(12).se_mean.iloc[-1])
        self.assertIn("94% of the values", NOTE)
        self.assertEqual(round(100 * inside), 94)


class Questions(Quoted):
    def test_first(self):
        x = [120, 123]
        for _ in range(60):
            x.append(1 + 1.5 * x[-1] - 0.5 * x[-2])
        self.quoted(x[2], "125.5")
        self.quoted(x[3], "127.75")
        self.assertAlmostEqual(x[-1] - x[-2], 2)

    def test_mean_of_two_months(self):
        self.quoted(math.hypot(0.304, 0.357) / 2, "0.234")
        self.quoted((2 + THETA) ** 2 + 1, "3.609")
        self.quoted(0.304 * math.sqrt(3.609) / 2, "0.289")
        w = np.random.default_rng(4).normal(0, 0.3042, (2, 400_000))
        self.assertAlmostEqual(((w[0] + w[1] + 0.6153 * w[0]) / 2).std(), 0.289, delta=0.002)


if __name__ == "__main__":
    unittest.main()

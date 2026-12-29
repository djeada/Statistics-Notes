"""Recalculate the numbers quoted in the note on time series modeling."""

import math
import re
import unittest
from itertools import pairwise

import numpy as np
from load import ROOT, load
from scipy import stats
from statsmodels.datasets import sunspots
from statsmodels.tsa.ar_model import AutoReg
from statsmodels.tsa.arima.model import ARIMA

NOTE = (ROOT / "notes/time_series/time_series_modeling.md").read_text()
note = load("time_series/time_series_modeling")

DATA = sunspots.load_pandas().data.set_index("YEAR")["SUNACTIVITY"]
S = DATA.to_numpy()
X = np.sqrt(S)
LAGS = {"1, 2": [1, 2], "1 to 9": list(range(1, 10)), "1, 2, 9": [1, 2, 9], "1 to 20": list(range(1, 21))}
FITS = {name: AutoReg(X[:250], lags, hold_back=20).fit() for name, lags in LAGS.items()}


def rmse(e):
    return math.sqrt(np.mean(np.square(e)))


def ljung_box(e, m, used):
    """The p-value from the definition."""
    d, n = e - e.mean(), len(e)
    r = np.array([d[h:] @ d[:-h] for h in range(1, m + 1)]) / (d @ d)
    return stats.chi2.sf(n * (n + 2) * np.sum(r**2 / (n - np.arange(1, m + 1))), m - used), r


def forecasts(name, h):
    """Square roots h years ahead, by iterating the companion matrix of the model."""
    b = np.zeros(21)
    b[[0, *LAGS[name]]] = FITS[name].params
    # The state is 1, x_t, ..., x_{t-19}; a step keeps the 1, adds the forecast and shifts the rest.
    step = np.vstack([np.eye(21)[0], b, np.eye(21)[1:20]])
    out = []
    for o in range(249, 309 - h):
        state = np.r_[1, X[o - 19 : o + 1][::-1]]
        out.append((np.linalg.matrix_power(step, h) @ state)[1])
    return np.array(out)


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


class Look(Quoted):
    def test_record(self):
        self.assertEqual((DATA.index[0], DATA.index[-1], len(S)), (1700, 2008, 309))
        for year, text in ((1948, "136.3"), (1949, "134.7"), (1950, "83.9")):
            self.quoted(DATA[year], text)

    def test_waves(self):
        year = DATA.index.to_numpy(int)
        window = [S[max(0, i - 3) : i + 4] for i in range(len(S))]
        inner = range(3, len(S) - 3)
        top = [year[i] for i in inner if S[i] == window[i].max() and np.sum(window[i] == S[i]) == 1]
        low = [year[i] for i in inner if S[i] == window[i].min() and np.sum(window[i] == S[i]) == 1]
        self.assertEqual((np.diff(top).min(), np.diff(top).max(), round(np.diff(top).mean())), (7, 17, 11))
        rise = [t - max(m for m in low if m < t) for t in top if t > low[0]]
        fall = [min(m for m in low if m > t) - t for t in top if t < low[-1]]
        self.quoted(np.mean(rise), "4.3")
        self.quoted(np.mean(fall), "7.0")

    def test_partial_autocorrelations(self):
        d = X[:250] - X[:250].mean()
        r = np.array([d @ d] + [d[h:] @ d[:-h] for h in range(1, 10)]) / (d @ d)

        def partial(h):
            matrix = r[np.abs(np.subtract.outer(np.arange(h), np.arange(h)))]
            return np.linalg.solve(matrix, r[1 : h + 1])[-1]

        self.quoted(partial(1), "0.82")
        self.quoted(partial(2), "-0.65")
        self.quoted(partial(9), "0.21")
        self.assertTrue(all(0.124 < partial(h) < 0.22 for h in (6, 7, 8, 9)))


class Candidates(Quoted):
    def test_two_lags(self):
        c, one, two = FITS["1, 2"].params
        self.quoted(c, "1.9164")
        self.quoted(one, "1.3984")
        self.quoted(two, "-0.7035")
        self.quoted(one * math.sqrt(134.7), "16.230")
        self.quoted(-two * math.sqrt(136.3), "8.213")
        guess = c + one * X[249] + two * X[248]
        self.quoted(guess, "9.93")
        self.assertEqual(round(guess**2), 99)
        root = max(np.roots([1, -one, -two]), key=lambda z: z.imag)
        self.quoted(abs(root), "0.84")
        self.quoted(math.degrees(math.atan2(root.imag, root.real)), "33.5")
        self.quoted(360 / math.degrees(math.atan2(root.imag, root.real)), "10.7")
        exact = ARIMA(X[:250], order=(2, 0, 0)).fit().params
        self.quoted(exact[1], "1.405")
        self.quoted(exact[2], "-0.694")

    def test_three_lags(self):
        for value, text in zip(FITS["1, 2, 9"].params, ("0.719", "1.257", "-0.540", "0.173"), strict=True):
            self.quoted(value, text)

    def test_residuals(self):
        p, r = ljung_box(FITS["1, 2"].resid, 20, 2)
        for lag, text in ((9, "0.16"), (11, "0.15"), (12, "0.17")):
            self.quoted(r[lag - 1], text)
        self.quoted(p, "0.006")
        p, r = ljung_box(FITS["1, 2, 9"].resid, 20, 3)
        self.quoted(p, "0.23")
        self.assertEqual([h + 1 for h in range(20) if abs(r[h]) > 1.96 / math.sqrt(230)], [20])
        self.quoted(ljung_box(FITS["1 to 9"].resid, 20, 9)[0], "0.16")
        self.quoted(ljung_box(FITS["1, 2, 9"].resid ** 2, 10, 0)[0], "0.004")

    def test_table(self):
        clean = NOTE.replace("**", "")
        for name, model in FITS.items():
            row = re.search(
                rf"^\| {name} \| (\d+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|", clean, re.MULTILINE
            )
            k, error, aic, bic = (float(v) for v in row.groups())
            self.assertEqual(k, len(model.params) + 1)
            self.assertAlmostEqual(rmse(model.resid), error, delta=0.0006)
            self.assertAlmostEqual(-2 * model.llf + 2 * k, aic, delta=0.051)
            self.assertAlmostEqual(-2 * model.llf + k * math.log(230), bic, delta=0.051)

    def test_prices(self):
        two, nine, three = (-2 * FITS[name].llf for name in ("1, 2", "1 to 9", "1, 2, 9"))
        self.quoted(two, "703.6")
        self.quoted(math.log(2 * math.pi), "1.838")
        self.quoted(2 * math.log(1.117), "0.221")
        self.quoted(math.log(230), "5.438")
        self.quoted(two - nine, "40.9")
        self.quoted(two - three, "31.2")
        self.quoted(7 * math.log(230), "38.1")
        raw = AutoReg(S[:250], [1, 2, 9], hold_back=20).fit()
        self.assertEqual(round(-2 * raw.llf + 10), 1888)

    def test_criteria_among_all_orders(self):
        models = [AutoReg(X[:250], p, hold_back=20).fit() for p in range(1, 21)]
        errors = [rmse(m.resid) for m in models]
        self.assertTrue(all(b < a for a, b in pairwise(errors)))
        for price in (2, math.log(230)):
            values = [-2 * m.llf + price * (p + 2) for p, m in enumerate(models, 1)]
            self.assertEqual(int(np.argmin(values)) + 1, 9)
        # Among all single additions to the lags 1 and 2, lag 9 has the smallest error.
        added = {j: rmse(AutoReg(X[:250], [1, 2, j], hold_back=20).fit().resid) for j in range(3, 21)}
        self.assertEqual(min(added, key=added.get), 9)


class YearsSetAside(Quoted):
    def row(self, label):
        found = re.search(
            rf"^\| {label} \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|$", NOTE, re.MULTILINE
        )
        return [float(v) for v in found.groups()]

    def test_models(self):
        for name in LAGS:
            for h, text in zip((1, 2, 5, 10), self.row(f"lags {name}"), strict=True):
                error = S[249 + h :] - np.maximum(forecasts(name, h), 0) ** 2
                self.assertAlmostEqual(rmse(error), text, delta=0.051)

    def test_rules(self):
        for h, last, eleven, mean in zip(
            (1, 2, 5, 10),
            self.row("last value"),
            self.row("eleven years ago"),
            self.row("mean so far"),
            strict=True,
        ):
            target = S[249 + h :]
            self.assertAlmostEqual(rmse(target - S[249 : 309 - h]), last, delta=0.051)
            self.assertAlmostEqual(rmse(target - S[249 + h - 11 : 309 - 11]), eleven, delta=0.051)
            means = (np.cumsum(S) / np.arange(1, 310))[249 : 309 - h]
            self.assertAlmostEqual(rmse(target - means), mean, delta=0.051)
        self.assertEqual(round(100 * (1 - 34.5 / 38.6)), 11)

    def test_interval(self):
        model = FITS["1, 2, 9"]
        s = math.sqrt(np.sum(model.resid**2) / (230 - 4))
        self.quoted(s, "1.053")
        inside = np.abs(X[250:] - forecasts("1, 2, 9", 1)) < 1.96 * s
        self.assertIn("55 of the 59", NOTE)
        self.assertEqual((inside.sum(), len(inside), round(100 * inside.mean())), (55, 59, 93))

    def test_spread(self):
        for x, text in ((S, "1.5"), (X, "0.75")):
            model = AutoReg(x[:250], [1, 2], hold_back=20).fit()
            high = model.fittedvalues > np.median(model.fittedvalues)
            self.quoted(model.resid[high].std() / model.resid[~high].std(), text)


class Questions(Quoted):
    def test_six_values(self):
        y = [1, 2, 1.5, 3, 2.5, 4]
        model = AutoReg(np.array(y), 2).fit()
        for value, text in zip(model.params, ("0.328", "0.080", "1.195"), strict=True):
            self.quoted(value, text)
        self.assertLess(np.abs(model.resid).max(), 0.19)
        c, one, two = model.params
        roots = sorted(np.roots([1, -one, -two]))
        self.quoted(roots[1], "1.13")
        self.quoted(roots[0], "-1.05")
        for _ in range(20):
            y.append(c + one * y[-1] + two * y[-2])
        self.assertEqual([round(v, 1) for v in y[6:10]], [3.6, 5.4, 5.1, 7.2])
        self.quoted(y[25], "58.7")

    def test_two_models(self):
        self.quoted(math.log(50), "3.912")
        for log_l, k, bic, aicc in ((-100, 3, "211.7", "206.5"), (-96, 6, "215.5", "206.0")):
            self.quoted(-2 * log_l + k * math.log(50), bic)
            self.quoted(-2 * log_l + 2 * k + 2 * k * (k + 1) / (50 - k - 1), aicc)

    def test_square(self):
        s = math.sqrt(np.sum(FITS["1, 2"].resid ** 2) / 227)
        self.quoted(s**2, "1.3")
        draws = np.random.default_rng(3).normal(9.93, s, 400_000) ** 2
        self.assertAlmostEqual(np.median(draws), 9.93**2, delta=0.15)
        self.assertAlmostEqual(draws.mean() - 9.93**2, s**2, delta=0.1)


class SameAsScript(unittest.TestCase):
    def test_script(self):
        for lags in (note.TWO, note.THREE, note.NINE):
            name = {2: "1, 2", 3: "1, 2, 9", 9: "1 to 9"}[len(lags)]
            np.testing.assert_allclose(note.fit(note.ROOTS, lags)[0], FITS[name].params, rtol=1e-7)


if __name__ == "__main__":
    unittest.main()

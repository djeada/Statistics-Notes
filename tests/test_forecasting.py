"""Recalculate the numbers quoted in the note on forecasting."""

import math
import re
import unittest

import numpy as np
from load import ROOT, load
from statsmodels.datasets import co2, elnino, macrodata, nile, sunspots
from statsmodels.tsa.ar_model import AutoReg
from statsmodels.tsa.exponential_smoothing.ets import ETSModel
from statsmodels.tsa.holtwinters import ExponentialSmoothing, SimpleExpSmoothing

NOTE = (ROOT / "notes/time_series/forecasting.md").read_text()
note = load("time_series/forecasting")
SHOP = [float(v) for row in re.findall(r"^\| year \d \|(.*)\|$", NOTE, re.MULTILINE) for v in row.split("|")]
SHOP = np.array(SHOP)
NILE = nile.load_pandas().data["volume"].to_numpy()


def rmse(e):
    return math.sqrt(np.mean(np.square(e)))


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


class Rules(Quoted):
    def test_shop(self):
        np.testing.assert_array_equal(SHOP, note.SHOP)
        self.quoted(SHOP.mean(), "37.7")
        self.quoted((38 - 21) / 11, "1.55")
        rise = np.mean([SHOP[i] - SHOP[i - 4] for i in range(4, 12)])
        self.quoted(rise, "5.5")
        self.assertIn(", ".join(f"{v + rise:.1f}" for v in SHOP[8:]), NOTE)
        np.testing.assert_allclose(note.rules(SHOP, 4, 4)["drift"], SHOP[8:] + rise)

    def test_mean_or_last_value(self):
        # Pairs with correlation rho, simulated.
        rng = np.random.default_rng(1)
        for rho in (0.3, 0.7):
            now, noise = rng.normal(size=(2, 400_000))
            later = rho * now + math.sqrt(1 - rho**2) * noise
            for a in (0, 1, rho):
                self.assertAlmostEqual(np.mean((later - a * now) ** 2), 1 - 2 * a * rho + a**2, delta=0.01)


class Smoothing(Quoted):
    def test_weights(self):
        self.assertEqual(round(0.3 * 110 + 0.7 * 100), 103)
        for k, text in enumerate(("0.3", "0.21", "0.147")):
            self.quoted(0.3 * 0.7**k, text)

    def test_nile(self):
        def error(alpha):
            model = SimpleExpSmoothing(NILE, initialization_method="known", initial_level=NILE[0])
            return rmse(model.fit(smoothing_level=alpha, optimized=False).resid[1:])

        grid = np.arange(1, 101) / 100
        errors = [error(a) for a in grid]
        self.quoted(grid[np.argmin(errors)], "0.25")
        self.quoted(min(errors), "143.5")
        self.quoted(rmse(np.diff(NILE)), "167.3")
        self.quoted(NILE.std(ddof=1), "169")
        self.assertLess(max(error(0.15), error(0.4)), 1.01 * min(errors))
        d = NILE - NILE.mean()
        self.quoted(d[1:] @ d[:-1] / (d @ d), "0.50")
        self.quoted(1.96 * min(errors), "281")
        self.quoted(1.96 * min(errors) * math.sqrt(1 + 9 * 0.25**2), "352")

    def test_same_as_arima(self):
        e = note.ses_errors(NILE, 0.25)
        np.testing.assert_allclose(np.diff(NILE)[1:], e[1:] - 0.75 * e[:-1])


class HoltWinters(Quoted):
    def test_start(self):
        self.assertEqual((SHOP[:4].mean(), SHOP[4:8].mean()), (32, 38))
        line = 32 + 1.5 * np.array([-1.5, -0.5, 0.5, 1.5])
        self.assertIn(", ".join(f"{v:.2f}" for v in line), NOTE)
        level, slope, season = note.first_states(SHOP, 4)
        self.assertEqual((level, slope, season.tolist()), (34.25, 1.5, [-8.75, 3.75, 11.25, -6.25]))
        np.testing.assert_allclose(SHOP[:4] - line, season)

    def test_table(self):
        # The weighted-mean form, with the seasonal weight 0.5 on x - level.
        level, slope, season = 34.25, 1.5, [-8.75, 3.75, 11.25, -6.25]
        rows = re.findall(r"^\| (?:year \d, )?(?:spring|summer|autumn|winter) \|(.*)\|$", NOTE, re.MULTILINE)
        self.assertEqual(len(rows), 8)
        for t, row in enumerate(rows):
            x = SHOP[4 + t]
            guess = level + slope + season[t % 4]
            new = 0.4 * (x - season[t % 4]) + 0.6 * (level + slope)
            slope = 0.25 * (new - level) + 0.75 * slope
            level = new
            season[t % 4] = 0.5 * (x - level) + 0.5 * season[t % 4]
            expected = (x, guess, x - guess, level, slope, season[t % 4])
            for value, text in zip(expected, row.replace("−", "-").split("|"), strict=True):
                digits = len(text.strip().partition(".")[2])
                self.assertAlmostEqual(value, float(text), delta=0.501 * 10.0**-digits)
        ahead = [level + (h + 1) * slope + season[h] for h in range(4)]
        self.assertIn("[36.8, 53.3, 63.3, 43.9]", NOTE)
        self.assertEqual([round(v, 1) for v in ahead], [36.8, 53.3, 63.3, 43.9])

    def test_statsmodels(self):
        states = {
            "initialization_method": "known",
            "initial_level": 34.25,
            "initial_trend": 1.5,
            "initial_seasonal": [-8.75, 3.75, 11.25, -6.25],
        }
        model = ETSModel(SHOP[4:], trend="add", seasonal="add", seasonal_periods=4, **states)
        found = model.smooth([0.4, 0.1, 0.3]).forecast(4).round(1).tolist()
        self.assertEqual(found, [36.8, 53.3, 63.3, 43.9])
        old = ExponentialSmoothing(SHOP[4:], trend="add", seasonal="add", seasonal_periods=4, **states)
        old = old.fit(smoothing_level=0.4, smoothing_trend=0.25, smoothing_seasonal=0.3, optimized=False)
        np.testing.assert_allclose(old.forecast(3).round(1), found[:3])
        rows, _ = note.holt_winters(SHOP[4:], 0.4, 0.25, 0.3, 34.25, 1.5, states["initial_seasonal"])
        np.testing.assert_allclose(old.level, rows[:, 2])
        np.testing.assert_allclose(old.season, rows[:, 4])


class Comparison(Quoted):
    @classmethod
    def setUpClass(cls):
        cls.table, cls.details = note.scaled_errors()

    def test_series(self):
        economy = macrodata.load_pandas().data
        lengths = [len(y) for y, _, _ in note.real_series().values()]
        monthly = co2.load_pandas().data["co2"].resample("MS").mean()["1965":]
        sizes = [len(monthly), 12 * len(elnino.load_pandas().data), *[len(economy)] * 4, 100, 309]
        self.assertEqual(lengths, sizes)
        self.assertEqual(len(sunspots.load_pandas().data), 309)

    def test_simple_rules(self):
        for name, (y, season, steps) in note.real_series().items():
            first = int(0.6 * len(y))
            scale = np.mean([abs(y[t] - y[t - season]) for t in range(season, first)])
            errors = {"last value": [], "last season": [], "mean": []}
            for o in range(first, len(y) - steps + 1):
                for h in range(steps):
                    errors["last value"].append(abs(y[o + h] - y[o - 1]))
                    errors["last season"].append(abs(y[o + h] - y[o - season + h % season]))
                    errors["mean"].append(abs(y[o + h] - y[:o].mean()))
            for rule, e in errors.items():
                self.assertAlmostEqual(np.mean(e) / scale, self.table[name][rule])

    def test_smoothing_against_statsmodels(self):
        level = ETSModel(NILE[:60], initialization_method="estimated").fit(disp=0)
        first = self.details["Nile, yearly"][0]["level"][0]
        np.testing.assert_allclose(level.forecast(5), first, rtol=0.02)
        prices = note.real_series()["log prices, quarterly"][0]
        old = ExponentialSmoothing(prices[:121], trend="add", initialization_method="estimated").fit()
        np.testing.assert_allclose(
            old.forecast(8), self.details["log prices, quarterly"][0]["with slope"][0], rtol=1e-4
        )

    def test_autoregression(self):
        spots = sunspots.load_pandas().data["SUNACTIVITY"].to_numpy()
        change = np.diff(spots)[: int(0.6 * 309) - 1]
        fits = {p: AutoReg(change, p, hold_back=12).fit() for p in range(13)}
        best = min(fits, key=lambda p: fits[p].aic)
        ahead = spots[184] + np.cumsum(fits[best].forecast(5))
        np.testing.assert_allclose(ahead, self.details["sunspots, yearly"][0]["autoregression"][0])

    def test_statements(self):
        shown = {name: {m: row[m] for m in note.LABELS} for name, row in self.table.items()}
        best = {name: min(row, key=row.get) for name, row in shown.items()}
        self.assertEqual(best["interest rate, quarterly"], "last value")
        self.assertEqual(best["Nile, yearly"], "level")
        self.assertEqual(sum(b == "average" for b in best.values()), 2)
        ratio = {name: row["average"] / min(row.values()) for name, row in shown.items()}
        self.assertEqual(sum(r < 1.15 for r in ratio.values()), 6)
        self.assertTrue(ratio["Nile, yearly"] > 1.15 and ratio["sunspots, yearly"] > 1.15)
        spots, gdp = shown["sunspots, yearly"], shown["log GDP, quarterly"]
        self.assertGreater(min(spots[m] for m in ("level", "with slope", "damped slope")), 2 * 1.12)
        self.quoted(spots["average"], "2.00")
        self.quoted(spots["autoregression"], "1.12")
        for m, text in (
            ("drift", "1.18"),
            ("damped slope", "1.36"),
            ("autoregression", "1.14"),
            ("forest", "1.19"),
            ("average", "1.08"),
        ):
            self.quoted(gdp[m], text)
        carbon = self.table["CO₂, monthly"]
        self.quoted(carbon["forest"], "0.37")
        self.quoted(carbon["forest on levels"], "8.50")
        gain = max(1 - row["forest"] / row["autoregression"] for row in shown.values())
        self.assertTrue(0.05 < gain < 0.08)

    def test_forest_cannot_leave_its_range(self):
        out = self.details["CO₂, monthly"][0]["forest on levels"]
        y = note.real_series()["CO₂, monthly"][0]
        self.assertLessEqual(out.max(), y[: int(0.6 * 444)].max())
        self.assertIn("349 ppm in 1995", NOTE)
        self.assertEqual(round(out[96].mean()), 349)
        self.assertEqual(int(1965 + int(0.6 * 444) / 12), 1987)

    def test_average_of_errors(self):
        for out, truth, _ in self.details.values():
            single = [
                np.abs(out[m] - truth).mean() for m in ("drift", "damped slope", "autoregression", "forest")
            ]
            self.assertLessEqual(np.abs(out["average"] - truth).mean(), np.mean(single))
        self.assertEqual(round(100 * (1 - math.sqrt(0.75))), 13)
        self.assertEqual(round(100 * (1 - math.sqrt(0.95))), 3)


class IceCream(Quoted):
    def test_learning(self):
        sizes, errors = note.learning_curve()
        line, forest = (
            dict(zip(sizes.tolist(), errors[:, 0], strict=True)),
            dict(zip(sizes.tolist(), errors[:, 1], strict=True)),
        )
        self.assertGreater(forest[15], line[15])
        self.assertLess(forest[60], line[60] - 1)
        self.assertEqual((round(line[1460]), round(forest[1460])), (17, 11))

    def test_right_regression(self):
        rng = np.random.default_rng(8)
        x, y = note.ice_cream(5000, rng)
        heat = np.maximum(x[:, 0] - 20, 0)
        design = np.column_stack([np.ones(5000), x[:, 1], heat, heat * x[:, 1]])
        e = y - design @ np.linalg.lstsq(design, y, rcond=None)[0]
        self.assertAlmostEqual(rmse(e), 10, delta=0.3)


class WhichNumber(Quoted):
    def test_logarithm(self):
        self.quoted(math.exp(4.6), "99.5")
        self.quoted(math.exp(4.6 + 0.045), "104.1")
        x = np.exp(np.random.default_rng(2).normal(4.6, 0.3, 1_000_000))
        self.assertAlmostEqual(x.mean(), 104.1, delta=0.2)
        self.assertAlmostEqual(np.median(x), 99.5, delta=0.2)
        self.assertEqual(round(100 * (1 - math.exp(-0.045))), 4)

    def test_quantile(self):
        x = np.sort(np.random.default_rng(3).gamma(3, 10, 4001))
        cost = [np.mean(np.where(x > q, 3 * (x - q), q - x)) for q in x]
        self.assertAlmostEqual(np.argmin(cost) / 4000, 0.75, delta=0.002)


class Questions(Quoted):
    def test_answers(self):
        self.quoted(2 * (1 - 0.3), "1.4")
        self.quoted(1 - 0.09, "0.91")
        self.assertEqual(round(100 * (1 - math.sqrt(0.91))), 5)
        self.quoted(0.95**29, "0.23")
        rows, _ = note.holt_winters(SHOP[4:], 0.4, 0.25, 0.3, *note.first_states(SHOP, 4))
        level, slope = rows[-1][2:4]
        self.quoted(20 * 1.48, "29.6")
        self.assertEqual(round(level + 20 * slope), 75)
        damped = sum(1.48 * 0.9**k for k in range(1, 21))
        self.quoted(damped, "11.7")
        self.assertEqual(round(level + damped), 57)
        self.quoted(9 * 1.48, "13.3")


if __name__ == "__main__":
    unittest.main()

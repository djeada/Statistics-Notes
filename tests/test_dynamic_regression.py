"""Recalculate the numbers quoted in notes/time_series/dynamic_regression.md."""

import math
import re
import unittest

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from load import ROOT, load
from statsmodels.stats.stattools import durbin_watson
from statsmodels.tsa.ar_model import AutoReg
from statsmodels.tsa.stattools import acf, ccf

NOTE = (ROOT / "notes/time_series/dynamic_regression.md").read_text()
note = load("time_series/dynamic_regression")


def table():
    """The data as a pandas frame, with lags made by shift: a second route to the lagged columns."""
    raw = sm.datasets.macrodata.load_pandas().data
    data = pd.DataFrame({"x0": 100 * np.log(raw.realgdp).diff(), "rate": raw.unemp, "y": raw.unemp.diff()})
    for k in range(1, 5):
        data[f"x{k}"] = data.x0.shift(k)
    data["last"] = data.y.shift(1)
    data["quarter"] = [f"{y:.0f}Q{q:.0f}" for y, q in zip(raw.year, raw.quarter, strict=True)]
    return data


DATA = table()
USED = DATA.dropna()


class Note(unittest.TestCase):
    def says(self, phrase, *values):
        """The recalculated values, formatted into the phrase, stand in the note."""
        text = phrase.format(*values)
        self.assertTrue(text in NOTE, f"not in the note: {text}")


class Lags(Note):
    def setUp(self):
        self.fit = smf.ols("y ~ x0 + x1 + x2 + x3", USED).fit()

    def test_recession(self):
        last = DATA.iloc[-1]
        self.assertEqual((last.quarter, DATA.rate.iloc[-2], last.rate), ("2009Q3", 9.2, 9.6))
        self.says("growing again, by {:.1f}%", last.x0)
        self.says(
            "Growth was {:.2f} in the third quarter and ${:.2f}$, ${:.2f}$ and ${:.2f}$",
            *last[["x0", "x1", "x2", "x3"]],
        )
        self.assertEqual((len(USED), USED.quarter.iloc[0]), (198, "1960Q2"))
        self.says("{} quarters from 1960 on", len(USED))
        shares = (self.fit.params[["x0", "x1", "x2", "x3"]] * last[["x0", "x1", "x2", "x3"]]).astype(float)
        self.says("=" + "{:.2f}", self.fit.params.Intercept + shares.sum())
        self.assertAlmostEqual(last.y, 0.4)
        self.says("pushed unemployment down by {:.2f}", -shares.x0)
        self.says("still pushed it up by {:.2f}", shares.x2 + shares.x3)

    def test_table(self):
        rows = re.findall(r"^\| (?:same|and) .*\|$", NOTE, re.MULTILINE)
        self.assertEqual(len(rows), 4)
        for lags, row in enumerate(rows):
            fit = smf.ols("y ~ " + "+".join(f"x{k}" for k in range(lags + 1)), USED).fit()
            values = [float(v) for v in re.findall(r"\$(-?[\d.]+)\$", row)]
            expected = [*fit.params.iloc[1:], fit.params.iloc[1:].sum()]
            np.testing.assert_allclose(values, expected, atol=0.00051)
            self.assertIn(f"{100 * fit.rsquared:.0f}%", row)
        more = smf.ols("y ~ x0 + x1 + x2 + x3 + x4", USED).fit()
        self.says("gets the weight {:.3f}", more.params.x4)
        self.says("The constant is {:.3f}", self.fit.params.Intercept)

    def test_long_run(self):
        """Reparametrize so that the long-run effect is a coefficient with its own standard error."""
        data = USED.assign(d1=USED.x1 - USED.x0, d2=USED.x2 - USED.x0, d3=USED.x3 - USED.x0)
        fit = smf.ols("y ~ x0 + d1 + d2 + d3", data).fit()
        self.says("\\beta_3={:.3f}\\text{{ points.}}", fit.params.x0)
        self.says("each weight and {:.3f} for the sum", fit.bse.x0)
        self.assertEqual({f"{v:.3f}" for v in self.fit.bse.iloc[1:]}, {"0.018"})
        self.says("the standard error is {} for each", "0.018")
        single = smf.ols("y ~ x0", USED).fit().params.x0
        self.says("{:.3f}, which is {:.0f}% too little", -single, 100 * (1 - single / fit.params.x0))
        level = -self.fit.params.Intercept / fit.params.x0
        self.says("growth of {:.2f}% per quarter, or {:.1f}% a year", level, 4 * level)
        np.testing.assert_allclose(note.pulse_response([1, 2, 3], 0, 5), [1, 2, 3, 0, 0])


class Prewhitening(Note):
    def setUp(self):
        self.x, self.y = DATA.x0.to_numpy()[1:], DATA.y.to_numpy()[1:]
        self.lags = np.arange(-5, 7)

    def test_raw_correlations(self):
        ours = note.cross_correlation(self.x, self.y, self.lags)
        np.testing.assert_allclose(ours[5:], ccf(self.y, self.x, adjusted=False)[:7])
        np.testing.assert_allclose(ours[5::-1], ccf(self.x, self.y, adjusted=False)[:6])
        self.says("most of the ${:.2f}$ in the picture", ours[4])

    def test_echo(self):
        rho = acf(self.x, nlags=4)
        self.says("growth are {:.2f}, {:.2f}, {:.2f} and {:.2f} at the lags 1 to 4", *rho[1:])
        weights = smf.ols("y ~ x0 + x1 + x2 + x3", USED).fit().params.iloc[1:].to_numpy()
        total = weights @ rho[1:]
        self.says("\\cdot0.08={:.2f},", total)
        self.says(
            "${:.3f}/{:.3f}$, this is a correlation of ${:.2f}$",
            self.x.std(ddof=1),
            self.y.std(ddof=1),
            total * self.x.std() / self.y.std(),
        )

    def test_filtered(self):
        demeaned = self.x - self.x.mean()
        auto = AutoReg(demeaned, 2, trend="n").fit()
        self.says("$x_t={:.2f}x_{{t-1}}+{:.2f}x_{{t-2}}+w_t$", *auto.params)
        phi, white, filtered = note.prewhiten(self.x, self.y)
        np.testing.assert_allclose(phi, auto.params)
        np.testing.assert_allclose(white, auto.resid)
        clean = ccf(filtered, white, adjusted=False)
        self.says("are ${:.2f}$, ${:.2f}$, ${:.2f}$ and ${:.2f}$, and the later", *clean[:4])
        band = 2 / math.sqrt(len(white))
        self.says("=\\pm{:.2f}$ holds", band)
        self.assertLess(np.abs(clean[4:7]).max(), band)
        self.assertLess(np.abs(acf(white, nlags=4)[1:]).max(), band)
        self.says(
            "${:.3f}$, ${:.3f}$, ${:.3f}$ and ${:.3f}$, almost exactly",
            *(clean[:4] * filtered.std() / white.std()),
        )
        self.says("a small value of ${:.2f}$ remains", ccf(white, filtered, adjusted=False)[1])


class Memory(Note):
    def test_errors(self):
        rows = USED[["x0", "x1", "x2", "x3"]]
        plain = sm.OLS(USED.y, sm.add_constant(rows)).fit()
        self.says("Durbin-Watson statistic of {:.2f}", durbin_watson(plain.resid))
        fit = sm.tsa.SARIMAX(USED.y.to_numpy(), exog=sm.add_constant(rows), order=(1, 0, 0)).fit(disp=False)
        params = fit.params.to_numpy()
        self.says(
            "$\\hat\\phi={:.2f}$ and the weights ${:.3f}$, ${:.3f}$, ${:.3f}$ and ${:.3f}$, with the sum ${:.3f}$",
            params[5],
            *params[1:5],
            params[1:5].sum(),
        )

    def test_hurried_model(self):
        fit = sm.tsa.SARIMAX(USED.y.to_numpy(), exog=sm.add_constant(USED[["x0"]]), order=(1, 0, 0)).fit(
            disp=False
        )
        self.says(
            "gives $\\hat\\phi={:.2f}$ and an effect of ${:.3f}$", fit.params.iloc[2], fit.params.iloc[1]
        )
        self.assertAlmostEqual(fit.params.iloc[1] / -0.435, 1 / 3, delta=0.02)
        self.assertGreater(fit.test_serial_correlation("ljungbox", lags=8)[0, 1, -1], 0.3)

    def test_carried_over(self):
        fit = smf.ols("y ~ last + x0 + x1", USED).fit()
        d, b0, b1 = fit.params[["last", "x0", "x1"]]
        self.says("\\hat\\delta={:.3f},\\qquad b_0={:.3f},\\qquad b_1={:.3f} .", d, b0, b1)
        # Follow the pulse through the equation step by step.
        path, before = [], 0.0
        for t in range(5):
            before = d * before + b0 * (t == 0) + b1 * (t == 1)
            path.append(before)
        self.says("={:.3f}$, then ${:.3f}$, ${:.3f}$ and so on", *path[1:4])
        np.testing.assert_allclose(note.pulse_response([b0, b1], d, 5), path)
        self.says("{{1-0.376}}={:.2f} .", (b0 + b1) / (1 - d))
        self.assertAlmostEqual(note.long_run([b0, b1], d), sum(note.pulse_response([b0, b1], d, 200)))
        self.says(
            "$\\beta_1=+{:.3f}$. The free estimate is ${:.3f}$ with a standard error of {:.3f}",
            -d * b0,
            b1,
            fit.bse.x1,
        )
        self.says("Durbin-Watson statistic is {:.1f}", durbin_watson(fit.resid))
        self.assertLess(np.abs(acf(fit.resid, nlags=4)[1:]).max(), 0.15)


class Backtest(Note):
    def test_errors(self):
        """Repeat the test with statsmodels fits on the data up to each origin."""
        errors = {"true": [], "alone": [], "none": [], "forecast": []}
        for last in range(80, len(DATA) - 4):
            past, ahead = DATA.iloc[: last + 1], DATA.iloc[last + 1 : last + 5]
            fit = smf.ols("y ~ x0 + x1 + x2 + x3", past.iloc[5:]).fit()
            e = fit.resid.to_numpy()
            phi = np.linalg.lstsq(e[:-1, None], e[1:], rcond=None)[0][0]
            fade = e[-1] * phi ** np.arange(1, 5)
            actual = ahead.rate.to_numpy() - past.rate.iloc[-1]
            growth = AutoReg(past.x0.to_numpy()[1:], 2).fit().forecast(4)
            path = pd.Series(np.append(past.x0, growth))
            guess = pd.DataFrame({f"x{k}": path.shift(k) for k in range(4)}).iloc[-4:]
            alone = AutoReg(past.y.to_numpy()[1:], 2).fit().forecast(4)
            errors["true"].append(np.cumsum(fit.predict(ahead).to_numpy() + fade) - actual)
            errors["forecast"].append(np.cumsum(fit.predict(guess).to_numpy() + fade) - actual)
            errors["alone"].append(np.cumsum(alone) - actual)
            errors["none"].append(-actual)
        typical = {k: math.sqrt(np.mean(np.array(v)[:, 3] ** 2)) for k, v in errors.items()}
        self.assertEqual((len(errors["none"]), DATA.quarter[80]), (119, "1979Q1"))
        self.says("{} quarters from 1979 on", len(errors["none"]))
        self.says(
            "{:.2f} points with the true future growth, {:.2f} with forecast growth, {:.2f} from unemployment alone, {:.2f} for no change",
            typical["true"],
            typical["forecast"],
            typical["alone"],
            typical["none"],
        )
        self.says("after four quarters is {:.2f} points, half", typical["true"])
        self.says("the error is {:.2f}. A model", typical["forecast"])
        self.says("past of unemployment gets {:.2f}", typical["alone"])
        ours, number = note.backtest()
        self.assertEqual(number, 119)
        for name, key in (("true growth", "true"), ("forecast growth", "forecast"), ("no growth", "alone")):
            self.assertAlmostEqual(ours[name][3], typical[key])


class Questions(Note):
    def test_advertising(self):
        y = [0.0]
        for t in range(1, 60):
            y.append(0.6 * y[-1] + 2 * (t == 1))
        self.assertAlmostEqual(sum(y), 5)
        self.says(
            "$m=4$ this is {:.0f}%, for $m=5$ it is {:.0f}%", 100 * sum(y[:5]) / 5, 100 * sum(y[:6]) / 5
        )

    def test_correlated_columns(self):
        inverse = np.linalg.inv([[1, 0.95], [0.95, 1]])
        self.says(
            "=1/0.0975={:.1f}$, so the standard error is {:.1f} times",
            inverse[0, 0],
            math.sqrt(inverse[0, 0]),
        )
        self.says("=2/(1+r)={:.2f}$", inverse.sum())

    def test_ice_cream(self):
        self.says("1.5^2}}={:.1f}$ boxes", math.hypot(5, 4.5))
        self.says("4^2}}={:.0f}$", math.hypot(5, 12))
        self.says("makes up {:.0f}% of the variance", 100 * 144 / 169)

    def test_fourth_quarter(self):
        fit = smf.ols("y ~ x0 + x1 + x2 + x3", USED).fit()
        new = pd.DataFrame(
            {"x0": [1.0], "x1": DATA.x0.iloc[-1], "x2": DATA.x1.iloc[-1], "x3": DATA.x2.iloc[-1]}
        )
        self.says("-0.045\\cdot(-1.66)={:.2f}$, another rise", fit.predict(new)[0])


if __name__ == "__main__":
    unittest.main()

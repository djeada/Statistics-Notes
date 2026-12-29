"""Recalculate the numbers quoted in notes/time_series/multivariate_time_series.md."""

import contextlib
import io
import re
import unittest
import warnings

import numpy as np
import statsmodels.api as sm
from load import ROOT, load
from scipy import stats
from statsmodels.tsa.adfvalues import mackinnoncrit
from statsmodels.tsa.api import VAR
from statsmodels.tsa.ar_model import AutoReg
from statsmodels.tsa.vector_ar.vecm import VECM, coint_johansen

NOTE = (ROOT / "notes/time_series/multivariate_time_series.md").read_text()
note = load("time_series/multivariate_time_series")


class Note(unittest.TestCase):
    def says(self, phrase, *values):
        """The recalculated values, formatted into the phrase, stand in the note."""
        text = phrase.format(*values)
        self.assertTrue(text in NOTE, f"not in the note: {text}")


class Economy(Note):
    @classmethod
    def setUpClass(cls):
        data = sm.datasets.macrodata.load_pandas().data
        cls.y = np.column_stack([100 * np.log(data.realgdp).diff()[1:], data.unemp.diff()[1:]])
        cls.fit = VAR(cls.y).fit(1)
        cls.a, cls.c = cls.fit.coefs[0], cls.fit.params[0]

    def test_estimates(self):
        c, (a,), e, _ = note.fit_var(note.us_data())
        np.testing.assert_allclose(c, self.c)
        np.testing.assert_allclose(a, self.a)
        self.assertEqual(len(e), 201)
        se = self.fit.stderr
        for i, name in enumerate(("growth $g_t$", "unemployment $d_t$")):
            self.says(
                "| {} | {:.3f} | ${:.3f}$ ({:.3f}) | ${:.3f}$ ({:.3f}) |",
                name,
                self.c[i],
                self.a[i, 0],
                se[1, i],
                self.a[i, 1],
                se[2, i],
            )
        self.says("0.698\\\\0.080")
        self.says("{:.3f}&{:.3f}\\\\{:.3f}&{:.3f}\\end", *self.a.ravel())
        self.says("correlated, with ${:.2f}$", self.fit.resid_corr[0, 1])
        self.assertEqual((2 + 4, 10 + 100 * 4), (6, 410))
        self.assertAlmostEqual(410 / 202, 2, delta=0.05)
        orders = VAR(self.y).select_order(8).selected_orders
        self.assertEqual((orders["bic"], orders["aic"]), (1, 2))
        self.assertLess(self.fit.test_whiteness(8).pvalue, 0.05)
        self.assertGreater(VAR(self.y).fit(2).test_whiteness(8).pvalue, 0.05)

    def test_forecast(self):
        self.says("growth was {:.2f} and the change of unemployment {:.2f}", *self.y[-1])
        steps = self.fit.forecast(self.y[-1:], 3)
        self.says("-0.734\\cdot0.40={:.2f},", steps[0, 0])
        self.says("+0.500\\cdot0.40={:.2f} .", steps[0, 1])
        self.says("The result is {:.2f} and {:.2f}, and then {:.2f} and {:.2f}", *steps[1], *steps[2])
        np.testing.assert_allclose(note.forecast(self.c, self.a, self.y[-1], 3), steps)

    def test_stability(self):
        rest = np.linalg.solve(np.eye(2) - self.a, self.c)
        self.says("is {:.2f} for growth and {:.2f} for unemployment", *rest)
        np.testing.assert_allclose(self.fit.forecast(self.y[-1:], 80)[-1], rest)
        self.says("$$\n\\lambda^2-{:.3f}\\lambda-{:.3f}=0", np.trace(self.a), -np.linalg.det(self.a))
        small, large = sorted(np.linalg.eigvals(self.a).real)
        self.says("\\lambda_1={:.2f},\\quad\\lambda_2={:.2f}", large, small)
        np.testing.assert_allclose(sorted(1 / np.abs(self.fit.roots)), sorted((-small, large)))
        self.says("shrinks to {:.0f}% with each quarter", 100 * large)

    def test_shocks(self):
        together = np.polyfit(self.fit.resid[:, 0], self.fit.resid[:, 1], 1)[0]
        self.says("gives ${:.3f}$ points for each point of growth", together)
        psi = self.fit.ma_rep(200)
        only, both = psi[:, :, 0], psi @ [1, together]
        self.says(
            "growth is higher by {:.3f} and the change of unemployment lower by {:.3f}",
            only[1, 0],
            -only[1, 1],
        )
        self.says("0.195={:.3f}$ and", both[1, 0])
        self.says("0.195={:.3f}$.", both[1, 1])
        self.says(
            "output ends {:.2f}% higher and the unemployment rate {:.2f} points lower",
            both.sum(0)[0],
            -both.sum(0)[1],
        )
        self.says("That is {:.2f} points for each percent", -both.sum(0)[1] / both.sum(0)[0])
        self.says(
            "{:.2f} higher and unemployment {:.2f} lower, otherwise {:.2f} and {:.2f}]",
            both.sum(0)[0],
            -both.sum(0)[1],
            only.sum(0)[0],
            -only.sum(0)[1],
        )
        self.says("unemployment falls by only {:.2f}", -only.sum(0)[1])
        np.testing.assert_allclose(note.shock_path(self.a, [1, together], 4), both[:5])

    def test_granger(self):
        now, before = self.y[1:], self.y[:-1]
        results = {}
        for effect, cause in ((0, 1), (1, 0)):
            full = sm.OLS(now[:, effect], sm.add_constant(before)).fit()
            small = sm.OLS(now[:, effect], sm.add_constant(before[:, effect])).fit()
            results[effect] = (*full.compare_f_test(small)[:2], small.ssr, full.ssr)
            np.testing.assert_allclose(note.granger(self.y, effect, cause), results[effect])
        f, p, small, large = results[0]
        self.says("They are {:.1f} with it and {:.1f} without", large, small)
        self.says("({:.2f}-{:.2f})/1", small, large)
        self.says("=" + "{:.1f},\\qquad p={:.3f} .", f, p)
        self.says("$F={:.1f}$ and $p={:.3f}$", *results[1][:2])

    def test_backtest(self):
        errors = {"var": [], "alone": []}
        for n in range(80, len(self.y) - 3):
            future = self.y[n : n + 4]
            step = VAR(self.y[:n]).fit(1).forecast(self.y[n - 1 : n], 4) - future
            single = np.column_stack([AutoReg(self.y[:n, j], 1).fit().forecast(4) for j in (0, 1)]) - future
            errors["var"].append([step[0, 0], step[:, 1].sum()])
            errors["alone"].append([single[0, 0], single[:, 1].sum()])
        rmse = {k: np.sqrt(np.mean(np.square(v), axis=0)) for k, v in errors.items()}
        self.says("{} quarters from 1979 on", len(errors["var"]))
        self.says(
            "growth of the next quarter is {:.2f}, against {:.2f} for", rmse["var"][0], rmse["alone"][0]
        )
        self.says("four quarters ahead it is {:.2f} against {:.2f}", rmse["var"][1], rmse["alone"][1])
        ours, _ = note.backtest()
        np.testing.assert_allclose(ours["VAR"][[0, 2]], rmse["var"])


class River(Note):
    def test_prediction(self):
        rain, sold, level = note.river()
        self.assertEqual(len(rain), 200)
        fit = VAR(np.column_stack([level, sold])).fit(1)
        self.says("with $F={:.0f}$", fit.test_causality(0, [1], kind="f").test_statistic)
        self.says("umbrellas ($p={:.2f}$)", fit.test_causality(1, [0], kind="f").pvalue)
        self.assertGreater(sold.min(), 0)

    def test_random_sales(self):
        _, sold, level = note.river(random_sales=True)
        self.assertGreater(stats.linregress(sold[:-1], level[1:]).pvalue, 0.3)

    def test_rain_known(self):
        self.says("in {:.0f}%, no more than chance", 100 * note.rain_known())


class Towns(Note):
    def test_by_hand(self):
        a = np.array([[0.8, 0.2], [0.1, 0.9]])
        after = a @ [104, 100]
        self.says(
            "to {:.1f} and B rises by 0.4 to {:.1f}. The gap is now {:.1f}", *after, after[0] - after[1]
        )
        np.testing.assert_allclose(sorted(np.linalg.eigvals(a)), [0.7, 1])
        end = np.linalg.matrix_power(a, 200) @ [104, 100]
        self.says("/3={:.2f}$. The weighted", end[0])
        self.assertAlmostEqual(end[0], end[1])
        np.testing.assert_allclose(a - np.eye(2), np.outer(note.LOADING, [1, -1]), atol=1e-12)
        np.testing.assert_allclose(np.array([1, 2]) @ (a - np.eye(2)), 0, atol=1e-12)

    def test_simulation(self):
        loose, tied = note.two_towns(np.zeros(2)), note.two_towns(note.LOADING)
        self.says("the prices drift {:.0f} apart", np.abs(loose[:, 0] - loose[:, 1]).max())
        self.assertTrue(5 < np.abs(tied[:, 0] - tied[:, 1]).max() < 6)

    def test_critical_values(self):
        _, residual = note.residual_unit_root()
        self.says("stationary in {:.0f}% of the cases", 100 * np.mean(residual < -2.88))
        self.assertAlmostEqual(np.mean(residual < -3.37), 0.05, delta=0.005)
        self.assertAlmostEqual(mackinnoncrit(1, "c", 199)[1], -2.88, delta=0.005)
        self.assertAlmostEqual(mackinnoncrit(2, "c", 199)[1], -3.37, delta=0.01)


class Germany(Note):
    def test_model(self):
        data = sm.datasets.interest_inflation.load_pandas().data
        self.says("only {} quarters", len(data))
        y = np.column_stack([100 * data.R, 400 * data.Dp])
        fit = VECM(y, k_ar_diff=3, coint_rank=1, deterministic="ci", seasons=4).fit()
        self.says("R_t-{:.2f}P_t-{:.2f} .", -fit.beta[1, 0], -fit.const_coint[0, 0])
        self.says("standard error of {:.2f}. One more point", fit.stderr_beta[1, 0])
        self.says("real return is {:.1f}% on average", -fit.const_coint[0, 0])
        self.says("$\\hat\\alpha=({:.2f},{:.2f})$", *fit.alpha.ravel())
        self.assertGreater(np.abs(fit.tvalues_alpha).min(), 2)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            test = coint_johansen(y, 0, 3)
        self.says(
            "statistic is {:.1f} against a critical value of {:.1f}",
            test.trace_stat[0],
            test.trace_stat_crit_vals[0, 1],
        )
        self.assertLess(test.trace_stat[1], test.trace_stat_crit_vals[1, 1])
        gap = y[:, 0] - y[:, 1]
        self.assertAlmostEqual(gap.mean(), 4.26, delta=0.2)
        self.assertTrue(24 <= np.sum(np.diff(np.sign(gap - 4.26)) != 0) <= 60)


class Questions(Note):
    def test_pushing(self):
        a = np.array([[0.5, 0.6], [0.6, 0.5]])
        np.testing.assert_allclose(sorted(np.linalg.eigvals(a)), [-0.1, 1.1])
        np.testing.assert_allclose(a @ a @ [1, 1], 1.21)

    def test_coefficients(self):
        self.assertEqual((1 + 6 * 12, 6 * 73, 240 - 12), (73, 438, 228))
        self.assertEqual(round(228 / 73), 3)

    def test_prices(self):
        a = np.array([[0.8, 0.2], [0.1, 0.9]])
        after = np.linalg.matrix_power(a, 3) @ [110, 101]
        self.says("0.7^3={:.2f}$", after[0] - after[1])
        np.testing.assert_allclose(np.linalg.matrix_power(a, 200) @ [110, 101], 104)


class Code(unittest.TestCase):
    def test_snippets(self):
        pairs = re.findall(r"```python\n(.*?)```\n\n```text\n(.*?)```", NOTE, re.DOTALL)
        self.assertEqual(len(pairs), NOTE.count("```python"))
        for code, printed in pairs:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                exec(code, {})  # noqa: S102
            self.assertEqual(out.getvalue(), printed)


if __name__ == "__main__":
    unittest.main()

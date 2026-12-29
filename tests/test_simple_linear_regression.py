"""Recompute the numbers quoted in the note on simple linear regression."""

import unittest

import numpy as np
import statsmodels.api as sm
from load import load
from scipy.stats import linregress, norm, t

note = load("regression/simple_linear_regression")
X = np.array([30, 40, 45, 50, 60, 65, 70, 80])
Y = np.array([570, 625, 685, 645, 815, 935, 930, 955])


def close(actual, expected, digits):
    """Equal after rounding to so many decimals (one number of digits, or one per entry)."""
    error = np.abs(np.asarray(actual, float) - expected)
    np.testing.assert_array_less(error, 0.501 * 10.0 ** -np.asarray(digits, float))


class ByHand(unittest.TestCase):
    def test_table(self):
        np.testing.assert_array_equal(note.SIZE, X)
        np.testing.assert_array_equal(note.RENT, Y)
        self.assertEqual((X.mean(), Y.mean()), (55, 770))
        self.assertEqual((X - 55).tolist(), [-25, -15, -10, -5, 5, 10, 15, 25])
        self.assertEqual((Y - 770).tolist(), [-200, -145, -85, -125, 45, 165, 160, 185])
        products = (X - 55) * (Y - 770)
        self.assertEqual(products.tolist(), [5000, 2175, 850, 625, 225, 1650, 2400, 4625])
        self.assertEqual((products.sum(), ((X - 55) ** 2).sum()), (17550, 1950))
        fitted = 275 + 9 * X
        self.assertEqual(fitted.tolist(), [545, 635, 680, 725, 815, 860, 905, 995])
        residuals = Y - fitted
        self.assertEqual(residuals.tolist(), [25, -10, 5, -80, 0, 75, 25, -40])
        self.assertEqual((residuals.sum(), (residuals * X).sum(), (residuals**2).sum()), (0, 0, 15000))
        self.assertEqual((((Y - 770) ** 2).sum(), ((fitted - 770) ** 2).sum()), (172950, 157950))
        self.assertEqual(157950 + 15000, 172950)

    def test_script(self):
        np.testing.assert_allclose(note.fit_line(X, Y), [275, 9, 15000, 50, 1950])


class Inference(unittest.TestCase):
    fit = sm.OLS(Y, sm.add_constant(X)).fit()

    def test_fit(self):
        close(self.fit.params, [275, 9], 6)
        close(self.fit.bse, [64.736, 1.132], 3)
        close([self.fit.rsquared, np.sqrt(self.fit.rsquared)], [0.913, 0.956], 3)
        close(np.sqrt(self.fit.scale), 50, 6)
        close(self.fit.tvalues[1], 7.95, 2)
        close(self.fit.pvalues[1], 0.0002, 4)
        close(self.fit.conf_int()[1], [6.2, 11.8], 1)
        close([t.ppf(0.975, 6), t.ppf(0.975, 6) * 1.132], [2.447, 2.77], 2)

    def test_intervals(self):
        new = self.fit.get_prediction([[1, 60], [1, 150]])
        close(new.predicted, [815, 1625], 6)
        close(new.conf_int()[0], [770, 860], 0)
        close(new.conf_int(obs=True), [[684, 946], [1332, 1918]], 0)
        close([new.se[0], np.sqrt(new.se[0] ** 2 + 2500)], [18.6, 53.3], 1)
        for i, x0 in enumerate((60, 150)):
            for obs in (False, True):
                centre, half = note.interval(X, Y, x0, obs)
                np.testing.assert_allclose(new.conf_int(obs=obs)[i], [centre - half, centre + half])

    def test_leverage(self):
        leverage = self.fit.get_influence().hat_matrix_diag
        close(leverage[[0, 7]], 0.45, 2)
        self.assertLessEqual(leverage[1:7].max(), 0.2405)
        np.testing.assert_allclose(leverage, 1 / 8 + (X - 55) ** 2 / 1950)

    def test_simulation(self):
        slopes = note.simulated_fits()[1]
        close([slopes.mean(), slopes.std()], [9, 1.1], 1)
        rng = np.random.default_rng(99)
        a = X - 55
        y = 275 + 9 * X + rng.normal(0, 50, (200_000, 8))
        b = y @ a / 1950
        sse = ((y - y.mean(axis=1, keepdims=True)) ** 2).sum(axis=1) - 1950 * b**2
        close(b.std(), 50 / np.sqrt(1950), 2)
        self.assertAlmostEqual(sse.mean() / 2500, 6, delta=0.03)
        inside = abs(b - 9) < t.ppf(0.975, 6) * np.sqrt(sse / 6 / 1950)
        self.assertAlmostEqual(inside.mean(), 0.95, delta=0.003)
        self.assertLess(abs(np.corrcoef(b, y.mean(axis=1))[0, 1]), 0.01)

    def test_measurement_error(self):
        close([1950 / 7, 9 * (1950 / 7) / (1950 / 7 + 100)], [279, 6.6], [0, 1])
        rng = np.random.default_rng(3)
        true = rng.normal(55, np.sqrt(1950 / 7), 400_000)
        seen = true + rng.normal(0, 10, true.size)
        self.assertAlmostEqual(linregress(seen, 275 + 9 * true).slope, 6.6, delta=0.05)


class ResidualPlots(unittest.TestCase):
    def test_quoted_values(self):
        good, curve, funnel, far = [case[1:] for case in note.residual_cases()]
        close([linregress(*c).rvalue ** 2 for c in (good, curve)], [0.91, 0.94], 2)
        x, y = far
        close([linregress(x, y).slope, linregress(x[:-1], y[:-1]).slope], [0.64, 0.41], 2)
        x, y = curve
        e = y - np.polyval(np.polyfit(x, y, 1), x)
        self.assertTrue(e[x < 1.5].mean() > 0 > e[(x > 3) & (x < 7)].mean() and e[x > 8.5].mean() > 0)
        x, y = funnel
        e = y - np.polyval(np.polyfit(x, y, 1), x)
        self.assertGreater(e[x > 5].std(), 2 * e[x < 5].std())


class Questions(unittest.TestCase):
    def test_reverse(self):
        back = linregress(Y, X)
        close(
            [back.slope, (900 - 275) / 9, back.intercept + 900 * back.slope], [0.1015, 69.4, 68.2], [4, 1, 1]
        )
        self.assertAlmostEqual(back.slope * 9, 157950 / 172950)

    def test_design(self):
        x = np.repeat([30, 80], 4)
        self.assertEqual(((x - x.mean()) ** 2).sum(), 5000)
        close([50 / np.sqrt(5000), 50 / np.sqrt(1950)], [0.71, 1.13], 2)

    def test_overpriced(self):
        close([(860 - 815) / 50, norm.sf(860, 815, 50)], [0.9, 0.18], [1, 2])

    def test_copies(self):
        twice = sm.OLS(np.tile(Y, 2), sm.add_constant(np.tile(X, 2))).fit()
        close(twice.params, [275, 9], 6)
        close([np.sqrt(twice.scale), twice.bse[1], twice.tvalues[1]], [46.3, 0.74, 12.1], [1, 2, 1])
        self.assertAlmostEqual(twice.rsquared, 157950 / 172950)


if __name__ == "__main__":
    unittest.main()

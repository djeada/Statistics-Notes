"""Recompute the numbers quoted in the note on multiple regression."""

import unittest
import warnings

import numpy as np
import statsmodels.api as sm
from load import load
from scipy.stats import linregress, t

note = load("regression/multiple_regression")
SIZE = np.array([30, 40, 45, 50, 60, 65, 70, 80])
DISTANCE = np.array([1, 4, 2, 5, 4, 3, 5, 8])
RENT = np.array([570, 625, 685, 645, 815, 935, 930, 955])


def close(actual, expected, digits):
    """Equal after rounding to so many decimals (one number of digits, or one per entry)."""
    error = np.abs(np.asarray(actual, float) - expected)
    np.testing.assert_array_less(error, 0.501 * 10.0 ** -np.asarray(digits, float))


def ols(*columns, y=RENT):
    return sm.OLS(y, sm.add_constant(np.column_stack(columns))).fit()


class Flats(unittest.TestCase):
    both = ols(SIZE, DISTANCE)

    def test_data(self):
        for mine, theirs in ((SIZE, note.SIZE), (DISTANCE, note.DISTANCE), (RENT, note.RENT)):
            np.testing.assert_array_equal(mine, theirs)
        simple = load("regression/simple_linear_regression")
        np.testing.assert_array_equal(simple.SIZE, SIZE)
        np.testing.assert_array_equal(simple.RENT, RENT)

    def test_simple_slopes(self):
        close([linregress(SIZE, RENT).slope, linregress(DISTANCE, RENT).slope], [9, 43.125], [6, 6])
        close(linregress(DISTANCE, RENT).pvalue, 0.13, 2)
        close([linregress(SIZE, DISTANCE).slope, linregress(DISTANCE, SIZE).slope], [0.1, 6.09], [6, 2])
        self.assertAlmostEqual(12 - 30 * 0.1, 9)
        close(-30 + 12 * 195 / 32, 43.1, 1)

    def test_like_with_like(self):
        rent = {(s, d): r for s, d, r in zip(SIZE.tolist(), DISTANCE.tolist(), RENT.tolist())}
        four, five = rent[60, 4] - rent[40, 4], rent[70, 5] - rent[50, 5]
        self.assertEqual((four, five, four / 20, five / 20), (190, 285, 9.5, 14.25))
        close((9.5 + 14.25) / 2, 11.9, 1)

    def test_normal_equations(self):
        a, z, d = SIZE - 55, DISTANCE - 4, RENT - 770
        self.assertEqual((a.sum(), z.sum(), d.sum()), (0, 0, 0))
        self.assertEqual((a @ a, a @ z, z @ z, a @ d, z @ d), (1950, 195, 32, 17550, 1380))
        self.assertEqual((17550 * 32 - 195 * 1380, 1950 * 32 - 195**2), (292500, 24375))
        self.assertEqual((292500 / 24375, (1950 * 1380 - 195 * 17550) / 24375), (12, -30))
        close([17550 - 195 * 1380 / 32, 1950 - 195**2 / 32], [9140.6, 761.7], 1)
        X = np.column_stack([np.ones(8, int), SIZE, DISTANCE])
        self.assertEqual((X.T @ X).tolist(), [[8, 440, 32], [440, 26150, 1955], [32, 1955, 160]])
        self.assertEqual((X.T @ RENT).tolist(), [6160, 356350, 26020])
        self.assertEqual((X.T @ X @ [230, 12, -30]).tolist(), (X.T @ RENT).tolist())

    def test_residual_regression(self):
        x, y = note.leftover(SIZE, DISTANCE), note.leftover(RENT, DISTANCE)
        self.assertAlmostEqual(linregress(x, y).slope, 12)
        close([x @ x, x @ x / 1950], [761.7, 0.39], [1, 2])

    def test_statsmodels(self):
        fit = self.both
        close(fit.params, [230, 12, -30], 6)
        close(fit.bse[1:], [0.99, 7.75], 2)
        close(fit.conf_int()[1:], [[9.4, 14.6], [-50, -10]], [[1, 1], [0, 0]])
        close(fit.tvalues[1:], [12.09, -3.87], 2)
        close(fit.pvalues[1:], [0.0001, 0.012], [4, 3])
        close(
            [fit.ssr, fit.scale, np.sqrt(fit.scale), t.ppf(0.975, 5)], [3750, 750, 27.4, 2.571], [6, 6, 1, 3]
        )
        close([fit.rsquared, fit.rsquared_adj, ols(SIZE).rsquared], [0.978, 0.970, 0.913], 3)
        close([fit.fvalue, 172950 - 3750, 172950 / 7], [112.8, 169200, 24707], [1, 0, 0])
        F, p, _ = fit.compare_f_test(ols(SIZE))
        close([F, p, fit.tvalues[2] ** 2], [15, fit.pvalues[2], 15], 6)
        np.testing.assert_allclose(note.f_test(15000, 3750, 1, 5), [F, p])
        b, se, sse, df = note.least_squares(note.design(SIZE, DISTANCE), RENT)
        np.testing.assert_allclose(np.r_[b, se, sse, df], np.r_[fit.params, fit.bse, 3750, 5])

    def test_vif(self):
        r2 = linregress(SIZE, DISTANCE).rvalue ** 2
        close([r2, 1 / (1 - r2), np.sqrt(1 / (1 - r2))], [0.61, 2.56, 1.6], [2, 2, 1])
        self.assertAlmostEqual(self.both.bse[1] ** 2, 750 / (1950 * (1 - r2)))
        close(ols(SIZE).bse[1], 1.13, 2)

    def test_interaction(self):
        fit = ols(SIZE, DISTANCE, SIZE * DISTANCE)
        close([fit.params[3], fit.bse[3]], [0.09, 0.29], 2)

    def test_square_feet(self):
        X = np.column_stack([np.ones(8), SIZE, SIZE * 10.7639])
        self.assertEqual(np.linalg.matrix_rank(X), 2)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            np.testing.assert_allclose(sm.OLS(RENT, X).fit().fittedvalues, 275 + 9 * SIZE)


class Simulations(unittest.TestCase):
    def test_noise_column(self):
        rng = np.random.default_rng(7)
        X = note.design(SIZE, DISTANCE)
        sse, better = [], []
        for _ in range(6000):
            fit = note.least_squares(np.column_stack([X, rng.normal(size=8)]), RENT)
            sse.append(fit[2])
            better.append(fit[2] / 4 < 3750 / 5)
        self.assertAlmostEqual(np.mean(sse) / 3750, 0.8, delta=0.01)
        close(1 - 0.8 * 3750 / 172950, 0.983, 3)
        self.assertAlmostEqual(np.mean(better), 0.37, delta=0.02)
        close(2 * t.sf(1, 4), 0.37, 2)
        full = np.column_stack([X, rng.normal(size=(8, 5))])
        np.testing.assert_allclose(full @ np.linalg.solve(full, RENT), RENT)

    def test_collinearity(self):
        close(1 / (1 - 0.95**2), 10, 0)
        wide, narrow = (note.simulated_coefficients(r, repetitions=20_000) for r in (0.95, 0))
        self.assertAlmostEqual(wide[:, 0].std() / narrow[:, 0].std(), 3.2, delta=0.1)
        close([wide.mean(), narrow.mean()], 1, 1)
        self.assertLess(wide.sum(axis=1).std(), narrow.sum(axis=1).std())
        self.assertGreater(np.mean(note.simulated_coefficients(0.95) < 0), 0.01)


class Questions(unittest.TestCase):
    def test_hidden_extrapolation(self):
        new = Flats.both.get_prediction([[1, 80, 1], [1, 80, 8]])
        close(new.predicted[0], 1160, 6)
        close(new.se, [46, 22], 0)

    def test_importance(self):
        close([SIZE.std(ddof=1), DISTANCE.std(ddof=1)], [16.7, 2.1], 1)
        close([12 * SIZE.std(ddof=1), 30 * DISTANCE.std(ddof=1)], [200, 64], 0)


if __name__ == "__main__":
    unittest.main()

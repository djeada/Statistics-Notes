"""Recompute the numbers quoted in the note on spatial regression."""

import unittest
from fractions import Fraction as F

import numpy as np
import statsmodels.api as sm
from load import load
from scipy import optimize, stats

note = load("spatial_statistics/spatial_regression")
GREEN = np.array([6, 4, 4, 4, 1, 2, 2, 1, 3])
HEAT = np.array([24, 25, 23, 28, 31, 26, 30, 31, 25])
KM = np.array([0, 1, 2] * 3)


def means(side):
    """Row-standardised weights for common sides, written with loops."""
    W = np.zeros((side**2, side**2))
    for r in range(side):
        for c in range(side):
            for a, b in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if 0 <= a < side and 0 <= b < side:
                    W[r * side + c, a * side + b] = 1
    return W / W.sum(axis=1, keepdims=True)


W = means(3)


def moran(e):
    return e @ W @ e / (e @ e)


def series(r, W, steps=400):
    """(I - rW)^-1 as the sum of the powers of rW."""
    total = term = np.eye(len(W))
    for _ in range(steps):
        term = r * term @ W
        total = total + term
    return total


def full_likelihood(kind, X, y):
    """Maximise the density of the multivariate normal over all parameters at once."""

    def minus(p):
        r, *b, log_s = p
        if abs(r) > 0.995:
            return 1e6
        A = np.linalg.inv(np.eye(len(y)) - r * W)
        mean = X @ b if kind == "error" else A @ X @ b
        return -stats.multivariate_normal(mean, np.exp(2 * log_s) * A @ A.T, allow_singular=True).logpdf(y)

    ols = np.linalg.lstsq(X, y, rcond=None)[0]
    best = None
    for start in (-0.5, 0.0, 0.5, 0.8):
        b0 = ols if kind == "error" else ols * (1 - start)
        fit = optimize.minimize(
            minus,
            [start, *b0, 0.0],
            method="Nelder-Mead",
            options={"maxiter": 20000, "maxfev": 20000, "xatol": 1e-8, "fatol": 1e-10},
        )
        best = fit if best is None or fit.fun < best.fun else best
    return best.x[0], best.x[1:-1], -best.fun


class Town(unittest.TestCase):
    def test_line(self):
        np.testing.assert_array_equal(note.TENS, GREEN)
        np.testing.assert_array_equal(note.HEAT, HEAT)
        dx, dy = GREEN - 3, HEAT - 27
        self.assertEqual((dx.sum(), dy.sum(), dx @ dx, dx @ dy, dy @ dy), (0, 0, 22, -32, 76))
        fit = sm.OLS(HEAT, sm.add_constant(GREEN)).fit()
        self.assertAlmostEqual(fit.params[1], -1.45, delta=0.005)
        self.assertAlmostEqual(fit.ssr, 29.45, places=2)
        self.assertAlmostEqual(fit.mse_resid, 4.21, places=2)
        self.assertAlmostEqual(fit.bse[1], 0.44, places=2)
        np.testing.assert_allclose(fit.conf_int()[1], [-2.49, -0.42], atol=0.005)
        self.assertAlmostEqual(stats.t.ppf(0.975, 7), 2.36, places=2)
        self.assertAlmostEqual(fit.llf, -18.1, places=1)
        self.assertAlmostEqual(moran(fit.resid), 0.53, places=2)
        self.assertTrue(np.all(fit.resid[KM == 0] > 0) and np.all(fit.resid[KM == 2] < 0))

    def test_residual_moran_under_independence(self):
        for X, expected in ((sm.add_constant(GREEN), -0.19), (sm.add_constant(np.c_[GREEN, KM]), -0.31)):
            Q = np.linalg.qr(X)[0]
            e = np.random.default_rng(21).normal(size=(1000000, 9))
            e -= e @ Q @ Q.T
            i = np.sum((e @ W) * e, axis=1) / np.sum(e**2, axis=1)
            self.assertAlmostEqual(i.mean(), expected, places=2)
            if expected == -0.19:
                p = np.mean(i >= moran(sm.OLS(HEAT, X).fit().resid))
                self.assertAlmostEqual(1 / p, 9000, delta=2000)

    def test_lake(self):
        fit = sm.OLS(HEAT, sm.add_constant(np.c_[GREEN, KM])).fit()
        np.testing.assert_allclose(fit.params, [34.48, -1.76, -2.21], atol=0.005)
        self.assertAlmostEqual(fit.bse[1], 0.13, places=2)
        self.assertLess(np.abs(fit.resid).max(), 1)
        self.assertAlmostEqual(moran(fit.resid), -0.35, places=2)
        self.assertAlmostEqual(fit.llf, -6.3, places=1)
        self.assertEqual((GREEN - 3) @ (KM - 1), -3)
        self.assertAlmostEqual(-3 / 22, -0.136, places=3)
        self.assertAlmostEqual(fit.params[1] + fit.params[2] * -3 / 22, -32 / 22)
        self.assertAlmostEqual(-1.76 + -2.21 * -0.136, -1.45, delta=0.01)

    def test_likelihood_fits(self):
        X, lake = sm.add_constant(GREEN), sm.add_constant(np.c_[GREEN, KM])
        cases = (
            ("error", X, 0.85, [31.46, -1.63], -14.8),
            ("lag", X, 0.54, None, -17.0),
            ("lag", lake, 0.04, None, None),
            ("error", lake, -0.67, None, None),
        )
        for kind, D, r, b, loglik in cases:
            found = full_likelihood(kind, D, HEAT)
            ours = note.fit_spatial(kind, D, HEAT, W)
            self.assertAlmostEqual(found[0], ours[0], places=3)
            np.testing.assert_allclose(found[1], ours[1], rtol=1e-3)
            self.assertAlmostEqual(found[2], ours[4], places=5)
            self.assertAlmostEqual(found[0], r, delta=0.005)
            if b:
                np.testing.assert_allclose(found[1], b, atol=0.005)
            if loglik:
                self.assertAlmostEqual(found[2], loglik, places=1)

    def test_whitened_residuals(self):
        r, b, _ = full_likelihood("error", sm.add_constant(GREEN), HEAT)
        white = (np.eye(9) - r * W) @ (HEAT - sm.add_constant(GREEN) @ b)
        self.assertAlmostEqual(moran(white), 0.38, places=2)


class CorrelatedErrors(unittest.TestCase):
    def test_mean_and_difference(self):
        S = np.array([[1, 0.8], [0.8, 1]])
        half, minus = np.array([0.5, 0.5]), np.array([1, -1])
        self.assertAlmostEqual(half @ S @ half, 0.9)
        self.assertAlmostEqual(minus @ S @ minus, 0.4)

    def test_standard_errors(self):
        rng = np.random.default_rng(31)
        errors = rng.normal(size=(200000, 9)) @ series(0.6, W).T
        chess = np.array([0, 1, 0, 1, 0, 1, 0, 1, 0])
        for x, ratio in ((GREEN, 1.3), (np.repeat([0, 1, 2], 3), 1.5), (chess, 0.56)):
            X = sm.add_constant(x.astype(float))
            b = errors @ np.linalg.pinv(X).T
            e = errors - b @ X.T
            believed = np.mean(np.sum(e**2, axis=1) / 7) / np.sum((x - x.mean()) ** 2)
            self.assertAlmostEqual(
                b[:, 1].std() / np.sqrt(believed), ratio, delta=0.06 if ratio > 1 else 0.01
            )
            self.assertAlmostEqual(np.divide(*note.slope_spread(x, 0.6, W)[:2]), ratio, delta=0.05)
        S = series(0.6, W) @ series(0.6, W).T
        gls = sm.GLS(HEAT, sm.add_constant(GREEN), sigma=S).fit()
        plain = note.slope_spread(GREEN, 0.6, W)[0]
        self.assertAlmostEqual(np.sqrt(gls.normalized_cov_params[1, 1]) / plain, 0.9, delta=0.01)

    def test_three_thermometers(self):
        S = np.array([[1, 0.8, 0], [0.8, 1, 0], [0, 0, 1]])
        fit = sm.GLS([31, 30, 25], np.ones(3), sigma=S).fit()
        self.assertAlmostEqual(fit.params[0], 27.89, places=2)
        self.assertAlmostEqual(fit.normalized_cov_params[0, 0], 0.47, places=2)
        self.assertAlmostEqual((30 - 0.8 * 31) / 0.6, 8.67, places=2)
        second = F(1, 3)
        top, bottom = 31 + F(26, 3) * second + 25, 1 + second**2 + 1
        self.assertAlmostEqual(float(top), 58.89, places=2)
        self.assertAlmostEqual(float(bottom), 2.11, places=2)
        self.assertAlmostEqual(float(top / bottom), 27.89, places=2)
        self.assertAlmostEqual(np.mean([31, 30, 25]), 28.67, places=2)
        self.assertAlmostEqual(S.sum() / 9, 0.51, places=2)
        effect = np.linalg.pinv(np.linalg.solve(np.linalg.cholesky(S), np.ones((3, 1))))
        weights = (effect @ np.linalg.inv(np.linalg.cholesky(S)))[0]
        np.testing.assert_allclose(weights, [0.26, 0.26, 0.47], atol=0.005)

    def test_correlations(self):
        self.assertAlmostEqual(4 * np.exp(-0.5) / 5, 0.49, places=2)
        A = series(0.5, np.array([[0, 1], [1, 0]]))
        S = A @ A.T
        self.assertAlmostEqual(S[0, 1] / S[0, 0], 0.8)
        lam = 0.37
        exact = np.array([[1 + lam**2, 2 * lam], [2 * lam, 1 + lam**2]]) / (1 - lam**2) ** 2
        np.testing.assert_allclose(note.error_covariance(lam, np.array([[0, 1], [1, 0]])), exact)

    def test_hills(self):
        hill = np.repeat(np.arange(10), 10)
        X = sm.add_constant(hill.astype(float))
        S = 0.5 * (hill[:, None] == hill) + 0.5 * np.eye(100)
        P = np.linalg.pinv(X)
        true = (P @ S @ P.T)[1, 1]
        known_variance = (P @ P.T)[1, 1]
        self.assertAlmostEqual(true / known_variance, 5.5)
        self.assertAlmostEqual(np.sqrt(5.5), 2.3, delta=0.05)
        s2 = np.trace((np.eye(100) - X @ P) @ S) / 98
        self.assertAlmostEqual(np.sqrt(true / known_variance / s2), 2.5, delta=0.05)


class LagModel(unittest.TestCase):
    def test_impacts(self):
        P = -1.2 * series(0.5, W)
        expected = [-0.13, -0.27, -0.13, -0.27, -1.33, -0.27, -0.13, -0.27, -0.13]
        np.testing.assert_allclose(P[:, 4], expected, atol=0.005)
        direct, total = np.trace(P) / 9, P.sum() / 9
        self.assertAlmostEqual(direct, -1.34, places=2)
        self.assertAlmostEqual(total, -2.40)
        self.assertAlmostEqual(total - direct, -1.06, places=2)
        np.testing.assert_allclose(note.impacts(0.5, -1.2, W), P)

    def test_two_districts(self):
        A = series(0.4, np.array([[0, 1], [1, 0]]))
        self.assertAlmostEqual(A[1, 0], 0.4 / (1 - 0.4**2))

    def test_simulation(self):
        """Independent and smaller than the one in the script, so with wider limits."""
        side, n = 10, 100
        weights = means(side)
        eigenvalues = np.linalg.eigvals(weights).real
        x = np.random.default_rng(11).normal(size=n) @ series(0.7, weights).T
        x = 1.5 * (x - x.mean()) / x.std()
        X, rng = sm.add_constant(x), np.random.default_rng(77)
        spread, multiplier = series(0.6, weights), series(0.5, weights)
        inside, naive, ml = [], [], []
        for _ in range(500):
            y = X @ [30, -1.2] + spread @ rng.normal(size=n)
            low, high = sm.OLS(y, X).fit().conf_int()[1]
            _, b, se, _, _ = note.fit_spatial("error", X, y, weights, eigenvalues)
            inside.append([low < -1.2 < high, abs(b[1] + 1.2) < 1.96 * se[1]])
            y = multiplier @ (X @ [15, -1.2] + rng.normal(size=n))
            naive.append(sm.OLS(y, np.c_[X, weights @ y]).fit().params[2])
            ml.append(note.fit_spatial("lag", X, y, weights, eigenvalues)[0])
        np.testing.assert_allclose(np.mean(inside, axis=0), [0.85, 0.94], atol=0.04)
        self.assertAlmostEqual(np.mean(naive), 0.55, delta=0.01)
        self.assertAlmostEqual(np.mean(ml), 0.49, delta=0.01)

    def test_error_stays_with_more_districts(self):
        weights, rng = means(30), np.random.default_rng(5)
        multiplier, naive = np.linalg.inv(np.eye(900) - 0.5 * weights), []
        x = 1.5 * stats.zscore(np.linalg.solve(np.eye(900) - 0.7 * weights, rng.normal(size=900)))
        for _ in range(30):
            y = multiplier @ (15 - 1.2 * x + rng.normal(size=900))
            naive.append(sm.OLS(y, np.c_[np.ones(900), x, weights @ y]).fit().params[2])
        self.assertGreater(np.mean(naive), 0.53)


if __name__ == "__main__":
    unittest.main()

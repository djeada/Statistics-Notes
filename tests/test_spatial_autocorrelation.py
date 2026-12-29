"""Recompute the numbers quoted in the note on spatial autocorrelation."""

import unittest
from fractions import Fraction as F
from itertools import combinations, permutations
from math import comb, factorial, sqrt

import numpy as np
from load import load
from scipy import stats

note = load("spatial_statistics/spatial_autocorrelation")
HEAT = (24, 25, 23, 28, 31, 26, 30, 31, 25)
Z = [v - 27 for v in HEAT]
LINKS = [(i, j) for i, j in combinations(range(9), 2) if (j - i == 1 and j % 3) or j - i == 3]
NEIGHBOURS = [[j for j in range(9) if (min(i, j), max(i, j)) in LINKS] for i in range(9)]
LAGS = [F(sum(Z[j] for j in NEIGHBOURS[i]), len(NEIGHBOURS[i])) for i in range(9)]


def grid(side):
    """Row-standardised weights of a square grid, written with loops."""
    W = np.zeros((side**2, side**2))
    for r in range(side):
        for c in range(side):
            for a, b in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if 0 <= a < side and 0 <= b < side:
                    W[r * side + c, a * side + b] = 1
    return W / W.sum(axis=1, keepdims=True)


class Global(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.maps = np.array(list(permutations(Z)), dtype=float)
        i, j = np.array(LINKS).T
        cls.moran = cls.maps[:, i] * cls.maps[:, j] @ np.ones(12) / 12 / (76 / 9)
        cls.geary = ((cls.maps[:, i] - cls.maps[:, j]) ** 2 @ np.ones(12)) / 24 / 9.5
        cls.standardised = 9 / 9 * np.sum((cls.maps @ grid(3)) * cls.maps, axis=1) / 76

    def test_by_hand(self):
        products = [Z[i] * Z[j] for i, j in LINKS]
        self.assertEqual((len(products), sum(products), sum(p > 0 for p in products)), (12, 32, 8))
        self.assertEqual([z * z for z in Z], [9, 4, 16, 1, 16, 1, 9, 16, 4])
        self.assertEqual(sum(z * z for z in Z), 76)
        value = F(32, 12) / F(76, 9)
        self.assertAlmostEqual(float(value), 0.316, places=3)
        self.assertAlmostEqual(note.moran(note.HEAT, note.LINKS), float(value))
        self.assertAlmostEqual(note.moran(note.HEAT * 1.8 + 32, note.LINKS), float(value))
        standardised = sum(z * lag for z, lag in zip(Z, LAGS)) / 76
        self.assertAlmostEqual(float(standardised), 0.325, places=3)
        self.assertAlmostEqual(note.moran(note.HEAT, note.MEANS), float(standardised))

    def test_limits(self):
        rng = np.random.default_rng(0)
        i, j = np.array(LINKS).T
        adjacency = np.zeros((9, 9))
        adjacency[i, j] = adjacency[j, i] = 1
        found = []
        for sign in (1, -1):
            z = rng.normal(size=9)
            for _ in range(4000):
                z = sign * adjacency @ z + 5 * z
                z = (z - z.mean()) / np.linalg.norm(z - z.mean())
            found.append(9 / 12 * np.sum(z[i] * z[j]))
        np.testing.assert_allclose(found, [0.53, -1.06], atol=0.005)
        np.testing.assert_allclose(note.limits(note.LINKS), found[::-1], atol=1e-6)

    def test_all_arrangements(self):
        self.assertEqual(len(self.maps), factorial(9))
        self.assertEqual(factorial(9), 362880)
        count = np.sum(self.moran >= 0.3157)
        self.assertEqual(count, 12224)
        self.assertAlmostEqual(100 * count / 362880, 3.4, places=1)
        self.assertAlmostEqual(np.mean(np.abs(self.moran + 0.125) >= 0.4407), 0.079, places=3)
        self.assertAlmostEqual(self.moran.mean(), -0.125)
        self.assertAlmostEqual(self.moran.std(), 0.25, places=2)
        np.testing.assert_allclose([self.moran.min(), self.moran.max()], [-0.99, 0.50], atol=0.005)

    def test_random_arrangements(self):
        rng = np.random.default_rng(1)
        reached = 0
        for _ in range(999):
            x = rng.permutation(note.HEAT) - 27
            reached += sum(x[i] * x[j] for i, j in LINKS) >= 32
        self.assertEqual(reached, 30)
        self.assertEqual((reached + 1) / 1000, 0.031)

    def test_geary(self):
        squares = [(Z[i] - Z[j]) ** 2 for i, j in LINKS]
        self.assertEqual(sum(squares), 142)
        self.assertEqual(sum(len(n) * z * z for n, z in zip(NEIGHBOURS, Z)), 206)
        self.assertAlmostEqual(142 / 24, 5.92, places=2)
        self.assertEqual(np.var(HEAT, ddof=1), 9.5)
        self.assertAlmostEqual(142 / 24 / 9.5, 0.62, places=2)
        self.assertAlmostEqual(note.geary(note.HEAT, note.LINKS), 142 / 24 / 9.5)
        pairs = [(a - b) ** 2 / 2 for a, b in combinations(HEAT, 2)]
        self.assertAlmostEqual(np.mean(pairs), 9.5)
        self.assertAlmostEqual(self.geary.mean(), 1)
        self.assertAlmostEqual(np.mean(self.geary <= 142 / 24 / 9.5 + 1e-9), 0.048, places=3)
        self.assertAlmostEqual(np.corrcoef(self.moran, self.geary)[0, 1], -0.97, places=2)

    def test_geary_with_equal_numbers_of_neighbours(self):
        ring = np.roll(np.eye(9), 1, axis=1) + np.roll(np.eye(9), -1, axis=1)
        self.assertAlmostEqual(note.geary(note.HEAT, ring), 8 / 9 * (1 - note.moran(note.HEAT, ring)))

    def test_trend(self):
        z = np.repeat([-1, 0, 1], 3)
        self.assertAlmostEqual(np.mean([z[i] * z[j] for i, j in LINKS]) / np.mean(z**2), 0.50)

    def test_own_neighbour(self):
        self.assertAlmostEqual(9 / 33 * 140 / 76, 0.50, places=2)
        self.assertAlmostEqual(24 * 76 / 72, 25.3, places=1)
        self.assertAlmostEqual(9 / 33 * 50.7 / 76, 0.18, places=2)
        with_self = 9 / 33 * (76 + 2 * 12 * self.moran * 76 / 9) / 76
        self.assertAlmostEqual(with_self.mean(), 0.18, places=2)


class Local(unittest.TestCase):
    def test_scatterplot(self):
        self.assertEqual([LAGS[8], LAGS[6]], [F(3, 2), F(5, 2)])
        fit = np.linalg.lstsq(np.array(Z, dtype=float)[:, None], np.array(LAGS, dtype=float), rcond=None)
        self.assertAlmostEqual(fit[0][0], 0.325, places=3)
        r = stats.pearsonr(Z, [float(v) for v in LAGS]).statistic
        self.assertAlmostEqual(r, 0.72, places=2)
        self.assertEqual(sum(z * lag > 0 for z, lag in zip(Z, LAGS)), 8)

    def test_local_values(self):
        local = [float(z * lag / F(76, 9)) for z, lag in zip(Z, LAGS)]
        np.testing.assert_allclose(
            np.round(local, 2), [0.18, 0.24, 0.71, 0.16, 0.24, 0.08, 0.89, 0.79, -0.36]
        )
        self.assertAlmostEqual(np.mean(local), 0.325, places=3)
        np.testing.assert_allclose(note.local_moran(note.HEAT, note.MEANS), local)

    def test_exact_local_tests(self):
        p = []
        for i in range(9):
            others = Z[:i] + Z[i + 1 :]
            sums = [sum(c) for c in combinations(others, len(NEIGHBOURS[i]))]
            observed = sum(Z[j] for j in NEIGHBOURS[i])
            p.append(np.mean([s >= observed if observed > 0 else s <= observed for s in sums]))
        self.assertEqual(comb(8, 2), 28)
        self.assertAlmostEqual(p[6], 3 / 28)
        self.assertAlmostEqual(min(p), 0.07, delta=0.005)
        self.assertGreaterEqual(min(p), 0.07)
        np.testing.assert_allclose(note.exact_local_p(note.HEAT, note.MEANS)[:, 0], p)

    def test_two_simulated_maps(self):
        W = grid(15)
        inside = np.zeros((15, 15), dtype=bool)
        inside[8:13, 2:7] = True
        self.assertEqual(inside.sum(), 25)
        expected = ((0, 11, 0), (23, 13, 5))
        for values, (patch, outside, kept) in zip(note.noise_and_patch(), expected):
            p = note.random_local_p(values.ravel(), W)
            raw = p < 0.05
            self.assertEqual((raw[inside.ravel()].sum(), raw[~inside.ravel()].sum()), (patch, outside))
            adjusted = stats.false_discovery_control(p) <= 0.05
            self.assertEqual((adjusted.sum(), adjusted[inside.ravel()].sum()), (kept, kept))
            # second route for the p-values: a normal approximation without replacement
            z = values.ravel() - values.mean()
            others = (np.sum(z**2) - z**2) / 224 - (z / 224) ** 2
            k = (W > 0).sum(axis=1)
            approx = 2 * stats.norm.sf(np.abs(W @ z + z / 224) / np.sqrt(others / k * (224 - k) / 223))
            self.assertGreater(np.corrcoef(p, approx)[0, 1], 0.99)


class Residuals(unittest.TestCase):
    def test_plane(self):
        import statsmodels.api as sm

        row, column = np.divmod(np.arange(9), 3)
        X = sm.add_constant(np.column_stack([row, column]))
        i, j = np.array(LINKS).T

        def residual_moran(y):
            e = sm.OLS(y, X).fit().resid
            return 9 / 12 * np.sum(e[i] * e[j]) / np.sum(e**2)

        self.assertAlmostEqual(residual_moran(np.array(HEAT)), 0.02, places=2)
        rng = np.random.default_rng(5)
        simulated = np.array([residual_moran(rng.normal(size=9)) for _ in range(4000)])
        self.assertAlmostEqual(simulated.mean(), -0.33, delta=0.015)
        observed, mean, p = note.residual_moran(X, note.HEAT, note.LINKS)
        self.assertAlmostEqual(mean, -1 / 3)
        self.assertAlmostEqual(p, 0.003, delta=0.001)
        self.assertLess(np.mean(simulated >= 0.02), 0.008)
        self.assertAlmostEqual(observed, 0.02, places=2)

    def test_grid_of_225(self):
        W = grid(15)
        noise = np.random.default_rng(12).normal(size=(3000, 225))
        noise -= noise.mean(axis=1, keepdims=True)
        spread = np.std(np.sum((noise @ W) * noise, axis=1) / np.sum(noise**2, axis=1))
        self.assertAlmostEqual(spread, 0.05, delta=0.005)
        self.assertAlmostEqual((0.20 + 1 / 224) / spread, 4, delta=0.5)
        self.assertAlmostEqual((0.20 + 0.125) / 0.25, 1.3, places=1)
        self.assertAlmostEqual(-1 / 224, -0.004, places=3)
        self.assertLess(sqrt(2 / (4 * 225)), 0.05)


if __name__ == "__main__":
    unittest.main()

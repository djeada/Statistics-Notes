"""Recalculate the numbers in the solutions of exercises/spatial_statistics."""

import contextlib
import io
import itertools
import math
import re
import unittest

import numpy as np
from load import ROOT
from scipy import stats
from scipy.spatial import cKDTree
from scipy.spatial.distance import pdist

FOLDER = ROOT / "exercises/spatial_statistics"
PHI = stats.norm.cdf
CODE = re.compile(r"```python\n(.*?)```\n\n```text\n(.*?)```", re.DOTALL)


class Case(unittest.TestCase):
    def near(self, value, printed, digits):
        """The value rounds to the printed number."""
        self.assertLessEqual(abs(value - printed), 0.5001 * 10**-digits, (value, printed))

    def run_code(self, name):
        blocks = CODE.findall((FOLDER / f"{name}.md").read_text())
        self.assertTrue(blocks)
        for code, printed in blocks:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                exec(code, {})  # noqa: S102
            self.assertEqual(out.getvalue(), printed)


class SpatialWeights(Case):
    def test_1_road(self):
        w = np.diag([1.0] * 3, 1) + np.diag([1.0] * 3, -1)
        x = np.array([10, 20, 40, 30])
        np.testing.assert_array_equal(w @ x, [20, 50, 50, 40])
        means = w @ x / w.sum(axis=1)
        np.testing.assert_array_equal(means, [20, 25, 25, 40])
        self.assertEqual((x.mean(), means.mean()), (25, 27.5))

    def test_2_chessboard(self):
        row, column = np.divmod(np.arange(64), 8)
        dr, dc = abs(row[:, None] - row), abs(column[:, None] - column)
        side, corner = dr + dc == 1, np.maximum(dr, dc) == 1
        self.assertEqual((side.sum() / 2, corner.sum() / 2), (112, 210))
        self.assertEqual(side.sum() / 64, 3.5)
        self.near(corner.sum() / 64, 6.6, 1)
        self.assertEqual((corner.sum(axis=1) < 8).sum(), 28)
        self.near(28 / 64, 0.44, 2)

    def test_3_distances(self):
        d, x = np.array([0.5, 1, 4]), np.array([60, 50, 20])
        for power, printed in ((0, 43.3), (1, 53.8), (2, 57.5)):
            for unit in (1, 1000):
                self.near(np.average(x, weights=(unit * d) ** -power), printed, 1)

    def test_4_nearest(self):
        place = np.array([0, 1, 3, 7])
        d = abs(place[:, None] - place) + 100 * np.eye(4)
        np.testing.assert_array_equal(d.argmin(axis=1), [1, 0, 1, 2])
        self.assertEqual(
            [(d <= 2).sum(axis=1).tolist(), (d <= 4).sum(axis=1).tolist()],
            [[1, 2, 1, 0], [2, 2, 3, 1]],
        )

    def test_5_rates(self):
        self.assertEqual((4 + 20) / 2, 12)
        self.near((4000 + 1000) / 105_000, 0.048, 3)

    def test_7_river(self):
        w = np.zeros((4, 4), int)
        w[1, 0] = w[2, 1] = w[2, 3] = 1
        square = w @ w
        self.assertEqual((square[2, 0], square.sum(), (square @ w).sum()), (1, 1, 0))
        both = w + w.T
        np.testing.assert_array_equal(np.diag(both @ both), [1, 2, 2, 1])


class SpatialDataAndDistance(Case):
    def test_1_decimals(self):
        high, wide = 1.112, 1.112 * np.cos(np.radians(60))
        self.near(wide, 0.556, 3)
        self.near(np.hypot(high, wide) / 2, 0.62, 2)
        self.near(np.hypot(high, wide) / 2 * 100, 62, 0)
        self.near(np.hypot(high, wide) / 2 * 10, 6, 0)

    def test_2_date_line(self):
        one = 111.2 * np.cos(np.radians(17))
        self.assertAlmostEqual(179.9 + 179.8, 359.7)
        self.near(359.7 * one, 38_251, 0)
        self.near(0.3 * one, 31.9, 1)
        self.near((179.9 - 179.8) / 2, 0.05, 2)
        lat, lon = np.radians(17), np.radians([179.9, -179.8])
        h = np.cos(lat) ** 2 * np.sin((lon[1] - lon[0]) / 2) ** 2
        self.near(2 * 6371 * np.arcsin(np.sqrt(h)), 31.9, 1)

    def test_3_two_units(self):
        heat, green = np.array([[21, 23], [27, 29]]), np.array([[5, 1], [4, 3]])
        for axis, means, r, kept in (
            (1, ([22, 28], [3, 3.5]), 1, 9),
            (0, ([24, 26], [4.5, 2]), -1, 1),
        ):
            np.testing.assert_array_equal((heat.mean(axis=axis), green.mean(axis=axis)), means)
            self.assertAlmostEqual(np.corrcoef(*means)[0, 1], r)
            self.assertEqual(
                (heat.mean(axis=axis).var(), heat.var(axis=axis).mean()),
                (kept, 10 - kept),
            )
        self.near(np.corrcoef(heat.ravel(), green.ravel())[0, 1], -0.11, 2)

    def test_4_lake(self):
        self.assertAlmostEqual((0.3 - 0.2) / (1 - 0.2) * 1000, 125)

    def test_5_hot_spots(self):
        place, square = stats.norm.sf(38, 30, 4), stats.norm.sf(38, 30, 3)
        self.near(100 * place, 2.3, 1)
        self.near(100 * square, 0.4, 1)
        self.near(place / square, 6, 0)
        self.near(stats.norm.sf(38, 36, 7**0.5), 0.22, 2)

    def test_6_ambulance(self):
        place, people = np.array([0, 2, 10]), np.array([100, 100, 300])
        stand = np.linspace(0, 10, 1001)
        way = abs(stand[:, None] - place)
        mean, square, longest = (
            way @ people / 500,
            way**2 @ people / 500,
            way.max(axis=1),
        )
        self.assertEqual([stand[v.argmin()].round(9) for v in (mean, square, longest)], [10, 6.4, 5])
        for at, printed in ((10, 3.6), (5, 4.6), (8, 4.0)):
            self.near(np.interp(at, stand, mean), printed, 1)
        allowed = stand[longest <= 8 + 1e-9]
        self.assertAlmostEqual(allowed.min(), 2)
        self.assertAlmostEqual(allowed.max(), 8)
        self.assertAlmostEqual(allowed[mean[longest <= 8 + 1e-9].argmin()], 8)

    def test_7_street(self):
        u = (np.arange(1000) + 0.5) / 1000
        d = abs(u[:, None] - u)
        self.near(d.mean(), 1 / 3, 4)
        self.near((1 - d).mean(), 2 / 3, 4)
        self.near(np.exp(-d).mean(), 0.736, 3)
        self.near(2 * np.exp(-1), 0.736, 3)
        self.near(np.exp(-1 / 3), 0.717, 3)


def grid(n):
    """Rows, columns, and the weights for common sides and for corners alone."""
    row, column = np.divmod(np.arange(n * n), n)
    down, right = abs(row[:, None] - row), abs(column[:, None] - column)
    return (
        row,
        column,
        (down + right == 1).astype(float),
        (down * right == 1).astype(float),
    )


def moran(x, w):
    z = np.asarray(x, dtype=float) - np.mean(x)
    return len(z) / w.sum() * (z @ w @ z) / (z @ z)


class SpatialAutocorrelation(Case):
    def test_1_houses(self):
        w = np.diag([1.0] * 3, 1) + np.diag([1.0] * 3, -1)
        self.near(moran([4, 5, 9, 10], w), 0.41, 2)
        every = [moran(p, w) for p in itertools.permutations([4, 5, 9, 10])]
        self.assertAlmostEqual(np.mean(every), -1 / 3)
        self.assertEqual((np.sum(np.array(every) >= every[0] - 1e-9), len(every)), (2, 24))
        self.near(2 / 24, 0.083, 3)

    def test_2_chessboard(self):
        row, column, side, corner = grid(8)
        self.assertEqual((side.sum() / 2, corner.sum() / 2), (112, 98))
        board = (row + column) % 2
        self.assertAlmostEqual(moran(board, side), -1)
        self.near(moran(board, side + corner), -0.067, 3)
        self.near(-1 / 63, -0.016, 3)
        rng = np.random.default_rng(0)
        chance = [moran(rng.permutation(board), side + corner) for _ in range(4000)]
        self.near(np.std(chance), 0.065, 2)

    def test_3_permutations(self):
        self.assertAlmostEqual(0.048 * 200 - 1, 8.6)
        self.near(np.sqrt(0.05 * 0.95 / 199), 0.015, 3)
        self.assertEqual(round(0.05 * 0.95 / 0.002**2), 11_875)

    def test_4_interpolated_noise(self):
        rng = np.random.default_rng(1)
        at, readings = rng.uniform(0, 100, (20, 2)), rng.normal(size=20)
        row, column = np.divmod(np.arange(10_000), 100)
        near = 1 / ((row[:, None] - at[:, 0]) ** 2 + (column[:, None] - at[:, 1]) ** 2)
        z = (near @ readings / near.sum(axis=1)).reshape(100, 100)
        z -= z.mean()
        links = np.concatenate([(z[1:] * z[:-1]).ravel(), (z[:, 1:] * z[:, :-1]).ravel()])
        self.assertGreater(links.mean() / (z**2).mean(), 0.97)

    def test_5_satellite(self):
        for n, printed in ((8, 0.86), (32, 0.97)):
            _, column, side, _ = grid(n)
            self.assertEqual(side.sum() / 2, 2 * n * (n - 1))
            self.assertAlmostEqual(moran(column < n / 2, side), 1 - 1 / (n - 1))
            self.near(1 - 1 / (n - 1), printed, 2)

    def test_6_clusters(self):
        self.assertEqual(200 * 0.05, 10)
        self.near(stats.binom.std(200, 0.05), 3.08, 2)
        self.assertGreater((30 - 10) / stats.binom.std(200, 0.05), 6)
        self.near(10 * stats.binom.std(20, 0.05), 9.7, 1)
        self.near(stats.binom.sf(2, 20, 0.05), 0.075, 3)

    def test_7_everybody(self):
        x = np.random.default_rng(2).normal(size=12)
        w = 1 - np.eye(12)
        self.assertAlmostEqual(moran(x, w), -1 / 11)
        half = (x[:, None] - x) ** 2 / 2
        self.assertAlmostEqual(half.sum() / (12 * 11) / x.var(ddof=1), 1)


class SpatialRegression(Case):
    def test_1_street(self):
        for m, printed in ((1, 1), (2, 0.9), (10, 0.82)):
            sigma = np.full((m, m), 0.8) + 0.2 * np.eye(m)
            self.assertAlmostEqual(sigma.mean(), printed)
        self.assertEqual(1 / 0.8, 1.25)
        self.assertAlmostEqual((1 - 0.9) / (1 - 0.8), 0.5)

    def test_2_income(self):
        self.assertEqual(2 / (1 - 0.75), 8)

    def test_3_trees(self):
        w = np.array([[0, 1, 0], [0.5, 0, 0.5], [0, 1, 0]])
        change = -1.2 * np.linalg.inv(np.eye(3) - 0.5 * w)
        np.testing.assert_allclose(change[:, 0], [-1.4, -0.4, -0.2])
        np.testing.assert_allclose(change[:, 1], [-0.8, -1.6, -0.8])
        np.testing.assert_allclose(change.sum(axis=0), [-2, -3.2, -2])
        self.assertAlmostEqual(change.sum(axis=0).mean(), -2.4)

    def test_4_lamps(self):
        self.assertEqual(-2 + 6 * 0.5, 1)
        # Lamps and density both vary smoothly over 14 by 14 districts; the error model knows its lambda.
        rng = np.random.default_rng(3)
        w = grid(14)[2]
        whiten = np.eye(196) - 0.6 * w / w.sum(axis=1, keepdims=True)
        smooth = np.linalg.inv(whiten)
        slopes = []
        for _ in range(100):
            lamps, other = rng.normal(size=(2, 196)) @ smooth.T
            y = -2 * lamps + 6 * (0.5 * lamps + 0.5 * other)
            x = np.column_stack([np.ones(196), lamps])
            slopes.append([np.linalg.lstsq(a @ x, a @ y, rcond=None)[0][1] for a in (np.eye(196), whiten)])
        np.testing.assert_allclose(np.mean(slopes, axis=0), [1, 1], atol=0.1)

    def test_5_correlation(self):
        a = np.linalg.inv(np.array([[1, -0.6], [-0.6, 1]]))
        sigma = a @ a.T
        self.near(sigma[0, 1] / sigma[0, 0], 0.88, 2)

    def test_6_plots(self):
        place = np.arange(1, 5)
        r = 0.6 ** abs(place[:, None] - place)
        rows = (
            ("AABB", 1.2, 1.536, 0.832, 2),
            ("ABAB", 0.72, 2.016, 0.352, 1),
            ("ABBA", 0.816, 1.92, 0.448, 0),
        )
        for layout, equal, unequal, variance, soil in rows:
            sign = np.array([-1 if kind == "A" else 1 for kind in layout])
            same = sign[:, None] == sign
            self.assertAlmostEqual((r[same].sum() - 4) / 2, equal)
            self.assertAlmostEqual(r[~same].sum() / 2, unequal)
            self.assertAlmostEqual(sign @ r @ sign / 4, variance)
            self.assertEqual(sign @ place / 2, soil)
            self.assertEqual(sign @ sign / 4, 1)

    def test_7_determinant(self):
        lam = np.linspace(0, 0.9999, 100_000)
        density = [stats.norm.logpdf(3 - 3 * v).sum() * 2 for v in (0.0, 0.5)]
        self.assertAlmostEqual(density[1] - density[0], 9 - 9 * 0.25)
        best = lam[np.argmax(np.log(1 - lam**2) - 9 * (1 - lam) ** 2)]
        self.near(best, 0.78, 2)
        self.near(9 * (1 - best) ** 2 * (1 + best), best, 3)
        w = np.array([[0, 1], [1, 0]])
        self.assertAlmostEqual(np.linalg.det(np.eye(2) - 0.3 * w), 1 - 0.3**2)


class Geostatistics(Case):
    def test_1_ridges(self):
        z = np.array([5, 9, 5, 9, 5, 9])
        found = [np.mean((z[k:] - z[:-k]) ** 2) / 2 for k in (1, 2, 3)]
        self.assertEqual(found, [8, 0, 8])
        self.assertEqual((z.mean() - 5, 9 - z.mean()), (2, 2))

    def test_2_zinc(self):
        cov = lambda h: 2.7 * np.exp(-h / 15)
        self.near(cov(15) / 3, 0.33, 2)
        self.near(15 * np.log(1.8), 8.8, 1)
        self.near(cov(15 * np.log(1.8)) / 3, 0.5, 9)
        self.near(cov(0) / 3, 0.9, 9)
        self.near(0.3 * 1000**2, 300_000, 0)
        self.near(2.7 * 1000**2, 2_700_000, 0)

    def test_3_range(self):
        first, second = 150 / np.log(20), 150 / np.sqrt(np.log(20))
        self.near(first, 50.1, 1)
        self.near(second, 86.7, 1)
        for h, a, b in ((10, 0.82, 0.99), (75, 0.22, 0.47), (150, 0.05, 0.05)):
            self.near(np.exp(-h / first), a, 2)
            self.near(np.exp(-((h / second) ** 2)), b, 2)
        rough, smooth = (
            2 - 2 * np.exp(-10 / first),
            2 - 2 * np.exp(-((10 / second) ** 2)),
        )
        self.near(rough, 0.362, 3)
        self.near(smooth, 0.026, 3)
        self.near(rough / smooth, 14, 0)

    def test_4_spade(self):
        self.near(1.2 / 4 + 0.4, 0.7, 9)
        self.near(1.2 + 0.4 / 4, 1.3, 9)
        self.near(0.4 / 4 + 1.2, 1.3, 9)

    def test_5_flat(self):
        self.near(np.exp(-4), 0.018, 3)
        self.near(100 * (1 - np.exp(-4)), 98, 0)

    def test_6_variance(self):
        z = np.array([8, 11, 14])
        half = pdist(z[:, None], "sqeuclidean") / 2
        self.assertEqual((sorted(half), half.mean(), z.var(ddof=1)), ([4.5, 4.5, 18], 9, 9))
        z = np.random.default_rng(4).normal(size=25)
        self.assertAlmostEqual(pdist(z[:, None], "sqeuclidean").mean() / 2, z.var(ddof=1))

    def test_7_doubling(self):
        for power, printed, digits in ((1, 2, 9), (1.5, 2.83, 2), (2, 4, 9), (3, 8, 9)):
            self.near(2**power, printed, digits)
        # -gamma must be positive semidefinite for coefficients that add up to zero
        s = np.linspace(0, 3, 13)
        center = np.eye(13) - 1 / 13
        for power, allowed in ((1, True), (1.5, True), (2, True), (3, False)):
            lowest = np.linalg.eigvalsh(-center @ abs(s[:, None] - s) ** power @ center).min()
            self.assertEqual(lowest > -1e-9, allowed)


def krige(sites, targets, gamma):
    """Weights and multipliers of ordinary kriging, one column for each target."""
    n = len(sites)
    between = gamma(abs(np.subtract.outer(sites, sites)))
    system = np.block([[between, np.ones((n, 1))], [np.ones((1, n)), np.zeros((1, 1))]])
    right = np.vstack([gamma(abs(np.subtract.outer(sites, targets))), np.ones(len(targets))])
    solution = np.linalg.solve(system, right)
    return solution, np.sum(solution * right, axis=0)


class Kriging(Case):
    def test_1_dots(self):
        solution, variance = krige([0, 10], [3, 15], lambda h: h)
        np.testing.assert_allclose(solution, [[0.7, 0], [0.3, 1], [0, 5]], atol=1e-12)
        np.testing.assert_allclose(variance, [4.2, 10])
        np.testing.assert_allclose([4, 10] @ solution[:2], [5.8, 10])

    def test_2_new_sample(self):
        x = (np.arange(1000) + 0.5) / 100
        for sites, largest, mean in (
            ([0, 4, 10], 3, 1.73),
            ([0, 2, 4, 10], 3, 1.47),
            ([0, 4, 7, 10], 2, 1.13),
        ):
            _, variance = krige(sites, x, lambda h: h)
            self.near(variance.max(), largest, 2)
            self.near(variance.mean(), mean, 2)
            left = np.array(sites)[np.searchsorted(sites, x) - 1]
            gap = np.array(sites)[np.searchsorted(sites, x)] - left
            np.testing.assert_allclose(variance, 2 * (x - left) * (gap - x + left) / gap)

    def test_3_textbook(self):
        self.assertAlmostEqual(20 + 0.3 * 4 + 0.2 * (-2), 20.8)
        for total, wrong in ((0.5, 1), (0.95, 0.1)):
            self.assertAlmostEqual(22 - (20 + total * (22 - 20)), wrong)

    def test_4_lead(self):
        self.assertAlmostEqual(np.dot([1.3, -0.6, 0.3], [2, 6, 1]), -0.7)
        self.assertAlmostEqual(1.3 - 0.6 + 0.3, 1)

    def test_5_fertilizer(self):
        p = stats.norm.cdf(10, 10.5, 0.9)
        self.near(p, 0.29, 2)
        self.near(50 * p, 14.5, 1)
        for sd, printed in ((0.9, 10.76), (1.6, 11.35)):
            self.near(10 + stats.norm.ppf(0.8) * sd, printed, 2)
            self.near(stats.norm.cdf(10, 10 + stats.norm.ppf(0.8) * sd, sd), 0.2, 9)

    def test_6_too_narrow(self):
        self.near(1.96 / 1.6, 1.225, 3)
        self.near(2 * PHI(1.225) - 1, 0.78, 2)
        curve = lambda h: np.where(h > 0, 0.2 + 2.8 * (1 - np.exp(-h / 1.5)), 0)
        old, old_variance = krige([0, 1, 3], [2.2], curve)
        new, new_variance = krige([0, 1, 3], [2.2], lambda h: 2.56 * curve(h))
        np.testing.assert_allclose(new[:3], old[:3])
        np.testing.assert_allclose(new_variance, 2.56 * old_variance)

    def test_7_calm_map(self):
        places = np.array([0, 1, 3, 2.2])
        c = 4 * np.exp(-abs(np.subtract.outer(places, places)) / 1.5)
        weights = np.linalg.solve(c[:3, :3], c[:3, 3])
        error = np.append(-weights, 1)
        self.assertAlmostEqual(weights @ c[:3, :3] @ weights + error @ c @ error, 4)
        self.assertEqual((0.5**2 * 4, 4 * (1 - 0.5**2)), (1, 3))


class PointProcesses(Case):
    def test_1_springs(self):
        self.assertEqual(60 / (8 * 5), 1.5)
        self.near(1.5 * np.pi, 4.71, 2)
        self.near(np.exp(-1.5 * np.pi), 0.009, 3)
        self.near(np.sqrt(np.log(20) / (1.5 * np.pi)), 0.80, 2)

    def test_2_grids(self):
        trees = np.array([[4, 0, 0, 4], [0, 0, 0, 0], [0, 0, 0, 0], [0, 4, 4, 0]])
        self.assertEqual((trees.mean(), trees.var(ddof=1)), (1, 3.2))
        quarters = trees.reshape(2, 2, 2, 2).sum(axis=(1, 3))
        np.testing.assert_array_equal(quarters, 4)

    def test_3_factory(self):
        self.assertEqual(200 * 30_000 / 1_000_000, 6)
        p = 1 - sum(np.exp(-6) * 6.0**k / math.factorial(k) for k in range(12))
        self.near(p, 0.020, 3)
        self.near(50 * p, 1, 1)
        self.near(1 - (1 - p) ** 50, 0.64, 2)
        self.near(1 - 0.98**50, 0.64, 2)

    def test_4_windows(self):
        for a, b, r, printed in (
            (100, 100, 5, 0.81),
            (20, 500, 5, 0.49),
            (100, 100, 10, 0.64),
            (20, 500, 10, 0),
        ):
            self.assertAlmostEqual((a - 2 * r) * (b - 2 * r) / (a * b), printed)

    def test_5_twins(self):
        self.near(1 / 0.009, 111, 0)
        for r, printed in ((2, 4.27), (5, 2.77), (20, 0.87)):
            self.near(np.sqrt((np.pi * r**2 + 1 / 0.009) / np.pi) - r, printed, 2)
        self.near(4 * np.pi + 1 / 0.009, 123.7, 1)
        # simulated on a torus of 1000 m: neighbors within 5 m
        rng = np.random.default_rng(5)
        first, angle = rng.uniform(0, 1000, (4500, 2)), rng.uniform(0, 2 * np.pi, 4500)
        trees = np.vstack([first, first + np.column_stack([np.cos(angle), np.sin(angle)])]) % 1000
        pairs = len(cKDTree(trees, boxsize=1000).query_pairs(5))
        self.assertLess(abs(2 * pairs / 9000 / 0.009 - (25 * np.pi + 1 / 0.009)), 4)

    def test_6_mixed(self):
        self.near(25 * np.pi / 2, 39.3, 1)
        self.near(25 * np.pi, 78.5, 1)

    def test_7_families(self):
        for variance, z, p, digits in ((90, 3.16, 0.002, 3), (360, 1.58, 0.11, 2)):
            self.near(30 / np.sqrt(variance), z, 2)
            self.near(2 * PHI(-30 / np.sqrt(variance)), p, digits)
        rng = np.random.default_rng(6)
        trees = rng.poisson(3 * rng.poisson(15, 200_000))
        self.assertLess(abs(trees.var() / trees.mean() - 4), 0.05)


class SpatialValidation(Case):
    @staticmethod
    def gamma(h):
        return 0.2 + 2.8 * (1 - np.exp(-h / 1.5))

    def test_1_grid(self):
        self.near(2 * self.gamma(1), 3.125, 3)
        self.near(np.sqrt(2 * self.gamma(1)), 1.77, 2)
        self.near(100 * np.sqrt(0.5), 71, 0)
        self.near(np.sqrt(2 * self.gamma(np.sqrt(0.5))), 1.58, 2)
        u = (np.arange(1000) + 0.5) / 2000
        d = np.hypot(u[:, None], u)
        self.near(100 * d.mean(), 38, 0)
        self.near(np.sqrt(2 * self.gamma(d).mean()), 1.28, 2)

    def test_2_brochure(self):
        self.assertAlmostEqual(0.7 * 0.9 + 0.3 * 2.4, 1.35)
        self.assertAlmostEqual(0.7 * 0.9**2 + 0.3 * 2.4**2, 2.295)
        self.near(np.sqrt(2.295), 1.51, 2)

    def test_3_stations(self):
        self.assertEqual(40 * 365, 14_600)
        self.near(1 - 0.1**2, 0.99, 9)

    def test_4_noise(self):
        rng = np.random.default_rng(7)
        fold = np.arange(60) % 10
        choose = lambda x, y: np.argsort(-abs((x - x.mean(axis=0)).T @ (y - y.mean())) / x.std(axis=0))[:5]
        scores = []
        for _ in range(400):
            x, y = rng.normal(size=(60, 40)), rng.normal(size=60)
            errors = np.empty((3, 60))
            for k in range(10):
                train, test = fold != k, fold == k
                errors[2, test] = y[test] - y[train].mean()
                for row, columns in enumerate((choose(x, y), choose(x[train], y[train]))):
                    design = np.column_stack([np.ones(60), x[:, columns]])
                    b = np.linalg.lstsq(design[train], y[train], rcond=None)[0]
                    errors[row, test] = y[test] - design[test] @ b
            sums = np.sum(errors**2, axis=1)
            scores.append(1 - sums[:2] / sums[2])
        np.testing.assert_allclose(np.mean(scores, axis=0), [0.13, -0.25], atol=0.025)

    def test_5_blocks(self):
        side = 900 / (1 - np.sqrt(0.8))
        self.near(side, 8525, 0)
        self.near(side / 450, 19, 0)
        self.assertAlmostEqual((1 - 900 / side) ** 2, 0.8)

    def test_6_regions(self):
        d = np.array([1.9, 1.1, 2.4, 1.6, 1.3]) - np.array([1.7, 1.0, 2.6, 1.4, 1.2])
        np.testing.assert_allclose(d, [0.2, 0.1, -0.2, 0.2, 0.1])
        self.near(d.mean(), 0.08, 9)
        self.near(d.std(ddof=1), 0.164, 3)
        self.near(d.std(ddof=1) / np.sqrt(5), 0.073, 3)
        t, p = stats.ttest_1samp(d, 0)
        self.near(t, 1.09, 2)
        self.near(p, 0.34, 2)
        self.assertAlmostEqual(stats.binomtest(4, 5).pvalue, 0.375)

    def test_7_trend(self):
        for h, square, flat, sloped in ((5, 5.80, 2.41, 2.61), (10, 5.99, 2.45, 3.16)):
            self.near(2 * self.gamma(h), square, 2)
            self.near(np.sqrt(2 * self.gamma(h)), flat, 2)
            self.near(np.sqrt(2 * self.gamma(h) + (0.2 * h) ** 2), sloped, 2)


if __name__ == "__main__":
    unittest.main()

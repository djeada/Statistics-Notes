"""Recompute the numbers quoted in the note on spatial weights."""

import unittest
from fractions import Fraction as F
from itertools import permutations
from math import dist

import numpy as np
from load import load

note = load("spatial_statistics/spatial_weights")
HEAT = dict(zip("ABCDEFGHI", (24, 25, 23, 28, 31, 26, 30, 31, 25)))
SIDES = {
    "A": "BD",
    "B": "ACE",
    "C": "BF",
    "D": "AEG",
    "E": "BDFH",
    "F": "CEI",
    "G": "DH",
    "H": "EGI",
    "I": "FH",
}
CORNERS = {"A": "E", "B": "DF", "C": "E", "D": "BH", "E": "ACGI", "F": "BH", "G": "E", "H": "DF", "I": "E"}


def matrix(neighbours, mean):
    W = np.array([[float(j in neighbours[i]) for j in HEAT] for i in HEAT])
    return W / W.sum(axis=1)[:, None] if mean else W


def moran(x, W):
    z = np.asarray(x, dtype=float) - np.mean(x)
    return len(z) * sum(W[i, j] * z[i] * z[j] for i, j in np.ndindex(W.shape)) / W.sum() / sum(z * z)


QUEEN = {k: SIDES[k] + CORNERS[k] for k in SIDES}


class Town(unittest.TestCase):
    def test_lags(self):
        sums = [sum(HEAT[j] for j in SIDES[i]) for i in HEAT]
        self.assertEqual(sums, [53, 78, 51, 85, 110, 79, 59, 86, 57])
        means = [F(s, len(SIDES[i])) for s, i in zip(sums, HEAT)]
        self.assertEqual((means[0], means[4]), (F(53, 2), F(55, 2)))
        self.assertAlmostEqual(float(sum(means) / 9), 27.43, places=2)
        self.assertEqual(F(sum(HEAT[j] for j in QUEEN["E"]), 8), F(53, 2))
        self.assertEqual(sum(HEAT[j] for j in QUEEN["E"]), 212)
        self.assertEqual(sum(HEAT.values()), 243)
        self.assertEqual((sum(map(len, SIDES.values())) // 2, sum(map(len, QUEEN.values())) // 2), (12, 20))
        corners, edges = (sum(HEAT[k] for k in group) for group in ("ACGI", "BDFH"))
        self.assertEqual((corners, edges), (102, 110))
        self.assertEqual(2 * corners + 3 * edges + 4 * 31, 658)
        self.assertEqual(sum(sums), 658)

    def test_matrices_of_the_script(self):
        np.testing.assert_array_equal(note.HEAT, list(HEAT.values()))
        rules = note.town_rules()
        np.testing.assert_allclose(rules["sides, sum"], matrix(SIDES, False))
        np.testing.assert_allclose(rules["sides, mean"], matrix(SIDES, True))
        np.testing.assert_allclose(rules["sides and corners, mean"], matrix(QUEEN, True))
        W = matrix(SIDES, True)
        np.testing.assert_allclose(W.sum(axis=0)[[4, 0]], [4 / 3, 2 / 3])
        self.assertAlmostEqual(np.abs(np.linalg.eigvals(W).imag).max(), 0)

    def test_table(self):
        points = [(c, r) for r in range(3) for c in range(3)]
        inverse = np.array([[1 / dist(p, q) if p != q else 0 for q in points] for p in points])
        rows = (
            (matrix(SIDES, False), 110, 0.32, 0.034),
            (matrix(SIDES, True), 27.5, 0.32, 0.044),
            (matrix(QUEEN, False), 212, 0.05, 0.13),
            (matrix(QUEEN, True), 26.5, 0.06, 0.14),
            (inverse / inverse.sum(axis=1)[:, None], 26.7, -0.02, 0.07),
        )
        x = np.array(list(HEAT.values()), dtype=float)
        z = (x - 27)[np.array(list(permutations(range(9))))]
        self.assertEqual(len(z), 362880)
        for W, lag, observed, p in rows:
            self.assertAlmostEqual((W @ x)[4], lag, delta=0.05)
            i = moran(x, W)
            self.assertAlmostEqual(i, observed, delta=0.005)
            chance = 9 / W.sum() * np.einsum("ki,ij,kj->k", z, W, z, optimize=True) / 76
            self.assertAlmostEqual(np.mean(chance >= i - 1e-9), p, delta=0.005 if p > 0.05 else 0.0005)

    def test_largest_values(self):
        rng = np.random.default_rng(0)
        for rule, mean, limit in ((SIDES, False, 0.53), (QUEEN, False, 0.32), (SIDES, True, 0.59)):
            W = matrix(rule, mean)
            S = (W + W.T) / 2
            z = rng.normal(size=9)
            for _ in range(3000):  # power iteration in the space of mean zero, shifted to be positive
                z = S @ z + 5 * z
                z = (z - z.mean()) / np.linalg.norm(z - z.mean())
            self.assertAlmostEqual(moran(z, W), limit, delta=0.005)

    def test_sorted_table(self):
        self.assertAlmostEqual(moran(sorted(HEAT.values()), matrix(SIDES, True)), 0.55, delta=0.005)
        W, x = matrix(SIDES, True), np.array(list(HEAT.values()))
        order = np.argsort(x, kind="stable")
        self.assertAlmostEqual(moran(x[order], W[np.ix_(order, order)]), moran(x, W))

    def test_repeated_lags(self):
        W = [[F(int(j in SIDES[i]), len(SIDES[i])) for j in HEAT] for i in HEAT]

        def step(x):
            return [sum(w * v for w, v in zip(row, x)) for row in W]

        first = step([F(int(k == "E")) for k in HEAT])
        second = step(first)
        third = F(1, 3)
        self.assertEqual(first, [third * (k in "BDFH") for k in HEAT])
        self.assertEqual(second, [third * (k in "ACEGI") for k in HEAT])
        self.assertEqual(step(second), first)
        lazy = (np.eye(9) + matrix(SIDES, True)) / 2
        np.testing.assert_allclose(np.linalg.matrix_power(lazy, 400)[:, 4], 1 / 6)

    def test_two_districts(self):
        difference = np.array([1, -1])
        self.assertEqual(difference @ np.array([[0, 1], [1, 0]]) @ difference, -2)

    def test_inverse_distance(self):
        self.assertEqual(F(1) / (F(1) + F(1, 2)), F(2, 3))
        self.assertEqual(F(1) / (F(1) + F(1, 4)), F(4, 5))


class Thermometers(unittest.TestCase):
    def setUp(self):
        self.d = np.array([[dist(p, q) for q in note.SITES] for p in note.SITES])

    def near(self, limit):
        return [{j + 1 for j in range(9) if j != i and self.d[i, j] <= limit} for i in range(9)]

    def test_bands(self):
        within = self.near(1.0)
        self.assertEqual(len(within[4]), 4)
        self.assertEqual([k + 1 for k in range(9) if not within[k]], [1, 9])
        self.assertTrue(all(self.near(1.2)))
        links = {(i + 1, j) for i in range(9) for j in within[i]}
        W = note.distance_band_weights(note.SITES, 1.0)
        self.assertEqual({(i + 1, j + 1) for i, j in zip(*np.nonzero(W))}, links)

    def test_two_nearest(self):
        chosen = [set(sorted(range(1, 10), key=lambda j, i=i: self.d[i, j - 1])[1:3]) for i in range(9)]
        self.assertEqual(chosen[8], {8, 6})
        self.assertEqual(sum(5 in c for c in chosen), 5)
        self.assertEqual(sum(9 in c for c in chosen), 0)
        both = [{j for j in chosen[i] if i + 1 in chosen[j - 1]} for i in range(9)]
        self.assertEqual([k + 1 for k in range(9) if not both[k]], [3, 9])
        W = note.knn_weights(note.SITES, 2, symmetric=False)
        self.assertEqual([{int(j) + 1 for j in np.nonzero(row)[0]} for row in W], chosen)


class Region(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.places, cls.values = note.region()
        cls.d = np.array([[dist(p, q) for q in cls.places] for p in cls.places]) + 99 * np.eye(100)

    def mean_weights(self, limit):
        W = (self.d <= limit).astype(float)
        return W / np.maximum(W.sum(axis=1), 1)[:, None]

    def test_islands(self):
        self.assertEqual(sum(self.d.min(axis=1) > 1), 7)
        self.assertGreater(self.d.min(axis=1).max(), 1.5)
        self.assertLessEqual(self.d.min(axis=1).max(), 2)
        self.assertAlmostEqual((self.d <= 2).sum() / 100, 10, delta=0.5)

    def test_moran_by_distance(self):
        for limit, value in ((1, 0.67), (3, 0.18)):
            self.assertAlmostEqual(moran(self.values, self.mean_weights(limit)), value, delta=0.005)
        for limit in (5, 6.5, 8):
            self.assertLess(abs(moran(self.values, self.mean_weights(limit))), 0.03)

    def test_best_of_fifteen(self):
        limits = np.arange(1, 8.01, 0.5)
        self.assertEqual(len(limits), 15)
        z = np.random.default_rng(99).normal(size=(6000, 100))
        z -= z.mean(axis=1, keepdims=True)
        alarms = []
        for limit in limits:
            W = self.mean_weights(limit)
            i = np.einsum("ki,ki->k", z @ W, z) / np.einsum("ki,ki->k", z, z)
            alarms.append(i[3000:] > np.quantile(i[:3000], 0.95))
        self.assertAlmostEqual(np.mean(alarms), 0.05, delta=0.01)
        self.assertAlmostEqual(np.any(alarms, axis=0).mean(), 0.20, delta=0.03)


if __name__ == "__main__":
    unittest.main()

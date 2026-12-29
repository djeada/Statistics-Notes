"""Recompute the numbers quoted in the note on spatial data and distance."""

import unittest
from fractions import Fraction as F
from functools import cache
from math import acos, cos, degrees, hypot, pi, radians, sin, sqrt

import numpy as np
from load import load
from scipy import stats

note = load("spatial_statistics/spatial_data_and_distance")
GREEN, HEAT = note.GREEN, note.TEMPERATURE


def pooled(grid, height, width):
    """Zone means by plain loops."""
    return np.array(
        [
            np.mean([grid[r + i][c + j] for i in range(height) for j in range(width)])
            for r in range(0, 6, height)
            for c in range(0, 6, width)
        ]
    )


@cache
def zones_of(first):
    """Connected zones of four blocks that contain the block `first` and only later ones."""
    found, todo = set(), [frozenset([first])]
    while todo:
        zone = todo.pop()
        if len(zone) == 4:
            found.add(zone)
            continue
        for cell in zone:
            r, c = divmod(cell, 6)
            for a, b in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if 0 <= a < 6 and 0 <= b < 6 and 6 * a + b > first and 6 * a + b not in zone:
                    todo.append(zone | {6 * a + b})
    return [(sum(1 << c for c in z), sorted(z)) for z in found]


class Zonings(unittest.TestCase):
    def test_table(self):
        rows = {
            (1, 1): (36, -0.47, -0.76),
            (1, 3): (12, -0.51, -0.88),
            (2, 2): (9, -0.78, -1.45),
            (1, 6): (6, -0.95, -1.60),
            (6, 1): (6, -0.44, -0.96),
            (3, 3): (4, -0.66, -1.17),
        }
        for shape, (number, r, slope) in rows.items():
            fit = stats.linregress(pooled(GREEN, *shape), pooled(HEAT, *shape))
            self.assertEqual(len(pooled(GREEN, *shape)), number)
            self.assertAlmostEqual(fit.rvalue, r, delta=0.005)
            self.assertAlmostEqual(10 * fit.slope, slope, delta=0.0051)

    def test_variance_splits(self):
        self.assertEqual(HEAT.sum(), 27 * 36)
        self.assertAlmostEqual(np.var(HEAT), 12.33, places=2)
        self.assertAlmostEqual(np.var(pooled(HEAT, 2, 2)), 8.44, places=2)
        inside = np.mean([np.var(HEAT[r : r + 2, c : c + 2]) for r in (0, 2, 4) for c in (0, 2, 4)])
        self.assertAlmostEqual(inside, 3.89, places=2)
        self.assertAlmostEqual(np.var(pooled(HEAT, 1, 6)), 4.65, places=2)
        self.assertAlmostEqual(np.var(pooled(HEAT, 6, 1)), 3.57, places=2)

    def test_within_and_between(self):
        district = np.arange(36).reshape(6, 6)
        district = (district // 12) * 3 + district % 6 // 2
        dummies = np.eye(9)[district.ravel()]
        X = np.column_stack([GREEN.ravel(), dummies])
        slope_inside = 10 * np.linalg.lstsq(X, HEAT.ravel(), rcond=None)[0][0]
        self.assertAlmostEqual(slope_inside, -0.04, delta=0.005)
        between = np.var(pooled(GREEN, 2, 2)) / np.var(GREEN)
        self.assertAlmostEqual(between, 0.512, places=3)
        self.assertAlmostEqual(0.488 * -0.04 + 0.512 * -1.45, -0.76, places=2)
        share, inner, outer = note.within_and_between(GREEN, HEAT)
        self.assertAlmostEqual(share, 0.488, places=3)
        self.assertAlmostEqual(inner, slope_inside)
        self.assertAlmostEqual(outer, -1.45, delta=0.005)

    def test_all_zonings(self):
        labels, current = [], [0] * 36

        def fill(mask, k):
            if k == 9:
                labels.append(bytes(current))
                return
            first = next(i for i in range(36) if not mask >> i & 1)
            for bits, cells in zones_of(first):
                if not bits & mask:
                    for c in cells:
                        current[c] = k
                    fill(mask | bits, k + 1)

        fill(0, 0)
        labels = np.frombuffer(b"".join(labels), dtype=np.uint8).reshape(-1, 36)
        self.assertEqual(len(np.unique(labels, axis=0)), 178939)
        x, y = (np.stack([(labels == k) @ v.ravel() for k in range(9)], axis=1) / 4 for v in (GREEN, HEAT))
        x, y = stats.zscore(x, axis=1), stats.zscore(y, axis=1)
        r = (x * y).mean(axis=1)
        self.assertAlmostEqual(r.min(), -0.91, delta=0.005)
        self.assertAlmostEqual(r.max(), -0.22, delta=0.005)
        np.testing.assert_allclose(np.quantile(r, [0.05, 0.95]), [-0.78, -0.53], atol=0.005)
        ours, extremes = note.all_zonings(GREEN, HEAT)
        np.testing.assert_allclose(np.sort(ours), np.sort(r), atol=1e-9)
        for value, zoning in extremes.values():
            means = [[v[zoning == k].mean() for k in range(9)] for v in (GREEN, HEAT)]
            self.assertAlmostEqual(np.corrcoef(means)[0, 1], value)


class Sphere(unittest.TestCase):
    def test_degrees(self):
        self.assertAlmostEqual(2 * pi * 6371 / 360, 111.2, places=1)
        for latitude, km in ((45, 78.6), (52.5, 67.7), (60, 55.6)):
            self.assertAlmostEqual(111.195 * cos(radians(latitude)), km, places=1)
        self.assertAlmostEqual(1 / cos(radians(52.5)), 1.64, places=2)
        self.assertEqual(hypot(300, 400), 500)

    def test_berlin_warsaw(self):
        def direction(latitude, longitude):
            a, b = radians(latitude), radians(longitude)
            return np.array([cos(a) * cos(b), cos(a) * sin(b), sin(a)])

        u, v = direction(52.5, 13.4), direction(52.2, 21.0)
        self.assertAlmostEqual(6371 * acos(u @ v), 517.0, delta=0.05)
        chord = np.linalg.norm(u - v)
        self.assertAlmostEqual(note.great_circle(note.BERLIN, note.WARSAW), 6371 * 2 * np.arcsin(chord / 2))
        self.assertAlmostEqual(hypot(0.3, 7.6), 7.61, places=2)
        self.assertAlmostEqual(7.61 * 111.2, 846, delta=0.5)
        self.assertAlmostEqual(111.2 * hypot(0.3, 7.6 * cos(radians(52.35))), 517, delta=0.5)

    def test_rounding(self):
        north = (note.BERLIN[0] + degrees(0.0001 / 6371), note.BERLIN[1])
        self.assertAlmostEqual(note.angle_by_haversine(note.BERLIN, north) * 6371e5, 10, places=4)
        self.assertAlmostEqual(note.angle_by_arccos(note.BERLIN, north) * 6371e5, 13, delta=0.5)

    def test_flattening(self):
        a, f = 6378.137, 1 / 298.257223563
        e2 = f * (2 - f)
        self.assertAlmostEqual(radians(a * (1 - e2)), 110.6, places=1)
        self.assertAlmostEqual(radians(a / sqrt(1 - e2)), 111.7, places=1)
        self.assertLess(max(abs(110.574 / 111.195 - 1), abs(111.694 / 111.195 - 1)), 0.006)

    def test_way_over_the_pole(self):
        self.assertAlmostEqual(180 * 55.6, 10000, delta=20)
        self.assertAlmostEqual(note.great_circle((60, 0), (60, 180)), 6670, delta=3)


class Support(unittest.TestCase):
    def test_sensors(self):
        S = 16 * (0.75 + 0.25 * np.eye(4))
        w = np.full(4, 0.25)
        self.assertAlmostEqual(w @ S @ w, 13)
        self.assertAlmostEqual(note.variance_of_mean(4, 0.75, 16), 13)
        self.assertAlmostEqual(16 / 13, 1.2, delta=0.05)

    def test_eight_thermometers(self):
        rho = 0.3
        pairs = np.kron(np.eye(4), [[1, rho], [rho, 1]])
        self.assertAlmostEqual(pairs.sum() / 64, (1 + rho) / 8)

    def test_pond(self):
        a, b = np.exp(-0.25), np.exp(-1)
        self.assertAlmostEqual(4 * (1 - 2 * a + b), -0.76, places=2)
        path = np.array([[1, a, b, a], [a, 1, a, b], [b, a, 1, a], [a, b, a, 1]])
        self.assertLess(np.linalg.eigvalsh(path)[0], 0)
        self.assertAlmostEqual(note.ring_variance(2), -0.76, places=2)
        self.assertAlmostEqual(4 * (1 - 2 * a + np.exp(-0.5)), 0.20, places=2)
        self.assertAlmostEqual(note.ring_variance(sqrt(2)), 0.20, places=2)

    def test_rates_and_exposure(self):
        self.assertAlmostEqual(100 * stats.binom(500, 0.01).std() / 500, 0.44, delta=0.0051)
        self.assertAlmostEqual(100 * stats.binom(50000, 0.01).std() / 50000, 0.04, delta=0.005)
        self.assertAlmostEqual((31 + 31 + 30) / 3, 30.7, places=1)
        self.assertEqual(F(1, 10) * 30 + F(9, 10) * 20, 21)
        self.assertEqual(F(900 * 30 + 100 * 20, 1000), 29)
        self.assertEqual(F(1 + 9, 10 + 990), F(1, 100))
        self.assertAlmostEqual(50 * (1 / 10 + 9 / 990), 5.5, delta=0.05)
        self.assertAlmostEqual(900 / 990, 0.9, delta=0.01)

    def test_border(self):
        self.assertEqual(1 - F(2, 3) ** 2, F(5, 9))

    def test_two_districts(self):
        a, b = (F(16 + 2, 100), F(80, 100)), (F(16 + 56, 100), F(20, 100))
        self.assertEqual((a[0], b[0]), (F(18, 100), F(72, 100)))
        self.assertEqual((b[0] - a[0]) / (b[1] - a[1]), F(-9, 10))
        self.assertEqual(F(16, 80) - F(2, 20), F(16, 20) - F(56, 80))


if __name__ == "__main__":
    unittest.main()

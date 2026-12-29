"""Recalculate the numbers quoted in the note on geostatistics."""

import unittest
from itertools import combinations
from math import dist, exp, log, sqrt

import numpy as np
from load import ROOT, load
from scipy import optimize, stats

NOTE = (ROOT / "notes/spatial_statistics/geostatistics.md").read_text()
note = load("spatial_statistics/geostatistics")
POINTS = [((x, y), z) for x, y, z in note.SAMPLES.tolist()]
PAIRS = [(dist(s, t), (a - b) ** 2 / 2) for (s, a), (t, b) in combinations(POINTS, 2)]


def bins(pairs):
    """Brute force: mean distance, mean half square and count of the eight 75 m bins."""
    groups = [[(h, g) for h, g in pairs if 0.75 * b <= h < 0.75 * (b + 1)] for b in range(8)]
    return [(np.mean([h for h, _ in p]), np.mean([g for _, g in p]), len(p)) for p in groups]


class Quoted(unittest.TestCase):
    def quoted(self, value, text, where=None):
        """The note contains the sentence, and the value rounds to the number in it."""
        self.assertIn(where or text, NOTE)
        self.assertIn(text, where or text)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(value, float(text), delta=0.501 * 10.0**-digits)


class Data(Quoted):
    def test_samples(self):
        self.assertEqual(len(POINTS), 60)
        np.testing.assert_array_equal(np.column_stack(note.draw_samples()), note.SAMPLES)
        for name, ((x, y), z) in zip("ABCDE", POINTS):
            self.assertIn(f"| {name} | ({x:.0f}, {y:.0f}) | {z:.0f} |", NOTE)
        x, y = note.SITES.T
        self.assertTrue(x.min() >= 0 and x.max() <= 10 and y.min() >= 0 and y.max() <= 8)

    def test_five_samples(self):
        by_distance = {}
        for (s, a), (t, b) in combinations(POINTS[:5], 2):
            by_distance.setdefault(round(dist(s, t), 6), []).append((a - b) ** 2)
        self.assertEqual(by_distance[1.0], [4, 1, 4, 1, 9])
        self.assertEqual(by_distance[1.414214], [16, 1, 1])
        self.quoted(sum(by_distance[1.0]) / 10, "1.9")
        self.assertIn("18/6=3.0", NOTE)
        self.assertEqual(sum(by_distance[1.414214]), 18)


class Curve(Quoted):
    def test_pairs(self):
        self.quoted(len(PAIRS), "1770")
        self.quoted(sum(h < 0.5 for h, _ in PAIRS), "13", "only 13 of the 1770 pairs are closer than 50 m")
        self.assertGreater(max(h for h, _ in PAIRS), 11)
        table = bins(PAIRS)
        np.testing.assert_allclose(np.array(table).T, note.empirical(note.SITES, note.VALUES))
        self.quoted(table[0][1], "0.92")
        self.quoted(table[4][1], "2.8", "to 2.8 at 340 m")
        self.assertAlmostEqual(100 * table[4][0], 340, delta=5)
        self.assertAlmostEqual(table[0][0], 0.5, delta=0.02)
        self.assertEqual(table[-1][2], 201)
        self.assertTrue(all(2.6 < g < 3 for _, g, _ in table[4:]))

    def test_fits(self):
        h, gamma, count = np.array(bins(PAIRS)).T
        shapes = {
            "exponential": lambda u: 1 - np.exp(-u),
            "spherical": lambda u: np.where(u < 1, 1.5 * u - 0.5 * u**3, 1),
            "Gaussian": lambda u: 1 - np.exp(-(u**2)),
        }
        loss = {}
        for family, shape in shapes.items():

            def misfit(p, shape=shape):
                return np.sum(count * (gamma / (p[0] + p[1] * shape(h / p[2])) - 1) ** 2)

            starts = [(n, 2.5, a) for n in (0.05, 0.5) for a in (1, 3)]
            best = min(
                (optimize.minimize(misfit, s, bounds=[(0, 5), (0.1, 20), (0.1, 50)]) for s in starts),
                key=lambda r: r.fun,
            )
            p, cost = note.fit(h, gamma, count, family)
            np.testing.assert_allclose(p, best.x, atol=0.01)
            loss[family] = cost
            if family == "exponential":
                self.quoted(best.x[1], "2.95", "$c_0=0$, $c=2.95$ and $a=1.33$")
                self.quoted(best.x[2], "1.33")
                self.assertLess(best.x[0], 0.005)
                self.quoted(100 * best.x[2] * log(20), "399", "a practical range of 399 m")
            else:
                self.quoted(best.x[0], {"spherical": "0.37", "Gaussian": "0.73"}[family])
        self.assertLess(max(loss.values()) - min(loss.values()), 1)

    def test_practical_ranges(self):
        self.assertAlmostEqual(note.practical_range(1), 3, delta=0.005)
        self.quoted(note.practical_range(1, "Gaussian"), "1.73", "the practical range $1.73a$")
        for family in ("exponential", "spherical", "Gaussian"):
            u = note.practical_range(1, family)
            self.assertAlmostEqual(float(note.semivariogram(u, 0, 1, 1, family)), 0.95)
        self.quoted(150 * log(20), "449", "in truth 449 m")

    def test_impossible_curve(self):
        a = np.array([1, -2, 1])
        h = np.abs(np.subtract.outer(range(3), range(3)))
        self.assertEqual(-a @ h**4 @ a, -24)
        self.assertIn("=-24$", NOTE)
        for family in ("exponential", "spherical", "Gaussian"):
            gamma = note.semivariogram(
                np.array([[dist(s, t) for s, _ in POINTS] for t, _ in POINTS]), *note.TRUTH, family
            )
            q = np.linalg.qr(np.column_stack([np.ones(60), np.eye(60)[:, :59]]))[0][:, 1:]
            self.assertGreater(np.linalg.eigvalsh(-q.T @ gamma @ q).min(), 0)


class Uncertainty(Quoted):
    def test_independent_pairs(self):
        x = stats.norm(0, sqrt(2 * 1.7))
        self.assertAlmostEqual(x.moment(4) / 4 - (x.moment(2) / 2) ** 2, 2 * 1.7**2)
        self.quoted(100 * sqrt(2 / 5), "63", "it is 63% of $\\gamma$")
        self.quoted(100 * sqrt(2 / 201), "10", "it would be 10%")

    def test_dependent_pairs(self):
        # Exact variance of the last bin: half squares of normal differences, Cov = Cov(D, D')^2 / 2.
        members = [
            (i, j) for i, j in combinations(range(60), 2) if 5.25 <= dist(POINTS[i][0], POINTS[j][0]) < 6
        ]
        self.assertEqual(len(members), 201)
        cov = np.array([[2.8 * exp(-dist(s, t) / 1.5) for s, _ in POINTS] for t, _ in POINTS]) + 0.2 * np.eye(
            60
        )
        a = np.zeros((201, 60))
        for row, (i, j) in enumerate(members):
            a[row, i], a[row, j] = 1, -1
        d = a @ cov @ a.T
        relative = sqrt(np.sum(d**2) / 2) / (np.trace(d) / 2)
        self.quoted(100 * relative, "35", "scatter by about 35% instead of 10%")
        self.assertAlmostEqual(2 / relative**2, 16, delta=1)
        self.assertIn("about as much as 16 independent ones", NOTE)

    def test_simulated_fields(self):
        curves = note.simulated_variograms(seed=99)
        low, high = np.quantile(curves[:, -1], [0.05, 0.95])
        self.assertAlmostEqual(low, 1.6, delta=0.15)
        self.assertAlmostEqual(high, 4.9, delta=0.35)
        self.assertIn("nine out of ten lie between 1.6 and 4.9", NOTE)
        h, _, count = note.empirical(note.SITES, note.VALUES)
        fits = np.array([note.fit(h, g, count)[0] for g in note.simulated_variograms()[:500]])
        ranges = 100 * note.practical_range(fits[:, 2])
        self.assertAlmostEqual(np.mean(fits[:, 0] < 0.005), 0.5, delta=0.06)
        self.assertAlmostEqual(np.quantile(ranges, 0.1), 210, delta=5)
        self.assertAlmostEqual(np.mean(ranges > 2000), 1 / 7, delta=0.02)


class TrendDirectionAnswers(Quoted):
    def test_trend(self):
        self.quoted((0.8 * 3) ** 2 / 2, "2.88")
        tilted = [((x, y), z + 0.8 * x) for (x, y), z in POINTS]
        pairs = [(dist(s, t), (a - b) ** 2 / 2) for (s, a), (t, b) in combinations(tilted, 2)]
        self.assertAlmostEqual(bins(pairs)[-1][1], 10, delta=0.1)
        left = note.remove_plane(note.SITES, note.VALUES + 0.8 * note.SITES[:, 0])
        np.testing.assert_allclose(left, note.remove_plane(note.SITES, note.VALUES))

    def test_direction(self):
        self.assertIn(f"$e^{{-1/3}}={exp(-1 / 3):.2f}$", NOTE)
        self.assertIn(f"$e^{{-1}}={exp(-1):.2f}$", NOTE)

    def test_answers(self):
        self.quoted(2.6 * exp(-1), "0.96", "2.6e^{-1}=0.96")
        self.quoted(2.6 * exp(-1) / 3, "0.32", "0.96/3.0=0.32")
        self.assertEqual(np.mean([(a - b) ** 2 / 2 for a, b in [(10, 12), (14, 13), (8, 9)]]), 1)
        self.quoted(100 * sqrt(2 / 3), "82", "or 82%")

    def test_typing_error(self):
        typo = [(s, 41.0 if i == 3 else z) for i, (s, z) in enumerate(POINTS)]
        pairs = [(dist(s, t), (a - b) ** 2 / 2) for (s, a), (t, b) in combinations(typo, 2)]
        new = [g for _, g, _ in bins(pairs)]
        self.quoted(new[0], "14.4")
        self.quoted(new[1], "32.5")
        self.quoted(bins(PAIRS)[1][1], "1.54")
        self.assertEqual(new[2], bins(PAIRS)[2][1])
        self.assertTrue(all(11 < g < 21 for g in new[3:]))
        self.assertTrue(all((41 - z) ** 2 > 600 for i, (_, z) in enumerate(POINTS) if i != 3))


if __name__ == "__main__":
    unittest.main()

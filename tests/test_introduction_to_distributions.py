"""Recalculate the numbers in notes/random_variables_and_distributions/introduction_to_distributions.md."""

import unittest
from fractions import Fraction as F
from itertools import product

import numpy as np
from load import load
from scipy import integrate, stats

note = load("random_variables_and_distributions/introduction_to_distributions")


class Ludo(unittest.TestCase):
    def test_table(self):
        x = stats.geom(1 / 6)
        for k, quoted in enumerate((0.1667, 0.1389, 0.1157, 0.0965, 0.0804, 0.0670), 1):
            self.assertEqual(round(x.pmf(k), 4), quoted)
            self.assertAlmostEqual(float(note.throws_pmf(k)), x.pmf(k), 12)
        self.assertEqual(round(x.sf(6), 4), 0.3349)
        self.assertAlmostEqual(x.pmf(np.arange(1, 500)).sum(), 1, 12)
        self.assertAlmostEqual(x.sf(10), 1 / 6, delta=0.006)  # about one player in six

    def test_events_by_listing_all_throws(self):
        """All 6^4 series of four throws; the first six is at place 1 to 4 or later."""
        first = [s.index(6) + 1 if 6 in s else 5 for s in product(range(1, 7), repeat=4)]
        share = {k: F(first.count(k), 6**4) for k in range(1, 6)}
        for k in range(1, 5):
            self.assertEqual(share[k], note.throws_pmf(k))
        for values, quoted in (
            ((1, 2, 3), 0.4213),
            ((1, 2), 0.3056),
            ((4, 5), 0.5787),
            ((3, 4, 5), 0.6944),
            ((3, 4), 0.2122),
        ):
            self.assertEqual(round(float(sum(share[k] for k in values)), 4), quoted)
        self.assertEqual(round(float(share[1] + share[2] + share[3]), 2), 0.42)
        self.assertEqual(round(float(1 - share[5]), 2), 0.52)

    def test_three_answers(self):
        x = stats.geom(1 / 6)
        self.assertEqual(np.argmax(x.pmf(np.arange(1, 50))) + 1, 1)
        self.assertEqual(x.median(), 4)
        k = np.arange(1, 2000)
        mean = (k * x.pmf(k)).sum()
        self.assertAlmostEqual(mean, 6, 10)
        self.assertAlmostEqual((k**2 * x.pmf(k)).sum() - mean**2, 30, 8)
        self.assertEqual(round(30**0.5, 1), 5.5)

    def test_figure_label(self):
        self.assertEqual(round(float(note.throws_cdf(4) - note.throws_cdf(3)), 4), 0.0965)
        self.assertEqual(round(stats.geom(1 / 6).pmf(20), 3), 0.005)


class Dart(unittest.TestCase):
    density = staticmethod(lambda r: 2 * r)

    def test_area_by_simulation(self):
        points = np.random.default_rng(1).uniform(-1, 1, (1_000_000, 2))
        r = np.hypot(*points.T)
        r = r[r <= 1]
        self.assertAlmostEqual(((r > 0.6) & (r <= 0.7)).mean(), 0.13, 2)
        self.assertAlmostEqual(r.mean(), 2 / 3, 2)
        self.assertAlmostEqual(np.median(r), 0.707, 2)

    def test_shrinking_intervals(self):
        for low, high, quoted in ((0.6, 0.7, 0.13), (0.64, 0.66, 0.026), (0.649, 0.651, 0.0026)):
            area = integrate.quad(self.density, low, high)[0]
            self.assertAlmostEqual(area, quoted, 9)
            self.assertAlmostEqual(area / (high - low), 1.3, 6)
            self.assertAlmostEqual(note.dart_cdf(high) - note.dart_cdf(low), area, 12)

    def test_units(self):
        """The same probability per cm and per m on a board with a radius of 20 cm."""
        self.assertAlmostEqual(0.65 * 20, 13)
        ring = (13.1**2 - 12.9**2) / 20**2
        self.assertAlmostEqual(ring / 0.2, 0.065, 9)
        self.assertAlmostEqual(ring / 0.002, 6.5, 9)

    def test_moments(self):
        mean = integrate.quad(lambda r: r * 2 * r, 0, 1)[0]
        square = integrate.quad(lambda r: r**2 * 2 * r, 0, 1)[0]
        self.assertAlmostEqual(mean, 2 / 3)
        self.assertAlmostEqual(square, 1 / 2)
        self.assertEqual(F(1, 2) - F(4, 9), F(1, 18))
        sd = (square - mean**2) ** 0.5
        self.assertEqual(round(sd, 3), 0.236)
        self.assertEqual((round(20 * mean, 1), round(20 * sd, 1)), (13.3, 4.7))
        self.assertEqual(round(0.5**0.5, 3), 0.707)
        self.assertEqual(self.density(0.8), 2 * self.density(0.4))

    def test_code_block(self):
        rng = np.random.default_rng(6)
        throws = rng.geometric(1 / 6, 100_000)
        dart = np.sqrt(rng.random(100_000))
        quoted = {"throws": ("4.000", "6.013", "29.898"), "distance": ("0.707", "0.666", "0.056")}
        for name, x in (("throws", throws), ("distance", dart)):
            self.assertEqual(tuple(f"{v:.3f}" for v in (np.median(x), x.mean(), x.var())), quoted[name])


class LightAndDie(unittest.TestCase):
    def test_light_by_simulation(self):
        arrival = np.random.default_rng(2).uniform(0, 75, 1_000_000)  # red from 0 to 45
        wait = np.where(arrival < 45, 45 - arrival, 0)
        self.assertAlmostEqual((wait == 0).mean(), 0.4, 2)
        self.assertAlmostEqual((wait > 30).mean(), 0.2, 2)
        self.assertAlmostEqual(np.median(wait), 7.5, 0)
        self.assertAlmostEqual(wait.mean(), 13.5, 1)
        for w in (0, 7.5, 30, 45):
            self.assertAlmostEqual((wait <= w).mean(), note.light_cdf(w), 2)

    def test_exact(self):
        self.assertAlmostEqual(0.4 + 0.6 * 7.5 / 45, 0.5)
        self.assertAlmostEqual(0.6 * 22.5, 13.5)
        self.assertAlmostEqual(0.6 * 15 / 45, 0.2)
        self.assertEqual(F(sum(range(1, 7)), 6), F(7, 2))


class Questions(unittest.TestCase):
    def test_display(self):
        self.assertAlmostEqual(0.655**2 - 0.645**2, 0.013, 9)

    def test_better_player(self):
        def density(r):
            return 2 * (1 - r)

        self.assertAlmostEqual(integrate.quad(density, 0, 1)[0], 1)
        self.assertAlmostEqual(integrate.quad(density, 0, 0.1)[0], 0.19)
        self.assertAlmostEqual(integrate.quad(lambda r: r * density(r), 0, 1)[0], 1 / 3)

    def test_pets(self):
        p = np.array([0.28, 0.35, 0.22, 0.10, 0.04, 0.01])
        self.assertAlmostEqual(p.sum(), 1)
        self.assertAlmostEqual(p[:2].sum(), 0.63)
        self.assertAlmostEqual(p[:3].sum(), 0.85)
        self.assertAlmostEqual(p @ np.arange(6), 1.30)
        self.assertAlmostEqual(p @ np.arange(6) ** 2, 3.02)
        self.assertEqual(note.mean_and_variance(range(6), note.PETS), (F(13, 10), F(133, 100)))

    def test_st_petersburg(self):
        self.assertEqual(sum(F(1, 2**k) for k in range(1, 7)), 1 - F(1, 64))  # at most 2^6 = 64 euros
        self.assertGreater(2**7, 100)
        capped = sum(F(1, 2**k) * min(2**k, 2**20) for k in range(1, 200))
        self.assertAlmostEqual(float(capped), 21, 9)


if __name__ == "__main__":
    unittest.main()

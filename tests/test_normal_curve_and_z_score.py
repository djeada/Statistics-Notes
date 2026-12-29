"""Recalculate the numbers in notes/random_variables_and_distributions/normal_curve_and_z_score.md."""

import unittest
from statistics import NormalDist

import numpy as np
from load import load
from scipy import integrate, stats

note = load("random_variables_and_distributions/normal_curve_and_z_score")
Z = NormalDist()  # the standard library as a second route to scipy
FATHERS = NormalDist(68.3, 1.8)


class Fathers(unittest.TestCase):
    def test_z_scores(self):
        for x, z in ((71.9, 2), (67.4, -0.5)):
            self.assertAlmostEqual((x - 68.3) / 1.8, z)
            self.assertAlmostEqual((2.54 * x - 2.54 * 68.3) / (2.54 * 1.8), z)
            self.assertAlmostEqual(note.z_score(x), FATHERS.zscore(x))
        self.assertAlmostEqual(71.9 - 68.3, 3.6)

    def test_shares_by_integration(self):
        def density(t):
            return np.exp(-((t - 68.3) ** 2) / (2 * 1.8**2)) / (1.8 * np.sqrt(2 * np.pi))

        below = {x: integrate.quad(density, 40, x)[0] for x in (67.4, 71.9)}
        self.assertEqual(round(below[71.9], 4), 0.9772)
        self.assertEqual(round(below[67.4], 4), 0.3085)
        self.assertEqual(round(1 - below[71.9], 4), 0.0228)
        self.assertEqual(round(1 / (1 - below[71.9])), 44)
        self.assertEqual(round(below[71.9] - below[67.4], 4), 0.6687)
        self.assertEqual(round(0.9772 - 0.3085, 4), 0.6687)
        self.assertEqual(round(100 * below[71.9], 1), 97.7)

    def test_rule(self):
        for k, low, high, share, outside in (
            (1, 66.5, 70.1, 68.27, 3),
            (2, 64.7, 71.9, 95.45, 22),
            (3, 62.9, 73.7, 99.73, 370),
        ):
            self.assertAlmostEqual(68.3 - k * 1.8, low)
            self.assertAlmostEqual(68.3 + k * 1.8, high)
            inside = FATHERS.cdf(high) - FATHERS.cdf(low)
            self.assertEqual(round(100 * inside, 2), share)
            self.assertEqual(round(1 / (1 - inside)), outside)
        self.assertEqual(round(2 * Z.cdf(1.96) - 1, 4), 0.95)

    def test_third_ruler(self):
        shares = [f"{100 * Z.cdf(k):.1f}" for k in range(-2, 3)]
        self.assertEqual(shares, ["2.3", "15.9", "50.0", "84.1", "97.7"])
        self.assertEqual(round(100 * Z.cdf(3), 2), 99.87)
        self.assertEqual(round(100 * Z.cdf(-3), 2), 0.13)


class Quantiles(unittest.TestCase):
    def test_table(self):
        for share, z in ((0.9, 1.282), (0.95, 1.645), (0.975, 1.960), (0.99, 2.326), (0.995, 2.576)):
            self.assertEqual(round(Z.inv_cdf(share), 3), z)
            self.assertAlmostEqual(stats.norm.cdf(z), share, 3)

    def test_heights(self):
        self.assertEqual(round(Z.inv_cdf(0.3), 3), -0.524)
        self.assertEqual(round(68.3 - 0.524 * 1.8, 2), 67.36)
        self.assertEqual(round(FATHERS.inv_cdf(0.3), 2), 67.36)
        self.assertEqual(round(note.height(0.3), 2), 67.36)
        self.assertEqual(round(68.3 + 1.645 * 1.8, 1), 71.3)
        self.assertAlmostEqual(1 - FATHERS.cdf(71.261), 0.05, 4)

    def test_series(self):
        terms = [0.5, 0.5**3 / 6, 0.5**5 / 40, 0.5**7 / 336]
        self.assertEqual([round(t, 5) for t in terms], [0.5, 0.02083, 0.00078, 0.00002])
        total = terms[0] - terms[1] + terms[2] - terms[3]
        self.assertEqual(round(total, 5), 0.47992)
        self.assertAlmostEqual(total, sum(note.area_from_zero(0.5, 4)), 12)
        self.assertAlmostEqual(total, integrate.quad(lambda u: np.exp(-u * u / 2), 0, 0.5)[0], 5)
        self.assertEqual(round((2 * np.pi) ** 0.5, 5), 2.50663)
        self.assertEqual(round(total / 2.50663, 4), 0.1915)
        self.assertEqual([round(v, 4) for v in (Z.cdf(0.5), 1 - Z.cdf(0.5))], [0.6915, 0.3085])


class Misleading(unittest.TestCase):
    def test_shapes_by_simulation(self):
        rng = np.random.default_rng(1)
        n = 2_000_000
        waits = rng.exponential(6, n)
        flat = rng.uniform(3, 10, n)
        for data, shares, above in (
            (rng.normal(68.3, 1.8, n), (68.3, 95.4, 99.7), 2.3),
            (flat, (57.7, 100, 100), 0),
            (waits, (86.5, 95.0, 98.2), 5.0),
        ):
            z = (data - data.mean()) / data.std()
            for k, share in enumerate(shares, 1):
                self.assertAlmostEqual(100 * (abs(z) <= k).mean(), share, delta=0.15)
            self.assertAlmostEqual(100 * (z > 2).mean(), above, delta=0.1)
        self.assertEqual(round(100 * np.exp(-3), 1), 5.0)
        self.assertGreater(np.exp(-3), 2 * stats.norm.sf(2))
        self.assertLess(3**0.5, 1.74)

    def test_exact_shares(self):
        e = np.exp
        self.assertEqual([round(100 * (1 - e(-(1 + k))), 1) for k in (1, 2, 3)], [86.5, 95.0, 98.2])
        self.assertEqual(round(100 / 3**0.5, 1), 57.7)
        self.assertEqual([round(100 * (1 - 1 / k**2), 1) for k in (1, 2, 3)], [0, 75, 88.9])
        for name, shares in (("normal", (0.683, 0.954, 0.997)), ("exponential", (0.865, 0.950, 0.982))):
            for k, share in enumerate(shares, 1):
                self.assertEqual(round(float(note.within(note.SHAPES[name], k)), 3), share)

    def test_boy(self):
        self.assertEqual((150 - 178) / 7, -4)
        self.assertLess(abs(150 - 149) / 7, 0.2)

    def test_ten_values(self):
        x = np.random.default_rng(2).normal(size=(400_000, 11))
        old, new = x[:, :10], x[:, 10]
        far = abs(new - old.mean(axis=1)) > 2 * old.std(axis=1, ddof=1)
        self.assertAlmostEqual(100 * far.mean(), 8.9, delta=0.2)
        self.assertEqual(round(note.beyond_two_sd_of_a_sample(10), 3), 0.089)
        self.assertEqual(round(9 / 10**0.5, 2), 2.85)
        ten = np.r_[np.zeros(9), 1e9]
        self.assertAlmostEqual((ten[-1] - ten.mean()) / ten.std(ddof=1), 2.846, 3)

    def test_five(self):
        self.assertAlmostEqual(1 / (2 * stats.norm.sf(5)) / 1e6, 1.7, 1)


class Questions(unittest.TestCase):
    def test_tests(self):
        self.assertEqual((130 - 100) / 15, 2)
        self.assertEqual(round(40 / 24, 2), 1.67)
        self.assertEqual(100 + 2 * 24, 148)
        self.assertEqual(round(1 - Z.cdf(2), 3), 0.023)

    def test_mean_of_25(self):
        self.assertAlmostEqual((69.2 - 68.3) / 1.8, 0.5)
        self.assertEqual(round(100 * (1 - Z.cdf(0.5))), 31)
        means = np.random.default_rng(3).normal(68.3, 1.8, (400_000, 25)).mean(axis=1)
        self.assertAlmostEqual(means.std(), 0.36, 2)
        self.assertAlmostEqual(100 * (means > 69.2).mean(), 0.6, 1)
        self.assertAlmostEqual(0.9 / 0.36, 2.5)

    def test_percentiles(self):
        z = [round(Z.inv_cdf(q), 2) for q in (0.5, 0.6, 0.89, 0.99)]
        self.assertEqual(z, [0, 0.25, 1.23, 2.33])
        self.assertGreater((z[3] - z[2]) / (z[1] - z[0]), 4)

    def test_two_groups(self):
        first, second = NormalDist(0, 1), NormalDist(0.5, 1)
        self.assertEqual(round(1 - second.cdf(0), 2), 0.69)
        self.assertEqual(round((1 - second.cdf(0)) / (1 - first.cdf(0)), 1), 1.4)
        self.assertEqual(round(100 * (1 - first.cdf(3)), 2), 0.13)
        self.assertEqual(round(100 * (1 - second.cdf(3)), 2), 0.62)
        self.assertEqual(round((1 - second.cdf(3)) / (1 - first.cdf(3)), 1), 4.6)


if __name__ == "__main__":
    unittest.main()

"""Recalculate the numbers in notes/random_variables_and_distributions/continuous/exponential_distribution.md."""

import unittest

import numpy as np
import sympy as sp
from load import load
from scipy import integrate, stats

note = load("random_variables_and_distributions/exponential_distribution")
SHOP = stats.expon(scale=10)


class Shop(unittest.TestCase):
    def test_survival_by_integration(self):
        for t, quoted in ((10, 0.368), (20, 0.135), (30, 0.050)):
            tail = integrate.quad(lambda x: 0.1 * np.exp(-0.1 * x), t, np.inf)[0]
            self.assertEqual(round(tail, 3), quoted)
            self.assertAlmostEqual(float(note.survival(t)), tail, 9)
        self.assertEqual(round(SHOP.sf(30) / SHOP.sf(20), 3), 0.368)

    def test_moments_symbolic(self):
        t, rate = sp.symbols("t lambda", positive=True)
        f = rate * sp.exp(-rate * t)
        first, second = (sp.integrate(t**k * f, (t, 0, sp.oo)) for k in (1, 2))
        self.assertEqual(sp.simplify(first - 1 / rate), 0)
        self.assertEqual(sp.simplify(second - 2 / rate**2), 0)
        third = sp.integrate((t - 1 / rate) ** 3 * f, (t, 0, sp.oo))
        self.assertEqual(sp.simplify(third * rate**3), 2)

    def test_typical_values(self):
        self.assertEqual(round(SHOP.median(), 1), 6.9)
        self.assertEqual(round(SHOP.cdf(10), 3), 0.632)
        self.assertEqual(SHOP.std(), SHOP.mean())

    def test_pump(self):
        pump = stats.expon(scale=5)
        self.assertEqual(round(pump.cdf(1), 3), 0.181)
        self.assertEqual(round(pump.sf(10), 3), 0.135)

    def test_code_block(self):
        rng = np.random.default_rng(3)
        gaps = rng.exponential(scale=10, size=1_000_000)
        printed = f"mean {gaps.mean():.2f}, sd {gaps.std():.2f}, median {np.median(gaps):.2f}"
        self.assertEqual(printed, "mean 10.01, sd 9.99, median 6.95")
        self.assertEqual(f"{(gaps[gaps > 20] - 20).mean():.1f}", "10.0")

    def test_uniform_route(self):
        u = np.random.default_rng(4).random(100_000)
        self.assertGreater(stats.kstest(-np.log(1 - u) / 0.1, SHOP.cdf).pvalue, 0.01)


class PoissonProcess(unittest.TestCase):
    def test_small_steps(self):
        self.assertEqual(round(stats.binom(20, 0.1).pmf(0), 3), 0.122)
        self.assertEqual(round(stats.binom(1200, 0.1 / 60).pmf(0), 4), 0.1351)
        self.assertEqual(round(stats.poisson(2).pmf(0), 3), 0.135)

    def test_counts_from_gaps(self):
        rng = np.random.default_rng(5)
        times = np.cumsum(rng.exponential(10, (100_000, 30)), axis=1)
        counts = (times < 60).sum(axis=1)
        for k in range(12):
            self.assertAlmostEqual((counts == k).mean(), stats.poisson(6).pmf(k), delta=0.006)
        one = integrate.quad(lambda s: 0.1 * np.exp(-0.1 * s) * np.exp(-0.1 * (60 - s)), 0, 60)[0]
        self.assertAlmostEqual(one, stats.poisson(6).pmf(1), 12)
        self.assertGreater(stats.kstest(times[:, 2], stats.gamma(3, scale=10).cdf).pvalue, 0.01)

    def test_figure(self):
        rng = np.random.default_rng(14)
        self.assertEqual([len(note.arrivals(rng, 60)) for _ in range(4)], [4, 6, 10, 7])

    def test_inspection_paradox(self):
        rng = np.random.default_rng(6)
        buses = np.cumsum(rng.exponential(10, 1_000_000))
        you = rng.uniform(100, buses[-1], 400_000)
        after = np.searchsorted(buses, you)
        self.assertAlmostEqual((buses[after] - you).mean(), 10, delta=0.1)
        self.assertAlmostEqual((you - buses[after - 1]).mean(), 10, delta=0.1)
        self.assertAlmostEqual((buses[after] - buses[after - 1]).mean(), 20, delta=0.1)
        self.assertAlmostEqual(SHOP.moment(2) / SHOP.mean(), 20)


class SeveralClocks(unittest.TestCase):
    def test_minimum(self):
        lives = np.random.default_rng(7).exponential(5, (200_000, 20)).min(axis=1)
        self.assertAlmostEqual(lives.mean(), 3 / 12, 2)
        self.assertAlmostEqual((lives > 1 / 12).mean(), 0.717, 2)
        self.assertEqual(round(np.exp(-1 / 3), 3), 0.717)
        self.assertEqual(round(stats.expon(scale=5).sf(1) ** 20, 3), 0.018)


class Memory(unittest.TestCase):
    def test_hazards(self):
        t = np.array([1, 10, 25])
        np.testing.assert_allclose(SHOP.pdf(t) / SHOP.sf(t), 0.1)
        ageing = stats.weibull_min(2, scale=10 / stats.weibull_min(2).mean())
        self.assertAlmostEqual(ageing.mean(), 10)
        self.assertTrue(np.all(np.diff(ageing.pdf(t) / ageing.sf(t)) > 0))
        self.assertAlmostEqual(0.8 * 5 + 0.2 * 30, 10)  # the mixture in the figure

    def test_busy_or_quiet(self):
        self.assertEqual(0.5 * 5 + 0.5 * 30, 17.5)
        self.assertEqual([round(float(np.exp(-x)), 3) for x in (4, 2 / 3)], [0.018, 0.513])
        rng = np.random.default_rng(8)
        mean = np.where(rng.random(2_000_000) < 0.5, 5, 30)
        wait = rng.exponential(mean)
        late = wait > 20
        self.assertAlmostEqual((mean[late] == 30).mean(), 0.966, 2)
        self.assertAlmostEqual((wait[late] - 20).mean(), 29.1, delta=0.2)
        self.assertEqual(round(note.quiet_after(20), 3), 0.966)
        self.assertEqual(round(note.remaining_wait(20)), 29)
        self.assertEqual(round(0.966 * 30 + 0.034 * 5), 29)

    def test_relatives(self):
        k = np.arange(1, 40)
        rounded_up = SHOP.cdf(k) - SHOP.cdf(k - 1)
        np.testing.assert_allclose(rounded_up, stats.geom(1 - np.exp(-0.1)).pmf(k))
        x = np.linspace(0.1, 9, 20)
        np.testing.assert_allclose(stats.expon(scale=2).pdf(x), stats.chi2(2).pdf(x))
        np.testing.assert_allclose(stats.weibull_min(2).cdf(np.sqrt(x)), stats.expon.cdf(x))


class Questions(unittest.TestCase):
    def test_carbon(self):
        mean_life = 5730 / np.log(2)
        self.assertEqual(round(mean_life), 8267)
        age = 5730 * np.log2(10)
        self.assertAlmostEqual(age, np.log(10) * mean_life)
        self.assertEqual(round(age, -3), 19_000)
        self.assertAlmostEqual(0.5 ** (age / 5730), 0.1)

    def test_wrong_argument(self):
        gaps = np.random.default_rng(9).exponential(0.1, 100_000)
        self.assertAlmostEqual(gaps.mean() * 60, 6, 0)


if __name__ == "__main__":
    unittest.main()

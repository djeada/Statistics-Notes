"""Recalculate the numbers in notes/random_variables_and_distributions/continuous/gamma_distribution.md."""

import unittest
from math import exp, factorial, gamma, log, sqrt

import numpy as np
from load import load
from scipy import stats
from scipy.integrate import quad

note = load("random_variables_and_distributions/gamma_distribution")
FERRY = stats.gamma(3, scale=5)


class Ferry(unittest.TestCase):
    def test_twenty_minutes(self):
        self.assertAlmostEqual(13 * exp(-4), 0.238, 3)
        self.assertAlmostEqual(stats.poisson(4).cdf(2), 0.238, 3)
        self.assertAlmostEqual(FERRY.sf(20), 13 * exp(-4))
        self.assertAlmostEqual(quad(note.density, 20, np.inf)[0], 13 * exp(-4))
        for t in (1, 7, 33):
            self.assertAlmostEqual(note.longer(t), FERRY.sf(t))
            self.assertAlmostEqual(note.density(t), FERRY.pdf(t))

    def test_moments(self):
        mean = quad(lambda t: t * note.density(t), 0, np.inf)[0]
        self.assertAlmostEqual(mean, 15)
        self.assertAlmostEqual(quad(lambda t: (t - 15) ** 2 * note.density(t), 0, np.inf)[0], 75, 5)
        self.assertAlmostEqual(sqrt(75), 8.7, 1)
        self.assertAlmostEqual(sqrt(75) / 15, 0.58, 2)
        self.assertAlmostEqual(FERRY.median(), 13.4, 1)
        self.assertTrue(31 < FERRY.ppf(0.95) < 32)
        self.assertAlmostEqual(1 / sqrt(100), 0.1)

    def test_code_in_the_note(self):
        total = np.random.default_rng(4).exponential(5, size=(200_000, 3)).sum(axis=1)
        self.assertEqual(f"{total.mean():.1f} {np.mean(total > 20):.3f}", "15.0 0.239")
        self.assertAlmostEqual(stats.gamma(3, 0.2).mean(), 3.2)
        self.assertAlmostEqual(np.random.default_rng(1).gamma(3, 5, 400_000).mean(), 15, 1)

    def test_after_twenty_minutes(self):
        weights = [exp(-4) * 4**j / factorial(j) for j in range(3)]
        np.testing.assert_allclose(np.array(weights) / weights[0], [1, 4, 8])
        further = quad(FERRY.sf, 20, np.inf)[0] / FERRY.sf(20)
        self.assertAlmostEqual(further, 5 * 19 / 13)
        self.assertAlmostEqual(further, 7.3, 1)
        self.assertAlmostEqual(note.remaining(20), further)
        self.assertAlmostEqual(FERRY.pdf(20) / FERRY.sf(20), 8 / 13 * 0.2)
        self.assertAlmostEqual(8 / 13 * 0.2, 0.123, 3)
        self.assertAlmostEqual(note.hazard(20), 8 / 13 * 0.2)

    def test_hazard_and_shape(self):
        t = np.linspace(0.1, 30, 300)
        for a, sign in ((0.5, -1), (3, 1)):
            h = stats.gamma(a).pdf(t) / stats.gamma(a).sf(t)
            self.assertTrue(np.all(sign * np.diff(h) > 0))
            self.assertTrue(np.all(sign * (1 - h) > 0))


class GeneralShape(unittest.TestCase):
    def test_moments(self):
        a, lam = 2.7, 0.4
        x = stats.gamma(a, scale=1 / lam)
        for m in (1, 2, 3):
            self.assertAlmostEqual(gamma(a + m) / gamma(a) / lam**m, x.moment(m))
        self.assertAlmostEqual(x.var(), a / lam**2)
        self.assertAlmostEqual(float(x.stats("s")), 2 / sqrt(a))
        direct = quad(lambda u: exp(0.1 * u) * x.pdf(u), 0, 200, limit=200)[0]
        self.assertAlmostEqual(direct, (1 - 0.1 / lam) ** -a, 6)

    def test_peak(self):
        t = np.linspace(0.01, 60, 6000)
        self.assertAlmostEqual(t[FERRY.pdf(t).argmax()], 10, 1)

    def test_relatives(self):
        x = np.linspace(0.1, 20, 50)
        np.testing.assert_allclose(stats.gamma(2.5, scale=2).pdf(x), stats.chi2(5).pdf(x))
        rng = np.random.default_rng(2)
        a, b = rng.gamma(2, 5, 100_000), rng.gamma(3, 5, 100_000)
        self.assertGreater(stats.kstest(a / (a + b), stats.beta(2, 3).cdf).pvalue, 0.001)
        self.assertGreater(stats.kstest(a + b, stats.gamma(5, scale=5).cdf).pvalue, 0.001)

    def test_log_normal_twin(self):
        s2 = log(1 + 75 / 225)
        twin = stats.lognorm(sqrt(s2), scale=15 * exp(-s2 / 2))
        self.assertAlmostEqual(twin.mean(), 15)
        self.assertAlmostEqual(twin.std(), sqrt(75))
        self.assertAlmostEqual(FERRY.sf(30), 0.062, 3)
        self.assertAlmostEqual(twin.sf(30), 0.059, 3)
        self.assertAlmostEqual(twin.sf(60) / FERRY.sf(60), 4, 0)
        self.assertAlmostEqual(twin.sf(90) / FERRY.sf(90), 56, 0)
        self.assertAlmostEqual(note.lognormal_twin().sf(60), twin.sf(60))


class Questions(unittest.TestCase):
    def test_floods(self):
        self.assertEqual((6**2 / 18, 6 / 18), (2, 1 / 3))
        self.assertAlmostEqual(1 - 3 * exp(-2), 0.594, 3)
        self.assertAlmostEqual(stats.gamma(2, scale=3).cdf(6), 0.594, 3)
        self.assertLess(stats.gamma(2, scale=3).median(), 6)

    def test_ten_cars(self):
        self.assertAlmostEqual(5 * sqrt(10), 15.8, 1)
        self.assertAlmostEqual(stats.poisson(12).cdf(9), 0.242, 3)
        self.assertAlmostEqual(stats.gamma(10, scale=5).sf(60), 0.242, 3)
        self.assertAlmostEqual(stats.norm.sf(10 / sqrt(250)), 0.264, 3)
        self.assertAlmostEqual(2 / sqrt(10), 0.63, 2)

    def test_unknown_rate(self):
        lam = np.linspace(0, 1, 100_001)
        weight = lam**12 * np.exp(-60 * lam)
        mean = np.sum(lam * weight) / np.sum(weight)
        self.assertAlmostEqual(mean, 0.217, 3)
        self.assertAlmostEqual(sqrt(np.sum((lam - mean) ** 2 * weight) / np.sum(weight)), 0.060, 3)

    def test_strikes(self):
        days = note.strikes.load_pandas().data["duration"].to_numpy()
        self.assertEqual(len(days), 62)
        self.assertAlmostEqual(days.mean(), 42.7, 1)
        self.assertAlmostEqual(days.std(ddof=1), 45.9, 1)
        self.assertAlmostEqual((42.7 / 45.9) ** 2, 0.87, 2)
        self.assertAlmostEqual(42.7 / 45.9**2, 0.020, 3)
        shape = stats.gamma.fit(days, floc=0)[0]
        self.assertAlmostEqual(shape, 0.89, 2)

        def likelihood(a):
            return stats.gamma(a, scale=days.mean() / a).logpdf(days).sum()

        # Twice the difference to the exponential distribution is far below 3.84.
        self.assertLess(2 * (likelihood(shape) - likelihood(1)), 1)
        rng = np.random.default_rng(3)
        samples = rng.gamma(0.89, 1, size=(20_000, 62))
        shapes = samples.mean(axis=1) ** 2 / samples.var(axis=1, ddof=1)
        self.assertGreater(shapes.std(), 0.15)


if __name__ == "__main__":
    unittest.main()

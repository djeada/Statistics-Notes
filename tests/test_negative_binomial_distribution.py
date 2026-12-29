"""Recalculate the numbers in notes/random_variables_and_distributions/discrete/negative_binomial_distribution.md."""

import unittest
from itertools import product
from math import comb, exp, factorial, lgamma

import numpy as np
import statsmodels.api as sm
from load import load
from scipy.integrate import quad, solve_ivp
from scipy.stats import binom, gamma, geom, nbinom, poisson

note = load("random_variables_and_distributions/negative_binomial_distribution")
VISITS = note.visits()


class Survey(unittest.TestCase):
    def test_twelve_refusals(self):
        self.assertEqual(comb(14, 2), 91)
        self.assertAlmostEqual(0.8**12, 0.0687, 4)
        self.assertAlmostEqual(91 * 0.2**3 * 0.8**12, 0.050, 3)
        self.assertAlmostEqual(nbinom(3, 0.2).pmf(12), 91 * 0.2**3 * 0.8**12)

    def test_formula_by_listing(self):
        """All stories of 9 conversations that end with the third success."""
        weight = 0
        for story in product([0, 1], repeat=8):
            if sum(story) == 2:
                weight += 0.2**3 * 0.8**6
        self.assertAlmostEqual(weight, note.pmf(6, 3, 0.2))

    def test_sum_of_geometric_waits(self):
        single = geom(0.2).pmf(np.arange(1, 400))  # position i = i refusals
        total = np.convolve(np.convolve(single, single), single)
        y = np.arange(100)
        np.testing.assert_allclose(total[:100], [note.pmf(int(i), 3, 0.2) for i in y], atol=1e-14)
        k = np.arange(len(total))
        mean = np.sum(k * total)
        self.assertAlmostEqual(mean, 12, 6)
        self.assertAlmostEqual(np.sum((k - mean) ** 2 * total), 60, 6)
        self.assertAlmostEqual(60**0.5, 7.7, 1)
        self.assertEqual(set(np.argsort(total)[-2:]), {7, 8})

    def test_series(self):
        self.assertAlmostEqual(sum(comb(y + 2, y) * 0.8**y for y in range(400)), 0.2**-3)

    def test_plan(self):
        self.assertAlmostEqual(1 - sum(binom(30, 0.2).pmf(k) for k in range(3)), 0.956, 3)
        self.assertAlmostEqual(sum(note.pmf(y, 3, 0.2) for y in range(28)), 0.956, 3)
        self.assertAlmostEqual(sum(note.pmf(y, 3, 0.2) for y in range(27)), 0.948, 3)
        self.assertAlmostEqual(nbinom(3, 0.2).sf(27), 0.044, 3)

    def test_code_in_the_note(self):
        agrees = np.random.default_rng(6).random((100_000, 300)) < 0.2
        refusals = np.argmax(agrees.cumsum(axis=1) == 3, axis=1) + 1 - 3
        self.assertEqual(f"{refusals.mean():.1f} {np.mean(refusals <= 27):.3f}", "12.0 0.956")

    def test_generating_function(self):
        y = np.arange(3000)
        direct = np.sum(np.exp(0.1 * y) * nbinom(3, 0.2).pmf(y))
        self.assertAlmostEqual(direct, (0.2 / (1 - 0.8 * exp(0.1))) ** 3)

    def test_inspector(self):
        self.assertAlmostEqual(comb(19, 4) * 0.1**5 * 0.9**15, 0.0080, 4)
        self.assertAlmostEqual(nbinom(5, 0.1).pmf(15), comb(19, 4) * 0.1**5 * 0.9**15)
        self.assertAlmostEqual(nbinom(5, 0.1).mean(), 45)


class Visits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mean, cls.r = note.fit(VISITS)
        cls.model = nbinom(cls.r, cls.r / (cls.r + cls.mean))

    def test_data(self):
        self.assertEqual(len(VISITS), 20_190)
        self.assertAlmostEqual(VISITS.mean(), 2.86, 2)
        self.assertAlmostEqual(VISITS.var(ddof=1), 20.3, 1)
        self.assertAlmostEqual(VISITS.var(ddof=1) / VISITS.mean(), 7, 0)

    def test_fit_with_statsmodels(self):
        """statsmodels estimates the logarithm of the mean and alpha = 1/r."""
        found = sm.NegativeBinomial(VISITS, np.ones(len(VISITS))).fit(disp=0)
        self.assertAlmostEqual(np.exp(found.params[0]), self.mean, 4)
        self.assertAlmostEqual(1 / found.params[1], self.r, 4)
        self.assertAlmostEqual(self.r, 0.68, 2)

    def test_table(self):
        m, r = VISITS.mean(), self.r
        for k, observed, simple, mixed in [
            (0, 0.312, 0.057, 0.326),
            (1, 0.189, 0.164, 0.179),
            (2, 0.139, 0.234, 0.121),
            (5, 0.048, 0.091, 0.049),
            (10, 0.010, 0.001, 0.014),
        ]:
            self.assertAlmostEqual(np.mean(VISITS == k), observed, 3)
            self.assertAlmostEqual(exp(-m) * m**k / factorial(k), simple, 3)
            coefficient = exp(lgamma(k + r) - lgamma(r)) / factorial(k)
            self.assertAlmostEqual(coefficient * (r / (r + m)) ** r * (m / (r + m)) ** k, mixed, 3)

    def test_tails(self):
        n = len(VISITS)
        self.assertEqual(np.sum(VISITS > 10), 950)
        self.assertAlmostEqual(n * poisson(self.mean).sf(10), 4, 0)
        self.assertEqual(np.sum(VISITS > 30), 82)
        self.assertAlmostEqual(n * self.model.sf(30), 11, 0)
        for k in range(1, 15):
            self.assertLess(abs(np.sum(VISITS > k) / (n * self.model.sf(k)) - 1), 0.15, k)
        for k in range(16, 60):
            self.assertGreater(np.sum(VISITS > k), 1.1 * n * self.model.sf(k), k)

    def test_variance(self):
        self.assertAlmostEqual(2.86 + 2.86**2 / 0.68, 14.9, 1)
        self.assertAlmostEqual(self.model.var(), 14.9, 1)

    def test_mixture_by_integration(self):
        rates = gamma(self.r, scale=self.mean / self.r)
        for y in (1, 2, 5, 10):
            # substitute l = u^3 to remove the singularity at zero
            found, _ = quad(lambda u, y=y: poisson.pmf(y, u**3) * rates.pdf(u**3) * 3 * u**2, 0, 5, limit=200)
            self.assertAlmostEqual(found, self.model.pmf(y), 6)
        self.assertAlmostEqual(rates.cdf(0.5), 0.25, 2)
        self.assertAlmostEqual(rates.sf(10), 0.05, 2)

    def test_visits_that_cause_visits(self):
        """Everybody starts equal, but the rate a + b n grows with the number n of visits."""
        a, b, size = 1.0, 0.8, 120
        n = np.arange(size)

        def change(_, p):
            flow = (a + b * n) * p
            return np.concatenate([[0], flow[:-1]]) - flow

        start = np.zeros(size)
        start[0] = 1
        end = solve_ivp(change, (0, 1.5), start, rtol=1e-9, atol=1e-12).y[:, -1]
        np.testing.assert_allclose(end[:40], nbinom(a / b, exp(-b * 1.5)).pmf(n[:40]), atol=1e-7)

    def test_shapes(self):
        for r, variance in ((1, 42), (4, 15)):
            self.assertAlmostEqual(nbinom(r, r / (r + 6)).mean(), 6)
            self.assertAlmostEqual(nbinom(r, r / (r + 6)).var(), variance)
        far = nbinom(1e7, 1e7 / (1e7 + 6))
        np.testing.assert_allclose(far.pmf(range(15)), poisson(6).pmf(range(15)), atol=1e-6)


class Questions(unittest.TestCase):
    def test_estimates(self):
        y = np.arange(3000)
        p = nbinom(3, 0.2).pmf(y)
        self.assertAlmostEqual(np.sum(p * 3 / (y + 3)), 0.263, 3)
        self.assertAlmostEqual(np.sum(p * 2 / (y + 2)), 0.2)

    def test_series_of_games(self):
        length = {4: 0, 5: 0, 6: 0, 7: 0}
        for games in product([0, 1], repeat=7):
            for played in range(4, 8):
                if max(sum(games[:played]), played - sum(games[:played])) == 4:
                    length[played] += 1 / 2**7
                    break
        self.assertEqual((length[6], length[7]), (0.3125, 0.3125))
        self.assertEqual(comb(5, 2) / 2**6, 10 / 64)
        self.assertEqual(comb(6, 3) / 2**7, 20 / 128)

    def test_next_year(self):
        lam = 0.68 / 2.86
        self.assertAlmostEqual(lam, 0.238, 3)
        rates = np.linspace(1e-6, 80, 2_000_001)
        for y, quoted, digits in ((0, 0.55, 2), (10, 8.6, 1)):
            weight = rates ** (y + 0.68 - 1) * np.exp(-(1 + lam) * rates)
            self.assertAlmostEqual((0.68 + y) / (1 + lam), quoted, digits)
            if y:
                self.assertAlmostEqual(np.sum(rates * weight) / np.sum(weight), quoted, digits)

    def test_too_regular(self):
        self.assertEqual(4 + 16 / -16, 3)
        self.assertEqual((binom(16, 0.25).mean(), binom(16, 0.25).var()), (4, 3))


if __name__ == "__main__":
    unittest.main()

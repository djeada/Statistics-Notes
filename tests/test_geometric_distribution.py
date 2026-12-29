"""Recalculate the numbers in notes/random_variables_and_distributions/discrete/geometric_distribution.md."""

import unittest
from fractions import Fraction as F
from itertools import permutations
from math import log

import numpy as np
from load import load
from scipy.stats import geom, nbinom

note = load("random_variables_and_distributions/geometric_distribution")
DIE = geom(1 / 6)


class FirstSix(unittest.TestCase):
    def test_single_turns(self):
        self.assertEqual(F(5, 6) * F(5, 6) * F(1, 6), F(25, 216))
        self.assertAlmostEqual(25 / 216, 0.116, 3)
        for k in range(1, 30):
            self.assertAlmostEqual(float(note.pmf(k, F(1, 6))), DIE.pmf(k))
        self.assertEqual(max(range(1, 100), key=DIE.pmf), 1)

    def test_longer_waits(self):
        self.assertAlmostEqual(DIE.sf(12), 0.112, 3)
        self.assertAlmostEqual(1 / DIE.sf(12), 9, 0)
        self.assertAlmostEqual(DIE.cdf(3), 0.42, 2)
        self.assertAlmostEqual(DIE.cdf(4), 0.52, 2)
        self.assertAlmostEqual(DIE.cdf(6), 0.67, 2)
        self.assertEqual(DIE.median(), 4)
        self.assertAlmostEqual(DIE.sf(10), 0.16, 2)
        self.assertAlmostEqual(log(0.05) / log(5 / 6), 16.4, 1)
        self.assertAlmostEqual(log(0.05), -3, 1)

    def test_mean_and_variance_by_summing(self):
        k = np.arange(1, 2000)
        p = (5 / 6) ** (k - 1) / 6
        self.assertAlmostEqual(np.sum(k * p), 6)
        self.assertAlmostEqual(np.sum(k**2 * p), (1 + 5 / 6) * 36)
        self.assertAlmostEqual(np.sum((k - 6) ** 2 * p), 30)
        self.assertAlmostEqual(30**0.5, 5.5, 1)

    def test_generating_function(self):
        k = np.arange(1, 5000)
        for t in (-0.5, 0.1, 0.15):  # the limit is -ln(5/6) = 0.182
            direct = np.sum(np.exp(t * k + (k - 1) * np.log(5 / 6)) / 6)
            self.assertAlmostEqual(direct, np.exp(t) / 6 / (1 - 5 / 6 * np.exp(t)))

    def test_no_memory(self):
        for k in range(1, 20):
            self.assertAlmostEqual(DIE.pmf(10 + k) / DIE.sf(10), DIE.pmf(k))

    def test_table(self):
        for p, mean, sd, median, sure in [
            (1 / 2, 2, 1.4, 1, 5),
            (1 / 6, 6, 5.5, 4, 17),
            (1 / 20, 20, 19.5, 14, 59),
            (1 / 100, 100, 99.5, 69, 299),
        ]:
            wait = geom(p)
            self.assertAlmostEqual(wait.mean(), mean)
            self.assertAlmostEqual(wait.std(), sd, 1)
            for q, quoted in ((0.5, median), (0.95, sure)):
                first = next(k for k in range(1, 1000) if 1 - (1 - p) ** k >= q - 1e-12)
                self.assertEqual(first, quoted)
                self.assertEqual(note.quantile(q, p), quoted)

    def test_code_in_the_note(self):
        u = 1 - np.random.default_rng(5).random(1_000_000)
        x = np.ceil(np.log(u) / np.log(5 / 6))
        self.assertEqual(f"{x.mean():.2f} {np.mean(x > 12):.3f}", "6.01 0.112")
        self.assertEqual(f"{DIE.mean():.2f} {DIE.sf(12):.3f}", "6.00 0.112")

    def test_relatives(self):
        self.assertAlmostEqual(nbinom(1, 1 / 6).pmf(4), DIE.pmf(5))
        self.assertAlmostEqual(nbinom(1, 1 / 6).mean(), 5)
        self.assertAlmostEqual(geom(1e-4).median() / 1e4, 0.69, 2)


class Applicants(unittest.TestCase):
    def test_mixture(self):
        mixture = [
            (a + b) / 2
            for a, b in zip(geom(0.3).pmf(range(1, 60)), geom(0.05).pmf(range(1, 60)), strict=True)
        ]
        for failures, quoted in [(0, 0.175), (5, 0.095), (10, 0.061)]:
            rate = mixture[failures] / (1 - sum(mixture[:failures]))
            self.assertAlmostEqual(rate, quoted, 3)
            self.assertAlmostEqual(note.mixed_rate(failures), rate)
        self.assertAlmostEqual(0.7**5, 0.168, 3)
        self.assertAlmostEqual(0.95**5, 0.774, 3)
        self.assertAlmostEqual(0.168 / (0.168 + 0.774), 0.18, 2)
        self.assertAlmostEqual(0.18 * 0.30 + 0.82 * 0.05, 0.095)
        self.assertGreater(note.mixed_rate(20), 0.05)


class Questions(unittest.TestCase):
    def test_children(self):
        coin = geom(0.5)
        self.assertEqual((coin.mean(), coin.var(), coin.pmf(3)), (2, 2, 1 / 8))
        self.assertAlmostEqual(sum(0.5**k / k for k in range(1, 200)), 0.69, 2)

    def test_keys(self):
        orders = list(permutations(range(5)))
        self.assertEqual(sum(o.index(0) + 1 for o in orders) / len(orders), 3)  # (n + 1) / 2 for n = 5
        self.assertEqual(sum(range(1, 11)) / 10, 5.5)
        self.assertAlmostEqual(geom(0.1).sf(10), 0.35, 2)
        self.assertAlmostEqual(geom(0.1).mean(), 10)

    def test_all_numbers(self):
        """Solve the chain of states (number of different faces seen) backwards."""
        wait = F(0)
        for seen in range(5, -1, -1):
            wait += 1 / (1 - F(seen, 6))
        self.assertEqual(wait, F(147, 10))

    def test_unfinished_wait(self):
        self.assertEqual(3 + 1 + 9 + 5 + 12, 30)
        self.assertAlmostEqual(4 / 30, 0.13, 2)
        self.assertAlmostEqual(4 / 18, 0.22, 2)
        grid = np.linspace(0.01, 0.6, 5901)
        likelihood = np.prod([geom.pmf(k, grid) for k in note.WAITS], axis=0) * geom.sf(note.UNFINISHED, grid)
        self.assertAlmostEqual(grid[likelihood.argmax()], 4 / 30, 3)

    def test_two_players(self):
        self.assertAlmostEqual(sum(DIE.pmf(k) for k in range(1, 400, 2)), 6 / 11)
        self.assertAlmostEqual(6 / 11, 0.545, 3)


if __name__ == "__main__":
    unittest.main()

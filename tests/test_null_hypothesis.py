"""Recalculate the numbers quoted in the note on the null hypothesis and the p-value."""

import unittest
from fractions import Fraction as F
from itertools import combinations
from math import comb

import numpy as np
from load import ROOT, load
from scipy import stats

UNIT = "hypothesis_testing_and_confidence_intervals"
NOTE = (ROOT / "notes" / UNIT / "null_hypothesis.md").read_text()
note = load(f"{UNIT}/null_hypothesis")


def tail(k, n=16, p=F(1, 2)):
    """Exact chance of k or more successes."""
    return sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


class Tasting(Quoted):
    def test_exact_p_value(self):
        self.assertEqual(tail(12), F(2517, 65536))
        self.assertEqual([comb(16, k) for k in range(12, 17)], [1820, 560, 120, 16, 1])
        self.assertIn("1820+560+120+16+1=2517", NOTE)
        self.quoted(tail(12), "0.0384")
        self.quoted(2 * tail(12), "0.0768")
        self.quoted(200 * tail(12), "7.7")
        self.quoted(tail(11), "0.105")
        self.assertAlmostEqual(note.upper_p(12), stats.binomtest(12, 16, alternative="greater").pvalue)
        self.assertAlmostEqual(note.two_sided_p(12), stats.binomtest(12, 16).pvalue)

    def test_simulation(self):
        rng = np.random.default_rng(4)
        right = rng.integers(0, 2, (10_000, 16)).sum(axis=1)
        self.assertEqual(np.sum(right >= 12), 401)
        self.assertIn("401 of the 10,000, or 4.0%", NOTE)
        np.testing.assert_array_equal(note.simulate_guessers(), right)
        self.assertGreater(np.mean((right >= 6) & (right <= 10)), 0.75)

    def test_exact_results_are_improbable(self):
        self.quoted(F(comb(16, 12), 2**16), "0.028")
        self.quoted(F(comb(10_000, 5000), 2**10_000), "0.008")

    def test_power(self):
        self.quoted(tail(12, p=F(4, 5)), "0.798")


class DistributionOfPValues(Quoted):
    def test_uniform_for_a_continuous_statistic(self):
        z = np.random.default_rng(8).normal(size=100_000)
        p = stats.norm.sf(z)
        for u in (0.04, 0.05, 0.64, 0.65):
            self.assertAlmostEqual(np.mean(p <= u), u, delta=0.006)

    def test_staircase_never_crosses_the_diagonal(self):
        u = np.linspace(0, 1, 501)
        self.assertTrue(np.all(note.chance_p_at_most(u, 0.5) <= u + 1e-12))
        self.assertAlmostEqual(note.chance_p_at_most(0.05, 0.5)[0], float(tail(12)))
        self.assertAlmostEqual(note.chance_p_at_most(0.05, 0.8)[0], float(tail(12, p=F(4, 5))))


class ThousandPeople(Quoted):
    def test_significant_results(self):
        for tasters, percent in ((100, 30), (10, 83)):
            g = (1000 - tasters) * tail(12)
            t = tasters * tail(12, p=F(4, 5))
            self.assertEqual(round(100 * g / (g + t)), percent)
            self.assertIn(f"{percent}%", NOTE)
            np.testing.assert_allclose(note.among_significant(tasters), [float(g), float(t)])
        self.assertEqual(round(900 * tail(12)), 35)
        self.assertEqual(round(100 * tail(12, p=F(4, 5))), 80)

    def test_exactly_twelve(self):
        g = 900 * F(comb(16, 12), 2**16)
        t = 100 * comb(16, 12) * F(4, 5) ** 12 * F(1, 5) ** 4
        self.assertEqual((round(g), round(t)), (25, 20))
        self.assertGreater(g / (g + t), F(1, 2))
        np.testing.assert_allclose(note.among_exactly_twelve(100), [float(g), float(t)])


class Results(Quoted):
    def test_large_sample(self):
        test = stats.binomtest(5100, 10_000)
        self.quoted(test.pvalue, "0.047")
        self.quoted(100 * test.proportion_ci().low, "50.0")
        self.quoted(100 * test.proportion_ci().high, "52.0")
        self.assertLess(test.pvalue, 2 * tail(12))

    def test_intervals(self):
        # The exact interval ends where one tail has the probability 0.025.
        low, high = stats.beta.ppf(0.025, 8, 9), stats.beta.ppf(0.975, 9, 8)
        self.assertEqual((round(100 * low), round(100 * high)), (25, 75))
        self.assertIn("from 25% to 75%", NOTE)
        self.assertEqual(round(100 * stats.beta.ppf(0.975, 13, 4)), 93)
        self.assertIn("up to 93%", NOTE)
        self.assertAlmostEqual(note.two_sided_p(8), 1)

    def test_equivalence(self):
        self.quoted((1.96 * 0.5 / 0.05) ** 2, "384.2")

        def passes(n):
            """Probability that the 95% interval of a guesser lies between 45% and 55%."""
            hits = np.arange(n + 1)
            margin = 1.96 * np.sqrt(hits / n * (1 - hits / n) / n)
            inside = (hits / n - margin > 0.45) & (hits / n + margin < 0.55)
            return stats.binom.pmf(hits, n, 0.5)[inside].sum()

        self.assertLess(passes(385), 0.001)
        self.assertAlmostEqual(passes(1300), 0.9, delta=0.02)


class Questions(Quoted):
    def test_tea(self):
        milk_first = {0, 1, 2, 3}
        hits = [len(milk_first & set(choice)) for choice in combinations(range(8), 4)]
        self.assertEqual((len(hits), hits.count(4), hits.count(3)), (70, 1, 16))
        self.quoted(F(1, 70), "0.014")
        self.quoted(F(17, 70), "0.243")

    def test_coin(self):
        self.quoted(F(comb(10, 4), 1024), "0.205")
        self.quoted(F(252, 1024), "0.246")
        self.quoted(1 - F(comb(10, 5), 1024), "0.754")
        self.assertAlmostEqual(stats.binomtest(4, 10).pvalue, float(1 - F(252, 1024)))

    def test_triangle(self):
        pmf = [comb(16, k) * F(1, 3) ** k * F(2, 3) ** (16 - k) for k in range(17)]
        upper = sum(pmf[10:])
        self.quoted(upper, "0.0159")
        self.quoted(2 * upper, "0.032")
        rare = [k for k in range(17) if pmf[k] <= pmf[10]]
        self.assertEqual(rare, [0, *range(10, 17)])
        self.quoted(sum(pmf[k] for k in rare), "0.0175")
        self.assertAlmostEqual(stats.binomtest(10, 16, 1 / 3).pvalue, float(sum(pmf[k] for k in rare)))


if __name__ == "__main__":
    unittest.main()

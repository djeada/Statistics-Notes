"""Recalculate the numbers quoted in notes/extensions/bayesian_vs_frequentist.md."""

import contextlib
import io
import re
import unittest
from fractions import Fraction as F
from math import comb, sqrt

import numpy as np
from load import ROOT, load
from scipy import integrate, optimize, stats

note = load("extensions/bayesian_vs_frequentist")
TEXT = (ROOT / "notes/extensions/bayesian_vs_frequentist.md").read_text()
HALF = F(1, 2)


def likelihood(p):
    return 220 * p**9 * (1 - p) ** 3


def posterior(a, b, hits=9, misses=3):
    """Mean, interval and distribution function from a fine grid, without the conjugate rule."""
    p = (np.arange(400_000) + 0.5) / 400_000
    logs = (a + hits - 1) * np.log(p) + (b + misses - 1) * np.log1p(-p)
    w = np.exp(logs - logs.max())
    w /= w.sum()
    total = np.cumsum(w)
    return np.sum(w * p), np.interp([0.025, 0.975], total, p), lambda q: np.interp(q, p, total)


class SameData(unittest.TestCase):
    def test_likelihood(self):
        self.assertEqual(comb(12, 9), 220)
        self.assertAlmostEqual(likelihood(0.5), 0.054, delta=0.0005)
        self.assertAlmostEqual(likelihood(0.7), 0.24, delta=0.0005)
        best = optimize.minimize_scalar(lambda p: -likelihood(p), bounds=(0, 1), method="bounded").x
        self.assertAlmostEqual(best, 0.75, places=4)

    def test_table_of_five(self):
        rows = re.findall(
            r"^\| (0\.\d) \| (0\.\d\d) \| (0\.\d{3}) \| (0\.\d{4}) \| (0\.\d{3}) \|$", TEXT, re.MULTILINE
        )
        self.assertEqual(len(rows), 5)
        total = sum(float(prior) * likelihood(float(p)) for p, prior, *_ in rows)
        self.assertAlmostEqual(total, 0.1025, delta=0.00005)
        self.assertAlmostEqual(sum(float(prior) for _, prior, *_ in rows), 1)
        for p, prior, like, product, after in (map(float, r) for r in rows):
            self.assertAlmostEqual(likelihood(p), like, delta=0.0005)
            self.assertAlmostEqual(prior * likelihood(p), product, delta=0.00006)
            self.assertAlmostEqual(prior * likelihood(p) / total, after, delta=0.0005)

    def test_intervals(self):
        exact = stats.binomtest(9, 12).proportion_ci()
        np.testing.assert_allclose(exact, (0.43, 0.95), atol=0.0051)
        np.testing.assert_allclose(note.exact(9, 12), exact)
        for (a, b), mean, ends, below in (
            ((12, 12), 0.583, (0.42, 0.74), 0.155),
            ((1, 1), 0.714, (0.46, 0.91), 0.046),
        ):
            m, e, cdf = posterior(a, b)
            self.assertAlmostEqual(m, mean, delta=0.0005)
            np.testing.assert_allclose(e, ends, atol=0.005)
            self.assertAlmostEqual(cdf(0.5), below, delta=0.0005)
        self.assertAlmostEqual(stats.beta.std(12, 12), 0.10, delta=0.0005)
        self.assertGreater(stats.beta.cdf(0.6, 12, 12) - stats.beta.cdf(0.4, 12, 12), 0.6)
        self.assertEqual(F(24, 36) * HALF + F(12, 36) * F(3, 4), F(21, 36))
        self.assertAlmostEqual(0.945 - 0.428, 0.52, delta=0.005)
        self.assertAlmostEqual(0.737 - 0.421, 0.32, delta=0.005)


class Meaning(unittest.TestCase):
    def cover(self, p, ends):
        inside = [k for k, (low, high) in enumerate(ends) if low <= p <= high]
        return sum(comb(12, k) * p**k * (1 - p) ** (12 - k) for k in inside)

    def test_coverage(self):
        exact = [stats.binomtest(k, 12).proportion_ci() for k in range(13)]
        club = [stats.beta.ppf([0.025, 0.975], 12 + k, 24 - k) for k in range(13)]
        self.assertAlmostEqual(self.cover(0.6, exact), 0.965, delta=0.0005)
        self.assertGreater(self.cover(0.5, club), 0.99)
        self.assertAlmostEqual(self.cover(0.75, club), 0.39, delta=0.005)
        self.assertLess(self.cover(0.9, club), 0.001)
        grid = np.arange(0.0025, 1, 0.005)
        self.assertGreater(min(self.cover(p, exact) for p in grid), 0.95)
        average = np.average([self.cover(p, club) for p in grid], weights=stats.beta.pdf(grid, 12, 12))
        self.assertAlmostEqual(average, 0.95, delta=0.002)

    def test_two_of_fifty(self):
        hits = np.random.default_rng(6).binomial(12, 0.6, 50)
        ends = [stats.binomtest(int(k), 12).proportion_ci() for k in hits]
        self.assertEqual(sum(not low <= 0.6 <= high for low, high in ends), 2)

    def test_simulated_players(self):
        rng = np.random.default_rng(11)
        p = rng.beta(12, 12, 400_000)
        same = p[(rng.random((12, 400_000)) < p).sum(0) == 9]
        self.assertAlmostEqual(400_000 * stats.betabinom.pmf(9, 12, 12, 12), 29_300, delta=50)
        self.assertAlmostEqual(len(same), 29_300, delta=600)
        self.assertAlmostEqual(np.mean((same >= 0.42) & (same <= 0.74)), 0.95, delta=0.006)


class OneHalf(unittest.TestCase):
    def test_p_values(self):
        self.assertEqual(sum(comb(12, k) for k in range(9, 13)), 220 + 66 + 12 + 1)
        self.assertAlmostEqual(299 / 4096, 0.073, delta=0.0005)
        self.assertAlmostEqual(stats.binomtest(9, 12).pvalue, 0.146, delta=0.0005)
        self.assertEqual(sum(comb(11, k) for k in range(3)), 67)
        self.assertAlmostEqual(67 / 2048, 0.033, delta=0.0005)
        self.assertAlmostEqual(stats.nbinom.sf(8, 3, 0.5), 67 / 2048)
        self.assertEqual(comb(11, 2), 55)
        self.assertEqual(round(100 * (1 - 0.155)), 84)

    def test_exactly_one_half(self):
        self.assertAlmostEqual(220 / 4096, 0.0537, delta=0.00005)
        for k in range(13):
            chance = integrate.quad(lambda p, k=k: comb(12, k) * p**k * (1 - p) ** (12 - k), 0, 1)[0]
            self.assertAlmostEqual(chance, 1 / 13)
        self.assertAlmostEqual(1 / 13, 0.0769, delta=0.00005)
        self.assertAlmostEqual(0.0537 / (0.0537 + 0.0769), 0.41, delta=0.005)


class MoreData(unittest.TestCase):
    def test_table(self):
        rows = re.findall(
            r"^\| ([\d,]+) \| (0.*) to (0.*) \| (0.*) to (0.*) \| (0.*) to (0.*) \|$", TEXT, re.MULTILINE
        )
        self.assertEqual(len(rows), 3)
        for shots, *ends in rows:
            n = int(shots.replace(",", ""))
            x = 3 * n // 4
            ends = np.array(ends, float).reshape(3, 2)
            np.testing.assert_allclose(stats.binomtest(x, n).proportion_ci(), ends[0], atol=0.0051)
            for (a, b), quoted in (((1, 1), ends[1]), ((12, 12), ends[2])):
                np.testing.assert_allclose(posterior(a, b, x, n - x)[1], quoted, atol=0.0051)

    def test_mean(self):
        mu = np.linspace(3, 7, 40_001)
        w = np.exp(-((mu - 5) ** 2) / 2 - 100 * (mu - 4.79) ** 2 / 8)
        w /= w.sum()
        mean = np.sum(w * mu)
        self.assertAlmostEqual(mean, 4.80, delta=0.005)
        self.assertAlmostEqual(sqrt(np.sum(w * (mu - mean) ** 2)), 0.196, delta=0.0005)
        ends = np.interp([0.025, 0.975], np.cumsum(w), mu)
        np.testing.assert_allclose(ends, (4.41, 5.18), atol=0.005)
        np.testing.assert_allclose((4.79 - 1.96 * 0.2, 4.79 + 1.96 * 0.2), (4.40, 5.18), atol=0.005)

    def test_flat_prior_is_not_neutral(self):
        self.assertAlmostEqual(stats.uniform.sf(0.9), 0.1)
        self.assertAlmostEqual(0.9 / 0.1, 9)


class CodeAndQuestions(unittest.TestCase):
    def test_code_in_the_note(self):
        code, output = re.search(r"```python\n(.*?)```\n\n```text\n(.*?)```", TEXT, re.DOTALL).groups()
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exec(code, {})  # noqa: S102
        self.assertEqual(printed.getvalue(), output)

    def test_newspaper(self):
        low, high = stats.binomtest(9, 12).proportion_ci()
        for prior, quoted in (((1, 1), 0.982), ((12, 12), 0.970)):
            cdf = posterior(*prior)[2]
            self.assertAlmostEqual(cdf(high) - cdf(low), quoted, delta=0.0005)

    def test_three_heads(self):
        self.assertAlmostEqual(0.025 ** (1 / 3), 0.29, delta=0.005)
        self.assertAlmostEqual(stats.binomtest(3, 3).proportion_ci().low, 0.025 ** (1 / 3))
        np.testing.assert_allclose((0.025**0.25, 0.975**0.25), (0.40, 0.99), atol=0.005)
        self.assertAlmostEqual(1 - 0.5**4, 0.94, delta=0.005)
        self.assertAlmostEqual(503 / 1003, 0.501, delta=0.0006)

    def test_two_more_hits(self):
        self.assertAlmostEqual(float(F(21, 36) * F(22, 37)), 0.347, delta=0.0005)
        self.assertAlmostEqual((21 / 36) ** 2, 0.340, delta=0.0005)
        p = stats.beta(21, 15)
        self.assertAlmostEqual(p.var() + p.mean() ** 2, float(F(21, 36) * F(22, 37)))

    def test_updates_and_clubs(self):
        self.assertEqual((12 + 5 + 4, 12 + 1 + 2), (21, 15))
        self.assertAlmostEqual(20 * 0.155, 3.1)


if __name__ == "__main__":
    unittest.main()

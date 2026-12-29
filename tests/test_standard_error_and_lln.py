"""Recompute the numbers quoted in notes/sampling_and_sampling_distributions/standard_error_and_lln.md."""

import contextlib
import io
import math
import re
import unittest
from itertools import combinations
from statistics import NormalDist, stdev

import numpy as np
from load import ROOT, load

note = load("sampling_and_sampling_distributions/standard_error_and_lln")
TEXT = (ROOT / "notes/sampling_and_sampling_distributions/standard_error_and_lln.md").read_text()


def covariance_matrix_se(covariance):
    """SE of a mean from the full covariance matrix of the observations."""
    n = len(covariance)
    return math.sqrt(np.ones(n) @ covariance @ np.ones(n)) / n


class Loaves(unittest.TestCase):
    def test_data(self):
        printed = [int(x) for x in re.search(r"```text\n([\d ]+)\n```", TEXT).group(1).split()]
        self.assertEqual(printed, list(note.LOAVES))
        self.assertEqual(sum(printed), 9 * 503)
        self.assertEqual([x - 503 for x in printed], [-6, 10, -15, 1, -3, 20, -8, -4, 5])
        self.assertEqual(sum((x - 503) ** 2 for x in printed), 876)
        self.assertAlmostEqual(stdev(printed), 10.5, delta=0.05)
        self.assertAlmostEqual(stdev(printed) / 3, 3.5, delta=0.05)

    def test_standard_errors(self):
        for n, se in ((9, 4), (36, 2), (144, 1), (576, 0.5), (64, 1.5)):
            self.assertAlmostEqual(covariance_matrix_se(144 * np.eye(n)), se)
            self.assertAlmostEqual(note.standard_error(n), se)
        self.assertEqual(12 * math.sqrt(36), 72)
        self.assertAlmostEqual(100 * 72 / 18_000, 0.4)
        self.assertAlmostEqual(100 * 12 / 500, 2.4)
        self.assertAlmostEqual(2 * NormalDist().cdf(-1), 0.32, delta=0.005)

    def test_percentages(self):
        self.assertAlmostEqual(NormalDist(500, 12).cdf(490), 0.20, delta=0.005)
        self.assertAlmostEqual(np.std([1, 0, 0, 0, 0]) / 10, 0.04)

    def test_finite_batch(self):
        cov = 144 * ((1 + 1 / 99) * np.eye(40) - 1 / 99)
        self.assertAlmostEqual(covariance_matrix_se(cov), 1.48, delta=0.005)
        self.assertAlmostEqual(note.finite_population_se(40, 100), covariance_matrix_se(cov))
        self.assertAlmostEqual(12 / math.sqrt(40), 1.90, delta=0.005)
        self.assertAlmostEqual(note.finite_population_se(40, 100_000), 1.90, delta=0.005)
        self.assertEqual(note.finite_population_se(100, 100), 0)

    def test_finite_batch_by_listing(self):
        batch = note.LOAVES
        means = [np.mean(sample) for sample in combinations(batch, 4)]
        self.assertAlmostEqual(np.std(means), note.finite_population_se(4, 9, np.std(batch)))
        self.assertAlmostEqual(np.var(means), np.var(batch, ddof=1) / 4 * (1 - 4 / 9))

    def test_trays(self):
        tray = 0.4 * np.ones((4, 4)) + 0.6 * np.eye(4)
        cov = 144 * np.kron(np.eye(30), tray)
        self.assertAlmostEqual(covariance_matrix_se(cov), 1.62, delta=0.006)
        self.assertAlmostEqual(note.clustered_se(120, 4), covariance_matrix_se(cov))
        self.assertAlmostEqual(12 / math.sqrt(120), 1.10, delta=0.006)
        self.assertAlmostEqual(120 / 2.2, 55, delta=0.5)
        self.assertAlmostEqual(12 * math.sqrt(0.4), 7.6, delta=0.05)
        one_tray = 144 * (0.4 * np.ones((500, 500)) + 0.6 * np.eye(500))
        self.assertGreater(covariance_matrix_se(one_tray), 12 * math.sqrt(0.4))

    def test_time_series(self):
        lags = np.abs(np.subtract.outer(np.arange(2000), np.arange(2000)))
        ratio = covariance_matrix_se(0.5**lags) ** 2 * 2000
        self.assertAlmostEqual(ratio, 3, delta=0.01)


class LargeNumbers(unittest.TestCase):
    def test_chebyshev(self):
        self.assertAlmostEqual(note.chebyshev(9, 3), 1.78, delta=0.005)
        self.assertAlmostEqual(note.chebyshev(320, 3), 0.05)
        self.assertAlmostEqual(2 * NormalDist(500, 4).cdf(497), 0.45, delta=0.005)

        def exact(n):
            return 2 * NormalDist(500, 12 / math.sqrt(n)).cdf(497)

        self.assertLess(exact(62), 0.05)
        self.assertGreater(exact(61), 0.05)

    def test_coin(self):
        heads = note.coin_paths(np.random.default_rng(4), 5, 10_000)
        shares, excess = heads[:, -1] / 10_000, heads[:, -1] - 5000
        self.assertGreater(shares.min(), 0.494)
        self.assertLess(shares.max(), 0.502)
        self.assertEqual(sorted(excess.tolist())[:2], [-52, -52])
        self.assertEqual(0.5 * math.sqrt(10_000), 50)

    def test_code_in_the_note(self):
        code, output = re.search(r"```python\n(.*?)```\s+```text\n(.*?)```", TEXT, re.DOTALL).groups()
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exec(code, {})  # noqa: S102
        self.assertEqual(printed.getvalue(), output)


class Questions(unittest.TestCase):
    def test_two_bakeries(self):
        for n, se, distance, share in ((10, 3.79, 1.32, 9.4), (40, 1.90, 2.64, 0.4)):
            law = NormalDist(500, 12 / math.sqrt(n))
            self.assertAlmostEqual(law.stdev, se, delta=0.005)
            self.assertAlmostEqual(-law.zscore(495), distance, delta=0.005)
            self.assertAlmostEqual(100 * law.cdf(495), share, delta=0.05)

    def test_polls(self):
        self.assertAlmostEqual(100 * note.finite_population_se(1000, 80_000_000, 0.5), 1.58, delta=0.005)
        self.assertAlmostEqual(100 * note.finite_population_se(1000, 10_000, 0.5), 1.50, delta=0.005)
        self.assertAlmostEqual(math.sqrt(9000 / 9999), 0.949, delta=0.0005)

    def test_planning(self):
        self.assertAlmostEqual(math.sqrt(0.2 * 0.8 / 1600), 0.01)
        self.assertAlmostEqual(math.sqrt(0.5 * 0.5 / 2500), 0.01)


if __name__ == "__main__":
    unittest.main()

"""Recalculate the numbers in the solutions of exercises/extensions."""

import contextlib
import io
import re
import unittest
from math import sqrt

from load import ROOT
from scipy import integrate, stats

FOLDER = ROOT / "exercises/extensions"
PHI = stats.norm.cdf
CODE = re.compile(r"```python\n(.*?)```\n\n```text\n(.*?)```", re.DOTALL)


class Case(unittest.TestCase):
    def near(self, value, printed, digits):
        """The value rounds to the printed number."""
        self.assertLessEqual(abs(value - printed), 0.5001 * 10**-digits, (value, printed))

    def run_code(self, name):
        blocks = CODE.findall((FOLDER / f"{name}.md").read_text())
        self.assertTrue(blocks)
        for code, printed in blocks:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                exec(code, {})  # noqa: S102
            self.assertEqual(out.getvalue(), printed)


class BayesianVsFrequentist(Case):
    def test_1_two_settings(self):
        good, bad = (stats.binom(5, p).pmf(2) for p in (0.1, 0.3))
        self.near(good, 0.0729, 4)
        self.near(bad, 0.3087, 4)
        self.near(0.8 * good, 0.0583, 4)
        self.near(0.2 * bad, 0.0617, 4)
        self.near(0.2 * bad / (0.2 * bad + 0.8 * good), 0.51, 2)
        self.near(bad / good, 4.2, 1)

    def test_2_cake(self):
        posterior = stats.beta(2 + 12, 8 + 18)
        self.assertAlmostEqual(posterior.mean(), 0.35)
        self.assertAlmostEqual(0.25 * 0.2 + 0.75 * 0.4, 0.35)
        self.near(posterior.ppf(0.025), 0.21, 2)
        self.near(posterior.ppf(0.975), 0.50, 2)

    def test_3_sentences(self):
        self.near(2 * PHI(1.96 / sqrt(2)) - 1, 0.83, 2)

    def test_4_rockets(self):
        self.near(integrate.quad(lambda p: 11 * p**11, 0, 1)[0], 0.92, 2)
        self.near(integrate.quad(lambda p: 11 * p**20, 0, 1)[0], 0.52, 2)
        self.near(11 / 21, 0.52, 2)
        self.near((11 / 12) ** 10, 0.42, 2)
        self.near(0.05 ** (1 / 10), 0.74, 2)

    def test_5_square(self):
        self.near(sqrt(0.5), 0.71, 2)

    def test_6_parcel(self):
        self.assertAlmostEqual((25 * 5 + 100 * 5.6) / 125, 5.48)
        self.near(1 / sqrt(125), 0.09, 2)
        self.near(5.48 - 1.96 / sqrt(125), 5.30, 2)
        self.near(5.48 + 1.96 / sqrt(125), 5.66, 2)
        self.near(0.6 / sqrt(0.2**2 + 0.1**2), 2.7, 1)

    def test_7_tosses(self):
        self.near(2 * stats.norm.sf((5100 - 5000) / 50), 0.046, 3)
        point = stats.binom(10_000, 0.5).pmf(5100)
        self.near(point, 0.00108, 5)
        self.near(integrate.quad(stats.beta(5101, 4901).pdf, 0.45, 0.57)[0], 1, 6)
        self.near(1 / 10_001, 0.00010, 5)
        self.near(point / (point + 1 / 10_001), 0.92, 2)
        half = 1.96 * sqrt(0.51 * 0.49 / 10_000)
        self.near(0.51 - half, 0.500, 3)
        self.near(0.51 + half, 0.520, 3)


if __name__ == "__main__":
    unittest.main()

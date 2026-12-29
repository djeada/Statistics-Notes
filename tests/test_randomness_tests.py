"""Recalculate the numbers quoted in the note on randomness tests."""

import math
import re
import unittest
from itertools import combinations, pairwise, permutations

import numpy as np
from load import ROOT, load
from scipy import signal, stats
from statsmodels.datasets import nile
from statsmodels.sandbox.stats.runs import runstest_1samp
from statsmodels.stats.diagnostic import acorr_ljungbox

NOTE = (ROOT / "notes/time_series/randomness_tests.md").read_text()
note = load("time_series/randomness_tests")
FLOW = nile.load_pandas().data.set_index("year")["volume"]
TEN = FLOW.loc[1894:1903].to_numpy()
STEP = (FLOW - FLOW.groupby(FLOW.index >= 1899).transform("mean")).to_numpy()


def turns(x):
    """Count by looking at each inner value and its neighbours."""
    inner = range(1, len(x) - 1)
    return sum(x[i] > max(x[i - 1], x[i + 1]) or x[i] < min(x[i - 1], x[i + 1]) for i in inner)


def stretches(signs):
    return 1 + sum(a != b for a, b in pairwise(signs))


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


class TenYears(Quoted):
    def test_data(self):
        self.assertIn(", ".join(f"{v:.0f}" for v in TEN), NOTE)
        self.assertEqual(math.factorial(10), 3628800)

    def test_small_orders(self):
        self.assertEqual(sum(turns(p) for p in permutations(range(3))), 4)
        self.assertEqual(sum(turns(p) == 2 for p in permutations(range(4))), 10)
        both = [p for p in permutations(range(5)) if turns(p[:3]) and turns(p[2:])]
        self.assertEqual(len(both), 54)
        self.assertAlmostEqual(10 / 24 - 4 / 9, -1 / 36)
        self.assertAlmostEqual(54 / 120 - 4 / 9, 1 / 180)

    def test_turning_points(self):
        for n in (4, 5, 7, 8):
            counts = np.array([turns(p) for p in permutations(range(n))])
            self.assertAlmostEqual(counts.mean(), 2 * (n - 2) / 3)
            self.assertAlmostEqual(counts.var(), (16 * n - 29) / 90)
            exact = np.bincount(counts, minlength=n - 1) / len(counts)
            np.testing.assert_allclose(note.turning_point_distribution(n), exact, atol=1e-12)
        self.assertEqual(turns(TEN), 6)
        self.quoted(16 / 3, "5.33")
        self.quoted(math.sqrt(131 / 90), "1.21")
        rng = np.random.default_rng(1)
        x = rng.random((100_000, 10))
        self.assertAlmostEqual(np.mean(note.turning_points(x) >= 6), 0.45, delta=0.006)
        self.assertEqual(round(100 * note.turning_point_distribution(10)[6:].sum()), 45)

    def test_runs(self):
        self.assertEqual(np.median(TEN), 985)
        self.assertEqual(stretches((TEN > 985).tolist()), 2)
        orders = [[i in chosen for i in range(10)] for chosen in combinations(range(10), 5)]
        counts = np.array([stretches(o) for o in orders])
        self.assertEqual((len(orders), np.sum(counts == 2)), (252, 2))
        self.quoted(2 / 252, "0.008")
        for a, b in ((5, 5), (3, 4), (2, 6)):
            n = a + b
            r = np.array([stretches([i in c for i in range(n)]) for c in combinations(range(n), a)])
            self.assertAlmostEqual(r.mean(), 1 + 2 * a * b / n)
            self.assertAlmostEqual(r.var(), 2 * a * b * (2 * a * b - n) / (n**2 * (n - 1)))
            exact = np.bincount(r, minlength=n + 1) / len(r)
            np.testing.assert_allclose(note.runs_distribution(a, b), exact, atol=1e-12)

    def test_trend(self):
        ranks = stats.rankdata(TEN)
        self.assertIn(", ".join(f"{r:.0f}" for r in ranks), NOTE)
        self.assertEqual(np.sum((ranks - np.arange(1, 11)) ** 2), 298)
        rho = stats.spearmanr(range(10), TEN)[0]
        self.quoted(-rho, "0.81")
        shuffled = np.array([np.dot(p, range(6)) for p in permutations(range(6))])
        self.assertAlmostEqual(((shuffled - shuffled.mean()) / (35 / 2)).var(), 1 / 5)
        rng = np.random.default_rng(8)
        order = np.argsort(rng.random((400_000, 10)), axis=1)
        r = 1 - 6 * np.sum((order - np.arange(10)) ** 2, axis=1) / 990
        self.assertAlmostEqual(100 * np.mean(np.abs(r) >= abs(rho) - 1e-9), 0.7, delta=0.05)


class LjungBox(Quoted):
    def test_variance_for_normal_noise(self):
        x = np.random.default_rng(2).normal(size=(200_000, 12))
        for h in (1, 4):
            r = np.sum(x[:, h:] * x[:, :-h], axis=1) / np.sum(x**2, axis=1)
            self.assertAlmostEqual(r.var(), (12 - h) / (12 * 14), delta=0.0006)

    def test_statistic(self):
        for m in (5, 10, 20):
            table = acorr_ljungbox(FLOW, lags=[m])
            self.assertAlmostEqual(note.ljung_box(FLOW.to_numpy(), m), table.lb_stat.iloc[0])


class HundredYears(Quoted):
    def test_expected(self):
        self.quoted(2 * 98 / 3, "65.3")
        self.quoted(math.sqrt(1571 / 90), "4.2")
        self.quoted(math.sqrt(5000 * 4900 / (10_000 * 99)), "5.0")
        self.quoted(1 / math.sqrt(99), "0.10")
        self.quoted(math.sqrt(20), "4.5")

    def test_nile(self):
        flow = FLOW.to_numpy()
        self.quoted(flow[:28].mean(), "1098")
        self.quoted(flow[28:].mean(), "850")
        self.assertEqual((turns(flow), turns(STEP)), (66, 66))
        z = (66 - 196 / 3) / math.sqrt(1571 / 90)
        self.quoted(2 * stats.norm.sf(z), "0.87")
        for x, count, p in ((flow, 30, "0.00002"), (STEP, 44, "0.16")):
            self.assertEqual(stretches((x > np.median(x)).tolist()), count)
            self.quoted(runstest_1samp(x, cutoff="median", correction=False)[1], p)
        for x, text, p in ((flow, "0.44", "0.00001"), (STEP, "0.03", "0.78")):
            rho = stats.spearmanr(range(100), x)[0]
            self.quoted(abs(rho), text)
            self.quoted(2 * stats.norm.sf(abs(rho) * math.sqrt(99)), p)
        for x, q, p in ((flow, "88.1", None), (STEP, "13.0", "0.23")):
            table = acorr_ljungbox(x, lags=[10]).iloc[0]
            self.quoted(table.lb_stat, q)
            if p:
                self.quoted(table.lb_pvalue, p)
            else:
                self.assertLess(table.lb_pvalue, 1e-5)
        d = flow - flow.mean()
        r = d[1:] @ d[:-1] / (d @ d)
        self.quoted(r, "0.50")
        self.quoted(100 * 102 * r**2 / 99, "25.6")


class Residuals(Quoted):
    def test_degrees_of_freedom(self):
        e = note.fitted_residuals()
        scatter = note.autocorrelations(e, 5).std(axis=0) * math.sqrt(198)
        for value, text in zip(scatter, ("0.31", "0.47", "0.85"), strict=False):
            self.quoted(value, text)
        self.quoted(scatter[2:].max(), "0.96")
        rows = re.findall(r"^\| (\d+) \| ([\d.]+)% \| ([\d.]+)% \|$", NOTE, re.MULTILINE)
        self.assertEqual(len(rows), 4)
        for m, plain, corrected in rows:
            q = note.ljung_box(e, int(m))
            for df, text in ((int(m), plain), (int(m) - 2, corrected)):
                share = 100 * np.mean(stats.chi2.sf(q, df) < 0.05)
                self.assertAlmostEqual(share, float(text), delta=0.051)
        squares = e**2 - np.mean(e**2, axis=1, keepdims=True)
        share = np.mean(stats.chi2.sf(note.ljung_box(squares, 10), 10) < 0.05)
        self.assertAlmostEqual(share, 0.05, delta=0.01)

    def test_with_other_software(self):
        # AR(2) series from a filter, fitted by numpy, tested by statsmodels.
        rng = np.random.default_rng(12)
        found = []
        for _ in range(600):
            x = signal.lfilter([1], [1, -0.5, 0.3], rng.normal(size=300))[100:]
            rows = np.column_stack([np.ones(198), x[1:-1], x[:-2]])
            e = x[2:] - rows @ np.linalg.lstsq(rows, x[2:], rcond=None)[0]
            found.append(
                [acorr_ljungbox(e, lags=[10], model_df=df).lb_pvalue.iloc[0] < 0.05 for df in (0, 2)]
            )
        plain, corrected = np.mean(found, axis=0)
        self.assertAlmostEqual(plain, 0.018, delta=0.02)
        self.assertAlmostEqual(corrected, 0.046, delta=0.03)


class Power(Quoted):
    def test_quoted_rates(self):
        kinds = note.scenarios()
        table = {name: np.round(100 * note.rejections(x).mean(axis=0)) for name, x in kinds.items()}
        turning, runs, trend, box5, box20, squares = range(6)
        ar = table["AR(1), φ = 0.3"]
        self.assertIn("58% of the cases, the runs test in 49%, the turning points in 27%", NOTE)
        self.assertEqual((ar[box5], ar[runs], ar[turning]), (58, 49, 27))
        self.assertIn("42% of the series", NOTE)
        lag12 = table["only lag 12, φ = 0.4"]
        self.assertTrue(lag12[box5] < 15 and lag12[box20] > 60)
        slope = table["slope, 1 σ in total"]
        self.assertIn("finds it in 80%, while no other test gets beyond 22%", NOTE)
        self.assertEqual((slope[trend], max(np.delete(slope, trend))), (80, 22))
        self.assertGreater(table["step of 1 σ in the middle"][trend], 95)
        self.assertIn("rejects in 18% of these series", NOTE)
        volatile = table["volatile periods"]
        self.assertEqual(volatile[box5], 18)
        self.assertGreater(volatile[squares], 60)
        noise = note.rejections(kinds["pure noise"])
        self.assertEqual(round(100 * noise.any(axis=1).mean()), 25)
        self.assertEqual(round(100 * (1 - 0.95**6)), 26)
        self.assertLess(np.abs(100 * noise.mean(axis=0) - 5).max(), 2.5)

    def test_second_simulation(self):
        rng = np.random.default_rng(99)
        x = signal.lfilter([1], [1, -0.3], rng.normal(size=(5000, 200)), axis=1)[:, 100:]
        rates = 100 * note.rejections(x).mean(axis=0)
        np.testing.assert_allclose(rates[[0, 1, 3]], [27, 49, 58], atol=2.5)


class Questions(Quoted):
    def test_signs(self):
        signs = "++--+--"
        self.assertEqual(stretches(signs), 4)
        self.quoted(1 + 24 / 7, "4.43")
        r = [stretches([i in c for i in range(7)]) for c in combinations(range(7), 3)]
        self.assertEqual((len(r), sum(v <= 4 for v in r), round(100 * 19 / 35)), (35, 19, 54))

    def test_degrees(self):
        self.quoted(stats.chi2.sf(17, 10), "0.074")
        self.quoted(stats.chi2.sf(17, 8), "0.030")

    def test_rounded(self):
        x = np.round(FLOW.to_numpy() / 100)
        self.assertEqual((turns(x), int(np.sum(np.diff(x) == 0))), (44, 23))
        self.quoted((44 - 196 / 3) / math.sqrt(1571 / 90), "-5.1")


if __name__ == "__main__":
    unittest.main()

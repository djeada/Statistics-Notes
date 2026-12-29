"""Recalculate the numbers quoted in the note on forecast evaluation."""

import math
import re
import unittest

import numpy as np
import statsmodels.api as sm
from load import ROOT, load
from scipy import stats

NOTE = (ROOT / "notes/time_series/forecast_evaluation.md").read_text()
note = load("time_series/forecast_evaluation")
YEARS = sm.datasets.elnino.load_pandas().data.drop(columns="YEAR").to_numpy(float)  # 61 years, 12 months
SEA = YEARS.ravel()
METHODS = ("climatology", "persistence", "last_year")


def slow_forecasts(origin):
    """Both forecasts and last year's values, written out with loops over years and months."""

    def usual(k):
        return np.mean([SEA[t] for t in range(origin) if t % 12 == k % 12])

    clim = np.array([usual(origin + h) for h in range(12)])
    surplus = SEA[origin - 1] - usual(origin - 1)
    return clim, clim + surplus, SEA[origin - 12 : origin]


ORIGINS = range(360, 721)
ERRORS = np.array([[SEA[o : o + 12] - f for f in slow_forecasts(o)] for o in ORIGINS])  # origin, method, step


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text.replace("−", "-")), delta=0.501 * 10.0**-digits)


class Year2010(Quoted):
    def test_table(self):
        clim, pers, _ = slow_forecasts(720)
        rows = re.findall(r"^\| [A-Z][a-z]+ \|((?: [−\d.]+ \|){5})$", NOTE, re.MULTILINE)
        self.assertEqual(len(rows), 12)
        for k, row in enumerate(rows):
            shown = [float(v) for v in row.replace("−", "-").split("|")[:5]]
            true = YEARS[60, k]
            for value, text in zip(
                (true, clim[k], true - clim[k], pers[k], true - pers[k]), shown, strict=True
            ):
                self.assertAlmostEqual(value, text, delta=0.00501)
        self.quoted((pers - clim)[0], "0.51")

    def test_measures(self):
        clim, pers = ERRORS[-1, 0], ERRORS[-1, 1]
        self.quoted(clim.mean(), "−0.30")
        self.quoted(np.abs(clim).mean(), "0.74")
        self.quoted(np.abs(pers).mean(), "0.85")
        self.quoted(math.sqrt((clim**2).mean()), "0.83")
        self.quoted(math.sqrt((pers**2).mean()), "1.12")
        closer = np.abs(pers) < np.abs(clim)
        self.assertTrue(closer[:6].all() and not closer[6:].any())


class Percent(Quoted):
    def test_units(self):
        actual = np.array([SEA[o : o + 12] for o in ORIGINS])
        e = ERRORS[:, 0]
        self.quoted(100 * np.abs(e / actual).mean(), "3.43")
        self.quoted(100 * np.abs(1.8 * e / (1.8 * actual + 32)).mean(), "1.97")
        self.quoted(100 * np.abs(e / (actual + 273.15)).mean(), "0.28")

    def test_low_forecasts(self):
        self.assertEqual((round(500 / 10), round(500 / 15)), (50, 33))
        for f, share in ((3, 100), (2, 56), (1, 44)):
            self.assertEqual(round(100 * np.mean([abs(y - f) / y for y in (1, 2, 6)])), share)
            self.assertIn(f"{share}%", NOTE)

    def test_scaled(self):
        q = np.abs(YEARS[1:30] - YEARS[:29]).mean()
        self.quoted(q, "1.17")
        for m, (size, scaled) in enumerate((("0.82", "0.70"), ("0.91", "0.77"), ("1.17", "1.00"))):
            self.quoted(np.abs(ERRORS[:, m]).mean(), size)
            self.quoted(np.abs(ERRORS[:, m]).mean() / q, scaled)


class Backtest(Quoted):
    def test_script(self):
        self.assertEqual(len(ORIGINS), 361)
        for m, name in enumerate(METHODS):
            np.testing.assert_allclose(
                note.backtest(SEA, getattr(note, name), 360, 12), ERRORS[:, m], atol=1e-10
            )

    def test_code_in_the_note(self):
        code = re.search(r"```python\n(def backtest.*?)```", NOTE, re.DOTALL).group(1)
        space = {"np": np}
        exec(code, space)  # noqa: S102
        for window in (None, 240):
            shown = space["backtest"](SEA, note.climatology, 360, 12, window)
            np.testing.assert_array_equal(shown, note.backtest(SEA, note.climatology, 360, 12, window))

    def test_horizons(self):
        clim, pers, last = np.abs(ERRORS).mean(axis=0)
        self.quoted(pers[0], "0.35")
        self.quoted(pers[11], "1.18")
        self.quoted(last[11], "1.18")
        self.assertGreater(clim[0], 2 * pers[0])
        self.assertTrue((pers[:4] < clim[:4]).all() and (pers[4:] > clim[4:]).all())
        self.assertLess(np.ptp(clim), 0.02)

    def test_windows(self):
        flow = sm.datasets.nile.load_pandas().data["volume"].to_numpy(float)

        def error(w):
            return math.sqrt(
                np.mean([(flow[t] - flow[max(0, t - w) : t].mean()) ** 2 for t in range(30, 100)])
            )

        for w, text in ((100, "178"), (30, "155"), (10, "144"), (5, "147")):
            self.quoted(error(w), text)
        self.assertEqual(min((5, 10, 15, 20, 30, 100), key=error), 10)
        sliding = np.abs(note.backtest(SEA, note.climatology, 360, 12, 240)).mean()
        self.assertGreater(sliding, np.abs(ERRORS[:, 0]).mean())

    def test_smoothing_leak(self):
        self.quoted(math.sqrt(5) / 3, "0.75")
        x = np.cumsum(np.random.default_rng(1).normal(size=200_001))
        smooth = (x[:-2] + x[1:-1] + x[2:]) / 3
        self.assertAlmostEqual(np.std(x[2:] - smooth), math.sqrt(5) / 3, delta=0.01)


class Coverage(Quoted):
    @classmethod
    def setUpClass(cls):
        early = np.array([[SEA[o : o + 12] - f for f in slow_forecasts(o)] for o in range(120, 349)])
        cls.half = stats.norm.ppf(0.9) * np.sqrt((early**2).mean(axis=0))

    def test_table(self):
        rows = re.findall(
            r"^\| (\d+) \| ([\d.]+), ([\d.]+)%, ([\d.]+) \| ([\d.]+), ([\d.]+)%, ([\d.]+) \|$",
            NOTE,
            re.MULTILINE,
        )
        self.assertEqual([int(r[0]) for r in rows], [1, 3, 6, 12])
        for row in rows:
            h = int(row[0]) - 1
            for m in (0, 1):
                e, w = ERRORS[:, m, h], self.half[m, h]
                score = np.mean([2 * w + (10 * (abs(v) - w) if abs(v) > w else 0) for v in e])
                found = (2 * w, 100 * np.mean(np.abs(e) <= w), score)
                for value, text in zip(found, row[1 + 3 * m : 4 + 3 * m], strict=True):
                    self.quoted(value, text)

    def test_months(self):
        inside = np.abs(ERRORS[:, 1, 0]) <= self.half[1, 0]
        month = np.array(ORIGINS) % 12
        share = [round(100 * inside[month == k].mean()) for k in range(12)]
        self.assertEqual((share[3], share[11]), (60, 90))
        others = [share[k] for k in (5, 6, 7, 8, 9, 10, 11, 0)]
        self.assertEqual((min(others), max(others)), (83, 90))
        self.assertEqual(round(196 * math.sqrt(0.8 * 0.2 / 30)), 14)


class Difference(Quoted):
    def setUp(self):
        self.d = np.abs(ERRORS[:, 0]) - np.abs(ERRORS[:, 1])

    def t_value(self, h, lags):
        fit = sm.OLS(self.d[:, h - 1], np.ones(361)).fit(
            cov_type="HAC", cov_kwds={"maxlags": lags, "use_correction": False}
        )
        return fit.tvalues[0]

    def test_three_months(self):
        self.quoted(self.d[:, 2].mean(), "0.122")
        self.quoted(np.abs(ERRORS[:, 1, 2]).mean(), "0.70")
        self.quoted(self.t_value(3, 0), "2.62")
        self.quoted(self.t_value(3, 12), "1.19")
        peaks = {1980 + (h + 2) // 12 for h in np.flatnonzero(self.d[:, 2] > 2)}
        self.assertTrue({1983, 1997} <= peaks <= {1982, 1983, 1997, 1998}, peaks)

    def test_other_horizons(self):
        t = [self.t_value(h, 12) for h in range(1, 13)]
        self.quoted(t[0], "3.83")
        self.assertTrue(all(abs(v) < 1.96 for v in t[2:6]))
        self.assertTrue(t[1] > 1.96 and all(v < -1.96 for v in t[6:]))

    def test_simulation(self):
        for h, plain, corrected in ((1, 5, 5), (3, 21, 6), (12, 54, 12)):
            found = [round(100 * v) for v in note.equal_forecasts(h)]
            self.assertEqual(found, [plain, corrected])
            self.assertIn(f"{plain}%", NOTE)


class Answers(Quoted):
    def test_answers(self):
        e = np.array([10, 12, 9, 0]) - np.array([9, 14, 9, 2])
        self.assertEqual(e.tolist(), [1, -2, 0, -2])
        self.assertEqual((e.mean(), np.abs(e).mean(), math.sqrt((e**2).mean())), (-0.75, 1.25, 1.5))
        factor = 1 + 2 * (0.8 + 0.6 + 0.4 + 0.2)
        self.assertAlmostEqual(factor, 5)
        self.assertEqual(round(361 / factor), 72)
        self.quoted(math.sqrt(5), "2.24")


if __name__ == "__main__":
    unittest.main()

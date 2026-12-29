"""Recalculate the numbers in notes/time_series/time_series.md."""

import unittest

import numpy as np
import pandas as pd
import statsmodels.api as sm
from load import load
from statsmodels.tsa.stattools import acf

note = load("time_series/time_series")
NILE = sm.datasets.nile.load_pandas().data.set_index("year")["volume"]
CO2 = sm.datasets.co2.load_pandas().data["co2"]


class Nile(unittest.TestCase):
    def test_summary(self):
        self.assertEqual(NILE.loc[1896:1901].tolist(), [1220, 1030, 1100, 774, 840, 874])
        self.assertEqual((len(NILE), NILE.index[0], NILE.index[-1]), (100, 1871, 1970))
        self.assertEqual(round(NILE.mean()), 919)
        self.assertEqual(round(NILE.std()), 169)
        self.assertAlmostEqual(NILE.std() / 10, 16.9, 1)
        self.assertEqual(round(NILE.loc[:1898].mean()), 1098)
        self.assertEqual(round(NILE.loc[1899:].mean()), 850)

    def test_neighbours(self):
        six = NILE.loc[1896:1901]
        self.assertEqual(six.diff().abs().dropna().tolist(), [190, 70, 326, 66, 34])
        self.assertEqual(round(six.diff().abs().mean()), 137)
        for x, pairs, quoted in ((six, 15, 211), (NILE, 4950, 192)):
            gaps = np.abs(np.subtract.outer(x.to_numpy(), x.to_numpy()))[np.triu_indices(len(x), 1)]
            self.assertEqual(len(gaps), pairs)
            self.assertEqual(round(gaps.mean()), quoted)
        self.assertEqual(round(NILE.diff().abs().mean()), 133)

    def test_autocorrelation(self):
        for x, quoted in ((NILE, 0.50), (NILE.loc[:1898], 0.12), (NILE.loc[1899:], 0.18)):
            self.assertAlmostEqual(acf(x, nlags=1)[1], quoted, 2)

    def test_shuffles(self):
        chance = note.shuffled_lag_one(NILE.to_numpy())
        low, high = np.quantile(chance, [0.025, 0.975])
        self.assertAlmostEqual(low, -0.20, 2)
        self.assertAlmostEqual(high, 0.18, 2)
        self.assertAlmostEqual(chance.max(), 0.40, 2)
        self.assertEqual((1 + (chance >= acf(NILE, nlags=1)[1]).sum()) / (1 + len(chance)), 1e-4)
        # exact mean of the lag-1 coefficient over all orders is -1/n
        self.assertAlmostEqual(chance.mean(), -0.01, 2)

    def test_forecasts(self):
        later = NILE.loc[1881:]
        for guess, quoted in (
            (NILE.shift(1), 160),
            (NILE.expanding().mean().shift(1), 173),
            (NILE.rolling(10).mean().shift(1), 150),
        ):
            error = np.sqrt(((later - guess.loc[1881:]) ** 2).mean())
            self.assertLess(abs(error - quoted), 0.51)


class OtherSeries(unittest.TestCase):
    def test_co2_record(self):
        months = CO2.resample("MS").mean()
        self.assertEqual((months.notna().sum(), months.isna().sum()), (521, 5))
        self.assertGreater(CO2.isna().sum(), 5)
        self.assertEqual((round(months.min()), round(months.max())), (313, 374))

    def test_sunspots(self):
        x = sm.datasets.sunspots.load_pandas().data.set_index("YEAR")["SUNACTIVITY"]
        peaks = x[x == x.rolling(5, center=True).max()].index
        gaps = np.diff(peaks)
        self.assertEqual((gaps.min(), gaps.max(), round(gaps.mean())), (7, 17, 11))
        self.assertEqual(list(peaks), note.sunspot_maxima())

    def test_unemployment(self):
        rate = sm.datasets.macrodata.load_pandas().data["unemp"]
        self.assertEqual((rate.min(), rate.max()), (3.4, 10.7))


class Splits(unittest.TestCase):
    """Repeat the experiment with pandas tables instead of index arithmetic."""

    def setUp(self):
        self.known = CO2.resample("MS").mean().dropna()

    def nearest(self, train, dates):
        months = train.index.year * 12 + train.index.month
        out = []
        for d in dates:
            gap = pd.Series(np.abs(months - (d.year * 12 + d.month)), index=train.index)
            out.append(train[gap.sort_values(kind="stable").index[:2]].mean())
        return np.array(out)

    def test_random_months(self):
        rng = np.random.default_rng(99)  # other random choices than in the script
        errors = []
        for _ in range(60):
            hidden = np.sort(rng.choice(521, 60, replace=False))
            train, test = self.known.drop(self.known.index[hidden]), self.known.iloc[hidden]
            errors.append(np.sqrt(np.mean((self.nearest(train, test.index) - test) ** 2)))
        self.assertAlmostEqual(np.mean(errors), 0.77, delta=0.05)

    def test_last_months(self):
        train, test = self.known.iloc[:-60], self.known.iloc[-60:]
        self.assertEqual(str(test.index[0].date()), "1997-01-01")
        flat = np.sqrt(np.mean((self.nearest(train, test.index) - test) ** 2))
        self.assertAlmostEqual(flat, 6.91, 2)
        self.assertEqual(round(flat / 0.77), 9)
        rise = (train.loc["1996"].mean() - train.loc["1986"].mean()) / 10
        self.assertAlmostEqual(rise, 1.55, 2)
        guess = [train[d.replace(year=1996)] + (d.year - 1996) * rise for d in test.index]
        self.assertAlmostEqual(np.sqrt(np.mean((guess - test) ** 2)), 0.82, 2)

    def test_random_split_of_the_script(self):
        t, x, _ = note.co2_months()
        rng = np.random.default_rng(8)
        errors = []
        for _ in range(200):
            hidden, guess = note.random_split(t, x, rng)
            errors.append(np.sqrt(np.mean((guess - x[hidden]) ** 2)))
        self.assertAlmostEqual(np.mean(errors), 0.77, 2)


class Aliasing(unittest.TestCase):
    def test_sampling(self):
        self.assertEqual({12 * k % 12 for k in range(50)}, {0})
        seen = [13 * k % 12 for k in range(13)]
        self.assertEqual(seen, [*range(12), 0])
        self.assertEqual(12 * 13 / 12, 13)


if __name__ == "__main__":
    unittest.main()

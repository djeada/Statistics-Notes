"""Recalculate the numbers quoted in notes/time_series/frequency_domain_analysis.md."""

import contextlib
import io
import math
import re
import unittest
from fractions import Fraction as F

import numpy as np
import statsmodels.api as sm
from load import ROOT, load
from scipy import integrate, optimize, signal, stats

NOTE = (ROOT / "notes/time_series/frequency_domain_analysis.md").read_text()
note = load("time_series/frequency_domain_analysis")
SALES = [int(v) for v in re.search(r"```text\n([\d ]+)\n```", NOTE).group(1).split()]
SPOTS = sm.datasets.sunspots.load_pandas().data


class Note(unittest.TestCase):
    def says(self, phrase, *values):
        """The recalculated values, formatted into the phrase, stand in the note."""
        text = phrase.format(*values)
        self.assertTrue(text in NOTE, f"not in the note: {text}")


class Sales(Note):
    def test_yearly_wave(self):
        self.assertEqual(SALES, list(note.SALES))
        z = [v - 5 for v in SALES]
        self.assertEqual(sum(z), 0)
        self.says("deviations are ${}$", ",".join(map(str, z)))
        cosine, sine = [1, 0, -1, 0] * 2, [0, 1, 0, -1] * 2
        a = F(2, 8) * sum(u * v for u, v in zip(z, cosine, strict=True))
        b = F(2, 8) * sum(u * v for u, v in zip(z, sine, strict=True))
        self.says("(0-1+2+2)={:.2f},", float(a))
        self.says("(4+3+3+5)={:.2f} .", float(b))
        self.says("3.75^2)={:.1f}$", float(4 * (a * a + b * b)))
        self.assertEqual(sum(v * v for v in z), 68)
        self.says("explains {:.0f}% of all variation", 100 * float(4 * (a * a + b * b)) / 68)
        self.says("$(3^2+15^2)/8={}$", (9 + 225) / 8)

    def test_parts_by_regression(self):
        t, parts = np.arange(8), []
        for k in range(1, 5):
            rows = [np.ones(8), np.cos(2 * np.pi * k * t / 8)]
            rows += [np.sin(2 * np.pi * k * t / 8)] if k < 4 else []
            parts.append(sm.OLS(SALES, np.column_stack(rows)).fit().ess)
            self.assertAlmostEqual(note.wave(np.array(SALES), k)[2], parts[-1])
        self.says("{:.1f}, {:.1f}, {:.1f} and {:.1f}]", *parts)
        self.assertAlmostEqual(sum(parts), 68)

    def test_way_over_the_lags(self):
        z = np.array(SALES) - 5
        products = [int(z[h:] @ z[: 8 - h]) for h in (0, 2, 4, 6)]
        self.assertEqual(products, [68, -38, 25, -20])
        self.assertEqual((68 + 2 * (38 + 25 + 20)) / 8, 29.25)
        for k in (1, 3):
            total = sum(
                (2 if h else 1) * (z[h:] @ z[: 8 - h]) * math.cos(2 * math.pi * k * h / 8) for h in range(8)
            )
            self.assertAlmostEqual(total / 8, note.periodogram(np.array(SALES))[1][k - 1])


class Sun(Note):
    def setUp(self):
        self.x = SPOTS.SUNACTIVITY.to_numpy()
        f, density = signal.periodogram(self.x, detrend="constant")
        self.f, self.power = f[1:], density[1:] / 2  # scipy counts both signs of f together

    def test_peaks(self):
        self.assertEqual(
            (len(self.x), SPOTS.YEAR.min(), SPOTS.YEAR.max(), len(self.f)), (309, 1700, 2008, 154)
        )
        np.testing.assert_allclose(note.periodogram(self.x)[1], self.power)
        order = np.argsort(self.power)[::-1] + 1
        self.assertEqual(order[:2].tolist(), [28, 31])
        self.says(
            "$309/28={:.1f}$ years. This one wave explains {:.0f}%",
            309 / 28,
            100 * self.power[27] / self.power.sum(),
        )
        self.says("$309/31={:.1f}$ years and one at {:.0f} years", 309 / 31, 309 / 3)
        band = (1 / self.f >= 9) & (1 / self.f <= 12.5)
        self.says("together explain {:.0f}%", 100 * self.power[band].sum() / self.power.sum())
        self.says("The 11-year peak has {:.0f} times", self.power[27] / self.power.mean())
        self.says("103 years has {:.0f} times", self.power[2] / self.power.mean())

    def test_maxima(self):
        peaks, _ = signal.find_peaks(np.convolve(self.x, np.ones(3) / 3, "same"), distance=6)
        years = SPOTS.YEAR.to_numpy(int)[peaks]
        gaps = np.diff(years)
        self.says("the {} maxima that we can pick out from {} to {}", len(years), years[0], years[-1])
        self.says(
            "on average {:.1f} years, but the single distances vary from {} to {}",
            gaps.mean(),
            gaps.min(),
            gaps.max(),
        )

    def test_autoregression(self):
        params = sm.tsa.ARIMA(self.x, order=(2, 0, 0)).fit().params
        self.says("$\\hat\\phi_1={:.2f}$ and $\\hat\\phi_2={:.2f}$", params[1], params[2])
        f = np.linspace(0.05, 0.2, 20_001)
        _, response = signal.freqz([1], [1, -params[1], -params[2]], worN=2 * np.pi * f)
        np.testing.assert_allclose(note.ar2_spectrum(f, *params[1:]), params[3] * np.abs(response) ** 2)
        self.says("period of {:.1f} years. It is drawn", 1 / f[np.argmax(np.abs(response))])

    def test_wave_is_no_forecast(self):
        t = np.arange(309)

        def rest(period, last=100):
            rows = np.column_stack(
                [np.ones(last), *(g(2 * np.pi * t[:last] / period) for g in (np.cos, np.sin))]
            )
            return sm.OLS(self.x[:last], rows).fit()

        period = optimize.minimize_scalar(lambda p: rest(p).ssr, bounds=(10, 11), method="bounded").x
        self.says("period of {:.1f} years and explains {:.0f}%", period, 100 * rest(period).rsquared)
        self.assertGreater(
            rest(period).rsquared, max(rest(p).rsquared for p in np.linspace(5, 40, 400)) - 1e-3
        )
        rows = np.column_stack([np.ones(50), *(g(2 * np.pi * t[100:150] / period) for g in (np.cos, np.sin))])
        self.says("correlation of ${:.2f}$", np.corrcoef(rows @ rest(period).params, self.x[100:150])[0, 1])


class Noise(Note):
    def test_scatter_does_not_shrink(self):
        rng = np.random.default_rng(3)
        for n in (100, 1600):
            _, power = signal.periodogram(rng.normal(size=(400, n)), axis=1)
            inside = power[:, 1 : n // 2] / 2
            self.assertAlmostEqual(inside.mean(), 1, delta=0.03)
            self.assertAlmostEqual(inside.std(), 1, delta=0.03)
        self.assertEqual((100 // 2, 1600 // 2), (50, 800))

    def test_largest(self):
        harmonic = sum(1 / k for k in range(1, 155))
        self.says("on average {:.1f} times", note.largest_ordinate(154))
        self.says("\\frac1{{154}}={:.1f}$", harmonic)

    def test_limits(self):
        low, high = 14 / stats.chi2(14).isf([0.025, 0.975])
        self.says("are {:.2f} and {:.2f} times the estimate", low, high)
        self.assertAlmostEqual(stats.chi2(14).std() / 14, 1 / math.sqrt(7))


class Theory(Note):
    def test_area_is_the_variance(self):
        phi1, phi2, s2 = 1.39, -0.69, 2.0
        area = integrate.quad(lambda f: note.ar2_spectrum(f, phi1, phi2, s2), -0.5, 0.5, limit=200)[0]
        gamma = sm.tsa.ArmaProcess([1, -phi1, -phi2], [1]).acovf(400) * s2
        self.assertAlmostEqual(area, gamma[0], places=5)
        f = 0.09
        series = gamma[0] + 2 * sum(gamma[h] * math.cos(2 * math.pi * f * h) for h in range(1, 400))
        self.assertAlmostEqual(series, note.ar2_spectrum(f, phi1, phi2, s2), places=5)

    def test_differences(self):
        gain = [abs(1 - np.exp(-2j * np.pi / p)) ** 2 for p in (100, 11, 2)]
        self.says("It is {:.3f} for a period of 100 years, {:.2f} for 11 years and {:.0f} for 2 years", *gain)
        self.assertAlmostEqual(gain[2] / gain[0], 1000, delta=20)
        self.says("3 at three years, but only {:.2f} at ten years", 4 * math.sin(math.pi / 10) ** 2)
        self.assertAlmostEqual(4 * math.sin(math.pi / 3) ** 2, 3)


class Leakage(Note):
    def test_bars(self):
        t = np.arange(100)
        whole = signal.periodogram(np.sin(0.2 * np.pi * t))[1][1:] / 2
        half = np.sin(0.21 * np.pi * t)
        bars = signal.periodogram(half)[1][1:] / 2
        self.assertAlmostEqual(whole[9], 25)
        self.assertLess(np.delete(whole, 9).max(), 1e-9)
        self.says("reach {:.1f} and {:.1f} instead of 25", bars[9], bars[10])
        far = np.abs(np.arange(1, 51) - 10.5) > 3
        share = bars[far].sum() / bars.sum()
        self.assertEqual(round(100 * share), 6)
        taper = signal.windows.hann(102)[1:-1]
        self.says("falls from 6% to {:.2f}%", 100 * note.leaked(half, taper))
        z = (half - half.mean()) * taper
        tapered = np.array([abs(sum(z * np.exp(-2j * np.pi * k * t / 100))) ** 2 for k in range(1, 51)])
        self.assertAlmostEqual(tapered[far].sum() / tapered.sum(), note.leaked(half, taper))


class Aliases(Note):
    def test_tide(self):
        cycles = 24 / 12.42
        self.says("$24/12.42={:.3f}$ cycles", cycles)
        self.says(
            "$2-1.932={:.3f}$ cycles per day, a slow wave with a period of {:.1f} days",
            2 - cycles,
            1 / (2 - cycles),
        )
        noon = np.arange(17)
        np.testing.assert_allclose(np.cos(2 * np.pi * cycles * noon), np.cos(2 * np.pi * (2 - cycles) * noon))

    def test_heating(self):
        hours = np.arange(200)
        f, power = signal.periodogram(np.cos(2 * np.pi * hours * 60 / 50))
        self.assertAlmostEqual(1 / f[np.argmax(power)], 5)


class Questions(Note):
    def test_season(self):
        self.assertEqual((480 / 12, 480 / 80, 480 / 120), (40, 6, 4))

    def test_longer_record(self):
        t = np.arange(32)
        x = 0.75 * np.cos(np.pi * t / 2) + 3.75 * np.sin(np.pi * t / 2)
        self.says("from 29.25 to {:.0f}", note.periodogram(x)[1].max())

    def test_coherence_of_one_pair(self):
        rng = np.random.default_rng(1)
        a, b = np.fft.rfft(rng.normal(size=(2, 64)))[:, 1:-1]
        np.testing.assert_allclose(np.abs(a * b.conj()) ** 2 / (np.abs(a) ** 2 * np.abs(b) ** 2), 1)


class Code(unittest.TestCase):
    def test_snippets(self):
        pairs = re.findall(r"```python\n(.*?)```\n\n```text\n(.*?)```", NOTE, re.DOTALL)
        self.assertEqual(len(pairs), NOTE.count("```python"))
        for code, printed in pairs:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                exec(code, {})  # noqa: S102
            self.assertEqual(out.getvalue(), printed)


if __name__ == "__main__":
    unittest.main()

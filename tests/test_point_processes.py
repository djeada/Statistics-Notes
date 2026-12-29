"""Recalculate the numbers quoted in the note on point processes."""

import unittest
from itertools import combinations
from math import comb, exp, pi, sqrt

import numpy as np
from load import ROOT, load
from scipy import integrate, optimize, stats

NOTE = (ROOT / "notes/spatial_statistics/point_processes.md").read_text()
note = load("spatial_statistics/point_processes")
MAPS = note.patterns()


def slow_k(points, r, side, corrected=True):
    """Ripley's K by a plain double loop over ordered pairs."""
    n, total = len(points), 0.0
    for i in range(n):
        for j in range(n):
            dx, dy = np.abs(points[i] - points[j])
            if i != j and dx**2 + dy**2 <= r**2:
                total += side**2 / ((side - dx) * (side - dy)) if corrected else 1
    return side**2 / (n * (n - 1)) * total


def slow_nearest(points):
    return [min(np.hypot(*(p - q)) for j, q in enumerate(points) if j != i) for i, p in enumerate(points)]


class Quoted(unittest.TestCase):
    def quoted(self, value, text, where=None):
        """The note contains the sentence, and the value rounds to the number in it."""
        self.assertIn(where or text, NOTE)
        self.assertIn(text, where or text)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(value, float(text), delta=0.501 * 10.0**-digits)


class Chance(Quoted):
    def test_maps(self):
        for points in MAPS.values():
            self.assertEqual(points.shape, (90, 2))
            self.assertTrue(np.all((points >= 0) & (points <= 100)))
        self.assertGreater(min(slow_nearest(MAPS["spaced"])), 6)
        self.quoted(90 / 100**2, "0.009")

    def test_squares(self):
        counts = {}
        for x, y in MAPS["clustered"]:
            key = (int(x // 10), int(y // 10))
            counts[key] = counts.get(key, 0) + 1
        full = list(counts.values()) + [0] * (100 - len(counts))
        observed = [sum(c == k for c in full) for k in range(4)]
        observed.append(100 - sum(observed))
        expected = [100 * exp(-0.9) * 0.9**k / f for k, f in enumerate([1, 1, 2, 6])]
        expected.append(100 - sum(expected))
        self.assertIn("| Plot 2 | " + " | ".join(map(str, observed)) + " |", NOTE)
        self.assertIn("| " + " | ".join(f"{e:.1f}" for e in expected) + " |", NOTE)
        self.quoted(exp(-0.9), "0.41", "e^{-0.9}=0.41")
        self.quoted(np.var(full, ddof=1), "1.57", "The variance of the counts is 1.57")

    def test_nearest(self):
        rate = 0.009
        mean = integrate.quad(lambda r: exp(-rate * pi * r**2), 0, np.inf)[0]
        self.quoted(mean, "5.27", "=5.27$ m")
        self.quoted(1 - stats.poisson.pmf(0, rate * pi * 9), "0.225")
        self.assertAlmostEqual(90 * 0.2247, 20, delta=0.5)
        d = slow_nearest(MAPS["clustered"])
        self.assertEqual(sum(x <= 3 for x in d), 37)
        self.assertIn("In plot 2 there are 37 instead of 20", NOTE)
        self.quoted(np.mean(d), "4.42", "The mean distance in plot 2 is 4.42 m")

    def test_nearest_in_simulated_plots(self):
        rng = np.random.default_rng(77)
        mean = np.array([note.nearest(rng.uniform(0, 100, (90, 2))).mean() for _ in range(4000)])
        self.assertAlmostEqual(mean.mean(), 5.52, delta=0.02)
        self.assertAlmostEqual(mean.std(), 0.33, delta=0.015)
        self.assertLess(np.mean(mean <= 4.42), 0.003)
        again = np.random.default_rng(2)
        smaller = sum(note.nearest(note.uniform(again)).mean() <= 4.419 for _ in range(9999))
        self.assertEqual(smaller, 6)
        self.assertIn("only 6 of them had one as small as plot 2", NOTE)


class RipleyK(Quoted):
    def test_five_trees(self):
        near = {
            (i + 1, j + 1): np.hypot(*(note.FIVE[i] - note.FIVE[j])) for i, j in combinations(range(5), 2)
        }
        near = {pair: h for pair, h in near.items() if h <= 4}
        self.assertEqual(set(near), {(1, 3), (2, 3), (2, 4), (3, 5)})
        for (i, j), text in zip(sorted(near), ["3.86", "3.55", "3.96", "3.71"]):
            self.quoted(near[i, j], text, f"{i} and {j} with {text} m")
            dx, dy = np.abs(note.FIVE[i - 1] - note.FIVE[j - 1])
            weight = {(1, 3): "1.82", (2, 3): "1.78", (2, 4): "1.81", (3, 5): "1.80"}[i, j]
            self.quoted(100 / ((10 - dx) * (10 - dy)), weight)
        self.quoted(6.4 * 8.6, "55.04")
        self.assertAlmostEqual(slow_k(note.FIVE, 4, 10, False), 40)
        self.quoted(slow_k(note.FIVE, 4, 10), "72.1")
        self.assertAlmostEqual(slow_k(note.FIVE, 4, 10), 5 * 2 * (1.82 + 1.78 + 1.81 + 1.80), delta=0.1)
        self.quoted(16 * pi, "50.3")
        self.assertEqual(slow_k(note.FIVE, 3.5, 10), 0)

    def test_code_in_the_note(self):
        code = NOTE.partition("```python\n")[2].partition("```")[0]
        printed = []
        exec(code, {"print": lambda *x: printed.extend(x)})  # noqa: S102
        self.assertIn(f"# {printed[0]:.1f} {printed[1]:.2f}", code)

    def test_translation_correction_is_unbiased(self):
        rng = np.random.default_rng(12)
        k = np.array([note.ripley_k(rng.uniform(0, 10, (5, 2)), [4.0], 10)[0] for _ in range(20_000)])
        self.assertLess(abs(k.mean() - 16 * pi), 4 * k.std() / sqrt(20_000))

    def test_large_plots(self):
        for points in MAPS.values():
            for r in (5, 10, 20):
                quick = note.excess(points, np.array([float(r)]))[0]
                self.assertAlmostEqual(quick, sqrt(slow_k(points, r, 100) / pi) - r)
        top = note.excess(MAPS["clustered"])
        self.quoted(top.max(), "3.5", "Plot 2 deviates by up to 3.5 m")
        self.assertAlmostEqual(note.RADII[top.argmax()], 10, delta=1)

    def test_seed_trees(self):
        # Integrate the pair density of siblings, a normal difference with variance 2 sigma^2 = 32 per direction.
        def g(r):
            return 1 + stats.multivariate_normal([0, 0], 32 * np.eye(2)).pdf([r, 0]) / 0.003

        self.quoted(g(10), "1.35", "it is 1.35 at 10 m and 1.003 at 20 m")
        self.quoted(g(20), "1.003")
        k = integrate.quad(lambda r: 2 * pi * r * g(r), 0, 20)[0]
        self.quoted(k, "1589", "$K$ is 1589 instead of 1257")
        self.quoted(400 * pi, "1257")
        self.assertAlmostEqual(k, note.thomas_k(20.0), places=4)
        # The generator agrees with the formula and with the intensity 0.003 * 3.3.
        plots = [note.clustered(seed) for seed in range(100, 400)]
        n = np.array([len(p) for p in plots])
        self.assertAlmostEqual(n.mean(), 99, delta=4 * n.std() / sqrt(300))
        pairs = np.array([note.ripley_k(p, [10.0], 100)[0] * len(p) * (len(p) - 1) for p in plots])
        expected = note.thomas_k(10.0) * 99**2
        self.assertAlmostEqual(pairs.mean(), expected, delta=4 * pairs.std() / sqrt(300))


class Bands(Quoted):
    @classmethod
    def setUpClass(cls):
        cls.chance = note.simulate(note.uniform)
        cls.fresh = note.simulate(note.uniform, repeats=2000, seed=321)

    def test_pointwise_and_global(self):
        low, high = np.quantile(self.chance, [0.025, 0.975], axis=0)
        self.assertEqual(len(note.RADII), 50)
        leaves = np.mean(np.any((self.fresh < low) | (self.fresh > high), axis=1))
        self.assertAlmostEqual(leaves, 0.44, delta=0.04)
        self.assertIn("44% left the gray area somewhere", NOTE)
        half = note.global_band(self.chance)[0]
        self.quoted(half, "1.66", "They lie 1.66 m above and below")
        inside = np.mean(np.abs(self.fresh - self.chance.mean(axis=0)).max(axis=1) <= half)
        self.assertAlmostEqual(inside, 0.95, delta=0.02)

    def test_p_values(self):
        for name, low, high in [("clustered", 0, 0.001), ("spaced", 0, 0.001), ("random", 0.5, 1)]:
            p = note.global_p(note.excess(MAPS[name]), self.chance)
            self.assertTrue(low <= p <= high)

    def test_gradient(self):
        for name, slope, p in [("clustered", None, 0.001), ("graded", 3.45, 0.14)]:
            x = MAPS[name][:, 0] / 100

            def loss(q, x=x):
                area = exp(q[0]) * integrate.quad(lambda u: exp(-q[1] * u), 0, 1)[0]
                return area - np.sum(q[0] - q[1] * x)

            best = optimize.minimize(
                loss, [4.5, 0.5], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-9}
            ).x
            self.assertAlmostEqual(best[1], note.fit_slope(MAPS[name]), places=3)
            if slope:
                self.quoted(best[1], "3.45", "the maximum lies at $b=3.45$")
            curve = note.excess(MAPS[name])
            sims = note.simulate(lambda rng, b=best[1]: note.graded(rng, slope=b))
            self.assertAlmostEqual(note.global_p(curve, sims), p, delta=0.005)
            self.assertLessEqual(note.global_p(curve, self.chance), 0.001)

    def test_graded_generator(self):
        x = note.graded(np.random.default_rng(1), n=20_000)[:, 0] / 100
        self.assertGreater(stats.kstest(x, lambda u: np.expm1(-2.5 * u) / np.expm1(-2.5)).pvalue, 0.001)


class Answers(Quoted):
    def test_nearest(self):
        self.quoted(1 - exp(-0.1 * pi * 2.25), "0.51", "=1-e^{-0.707}=0.51")
        self.quoted(0.1 * pi * 2.25, "0.707")
        self.quoted(0.5 / sqrt(0.1), "1.58")
        self.quoted(0.5 / sqrt(0.4), "0.79")

    def test_mixture(self):
        k = np.arange(100)
        p = (stats.poisson.pmf(k, 2) + stats.poisson.pmf(k, 10)) / 2
        self.assertAlmostEqual(k @ p, 6)
        self.assertAlmostEqual(k**2 @ p - 36, 22)

    def test_oaks(self):
        ways = [set(w) for w in combinations(range(4), 2)]
        self.assertEqual(len(ways), comb(4, 2))
        self.assertEqual(sum(w in ({0, 1}, {2, 3}) for w in ways), 2)


if __name__ == "__main__":
    unittest.main()

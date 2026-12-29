"""Recalculate the numbers in the solutions of exercises/probability."""

import unittest
from fractions import Fraction as F
from itertools import permutations, product
from math import comb, log, pi, prod, sqrt

import numpy as np
from scipy import integrate, optimize, stats

PAIRS = list(product(range(1, 7), repeat=2))
CARDS = list(product(range(2, 15), "SHDC"))  # 11, 12, 13 are the face cards


def share(event, outcomes):
    outcomes = list(outcomes)
    return F(sum(map(bool, map(event, outcomes))), len(outcomes))


def posterior(prior, if_true, if_false):
    return prior * if_true / (prior * if_true + (1 - prior) * if_false)


class IntroductionToProbability(unittest.TestCase):
    def test_1_bets(self):
        self.assertEqual(share(lambda p: sum(p) == 8, PAIRS), F(5, 36))
        self.assertEqual(share(lambda p: sum(p) >= 10, PAIRS), F(6, 36))
        self.assertEqual(share(lambda p: p[0] == p[1], PAIRS), F(6, 36))
        self.assertAlmostEqual(5 / 36, 0.139, 3)
        self.assertAlmostEqual(6 * 5 / 36, 0.83, 2)

    def test_2_card(self):
        good = share(lambda c: c[1] != "H" and c[0] not in (11, 12, 13), CARDS)
        self.assertEqual(good, F(15, 26))
        self.assertAlmostEqual(float(good), 0.577, 3)

    def test_3_loaded_die(self):
        die = dict(zip(range(1, 7), [F(1, 10)] * 2 + [F(1, 5)] * 4, strict=True))
        self.assertEqual(sum(die.values()), 1)
        self.assertEqual(die[2] + die[4] + die[6], F(1, 2))
        self.assertEqual(die[5] + die[6], F("0.4"))
        self.assertEqual(sum(k * p for k, p in die.items()), F("3.9"))

    def test_4_heads(self):
        self.assertEqual(share(lambda t: "H" in t, product("HT", repeat=2)), F(3, 4))

    def test_5_keys(self):
        codes = [set(c) for c in product("0123456789", repeat=4)]
        counts = [sum(c == set(keys) for c in codes) for keys in ("258", "2589", "25")]
        self.assertEqual(counts, [36, 24, 14])

    def test_6_larger_die(self):
        larger = [max(p) for p in PAIRS]
        self.assertEqual([larger.count(k) for k in range(1, 7)], [1, 3, 5, 7, 9, 11])
        self.assertEqual((sum(larger), sum(map(min, PAIRS))), (161, 91))
        self.assertAlmostEqual(161 / 36, 4.47, 2)
        self.assertAlmostEqual(91 / 36, 2.53, 2)

    def test_7_forecaster(self):
        self.assertEqual((22 / 40, 12 / 60, 0.7 * 40), (0.55, 0.2, 28))
        self.assertAlmostEqual(sum(comb(40, k) * 0.7**k * 0.3 ** (40 - k) for k in range(23)), 0.03, 2)
        self.assertEqual((22 + 12) / 100, 0.34)


class AxiomsOfProbability(unittest.TestCase):
    def test_1_models(self):
        numbers = [F("0.5"), F("0.3"), F("0.3")]
        self.assertEqual(sum(numbers), F("1.1"))
        self.assertEqual([x / F("1.1") for x in numbers], [F(5, 11), F(3, 11), F(3, 11)])
        self.assertAlmostEqual(0.7 - 0.1 + 0.4, 1)

    def test_2_animals(self):
        homes = [(1, 1)] * 2 + [(1, 0)] * 3 + [(0, 1)] * 2 + [(0, 0)] * 3  # (dog, cat)
        self.assertEqual(share(lambda h: h[0], homes), F("0.5"))
        self.assertEqual(share(lambda h: h[1], homes), F("0.4"))
        self.assertEqual(share(all, homes), F("0.2"))
        self.assertEqual(share(any, homes), F("0.7"))
        self.assertEqual(share(lambda h: sum(h) == 1, homes), F("0.5"))
        self.assertEqual(share(lambda h: h == (1, 0), homes), F("0.3"))

    def test_3_canteen(self):
        # Solve for the eight disjoint groups from the eight given counts.
        groups = list(product((0, 1), repeat=3))
        given = {(0, 0, 0): 100, (1, 0, 0): 50, (0, 1, 0): 40, (0, 0, 1): 30}
        given |= {(1, 1, 0): 20, (1, 0, 1): 10, (0, 1, 1): 15, (1, 1, 1): 5}
        rows = [[all(g >= w for g, w in zip(group, want, strict=True)) for group in groups] for want in given]
        sizes = np.linalg.solve(np.array(rows, float), list(given.values())).round(9)
        size = dict(zip(groups, sizes, strict=True))
        self.assertEqual(size[0, 0, 0], 20)
        self.assertEqual([size[1, 0, 0], size[0, 1, 0], size[0, 0, 1]], [25, 10, 10])

    def test_4_names(self):
        own = [sum(i == x for i, x in enumerate(p)) for p in permutations(range(5))]
        self.assertEqual((own.count(0), own.count(1), len(own)), (44, 45, 120))
        self.assertAlmostEqual(44 / 120, 0.367, 3)
        self.assertAlmostEqual(120 / 44, 2.73, 2)
        self.assertEqual(45 / 120, 0.375)
        self.assertEqual(sum(all(i != x for i, x in enumerate(p)) for p in permutations(range(4))), 9)

    def test_5_alarms(self):
        # Largest and smallest disagreement of A and C over all joint distributions.
        states = list(product((0, 1), repeat=3))
        ab, bc, ac = (np.array([s[i] != s[j] for s in states], float) for i, j in ((0, 1), (1, 2), (0, 2)))
        for sign, expected in ((-1, 0.07), (1, 0.01)):
            found = optimize.linprog(sign * ac, A_eq=[ab, bc, np.ones(8)], b_eq=[0.04, 0.03, 1])
            self.assertAlmostEqual(sign * found.fun, expected)

    def test_6_bookmakers(self):
        first, second = np.array([2.5, 3.4, 3.1]), np.array([2.3, 3.7, 3.3])
        np.testing.assert_allclose(1 / first, [0.400, 0.294, 0.323], atol=0.0005)
        np.testing.assert_allclose(1 / second, [0.435, 0.270, 0.303], atol=0.0005)
        self.assertAlmostEqual((1 / first).sum(), 1.017, 3)
        self.assertAlmostEqual((1 / second).sum(), 1.008, 3)
        best = np.maximum(first, second)
        self.assertEqual(best.tolist(), [2.5, 3.7, 3.3])
        self.assertAlmostEqual((1 / best).sum(), 0.973, 3)
        stakes = np.array([41.10, 27.77, 31.13])
        self.assertAlmostEqual(stakes.sum(), 100)
        np.testing.assert_allclose(stakes * best, 102.74, atol=0.015)

    def test_7_whole_numbers(self):
        self.assertAlmostEqual(sum(0.5**n for n in range(2, 200, 2)), 1 / 3)
        self.assertAlmostEqual(0.25 / (1 / 3), 0.75)
        partial = sum(F(1, n * (n + 1)) for n in range(1, 101))
        self.assertEqual(1 - partial, F(1, 101))
        self.assertAlmostEqual(sum(0.5**n for n in range(101, 400)) / 0.5**100, 1)
        for start in (3, 5, 9):  # 1/3 + 1/4, then four terms, then eight
            self.assertGreater(sum(F(1, n) for n in range(start, 2 * start - 1)), F(1, 2))


class ConditionalProbability(unittest.TestCase):
    def test_1_bicycles(self):
        self.assertEqual((30 / 120, 32 / 80, 62 / 200), (0.25, 0.40, 0.31))
        self.assertAlmostEqual(30 / 62, 0.484, 3)
        self.assertEqual(F(48, 120), F(48 + 32, 200))

    def test_2_gambler(self):
        self.assertAlmostEqual(float(share(lambda t: 6 in t, product(range(1, 7), repeat=4))), 0.518, 3)
        double_six = [stats.binom(n, 1 / 36).sf(0) for n in (24, 25)]
        np.testing.assert_allclose(double_six, [0.491, 0.506], atol=0.0005)
        self.assertEqual(F(4, 6), F(24, 36))

    def test_3_helmets(self):
        for q in (0.001, 0.02):
            with_helmet, without = 0.6 * q / 0.8, 0.4 * q / 0.2
            self.assertAlmostEqual(with_helmet, 0.75 * q)
            self.assertAlmostEqual(without, 2 * q)
            self.assertAlmostEqual(with_helmet / without, 0.375)

    def test_4_codes(self):
        def different(n, codes):
            return prod(1 - i / codes for i in range(n))

        self.assertAlmostEqual(different(30, 676), 0.520, 3)
        self.assertAlmostEqual((676 - 30) / 676, 0.95, 1)
        self.assertAlmostEqual(sqrt(2 * log(2)), 1.18, 2)
        for codes, rule, exact in ((676, 30.6, 31), (365, 22.5, 23)):
            self.assertAlmostEqual(sqrt(2 * log(2) * codes), rule, 1)
            self.assertEqual(min(n for n in range(2, 99) if different(n, codes) < 0.5), exact)

    def test_5_admission(self):
        joint = {(m, s): (0.2 if m else 0.8) * (0.2 if s else 0.8) for m in (0, 1) for s in (0, 1)}
        admitted = {k: p for k, p in joint.items() if any(k)}
        self.assertAlmostEqual(sum(admitted.values()), 0.36)
        self.assertAlmostEqual((joint[0, 1] + joint[1, 1]) / 0.36, 0.556, 3)
        self.assertAlmostEqual(joint[1, 1] / (joint[1, 1] + joint[1, 0]), 0.2)

    def test_7_tuesday(self):
        def two_boys(k):
            children = list(product("BG", range(k)))
            yes = [f for f in product(children, repeat=2) if ("B", 0) in f]
            return share(lambda f: f[0][0] == f[1][0] == "B", yes), len(yes)

        self.assertEqual(two_boys(7), (F(13, 27), 27))
        self.assertAlmostEqual(13 / 27, 0.481, 3)
        for k in range(1, 12):
            self.assertEqual(two_boys(k)[0], F(2 * k - 1, 4 * k - 1))


class TotalProbability(unittest.TestCase):
    def test_1_machines(self):
        self.assertAlmostEqual(np.dot([0.02, 0.03, 0.05], [0.5, 0.3, 0.2]), 0.029)
        self.assertAlmostEqual(np.dot([0.02, 0.03, 0.05], [0.15, 0.15, 0.7]), 0.0425)

    def test_2_overlap(self):
        # Groups: only young, overlap, only old; user shares inside them are free.
        for sign, expected in ((1, 0.10), (-1, 0.16)):
            found = optimize.linprog(
                [sign] * 3,
                A_eq=[[1, 1, 0], [0, 1, 1]],
                b_eq=[0.2 * 0.5, 0.1 * 0.6],
                bounds=[(0, 0.4), (0, 0.1), (0, 0.5)],
            )
            self.assertAlmostEqual(sign * found.fun, expected)

    def test_3_drivers(self):
        one = 0.2 * 0.3 + 0.8 * 0.1
        two = 0.2 * 0.3**2 + 0.8 * 0.1**2
        self.assertAlmostEqual(one * 1000, 140)
        self.assertAlmostEqual(one * 5000, 700)
        self.assertAlmostEqual(two, 0.026)
        self.assertAlmostEqual(two / one, 0.186, 3)
        self.assertAlmostEqual(0.3 * 5000, 1500)

    def test_4_rain(self):
        step = np.array([[0.6, 0.4], [0.2, 0.8]])
        day = np.array([0.3, 0.7])
        chain = [(day @ np.linalg.matrix_power(step, k))[0] for k in range(3)]
        np.testing.assert_allclose(chain, [0.3, 0.32, 0.328])
        np.testing.assert_allclose(1 / 3 - np.array(chain), [0.0333, 0.0133, 0.0053], atol=0.00005)
        far = np.linalg.matrix_power(step, 5)[0, 0]
        self.assertAlmostEqual(far - 1 / 3, 0.007, 3)
        self.assertAlmostEqual(np.linalg.matrix_power(step, 80)[0, 0], 1 / 3)

    def test_5_patterns(self):
        def mean_wait(pattern, longest=400):  # exact chain over the last toss
            alive, mean = {"": 1.0}, 0.0
            for _ in range(longest):
                mean += sum(alive.values())
                new = {}
                for last, p in alive.items():
                    for toss in "HT":
                        if last + toss != pattern:
                            new[toss] = new.get(toss, 0) + p / 2
                alive = new
            return mean

        self.assertAlmostEqual(mean_wait("HH"), 6)
        self.assertAlmostEqual(mean_wait("HT"), 4)

    def test_6_last_passenger(self):
        def own_seat(n, person=0, free=None):
            free = frozenset(range(n)) if free is None else free
            if person == n - 1:
                return F(int(person in free))
            choices = [person] if person and person in free else sorted(free)
            return sum(own_seat(n, person + 1, free - {c}) for c in choices) / len(choices)

        self.assertEqual([own_seat(n) for n in range(2, 8)], [F(1, 2)] * 6)


class BayesTheorem(unittest.TestCase):
    def test_1_machines(self):
        bad = np.array([500 * 0.02, 300 * 0.03, 200 * 0.05])
        np.testing.assert_allclose(bad, [10, 9, 10])
        np.testing.assert_allclose(bad / bad.sum(), [0.345, 0.310, 0.345], atol=0.0005)

    def test_2_cab(self):
        self.assertAlmostEqual(posterior(0.15, 0.8, 0.2), 0.41, 2)
        self.assertAlmostEqual(posterior(0.15, 0.8**2, 0.2**2), 0.74, 2)

    def test_3_test(self):
        for arguments, quoted in (
            ((0.01, 0.9, 0.08), 0.102),
            ((0.01, 1, 0.08), 0.112),
            ((0.01, 0.9, 0.04), 0.185),
            ((0.1, 0.9, 0.08), 0.556),
        ):
            self.assertAlmostEqual(posterior(*arguments), quoted, 3)
        self.assertAlmostEqual(9900 * 0.08, 792)
        self.assertAlmostEqual(9900 * 0.04, 396)
        self.assertAlmostEqual(9000 * 0.08, 720)

    def test_4_words(self):
        self.assertAlmostEqual(posterior(0.4, 0.5, 0.05), 0.87, 2)
        self.assertAlmostEqual(posterior(0.4, 0.5 * 0.01, 0.05 * 0.1), 0.40)

    def test_5_keys(self):
        once, twice = posterior(0.6, 0.2, 1), posterior(0.6, 0.04, 1)
        self.assertAlmostEqual(once, 0.231, 3)
        self.assertAlmostEqual(twice, 0.057, 3)
        self.assertAlmostEqual((1 - once) * 0.8, 0.62, 2)
        self.assertAlmostEqual(once * 0.8, 0.18, 2)

    def test_6_host(self):
        games = [(car, 3 if car != 3 else 2) for car in (1, 2, 3)]
        self.assertEqual(share(lambda g: g[0] == 2, [g for g in games if g[1] == 3]), F(1, 2))
        self.assertEqual(share(lambda g: g[0] == 3, [g for g in games if g[1] == 2]), 1)
        self.assertEqual(share(lambda g: g[0] == 5 - g[1], games), F(2, 3))

    def test_7_repeated(self):
        self.assertAlmostEqual(0.9 / 0.08, 11.25)
        self.assertAlmostEqual(0.1 / 0.92, 0.109, 3)
        self.assertEqual((round(11.25**3), round(11.25**4)), (1424, 16018))
        chain = [posterior(0.01, 0.9**k, 0.08**k) for k in (1, 2, 3, 4)]
        np.testing.assert_allclose(chain, [0.102, 0.561, 0.935, 0.994], atol=0.0005)
        self.assertAlmostEqual(log(9801) / log(11.25), 3.80, 2)
        np.testing.assert_allclose([log(9801), log(11.25), log(0.109)], [9.19, 2.42, -2.22], atol=0.005)


class ProbabilityTree(unittest.TestCase):
    def test_1_throws(self):
        paths = [0.7 * 0.8, 0.7 * 0.2, 0.3 * 0.5, 0.3 * 0.5]
        np.testing.assert_allclose(paths, [0.56, 0.14, 0.15, 0.15])
        self.assertAlmostEqual(paths[1] + paths[2], 0.29)
        self.assertAlmostEqual(1 - paths[3], 0.85)
        self.assertAlmostEqual(paths[0] / (paths[0] + paths[2]), 0.79, 2)

    def test_2_umbrella(self):
        self.assertAlmostEqual(0.3 * 0.9 + 0.7 * 0.2, 0.41)

    def test_3_forecast(self):
        announced = 0.2 * 0.8 + 0.8 * 0.1
        self.assertAlmostEqual(announced, 0.24)
        self.assertAlmostEqual(posterior(0.2, 0.8, 0.1), 2 / 3)
        self.assertAlmostEqual(posterior(0.2, 0.2, 0.9), 0.053, 3)
        self.assertAlmostEqual(1 / posterior(0.2, 0.2, 0.9), 19)

    def test_4_nerves(self):
        def match(first, after_win, after_loss):
            wins = third = 0
            for sets in product((1, 0), repeat=3):  # as if three sets were always played
                p, chance = 1, first
                for result in sets:
                    p *= chance if result else 1 - chance
                    chance = after_win if result else after_loss
                wins += p * (sum(sets) >= 2)
                third += p * (sets[0] != sets[1])
            return wins, third

        np.testing.assert_allclose(match(0.6, 0.7, 0.5), [0.65, 0.38])
        np.testing.assert_allclose(match(0.6, 0.6, 0.6), [0.648, 0.48])

    def test_5_chess(self):
        def prize(chances):
            return sum(
                prod(c if r else 1 - c for c, r in zip(chances, results, strict=True))
                for results in product((1, 0), repeat=3)
                if results[1] and (results[0] or results[2])
            )

        self.assertAlmostEqual(prize((0.8, 0.4, 0.8)), 0.384)
        self.assertAlmostEqual(prize((0.4, 0.8, 0.4)), 0.512)

    def test_6_mixing(self):
        def tests(n, healthy=0.98):  # average number of tests per person
            ends = stats.binom(n, 1 - healthy).pmf(range(n + 1))
            return (ends[0] + (1 + n) * ends[1:].sum()) / n

        self.assertAlmostEqual(0.98**10, 0.817, 3)
        self.assertAlmostEqual(10 * tests(10), 2.83, 2)
        np.testing.assert_allclose([tests(n) for n in (7, 8, 9, 10)], [0.275, 0.274, 0.277, 0.283], atol=5e-4)
        self.assertEqual(min(range(2, 60), key=tests), 8)
        limits = {n: n ** (-1 / n) for n in range(2, 60)}
        self.assertEqual(min(limits, key=limits.get), 3)
        self.assertAlmostEqual(limits[3], 0.693, 3)
        self.assertLess(min(tests(n, 0.70) for n in range(2, 60)), 1)
        self.assertGreater(min(tests(n, 0.69) for n in range(2, 60)), 1)

    def test_7_bent_coin(self):
        rounds = np.arange(200)
        self.assertAlmostEqual((0.24 * 0.52**rounds).sum(), 0.5)
        self.assertAlmostEqual((2 * (rounds + 1) * 0.48 * 0.52**rounds).sum(), 4.17, 2)
        self.assertAlmostEqual(2 / (2 * 0.9 * 0.1), 11.1, 1)


class GeometricProbability(unittest.TestCase):
    def test_1_darts(self):
        self.assertAlmostEqual((2 / 20) ** 2, 0.01)
        self.assertEqual(1 - (10 / 20) ** 2, 0.75)
        np.testing.assert_allclose(20 * np.sqrt([1 / 4, 1 / 2, 3 / 4]), [10, 14.1, 17.3], atol=0.05)

    def test_2_tiles(self):
        self.assertAlmostEqual((3 / 5) ** 2, 0.36)
        side = optimize.brentq(lambda a: ((a - 2) / a) ** 2 - 0.5, 3, 20)
        self.assertAlmostEqual(side, 6.83, 2)

    def test_3_waiting(self):
        def meet(she, he):  # minutes; integrate over her arrival
            return (
                integrate.quad(lambda t: min(60, t + she) - max(0, t - he), 0, 60, points=[he, 60 - she])[0]
                / 3600
            )

        self.assertAlmostEqual(meet(20, 10), 0.431, 3)
        self.assertAlmostEqual(meet(15, 15), 7 / 16)
        self.assertAlmostEqual((40 / 60) ** 2 / 2, 0.222, 3)
        self.assertAlmostEqual((50 / 60) ** 2 / 2, 0.347, 3)
        self.assertEqual(max(range(31), key=lambda w: round(meet(w, 30 - w), 9)), 15)

    def test_4_sum_and_product(self):
        total = integrate.quad(lambda x: min(1, 1.5 - x), 0, 1, points=[0.5])[0]
        small = integrate.quad(lambda x: min(1, 0.25 / x), 0, 1, points=[0.25])[0]
        self.assertAlmostEqual(total, 0.875)
        self.assertAlmostEqual(small, 0.597, 3)
        self.assertAlmostEqual(small, 0.25 + log(4) / 4)

    def test_5_disk(self):
        u = (np.arange(100_000) + 0.5) / 100_000
        self.assertAlmostEqual((np.sqrt(u) <= 0.5).mean(), 0.25, 4)
        self.assertAlmostEqual(1 - pi / 4, 0.21, 2)

    def test_6_stick(self):
        grid = (np.arange(1000) + 0.5) / 1000
        x, y = np.meshgrid(grid, grid)
        low, high = np.minimum(x, y), np.maximum(x, y)
        ok = (low < 0.5) & (high > 0.5) & (high - low < 0.5)
        self.assertAlmostEqual(ok.mean(), 0.25, 2)
        longer = np.maximum(x, 1 - x)
        u = y * longer
        self.assertAlmostEqual(((u < 0.5) & (longer - u < 0.5)).mean(), 2 * log(2) - 1, 2)
        self.assertAlmostEqual(2 * log(2) - 1, 0.386, 3)

    def test_7_frames(self):
        # Square with side 1/2 on joints at the whole numbers, turned by every angle.
        angle = (np.arange(4000) + 0.5) / 4000 * pi / 2
        width = 0.5 * (np.cos(angle) + np.sin(angle))
        self.assertLess(width.max(), 1)
        self.assertAlmostEqual(width.mean(), 2 / pi, 5)
        self.assertAlmostEqual(2 / pi, 0.637, 3)


if __name__ == "__main__":
    unittest.main()

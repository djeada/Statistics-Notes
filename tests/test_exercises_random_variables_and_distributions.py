"""Recalculate the numbers in the solutions of exercises/random_variables_and_distributions."""

import unittest
from fractions import Fraction as F
from math import comb, exp, log, pi, sqrt

import numpy as np
from scipy import integrate, optimize, stats


class IntroductionToDistributions(unittest.TestCase):
    def test_1_wheel(self):
        p = {x: F(x, 15) for x in range(1, 6)}
        mean = sum(x * q for x, q in p.items())
        self.assertEqual((sum(p.values()), p[4] + p[5], mean), (1, F("0.6"), F(11, 3)))
        self.assertEqual(sum((x - mean) ** 2 * q for x, q in p.items()), F(14, 9))
        self.assertAlmostEqual(14 / 9, 1.56, 2)

    def test_2_staircase(self):
        x = stats.rv_discrete(values=([0, 1, 3], [0.2, 0.5, 0.3]))
        np.testing.assert_allclose(x.cdf([-1, 1, 2.5, 3]), [0, 0.7, 0.7, 1])
        np.testing.assert_allclose([x.pmf(3), x.pmf(1) + x.pmf(3), x.pmf(1)], [0.3, 0.8, 0.5])
        self.assertEqual(x.median(), 1)

    def test_3_ball(self):
        self.assertAlmostEqual(integrate.quad(lambda r: r**2 / 9, 0, 3)[0], 1)
        self.assertAlmostEqual(integrate.quad(lambda r: r**2 / 9, 1, 2)[0], 0.259, 3)
        self.assertAlmostEqual(integrate.quad(lambda r: r**3 / 9, 0, 3)[0], 2.25)
        for d in (2, 3, 10):
            self.assertAlmostEqual(integrate.quad(lambda r, d=d: r * d * r ** (d - 1), 0, 1)[0], d / (d + 1))

    def test_4_customer(self):
        wait = stats.expon(scale=1 / 2)
        self.assertAlmostEqual(wait.pdf(0), 2)
        self.assertAlmostEqual(wait.pdf(0) / 60, 0.033, 3)
        self.assertAlmostEqual(wait.cdf(1 / 60), 0.0328, 4)
        self.assertAlmostEqual(wait.median(), 0.347, 3)
        self.assertAlmostEqual(wait.median() * 60, 21, 0)
        self.assertAlmostEqual(wait.cdf(1) - wait.cdf(0.5), 0.233, 3)
        self.assertAlmostEqual(exp(-1) - exp(-2), 0.233, 3)

    def test_5_second_chance(self):
        wins = [0, 2, 0, 4, 0, 6]
        self.assertEqual(sum(wins) / 6, 2)
        values = [sum(w if w > limit else F(2) for w in wins) / 6 for limit in (-1, 0, 2, 4, 6)]
        self.assertEqual((max(values), values[1], values[2]), (3, 3, 3))

    def test_6_tail(self):
        k = np.arange(500)
        self.assertAlmostEqual(stats.geom(1 / 6).sf(k).sum(), 6)
        self.assertAlmostEqual(integrate.quad(lambda r: 1 - r * r, 0, 1)[0], 2 / 3)

    def test_7_loaves(self):
        demand, p = np.arange(5), np.array([0.10, 0.20, 0.30, 0.25, 0.15])
        self.assertAlmostEqual(demand @ p, 2.15)

        def profit(q, cost=1):
            return 3 * np.minimum(demand, q) @ p - cost * q

        np.testing.assert_allclose([profit(q) for q in range(5)], [0, 1.7, 2.8, 3.0, 2.45])
        np.testing.assert_allclose(np.diff([profit(q) for q in range(5)]), [1.7, 1.1, 0.2, -0.55])
        self.assertEqual(max(range(5), key=lambda q: profit(q, cost=2)), 2)


def moments(values, probabilities):
    """Mean, variance, skewness and kurtosis, straight from the definitions."""
    x, p = np.array(values, float), np.array(probabilities, float)
    d = x - x @ p
    variance = d**2 @ p
    return x @ p, variance, d**3 @ p / variance**1.5, d**4 @ p / variance**2


class StatisticalMoments(unittest.TestCase):
    def test_1_three_values(self):
        mean, variance, skewness, _ = moments([0, 1, 2], [0.2, 0.5, 0.3])
        np.testing.assert_allclose([mean, variance], [1.1, 0.49])
        self.assertAlmostEqual(skewness * 0.343, -0.048)
        self.assertAlmostEqual(skewness, -0.14, 2)

    def test_2_units(self):
        x, p = np.array([22, 28, 45]), [0.3, 0.5, 0.2]
        mean, variance, skewness, kurtosis = moments(x, p)
        np.testing.assert_allclose(moments(60 * x, p), [60 * mean, 3600 * variance, skewness, kurtosis])
        np.testing.assert_allclose(moments(60 - x, p), [60 - mean, variance, -skewness, kurtosis])
        self.assertEqual((30 * 60, 25 * 3600), (1800, 90_000))

    def test_3_report(self):
        extreme = [0] * 19 + [1]
        self.assertAlmostEqual(stats.skew(extreme), 4.13, 2)
        self.assertAlmostEqual(stats.skew(extreme, bias=False), 4.47, 2)
        self.assertAlmostEqual(sqrt(20 * 19) / 18, 1.083, 3)

    def test_4_late(self):
        found = optimize.minimize_scalar(lambda c: (25 + c * c) / (10 + c) ** 2, bounds=(0, 50))
        self.assertAlmostEqual(found.x, 2.5, 3)
        self.assertAlmostEqual(found.fun, 0.2)
        mean, variance, *_ = moments([40, 27.5], [0.2, 0.8])
        np.testing.assert_allclose([mean, variance], [30, 25])

    def test_5_days(self):
        def density(x):
            return 0.9 * stats.norm.pdf(x) + 0.1 * stats.norm.pdf(x, scale=3)

        second, fourth = (integrate.quad(lambda x, k=k: x**k * density(x), -40, 40)[0] for k in (2, 4))
        self.assertAlmostEqual(second, 1.8)
        self.assertAlmostEqual(fourth / second**2, 8.3, 1)
        limit = 3 * sqrt(1.8)
        self.assertAlmostEqual(limit, 4.02, 2)
        self.assertAlmostEqual(limit / 3, 1.34, 2)
        self.assertAlmostEqual(2 * stats.norm.sf(limit / 3), 0.18, 2)
        far = 2 * integrate.quad(density, limit, 40)[0]
        self.assertAlmostEqual(far, 0.018, 3)
        self.assertAlmostEqual(far / 0.0027, 6.7, 1)

    def test_6_customers(self):
        _, _, skewness, kurtosis = moments([10, -90], [0.9, 0.1])
        self.assertAlmostEqual(skewness, -8 / 3)
        self.assertAlmostEqual(kurtosis, 8.11, 2)
        self.assertEqual(min(n for n in range(1, 2000) if abs(skewness) / sqrt(n) < 0.1), 712)
        self.assertAlmostEqual((kurtosis - 3) / 712, 0.007, 3)


class BinomialDistribution(unittest.TestCase):
    def test_2_guessing(self):
        self.assertAlmostEqual(stats.binom(5, 0.25).sf(2), 106 / 1024)
        self.assertAlmostEqual(106 / 1024, 0.104, 3)
        self.assertAlmostEqual(stats.binom(20, 0.25).sf(11), 0.0009, 4)
        self.assertEqual((0.6 * 5, 0.6 * 20), (3, 12))

    def test_3_at_least_one(self):
        self.assertAlmostEqual(stats.binom(12, 0.05).sf(0), 0.46, 2)
        self.assertAlmostEqual(log(0.05) / log(0.95), 58.4, 1)
        self.assertEqual(min(n for n in range(1, 99) if stats.binom(n, 0.05).sf(0) >= 0.95), 59)

    def test_4_deliveries(self):
        for n, limit, rejected, accepted in (
            (50, 2, 0.078, 0.112),
            (50, 3, 0.018, 0.250),
            (50, 1, 0.264, 0.034),
            (100, 4, 0.051, 0.024),
            (100, 5, 0.015, 0.058),
        ):
            self.assertAlmostEqual(stats.binom(n, 0.02).sf(limit), rejected, 3)
            self.assertAlmostEqual(stats.binom(n, 0.10).cdf(limit), accepted, 3)

    def test_5_same_heads(self):
        for n in (1, 2, 10):
            p = stats.binom(n, 0.5).pmf(range(n + 1))
            self.assertAlmostEqual(p @ p, comb(2 * n, n) / 4**n)
        self.assertEqual((comb(20, 10), 4**10), (184_756, 1_048_576))
        self.assertAlmostEqual(184_756 / 1_048_576, 0.176, 3)
        self.assertAlmostEqual(1 / sqrt(10 * pi), 0.178, 3)

    def test_6_nests(self):
        self.assertAlmostEqual(stats.binom(20, 0.8).var(), 3.2)
        self.assertAlmostEqual(9.6 / 3.2, 3)
        self.assertAlmostEqual(sqrt(0.8 * 0.2 / 600), 0.016, 3)
        self.assertAlmostEqual(sqrt(9.6 / 30), 0.566, 3)
        self.assertAlmostEqual(sqrt(9.6 / 30) / 20, 0.028, 3)
        rho = 2 / 19
        self.assertAlmostEqual(rho, 0.105, 3)
        eggs = 0.16 * ((1 - rho) * np.eye(20) + rho * np.ones((20, 20)))
        self.assertAlmostEqual(eggs.sum(), 9.6)


class NormalCurveAndZScore(unittest.TestCase):
    def test_1_examinations(self):
        self.assertAlmostEqual(stats.norm(70, 8).sf(78), 0.159, 3)
        self.assertAlmostEqual(stats.norm(55, 5).sf(65), 0.023, 3)
        self.assertEqual([round(1 / stats.norm.sf(z)) for z in (1, 2)], [6, 44])

    def test_2_five_numbers(self):
        x = np.array([4, 8, 6, 5, 12])
        self.assertAlmostEqual(x.std(ddof=1), 3.16, 2)
        z = stats.zscore(x, ddof=1)
        np.testing.assert_allclose(z, [-0.95, 0.32, -0.32, -0.63, 1.58], atol=0.005)
        self.assertAlmostEqual(z.sum(), 0)
        self.assertAlmostEqual(z.var(ddof=1), 1)

    def test_3_two_quantiles(self):
        mean, sd = np.linalg.solve([[1, stats.norm.ppf(0.10)], [1, stats.norm.ppf(0.95)]], [160, 185])
        self.assertAlmostEqual(sd, 8.54, 2)
        self.assertAlmostEqual(mean, 170.9, delta=0.06)
        tall = stats.norm(mean, sd).sf(195)
        self.assertAlmostEqual((195 - mean) / sd, 2.82, 2)
        self.assertAlmostEqual(tall, 0.0024, 4)
        self.assertAlmostEqual(1 / tall, 420, delta=10)

    def test_4_incomes(self):
        self.assertAlmostEqual(3000 - 1.96 * 2500, -1900)
        self.assertEqual((8000 - 3000) / 2500, 2)

    def test_5_grades(self):
        for mean, limits in ((62, (77.4, 68.3)), (70, (85.4, 76.3))):
            np.testing.assert_allclose(stats.norm(mean, 12).ppf([0.9, 0.7]), limits, atol=0.05)

    def test_6_two_subjects(self):
        self.assertAlmostEqual(stats.norm.sf(1.5), 0.067, 3)
        for rho, z, share in ((0, 2.12, 0.017), (0.6, 1.68, 0.047)):
            sd = sqrt(np.array([[1, rho], [rho, 1]]).sum())
            self.assertAlmostEqual(3 / sd, z, 2)
            self.assertAlmostEqual(stats.norm.sf(3 / sd), share, 3)

    def test_7_tail(self):
        for z, bound, exact in ((2, 0.0270, 0.0228), (4, 0.0000335, 0.0000317)):
            self.assertAlmostEqual(stats.norm.pdf(z) / z / bound, 1, 2)
            self.assertAlmostEqual(stats.norm.sf(z) / exact, 1, 2)
        self.assertAlmostEqual(stats.norm.pdf(4) / 4 / stats.norm.sf(4), 1.06, 2)
        self.assertAlmostEqual(stats.truncnorm(4, np.inf).mean(), 4.2, 1)


class NormalDistribution(unittest.TestCase):
    def test_1_shaft(self):
        for hole, shaft, sd, share in (
            (0.04, 0.03, 0.05, 0.023),
            (0.02, 0.03, 0.0361, 0.0028),
            (0.04, 0.015, 0.0427, 0.0096),
        ):
            self.assertAlmostEqual(np.hypot(hole, shaft), sd, 4)
            self.assertAlmostEqual(stats.norm(0.10, np.hypot(hole, shaft)).cdf(0), share, 3)

    def test_2_elevator(self):
        for people, mean, sd, share in ((8, 624, 39.6, 0.079), (7, 546, 37.0, 0.00015)):
            self.assertEqual(78 * people, mean)
            self.assertAlmostEqual(14 * sqrt(people), sd, 1)
            self.assertAlmostEqual(
                stats.norm(mean, 14 * sqrt(people)).sf(680), share, 5 if people == 7 else 3
            )

    def test_3_bags(self):
        def cost(mean):
            return 0.01 * (mean - 500) + stats.norm(mean, 4).cdf(500)

        best = optimize.minimize_scalar(cost, bounds=(500, 520), method="bounded").x
        self.assertAlmostEqual(best, 508.6, 1)
        self.assertAlmostEqual((best - 500) / 4, 2.14, delta=0.006)
        self.assertAlmostEqual(stats.norm(best, 4).cdf(500), 0.016, 3)
        self.assertAlmostEqual(cost(best), 0.102, 3)
        self.assertAlmostEqual(cost(509.3), 0.103, 3)

    def test_4_thousand(self):
        outside = 2 * stats.norm.sf(3)
        self.assertAlmostEqual(outside, 0.0027, 4)
        self.assertAlmostEqual(1000 * outside, 2.7, 1)
        self.assertAlmostEqual(stats.binom(1000, outside).pmf(0), 0.067, 3)
        self.assertAlmostEqual(0.95 ** (1 / 1000), 0.9999487, 7)
        limit = optimize.brentq(lambda c: (1 - 2 * stats.norm.sf(c)) ** 1000 - 0.95, 2, 7)
        self.assertAlmostEqual(limit, 4.05, 2)

    def test_5_darts(self):
        self.assertAlmostEqual(stats.rayleigh.median(), 1.18, 2)
        self.assertAlmostEqual(stats.rayleigh.sf(1.3), exp(-(1.3**2) / 2))
        found = optimize.minimize_scalar(lambda r: -stats.rayleigh.pdf(r), bounds=(0, 5), method="bounded")
        self.assertAlmostEqual(found.x, 1, 4)

    def test_6_cellar(self):
        x = np.linspace(10, 35, 200_001)
        p = stats.norm(20, 2).pdf(x) * stats.norm(23, 1).pdf(x)
        p /= p.sum()
        self.assertAlmostEqual(x @ p, 22.4)
        self.assertAlmostEqual((x - x @ p) ** 2 @ p, 0.8)


class UniformDistribution(unittest.TestCase):
    def test_1_tram(self):
        wait = stats.uniform(0, 15)
        self.assertAlmostEqual(wait.sf(10), 1 / 3)
        self.assertAlmostEqual(wait.ppf(0.8), 12)
        self.assertAlmostEqual(wait.sf(10) / wait.sf(5), 1 / 2)
        self.assertAlmostEqual(wait.sf(5), 2 / 3)

    def test_2_middle(self):
        x = stats.uniform(2, 5)
        self.assertAlmostEqual(x.cdf(x.mean() + 5 / 4) - x.cdf(x.mean() - 5 / 4), 0.5)
        shares = [x.cdf(x.mean() + k * x.std()) - x.cdf(x.mean() - k * x.std()) for k in (1, 2)]
        np.testing.assert_allclose(shares, [0.577, 1], atol=0.0005)
        self.assertAlmostEqual(stats.norm.cdf(1) - stats.norm.cdf(-1), 0.683, 3)
        self.assertAlmostEqual(stats.norm.cdf(2) - stats.norm.cdf(-2), 0.954, 3)

    def test_3_scale(self):
        sd = stats.uniform(-2.5, 5).std()
        self.assertAlmostEqual(sd, 1.44, 2)
        self.assertAlmostEqual(sqrt(20) * sd, 6.5, 1)

    def test_4_meeting(self):
        for n, minutes in ((3, 7.5), (9, 9)):
            self.assertAlmostEqual(10 * integrate.quad(lambda x, n=n: 1 - x**n, 0, 1)[0], minutes)
        self.assertAlmostEqual(0.5**9, 0.002, 3)
        self.assertAlmostEqual(10 * integrate.quad(lambda x: (1 - x) ** 9, 0, 1)[0], 1)

    def test_5_triangle(self):
        x = stats.triang(0)  # density 2 (1 - x) between 0 and 1
        u = np.linspace(0.01, 0.99, 50)
        np.testing.assert_allclose(1 - np.sqrt(1 - u), x.ppf(u))
        self.assertAlmostEqual(x.ppf(0.75), 0.5)
        np.testing.assert_allclose(stats.beta(1, 2).cdf(u), x.cdf(u))  # smaller of two

    def test_6_smallest(self):
        smallest = stats.beta(1, 20)
        self.assertAlmostEqual(smallest.mean(), 0.048, 3)
        self.assertAlmostEqual(smallest.cdf(0.05), 0.64, 2)
        self.assertAlmostEqual(smallest.ppf(0.05), 0.00256, 5)

    def test_7_first_digit(self):
        self.assertAlmostEqual(stats.uniform(1, 9).cdf(2), 0.11, 2)
        self.assertAlmostEqual(stats.loguniform(1, 10).cdf(2), 0.301, 3)


class ExponentialDistribution(unittest.TestCase):
    def test_1_sensor(self):
        x = stats.expon(scale=8)
        found = [x.sf(12), x.median(), x.ppf(0.9), x.sf(15) / x.sf(5)]
        for value, quoted, places in zip(found, [0.223, 5.5, 18.4, 0.287], [3, 1, 1, 3], strict=True):
            self.assertAlmostEqual(value, quoted, places)

    def test_2_two_parts(self):
        first, second = stats.expon(scale=2), stats.expon(scale=3)

        def integral(g):
            return integrate.quad(g, 0, np.inf)[0]

        self.assertAlmostEqual(integral(lambda t: first.sf(t) * second.sf(t)), 1.2)
        self.assertAlmostEqual(first.sf(1) * second.sf(1), 0.435, 3)
        self.assertAlmostEqual(integral(lambda t: first.pdf(t) * second.sf(t)), 0.6)
        self.assertAlmostEqual(integral(lambda t: 1 - first.cdf(t) * second.cdf(t)), 3.8)

    def test_3_disk(self):
        self.assertAlmostEqual(1_000_000 / 8760, 114, 0)
        yearly = stats.expon(scale=1_000_000).cdf(8760)
        self.assertAlmostEqual(yearly, 0.0087, 4)
        self.assertTrue(8 < 1000 * yearly < 9)

    def test_4_guarantee(self):
        short = stats.expon(scale=5).ppf(0.05)
        self.assertAlmostEqual(short, 0.256, 3)
        self.assertAlmostEqual(short * 12, 3, 0)
        ageing = stats.weibull_min(3, scale=5.6)
        self.assertAlmostEqual(ageing.mean(), 5, 2)
        self.assertAlmostEqual(ageing.ppf(0.05), 2.08, 2)
        self.assertAlmostEqual(ageing.ppf(0.05) / short, 8, 0)
        self.assertAlmostEqual(-log(0.95), 0.0513, 4)

    def test_6_sales(self):
        self.assertAlmostEqual(stats.poisson(1.5).pmf(0), 0.223, 3)
        # Any number of customers in half an hour, none of whom buys.
        k = np.arange(60)
        self.assertAlmostEqual(stats.poisson(1.5).pmf(k) @ 0.6**k, 0.549, 3)
        self.assertAlmostEqual(60 / 1.2, 50)

    def test_7_hazard(self):
        for t in (0.5, 1.7):
            self.assertAlmostEqual(exp(-integrate.quad(lambda s: s, 0, t)[0]), stats.rayleigh.sf(t))
            self.assertAlmostEqual(stats.rayleigh.pdf(t) / stats.rayleigh.sf(t), t)


class GeometricDistribution(unittest.TestCase):
    def test_1_line(self):
        x = stats.geom(0.2)
        self.assertAlmostEqual(x.pmf(4), 0.102, 3)
        self.assertAlmostEqual(x.sf(5), 0.328, 3)
        self.assertAlmostEqual(x.sf(8) / x.sf(3), x.sf(5))
        self.assertAlmostEqual(x.mean(), 5)
        self.assertAlmostEqual(x.std(), 4.5, 1)

    def test_2_lottery(self):
        missing = (comb(48, 6) / comb(49, 6)) ** 40
        self.assertAlmostEqual(missing, 0.0054, 4)
        self.assertAlmostEqual(1 / missing, 185, delta=1)
        self.assertAlmostEqual(49 * missing, 0.26, 2)
        self.assertAlmostEqual(49 / 6, 8.2, 1)

    def test_3_requests(self):
        self.assertAlmostEqual(stats.geom(0.8).sf(3), 0.008)
        self.assertAlmostEqual(stats.geom(0.8).sf([0, 1, 2]).sum(), 1.24)
        failure = 0.05 + 0.95 * 0.008
        self.assertAlmostEqual(failure, 0.0576)
        self.assertAlmostEqual(failure / 0.008, 7, 0)
        self.assertAlmostEqual(0.05 + 0.95 * 0.2**10, 0.05, 6)
        self.assertAlmostEqual(0.05 / failure, 0.87, 2)

    def test_4_stopping(self):
        table = {1: (1, 3.5, 2.5), 2: (1.2, 4, 2.8), 3: (1.5, 4.5, 3), 4: (2, 5, 3), 5: (3, 5.5, 2.5)}
        table[6] = (6, 6, 0)
        for k, quoted in table.items():
            good = range(k, 7)
            throws, last = 6 / len(good), sum(good) / len(good)
            np.testing.assert_allclose((throws, last, throws * -1 + last), quoted, atol=1e-9)

    def test_5_two_players(self):
        k = np.arange(400)
        one = stats.geom(1 / 6)
        self.assertAlmostEqual((one.sf(k) ** 2).sum(), 36 / 11)
        self.assertAlmostEqual(36 / 11, 3.27, 2)
        self.assertAlmostEqual((1 - one.cdf(k) ** 2).sum(), 8.73, 2)

    def test_6_coins(self):
        rounds = np.arange(200)
        for a, b in ((1 / 3, 1 / 2), (1 / 2, 1)):
            self.assertAlmostEqual((a * ((1 - a) * (1 - b)) ** rounds).sum(), 1 / 2)


class PoissonDistribution(unittest.TestCase):
    def test_1_misprints(self):
        x = stats.poisson(4)
        np.testing.assert_allclose([x.pmf(2), x.cdf(1), x.sf(2)], [0.147, 0.092, 0.762], atol=0.0005)
        self.assertAlmostEqual(stats.poisson(2).pmf(0), 0.135, 3)

    def test_2_raisins(self):
        self.assertAlmostEqual(stats.binom(300, 1 / 100).pmf(0), 0.050, 2)
        self.assertAlmostEqual(exp(-3), 0.050, 3)
        self.assertAlmostEqual(-log(0.01), 4.6, 1)
        rate = -log(-log(0.95) / 100)
        self.assertAlmostEqual(-log(0.95), 0.0513, 4)
        self.assertAlmostEqual(rate, 7.6, 1)
        # Exact probability that 760 raisins reach all 100 rolls (inclusion-exclusion).
        reached = sum((-1) ** j * comb(100, j) * F(100 - j, 100) ** 760 for j in range(101))
        self.assertAlmostEqual(float(reached), 0.95, 2)

    def test_3_stock(self):
        five, ten = stats.poisson(5), stats.poisson(10)
        np.testing.assert_allclose(five.sf([8, 9]), [0.068, 0.032], atol=0.0005)
        np.testing.assert_allclose(ten.sf([14, 15]), [0.083, 0.049], atol=0.0005)
        self.assertAlmostEqual(five.std(), 2.2, 1)
        self.assertAlmostEqual(ten.std(), 3.2, 1)

    def test_4_dispersion(self):
        x = np.array([2, 5, 3, 7, 4, 3])
        self.assertEqual((x.mean(), ((x - 4) ** 2).sum()), (4, 16))
        self.assertAlmostEqual(x.var(ddof=1), 3.2)
        chi2 = stats.chi2(5)
        self.assertAlmostEqual(chi2.sf(4), 0.55, 2)
        self.assertAlmostEqual(chi2.ppf(0.95), 11.07, 2)
        self.assertLess(chi2.sf(11.07 / 1.5), 0.5)

    def test_5_mode(self):
        for rate, modes in ((3, [2, 3]), (3.7, [3]), (0.4, [0])):
            p = stats.poisson(rate).pmf(range(20))
            self.assertEqual(np.flatnonzero(np.isclose(p, p.max())).tolist(), modes)
        self.assertAlmostEqual(stats.poisson(3).pmf(3), 0.224, 3)

    def test_6_files(self):
        def files(rate):
            k = np.arange(1, 60)
            p = stats.poisson(rate).pmf(k)
            return k @ p / p.sum()

        self.assertAlmostEqual(files(0.5), 1.27, 2)
        self.assertAlmostEqual(files(0.6), 1.33, 2)
        found = optimize.brentq(lambda rate: files(rate) - 1.3, 0.1, 3)
        self.assertAlmostEqual(found, 0.55, 2)
        self.assertAlmostEqual(exp(-found), 0.58, 2)


class NegativeBinomialDistribution(unittest.TestCase):
    def test_1_baskets(self):
        misses = stats.nbinom(4, 0.7)
        self.assertAlmostEqual(misses.pmf(2), 0.216, 3)
        self.assertAlmostEqual(misses.mean() + 4, 5.71, 2)
        self.assertAlmostEqual(misses.var(), 2.45, 2)
        self.assertAlmostEqual(misses.std(), 1.6, 1)

    def test_2_two_ways(self):
        self.assertAlmostEqual(stats.nbinom(3, 0.4).cdf(2), 0.317, 3)
        parts = stats.binom(5, 0.4).pmf([3, 4, 5])
        np.testing.assert_allclose(parts, [0.2304, 0.0768, 0.0102], atol=0.00005)
        self.assertAlmostEqual(parts.sum(), stats.nbinom(3, 0.4).cdf(2))

    def test_3_convention(self):
        x = stats.nbinom(3, 0.4)
        self.assertAlmostEqual(x.pmf(7), 0.0645, 4)
        self.assertAlmostEqual(x.pmf(4), 0.124, 3)
        self.assertAlmostEqual(x.mean(), 4.5)
        self.assertAlmostEqual(3 * stats.geom(0.4).mean(), 7.5)

    def test_4_streets(self):
        for variance, r, quiet in ((3.1, 90, 0.052), (7.5, 2, 0.16)):
            x = stats.nbinom(r, r / (r + 3))
            self.assertAlmostEqual(x.mean(), 3)
            self.assertAlmostEqual(x.var(), variance)
            self.assertAlmostEqual(x.pmf(0), quiet, 3)
        self.assertAlmostEqual(stats.gamma(2, scale=3 / 2).std(), 2.1, 1)

    def test_5_matchboxes(self):
        # Exact recursion over the numbers of matches in the two boxes.
        n = 50
        reach = np.zeros((n + 1, n + 1))
        reach[n, n] = 1
        left = np.zeros(n + 1)
        for a in range(n, -1, -1):
            for b in range(n, -1, -1):
                if a:
                    reach[a - 1, b] += reach[a, b] / 2
                else:
                    left[b] += reach[a, b] / 2
                if b:
                    reach[a, b - 1] += reach[a, b] / 2
                else:
                    left[a] += reach[a, b] / 2
        formula = [comb(2 * n - k, n) / 2 ** (2 * n - k) for k in range(n + 1)]
        np.testing.assert_allclose(left, formula)
        self.assertAlmostEqual(left[0], 0.080, 3)
        self.assertAlmostEqual(left[1], left[0])
        self.assertTrue((np.diff(left[1:]) < 0).all())
        self.assertAlmostEqual(left @ np.arange(n + 1), 7, 0)

    def test_6_tea(self):
        fixed, waiting = stats.binom(12, 0.5).sf(9), stats.nbinom(2, 0.5).sf(9)
        self.assertAlmostEqual(fixed, 0.0193, 4)
        self.assertAlmostEqual(waiting, 0.0059, 4)
        self.assertAlmostEqual(fixed / waiting, 3, 0)


class GammaDistribution(unittest.TestCase):
    def test_1_bulbs(self):
        x = stats.gamma(3, scale=4)
        self.assertAlmostEqual(x.mean(), 12)
        self.assertAlmostEqual(x.std(), 6.9, 1)
        self.assertAlmostEqual(x.sf(12), 0.423, 3)

    def test_2_repair(self):
        right, wrong = stats.gamma(5, scale=2), stats.gamma(5, 0.5)
        np.testing.assert_allclose([right.mean(), right.var()], [10, 20])
        np.testing.assert_allclose([wrong.mean(), wrong.var()], [5.5, 5])

    def test_3_stops(self):
        a, b = stats.expon(scale=10), stats.gamma(4, scale=1 / 0.4)
        np.testing.assert_allclose([a.mean(), b.mean(), a.std(), b.std()], [10, 10, 10, 5])
        np.testing.assert_allclose([a.sf(20), b.sf(20)], [0.135, 0.042], atol=0.0005)
        np.testing.assert_allclose([a.cdf(2), b.cdf(2)], [0.181, 0.009], atol=0.0005)

    def test_4_sum(self):
        first, second = stats.gamma(2), stats.gamma(2, scale=4)
        self.assertAlmostEqual(first.mean() + second.mean(), 10)
        variance = first.var() + second.var()
        self.assertAlmostEqual(variance, 34)
        self.assertAlmostEqual(100 / variance, 2.9, 1)
        self.assertAlmostEqual(10 / variance, 0.29, 2)

    def test_5_peak(self):
        for shape, ratio in ((2, 0.71), (100, 0.1)):
            x = stats.gamma(shape, scale=1 / 3)
            found = optimize.minimize_scalar(
                lambda t, x=x: -x.logpdf(t), bounds=(0.01, 60), method="bounded", options={"xatol": 1e-9}
            )
            self.assertAlmostEqual(found.x, (shape - 1) / 3, 4)
            self.assertAlmostEqual((x.mean() - found.x) / x.std(), ratio, 2)

    def test_6_square(self):
        y = np.array([0.1, 0.7, 2, 5])
        np.testing.assert_allclose(2 * stats.norm.cdf(np.sqrt(y)) - 1, stats.gamma(0.5, scale=2).cdf(y))
        self.assertAlmostEqual(integrate.quad(lambda u: 2 * exp(-u * u), 0, np.inf)[0], sqrt(pi))
        np.testing.assert_allclose(stats.chi2(2).sf(y**2), np.exp(-(y**2) / 2))


class BetaDistribution(unittest.TestCase):
    def test_1_two_two(self):
        x = stats.beta(2, 2)
        self.assertAlmostEqual(x.pdf(0.3), 6 * 0.3 * 0.7)
        np.testing.assert_allclose(x.cdf([0.25, 0.5, 0.75]), [0.15625, 0.5, 0.84375])
        self.assertAlmostEqual(x.cdf(0.75) - x.cdf(0.25), 0.6875)

    def test_2_seven_of_ten(self):
        grid = (np.arange(200_000) + 0.5) / 200_000
        for hits, trials, mean in ((7, 10, 0.643), (700, 1000, 0.699)):
            weight = stats.beta(2, 2).logpdf(grid) + stats.binom(trials, grid).logpmf(hits)
            weight = np.exp(weight - weight.max())
            self.assertAlmostEqual(grid @ weight / weight.sum(), mean, 3)
        self.assertEqual(F(4, 14) * F(1, 2) + F(10, 14) * F(7, 10), F(9, 14))

    def test_3_schools(self):
        for shape, sd, middle in ((8, 0.12, 0.57), (0.5, 0.35, 0.13)):
            x = stats.beta(shape, shape)
            self.assertAlmostEqual(x.std(), sd, 2)
            self.assertAlmostEqual(x.cdf(0.6) - x.cdf(0.4), middle, 2)
        self.assertAlmostEqual(2 / pi * np.arcsin(sqrt(0.6)), stats.beta(0.5, 0.5).cdf(0.6))

    def test_4_ratings(self):
        for a, b, mean, above, places in ((11, 1, 0.917, 0.69, 2), (191, 11, 0.946, 0.992, 3)):
            self.assertAlmostEqual(stats.beta(a, b).mean(), mean, 3)
            self.assertAlmostEqual(stats.beta(a, b).sf(0.9), above, places)
        self.assertAlmostEqual(0.8**10, 0.11, 2)

    def test_5_fit(self):
        x = stats.beta(6, 14)
        self.assertAlmostEqual(x.mean(), 0.3)
        self.assertAlmostEqual(x.var(), 0.01)
        self.assertAlmostEqual(0.21 / 0.25 - 1, -0.16)
        self.assertAlmostEqual(stats.bernoulli(0.3).var(), 0.21)

    def test_6_range(self):
        share = stats.beta(9, 2)
        self.assertAlmostEqual(share.mean(), 0.82, 2)
        self.assertAlmostEqual(share.sf(0.9), 1 - 10 * 0.9**9 + 9 * 0.9**10)
        self.assertAlmostEqual(share.sf(0.9), 0.264, 3)
        sample = np.random.default_rng(1).random((200_000, 10))
        self.assertAlmostEqual(np.mean(np.ptp(sample, axis=1) > 0.9), 0.264, delta=0.005)


class LogNormalDistribution(unittest.TestCase):
    def test_1_answers(self):
        x = stats.lognorm(0.5, scale=exp(2))
        found = [x.median(), x.mean(), x.ppf(0.95)]
        for value, quoted, places in zip(found, [7.39, 8.37, 16.8], [2, 2, 1], strict=True):
            self.assertAlmostEqual(value, quoted, places)
        peak = optimize.minimize_scalar(lambda t: -x.pdf(t), bounds=(1, 20), method="bounded").x
        self.assertAlmostEqual(peak, 5.75, 2)
        self.assertAlmostEqual(x.sf(12), 0.166, 3)

    def test_2_parameters(self):
        x = stats.lognorm(0.427, scale=exp(2.211))
        self.assertAlmostEqual(x.mean(), 10, 1)
        self.assertAlmostEqual(x.var(), 20, delta=0.06)
        self.assertAlmostEqual(10 / sqrt(1 + 20 / 10**2), 9.13, 2)  # median without rounding mu
        self.assertAlmostEqual(log(sqrt(20)), 1.498, 3)
        self.assertAlmostEqual(stats.lognorm(log(sqrt(20)), scale=10).mean(), 30.7, 1)

    def test_3_factors(self):
        first, second = stats.lognorm(0.3, scale=exp(1)), stats.lognorm(0.4, scale=exp(0.5))
        self.assertAlmostEqual(first.mean() * second.mean(), 5.08, 2)
        self.assertAlmostEqual(first.median() * second.median(), 4.48, 2)
        self.assertAlmostEqual(first.median() / second.median(), 1.65, 2)
        self.assertAlmostEqual(first.mean() * second.expect(lambda t: 1 / t), 1.87, 2)
        self.assertAlmostEqual(first.mean() / second.mean(), 1.59, 2)

    def test_4_blood(self):
        s = optimize.brentq(lambda s: stats.lognorm(s).std() / stats.lognorm(s).mean() - 1.5, 0.1, 3)
        self.assertAlmostEqual(s, 1.086, 3)
        median = 20 / stats.lognorm(s).mean()
        self.assertAlmostEqual(median, 11.1, 1)
        self.assertAlmostEqual(exp(s), 2.96, 2)
        np.testing.assert_allclose([median / exp(s), median * exp(s)], [3.7, 32.9], atol=0.06)

    def test_5_steps(self):
        up = np.arange(21)
        value = 100 * 1.1**up * 0.9 ** (20 - up)
        p = stats.binom(20, 0.5).pmf(up)
        self.assertAlmostEqual(value @ p, 100)
        self.assertAlmostEqual(value[10], 90.4, 1)
        self.assertAlmostEqual(value[11], 110.5, 1)
        self.assertAlmostEqual(p[value > 100].sum(), 0.412, 3)
        self.assertAlmostEqual(p[value < 100].sum(), 0.588, 3)

    def test_6_treatments(self):
        a, b = stats.lognorm(0.2, scale=exp(3)), stats.lognorm(0.8, scale=exp(2.9))
        np.testing.assert_allclose(
            [a.median(), b.median(), a.mean(), b.mean()], [20.1, 18.2, 20.5, 25.0], atol=0.05
        )
        self.assertAlmostEqual(b.expect(a.sf), 0.548, 3)


if __name__ == "__main__":
    unittest.main()

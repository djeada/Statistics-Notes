"""Recalculate the numbers quoted in the note on kriging."""

import unittest
from math import exp, sqrt

import numpy as np
from load import ROOT, load
from scipy import optimize, stats
from scipy.spatial.distance import cdist

NOTE = (ROOT / "notes/spatial_statistics/kriging.md").read_text()
note = load("spatial_statistics/kriging")
SITES, Z = note.SITES, note.VALUES
ABC, TARGET = np.array([[0, 0], [1, 0], [0, 1]]), np.array([[0.5, 0.5]])


def cov(a, b):
    """Covariance of the soil itself at two sets of places."""
    return 2.8 * np.exp(-cdist(a, b) / 1.5)


def by_hand(sites, values, targets, trend=1):
    """Second route: generalized least squares for the mean plus the kriged residual, one target at a time.

    trend 0 is the known mean 11.5, 1 a constant, 3 a plane. Returns predictions and variances of the soil itself.
    """
    inverse = np.linalg.inv(cov(sites, sites) + 0.2 * np.eye(len(sites)))
    F = np.column_stack([np.ones(len(sites)), sites])[:, :trend]
    out = []
    for t in np.atleast_2d(targets):
        c0, f0 = cov(sites, t[None])[:, 0], np.array([1, *t])[:trend]
        if trend == 0:
            out.append((11.5 + c0 @ inverse @ (values - 11.5), 2.8 - c0 @ inverse @ c0))
            continue
        info = np.linalg.inv(F.T @ inverse @ F)
        beta = info @ F.T @ inverse @ values
        q = f0 - F.T @ inverse @ c0
        out.append((f0 @ beta + c0 @ inverse @ (values - F @ beta), 2.8 - c0 @ inverse @ c0 + q @ info @ q))
    return np.array(out).T


class Quoted(unittest.TestCase):
    def quoted(self, value, text, where=None):
        """The note contains the sentence, and the value rounds to the number in it."""
        self.assertIn(where or text, NOTE)
        self.assertIn(text, where or text)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(value, float(text), delta=0.501 * 10.0**-digits)


class ThreeSamples(Quoted):
    def test_semivariances(self):
        for h, text in [(1, "1.5624"), (sqrt(2), "1.9093"), (sqrt(0.5), "1.2524")]:
            self.quoted(0.2 + 2.8 * (1 - exp(-h / 1.5)), text)

    def test_weights_minimize_the_variance(self):
        # Free search over the weights of A and B; C gets the rest.
        gamma = np.where(np.eye(3) > 0, 0, 3 - cov(ABC, ABC))
        g0 = 3 - cov(ABC, TARGET)[:, 0]

        def variance(w):
            w = np.append(w, 1 - sum(w))
            return 2 * w @ g0 - w @ gamma @ w

        best = optimize.minimize(variance, [0.3, 0.3], tol=1e-12)
        a, b = best.x
        self.quoted(a, "0.2801")
        self.quoted(b, "0.3600")
        self.quoted(best.fun, "1.380", "=1.2524+0.1276=1.380")
        self.quoted(best.fun - g0[0], "0.1276")
        self.quoted(10 * a + 12 * b + 11 * (1 - a - b), "11.08")
        self.quoted(sqrt(best.fun), "1.17", "The standard deviation is 1.17")
        self.quoted(10 * a + 12 * b + 11 * (1 - a - b) - 1.96 * sqrt(best.fun), "8.8")
        self.quoted(10 * a + 12 * b + 11 * (1 - a - b) + 1.96 * sqrt(best.fun), "13.4")
        self.quoted(a / b, "0.7780")
        self.quoted(2 * 1.56243 - 1.90931, "1.2156")
        weights, multiplier, value = note.ordinary_system(ABC, TARGET)
        np.testing.assert_allclose(
            [*weights, multiplier, value], [a, b, b, best.fun - g0[0], best.fun], atol=1e-4
        )

    def test_code_in_the_note(self):
        code = NOTE.partition("```python\n")[2].partition("```")[0]
        printed = []
        exec(code, {"print": lambda *x: printed.extend(x)})  # noqa: S102
        self.assertIn(f"# {printed[0]:.4f} {printed[1]:.4f}", code)

    def test_table_of_means(self):
        rows = [
            ("simple", 0, "0.26, 0.34, 0.34", "11.11", "1.371"),
            ("ordinary", 1, "0.28, 0.36, 0.36", "11.08", "1.380"),
            ("universal", 3, "0, 0.50, 0.50", "11.50", "1.550"),
        ]
        for kind, terms, weights, prediction, variance in rows:
            (p,), (v,) = by_hand(ABC, Z[:3], TARGET, terms)
            self.quoted(p, prediction, f"| {weights} | {prediction} | {variance} |")
            self.quoted(v + 0.2, variance)
            found = note.krige(ABC, Z[:3], TARGET, kind)
            np.testing.assert_allclose([found[0][0], found[1][0, 0]], [p, v])
            np.testing.assert_allclose(found[2][:, 0], [float(w) for w in weights.split(",")], atol=0.0051)
        self.quoted(note.krige(ABC, Z[:3], TARGET, "simple")[2].sum(), "0.93")

    def test_one_sample(self):
        for r, simple, ordinary in [(0.5, 3, 4), (0, 4, 8)]:
            best = optimize.minimize_scalar(lambda w, r=r: 4 * (1 + w * w - 2 * w * r))
            self.assertAlmostEqual(best.x, r, places=6)
            self.assertAlmostEqual(best.fun, simple)
            self.assertEqual(4 * (1 + 1 - 2 * r), ordinary)

    def test_fitted_curves(self):
        h, gamma, count = note.empirical(SITES, Z)
        for family, prediction, variance in [
            ("exponential", "11.09", "1.30"),
            ("spherical", "11.10", "1.23"),
            ("Gaussian", "11.12", "1.15"),
        ]:
            model, _ = note.fit(h, gamma, count, family)
            w, _, v = note.ordinary_system(ABC, TARGET, model, family)
            self.quoted(w @ Z[:3], prediction, f"| {family} | {prediction} | {variance} |")
            self.quoted(v, variance)


class Arrangements(Quoted):
    def weights(self, sites, model=(0.2, 2.8, 1.5), power=1):
        nugget, sill, scale = model
        c = sill * np.exp(-((cdist(sites, sites) / scale) ** power)) + nugget * np.eye(3)
        c0 = sill * np.exp(-((np.hypot(*sites.T) / scale) ** power))
        inverse = np.linalg.inv(c)
        return inverse @ (c0 + (1 - inverse.sum(axis=0) @ c0) / inverse.sum())

    def test_figure(self):
        twins = self.weights(np.array([[1, 0.1], [1, -0.1], [-1, 0]]))
        np.testing.assert_allclose(twins, note.ordinary_system(note.TWINS, np.zeros((1, 2)))[0])
        self.quoted(twins[0], "0.27", "The twins get 0.27 each and the single one 0.47")
        self.quoted(twins[2], "0.47")
        hidden = self.weights(np.array([[0.5, 0], [1, 0], [-1, 0]]))
        self.quoted(hidden[1], "0.09")
        self.quoted(hidden[2], "0.34")

    def test_negative(self):
        w = self.weights(np.array([[0.5, 0], [1, 0], [-1, 0]]), (0, 3, 1.5), 2)
        self.quoted(w[0], "1.34", "become 1.34, $-0.59$ and 0.26")
        self.quoted(-w[1], "0.59")
        self.quoted(w[2], "0.26")


class WholeField(Quoted):
    def test_target_and_neighborhood(self):
        few, all_ = by_hand(SITES[:5], Z[:5], TARGET), by_hand(SITES, Z, TARGET)
        self.quoted(few[0, 0], "11.75")
        self.quoted(all_[0, 0], "11.72")
        self.assertAlmostEqual(few[1, 0], all_[1, 0], delta=0.002)
        for terms in (0, 1, 3):
            self.quoted(by_hand(SITES, Z, TARGET, terms)[0, 0], "11.72")

    def test_highest_reading(self):
        self.assertEqual(Z.max(), 15.3)
        p, v = by_hand(SITES, Z, SITES[[Z.argmax()]])[:, 0]
        self.quoted(p, "14.7", "is predicted at 14.7 with a standard deviation of 0.40")
        self.quoted(sqrt(v), "0.40")
        # With the whole nugget in the soil the system reproduces the reading.
        w, _, v = note.ordinary_system(SITES, SITES[[Z.argmax()]])
        self.assertAlmostEqual(w @ Z, 15.3)
        self.assertAlmostEqual(v, 0)

    def test_map(self):
        x, y = np.meshgrid(np.linspace(0, 10, 41), np.linspace(0, 8, 33))
        p, v = by_hand(SITES, Z, np.column_stack([x.ravel(), y.ravel()]))
        self.assertAlmostEqual(np.mean(p > 14), 0.01, delta=0.004)
        self.assertAlmostEqual(stats.norm.sf((14 - p) / np.sqrt(v)).mean(), 0.07, delta=0.004)
        self.assertAlmostEqual(sqrt(v.min()), 0.4, delta=0.03)
        self.assertAlmostEqual(sqrt(v.max()), 1.7, delta=0.03)

    def test_square(self):
        # Another grid than in the script, and the block covariances put directly into the system.
        points = np.random.default_rng(5).uniform(0, 1, (1500, 2))
        c0 = cov(SITES, points).mean(axis=1)
        inverse = np.linalg.inv(cov(SITES, SITES) + 0.2 * np.eye(60))
        w = inverse @ (c0 + (1 - inverse.sum(axis=0) @ c0) / inverse.sum())
        own = cov(points, points)
        block = (own.sum() - np.trace(own)) / (1500 * 1499)
        variance = block - 2 * w @ c0 + w @ (cov(SITES, SITES) + 0.2 * np.eye(60)) @ w
        self.assertAlmostEqual(w @ Z, 11.72, delta=0.03)
        self.assertAlmostEqual(sqrt(variance), 0.57, delta=0.03)
        self.assertAlmostEqual(sqrt(by_hand(SITES, Z, points)[1].mean()), 0.93, delta=0.02)
        for text in ("the mean of the point predictions is 11.72", "of about 0.93", "of only 0.57"):
            self.assertIn(text, NOTE)

    def test_far_away(self):
        far = np.array([[7.0, 0.0]])
        p, v = by_hand(SITES[:5], Z[:5], far, 3)[:, 0]
        self.quoted(p, "22.4", "up to 22.4, with a standard deviation of 6.3")
        self.quoted(sqrt(v), "6.3")
        self.assertAlmostEqual(by_hand(SITES[:5], Z[:5], far, 1)[0, 0], 12, delta=0.05)
        self.assertAlmostEqual(by_hand(SITES[:5], Z[:5], far, 0)[0, 0], 11.5, delta=0.1)

    def test_leave_one_out(self):
        # Shortcut: the error of leaving out i is (Qz)_i / Q_ii with the projected inverse Q.
        def errors(nugget, sill, scale):
            inverse = np.linalg.inv(sill * np.exp(-cdist(SITES, SITES) / scale) + nugget * np.eye(60))
            one = inverse.sum(axis=0)
            q = inverse - np.outer(one, one) / one.sum()
            return q @ Z / np.diag(q), 1 / np.sqrt(np.diag(q))

        e, s = errors(0.2, 2.8, 1.5)
        np.testing.assert_allclose([e, s], note.leave_one_out())
        self.quoted(sqrt(np.mean(e**2)), "1.22", "The root mean squared error is 1.22")
        self.quoted(sqrt(np.mean((e / s) ** 2)), "1.01")
        e, s = errors(*note.fit(*note.empirical(SITES, Z))[0])
        self.quoted(sqrt(np.mean(e**2)), "1.23", "we get 1.23 and 1.07")
        self.quoted(sqrt(np.mean((e / s) ** 2)), "1.07")

    def test_rules_without_a_model(self):
        mean, nearest, inverse = [], [], []
        for i in range(60):
            others = [j for j in range(60) if j != i]
            d = np.hypot(*(SITES[others] - SITES[i]).T)
            mean.append(Z[i] - Z[others].mean())
            nearest.append(Z[i] - Z[others][d.argmin()])
            inverse.append(Z[i] - np.average(Z[others], weights=1 / d**2))
        for e, text in [(mean, "1.65"), (nearest, "1.45"), (inverse, "1.29")]:
            self.quoted(sqrt(np.mean(np.square(e))), text)


class Answers(Quoted):
    def test_wrong_weights(self):
        self.quoted(1.1 * 11.5, "12.65")
        self.quoted(0.1 * 11.5, "1.15")

    def test_flat_semivariogram(self):
        for n in (3, 10):
            sites = np.random.default_rng(n).uniform(0, 5, (n, 2))
            w, nu, v = note.ordinary_system(sites, np.zeros((1, 2)), (3, 0, 1))
            np.testing.assert_allclose(w, 1 / n)
            self.assertAlmostEqual(nu, 3 / n)
            self.assertAlmostEqual(v, 3 * (1 + 1 / n))

    def test_two_instruments(self):
        w = np.linalg.solve([[5, 4], [4, 13]], [4, 4])
        np.testing.assert_allclose(w, [36 / 49, 4 / 49])
        self.quoted(10 + w @ [2, -1], "11.39")
        self.quoted(4 - 4 * w.sum(), "0.73")

    def test_gold(self):
        gold = stats.lognorm(0.5, scale=exp(2))
        self.quoted(gold.median(), "7.39")
        self.quoted(gold.mean(), "8.37")


if __name__ == "__main__":
    unittest.main()

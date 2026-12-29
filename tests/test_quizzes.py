"""Check the format of the quizzes and flashcards and recalculate the numbers in them.

The website of the notes reads both folders, so the format is part of the contract:

    #### Q. Question        three or more options "* [ ]" / "* [x]", then "> **Explanation:** ..."
    <details> <summary>Question</summary> answer </details>        below a "##" heading

Each class named after a file yields, for every question or card with numbers in it, the values
calculated here. The shared test compares them with the marked option and with the text, and it
complains about any decimal, fraction or large number in the text that nobody has calculated.
"""

import math
import re
import sys
import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from check_docs import check_note

QUIZZES = sorted((ROOT / "quizzes").glob("*.md"))
DECKS = sorted((ROOT / "flashcards").glob("*.md"))

OPTION = re.compile(r"\* \[([ x])\] (\S.*)")
POSITIONAL = re.compile(
    r"\b(all|none|both|neither) of the (above|options|answers)\b|^(both|neither) [a-e]\b", re.IGNORECASE
)
PLACE = re.compile(r"\b(first|second|third|fourth|last|next) (option|answer|statement)s?\b", re.IGNORECASE)
CARD = re.compile(r"<details>\n<summary>(.+?)</summary>\n\n(.+?)\n\n</details>", re.DOTALL)


def questions(path):
    """The questions of a quiz as dictionaries, or an AssertionError that names the broken one."""
    found = []
    for block in re.split(r"^#### Q\. ", path.read_text(), flags=re.MULTILINE)[1:]:
        parts = [part.strip() for part in re.split(r"\n\s*\n", block.strip())]
        text, options, explanation = "\n\n".join(parts[:-2]), parts[-2], parts[-1]
        lines = [OPTION.fullmatch(line) for line in options.split("\n")]
        assert text and all(lines), f"{path.name}: options of {text[:60]!r}"
        assert explanation.startswith("> **Explanation:** "), f"{path.name}: explanation of {text[:60]!r}"
        assert "\n" not in explanation, f"{path.name}: text after the explanation of {text[:60]!r}"
        found.append(
            {
                "text": text,
                "options": [m[2] for m in lines],
                "right": [i for i, m in enumerate(lines) if m[1] == "x"],
                "answer": explanation.removeprefix("> **Explanation:** "),
            }
        )
    return found


def cards(path):
    return [{"text": q, "answer": a, "options": [], "right": []} for q, a in CARD.findall(path.read_text())]


FRACTION = re.compile(
    r"\\[dt]?frac\{(\d+(?:\.\d+)?)\}\{(\d+(?:\.\d+)?)\}|\\frac(\d)(\d)|(?<![\d.])(\d+(?:\.\d+)?)/(\d+(?:\.\d+)?)(?!\.?\d)"
)
NUMBER = re.compile(r"(?<![\d.])([-\u2212]?)(\d+(?:\.(\d+))?)")


def numbers(text):
    """All numbers in a text as (value, tolerance). A printed decimal stands for its rounding interval."""
    text = re.sub(r"(?<=\d)(?:\{,\}|,)(?=\d{3}(?!\d))", "", text)
    text = re.sub(r"[A-Za-z\\]_(?:\{[^}]*\}|\w)", " ", text)
    found = []

    def fraction(match):
        a, b = [g for g in match.groups() if g]
        found.append((float(a) / float(b), 1e-9))
        return f" {a} {b} "

    rest = FRACTION.sub(fraction, text)
    for sign, digits, decimals in NUMBER.findall(rest):
        value = -float(digits) if sign else float(digits)
        found.append((value, 0.5 * 10 ** -len(decimals) + 1e-9))
    return found


def italics(paragraph):
    """An underscore after a bracket or space opens italics, one before a bracket or space closes them."""
    text = re.sub(r"`[^`]*`", "`", paragraph)
    opening = re.search(r"(?<!\w)_(?=\S)", text)
    return bool(opening and re.search(r"(?<=\S)_(?!\w)", text[opening.end() :]))


def plain(text):
    return re.sub(r"\s+", " ", re.sub(r"[*`]", "", text))


class Numbers:
    """Shared by the classes below. `values` yields (part of the question, marked answer, other numbers)."""

    path = None
    constants = ()  # numbers that need no calculation, such as the level 0.05

    def items(self):
        return questions(self.path) if self.path.parent.name == "quizzes" else cards(self.path)

    def values(self):
        raise NotImplementedError

    def find(self, items, part):
        hits = [item for item in items if part in plain(item["text"])]
        self.assertEqual(len(hits), 1, f"{part!r} must occur in exactly one question")
        return hits[0]

    def test_numbers(self):
        items, checked = self.items(), {}
        for part, answer, others in self.values():
            item = self.find(items, part)
            with self.subTest(part):
                self.assertNotIn(item["text"], checked, "calculated twice")
                known = [float(v) for v in others]
                if answer is not None:
                    answer = [float(a) for a in (answer if isinstance(answer, tuple) else [answer])]
                    known += answer
                    self.check_options(item, answer)
                checked[item["text"]] = known
                self.check_quoted(item["answer"], [float(v) for v in others])
        for item in items:
            with self.subTest(item["text"][:70]):
                self.check_nothing_forgotten(item, checked.get(item["text"], []))

    def check_options(self, item, answer):
        """The marked option, and no other, shows the calculated numbers."""
        for i, option in enumerate(item["options"]):
            printed = numbers(option)
            hit = len(printed) >= len(answer) and all(
                abs(p - a) <= tol for a, (p, tol) in zip(answer, printed)
            )
            self.assertEqual(hit, i in item["right"], f"option {option!r}, calculated {answer}")

    def check_quoted(self, text, values):
        printed = numbers(text)
        for value in values:
            close = [t for t in printed if abs(abs(t[0]) - abs(value)) <= t[1]]
            self.assertTrue(close, f"{value:.6g} is not in the text")

    def check_nothing_forgotten(self, item, known):
        given = [abs(v) for v, _ in numbers(item["text"])] + list(self.constants)
        for value, tolerance in numbers(item["answer"]):
            value = abs(value)
            if value == int(value) and value < 100 or any(abs(value - g) < 1e-9 for g in given):
                continue
            self.assertTrue(
                any(abs(value - abs(k)) <= tolerance for k in known), f"{value:.6g} has not been calculated"
            )


class TestFormat(unittest.TestCase):
    def test_every_file_has_questions(self):
        self.assertEqual(len(QUIZZES), 6)
        self.assertEqual(len(DECKS), 5)
        for path in QUIZZES:
            with self.subTest(path.name):
                self.assertEqual(
                    len(questions(path)), len(re.findall(r"^#+\s*Q\.", path.read_text(), re.MULTILINE))
                )
                self.assertRegex(path.read_text(), r"\A# .+ Quiz\n\nNotes: \[")
        for path in DECKS:
            with self.subTest(path.name):
                self.assertEqual(len(cards(path)), path.read_text().count("<details"))
                self.assertRegex(path.read_text(), r"\A# Quizzes on .+\n\n")

    def test_options(self):
        for path in QUIZZES:
            for item in questions(path):
                with self.subTest(f"{path.stem}: {item['text'][:60]}"):
                    self.assertGreaterEqual(len(item["options"]), 3)
                    self.assertEqual(len(item["right"]), 1)
                    self.assertEqual(len(set(item["options"])), len(item["options"]))
                    self.assertFalse([o for o in item["options"] if POSITIONAL.search(o)])
                    self.assertGreater(len(item["answer"]), 40)
                    self.assertIsNone(PLACE.search(item["answer"]), "the website shuffles the options")

    def test_right_answer_does_not_give_itself_away(self):
        """Neither its length nor its place tells which option is right."""
        for path in QUIZZES:
            items = questions(path)
            longest = 0
            for item in items:
                right = item["options"][item["right"][0]]
                others = [len(plain(o)) for i, o in enumerate(item["options"]) if i not in item["right"]]
                longest += len(plain(right)) > max(others)
                with self.subTest(f"{path.stem}: {item['text'][:60]}"):
                    self.assertLessEqual(len(plain(right)), max(1.35 * max(others), max(others) + 8))
            places = Counter(item["right"][0] for item in items)
            with self.subTest(path.stem):
                self.assertLessEqual(longest / len(items), 0.35)
                self.assertLessEqual(max(places.values()) / len(items), 0.4)

    def test_no_question_twice(self):
        for paths, read in ((QUIZZES, questions), (DECKS, cards)):
            seen = Counter(plain(item["text"]).lower() for path in paths for item in read(path))
            self.assertEqual([text for text, count in seen.items() if count > 1], [])

    def test_cards(self):
        for path in DECKS:
            text = path.read_text()
            self.assertGreater(text.index("<details>"), text.index("\n## "), path.name)
            for item in cards(path):
                with self.subTest(f"{path.stem}: {item['text']}"):
                    self.assertNotRegex(item["text"], r"[$<>\n]")
                    self.assertTrue(item["text"].endswith(("?", ".")))
                    self.assertLessEqual(len(re.findall(r"[.?!:](?=\s|$)", item["answer"])), 6)
                    self.assertNotRegex(item["answer"], r"(?m)^\s*(?:[-*]|\d+\.) ")
                    self.assertNotIn("```math", item["answer"], "the website shows it as code")

    def test_links(self):
        for path in QUIZZES + DECKS:
            for target in re.findall(r"\]\(([^)\s]+)\)", path.read_text()):
                with self.subTest(f"{path.name}: {target}"):
                    self.assertTrue((path.parent / target).is_file())

    def test_formulas(self):
        """GitHub must render every formula, see check_note in tools/check_docs.py.

        The website cannot show ```math fences, and GitHub shows no $$ inside <details>,
        so only inline formulas are left. The links are relative on purpose."""
        for path in QUIZZES + DECKS:
            self.assertNotIn("$$", path.read_text(), path.name)
            for problem in check_note(path):
                if not problem.startswith(("relative link", "headings")):
                    with self.subTest(path.name):
                        self.fail(problem)
            for block in re.split(r"\n\s*\n|\n(?=\* \[)", path.read_text()):
                with self.subTest(f"{path.name}: {block[:60]}"):
                    self.assertFalse(
                        italics(block), "GitHub reads two underscores in this paragraph as italics"
                    )

    def test_italics(self):
        self.assertTrue(italics(r"$\hat{y}_{t}$ and $\hat{y}_{s}$"))
        self.assertTrue(italics(r"$\bar{x}_1$ and $s_{xy}$"))
        self.assertFalse(italics(r"$\hat y_t$ and $s_{xy}$"))
        self.assertFalse(italics(r"$s_{xy}$, $s_x$ and `a_{b} _c_`"))


class TestIntroProbability(Numbers, unittest.TestCase):
    path = ROOT / "quizzes" / "intro_probability.md"

    def values(self):
        coins = list(product("HT", repeat=3))
        yield "two heads when flipping", Fraction(sum(c.count("H") == 2 for c in coins), len(coins)), [3 / 8]
        totals = Counter(map(sum, product(range(1, 7), repeat=2)))
        self.assertEqual((totals[11], totals[12], len(totals)), (2, 1, 11))
        yield "totals 11 and 12", None, [Fraction(totals[11], 36), Fraction(totals[12], 36)]
        teams = len(list(combinations(range(10), 3)))
        yield "10 members", teams, [720, 6, teams, 720 / teams * teams, 720 / 6]
        spread = [stats.binom(n, 0.5).std() for n in (100, 10_000)]
        yield "tossed more and more often", None, [*spread, spread[0] / 100, spread[1] / 10_000, 100, 10_000]
        yield "Four forecasters", None, [0.8, 0.7, 0.4, 0.8 + 0.7 - 0.4, 0.8 + 0.7 - 1, min(0.8, 0.7)]
        yield "has 10 parts", 10 * 0.02, [1 - stats.binom.pmf(0, 10, 0.02), 0.98]
        yield (
            "chosen uniformly between 0 and 1",
            None,
            [stats.uniform.cdf(0.55) - stats.uniform.cdf(0.45), 0.55, 0.45],
        )
        yield "nothing else about these events", None, [1 - 0.8 + 0.8]
        deck = [(rank, suit) for rank in range(13) for suit in range(4)]
        pairs = [(a, b) for a in deck for b in deck if a != b]
        second = Fraction(sum(b[1] == 0 for a, b in pairs), len(pairs))
        seen = [
            Fraction(
                sum(b[1] == 0 for a, b in pairs if (a[1] == 0) == first),
                sum((a[1] == 0) == first for a, b in pairs),
            )
            for first in (True, False)
        ]
        yield "nobody has seen it", second, [*seen, second, 3 / 4]
        yield "Are A and B independent", None, [0.3 * 0.5]
        yield "is $P(A \\cup B)$", 0.3 + 0.6 - 0.3 * 0.6, [0.3 * 0.6, 0.3 + 0.6]
        works = list(product((True, False), repeat=3))
        weight = [math.prod(0.8 if w else 0.2 for w in ws) for ws in works]
        some = sum(p for p, ws in zip(weight, works) if any(ws))
        yield "smoke detectors", some, [0.2, 0.2**3, 0.8**3, 1 - 0.2**2, some]
        two, one = (0.5**2 + 1) / 2, (0.5 + 1) / 2
        yield "heads on both sides", Fraction(5, 6), [one, two, two / one, 0.5 / one, 0.25, 0.5]
        defect = 0.6 * 0.02 + 0.4 * 0.05
        yield "part is defective?", defect, [0.012, 0.020, defect, 0.6, 0.02, 0.4, 0.05, (0.02 + 0.05) / 2]
        yield "came from M2", 0.4 * 0.05 / defect, [1000, 12, 20, 32, 0.4]
        sick, healthy = 0.01 * 0.99, 0.99 * 0.05
        self.assertAlmostEqual(healthy / sick, 5)
        yield "affects 1%", sick / (sick + healthy), [sick, sick + healthy, 0.01, 0.99, 0.05, 0.17]
        yield "positive for 90% of the sick", None, [0.9 / 0.9, 0.9]
        yield "odds of a fault", 400 / 499, [400, 499, 119, 400 / 499, 20 / 119, 40 / 139]
        balls = list(combinations("WWWWWBBB", 2))
        same = sum(a == b for a, b in balls) / len(balls)
        yield "5 white and 3 black", same, [5 / 8, 4 / 7, 3 / 8, 2 / 7, 26 / 56, 20 / 56, (25 + 9) / 64]
        win = sum(Fraction(1, 6) * Fraction(2, 6) ** k for k in range(60))
        yield "A six wins the game", Fraction(1, 4), [win, 1 / 6, 2 / 6, 4 / 6]
        yield "A dart lands", Fraction(1, 4), [1 / 2]
        yield "five doors", Fraction(4, 5), [1 / 5, 4 / 5, 1 / 2]


class TestProbabilityCards(Numbers, unittest.TestCase):
    path = ROOT / "flashcards" / "probability.md"

    def values(self):
        dice = list(product(range(1, 7), repeat=2))
        yield "favourable outcomes", None, [sum(a + b == 11 for a, b in dice) / 36, 36]
        yield "k! in the denominator", None, [len(list(combinations(range(4), 2)))]
        yield "0.7 on Saturday", None, [0.7 + 0.6 - 1]
        yield "at least one of many things", None, [20 * 0.001, 0.001]
        eight = [p for p in dice if sum(p) == 8]
        given = Fraction(sum(a == 3 for a, b in eight), sum(a == 3 for a, b in dice))
        yield "What is conditional probability", None, [len(eight) / 36, given]
        aces = list(combinations(range(52), 2))
        both = Fraction(sum(b < 4 for a, b in aces), len(aces))
        yield "two dependent events both occur", None, [4 / 52, 3 / 51, both, 221]
        yield (
            "P(A given B) and P(B given A)",
            None,
            [given, Fraction(sum(a == 3 for a, b in eight), len(eight))],
        )
        knows = Fraction(1, 3) / (Fraction(1, 3) + Fraction(1, 6))
        blind = Fraction(1, 6) / (Fraction(1, 6) + Fraction(1, 6))
        yield "Monty Hall", None, [knows, blind]
        yield "simply the product", None, [1 / 6, sum(p == (6, 6) for p in dice) / 36, 0.01, 0.01**2]
        yield "determine the joint distribution", None, [0.5 * 0.5, 0.5]
        seven = [p for p in dice if sum(p) == 7]
        self.assertEqual(Fraction(sum(a == 3 for a, b in seven), len(seven)), Fraction(1, 6))
        self.assertNotEqual(Fraction(sum(a == 3 for a, b in eight), len(eight)), Fraction(1, 6))
        yield "at least one success", None, [1 - stats.binom.pmf(0, 4, 1 / 6), 5 / 6, 1 / 6]
        yield "What is the Law of Total Probability", None, [0.6, 0.02, 0.4, 0.05, 0.6 * 0.02 + 0.4 * 0.05]
        anna, ben = np.array([0.05, 0.2, 0.5]), np.array([0.06, 0.25, 0.6])
        self.assertTrue((ben > anna).all())
        self.assertLess(ben @ [0.9, 0.08, 0.02], anna @ [0.6, 0.3, 0.1])
        yield "A test finds 95%", None, [1000, 20, 0.95 * 20, 0.05 * 980, 980, 19 / 68, 68]
        yield "odds form", None, [0.95, 0.05, 0.95 / 0.05, 98 / 2, 19 * 98 / 2 / 19]


class TestProbabilityDistributions(Numbers, unittest.TestCase):
    path = ROOT / "quizzes" / "probability_distributions.md"

    def values(self):
        yield (
            "uniform between 0 and 0.5",
            None,
            [stats.uniform(0, 0.5).cdf(0.3) - stats.uniform(0, 0.5).cdf(0.2), 0.1],
        )
        yield "F(20) = 0.6", 0.9 - 0.6, [1 - 0.9]
        self.assertAlmostEqual(1 - stats.poisson.cdf(2, 4), sum(stats.poisson.pmf(range(3, 60), 4)))
        event = stats.bernoulli(0.2)
        yield "1 if it happens", (event.mean(), event.var()), [event.var(), 0.8]
        yield "Binomial}(10, 0.3)", stats.binom(10, 0.3).stats(), [stats.binom(10, 0.3).var(), 0.7]
        boat = stats.binom(12, 0.9)
        yield "A boat has 10 seats", boat.sf(10), [boat.pmf(11), boat.pmf(12), boat.mean(), 0.1]
        self.assertAlmostEqual(stats.norm(2, 2**0.5).cdf(0), 0.08, places=2)
        yield "mistake with probability 0.001", None, [math.exp(-2), 0.999**2000, 0.999, 2000 * 0.001, 8]
        yield "Calls reach a help desk", None, [60 / 4]
        yield "no call in the next 30 minutes", stats.poisson.pmf(0, 2), [stats.poisson.pmf(0, 4)]
        yield "customers per hour for a year", None, [31 / 12]
        yield "first success occurs on the third trial", stats.geom.pmf(3, 0.2), [0.8, stats.geom.cdf(3, 0.2)]
        none = stats.binom.pmf(0, 100, 0.01)
        sure = next(n for n in range(1, 1000) if 1 - 0.99**n >= 0.95)
        yield "One ticket in 100", 100 * (1 - none), [none, 1 - none, 100 * none, 0.99, sure]
        refusals = stats.nbinom(2, 0.25).mean()
        yield "agrees to an interview", (refusals, refusals + 2), [refusals, 0.75]
        wait = stats.expon(scale=10)
        yield "already waited 20", wait.sf(25) / wait.sf(20), [wait.sf(25), 5 / 10, 25 / 10]
        yield "longer than the mean", 100 * stats.expon.sf(1), [stats.expon.sf(1), stats.expon.median()]
        yield "three lamps", 1 / (3 / 6), [1 / 6, 3 / 6]
        wait = stats.gamma(3, scale=1 / 0.5)
        yield "gamma distribution with shape 3", wait.mean(), [1 / 0.5, 3 * 0.5, wait.var()]
        yield "score above 90", 100 * stats.norm.sf(2), [stats.norm.sf(2)]
        yield "two independent machines", math.hypot(3, 4), [9, 16, 25, 3 + 4]
        yield "nothing about its shape", 100 * (1 - 1 / 2**2), [1 / 4]
        self.assertAlmostEqual(1 / stats.norm.sf(5) / 1e6, 3.5, places=1)
        yield "one day in 3.5 million", None, [2500, 2500 * stats.norm.sf(5)]
        income = stats.lognorm(0.6, scale=math.exp(10))
        self.assertEqual(round(income.median()), 22_026)
        yield (
            "logarithms of the incomes",
            None,
            [income.mean() / income.median(), round(income.mean(), -1), 0.6**2],
        )
        rate = stats.beta(1 + 8, 1 + 2)
        yield "8 of 10 seeds", None, [rate.mean(), 8 / 10]


class TestDescriptiveStatistics(Numbers, unittest.TestCase):
    path = ROOT / "quizzes" / "descriptive_statistics.md"

    def values(self):
        riders = [90] * 90 + [10] * 10
        yield "A railway says", None, [np.mean([90, 10]), np.mean(riders), 0.9, 0.1, 100]
        worst = 100 * math.sqrt(0.25 / 380)
        yield "Survey A mails", None, [100 * (1 - 900 / 10_000), 100 * (1 - 380 / 400), worst, 900]
        data = np.array([2, 3, 3, 4, 48])
        yield "2, 3, 3, 4, 48", (data.mean(), np.median(data)), [data.sum() / 5, 5000]
        yield "mean salary is 4,100", None, []
        points = [80] * 10 + [60] * 30
        yield "all 40 pupils", np.mean(points), [sum(points), 70, (30 * 80 + 10 * 60) / 40]
        factor = stats.gmean([1.6, 0.5])
        yield (
            "A fund gains 60%",
            100 * (1 - factor),
            [1.6, 0.5, 1.6 * 0.5, factor, 100 * np.mean([0.6, -0.5]), 0.9**2],
        )
        yield "60 km at 60 km/h", stats.hmean([60, 120]), [60 / 60 + 60 / 120, 0.5, 120, 90]
        data = np.array([1, 2, 3, 4, 20])
        cost = {c: abs(data - c).sum() for c in np.arange(0, 20.5, 0.5)}
        self.assertEqual(data.mean(), 6)
        yield "absolute distance", min(cost, key=cost.get), [cost[3], cost[6]]
        data = np.array([2, 4, 4, 4, 5, 5, 7, 9])
        yield "2, 4, 4, 4, 5, 5, 7, 9", data.std(), [((data - 5) ** 2).sum(), data.var(), data.std(ddof=1)]
        yield "Elephants", 100 * 3 / 20, [400 / 5000, 3 / 20, 400, 5000]
        celsius = np.array([-5.0, 0, 5])
        yield "Temperatures have", 1.8 * celsius.std(ddof=1), [1.8**2]
        data = [3, 5, 5, 5, 8, 10, 10, 10, 14]
        low, high = np.quantile(data, [0.25, 0.75])
        yield "the largest at 100%", high - low, [low, high, 0.25, 0.75, np.ptp(data)]
        yield "the box reaches from 20 to 30", (44, 50), [30 + 1.5 * 10, 1.5]
        yield "60% of the values are below 30", None, [np.interp(75, [60, 80], [30, 40]), 15 / 20]
        data = np.array([1.0, 2, 3, 4, 5, 6, 7, 8000])
        z = (data - data.mean()) / data.std(ddof=1)
        self.assertLess(z.max(), 7 / math.sqrt(8))
        yield "sample of 8 values", None, [z.max()]
        yield "histogram of ages", None, [40 / 10, 60 / 20]
        win, chance = np.array([1, -99]), np.array([0.99, 0.01])
        self.assertAlmostEqual(win @ chance, 0)
        yield "win 1 euro", None, [0.99, 0.01, win**3 @ chance / (win**2 @ chance) ** 1.5, 0]
        yield "too long on average", math.hypot(2, 1.5), [1.5**2, 1.5**2 + 4, 1.5]
        yield "weighs 36 loaves", None, [2 * math.sqrt(36)]
        yield "standard error of 6", 50 * (6 / 2) ** 2, [9]
        yield "ten complete classes", None, [1 + (30 - 1) * 0.2, 0.2]


class TestDescriptiveCards(Numbers, unittest.TestCase):
    path = ROOT / "flashcards" / "descriptive_statistics.md"

    def values(self):
        x = np.array([18, 21, 23, 24, 26, 28, 31, 34, 40, 55])
        self.assertIn(", ".join(map(str, x)), self.path.read_text())
        yield "What is the mean, and", None, [x.mean(), x.sum()]
        yield "What is the median", None, [np.median(x)]
        wrong = np.where(x == 55, 550, x)
        yield "is typed as 550", None, [x.mean(), wrong.mean(), np.median(wrong)]
        factor = math.sqrt(1.5 * 0.5)
        yield "Prices rise by 50%", None, [1.5, 0.5, 0.75, factor, 100 * (1 - factor)]
        yield "What is the range", None, [np.ptp(x)]
        square = ((x - x.mean()) ** 2).sum()
        yield "calculate the sample variance", None, [square, square / 9, x.var(ddof=1)]
        yield "reported more often than the variance", None, [x.var(ddof=1), x.std(ddof=1)]
        yield "multiply all by 60", None, [60**2]
        yield "What is skewness?", None, [stats.skew(x)]
        self.assertAlmostEqual(stats.kurtosis([-1, 1]), -2)
        value, chance = np.array([-4, 1, 5]), np.array([1 / 3, 1 / 2, 1 / 6])
        self.assertAlmostEqual(value @ chance, 0)
        self.assertAlmostEqual(value**3 @ chance, 0)
        yield "skewness of zero", None, [*chance]
        yield "What is a percentile", None, [np.quantile(x, 0.9)]
        yield "different quartiles", None, [np.quantile(x, 0.9), np.quantile(x, 0.9, method="weibull")]
        low, high = np.quantile(x, [0.25, 0.75])
        yield "interquartile range", None, [low, high, high - low, 550]
        yield "What is a z-score", None, [(85 - 70) / 10]
        yield "in a sample of ten", None, [9 / math.sqrt(10)]
        yield "boxplot rule", None, [high, 1.5 * (high - low), high + 1.5 * (high - low), 1.5]
        fence = stats.norm.ppf(0.75) + 1.5 * (stats.norm.ppf(0.75) - stats.norm.ppf(0.25))
        yield "an outlier rule has flagged", None, [100 * 2 * stats.norm.sf(fence)]
        yield "What does a boxplot show", None, [1.5]


class TestCorrelationAndRegression(Numbers, unittest.TestCase):
    path = ROOT / "quizzes" / "correlation_and_regression.md"

    def values(self):
        yield "have covariance 12", 12 / (3 * 5), [3 * 5]
        x = np.arange(-2, 3)
        self.assertAlmostEqual(stats.pearsonr(x, x**2)[0], 0)
        x, y = np.arange(1, 6), np.array([1, 2, 4, 8, 100])
        self.assertAlmostEqual(stats.spearmanr(x, y)[0], 1)
        yield "values of $y$ are 1, 2, 4, 8", None, [stats.pearsonr(x, y)[0]]
        self.check_selected_applicants()
        slope = 0.5 * 10 / 2
        yield "x and y is 0.5", slope, [10 / 2, 2 / 10, 0.5 * 2 / 10, slope * 0.5 * 2 / 10]
        yield "A fitted line has slope 2.5", 50 + 2.5 * (6 - 4), [50 - 2.5 * 4]
        yield "In a first test", 0.6 * 2, []
        yield "r = -0.6", (-0.6) ** 2, [math.sqrt(1 - 0.36)]
        self.assertAlmostEqual(math.sqrt(5000 / 50), 10)
        yield "10,000 observations", None, [100 * 0.02, 10_000]
        yield "Durbin-Watson", None, [1 - 0.4 / 2]
        yield "measured with an independent random error", 10 * 300 / 400, [400, 0.75]
        yield "The true model is", 2 + 3 * 0.5, []
        vif = 1 / (1 - 0.75)
        yield "explain 75% of the variance", math.sqrt(vif), [vif, 0.25, 1 / 0.25]
        yield "A model with $k = 4$", 1 - (1 - 0.8) * 24 / 20, [0.2, 24 / 20]
        yield "coefficient $\\beta = 0.693$", None, self.doubled_odds()
        odds = math.exp(-1 + 0.5 * 4)
        yield "log-odds $-1 + 0.5x$", odds / (1 + odds), [odds, 1 + odds, 2.72 / 3.72]

    def doubled_odds(self):
        self.assertAlmostEqual(math.exp(0.693), 2, places=3)
        return [2, 0.5, 2 / 3, 0.9, 2 * 9 / (1 + 2 * 9)]

    def check_selected_applicants(self):
        """Selecting on x lowers the correlation: var(x) falls by a factor u, so r' = r sqrt(u) / sqrt(1 - r^2 + r^2 u)."""
        cut = stats.norm.ppf(0.9)
        mills = stats.norm.pdf(cut) / 0.1
        u = 1 + cut * mills - mills**2
        self.assertLess(0.6 * math.sqrt(u) / math.sqrt(1 - 0.36 + 0.36 * u), 0.4)

    def test_group_means_as_regression(self):
        X = np.array([[1, 0, 0], [1, 0, 0], [1, 1, 0], [1, 1, 0], [1, 0, 1], [1, 0, 1]])
        y = np.array([18, 22, 25, 27, 20, 26])
        self.assertTrue(np.allclose(np.linalg.lstsq(X, y, rcond=None)[0], [20, 6, 3]))
        item = self.find(self.items(), "Groups A, B and C")
        self.assertEqual(item["options"][item["right"][0]], "$\\hat{y} = 20 + 6x_1 + 3x_2$")


class TestCorrelationCards(Numbers, unittest.TestCase):
    path = ROOT / "flashcards" / "correlation_and_regression.md"

    def values(self):
        size = np.array([30, 40, 45, 50, 60, 65, 70, 80])
        distance = np.array([1, 4, 2, 5, 4, 3, 5, 8])
        rent = np.array([570, 625, 685, 645, 815, 935, 930, 955])
        line = stats.linregress(size, rent)
        self.assertAlmostEqual(line.slope, 9)
        yield "intercept have a meaning", None, [line.intercept]
        s = math.sqrt(((rent - line.intercept - 9 * size) ** 2).sum() / 6)
        share = 1 / 8 + (60 - size.mean()) ** 2 / (size.var() * 8)
        at_60, t = line.intercept + 9 * 60, stats.t.ppf(0.975, 6)
        bands = [at_60 + sign * t * s * math.sqrt(extra + share) for extra in (0, 1) for sign in (-1, 1)]
        yield "confidence interval for the mean and a prediction", None, bands
        b = np.linalg.lstsq(np.column_stack([np.ones(8), size, distance]), rent, rcond=None)[0]
        yield "coefficient mean in a multiple", None, [b[1], line.slope]
        yield "another predictor is added", None, [b[1], b[2], stats.linregress(size, distance).slope]
        self.assertAlmostEqual(line.slope, b[1] + b[2] * 0.1)
        yield "variance inflation factor", None, [1 / (1 - 0.9), math.sqrt(1 / (1 - 0.9)), 0.9]
        yield "coefficient of determination", None, [0.3, 100 * 0.3**2]
        x = np.arange(1, 11)
        self.assertAlmostEqual(stats.pearsonr(x, x**1.6)[0] ** 2, 0.97, places=1)
        yield "high R² not prove", None, [0.97]
        yield "adjusted R² correct", None, [0.8, 1 - (0.2 / 20) / (1 / 24)]
        double = [2 * p / (1 - p + 2 * p) for p in (0.5, 0.9)]
        yield "coefficient of 0.693", None, [math.exp(0.693), 0.5, 0.9, *double]
        odds = 0.4 / 0.6
        yield "odds ratio of 3", None, [0.4, odds, 3 * odds, 3 * odds / (1 + 3 * odds), 2 / 3 / 0.4]


class TestStatisticalInference(Numbers, unittest.TestCase):
    path = ROOT / "quizzes" / "statistical_inference.md"
    constants = (0.05, 0.95, 1.96, 100, 1000)

    def values(self):
        z = stats.norm
        yield "nine sixes in 24", None, []
        self.assertAlmostEqual(stats.binom.sf(8, 24, 1 / 6), 0.012, places=3)
        yield "$z = -2.5$", 2 * z.cdf(-2.5), [z.cdf(-2.5)]
        yield "reports p = 0.03", 10, []
        yield "1,000 ideas", 100 * 45 / 125, [900, 900 * 0.05, 100 * 0.8, 45 + 80]
        yield "99% instead of 95%", 100 * ((2.576 / 1.960) ** 2 - 1), [2.576 / 1.960, (2.576 / 1.960) ** 2]
        yield "known to be 15", (100 - 5.88, 100 + 5.88), [15 / 5, 1.96 * 3, 95.1, 104.9, 103]
        self.assertAlmostEqual(z.ppf(0.95) * 3, 104.9 - 100, places=1)
        t = stats.t.ppf(0.975, 8)
        self.assertAlmostEqual(t, 2.306, places=3)
        yield "Nine measurements", (20 - t, 20 + t), [3 / 3, 20 - 3 * t, 20 + 3 * t]
        se = math.sqrt(0.4 * 0.6 / 100)
        yield "40 support a proposal", 1.96 * se, [se, 0.6 / 100, 0.4, 0.6, 1.96]
        yield "None of 50", None, [0.95**50, 0.05]
        yield "Instead of 100 bags", None, [1.96]
        yield (
            "margin of at most 3",
            math.ceil((1.96 * 4) ** 2),
            [1.96 * 4, 61.5, math.ceil((1.96 * 8) ** 2), 1.5],
        )
        self.assertAlmostEqual((1.96 * 4) ** 2, 61.5, places=1)
        yield "power 0.80 for a true difference of 5", None, [1 - 0.8]
        n = (1.96 + 0.84) ** 2 * 4
        yield "find a shift of 5", math.ceil(n), [n, 63, math.ceil(1.96**2 * 4)]
        self.assertEqual(math.ceil(2 * (z.ppf(0.975) + z.ppf(0.8)) ** 2 * 4), 63)
        yield "the true difference is 4", z.sf(1.96 - 2) + z.cdf(-1.96 - 2), [1.96 * 2, 1.96 + 0.84, 0.8]
        yield "true difference is 2, and the standard error", 1.96 * 2, [1.96 * 2]
        yield "tests after every tenth", 100 * self.false_alarms_with_ten_looks(), [1 - 0.95**10]
        yield "A sample of 36", 2 / (6 / 6), [2 / 6]
        self.assertAlmostEqual(stats.t.ppf(0.975, 4), 2.776, places=3)
        yield "statistic of the paired t test", 1.5 / (3 / 5), [3 / 5]
        yield "correlation 0.9", math.sqrt(200 - 180), [200, math.sqrt(200)]
        pooled = (9 * 144 + 39 * 16) / 48
        yield (
            "Group A has 10",
            None,
            [math.sqrt(pooled * (1 / 10 + 1 / 40)), math.sqrt(14.4 + 0.4), 144, 14.4, 0.4],
        )
        yield "pooled variance", (10 * 4 + 20 * 10) / 30, [(4 + 10) / 2, math.sqrt(8), 8]
        ts = [0.5 / math.sqrt(2 / n) for n in (20, 80)]
        yield "Two groups of 20", None, [0.5, *ts]
        yield "SSB = 60", (60 / 2) / (270 / 27), [30, 10, 60 / 270]
        yield "Five varieties", math.comb(5, 2), [math.comb(5, 2)]
        yield "total 60", 60 * 50 / 200, [50 / 200]
        yield "30 heads", stats.chisquare([30, 20]).statistic, [25 / 25, stats.chi2.ppf(0.95, 1)]
        yield "50% fall ill", (0.5 / 0.5) / (0.2 / 0.8), [0.2 / 0.8, 0.5 / 0.2, 0.5, 0.2, 0.8]
        yield "Ten independent tests", 1 - 0.95**10, [0.95**10, 1 - 0.95**10, 10 * 0.05]
        p = np.array([0.010, 0.014, 0.030, 0.040])
        yield "0.010, 0.014", self.rejections(p), [0.05 / 4, 0.05 / 3, 0.05 / 2]
        p = np.array([0.001, 0.012, 0.031, 0.038, 0.300])
        yield "0.001, 0.012", self.rejections(p)[2], [k * 0.01 for k in range(1, 6)]
        yield "20,000 genes", None, [20_000 * 0.05]
        yield "same p-value", 100 * 0.05 / 10, [0.05 / 10, 0.995, 1 - 0.995**10]
        yield "treated as independent", None, [200]
        self.assertAlmostEqual(stats.binom.sf(8, 12, 0.5), 0.07, places=2)
        # The club prior of the note, Beta(12, 12), gives 85%, the flat one 95%; Beta(5, 5) lies between.
        self.assertAlmostEqual(stats.beta(5 + 9, 5 + 3).sf(0.5), 0.90, places=1)

    def rejections(self, p):
        """How many of the ascending p-values Bonferroni, Holm and Benjamini-Hochberg reject at 0.05."""
        m, rank = len(p), np.arange(1, len(p) + 1)
        holm = np.minimum.accumulate(p <= 0.05 / (m - rank + 1)).sum()
        below = rank[p <= 0.05 * rank / m]
        return (p <= 0.05 / m).sum(), holm, below.max()

    def false_alarms_with_ten_looks(self):
        steps = np.random.default_rng(1).normal(size=(100_000, 10)).cumsum(axis=1)
        z = np.abs(steps) / np.sqrt(np.arange(1, 11))
        return (z > 1.96).any(axis=1).mean()

    def test_variance_ratio_of_skewed_data(self):
        x = np.random.default_rng(2).exponential(size=(2, 2000, 200))
        ratio = x[0].var(axis=1, ddof=1) / x[1].var(axis=1, ddof=1)
        p = stats.f.cdf(ratio, 199, 199)
        self.assertGreater((np.minimum(p, 1 - p) < 0.025).mean(), 0.2)


class TestInferenceCards(Numbers, unittest.TestCase):
    path = ROOT / "flashcards" / "statistical_inference.md"
    constants = (0.05, 0.5, 1.96, 100, 250)

    def values(self):
        t = stats.t.ppf
        yield "a test statistic measure", None, [(52 - 50) / (6 / 6)]
        yield "one-sided test justified", None, [2 * 5]
        yield "95% interval for a mean", None, [t(0.975, 8), 20 - t(0.975, 8), 20 + t(0.975, 8)]
        yield "t quantile larger", None, [t(0.975, 4), stats.norm.ppf(0.975), t(0.975, 99)]
        yield "connection between a 95% interval", None, [0.4, 3.2]
        yield "type I error", None, [100 * 0.05]
        yield "level is lowered", None, [0.01]
        looks = TestStatisticalInference.false_alarms_with_ten_looks(self)
        yield "test again and again", None, [100 * looks]
        ways = sum(math.comb(16, k) for k in range(12, 17))
        yield "What is a p-value?", None, [ways, 2**16, ways / 2**16, 100 * ways / 2**16]
        self.assertAlmostEqual(900 * 0.05 + 100 * 0.8, 125)
        yield "Is the p-value the probability", None, [900, 1000, 0.8, 900 * 0.05, 125, 100 * 45 / 125]
        yield "mean a large effect", None, [200_000, 0.3, 0.001]
        yield "law of nature", None, [0.049, 0.051]
        yield "power of a test?", None, [0.8]
        n = 2 * (stats.norm.ppf(0.975) + stats.norm.ppf(0.8)) ** 2 * 10**2 / 5**2
        yield "How many patients per group", None, [0.8, math.ceil(n)]
        yield "significant result exaggerate", None, [1.96 * 2]
        yield "run many tests", None, [100 * (1 - 0.95**m) for m in (10, 20)]
        yield "Bonferroni", None, [0.05 / 10]
        yield "chi-square test compare", None, [25 / 25, stats.chisquare([30, 20]).statistic]


class TestTimeSeries(Numbers, unittest.TestCase):
    path = ROOT / "quizzes" / "time_series.md"
    constants = (0.5, 0.2, 0.95, 1.96)

    def values(self):
        factor = 1 + 2 * sum(0.6**h for h in range(1, 200))
        self.assertAlmostEqual(factor, (1 + 0.6) / (1 - 0.6))
        yield "$0.6^h$", None, [0.6, factor, math.sqrt(factor)]
        yield "$x_t = 0.4 + x_{t-1} + w_t$", None, [0.4]
        yield "Which process is stationary", None, [0.8]
        yield "rose from 100 to 105", 105, []
        yield "nine days ahead", 4 * 3, [3]
        self.assertAlmostEqual(self.acf([1, -1])[1], -0.5)
        yield "For 100 values", -0.31, [1 / 10, 1.96 / 10]
        yield "$x_t = -0.5x_{t-1} + w_t$", ((-0.5) ** 2, (-0.5) ** 3), [0.25, 0.125]
        yield "$\\phi = 0.7$", 0, [0.49, 0.7]
        yield "$x_t = w_t + 2w_{t-1}$", self.acf([1, 2])[1], [2 / 5]
        self.assertAlmostEqual(self.acf([1, 0.5])[1], 2 / 5)
        yield "$x_t = 6 + 0.4x_{t-1} + w_t$", 6 / 0.6, [0.6, 6 / 0.6]
        yield "$\\sigma_w^2 = 16$", 16 / (1 - 0.36), [0.6, 0.36, 16 / 0.4]
        yield "Today's value is 18", 10 + 0.5**2 * 8, [14, 8]
        yield "stationary AR(2)", None, self.sizes_of_sums()
        x = np.array([5, 9, 12, 20])
        yield "The series is 5, 9, 12, 20", np.diff(x, 2)[-1], [8, 3, x[-1] - x[-3]]
        yield "How many values are lost", len(self.product([1, -1], [1, 0, 0, 0, -1])) - 1, [12 + 1]
        yield "$\\theta = -0.7$", 1 - 0.7, [1 - 0.7]
        rho = self.acf(self.product([1, -0.4], [1] + [0] * 11 + [-0.8]))
        yield "$(1 + \\theta B)", tuple(h for h in range(1, 14) if abs(rho[h]) > 1e-9), [13]
        yield "Model A has 3 parameters", (420 + 6, 418 + 10), [420, 426, 418, 428]
        yield "summer peak of a shop", None, [100 * 10 / 50]
        self.assertEqual(10 / 50, 30 / 150)
        yield "seasonal factors are 1.5", (60 / 1.5, 30 / 0.6), [60 / 1.5, 30 / 0.6, 1.5, 0.6]
        yield "last twelve months", None, [np.arange(12).mean()]
        yield "9-day moving average", None, [self.acf([1] * 9)[1], 8 / 9]
        yield "$\\alpha = 0.2$", 50 + 0.2 * 10, [10, 50 + 0.8 * 10, 0.8]
        yield "$\\alpha = 0.5$", 0.5 * 0.5**2, [0.25, 0.125]
        error = np.array([10, 12, 8]) - np.array([11, 10, 8])
        rmse = math.sqrt((error**2).mean())
        yield "Actual values are", (abs(error).mean(), rmse), [5 / 3, rmse]
        yield "MASE", 6 / 4, [6 / 4]
        yield "MAPE", self.best_for_mape(), [100 * v for v in (100 / 150, 1 / 3, 2 / 3, 1)] + [100 / 150, 150]
        yield "96 of 100", None, [20]
        yield "gains 20%", 100 * (1.2 * 0.8 - 1), [1.2, 0.8, 0.96]
        yield "GARCH", 0.1 + 0.1 * 16 + 0.85 * 2, [0.1, 0.85, 3.4, 0.1 / (1 - 0.95)]
        yield "Kalman filter", 20 + 0.25 * 4, [4 / (4 + 12), 0.75 * 4]
        yield "$k = 52$", 364 / 52, [364 / 52, 52 / 364]

    def product(self, a, b):
        return np.convolve(a, b)

    def acf(self, weights):
        """Autocorrelations of a moving average with these weights of the shocks, from lag 0 on."""
        gamma = np.correlate(weights, weights, "full")[len(weights) - 1 :]
        return gamma / gamma[0]

    def sizes_of_sums(self):
        pairs = [(1.3, -0.7), (0.7, 0.4), (0.5, 0.5), (0.2, -1.1)]
        stationary = [max(abs(np.roots([1, -a, -b]))) < 1 - 1e-9 for a, b in pairs]
        self.assertEqual(stationary, [True, False, False, False])
        return [1.3, 1.3 - 0.7, 0.7 + 0.4]

    def best_for_mape(self):
        grid = np.arange(1, 301)
        return grid[np.argmin(abs(50 - grid) / 50 + abs(150 - grid) / 150)]

    def test_product_noise(self):
        z = np.random.default_rng(3).normal(size=400_001)
        w = z[1:] * z[:-1]
        self.assertAlmostEqual(np.corrcoef(w[1:], w[:-1])[0, 1], 0, places=2)
        self.assertGreater(np.corrcoef(w[1:] ** 2, w[:-1] ** 2)[0, 1], 0.2)

    def test_only_one_process_is_stationary(self):
        """Mean and variance of the four options at the times 10 and 1000."""
        mean = {
            "trend": lambda t: 5 + 0.8 * t,
            "walk": lambda t: 0,
            "sum": lambda t: 5,
            "growing": lambda t: 5,
        }
        var = {"trend": lambda t: 1, "walk": lambda t: t, "sum": lambda t: 1.64, "growing": lambda t: t**2}
        still = [k for k in mean if mean[k](10) == mean[k](1000) and var[k](10) == var[k](1000)]
        self.assertEqual(still, ["sum"])


class TestTimeSeriesCards(Numbers, unittest.TestCase):
    path = ROOT / "flashcards" / "time_series_analysis.md"
    constants = (1.96, 0.5)

    def values(self):
        yield "multiply trend and season", None, [1.2]
        self.assertAlmostEqual(TestTimeSeries.acf(self, [1, -1])[1], -0.5)
        yield "band in a plot", None, [1.96 / math.sqrt(100), 100]
        yield "partial autocorrelation add", None, [0.7, 0.7**2]
        self.assertAlmostEqual(*[TestTimeSeries.acf(self, [1, theta])[1] for theta in (0.5, 2)])
        yield "create cycles", None, [8 / 9, TestTimeSeries.acf(self, [1] * 9)[1]]
        yield "seasonal ARIMA model add", None, [1 + 12]
        yield "seasonally adjusted", None, [1.5, 0.6, 60 / 1.5, 30 / 0.6]
        yield "exponential smoothing learn", None, [0.2, 50 + 0.2 * 10]
        yield "forecast far ahead", None, [10 + 8 * 0.5**h for h in (1, 2, 3)]
        yield "MAE and RMSE", None, [1, math.sqrt(5 / 3)]
        yield "MAPE mislead", None, [100 * 50 / 50, 100 * 50 / 100]
        yield "MASE", None, [1.5]


if __name__ == "__main__":
    unittest.main()

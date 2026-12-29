# Multiple Comparisons: Exercises

These problems belong to the note [Multiple Comparisons](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/hypothesis_testing_and_confidence_intervals/multiple_comparisons.ipynb).

## 1. Five hundred clean athletes

At a championship 500 athletes are tested for doping. The test accuses a clean athlete with probability 0.002. Suppose all are clean. How many false accusations do you expect, and what is the probability of at least one? Which error rate per test would keep this probability at 5%, exactly and according to Bonferroni?

<details>
<summary>Solution</summary>

One expects $500\cdot0.002=1$ false accusation. The probability of at least one is $1-0.998^{500}=0.63$, if the tests are independent.

The exact condition is $(1-a)^{500}=0.95$, so $a=1-0.95^{1/500}=0.0001026$. Bonferroni gives $0.05/500=0.0001$. The simple rule loses almost nothing, and it holds even if the tests are not independent.

A test that is wrong only once in 500 cases sounds reliable, and for a single suspect it is. For a whole championship it is not. In practice a second sample is analyzed with another method instead.

</details>

## 2. Five ways of teaching

Five new teaching methods are compared with the usual one. The p-values are 0.003, 0.012, 0.018, 0.040 and 0.30. Which methods does each procedure declare different at the level 0.05: Bonferroni, Holm and Benjamini-Hochberg? Also give the adjusted p-values of Holm.

<details>
<summary>Solution</summary>

*Bonferroni* compares all with $0.05/5=0.01$ and rejects only the first.

*Holm* uses the thresholds 0.01, 0.0125, 0.0167, 0.025 and 0.05. The first two pass, $0.018$ exceeds 0.0167, and the procedure stops with two rejections.

*Benjamini-Hochberg* uses 0.01, 0.02, 0.03, 0.04 and 0.05. The largest rank at or below its threshold is the fourth, $0.040\leq0.04$, so four are rejected.

For Holm's adjusted p-values multiply by 5, 4, 3, 2 and 1. This gives 0.015, 0.048, 0.054, 0.080 and 0.30. Such a value must never be smaller than the one before it. Otherwise it is raised to that one, which is not needed here. Comparing the adjusted values with 0.05 gives the same two rejections, and the reader can use another level without a new calculation.

</details>

## 3. The fund that beats the market

An advertisement says: "Our fund did better than the market in nine of the last ten years. By luck alone the probability of this is 1%." The company offers 200 funds. Check the 1%, and calculate what you would expect if all 200 fund managers simply tossed coins. How could the claim be tested fairly?

<details>
<summary>Solution</summary>

For one manager who tosses coins the probability of nine or ten good years is $(10+1)/1024=0.011$. The advertisement is right about that.

But among 200 such managers $200\cdot0.011=2.1$ reach this result on average, and the probability that at least one does is $1-(1-0.011)^{200}=0.88$. The company would nearly always have a fund to advertise. The relevant question is not how lucky this fund was, but how lucky the luckiest of 200 is.

The fair test uses years that played no part in the choice. Name the fund today and count its good years from now on. Then $m=1$.

</details>

## 4. The best of twenty advertisements

Twenty versions of an advertisement are shown to 1,000 people each. All of them have the same true click rate of 5%, but nobody knows that. The version with the most clicks is chosen. Which click rate will the report show for it? Simulate it, and explain the result with the standard error.

<details>
<summary>Solution</summary>

```python
import numpy as np

rng = np.random.default_rng(2)
clicks = rng.binomial(1000, 0.05, size=(20_000, 20))
print(f"best of 20: {clicks.max(axis=1).mean() / 1000:.3f}")
```

```text
best of 20: 0.063
```

The standard error of a click rate is $\sqrt{0.05\cdot0.95/1000}=0.0069$. The largest of 20 independent normal values lies on average 1.87 standard deviations above the center, and $0.05+1.87\cdot0.0069=0.063$.

So the winner seems to be a quarter better than the rest, and there is nothing to it. A correction of the p-values guards against declaring the winner significant. It does not repair the *estimate*, which is too high even if the winner really is the best. Only new data give an unbiased click rate.

</details>

## 5. One family or twelve?

Decide in each case whether the tests form one family that needs a correction, and which kind.

(a) A website changes twelve unrelated things in a year. Each change is tested with its own visitors and kept if $p\leq0.05$.

(b) Twelve versions of the same button are compared with the old one, and the best is to be kept if it is significant.

(c) A trial has one main question and, as announced in the plan, eleven others "for later studies".

<details>
<summary>Solution</summary>

(a) Each decision stands on its own, and a false alarm in March does not make the test in June worse. One can defend testing each at 5%. But among the changes that are kept, the share of useless ones may be large. If this matters, Benjamini-Hochberg over the year is reasonable.

(b) This is one family. There is a single decision, "is there a better button?", and any of twelve false alarms would lead to a wrong yes. Use Holm.

(c) The main question needs no correction, because it was named beforehand. The eleven others are a search. Report them with their number, perhaps with Benjamini-Hochberg, and do not advertise with them.

There is no formula for the family. Ask which wrong conclusion you want to avoid, and count all tests that could lead to it.

</details>

## 6. How to rescue the mood

In the note, the supplement's effect on mood ($p=0.041$, rank 7 of 10) survives no correction. The company now adds 90 more outcomes for which the effect is certain, such as "the level of the supplement in the blood on day 1, on day 2, ...", all with tiny p-values. What do Benjamini-Hochberg and Holm say about mood now?

<details>
<summary>Solution</summary>

Mood now has rank 97 of 100, and its Benjamini-Hochberg threshold is $97\cdot0.05/100=0.0485$. Since $0.041$ is below it, mood is rejected. The company has got what it wanted.

The procedure keeps its promise. It limits the *share* of false discoveries in the whole list, and one false item among 97 is a small share. The 90 trivial discoveries have paid for the doubtful one.

Holm is not deceived. After the 90 certain rejections ten hypotheses are left, and the threshold for the smallest of them is $0.05/10$, exactly as before. Again three of the ten are rejected, and mood is not. The promise "no false alarm at all" cannot be diluted. When you read a false discovery rate, ask what else was on the list.

</details>

## 7. Is Bonferroni too careful?

Bonferroni's bound adds up probabilities. For independent tests the true error rate is slightly below $\alpha$. Show that without assumptions about the dependence the bound cannot be improved. Take $U$ spread evenly between 0 and 1 and let the p-value of test $i$ (for $i=0,1,\ldots,m-1$) be the part of $U+i/m$ after the decimal point. What happens at the other extreme, when all $m$ tests are copies of one?

<details>
<summary>Solution</summary>

Shifting $U$ by a constant and wrapping it around at 1 leaves it evenly spread, so each of these p-values is a valid one under $H_0$. Test $i$ rejects at the level $\alpha/m$ if $U+i/m$ lies in the first $\alpha/m$ after a whole number. For different $i$ these are different pieces of the interval from 0 to 1, each of the length $\alpha/m$, and they do not overlap. So at most one test rejects at a time, and

```math
P(\text{at least one false alarm})=m\cdot\frac\alpha m=\alpha .
```

The bound is reached, and any larger threshold would break the promise in this case.

If all tests are copies of one, they reject together, and the error rate is only $\alpha/m$. Here Bonferroni gives away most of the level. Real tests lie in between.

</details>

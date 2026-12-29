# Null Hypothesis and P-value

A friend claims that she can tell expensive bottled water from tap water. You pour 16 glasses behind a screen and toss a coin for each one to decide what goes in. She names 12 of them correctly. (The tasting is invented.) Is that skill or luck?

We cannot calculate what a person with "some skill" would achieve, as long as nobody says how much skill. But we know precisely what somebody achieves who tastes nothing at all. For that person every glass is a coin toss. So we turn the question around: how often would pure guessing give a result as good as hers? The answer is the *p-value*, and here it is about 4%.

## The hypothesis that makes predictions

The statement that is put to the test is the *null hypothesis*, $H_0$. Here it says that each answer is right with probability $p_0=0.5$, independently of the others. The *alternative hypothesis* $H_1$ says what we would conclude instead, in this case that the probability is larger than 0.5.

Both are statements about the process that produces the data, not about the data. "She was right 12 times" is an observation, and nobody doubts it. "She is right half of the time in the long run" is a hypothesis.

The two are not treated alike. $H_0$ is usually the less exciting claim: no skill, no effect, no difference, the value on the label. What qualifies it is that it is exact. It fixes the distribution of the number of correct glasses, so it can come into conflict with the data. "She has some skill" is compatible with 9 correct glasses and with 15.

## Ten thousand people who only guess

Let the computer play 10,000 guessers, each with 16 glasses.

```python
import numpy as np

rng = np.random.default_rng(4)
right = rng.integers(0, 2, (10_000, 16)).sum(axis=1)   # 1 = named correctly
print(np.sum(right >= 12))   # 401
```

![Histogram of correct glasses among 10,000 simulated guessers, centered at 8, with the 401 people who have 12 or more marked in red](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/null_hypothesis_guessers.svg)

The picture shows the *null distribution*: the results that occur when $H_0$ is true. Most guessers get 6 to 10 glasses right. But 401 of the 10,000, or 4.0%, do at least as well as your friend.

In this case no simulation is needed. The 16 glasses can be named rightly or wrongly in $2^{16}=65{,}536$ ways, all equally likely for a guesser. The number of ways with 12 or more right is

$$
\binom{16}{12}+\binom{16}{13}+\binom{16}{14}+\binom{16}{15}+\binom{16}{16}=1820+560+120+16+1=2517 .
$$

So the p-value is $2517/65{,}536=0.0384$. SciPy finds the same with `stats.binomtest(12, 16, alternative="greater").pvalue`.

In general, choose a statistic $T$ whose large values speak against $H_0$, here the number of correct glasses, and let $t$ be its observed value. Then

$$
\text{p-value}=P(T\geq t\mid H_0).
$$

It is the probability, calculated as if $H_0$ were true, of a result at least as extreme as the one observed.

Why "at least"? The probability of *exactly* 12 is 0.028. But a single result can be improbable without being strange. In 10,000 glasses, exactly 5,000 right answers have a probability of only 0.008, and nothing could look more like guessing. What counts is how far out in the distribution the result lies.

## One side or both

What if your friend had been right only 4 times? That is just as far from 8, and one might wonder whether she can taste the difference but confuses the names. If we would take this as evidence too, results of 4 or fewer also count as extreme, and the *two-sided* p-value is $2\cdot0.0384=0.0768$.

So the same 12 glasses give 0.038 or 0.077, depending on the question. Neither is wrong, but the question must be settled before the tasting. Someone who looks at the result first and then picks the side that fits will find "a one-sided p-value of at most 0.0384" among guessers in 7.7% of the cases, not in 3.8%. If nobody has written down in advance why only one direction matters, use the two-sided value.

For skewed null distributions there is more than one way to define the other side. Question 4 has an example.

## Under the null hypothesis every p-value is equally likely

A decision needs a threshold, the *level* $\alpha$, commonly 0.05. If the p-value is at most $\alpha$, we *reject* $H_0$ and call the result *statistically significant*. How often will this happen to people who only guess?

Suppose first that $T$ is continuous, and let $F$ be its distribution function under $H_0$. The p-value of an observed $t$ is $1-F(t)$. It is at most $u$ if $F(t)\geq1-u$, that is, if $t$ lies beyond the point where $F$ reaches $1-u$. By the definition of $F$, the probability of landing beyond that point is $u$. Hence

$$
P(\text{p-value}\leq u\mid H_0)=u\qquad\text{for every }u\text{ between 0 and 1.}
$$

When $H_0$ is true, the p-value is spread evenly between 0 and 1. A value between 0.04 and 0.05 is exactly as likely as one between 0.64 and 0.65. This is the reason why the threshold $\alpha$ is also the rate of false alarms, the *type I error* rate: if there is nothing to find, a test at the level 0.05 cries wolf in 5% of all cases.

![Chance of a p-value below each threshold: the diagonal for a continuous statistic under the null hypothesis, a staircase below it for 16 glasses, and a curve far above it for a person with an 80% hit rate](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/null_hypothesis_uniform.svg)

Counts jump, so for the 16 glasses the line becomes a staircase that touches the diagonal but never crosses it. With 12 correct glasses the p-value is 0.038, with 11 it is already 0.105. There is nothing in between, and the test at the level 0.05 in truth has a false alarm rate of 3.8%.

The blue line belongs to a person who names 80% of the glasses correctly. For her, small p-values are common, and the test finds her in 80% of the cases. This probability is called *power*. The note on [type I and type II errors](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.md) shows how to plan for it.

## It is not the probability that she is guessing

The p-value of 0.038 invites the sentence "the probability that she only guesses is 3.8%". This is wrong, and by a wide margin. The p-value starts from the assumption that she guesses. It cannot say how likely that assumption is.

Imagine that 1,000 people make the same claim. Suppose that 100 of them really have a hit rate of 80% and the other 900 deceive themselves. Of the 900 guessers, $900\cdot0.0384\approx35$ will name 12 or more glasses correctly. Of the 100 tasters, $100\cdot0.798\approx80$ will.

![A thousand dots for a thousand people: 35 of the 900 guessers and 80 of the 100 tasters have 12 or more correct glasses](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/null_hypothesis_thousand.svg)

So of the 115 people with a significant result, 35 are guessers, which is 30%. If only 10 of the 1,000 can taste the difference, it is 83%. For your friend, who had exactly 12 right and not more, the outlook is worse still. This happens to about 25 of the 900 guessers and to 20 of the 100 tasters. Among people with her result, more than half are guessing.

These percentages depend on how common the skill is, and the 16 glasses contain no information about that. Whoever wants the probability of a hypothesis has to supply this number and use [Bayes' theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/bayes_theorem.md).

## It is not the size of the effect

A p-value mixes two things, how large the effect is and how much data there is. The next figure separates them. For four results it shows the hit rate, a [95% confidence interval](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md) and the two-sided p-value.

![Hit rates with 95% intervals: wide intervals for 12, 11 and 8 of 16, and a very short one just above 50% for 5,100 of 10,000](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/null_hypothesis_results.svg)

A person with 5,100 correct answers in 10,000 glasses has the smallest p-value of the four, 0.047, and is almost certainly useless as a taster: the hit rate lies between 50.0% and 52.0%. With 12 of 16 the two-sided p-value is larger, but the hit rate could be anything up to 93%. Report the estimate and its interval. The p-value alone does not tell which of the two cases is on the table.

Compare the first two lines as well. In the one-sided test, 12 correct glasses are significant with 0.038, and 11 are not, with 0.105. The two people differ by a single glass. "One result is significant and the other is not" does not mean that the results differ from each other.

## A large p-value does not prove the null hypothesis

Now take a person who gets 8 of 16 right. The two-sided p-value is 1, the largest there is. Have we shown that she cannot taste anything?

No. The interval runs from 25% to 75%. A hit rate of 70% would be quite a talent, and it is compatible with this result. We say that $H_0$ is *not rejected*. We do not say that it is accepted. A small experiment rejects little, whatever the truth is.

That a difference is absent can still be supported, but this takes another question and more data. First decide which hit rates are too close to 50% to matter, say 45% to 55%. Then collect enough data for the whole confidence interval to fit into this range. If half of the answers are right, the margin $1.96\cdot0.5/\sqrt n$ must be at most 0.05, which requires

$$
n\geq\left(\frac{1.96\cdot0.5}{0.05}\right)^2=384.2,
$$

so at least 385 glasses instead of 16. This is the idea of an *equivalence test*. And 385 is only the lower limit. With so few glasses the interval fits only if exactly half of the answers are right, and one or two lucky guesses push it over the edge. If somebody who really tastes nothing is to pass with a probability of 90%, about 1,300 glasses are needed. It takes a lot of data to show that nothing is there.

## What exactly is rejected

$H_0$ is more than "she cannot taste it". It is the whole model that produced the null distribution: 16 independent answers, each right with probability 0.5. A small p-value says that this package fits the data badly, and any part of it may be to blame. Perhaps the bottled water came from the fridge. Then your friend beats the coin and still cannot taste the difference. The test cannot see that. The screen, the coin and glasses of equal temperature can.

The coin has a second merit. Because it decided what went into each glass, we *know* that a guesser is right with probability 0.5, whatever habits she has. When $H_0$ is not secured by such a design, its distribution has to be assumed, and the p-value is only as good as the assumption. [Lesson 18](https://github.com/djeada/Statistics-Notes/blob/main/course/18-permutation-tests/theory.md) of the course uses the same idea to compare two groups without assuming a normal distribution. The note on [hypothesis testing](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/hypothesis_testing.md) carries on from here with the complete procedure and with tests for other kinds of data.

## Questions

**1.** In R. A. Fisher's famous example (*The Design of Experiments*, 1935) a lady says that she can taste whether the milk or the tea was poured first. She gets eight cups, four of each kind, and she knows that there are four of each. What is the p-value if she sorts all cups correctly? And if she mistakes one cup of each kind?

<details>
<summary>Answer</summary>

She has to pick the four "milk first" cups, and there are $\binom84=70$ ways to pick four of eight. Only one is right, so the p-value is $1/70=0.014$. With three of the four right there are $\binom43\binom41=16$ ways. Together with the perfect one this gives $17/70=0.243$. The glasses in our tasting were filled independently, so there the binomial distribution was the right one. The design decides which null distribution applies.

</details>

**2.** A coin shows 4 heads in 10 tosses. The probability of exactly 4 heads with a fair coin is 0.205. Why is the two-sided p-value 0.754 and not 0.205?

<details>
<summary>Answer</summary>

Because all results at least as far from 5 count: 0 to 4 heads and 6 to 10 heads. Only the result 5 is left out, and it has probability $252/1024=0.246$. So the p-value is $1-0.246=0.754$. Three out of four times a fair coin does something at least this uneven.

</details>

**3.** A laboratory carries out 200 independent tests in a year, and unknown to everybody all null hypotheses are true. The statistics are continuous. How many p-values do you expect below 0.05, how many between 0.04 and 0.05, and how many above 0.9?

<details>
<summary>Answer</summary>

The p-values are spread evenly, so one expects $200\cdot0.05=10$, $200\cdot0.01=2$ and $200\cdot0.1=20$. Ten significant results from nothing at all: the note on [multiple comparisons](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md) is about this problem.

</details>

**4.** In a *triangle test* each round has three glasses, one of which is different, and the taster has to find it. A guesser succeeds with probability $1/3$. Someone succeeds in 10 of 16 rounds. The one-sided p-value is 0.0159. Why is there no unique two-sided one?

<details>
<summary>Answer</summary>

The null distribution is skewed, so "equally extreme on the other side" can be read in two ways. Doubling the tail gives 0.032. One can also add up all results that are at most as probable as the observed one. On the left only the result 0 qualifies, and the sum is 0.0175. This second version is what `stats.binomtest` calculates. For a symmetric distribution both agree. In a triangle test the one-sided question is the natural one anyway.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/hypothesis_testing_and_confidence_intervals/null_hypothesis.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/hypothesis_testing_and_confidence_intervals/null_hypothesis.ipynb).

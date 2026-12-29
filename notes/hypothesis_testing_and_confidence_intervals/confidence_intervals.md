# Confidence Intervals

A machine fills coffee into bags labeled 250 g. You put ten bags on the kitchen scale and note their weights in grams (the numbers are made up):

249.6, 246.2, 251.0, 248.2, 243.8, 250.3, 247.4, 251.6, 246.1, 249.8

Their mean is 248.4 g. But you wanted to know about the thousands of bags that the machine fills, and nobody has weighed those. Ten other bags would have given another mean. So what does 248.4 g tell us about the mean of all bags? Could that still be 250 g?

A confidence interval answers with a range, here from 246.6 to 250.2 g. The idea behind it is simple. We cannot say how far *this* sample mean is off, but we can work out how far the means of ten bags *usually* are off. Allow for that usual distance on both sides of the estimate, and the range will catch the true value most of the time.

## From the scatter of the mean to an interval

Let $\mu$ and $\sigma$ be the mean and the standard deviation of the weights of all bags. The mean $\bar X$ of $n$ independent bags scatters around $\mu$ with the [standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md) $\sigma/\sqrt n$. If the weights are normally distributed, so is $\bar X$. If they are not, the [central limit theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md) makes this roughly true for large $n$.

A normal variable falls within 1.96 standard deviations of its center with probability 0.95. The number 1.96 is the quantile $z_{0.975}$: 97.5% of the standard normal distribution lie to its left, and 2.5% are cut off on each side. So

$$
P\left(-1.96\leq\frac{\bar X-\mu}{\sigma/\sqrt n}\leq1.96\right)=0.95 .
$$

This is a statement about where the mean lands when $\mu$ is known. We want the opposite, so we solve the two inequalities for $\mu$. Multiply by $\sigma/\sqrt n$, subtract $\bar X$, and change all signs, which turns the inequalities around:

$$
P\left(\bar X-1.96\frac{\sigma}{\sqrt n}\leq\mu\leq\bar X+1.96\frac{\sigma}{\sqrt n}\right)=0.95 .
$$

Only algebra has happened, but the sentence now says something new. If the mean lies within a certain distance of $\mu$, then $\mu$ lies within the same distance of the mean. These are two descriptions of one event, and so they have the same probability.

![A bell curve of sample means around the population mean; two intervals whose centers lie in the middle 95% contain the population mean, a third one from the tail misses it](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/confidence_intervals_reach.svg)

The distance from the center to either end is called the *margin of error*. The probability 0.95 is the *confidence level*, often written $1-\alpha$, and the quantile for it is $z_{1-\alpha/2}$.

## The price of not knowing σ

Someone who does not know $\mu$ rarely knows $\sigma$. We have to estimate it by the standard deviation of the ten weights, $s=2.502$ g. This gives the *estimated standard error* $s/\sqrt n=2.502/\sqrt{10}=0.791$ g.

The ratio $(\bar X-\mu)/(S/\sqrt n)$ is no longer normal, because its denominator now varies from sample to sample as well. Whenever $S$ happens to be too small, the ratio becomes too large. For normal data it follows the [t distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md) with $n-1$ degrees of freedom, whose tails are heavier. The algebra stays the same, and the interval becomes

$$
\bar x\pm t_{0.975,n-1}\frac{s}{\sqrt n} .
$$

With 9 degrees of freedom the quantile is 2.262 instead of 1.960. So the interval for the coffee is

$$
248.4\pm2.262\cdot0.791=248.4\pm1.79,
$$

that is, from 246.61 to 250.19 g. In Python:

```python
import numpy as np
from scipy import stats

bags = np.array([249.6, 246.2, 251.0, 248.2, 243.8, 250.3, 247.4, 251.6, 246.1, 249.8])
low, high = stats.t.interval(0.95, len(bags) - 1, loc=bags.mean(), scale=stats.sem(bags))
print(f"{low:.2f} to {high:.2f}")   # 246.61 to 250.19
```

With 1.96 we would have got 246.85 to 249.95, and the 250 g on the label would have been outside. That interval is shorter, but it does not keep its promise. The figure shows how often such intervals contain the true mean.

![Coverage of nominal 95% intervals against the sample size: exactly 95% for normal data with the t quantile, too low for small samples with 1.96 or with skewed data](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/confidence_intervals_quantiles.svg)

With 1.96 in place of the t quantile, only 91.8% of the intervals from ten normal observations succeed, and 94.0% of those from 30. We come back to the violet line below.

## What the 95% refers to

Let us build a machine whose mean we know, $\mu=249$ g with $\sigma=2.5$ g, and let the computer draw ten bags from it again and again. Each sample gives its own mean, its own $s$ and its own interval.

![One hundred simulated intervals of different position and length; 93 cross the line of the true mean, 7 do not](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/confidence_intervals_coverage.svg)

In this run 93 of the 100 intervals contain 249, and 7 miss it. Among 100,000 simulated samples the share was 95.0%. That is all the 95% means: it is the success rate of the recipe. It is called the *coverage*.

Your ten bags have given you one of these lines. Is it a blue or a red one? In the simulation the colors are there because we know $\mu$. In the kitchen nobody can tell. The mean of all bags is a fixed number, and the range from 246.61 to 250.19 either contains it or does not. The chance was in the drawing of the bags, and that is over. It is tempting to say that $\mu$ lies in this range with probability 0.95, but such a sentence needs a probability distribution for $\mu$ itself, as it is used in [Bayesian statistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/extensions/bayesian_vs_frequentist.md). Question 4 below shows that the two can be very different.

Nor is it a range for single bags. Six of our ten bags lie outside it.

## An interval is a collection of tests

Is 250 g compatible with the data? A [test](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/hypothesis_testing.md) of $H_0:\mu=250$ measures the distance in estimated standard errors, $t=(248.4-250)/0.791=-2.02$, and finds the p-value 0.074. At the level 0.05 it does not reject.

We could ask the same about 249, or 247, or any other claimed value $\mu_0$. A two-sided t test at the level 0.05 does not reject $\mu_0$ if

$$
\frac{|\bar x-\mu_0|}{s/\sqrt n}\leq t_{0.975,n-1},
$$

which says that $\mu_0$ is at most one margin of error away from $\bar x$. So the 95% interval is precisely the set of all values that the test does not reject.

![The p-value as a function of the claimed mean peaks at 248.4 and crosses the level 0.05 at 246.61 and 250.19](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/confidence_intervals_p_values.svg)

This is why an interval says more than a test. The test reports that 250 g is not rejected. The interval adds that 247 g is not rejected either. The label may be right, or the machine may cheat its customers of three grams per bag. Ten bags are not enough to tell.

The correspondence holds when test and interval use the same standard error and the same quantile. For proportions they often do not, as we shall see, and then a test and an interval can disagree near the border.

## How long, and how many bags

The margin of error has three factors: the quantile, the spread, and $1/\sqrt n$.

| Confidence level | $z$ quantile | $t$ quantile, 9 df | Interval for the coffee (g) |
| ---: | ---: | ---: | ---: |
| 90% | 1.645 | 1.833 | 246.95 to 249.85 |
| 95% | 1.960 | 2.262 | 246.61 to 250.19 |
| 99% | 2.576 | 3.250 | 245.83 to 250.97 |

A higher level is not a better answer. It misses less often because it says less. The only way to say more at the same level is to have less spread or more data, and data are expensive: because of the root, half the length takes four times as many bags.

This can be planned. Suppose we want a margin of at most $E=0.5$ g and expect $\sigma$ to be about 2.5 g. From $1.96\sigma/\sqrt n\leq E$ follows

$$
n\geq\left(\frac{1.96\sigma}{E}\right)^2=\left(\frac{1.96\cdot2.5}{0.5}\right)^2=96.04 ,
$$

so 97 bags. Because $\sigma$ has to be estimated, the t quantile raises this to 99.

## One more bag

What will the next bag weigh? That is a different question, because one bag scatters far more than a mean. If we predict the next weight by $\bar X$, the error $X_{\mathrm{new}}-\bar X$ has two independent parts, the scatter of the bag and the error of the mean. Their variances add up:

$$
\mathrm{Var}(X_{\mathrm{new}}-\bar X)=\sigma^2+\frac{\sigma^2}{n}=\sigma^2\left(1+\frac1n\right).
$$

The same steps as before lead to the *prediction interval*

$$
\bar x\pm t_{0.975,n-1}\thinspace s\sqrt{1+\frac1n}=248.4\pm2.262\cdot2.502\cdot1.0488=248.4\pm5.94,
$$

from 242.5 to 254.3 g. With more and more data the confidence interval shrinks to a point, while the prediction interval approaches $\mu\pm1.96\sigma$ and stays there. It also depends more on the shape of the distribution. The central limit theorem helps the mean, but it does nothing for a single bag. [Lesson 25](https://github.com/djeada/Statistics-Notes/blob/main/course/25-prediction-intervals-and-forecast-uncertainty/theory.md) of the course uses prediction intervals for forecasts.

## Proportions, and a trap

In a poll, 720 of 1,200 people say yes, so $\hat p=0.60$. The standard error of a proportion is $\sqrt{p(1-p)/n}$. With $\hat p$ in place of $p$ it becomes $\sqrt{0.6\cdot0.4/1200}=0.0141$, and the interval is $0.60\pm1.96\cdot0.0141$, or 57.2% to 62.8%. Whether the country has five million or 150 million voters makes practically no difference. What matters is the number of people asked.

Now back to the coffee. None of the ten bags leaked, so $\hat p=0$. The same formula gives $0\pm0$, as if ten bags had proved that no bag ever leaks. The mistake is in the standard error, which was calculated from an estimate that happens to be zero.

The collection of tests shows a better way. A test of a claimed value $p_0$ uses the standard error that $p_0$ itself implies. So keep all $p_0$ with

$$
|\hat p-p_0|\leq1.96\sqrt{\frac{p_0(1-p_0)}n} .
$$

For $\hat p=0$, square both sides and divide by $p_0$. What remains is $np_0\leq3.84(1-p_0)$, or $p_0\leq3.84/(n+3.84)=0.278$. Ten good bags are compatible with a leak rate of up to 28%. For a general $\hat p$ one has to solve a quadratic equation, and with $z=1.96$ the result is

$$
\frac{\hat p+\frac{z^2}{2n}\pm z\sqrt{\frac{\hat p(1-\hat p)}n+\frac{z^2}{4n^2}}}{1+\frac{z^2}n} .
$$

This is the *Wilson interval*. For the poll it gives 57.2% to 62.7%, almost the same as before. For small samples or rare events the difference is large.

![Coverage for 40 observations: the simple interval falls far below 95% for proportions near 0 and 1, the Wilson interval stays near 95%](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/confidence_intervals_proportions.svg)

If 5% of all bags leak and we check 40, the simple interval contains the 5% in only 87% of the samples, the Wilson interval in 95%. The teeth of the curves come from the counts, which can only jump by whole bags. No method for counts can hit exactly 95% everywhere. The *exact* or Clopper-Pearson interval uses the binomial distribution and guarantees at least 95%, at the price of being longer than necessary. For none of ten it reaches up to 30.8%.

## Other quantities

The recipe never needed the mean as such. It needed a quantity that contains the unknown parameter and has a distribution which does not depend on it. Such a quantity is called a *pivot*.

For the standard deviation of normal data the pivot is $(n-1)S^2/\sigma^2$, which has a [chi-square distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/chi_square_distribution.md) with $n-1$ degrees of freedom. Solving for $\sigma$ gives 1.72 to 4.57 g for the machine. The interval is not symmetric around 2.50, and it relies on normal weights even when $n$ is large. For the ratio of two variances the [F distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/f_distribution.md) plays this role.

For a median or a ratio there is often no formula at all. Then the sample can stand in for the population, and the computer finds the scatter by drawing from it again. That is the [bootstrap](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/resampling.md), with a worked task in [lesson 17](https://github.com/djeada/Statistics-Notes/blob/main/course/17-bootstrapping-and-confidence-intervals/theory.md).

## When the 95% is not 95%

*Skewed data.* The violet line in the second figure belongs to an exponential population, with many small values and a few large ones. For $n=10$ the t interval covers its mean in about 90% of the samples, for $n=100$ in about 94%.

*Dependent data.* Ten bags filled in the same minute are not ten independent witnesses. If neighbors resemble each other, $s/\sqrt n$ is too small and so is the interval.

*A wrong scale.* Suppose the scale shows 1 g too much, and $\sigma=2.5$. With ten bags the interval still contains the true mean in 79% of the samples, because it is long. With 40 bags the share is 31%, with 100 bags 2%. More data make the interval close in on the wrong value. A poll that reaches only certain people has the same fault. The margin of error measures the luck of the draw and nothing else.

*Choice after the fact.* Of 20 independent 95% intervals, all are right with probability $0.95^{20}=0.36$. Whoever reports only the most striking one is likely to report a miss. The note on [multiple comparisons](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md) deals with this.

## Questions

**1.** A thermometer is held 30 times in water of exactly 37.0 °C. The readings have mean 37.0 and standard deviation 0.5 °C. The 95% interval for the mean reading is 36.81 to 37.19 °C. May we promise that a reading is off by less than 0.2 °C?

<details>
<summary>Answer</summary>

No. The interval is about the mean of all readings, so it limits the systematic error of the thermometer. A single reading scatters with about 0.5 °C. The prediction interval has the margin $2.045\cdot0.5\cdot\sqrt{1+1/30}=1.04$ °C.

</details>

**2.** Two machines are compared. The intervals for their means are $248.4\pm1.0$ g and $250.0\pm1.0$ g, each from a large sample. They overlap. Does it follow that the difference is not significant at the level 0.05?

<details>
<summary>Answer</summary>

No. Each mean has the standard error $1.0/1.96=0.51$. For independent samples the variances add, so the difference of 1.6 g has the standard error $0.51\sqrt2=0.72$ and the interval $1.6\pm1.41$, which does not contain 0. Two margins of error added up are longer than the margin of the difference, by the factor $\sqrt2$. To compare two groups, calculate the interval for the difference.

</details>

**3.** Someone else weighs ten new bags from the same machine. How likely is it that the new mean falls into your 95% interval? Take $\sigma$ as known.

<details>
<summary>Answer</summary>

Less than 95%, because both means scatter. Their difference has the standard error $\sqrt2\thinspace\sigma/\sqrt n$, and the margin $1.96\sigma/\sqrt n$ is only $1.96/\sqrt2=1.386$ of these. The probability is 0.834. The interval is built to contain $\mu$, not the next mean.

</details>

**4.** Two numbers are drawn at random from the range of length 1 around an unknown center $\theta$. As an interval for $\theta$ we take the range from the smaller to the larger number. What is its confidence level? What do you know if the two numbers are 3.1 and 3.8?

<details>
<summary>Answer</summary>

It contains $\theta$ if one number is below and the other above. This happens with probability $1/2$, so it is a 50% confidence interval. But two numbers on the same side of $\theta$ can differ by at most 0.5. Here they differ by 0.7, so the interval is certain to contain $\theta$. If they were 3.1 and 3.11, one would hardly bet on it. The confidence level is an average over all samples, and a particular sample may contain more information than that.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/hypothesis_testing_and_confidence_intervals/confidence_intervals.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/hypothesis_testing_and_confidence_intervals/confidence_intervals.ipynb).

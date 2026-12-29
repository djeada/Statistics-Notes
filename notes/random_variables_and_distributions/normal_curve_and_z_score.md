# The Normal Curve and Z-Scores

A father is 71.9 inches tall. Is that tall?

The number alone does not say. We need to know how tall other fathers are. Suppose that their mean height is $\mu=68.3$ inches, so he is 3.6 inches above it. Is 3.6 inches much? That depends on how much heights differ. If their standard deviation is $\sigma=1.8$ inches, his height lies two standard deviations above the mean. (The numbers are made up. In real populations heights vary more.)

This count, 2, is his *z-score*. If the heights are normally distributed, it is all we need: 97.7% of the fathers are shorter than he is. The note explains how to get from a z-score to such a share and back, and when one must not do it.

## Counting in standard deviations

The z-score of a value $x$ is its distance from the mean, measured in standard deviations:

$$
z=\frac{x-\mu}{\sigma} .
$$

For our father $z=(71.9-68.3)/1.8=2$. For another one with 67.4 inches it is $(67.4-68.3)/1.8=-0.5$, half a standard deviation *below* the mean. The sign shows the side.

A z-score has no unit. In centimetres all three numbers are multiplied by 2.54, and the quotient stays the same. So z-scores can compare things that have nothing in common, such as a height with a mark in an examination. The way back is $x=\mu+z\sigma$.

Calculating z-scores for all values of a variable is called *standardizing*. Subtracting $\mu$ moves the mean to 0, and dividing by $\sigma$ makes the standard deviation 1. This works for every variable with a finite variance, normal or not.

## One table for all normal distributions

Now let $X$ be normal with the density derived in the note on the [normal distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/normal_distribution.md). The share of values below $x$ is the area

$$
P(X\leq x)=\int_{-\infty}^x\frac1{\sigma\sqrt{2\pi}}\thinspace e^{-(t-\mu)^2/(2\sigma^2)}\thinspace dt .
$$

Measure $t$ in standard deviations as well, $u=(t-\mu)/\sigma$. Then $dt=\sigma\thinspace du$, the $\sigma$ in front cancels, and the upper limit becomes the z-score:

$$
P(X\leq x)=\int_{-\infty}^z\frac1{\sqrt{2\pi}}\thinspace e^{-u^2/2}\thinspace du=\Phi(z) .
$$

Neither $\mu$ nor $\sigma$ is left on the right side. The share depends on $z$ alone, and a single function $\Phi$ serves for heights in inches, weights in grams and everything else that is normal.

![A bell curve above three rulers for height in inches, z-score and share below. The bands of one, two and three standard deviations hold 68.27%, 95.45% and 99.73%](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/normal_curve_and_z_score_rulers.svg)

The three rulers under the curve say the same thing in three languages. The first two are evenly divided, the third is not. From $z=0$ to $z=1$ the share rises from 50% to 84%, from $z=2$ to $z=3$ only from 97.7% to 99.87%. A step of the same length passes many people in the middle and hardly anybody at the edge. This will matter when percentiles are compared.

## The 68-95-99.7 rule

The three bands in the figure are worth remembering.

| within | for the fathers | share | outside |
|---|---|--:|--:|
| $\mu\pm\sigma$ | 66.5 to 70.1 inches | 68.27% | one in 3 |
| $\mu\pm2\sigma$ | 64.7 to 71.9 inches | 95.45% | one in 22 |
| $\mu\pm3\sigma$ | 62.9 to 73.7 inches | 99.73% | one in 370 |

They describe single fathers. The interval in which we suspect the unknown *mean* of a population is a different matter, a [confidence interval](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md), and it is much narrower. The rule also is rounded. Exactly 95% lie within $\pm1.96$ standard deviations.

## From a value to a share

What share of the fathers is taller than 71.9 inches? A table or a program gives $\Phi(2)=0.9772$ for those below, so the answer is $1-0.9772=0.0228$, about one in 44.

What share lies between 67.4 and 71.9 inches? Take everything below the upper limit and remove everything below the lower one:

$$
\Phi(2)-\Phi(-0.5)=0.9772-0.3085=0.6687 .
$$

![Three bell curves: the area below 71.9 inches, 0.9772, minus the area below 67.4 inches, 0.3085, is the area between them, 0.6687](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/normal_curve_and_z_score_areas.svg)

Because the curve is symmetric, the area to the left of $-z$ is equal to the area to the right of $z$, or $\Phi(-z)=1-\Phi(z)$. Old tables use this and list only positive $z$. A sketch of the curve with the wanted area shaded protects against most mistakes, for example against subtracting on the wrong side.

## From a share to a value

The question can be reversed. Which height do 30% of the fathers not reach? This is the 30th *percentile*, or the quantile 0.30. We look for the $z$ with $\Phi(z)=0.30$ and find $z_{0.30}=-0.524$. It is negative, since less than half of the fathers lie below it. Then we translate back into inches:

$$
x=68.3-0.524\cdot1.8=67.36 .
$$

Some quantiles are needed again and again:

| share below | 0.90 | 0.95 | 0.975 | 0.99 | 0.995 |
|---|--:|--:|--:|--:|--:|
| z | 1.282 | 1.645 | 1.960 | 2.326 | 2.576 |

Mind which one belongs to the question. Only 5% of the fathers are taller than $68.3+1.645\cdot1.8=71.3$ inches. If one wants the *middle* 95%, 2.5% must be cut off on each side, and the factor is 1.960.

In Python the standard library is enough:

```python
from statistics import NormalDist

fathers = NormalDist(68.3, 1.8)
print(round(1 - fathers.cdf(71.9), 4))
print(round(fathers.cdf(71.9) - fathers.cdf(67.4), 4))
print(round(fathers.inv_cdf(0.30), 2))
```

```text
0.0228
0.6687
67.36
```

`cdf` goes from a value to a share, `inv_cdf` from a share to a value. In SciPy they are called `norm.cdf` and `norm.ppf`.

## Where the numbers in the table come from

The density has no antiderivative that could be written with the usual functions, so how did anyone calculate $\Phi(0.5)$ before there were computers? With the series of the exponential function,

$$
e^{-u^2/2}=1-\frac{u^2}2+\frac{u^4}8-\frac{u^6}{48}+\cdots
$$

Each term is easy to integrate from 0 to $z$:

$$
\int_0^ze^{-u^2/2}\thinspace du=z-\frac{z^3}6+\frac{z^5}{40}-\frac{z^7}{336}+\cdots
$$

For $z=0.5$ this is $0.5-0.02083+0.00078-0.00002=0.47992$. Divide by $\sqrt{2\pi}$ and add the lower half of the curve:

$$
\Phi(0.5)=0.5+\frac{0.47992}{2.50663}=0.5+0.1915=0.6915 .
$$

Four terms are enough for four decimals. For larger $z$ one needs more.

Printed tables differ in what they list. For $z=0.5$ some give 0.6915, the area to the left, some 0.1915, the area between 0 and $z$, and some 0.3085, the area to the right. Read the heading, or look up two entries. An area to the left starts at 0.5 for $z=0$ and rises, one between starts at 0, and one to the right starts at 0.5 and falls.

## When z-scores mislead

*The shape is not normal.* Standardizing moves and stretches a distribution, and that is all. A skewed one stays skewed. So the way from $z$ to a share through $\Phi$ is open only for normal distributions.

![Normal, uniform and exponential densities with mean 0 and standard deviation 1. Above z = 2 lie 2.3%, 0% and 5.0% of the values](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/normal_curve_and_z_score_shapes.svg)

Among waiting times with an [exponential distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/exponential_distribution.md), 5.0% lie above $z=2$, more than twice as many as the normal curve promises. Below $z=-1$ there are none at all, because there the time would be negative. A [uniform](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/uniform_distribution.md) variable never even reaches $z=1.74$.

| within | normal | uniform | exponential | any distribution |
|---|--:|--:|--:|--:|
| 1 standard deviation | 68.3% | 57.7% | 86.5% | 0% or more |
| 2 standard deviations | 95.4% | 100% | 95.0% | 75% or more |
| 3 standard deviations | 99.7% | 100% | 98.2% | 88.9% or more |

The last column is [Chebyshev's inequality](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/statistical_moments.md), the best one can say without knowing the shape. "About 95% within two standard deviations" is roughly true for many distributions. But in the exponential case the missing 5% are all on one side.

*The group is the wrong one.* A z-score compares a value with a group, and the group must be the right one. A boy of 150 cm is four standard deviations below the mean of adult men, if that is 178 cm with a standard deviation of 7 cm. Among boys of his age with a mean of 149 cm he is perfectly average. The same height is remarkable or not, depending on whom we ask.

*The mean and the standard deviation are only estimated.* If they come from a small sample, $\bar x$ and $s$ replace $\mu$ and $\sigma$, and both are uncertain. Suppose we know ten values from a normal population and a new one arrives. How often is it more than $2s$ away from $\bar x$? Not in 4.6% but in 8.9% of all cases. The mean itself has the variance $\sigma^2/10$, which is added to that of the new value, and $s$ is often too small. [Student's t distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md) takes care of both. And if the new value is itself part of the ten, its z-score cannot exceed 2.85, however absurd the value may be. The note on [descriptive statistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/foundations/descriptive_statistics.md) shows why, and the course lesson on [outliers](https://github.com/djeada/Statistics-Notes/blob/main/course/04-outlier-detection/theory.md) shows what to use instead.

*The z-score is very large.* "One in 1.7 million" for $z=5$ is a statement about the formula, not about the world. No data set of ordinary size can confirm that a distribution is normal so far out, and small differences in shape change such numbers a thousandfold.

## Questions

**1.** Some intelligence tests are scaled to a mean of 100 and a standard deviation of 15, others to 100 and 24. Anna has 130 on the first kind, Ben 140 on the second. Who did better? What share scores higher than Anna?

<details>
<summary>Answer</summary>

Anna has $z=30/15=2$ and Ben $z=40/24=1.67$, so Anna did better. To match her, Ben would have needed 148. With a normal distribution, a share of $1-\Phi(2)=0.023$ scores higher than Anna, about one person in 44. These tests are constructed in such a way that the scores are nearly normal. That is a property of the scale, not a discovery about intelligence.

</details>

**2.** One father is 69.2 inches tall. The mean height of a group of 25 fathers is also 69.2 inches. Which of the two is more remarkable?

<details>
<summary>Answer</summary>

The single father has $z=(69.2-68.3)/1.8=0.5$, and 31% are taller. The mean of 25 independent fathers varies much less, with the [standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md) $1.8/\sqrt{25}=0.36$ inches. Its z-score is $0.9/0.36=2.5$, and only 0.6% of such groups have a higher mean. Always ask *whose* standard deviation belongs in the denominator.

</details>

**3.** Between two examinations, Clara moves from the 50th to the 60th percentile and David from the 89th to the 99th. Both have gained 10 percentage points. Did they improve equally?

<details>
<summary>Answer</summary>

In standard deviations Clara went from 0 to 0.25, and David from 1.23 to 2.33, more than four times as far. In the crowded middle a small step passes many people. For the same reason one should not average percentiles. Average the z-scores or the original marks.

</details>

**4.** Two groups have normally distributed scores with the same standard deviation, and the mean of the second is half a standard deviation higher. Compare the shares of the two groups that score above the mean of the first, and above the point three standard deviations higher.

<details>
<summary>Answer</summary>

Above the mean of the first group lie 50% of the first and 69% of the second, since $\Phi(0.5)=0.69$, a ratio of 1.4. For the high limit the z-scores are 3 and 2.5, the shares 0.13% and 0.62%, and the ratio is 4.6. A small shift of the mean makes a large difference among the extremes. So the composition of a top group says little about how different two typical members are. And the ratio at the edge depends entirely on the assumption that the tails are normal.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/random_variables_and_distributions/normal_curve_and_z_score.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/normal_curve_and_z_score.ipynb).

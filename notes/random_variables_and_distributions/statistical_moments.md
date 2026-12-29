# Statistical Moments

Here are three games.

1. *The coin.* You win or lose 30 euros, each with probability $\frac12$.
2. *The ticket.* Nine times out of ten you lose 10 euros. Once in ten times you win 90.
3. *The insurer.* Nine times out of ten you earn 10 euros. Once in ten times you pay 90.

All three are fair, with the mean 0. All three have the same standard deviation, 30 euros. Yet hardly anybody would call them the same game. Many people like the second one, and nobody should play the third without money in reserve.

The mean and the variance are averages of the first and the second power of the result. They cannot tell the three games apart, but higher powers can. The averages of powers are called *moments*. This note shows what the third and the fourth one see, why they are so hard to estimate from data, and how one function can hold them all.

## Averages of powers

The *moment of order* $k$ of a random variable $X$ is $E[X^k]$. The first is the mean $\mu$. From the second on, one usually measures from the mean. These are the *central moments*

$$
\mu_k=E\bigl[(X-\mu)^k\bigr] .
$$

The first central moment is always 0, and the second is the variance $\sigma^2$. For the coin it is $30^2=900$, and for the ticket $0.9\cdot(-10)^2+0.1\cdot90^2=90+810=900$.

Now the third power, for the ticket and for the insurer:

$$
0.9\cdot(-10)^3+0.1\cdot90^3=-900+72{,}900=72{,}000,\qquad0.9\cdot10^3+0.1\cdot(-90)^3=-72{,}000 .
$$

The coin gives 0. An odd power keeps the sign, and a high power favours the values far out. So the third moment asks on which side the far values lie.

The number 72,000 has the unit "cubic euros", and in cents it would be a million times as large. Dividing by $\sigma^3$ removes unit and scale. The *skewness* and the *kurtosis* are

$$
\gamma=\frac{\mu_3}{\sigma^3},\qquad\kappa=\frac{\mu_4}{\sigma^4} .
$$

For the ticket $\gamma=72{,}000/27{,}000=2.67$, for the insurer $-2.67$. In other words, they are the averages of $Z^3$ and $Z^4$, where $Z=(X-\mu)/\sigma$ counts standard deviations.

![Four bar charts of games with mean 0 and standard deviation 30: coin, ticket, insurer and a quiet game with 0 in 89% of all cases and otherwise plus or minus 90. Their skewness is 0, 2.67, −2.67 and 0, their kurtosis 1, 8.11, 8.11 and 9](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/statistical_moments_games.svg)

The fourth game shows what the skewness misses. In the *quiet game* nothing happens in 16 of 18 cases, and in the other two you win or lose 90 euros. Mean, standard deviation and skewness are those of the coin, 0, 30 and 0. The kurtosis tells them apart. For the coin $Z$ is always $1$ or $-1$, so $\kappa=1$. In the quiet game $Z=\pm3$ with probability $\frac19$, so $\kappa=3^4/9=9$.

## Moving the reference point

A ticket costs 10 euros, and the prize is 100 euros. It is easier to calculate with the prize alone, which is 100 with probability 0.1 and otherwise 0. Its moments around zero, the *raw* moments, are 10, 1,000 and 100,000. To get the central ones, multiply out. For the second,

$$
\mu_2=E[X^2]-2\mu E[X]+\mu^2=E[X^2]-\mu^2=1{,}000-100=900,
$$

and in the same way

$$
\mu_3=E[X^3]-3\mu E[X^2]+2\mu^3=100{,}000-30{,}000+2{,}000=72{,}000 .
$$

These are the values from before. The price of the ticket has moved the distribution, and central moments do not notice that.

The word *moment* comes from mechanics. If the probabilities were weights on a ruler, the mean would be the point where the ruler balances, and the second moment would measure how hard it is to make the ruler spin. Around a point $a$ other than the mean, the second moment is larger. Write $X-a=(X-\mu)+(\mu-a)$ and square. The mixed term has the average zero, and

$$
E\bigl[(X-a)^2\bigr]=\sigma^2+(\mu-a)^2 .
$$

A body behaves in the same way. Of all parallel axes, it turns most easily about the one through its centre of mass. The comparison has a limit in two dimensions. The variance *along* a direction counts distances in this direction, while the inertia *about* an axis counts distances at right angles to it. A long thin cloud of points has a large variance along its length and is easy to spin about its long axis. The directions themselves are the same for both. They belong to the [covariance matrix](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/covariance.md).

## What the kurtosis measures

The normal distribution has $\kappa=3$, as we shall see below. Many programs therefore report the *excess kurtosis* $\kappa-3$. Both are often just called "kurtosis", so look it up before you compare.

![Left: uniform, normal and Laplace densities with the same variance. Right: the same densities multiplied by z to the fourth power. Nearly nothing comes from the middle, and the areas are 1.8, 3 and 6](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/statistical_moments_kurtosis.svg)

The right panel shows how the fourth moment of three distributions is made up. The middle contributes practically nothing, because the fourth power of a number below 1 is tiny. For the normal distribution, 55% of the fourth moment comes from the 4.55% of values beyond two standard deviations.

So the kurtosis is about the tails: how often do values occur that are far out, measured in standard deviations? Older books describe it as the "peakedness" of a curve. This is misleading. Take a number that is uniform between $-1$ and $1$ in 99% of all cases, and $10$ or $-10$ otherwise. The top of this distribution is as flat as a table, and its kurtosis is 57.

## What the variance guarantees

How far out can the values be, if we know nothing but $\sigma$? Take the average of $(X-\mu)^2$ and leave out all values that are less than $k\sigma$ from the mean. What is left cannot be larger than $\sigma^2$, and each value that is left contributes at least $k^2\sigma^2$. So $\sigma^2\geq k^2\sigma^2\cdot P(|X-\mu|\geq k\sigma)$, or

$$
P(|X-\mu|\geq k\sigma)\leq\frac1{k^2} .
$$

This is *Chebyshev's inequality*. At most $\frac19$ of any distribution lies three or more standard deviations from the mean. For the normal distribution the true value is 0.0027, so the bound seems wasteful. But in the quiet game the probability is exactly $\frac19$. Without further knowledge nothing better can be said. The same argument with the fourth power gives the bound $\kappa/k^4$. For the normal distribution and $k=3$ this is $3/81=0.037$.

## Moments of data

For a sample, replace the probabilities by $\frac1n$. The ten pizza deliveries from the note on [descriptive statistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/foundations/descriptive_statistics.md) took 26, 34, 21, 55, 23, 28, 40, 18, 31 and 24 minutes. With the mean 30, the averages of the second, third and fourth powers of the deviations are 107.2, 1360.2 and 43,214.8. So

$$
g_1=\frac{1360.2}{107.2^{3/2}}=1.23,\qquad\frac{43{,}214.8}{107.2^2}=3.76,
$$

and the excess kurtosis is $g_2=0.76$. The delivery of 55 minutes alone supplies $25^4=390{,}625$ of the 432,148 in the sum of the fourth powers, or 90%.

```python
import numpy as np
from scipy import stats

x = np.array([26, 34, 21, 55, 23, 28, 40, 18, 31, 24])
print("divided by n:", stats.skew(x).round(2), stats.kurtosis(x).round(2))
print("corrected:   ", stats.skew(x, bias=False).round(2), stats.kurtosis(x, bias=False).round(2))
```

```text
divided by n: 1.23 0.76
corrected:    1.45 2.31
```

The second line is what pandas and spreadsheets show. The correction multiplies $g_1$ by $\sqrt{n(n-1)}/(n-2)$ and replaces $g_2$ by $\frac{n-1}{(n-2)(n-3)}\bigl((n+1)g_2+6\bigr)$. With it the average kurtosis of many samples is right if the population is normal. For ten values the two versions of the kurtosis differ by a factor of three, which already says how much either is worth.

There is a deeper problem. Consider the most lopsided sample of ten numbers that one can imagine: nine equal values and one far away. That is the ticket, nine times $-10$ and once $90$, and its skewness is 2.67. No sample of ten can have a larger one, whatever the population. In general the limit is $(n-2)/\sqrt{n-1}$.

![Sample skewness against sample size. For a normal population the values scatter symmetrically around 0. For a log-normal population with skewness 6.18 the median rises from 1.2 at n=10 to only 5.3 at n=10,000, and small samples are bounded by a curve that starts at 2.67](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/statistical_moments_samples.svg)

The figure shows 1,000 simulated samples for each size, the line for the median and the band for the middle 90%. On the right the population is [log-normal](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/log_normal_distribution.md), $e^Z$ with a standard normal $Z$, and its true skewness is 6.18. Samples of 100 typically report about 3, and even 10,000 values are usually not enough. The skewness is made by rare values, and a sample that does not contain them cannot know of them. So a large sample skewness is a serious sign, while a moderate one from a small sample does not show that the population is harmless. The course lesson on [heavy tails](https://github.com/djeada/Statistics-Notes/blob/main/course/01-distribution-shapes-and-heavy-tails/theory.md) works with such data.

Moments of data can also be used to fit a model. Set the moments of the model equal to those of the sample and solve for the parameters. In 1894 Karl Pearson used this *method of moments* to split a set of measurements of crabs into two normal distributions. The note on [point estimation](https://github.com/djeada/Statistics-Notes/blob/main/notes/estimation/point_estimation.md) compares it with other methods.

## One function that holds them all

The moments can be packed into a single function of an auxiliary variable $t$, the *moment-generating function* (MGF)

$$
M(t)=E\bigl[e^{tX}\bigr] .
$$

Why the exponential function? Because each derivative with respect to $t$ brings down one factor $X$. Differentiate inside the expectation, once and twice:

$$
M'(t)=E\bigl[Xe^{tX}\bigr],\qquad M''(t)=E\bigl[X^2e^{tX}\bigr] .
$$

At $t=0$ the exponential is 1 and disappears. What remains is $M'(0)=E[X]$ and $M''(0)=E[X^2]$, and after $k$ derivatives $E[X^k]$.

For the prize of the ticket, $M(t)=0.9+0.1e^{100t}$. The derivatives at 0 are $0.1\cdot100=10$ and $0.1\cdot100^2=1{,}000$, and the variance is $1{,}000-10^2=900$, as before.

The same works for a continuous variable. Take the [exponential distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/exponential_distribution.md) with rate 1 and the density $e^{-x}$ for $x\geq0$:

$$
M(t)=\int_0^\infty e^{tx}e^{-x}\thinspace dx=\int_0^\infty e^{-(1-t)x}\thinspace dx=\frac1{1-t},\qquad t<1 .
$$

Here all moments can be read off at once. The geometric series says $\frac1{1-t}=1+t+t^2+t^3+\cdots$. The series of the exponential function says $M(t)=1+E[X]t+\frac{E[X^2]}{2!}t^2+\frac{E[X^3]}{3!}t^3+\cdots$. Comparing the two gives $E[X^k]=k!$. So the mean is 1, the variance $2-1=1$, the third central moment $6-3\cdot2+2=2$, and the skewness of every exponential distribution is 2.

The MGF is most useful for sums. If $X$ and $Y$ are independent, then

$$
M_{X+Y}(t)=E\bigl[e^{tX}e^{tY}\bigr]=M_X(t)M_Y(t),
$$

and the logarithms are added. The derivatives of $\ln M$ at 0 are therefore quantities that add up when independent variables are added (the *cumulants*). The first is the mean, the second the variance, the third $\mu_3$, and the fourth $\mu_4-3\sigma^4$. That is where the 3 in the excess kurtosis comes from.

Now buy 100 tickets. The third central moment of the total is $100\cdot72{,}000$, its standard deviation is $10\cdot30=300$, and the skewness

$$
\frac{100\cdot72{,}000}{300^3}=0.267 .
$$

For one ticket it was 2.67. In general the skewness of a sum of $n$ independent copies is $\gamma/\sqrt n$ and the excess kurtosis $(\kappa-3)/n$. Both go to zero, the values of the normal distribution. This is the core of the [central limit theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md), and it is why an insurer with many customers is in a far better position than the one in our third game. (The normal distribution itself has $\ln M(t)=\mu t+\sigma^2t^2/2$, as [its note](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/normal_distribution.md) derives. The third and fourth derivatives are zero, so its skewness is 0 and its kurtosis 3.)

If two distributions have the same MGF in an interval around 0, they are the same distribution. So one may recognise a distribution by its MGF.

## Where moments fail

*They may not exist.* If the probability of values beyond $x$ falls only like $1/x^\alpha$, as for some claims and file sizes, then $E[X^k]$ is infinite for every $k\geq\alpha$. With $\alpha=2.5$ there is a variance but no skewness. The sample will still show a number for it, which grows and grows with the size of the sample.

*The MGF may not exist* although all moments do. It asks for much more, because $e^{tx}$ grows faster than any power. For the log-normal distribution all moments are finite, but $M(t)$ is infinite for every $t>0$. And its moments do not even determine it: there are other distributions with exactly the same ones. The characteristic function $E[e^{itX}]$ does not have such problems, since $e^{itX}$ never leaves the unit circle.

*A simulation may hide the trouble.* The MGF of the exponential distribution can be estimated by drawing 10,000 values and averaging $e^{tx}$.

![The curve 1/(1−t) with slope 1 at t=0, and twelve estimates from 10,000 draws each. They agree up to about t=0.5 and then scatter, most of them far below the exact curve](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/statistical_moments_mgf.svg)

Up to $t=0.5$ all is well. At $t=0.9$ the exact value is 10, but about nine out of ten simulations give less, typically around 7. The variance of $e^{tX}$ is $M(2t)-M(t)^2$, and $M(2t)$ is infinite from $t=0.5$ on. The average then depends on whether one of the very rare huge values happened to be drawn. Beyond $t=1$ even the mean is infinite, and the computer prints a number all the same. It is the same trouble as with the sample skewness. An average that is dominated by its largest term should not be trusted, however many terms it has.

## Questions

**1.** A distribution is said to have skewness 2 and kurtosis 4. Is that possible?

<details>
<summary>Answer</summary>

No. Let $Z$ be the standardized variable. The average of a square is never negative, so $0\leq E[(Z^2-\gamma Z-1)^2]$. Multiplying out, with $E[Z]=0$ and $E[Z^2]=1$, gives $\kappa-\gamma^2-1$. So $\kappa\geq1+\gamma^2$, here at least 5. The ticket reaches the bound exactly, $1+(8/3)^2=8.11$, as every distribution with only two values does. The coin has the smallest kurtosis of all, 1.

</details>

**2.** $X$ takes the values $-4$, $1$ and $5$ with probabilities $\frac13$, $\frac12$ and $\frac16$. Calculate mean and skewness. Is the distribution symmetric?

<details>
<summary>Answer</summary>

The mean is $-\frac43+\frac12+\frac56=0$, and the third moment is $\frac{-64}3+\frac12+\frac{125}6=\frac{-128+3+125}6=0$. The skewness is 0, but the distribution is not symmetric. Symmetry implies skewness 0, not the other way round.

</details>

**3.** Waiting times have the mean 4 and the variance 8 (in minutes and square minutes). Fit a gamma distribution with shape $\alpha$ and rate $\lambda$ by the method of moments. Its mean is $\alpha/\lambda$ and its variance $\alpha/\lambda^2$.

<details>
<summary>Answer</summary>

Dividing the mean by the variance gives $\lambda=4/8=0.5$ per minute, and then $\alpha=4\cdot0.5=2$. A check with the third moment is possible: a gamma distribution has the skewness $2/\sqrt\alpha=1.41$. If the data show something entirely different, the family is wrong, although the first two moments fit perfectly. Two parameters can always be made to fit two moments.

</details>

**4.** An insurer has 400 independent customers like the one in the third game. What are the mean, the standard deviation and the skewness of the yearly result? What changes if all of them live in the same flood plain?

<details>
<summary>Answer</summary>

The mean is 0, the standard deviation $20\cdot30=600$ euros, and the skewness $-2.67/20=-0.13$. The result is nearly normal, and a loss of more than 1,800 euros (three standard deviations) is rare. If one flood hits all customers at once, the results are 400 copies of the same variable. The standard deviation is $400\cdot30=12{,}000$ euros, the skewness stays at $-2.67$, and with probability 0.1 the insurer pays 36,000 euros. The laws for sums need independence.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/random_variables_and_distributions/statistical_moments.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/statistical_moments.ipynb).

# Student's t Distribution

Do new tyres shorten the braking distance? Five cars brake from the same speed, first with the old tyres and then with the new ones. The distances in metres (made-up numbers) are

| Car | 1 | 2 | 3 | 4 | 5 |
| --- | --: | --: | --: | --: | --: |
| Old tyres | 41 | 52 | 38 | 47 | 57 |
| New tyres | 40 | 48 | 36 | 48 | 53 |
| Shortened by | 1 | 4 | 2 | −1 | 4 |

On average the new tyres save 2 metres. But one car stopped later than before, and five cars are few. Could the tyres be equally good, with a true mean difference of zero, and the 2 metres an accident?

The usual way to judge this is to count standard errors. The five differences have the sample standard deviation $s=2.12$, so the estimated [standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md) is $2.12/\sqrt5=0.95$, and the mean lies

$$
t=\frac{2-0}{0.95}=2.11
$$

estimated standard errors above zero. The normal distribution exceeds 2.11 in one direction or the other with probability 0.035. That sounds like good evidence for the tyres. The correct probability, however, is 0.103, three times as large, and the evidence is weak. The difference comes from a small word in the last sentence, *estimated*. We measured the mean with a yardstick that is itself uncertain. *Student's t distribution* takes this into account.

## A yardstick that varies

Let $X_1,\ldots,X_n$ be independent and normal with mean $\mu$ and standard deviation $\sigma$. If we knew $\sigma$, then $(\bar X-\mu)/(\sigma/\sqrt n)$ would be standard normal, and 95% of all samples would give a value between $-1.96$ and $1.96$. We do not know it and use $S$ instead:

$$
T=\frac{\bar X-\mu}{S/\sqrt n} .
$$

How bad can that be? The figure shows 2,000 simulated samples of five values. To the right is the error of the mean, upwards the standard deviation of the sample, both compared with their true scales.

![2,000 simulated samples of five: the error of the mean against the sample standard deviation, with a cone for 1.96; the red points outside the cone are almost all samples with a small standard deviation](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/student_t_distribution_cone.svg)

A sample is counted as unusual if $|T|>1.96$, that is, if it lies outside the solid cone. This should happen in 5% of the cases. In the simulation it is 13.8%, and the exact value is 12.2%. Now look where the red points are. Few of them have a very wrong mean. Nearly all of them have a small $S$. Five values that happen to lie close together suggest a precision that is not there.

Such samples are common. With $n=5$, $S$ is smaller than $\sigma$ in 59% of all samples, and values from a third of $\sigma$ up to 1.7 times $\sigma$ are nothing special. The remedy is a wider cone. To keep 95% of the samples inside, 1.96 has to be replaced by 2.776, the dashed line.

## Deriving the distribution

Two facts are needed, both shown in the note on the [chi-square distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/chi_square_distribution.md). For normal data, $V=(n-1)S^2/\sigma^2$ has a chi-square distribution with $\nu=n-1$ degrees of freedom, and $S$ is independent of $\bar X$. In the figure the independence is visible: the cloud is not tilted.

Divide the numerator and the denominator of $T$ by $\sigma/\sqrt n$. The unknown $\sigma$ cancels:

$$
T=\frac{Z}{\sqrt{V/\nu}},\qquad Z\sim N(0,1),\quad V\sim\chi^2(\nu),\quad\text{independent}.
$$

This is the definition of the t distribution with $\nu$ degrees of freedom, written $t(\nu)$. Its great merit is what it does *not* contain. Neither $\mu$ nor $\sigma$ appears, so one table serves for all measurements.

For the density, first pretend that $V=v$ is known. Then $T$ is a normal variable with standard deviation $\sqrt{\nu/v}$ and the density $\sqrt{v/\nu}\cdot\frac{1}{\sqrt{2\pi}}e^{-t^2v/(2\nu)}$. Since $V$ varies, we average over all $v$, weighted with the chi-square density:

$$
f(t)=\int_0^\infty\sqrt{\frac v\nu}\cdot\frac{e^{-t^2v/(2\nu)}}{\sqrt{2\pi}}\cdot\frac{v^{\nu/2-1}e^{-v/2}}{2^{\nu/2}\Gamma(\nu/2)}\thinspace dv .
$$

Collect the powers of $v$ and the exponents. Up to constants the integrand is $v^{(\nu+1)/2-1}e^{-bv}$ with $b=\frac12(1+t^2/\nu)$. The gamma function gives $\int_0^\infty v^{a-1}e^{-bv}dv=\Gamma(a)/b^a$, here with $a=(\nu+1)/2$. The powers of 2 cancel, and

$$
f(t)=\frac{\Gamma\left(\frac{\nu+1}{2}\right)}{\sqrt{\nu\pi}\thinspace\Gamma\left(\frac\nu2\right)}\left(1+\frac{t^2}{\nu}\right)^{-(\nu+1)/2} .
$$

So a t distribution is a mixture of normal curves of different widths, narrow ones from samples with a large $S$ and wide ones from samples with a small $S$. William Gosset found it in 1908 while working for the Guinness brewery, where samples were small. He published under the name "Student".

![Densities of t with 1 and 4 degrees of freedom and of the normal distribution, on a linear and on a logarithmic scale; the t curves are lower in the middle and much higher far out](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/student_t_distribution_densities.svg)

On the left the curves look alike. The logarithmic scale on the right shows the real difference. The normal density falls like $e^{-t^2/2}$, the t density only like the power $t^{-(\nu+1)}$. A value beyond $\pm4$ has the probability 0.00006 for the normal distribution and 0.016 for $t(4)$, about 250 times as much.

As $\nu$ grows, $V/\nu$ settles at 1, the yardstick becomes reliable, and $(1+t^2/\nu)^{-(\nu+1)/2}$ turns into $e^{-t^2/2}$. The normal distribution is the limit.

The mean is 0 by symmetry. For the variance, use the independence and $E[1/V]=1/(\nu-2)$ from the chi-square note:

$$
\mathrm{Var}(T)=E[Z^2]\cdot E\left[\frac{\nu}{V}\right]=\frac{\nu}{\nu-2}\quad\text{for }\nu>2 .
$$

It is larger than 1 and infinite for $1<\nu\leq2$. In general the heavy tail allows only moments of an order below $\nu$. With $\nu=1$ not even the mean exists. That is the Cauchy distribution, for which the [central limit theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md) fails.

## How much it matters

The table gives the 0.975 quantile, the number that replaces 1.96 in a 95% interval, and what happens to someone who uses 1.96 all the same.

| Sample size $n$ | 2 | 3 | 5 | 10 | 30 | 100 |
| --- | --: | --: | --: | --: | --: | --: |
| $t_{0.975,n-1}$ | 12.71 | 4.30 | 2.78 | 2.26 | 2.05 | 1.98 |
| True coverage with 1.96 | 70.0% | 81.1% | 87.8% | 91.8% | 94.0% | 94.7% |

With two values almost nothing is known about the spread, and the interval must be enormous. With 30 the error of the normal curve is small for a 95% interval. This is the origin of the rule "t up to 30, then normal". There is no reason to follow it when a computer is at hand.

## The answer about the tyres

```python
from scipy.stats import norm, ttest_1samp

saved = [1, 4, 2, -1, 4]
result = ttest_1samp(saved, 0)
low, high = result.confidence_interval(0.95)
print(f"t = {result.statistic:.2f} with {result.df} degrees of freedom")
print(f"p-value {result.pvalue:.3f}, from the normal curve {2 * norm.sf(result.statistic):.3f}")
print(f"95% interval {low:.2f} to {high:.2f}")
```

```text
t = 2.11 with 4 degrees of freedom
p-value 0.103, from the normal curve 0.035
95% interval -0.63 to 4.63
```

By hand, the interval is

$$
\bar x\pm t_{0.975,4}\frac{s}{\sqrt n}=2\pm2.776\cdot0.949=2\pm2.63 .
$$

With tyres that make no difference, a mean at least this far from zero comes up in about one of ten such experiments. The interval contains zero, but also a saving of 4.6 metres. So the five cars do *not* show that the tyres are equally good. They show that five cars are too few. The normal curve would have given 0.14 to 3.86 and a false confidence. What a test decides and how to read an interval is explained in the notes on [hypothesis testing](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/hypothesis_testing.md) and [confidence intervals](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md).

Note what we did with the data. The cars differ a lot among themselves, with braking distances from 38 to 57 metres on the old tyres. By using the differences within each car, we removed this variation. The variance of a difference is

$$
\mathrm{Var}(X-Y)=\mathrm{Var}(X)+\mathrm{Var}(Y)-2\thinspace\mathrm{Cov}(X,Y)=60.5+47-2\cdot51.5=4.5 .
$$

Had we treated the ten distances as two separate groups of five, the standard error would have been $\sqrt{60.5/5+47/5}=4.64$ metres instead of 0.95, and the 2 metres would have been invisible. Pairing has to be planned before the experiment. It cannot be introduced afterwards because it gives a nicer result.

## The next car is another question

The interval above is about the *mean* saving. What may the owner of one more car expect? The next difference deviates from $\mu$ by its own scatter $\sigma^2$, and $\bar X$ by $\sigma^2/n$. The difference between the two has the variance $\sigma^2(1+1/n)$, and again $S$ replaces $\sigma$:

$$
2\pm2.776\cdot2.12\cdot\sqrt{1+\tfrac15}=2\pm6.45 .
$$

From 4.5 metres worse to 8.5 metres better, everything is possible. This *prediction interval* does not shrink to zero with more data, because cars differ.

## Two separate groups

Often no pairing is possible. In an invented study, 20 people on diet A have a mean blood pressure of 120 with $s_1=8$, and 25 others on diet B have 130 with $s_2=10$. The difference of $-10$ has the estimated standard error

$$
\sqrt{\frac{s_1^2}{n_1}+\frac{s_2^2}{n_2}}=\sqrt{\frac{64}{20}+\frac{100}{25}}=\sqrt{3.2+4.0}=2.68,\qquad t=\frac{-10}{2.68}=-3.73 .
$$

Which t distribution belongs to it? Strictly speaking none, because a sum of two differently weighted chi-square variables is not a chi-square variable. *Welch's approximation* chooses the degrees of freedom so that at least the uncertainty of the variance estimate is right. An estimate of a variance $v$ that is based on $\nu$ degrees of freedom has the variance $2v^2/\nu$. For independent groups these variances add, so with $A=s_1^2/n_1$ and $B=s_2^2/n_2$ we require

$$
\frac{2(A+B)^2}{\nu}=\frac{2A^2}{n_1-1}+\frac{2B^2}{n_2-1} .
$$

Solved for $\nu$,

$$
\nu=\frac{(A+B)^2}{\frac{A^2}{n_1-1}+\frac{B^2}{n_2-1}}=\frac{7.2^2}{\frac{3.2^2}{19}+\frac{4^2}{24}}=43.0 .
$$

It is usually not a whole number, and the t density does not mind. Here the two-sided p-value is 0.0006 and the 95% interval $-10\pm2.017\cdot2.68$, from $-15.4$ to $-4.6$. The groups differ. Whether the diet is the reason depends on how people were assigned to it.

If one is willing to assume that both groups have the *same* variance, the squared deviations of both can be put together:

$$
s_p^2=\frac{(n_1-1)s_1^2+(n_2-1)s_2^2}{n_1+n_2-2},\qquad T=\frac{\bar X_1-\bar X_2}{S_p\sqrt{1/n_1+1/n_2}}\sim t(n_1+n_2-2)\quad\text{if }\mu_1=\mu_2 .
$$

This is exact for normal data, but wrong if the variances differ and the group sizes too. Welch's version costs almost nothing when the variances are equal, so it is the better habit.

## When the data are not normal

The derivation used normal data twice, for the chi-square distribution of $S^2$ and for its independence of $\bar X$. In skewed data the independence breaks. Samples without a large value have a mean that is too small *and* a standard deviation that is too small, and both errors push $T$ in the same direction.

![Share of intervals that contain the mean: 95% for normal data with the t quantile, from 70% rising to 95% with 1.96, and between 88% and 94% for exponential data with the t quantile](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/student_t_distribution_coverage.svg)

For exponential data the simulated coverage (20,000 samples per point) is 88% for five values, 93% for 30 and 94% for 100. In contrast to intervals for a variance, it does get better with more data, because the central limit theorem takes care of the mean. Symmetric data with moderately heavy tails do little harm. A single gross outlier does: it inflates $s$, and the interval becomes so wide that it says nothing.

With five differences there is no way to check normality. Then the assumption has to come from experience with similar measurements.

## Relation to chi-square and F

The t distribution has a chi-square variable in its denominator. Its square is

$$
T^2=\frac{Z^2/1}{V/\nu},
$$

a chi-square variable with one degree of freedom over another one, each divided by its degrees of freedom. That is the definition of the [F distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/f_distribution.md) with 1 and $\nu$ degrees of freedom. For the tyres, $t^2=4.44$ gives the same p-value 0.103 in $F(1,4)$. The same t appears in [regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/simple_linear_regression.md), where a slope is divided by its estimated standard error. There $\nu$ is the number of observations minus the number of fitted coefficients.

## Questions

**1.** Under what circumstances would 0.035, the value from the normal curve, have been the right probability?

<details>
<summary>Answer</summary>

If $\sigma=2.12$ had been *known*, for example from hundreds of earlier tests with the same procedure. Then nothing in the denominator varies. In our experiment 2.12 comes from the same five cars, and it might just as well have come out as 1 or 3.

</details>

**2.** The experiment is repeated with ten cars. Suppose the mean is again 2 and $s$ again 2.12. What becomes of $t$, and why does the evidence grow for two reasons?

<details>
<summary>Answer</summary>

The estimated standard error falls to $2.12/\sqrt{10}=0.67$, so $t=2.98$. At the same time the yardstick is more reliable, with 9 degrees of freedom instead of 4. The two-sided p-value is 0.015, and the 95% interval is $2\pm2.262\cdot0.67=2\pm1.52$. With 4 degrees of freedom the same $t=2.98$ would have given 0.041.

</details>

**3.** "With $n=30$ one can use the normal distribution." Check this for a test at the level 0.001, whose normal limit is 3.29.

<details>
<summary>Answer</summary>

For $t(29)$ the probability beyond $\pm3.29$ is 0.0026, more than two and a half times the promised 0.001. The two distributions agree in the middle long before they agree in the tails. How good the approximation is depends on how far out one looks, not on $n$ alone.

</details>

**4.** Two people measure the same length twice each. Anna gets 10.1 and 10.3, Ben 10.19 and 10.21. Both have the mean 10.20. Give the 95% intervals. Would you believe that Ben is ten times as precise?

<details>
<summary>Answer</summary>

For two values $s=|x_1-x_2|/\sqrt2$, so $s/\sqrt2$ is half their distance: 0.1 for Anna and 0.01 for Ben. With $t_{0.975,1}=12.71$ the intervals are $10.20\pm1.27$ and $10.20\pm0.13$. Both rest on a single degree of freedom. Two readings of a person like Anna lie as close together as Ben's now and then by luck alone, so this is hardly evidence of greater precision. The quantile 12.71 is so large in order to cover such cases.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/sampling_and_sampling_distributions/student_t_distribution.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/sampling_and_sampling_distributions/student_t_distribution.ipynb).

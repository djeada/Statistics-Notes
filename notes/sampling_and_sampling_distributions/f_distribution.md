# F Distribution

A coffee roaster has two filling machines and wants to know whether the new one fills more evenly than the old one. A few bags from each are weighed, in grams (made-up numbers):

| Machine | Weights | Mean | Sum of squared deviations | Sample variance |
| --- | --- | --: | --: | --: |
| old | 251, 248, 254, 247, 250, 256 | 251 | 60 | 60/5 = 12 |
| new | 250, 249, 252, 250, 249 | 250 | 6 | 6/4 = 1.5 |

The variance of the old machine is eight times as large. That looks like a clear case. But a variance estimated from five or six bags is very uncertain, as the note on the [chi-square distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/chi_square_distribution.md) shows, and here two such estimates are divided by each other. How large does the ratio get when both machines are equally good?

The answer is the *F distribution*. It tells which ratios of two sample variances are ordinary. It has a second and even more important use. A comparison of several *means* can be turned into a ratio of two variances, and that is how the analysis of variance works.

## The ratio of two variances

Let the weights be independent and normal, with standard deviations $\sigma_1$ and $\sigma_2$. From the chi-square note we know that $U=d_1S_1^2/\sigma_1^2$ and $V=d_2S_2^2/\sigma_2^2$ have chi-square distributions with $d_1=n_1-1$ and $d_2=n_2-1$ degrees of freedom. If $\sigma_1=\sigma_2$, the unknown $\sigma$ cancels in the ratio:

$$
F=\frac{S_1^2}{S_2^2}=\frac{U/d_1}{V/d_2} .
$$

The distribution of the right side, with independent $U\sim\chi^2(d_1)$ and $V\sim\chi^2(d_2)$, is called $F(d_1,d_2)$. The first number belongs to the numerator, the second to the denominator, and they must not be exchanged. For our machines it is $F(5,4)$.

![Density of the ratio for two equally good machines with 5 and 4 degrees of freedom: a high peak below 1, a mean of 2, a long tail to the right, and our ratio of 8 just before the outer 2.5% that begins at 9.36](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/f_distribution_machines.svg)

With equal machines, 95% of the ratios lie between 0.14 and 9.36. Our 8 is inside. So a ratio of eight can still be the work of chance. The probability of a ratio of 8 or more is 0.033. If a ratio of this size in the other direction would have surprised us as much, we must double it, which gives the two-sided p-value 0.066.

## Deriving the density

Consider the total $U+V$ and the *share* of the first part,

$$
Q=\frac{U}{U+V} .
$$

In the example, the old machine contributes $60/66=0.91$ of all squared deviations. The densities of $U$ and $V$ are proportional to $u^{a-1}e^{-u/2}$ and $v^{b-1}e^{-v/2}$ with $a=d_1/2$ and $b=d_2/2$. Write $u=qs$ and $v=(1-q)s$, where $s$ is the total. A small rectangle $dq\thinspace ds$ corresponds to an area $s\thinspace dq\thinspace ds$ in terms of $u$ and $v$, so the joint density of $q$ and $s$ is proportional to

$$
(qs)^{a-1}\bigl((1-q)s\bigr)^{b-1}e^{-s/2}\cdot s=q^{a-1}(1-q)^{b-1}\cdot s^{a+b-1}e^{-s/2} .
$$

It splits into a factor with $q$ alone and a factor with $s$ alone. The share is therefore independent of the total, and its density is proportional to $q^{a-1}(1-q)^{b-1}$. That is the [beta distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/beta_distribution.md) with the parameters $d_1/2$ and $d_2/2$.

The ratio we want is a function of the share:

$$
F=\frac{d_2}{d_1}\cdot\frac{Q}{1-Q},\qquad Q=\frac{d_1F}{d_1F+d_2} .
$$

So every question about $F$ is a question about a share. $F\geq8$ means $Q\geq40/44=0.91$, and the beta distribution with parameters 2.5 and 2 gives this the probability 0.033, as above. Differentiating with respect to $x$ turns the density of $Q$ into that of $F$:

$$
f(x)=\frac{(d_1/d_2)^{d_1/2}}{B(d_1/2,d_2/2)}\thinspace x^{d_1/2-1}\left(1+\frac{d_1}{d_2}x\right)^{-(d_1+d_2)/2},\qquad x>0,
$$

where $B$ is the beta function.

## What the shape tells

![Densities of F with 2 and 6, 5 and 4, 5 and 50, and 50 and 50 degrees of freedom; only with many degrees of freedom on both sides do they concentrate around 1](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/f_distribution_densities.svg)

One might expect a ratio of equal variances to be 1 on average. It is not. The numerator and the denominator are independent, and the chi-square note gives $E[1/V]=1/(d_2-2)$, so

$$
E[F]=E\left[\frac{U}{d_1}\right]\cdot E\left[\frac{d_2}{V}\right]=\frac{d_2}{d_2-2}\qquad\text{for }d_2>2 .
$$

For $F(5,4)$ the mean is 2. A denominator that happens to be close to zero makes the ratio enormous, and nothing on the other side can balance that. The number of degrees of freedom in the *denominator* decides how heavy the right tail is. For $d_2\leq2$ the mean is infinite, and for $d_2\leq4$, as in our example, the variance is. For $d_2>4$ it is

$$
\mathrm{Var}(F)=\frac{2d_2^2(d_1+d_2-2)}{d_1(d_2-2)^2(d_2-4)} .
$$

Exchanging numerator and denominator gives $1/F\sim F(d_2,d_1)$. A lower quantile of one distribution is therefore the reciprocal of an upper quantile of the other. The 0.975 quantile of $F(4,5)$ is 7.39, and $1/7.39=0.135$ is the 0.025 quantile of $F(5,4)$. Old tables print upper quantiles only for this reason.

## How much better is the new machine?

The p-value says little about the size of the difference. An interval says more. Whatever the true variances are, $(S_1^2/\sigma_1^2)/(S_2^2/\sigma_2^2)$ has the distribution $F(5,4)$ and lies between 0.135 and 9.36 with probability 0.95. Solve this for the true ratio:

$$
\frac{8}{9.36}=0.85\leq\frac{\sigma_1^2}{\sigma_2^2}\leq\frac{8}{0.135}=59 .
$$

```python
import numpy as np
from scipy.stats import f

old = [251, 248, 254, 247, 250, 256]
new = [250, 249, 252, 250, 249]
ratio = np.var(old, ddof=1) / np.var(new, ddof=1)
law = f(len(old) - 1, len(new) - 1)
p = 2 * min(law.sf(ratio), law.cdf(ratio))
print(f"ratio {ratio:.1f}, two-sided p-value {p:.3f}")
print(f"95% interval {ratio / law.ppf(0.975):.2f} to {ratio / law.ppf(0.025):.1f}")
```

```text
ratio 8.0, two-sided p-value 0.066
95% interval 0.85 to 59.1
```

The old machine may be slightly better than the new one or scatter with 59 times its variance. The data favor the new machine, but eleven bags cannot settle the matter. It would take 11 bags from *each* machine to make a ratio of 4 significant at the 5% level, and 35 from each for a ratio of 2. Comparing spreads takes much more data than comparing means.

## Comparing means with a ratio of variances

Three varieties of wheat are grown on three plots each. The yields (made up again) are 1, 3, 5 for variety A, 4, 5, 6 for B, and 5, 8, 8 for C.

![Yields of the three varieties as dots with their group means 3, 5 and 7 and the overall mean 5](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/f_distribution_groups.svg)

The group means are 3, 5 and 7. Do the varieties differ, or do means of three plots scatter like this anyway?

Assume that all plots have the same variance $\sigma^2$ and that the varieties do not differ. Then there are two ways to estimate $\sigma^2$.

The first looks *within* the groups. The squared deviations from the group means add up to $8+2+6=16$. Each group has lost one degree of freedom for its mean, so $9-3=6$ remain and the estimate is $16/6=2.67$.

The second looks *between* the groups. A mean of three plots has the variance $\sigma^2/3$. The three means 3, 5 and 7 have the sample variance 4, so $3\cdot4=12$ is also an estimate of $\sigma^2$, with 2 degrees of freedom.

If the varieties are equal, both numbers estimate the same thing, and their ratio

$$
F=\frac{12}{2.67}=4.5
$$

comes from $F(2,6)$. The two estimates are independent, because for normal data the means of the groups are independent of the deviations within them. If the varieties differ, the first estimate is not affected, but the second becomes too large. Only large ratios speak for a difference, so only the upper tail counts.

For 2 degrees of freedom in the numerator the tail can be calculated by hand. $\chi^2(2)$ is an exponential distribution with $P(U>u)=e^{-u/2}$. The event $F>x$ means $U>2xV/d_2$. Average over $V$, using the moment generating function $E[e^{tV}]=(1-2t)^{-d_2/2}$ with $t=-x/d_2$:

$$
P(F>x)=E\left[e^{-xV/d_2}\right]=\left(1+\frac{2x}{d_2}\right)^{-d_2/2},\qquad P(F>4.5)=\left(1+\frac96\right)^{-3}=2.5^{-3}=0.064 .
$$

If the varieties were equal, group means as different as these would come up in 6.4% of such experiments. That is not much of a proof. The note on the [analysis of variance](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/analysis_of_variance.md) continues from here. In general, with $k$ groups, $N$ observations, the sum of squares between groups SSB and within groups SSW,

$$
F=\frac{\mathrm{SSB}/(k-1)}{\mathrm{SSW}/(N-k)}\sim F(k-1,N-k)\quad\text{if all means are equal}.
$$

## The same distribution, once fragile and once sturdy

Both uses assume normal data. How much this matters differs completely. The figure shows simulations with exponential data in which all groups are really equal, so that a 5% test should give false alarms in 5% of the cases.

![False alarms with exponential data: the variance ratio starts at 18% with 5 observations per group and rises to 32% with 200, the analysis of variance stays between 4% and 5%](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/f_distribution_false_alarms.svg)

The analysis of variance hardly notices (each point rests on 20,000 repetitions). Its numerator is built from means, and means become normal by the [central limit theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md). The ratio of two variances goes wrong in 18% of the cases with five observations per group and in 32% with 200. More data make it worse. Skewed data have a sample variance that scatters more than the chi-square distribution allows, and this never goes away.

So do not use the variance ratio unless you have good reasons to believe in normal data. It is a particularly poor idea to use it as a preliminary test before comparing means, since it reacts to skewness more than to unequal variances. *Levene's test* (`scipy.stats.levene`) compares the average absolute deviations from the group medians and is much less sensitive. The analysis of variance has a weakness of its own. If the variances are unequal and the group sizes too, its error rate is no longer right.

## Relation to t and chi-square

With one degree of freedom in the numerator, $U$ is the square of a standard normal variable. Then $F$ is the square of a [t variable](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md): if $T\sim t(\nu)$, then $T^2\sim F(1,\nu)$. An analysis of variance with two groups and a two-sided t test with a pooled variance always give the same p-value. The F test loses the sign, but it can handle more than one difference at a time.

If the denominator has very many degrees of freedom, $V/d_2$ is practically 1, and $d_1F$ is practically $\chi^2(d_1)$. The variance in the denominator is then as good as known.

In [regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/multiple_regression.md) the F distribution tests several coefficients at once. Fit a full model with $p$ coefficients and a simpler one in which $q$ of them are left out. The residual sum of squares SSE grows from the full to the simpler model. If the left-out coefficients are really zero and the errors are independent and normal with equal variance, then

$$
F=\frac{(\mathrm{SSE}_{\text{simple}}-\mathrm{SSE}_{\text{full}})/q}{\mathrm{SSE}_{\text{full}}/(n-p)}\sim F(q,n-p) .
$$

The numerator is again a second estimate of the error variance that becomes too large if the simple model is wrong. The simple model must be contained in the full one, and both must be fitted to the same data.

## Questions

**1.** A colleague always puts the larger variance on top and rejects if the ratio exceeds the 0.95 quantile. He claims to test at the 5% level. Is that right?

<details>
<summary>Answer</summary>

No. By choosing the larger one *after* seeing the data he looks at both tails, and each of them has the probability 0.05. For equal sample sizes his error rate is exactly 10%. He needs the 0.975 quantile, or he has to fix in advance which variance goes on top.

</details>

**2.** Suppose the variance 1.5 of the new machine were not estimated from five bags but known from many thousands. What would the ratio of 8 mean then?

<details>
<summary>Answer</summary>

Then $5\cdot8=40$ comes from a chi-square distribution with 5 degrees of freedom if the machines are equal. A value of 40 or more has the probability 0.00000015. With the uncertain denominator it was 0.033. Almost all the doubt in the example came from the four degrees of freedom of the second machine.

</details>

**3.** The yields of wheat have the sample variance 20 on 15 plots of one field and 30 on 12 plots of another. The two-sided p-value is 0.47 and the 95% interval for the ratio of the variances goes from 0.20 to 2.06. "So the fields are equally uneven." Do you agree?

<details>
<summary>Answer</summary>

No. The interval contains 1, but also 0.2 and 2. The first field may have a fifth of the variance of the second, or twice as much. The data are compatible with equality and also with large differences. Failing to find a difference is not the same as showing that there is none.

</details>

**4.** In an analysis of variance with three groups of three, someone finds $F=0.01$. Is this an especially good confirmation that the means are equal?

<details>
<summary>Answer</summary>

It is suspicious. If the means are equal, $F$ should be around 1. The probability of a value of 0.01 or less is $1-(1+0.02/6)^{-3}=0.01$. The group means are more alike than chance allows. Perhaps the groups were balanced on purpose, so that each contains a high and a low plot, and the observations are not independent. Or the wrong numbers were entered.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/sampling_and_sampling_distributions/f_distribution.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/sampling_and_sampling_distributions/f_distribution.ipynb).

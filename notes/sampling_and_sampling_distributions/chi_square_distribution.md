# Chi-Square Distribution

A machine fills bags with 250 grams of coffee. Nobody expects every bag to be exact, but the maker of the machine promises that the weights scatter with a standard deviation of only 2 grams. You weigh six bags (the numbers are made up):

```text
251  248  254  247  250  256
```

Their mean is 251 g, and the squared deviations from it are $0,9,9,16,1,25$ with the sum 60. The sample variance is $s^2=60/5=12$, so $s=3.5$ g. That is well above 2 g. Has the promise been broken, or can six good bags scatter this much by accident?

For a question about a mean we would compare with the normal distribution. Here the question is about a sum of squares, and a sum of squares cannot be normal. It is never negative, and it has a long tail to the right. The distribution that describes it is the *chi-square distribution*, written $\chi^2$. This note derives it, answers the question about the coffee, and explains why the same distribution also judges whether a die is fair.

## Squares of normal values

Take $k$ independent standard normal variables, square them and add them up:

$$
Q=Z_1^2+Z_2^2+\cdots+Z_k^2 .
$$

The distribution of $Q$ is the chi-square distribution with $k$ *degrees of freedom*, $Q\sim\chi^2(k)$. The degrees of freedom are simply the number of independent squares.

![Densities for 1, 2, 3, 5 and 10 degrees of freedom; they move to the right, become wider and more symmetric](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/chi_square_distribution_densities.svg)

*Center and spread.* Since $Z$ has mean 0 and variance 1, $E[Z^2]=1$. Its square has the variance $E[Z^4]-1=3-1=2$. Adding $k$ independent terms gives

$$
E[Q]=k,\qquad \mathrm{Var}(Q)=2k .
$$

*The density.* The point $(Z_1,\ldots,Z_k)$ lies in a $k$-dimensional space, and $Q$ is the square of its distance $r$ from the origin. The joint density of the $k$ values is a constant times $e^{-z_1^2/2}\cdots e^{-z_k^2/2}=e^{-r^2/2}$, the same everywhere on a sphere of radius $r$. The probability of a distance between $r$ and $r+dr$ is this density times the volume of a thin shell, and that volume is proportional to $r^{k-1}dr$. Now replace $r$ by $\sqrt q$, so that $dr$ becomes $dq/(2\sqrt q)$. The factor $r^{k-1}dr$ turns into a constant times $q^{(k-1)/2}q^{-1/2}dq=q^{k/2-1}dq$. Thus

$$
f(q)=\frac{1}{2^{k/2}\Gamma(k/2)}\thinspace q^{k/2-1}e^{-q/2},\qquad q>0 .
$$

The factor in front makes the total probability 1. It comes from the definition of the gamma function, $\int_0^\infty q^{k/2-1}e^{-q/2}dq=2^{k/2}\Gamma(k/2)$.

The two factors explain the pictures. The power counts how much room there is at a given distance, the exponential how unlikely large values are. For $k=2$ the power is 1 and an exponential distribution with mean 2 remains. For $k=1$ the density grows without limit near zero, though the area below it stays finite.

With this formula the chi-square distribution is a [gamma distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/gamma_distribution.md) with shape $k/2$ and rate $1/2$, and it makes sense for fractional $k$ too. Its moment generating function is $E[e^{tQ}]=(1-2t)^{-k/2}$ for $t<1/2$. Other averages follow by multiplying the density with $q^r$, which only changes the power and therefore the constant:

$$
E[Q^r]=2^r\frac{\Gamma(k/2+r)}{\Gamma(k/2)}\quad\text{for }r>-\frac k2,\qquad\text{in particular}\quad E\left[\frac1Q\right]=\frac{1}{k-2}\quad\text{for }k>2 .
$$

The last one will be needed for the t and F distributions. The skewness is $\sqrt{8/k}$. It goes to zero, and for large $k$ the distribution approaches the normal distribution with mean $k$ and variance $2k$, as the [central limit theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md) demands of a sum with many terms.

## From bags to degrees of freedom

Suppose the weights are independent and normal with mean $\mu$ and standard deviation $\sigma$. If we knew $\mu$, each $(X_i-\mu)/\sigma$ would be standard normal and the sum of the $n$ squares would be $\chi^2(n)$. But we measured the deviations from the *sample mean*. The result is

$$
\frac{\sum_i(X_i-\bar X)^2}{\sigma^2}=\frac{(n-1)S^2}{\sigma^2}\sim\chi^2(n-1) .
$$

One degree of freedom is lost. The usual explanation is that the deviations add up to zero, so that the last one is determined by the others. True, but why does the sum of $n$ dependent squares behave exactly like $n-1$ independent ones? The picture for $n=2$ shows it.

![Cloud of 700 simulated pairs of standard normal values with two rotated axes; one marked point is split into a part along the diagonal, its mean, and a part across, its spread](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/chi_square_distribution_rotation.svg)

Each point is a sample of two values. Along the diagonal both values are equal, and the position in this direction only tells the mean. The distance from the diagonal tells how different the two values are. The cloud is round, because its density depends on the distance from the center alone. A round cloud looks the same after a rotation. So the coordinates along the two rotated axes are again independent standard normal variables. The spread is described by *one* of them.

With $n$ values the argument is the same. Rotate the axes so that the first points in the direction $(1,1,\ldots,1)$. The coordinate along it is $\sqrt n\thinspace\bar X$. The other $n-1$ coordinates measure the differences between the values. In them $\mu$ cancels, and each is normal with mean 0 and variance $\sigma^2$. A rotation does not change lengths, so

$$
\sum_iX_i^2=n\bar X^2+(\text{sum of the other }n-1\text{ squares}).
$$

The left side minus $n\bar X^2$ is $\sum_i(X_i-\bar X)^2$. It consists of $n-1$ independent squares.

Try it with the first three bags, 251, 248 and 254. Two directions perpendicular to $(1,1,1)$ and to each other are $(1,-1,0)/\sqrt2$ and $(1,1,-2)/\sqrt6$. The coordinates are

$$
\frac{251-248}{\sqrt2}=2.12,\qquad\frac{251+248-2\cdot254}{\sqrt6}=-3.67 .
$$

Their squares are 4.5 and 13.5, together 18. The three squared deviations from the mean 251 are 0, 9 and 9, also 18. Three dependent numbers have become two independent ones.

The rotation yields a second result for free. $\bar X$ depends on the first coordinate only and $S^2$ on the others only, so for normal data *the mean and the variance of a sample are independent*. [Student's t distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md) is built on this fact.

## Was the promise broken?

If $\sigma=2$, the sum of squares of the six bags divided by $\sigma^2$ is

$$
\frac{60}{2^2}=15,
$$

a value from the chi-square distribution with 5 degrees of freedom. Its mean is 5 and its standard deviation $\sqrt{10}=3.2$, so 15 is far out.

![Chi-square density with 5 degrees of freedom; 95% of the area lies between 0.83 and 12.83, and the value 15 of the six bags lies in the right tail](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/chi_square_distribution_bags.svg)

```python
import numpy as np
from scipy.stats import chi2

bags = np.array([251, 248, 254, 247, 250, 256])
ss = np.sum((bags - bags.mean()) ** 2)
print(f"P(as large or larger) = {chi2(5).sf(ss / 2**2):.4f}")
low, high = np.sqrt(ss / chi2(5).ppf([0.975, 0.025]))
print(f"95% interval for sigma: {low:.2f} to {high:.2f}")
```

```text
P(as large or larger) = 0.0104
95% interval for sigma: 2.16 to 8.50
```

A machine that keeps the promise produces such a scatter, or a larger one, in about 1% of all samples of six bags. That is a good reason to complain. (How to decide on the basis of such a probability is the subject of the note on [hypothesis testing](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/hypothesis_testing.md).)

The second line answers what $\sigma$ may really be. Between the quantiles 0.83 and 12.83 lies 95% of the distribution, so with probability 0.95

$$
0.83\leq\frac{\sum_i(X_i-\bar X)^2}{\sigma^2}\leq12.83 .
$$

Solve both inequalities for $\sigma^2$. The large quantile gives the small limit:

$$
\frac{60}{12.83}=4.68\leq\sigma^2\leq\frac{60}{0.83}=72.2,\qquad 2.16\leq\sigma\leq8.50 .
$$

The interval is not symmetric around $s=3.5$, and it is enormous. Six bags tell very little about a standard deviation. The variance of $S^2$ shows how slowly this improves. From $\mathrm{Var}(Q)=2(n-1)$ follows

$$
\mathrm{Var}(S^2)=\frac{\sigma^4}{(n-1)^2}\cdot2(n-1)=\frac{2\sigma^4}{n-1} .
$$

For six bags the standard deviation of $S^2$ is $\sqrt{2/5}=0.63$ times the value that it should estimate. If you want $s$ to be within 10% of $\sigma$ in 95% of all samples, you need about 190 bags.

## When the data are not normal

For means, normality hardly matters once the sample is large. For variances it matters always. Without normality the variance of $S^2$ is

$$
\mathrm{Var}(S^2)=\sigma^4\left(\frac{2}{n-1}+\frac{\kappa-3}{n}\right),
$$

where $\kappa=E[(X-\mu)^4]/\sigma^4$ is the kurtosis, 3 for the normal distribution. The exponential distribution has $\kappa=9$. For large samples the variance of $S^2$ is then about $8\sigma^4/n$ instead of $2\sigma^4/n$, so $S^2$ scatters twice as widely as the chi-square formula believes. The interval is only half as wide as it should be, for every sample size.

![Simulated share of 95% intervals that contain the true value, for sample sizes from 6 to 1,000: 95% for normal data, about 99% or more for uniform data, and a decline from 81% to 67% for exponential data](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/chi_square_distribution_coverage.svg)

Each point rests on 10,000 simulated samples, the dashed lines are the limits for large $n$. With exponential data the "95% interval" contains the true standard deviation in 81% of the samples of six and in 67% of the samples of 1,000. More data make it worse. The central limit theorem does make $S^2$ normal, but around it the wrong width remains. With uniform data the interval is needlessly wide.

So look at the data before using this interval, and remember that six bags cannot show whether they are normal. If there are outliers, use the [bootstrap](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/resampling.md) or a measure of spread that is less sensitive to them.

## Why counts follow the same curve

A die is rolled 60 times and shows its faces 8, 9, 13, 7, 12 and 11 times. A fair die gives 10 of each on average. *Pearson's statistic* adds up the squared differences between observed counts $O_i$ and expected counts $E_i$, each divided by the expected count:

$$
\sum_i\frac{(O_i-E_i)^2}{E_i}=\frac{4+1+9+9+4+1}{10}=2.8 .
$$

It is compared with a chi-square distribution, although no normal measurement is in sight. Why?

Start with two categories, such as heads and tails, with probabilities $p$ and $1-p$ and $N$ tosses. Whatever is missing from one count is surplus in the other, so $O_2-E_2=-(O_1-E_1)$. Therefore

$$
\frac{(O_1-Np)^2}{Np}+\frac{(O_2-N(1-p))^2}{N(1-p)}=(O_1-Np)^2\left(\frac{1}{Np}+\frac{1}{N(1-p)}\right)=\frac{(O_1-Np)^2}{Np(1-p)} .
$$

On the right stands the square of a standardized binomial count. By the central limit theorem this count is approximately standard normal for large $N$, so its square is approximately $\chi^2(1)$. Two categories, one degree of freedom. Dividing by $E_i$ is exactly what makes it come out right.

With $m$ categories, consider the terms $R_i=(O_i-Np_i)/\sqrt{Np_i}$, whose squares are added. Each has the variance $1-p_i$, a little less than 1. The counts have a fixed total, and this ties the $R_i$ together: $\sum_i\sqrt{p_i}\thinspace R_i=0$. The point $(R_1,\ldots,R_m)$ can only move perpendicular to one fixed direction, just as our deviations could only move perpendicular to $(1,\ldots,1)$. In the remaining $m-1$ directions it has the variance 1, and by the central limit theorem it becomes normal. The sum of squares is approximately $\chi^2(m-1)$.

For the die, that is again 5 degrees of freedom, and $P(\chi^2(5)\geq2.8)=0.73$. A fair die deviates this much or more in about three of four experiments. That does not prove that the die is fair, but these 60 rolls give no reason to doubt it.

![Exact distribution of the statistic for 60 rolls of a fair die as bars, with the chi-square curve on top, which fits closely](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/chi_square_distribution_die.svg)

For the bags the chi-square distribution was exact, provided that the weights are normal. For counts it is an approximation. The bars show the exact distribution for 60 rolls, and the exact probability is 0.75 instead of 0.73. For small expected counts it gets worse. With 6 rolls the statistic can take only nine different values. The exact probability of 6 or more is then 0.41, while the curve says 0.31.

If the probabilities $p_i$ are not given but estimated from the same counts, further degrees of freedom are lost, one for each estimated number. This is what happens in a test of independence in a table. The note on [categorical data](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data.md) carries out such tests and says what to do about small counts.

## The other two distributions

The chi-square distribution is the building block of its two relatives. [Student's t](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md) is a standard normal variable divided by $\sqrt{Q/k}$, with an independent $Q\sim\chi^2(k)$. It describes a mean that is measured in units of an *estimated* standard error. [F](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/f_distribution.md) is the ratio of two independent chi-square variables, each divided by its degrees of freedom, and compares two estimated variances.

In [regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/multiple_regression.md) the rotation argument works too. Fitting $p$ coefficients uses up $p$ directions instead of one. With independent normal errors of equal variance, the sum of the squared residuals divided by $\sigma^2$ is $\chi^2(n-p)$.

## Questions

**1.** On the next day you weigh six more bags. Their mean is different, and the sum of the squared deviations from *that* mean is 40. Combine the two days to test the promise $\sigma=2$.

<details>
<summary>Answer</summary>

Each day gives an independent chi-square value with 5 degrees of freedom, $60/4=15$ and $40/4=10$. A sum of independent squares stays a sum of independent squares, so $15+10=25$ belongs to $\chi^2(10)$, and $P(\chi^2(10)\geq25)=0.0053$. The evidence has become stronger. Throwing the twelve weights together and using one common mean would be wrong if the machine was set differently on the two days, because the change of the mean would then count as scatter.

</details>

**2.** Someone objects: "The machine is set to 250 g, so measure the deviations from 250 and not from 251." What changes, and what is the risk?

<details>
<summary>Answer</summary>

The sum of squares becomes $1+4+16+9+0+36=66$, which is $60+6\cdot1^2$. No mean was estimated, so there are 6 degrees of freedom. $P(\chi^2(6)\geq66/4)=P(\chi^2(6)\geq16.5)=0.011$, nearly the same as before. The risk is that the true mean is not 250. Then a wrong setting also enlarges the sum, and a precise but badly adjusted machine is accused of scattering.

</details>

**3.** Suppose the die is rolled more often and all six percentages stay exactly the same. How often must the 60 rolls be repeated until the statistic exceeds 11.07, the value that a fair die exceeds in 5% of the cases?

<details>
<summary>Answer</summary>

If all counts are multiplied by $c$, the numerators grow by $c^2$ and the denominators by $c$, so the statistic is $2.8c$. For $c=4$, that is 240 rolls, it is 11.2 and just exceeds 11.07. The same percentages can be harmless or suspicious. The statistic measures how strong the evidence is, not how unfair the die is.

</details>

**4.** A student claims to have rolled a die 60 times and reports the counts 10, 10, 10, 10, 11, 9. Would you congratulate him on his fair die?

<details>
<summary>Answer</summary>

The statistic is $(1+1)/10=0.2$. The probability of a value this *small* is $P(\chi^2(5)\leq0.2)=0.0009$, and the exact calculation gives 0.0021. Random counts scatter, and these hardly do. It is more plausible that the numbers were invented. The lower tail of the chi-square distribution detects data that fit too well.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/sampling_and_sampling_distributions/chi_square_distribution.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/sampling_and_sampling_distributions/chi_square_distribution.ipynb).

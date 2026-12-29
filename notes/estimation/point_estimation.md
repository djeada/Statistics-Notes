# Point Estimation

A pump in a cellar fails now and then. After each repair somebody writes down how many days it ran until the next failure (made-up numbers):

```text
3  11  1  6  4
```

How often does this pump fail? Five failures in 25 days make $5/25=0.2$ failures per day. That is a *point estimate*, a single number for an unknown quantity. It looks as if there were nothing to discuss.

But other rules are possible. Someone could argue that the median interval is 4 days and calculate a rate from that. Someone else could say that five intervals are few and that one should be careful and report less. Which rule is the best one? And where do such rules come from when the quantity is less simple than a rate? This note answers the first question by looking at the errors a rule makes over many samples, and the second with two general recipes, the method of moments and maximum likelihood.

## Judge the rule, not the number

The unknown quantity is called the *parameter*, here the failure rate $\lambda$. An *estimator* is a rule that turns data into a guess, and the number it gives for one data set is the *estimate*. Whether 0.2 is a good estimate we cannot know, because $\lambda$ is unknown. What we can examine is the rule. If the true rate were such and such, which guesses would the rule produce, and how far off would they be?

For this we need a model. Suppose that the pump does not age, so that the intervals $X_1,\ldots,X_n$ are independent and [exponentially distributed](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/exponential_distribution.md) with rate $\lambda$. Then the total $Y=X_1+\cdots+X_n$ has a gamma distribution, and we can compare three rules exactly: $5/Y$, the obvious one, and the more cautious $4/Y$ and $3/Y$.

![Densities of the three estimators for a true rate of 0.2; 5/total has the longest tail to the right, and the averages are 0.25, 0.2 and 0.15](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/estimation/point_estimation_rates.svg)

This is the [sampling distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/sampling_distributions.md) of each rule if the true rate is 0.2. Two properties matter.

The *bias* is the average guess minus the truth, $E[\hat\theta]-\theta$. The *variance* tells how much the guesses scatter around their own average. Its square root is the [standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md).

Surprisingly, the obvious rule is biased. The density of $Y$ is $\lambda^ny^{n-1}e^{-\lambda y}/(n-1)!$. Multiply it by $1/y$, and it becomes the density for $n-1$ intervals, times $\lambda/(n-1)$. So

$$
E\left[\frac1Y\right]=\frac{\lambda}{n-1},\qquad E\left[\frac nY\right]=\frac{n}{n-1}\lambda .
$$

With five intervals the obvious rule gives 1.25 times the true rate on average. The reason is that $1/Y$ is a curved function. A total that is too small by 10 days raises the guess more than a total that is too large by 10 days lowers it. The mean interval $\bar X$ is an unbiased estimator of $1/\lambda$, but its reciprocal is not unbiased for $\lambda$. The rule $4/Y$ repairs this, since $4\cdot\lambda/4=\lambda$. (With a single interval nothing can be repaired: the average of $1/Y$ is then infinite, because very short intervals give enormous guesses.)

## Bias and variance together

Is the unbiased rule then the best? What we suffer from is the total error, so measure that. The *mean squared error* of an estimator is $E[(\hat\theta-\theta)^2]$. Split the error into two parts, with $m=E[\hat\theta]$:

$$
\hat\theta-\theta=(\hat\theta-m)+(m-\theta) .
$$

The first part is random with the average 0, the second is a fixed number, the bias. Squaring gives a mixed term $2(\hat\theta-m)(m-\theta)$ whose average is zero. What remains is

$$
\mathrm{MSE}(\hat\theta)=E[(\hat\theta-m)^2]+(m-\theta)^2=\mathrm{Var}(\hat\theta)+\mathrm{Bias}(\hat\theta)^2 .
$$

For the three rules the same trick with the density gives $E[1/Y^2]=\lambda^2/((n-1)(n-2))$, and with it all entries of the table, for $n=5$:

| Estimator | Bias | Variance | Mean squared error |
| --- | ---: | ---: | ---: |
| $5/Y$ | $+0.25\lambda$ | $0.521\lambda^2$ | $0.583\lambda^2$ |
| $4/Y$ | 0 | $0.333\lambda^2$ | $0.333\lambda^2$ |
| $3/Y$ | $-0.25\lambda$ | $0.188\lambda^2$ | $0.250\lambda^2$ |

The unbiased rule beats the obvious one, but the best of the three is $3/Y$, which is too low on average. A smaller factor reduces the scatter, and this gains more than the bias costs. Our data give 0.2, 0.16 and 0.12 failures per day.

Being unbiased is a pleasant property, not a goal in itself. It becomes important when many estimates are averaged, because their scatter cancels and their common bias does not.

## No rule is best everywhere

For the pump the ranking is the same for every $\lambda$. Usually it is not. Take $S$ successes in $n$ trials with success probability $p$. The share $S/n$ is unbiased and has the mean squared error $p(1-p)/n$. A competitor pretends to have seen two more successes and two more failures, $(S+2)/(n+4)$. It pulls every estimate towards one half. Its bias is $(2-4p)/(n+4)$, and

$$
\mathrm{MSE}=\frac{np(1-p)+(2-4p)^2}{(n+4)^2} .
$$

![Mean squared error of the two estimators of a proportion for ten trials; the pulled one is better for proportions between 0.19 and 0.81, the share is better near 0 and 1](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/estimation/point_estimation_shares.svg)

With ten trials the biased rule has about half the error at $p=0.5$ and is better between 0.19 and 0.81. For rare events it is much worse. Which one to choose depends on what one knows about $p$ beforehand. Making such knowledge explicit is the idea of [Bayesian estimation](https://github.com/djeada/Statistics-Notes/blob/main/notes/extensions/bayesian_vs_frequentist.md).

## More data should help

An estimator is *consistent* if it comes close to the truth as the sample grows: for every tolerance $\varepsilon$, $P(|\hat\theta-\theta|>\varepsilon)\to0$. If the mean squared error goes to zero, this is guaranteed, since a large miss with a fixed probability would keep the error up. (This is Chebyshev's argument from the note on the [law of large numbers](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md).) The rule $n/Y=1/\bar X$ is consistent: $\bar X$ approaches $1/\lambda$, so its reciprocal approaches $\lambda$, and the bias $\lambda/(n-1)$ fades away.

Bias and consistency are different things. "Use the first observation and ignore the rest" is an unbiased estimator of a mean, but a million observations do not improve it.

## Why the variance is divided by n - 1

The most famous correction of a bias is found in the sample variance. The variance $\sigma^2$ is the mean squared deviation from $\mu$, so why not average the squared deviations of the data? Because we do not know $\mu$ and measure the deviations from $\bar x$ instead, and $\bar x$ sits in the middle of just these data.

![Sum of the squared deviations of the five intervals as a function of the center; the minimum 58 is at the sample mean 5, and at 7 it is 78](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/estimation/point_estimation_squares.svg)

For the pump the squared deviations from $\bar x=5$ are 4, 36, 16, 1 and 1 with the sum 58. From any other center the sum is larger. If the true mean were 7, it would be 78. The difference is exactly $5\cdot(7-5)^2=20$, and in general

$$
\sum_i(X_i-\bar X)^2=\sum_i(X_i-\mu)^2-n(\bar X-\mu)^2 .
$$

(To see it, write $X_i-\mu=(X_i-\bar X)+(\bar X-\mu)$ and square. The mixed terms add up to zero because the deviations from $\bar X$ do.) Now take averages. Each of the $n$ terms $(X_i-\mu)^2$ has the average $\sigma^2$, and $(\bar X-\mu)^2$ has the average $\mathrm{Var}(\bar X)=\sigma^2/n$. So

$$
E\left[\sum_i(X_i-\bar X)^2\right]=n\sigma^2-n\cdot\frac{\sigma^2}{n}=(n-1)\sigma^2 .
$$

Dividing by $n-1$ makes the result unbiased. For the pump $s^2=58/4=14.5$. We used that the observations are independent and have the same variance, but nothing about the shape of their distribution. Let us check it with the five travel times from the note on sampling distributions, by going through all 125 samples of three with replacement.

```python
from itertools import product

import numpy as np

office = [10, 15, 20, 25, 80]
samples = np.array(list(product(office, repeat=3)))
print(f"true variance     {np.var(office):.1f}")
print(f"divided by n - 1  {samples.var(axis=1, ddof=1).mean():.1f}")
print(f"divided by n      {samples.var(axis=1, ddof=0).mean():.1f}")
```

```text
true variance     650.0
divided by n - 1  650.0
divided by n      433.3
```

Two warnings. The *standard deviation* $s$ is still biased, because the square root is a curved function again. For five normal values it is 6% too small on average. And unbiased does not mean best here either. For five normal values the mean squared error is $0.5\sigma^4$ with the divisor 4, $0.36\sigma^4$ with 5 and $0.33\sigma^4$ with 6. We use $n-1$ because it is the convention, because the t and F distributions are built on it, and because averages of many variances then come out right.

## Recipe one: match the moments

How does one find an estimator in the first place? The oldest recipe is the *method of moments*. Calculate the mean (and the variance, if there are two parameters) from the model, set it equal to the mean of the data, and solve for the parameters.

An exponential distribution has the mean $1/\lambda$. Setting $1/\lambda=\bar x=5$ gives $\hat\lambda=0.2$, the obvious rule.

Perhaps the pump does age, and the intervals follow a [gamma distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/gamma_distribution.md) with shape $\alpha$ and rate $\lambda$. Its mean is $\alpha/\lambda$ and its variance $\alpha/\lambda^2$. The data have the mean 5 and the variance $58/5=11.6$ (divided by $n$, as is usual here). Dividing the first equation by the second gives

$$
\hat\lambda=\frac{5}{11.6}=0.43,\qquad\hat\alpha=0.43\cdot5=2.16 .
$$

The recipe is simple and mostly consistent. But it uses only a few summaries of the data, and it can contradict them. A passenger who waited 2, 3 and 13 minutes for a bus that leaves every $\theta$ minutes calculates the mean 6, sets $\theta/2=6$ and finds $\hat\theta=12$, although he has already waited 13.

## Recipe two: maximum likelihood

The second recipe asks for the parameter under which the observed data would have been least surprising. Write down the joint probability of the data (or their joint density) and read it as a function of the parameter. This function is the *likelihood*, and the parameter where it is largest is the *maximum likelihood estimate*. (For continuous data a density is not a probability: the chance of observing exactly these values is zero. But densities can still be compared.)

For the five intervals the density is the product

$$
L(\lambda)=\lambda e^{-3\lambda}\cdot\lambda e^{-11\lambda}\cdot\lambda e^{-\lambda}\cdot\lambda e^{-6\lambda}\cdot\lambda e^{-4\lambda}=\lambda^5e^{-25\lambda} .
$$

Products are awkward, so take the logarithm, which has its maximum at the same place:

$$
\ell(\lambda)=5\log\lambda-25\lambda,\qquad\ell'(\lambda)=\frac5\lambda-25=0\quad\Rightarrow\quad\hat\lambda=\frac{5}{25}=0.2 .
$$

The second derivative $-5/\lambda^2$ is negative, so this is a maximum. In general $\hat\lambda=n/\sum x_i$. The likelihood also compares values. The data are 2.6 times as likely under $\lambda=0.2$ as under 0.1, and 4.6 times as likely as under 0.4. This does not make 0.2 "2.6 times as probable". The likelihood is not a probability distribution for $\lambda$.

The recipe reproduces many familiar rules. For $S$ successes in $n$ trials, $\ell(p)=S\log p+(n-S)\log(1-p)$. Setting $S/p=(n-S)/(1-p)$ gives $\hat p=S/n$. (If $S$ is 0 or $n$, the likelihood has its maximum at the edge, and $S/n$ is still right.) For normal data it gives $\bar X$ for the mean and $\frac1n\sum(X_i-\bar X)^2$ for the variance, with the divisor $n$. A maximum likelihood estimate can thus be biased, as $n/Y$ also shows.

For the gamma distribution the equations have no solution in closed form. The computer finds $\hat\alpha=1.97$ and $\hat\lambda=0.39$, not quite the values of the method of moments, because the likelihood uses the logarithms of the data and not only their mean and variance.

A practical advantage is that functions of the parameter come for free. The probability that the pump survives a week is $e^{-7\lambda}$, and its maximum likelihood estimate is simply $e^{-7\cdot0.2}=0.25$.

## How sharp is the peak?

![Log-likelihood for 5 and for 50 intervals with the same mean, with parabolas fitted at the maximum; the curve for 50 is much narrower and closer to its parabola](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/estimation/point_estimation_likelihood.svg)

Both curves have their maximum at 0.2, but with 50 intervals other values are ruled out much faster. A sharp peak means that the data have a lot to say about $\lambda$. The curvature at the peak measures this. (The dashed parabolas have the same curvature there.) The *Fisher information* is the average of $-\ell''$ at the true parameter, and in our model

$$
I(\lambda)=\frac{n}{\lambda^2} .
$$

It grows in proportion to $n$: ten times as many intervals carry ten times as much information. What is it good for? It limits what *any* unbiased estimator can achieve.

The argument is short. Let $f(x;\theta)$ be the joint density of the data and $T$ an unbiased estimator, so that $E[T]=\int Tf\thinspace dx=\theta$ for every $\theta$. Differentiate both sides with respect to $\theta$. Since the derivative of $f$ is $\ell'f$, this gives $E[T\ell']=1$. Differentiating $\int f\thinspace dx=1$ in the same way gives $E[\ell']=0$. So the covariance of $T$ and $\ell'$ is 1. A correlation is at most 1, which means $1\leq\mathrm{Var}(T)\cdot\mathrm{Var}(\ell')$. Differentiating $E[\ell']=0$ once more shows that $\mathrm{Var}(\ell')$ is the Fisher information. Hence the *Cramér-Rao bound*

$$
\mathrm{Var}(T)\geq\frac{1}{I(\theta)} .
$$

For the pump the bound is $\lambda^2/5=0.2\lambda^2$. The unbiased rule $4/Y$ has $0.333\lambda^2$, so with five intervals it stays above the bound. In general its variance is $\lambda^2/(n-2)$, which for large $n$ is practically $\lambda^2/n$. The rule $3/Y$ with $0.188\lambda^2$ is even below the bound. This is allowed, because it is not unbiased. For a proportion the information is $n/(p(1-p))$, and $\hat p$ with its variance $p(1-p)/n$ reaches the bound exactly.

Maximum likelihood estimates reach the bound in the limit. For large samples and a smooth model they are approximately normal around the true value with the variance $1/I$. That gives every such estimate a standard error at no extra cost:

$$
\mathrm{SE}(\hat\lambda)\approx\frac{\hat\lambda}{\sqrt n}=\frac{0.2}{\sqrt5}=0.089 .
$$

"Large" must be taken seriously. The interval $0.2\pm1.96\cdot0.089$ runs from 0.02 to 0.38. For exponential data an exact one exists, because $2\lambda Y$ has a [chi-square distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/chi_square_distribution.md) with $2n$ degrees of freedom. It runs from 0.06 to 0.41. In the figure the reason is visible: for five intervals the curve is far from its parabola.

## Where maximum likelihood goes wrong

The theory assumed that the likelihood is smooth and has its peak inside. The bus is a counterexample. For waiting times that are uniform between 0 and $\theta$, the density is $1/\theta^n$ as long as no wait is longer than $\theta$, and zero otherwise. The likelihood falls as $\theta$ grows, so the maximum lies at the smallest value that is still possible, the longest wait $M$. No derivative is zero there, and the Fisher information has no meaning.

The estimate is still a good one. For $\theta=15$ minutes and eight waits, the root of the mean squared error is 3.1 minutes for twice the mean wait, 2.2 for $M$ and 1.7 for $\frac98M$, the version without bias. The error of $M$ shrinks like $1/n$ instead of $1/\sqrt n$. No Cramér-Rao bound stands in the way, because it does not apply.

Another trap lies at the edge. If none of 20 trials succeeds, then $\hat p=0$, and the usual formula gives it the standard error 0. That would mean certainty after 20 trials.

The deepest limit is the model. Maximum likelihood finds the best parameter within the family we chose. If the pump fails more often in winter, it will still report a single rate, with a small standard error if there are many data, and without any warning. An outlier such as a mistyped 110 instead of 11 days pulls the estimate along as well. The [lesson on robust statistics](https://github.com/djeada/Statistics-Notes/blob/main/course/02-robust-statistics/theory.md) shows estimators that are harder to upset.

## One number is not enough

The estimate 0.2 looks the same whether it comes from 5 intervals or from 500. Report it with its standard error or, better, with a [confidence interval](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md). When no formula is available, the [bootstrap](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/resampling.md) estimates the scatter from the data themselves.

## Questions

**1.** Rule A is unbiased with a standard error of 3. Rule B has the bias 1 and a standard error of 2. Which one has the smaller mean squared error? And if a hundred times as much data reduce both standard errors to a tenth?

<details>
<summary>Answer</summary>

At first A has $0+9=9$ and B has $1+4=5$, so B is better. With more data A has $0.09$ and B has $1+0.04=1.04$, so A is far better. A bias that does not shrink matters more, the larger the sample is. This is why bias is a nuisance in small studies and the main problem in very large ones.

</details>

**2.** An estimator $\bar X$ has the variance 1. Somebody shrinks it towards zero and uses $0.8\bar X$. Compare the mean squared errors for $\mu=2$ and for $\mu=10$.

<details>
<summary>Answer</summary>

The variance of $0.8\bar X$ is $0.64$ and its bias is $-0.2\mu$. For $\mu=2$ the error is $0.64+0.16=0.80$, less than 1. For $\mu=10$ it is $0.64+4=4.64$, much more than 1. Shrinking helps if the true value is near the point towards which one shrinks.

</details>

**3.** None of 20 inspected parts is defective. The maximum likelihood estimate of the share of defective parts is 0. Which values of $p$ would you still consider possible?

<details>
<summary>Answer</summary>

Under $p$, the probability of finding no defect is $(1-p)^{20}$. It is larger than 0.05 as long as $p<1-0.05^{1/20}=0.139$. So up to about 14% defective parts are compatible with the result. For small $p$ the rule of thumb is $3/n$, here 15%.

</details>

**4.** Describe the pump by its mean interval $\mu=1/\lambda$ instead of its rate. Find the maximum likelihood estimate and the Fisher information for $\mu$. Does the estimator reach the Cramér-Rao bound?

<details>
<summary>Answer</summary>

The log-likelihood is $-n\log\mu-\sum x_i/\mu$, with the derivative $-n/\mu+\sum x_i/\mu^2$. It is zero at $\hat\mu=\bar x=5$ days, which is $1/0.2$, as it must be. The second derivative is $n/\mu^2-2\sum x_i/\mu^3$. The average of $\sum X_i$ is $n\mu$, so the information is $2n/\mu^2-n/\mu^2=n/\mu^2$, and the bound is $\mu^2/n$. The variance of a single interval is $\mu^2$, so $\mathrm{Var}(\bar X)=\mu^2/n$. The bound is reached, and $\bar X$ is unbiased even for small samples. The estimated standard error is $5/\sqrt5=2.2$ days.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/estimation/point_estimation.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/estimation/point_estimation.ipynb).

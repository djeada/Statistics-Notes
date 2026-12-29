# Beta Distribution

A packet of seeds promises that at least 90% will germinate. You plant eight, and six come up. (Packet and seeds are made up.) What is the germination rate of this packet?

The natural estimate is $6/8=0.75$, but nobody would bet on it. With a rate of 60% six of eight is nothing special, and with 90% it happens too. After eight seeds we do not know the rate. We only know that some rates are more plausible than others. To express this we need a distribution whose values are themselves proportions, between 0 and 1. That is the *beta distribution*. For our packet it will say: the rate lies around 0.7, very probably between 0.4 and 0.93, and the promise of 0.9 or more has a probability of 5%.

This distribution can be found almost without calculation. The trick is to turn the seeds into random numbers.

## Nine numbers in a row

Give every seed a random number, uniform between 0 and 1, and say that it germinates if its number is smaller than the rate $p$. This is only a way of speaking, but it is correct. A uniform number is smaller than $p$ with probability $p$.

Now suppose that before the test we knew nothing about the packet and considered all rates between 0 and 1 equally plausible. Then $p$ is a uniform random number as well, the ninth. "Six of eight seeds germinate" means that six numbers lie below $p$ and two above it. In other words, $p$ is the seventh smallest of nine uniform numbers.

This is essentially how Thomas Bayes argued in the essay published after his death in 1763, with balls rolled on a table in place of seeds.

![Left: seven simulated rows of nine uniform numbers, the seventh smallest marked in blue, mostly between 0.55 and 0.9. Right: the densities of all nine ranks; the one of the seventh has its peak at 0.75](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/beta_distribution_nine.svg)

What is the density of the $k$-th smallest of $n$ uniform numbers? For it to lie in a tiny interval at $x$ of length $dx$, one of the $n$ numbers must fall into this interval, which gives the factor $n\thinspace dx$. Of the other $n-1$ numbers, $k-1$ must be smaller than $x$ and $n-k$ larger. This is a [binomial probability](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/binomial_distribution.md). So

$$
f(x)=n\binom{n-1}{k-1}x^{k-1}(1-x)^{n-k} .
$$

With $n=9$ and $k=7$ this is $9\cdot28=252$ times $x^6(1-x)^2$. One recognizes the test in it: six successes and two failures. To test the promise we need the area beyond 0.9. "The seventh smallest number is larger than 0.9" means that at most six of the nine numbers lie below 0.9, and this is a binomial sum:

$$
P(p>0.9)=P(\mathrm{Binomial}(9,0.9)\leq6)=0.053 .
$$

## The general form

For any two positive numbers $\alpha$ and $\beta$ the beta distribution has the density

$$
f(x)=\frac{x^{\alpha-1}(1-x)^{\beta-1}}{B(\alpha,\beta)},\qquad 0<x<1 .
$$

We write $X\sim\mathrm{Beta}(\alpha,\beta)$. After $k$ successes and $m$ failures the rate is $\mathrm{Beta}(k+1,m+1)$, for our seeds $\mathrm{Beta}(7,3)$. The $k$-th smallest of $n$ numbers is $\mathrm{Beta}(k,n-k+1)$, the same thing. The denominator is the constant that makes the area 1. From the last section we know it for whole numbers: $1/B(7,3)=252$. The general formula uses the gamma function,

$$
B(\alpha,\beta)=\int_0^1x^{\alpha-1}(1-x)^{\beta-1}dx=\frac{\Gamma(\alpha)\Gamma(\beta)}{\Gamma(\alpha+\beta)} .
$$

It can be proved by multiplying $\Gamma(\alpha)=\int y^{\alpha-1}e^{-y}dy$ and $\Gamma(\beta)=\int z^{\beta-1}e^{-z}dz$ and changing the variables to the sum $s=y+z$ and the share $x=y/(y+z)$. The double integral falls apart into the factor $\Gamma(\alpha+\beta)$ for the sum and the factor $B(\alpha,\beta)$ for the share. This proves something else at the same time. If $Y$ and $Z$ are independent [gamma variables](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/gamma_distribution.md) with shapes $\alpha$ and $\beta$ and the same rate, their share $Y/(Y+Z)$ has a beta distribution and does not depend on the sum.

For the mean, multiply the density by $x$. This only raises the first exponent by one, so the integral is again a beta function:

$$
E[X]=\frac{B(\alpha+1,\beta)}{B(\alpha,\beta)}=\frac{\Gamma(\alpha+1)}{\Gamma(\alpha)}\cdot\frac{\Gamma(\alpha+\beta)}{\Gamma(\alpha+\beta+1)}=\frac{\alpha}{\alpha+\beta} .
$$

For the seeds that is 7/10. In the picture with the numbers it is evident. Nine points divide the interval into ten pieces that are equally long on average, and the seventh point has seven pieces to its left. In the same way $E[X^2]=\frac{\alpha(\alpha+1)}{(\alpha+\beta)(\alpha+\beta+1)}$, and subtracting the square of the mean gives

$$
\mathrm{Var}(X)=\frac{\alpha\beta}{(\alpha+\beta)^2(\alpha+\beta+1)},\qquad\text{here }\frac{21}{100\cdot11}=0.0191 .
$$

The standard deviation is 0.14. The rate of the packet is still very uncertain. The highest point of the density lies at $(\alpha-1)/(\alpha+\beta-2)=6/8$, if both parameters are above 1. It is the observed share, while the mean 0.7 is pulled a little towards the middle.

```python
import numpy as np
from scipy.stats import beta

rate = beta(7, 3)
print(f"exact      mean {rate.mean():.3f}, above 0.9 {rate.sf(0.9):.3f}, 95% {rate.ppf([0.025, 0.975]).round(2)}")
rng = np.random.default_rng(9)
p = rng.random(1_000_000)
kept = p[rng.binomial(8, p) == 6]
print(f"simulated  mean {kept.mean():.3f}, above 0.9 {np.mean(kept > 0.9):.3f}, kept {len(kept) / 1e6:.3f}")
```

```text
exact      mean 0.700, above 0.9 0.053, 95% [0.4  0.93]
simulated  mean 0.700, above 0.9 0.053, kept 0.111
```

SciPy uses the same two parameters. (If you fit them to data with `beta.fit`, add `floc=0, fscale=1`. Otherwise SciPy also estimates where the interval begins and ends.) The simulation opens a million packets with random rates, plants eight seeds from each, and keeps the packets in which six came up. Exactly one ninth remains. Before the test all results from 0 to 8 are equally probable, because $p$ is equally likely to have any rank among nine numbers.

## What the parameters do

![Left: densities for the parameters 0.5 and 0.5 (a bowl), 1 and 1 (flat), 2 and 5 (leaning left), 5 and 5 (symmetric hump), 5 and 1 (rising to the right end). Right: densities after 6 of 8, 60 of 80 and 600 of 800 seeds, each much narrower than the one before](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/beta_distribution_shapes.svg)

Think of $\alpha-1$ as successes and $\beta-1$ as failures. $\mathrm{Beta}(1,1)$, without any data, is the [uniform distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/uniform_distribution.md). Equal parameters give a symmetric curve. The larger the *sum* of the two, the narrower the curve, for with the mean $m$ the variance is $m(1-m)/(\alpha+\beta+1)$. The right side shows the same share of 75% with more and more seeds. The standard deviation falls from 0.14 to 0.048 and 0.015. After 60 of 80 the promise of the packet could no longer be defended.

A parameter below 1 makes the density grow without limit at its end of the interval. The bowl for 0.5 and 0.5 describes proportions that are usually close to 0 or to 1, such as the share of yes votes per village if every village agrees within itself. The endpoints themselves still have probability zero.

## If you know something beforehand

We assumed that all rates were equally plausible. A gardener would laugh. She has bought this brand for years, and the packets were usually around 90%. Her knowledge can be written as a beta distribution too, for example $\mathrm{Beta}(18,2)$, which has the mean 0.9 and the standard deviation 0.065. In [Bayes' theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/bayes_theorem.md) this *prior* density is multiplied by the probability of what was observed:

$$
x^{17}(1-x)^1\cdot x^6(1-x)^2=x^{23}(1-x)^3 .
$$

That is $\mathrm{Beta}(24,4)$. The rule is as simple as it could be. Add the successes to the first parameter and the failures to the second. The shape of the distribution stays the same, and this is the reason why it is used for unknown proportions everywhere.

![Two panels with the density of the germination rate before the test (dashed) and after 6 of 8. Without experience the area above 0.9 is 0.05, with the experience of the gardener it is 0.28](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/beta_distribution_packet.svg)

For her the mean falls from 0.9 to $24/28=0.86$, and the promise of at least 90% goes from 0.58 to 0.28. She has become doubtful, but she does not throw the packet away. You, without experience, came to 0.05. Neither of you has made a mistake. Her experience weighs as much as 20 seeds, and the test had only eight. After 60 of 80 seeds you would nearly agree. A small sample cannot overrule what was known before, and one should say what this was. The note on [Bayesian statistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/extensions/bayesian_vs_frequentist.md) discusses this at length.

## The next eight seeds

Back to the packet without experience. What is the probability that the next seed comes up? For a known rate it would be $p$. We average over the possible rates and get the mean, $7/10$. In general, after $k$ successes in $n$ trials it is $(k+1)/(n+2)$. This is *Laplace's rule of succession*.

For the next eight seeds the average is not enough. If the rate were known to be 0.7, all eight would come up with probability $0.7^8=0.058$. But the rate may also be 0.9, and then it is quite likely. Averaging $p^8$ over the beta distribution gives

$$
E[p^8]=\frac{7\cdot8\cdots14}{10\cdot11\cdots17}=0.124,
$$

twice as much.

![Number of seeds that come up among the next eight. With the unknown rate the bars are wide, from 2 to 8 seeds. With a known rate of 0.7 the binomial distribution is narrower, with a peak at 6](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/beta_distribution_forecast.svg)

This is the *beta-binomial distribution*, a binomial distribution whose $p$ is itself random. In SciPy it is `betabinom(8, 7, 3)`. Its variance is 2.7, compared with 1.7 for the binomial. It is also the usual remedy when counts vary more than the binomial distribution allows, for example because every packet has its own rate.

## Order statistics

We used the $k$-th smallest number only as a trick, but it is useful in itself. It works for more than uniform numbers. Whatever continuous distribution the measurements have, the *share of the population below* a measurement is uniform. So the share of the population that lies below the $k$-th smallest of $n$ measurements is always $\mathrm{Beta}(k,n-k+1)$. No assumption about the shape of the distribution is needed.

Take nine measurements of anything. Below the largest one lie on average 90% of the population, but this share is $\mathrm{Beta}(9,1)$ and may well be 80% only; $0.8^9=0.13$ is the probability that it is even less. The median of nine lies at the 50% point on average, with a standard deviation of 15 percentage points. Whoever estimates a [percentile](https://github.com/djeada/Statistics-Notes/blob/main/course/03-percentiles-and-extreme-values/theory.md) from a small sample should know these numbers.

## When it does not fit

A beta distribution describes an unknown or varying *rate*. The observed share is something else. Six of eight seeds is one of only nine possible values, while a beta variable takes every value in between. If data contain shares that are exactly 0 or 1, as they do when the samples are small, a beta density cannot be fitted to them. Model the counts then, with the beta-binomial distribution.

It has one hump or a bowl, never two humps inside the interval. Suppose that every packet is either fresh, with the rate 0.9, or old, with 0.4, and both are equally common. After 6 of 8 seeds the packet is fresh with probability 0.78, because the probabilities of the result are $28\cdot0.9^6\cdot0.1^2=0.149$ and $28\cdot0.4^6\cdot0.6^2=0.041$. The best statement about the rate is now "0.9 or 0.4". The mean of $0.79$ describes no packet at all.

The flat prior is also less innocent than it looks. It says that a rate above 0.9 is as plausible as one between 0.4 and 0.5. For the germination of seeds this may pass. For the rate of plane crashes per flight it would be absurd, and with few data the absurdity ends up in the result.

For quantities between other limits $a$ and $b$, use $a+(b-a)X$. The mean is then $a+(b-a)E[X]$, and the variance is multiplied by $(b-a)^2$. Project planners do this for the duration of tasks when only a minimum, a most probable value and a maximum are known (the PERT method).

## Questions

**1.** In a factory the share of defective parts varies from batch to batch. The mean over many large batches is 0.286 and the variance 0.0255. Find the matching beta distribution. In how many batches is more than half defective?

<details>
<summary>Answer</summary>

From $\mathrm{Var}(X)=m(1-m)/(\alpha+\beta+1)$ follows $\alpha+\beta=0.286\cdot0.714/0.0255-1\approx7$, so $\alpha=7\cdot0.286=2$ and $\beta=5$. "More than half" means that at most one of $\alpha+\beta-1=6$ uniform numbers lies below $1/2$, with the probability $(1+6)/2^6=0.11$. So it is one batch in nine. The question speaks of *large* batches for a reason. In small ones, the observed shares scatter more than the underlying ones, and the variance would have to be corrected first.

</details>

**2.** None of eight seeds comes up. What do you conclude about the rate, starting from a flat prior?

<details>
<summary>Answer</summary>

The rate is $\mathrm{Beta}(1,9)$ with the mean 0.1. Not zero, because eight failures do not prove that the ninth will fail. From $P(p>x)=(1-x)^9=0.05$ we get $x=0.28$. With probability 95% the rate is below 28%.

</details>

**3.** An engineer wants to be 95% sure that the largest of his measurements lies above the 95% point of the population. How many measurements does he need?

<details>
<summary>Answer</summary>

All $n$ measurements lie below the 95% point with probability $0.95^n$. This must be at most 0.05, so $n\geq\ln0.05/\ln0.95=58.4$. He needs 59, whatever the distribution looks like. With nine measurements the probability of reaching that point is only $1-0.95^9=0.37$.

</details>

**4.** Of packet A all 8 seeds came up, of packet B 75 of 80. Which one would you buy again?

<details>
<summary>Answer</summary>

By the observed shares A wins with 100% to 94%. With flat priors the rates are $\mathrm{Beta}(9,1)$ and $\mathrm{Beta}(76,6)$, with the means 0.90 and 0.93. B has the larger mean and, above all, the smaller uncertainty, 0.03 instead of 0.09. A simulation of the two rates says that A is better with probability 0.48, practically a coin toss. If a bad packet would ruin your year, take B.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/random_variables_and_distributions/beta_distribution.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/beta_distribution.ipynb).

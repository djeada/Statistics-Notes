# Negative Binomial Distribution

An interviewer needs three people for a survey. Experience says that one person in five agrees. (The numbers are made up.) How many refusals must she expect, and how many should she plan for if she wants to be done with 95% certainty?

The number of refusals before the third success has a *negative binomial distribution*. On average it is 12, but to be 95% sure she must be prepared for 27.

This is only half of the story, though, and not the half you will meet most often. The same formula describes something that seems to have nothing to do with waiting: counts that vary too much, such as how often people see a doctor in a year. The second half of this note shows why.

## Refusals before the third success

Let each person agree with probability $p=0.2$, independently of the others, and let $Y$ be the number of refusals before the $r$-th success, here with $r=3$. What is the probability of exactly 12 refusals?

Then there were 15 conversations in all. The last one was a success, because she stopped there. The other 14 contain 12 refusals and 2 successes, and these can come in any order. There are $\binom{14}{2}=91$ orders, and each has the same probability, $0.2^3\cdot0.8^{12}$, if the last success is included. So

$$
P(Y=12)=\binom{14}{12}\cdot0.2^3\cdot0.8^{12}=91\cdot0.008\cdot0.0687=0.050 .
$$

With $y$ refusals there are $y+r-1$ conversations before the last one:

$$
P(Y=y)=\binom{y+r-1}{y}p^r(1-p)^y,\qquad y=0,1,2,\ldots
$$

The one thing to watch is the coefficient. With $\binom{15}{3}$ we would also count orders in which the third success comes earlier. She would have gone home by then.

![Probabilities of 0 to 40 refusals before the third interview. They rise to a maximum at 7 and 8, the mean is 12, and the red bars beyond 27 add up to 0.044](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/negative_binomial_distribution_refusals.svg)

Where does the strange name come from? The binomial theorem also holds for negative exponents, where it becomes an infinite series:

$$
(1-q)^{-r}=\sum_{y=0}^{\infty}\binom{y+r-1}{y}q^y .
$$

With $q=1-p$ the left side is $p^{-r}$. Multiply by $p^r$ and the sum of all our probabilities is 1. The distribution is made from the binomial series with the exponent $-r$, as the [binomial distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/binomial_distribution.md) is made from the one with the exponent $n$. Nothing about the distribution itself is negative.

## Mean, variance and a plan

Split the wait at each success. The refusals before the first success, between the first and the second, and between the second and the third are independent and have the same distribution. Each part is a [geometric](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/geometric_distribution.md) wait without its final success, with the mean $1/p-1=(1-p)/p$ and the variance $(1-p)/p^2$. Adding $r$ of them gives

$$
E[Y]=\frac{r(1-p)}{p},\qquad\mathrm{Var}(Y)=\frac{r(1-p)}{p^2} .
$$

For the interviewer these are $3\cdot0.8/0.2=12$ and $3\cdot0.8/0.04=60$, a standard deviation of 7.7 refusals. The same splitting shows that the sum of two independent negative binomial variables with the same $p$ is negative binomial, and their $r$ are added. The moment generating function is the product of $r$ equal factors, $E[e^{tY}]=\left(\frac{p}{1-(1-p)e^t}\right)^r$ for $t<-\ln(1-p)$.

For the plan we need a cumulative probability. There is a neat way to get it from the binomial distribution. "At most 27 refusals before the third success" is the same event as "at least 3 successes among the first 30 conversations". Both say that thirty conversations are enough. So

$$
P(Y\leq27)=P(\mathrm{Binomial}(30,0.2)\geq3)=0.956 .
$$

With 26 refusals, or 29 conversations, it is 0.948. So she should plan for 30 conversations, twice the mean of 15.

```python
import numpy as np
from scipy.stats import binom, nbinom

print(f"{nbinom(3, 0.2).cdf(27):.3f}  {binom(30, 0.2).sf(2):.3f}")
agrees = np.random.default_rng(6).random((100_000, 300)) < 0.2
refusals = np.argmax(agrees.cumsum(axis=1) == 3, axis=1) + 1 - 3
print(f"simulated mean {refusals.mean():.1f}, P(Y <= 27) {np.mean(refusals <= 27):.3f}")
```

```text
0.956  0.956
simulated mean 12.0, P(Y <= 27) 0.956
```

## What is being counted?

Here $Y$ counts the *failures*. SciPy's `nbinom(r, p)`, NumPy's `rng.negative_binomial(r, p)` and R's `dnbinom` do the same. Many textbooks count all *trials* instead, $T=Y+r$. Then the values begin at $r$, the mean is $r/p$, and the formula reads $P(T=k)=\binom{k-1}{r-1}p^r(1-p)^{k-r}$. The variance does not change.

An example shows how to translate. An inspector tests products until he has found five defective ones, and 10% are defective. The probability that he tests exactly 20 products is not `nbinom(5, 0.1).pmf(20)`. Twenty products are 15 good ones and 5 defective ones, so it is `nbinom(5, 0.1).pmf(15)`, which is 0.0080. (Here the defect is the "success".) On average he tests $5/0.1=50$ products, 45 good ones and 5 defective ones.

## Counts that vary too much

Now to the other half. In the RAND Health Insurance Experiment it was recorded how often people saw a doctor. The data come with the Python package statsmodels. There are 20,190 records, each for one person in one year of the study. The mean is 2.86 visits.

For a count without a fixed upper limit the first idea is the [Poisson distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/poisson_distribution.md). It has only one parameter, and its variance is equal to its mean. The variance of the visits, however, is 20.3, seven times the mean. According to the Poisson distribution, 6% of the people should have no visit at all. In reality it was 31%. It expects four records with more than 10 visits, and there were 950.

The reason is not hard to guess. The Poisson distribution would be right if everybody had the same rate of 2.86 visits per year. But some people are healthy and others are chronically ill. Suppose that each person has a personal rate $\Lambda$, and that the visits of this person follow a Poisson distribution with that rate. If we look at everybody together, we see a mixture.

![Poisson distributions for persons with the rates 1, 4 and 10, narrow and at different places, and the mixture over all persons, which falls slowly from 0 to beyond 20](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/negative_binomial_distribution_mixture.svg)

Which distribution should the rates have? They are positive and probably skewed. The [gamma distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/gamma_distribution.md) with shape $r$ and rate $\lambda$ is a flexible choice, and it makes the calculation easy. Weight the Poisson probability of $y$ visits at the rate $l$ with the density of $l$ and add up over all $l$:

$$
P(Y=y)=\int_0^\infty\frac{e^{-l}l^y}{y!}\cdot\frac{\lambda^r}{\Gamma(r)}l^{r-1}e^{-\lambda l}\thinspace dl=\frac{\lambda^r}{y!\thinspace\Gamma(r)}\int_0^\infty l^{y+r-1}e^{-(1+\lambda)l}\thinspace dl .
$$

The last integral is the one that defines the gamma function, $\Gamma(y+r)/(1+\lambda)^{y+r}$. Sort the factors:

$$
P(Y=y)=\frac{\Gamma(y+r)}{y!\thinspace\Gamma(r)}\left(\frac{\lambda}{1+\lambda}\right)^r\left(\frac{1}{1+\lambda}\right)^y .
$$

This is the formula from the beginning. We only have to call $\lambda/(1+\lambda)$ by the name $p$, and to notice that $\Gamma(y+r)/(y!\thinspace\Gamma(r))$ is the binomial coefficient $\binom{y+r-1}{y}$ when $r$ is a whole number. It need not be one any more. Nobody is waiting for the $r$-th success here. The number $r$ describes how much the persons differ.

For counts it is more natural to use the mean $\mu=r/\lambda$ instead of $p$. Then $p=r/(r+\mu)$, and

$$
\mathrm{Var}(Y)=\mu+\frac{\mu^2}{r} .
$$

The two parts can be read directly. The first, $\mu$, is the variance that a Poisson count has around the rate of its person. The second is the variance of the rates themselves. A small $r$ means very different people. If $r$ goes to infinity, everybody has the same rate and only the Poisson distribution remains.

![Left: waiting for 1, 3 and 6 successes with p equal to 0.2; the distribution moves to the right and becomes wider. Right: three distributions with the same mean 6. For r equal to 1 the variance is 42, for r equal to 4 it is 15, for the Poisson distribution 6](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/negative_binomial_distribution_shapes.svg)

## The visits again

Fitting the distribution to the visits means choosing $\mu$ and $r$ so that the data become as probable as possible ([maximum likelihood](https://github.com/djeada/Statistics-Notes/blob/main/notes/estimation/point_estimation.md)). For $\mu$ this gives the sample mean 2.86. For $r$ there is no formula, but a numerical search finds 0.68.

| Visits | Observed | Poisson | Negative binomial |
| --- | ---: | ---: | ---: |
| 0 | 0.312 | 0.057 | 0.326 |
| 1 | 0.189 | 0.164 | 0.179 |
| 2 | 0.139 | 0.234 | 0.121 |
| 5 | 0.048 | 0.091 | 0.049 |
| 10 | 0.010 | 0.001 | 0.014 |

![Left: share of records with 0 to 12 visits. The bars fall from 0.31, the negative binomial distribution follows them, the Poisson distribution has its peak at 2 and misses them. Right: records with more than k visits on a logarithmic scale. The observed tail stays above the negative binomial one from about 15 visits on](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/negative_binomial_distribution_visits.svg)

One additional parameter, and the model follows the data closely up to about 15 visits. According to the fitted gamma distribution a quarter of the people have a rate below half a visit per year, and 5% have more than ten.

Further out it fails. The model expects 11 records with more than 30 visits, and there are 82. Its variance is $2.86+2.86^2/0.68=14.9$, less than the 20.3 of the data. The most frequent patients are not simply the upper end of a gamma distribution. For the question how many people do not see a doctor at all, the model is good. For the cost of the most expensive patients it is not.

In SciPy the fitted distribution is `nbinom(r, r / (r + mu))`, and $r$ may be any positive number. Regression programs often report $1/r$ instead and call it the dispersion $\alpha$, for example statsmodels.

## What a good fit does not prove

It is tempting to turn the argument round: the negative binomial distribution fits, so people have different rates. This does not follow. Imagine that everybody starts out equal, but every visit makes further visits more probable, because the doctor asks the patient to come back. This process can lead to exactly the same distribution. One count per person cannot tell whether people *are* different or *become* different. For that one needs several periods for the same person, or the dates of the visits.

Look also at the zeros. If some people never go to a doctor on principle, there are more zeros than any smooth mixture of rates explains, and a separate share of "never" belongs in the model. For our data 0.326 against 0.312 gives no hint of that.

Counts with a variance *below* the mean are out of reach. The formula $\mu+\mu^2/r$ never gives less than $\mu$. Appointments per day or children per family can be more regular than a Poisson process.

And for the interviewer everything depends on a constant $p$. If she works in a street where people are friendly in the evening and absent in the morning, the refusals will vary more than 7.7. Finally, the 20,190 records are not 20,190 persons. The study followed people over several years, and somebody who was often ill in one year probably was in the next. The shape of the distribution is hardly affected, but a standard error calculated as if all records were independent would be too small.

## Questions

**1.** The interviewer talked to $T$ people until she had her three interviews. She estimates the share of people who agree as $3/T$. Is this estimate right on average?

<details>
<summary>Answer</summary>

No, it is too high. Summing over all possible $T$ with $p=0.2$ gives $E[3/T]=0.263$. She stops just after a success, and this moment flatters the share. If one leaves out the last conversation, which is a success by construction, the estimate $2/(T-1)$ is right on average, $E[2/(T-1)]=0.2$. With a *fixed* number of conversations the plain share would have been unbiased. How an experiment ends is part of the experiment.

</details>

**2.** Two equally strong teams play until one of them has won four games. Which is more probable, a series of exactly six games or one of exactly seven?

<details>
<summary>Answer</summary>

Both are equally probable. If a given team wins in game six, it has had 2 defeats before its fourth victory, with the probability $\binom52\cdot\left(\frac12\right)^6=10/64$. In game seven there were 3 defeats, and the probability is $\binom63\cdot\left(\frac12\right)^7=20/128$. Twice each of these, for the two teams, is 0.3125. It can be seen without calculation too. After five games the score is 3 to 2 or the series is over. Game six then ends the series or makes it 3 to 3, with probability one half each.

</details>

**3.** Take the fitted model for the visits. What rate do you expect for a person who had no visit this year? And for one who had ten?

<details>
<summary>Answer</summary>

Given $y$ visits, the integrand above, as a function of $l$, is proportional to $l^{y+r-1}e^{-(1+\lambda)l}$. So the personal rate has a gamma distribution with shape $r+y$ and rate $1+\lambda$, where $\lambda=0.68/2.86=0.238$. Its mean is $(0.68+y)/1.238$. That gives 0.55 for no visit and 8.6 for ten. The person without a visit was probably also lucky, and the person with ten was probably also unlucky, so both estimates are pulled towards the mean of 2.86. This holds if the model is true. For very large counts we saw that it is not.

</details>

**4.** A machine produces on average 4 faulty parts per day, and the variance is 3. Which negative binomial distribution fits?

<details>
<summary>Answer</summary>

None. From $4+16/r=3$ follows $r=-16$. The counts are more regular than Poisson counts. A binomial distribution with the same mean and variance has $1-p=3/4$, so $p=1/4$ and $n=16$. It is no accident that the "wrong" solution $r=-16$ is just $-n$. The binomial and the negative binomial distribution are one formula with exponents of opposite sign.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/random_variables_and_distributions/negative_binomial_distribution.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/negative_binomial_distribution.ipynb).

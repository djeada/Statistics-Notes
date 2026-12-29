# Exponential Distribution

On average, a customer enters a small shop every ten minutes. Now nobody has come for twenty minutes. Is the next customer due?

Many people feel that it must happen soon. But the customers do not know each other, and the one who is about to come does not know how long the shop has been empty. If they arrive independently and at a constant rate, the next customer is still ten minutes away on average, just as twenty minutes ago.

This property is called the *lack of memory*. We shall see that it leaves only one possible distribution for the waiting time, the *exponential distribution*. The same distribution describes the gaps in a Poisson process and the life of a radioactive atom, and it is a common first model for the failure of machines. For machines the lack of memory is often wrong, and so the note ends with ways to notice it.

## The formula follows from the missing memory

Let $X$ be the waiting time and $S(t)=P(X>t)$ the probability that nobody has come up to time $t$. Suppose that we have already waited for a time $s$. The lack of memory says that the chance of waiting another $t$ is the same as it was at the start:

$$
P(X>s+t\mid X>s)=P(X>t) .
$$

The left side is $S(s+t)/S(s)$, because whoever waits longer than $s+t$ has also waited longer than $s$. So

$$
S(s+t)=S(s)\thinspace S(t) .
$$

Take logarithms, and the product becomes a sum: $\ln S(s+t)=\ln S(s)+\ln S(t)$. A function that turns sums into sums and never rises must be a straight line through the origin. (The same argument produced the [normal distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/normal_distribution.md), with squares in place of times.) Its slope is negative, since $S$ falls. We call it $-\lambda$:

$$
S(t)=e^{-\lambda t},\qquad F(t)=1-e^{-\lambda t},\qquad f(t)=F'(t)=\lambda e^{-\lambda t}\qquad\text{for }t\geq0 .
$$

We write $X\sim\mathrm{Exp}(\lambda)$. The parameter $\lambda$ is the *rate*, the average number of events per unit of time. In the shop $\lambda=0.1$ per minute.

A gap of more than 20 minutes has the probability $e^{-2}=0.135$, so it is nothing unusual. More than 30 minutes has $e^{-3}=0.050$. And if 20 minutes have already passed, the chance of another 10 is

$$
\frac{e^{-3}}{e^{-2}}=e^{-1}=0.368,
$$

the same as for the first 10 minutes.

![Left: the share still waiting falls from 1 and is 13.5% at 20 minutes. Right: the part after 20 minutes, scaled up to 1, is the first curve again, started at 20](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/exponential_distribution_memory.svg)

The right panel shows only the waits that have lasted 20 minutes. Enlarged to full height, the rest of the curve is the whole curve again.

## Mean, variance and typical values

Integration by parts gives the mean:

$$
E[X]=\int_0^\infty t\thinspace\lambda e^{-\lambda t}\thinspace dt=\Bigl[-te^{-\lambda t}\Bigr]_0^\infty+\int_0^\infty e^{-\lambda t}\thinspace dt=0+\frac1\lambda .
$$

One event per ten minutes means ten minutes per event. For the second moment, the same step leads back to the first:

$$
E[X^2]=\int_0^\infty t^2\lambda e^{-\lambda t}\thinspace dt=\int_0^\infty2t\thinspace e^{-\lambda t}\thinspace dt=\frac2\lambda E[X]=\frac2{\lambda^2} .
$$

So the variance is $\frac2{\lambda^2}-\frac1{\lambda^2}=\frac1{\lambda^2}$, and the standard deviation $\frac1\lambda$ is as large as the mean. This is an easy test for data. Waiting times with a mean of 10 minutes and a standard deviation of 3 are not exponential.

The mean is not a typical value. Solving $e^{-\lambda t}=\frac12$ gives the median $\ln2/\lambda$, which is 6.9 minutes for the shop. The share of waits that are shorter than the mean is $1-e^{-1}=0.632$, or 63%, for every $\lambda$. Many short gaps are balanced by a few very long ones.

![Left: densities for rates 0.2, 0.1 and 0.05 start at the height of the rate and fall. Right: their distribution functions, each of which reaches 63% at its mean](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/exponential_distribution_rates.svg)

The rate only stretches the time axis. All exponential distributions have the same shape, with the skewness 2, as the note on [moments](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/statistical_moments.md) shows. The density is highest at 0. Among all intervals of one minute, the first one is the most likely to contain the next customer.

Here is a second example with other units. A pump has an exponential lifetime with a mean of 5 years, so $\lambda=0.2$ per year (not 5). It fails in the first year with probability $1-e^{-0.2}=0.181$, and it survives 10 years with probability $e^{-10/5}=0.135$. The mean lifetime is not a date by which it has to fail.

In code, one has to know what the function expects. SciPy and NumPy take the *mean* $1/\lambda$, under the name `scale`, and not the rate.

```python
import numpy as np

rng = np.random.default_rng(3)
gaps = rng.exponential(scale=10, size=1_000_000)
print(f"mean {gaps.mean():.2f}, sd {gaps.std():.2f}, median {np.median(gaps):.2f}")
print(f"after 20 minutes: {(gaps[gaps > 20] - 20).mean():.1f} more")
```

```text
mean 10.01, sd 9.99, median 6.95
after 20 minutes: 10.0 more
```

By hand, a [uniform](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/uniform_distribution.md) number $u$ becomes an exponential one through $-\ln(1-u)/\lambda$.

## The Poisson process

Where does the lack of memory come from? Cut the time into steps of one minute. In each step a customer comes with probability 0.1, independently of all other steps. (That two come in the same minute is ignored.) Twenty empty minutes have the probability $0.9^{20}=0.122$. With steps of one second the probability per step is $0.1/60$, and we get $(1-0.1/60)^{1200}=0.1351$. In the limit of ever smaller steps,

$$
\left(1-\frac{\lambda t}n\right)^n\longrightarrow e^{-\lambda t} .
$$

So the exponential distribution is the limit of the [geometric distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/geometric_distribution.md), the number of throws until the first six. A die has no memory either.

Events that arrive in this way form a *Poisson process*. We can look at it in two ways, by measuring the gaps or by counting the events. How many customers come in a time $t$? None with probability $e^{-\lambda t}$. For exactly one, let the customer come at time $s$. After that, nobody may come for the remaining $t-s$. Adding up over all $s$,

$$
P(N=1)=\int_0^t\lambda e^{-\lambda s}\cdot e^{-\lambda(t-s)}\thinspace ds=\int_0^t\lambda e^{-\lambda t}\thinspace ds=\lambda t\thinspace e^{-\lambda t} .
$$

Going on in this way gives $\frac{(\lambda t)^k}{k!}e^{-\lambda t}$ for $k$ customers, the [Poisson distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/poisson_distribution.md) with mean $\lambda t$. Exponential gaps and Poisson counts are the same process.

![Top: the arrivals of four simulated hours, with 4, 6, 10 and 7 customers in irregular clusters. Bottom: over 3,000 simulated hours the gaps follow the exponential density and the counts per hour the Poisson distribution with mean 6](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/exponential_distribution_process.svg)

The hours in the upper part look anything but regular. There are clusters and long empty stretches, although the rate never changes. People who see such a pattern tend to look for a reason. Pure chance is enough.

## The bus that never comes

Buses leave on average every 10 minutes, and you arrive at a random moment. How long do you wait?

If the buses are punctual, you wait between 0 and 10 minutes, 5 on average. If they come like the customers in the shop, the lack of memory applies to you as well. Whenever you arrive, the next bus is 10 minutes away on average. Irregularity has doubled the wait, although the number of buses is the same.

It gets stranger. Looking backwards, the last bus has also left 10 minutes ago on average. So the gap in which you arrive is 20 minutes long on average, while the average gap is 10. This is the *inspection paradox*. It is explained by how the gap is chosen. You are more likely to arrive during a long gap than during a short one, in proportion to its length. Weighted in this way the mean length is $E[X^2]/E[X]=\frac2{\lambda^2}\cdot\lambda=\frac2\lambda$. A simulation with a million buses confirms both numbers, 10.0 and 20.0 minutes.

The same thing happens wherever large things are easier to meet. Pupils report larger classes than the school's average class size, because more pupils sit in the large ones.

## Several clocks

Two shops share a door. Customers of the first come at the rate $\lambda_1$, those of the second at the rate $\lambda_2$, independently. The door stays closed longer than $t$ if both keep waiting:

$$
P(\min(X_1,X_2)>t)=e^{-\lambda_1t}\cdot e^{-\lambda_2t}=e^{-(\lambda_1+\lambda_2)t} .
$$

The smallest of several independent exponential times is again exponential, and the rates are added. Twenty pumps with a mean lifetime of 5 years have the common rate $20\cdot0.2=4$ per year. The first failure is to be expected after three months, not after five years. Whoever is responsible for many reliable machines is busy with repairs all the time.

The *sum* of several exponential times is not exponential. The wait for the third customer has a [gamma distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/gamma_distribution.md) with shape 3.

## When there is a memory

A radioactive atom does not age. Whether it was formed yesterday or a thousand years ago, its chance of decaying in the next second is the same. For such things the exponential distribution is as good as exact, and the median $\ln2/\lambda$ is called the *half-life*.

Most things do age, or at least change. To see how, look at the *hazard rate*

$$
h(t)=\frac{f(t)}{S(t)} .
$$

Multiplied by a short time $dt$, it is the probability that the event happens now, given that it has not happened yet. For the exponential distribution it is $\lambda e^{-\lambda t}/e^{-\lambda t}=\lambda$, a constant. A worn tyre or an old person has a rising hazard. A new device with a hidden defect has a high hazard at the beginning, which then falls.

On a logarithmic scale the difference is easy to see, because $\ln S(t)=-\lambda t$ is a straight line. For data, plot the share of waits that are longer than $t$.

![Share still waiting on a logarithmic scale for three distributions with a mean of 10 minutes. The exponential one is a straight line, the ageing one bends down, a mixture of fast and slow waits bends up](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/exponential_distribution_ageing.svg)

The curve that bends up is the most common trap. It appears when several rates are mixed. Suppose that the shop has busy days with 12 customers per hour and quiet days with 2, equally often, and nobody knows in the morning which kind it is. At the start the next customer is expected after $\frac12\cdot5+\frac12\cdot30=17.5$ minutes. Now 20 minutes pass without a customer. On a busy day this has the probability $e^{-4}=0.018$, on a quiet one $e^{-2/3}=0.513$. By [Bayes' theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/bayes_theorem.md) it is a quiet day with probability

$$
\frac{0.513}{0.513+0.018}=0.966,
$$

and the expected further wait is $0.966\cdot30+0.034\cdot5\approx29$ minutes. The empty shop does not make a customer due. It is a sign that the wait will be *longer*. The customers still have no memory, but we have learned something about the rate. In this sense the answer to the opening question depends on whether the ten minutes are certain.

Other signs of a wrong model are a rate that follows the time of the day, events that trigger each other, such as earthquakes and their aftershocks, and a minimum duration, as with a conversation that cannot last less than a few seconds.

## Its relatives

If an exponential time is rounded up to whole minutes, the result has a geometric distribution with $p=1-e^{-\lambda}$. The exponential distribution is the gamma distribution with shape 1, and with $\lambda=\frac12$ it is the [chi-square distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/chi_square_distribution.md) with 2 degrees of freedom. A power of an exponential variable has a *Weibull distribution*, the usual next model when things age. The falling curve in the last figure is one.

## Questions

**1.** A pump with an exponential lifetime (mean 5 years) has been running for 10 years. The technician wants to replace it as a precaution. What does the model say? Do you believe it?

<details>
<summary>Answer</summary>

In the model the old pump has a mean remaining life of 5 years, the same as a new one. Replacing it would be a waste of money. This conclusion follows from the assumption of a constant hazard, not from any knowledge about pumps. If bearings and seals wear out, the hazard rises, and the technician is right. The question whether to replace machines in advance can only be answered with a model that allows ageing.

</details>

**2.** The half-life of carbon-14 is 5,730 years. What is the mean life of an atom? How old is a sample that has only 10% of its original carbon-14 left?

<details>
<summary>Answer</summary>

$\lambda=\ln2/5730$, so the mean life is $1/\lambda=5730/0.693=8{,}267$ years. From $e^{-\lambda t}=0.1$ follows $t=\ln10/\lambda=2.303\cdot8{,}267\approx19{,}000$ years. The calculation takes for granted that the original content is known and that no fresh carbon has got in.

</details>

**3.** What is the probability that none of the twenty pumps fails within one month? What is it for a year?

<details>
<summary>Answer</summary>

The common rate is 4 per year. For one month it is $e^{-4/12}=e^{-1/3}=0.717$, and for a year $e^{-4}=0.018$. So in a year without a single failure one should ask whether failures are reported. The calculation assumes independent pumps. A power surge that hits all of them breaks it.

</details>

**4.** Someone simulates the shop with `rng.exponential(0.1, size=1000)`. Which mean will the sample have? Why is this mistake hard to notice in a plot?

<details>
<summary>Answer</summary>

The argument is the mean, so the gaps have the mean 0.1 minutes, 6 seconds, instead of 10 minutes. All exponential distributions have the same shape, and a histogram looks perfectly right until one reads the numbers on the axis. Comparing the sample mean with $1/\lambda$ takes one line.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/random_variables_and_distributions/exponential_distribution.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/exponential_distribution.ipynb).

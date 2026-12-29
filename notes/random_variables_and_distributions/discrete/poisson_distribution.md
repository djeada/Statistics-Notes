# Poisson Distribution

After accidents, five patients per hour come to an emergency room on average. The staff can treat seven per hour. How often do more than seven come? (The hospital is made up.)

The [binomial distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/binomial_distribution.md) counts successes in a fixed number of trials. Here there seem to be no trials. We can count the accidents that happen, but nobody can count the accidents that do not happen. All we know is a rate.

Surprisingly, the rate is enough. If the patients come independently of each other and at a constant rate, the number per hour has a *Poisson distribution*, and more than seven come in 13% of all hours. Siméon Denis Poisson published the formula in 1837. It became well known when Ladislaus von Bortkiewicz showed in 1898 that the deaths by horse kicks in the Prussian army follow it.

## Cut the hour into pieces

We can create trials ourselves. Cut the hour into 60 minutes and ask in each minute whether a patient arrives. With five patients per hour the probability for a single minute is $5/60$. If the minutes are independent, the number of patients is $\mathrm{Binomial}(60,5/60)$.

This is not quite right, because two patients may arrive in the same minute, and we would count them as one. With seconds this hardly ever happens. So take 3,600 trials with the probability $5/3600$. The pieces get smaller, their number grows, and the mean stays at 5.

![Binomial bars for 10, 60 and 3,600 pieces of the hour, each with mean 5, and the Poisson probabilities as orange points. For 10 pieces they differ clearly, for 60 a little, for 3,600 not visibly](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/poisson_distribution_limit.svg)

The bars settle down. To find where, let there be $n$ pieces with the probability $\lambda/n$ each, and sort the binomial formula:

$$
\binom nk\left(\frac\lambda n\right)^k\left(1-\frac\lambda n\right)^{n-k}=\frac{\lambda^k}{k!}\cdot\frac{n(n-1)\cdots(n-k+1)}{n^k}\cdot\left(1-\frac\lambda n\right)^n\cdot\left(1-\frac\lambda n\right)^{-k} .
$$

Now let $n$ grow while $k$ stays fixed. The second factor is a product of $k$ fractions $\frac nn\cdot\frac{n-1}n\cdots$, which all go to 1. The third one goes to $e^{-\lambda}$; this limit is one of the definitions of the exponential function. The last one goes to 1. What remains is

$$
P(X=k)=e^{-\lambda}\frac{\lambda^k}{k!},\qquad k=0,1,2,\ldots
$$

We write $X\sim\mathrm{Poisson}(\lambda)$. The probabilities add up to 1, because $\sum\lambda^k/k!$ is the series of $e^\lambda$. There is no largest value, though large ones are extremely rare.

For the emergency room, $P(X=3)=e^{-5}\cdot5^3/3!=0.00674\cdot20.83=0.140$. For "more than seven" we subtract the probabilities of 0 to 7 from 1:

$$
P(X>7)=1-e^{-5}\left(1+5+\frac{5^2}{2}+\cdots+\frac{5^7}{5040}\right)=0.133 .
$$

| Pieces | $P(X=0)$ | $P(X=3)$ | $P(X>7)$ |
| ---: | ---: | ---: | ---: |
| 10 | 0.0010 | 0.1172 | 0.0547 |
| 60 | 0.0054 | 0.1389 | 0.1241 |
| 3,600 | 0.0067 | 0.1404 | 0.1332 |
| Poisson | 0.0067 | 0.1404 | 0.1334 |

The derivation also says when a binomial distribution may be replaced by a Poisson distribution: when there are many trials and each has a small probability. The note on the binomial distribution measures the error. It is about $p/7$ for a probability of the form $P(X\leq k)$.

## λ belongs to an interval

The parameter $\lambda$ is the expected number of events *in the interval we look at*. It is the rate multiplied by the length. For half an hour $\lambda=5\cdot0.5=2.5$, for a shift of eight hours $\lambda=40$. The interval need not be a time. Misprints per page, trees per hectare and flaws per metre of cable are counted in the same way.

In SciPy one writes `poisson(5)`; SciPy calls the parameter `mu`. As always `sf(7)` means "more than 7" and `cdf(7)` "at most 7".

## Mean and variance

The name "expected number" has to be earned. In the sum for the mean the term with $k=0$ vanishes, and $k/k!=1/(k-1)!$. Take one factor $\lambda$ out, and the whole distribution appears again, shifted by one:

$$
E[X]=\sum_{k=1}^\infty k\thinspace e^{-\lambda}\frac{\lambda^k}{k!}=\lambda\sum_{k=1}^\infty e^{-\lambda}\frac{\lambda^{k-1}}{(k-1)!}=\lambda .
$$

The same trick with $k(k-1)$ takes out two factors and gives $E[X(X-1)]=\lambda^2$. So $E[X^2]=\lambda^2+\lambda$, and

$$
\mathrm{Var}(X)=\lambda^2+\lambda-\lambda^2=\lambda .
$$

The variance equals the mean. This also follows from the binomial variance $np(1-p)$, where $1-p$ goes to 1. The standard deviation is $\sqrt\lambda$, for the emergency room 2.2 patients. The moment generating function is $E[e^{tX}]=\sum e^{-\lambda}(\lambda e^t)^k/k!=e^{\lambda(e^t-1)}$.

![Poisson probabilities for the means 1, 5 and 20, each with the normal curve of the same mean and variance. For 1 the bars are lopsided and the curve misses them, for 20 the two agree well](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/poisson_distribution_shapes.svg)

A useful habit follows from the square root. A count of 100 fluctuates by about 10, a count of 10,000 by about 100. In relation to the mean this is 10% in the first case and 1% in the second. If a town reports 9 burglaries after 5 in the year before, there need not be any reason.

For large $\lambda$ the distribution approaches the normal one with mean and variance $\lambda$. With the continuity correction the largest error of $P(X\leq k)$ is 0.029 for $\lambda=5$, 0.015 for 20 and 0.007 for 100. That is $1/(15\sqrt\lambda)$, and $1/\sqrt\lambda$ is the skewness.

## A shift in the emergency room

The Poisson distribution describes the count for one interval. Behind it stands a process in time. Three assumptions define it. The rate is constant. What happens in one interval has no influence on what happens in another. And patients arrive one at a time. This is the *Poisson process*. Here is a simulated shift.

![Eight simulated hours as lines with a dot for each patient. The counts are 3, 11, 5, 9, 7, 3, 4 and 4. There are close groups of dots and gaps of more than half an hour](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/poisson_distribution_process.svg)

Everyone who works in the second hour will look for a cause. Was there ice on the road? There was nothing. The computer drew every arrival at the same rate. Independent events do not spread out evenly, because this would require that they take notice of each other. They come in clumps and leave gaps, and people are very bad at believing this.

The time between patients is easy to calculate. "The next patient comes later than $t$" means "no patient in an interval of length $t$", which has the probability $e^{-5t}$ if $t$ is measured in hours. So the gaps have an [exponential distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/exponential_distribution.md) with the mean $1/5$ hour, 12 minutes. The next patient follows within two minutes with probability $1-e^{-5/30}=0.15$, and a gap lasts longer than half an hour with probability $e^{-2.5}=0.08$. The time until the third or tenth patient has a [gamma distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/gamma_distribution.md).

This gives a way to simulate the process. Add up exponential gaps and count how many patients fit into the hour:

```python
import numpy as np
from scipy.stats import poisson

rng = np.random.default_rng(2)
arrivals = rng.exponential(1 / 5, size=(200_000, 40)).cumsum(axis=1)
patients = (arrivals < 1).sum(axis=1)
print(f"simulated  mean {patients.mean():.2f}  variance {patients.var():.2f}  P(X > 7) {np.mean(patients > 7):.3f}")
print(f"exact      mean 5.00  variance 5.00  P(X > 7) {poisson(5).sf(7):.3f}")
```

```text
simulated  mean 5.00  variance 5.01  P(X > 7) 0.133
exact      mean 5.00  variance 5.00  P(X > 7) 0.133
```

There is a second way. Draw the number of patients first, with `rng.poisson(5)`, and then put each of them at a uniform random time. This works because, given their number, the arrival times of a Poisson process are independent and uniform. No moment is preferred.

## Adding and splitting

Suppose that three patients per hour come for other reasons, independently of the accidents. Their numbers add up to a Poisson count with the mean 8. For processes this is evident. For the formula it is the binomial theorem:

$$
\sum_{j=0}^{k}e^{-\lambda}\frac{\lambda^j}{j!}\cdot e^{-\mu}\frac{\mu^{k-j}}{(k-j)!}=\frac{e^{-(\lambda+\mu)}}{k!}\sum_{j=0}^k\binom kj\lambda^j\mu^{k-j}=e^{-(\lambda+\mu)}\frac{(\lambda+\mu)^k}{k!} .
$$

The other direction is less evident. Let each accident patient need an X-ray with probability $q=0.4$. Then the number with an X-ray is Poisson with the mean $5\cdot0.4=2$, the number without is Poisson with the mean 3, and *the two numbers are independent*. If 6 patients came with an X-ray, this says nothing about the others. To see why, write down the probability of $a$ patients with and $b$ without:

$$
e^{-\lambda}\frac{\lambda^{a+b}}{(a+b)!}\cdot\binom{a+b}{a}q^a(1-q)^b=e^{-\lambda q}\frac{(\lambda q)^a}{a!}\cdot e^{-\lambda(1-q)}\frac{(\lambda(1-q))^b}{b!} .
$$

It is a product of the two single probabilities. With a *fixed* number of patients it would be otherwise. Then every patient with an X-ray would be missing among those without.

One more fact explains why this distribution is so common. The many small trials need not have the same probability. If trial $i$ succeeds with the small probability $p_i$, and the trials are independent, their total is still nearly Poisson with $\lambda=\sum p_i$. A theorem of Le Cam says that no probability is wrong by more than $\sum p_i^2$. Imagine a town of 100,000 people. For 90,000 of them the risk of an accident within an hour is 0.00003, and for 10,000 it is 0.00023. The mean is $2.7+2.3=5$, and the error is at most 0.0006. That people differ does no harm here, as long as the *sum* of their risks is the same in every hour.

## When the variance is larger than the mean

And exactly this is often wrong. Suppose that at night two patients per hour come, and in the evening eight. (To keep it simple, let half of the hours be of each kind.) The average is 5, as before. But the variance is no longer 5. To the Poisson variance, on average 5, we have to add the variance of the rate itself, which is $3^2=9$. The total is 14.

![Distribution of the number of patients if half of the hours have rate 2 and half have rate 8: two humps and a long right side, with probability 0.27 for more than 7, compared with the narrow Poisson distribution with mean 5](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/poisson_distribution_mixture.svg)

More than seven patients now come in 27% of the hours instead of 13%. Whoever plans the staff with the average rate will be surprised twice as often as promised.

A variance above the mean is called *overdispersion*. Since the Poisson distribution has no parameter for the variance, it cannot adapt to it. This is easy to test. Here are the numbers of patients in ten hours, made up again:

```text
2  9  1  6  12  3  4  8  0  5
```

The mean is 5, the squared deviations add up to 130, and $s^2=130/9=14.4$. If all ten hours had the same rate, the sum of squares divided by the mean, $130/5=26$, would have approximately a [chi-square distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/chi_square_distribution.md) with 9 degrees of freedom. A value of 26 or more has the probability 0.002. One rate for all the hours does not fit these data.

What to do depends on the cause. If it is known, let the rate depend on it: one Poisson distribution for the night and another for the evening. If it is not known, a distribution for the rate itself can take its place. With a gamma distribution one obtains the [negative binomial distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/negative_binomial_distribution.md), which has the variance $\mu+\mu^2/r$.

Overdispersion also appears if patients do not come one at a time. An accident with a bus brings twelve at once. And there is the opposite. Patients with an appointment come more regularly than a Poisson process. If on average five are booked per hour, the variance is far below 5, and the calculated risk of more than seven is much too high.

## Questions

**1.** Find the probability of at most 2 accident patients in an hour, and of no patient in half an hour. How many patients do you expect in an eight-hour shift, and what range is normal?

<details>
<summary>Answer</summary>

$P(X\leq2)=e^{-5}(1+5+12.5)=0.125$. For half an hour the mean is 2.5, and $e^{-2.5}=0.082$. In a shift $\lambda=40$ patients are expected, with the standard deviation $\sqrt{40}=6.3$. About 95% of all shifts have between 28 and 52 patients. For planning, a shift is relatively more predictable than a single hour.

</details>

**2.** In a football match the home team is expected to score 1.5 goals and the visitors 1.0. Take the two numbers of goals as independent Poisson variables. How likely are a home win, a draw and an away win?

<details>
<summary>Answer</summary>

Multiply the probabilities for all pairs of results and add up. For example, 1 to 1 has the probability $e^{-1.5}1.5\cdot e^{-1}1=0.123$. All draws together have the probability 0.26, the home win 0.49 and the away win 0.25. The model is simple but not absurd. It ignores that a team that is behind plays differently.

</details>

**3.** A new machine has worked for 100 days without a failure. Has it a failure rate of zero?

<details>
<summary>Answer</summary>

Not necessarily. With the rate $r$ per day the probability of no failure in 100 days is $e^{-100r}$. It falls to 5% at $100r=3.0$. So rates up to about 0.03 per day, one failure per month, are compatible with what we saw. This is the *rule of three*: after $n$ trials or days without an event, the upper limit is about $3/n$.

</details>

**4.** Exactly two patients came in the last hour. What is the probability that they arrived within ten minutes of each other?

<details>
<summary>Answer</summary>

Given that there were two, their arrival times are independent and uniform on the 60 minutes. The two are more than ten minutes apart with probability $(50/60)^2=0.69$ (this is the [meeting problem](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/geometric_probability.md)). So they come within ten minutes of each other with probability 0.31. Clumps are normal.

</details>

**5.** At a crossroads there was one accident last year. This year there were four. "Four times as many!", writes the newspaper. How surprising is it if nothing has changed?

<details>
<summary>Answer</summary>

If both years have the same rate, each of the five accidents belongs to either year with probability one half, independently. This is the splitting from above, read backwards. The number in this year is $\mathrm{Binomial}(5,1/2)$, and four or five have the probability $6/32=0.19$. A division as uneven as this in either direction has the probability $12/32=0.375$. There is no reason to look for a cause yet. If the crossroads was picked from hundreds because of its increase, there is even less.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/random_variables_and_distributions/poisson_distribution.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/poisson_distribution.ipynb).

# Standard Error and the Law of Large Numbers

A bakery sells loaves of 500 grams. An inspector takes nine of them from the shelf, weighs them, and gets a mean of 503 grams. Is the bakery too generous, or is a deviation of 3 grams simply what happens when one weighs only nine loaves?

To answer this we need to know how much a mean of nine loaves varies when nothing is wrong. That number is the *standard error*. It is smaller than the variation of single loaves, because heavy and light ones partly cancel, and it shrinks as more loaves are weighed. This note derives how fast it shrinks, shows when the formula fails, and ends with the *law of large numbers*, which says that the mean finally arrives where it should.

## Two spreads, one for loaves and one for means

The numbers are made up. Years of weighing have shown that the loaves have the mean $\mu=500$ g and the standard deviation $\sigma=12$ g. The nine loaves of the inspector weigh

```text
497  513  488  504  500  523  495  499  508
```

The standard deviation answers the question of a customer: how much may *my loaf* deviate from 500 g? About 12 g is normal, and 20 g is nothing to worry about.

The inspector asks something else: how much may *the mean of nine loaves* deviate? It turns out to be $12/\sqrt9=4$ g. Her 3 g are well within the usual range.

![Densities of the weight of one loaf, of the mean of nine and of the mean of 36 loaves; the more loaves, the narrower the curve around 500 g](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/standard_error_and_lln_loaf_and_mean.svg)

Both spreads are measured in grams, and they are often confused in reports. Weighing more loaves makes the mean more precise, but it does not make the loaves more alike. Someone who writes "500 ± 2 g" must say which of the two is meant.

## Where the square root comes from

Let $X_1,\ldots,X_n$ be the weights, each with mean $\mu$ and variance $\sigma^2$. The mean $\bar X$ is their sum divided by $n$. Expectations of sums simply add up, so

$$
E[\bar X]=\frac{\mu+\mu+\cdots+\mu}{n}=\mu .
$$

On average the mean is right. This needs nothing but the common mean $\mu$.

For the spread, look at two loaves first, and at their deviations $D_1=X_1-\mu$ and $D_2=X_2-\mu$. The sum of the two deviates by $D_1+D_2$, and the square of that is

$$
(D_1+D_2)^2=D_1^2+D_2^2+2D_1D_2 .
$$

Take averages over many pairs. The first two terms give $\sigma^2$ each. The mixed term is where the cancellation happens. If the loaves are independent, a heavy one is followed by a light one as often as by another heavy one, and the products average out: $E[D_1D_2]=E[D_1]E[D_2]=0$. What remains is $2\sigma^2$.

With $n$ loaves there are $n$ squares and $n(n-1)$ mixed products. The squares give $n\sigma^2$, the products nothing. So

$$
\mathrm{Var}(X_1+\cdots+X_n)=n\sigma^2,\qquad \mathrm{SD}(X_1+\cdots+X_n)=\sigma\sqrt n .
$$

The mean is the sum divided by $n$, and dividing by $n$ divides the standard deviation by $n$:

$$
\mathrm{SE}(\bar X)=\frac{\sigma\sqrt n}{n}=\frac{\sigma}{\sqrt n} .
$$

The square root appears because deviations are added like perpendicular lengths, by their squares, and not end to end. If all loaves deviated in the same direction, the sum would have the spread $n\sigma$, and averaging would gain nothing. We used three things: a common mean, a common finite variance, and mixed products that average to zero. The shape of the distribution played no role.

The sum has its own uses. A crate of 36 loaves weighs $36\cdot500=18{,}000$ g on average, with a standard error of $12\sqrt{36}=72$ g. That is more grams than for a single loaf but a much smaller share of the weight, 0.4% instead of 2.4%.

## More precision is expensive

| Loaves | 9 | 36 | 144 | 576 |
| --- | --: | --: | --: | --: |
| Standard error in g | 4 | 2 | 1 | 0.5 |

Halving the standard error takes four times as many loaves, and one more decimal digit takes a hundred times as many. Turned around, the formula tells how many we need. For a standard error of at most $h$,

$$
n\geq\left(\frac\sigma h\right)^2 .
$$

A standard error of 1.5 g requires $(12/1.5)^2=64$ loaves. That is not yet a guarantee to be within 1.5 g of the truth. If the mean is roughly normal, it misses by more than one standard error in about 32% of the cases, and by more than 1.96 standard errors in 5%.

## When the standard deviation is unknown

An inspector who comes for the first time has only her nine numbers. Then the sample standard deviation $s$, calculated with the divisor $n-1$, takes the place of $\sigma$. The deviations from 503 are $-6,10,-15,1,-3,20,-8,-4,5$, and their squares add up to 876:

$$
s=\sqrt{\frac{876}{8}}=10.5,\qquad \frac{s}{\sqrt n}=\frac{10.5}{3}=3.5 .
$$

This is the *estimated standard error*. It is off from the true 4 g, since $s$ is off from 12, and with nine loaves this is to be expected. What follows from the extra uncertainty is worked out in the note on [Student's t distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md). Why one divides by $n-1$ is shown in the note on [point estimation](https://github.com/djeada/Statistics-Notes/blob/main/notes/estimation/point_estimation.md).

## Percentages are means too

Suppose 20% of the loaves weigh less than 490 g. Write 1 for such a loaf and 0 for any other. The share of light loaves in a sample is then the mean of zeros and ones, and all of the above applies. The value 1 has probability $p$ and lies $1-p$ away from the mean $p$, and the value 0 has probability $1-p$ and lies $p$ away, so the variance is

$$
p(1-p)^2+(1-p)p^2=p(1-p) .
$$

The standard error of a sample proportion $\hat p$ is therefore

$$
\mathrm{SE}(\hat p)=\sqrt{\frac{p(1-p)}{n}} .
$$

For 100 loaves this is $\sqrt{0.2\cdot0.8/100}=0.04$. The share in the sample will be about 20%, give or take 4 *percentage points*. (Four percent of 20% would be 0.8 points, which is something else.) If $p$ is unknown at the planning stage, take $p=0.5$. The product $p(1-p)$ is largest there, so one is on the safe side.

## Drawing from a small batch

Now let the question be about one batch of $N=100$ loaves, and let 40 of them be weighed, each only once. The draws are no longer independent. When a heavy loaf has been taken, the remaining ones are slightly lighter on average. The mixed products no longer average to zero, but to a negative number $c$, the covariance of two draws.

There is a neat way to find $c$. The $n$ draws have the variance $n\sigma^2+n(n-1)c$ in total. If we weigh the whole batch, $n=N$, the sum is always the same and its variance is zero. So

$$
N\sigma^2+N(N-1)c=0,\qquad c=-\frac{\sigma^2}{N-1} .
$$

Put this $c$ into the variance for $n$ draws and divide by $n^2$:

$$
\mathrm{Var}(\bar X)=\frac{\sigma^2}{n}\left(1-\frac{n-1}{N-1}\right)=\frac{\sigma^2}{n}\cdot\frac{N-n}{N-1} .
$$

The last factor is called the *finite population correction*. For 40 loaves out of 100 the standard error falls from $12/\sqrt{40}=1.90$ to $1.90\cdot\sqrt{60/99}=1.48$ g. In this formula $\sigma^2$ is the variance of the batch divided by $N$. If you calculate it with the divisor $N-1$, the factor becomes $1-n/N$, and the result is the same.

What matters is the *share* that is drawn. Forty loaves out of 100,000 have the standard error 1.90 g, just as if the supply were endless. This contradicts a widespread feeling that a big country needs a bigger poll. And when all 100 loaves are weighed, the standard error is zero, but only for the question about these 100 loaves. What the oven will do tomorrow remains uncertain.

## Loaves from the same tray

The opposite happens when observations resemble each other. Loaves that were baked on the same tray had the same heat and the same dough. Say that two loaves of one tray have the correlation $\rho=0.4$ and that different trays are independent. We weigh 120 loaves, four from each of 30 trays.

Each loaf now has three relatives in the sample, and each such mixed product contributes $\rho\sigma^2$ instead of zero. With $m$ loaves per tray,

$$
\mathrm{Var}(\bar X)=\frac{n\sigma^2+n(m-1)\rho\sigma^2}{n^2}=\frac{\sigma^2}{n}\bigl(1+(m-1)\rho\bigr) .
$$

The bracket is $1+3\cdot0.4=2.2$, called the *design effect*. The standard error is 1.62 g and not 1.10 g as the simple formula claims. Our 120 loaves tell as much about the mean as $120/2.2\approx55$ independent ones. A simulation with 20,000 repetitions confirms it, up to its own small random error.

```python
import numpy as np

rng = np.random.default_rng(3)
tray = rng.normal(0, 12 * np.sqrt(0.4), size=(20_000, 30, 1))  # shared by a tray
own = rng.normal(0, 12 * np.sqrt(0.6), size=(20_000, 30, 4))
means = (500 + tray + own).mean(axis=(1, 2))
print(f"simulated {means.std():.2f}, simple formula {12 / np.sqrt(120):.2f}")
```

```text
simulated 1.63, simple formula 1.10
```

The worst design is to take all loaves from a single tray. Then $m=n$, and as $n$ grows the variance does not go to zero but to $\rho\sigma^2$. The standard error stays above $12\sqrt{0.4}=7.6$ g, however many loaves of this tray we weigh.

![Standard error against the number of loaves on logarithmic axes: a straight line for independent loaves, a parallel higher line for four per tray, a flat curve for a single tray, and a curve dropping to zero when a batch of 100 is used up](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/standard_error_and_lln_designs.svg)

The same thing happens with school classes, with patients of one hospital, with repeated measurements of one person, and with values recorded one after the other in time. If each value of a [time series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) has the correlation 0.5 with the next, 0.25 with the one after, and so on, the variance of a long average is three times as large as the formula says. The formula $\sigma/\sqrt n$ counts rows. What one should count are independent pieces of information, and no calculation can tell the difference unless it knows how the data were collected.

## Does the mean arrive?

The standard error goes to zero, so the mean should settle at $\mu$. This is the law of large numbers, and with what we have it can be proved in a few lines.

First an inequality that holds for any random quantity $Y$ with mean $\mu$ and finite variance. The variance is the average of $(Y-\mu)^2$. Whenever $Y$ misses $\mu$ by $\varepsilon$ or more, the square is at least $\varepsilon^2$, and otherwise it is at least zero. The average is thus at least $\varepsilon^2$ times the probability of such a miss. Solved for the probability,

$$
P(|Y-\mu|\geq\varepsilon)\leq\frac{\mathrm{Var}(Y)}{\varepsilon^2} .
$$

This is *Chebyshev's inequality*. Now let $Y$ be the mean of $n$ independent observations:

$$
P(|\bar X-\mu|\geq\varepsilon)\leq\frac{\sigma^2}{n\varepsilon^2}\longrightarrow0\quad\text{as }n\to\infty .
$$

Choose any tolerance $\varepsilon$, as small as you like. The probability that the mean misses $\mu$ by that much goes to zero. That is the *weak law of large numbers*.

With numbers: for an error of 3 g the bound is $144/(9n)=16/n$. For nine loaves it says that the probability is at most 1.78, which is true and useless. For 320 loaves it is 0.05. If the weights are normal, the exact probability for nine loaves is 0.45, and 62 loaves are enough to push it below 0.05.

![The bound of Chebyshev and the exact probability for normal weights, on a logarithmic scale; the bound reaches 0.05 at 320 loaves, the exact curve at 62](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/standard_error_and_lln_chebyshev.svg)

The gap between the curves is the price for assuming nothing about the shape of the distribution. Chebyshev's inequality is meant for proofs and for worst cases. For planning one uses the normal approximation, which the [central limit theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md) justifies.

The weak law speaks about one large $n$ at a time. The *strong law* speaks about the whole path: with probability 1, the running average not only comes close to $\mu$ but stays close from some point on, for every tolerance. Its proof is longer. Both laws hold for independent observations from one distribution as soon as the mean $\mu$ exists. The finite variance only made our proof short.

## What the law does not promise

Toss a fair coin and get ten heads in a row. Many people feel that tails must now come more often to restore the balance. The law of large numbers seems to say so, but it does not. The coin has no memory.

![Five simulated series of coin tosses: the share of heads narrows down to one half, while the number of heads minus half the tosses spreads further and further](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/standard_error_and_lln_coin.svg)

Both panels show the same five simulated series. The dashed lines lie 1.96 standard errors from the expected value. On the left the share of heads converges to one half. After 10,000 tosses all five lie between 0.494 and 0.502. On the right is the number of heads minus half the tosses, and it wanders off. Its standard error, $0.5\sqrt n$, *grows*, and is 50 after 10,000 tosses. Two of the series are 52 heads short at the end. An early surplus is not paid back. It is diluted, because it is divided by a larger and larger $n$. Nor does every single toss bring the share closer to one half: after 1, 0, 1 the running averages are 1, 0.5 and 0.67.

There are also cases where the law itself does not apply, or does not help.

If the observations are copies of each other, there is only one observation. If they come from a distribution without a mean, such as the Cauchy distribution, the running average never settles. The note on the [central limit theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md) shows one. And if the variance is infinite but the mean exists, the average converges, but there is no standard error to tell how fast.

The most common failure is none of these. If the inspector's scale shows 3 g too much, her average converges very reliably to 503. If she only takes loaves from the front of the shelf, it converges to the mean of the loaves from the front. The standard error measures the scatter around whatever the procedure aims at. It knows nothing about whether the aim is right.

The [lesson on sampling distributions](https://github.com/djeada/Statistics-Notes/blob/main/course/16-sampling-distributions-and-the-clt/theory.md) of the applied course lets you check the formula on 250 stored samples.

## Questions

**1.** Two bakeries keep a diary. The small one weighs 10 loaves a day, the large one 40. Both note the days on which the mean is below 495 g. Their loaves are equally good, with $\mu=500$ and $\sigma=12$. Which diary has more entries?

<details>
<summary>Answer</summary>

The small one. Its standard error is $12/\sqrt{10}=3.79$ g, so 495 g lies 1.32 standard errors below the mean. For normal weights this happens on 9.4% of the days. For the large bakery the standard error is 1.90 g, the distance 2.64 standard errors, and the share of days 0.4%. Small samples produce more extreme means without any difference in quality. The same effect puts small schools and small towns at both ends of many league tables.

</details>

**2.** A very precise scale has a random error with a standard deviation of 0.5 g. The inspector weighs one loaf 100 times and reports 503.2 g with a standard error of 0.05 g. What does she know now?

<details>
<summary>Answer</summary>

She knows what this scale shows for this one loaf, to within about 0.1 g. She does not know the true weight if the scale is out of adjustment, because this error is the same in all 100 readings. And about the bakery she knows as much as from a single loaf: the standard error for $\mu$ is still 12 g. The 100 rows are 100 observations of the scale, but only one of the bakery.

</details>

**3.** A poll asks 1,000 people a yes-or-no question on which opinions are evenly split. Compare the standard error for a country of 80 million people and for a town of 10,000.

<details>
<summary>Answer</summary>

Without correction it is $\sqrt{0.25/1000}=0.0158$, or 1.58 percentage points. In the country the finite population correction is practically 1. In the town it is $\sqrt{9000/9999}=0.949$, which gives 1.50 points. Even though a tenth of the town was asked, the gain is small. The size of the country does not matter at all.

</details>

**4.** The bakery wants to know its share of loaves under 490 g, with a standard error of one percentage point. How many loaves must be weighed if the share is about 20%? And if nobody has any idea of the share?

<details>
<summary>Answer</summary>

From $\sqrt{0.2\cdot0.8/n}=0.01$ follows $n=0.16/0.0001=1600$. Without prior knowledge one plans with $p=0.5$ and needs $0.25/0.0001=2500$. Compare this with the 64 loaves that gave the mean weight to within a standard error of 1.5 g. Turning a weight into a yes or no throws away much of the information.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/sampling_and_sampling_distributions/standard_error_and_lln.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/sampling_and_sampling_distributions/standard_error_and_lln.ipynb).

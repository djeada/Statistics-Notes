# Sequences and Series

A patient takes a tablet with 8 mg of a drug every morning. In 24 hours the body removes 40% of what is there, so 60% stays. No tablet ever disappears completely, and every day another one is added. Does the amount in the body grow forever?

This is a question about an infinite sum. Every model for time series asks the same question in other words. Today's value contains a part of yesterday's, which contains a part of the day before, and so on back to the beginning of time. If such a sum has no finite value, the model describes nothing. This note shows when infinite sums make sense, first for fixed numbers and then for random ones. (The drug and its numbers are made up.)

## The first days

Of a tablet taken $k$ days ago, $8\cdot0.6^k$ mg are left. These are the numbers

$$
8,\quad4.8,\quad2.88,\quad1.728,\quad1.0368,\ldots
$$

A list like this, with a first, a second and a third member and so on without end, is a *sequence*. The amount in the body is the sum of what is left of all tablets. Right after the tablet of day 1, 2, 3, 4 and 5 it is

$$
8,\quad12.8,\quad15.68,\quad17.408,\quad18.4448 .
$$

This is a second sequence, made from the first by adding up. Its members are called *partial sums*, and the whole construction is a *series*. The two must be kept apart. The first list says what one more day contributes, the second where the total stands.

![Stacked bars for 14 days. Each day adds a block of 8 mg on top, and the older blocks shrink to 60% of their height. The total approaches 20 mg](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/series_tablets.svg)

The total seems to approach 20 mg. What does "approach" mean, if 20 is never reached? It means that every tolerance is met sooner or later, and for good. Within 1 mg of the limit we are from day 6 on, and within 0.01 mg from day 15. However small a distance somebody demands, there is a day after which the sequence stays closer than that. Then we say that the sequence *converges* to 20. A series converges if the sequence of its partial sums does, and the limit is called its sum.

## Where the 20 comes from

Suppose the amount has settled at $x$ mg. Then each day the body removes as much as the tablet brings: $0.4x=8$, so $x=20$.

That is quick, but it takes for granted that the amount settles. With a share of 1.5 instead of 0.6 the same argument would give $x=8/(1-1.5)=-16$ mg, which is nonsense. So let us calculate the sum itself. With the share $r$, and the weights only,

$$
s_n=1+r+r^2+\cdots+r^n .
$$

Multiply everything by $r$. Each term moves one place to the right:

$$
r\thinspace s_n=r+r^2+\cdots+r^n+r^{n+1} .
$$

Subtract the second line from the first. All terms in the middle cancel, and $s_n(1-r)=1-r^{n+1}$. For $r\neq1$,

$$
s_n=\frac{1-r^{n+1}}{1-r} .
$$

Now everything depends on $r^{n+1}$. If $|r|<1$, it goes to zero, and

$$
1+r+r^2+\cdots=\frac{1}{1-r} .
$$

This is the *geometric series*. For the drug it gives $8/(1-0.6)=20$. If $r=1$, nothing is removed and the amount grows by 8 mg every day. If $r>1$, it explodes. For $r=-1$ the partial sums are $1,0,1,0,\ldots$ They stay small, but they do not converge, because they never settle.

The formula also tells how much is still missing. After the term $r^n$, the rest of the sum is

$$
r^{n+1}+r^{n+2}+\cdots=\frac{r^{n+1}}{1-r} .
$$

On day 5 that is $8\cdot0.6^5/0.4\approx1.555$ mg, and indeed $20-18.4448=1.5552$. As a share of the total it is simply $r^{n+1}$. To come within 1% of the limit takes 10 terms if $r=0.6$, but 459 terms if $r=0.99$. Both series converge. A computer that cuts the sum after 50 terms has the first one right to many digits, and the second one not at all.

## Small terms are not enough

The rest of each tablet goes to zero, and the total stays finite. Is the second a consequence of the first?

Imagine another drug that is removed more and more slowly as it gets older: after $k$ days the share $1/(k+1)$ is left, a half after one day, a third after two, 1% after 99 days. Each single tablet disappears just as surely. The total after $n$ days is

$$
8\left(1+\frac12+\frac13+\frac14+\cdots+\frac1n\right) .
$$

Group the terms after the first two: $\frac13+\frac14$ is more than $2\cdot\frac14=\frac12$. The next four, $\frac15$ to $\frac18$, are together more than $4\cdot\frac18=\frac12$. The next eight add more than a half again, and so on without end. The sum passes every bound. This *harmonic series* diverges, although its terms go to zero.

![Three curves over 10,000 days. The amount levels off at 20 mg if 60% stay each day, and at 13.2 mg if the share falls like one over the square. With the share 1/(k+1) it grows by the same amount for each factor of ten](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/series_fates.svg)

It diverges very slowly, which makes it dangerous. After 100 days the patient has 41 mg, after 1,000 days 60 mg and after 10,000 days 78 mg. Each factor of ten adds about 18 mg. In an experiment of a month nobody would notice that there is no limit.

With the share $1/(k+1)^2$ the total does converge, to $8\cdot\pi^2/6\approx13.2$ mg. The border lies between the two. Compare the sum with an area: the sum of $1/k^p$ behaves like the area under the curve $1/x^p$ from 1 to infinity. This area is $1/(p-1)$ if $p>1$, and infinite if $p\leq1$. So the terms have to go to zero, and they have to do so *fast enough*.

## Convergence by cancellation

If terms have different signs, they can also cancel. With alternating signs the harmonic series converges:

$$
1-\frac12+\frac13-\frac14+\cdots=\ln2\approx0.693 .
$$

Each step is smaller than the one before and goes the other way, so the partial sums swing around the limit and close in on it. But this kind of convergence is fragile. Take the same numbers in another order, with two negative terms after each positive one:

$$
\left(1-\frac12\right)-\frac14+\left(\frac13-\frac16\right)-\frac18+\cdots=\frac12-\frac14+\frac16-\frac18+\cdots
$$

Every term is half of a term of the original series, so the sum is $\frac12\ln2\approx0.347$. The same numbers in another order have another sum.

This cannot happen if the series converges even when all minus signs are removed. Such a series is called *absolutely convergent*. It may be reordered, split and multiplied with another one like a finite sum. All calculations with models such as $1/(1-0.6B)$, where infinite sums are multiplied as if they were ordinary polynomials, rely on this. (Here $B$ is the [backshift operator](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/backward_shift_operator.md).)

It also has a practical meaning. Let $\psi_0,\psi_1,\psi_2,\ldots$ be the weights with which past inputs act on today, and let no input ever be larger than $M$ in size. Then today's value is at most $M(|\psi_0|+|\psi_1|+\cdots)$. If the weights are absolutely summable, a bounded input gives a bounded output.

## How to decide

A few comparisons settle most cases. They look only at the far end of the series, because finitely many terms at the beginning never decide about convergence.

| Idea | Example | Result |
|---|---|---|
| Terms that do not go to zero | $5+7+9+\cdots$ | diverges |
| Smaller than a convergent series | $1/(n^3+2)$ is less than $1/n^3$ | converges |
| Same behaviour as a known series | $(n^2+1)/(n^4+3)$ is about $1/n^2$ | converges |
| Alternating signs, sizes that fall to zero | $(-1)^n/n$ | converges |
| Ratio of neighbouring terms has a limit below 1 | $n!/n^n$, ratio near $1/e\approx0.37$ | converges |
| $n$-th root of the terms has a limit below 1 | $(3/4)^n$, root $3/4$ | converges |

The last two compare the series with a geometric one. If from some point on every term is at most 0.9 times the one before it, the sum is at most that of a geometric series with $r=0.9$. If the ratio approaches 1, the test is silent: that is the case for $1/n$, which diverges, and for $1/n^2$, which converges.

## When the inputs are random

No body takes up exactly 8 mg every day. Let the amount be $8+w_t$ on day $t$, where the $w_t$ are independent, have the mean 0 and the standard deviation $\sigma_w=1$ mg. The amount right after the tablet now follows the rule

$$
x_t=8+0.6\thinspace x_{t-1}+w_t .
$$

This is the simplest model with a memory, the [autoregressive model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) of order one. Unrolled into the past, it is an infinite sum:

$$
x_t=20+w_t+0.6\thinspace w_{t-1}+0.36\thinspace w_{t-2}+\cdots
$$

What does it mean that a sum of random numbers converges? We stop after the term with $0.6^n$ and ask how large the omitted part is on average. The omitted part has the mean 0. Its variance is the sum of the variances of its terms, since the shocks are independent, and a factor in front of a shock enters the variance squared:

$$
E\left[(\text{omitted part})^2\right]=\sigma_w^2\left(0.6^{2(n+1)}+0.6^{2(n+2)}+\cdots\right)=\sigma_w^2\thinspace\frac{0.36^{n+1}}{1-0.36} .
$$

This goes to zero. We say that the sum converges *in mean square*. With all terms the same calculation gives the variance of $x_t$ itself:

$$
\mathrm{Var}(x_t)=\frac{\sigma_w^2}{1-0.6^2}=\frac{1}{0.64}=1.5625,
$$

a standard deviation of 1.25 mg.

![Six simulated curves rise from 8 mg and then move irregularly between about 17 and 23 mg, around a mean of 20 mg](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/series_random.svg)

```python
import numpy as np

rng = np.random.default_rng(1)
x = np.zeros(20_000)  # 20,000 patients
for day in range(40):
    x = 8 + 0.6 * x + rng.normal(0, 1, 20_000)
print(f"mean {x.mean():.2f}, standard deviation {x.std():.2f}")
```

```text
mean 20.00, standard deviation 1.24
```

Two different sums have been at work here. The constant part of the input, 8 mg, is multiplied by the sum of the weights, $1/(1-0.6)=2.5$. The variance is multiplied by the sum of the *squared* weights, $1/(1-0.36)=1.5625$. It is a common mistake to use one in place of the other.

## Two conditions, not one

In general a *linear process* is a weighted sum of all past shocks,

$$
x_t=\mu+\psi_0w_t+\psi_1w_{t-1}+\psi_2w_{t-2}+\cdots,\qquad \mathrm{Var}(x_t)=\sigma_w^2\left(\psi_0^2+\psi_1^2+\cdots\right).
$$

It needs only that the shocks are uncorrelated and that the squares of the weights have a finite sum.

This is weaker than absolute convergence. Take the slow drug again, with the weights $1/(k+1)$. The weights have an infinite sum, so a constant input drives the amount beyond every bound. Their squares have the sum $\pi^2/6\approx1.64$, so purely random inputs, which cancel in part, leave a finite variance of $1.64\sigma_w^2$. In the other direction there is no surprise. If $|\psi_k|$ has a finite sum, the weights are eventually below 1, their squares are smaller still, and the sum of the squares is finite as well.

Series that live between the two conditions really are studied, under the name *long memory*. Their influence of the past fades so slowly that the usual formulas for standard errors fail, although the variance is finite. For the models in the following notes the weights decay geometrically, and both conditions hold or fail together.

## Running the machine backwards

Sometimes one sees the output and wants the shocks. Suppose

$$
x_t=w_t+\theta\thinspace w_{t-1} .
$$

Then $w_t=x_t-\theta w_{t-1}$, and $w_{t-1}=x_{t-1}-\theta w_{t-2}$ can be put in, and so on. After $n$ steps

$$
w_t=x_t-\theta x_{t-1}+\theta^2x_{t-2}-\cdots+(-\theta)^nx_{t-n}+(-\theta)^{n+1}w_{t-n-1} .
$$

This is exact, and the last term is the error we make by leaving it out. Its mean square is $\theta^{2(n+1)}\sigma_w^2$. It goes to zero if $|\theta|<1$, stays the same if $|\theta|=1$ and grows if $|\theta|>1$. So the hidden shocks can be recovered from the past only in the first case. The model is then called [invertible](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/invertibility.md). Once more the geometric series decides.

The same series stands behind exponential smoothing, whose weights $\alpha(1-\alpha)^k$ add up to 1. The course lesson on [moving averages and exponential smoothing](https://github.com/djeada/Statistics-Notes/blob/main/course/08-moving-averages-and-exponential-smoothing/theory.md) uses it.

## Questions

**1.** The doctor wants the level right after the tablet to be 30 mg instead of 20. Which dose is needed? And how can the level of 20 mg be reached on the first day already?

<details>
<summary>Answer</summary>

The limit is the dose divided by 0.4, so $30\cdot0.4=12$ mg are needed. The level of 20 mg is reached at once if the first dose is 20 mg and all others are 8 mg: after a day 12 mg are left, and $12+8=20$. The starting value changes how one arrives, not where.

</details>

**2.** The 8 mg are split into 4 mg in the morning and 4 mg in the evening. Between which values does the amount move in the long run, and how does it compare with one tablet a day?

<details>
<summary>Answer</summary>

After 12 hours the share $\sqrt{0.6}\approx0.775$ is left, because two such steps must give 0.6. The peak is $4/(1-0.775)\approx17.7$ mg, and just before the next tablet the amount is 4 mg lower, 13.7 mg. With one tablet a day it moves between 12 and 20 mg. The level is steadier with the same daily dose.

</details>

**3.** The weights of a filter are $1/\sqrt{k+1}$. Does it work for a constant input? Does it work for uncorrelated random inputs?

<details>
<summary>Answer</summary>

For neither. The weights are larger than those of the harmonic series, so their sum is infinite. Their squares are $1/(k+1)$, exactly the harmonic series, so the variance is infinite too. The weights go to zero, but too slowly for both purposes.

</details>

**4.** How many days of the past are needed to explain 99% of the variance of $x_t$, if 60% of the amount stays from day to day? How many if 99% stays?

<details>
<summary>Answer</summary>

The share of the variance that comes from shocks more than $n-1$ days old is $r^{2n}$. For $r=0.6$ it is $0.36^n$, which is below 1% from $n=5$ on. For $r=0.99$ one needs $0.9801^n<0.01$, and that takes 230 days. The closer the ratio is to 1, the longer a record has to be before one can learn anything about the process.

</details>

**5.** In mathematics $0.999\ldots$ with infinitely many nines equals 1. Why?

<details>
<summary>Answer</summary>

It is the geometric series $0.9\thinspace(1+0.1+0.01+\cdots)=0.9/(1-0.1)=1$. The notation stands for the limit, not for a number that is "still on the way" to 1. In the same sense the infinite sum of the tablets *is* 20 mg, although no patient ever has exactly 20 mg after finitely many days.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/foundations.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/series.ipynb).

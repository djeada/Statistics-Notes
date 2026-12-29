# Uniform Distribution

To check a long bill in your head, you round each of the 100 prices to whole euros before you add them. Every rounding makes an error of at most 50 cents. How wrong can the total be?

In the worst case it is wrong by 50 euros. But for this, all 100 errors would have to be as large as possible and all in the same direction. To say what is *likely*, we need a distribution for a single rounding error. The simplest idea is that the cents of a price are arbitrary, so that no error between $-0.5$ and $0.5$ is favoured over another. This is the *uniform distribution*. We shall see that under this assumption the total is off by about 3 euros, and by more than 6 in only one case out of 27.

The same distribution has a second task that is even more important. Every random number that a computer produces, for whatever distribution, starts as a uniform one.

## Equal lengths, equal probabilities

It is tempting to say that all values between $a$ and $b$ are equally likely. This is true but empty, because every single value has probability 0. What defines the uniform distribution is that *intervals of equal length* inside the range have equal probabilities.

So the density must have the same height everywhere between $a$ and $b$. The area of the rectangle has to be 1, and its width is $b-a$, which fixes the height:

```math
f(x)=\begin{cases}\dfrac{1}{b-a}&\text{for }a\leq x\leq b,\\[1ex]0&\text{otherwise.}\end{cases}
```

We write $X\sim\mathrm{Uniform}(a,b)$. Probabilities are now a matter of measuring lengths. For $a\leq c\leq d\leq b$,

$$
P(c\leq X\leq d)=\frac{d-c}{b-a} .
$$

The rounding error lies between $-0.1$ and $0.1$ with probability $0.2/1=0.2$. In a computer game, a monster appears at a random time between 2 and 4 seconds after the door opens. The probability that it comes within the first half second of this range is $0.5/2=0.25$. The density there is 0.5 per second, and this is not a probability. Only the product of density and time is one.

With $c=a$ and $d=x$ the formula gives the distribution function. It is 0 up to $a$, then rises along the straight line $F(x)=(x-a)/(b-a)$, and is 1 from $b$ on.

![Left: three rectangular densities, from −0.5 to 0.5 with height 1, from 2 to 4 with height 0.5, from 5 to 9 with height 0.25. Right: their distribution functions rise from 0 to 1 with slopes 1, 0.5 and 0.25](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/uniform_distribution_shapes.svg)

The two parameters are simply the ends of the range. Moving both moves the rectangle. Doubling the width halves the height, and the slope of $F$ as well.

SciPy has a trap here. `uniform(2, 4)` is not the distribution from 2 to 4. The second argument is the *width*, so it goes from 2 to 6. The right call is `uniform(loc=2, scale=2)`. NumPy's `rng.uniform(2, 4)` does take the two ends.

## Mean and variance

It is enough to calculate with $U\sim\mathrm{Uniform}(0,1)$, whose density is 1:

$$
E[U]=\int_0^1u\thinspace du=\frac12,\qquad E[U^2]=\int_0^1u^2\thinspace du=\frac13,\qquad\mathrm{Var}(U)=\frac13-\frac14=\frac1{12} .
$$

Every other uniform variable is a stretched and moved copy, $X=a+(b-a)U$. Moving does not change the variance, and stretching by $b-a$ multiplies it by $(b-a)^2$. So

$$
E[X]=\frac{a+b}2,\qquad\mathrm{Var}(X)=\frac{(b-a)^2}{12} .
$$

The mean is the middle, as the symmetry demands. The standard deviation is always $1/\sqrt{12}=0.289$ times the width. For the monster in the game, the mean is 3 seconds, the variance $\frac4{12}=\frac13$ and the standard deviation 0.577 seconds. For the rounding error, the mean is 0, the variance $\frac1{12}$ and the standard deviation 0.289 euros.

(The [moment-generating function](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/statistical_moments.md) is $\frac{e^{tb}-e^{ta}}{t(b-a)}$ for $t\neq0$, and 1 for $t=0$. The kurtosis is 1.8, well below the 3 of the normal distribution, because a uniform variable has no tails at all.)

## The bill

The error of the total is the sum of 100 rounding errors. If these are independent, their variances add up:

$$
\sigma_{\text{total}}=\sqrt{100\cdot\frac1{12}}=2.89\text{ euros} .
$$

By the [central limit theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md) the sum is nearly normal. So with 95% probability the total is wrong by at most $1.96\cdot2.89=5.66$ euros. An error of more than 6 euros is $6/2.89=2.08$ standard deviations away from 0 and has the probability 0.038.

```python
import numpy as np

rng = np.random.default_rng(1)
totals = rng.uniform(-0.5, 0.5, (20_000, 100)).sum(axis=1)
print(f"sd {totals.std():.2f}, more than 6: {np.mean(abs(totals) > 6):.3f}, largest {abs(totals).max():.1f}")
```

```text
sd 2.88, more than 6: 0.037, largest 12.1
```

![Histogram of the total error of 20,000 simulated bills, a narrow bell between about −10 and 10 euros, with the worst cases at −50 and 50 far outside](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/uniform_distribution_bill.svg)

In 20,000 simulated bills the largest error was 12 euros. Positive and negative errors cancel, so the typical error grows only like $\sqrt n$, while the worst case grows like $n$. With 10,000 prices the total would typically be off by 29 euros, while the worst case is 5,000.

## When the cents are not arbitrary

All this depends on the assumption, and shops do not choose prices at random. Suppose that every price ends in .99. Then each one is rounded up by exactly 1 cent. The errors do not cancel, and the total is too large by exactly 1 euro, which is better than expected. Now suppose that every price ends in .49. Each is rounded down by 49 cents, and the total is 49 euros too low. That is nearly the worst case, which had seemed so unlikely.

The calculation was right, but the rounding error was not uniform. The model fits when the rounding is fine compared with the scatter of the values: weights in grams of apples, times read off a clock, lengths of leaves in millimetres. It fails when the values prefer certain digits.

A uniform distribution also needs a real reason for its sharp ends. A clock hand at a random moment has one. So has the wait for a bus that comes every 15 minutes, if we arrive without a timetable (the note on [sampling distributions](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/sampling_distributions.md) estimates the 15 from such waits). Measured quantities like heights or prices rarely have one, even if we know a smallest and a largest value.

## "We know nothing, so it is uniform"

This sentence is heard often, and it does not work. A car drives 100 km. We know only that its speed was somewhere between 50 and 100 km/h. Shall we take the speed as uniform?

Then the probability of a trip of more than 1.5 hours is that of a speed below $100/1.5=66.7$ km/h, which is $16.7/50=\frac13$. But we could describe the same trip by its duration, between 1 and 2 hours. If we know nothing about the speed, we know nothing about the duration either. With a uniform duration the probability is $\frac12$.

![Left: densities of the speed, right: densities of the duration. If the speed is uniform, short durations are favoured; if the duration is uniform, low speeds are favoured](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/uniform_distribution_speed.svg)

Both cannot be uniform. The time is $100/\text{speed}$, a curve and not a straight line, and it squeezes some intervals and stretches others. Only stretching and moving keep a distribution uniform. To call a quantity uniform is therefore a claim, and it can be wrong. [Bertrand's paradox](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/geometric_probability.md) is the most famous example.

## The source of all other random numbers

A program can produce numbers that look uniform between 0 and 1. How does it get from them to waiting times, heights or anything else?

Let $F$ be the distribution function we want, continuous and increasing. Take a uniform number $U$ and look up the value $X$ at which $F$ reaches it, so that $F(X)=U$, or $X=F^{-1}(U)$. The distribution of this $X$ is

$$
P(X\leq x)=P(U\leq F(x))=F(x) .
$$

The first step holds because $F$ is increasing, the second because a uniform number lies below $u$ with probability $u$. So $X$ has exactly the distribution we wanted. This is the *inverse transform method*.

As an example take waiting times with an [exponential distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/exponential_distribution.md) and a mean of 10 minutes. Their distribution function is $F(x)=1-e^{-x/10}$. Set it equal to $u$ and solve:

$$
x=-10\ln(1-u) .
$$

The uniform number 0.5 becomes 6.9 minutes, and 0.9 becomes 23.0 minutes.

![Twenty evenly spaced numbers on the vertical axis are led to the curve F and down to the horizontal axis. There they lie close together at short waiting times, where F is steep, and far apart at long ones](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/uniform_distribution_inverse.svg)

Where $F$ is steep, many uniform numbers land in a short stretch of the horizontal axis. Steep means high density, as it should. If $F$ is a staircase, take the first value at which it reaches $u$. The course lesson on [Monte Carlo simulation](https://github.com/djeada/Statistics-Notes/blob/main/course/20-monte-carlo-simulation/theory.md) builds on this method.

The way also works backwards. If $X$ has the continuous distribution function $F$, then $F(X)$ is uniform. That is why a p-value from a continuous test statistic is uniformly distributed when the [null hypothesis](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/null_hypothesis.md) is true. It also gives a check for forecasts. If somebody publishes a distribution for every day's temperature, insert the real temperatures. If the forecasts are good, the results $F(X)$ are spread evenly between 0 and 1.

The numbers of a computer are not random in the strict sense. A formula calculates each from the state left by the last, and the same starting value, the *seed*, gives the same series again. For simulations this is an advantage, since the results can be repeated. For passwords it is a danger, and there one needs a different kind of generator (in Python the module `secrets`).

## Its relatives

The sum of two independent uniform variables has a triangular density, and the sum of many approaches the bell curve. The largest of $n$ uniform numbers has a [beta distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/beta_distribution.md), and $\mathrm{Uniform}(0,1)$ itself is the beta distribution with both parameters equal to 1. If $U$ is uniform, $-\ln U$ is exponential with rate 1.

The *discrete* uniform distribution gives the same probability to each of $n$ whole numbers in a row. For 1 to $n$, its mean is $(n+1)/2$ and its variance $(n^2-1)/12$, for a die 3.5 and $\frac{35}{12}$. Here the $\frac1{12}$ of the rounding error comes back. Take a number that is uniform from 0.5 to 6.5 and round it. The result is a fair die. The variance before rounding was $\frac{36}{12}$, and the missing $\frac1{12}$ is what the rounding removed.

## Questions

**1.** The monster has not appeared after 2.5 seconds. How likely is it that it comes only after 3.5 seconds? Is it "due" more and more?

<details>
<summary>Answer</summary>

What remains is uniform between 2.5 and 4 seconds. The probability is $0.5/1.5=\frac13$, while it was $0.5/2=\frac14$ at the start. Yes, here it does become more and more due. If nothing has happened by the time $x$, the probability of the next short moment $dx$ is $dx/(4-x)$, and this grows without limit as $x$ approaches 4. The exponential distribution is the opposite case, in which the past does not matter.

</details>

**2.** People give their age in completed years. What does this do to the mean age of a group of 100? Compare it with rounding to the nearest year.

<details>
<summary>Answer</summary>

Completed years are rounded *down*. The error is uniform between $-1$ and 0, with the mean $-0.5$ and the same standard deviation of 0.289. The mean of 100 ages is too low by about half a year, with a scatter of only $0.289/10=0.029$ years. More people reduce the scatter but not the half year. With rounding to the nearest year, the error of the mean is centred at 0. A random error averages out, a systematic one does not.

</details>

**3.** Two bus lines go to the station. Each comes every 10 minutes, and their timetables have nothing to do with each other. You take whichever comes first. How long do you wait on average?

<details>
<summary>Answer</summary>

The two waits are independent and uniform between 0 and 10. You wait longer than $t$ if both do, so $P(W>t)=(1-t/10)^2$. The density is the negative derivative, $\frac15(1-t/10)$, and the mean is $\int_0^{10}\frac t5(1-\frac t{10})\thinspace dt=10-6.67=3.33$ minutes. With one line it is 5. The second line does not halve the wait. The best case, buses that alternate every 5 minutes, would give 2.5.

</details>

**4.** A colleague writes `x = scipy.stats.uniform(2, 4).rvs(1000)` to simulate the monster and finds a mean near 4 instead of 3. What happened, and which other result would have given it away?

<details>
<summary>Answer</summary>

The distribution goes from 2 to $2+4=6$, and its mean is 4. The standard deviation is 1.155 instead of 0.577, and about half of the values are above 4 seconds, which is impossible in the game. Looking at the minimum and the maximum of simulated numbers takes a second and finds most errors of this kind.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/random_variables_and_distributions/uniform_distribution.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/uniform_distribution.ipynb).

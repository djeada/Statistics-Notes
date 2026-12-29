# Gamma Distribution

A small ferry leaves as soon as four cars are on board. You are the first. Cars come at random, on average one every five minutes. (The ferry is made up.) How long will you wait?

Three more cars at five minutes each make 15 minutes on average. But you have an appointment, and you want to know how likely it is that you are still here after 20 minutes. The answer is 24%, and it comes from the *gamma distribution*, which describes the waiting time until several random events have happened. Later we will see that it is also useful for quantities that nobody waits for, such as amounts of rain.

## From counting to waiting

We assume that the cars form a [Poisson process](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/poisson_distribution.md): they come independently of each other, one at a time, with the constant rate $\lambda=0.2$ per minute. Let $T$ be the time at which the third car arrives.

The idea is to translate the question about time into one about counting. "The third car comes later than 20 minutes" is the same as "fewer than three cars come within 20 minutes". The number of cars in 20 minutes has a Poisson distribution with the mean $0.2\cdot20=4$. So

$$
P(T>20)=e^{-4}\left(1+4+\frac{4^2}{2}\right)=13\thinspace e^{-4}=0.238 .
$$

![Left: Poisson probabilities for the number of cars in 20 minutes, the bars for 0, 1 and 2 in red. Right: density of the time until the third car, the area beyond 20 minutes in red. Both red parts are 0.238](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/gamma_distribution_ferry.svg)

The curve on the right is the density of $T$. It follows from the same thought. For the third car to arrive in the short time between $t$ and $t+dt$, two things must happen. Exactly two cars have come before $t$, with the probability $e^{-\lambda t}(\lambda t)^2/2$. And one car comes in the short interval, with the probability $\lambda\thinspace dt$. The two are independent, and the density is the product without $dt$. For the $k$-th event there must be $k-1$ events before:

$$
f(t)=e^{-\lambda t}\frac{(\lambda t)^{k-1}}{(k-1)!}\cdot\lambda=\frac{\lambda^k}{(k-1)!}\thinspace t^{k-1}e^{-\lambda t},\qquad t>0 .
$$

One can read the two factors. The power $t^{k-1}$ keeps the density small at the beginning, because $k-1$ cars must come first. The exponential makes long waits improbable. For $k=1$ the power disappears, and the [exponential distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/exponential_distribution.md) of the wait for a single car remains.

The probability of waiting longer than $t$ is the Poisson sum from above, now for every $t$ and $k$:

$$
P(T>t)=e^{-\lambda t}\sum_{j=0}^{k-1}\frac{(\lambda t)^j}{j!} .
$$

## Mean, variance and a trap in the software

The wait consists of $k$ separate waits, one for each car. In a Poisson process these are independent and exponential, each with the mean $1/\lambda$ and the variance $1/\lambda^2$. Adding them gives

$$
E[T]=\frac k\lambda,\qquad\mathrm{Var}(T)=\frac{k}{\lambda^2} .
$$

For the ferry the mean is $3\cdot5=15$ minutes and the variance $3\cdot25=75$, a standard deviation of 8.7 minutes. The median is 13.4 minutes, less than the mean because of the long right side. In 5% of all cases you wait more than 31 minutes.

A single exponential wait has a standard deviation as large as its mean. For a sum of $k$ waits the ratio is $1/\sqrt k$, here 0.58. Long and short gaps begin to balance each other. The wait for the hundredth car could be predicted to within about 10%.

```python
import numpy as np
from scipy.stats import gamma

wait = gamma(3, scale=1 / 0.2)
print(f"exact      mean {wait.mean():.1f}, P(T > 20) {wait.sf(20):.3f}")
rng = np.random.default_rng(4)
total = rng.exponential(5, size=(200_000, 3)).sum(axis=1)
print(f"simulated  mean {total.mean():.1f}, P(T > 20) {np.mean(total > 20):.3f}")
print(f"wrong      mean {gamma(3, 0.2).mean():.1f}")
```

```text
exact      mean 15.0, P(T > 20) 0.238
simulated  mean 15.0, P(T > 20) 0.239
wrong      mean 3.2
```

The last line shows a mistake that is easy to make. SciPy does not take the rate. It takes the *scale* $1/\lambda$, and this has to be named. The second position in `gamma(3, 0.2)` belongs to a shift of the whole distribution, so what we get is a gamma distribution with rate 1, moved to the right by 0.2. There is no error message. NumPy's `rng.gamma(3, 5)` takes shape and scale. Books are divided too, and some write $\beta$ for the rate and others for the scale. Look at the mean: if it is the shape *divided* by the second parameter, that one is a rate.

## Shapes between the whole numbers

Nothing in the density forces $k$ to be a whole number, except the factorial. The *gamma function* closes this gap. For $\alpha>0$ it is defined as

$$
\Gamma(\alpha)=\int_0^\infty u^{\alpha-1}e^{-u}\thinspace du .
$$

Integration by parts gives $\Gamma(\alpha+1)=\alpha\thinspace\Gamma(\alpha)$. Together with $\Gamma(1)=1$ this means $\Gamma(k)=(k-1)!$ for whole numbers. The function connects the factorials by a smooth curve. For every *shape* $\alpha>0$ and *rate* $\lambda>0$ we can now define $X\sim\mathrm{Gamma}(\alpha,\lambda)$ by the density

$$
f(x)=\frac{\lambda^\alpha}{\Gamma(\alpha)}\thinspace x^{\alpha-1}e^{-\lambda x},\qquad x>0 .
$$

That the total area is 1 follows with the substitution $u=\lambda x$ from the definition of $\Gamma(\alpha)$. Without waiting times we need a new way to the moments, and it is a short one. Multiplying the density by $x^m$ only changes the power from $\alpha-1$ to $\alpha+m-1$, so the integral is again a gamma function:

$$
E[X^m]=\frac{\lambda^\alpha}{\Gamma(\alpha)}\cdot\frac{\Gamma(\alpha+m)}{\lambda^{\alpha+m}}=\frac{\Gamma(\alpha+m)}{\Gamma(\alpha)\thinspace\lambda^m} .
$$

For $m=1$ this is $\alpha/\lambda$, for $m=2$ it is $\alpha(\alpha+1)/\lambda^2$, and the difference $E[X^2]-E[X]^2$ is $\alpha/\lambda^2$. These are the formulas from before with $\alpha$ in place of $k$. In the same way, multiplying by $e^{tx}$ changes only the rate, from $\lambda$ to $\lambda-t$, and gives the moment generating function $E[e^{tX}]=(1-t/\lambda)^{-\alpha}$ for $t<\lambda$.

![Left: densities with rate 1 and the shapes 0.5, 1, 3 and 7. Below 1 the curve is unbounded at zero, at 1 it starts at its maximum, above 1 it has a peak that moves to the right. Right: shape 3 with the rates 0.1, 0.2 and 0.4, the same form stretched](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/gamma_distribution_parameters.svg)

The two parameters have separate tasks. The rate only stretches the axis. Measure the time in hours instead of minutes, and the rate is multiplied by 60 while the shape stays the same. The shape decides how the values scatter in relation to their mean. The ratio of standard deviation to mean is $1/\sqrt\alpha$, whatever the rate is. For $\alpha>1$ the density has a peak at $(\alpha-1)/\lambda$, which is 10 minutes for the ferry. For $\alpha<1$ it grows without limit near zero. That is allowed, since the area stays finite: many tiny values and a few large ones.

This suggests a simple way to fit the distribution to data. Solve the two formulas for the parameters and insert the sample mean and the sample variance: $\hat\alpha=\bar x^2/s^2$ and $\hat\lambda=\bar x/s^2$.

## You have already waited 20 minutes

The wait for one car has no memory. After 20 minutes without a car, the expected further wait is 5 minutes, as at the beginning. Is the ferry the same?

It is not. After 20 minutes the ferry is still there because fewer than three cars have come. The probabilities of 0, 1 and 2 cars are in the ratio $1:4:8$, the three terms in the bracket at the beginning. So with probability $8/13$ only one car is missing, with $4/13$ two, and with $1/13$ all three. The expected further wait is

$$
5\cdot\frac{1\cdot8+2\cdot4+3\cdot1}{13}=5\cdot\frac{19}{13}=7.3\text{ minutes},
$$

about half of the original 15. The past matters, because it says something about how many cars are on board.

The same thought can be written as a rate. The ferry leaves in the next minute only if exactly one car is missing and this car comes. After 20 minutes this has the rate $\frac8{13}\cdot0.2=0.123$ per minute.

![Departures per minute among ferries that are still waiting: zero at the start, 0.123 after 20 minutes, slowly rising toward the rate 0.2 at which single cars arrive](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/gamma_distribution_hazard.svg)

This quantity, the density divided by $P(T>t)$, is called the *hazard rate*. For a gamma distribution with $\alpha>1$ it rises from zero towards $\lambda$. With $\alpha=1$ it is constant, and with $\alpha<1$ it falls towards $\lambda$. So the shape also says how waiting changes the prospects: they improve, stay the same or get worse. But the hazard never exceeds $\lambda$. For the lifetime of a machine that wears out more and more, without a limit, the gamma distribution is therefore a poor model.

## Its relatives

If two independent gamma variables have the same rate, their sum is a gamma variable, and the shapes are added. For whole numbers this is obvious: first wait for three cars, then for two more. If the rates differ, it is not true.

Many other distributions are gamma distributions, or are made from them. The [chi-square distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/chi_square_distribution.md) with $k$ degrees of freedom is $\mathrm{Gamma}(k/2,1/2)$. The [negative binomial distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/negative_binomial_distribution.md) arises when the rate of a Poisson count is itself drawn from a gamma distribution, and also as the counterpart in discrete time, where one waits for the $r$-th success. If $X$ and $Y$ are independent gamma variables with the same rate, the share $X/(X+Y)$ has a [beta distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/beta_distribution.md). And for a large shape the [central limit theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md) applies, since a large shape means a sum of many parts. The skewness $2/\sqrt\alpha$ tells how far the way still is.

## When it is the wrong model

For the ferry the assumptions can be named, and so can their failures. Cars do not come at a constant rate if there is a rush hour, and they do not come one at a time if a traffic light upstream releases them in groups. Then the count in 20 minutes is not a Poisson count, and the time is not a gamma time.

Often the gamma distribution is used without such a story, simply because it has two parameters and lives on the positive numbers. Daily amounts of rain are a common example. There is nothing wrong with that as long as one stays where the data are. The figure compares it with a [log-normal distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/log_normal_distribution.md) of the same mean and standard deviation.

![Left: densities of a gamma and a log-normal distribution with mean 15 and standard deviation 8.7, similar in form. Right: their tails on a logarithmic scale. Up to about 40 they agree, at 60 the log-normal probability is 4 times as large, and beyond that they drift further apart](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/gamma_distribution_tails.svg)

The probability of more than 30 is 0.062 in one case and 0.059 in the other. No moderate sample could tell these two models apart. For more than 60 the log-normal value is 4 times as large, and for more than 90 it is 56 times as large. If you use the gamma distribution to calculate the flood of the century from ten years of data, the choice of the family has made the answer, not the data.

## Questions

**1.** The intervals between floods of a river have the mean 6 years and the variance 18. Which gamma distribution fits? How likely is an interval of at most 6 years? Could the floods form a Poisson process?

<details>
<summary>Answer</summary>

$\alpha=6^2/18=2$ and $\lambda=6/18=1/3$ per year. With $\lambda t=2$ we have $P(X\leq6)=1-e^{-2}(1+2)=0.594$. It is more than one half, because the mean lies above the median. In a Poisson process the intervals between consecutive events would be exponential, with the variance $6^2=36$. A variance of 18 means that floods come more regularly than that. The shape 2 does not mean that somebody waits for a second event. It only describes the scatter, and one would want to know a reason for it.

</details>

**2.** Another ferry needs ten more cars, at the same rate. How long is the wait, and with what probability does it exceed an hour? Compare the exact value with the normal approximation.

<details>
<summary>Answer</summary>

The mean is 50 minutes and the standard deviation $5\sqrt{10}=15.8$. "More than 60 minutes" means at most 9 cars where 12 are expected, and the Poisson sum gives 0.242. The normal curve gives $1-\Phi(10/15.8)=0.264$. With the shape 10 the skewness is still 0.63, and that is visible.

</details>

**3.** You do not know the rate. You have counted 12 cars in 60 minutes. What do you know about $\lambda$?

<details>
<summary>Answer</summary>

The estimate is $12/60=0.2$. For the uncertainty look at the probability of the observation as a function of $\lambda$. It is proportional to $\lambda^{12}e^{-60\lambda}$. If all rates are considered equally plausible beforehand, this is, up to a constant, the density of $\lambda$ after the observation, and it is a gamma density with shape 13 and rate 60. Its mean is 0.217 and its standard deviation $\sqrt{13}/60=0.060$. The gamma distribution appears here not as a waiting time but as the natural description of an unknown rate. The note on [Bayesian statistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/extensions/bayesian_vs_frequentist.md) says more about this way of thinking.

</details>

**4.** The statsmodels package contains the lengths of 62 strikes in American factories. The mean is 42.7 days and the standard deviation 45.9. Fit a gamma distribution. Does a long strike become harder to end?

<details>
<summary>Answer</summary>

$\hat\alpha=(42.7/45.9)^2=0.87$ and $\hat\lambda=42.7/45.9^2=0.020$ per day. (Maximum likelihood gives $\hat\alpha=0.89$.) A shape below 1 means a falling hazard, so strikes that have lasted long would indeed end more slowly. But 0.87 is close to 1. With 62 values the shape can easily be off by 0.15 or more, and the data are just as well described by the exponential distribution, in which nothing changes with time. Even if the hazard really fell, it need not be any single strike that hardens. The easy ones end first, as in the [mixture of applicants](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/geometric_distribution.md).

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/random_variables_and_distributions/gamma_distribution.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/gamma_distribution.ipynb).

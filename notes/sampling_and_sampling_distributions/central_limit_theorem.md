# Central Limit Theorem

A help desk expects 50 calls this morning. A call lasts 6 minutes on average, but the lengths are very uneven. Most calls are over quickly, and now and then one takes half an hour. One person is on duty for six hours, that is 360 minutes. What is the probability that the 50 calls do not fit?

The note on the [standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md) gets us halfway. If the lengths have the mean $\mu=6$ and the standard deviation $\sigma=6$ minutes, the total of 50 independent calls has the mean $50\cdot6=300$ and the standard deviation $6\sqrt{50}=42.4$ minutes. So 360 minutes are 1.41 standard deviations above the mean. But how likely is it to be that far above? This depends on the shape of the distribution of the total, and about the shape we know nothing.

The *central limit theorem* says that we need not know much. A sum of many independent quantities has nearly the same shape whatever the quantities are, the bell of the normal distribution. Under that bell, the probability of being more than 1.41 standard deviations above the mean is 0.079.

## Watching the bell appear

![Exact distributions of the sum of 1, 2, 3 and 10 dice and of the total length of 1, 2, 5 and 50 calls, each with the normal curve of the same mean and spread; the dice match after three, the calls after about fifty](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/central_limit_theorem_sums.svg)

Blue is the exact distribution, orange the normal curve with the same mean and standard deviation.

One die is flat. The sum of two is a triangle, because 7 can be made in six ways and 12 in only one. This is the whole secret of the bell. An extreme sum needs all the dice to agree, while a middling sum can come about in many ways, with high and low rolls that make up for each other. With three dice the curve fits already.

The lengths of the calls in the lower row follow an [exponential distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/exponential_distribution.md), which starts at its highest point and has a long tail to the right. Its standard deviation equals its mean. Here the bell takes longer. The total of five calls still leans to the left with a long right side, and even with 50 calls a trace of this is visible.

## The theorem

Let $X_1,X_2,\ldots$ be independent with the same distribution, with mean $\mu$ and a finite variance $\sigma^2>0$. The sum of the first $n$ has the mean $n\mu$ and the standard deviation $\sigma\sqrt n$. Count how many standard deviations it is away from its mean:

$$
Z_n=\frac{X_1+\cdots+X_n-n\mu}{\sigma\sqrt n}=\frac{\bar X-\mu}{\sigma/\sqrt n} .
$$

The two forms are equal, so everything holds for the mean as well as for the sum. The theorem says that for every number $a$

$$
P(Z_n\leq a)\longrightarrow\Phi(a)=\frac{1}{\sqrt{2\pi}}\int_{-\infty}^a e^{-x^2/2}\thinspace dx\qquad\text{as }n\to\infty .
$$

For our help desk, $z=(360-300)/42.4=1.414$ and $1-\Phi(1.414)=0.079$.

Is that right? For exponential lengths one can check it, because their sum has a known distribution, a [gamma distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/gamma_distribution.md) with shape 50.

```python
import numpy as np
from scipy.stats import gamma, norm

print(f"normal     {norm(300, 6 * np.sqrt(50)).sf(360):.4f}")
print(f"exact      {gamma(50, scale=6).sf(360):.4f}")
calls = np.random.default_rng(1).exponential(6, size=(100_000, 50))
print(f"simulated  {np.mean(calls.sum(axis=1) > 360):.3f}")
```

```text
normal     0.0786
exact      0.0844
simulated  0.085
```

The true answer is 8.4%, the theorem gave 7.9%. For planning a shift this is close enough. And the theorem did not use that the lengths were exponential, only their mean and their standard deviation.

## Why this curve and no other

Standardize the single values, $W_i=(X_i-\mu)/\sigma$, so that each has mean 0 and variance 1. Then $Z_n=(W_1+\cdots+W_n)/\sqrt n$. What does $Z_n$ remember of the original distribution? Look at the averages of its powers.

*The third power* measures lopsidedness. If we multiply out $(W_1+\cdots+W_n)^3$, we get products of three factors. A product in which some $W_i$ stands alone has the average zero, since the $W$ are independent and have mean zero. Only the $n$ terms $W_i^3$ survive. With $\gamma=E[W^3]$, the [skewness](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/statistical_moments.md) of a single value,

$$
E[Z_n^3]=\frac{n\gamma}{n^{3/2}}=\frac{\gamma}{\sqrt n}\longrightarrow0 .
$$

*The fourth power.* Now two kinds of products survive: the $n$ terms $W_i^4$, and products of two pairs, $W_i^2W_j^2$. For each two indices such a product appears in six orders, which makes $6\cdot n(n-1)/2=3n(n-1)$ terms with the average $1\cdot1$. So

$$
E[Z_n^4]=\frac{nE[W^4]+3n(n-1)}{n^2}=3+\frac{E[W^4]-3}{n}\longrightarrow3 .
$$

The pairs win because there are so many of them, and what belongs to the single value, $E[W^4]$, is divided away. The limit 3 only counts in how many ways four things can be put into pairs. In the same way all odd powers go to 0 and the sixth goes to 15. These are the moments of the standard normal distribution, whatever $W$ was. Summing makes a distribution forget everything except its mean and its variance, and those we have fixed by standardizing.

This argument needs all moments to exist. The usual proof does without. It uses the *characteristic function* $\varphi(t)=E[e^{itW}]$, which determines the distribution completely and turns sums of independent variables into products. Near $t=0$ we can expand the exponential function. The mean is 0 and the variance is 1, so

$$
\varphi(t)=1+itE[W]-\frac{t^2}{2}E[W^2]+\cdots=1-\frac{t^2}{2}+\text{terms smaller than }t^2 .
$$

The sum $Z_n$ contains $n$ independent parts $W_i/\sqrt n$. Its characteristic function is the product of $n$ equal factors:

$$
\left[\varphi\left(\frac{t}{\sqrt n}\right)\right]^n=\left[1-\frac{t^2}{2n}+\text{terms smaller than }\frac1n\right]^n\longrightarrow e^{-t^2/2} .
$$

This is the characteristic function of the standard normal distribution. That convergence of these functions implies convergence of the probabilities is a theorem of Lévy, which we take for granted. We needed exactly two things besides independence: a mean and a finite variance.

## How many are enough?

Textbooks often say 30. The formula for the third power tells a better story. The skewness of the standardized sum is $\gamma/\sqrt n$, so what counts is how lopsided the population is. A die is symmetric, $\gamma=0$, and three dice are enough to bring every probability of the form "at most $k$" within 0.01 of the normal value (with the continuity correction explained below). Exponential call lengths have $\gamma=2$:

| Calls | Skewness of the total | $P(Z_n>0)$ | $P(Z_n>1.645)$ | $P(Z_n<-1.645)$ |
| ---: | ---: | ---: | ---: | ---: |
| 5 | 0.89 | 0.440 | 0.067 | 0.011 |
| 20 | 0.45 | 0.470 | 0.061 | 0.034 |
| 50 | 0.28 | 0.481 | 0.057 | 0.041 |
| 100 | 0.20 | 0.487 | 0.055 | 0.044 |
| 400 | 0.10 | 0.493 | 0.053 | 0.047 |
| normal | 0 | 0.5 | 0.05 | 0.05 |

These values are exact. The upper tail is always too heavy and the lower one too light, as one expects from a long tail to the right. Four times as many calls halve the error. From 100 to 400 calls, the deviation in the middle column goes from 0.013 to 0.007.

A more lopsided population needs much more patience. The violet curves belong to one with skewness 6.3, in which nearly all values are tiny and a few are huge (a gamma distribution with shape 0.1).

![Exact probabilities of being more than 1.645 standard deviations above or below the mean, for two skewed populations; both approach 0.05 slowly, the more skewed one much later](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/central_limit_theorem_tails.svg)

With 30 values from this population, a total that lies 1.645 standard deviations *below* the mean or lower has the probability 0.0005. The normal curve gives it 0.05, a hundred times as much. Incomes, insurance claims and file sizes behave like this. For them, look at the skewness or simulate, and do not count to 30.

Rare events are lopsided too. If a machine fails on 1% of all days, the number of failures in 30 days is 0 with probability $0.99^{30}=0.74$. The normal curve with the same mean and variance puts 29% of its area below zero.

There is a general guarantee. The *Berry-Esseen theorem* says that no probability $P(Z_n\leq a)$ is off by more than $0.48\cdot E|W|^3/\sqrt n$. For 50 calls this gives 0.16, while the largest error is really 0.019. The bound is safe but crude. It does confirm that the error falls like $1/\sqrt n$.

One more warning concerns the far tail. An error of 0.0002 is negligible for a probability of 0.05 but not for one of 0.00003. The normal curve gives that value to a total more than four standard deviations above the mean. For 50 calls the true probability is 0.00026, eight times as much. Do not use the theorem for once-in-a-century events.

## Counting successes

The number of heads in 100 tosses is a sum of zeros and ones, so the theorem applies to it. Its mean is 50 and its standard deviation $\sqrt{100\cdot0.5\cdot0.5}=5$. What is the probability of 45 to 55 heads?

From 45 to 55 the normal curve has the area 0.683. The exact [binomial](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/binomial_distribution.md) probability is 0.729. The difference has nothing to do with the theorem. In a bar chart, the bar for 45 heads reaches from 44.5 to 45.5, and by starting at 45 we have cut it in half, and the one for 55 too. With the limits 44.5 and 55.5,

$$
\Phi\left(\frac{55.5-50}{5}\right)-\Phi\left(\frac{44.5-50}{5}\right)=\Phi(1.1)-\Phi(-1.1)=0.729 .
$$

This *continuity correction* is worthwhile whenever a smooth curve replaces a small number of bars. It does not help against skewness.

## When the standard deviation is estimated

In practice $\sigma$ is unknown and one divides by $s/\sqrt n$. Does the theorem survive? By the law of large numbers $s$ approaches $\sigma$, so the ratio $\sigma/s$ approaches 1, and multiplying $Z_n$ by something that goes to 1 does not change its limit (this is *Slutsky's theorem*). For large samples we may therefore use the estimated standard error. For small ones we may not. If the population is normal, the exact answer is [Student's t distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md). If it is skewed, the estimate $s$ goes wrong together with the mean, and [confidence intervals](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md) can miss clearly more often than they promise.

## Where it fails

A lamp stands one metre in front of a long straight wall and turns. At random moments it flashes. Where does the beam hit the wall?

If the angle is uniform between $-90^\circ$ and $90^\circ$, the beam hits at the position $X=\tan(\text{angle})$. Most hits are close to the lamp, but when the beam runs almost parallel to the wall it lands hundreds of metres away. This is the *Cauchy distribution*. We measure many hits and average them to find out where along the wall the lamp stands.

![Running averages: four series of call lengths settle at 6 minutes, four series of lamp positions keep jumping even after thousands of flashes](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/central_limit_theorem_lamp.svg)

The averages on the right never settle. Again and again a single far hit throws the average off, however many hits came before. The proof from above shows what happens. The Cauchy distribution has the characteristic function $e^{-|t|}$. It has a kink at zero, so there is no expansion that starts with $1-t^2/2$. The mean of $n$ hits consists of $n$ parts $X_i/n$, and its characteristic function is

$$
\left[e^{-|t|/n}\right]^n=e^{-|t|} .
$$

That is the function we started with. The mean of a thousand hits has exactly the same distribution as a single hit. For one hit, the probability of being more than 10 metres off is 0.063, and for the mean of a thousand it is also 0.063. The Cauchy distribution has no variance and not even a mean, so there is nothing to converge to. (The *median* of the hits works well here. It ignores how far the far hits are.)

Between the two extremes lie distributions that have a mean but an infinite variance. An example is $P(X>x)=x^{-3/2}$ for $x\geq1$, with the mean 3. Averages of such values do converge to 3 by the law of large numbers, but in the long run their typical error shrinks like $n^{-1/3}$ instead of $n^{-1/2}$, and its shape does not become normal. For ten times the precision one needs about a thousand times the data. The [lesson on heavy tails](https://github.com/djeada/Statistics-Notes/blob/main/course/01-distribution-shapes-and-heavy-tails/theory.md) looks at data of this kind.

Independence matters as well. If all $X_i$ are copies of one value, their mean has the shape of that value for every $n$. There are versions of the theorem for weakly dependent data, such as many time series, in which the variance of the sum includes the covariances. For strongly dependent data there is none.

## What the theorem does not say

It does not say that data become normal when there are many. The histogram of 5,000 call lengths looks like the one-call panel above, only smoother. The bell belongs to the sum or the mean of a whole sample, a value you usually see only once.

It is also not the law of large numbers. That law says that $\bar X$ approaches $\mu$, so the distribution of $\bar X$ shrinks to a point. The central limit theorem puts it under a magnifying glass that enlarges by $\sqrt n$ and describes what one sees there.

And it is about sums. Statistics that behave like averages inherit the bell, among them proportions, medians and regression coefficients. The [largest value](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/sampling_distributions.md) of a sample does not. Quantities that arise by multiplication become normal after taking logarithms, which leads to the [log-normal distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/log_normal_distribution.md).

To try all this on a skewed data set, see [lesson 16 of the applied course](https://github.com/djeada/Statistics-Notes/blob/main/course/16-sampling-distributions-and-the-clt/theory.md).

## Questions

**1.** The heights of a plant species are normally distributed with mean 15 cm and standard deviation 3 cm. What is the probability that the mean of 16 plants lies between 14 and 16 cm? And of 64 plants? For which of the two do you need the central limit theorem?

<details>
<summary>Answer</summary>

For 16 plants the standard error is $3/4=0.75$ cm, the limits lie at $z=\pm1.33$, and the probability is 0.818. For 64 plants the standard error is 0.375 cm, $z=\pm2.67$, and the probability is 0.992. The theorem is needed for neither. Sums of independent normal variables are exactly normal for every $n$, even for two plants. If the distribution of the heights were unknown, the same numbers would be approximations, and the second one the better of the two.

</details>

**2.** Household incomes in a town have the mean 67,000 and the standard deviation 38,000. What is the probability that the mean income of 100 randomly chosen households is above 70,000? And that the income of one randomly chosen household is?

<details>
<summary>Answer</summary>

The standard error of the mean is $38{,}000/\sqrt{100}=3{,}800$. The value 70,000 lies $3{,}000/3{,}800=0.79$ standard errors above the mean, so the probability is about 0.21. The second question cannot be answered from the mean and the standard deviation. Incomes are skewed, and the theorem says nothing about a single value.

</details>

**3.** How long must the shift of the help desk be so that 50 calls fit on 95% of all mornings?

<details>
<summary>Answer</summary>

The normal curve has 95% of its area below 1.645 standard deviations, so $300+1.645\cdot42.4=370$ minutes. The exact gamma distribution gives 373 minutes. As in the table, the upper tail is a little heavier than the normal curve claims, so round up. Both assume that the calls are independent. On a morning when a server is down, the lengths rise together and no such calculation helps.

</details>

**4.** Someone averages the positions of 10,000 flashes of the lamp, gets 0.3 metres, and concludes from $1/\sqrt n=0.01$ that the lamp stands within a few centimetres of that point. What is wrong, and what should be done?

<details>
<summary>Answer</summary>

There is no standard error, because the variance does not exist. The average of 10,000 flashes has the same distribution as one flash. With probability one half it is more than a metre away from the lamp. The median of the 10,000 positions is a good estimate. Its standard error is about $\pi/(2\sqrt n)=0.016$ metres.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/sampling_and_sampling_distributions/central_limit_theorem.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/sampling_and_sampling_distributions/central_limit_theorem.ipynb).

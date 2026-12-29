# Log-Normal Distribution

Somebody offers you an investment. (It is made up, but the effect is real.) Every year a coin is tossed. With heads your money grows by 50%, with tails it shrinks by 40%. On average that is a gain of 5% per year, and after 20 years one euro will have become $1.05^{20}=2.65$ euros on average.

All of this is correct. Nevertheless three out of four savers have lost money after 20 years, and the one in the middle has 35 cents left. How can the average be so good and the typical result so bad?

The gains *multiply*. Sums of many random amounts lead to the symmetric normal distribution. Products of many random factors lead to a lopsided relative of it, the *log-normal distribution*. In it mean and median are different things, and forgetting this difference is expensive.

![Twelve simulated savers over 20 years. On the ordinary scale a few shoot up and most lie near zero. On the logarithmic scale the paths spread evenly around the falling median, while the mean rises](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/log_normal_distribution_paths.svg)

## Products become sums

One good year and one bad year give $1.5\cdot0.6=0.9$. The order does not matter, and 10% are gone. Somebody with ten good and ten bad years, the middle of all savers, has $0.9^{10}=0.35$ euros. To make a profit one needs at least 12 good years of 20, and the [binomial distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/binomial_distribution.md) gives this only the probability 0.25.

The logarithm makes the situation clear, because it turns products into sums. With $F_i$ for the factor of year $i$, the final value is $X=F_1F_2\cdots F_{20}$, and

$$
\ln X=\ln F_1+\ln F_2+\cdots+\ln F_{20} .
$$

A good year adds $\ln1.5=0.405$, a bad one $\ln0.6=-0.511$. The mean of the two is $-0.053$ and the standard deviation 0.458. So on the logarithmic scale every saver takes steps up and down, and the way leads slowly downhill. After 20 years the sum has the mean $20\cdot(-0.053)=-1.05$ and the standard deviation $\sqrt{20}\cdot0.458=2.05$. By the [central limit theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md) it is approximately normal.

![Left: savers by their value after 20 years on a logarithmic axis, a bell around 0.35 euros, with 75 percent of the savers below 1 euro. Right: the same outcomes weighted with their value; the bell now lies around 20 euros, and only 9 percent of the money belongs to the savers who lost](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/log_normal_distribution_result.svg)

This leads to the definition. A positive variable $X$ is log-normal with the parameters $\mu$ and $\sigma$ if its logarithm is [normal](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/normal_distribution.md), $\ln X\sim N(\mu,\sigma^2)$. Note that $\mu$ and $\sigma$ belong to the logarithm. They are *not* the mean and the standard deviation of $X$.

The right side of the picture solves the riddle. It shows not where the savers are but where the money is. The 6% with 14 or more good years own 66% of it. The mean is large because of them, and hardly any saver gets it. Only 13% end above the mean.

## Density and probabilities

Since the logarithm grows with $x$, the events $X\leq x$ and $\ln X\leq\ln x$ are the same. So every probability can be read from the normal distribution:

$$
P(X\leq x)=\Phi\left(\frac{\ln x-\mu}{\sigma}\right),\qquad x>0 .
$$

The density is the derivative. The chain rule brings a factor $1/x$ from the derivative of the logarithm:

$$
f(x)=\frac{1}{x\sigma\sqrt{2\pi}}\exp\left(-\frac{(\ln x-\mu)^2}{2\sigma^2}\right) .
$$

The factor is not a detail. Equal steps on the logarithmic scale are wide where $x$ is large and narrow where it is small. The same probability must be spread over a wider piece of the axis, so the density there is lower. This is what makes the symmetric bell lopsided.

Quantiles are even simpler, because they pass through the transformation unchanged. The value with the probability $q$ below it is $e^{\mu+\sigma z_q}$, where $z_q$ is the normal quantile. In particular, the median is $e^\mu$.

## The mean is not the median

For the mean we need the average of $e^Y$ for a normal variable $Y$ with mean $\mu$ and variance $\sigma^2$:

$$
E[X]=\int_{-\infty}^\infty e^y\cdot\frac{1}{\sigma\sqrt{2\pi}}e^{-(y-\mu)^2/(2\sigma^2)}\thinspace dy .
$$

Collect everything in the exponent and complete the square:

$$
y-\frac{(y-\mu)^2}{2\sigma^2}=\mu+\frac{\sigma^2}{2}-\frac{(y-\mu-\sigma^2)^2}{2\sigma^2} .
$$

The last part is the exponent of another normal density, with the mean $\mu+\sigma^2$. Its area is 1, and what remains is the constant:

$$
E[X]=e^{\mu+\sigma^2/2} .
$$

The mean is larger than the median by the factor $e^{\sigma^2/2}$. The shifted bell with the center $\mu+\sigma^2$ is not just a trick of calculation either. It is the bell on the right side of our picture, the distribution of the money.

The same calculation with $e^{my}$ gives all moments, $E[X^m]=e^{m\mu+m^2\sigma^2/2}$. From $m=2$ follows the variance

$$
\mathrm{Var}(X)=e^{2\mu+2\sigma^2}-e^{2\mu+\sigma^2}=\left(e^{\sigma^2}-1\right)E[X]^2 .
$$

![Three log-normal densities with median 1. For sigma 0.25 the curve is nearly symmetric and the mean lies close to 1. For 0.5 the mean is 1.13, for 1 it is 1.65 and the peak has moved to 0.37](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/log_normal_distribution_shapes.svg)

The parameter $\mu$ only sets the scale, since $e^\mu$ multiplies everything. The shape depends on $\sigma$ alone. For a small $\sigma$ the distribution is nearly normal, and $\sigma$ is the relative scatter. With $\sigma=0.1$ the ratio of standard deviation to mean is $\sqrt{e^{0.01}-1}=0.1003$, so 0.1 means "about 10%". For a large $\sigma$ the three measures of the center move apart. For $\sigma=1$ the peak is at $e^{\mu-\sigma^2}=0.37$, the median at 1 and the mean at 1.65.

## Real incomes

The Python package statsmodels contains the yearly incomes of 235 Belgian working-class households from 1857, known as the Engel data. Their mean is 982 francs, their median 884. As with the savers, most are below average: 65% of the households have less than the mean.

![Left: histogram of 235 incomes with a long right side and one household at 4,958 francs. Right: histogram of their logarithms, close to a normal curve except for a slight lean and the single household far right](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/log_normal_distribution_incomes.svg)

The logarithms look much more normal than the incomes. Their mean is 6.7862 and their standard deviation 0.4400. Now translate back. The model says that the median is $e^{6.7862}=886$ and the mean $e^{6.7862+0.4400^2/2}=886\cdot1.102=976$. Both are close to the observed values. If somebody tells you only the average of the logarithms and you calculate $e^{6.7862}$, you get the median, also called the *geometric mean*, and not the average income.

```python
import numpy as np
from scipy.stats import lognorm
from statsmodels.datasets import engel

income = engel.load_pandas().data["income"]
m, s = np.log(income).mean(), np.log(income).std()
model = lognorm(s, scale=np.exp(m))
print(f"observed  median {income.median():.0f}  mean {income.mean():.0f}")
print(f"model     median {model.median():.0f}  mean {model.mean():.0f}")
for q in (0.05, 0.25, 0.75, 0.95):
    print(f"{q:.0%} below {income.quantile(q):.0f}, model {model.ppf(q):.0f}")
```

```text
observed  median 884  mean 982
model     median 886  mean 976
5% below 452, model 429
25% below 639, model 658
75% below 1164, model 1191
95% below 1939, model 1826
```

Take care with SciPy here. `lognorm` wants $\sigma$ as its first parameter, called `s`, and $e^\mu$ as `scale`. Writing `lognorm(m, s)` gives a different distribution without any warning. NumPy's `rng.lognormal(m, s)` takes $\mu$ and $\sigma$ directly. The simplest way to simulate is the definition itself: draw normal values and apply `np.exp`.

For the scatter, multiply and divide instead of adding and subtracting. One standard deviation of the logarithm is the factor $e^{0.44}=1.55$. So about two thirds of the incomes should lie between $e^{6.7862-0.44}=570$ and $e^{6.7862+0.44}=1{,}375$ francs, and in fact 67% do. "982 plus or minus 519", the mean and the standard deviation, would describe a symmetric distribution that does not exist here. A normal distribution with these values would give 3% of the households a negative income.

## Where it stops being right

*The far tail.* The richest household has 4,958 francs, 3.9 standard deviations above the mean of the logarithms. Among 235 households the model expects 0.01 so rich. In the middle the model fits, at the top it does not. This is common with incomes, sizes of cities and insurance claims. Their upper end often follows a power law, which falls more slowly than any log-normal curve. The course has a [lesson about such tails](https://github.com/djeada/Statistics-Notes/blob/main/course/01-distribution-shapes-and-heavy-tails/theory.md).

*The mean lives in the tail.* For the savers the log-normal formula gives the mean $e^{-1.054+2.049^2/2}=2.84$, although 2.65 is right. After 100 years it gives 186 instead of 132. The central limit theorem describes the middle of the distribution of $\ln X$ well, but the mean of $X$ depends on its upper end, where the approximation is worst. So use the approximation for probabilities and quantiles, and calculate the mean exactly, as $1.05^n$.

The same makes the mean hard to *measure*. Ask a hundred savers and average their results. In 63% of such surveys (100,000 were simulated) the average lies below the true mean, because the few who carry it are not among the hundred.

*Sums.* The product of independent log-normal variables is log-normal. Their sum is not. The income of one household may be log-normal, but the total income of a street is something else, and of a whole country it is close to normal.

*Zeros.* A log-normal variable is always positive. Rain is zero on many days, and $\ln0$ does not exist. Adding 1 to all values before taking logarithms makes the error message disappear, but the result then depends on whether one measures in millimetres or in centimetres. It is better to treat "is there any?" and "how much?" as two questions.

*Without a reason.* Many positive, skewed data sets look log-normal, and as many look like a [gamma distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/gamma_distribution.md). The best argument for the log-normal distribution is that the quantity has grown by many independent factors. The best check is a plot of the logarithms.

One theoretical curiosity should be mentioned. All moments of the log-normal distribution are finite, but they grow so fast that $E[e^{tX}]$ is infinite for every $t>0$. It has no moment generating function, and there are other distributions with exactly the same moments. The [moments](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/statistical_moments.md) do not always determine the distribution.

## Questions

**1.** The price of a share in a month, compared with today, is modelled as log-normal with $\mu=0$ and $\sigma=0.1$. Find the mean and the variance. Which is more probable, a loss of more than 10% or a gain of more than 10%?

<details>
<summary>Answer</summary>

The mean is $e^{0.005}=1.005$ and the variance $(e^{0.01}-1)e^{0.01}=0.0102$. For the loss, $\Phi(\ln0.9/0.1)=\Phi(-1.054)=0.146$. For the gain, $1-\Phi(\ln1.1/0.1)=1-\Phi(0.953)=0.170$. The gain is more probable, although the median is 1. The model is symmetric in factors, not in percentages. The counterpart of a rise by the factor 1.1 is a fall by the factor $1/1.1=0.909$, a loss of 9.1%.

</details>

**2.** You like the investment with the coin, but you put only a part of your money into it every year and keep the rest. Can you do better than the typical saver?

<details>
<summary>Answer</summary>

Yes. With one half invested the factors are 1.25 and 0.8. Their product is exactly 1, so the median no longer falls. With one quarter they are 1.125 and 0.9 with the product 1.0125, and the median grows by 0.6% per year. The mean still grows, by 1.25% per year. For a share $f$ the product $(1+0.5f)(1-0.4f)$ is largest at $f=0.25$. Putting in more raises the mean and lowers what most people get. This way of choosing the stake is known as the Kelly criterion.

</details>

**3.** A regression predicts the logarithm of the price of used machines. For one machine it gives 5.0, and the errors have the standard deviation 0.8. What price do you announce?

<details>
<summary>Answer</summary>

$e^{5.0}=148$ is the predicted *median*. If the errors are normal, half of such machines cost more. The predicted *mean* is $e^{5.0+0.32}=204$. Somebody who buys one machine may be more interested in the median. Somebody who buys a hundred has to pay the sum, and for this the mean counts. With 148 per machine the budget would be more than a quarter too small.

</details>

**4.** Which share of all income goes to the richest tenth, according to the log-normal model? Compare with the 235 households and with the savers.

<details>
<summary>Answer</summary>

The money is distributed like the people, but with the center $\mu+\sigma^2$ instead of $\mu$. On the scale of standard deviations this is a shift by $\sigma$. The richest tenth starts at $z=1.282$, so its share is $1-\Phi(1.282-\sigma)$. For $\sigma=0.44$ this gives 20%. The observed share is 22%, a little more because of the heavy tail. For the savers with $\sigma=2.05$ it gives 78%. Only $\sigma$ matters. In a log-normal world the scatter of the logarithms *is* the inequality.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/random_variables_and_distributions/log_normal_distribution.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/log_normal_distribution.ipynb).

# Probability Distributions Quiz

Notes: [Introduction to Distributions](../notes/random_variables_and_distributions/introduction_to_distributions.md), [Statistical Moments](../notes/random_variables_and_distributions/statistical_moments.md), [Binomial](../notes/random_variables_and_distributions/discrete/binomial_distribution.md), [Poisson](../notes/random_variables_and_distributions/discrete/poisson_distribution.md), [Geometric](../notes/random_variables_and_distributions/discrete/geometric_distribution.md), [Negative Binomial](../notes/random_variables_and_distributions/discrete/negative_binomial_distribution.md), [Uniform](../notes/random_variables_and_distributions/continuous/uniform_distribution.md), [Normal](../notes/random_variables_and_distributions/continuous/normal_distribution.md), [Exponential](../notes/random_variables_and_distributions/continuous/exponential_distribution.md), [Gamma](../notes/random_variables_and_distributions/continuous/gamma_distribution.md), [Log-Normal](../notes/random_variables_and_distributions/continuous/log_normal_distribution.md), [Beta](../notes/random_variables_and_distributions/continuous/beta_distribution.md), [Normal Curve and Z-Scores](../notes/random_variables_and_distributions/normal_curve_and_z_score.md), [Central Limit Theorem](../notes/sampling_and_sampling_distributions/central_limit_theorem.md)

Questions about the common discrete and continuous distributions: which one belongs to which situation, what its parameters mean, and where it stops being right. As in the notes, a geometric variable counts the trials up to the first success, a negative binomial one the failures before the r-th success, and gamma and exponential variables have a rate $\lambda$.

#### Q. $X$ is uniform between 0 and 0.5, so its density on this interval is 2. What does the number 2 mean?

* [x] A short interval has twice its length as probability, for example 0.2 for length 0.1
* [ ] Something is wrong, because no probability is larger than 1
* [ ] Every single value in the interval has probability 2%
* [ ] The value 0.25 in the middle is twice as probable as the ends 0 and 0.5

> **Explanation:** A density is probability per unit of length and may exceed 1. Only the area is a probability: $2 \cdot 0.1 = 0.2$ for a piece of length 0.1, and $2 \cdot 0.5 = 1$ for the whole interval. Every single value has probability 0.

#### Q. For a measured quantity $X$ the distribution function has the values $F(20) = 0.6$ and $F(30) = 0.9$. What is $P(20 < X \le 30)$?

* [ ] 0.1
* [x] 0.3
* [ ] 0.54
* [ ] 0.9

> **Explanation:** $F(x) = P(X \le x)$ collects everything up to $x$, so the part between the two points is $0.9 - 0.6 = 0.3$. The value 0.1 is $P(X > 30)$.

#### Q. $X$ counts emails per hour, and $F$ is its distribution function. Which expression is the probability of **at least 3** emails?

* [ ] $1 - F(3)$
* [ ] $F(3)$
* [ ] $1 - F(4)$
* [x] $1 - F(2)$

> **Explanation:** "At least 3" is the opposite of "at most 2". The expression $1 - F(3)$ belongs to "more than 3" and leaves out $P(X = 3)$. For a continuous variable the difference would not matter, but for a count it does.

#### Q. An event has probability 0.2. The variable $X$ is 1 if it happens and 0 if not. What are the **mean and the variance** of $X$?

* [x] Mean 0.20, variance 0.16
* [ ] Mean 0.20, variance 0.20
* [ ] Mean 0.50, variance 0.25
* [ ] Mean 0.20, variance 0.04

> **Explanation:** The mean is $1 \cdot 0.2 + 0 \cdot 0.8 = 0.2$. Since $X^2 = X$, the variance is $0.2 - 0.2^2 = 0.2 \cdot 0.8 = 0.16$. Sums of such variables give the binomial distribution, and this is where $np$ and $np(1-p)$ come from.

#### Q. If $X \sim \text{Binomial}(10, 0.3)$, what are its **mean and variance**?

* [ ] Mean 3, variance 3
* [ ] Mean 3, variance 0.21
* [ ] Mean 0.3, variance 2.1
* [x] Mean 3, variance 2.1

> **Explanation:** For a binomial, $E[X] = np = 10 \times 0.3 = 3$ and $\text{Var}(X) = np(1-p) = 10 \times 0.3 \times 0.7 = 2.1$. A Poisson count with mean 3 would have variance 3.

#### Q. A boat has 10 seats, and 12 tickets are sold. Each passenger comes with probability 0.9, independently of the others. What is the probability that **too many** come?

* [ ] 0.282
* [ ] 0.377
* [x] 0.659
* [ ] 0.900

> **Explanation:** Too many means 11 or 12: $12 \cdot 0.9^{11} \cdot 0.1 + 0.9^{12} = 0.377 + 0.282 = 0.659$. The mean number of passengers is $12 \cdot 0.9 = 10.8$, so more than 10 is the usual case.

#### Q. In which situation is the count **not** well described by a binomial distribution?

* [x] The number of rainy days among the next 30 days
* [ ] The number of sixes in 60 throws of a die
* [ ] The number of defective screws in a random sample of 50 from a huge production
* [ ] The number of supporters among 500 people drawn at random from a large country

> **Explanation:** Weather comes in spells: a rainy day makes the next one more likely to be rainy. The trials are not independent, and the count varies more than $np(1-p)$ says. In the two samples the population is so large that drawing without replacement makes no visible difference.

#### Q. A form has a mistake with probability 0.001, independently of the others. For 2,000 forms you want the probability of **no mistake at all**. Which distribution is a good approximation?

* [ ] Normal with mean 2 and variance 2
* [ ] Exponential with mean 2
* [ ] Geometric with $p = 0.001$
* [x] Poisson with mean 2

> **Explanation:** Many trials with a small probability each are close to a Poisson distribution with the same mean $2{,}000 \cdot 0.001 = 2$. It gives $e^{-2} = 0.1353$, and the exact value $0.999^{2000}$ is 0.1352. A normal curve is symmetric around 2 and gives 8% to negative counts.

#### Q. Calls reach a help desk independently of each other at a constant rate of 4 per hour. Which distributions describe the **number of calls in one hour** and the **time until the next call**?

* [ ] Binomial and geometric
* [x] Poisson and exponential
* [ ] Exponential and Poisson
* [ ] Poisson and normal

> **Explanation:** The number is a count without a fixed upper limit, Poisson with $\lambda = 4$. The time until the next call is exponential with rate 4 per hour, so its mean is 15 minutes. "No call in the next $t$ hours" and "the wait is longer than $t$" are the same event, with probability $e^{-4t}$.

#### Q. A help desk receives 4 calls per hour on average (Poisson). What is the probability of **no call in the next 30 minutes**?

* [ ] 0.018
* [ ] 0.050
* [x] 0.135
* [ ] 0.500

> **Explanation:** The parameter belongs to the interval, and for half an hour it is $\lambda = 2$. So $P(X = 0) = e^{-2} = 0.135$. The value $0.018 = e^{-4}$ is the probability of a whole hour without a call.

#### Q. A shop counts its customers per hour for a year. The mean is 12 and the variance is 31. What does this say about a **Poisson model**?

* [ ] It fits, because both numbers are positive and of similar size
* [ ] It fits as soon as more hours have been counted
* [x] It is too narrow, probably because the rate differs between the hours
* [ ] It is too wide, probably because customers avoid each other

> **Explanation:** A Poisson count has a variance equal to its mean. Here the variance is 2.6 times as large (overdispersion), and more data will not change that. If each hour has a rate of its own, the variance of the rates is added to the mean. If the rates follow a gamma distribution, the counts are negative binomial.

#### Q. Each trial succeeds independently with probability 0.2. What is the probability that the **first success occurs on the third trial**?

* [ ] 0.008
* [x] 0.128
* [ ] 0.488
* [ ] 0.200

> **Explanation:** The first two trials must fail and the third succeed: $P(X = 3) = (1-p)^2 p = 0.8^2 \times 0.2 = 0.128$. The value 0.488 is the probability of a success within three trials.

#### Q. One ticket in 100 wins, independently of all others. You buy **100 tickets**. What is the probability of at least one win?

* [ ] 1%
* [ ] 50%
* [x] 63%
* [ ] 100%

> **Explanation:** All tickets lose with probability $0.99^{100} = 0.366$, so at least one wins with probability 0.634. On average there is one win among 100 tickets, but some buyers get several and 37% get none. To be 95% sure of a win you need 299 tickets.

#### Q. Each person agrees to an interview with probability 0.25, independently of the others. You need **two** interviews. How many refusals and how many conversations do you expect?

* [x] 6 refusals, 8 conversations
* [ ] 2 refusals, 4 conversations
* [ ] 4 refusals, 6 conversations
* [ ] 8 refusals, 10 conversations

> **Explanation:** The refusals before the second success are negative binomial with mean $r(1-p)/p = 2 \cdot 0.75/0.25 = 6$. The conversations include the two successes, so their mean is $r/p = 8$. Books and programs differ in which of the two they call negative binomial, and the mean tells you which one you have.

#### Q. Your wait is exponential with mean 10 minutes, and you have already waited 20. What is the probability that you must wait **more than 5 further minutes**?

* [ ] 0.082
* [ ] 0.393
* [ ] 0.500
* [x] 0.607

> **Explanation:** An exponential wait has no memory, so the 20 minutes do not matter: $e^{-5/10} = 0.607$. The value $0.082 = e^{-25/10}$ answers another question, namely how likely a wait of more than 25 minutes is at the start.

#### Q. What share of all waits with an exponential distribution lasts **longer than the mean**?

* [ ] 32%
* [x] 37%
* [ ] 50%
* [ ] 63%

> **Explanation:** $P(X > 1/\lambda) = e^{-1} = 0.368$, whatever the rate is. The many short waits are balanced by a few long ones, so the mean lies above the median, which is $\ln 2 = 0.693$ of the mean.

#### Q. A room has three lamps with independent exponential lifetimes, each with mean 6 years. After how many years does the **first of them** fail, on average?

* [x] 2
* [ ] 3
* [ ] 6
* [ ] 18

> **Explanation:** The rates add up: $3 \cdot \frac{1}{6} = \frac{1}{2}$ failure per year, so the first failure comes after 2 years on average. Owners of many reliable machines are often busy with repairs for this reason.

#### Q. A waiting time has a **gamma distribution** with shape 3 and rate 0.5 per minute. What is its mean?

* [ ] 1.5 minutes
* [ ] 3.5 minutes
* [x] 6 minutes
* [ ] 12 minutes

> **Explanation:** Think of three waits in a row with a mean of $1/0.5 = 2$ minutes each: $\alpha/\lambda = 3/0.5 = 6$. If the second parameter were a scale, as in SciPy, the mean would be the product 1.5. The variance is $\alpha/\lambda^2 = 12$.

#### Q. Exam scores are normally distributed with mean 70 and standard deviation 10. Approximately what fraction of students score **above 90**?

* [ ] About 5%
* [ ] About 16%
* [ ] About 0.15%
* [x] About 2.3%

> **Explanation:** $z = (90 - 70)/10 = 2$ and $P(Z > 2) \approx 0.0228$. About 5% lie more than two standard deviations away on both sides together, so only half of that is in the upper tail.

#### Q. A container is filled by two independent machines. The first amount is normal with standard deviation 3 kg, the second normal with standard deviation 4 kg. What is the standard deviation of the **total**?

* [ ] 3.5 kg
* [x] 5 kg
* [ ] 7 kg
* [ ] 25 kg

> **Explanation:** The variances add up, $9 + 16 = 25$, and the standard deviation is $\sqrt{25} = 5$. It would be 7 only if both machines always erred in the same direction and in the same proportion. The total is again normal.

#### Q. You know the mean and the standard deviation of a distribution, but **nothing about its shape**. What can you say about the share of values within two standard deviations of the mean?

* [ ] It is about 95%
* [ ] It is at least 95%
* [x] It is at least 75%
* [ ] It is at least 50%, but no better bound exists

> **Explanation:** Chebyshev's inequality says that at most $1/k^2$ of the values lie $k$ or more standard deviations away, here $1/4$. The 95% belong to the normal distribution. For many other shapes they are roughly right, but nothing guarantees them.

#### Q. A normal model for daily returns says that a loss of five standard deviations happens on one day in 3.5 million. In ten years of data there were **three** such days. What is the most reasonable conclusion?

* [ ] Three extremely rare events happened by chance
* [x] The real distribution has heavier tails than the normal one
* [ ] The standard deviation was estimated from too few days
* [ ] The returns are normal, but their mean is slightly negative

> **Explanation:** Ten years have about 2,500 trading days, so the model expects 0.0007 such losses. When a model calls an event practically impossible and it happens three times, the model is wrong. A distribution with heavy tails can look the same up to two standard deviations and produce far more extreme days.

#### Q. The logarithms of the incomes in a town are normal with mean 10 and standard deviation 0.6. What is $e^{10} \approx 22{,}026$?

* [x] The median income
* [ ] The mean income
* [ ] The most frequent income
* [ ] The mean income without the outliers

> **Explanation:** The logarithm keeps the order, so half of the incomes lie below $e^{10}$. The mean is larger by the factor $e^{0.6^2/2} = 1.197$, about 26,370, because the long right tail pulls it up. The peak of the density lies lower, at $e^{10 - 0.36}$.

#### Q. Which quantity is a natural candidate for a **log-normal** distribution?

* [ ] The total of 50 independent rounding errors
* [ ] The number of goals in a football match
* [ ] The share of defective parts in a batch
* [x] The final value after 30 years of random growth

> **Explanation:** The logarithm of a product of many independent factors is a sum and so nearly normal by the central limit theorem. The rounding errors are added, so their total is itself nearly normal and can be negative. Goals are counts, and a share cannot exceed 1.

#### Q. All germination rates between 0 and 1 seem equally plausible to you. Then **8 of 10** seeds germinate. Which distribution now describes the unknown rate?

* [ ] Binomial(10, 0.8)
* [ ] Beta(8, 2), with mean 0.80
* [x] Beta(9, 3), with mean 0.75
* [ ] Normal, with mean 0.80

> **Explanation:** The flat start is Beta(1, 1), and each success adds 1 to the first parameter, each failure 1 to the second. The mean is $9/12 = 0.75$, a little closer to the middle than the observed share 0.80. The binomial distribution describes counts of seeds, not the rate.

#### Q. Incomes in a country are strongly skewed to the right. You draw larger and larger random samples. What becomes approximately **normal**?

* [ ] The histogram of the incomes in the sample
* [x] The distribution of the sample mean over many such samples
* [ ] The distribution of the incomes in the country
* [ ] The distribution of the largest income in the sample

> **Explanation:** By the central limit theorem the mean of $n$ independent values with a finite variance $\sigma^2$ is approximately $N(\mu, \sigma^2/n)$. The histogram of a large sample looks more and more like the population, so it stays skewed.

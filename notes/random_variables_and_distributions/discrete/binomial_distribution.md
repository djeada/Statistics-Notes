# Binomial Distribution

A minibus to the airport has 8 seats. The company knows from experience that one in five passengers with a ticket does not turn up, so it sells 10 tickets. On average 8 people come, which sounds perfect. But how often do 9 or 10 people stand in front of 8 seats? (The bus is made up, the practice is not.)

An average cannot answer this. We need the probability of every possible number of passengers. If each of the ten decides independently and with the same probability, these probabilities form the *binomial distribution*, and the answer will be 38%. That is far more often than the company would like. The note derives the distribution, shows how to approximate it for a large bus, and then asks what happens when the passengers do not decide independently.

## Counting the ways

Start with only four tickets. Every passenger comes with probability $p=0.8$ and stays away with probability $0.2$. Write down who comes, for example "yes, yes, no, yes". By independence the probabilities are multiplied, so this particular story has the probability $0.8\cdot0.8\cdot0.2\cdot0.8=0.8^3\cdot0.2=0.1024$. The order of the factors does not matter. Every story in which three people come has the same probability.

How many such stories are there? The one who stays away can be any of the four, so there are four. They exclude each other, and their probabilities add up to $4\cdot0.1024=0.4096$.

![All 16 possible stories with four tickets, sorted by the number of passengers who come: 1, 4, 6, 4 and 1 of them. On the right, the number of stories times the probability of each gives the bars 0.0016, 0.0256, 0.1536, 0.4096 and 0.4096](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/binomial_distribution_ways.svg)

Nothing changes with $n$ tickets instead of four. A story with $k$ passengers who come and $n-k$ who do not has the probability $p^k(1-p)^{n-k}$. The number of these stories is the number of ways to choose the $k$ people out of $n$, the binomial coefficient $\binom nk=\frac{n!}{k!(n-k)!}$. Hence

$$
P(X=k)=\binom nk p^k(1-p)^{n-k},\qquad k=0,1,\ldots,n .
$$

We write $X\sim\mathrm{Binomial}(n,p)$. The trials are traditionally called successes and failures, but "success" is only a name for the thing we count. A defective screw is a success if we count defective screws. That the probabilities add up to 1 is the binomial theorem, because their sum is $(p+(1-p))^n$. This is where the distribution has its name from.

Now the bus:

$$
P(X=9)=\binom{10}{9}\cdot0.8^9\cdot0.2=10\cdot0.02684=0.268,\qquad P(X=10)=0.8^{10}=0.107 .
$$

Together that is 0.376. On more than one trip in three somebody with a valid ticket is left behind.

![Left: probabilities of 0 to 10 passengers with ten tickets, the bars for 9 and 10 in red with a total of 0.376. Right: probability of too many passengers in a coach with 100 seats against the tickets sold; 106 tickets are the last number below 5%](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/binomial_distribution_bus.svg)

A few lines confirm it. The simulation follows the story literally. Every row is a bus, and every number in it is a passenger who comes if the number is below 0.8.

```python
import numpy as np
from scipy.stats import binom

print(f"exact      {binom(10, 0.8).sf(8):.4f}")
rng = np.random.default_rng(3)
comes = rng.random((100_000, 10)) < 0.8
print(f"simulated  {np.mean(comes.sum(axis=1) > 8):.3f}")
```

```text
exact      0.3758
simulated  0.376
```

In SciPy, `binom` has the same parameters as here. `pmf(k)` is $P(X=k)$, `cdf(k)` is $P(X\leq k)$, and `sf(k)` is $P(X>k)$. The last two differ from "fewer than $k$" and "at least $k$" by one bar, and with few trials one bar is a lot. "At least 9" is `sf(8)`. Between two whole numbers nothing is added, so `cdf(8.7)` is the same as `cdf(8)`. If you only need random counts, `rng.binomial(10, 0.8, size=...)` skips the single passengers.

## Mean and variance

One could calculate the mean from the formula, with a sum over $k$. It is easier to go back to the passengers. Let $I_j$ be 1 if passenger $j$ comes and 0 if not. Then

$$
X=I_1+I_2+\cdots+I_n .
$$

The mean of $I_j$ is $1\cdot p+0\cdot(1-p)=p$. Its square is the same variable, since $0^2=0$ and $1^2=1$, so its [variance](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/statistical_moments.md) is $E[I_j^2]-p^2=p-p^2=p(1-p)$. Adding $n$ of them gives

$$
E[X]=np,\qquad \mathrm{Var}(X)=np(1-p) .
$$

For the bus these are 8 passengers and $10\cdot0.8\cdot0.2=1.6$, a standard deviation of 1.26 passengers. The two formulas do not rest on the same ground. Means can always be added, whether the passengers know each other or not. Variances can be added only because the passengers are independent. We will need this difference later.

The most probable value is close to the mean but need not be equal to it. The ratio of neighbouring probabilities is

$$
\frac{P(X=k)}{P(X=k-1)}=\frac{n-k+1}{k}\cdot\frac{p}{1-p},
$$

and it is larger than 1 exactly as long as $k<(n+1)p$. So the bars rise up to the last whole number below $(n+1)p$ and then fall. For ten tickets $(n+1)p=8.8$, and the highest bar stands at 8. For four tickets $(n+1)p=4$ is a whole number, and this is why the last two bars in the first picture are equally high.

All further moments are contained in the moment generating function. A single passenger contributes $E[e^{tI}]=1-p+pe^t$, and independent factors multiply:

$$
E[e^{tX}]=(1-p+pe^t)^n .
$$

Two facts can be read from it. The [skewness](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/statistical_moments.md) is $(1-2p)/\sqrt{np(1-p)}$. And the sum of a $\mathrm{Binomial}(m,p)$ and an independent $\mathrm{Binomial}(n,p)$ variable is $\mathrm{Binomial}(m+n,p)$, because the powers add. In terms of buses that is obvious: two buses are simply one longer list of passengers.

## What n and p do

![Left: distributions for 20 trials with p equal to 0.05, 0.5 and 0.8; the first is lopsided, the second symmetric. Right: distribution of the share of successes for p equal to 0.8, wide for 10 trials and very narrow for 1,000](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/binomial_distribution_parameters.svg)

The probability $p$ moves the distribution. In the middle, at $p=0.5$, it is symmetric and as wide as possible. Near 0 or 1 it is squeezed against the wall and becomes narrow and lopsided.

The number of trials $n$ has two effects that are easily confused. The *count* becomes more uncertain, with the standard deviation $\sqrt{np(1-p)}$. The *share* $X/n$ becomes more certain, since dividing by $n$ leaves the [standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md) $\sqrt{p(1-p)/n}$. With 1,000 tickets instead of 10 the count varies ten times as much and the share one tenth as much.

That is why a large vehicle can be overbooked more safely. Suppose that at most one trip in twenty may be overfull. Then the minibus cannot sell a single additional ticket, because with 9 tickets all nine passengers come with probability $0.8^9=0.13$. A coach has 100 seats, and its passengers are even more reliable, 90% of them come. The right side of the picture with the buses shows that the company can still sell 106 tickets. The probability of too many passengers is then 0.040. With 107 tickets it would be 0.081.

## Two approximations and how good they are

Sums with 106 terms are no work for a computer. But approximations show what the distribution looks like, and they are the basis of many tests and intervals.

*The normal distribution.* $X$ is a sum of $n$ independent terms, so by the [central limit theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md) it is approximately normal with the mean $np$ and the variance $np(1-p)$. A whole number $k$ corresponds to the interval from $k-0.5$ to $k+0.5$, so $P(X\leq k)$ is approximated by $\Phi\left(\frac{k+0.5-np}{\sqrt{np(1-p)}}\right)$. The additional half is the *continuity correction*.

*The Poisson distribution.* If $p$ is small, the binomial distribution is close to the [Poisson distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/poisson_distribution.md) with the same mean $np$. That note shows where this comes from. If $p$ is close to 1, count the failures instead.

Try both on the coach. With 106 tickets the coach is overfull if at most 5 people stay away, and the number of absent people is $\mathrm{Binomial}(106,0.1)$ with the mean 10.6 and the standard deviation 3.09. The exact probability is 0.040. The normal curve gives $\Phi((5.5-10.6)/3.09)=0.049$ and the Poisson distribution gives 0.048. Both have the right size, and both are a fifth to a quarter too high. For the question "is it below 5%?" that was nearly too much.

How large can the error be in general? The table shows the largest error of $P(X\leq k)$ over all $k$, calculated exactly.

| $n$ | $p$ | $np$ | Normal | Normal, no correction | Poisson |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 0.5 | 10 | 0.001 | 0.088 | 0.089 |
| 20 | 0.1 | 2 | 0.037 | 0.177 | 0.014 |
| 100 | 0.5 | 50 | 0.0003 | 0.040 | 0.085 |
| 100 | 0.1 | 10 | 0.017 | 0.083 | 0.014 |
| 100 | 0.01 | 1 | 0.058 | 0.236 | 0.002 |
| 1,000 | 0.1 | 100 | 0.006 | 0.027 | 0.013 |
| 1,000 | 0.01 | 10 | 0.020 | 0.083 | 0.001 |

![Largest error of the two approximations for 100 trials against p on logarithmic axes. The normal error falls and the Poisson error rises with p, and they cross near p equal to 0.11](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/binomial_distribution_approximations.svg)

The two approximations fail for different reasons. The normal curve is symmetric, and its error comes from the skewness that it cannot follow. A good estimate of the error is the skewness divided by 15. For $n=100$ and $p=0.1$ the skewness is $0.8/3=0.27$, and $0.27/15=0.018$. This works as long as $np$ is not below 1 or so. The error becomes smaller when $n$ grows.

The Poisson error does not. It is about $p/7$, whether there are a hundred trials or a thousand. The Poisson distribution has the variance $np$, which is too large by the factor $1/(1-p)$, and more trials do not repair this.

A common rule allows the normal approximation if $np$ and $n(1-p)$ are both at least 5. At the limit of this rule the error can be about 0.03. If that is good enough, use the rule. For a tail probability near 0.05 it is not, and the exact calculation costs nothing.

## When the counts are not binomial

The derivation used four things: a fixed number of trials, two outcomes, the same probability every time, and independence. The first two are easy to check. The others are assumptions about the world, and they usually fail a little. What does it cost? Here are four minibuses, each with ten tickets and eight expected passengers.

![Four distributions with mean 8. Independent passengers: variance 1.6. Five reliable and five unreliable ones: 1.375 and nearly the same shape. Five couples: 3.2, only even numbers. Good and bad days: 3.625, wide and lopsided](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/binomial_distribution_broken.svg)

*Different passengers.* Five business travellers come with probability 0.95 and five holidaymakers with 0.65, all independently. The variance is

$$
5\cdot0.95\cdot0.05+5\cdot0.65\cdot0.35=1.375 .
$$

That is *less* than 1.6. In general, unequal but fixed probabilities reduce the variance by $\sum(p_j-\bar p)^2$, here $10\cdot0.15^2=0.225$. The picture hardly changes. Treating these passengers as equal is a harmless mistake.

*Couples.* The ten tickets belong to five couples, and partners come together or not at all. Each single passenger still comes with probability 0.8, and the mean is still 8. But the number of couples is $\mathrm{Binomial}(5,0.8)$, and twice this number has the variance $4\cdot5\cdot0.16=3.2$. It has doubled. An overfull bus is slightly less likely, $0.8^5=0.33$, but then two people are left behind. In the coach things are worse. With 53 couples instead of 106 single passengers the risk is 0.090 instead of 0.040.

*Good and bad days.* On half of all days everybody comes with probability 0.95, on the other half, when the motorway is blocked, with 0.65. Over the year each passenger comes with probability 0.8, as before. Within one day the passengers are even independent. But the day is the same for all ten of them, and that ties their fates together. The variance of $p$ between the days is $0.15^2=0.0225$, and this is also the covariance between any two passengers. There are $10\cdot9=90$ ordered pairs, so

$$
\mathrm{Var}(X)=1.6+90\cdot0.0225=3.625 .
$$

The bus is now overfull every second time. Look at the second and the fourth case together. They use the same two numbers, 0.95 and 0.65. If they belong to the passengers, the variance falls by a little. If they belong to the day, it more than doubles, and with $n$ passengers the additional part grows like $n^2$.

A variance that is larger than $np(1-p)$ is called *overdispersion*. It is the usual way in which binomial models fail: pupils of the same class, animals of the same litter, screws of the same batch, or web requests of the same day share something. The remedy is to let $p$ itself vary, often with a [beta distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/beta_distribution.md). The [last lesson of the course](https://github.com/djeada/Statistics-Notes/blob/main/course/30-capstone-statistical-monitoring-dashboard/theory.md) meets the problem in the daily error rate of a server. You cannot find it by looking at a single bus. You need many of them, to compare the variance of the counts with $np(1-p)$.

There is a more ordinary source of trouble. Who told the company that $p=0.8$? If this is the share among 100 old bookings, its estimated standard error is $\sqrt{0.8\cdot0.2/100}=0.04$. With $p=0.76$ the bus is overfull with probability 0.27, with $p=0.84$ it is 0.51. An uncertain $p$ often matters more than any approximation. The note on [confidence intervals](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md) shows how to express it.

## Its relatives

The binomial distribution fixes the number of trials and counts the successes. One can also fix the successes and count the trials. The waiting time for the first success has a [geometric distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/geometric_distribution.md), and the number of failures before the $r$-th success has a [negative binomial](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/negative_binomial_distribution.md) one. If there is no fixed number of trials at all, as with calls per hour, the Poisson distribution takes over. With $n=1$ the binomial distribution is called the *Bernoulli distribution*.

Drawing without replacement leads to the *hypergeometric distribution*. If a sample of $n$ is taken from $N$ objects, every draw changes what is left. The mean is still $np$, but the variance shrinks by the factor $(N-n)/(N-1)$. For 1,000 people out of a million this is 0.999, and nobody cares. For 10 out of 20 it is 0.53.

## Questions

**1.** In a large company 90% of the employees follow the security rules. An audit picks ten of them. Find the probability that exactly 7, at least 8, and fewer than 5 follow the rules, and say how to ask SciPy for each.

<details>
<summary>Answer</summary>

$P(X=7)=120\cdot0.9^7\cdot0.1^3=0.0574$, from `binom(10, 0.9).pmf(7)`. $P(X\geq8)=0.930$, from `sf(7)`, because "at least 8" is "more than 7". $P(X<5)=0.00015$, from `cdf(4)`. If the last one happened, one would doubt the 90% rather than believe in such bad luck. And if the company were small, the hypergeometric distribution would be the right one.

</details>

**2.** For the minibus, the most probable single story is that all ten passengers come. Why is 8 still the most probable number?

<details>
<summary>Answer</summary>

The story "all ten come" has the probability $0.8^{10}=0.107$. A particular story with eight passengers has only $0.8^8\cdot0.2^2=0.0067$. But there are 45 of them, and $45\cdot0.0067=0.302$. The distribution is a compromise between the probability of a story and the number of stories.

</details>

**3.** You draw 5 cards from a deck of 52 and count the red ones. How large is the error if you use the binomial distribution for the probability of exactly two?

<details>
<summary>Answer</summary>

Binomial: $\binom52/2^5=10/32=0.3125$. Correct is the hypergeometric value $\binom{26}{2}\binom{26}{3}/\binom{52}{5}=0.3251$. After a red card the next is red with probability $25/51$ only. The draws balance each other a little, so balanced hands like 2 to 3 are somewhat more probable than the binomial distribution says.

</details>

**4.** A bus company runs two minibuses with ten tickets each. For one line $p=0.8$, for the other $p=0.6$. Is the total number of passengers binomial with $n=20$ and $p=0.7$?

<details>
<summary>Answer</summary>

No. The mean $8+6=14$ agrees with $20\cdot0.7$, but the variance is $1.6+2.4=4.0$, while $20\cdot0.7\cdot0.3=4.2$. It is the harmless case from above, unequal but fixed probabilities. The missing 0.2 is $20\cdot0.1^2$. Binomial variables add up to a binomial one only if they have the same $p$.

</details>

**5.** One player hits 8 of 10 penalties, another 80 of 100. Could they both be ordinary players with $p=0.6$ who were lucky?

<details>
<summary>Answer</summary>

The first one easily. A player with $p=0.6$ hits 8 or more of 10 with probability 0.17. For 80 or more of 100 the probability is about 0.00002. The mean is 60 and the standard deviation 4.9, so 80 lies four standard deviations above. The share is the same in both cases, but with 100 trials the share is much less free to wander. (If the second player was picked because he was the best of many thousands, the small number loses some of its force.)

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/random_variables_and_distributions/binomial_distribution.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/binomial_distribution.ipynb).

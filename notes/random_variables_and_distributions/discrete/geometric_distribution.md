# Geometric Distribution

In Ludo a piece may leave its base only when its owner throws a six. Take the strictest rule, one throw per turn. How many turns must you wait?

"Six, on average" is the obvious answer, and it is right. But it describes hardly anyone's game. The most probable turn for the first six is the very first one. Half of the players have started by the fourth turn. And one player in nine is still sitting there after twelve turns, convinced that the die hates him. The distribution behind these three facts is the *geometric distribution*. It describes waiting for the first success in a series of equal, independent attempts. This note also shows why the unlucky player gains nothing by having waited so long.

## The probability of each turn

For the first six to come in turn 3, two throws must fail and the third must succeed:

$$
P(X=3)=\frac56\cdot\frac56\cdot\frac16=\frac{25}{216}=0.116 .
$$

In general let every attempt succeed with probability $p$, independently of the others, and let $X$ be the number of attempts *up to and including* the first success. Then $k-1$ attempts fail and the $k$-th succeeds:

$$
P(X=k)=(1-p)^{k-1}p,\qquad k=1,2,3,\ldots
$$

We write $X\sim\mathrm{Geometric}(p)$. The [binomial distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/binomial_distribution.md) had a coefficient in front that counted the possible orders. Here there is none, because only one order is possible. All failures come first.

![Probabilities of the first six in turns 1 to 24, each bar five sixths of the one before. Turn 1 is the most probable, half of the players have started by turn 4, the mean is 6, and the bars beyond turn 12 add up to 0.112](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/geometric_distribution_waits.svg)

Each bar is $5/6$ of the one before. Such a sequence is called geometric, and this is where the name comes from.

It is easier to say how likely it is to wait *longer* than $k$ turns. That happens exactly if the first $k$ throws all fail:

$$
P(X>k)=(1-p)^k,\qquad P(X\leq k)=1-(1-p)^k .
$$

So $P(X>12)=(5/6)^{12}=0.112$, the one player in nine. After three turns $1-(5/6)^3=0.42$ of the players have started, after four turns 0.52, and therefore 4 is the median. After six turns it is 0.67. This last number surprises many people, who feel that six throws "should" contain a six. Letting $k\to\infty$, $(1-p)^k\to0$. An endless wait has probability zero, but there is no turn by which the six must have come.

How many turns do you need to be 95% sure of a six? Solve $(5/6)^k\leq0.05$. The logarithm gives $k\geq\ln0.05/\ln(5/6)=16.4$, so 17 turns. For a small $p$ there is a handy rule. Since $\ln0.05\approx-3$ and $\ln(1-p)\approx-p$, one needs about $3/p$ attempts, three times the mean.

## Mean and variance

The mean can be found without calculating a sum over $k\cdot P(X=k)$. Count the turns you play. You always play turn 1. You play turn $k+1$ only if the first $k$ throws have failed, which has the probability $(1-p)^k$. The expected number of turns is the sum of these probabilities, a geometric series:

$$
E[X]=1+(1-p)+(1-p)^2+\cdots=\frac{1}{1-(1-p)}=\frac1p .
$$

There is a second way, and it is worth knowing because it also gives the variance. Play one turn. With probability $p$ you are done. With probability $q=1-p$ you stand where you stood before, one turn older, and the whole wait begins again. In a formula, $X$ is 1 or $1+X'$, where $X'$ is a new wait with the same distribution as $X$. For the mean this says $E[X]=1+qE[X]$, and the solution is $1/p$ again. For the square it says

$$
E[X^2]=p\cdot1+q\cdot E[(1+X')^2]=1+2qE[X]+qE[X^2] .
$$

Insert $E[X]=1/p$, bring $qE[X^2]$ to the left side, and divide by $1-q=p$. The result is $E[X^2]=(1+q)/p^2$, and subtracting $1/p^2$ leaves

$$
\mathrm{Var}(X)=\frac{1-p}{p^2} .
$$

For the die the variance is $\frac56\cdot36=30$ and the standard deviation 5.5 turns. It is almost as large as the mean, and for every small $p$ this is so. "Usually six turns, give or take one" would be a completely wrong picture. Waits of one turn and of fifteen turns both belong to an ordinary evening.

For the sake of completeness, the moment generating function is another geometric series, $E[e^{tX}]=pe^t/(1-(1-p)e^t)$. It converges only if $(1-p)e^t<1$, that is for $t<-\ln(1-p)$.

## The die has no memory

You have failed ten times. Is a six due now?

The probability of ten failures was $(5/6)^{10}=0.16$, so this is nothing extraordinary. What about the rest of the wait? The probability of waiting more than $k$ further turns is

$$
P(X>10+k\mid X>10)=\frac{(1-p)^{10+k}}{(1-p)^{10}}=(1-p)^k .
$$

The ten failures have cancelled. The remaining wait has the same distribution as the wait of someone who sits down now.

![Left: the geometric distribution with the bars after turn 10 marked in blue. Right: the same bars after dividing by their sum. They start at 0.167 in turn 11 and look exactly like the full distribution at the start](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/geometric_distribution_memory.svg)

This property is called *memorylessness*. The expected number of further turns is 6 after ten failures, after a hundred, and at the start. The belief that a six is "due" is the *gambler's fallacy*. The opposite belief, that the player is "having a bad day" and should stop, is just as wrong for a fair die.

No other distribution on $1,2,3,\ldots$ has this property. To see it, write $S(k)=P(X>k)$. Memorylessness says $S(m+k)=S(m)S(k)$ for all $m$ and $k$. Take one step at a time, and $S(k)=S(1)S(k-1)=\cdots=S(1)^k$. With $p=1-S(1)$ this is the geometric distribution. So "past failures do not matter" and "the wait is geometric" are the same statement.

## What p does

Since $P(X>k)$ is a power, its logarithm is a straight line in $k$.

![Probability of waiting longer than k on a logarithmic scale for p equal to 1/2, 1/6 and 1/20: three straight lines of points, the flatter the smaller p, which cross the 5 percent level at 5, 17 and 59](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/geometric_distribution_tails.svg)

The only parameter sets the slope, and with it everything else:

| $p$ | Mean | Standard deviation | Median | 95% sure after |
| ---: | ---: | ---: | ---: | ---: |
| 1/2 | 2 | 1.4 | 1 | 5 |
| 1/6 | 6 | 5.5 | 4 | 17 |
| 1/20 | 20 | 19.5 | 14 | 59 |
| 1/100 | 100 | 99.5 | 69 | 299 |

For small $p$ the shape no longer changes, only the scale. The median is about 0.69 times the mean and the 95% point three times the mean. The straight line is also a good check for data. Plot the share of cases that are still waiting on a logarithmic scale. If the points bend, the wait is not geometric.

## Two conventions and a simulation

Some books and programs count only the *failures* before the first success, $Y=X-1$. Then the values start at 0, the mean is $(1-p)/p$, which is 5 for the die, and the variance is the same. Always check which number is meant. `scipy.stats.geom` and NumPy's `rng.geometric` count the attempts, as we do here. The function `dgeom` in R counts the failures.

One can simulate a wait by throwing until a six comes. But the formula for $P(X>k)$ allows a direct route. Take a random number $U$, uniform between 0 and 1, and ask how many factors $5/6$ are needed to get down to it. That is $k=\lceil\ln U/\ln(5/6)\rceil$, rounded up. This number is larger than $k$ exactly if $U<(5/6)^k$, and this has the probability $(5/6)^k$, as required.

```python
import numpy as np
from scipy.stats import geom

rng = np.random.default_rng(5)
u = 1 - rng.random(1_000_000)  # never exactly 0
x = np.ceil(np.log(u) / np.log(5 / 6))
print(f"simulated  mean {x.mean():.2f}  P(X > 12) {np.mean(x > 12):.3f}")
print(f"exact      mean {geom(1 / 6).mean():.2f}  P(X > 12) {geom(1 / 6).sf(12):.3f}")
```

```text
simulated  mean 6.01  P(X > 12) 0.112
exact      mean 6.00  P(X > 12) 0.112
```

Without rounding up, $\ln U/\ln(1-p)$ would have an [exponential distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/exponential_distribution.md) with the rate $\lambda=-\ln(1-p)$. This is the continuous relative of the geometric distribution, the memoryless wait on a clock instead of in turns. If an attempt is made every second and each succeeds with a tiny probability, the two can no longer be told apart.

Waiting for the second, third or $r$-th six means adding independent geometric waits. This leads to the [negative binomial distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/negative_binomial_distribution.md).

## When the wait is not geometric

A die does not learn. People do, and machines wear out. If the probability of success rises or falls with every attempt, the wait is not geometric, and nobody will be surprised.

A second reason is easier to overlook. Suppose that a large group of people apply for jobs. (The numbers are invented.) Half of them have good papers and succeed with probability 0.30 in every application. The other half succeed with 0.05. For each person the wait is exactly geometric. What do we see if we look at the group?

At the first application $(0.30+0.05)/2=0.175$ succeed, or 17.5%. After five failures, $0.7^5=0.168$ of the strong applicants and $0.95^5=0.774$ of the weak ones are left. The strong ones now make up only $0.168/(0.168+0.774)=0.18$ of those still searching, and of the next applications just $0.18\cdot0.30+0.82\cdot0.05=0.095$ succeed. The rate has almost halved, from 17.5% to 9.5%, and after ten failures it is 6.1%.

![Share that succeeds in the next attempt against the number of failures so far: constant at 17.5 percent for a geometric wait, rising if everybody learns, and falling toward 5 percent for the mixture of two kinds of applicants](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/geometric_distribution_rate.svg)

From the outside it looks as if long unemployment makes people unemployable. Perhaps it does, but in this example it does not. Nobody's chances have changed. The group has changed, because the strong ones leave first. A falling success rate alone cannot tell the two explanations apart. The same trap waits whenever the success of patients, customers or loans is followed over time.

The remaining assumption is independence. If a data packet is lost because the line is down, the next one is probably lost too. Then failures come in long blocks, and long waits are far more common than $(1-p)^k$ says.

## Questions

**1.** In a country every couple has children until the first girl arrives, and then stops. Boys and girls are equally likely. Do more girls or more boys grow up there?

<details>
<summary>Answer</summary>

Equally many. The number of children $X$ is geometric with $p=1/2$. It has the mean 2 and the variance 2, and three children (boy, boy, girl) have the probability $1/8$. Every family has exactly one girl and on average $2-1=1$ boy. No stopping rule can change the share among all births, because each birth is a fair coin. But the *average of the shares per family* is not one half. Half of the families have only a girl, a share of 100%. The average of $1/X$ is $\sum\frac1k\left(\frac12\right)^k=\ln2=0.69$. An average of shares and the share of a total are two different things.

</details>

**2.** You have ten keys, and one of them fits. You try them in the dark. How long does it take if you put each wrong key aside? And if you drop it back into the bag?

<details>
<summary>Answer</summary>

If the wrong keys are put aside, the right key is equally likely to be in any of the ten positions. The mean is 5.5, and ten attempts are always enough. This is not a geometric distribution, since the chance rises with every failure. If the keys go back into the bag, every attempt succeeds with probability 0.1. The mean is 10, and after ten attempts the door is still closed with probability $0.9^{10}=0.35$.

</details>

**3.** How many throws does it take on average until each of the six numbers has appeared at least once?

<details>
<summary>Answer</summary>

The first throw always brings a new number. After that five of six numbers are new, so the wait for the second number is geometric with $p=5/6$ and mean $6/5$. Then come $6/4$, $6/3$, $6/2$ and, for the last missing number, 6 throws. The sum is $6\left(1+\frac12+\frac13+\frac14+\frac15+\frac16\right)=14.7$. The last number alone takes 6 of the 14.7 throws, as every collector of picture cards knows.

</details>

**4.** Four players needed 3, 1, 9 and 5 turns for their first six. A fifth gave up after 12 turns without one. Estimate $p$ from these data.

<details>
<summary>Answer</summary>

There were $3+1+9+5+12=30$ throws and 4 sixes, so the estimate is $4/30=0.13$. Leaving out the fifth player gives $4/18=0.22$, which is systematically too high, because it is just the long waits that are missing. An unfinished wait is called *censored*. It does not say when the success would have come, but it does say that 12 throws have failed, and this must be counted.

</details>

**5.** Two players throw in turn, and the first six wins. How large is the advantage of the one who starts?

<details>
<summary>Answer</summary>

The first player wins in throw 1, 3, 5 and so on: $p+q^2p+q^4p+\cdots=\frac{p}{1-q^2}=\frac{1/6}{1-25/36}=\frac{6}{11}=0.545$. A shorter way: the second player is in the situation of the first one, but only if the first throw fails. With $w$ for the chance of the starter, $1-w=\frac56w$, and $w=6/11$.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/random_variables_and_distributions/geometric_distribution.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/geometric_distribution.ipynb).

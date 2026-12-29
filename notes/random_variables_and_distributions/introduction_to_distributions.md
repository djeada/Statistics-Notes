# Introduction to Distributions

In the board game Ludo you may not move until you have thrown a six. How many throws will that take?

There are at least three good answers. The most likely number is 1, since no other number has a larger probability. A little more than half of all players have their six within 4 throws. And the average over many games is 6 throws. All three are correct, and each hides something. None of them says, for example, that about one player in six is still waiting after 10 throws.

The complete answer is a list of all possible numbers together with their probabilities. Such a list is called a *distribution*. This note shows how to work with one, what has to change when a quantity is measured instead of counted, and how a mean and a variance are calculated from it.

## A number that depends on chance

A *random variable* gives a number to every outcome of a random experiment. In Ludo an outcome is a series of throws like 2, 5, 5, 6, and the random variable $X$, the number of throws, turns this series into 4. The capital $X$ is the quantity before the dice have fallen. A small $x$ stands for a value it may take, so $P(X=x)$ is the probability that the uncertain $X$ turns out to be the particular number $x$.

Which number belongs to an outcome is our decision. From a card drawn from a deck we can make 1, 2, 3 or 4 for the suit, or 1 to 13 for the rank, or 1 for red and 0 for black. All three are random variables, but one cannot calculate with all of them in the same way. If somebody numbers the suits in another order, their mean changes, although the cards are the same. The mean of the red-or-black variable does have a meaning. A variable that is 1 if an event happens and 0 otherwise is an *indicator*, and its mean is the probability of the event, here $\frac12$.

## Counting: the probability function

To need exactly $k$ throws, a player must fail $k-1$ times and then succeed. The throws are independent, so the probabilities multiply:

$$
P(X=k)=\left(\frac56\right)^{k-1}\cdot\frac16,\qquad k=1,2,3,\ldots
$$

| throws | 1 | 2 | 3 | 4 | 5 | 6 | more than 6 |
|---|--:|--:|--:|--:|--:|--:|--:|
| probability | 0.1667 | 0.1389 | 0.1157 | 0.0965 | 0.0804 | 0.0670 | 0.3349 |

The function $p(x)=P(X=x)$ is the *probability function* of $X$ (also called probability mass function). Any function will do for this purpose if its values are never negative and add up to 1. Here there are infinitely many values, and the geometric series confirms the sum: $\frac16\bigl(1+\frac56+(\frac56)^2+\cdots\bigr)=\frac16\cdot\frac1{1-5/6}=1$.

![Bars that fall from 0.167 for one throw to 0.005 for twenty, with the most likely value 1, the median 4 and the mean 6 marked. The shares of 200 simulated games scatter around the bars](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/introduction_to_distributions_ludo.svg)

The probability of an event is the sum of the bars that belong to it, but there is often a shorter way. "More than 3 throws" means that the first three failed, which has probability $(5/6)^3$. The small words matter:

| event | in symbols | probability |
|---|---|--:|
| at most 3 throws | $X\leq3$ | $1-(5/6)^3=0.4213$ |
| fewer than 3 | $X<3$ | $1-(5/6)^2=0.3056$ |
| more than 3 | $X>3$ | $(5/6)^3=0.5787$ |
| at least 3 | $X\geq3$ | $(5/6)^2=0.6944$ |
| 3 or 4 | $X=3$ or $X=4$ | $0.1157+0.0965=0.2122$ |

"At most" and "fewer than" differ by exactly $P(X=3)$. For a counted quantity, one must always ask whether the end of the range belongs to the event.

## Measuring: why the list breaks down

Now somebody throws a dart at a round board with closed eyes. Suppose that every part of the board is equally likely to be hit, and that we count only darts that hit it. Let $R$ be the distance of the dart from the centre, where the radius of the board is 1. What is the probability that $R$ is exactly 0.65?

It is zero. The distance could be 0.65 or 0.6500001 or any of infinitely many numbers around them, and the points with a distance of exactly 0.65 form a circle, a line without area. The same is true for every other distance. A list of the probabilities of single values would contain only zeros, so for a measured quantity it is useless.

What still works is to ask for "at most". The dart is at most $r$ away if it lands in the inner disk with radius $r$, and this disk is a share $\pi r^2/\pi$ of the board:

$$
P(R\leq r)=r^2,\qquad 0\leq r\leq1 .
$$

From this we get every interval by subtraction. The probability of a distance between 0.6 and 0.7 is $0.49-0.36=0.13$. Now let the interval shrink around 0.65:

| interval | probability | probability divided by length |
|---|--:|--:|
| 0.6 to 0.7 | 0.13 | 1.3 |
| 0.64 to 0.66 | 0.026 | 1.3 |
| 0.649 to 0.651 | 0.0026 | 1.3 |

The probability goes to zero, but the ratio of probability and length does not. That ratio is the *density* at 0.65. As a limit of difference quotients, it is the derivative of the function above:

$$
f(r)=\frac{d}{dr}r^2=2r,\qquad f(0.65)=1.3 .
$$

![Top row: probabilities of distance intervals of length 0.2, 0.1 and 0.02, which become smaller and smaller. Bottom row: the same probabilities divided by the length, which settle on the line 2r](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/introduction_to_distributions_zoom.svg)

To get back from the density to a probability, multiply by the length of a short interval, or add up many short intervals, which is an integral:

$$
P(a\leq R\leq b)=\int_a^bf(r)\thinspace dr .
$$

A density must not be negative, and its total area must be 1.

![Left: 600 simulated darts spread evenly over a round board, with the ring between 0.6 and 0.7 coloured. Right: the histogram of their distances rises along the line 2r, and the area above 0.6 to 0.7 is 0.13](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/introduction_to_distributions_dart.svg)

The picture explains why the density rises. Every spot on the board is equally likely, but the distances are not. A thin ring far out is longer than one near the centre, and so it catches more darts. Before saying "at random" one has to say what is random. The note on [geometric probability](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/geometric_probability.md) goes deeper into this.

## A density is not a probability

The value 1.3 alone shows it, because no probability is larger than 1. A density may be as large as it likes, provided that it is large only over a short stretch.

The units show it too. On a board with a radius of 20 cm, the distance 0.65 is 13 cm, and the density there is 0.065 per centimetre. In metres it is 6.5 per metre. The darts and all their probabilities are the same, only the unit of length has changed.

Think of the population density of a city. "4,000 people per square kilometre" does not mean that 4,000 people live there. We first have to know how large the area is. A density of 1.3 at 0.65 answers no question about probability until somebody names an interval. If the interval is short, say 0.01 long, the answer is about $1.3\cdot0.01=0.013$.

Densities can be compared, though. $f(0.8)$ is twice $f(0.4)$, so a dart is twice as likely to land near 0.8 as near 0.4, for equally short intervals. And since single points have probability 0, there is no difference between $R\leq0.7$ and $R<0.7$. The care about endpoints that Ludo demanded is unnecessary here.

## One function for all cases

Counting needed one description and measuring another. The question "at most?" worked in both. The function

$$
F(x)=P(X\leq x)
$$

is the *distribution function* of $X$ (or cumulative distribution function, CDF). Every random variable has one, and it contains the whole distribution.

![Three distribution functions. For Ludo a staircase whose step at 4 has the height 0.0965, for the dart a smooth curve with slope 1.3 at 0.65, for a traffic light a jump to 0.4 at zero followed by a straight rise to 1 at 45 seconds](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/introduction_to_distributions_cdf.svg)

It never falls, and it climbs from 0 to 1. For a counted quantity it is a staircase, and the height of each step is the probability of that value. For a measured one it is a smooth curve, and its *slope* is the density.

The third panel shows that nature need not keep to these two types. A traffic light is red for 45 of every 75 seconds. Whoever arrives at a random moment finds it green with probability 0.4 and does not wait at all. Otherwise all waiting times up to 45 seconds are equally likely:

$$
F(w)=0.4+0.6\cdot\frac w{45},\qquad 0\leq w\leq45 .
$$

This distribution is *mixed*, with a jump at zero and a density above it. The amount of rain on a day is of the same kind: on many days it is exactly zero, and otherwise it can be any positive amount.

In all three cases

$$
P(a<X\leq b)=F(b)-F(a) .
$$

The value $a$ itself is not included, since $F(a)$ has taken it away. If it should be, add $P(X=a)$, the jump at $a$.

One can also read $F$ backwards and ask below which value a given share of the probability lies. For the dart, $r^2=0.5$ gives $r=0.707$. This is the *median*. A staircase may jump over the value 0.5, and then one takes the first value where $F$ reaches it. For Ludo $F(3)=0.42$ and $F(4)=0.52$, so the median is 4. Reading $F$ backwards is also the way in which a computer makes random numbers of every kind, as shown in the note on the [uniform distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/uniform_distribution.md).

## The expected value

Imagine a very large number of games. In a share $p(1)$ of them one throw was enough, in a share $p(2)$ it took two, and so on. The average number of throws is then the sum of all numbers, each weighted with its share. This is the *expected value* or *mean* of $X$:

$$
\mu=E[X]=\sum_xx\cdot p(x) .
$$

That the average of real games does approach it is the [law of large numbers](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md). The word "expected" is unfortunate. For a single throw of a die, $E=\frac16(1+2+3+4+5+6)=3.5$, and nobody expects to see 3.5. It is the point at which the bars of the probability function would balance.

For Ludo the sum has infinitely many terms, but there is a shortcut. Call the mean $m$. The first throw is always needed. In five cases out of six it fails, and then the player is exactly where he was at the start and needs another $m$ throws on average. So

$$
m=1+\frac56m,\qquad\text{which gives}\qquad m=6 .
$$

For a measured quantity, the share of values near $r$ is $f(r)\thinspace dr$, and the sum becomes an integral. The mean distance of the darts is

$$
E[R]=\int_0^1r\cdot2r\thinspace dr=\frac23 .
$$

We often need the mean not of $X$ but of something calculated from it. For that we weight the results with the same probabilities, $E[g(X)]=\sum g(x)p(x)$, or $\int g(x)f(x)\thinspace dx$. For the square of the distance,

$$
E[R^2]=\int_0^1r^2\cdot2r\thinspace dr=\frac12 .
$$

This is not the square of $\frac23$, which is $\frac49$. In general the mean of a function is not the function of the mean. The exceptions are the straight lines, $E[aX+b]=aE[X]+b$. Sums are harmless as well: $E[X+Y]=E[X]+E[Y]$ holds for any two variables that have a mean, even if they depend on each other.

## The variance

The mean says where the distribution lies, but not how wide it is. For this one takes the average squared distance from the mean, the *variance*

$$
\sigma^2=\mathrm{Var}(X)=E\bigl[(X-\mu)^2\bigr] .
$$

Its square root $\sigma$, the *standard deviation*, has the same unit as $X$. Multiply out, and use that $\mu$ is a fixed number:

$$
E[X^2-2\mu X+\mu^2]=E[X^2]-2\mu\cdot\mu+\mu^2=E[X^2]-\mu^2 .
$$

So the variance is exactly the gap that we have just seen between $E[R^2]$ and $E[R]^2$. For the darts it is $\frac12-\frac49=\frac1{18}$, and $\sigma=0.236$. On the 20 cm board the mean distance is 13.3 cm and the standard deviation 4.7 cm. For Ludo the variance is 30 and $\sigma$ is about 5.5, nearly as large as the mean (the note on the [geometric distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/geometric_distribution.md) derives it).

Adding a constant moves the distribution and leaves its width alone, while a factor $a$ stretches all distances. Hence $\mathrm{Var}(aX+b)=a^2\thinspace\mathrm{Var}(X)$. Variances of a sum may simply be added if the variables are independent. Otherwise their [covariance](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/covariance.md) comes in.

A simulation checks everything at once. The distance of a dart is the square root of a random number between 0 and 1, because this is $F$ read backwards.

```python
import numpy as np

rng = np.random.default_rng(6)
throws = rng.geometric(1 / 6, 100_000)
dart = np.sqrt(rng.random(100_000))
for name, x in (("throws", throws), ("distance", dart)):
    print(f"{name:9} median {np.median(x):.3f}  mean {x.mean():.3f}  variance {x.var():.3f}")
```

```text
throws    median 4.000  mean 6.013  variance 29.898
distance  median 0.707  mean 0.666  variance 0.056
```

## A model and its limits

A distribution describes what *can* happen, and data show what did happen. The blue dots in the first figure are the shares in 200 simulated games. They miss the bars, although the simulated die is perfectly fair. So a deviation does not prove that a model is wrong. How large it may be before one should worry is a question for a [test](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data.md).

We did not find our distributions by looking at the shape of data. Each followed from a story: independent throws with a constant probability, an even spread over a board. The distributions with names in the following notes also belong to stories. The [binomial distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/binomial_distribution.md) counts successes in a fixed number of trials, the [exponential distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/exponential_distribution.md) describes the wait for an event that is never "due", the [normal distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/normal_distribution.md) what happens when many small influences add up. When you choose one, check the story first and the picture second. A dart player who aims does not spread his darts evenly, and then $f(r)=2r$ is wrong, however well we integrate.

Two things a distribution of one variable cannot do. It says nothing about how two quantities go together, for which one needs a [joint distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/joint_distributions.md). And it need not have a mean. Question 5 shows one that has none.

## Questions

**1.** The display of an electronic dart board shows the distance rounded to two decimals. How likely is it that a blind throw shows 0.65? Does this contradict $P(R=0.65)=0$?

<details>
<summary>Answer</summary>

The display shows 0.65 for all distances from 0.645 to 0.655, so the probability is $0.655^2-0.645^2=0.013$. There is no contradiction. A rounded number stands for an interval, and all measured numbers are rounded. The density tells us the probability of a rounded value: about $f(0.65)$ times the width of the rounding, $1.3\cdot0.01$.

</details>

**2.** A better player aims at the centre, and the density of her distance is $f(r)=2(1-r)$ for $0\leq r\leq1$. Compare her with the blind player: how likely is a dart within 0.1 of the centre, and what is the mean distance?

<details>
<summary>Answer</summary>

Her distribution function is $F(r)=\int_0^r2(1-t)\thinspace dt=2r-r^2$, so $F(0.1)=0.19$. The blind player has $0.1^2=0.01$. Her mean is $\int_0^1r\cdot2(1-r)\thinspace dr=1-\frac23=\frac13$, half that of the blind player. Her density is largest at $r=0$, but hitting the exact centre still has probability 0.

</details>

**3.** In a made-up town the number of pets $N$ of a person has the probabilities 0.28, 0.35, 0.22, 0.10, 0.04 and 0.01 for 0 to 5 pets. Find $P(N<2)$, the height of the jump of $F$ at 2, the mean and the variance.

<details>
<summary>Answer</summary>

$P(N<2)=0.28+0.35=0.63$. The jump at 2 is $P(N=2)=0.22$, from 0.63 to $F(2)=0.85$. The mean is $0.35+2\cdot0.22+3\cdot0.10+4\cdot0.04+5\cdot0.01=1.30$. In the same way $E[N^2]=0.35+4\cdot0.22+9\cdot0.10+16\cdot0.04+25\cdot0.01=3.02$, and the variance is $3.02-1.69=1.33$.

</details>

**4.** What is the median waiting time at the traffic light, what is the mean, and how likely is a wait of more than 30 seconds?

<details>
<summary>Answer</summary>

$F(w)=0.5$ gives $0.6\cdot w/45=0.1$ and $w=7.5$ seconds. The mean combines the two cases: $0.4\cdot0+0.6\cdot22.5=13.5$ seconds. The probability of more than 30 seconds is $0.6\cdot15/45=0.2$. The mean of 13.5 seconds describes hardly anybody. Many wait zero seconds and many wait half a minute.

</details>

**5.** A coin is tossed until it shows heads for the first time. If this takes $k$ tosses, you win $2^k$ euros. What is the expected win? Would you pay 100 euros to play?

<details>
<summary>Answer</summary>

$P(k)=1/2^k$, so $E=2\cdot\frac12+4\cdot\frac14+8\cdot\frac18+\cdots=1+1+1+\cdots$, which is infinite. Still, half of all games end with 2 euros, and only one in 64 pays more than 100. This is the *St. Petersburg paradox*. The infinite mean comes entirely from gigantic wins with tiny probabilities, which no casino could pay. If the bank has only $2^{20}$ euros, about a million, and pays at most that, the expected win is 21 euros. An expected value is a long-run average, and here the long run is longer than anybody lives.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/random_variables_and_distributions/introduction_to_distributions.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/introduction_to_distributions.ipynb).

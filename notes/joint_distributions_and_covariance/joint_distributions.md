# Joint Distributions

The till of a café shows that half of the customers buy a coffee and 40 percent buy a cake. How many buy both? The two numbers do not tell. Perhaps nobody does, because the coffee drinkers are the ones without an appetite. Perhaps all cake eaters also take a coffee, which would make it 40 percent. Everything between 0 and 40 percent fits.

What is missing is how the two purchases go together. A *joint distribution* describes two or more random variables at once. From it we can recover each variable alone, the behaviour of one when the other is known, and the probability of any event that involves both. The way back does not exist, as the café shows.

## The table

Let $X$ be 1 if a customer buys a coffee and 0 otherwise, and $Y$ the same for a cake. For two discrete variables the joint distribution is a table of the probabilities

$$
p(x,y)=P(X=x,Y=y) .
$$

Suppose that the café (which is made up) has this one:

| | $y=0$ (no cake) | $y=1$ (cake) | $p_X(x)$ |
|---|--:|--:|--:|
| $x=0$ (no coffee) | 0.4 | 0.1 | 0.5 |
| $x=1$ (coffee) | 0.2 | 0.3 | 0.5 |
| $p_Y(y)$ | 0.6 | 0.4 | 1.0 |

The four probabilities inside are not negative and add up to 1. That is all a table needs to be a joint distribution. The answer to the opening question is the cell $p(1,1)=0.3$.

The probability of any other event is a sum of cells. "At least one of the two" has the probability $0.1+0.2+0.3=0.6$.

## Marginal distributions

To forget one variable, add over all its values. A customer who buys coffee either takes a cake or does not, so $P(X=1)=0.2+0.3=0.5$. In general

$$
p_X(x)=\sum_yp(x,y),\qquad p_Y(y)=\sum_xp(x,y) .
$$

The sums stand in the margins of the table, and so they are called *marginal distributions*.

Going from the cells to the margins loses information. With $P(X=1)=0.5$ and $P(Y=1)=0.4$ fixed, one cell can still be chosen freely, and the other three follow from it. The figure shows four choices.

![Four café tables with the same margins, in which both purchases happen with probability 0, 0.2, 0.3 and 0.4](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/joint_distributions_and_covariance/joint_distributions_same_marginals.svg)

All four cafés sell the same number of coffees and of cakes. In the first nobody buys both, and in the last nobody buys a cake without a coffee. Whoever wants to know if a combined offer pays needs the joint distribution.

## Conditional distributions

A customer has just ordered a cake. How likely is it that there will be a coffee, too? Now only the column $y=1$ matters. Its two cells, 0.1 and 0.3, add up to 0.4 and not to 1. We divide by 0.4 to make them a distribution again:

$$
P(X=1\mid Y=1)=\frac{0.3}{0.4}=0.75,\qquad P(X=0\mid Y=1)=\frac{0.1}{0.4}=0.25 .
$$

This is the ordinary [conditional probability](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/conditional_probability.md), applied to all values of $X$ at once:

$$
p_{X\mid Y}(x\mid y)=\frac{p(x,y)}{p_Y(y)}\qquad\text{whenever }p_Y(y)>0 .
$$

Each column gives one conditional distribution of $X$, and each row gives one of $Y$. In the figure above they are the splits of the columns: among those who buy coffee, $0.3/0.5=60$ percent take a cake, among the others only $0.1/0.5=20$ percent.

Read from right to left, the formula builds a joint distribution out of simpler pieces: $p(x,y)=p_Y(y)\cdot p_{X\mid Y}(x\mid y)$. In practice models are often written down this way, first one variable, then the other given the first.

```python
import numpy as np

p = np.array([[0.4, 0.1], [0.2, 0.3]])  # rows: x = 0, 1; columns: y = 0, 1
print("P(X=x)  ", p.sum(axis=1))
print("P(Y=y)  ", p.sum(axis=0))
print("Y given X\n", p / p.sum(axis=1, keepdims=True))
```

```text
P(X=x)   [0.5 0.5]
P(Y=y)   [0.6 0.4]
Y given X
 [[0.8 0.2]
 [0.4 0.6]]
```

## Independence

$X$ and $Y$ are *independent* if knowing one of them does not change the distribution of the other. Then $p_{X\mid Y}(x\mid y)=p_X(x)$, and the product formula turns into

$$
p(x,y)=p_X(x)p_Y(y)\qquad\text{for all }x\text{ and }y .
$$

Only in this case do the margins determine the table. In the café, independence would require $p(1,1)=0.5\cdot0.4=0.2$ instead of 0.3. A cake raises the probability of a coffee from 0.5 to 0.75, so the purchases are dependent.

One cell that does not fit is enough to refute independence. To prove it, all cells must fit. (In a table of two rows and two columns with fixed margins one cell decides about the other three. In a larger table this is no longer true.)

A warning about data: a table of *observed* frequencies almost never factorizes exactly, even if the variables are independent. Whether the deviation is more than chance is a question for the [chi-square test](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data.md).

## Averages, and when the joint distribution matters

The average of any function of the two variables is a sum over the cells:

$$
E[g(X,Y)]=\sum_x\sum_yg(x,y)p(x,y) .
$$

Let a coffee cost 3 euros and a cake 4 euros. The amount on the receipt is $3X+4Y$, which is 0, 4, 3 or 7 euros. Its mean is

$$
E[3X+4Y]=0\cdot0.4+4\cdot0.1+3\cdot0.2+7\cdot0.3=3.10 .
$$

For this number the margins would have been enough, since $3\cdot0.5+4\cdot0.4=3.10$ as well. A mean of a sum is always the sum of the means, independent or not. For the *spread* of the receipts it is different. The mean square is $16\cdot0.1+9\cdot0.2+49\cdot0.3=18.1$, so the variance is $18.1-3.1^2=8.49$. With independent purchases it would be only $6.09$. In the real café the empty receipts and the full ones are more frequent.

The difference comes from the average of the product. $XY$ is 1 only in the last cell, so $E[XY]=0.3$, while $E[X]E[Y]=0.5\cdot0.4=0.2$. The gap of $0.1$ is the *covariance* of $X$ and $Y$, and the [next note](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/covariance.md) is about it. It is one number that summarizes the dependence. It does not contain the table: many tables have the same covariance.

## Continuous variables

A café opens at nine. Two customers arrive during the first hour, each at a random time, uniformly and independently. Let $X$ be the time of the second arrival and $Y$ that of the first, in hours after nine. What is the probability that they come within 15 minutes of each other?

A table no longer works, because each single pair of times has the probability zero. In its place we have a *joint density* $f(x,y)$, a surface over the plane. Probabilities are volumes under it,

$$
P\bigl((X,Y)\in A\bigr)=\iint_Af(x,y)dxdy,
$$

and the total volume is 1.

Here the density can be found without calculation. The two unordered arrival times are spread evenly over a square of area 1. Sorting them folds the square along its diagonal: everything above the diagonal lands on the triangle below. So the density is 2 on the triangle $0\lt y\lt x\lt1$ and 0 elsewhere.

![The triangle on which the joint density is 2, with the strip of arrivals less than 15 minutes apart, and the two marginal densities](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/joint_distributions_and_covariance/joint_distributions_arrivals.svg)

With a constant density, volumes are areas times 2. The customers are *more* than a quarter of an hour apart in the small triangle below the strip, with legs of length $3/4$. Hence

$$
P(X-Y\lt\tfrac14)=1-2\cdot\frac12\Bigl(\frac34\Bigr)^2=1-\frac9{16}=\frac7{16}=0.4375 .
$$

The other notions carry over, with integrals in place of sums. The marginal densities are

$$
f_X(x)=\int_0^x2dy=2x,\qquad f_Y(y)=\int_y^12dx=2(1-y) .
$$

The second customer tends to come late, on average at $\int_0^1x\cdot2xdx=2/3$ of the hour, and the first on average at $1/3$.

The conditional density is $f(x,y)/f_X(x)$, a slice through the surface, rescaled to area 1. If the second customer comes at $x$, the density of the first is $2/(2x)=1/x$ on the interval from 0 to $x$. The first arrival is then uniform before the second, which makes sense: nothing else is known about it. (The event $X=x$ has probability zero, so this cannot be a division by $P(X=x)$. It is a definition through densities, which agrees with conditioning on a narrow interval around $x$.)

Are the two times independent? The density is the same number 2 everywhere on the triangle, and one might think that it splits into factors. But the *region* depends on both variables. For $x=0.2$ the first arrival cannot be at $0.5$, although each value is possible by itself. The product $f_X(x)f_Y(y)=4x(1-y)$ is not 2. If the possible values of one variable depend on the other, the two are never independent.

## The joint distribution function

The joint cumulative distribution function works for discrete and continuous variables alike:

$$
F(a,b)=P(X\leq a,Y\leq b) .
$$

In the café table $F(0,1)=0.4+0.1=0.5$. For the arrival times and $y\leq x$ it is $F(x,y)=2xy-y^2$. (Of the square with corner $(x,x)$, which has the probability $x^2$, remove the triangle above $y$, which has $(x-y)^2$.)

Its use is to give the probability of any rectangle by adding and subtracting corners:

$$
P(a\lt X\leq b,\thinspace c\lt Y\leq d)=F(b,d)-F(a,d)-F(b,c)+F(a,c) .
$$

The last term is there because the lower left corner has been subtracted twice. For the second arrival between $1/2$ and $3/4$ and the first between $1/4$ and $1/2$ we get $0.5-0.25-0.3125+0.1875=0.125$. That agrees with the density 2 times the area $1/16$.

## The conditional mean

The conditional distribution of $Y$ has a mean for each value of $x$, written $E[Y\mid X=x]$. For the arrivals it is $x/2$, the middle of the interval. In the café it is $0.2$ cakes per customer without coffee and $0.6$ per customer with coffee. The conditional mean is a *function* of $x$. Regression is the art of estimating this function from data, and [linear regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/simple_linear_regression.md) assumes that it is a straight line.

Averaging the conditional means, each with the weight of its $x$, returns the ordinary mean:

$$
E[Y]=\sum_xE[Y\mid X=x]p_X(x) .
$$

In the café this gives $0.2\cdot0.5+0.6\cdot0.5=0.4$. For the arrivals $E[X/2]=\frac12\cdot\frac23=\frac13$, again the right mean. The rule is the [law of total probability](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/total_probability.md), written for means.

## The bell in two dimensions

One joint density appears again and again in statistics: the *bivariate normal*. Suppose that students write an examination in mathematics and one in physics. Each mark is [normal](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/normal_distribution.md) with mean 60 and standard deviation 10, and good results tend to go together.

We build the pair in standard units, where both have mean 0 and standard deviation 1. Let $U$ and $Z$ be independent standard normal variables and set

$$
V=\rho U+\sqrt{1-\rho^2}Z
$$

with a number $\rho$ between $-1$ and 1. $V$ takes a share from $U$ and adds something of its own. A sum of independent normals is normal, and the variance of $V$ is $\rho^2+(1-\rho^2)=1$, so $V$ is standard normal, too. The number $\rho$ sets how closely the two are tied. It is their [correlation](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/correlation.md).

The construction already contains the conditional distribution. If $U=u$ is known, only $Z$ remains random, so $V$ is normal with mean $\rho u$ and variance $1-\rho^2$. Multiplying the density of $U$ by this conditional density gives the joint density

$$
f(u,v)=\frac1{\sqrt{2\pi}}e^{-u^2/2}\cdot\frac1{\sqrt{2\pi(1-\rho^2)}}e^{-(v-\rho u)^2/(2(1-\rho^2))} .
$$

Take $\rho=0.6$ and a student with 80 marks in mathematics, two standard deviations above the mean. In physics we expect $0.6\cdot2=1.2$ standard deviations above the mean, which is 72 marks, with a standard deviation of $10\sqrt{1-0.36}=8$.

![Contours of the joint density of two marks with the line of conditional means, and the physics marks of students with 60 and with 80 marks in mathematics](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/joint_distributions_and_covariance/joint_distributions_normal.svg)

Three things can be read from the picture. Every vertical slice is again a normal curve. Its width does not depend on where we cut. And the line of conditional means is flatter than the long axis of the ellipses: a student who is excellent in one subject is expected to be good in the other, but less extreme. This is called *regression to the mean*, and regression has its name from it. The probability of more than 80 marks in physics is 0.023 for a student chosen at random and 0.159 for one with 80 in mathematics.

If $\rho=0$, then $V=Z$, and the two are independent. That uncorrelated variables are independent is special to the *joint* normal distribution. It is not enough that each variable alone is normal, as question 4 shows.

## More than two variables

Everything extends to three or more variables, but the table grows quickly. Ten products, each bought or not, have $2^{10}=1024$ combinations. Few cafés have enough customers to estimate them all. So one assumes a structure, such as independence, a normal distribution, or a chain of conditional distributions, and estimates a few parameters. Much of statistical modelling consists of finding a structure that is simple enough to be estimated and still close enough to the truth.

## Questions

**1.** The café wants to know what coffee drinkers buy. Of 100 customers with a cake, 75 have a coffee. A colleague concludes that 75 of 100 coffee drinkers take a cake. What is the right number, and what would have to hold for the two to agree?

<details>
<summary>Answer</summary>

The colleague has exchanged $P(X=1\mid Y=1)=0.3/0.4=0.75$ with $P(Y=1\mid X=1)=0.3/0.5=0.6$. Both have the cell 0.3 in the numerator, but they divide by different margins. They agree only if $P(X=1)=P(Y=1)$ (or if nobody buys both). [Bayes' theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/bayes_theorem.md) converts one into the other: $0.75\cdot0.4/0.5=0.6$.

</details>

**2.** The density $f(x,y)=4xy$ is positive on the square $0\lt x,y\lt1$. The density $g(x,y)=8xy$ is positive on the triangle $0\lt y\lt x\lt1$. In which case are the variables independent?

<details>
<summary>Answer</summary>

In the first. There $f_X(x)=\int_0^14xydy=2x$ and likewise $f_Y(y)=2y$, and the product is $4xy$ on the whole square. For $g$ the formula also splits into a part with $x$ and a part with $y$, but the triangle does not: $y$ is confined to values below $x$. The marginals are $4x^3$ and $4y(1-y^2)$, whose product is not $8xy$.

</details>

**3.** In the arrival example, find $E[XY]$ without an integral, and from it $E[XY]-E[X]E[Y]$.

<details>
<summary>Answer</summary>

The product of the later and the earlier time is the product of the two unsorted times, whatever their order. Those are independent with mean $1/2$ each, so $E[XY]=1/4$. The difference is $\frac14-\frac23\cdot\frac13=\frac1{36}$. It is positive: if the second customer comes early, the first must have come even earlier.

</details>

**4.** Let $U$ be standard normal. Throw a coin and set $V=U$ for heads and $V=-U$ for tails. Is $V$ normal? Are $U$ and $V$ uncorrelated? Independent?

<details>
<summary>Answer</summary>

$V$ is standard normal, because $-U$ has the same distribution as $U$. $E[UV]=\frac12E[U^2]-\frac12E[U^2]=0$, so they are uncorrelated. But they are as dependent as can be, since $|V|=|U|$ always: if $U=2$, then $V$ is 2 or $-2$. The pair is not bivariate normal. All its mass lies on two crossing lines.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/joint_distributions_and_covariance/joint_distributions.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/joint_distributions_and_covariance/joint_distributions.ipynb).

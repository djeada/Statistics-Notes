# Joint Distributions: Exercises

These problems belong to the note [Joint Distributions](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/joint_distributions.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/joint_distributions_and_covariance/joint_distributions.ipynb).

## 1. Members and books

A bookshop looks at its visitors. $X$ is 1 for a member of its reading club and 0 otherwise, and $Y$ is the number of books bought.

| | $y=0$ | $y=1$ | $y=2$ |
|---|--:|--:|--:|
| $x=0$ | 0.10 | 0.15 | 0.05 |
| $x=1$ | 0.10 | 0.20 | 0.40 |

Find both marginal distributions and the mean of $Y$ for members and for the others. Check that these two means, put together in the right way, give $E[Y]$. Show with one cell that $X$ and $Y$ are dependent. Does membership make people buy more?

<details>
<summary>Solution</summary>

The rows add up to $0.30$ and $0.70$, the columns to $0.20$, $0.35$ and $0.45$.

To get the conditional distributions, divide each row by its sum. Members buy 0, 1 or 2 books with probabilities $\frac17,\frac27,\frac47$, on average $\frac{10}7=1.43$. The others have $\frac13,\frac12,\frac16$ and the mean $\frac56=0.83$. Weighted with the shares of the two groups,

```math
0.30\cdot\frac56+0.70\cdot\frac{10}7=0.25+1.00=1.25,
```

which is also $0.35+2\cdot0.45$, the mean from the margin.

Independence would require $p(0,0)=0.30\cdot0.20=0.06$, but the cell is $0.10$. One such cell is enough. Whether the club *causes* the sales is not in the table. People who read a lot are more likely to join.

</details>

## 2. Two trucks

Two trucks leave a warehouse between 8 and 10 o'clock, each at a random time, uniformly and independently. There is one ramp, and loading takes 20 minutes. (a) How probable is it that the departures are more than 20 minutes apart? Solve it with an integral of the joint density and check it with an area. (b) For which distance are the chances even?

<details>
<summary>Solution</summary>

(a) Measure in minutes after 8. The joint density is $1/120^2$ on the square with side 120. By symmetry it is enough to take the case that the second truck is later, and to double:

```math
2\int_{20}^{120}\int_0^{t_2-20}\frac{1}{120^2}\thinspace dt_1\thinspace dt_2=\frac2{120^2}\int_{20}^{120}(t_2-20)\thinspace dt_2=\frac2{120^2}\cdot\frac{100^2}2=\frac{25}{36}=0.694 .
```

As an area: the event consists of two triangles with legs of 100. Together they are a square with side 100, and $(100/120)^2=\frac{25}{36}$. So the ramp is too busy with probability $0.306$, although two loadings fill only 40 of 120 minutes.

(b) $(1-d/120)^2=\frac12$ gives $d=120\thinspace(1-\sqrt{1/2})=35.1$ minutes.

</details>

## 3. A density that tilts

The density $f(x,y)=x+y$ is given on the unit square. Check that it is a density. Find the marginal density of $X$, its mean, and the probability that both variables are at most $\frac12$. Large $x$ and large $y$ both raise the density. Is the covariance therefore positive?

<details>
<summary>Solution</summary>

Integrate over $y$ first: $f_X(x)=\int_0^1(x+y)\thinspace dy=x+\frac12$. This is not negative, and its integral is $\frac12+\frac12=1$, so $f$ is a density. The mean is

```math
E[X]=\int_0^1x\left(x+\tfrac12\right)dx=\frac13+\frac14=\frac7{12} .
```

The small square has the probability $\int_0^{1/2}\left(\frac x2+\frac18\right)dx=\frac1{16}+\frac1{16}=\frac18$.

For the covariance, $E[XY]=\int\int(x^2y+xy^2)=\frac16+\frac16=\frac13$, and

```math
\frac13-\left(\frac7{12}\right)^2=\frac{48-49}{144}=-\frac1{144} .
```

It is slightly *negative*. Large values of each variable are more probable than small ones, but this is already in the margins. Given a large $x$, the conditional density $(x+y)/(x+\frac12)$ is flatter in $y$ than given a small one, so $y$ needs to be large a little less. The dependence is a statement about how the conditional distribution changes, and not about where the density is high.

</details>

## 4. A die, then coins

Throw a die and then toss as many coins as it shows. $X$ is the number on the die and $Y$ the number of heads. Write down $p(x,y)$. What is the mean of $Y$? How probable is no head at all? If there was none, how probable is it that the die showed a 1?

<details>
<summary>Solution</summary>

Build the joint distribution from the margin of $X$ and the conditional distribution of $Y$:

```math
p(x,y)=\frac16\cdot\binom xy\frac1{2^x}\qquad\text{for }0\leq y\leq x\leq6 .
```

Given $X=x$, half of the coins show heads on average, so $E[Y\mid X=x]=x/2$. Averaging over the die gives $E[Y]=3.5/2=1.75$. The distribution of $Y$ itself was not needed.

No head has the probability

```math
\frac16\left(\frac12+\frac14+\cdots+\frac1{64}\right)=\frac16\cdot\frac{63}{64}=0.164 .
```

The part of $x=1$ is $\frac1{12}$, so the die showed a 1 with probability $\frac1{12}/0.164=\frac{32}{63}=0.508$. Before, it was $\frac16$. Many coins without a head are improbable, so silence points to few coins.

</details>

## 5. The flight instructor

An instructor says: "When I shout at a pilot after a very bad landing, the next one is almost always better. When I praise a very good one, the next is worse. So shouting works and praise does harm." Suppose the quality of two landings of the same pilot follows a bivariate normal distribution in standard units with $\rho=0.5$, and that nothing the instructor says has any effect. How probable is a better landing after one that was 2 standard deviations below the mean?

<details>
<summary>Solution</summary>

Given $U=-2$, the note says that $V$ is normal with mean $0.5\cdot(-2)=-1$ and variance $1-0.25=0.75$, so its standard deviation is $0.866$. Then

```math
P(V>-2\mid U=-2)=P\left(Z>\frac{-2+1}{0.866}\right)=P(Z>-1.155)=0.876 .
```

Seven times out of eight the next landing is better, without any help from the shouting. By symmetry, after a landing 2 standard deviations above the mean, the next is worse with the same probability. What the instructor sees is regression to the mean. To test whether shouting works, he would have to toss a coin after each bad landing and shout only for heads.

</details>

## 6. A point in a disk

A point is uniform in the disk of radius 1 around the origin. Find the joint density of its coordinates $X$ and $Y$, the marginal density of $X$ and the conditional distribution of $Y$ given $X=0.6$. Are $X$ and $Y$ correlated? Independent?

<details>
<summary>Solution</summary>

The area is $\pi$, so the joint density is $1/\pi$ inside and 0 outside. For a given $x$, the point can lie between $-\sqrt{1-x^2}$ and $\sqrt{1-x^2}$, so

```math
f_X(x)=\frac2\pi\sqrt{1-x^2}\qquad\text{for }-1\leq x\leq1 .
```

The slice at $x=0.6$ has constant height, so given $X=0.6$ the other coordinate is uniform between $-0.8$ and $0.8$. The point is uniform in the disk, and still $X$ alone is not uniform: there is more disk near the middle.

The conditional mean of $Y$ is 0 for every $x$, so $E[XY]=0$ and the covariance is 0. But the range of $Y$ depends on $x$. The point $(0.9,0.9)$ is impossible, although each coordinate can be $0.9$. So the two are uncorrelated and dependent.

</details>

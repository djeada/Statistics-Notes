# Introduction to Distributions: Exercises

These problems belong to the note [Introduction to Distributions](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/introduction_to_distributions.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/introduction_to_distributions.ipynb).

## 1. A wheel with five sectors

A wheel of fortune has sectors with the numbers 1 to 5, and the sector of the number $x$ is $x$ times as wide as that of the 1. Find the probability function, the probability of at least 4, the mean and the variance.

<details>
<summary>Solution</summary>

The widths $1+2+3+4+5=15$ must make up the whole wheel, so $p(x)=x/15$. At least 4 has the probability $\frac4{15}+\frac5{15}=0.6$. Further

```math
E[X]=\frac{1+4+9+16+25}{15}=\frac{55}{15}=\frac{11}3,\qquad E[X^2]=\frac{1+8+27+64+125}{15}=15,
```

and the variance is $15-\frac{121}9=\frac{14}9=1.56$. The mean 3.67 lies above the middle number 3, because the large numbers have more room.

</details>

## 2. Reading a staircase

A bakery has 0, 1 or 3 complaints a day, with the probabilities $0.2$, $0.5$ and $0.3$. (Never 2: the third customer always joins the second.) Give the distribution function at $-1$, 1, $2.5$ and 3. Then find $P(1<X\leq3)$, $P(1\leq X\leq3)$ and $P(1\leq X<3)$ from the distribution function and its jumps, and the median.

<details>
<summary>Solution</summary>

$F(-1)=0$, $F(1)=0.2+0.5=0.7$, $F(2.5)=0.7$ as well, since nothing happens between 1 and 3, and $F(3)=1$.

$F(3)-F(1)=0.3$ is the probability of $1<X\leq3$. To include the 1, add its jump: $0.3+0.5=0.8$. To leave out the 3 again, subtract its jump: $0.8-0.3=0.5$. Three questions that sound almost alike have the answers $0.3$, $0.8$ and $0.5$.

The staircase passes $0.5$ at 1, so the median is 1.

</details>

## 3. A point in a ball

A point is chosen at random in a ball with radius 3, so that equal volumes are equally likely. Let $R$ be its distance from the center. Find the distribution function, the density, the probability of a distance between 1 and 2, and the mean.

<details>
<summary>Solution</summary>

Volumes grow with the third power of the radius, so $F(r)=r^3/27$ for $0\leq r\leq3$. The derivative is the density $f(r)=r^2/9$. Between 1 and 2 lies $\frac{8-1}{27}=0.259$, although this is a third of all distances. The mean is

```math
E[R]=\int_0^3r\cdot\frac{r^2}9\thinspace dr=\frac{81}{36}=2.25 .
```

In the disk of the note the mean was $\frac23$ of the radius, in the ball it is $\frac34$. In a space with $d$ dimensions it would be $d/(d+1)$: the more dimensions, the more of the volume lies near the surface.

</details>

## 4. A probability of 200 percent?

The time until the next customer, in hours, has the distribution function $F(x)=1-e^{-2x}$ for $x\geq0$. A student finds the density $f(0)=2$ and says: "Something is wrong. A customer cannot come at once with a probability of 200%." Explain. What is the density in minutes? Find the median and the probability of a wait between half an hour and one hour.

<details>
<summary>Solution</summary>

The density is $f(x)=2e^{-2x}$, and $f(0)=2$ is correct. It means 2 *per hour*. For the first minute, that is about $2\cdot\frac1{60}=0.033$. (Exactly: $1-e^{-1/30}=0.0328$.) In minutes the density at 0 is $0.033$ per minute. The customers are the same, only the number has changed. The probability of a customer at exactly the time 0 is 0.

The median solves $e^{-2x}=\frac12$, so $x=\frac12\ln2=0.347$ hours, about 21 minutes. The wait lies between half an hour and an hour with probability $F(1)-F(0.5)=e^{-1}-e^{-2}=0.233$.

</details>

## 5. A game with a second chance

You throw a die and win the number in euros if it is even, and nothing if it is odd. What is a fair price? Now the rules allow you to reject the first throw and throw once more. The second result counts. Which throws should you reject, and what is the game worth now?

<details>
<summary>Solution</summary>

The win is 0, 2, 0, 4, 0 or 6, so the mean is $12/6=2$ euros, the fair price.

A second throw is worth 2 euros on average. So reject 0, keep 4 and 6, and with a win of 2 it makes no difference. If you reject it, the value is

```math
\frac16\cdot4+\frac16\cdot6+\frac46\cdot2=\frac{18}6=3 .
```

The right to say no is worth 1 euro. One works backwards here: first find out what the last throw is worth, then compare. For a third throw, the first decision would be made against 3 instead of 2.

</details>

## 6. The mean from the tail

For a random variable with the values 0, 1, 2 and so on, show that

$$
E[X]=P(X>0)+P(X>1)+P(X>2)+\cdots
$$

Use it for the number of throws in Ludo. What does the rule look like for the dart, whose distance $R$ has $P(R>r)=1-r^2$?

<details>
<summary>Solution</summary>

$X$ itself is a sum of indicators: count 1 for each $k=0,1,2,\ldots$ with $X>k$. If $X=3$, these are $k=0$, 1 and 2, three of them. The mean of an indicator is the probability of its event, and means may be added. That gives the formula.

In Ludo, more than $k$ throws are needed with probability $(\frac56)^k$, so the mean is $1+\frac56+(\frac56)^2+\cdots=1/(1-\frac56)=6$, as in the note.

For a measured quantity that is never negative, the sum becomes an integral:

```math
E[R]=\int_0^1P(R>r)\thinspace dr=\int_0^1(1-r^2)\thinspace dr=\frac23 .
```

So the mean is the area between the distribution function and the line at height 1.

</details>

## 7. How many loaves?

A stall buys fresh loaves for 1 euro in the morning and sells them for 3 euros. What is left in the evening is thrown away. The number $D$ of customers who want a loaf is 0, 1, 2, 3 or 4 with the probabilities $0.10$, $0.20$, $0.30$, $0.25$ and $0.15$. How many loaves should the stall buy? The mean demand is $2.15$. Does that settle it?

<details>
<summary>Solution</summary>

Ask of each further loaf whether it pays. The $q$-th loaf is sold if at least $q$ customers come, so it brings $3\cdot P(D\geq q)$ on average and costs 1. It pays as long as $P(D\geq q)>\frac13$.

| $q$ | $P(D\geq q)$ | gain of this loaf |
|--:|--:|--:|
| 1 | 0.90 | 1.70 |
| 2 | 0.70 | 1.10 |
| 3 | 0.40 | 0.20 |
| 4 | 0.15 | −0.55 |

So buy 3 loaves, for a mean profit of $1.70+1.10+0.20=3.00$ euros. Two bring $2.80$ and four $2.45$.

The mean does not settle it. If a loaf cost 2 euros, the limit would be $\frac23$ and the answer 2, with the same demand. What is needed is a certain *quantile*, and which one depends on the costs of having too much and too little.

</details>

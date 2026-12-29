# Covariance

A kiosk at the beach sells ice cream and umbrellas. Here are the takings of five days, in tens of euros (the numbers are made up):

| Ice cream $x$ | Umbrellas $y$ | Together |
|--:|--:|--:|
| 2 | 9 | 11 |
| 5 | 4 | 9 |
| 6 | 7 | 13 |
| 8 | 3 | 11 |
| 9 | 2 | 11 |

Each column by itself jumps around. The variance of the ice cream takings is 7.5, that of the umbrellas 8.5. One might expect that the total jumps even more, since it collects the changes of both. But its variance is only 2. On sunny days the ice cream pays for the unsold umbrellas, and on rainy days it is the other way round.

What makes the total so steady is not a property of one column. It is the way in which the two move together, and the *covariance* measures exactly this.

## From the variance of a sum

Look at one day. The total deviates from its mean by the deviation of the ice cream plus the deviation of the umbrellas, $a_i+b_i$ with $a_i=x_i-\bar x$ and $b_i=y_i-\bar y$. Its square is

$$
(a_i+b_i)^2=a_i^2+b_i^2+2a_ib_i .
$$

Add this over all days and divide by $n-1$. The first two terms give the two variances. The third gives twice a new quantity,

$$
s_{xy}=\frac1{n-1}\sum_{i=1}^n(x_i-\bar x)(y_i-\bar y),
$$

the *sample covariance*. So the variance of a sum is

$$
s_{x+y}^2=s_x^2+s_y^2+2s_{xy} .
$$

Let us calculate it. The means are $\bar x=6$ and $\bar y=5$.

| $x_i$ | $y_i$ | $x_i-6$ | $y_i-5$ | product |
|--:|--:|--:|--:|--:|
| 2 | 9 | −4 | 4 | −16 |
| 5 | 4 | −1 | −1 | 1 |
| 6 | 7 | 0 | 2 | 0 |
| 8 | 3 | 2 | −2 | −4 |
| 9 | 2 | 3 | −3 | −9 |
| | | | **sum** | **−28** |

The covariance is $s_{xy}=-28/4=-7$, and indeed $7.5+8.5-2\cdot7=2$.

Each product is the area of a rectangle between the point and the centre, with a sign. If both values lie on the same side of their means, the product is positive. If one is above and the other below, it is negative.

![The five days as points, each with the rectangle that spans to the point of means; three red areas count negative, one small blue area positive](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/joint_distributions_and_covariance/covariance_rectangles.svg)

One day, with both values below the mean, goes against the trend. The covariance is the balance of all areas. It is positive if large values of $x$ tend to come with large values of $y$, and negative if they tend to come with small ones.

```python
import numpy as np

ice = np.array([2, 5, 6, 8, 9])
umbrellas = np.array([9, 4, 7, 3, 2])
print(np.cov(ice, umbrellas))
print(np.var(ice + umbrellas, ddof=1))
```

```text
[[ 7.5 -7. ]
 [-7.   8.5]]
2.0
```

NumPy returns the variances on the diagonal and the covariance beside it. This table is called the *covariance matrix*, and we shall need it below.

There is a trap in these two lines. `np.cov` divides by $n-1$, but `np.var` divides by $n$ unless it is told `ddof=1`. If you mix them and compute the correlation as $-7/\sqrt{6.0\cdot6.8}$, you get $-1.10$, which is impossible.

## The covariance of random variables

For random variables $X$ and $Y$ with means $\mu_X$ and $\mu_Y$, the average over the days becomes an expectation:

$$
\mathrm{Cov}(X,Y)=E\bigl[(X-\mu_X)(Y-\mu_Y)\bigr] .
$$

There is a form that is easier to calculate. Multiply out,

$$
(X-\mu_X)(Y-\mu_Y)=XY-\mu_YX-\mu_XY+\mu_X\mu_Y,
$$

and take the expectation of each term. The second becomes $-\mu_Y\mu_X$, the third $-\mu_X\mu_Y$, and one of them cancels the last. What remains is

$$
\mathrm{Cov}(X,Y)=E[XY]-E[X]E[Y] .
$$

In the café of the [previous note](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/joint_distributions.md), half of the customers bought a coffee, 40 percent a cake and 30 percent both. The covariance of the two purchases is $0.3-0.5\cdot0.4=0.1$.

The same shortcut works for data: $\sum x_iy_i-n\bar x\bar y=122-5\cdot6\cdot5=-28$.

## The rules of calculation

All rules follow from the definition by multiplying out.

- $\mathrm{Cov}(X,X)=\mathrm{Var}(X)$. The variance is a special case.
- $\mathrm{Cov}(X,Y)=\mathrm{Cov}(Y,X)$.
- $\mathrm{Cov}(X+c,Y)=\mathrm{Cov}(X,Y)$, because a constant does not change the deviations.
- $\mathrm{Cov}(aX+bY,Z)=a\mathrm{Cov}(X,Z)+b\mathrm{Cov}(Y,Z)$. One may multiply out covariances like brackets.

From the last rule we get the variance of any weighted sum:

$$
\mathrm{Var}(aX+bY)=a^2\mathrm{Var}(X)+b^2\mathrm{Var}(Y)+2ab\mathrm{Cov}(X,Y) .
$$

With $a=1$ and $b=-1$ it gives the variance of a difference, where the covariance is subtracted. This is why a comparison before and after on the *same* patients is more precise than one on two separate groups. Two measurements of one person have a positive covariance, and it is removed from the variance of the difference.

## What dependence does to sums and means

Suppose you can own a share $w$ of the ice cream business and a share $1-w$ of the umbrella business. How should you divide, if you want steady takings? The variance $7.5w^2+8.5(1-w)^2+2w(1-w)c$ is a parabola in $w$, with $c=-7$ for the kiosk. Setting its derivative to zero gives

$$
w=\frac{8.5-c}{7.5+8.5-2c}=\frac{15.5}{30}\approx0.52 ,
$$

and the variance there is $0.49$, far below that of either business.

![Left: variance of a mixture for three values of the covariance; right: variance of the mean of n measurements for three correlations](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/joint_distributions_and_covariance/covariance_sums.svg)

The left panel compares this with the same variances and other covariances. If the businesses were unrelated, the best mixture would have the variance 4.0, half that of one business. If they moved together, mixing would gain almost nothing. The advice not to put all eggs in one basket is advice about covariances.

The right panel shows the same effect for a mean. Take $n$ measurements with equal variance $\sigma^2$, and let every pair have the covariance $\rho\sigma^2$. The variance of the sum contains $n$ variances and $n(n-1)$ covariances. Divide by $n^2$ to get that of the mean:

$$
\mathrm{Var}(\bar X)=\frac{n\sigma^2+n(n-1)\rho\sigma^2}{n^2}=\frac{\sigma^2}n\bigl(1+(n-1)\rho\bigr) .
$$

For independent measurements this is the familiar $\sigma^2/n$. With $\rho=0.2$, ten measurements have the variance $0.28\sigma^2$, the same as 3.6 independent ones. More of them do not help much, since the variance never falls below $\rho\sigma^2$. Pupils of one class, days of one week, or neighbouring places on a map are correlated in this way, and whoever treats them as independent believes in a precision that is not there.

## How large can it be?

Is $-7$ a strong relation? The number alone does not say. In euros instead of tens of euros every deviation is 10 times as large and the covariance is $-700$. Its unit is the product of both units.

There is a natural yardstick. For every number $t$ the variance of $Y-tX$ cannot be negative:

$$
0\leq\mathrm{Var}(Y-tX)=\mathrm{Var}(Y)-2t\mathrm{Cov}(X,Y)+t^2\mathrm{Var}(X) .
$$

The right side is smallest at $t=\mathrm{Cov}(X,Y)/\mathrm{Var}(X)$. Inserting this value gives

$$
\mathrm{Var}(Y)-\frac{\mathrm{Cov}(X,Y)^2}{\mathrm{Var}(X)}\geq0,\qquad\text{that is}\qquad|\mathrm{Cov}(X,Y)|\leq\sigma_X\sigma_Y .
$$

This is the *Cauchy-Schwarz inequality*. For the kiosk the limit is $\sqrt{7.5\cdot8.5}=7.98$, so $-7$ is close to the most negative value possible. The quotient $-7/7.98=-0.877$ no longer has a unit. It is the [correlation](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/correlation.md), the subject of the next note.

The best $t$ deserves a second look. It is $-7/7.5=-0.93$, and it answers the question which multiple of the ice cream takings, plus a constant, predicts the umbrella takings best. This is the slope of the [regression line](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/simple_linear_regression.md). The variance that remains, $8.5-49/7.5=1.97$, is what the line cannot explain.

## Zero covariance

If $X$ and $Y$ are independent, then $E[XY]=E[X]E[Y]$ and the covariance is zero. The reverse is false.

![Left: five points on a parabola whose signed areas cancel; right: simulated points that spread out more as x grows, without a trend](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/joint_distributions_and_covariance/covariance_zero.svg)

On the left $y=x^2$ for $x=-2,\ldots,2$. Whoever knows $x$ knows $y$, but the areas $-4,1,0,-1,4$ add up to zero. The falling half and the rising half cancel. On the right the mean of $y$ is always 0, but its spread grows with $x$. Here too the covariance is zero, although $x$ says a great deal about $y$. Changes in the stock market look like this: the direction of tomorrow's change is hard to predict from today, while its size is much less so.

So zero covariance means that there is no *linear* trend, and nothing more. Conversely, a covariance different from zero does not mean that the relation is a straight line.

## Why n − 1?

The data of the five days are a sample, and $s_{xy}$ estimates the covariance of all days. With a population of which every member is known, one would divide by its size. For a sample of independent pairs, dividing by $n$ would give values that are too close to zero on average. The reason is that the deviations are measured from the sample means, which lie closer to the data than the true means do. Written out,

```math
\sum_i(X_i-\bar X)(Y_i-\bar Y)=\sum_i(X_i-\mu_X)(Y_i-\mu_Y)-n(\bar X-\mu_X)(\bar Y-\mu_Y) .
```

The first sum on the right has the expectation $n\mathrm{Cov}(X,Y)$. In the last term, $\mathrm{Cov}(\bar X,\bar Y)=\mathrm{Cov}(X,Y)/n$, since only pairs from the same observation contribute. So the last term takes away one covariance, and the expectation of the whole is $(n-1)\mathrm{Cov}(X,Y)$. Dividing by $n-1$ makes the estimate right on average.

We can check this with two customers of the café. For $n=2$ the sample covariance simplifies to $(x_1-x_2)(y_1-y_2)/2$. It is not zero only if the two differ in both purchases. One bought both things and the other nothing with probability $2\cdot0.3\cdot0.4=0.24$, which gives $+0.5$. One bought only coffee and the other only cake with probability $2\cdot0.2\cdot0.1=0.04$, which gives $-0.5$. The average is $0.12-0.02=0.10$, the true covariance. Division by $n$ would give $0.05$.

Note that the individual values are $0.5$, $0$ and $-0.5$. Right on average does not mean close to the truth in small samples.

## The covariance matrix

For several variables, the variances and covariances are collected in a matrix, for the kiosk

```math
S=\begin{bmatrix}7.5&-7\\-7&8.5\end{bmatrix} .
```

With weights $a=(a_1,a_2)$, the variance of $a_1X+a_2Y$ is the product $a^TSa$. For $a=(1,1)$ this adds up all four entries, which gives 2 again. For ten variables the formula stays as short as for two.

Since no weighted sum has a negative variance, $a^TSa\geq0$ for every $a$. Such a matrix is called *positive semidefinite*. Hence one cannot invent covariances freely, even if each pair respects its own limit (question 3). If some weighted sum has the variance 0, one variable is an exact linear combination of the others. That becomes a problem in [multiple regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/multiple_regression.md). The directions of largest and smallest variance are the eigenvectors of $S$, and *principal component analysis* starts from them.

Finally, a warning for data. Every point enters with its rectangle, and one far point can have a larger area than all others together. Add one festival day to the kiosk on which both stalls take 30: the covariance jumps from $-7$ to $+94$. Look at the points before you trust the number.

## Questions

**1.** For the kiosk, what is the covariance of the ice cream takings and the *total*? What is that of the total and the difference $x-y$? Use the rules, not the data.

<details>
<summary>Answer</summary>

$\mathrm{Cov}(X,X+Y)=7.5-7=0.5$. And $\mathrm{Cov}(X+Y,X-Y)=\mathrm{Var}(X)-\mathrm{Var}(Y)=7.5-8.5=-1$, because the two mixed terms cancel. For variables with equal variances, sum and difference are always uncorrelated.

</details>

**2.** A sensor adds the same unknown offset to all readings of a day. How do the variance of a daily mean and the variance of the difference of two readings of the same day react?

<details>
<summary>Answer</summary>

Let the offset have the variance $\tau^2$ and the remaining noise $\sigma^2$. Two readings share the offset, so their covariance is $\tau^2$. The mean of $n$ readings has the variance $\tau^2+\sigma^2/n$: the offset does not average out. In the difference of two readings it cancels, and the variance is $2\sigma^2$.

</details>

**3.** Three variables have variance 1, and each pair has the covariance $-0.6$. Why is that impossible? What is the smallest covariance that three such variables can share?

<details>
<summary>Answer</summary>

The variance of their sum would be $3+6\cdot(-0.6)=-0.6$. It must be at least zero, so the common covariance is at least $-1/2$. Two variables can move in opposite directions. A third cannot be opposed to both.

</details>

**4.** A company reports that advertising and sales have the covariance 5000, while price and sales have $-2$. Is advertising the more important factor?

<details>
<summary>Answer</summary>

The numbers cannot be compared. Advertising may be measured in euros and price in euros per piece, and advertising may vary by thousands while the price varies by cents. If $\sigma$ is 2 for the price and 1 for the sales, $-2$ is even the largest possible relation. Divide by the standard deviations first. And even a correlation would not say what happens if the price is changed.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/joint_distributions_and_covariance/covariance.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/joint_distributions_and_covariance/covariance.ipynb).

# Beta Distribution: Exercises

These problems belong to the note [Beta Distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/beta_distribution.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/beta_distribution.ipynb).

## 1. Mean, peak and area

For $X\sim\mathrm{Beta}(2,2)$ write down the density and check that its area is 1. Find $P(X<0.5)$ and $P(0.25<X<0.75)$. How much would the second probability be for a uniform variable?

<details>
<summary>Solution</summary>

$x^1(1-x)^1$ has the area $\frac12-\frac13=\frac16$, so $f(x)=6x(1-x)$. The distribution function is $F(x)=3x^2-2x^3$.

By symmetry, or from $\frac34-\frac14$, $P(X<0.5)=0.5$. For the middle, $F(0.75)-F(0.25)=0.84375-0.15625=0.6875$. A uniform variable has $0.5$ there. One success and one failure make the middle more plausible, but not by much.

</details>

## 2. Seven of ten

You believe before the test that a rate is distributed as $\mathrm{Beta}(2,2)$. Then 7 of 10 trials succeed. What is the distribution now? Compare its mean with the observed share and with the prior mean. How much does the prior weigh?

<details>
<summary>Solution</summary>

Add the successes to the first parameter and the failures to the second: $\mathrm{Beta}(9,5)$, with the mean $9/14=0.643$. It lies between the prior mean $0.5$ and the observed share $0.7$.

It is a weighted average, with the weights 4 and 10:

```math
\frac{9}{14}=\frac4{14}\cdot0.5+\frac{10}{14}\cdot0.7 .
```

So for the mean, this prior counts like 4 earlier trials, 2 of them successful. After 700 of 1,000 the result would be $702/1004=0.699$, and the prior would hardly matter.

</details>

## 3. Two readings of the same average

In two schools the pupils were asked which share of their homework they do themselves. In both the mean is $0.5$. In school A the shares follow $\mathrm{Beta}(8,8)$, in school B $\mathrm{Beta}(0.5,0.5)$. Find the standard deviations and the probability of a share between $0.4$ and $0.6$. Describe the two schools in words.

<details>
<summary>Solution</summary>

With the mean $\frac12$ the variance is $\frac14/(\alpha+\beta+1)$. A has $\frac1{68}$, a standard deviation of $0.12$. B has $\frac18$, a standard deviation of $0.35$.

Between $0.4$ and $0.6$ lie 57% in school A and only 13% in school B. (For B the distribution function is $\frac2\pi\arcsin\sqrt x$, for A one uses a computer.)

In A nearly everybody does about half. In B most pupils do almost everything or almost nothing, and the "average pupil" with one half hardly exists. For the same average the two schools need quite different measures.

</details>

## 4. Perfect ratings

A shop on the internet has 10 ratings, all of them positive. Another has 190 positive ones of 200. Start from a flat prior. How probable is it for each that the next customer will be satisfied? How probable is it that the true rate is above $0.9$? What does the model leave out?

<details>
<summary>Solution</summary>

By Laplace's rule the first has $11/12=0.917$ and the second $191/202=0.946$.

For the first the rate is $\mathrm{Beta}(11,1)$, and $P(p>0.9)=1-0.9^{11}=0.69$. For the second it is $\mathrm{Beta}(191,11)$, and a computer gives $0.992$. The perfect record is short, and short records are perfect quite easily: with a rate of $0.8$ it happens in $0.8^{10}=11$% of all cases.

The model takes every rating for an independent trial of an ordinary customer. Friends of the owner may have written the first ten, and annoyed people write more often than satisfied ones. No prior repairs that.

</details>

## 5. Fitting a proportion

A proportion has the mean $0.3$ and the variance $0.01$. Find $\alpha$ and $\beta$. Then try the variance $0.25$ with the same mean. What happens, and why can no proportion have such a variance?

<details>
<summary>Solution</summary>

From $m(1-m)/(\alpha+\beta+1)=0.01$ follows $\alpha+\beta=0.21/0.01-1=20$, so $\alpha=6$ and $\beta=14$.

With $0.25$ the sum would be $0.21/0.25-1=-0.16$, a negative number. The reason is not the beta distribution. For any variable between 0 and 1 we have $X^2\leq X$, so

```math
\mathrm{Var}(X)=E[X^2]-m^2\leq m-m^2=m(1-m) .
```

For $m=0.3$ no variance above $0.21$ is possible, and $0.21$ itself is reached only if $X$ is always 0 or 1. If a data set of proportions shows more, look for percentages mixed with fractions.

</details>

## 6. The range of a sample

Ten measurements are taken from a continuous distribution that nobody knows. Let $W$ be the share of the population between the smallest and the largest one. What is its mean? For $n$ measurements $W$ has the distribution $\mathrm{Beta}(n-1,2)$. How probable is it that ten measurements enclose at least 90% of the population? Give a reason for the $\mathrm{Beta}(n-1,2)$.

<details>
<summary>Solution</summary>

The shares below the measurements are ten uniform numbers. They divide the interval from 0 to 1 into 11 pieces with the same mean length. Between the smallest and the largest lie 9 of them, so the mean is $9/11=0.82$, the mean of $\mathrm{Beta}(9,2)$.

With $P(W>w)=1-nw^{n-1}+(n-1)w^n$ we get $1-10\cdot0.9^9+9\cdot0.9^{10}=0.264$. In three of four samples more than 10% of the population lie outside.

For the reason, bend the interval into a circle, with the point 0 as an additional random point. Then all 11 pieces play the same role. The sum of any 9 neighbouring pieces has the same distribution, also of the first 9. These reach from 0 to the 9th smallest number, which is $\mathrm{Beta}(9,10-9+1)$, or $\mathrm{Beta}(9,2)$.

</details>

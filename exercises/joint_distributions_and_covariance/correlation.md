# Correlation: Exercises

These problems belong to the note [Correlation](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/correlation.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/joint_distributions_and_covariance/correlation.ipynb).

## 1. Two judges

Two judges put five wines in order, from 1 (worst) to 5 (best):

| Wine | A | B | C | D | E |
|---|--:|--:|--:|--:|--:|
| Judge 1 | 1 | 2 | 3 | 4 | 5 |
| Judge 2 | 2 | 1 | 4 | 3 | 5 |

Calculate Pearson's $r$, Spearman's $r_s$ and Kendall's $\tau$. Why are two of them equal? What does $\tau$ say in plain words?

<details>
<summary>Solution</summary>

The deviations from the mean 3 are $-2,-1,0,1,2$ and $-1,-2,1,0,2$. Their products add up to $2+2+0+0+4=8$, and both sums of squares are 10. So $r=8/10=0.8$.

The data are already ranks, so Spearman's coefficient is the same calculation. The shortcut agrees: the differences are $\pm1$ four times and 0 once, and $1-6\cdot4/(5\cdot24)=0.8$.

Of the 10 pairs of wines, the judges disagree on two, A with B and C with D. So $\tau=(8-2)/10=0.6$. In plain words: if you pick two of these wines at random, both judges prefer the same one with probability 80%.

</details>

## 2. One point, two effects

(a) Calculate Pearson's $r$ and Spearman's $r_s$ for $x=1,2,3,4,5,6$ and $y=1,2,3,4,5,30$. (b) Four points lie at the corners of a square, $(0,0)$, $(0,1)$, $(1,0)$ and $(1,1)$. What is $r$? A fifth point $(10,10)$ is added. What is $r$ now?

<details>
<summary>Solution</summary>

(a) The means are $3.5$ and $7.5$. The products of the deviations add up to $77.5$, the squares to $17.5$ and $617.5$, so $r=77.5/\sqrt{17.5\cdot617.5}=0.746$. The order is the same in both rows, so $r_s=1$. The far point pulls $r$ down, because the points no longer lie on a line.

(b) For the square $r=0$. With the fifth point both means are $2.4$, the products add up to $101-5\cdot2.4^2=72.2$ and the squares to $102-5\cdot2.4^2=73.2$ for each variable. So $r=72.2/73.2=0.986$. Here the far point creates a correlation out of nothing.

One point can push $r$ in either direction. A correlation without a picture is a rumour.

</details>

## 3. Two slopes

A report on used cars gives $r=-0.8$ between age ($s_x=2$ years) and price ($s_y=10$ thousand euros). What share of the variation of the price does a line in age account for? What is the slope of the regression line for the price? A colleague says: "The price falls by 4 thousand per year, so a car that is 4 thousand cheaper is one year older on average." Is that right?

<details>
<summary>Solution</summary>

The share is $r^2=0.64$. The slope is the covariance divided by the variance of $x$:

```math
\frac{r\thinspace s_xs_y}{s_x^2}=r\frac{s_y}{s_x}=-0.8\cdot\frac{10}2=-4 .
```

For the other question, age has to be predicted from price, and the variance of the price stands in the denominator: $-0.8\cdot\frac2{10}=-0.16$ years per thousand euros. A car that is 4 thousand cheaper is $0.64$ years older on average, and not one year.

The product of the two slopes is $4\cdot0.16=0.64=r^2$. Only for $r=\pm1$ is one slope the inverse of the other. In all other cases each prediction is pulled towards its own mean.

</details>

## 4. The lowest gain the most

In a course every pupil is tested at the beginning ($X$) and at the end ($Y$). The teacher finds a correlation of $-0.71$ between the first score and the *gain* $Y-X$, and concludes that the course helps the weak most. Suppose that both scores are pure noise: independent, with the same variance. Which correlation would one expect between $X$ and $Y-X$?

<details>
<summary>Solution</summary>

By the rules for covariances,

```math
\mathrm{Cov}(X,Y-X)=\mathrm{Cov}(X,Y)-\mathrm{Var}(X)=-\sigma^2,\qquad \mathrm{Var}(Y-X)=2\sigma^2 .
```

So the correlation is $-\sigma^2/(\sigma\cdot\sqrt2\sigma)=-1/\sqrt2=-0.71$. This is exactly what the teacher found. $X$ appears in both quantities, once with a minus sign, and that is enough. Whoever had bad luck in the first test starts low and "gains".

If the two scores have the correlation $\rho$, the same calculation gives $-\sqrt{(1-\rho)/2}$, which is negative for every $\rho<1$. To see whether the course helps the weak more, compare with pupils who did not take it.

</details>

## 5. Noisy instruments

Two quantities have the correlation $0.8$. Neither can be measured exactly: each reading contains an additional independent error, whose variance is a quarter of the variance of the quantity itself. Which correlation do the readings have? Can the true correlation be recovered?

<details>
<summary>Solution</summary>

The errors are independent of everything, so they do not change the covariance. But they raise both variances from $\sigma^2$ to $1.25\thinspace\sigma^2$. The quotient becomes

```math
\frac{0.8\thinspace\sigma_X\sigma_Y}{\sqrt{1.25}\thinspace\sigma_X\cdot\sqrt{1.25}\thinspace\sigma_Y}=\frac{0.8}{1.25}=0.64 .
```

Errors of measurement always weaken a correlation on average, and more data do not help. With a million readings we would know very precisely that it is $0.64$.

One can undo the effect if the size of the errors is known. Measure the same objects twice: two readings of the same quantity have the correlation $1/1.25=0.8$, called the *reliability*. Dividing the observed correlation by the root of the product of both reliabilities gives $0.64/\sqrt{0.8\cdot0.8}=0.8$ again.

</details>

## 6. How many pairs?

You expect a correlation of about $0.3$. How large must $n$ be so that an observed $r=0.3$ is just significant at the 5% level (two-sided)? How well do you know the correlation then? What does this say about planning the study with this $n$?

<details>
<summary>Solution</summary>

We need $t=0.3\sqrt{(n-2)/(1-0.09)}$ to exceed the quantile $t_{0.975}$ with $n-2$ degrees of freedom, which is close to 2. Setting $t=2$ gives $n-2=4\cdot0.91/0.09=40.4$. Checking near this value with the exact quantiles:

| $n$ | $t$ | quantile |
|--:|--:|--:|
| 43 | 2.014 | 2.020 |
| 44 | 2.038 | 2.018 |

So 44 pairs are needed. Fisher's interval with $z=\frac12\ln\frac{1.3}{0.7}=0.310$ and the standard error $1/\sqrt{41}=0.156$ runs from $0.00$ to $0.55$. We would know little more than the sign.

And 44 is too few for a plan. If the true correlation is $0.3$, the observed one lies below $0.3$ in about half of all studies, so half of them would miss the 5% level. With 400 pairs the interval would run from $0.21$ to $0.39$.

</details>

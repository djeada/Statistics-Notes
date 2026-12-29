# Normal Distribution

Somebody aims at the centre of a target and misses it, a little to the left and a little too high. We know nothing about this person except two things. The horizontal error says nothing about the vertical error. And no direction is special: how likely a spot is depends only on its distance from the centre.

This seems far too little to conclude anything. Yet it leaves only one possible shape for the distribution of the horizontal error, the bell-shaped curve of the *normal distribution*. The astronomer John Herschel published the argument in 1850, and ten years later James Clerk Maxwell used it for the velocities of the molecules in a gas.

This note derives the curve from the two assumptions, uses it to fill bags of coffee, and shows how to notice that it is the wrong curve.

## The shape follows from two assumptions

Let $f$ be the density of the horizontal error $x$. By the second assumption the vertical error $y$ has the same density, because the two axes are only two directions. By the first assumption the errors are independent, so the density at the point $(x,y)$ is the product $f(x)f(y)$. By the second it depends only on the squared distance:

$$
f(x)f(y)=g(x^2+y^2) .
$$

For $y=0$ this says $f(x)f(0)=g(x^2)$. So $g$ is known as soon as $f$ is, and we can replace it. After division by $f(0)^2$,

$$
\frac{f(x)}{f(0)}\cdot\frac{f(y)}{f(0)}=\frac{f\bigl(\sqrt{x^2+y^2}\bigr)}{f(0)} .
$$

Products become sums when we take logarithms. Let $h(s)$ be the logarithm of $f/f(0)$ as a function of the squared distance $s$. Then the equation reads

$$
h(x^2)+h(y^2)=h(x^2+y^2) .
$$

Twice the squared distance gives twice the value of $h$, a third of it gives a third, and so on for all fractions. A continuous function with this property is a straight line through the origin, $h(s)=cs$. So $\ln\bigl(f(x)/f(0)\bigr)=cx^2$, or

$$
f(x)=f(0)\thinspace e^{cx^2} .
$$

The constant $c$ must be negative, since otherwise the area under the curve would be infinite. Let us write $c=-\frac1{2\sigma^2}$. That $\sigma$ will turn out to be the standard deviation is the reason for this form.

![Lines of equal density on a target for three error densities. For the exponential of minus the absolute value they are diamonds, for the exponential of minus the square circles, and for the fourth power rounded squares](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/normal_distribution_target.svg)

The picture shows what goes wrong with any other curve. If two independent errors follow another density, the lines of equal density are not circles, and one could tell from the hits how the axes were drawn. Only the square in the exponent hides them.

## Where π comes from

The number $f(0)$ is fixed by the condition that the total area is 1. For $\sigma=1$ we need

$$
I=\int_{-\infty}^\infty e^{-x^2/2}\thinspace dx .
$$

No combination of the usual functions has this integrand as its derivative. But we can go back to the target. The product $I\cdot I$ is the volume under the hill $e^{-(x^2+y^2)/2}$ over the whole plane, and this hill is round. Cut it into thin rings. The ring at the distance $r$ has the length $2\pi r$ and the height $e^{-r^2/2}$, so

$$
I^2=\int_0^\infty2\pi r\thinspace e^{-r^2/2}\thinspace dr=2\pi\Bigl[-e^{-r^2/2}\Bigr]_0^\infty=2\pi .
$$

The extra factor $r$ has made the integral easy. Hence $I=\sqrt{2\pi}\approx2.507$. The $\pi$ in the formula of the bell curve belongs to the circles on the target. Stretching the curve by $\sigma$ stretches the area by $\sigma$ as well, and moving the centre to $\mu$ changes nothing. The density of the normal distribution is therefore

$$
f(x)=\frac1{\sigma\sqrt{2\pi}}\thinspace e^{-(x-\mu)^2/(2\sigma^2)} .
$$

We write $X\sim N(\mu,\sigma^2)$. The second entry is the variance. Software usually wants the standard deviation instead: `norm(500, 4)` in SciPy is $N(500,16)$.

## Mean, variance and a function for all moments

Take first the *standard normal* variable $Z$ with $\mu=0$ and $\sigma=1$. Its density is called $\varphi$. The mean is 0, because $\varphi$ is symmetric and falls off so fast that the integral exists. For the variance, note that $\varphi'(z)=-z\varphi(z)$. Integration by parts gives

$$
E[Z^2]=\int z\cdot z\varphi(z)\thinspace dz=\Bigl[-z\varphi(z)\Bigr]_{-\infty}^\infty+\int\varphi(z)\thinspace dz=0+1 .
$$

Every normal variable is $X=\mu+\sigma Z$, a standard one stretched by $\sigma$ and moved by $\mu$. So its mean is $\mu$, its variance is $\sigma^2$, and the name we gave to the constant was right. The same step once more gives $E[Z^4]=3E[Z^2]=3$, the kurtosis with which others are compared.

The [moment-generating function](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/statistical_moments.md) needs no new integral either. In $E[e^{tZ}]$ the exponent is $tz-\frac{z^2}2=\frac{t^2}2-\frac{(z-t)^2}2$. The second part is a bell curve that has been moved to $t$, and its area is still 1. What remains is $E[e^{tZ}]=e^{t^2/2}$, and for $X$

$$
M(t)=e^{\mu t+\sigma^2t^2/2} .
$$

## What the parameters do

![Four normal densities. Changing the mean from 0 to 4 moves the curve, the standard deviation 0.5 makes it narrow and high, 2 makes it wide and low. Dots mark the points one standard deviation from the mean](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/normal_distribution_parameters.svg)

The mean $\mu$ moves the curve and $\sigma$ stretches it. Since the area stays 1, a curve that is twice as wide is half as high. Its peak is $0.399/\sigma$. For small $\sigma$ this is larger than 1, which is [allowed for a density](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/introduction_to_distributions.md).

One can see $\sigma$ in the picture. The dots mark the points $\mu\pm\sigma$. There the curve has 61% of its height, and there it changes from bending down to bending up, because the second derivative $(z^2-1)\varphi(z)$ is zero at $z=\pm1$. At two standard deviations 14% of the height is left.

Apart from the ruler, all these curves are the same. So a single function is enough for all probabilities, the distribution function $\Phi$ of the standard normal distribution:

$$
P(X\leq x)=\Phi\left(\frac{x-\mu}\sigma\right) .
$$

There is no elementary formula for $\Phi$. Computers calculate it numerically, often under the name of the *error function*: $\Phi(z)=\frac12\bigl[1+\mathrm{erf}(z/\sqrt2)\bigr]$. How to work with $\Phi$, with percentiles and with the 68-95-99.7 rule is the subject of the note on [z-scores](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/normal_curve_and_z_score.md).

## Filling bags of coffee

A machine fills bags labelled 500 g. The weights are normally distributed around a mean that we can set, with a standard deviation of 4 g that we cannot change. (The machine is made up.) If we set it to 505 g, how many bags are too light?

$$
P(X<500)=\Phi\left(\frac{500-505}4\right)=\Phi(-1.25)=0.106 .
$$

More than one bag in ten. Suppose that only 1% may be too light. We need the point below which 1% of the standard normal distribution lies, and this is $-2.326$. So

$$
\frac{500-\mu}4=-2.326,\qquad\mu=500+4\cdot2.326=509.3 .
$$

The owner gives away 9.3 g of coffee with every bag, not because the bags should be heavy but because they are not all equal.

![Two normal densities of bag weights, each with 1% of the area below 500 g. With a standard deviation of 4 g the mean must be 509.3 g, with 2 g it is 504.7 g](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/normal_distribution_bags.svg)

With a better machine that has a standard deviation of 2 g, a mean of 504.65 g is enough. This saves 4.65 g per bag, or 465 kg for every 100,000 bags. The scatter has a price, and now one can compare it with that of the machine.

```python
from scipy.stats import norm

print(f"{norm(505, 4).cdf(500):.4f}")
for sd in (4, 2):
    print(sd, round(500 - norm.ppf(0.01) * sd, 2))
```

```text
0.1056
4 509.31
2 504.65
```

## Sums stay normal

Ten bags are packed into a box. What is the distribution of the total weight?

Once more the target gives the answer without calculation. Let $X$ and $Y$ be independent and standard normal, the two errors of a dart. Turn the axes by an angle $\alpha$. The position of the dart along the turned axis is $X\cos\alpha+Y\sin\alpha$. Since no direction is special, this is again a standard normal variable. Now any combination $aX+bY$ is of this form up to the factor $\sqrt{a^2+b^2}$, because $a/\sqrt{a^2+b^2}$ and $b/\sqrt{a^2+b^2}$ are the cosine and the sine of some angle. Therefore

$$
aX+bY\sim N(0,a^2+b^2) .
$$

That variances of independent variables add up is always true. What is special here is that the *shape* stays the same. Two dice of the same kind already give a sum that is not distributed like a die.

For the box, the standard deviation is $\sqrt{10}\cdot4=12.6$ g and not $40$ g. If the law cared only about whole boxes, it would be enough to fill $5{,}000+2.326\cdot12.6=5{,}029$ g into each, 502.9 g per bag. All this holds only for independent bags. If the machine drifts during the day, neighbouring bags are too light together, and the errors do not cancel.

## Why it turns up so often

The target is one reason for the bell curve. It is not the most common one. The [central limit theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md) says that the sum of many small independent influences is nearly normal, whatever the distribution of the single influence. A body height, a measuring error or a sample mean is such a sum, at least roughly. This is why the curve is so useful in statistics. Even when the data are not normal, their mean often nearly is.

Carl Friedrich Gauss came to the curve in 1809 by a third way, and it is also named after him. He asked for which distribution of errors the arithmetic mean of several measurements is the most plausible value of the measured quantity. There is only one, this one. Read backwards, this is a warning. Where errors are not normal, the mean need not be the best summary.

## Making normal numbers

A computer supplies random numbers that are [uniform](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/uniform_distribution.md) between 0 and 1. We can turn them into hits on the target. The direction is easy, a uniform angle between 0 and $2\pi$. For the distance $R$, the ring integral from above, taken from $r$ to infinity and divided by $2\pi$, gives

$$
P(R>r)=e^{-r^2/2} .
$$

Set this equal to a uniform number $U$ and solve for $r$: $R=\sqrt{-2\ln U}$. The two coordinates of the point are independent standard normal numbers. This is the *Box-Muller method*.

```python
import numpy as np

rng = np.random.default_rng(2)
r = np.sqrt(-2 * np.log(1 - rng.random(200_000)))
angle = 2 * np.pi * rng.random(200_000)
x, y = r * np.cos(angle), r * np.sin(angle)
print(f"sd {x.std():.3f}, correlation {np.corrcoef(x, y)[0, 1]:.3f}")
print(f"|x| < 1: {np.mean(abs(x) < 1):.3f}, distance < 1: {np.mean(r < 1):.3f}")
```

```text
sd 1.002, correlation 0.002
|x| < 1: 0.683, distance < 1: 0.394
```

(`1 - rng.random()` avoids the logarithm of 0.) The last line is worth a thought. The horizontal error is smaller than one standard deviation in 68% of all throws, but only 39% of the darts lie within one standard deviation of the centre. In the plane both coordinates have to be small. With more dimensions this becomes rarer still.

## Its relatives

Several distributions are made from normal variables. If $X$ is normal, $e^X$ is [log-normal](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/log_normal_distribution.md). A sum of $k$ squares of independent standard normal variables has the [chi-square distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/chi_square_distribution.md) with $k$ degrees of freedom. For $k=2$ this is $R^2$, and $R^2/2$ is [exponential](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/exponential_distribution.md) with rate 1, as the formula for $P(R>r)$ shows. Dividing a normal variable by an estimate of its standard deviation leads to [Student's t](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md).

## When it is the wrong model

*The tails are too thin.* A normal variable practically never strays far from its mean. Many real quantities do. The table compares the normal distribution with a Student distribution (3 degrees of freedom) that has the same mean and variance.

| more than ... standard deviations from the mean | normal | heavy-tailed |
|--:|--:|--:|
| 2 | one in 22 | one in 25 |
| 3 | one in 370 | one in 72 |
| 4 | one in 16,000 | one in 160 |
| 5 | one in 1.7 million | one in 310 |

Up to two standard deviations one can hardly tell them apart. At five the answers differ by a factor of more than 5,000. If a daily value lies five standard deviations from the mean, the normal model speaks of an event that happens once in nearly 5,000 years. It is far more likely that the model is wrong.

*The quantity is skewed.* Incomes, claims and waiting times cannot be negative and have a long tail to the right. If the standard deviation is about as large as the mean, a normal model gives negative values a probability of 16%.

*There are limits, or several groups.* A score cannot exceed the maximum, and the weights from two machines with different means form two humps instead of one.

A good way to check is the *quantile plot* (Q-Q plot). Sort the data and plot them against the values that a perfect normal sample of this size would have. For normal data the points follow a straight line, with $\sigma$ as its slope and $\mu$ as its height at 0.

![Quantile plots of three simulated samples of 200. Normal data follow the line, right-skewed data form an arc that lies above the line at both ends, and heavy-tailed data leave the line downwards on the left and upwards on the right](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/random_variables_and_distributions/normal_distribution_qq.svg)

A histogram shows the middle of the data well, where nearly all bell-like curves look alike. The quantile plot shows the ends, where they differ. Do not worry about small deviations of the outermost points, though. Even in the normal sample on the left they stray.

How much a deviation matters depends on the question. For the mean of 200 values, the central limit theorem forgives a lot. For the bags of coffee, where the answer comes from the tail of a single value, it forgives nothing. There one should count the bags that are too light instead of trusting the formula.

## Questions

**1.** Scores in a test run from 0 to 100. In group A the mean is 70 and in group B it is 90, both with a standard deviation of 10. Is the normal model usable? What does it say about scores above 85 in group A?

<details>
<summary>Answer</summary>

In group A, 85 is 1.5 standard deviations above the mean, and $1-\Phi(1.5)=0.067$. The model gives scores above 100 a probability of $1-\Phi(3)=0.0013$, which does no harm. In group B it gives them $1-\Phi(1)=0.16$. One pupil in six would have an impossible score, so the model is useless there. The real distribution has to pile up below 100 and is skewed to the left.

</details>

**2.** Two bags from the machine with standard deviation 4 g are compared. How likely do their weights differ by more than 10 g?

<details>
<summary>Answer</summary>

The difference is normal with mean 0 and variance $16+16=32$, so its standard deviation is 5.66 g. Then $10/5.66=1.77$ and the probability is $2\cdot\Phi(-1.77)=0.077$. It does not depend on how the mean is set. Note that variances are added even for a difference.

</details>

**3.** Another player scatters twice as much sideways as up and down. The two errors are independent, and each is normal. Which of Herschel's assumptions fails? Does this contradict the derivation?

<details>
<summary>Answer</summary>

The second. Directions are no longer equal, and the lines of equal density are ellipses. There is no contradiction. The derivation says that the two assumptions *lead* to normal errors, not that normal errors need them. After measuring the sideways error in a unit twice as large, the circles are back.

</details>

**4.** Half of the bags come from a machine set to 500 g and half from one set to 520 g, both with a standard deviation of 4 g. All bags together have the mean 510 g and the standard deviation 10.8 g. How many weigh between 508 and 512 g, and what would a normal model say?

<details>
<summary>Answer</summary>

For the first machine these limits are 2 and 3 standard deviations above the mean, which gives $\Phi(3)-\Phi(2)=0.021$. By symmetry it is the same for the second, so 2% of all bags. A normal distribution with mean 510 and standard deviation 10.8 gives $2\Phi(0.186)-1=0.15$, seven times as much. The most "average" weight is one of the rarest. Mixing two normal *populations* is not the same as adding two normal *variables*, and only the sum is normal.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/random_variables_and_distributions/normal_distribution.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/normal_distribution.ipynb).

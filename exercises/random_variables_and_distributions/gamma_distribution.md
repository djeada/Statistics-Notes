# Gamma Distribution: Exercises

These problems belong to the note [Gamma Distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/gamma_distribution.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/gamma_distribution.ipynb). As in the note, $\mathrm{Gamma}(\alpha,\lambda)$ has the shape $\alpha$ and the *rate* $\lambda$.

## 1. Two spare bulbs

A lamp uses one bulb at a time. The bulbs have independent exponential lifetimes with a mean of 4 months, and there are two spare ones, three bulbs in all. What is the distribution of the time until the lamp stays dark? Find its mean, its standard deviation and the probability that the lamp shines for more than a year.

<details>
<summary>Solution</summary>

The time is the sum of three exponential times with the rate $\frac14$, so it is $\mathrm{Gamma}(3,\frac14)$. The mean is $3\cdot4=12$ months, the standard deviation $\sqrt3\cdot4=6.9$ months.

More than 12 months means that fewer than three bulbs fail in a year. The number of failures is Poisson with the mean $12/4=3$:

```math
e^{-3}\left(1+3+\frac92\right)=8.5\thinspace e^{-3}=0.423 .
```

It is less than one half although the year is exactly the mean, because the distribution is skewed to the right.

</details>

## 2. Two numbers give two parameters

The time for a repair has a mean of 10 days and a variance of 20. Find the matching gamma distribution and write the call in SciPy. Another person writes `gamma(5, 0.5)`. What does he get?

<details>
<summary>Solution</summary>

$\alpha=10^2/20=5$ and $\lambda=10/20=\frac12$. SciPy needs the scale $1/\lambda=2$, so the call is `gamma(5, scale=2)`.

In `gamma(5, 0.5)` the second number is a shift, and the scale stays 1. The mean is then $5.5$ and the variance 5. Printing the mean and the variance takes one line and would have shown the mistake.

</details>

## 3. The bus comes, or the ferry leaves

At bus stop A the wait is exponential with a mean of 10 minutes. At B it is $\mathrm{Gamma}(4,\thinspace0.4)$, which has the same mean. Where is a wait of more than 20 minutes more probable? And one of less than 2 minutes? You have an appointment and can afford 20 minutes. Which stop do you choose?

<details>
<summary>Solution</summary>

More than 20 minutes: at A $e^{-2}=0.135$, at B, with $\lambda t=8$, $e^{-8}(1+8+32+85.33)=0.042$.

Less than 2 minutes: at A $1-e^{-0.2}=0.181$, at B, with $\lambda t=0.8$, $1-e^{-0.8}(1+0.8+0.32+0.0853)=0.009$.

With an appointment B is better, since the large values are rarer there. Who only hopes to be lucky goes to A. The standard deviations are 10 and 5 minutes. The mean alone would have called the two stops equal.

</details>

## 4. Adding what does not fit

"Two steps of a process take $\mathrm{Gamma}(2,1)$ and $\mathrm{Gamma}(2,\frac14)$ days, independently. So together they take $\mathrm{Gamma}(4,\cdot)$." What is wrong? Find the mean and the variance of the sum, and the gamma distribution with the same two numbers. Why is its shape so far below 4?

<details>
<summary>Solution</summary>

Shapes may be added only if the rates are equal. Here the first step runs on a scale of 1 day and the second on a scale of 4 days.

Means and variances can always be added for independent parts. The means are 2 and 8, together 10, and the variances 2 and 32, together 34. The gamma distribution with these two numbers has $\alpha=100/34=2.9$ and $\lambda=10/34=0.29$. It is an approximation and not the true distribution of the sum.

The second step has nearly all of the scatter, and it has only the shape 2. The short first step can hardly balance it. A sum becomes regular only if many parts of *similar* size are added.

</details>

## 5. The peak and the mean

Show that for $\alpha>1$ the density $f(x)=\frac{\lambda^\alpha}{\Gamma(\alpha)}x^{\alpha-1}e^{-\lambda x}$ is highest at $(\alpha-1)/\lambda$. How far is this from the mean? Is the distance important if $\alpha=2$, and if $\alpha=100$?

<details>
<summary>Solution</summary>

The logarithm has its maximum at the same place, and it is easier: $\ln f(x)=(\alpha-1)\ln x-\lambda x+\text{const}$. The derivative $\frac{\alpha-1}x-\lambda$ is positive before $x=(\alpha-1)/\lambda$ and negative after it.

The mean is $\alpha/\lambda$, so the distance is always $1/\lambda$. Compare it with the standard deviation $\sqrt\alpha/\lambda$. The ratio is $1/\sqrt\alpha$: $0.71$ for $\alpha=2$ and $0.1$ for $\alpha=100$. With a large shape the peak and the mean are practically the same place, as with a normal curve.

</details>

## 6. The square of a normal variable

Let $Z$ be standard normal. Show that $Z^2$ has the distribution $\mathrm{Gamma}(\frac12,\frac12)$. Which value of $\Gamma(\frac12)$ follows? What is the distribution of $Z_1^2+Z_2^2$ for two independent ones, and where have you seen it?

<details>
<summary>Solution</summary>

For $y>0$ we have $P(Z^2\leq y)=2\Phi(\sqrt y)-1$. The derivative with respect to $y$ is

```math
2\varphi(\sqrt y)\cdot\frac1{2\sqrt y}=\frac1{\sqrt{2\pi}}\thinspace y^{-1/2}e^{-y/2} .
```

This is the gamma density with shape $\frac12$ and rate $\frac12$, whose constant is $\left(\frac12\right)^{1/2}/\Gamma(\frac12)$. Comparing with $1/\sqrt{2\pi}$ gives $\Gamma(\frac12)=\sqrt\pi$.

For two independent squares the shapes are added, as the rates are equal: $\mathrm{Gamma}(1,\frac12)$, an exponential distribution with mean 2. So $P(Z_1^2+Z_2^2>r^2)=e^{-r^2/2}$, the formula for the distance of a dart from the center.

</details>

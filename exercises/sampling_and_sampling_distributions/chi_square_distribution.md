# Chi-Square Distribution: Exercises

These problems belong to the note [Chi-Square Distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/chi_square_distribution.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/sampling_and_sampling_distributions/chi_square_distribution.ipynb).

## 1. A robot that misses

A robot places a component on a circuit board. Its errors to the right and upwards are independent and normal with mean 0 and standard deviation 0.1 mm. What is the probability that the component lands more than 0.25 mm from its target? Which radius contains 99% of all components? (For two degrees of freedom the chi-square distribution is exponential, $P(Q>q)=e^{-q/2}$.)

<details>
<summary>Solution</summary>

Let $X$ and $Y$ be the two errors. The squared distance divided by $\sigma^2$ is the sum of two squared standard normal variables, $Q=(X^2+Y^2)/0.1^2\sim\chi^2(2)$. A distance of 0.25 mm means $Q=2.5^2=6.25$, so the probability is

```math
P(Q>6.25)=e^{-3.125}=0.044 .
```

It would be a mistake to look up "2.5 standard deviations" in the normal table. That gives 0.012, the probability for an error in one fixed direction. In the plane there are more ways to be far away.

For the radius $r$, solve $e^{-r^2/(2\cdot0.01)}=0.01$. This gives $r=0.1\sqrt{-2\ln0.01}=0.30$ mm.

</details>

## 2. Pink flowers

A seed company promises red, pink and white flowers in the ratio 1 : 2 : 1. Of 80 plants (invented numbers) 28 are red, 34 pink and 18 white. Test the promise. A gardener then puts red and pink together as "colored" and tests 62 colored against 18 white plants. Compare the results.

<details>
<summary>Solution</summary>

The expected counts are 20, 40 and 20, so

```math
\frac{(28-20)^2}{20}+\frac{(34-40)^2}{40}+\frac{(18-20)^2}{20}=3.2+0.9+0.2=4.3 .
```

Three categories leave 2 degrees of freedom, and $P(\chi^2(2)\geq4.3)=e^{-2.15}=0.12$. Deviations of this size occur in one of eight or nine such experiments even if the promise holds. That is no good reason to complain.

For the gardener 60 and 20 are expected. His statistic is $4/60+4/20=0.27$ with 1 degree of freedom, and the p-value is 0.61. Nearly all of the deviation was between red and pink, eight too many of one and six too few of the other. By putting them together he has hidden it. Which categories are used must be decided by the question, before looking at the counts.

</details>

## 3. The bus company's promise

A bus company promises that the arrival times of its buses scatter around the timetable with a standard deviation of 4 minutes. A passenger writes down 21 arrivals and finds $s=5$ minutes. The 0.95 quantile of $\chi^2(20)$ is 31.41. The company replies: "The test does not reject at the 5% level, so the promise has been kept." Check the calculation and the conclusion. The quantiles for a 95% interval are 9.59 and 34.17.

<details>
<summary>Solution</summary>

The statistic is $20\cdot25/16=31.25$. It is just below 31.41, and the p-value is 0.052. So the calculation is right, by a hair.

The conclusion is not. The interval for the true standard deviation goes from

```math
\sqrt{\frac{500}{34.17}}=3.8\quad\text{to}\quad\sqrt{\frac{500}{9.59}}=7.2\text{ minutes}.
```

The promised 4 minutes lie near its lower end, and 7 minutes would fit the data too. Twenty-one arrivals cannot separate these cases. A fair answer is that the data speak rather against the promise, but not strongly enough, and that more arrivals should be written down. One must also ask whether they are independent. If they all come from one rainy week, they are not.

</details>

## 4. Adding and subtracting

Let $U\sim\chi^2(3)$ and $V\sim\chi^2(4)$ be independent. Explain without a formula why $U+V\sim\chi^2(7)$. A student continues: "And $V-U\sim\chi^2(1)$." Give two reasons why this is impossible.

<details>
<summary>Solution</summary>

$U$ is distributed like the sum of three independent squared standard normal variables and $V$ like the sum of four others. Together these are seven independent squares.

The difference can be negative, for example when $U=5$ and $V=2$, but a sum of squares cannot. The variance does not fit either. Variances of independent variables add up even when the variables are subtracted, so $\mathrm{Var}(V-U)=8+6=14$, while $\chi^2(1)$ has the variance 2. Only the mean, $4-3=1$, agrees.

Subtraction does work when one sum of squares is a *part* of the other. If $W=U+V$ and $U$ consists of three of its seven squares, then $W-U=V$ has 4 degrees of freedom. This happened in the note, where the square for the mean was taken away from the sum of all squares.

</details>

## 5. Calls at a small office

In eight hours an office received 3, 7, 2, 9, 4, 5, 1 and 9 calls. If the calls came at random with a constant rate, each count would follow a Poisson distribution. For a Poisson distribution the variance equals the mean. This suggests to compare

$$
D=\frac{\sum_i(x_i-\bar x)^2}{\bar x}
$$

with $\chi^2(7)$. Calculate $D$, and show that it is Pearson's statistic for the question whether the calls are spread evenly over the eight hours.

<details>
<summary>Solution</summary>

There were 40 calls, $\bar x=5$, and the squared deviations are $4,4,9,16,1,0,16,16$ with the sum 66. So $D=66/5=13.2$ and $P(\chi^2(7)\geq13.2)=0.067$. The counts vary almost twice as much as expected ($13.2/7=1.9$), a hint that the rate changes during the day, but not a proof.

If the 40 calls fall into eight equally likely hours, the expected count of each hour is $40/8=5=\bar x$. Pearson's statistic is $\sum(O_i-E_i)^2/E_i$ with $O_i=x_i$ and $E_i=\bar x$, which is $D$. Eight categories with a fixed total leave 7 degrees of freedom. The two views agree: the counts have lost one degree of freedom because the mean was estimated from them.

</details>

## 6. The standard error of a standard deviation

In many tables one finds the rule $\mathrm{SE}(S)\approx\sigma/\sqrt{2(n-1)}$ for normal data. Derive it from $\mathrm{Var}(S^2)=2\sigma^4/(n-1)$. How many observations are needed so that $s$ lies within 10% of $\sigma$ with probability 95%?

<details>
<summary>Solution</summary>

For a large sample $S$ is close to $\sigma$. Then

```math
S^2-\sigma^2=(S-\sigma)(S+\sigma)\approx2\sigma(S-\sigma),
```

so $S-\sigma\approx(S^2-\sigma^2)/(2\sigma)$. The standard error is divided by the same factor:

```math
\mathrm{SE}(S)\approx\frac{1}{2\sigma}\cdot\sigma^2\sqrt{\frac{2}{n-1}}=\frac{\sigma}{\sqrt{2(n-1)}} .
```

For 95% we want $1.96/\sqrt{2(n-1)}=0.1$, which gives $n-1=1.96^2/0.02=192$ and $n=193$. The mean of the same 193 values has the standard error $\sigma/\sqrt{193}=0.072\sigma$, which is even larger than the $0.051\sigma$ of $S$. A spread is not harder to estimate than a mean. But an error of 10% is a small demand for a mean of 250 g with $\sigma=2$ g, and a severe one for $\sigma$ itself.

</details>

## 7. Where 67% comes from

For data that are not normal, $\mathrm{Var}(S^2)\approx(\kappa-1)\sigma^4/n$ in large samples, with the kurtosis $\kappa$. The 95% interval for $\sigma$ from the chi-square distribution believes in $2\sigma^4/n$. Which share of these intervals contains $\sigma$ when $n$ is very large? Calculate it for exponential data ($\kappa=9$), for a distribution with $\kappa=6$, and for uniform data ($\kappa=1.8$).

<details>
<summary>Solution</summary>

In large samples $S^2$ is nearly normal around $\sigma^2$. The interval reaches 1.96 *believed* standard errors to each side. One true standard error is $\sqrt{(\kappa-1)/2}$ believed ones. So the interval reaches only $1.96/\sqrt{(\kappa-1)/2}$ true standard errors, and the coverage is the area of the normal curve within that distance.

| $\kappa$ | Factor $\sqrt{(\kappa-1)/2}$ | Reach in true SE | Coverage |
| ---: | ---: | ---: | ---: |
| 9 | 2 | 0.98 | 67.3% |
| 6 | 1.58 | 1.24 | 78.5% |
| 1.8 | 0.63 | 3.10 | 99.8% |

The sample size has canceled. That is why more data do not help here. The true and the believed standard error shrink together, and their ratio stays wrong for ever.

</details>

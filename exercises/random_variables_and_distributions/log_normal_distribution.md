# Log-Normal Distribution: Exercises

These problems belong to the note [Log-Normal Distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/log_normal_distribution.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/log_normal_distribution.ipynb). As in the note, $\mu$ and $\sigma$ belong to the logarithm.

## 1. Time for an answer

The time a support team needs for an answer is log-normal with $\mu=2$ and $\sigma=0.5$, in hours. Find the median, the mean and the peak of the density, and the probability of more than 12 hours. Below which time are 95% of all answers?

<details>
<summary>Solution</summary>

The median is $e^2=7.39$ hours, the mean $e^{2+0.125}=8.37$ and the peak $e^{2-0.25}=5.75$. As always here, the peak comes before the median and the median before the mean.

For 12 hours, $z=(\ln12-2)/0.5=0.970$, and the probability is $0.166$. The quantile is $e^{2+0.5\cdot1.645}=16.8$ hours.

</details>

## 2. From mean and variance to the parameters

A positive quantity has the mean 10 and the variance 20. Find $\mu$ and $\sigma$ of the matching log-normal distribution. A colleague takes $\mu=\ln10$ and $\sigma=\ln\sqrt{20}$. Which mean does his distribution have?

<details>
<summary>Solution</summary>

From $\mathrm{Var}(X)=(e^{\sigma^2}-1)E[X]^2$ follows

```math
\sigma^2=\ln\left(1+\frac{20}{100}\right)=0.182,\qquad\sigma=0.427,\qquad\mu=\ln10-\frac{\sigma^2}2=2.211 .
```

The median is $10/\sqrt{1.2}=9.13$.

The colleague has $\sigma=1.498$ and the mean $10\cdot e^{1.122}=30.7$, three times too large. The logarithm of a mean is not the mean of the logarithms, and for the standard deviation the rule fails even more: change the unit, and $\ln\sqrt{20}$ becomes another number, while $\sigma$ must stay the same.

</details>

## 3. Two factors

The yearly growth factors of two stages of a process are independent and log-normal, the first with $\mu=1$, $\sigma=0.3$, the second with $\mu=0.5$, $\sigma=0.4$. What is the distribution of the product, and what are its median and its mean? And what of the *quotient*, first divided by second?

<details>
<summary>Solution</summary>

The logarithms are added. $\ln(X_1X_2)$ is normal with the mean $1.5$ and the variance $0.09+0.16=0.25$, so the product is log-normal with $\sigma=0.5$. The median is $e^{1.5}=4.48$ and the mean $e^{1.625}=5.08$.

For the quotient the logarithms are subtracted. The mean is $0.5$, but the variances are still *added*, to $0.25$. The median is $e^{0.5}=1.65$ and the mean $e^{0.625}=1.87$. This is not the quotient of the means, $e^{1.045}/e^{0.58}=1.59$.

</details>

## 4. Plus or minus

A paper reports the concentration of a substance in the blood as "20 ± 30 units (mean and standard deviation, 50 patients)". What is odd about it? Assume that the values are log-normal and give a better description, with an interval that contains about two thirds of the patients.

<details>
<summary>Solution</summary>

"One standard deviation below the mean" would be $-10$, and no concentration is negative. A standard deviation above the mean, for a positive quantity, means a long tail on the right.

With the log-normal model, $\sigma^2=\ln(1+900/400)=1.179$, so $\sigma=1.086$. The median is $20\cdot e^{-0.589}=11.1$ units. The factor for one standard deviation is $e^{1.086}=2.96$, so about two thirds of the patients lie between $11.1/2.96=3.7$ and $11.1\cdot2.96=32.9$ units.

This is only as good as the assumption. The authors could simply have given the median and two quartiles, which need no model.

</details>

## 5. Twenty small errors

Each of 20 independent steps changes a quantity by a random factor, either $1.1$ or $0.9$, with equal probability. What are the mean and the median of the final value, starting from 100? In how many cases is it below 100? Someone says: "Up and down by the same 10%, so nothing changes on average." Is he right?

<details>
<summary>Solution</summary>

The mean factor of a step is 1, and for independent steps the means are multiplied. So the mean stays 100, and in this sense he is right.

The median belongs to 10 steps up and 10 down: $100\cdot(1.1\cdot0.9)^{10}=100\cdot0.99^{10}=90.4$. With 11 steps up it is $110.5$. So the value is above 100 only if at least 11 of 20 steps go up. That has the probability $0.412$, and in 58.8% of the cases the value is below 100.

The same percentage up and down is not the same step on the logarithmic scale: $\ln1.1=0.095$ and $\ln0.9=-0.105$. After a loss of 10% one needs a gain of 11.1% to be back.

</details>

## 6. The average of the logarithms

You compare two treatments with log-normal results. For A the logarithms have the mean 3 and the standard deviation $0.2$, for B the mean $2.9$ and the standard deviation $0.8$. A test on the logarithms says that A gives higher values. A second person compares the averages of the raw data and says B. Who is right?

<details>
<summary>Solution</summary>

Both, for different questions. The medians are $e^3=20.1$ and $e^{2.9}=18.2$, so A is ahead. The means are $e^{3.02}=20.5$ and $e^{2.9+0.32}=25.0$, so B is ahead.

Take one patient from each group. $\ln A-\ln B$ is normal with the mean $0.1$ and the variance $0.04+0.64=0.68$, so A is higher with probability $\Phi(0.1/0.825)=0.548$.

If the values are costs, the budget needs the means, and B is the more expensive one. If it matters what happens to a typical patient, the medians count. A test on logarithms compares means of logarithms. That is a statement about means of the raw values only if both groups have the same $\sigma$, because then the factor $e^{\sigma^2/2}$ is the same and cancels.

</details>

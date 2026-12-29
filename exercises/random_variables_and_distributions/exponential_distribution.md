# Exponential Distribution: Exercises

These problems belong to the note [Exponential Distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/exponential_distribution.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/exponential_distribution.ipynb).

## 1. Eight months on average

The lifetime of a sensor is exponential with a mean of 8 months. Find the probability that it lasts longer than 12 months, the median, and the time by which 90% of all sensors have failed. A sensor has lasted 5 months. How probable are another 10?

<details>
<summary>Solution</summary>

The rate is $\lambda=\frac18$ per month. $P(X>12)=e^{-12/8}=0.223$. The median is $8\ln2=5.5$ months. For the last one, $e^{-t/8}=0.1$ gives $t=8\ln10=18.4$ months.

The 5 months do not matter, so the answer is $e^{-10/8}=0.287$, the same as for a new sensor. Half of the sensors fail within 5.5 months, although the mean is 8. The slowest tenth needs more than 18 and pulls the mean up.

</details>

## 2. Two parts

A device has two parts with independent exponential lifetimes, with means of 2 and 3 years. It stops when the first part fails. Find the mean lifetime of the device and the probability that it survives one year. How probable is it that the first part (mean 2) is the one that fails? How long does it take on average until both have failed?

<details>
<summary>Solution</summary>

The rates are $\frac12$ and $\frac13$ and add up to $\frac56$. The mean lifetime is $\frac65=1.2$ years, and the device survives a year with probability $e^{-5/6}=0.435$.

For the first part to fail first, it must fail at some time $t$ while the other still works:

```math
\int_0^\infty\frac12e^{-t/2}\cdot e^{-t/3}\thinspace dt=\frac{1/2}{5/6}=0.6 .
```

So each part fails first in proportion to its rate. After the first failure the other part starts anew, because it has no memory. That takes 3 years on average if the first part has failed and 2 otherwise: $1.2+0.6\cdot3+0.4\cdot2=3.8$ years.

</details>

## 3. A disk for 114 years

A data sheet says about a hard disk: "mean time between failures 1,000,000 hours". That is 114 years. How many of 1,000 such disks fail in a year? Does the sheet promise that a disk lasts for 114 years?

<details>
<summary>Solution</summary>

A year has 8,760 hours, so the probability of a failure is $1-e^{-0.00876}=0.0087$. Of 1,000 disks between 8 and 9 fail per year on average.

Nobody has watched a disk for 114 years. Such numbers come from running very many disks for a short time and dividing the total hours by the number of failures. That gives the *rate* in the first years. Only if the rate stayed the same for ever would the mean life be 114 years. A real disk wears out after some years, and its rate goes up. The number is useful for planning spare parts and useless as a lifetime.

</details>

## 4. A guarantee

A device has a mean lifetime of 5 years. The maker wants to replace broken devices free of charge, but at most 5% of them. How long can the guarantee be if the lifetime is exponential? And if the device ages, with $P(X>t)=e^{-(t/5.6)^3}$, which also has a mean of 5 years?

<details>
<summary>Solution</summary>

Exponential: $1-e^{-t/5}=0.05$ gives $t=-5\ln0.95=0.256$ years, about 3 months.

With ageing: $(t/5.6)^3=-\ln0.95=0.0513$, so $t=5.6\cdot0.3715=2.08$ years.

The mean is the same and the guarantee eight times as long. Without memory, failures begin at full rate on the first day. A device that ages hardly ever fails early, and its failures gather around the 5 years. For a guarantee the beginning of the distribution matters, and the mean says nothing about it.

</details>

## 5. Three kinds of gaps

Three shops recorded the time between customers. All have a mean of 10 minutes. The standard deviations are 3, 10 and 25 minutes. Which one could be a Poisson process? What might happen in the other two?

<details>
<summary>Solution</summary>

For an exponential distribution the standard deviation is as large as the mean, so only the second fits. (Equality is necessary and not sufficient. A plot of $\ln S(t)$ would tell more.)

A standard deviation of 3 means that the gaps are regular: customers with appointments, for example, or people who come with a bus that runs every ten minutes. Here the next one really is "due" after a while.

A standard deviation of 25 means many tiny gaps and a few huge ones. Customers come in groups, or busy hours alternate with quiet ones, as in the last part of the note. Here a long wait is a sign of an even longer one.

</details>

## 6. Customers who buy

Customers arrive as a Poisson process with 3 per hour. Each buys something with probability $0.4$, independently of the others. How probable is half an hour without a customer? And without a sale? What is the distribution of the time until the next sale?

<details>
<summary>Solution</summary>

No customer in half an hour: $e^{-1.5}=0.223$.

For sales, go back to small time steps. In a short time $dt$ a customer comes with probability $3\thinspace dt$ and buys with $0.4$, so there is a sale with probability $1.2\thinspace dt$, independently of all other steps. That is the description of a Poisson process with the rate $1.2$ per hour. So the time until the next sale is exponential with a mean of 50 minutes, and half an hour without a sale has the probability $e^{-0.6}=0.549$.

It also shows that a *random number* of exponential gaps, stopped by a coin without memory, adds up to an exponential time again. A fixed number of gaps does not.

</details>

## 7. From the hazard to the distribution

The hazard rate is $h(t)=f(t)/S(t)$. Show that it determines the distribution through $S(t)=e^{-\int_0^th(s)\thinspace ds}$. What follows for a constant hazard, and what for $h(t)=t$? You have met the second one at a dartboard.

<details>
<summary>Solution</summary>

Since $f=-S'$, the hazard is $-S'/S$, the derivative of $-\ln S$. Integrate from 0, where $S(0)=1$ and $\ln S(0)=0$:

```math
-\ln S(t)=\int_0^th(s)\thinspace ds .
```

For a constant $\lambda$ this gives $S(t)=e^{-\lambda t}$. So the exponential distribution is the only one with a constant hazard, another way of saying that it is the only one without memory.

For $h(t)=t$ we get $S(t)=e^{-t^2/2}$. This is the distance of a dart from the center when both errors are standard normal, in the note on the [normal distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/normal_distribution.md). A lifetime of this kind belongs to something that wears out at a steady pace.

</details>

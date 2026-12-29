# Normal Distribution: Exercises

These problems belong to the note [Normal Distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/normal_distribution.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/normal_distribution.ipynb).

## 1. Shaft and hole

The diameter of a shaft is $N(19.90,\thinspace0.03^2)$ and that of the hole $N(20.00,\thinspace0.04^2)$, in millimeters and independent. How often does a random shaft not fit into a random hole? The factory can halve one of the two standard deviations. Which one, and what does it gain?

<details>
<summary>Solution</summary>

The gap, hole minus shaft, is normal with the mean $0.10$ and the variance $0.0016+0.0009=0.0025$, so its standard deviation is $0.05$. The shaft does not fit if the gap is negative:

```math
\Phi\left(\frac{0-0.10}{0.05}\right)=\Phi(-2)=0.023 .
```

Halving the scatter of the hole leaves $\sqrt{0.0004+0.0009}=0.0361$ and $\Phi(-2.77)=0.0028$. Halving that of the shaft leaves $\sqrt{0.0016+0.000225}=0.0427$ and $\Phi(-2.34)=0.0096$. Since variances are added, the larger one dominates, and that is where improvement pays.

</details>

## 2. Eight in the elevator

An elevator carries 680 kg and has a sign "8 persons". Weights are normal with mean 78 kg and standard deviation 14 kg. How often are 8 random people too heavy? And 7? When would you not trust these numbers?

<details>
<summary>Solution</summary>

Eight people weigh 624 kg on average with a standard deviation of $\sqrt8\cdot14=39.6$ kg. The limit is $56/39.6=1.41$ standard deviations above, and the probability is $0.079$. For seven people the mean is 546, the standard deviation 37.0 and the z-score $3.62$. The probability falls to $0.00015$. One person less is a small change of the mean and a huge one of the tail.

The calculation needs independent people. A rugby team enters together, and so does a school class. Then the weights go up or down together, and the variance of the sum is much larger. The mean of 78 also comes from some population, which need not be the one in this building.

</details>

## 3. How heavy should the bags be?

The coffee machine of the note has a standard deviation of 4 g, and we can set the mean $\mu$. Each gram above 500 costs 1 cent on average, and each bag under 500 g costs 1 euro for complaints. Which mean is cheapest?

<details>
<summary>Solution</summary>

With $z=(\mu-500)/4$ the cost per bag in euros is $0.01\cdot4z+1\cdot\Phi(-z)$. The derivative with respect to $z$ is $0.04-\varphi(z)$, and it is zero if

```math
\varphi(z)=\frac1{\sqrt{2\pi}}e^{-z^2/2}=0.04,\qquad z=\sqrt{-2\ln(0.04\sqrt{2\pi})}=2.14 .
```

So $\mu=508.6$ g, and 1.6% of the bags are too light. The cost is $0.086+0.016=0.102$ euros per bag. With the 509.3 g of the note it would be $0.103$, hardly more. Near the minimum the cost is flat, so an error of a gram does not matter. The 1% of the note was a rule set from outside. Here the share follows from what mistakes cost.

</details>

## 4. The largest of a thousand

A quality manager sees one value beyond three standard deviations among 1,000 measurements and calls for an investigation. How probable is such a value (above or below) if everything is normal and in order? From how many standard deviations on would the *largest* deviation of 1,000 values be a surprise, with a probability below 5%?

<details>
<summary>Solution</summary>

A single value lies beyond three standard deviations with probability $0.0027$. Among 1,000 independent ones, none does with probability $0.9973^{1000}=0.067$. So at least one such value appears with 93%. On average there are $2.7$, and *none* would be the surprise.

For the second question, all 1,000 must stay within $\pm c$ with probability $0.95$. Each one then needs $0.95^{1/1000}=0.9999487$, and the quantile is $c=4.05$. A limit has to grow with the number of values one looks at. The same problem with tests is called [multiple comparisons](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md).

</details>

## 5. Where do the darts land?

The horizontal and the vertical error of a dart are independent and standard normal, so the distance $R$ from the center has $P(R>r)=e^{-r^2/2}$. Which circle catches half of the darts? Find the density of $R$ and the most probable distance. The density of the hits is highest *at the center*. Is that a contradiction?

<details>
<summary>Solution</summary>

$e^{-r^2/2}=\frac12$ gives $r=\sqrt{2\ln2}=1.18$ standard deviations.

The density of $R$ is the derivative of $1-e^{-r^2/2}$, which is $re^{-r^2/2}$. Its own derivative $(1-r^2)e^{-r^2/2}$ is zero at $r=1$. So the most probable distance is one standard deviation, and the density at the distance 0 is 0.

There is no contradiction. Per square centimeter most darts fall at the center. But there is almost no area at small distances, since a ring with radius $r$ has the length $2\pi r$. A player whose darts are never quite in the middle but mostly in a ring around it does not have a systematic error.

</details>

## 6. Two sources of knowledge

From experience the temperature in a cellar is $N(20,\thinspace4)$. A thermometer with an error $N(0,\thinspace1)$ shows 23. By Bayes' theorem, the density after the reading is proportional to the product of the two bell curves

$$
e^{-(x-20)^2/8}\cdot e^{-(23-x)^2/2} .
$$

Show that this is a normal curve again. Which mean and which variance does it have?

<details>
<summary>Solution</summary>

Add the exponents and sort by powers of $x$:

```math
-\frac18(x^2-40x)-\frac12(x^2-46x)+\text{const}=-\frac58x^2+28x+\text{const} .
```

A normal curve with mean $m$ and variance $v$ has the exponent $-\frac{x^2}{2v}+\frac mvx+\text{const}$. Comparing gives $\frac1{2v}=\frac58$, so $v=0.8$, and $m=28\cdot0.8=22.4$.

The general rule can be read off. The *precisions*, 1 divided by the variance, are added: $\frac14+1=1.25=\frac1{0.8}$. The mean is the average of 20 and 23 with the precisions as weights: $(0.25\cdot20+1\cdot23)/1.25=22.4$. The result is more precise than either source and lies closer to the better one. This is the simplest example of [Bayesian estimation](https://github.com/djeada/Statistics-Notes/blob/main/notes/extensions/bayesian_vs_frequentist.md).

</details>

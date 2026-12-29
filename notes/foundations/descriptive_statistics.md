# Descriptive Statistics

"On average your pizza arrives in 30 minutes", says the leaflet. Here are the ten deliveries of one evening, in minutes (the service is made up):

$$
26,\quad 34,\quad 21,\quad 55,\quad 23,\quad 28,\quad 40,\quad 18,\quad 31,\quad 24
$$

They add up to 300, so the leaflet is right. Yet six of the ten customers waited less than 30 minutes, one waited 55, and nobody waited exactly 30. What should the leaflet say?

A summary replaces many numbers by a few, and it always throws something away. The skill lies in knowing what. This note asks four questions of the ten numbers: where is their centre, how far do they spread, where in the order does a value stand, and what shape do they have together? Each question has several answers, and the answers disagree in ways that tell us something about the data.

## First look at all of them

Sorting is the cheapest step and often the most useful:

$$
18,\quad 21,\quad 23,\quad 24,\quad 26,\quad 28,\quad 31,\quad 34,\quad 40,\quad 55
$$

For more data we count. The number of times a value or a class of values occurs is its *frequency*; divided by $n$ it is the *relative frequency*; added up from the smallest class it is the *cumulative* relative frequency.

| minutes | frequency | relative | cumulative |
|---|--:|--:|--:|
| 10 to under 20 | 1 | 10% | 10% |
| 20 to under 30 | 5 | 50% | 60% |
| 30 to under 40 | 2 | 20% | 80% |
| 40 to under 50 | 1 | 10% | 90% |
| 50 to under 60 | 1 | 10% | 100% |

"To under" settles where the 40 belongs. The last column answers a question that customers ask: 60% of the deliveries took less than half an hour. It makes sense only when the classes have an order. For pizza toppings one can give frequencies but no cumulative ones.

A *histogram* draws such a table. Its classes are called bins, and their width is a decision that can hide or invent a pattern. The next figure shows the same 400 simulated deliveries three times.

![Three histograms of the same 400 values: with bins of 25 minutes one lump, with 4 minutes two humps near 23 and 40, with half a minute a ragged comb](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/foundations/descriptive_statistics_bins.svg)

With wide bins we see one lump. Bins of 4 minutes show two humps, because the simulation mixes quiet hours, around 23 minutes, with rush hours, around 40. Very narrow bins show mostly the accident of these 400 values. No formula finds the right width for all data, so try several. If the bins of one histogram have different widths, the *area* of a bar must stand for the count, not its height. Otherwise a class twice as wide looks twice as important.

## The centre

The *mean* adds everything up and shares it equally, $\bar x=\frac1n\sum x_i=30$. The *median* is the middle of the sorted list. With an even number of values there are two in the middle, here 26 and 28, and one takes the point halfway, 27.

Both are the "best" centre, but for different ideas of what a bad centre is. Suppose we must name one number $c$ for all ten deliveries, and we pay for the distance between $c$ and every value.

If we pay the *squared* distance, split each distance at the mean, $x_i-c=(x_i-\bar x)+(\bar x-c)$, and square:

$$
\sum(x_i-c)^2=\sum(x_i-\bar x)^2+2(\bar x-c)\sum(x_i-\bar x)+n(\bar x-c)^2 .
$$

The distances from the mean add up to zero, so the middle term vanishes:

$$
\sum(x_i-c)^2=\sum(x_i-\bar x)^2+n(\bar x-c)^2 .
$$

The first part does not depend on $c$, and the second is smallest, namely zero, for $c=\bar x$. For the deliveries the smallest cost is 1072.

If we pay the plain distance $|x_i-c|$, think of moving $c$ one minute to the right. Each value on the left costs one minute more, each value on the right one minute less. Moving pays as long as more values lie on the right than on the left. It stops paying in the middle, wherever the outer values may be. So the median minimizes $\sum|x_i-c|$. Here the cost is 76 for every $c$ from 26 to 28, and 80 at the mean.

![Two cost curves over the centre c: the sum of squares is a parabola with its minimum at 30, the sum of plain distances is a chain of straight pieces that is lowest between 26 and 28](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/foundations/descriptive_statistics_centre.svg)

This explains how they react to an extreme value. Suppose the 55 was a slip of the pen and the pizza came after 35 minutes. The mean falls from 30 to 28. The median stays at 27, because 35 and 55 are both "somewhere on the right". Had somebody typed 550, the mean would be 79.5 and the median still 27. One wrong number can carry the mean anywhere. To do that to the median, half of the numbers must be wrong.

That does not make the median better. A courier who is paid by the minute costs the service $10\cdot30$ minutes, and only the mean gives back the total. Ten times the median is 270 and means nothing. So take the mean when the total matters: revenue per customer, cost per patient. Take the median when you want to describe what usually happens and a few cases lie far out: incomes, house prices, waiting times. If the two differ clearly, report both.

The third centre is the *mode*, the most frequent value. In our list all values are different, so it does not help. It is the only centre for categories without an order (the most popular pizza), and for data with two humps it is more honest to name two modes than one mean between them, where hardly any value lies.

## Averages for other totals

The mean belongs to quantities that are added. Three situations call for something else.

*Groups of different size.* The four deliveries before six o'clock took 18, 21, 23 and 24 minutes, on average 21.5. The six later ones took 35.67 on average. The mean of these two means is 28.58 and not 30, since it treats four deliveries like six. The *weighted mean* counts each group by its size:

$$
\frac{4\cdot21.5+6\cdot35.67}{4+6}=\frac{86+214}{10}=30 .
$$

*Growth.* The price of cheese rises by 50% in one year and falls by 50% in the next. The mean change is zero, but $1.5\cdot0.5=0.75$: a quarter of the price is gone. What is multiplied needs the *geometric mean*, the $n$-th root of the product. Here it is $\sqrt{0.75}=0.866$, a loss of 13.4% per year. It is only defined for positive factors.

*Speed.* A courier rides 6 km at 30 km/h and returns at 15 km/h. That takes $0.2+0.4=0.6$ hours for 12 km, so the average speed is 20 km/h and not 22.5. The slow part takes more time and counts more. This is the *harmonic mean*, $2/(\frac1{30}+\frac1{15})=20$.

In each case ask what the total is and how it comes about. The formula follows from that.

## The spread

Two services with a mean of 30 minutes are not the same if one always needs between 28 and 32. The simplest measure of spread is the *range*, $55-18=37$ minutes. It depends on two values only, and it tends to grow the longer we collect.

The *variance* uses all distances from the mean. Their plain sum is always zero, so we square them:

$$
144+81+49+36+16+4+1+16+100+625=1072 .
$$

Divided by $n=10$ this is 107.2, and divided by $n-1=9$ it is

$$
s^2=\frac{1}{n-1}\sum(x_i-\bar x)^2=\frac{1072}{9}=119.1 .
$$

These are squared minutes. The root brings us back to minutes: the *standard deviation* is $s=10.9$. Read it as a typical distance from the mean, with large distances counting extra. The one late pizza contributes 625 of the 1072.

Why $n-1$? If the ten deliveries are all we want to describe, dividing by $n$ is fine. But usually they are a sample, and $s^2$ should estimate the variance $\sigma^2$ of all deliveries. We would like to use their distances from the true mean $\mu$, but we do not know $\mu$ and use $\bar x$. The formula from the last section, with $c=\mu$, says what that does:

$$
\sum(x_i-\bar x)^2=\sum(x_i-\mu)^2-n(\bar x-\mu)^2 .
$$

The sample mean lies as close to its own data as any number can, so the sum comes out too small. On average, the first term on the right is $n\sigma^2$. The last one is $n$ times the average squared error of a mean of $n$ independent values, which is $\sigma^2/n$ (see the [standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md)). What remains is $n\sigma^2-\sigma^2=(n-1)\sigma^2$, and dividing by $n-1$ gives $\sigma^2$ on average. More about this in [point estimation](https://github.com/djeada/Statistics-Notes/blob/main/notes/estimation/point_estimation.md).

Like the mean, the standard deviation follows extreme values, and even faster, because it squares them. With 35 in place of 55 it drops from 10.9 to 6.9. A measure in the spirit of the median is the *median absolute deviation*, or MAD: the median of the distances from the median. The distances from 27 are, sorted, $1, 1, 3, 4, 4, 6, 7, 9, 13, 28$, so the MAD is $(4+6)/2=5$ minutes. For a bell-shaped distribution $1.4826$ times the MAD estimates $\sigma$. Here that is 7.4, well below 10.9, a sign that a few values far out dominate $s$.

## Quantiles

How long must a customer reckon with, if nine times out of ten is good enough? That asks for the value below which 90% of the deliveries lie, the *90% quantile* or 90th *percentile*. The median is the 50% quantile. The quantiles at 25% and 75% are the *quartiles* $Q_1$ and $Q_3$.

With ten values the question has no unique answer. Nine of ten deliveries lie at or below 40, and the same is true of every number from 40 to just under 55. A convention has to choose, and there are at least nine in use. NumPy's default gives the $k$-th sorted value the share $(k-1)/(n-1)$, so that the smallest is 0% and the largest 100%, and draws straight lines in between. The quantile for the share $p$ then stands at position

$$
h=1+(n-1)p .
$$

For $p=0.9$ we get $h=1+9\cdot0.9=9.1$. We go one tenth of the way from the ninth value, 40, to the tenth, 55, and arrive at $40+0.1\cdot15=41.5$ minutes. For the quartiles $h=3.25$ and $h=7.75$, thus

$$
Q_1=23+0.25\cdot1=23.25,\qquad Q_3=31+0.75\cdot3=33.25 .
$$

Another convention puts the $k$-th value at $k/(n+1)$, leaving room for values below the smallest and above the largest. Then $h=(n+1)p=9.9$ and the answer is 53.5.

![The share of deliveries up to a given time as a step function, with the two interpolations; at 90% one reads 41.5 minutes, the other 53.5](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/foundations/descriptive_statistics_quantiles.svg)

| convention in NumPy | also used by | 25% | 75% | 90% |
|---|---|--:|--:|--:|
| `linear` | default of NumPy, pandas and R, Excel `PERCENTILE.INC` | 23.25 | 33.25 | 41.5 |
| `inverted_cdf` | no interpolation, always a value from the data | 23 | 34 | 40 |
| `median_unbiased` | | 22.83 | 34.5 | 49.5 |
| `weibull` | default of Python's `statistics.quantiles`, Excel `PERCENTILE.EXC` | 22.5 | 35.5 | 53.5 |

None of these is wrong. The quartiles differ by a minute or two, the 90% quantile by thirteen. That is the honest message of the table: ten deliveries hardly tell where the slowest tenth begins. With 400 deliveries the conventions agree closely. For quantiles far out in the tail one needs many values, and one should say which convention was used. The lesson on [percentiles and extreme values](https://github.com/djeada/Statistics-Notes/blob/main/course/03-percentiles-and-extreme-values/theory.md) shows how services promise and check such limits. It also explains why percentiles of parts must not be averaged.

The distance between the quartiles, $33.25-23.25=10$ minutes, is the *interquartile range*, IQR. It measures the spread of the middle half and ignores the outer quarters. With 35 or with 550 in place of 55 it would still be exactly 10.

A *boxplot* draws all this. The box reaches from $Q_1$ to $Q_3$ with a line at the median. The whiskers extend to the last values that are at most 1.5 IQR away from the box, and what lies beyond is drawn as a point.

![Boxplot of the ten deliveries: box from 23.25 to 33.25 with the median at 27, whiskers to 18 and 40, and the value 55 as a single point beyond the fence at 48.25](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/foundations/descriptive_statistics_boxplot.svg)

Boxplots are good for comparing many groups side by side. For a single group with ten values, show the ten values.

## The shape

Mean and standard deviation are quoted so often that one forgets how little they fix. These four data sets of ten values agree in both.

![Four dot plots with mean 30 and standard deviation 10.9: the deliveries, their mirror image, two tight groups, and nine similar values with one far off](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/foundations/descriptive_statistics_lookalikes.svg)

The first has a long tail to the right, the second to the left. In the third no value is near the mean. In the fourth the standard deviation describes neither the nine nor the one.

*Skewness* measures the lack of symmetry. It cubes the distances from the mean, so that they keep their sign and the far ones dominate, and divides by the cubed standard deviation to get rid of the units:

$$
g_1=\frac{\frac1n\sum(x_i-\bar x)^3}{\left(\frac1n\sum(x_i-\bar x)^2\right)^{3/2}}=\frac{1360.2}{107.2^{3/2}}=1.23 .
$$

Positive means a longer tail on the right, negative on the left, and zero is what a symmetric data set gives. For few values many programs report $G_1=g_1\sqrt{n(n-1)}/(n-2)$ instead, here 1.45. Note that $g_1$ needs both sums divided by $n$.

Look at what the number is made of. The cube of the late delivery is $25^3=15625$, and the other nine add up to $-2023$. So $g_1$ is mostly a statement about a single pizza. In samples of this size skewness is a hint and no more. In data with a long right tail the mean usually lies above the median, as it does here, but that is a tendency and not a law. The third data set shows the other limit: a skewness of zero does not mean a single hump. The theory behind skewness, and the fourth power that measures the weight of the tails, is in the note on [statistical moments](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/statistical_moments.md).

## Values far out

Is the 55 an *outlier*, a value that does not belong to the others? Three rules are common.

The boxplot rule draws fences at $Q_1-1.5\cdot10=8.25$ and $Q_3+1.5\cdot10=48.25$. The 55 is outside.

The second rule asks how many standard deviations a value lies from the mean, its *z-score*, and flags what is beyond 3. Here $z=(55-30)/10.9=2.29$, so 55 passes. Now replace it by the absurd 550. The mean is 79.5, $s$ is 165.4, and $z=2.84$. It passes again! The value inflates the yardstick by which it is measured, and there is a limit it cannot exceed. If one value lies $d$ away from the mean, the other $n-1$ distances must add up to $-d$. Their squares are smallest if all are equal, $-d/(n-1)$ each. So

$$
(n-1)s^2\geq d^2+(n-1)\frac{d^2}{(n-1)^2}=\frac{n}{n-1}d^2
\qquad\text{and therefore}\qquad
\frac{|d|}{s}\leq\frac{n-1}{\sqrt n} .
$$

For $n=10$ this is 2.85. In a sample of ten the rule "beyond 3 standard deviations" can never flag anything.

The third rule uses the median and the MAD instead, $(55-27)/7.41=3.78$, and flags values beyond 3.5. For 550 it gives 71. It works because one value cannot move its yardstick.

None of the rules knows what a mistake is. In a perfect [normal distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/normal_distribution.md) 0.7% of all values lie outside the boxplot fences, so among 1,000 blameless values about seven are flagged. In an [exponential distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/exponential_distribution.md), a common model for waiting times, it is 4.8%. A flag means "look here". If the 55 is a typing error, correct it. If the courier had a flat tyre, it is a real delivery and stays in, for flat tyres will happen again. Deleting inconvenient values makes every service look punctual. If you do leave one out, say so and give the results with and without it. The course has a lesson on [outlier detection](https://github.com/djeada/Statistics-Notes/blob/main/course/04-outlier-detection/theory.md) and one on [robust statistics](https://github.com/djeada/Statistics-Notes/blob/main/course/02-robust-statistics/theory.md).

## In Python

```python
import numpy as np
from scipy import stats

x = np.array([26, 34, 21, 55, 23, 28, 40, 18, 31, 24])
print("mean, median:", x.mean(), np.median(x))
print("s:", x.std(ddof=1).round(2), " divided by n:", x.std().round(2))
print("quartiles and 90%:", np.quantile(x, [0.25, 0.75, 0.9]))
print("90%, weibull:", np.quantile(x, 0.9, method="weibull").round(2))
print("scaled MAD:", stats.median_abs_deviation(x, scale="normal").round(2))
print("g1:", stats.skew(x).round(2), " G1:", stats.skew(x, bias=False).round(2))
```

```text
mean, median: 30.0 27.0
s: 10.91  divided by n: 10.35
quartiles and 90%: [23.25 33.25 41.5 ]
90%, weibull: 53.5
scaled MAD: 7.41
g1: 1.23  G1: 1.45
```

Mind the second line. NumPy's `std` divides by $n$ unless told otherwise with `ddof=1`, while the `std` of pandas divides by $n-1$. The same data then have two standard deviations in one program.

And the leaflet? "Half of our pizzas arrive within 27 minutes, and most within 40" describes this evening better than the 30 did, and it is just as short. Whether it holds for next week is a question about a [sample](https://github.com/djeada/Statistics-Notes/blob/main/notes/foundations/introduction_to_statistics.md), and no summary of ten numbers can answer that.

## Questions

**1.** Every delivery is announced 5 minutes later than it was, and then converted to seconds. What happens to the mean, the median, $s$, the IQR, the variance and $g_1$?

<details>
<summary>Answer</summary>

Adding 5 moves the centre and leaves every distance alone. Multiplying by 60 stretches everything. The mean becomes $60\cdot35=2100$ s, the median $60\cdot32=1920$ s, $s=60\cdot10.9=655$ s, the IQR 600 s. The variance is multiplied by $60^2=3600$. The skewness stays 1.23, since it has no units.

</details>

**2.** Chloe swims 100 m in 53 seconds in a group with mean 60 and standard deviation 4. Liam runs a marathon in 175 minutes in a group with mean 240 and standard deviation 30. Who is better, compared with the own group?

<details>
<summary>Answer</summary>

Chloe has $z=(53-60)/4=-1.75$, Liam $z=(175-240)/30=-2.17$. Low times are good, so Liam is further ahead in units of standard deviations. Whether he also beat a larger *share* of his group is another matter. That follows only if both groups have the same shape, for example both [normal](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/normal_curve_and_z_score.md).

</details>

**3.** A town has 1,000 households. The richest one moves away, and its income was a hundred times the median. What happens to the mean and to the median income of the town? Did anybody become poorer?

<details>
<summary>Answer</summary>

Let the median be 1 unit. The household alone contributed 0.1 to the mean, since $100/1000=0.1$, so the mean falls by almost a tenth of the median income. The median hardly moves. It shifts by half a place in the order of the other 999. Nobody became poorer. A falling mean income can be a change in who is counted.

</details>

**4.** Can the standard deviation (with $n-1$) be larger than the range? And can most values of a data set lie below its mean?

<details>
<summary>Answer</summary>

No to the first. For $n$ values with range $R$, $\sum(x_i-\bar x)^2$ is at most $nR^2/4$, when half of the values sit at each end. So $s\leq R\sqrt{n/(4(n-1))}$, which is $0.71R$ for two values and close to $R/2$ for many. Yes to the second: in the fourth data set of the figure, nine of ten values lie below the mean. Most people have more than the average number of legs, too.

</details>

**5.** You read: "median rent 900, mean rent 850". What does the distribution probably look like?

<details>
<summary>Answer</summary>

The mean lies below the median, which points to a longer tail on the left: a group of very cheap flats, perhaps old contracts or social housing, while the expensive end is packed closely. This is unusual for prices, so check the data as well. A few zeros for missing values would produce the same picture.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/foundations/descriptive_statistics.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/foundations/descriptive_statistics.ipynb).

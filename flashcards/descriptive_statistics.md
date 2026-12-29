# Quizzes on Descriptive Statistics

Each card asks one question about describing data. Many of them use the same ten delivery times, in minutes: 18, 21, 23, 24, 26, 28, 31, 34, 40, 55.

## Measures of Central Tendency

<details>
<summary>What is the mean, and for which sum is it the best choice?</summary>

The sum of the values divided by their number, $\bar{x} = \frac{1}{n}\sum x_i$. It makes the sum of the squared distances $\sum (x_i - c)^2$ as small as possible, and it is the only centre that gives back the total: ten deliveries with a mean of 30 minutes took 300 minutes.

</details>

<details>
<summary>What is the median, and for which sum is it the best choice?</summary>

The middle of the sorted values, or the point halfway between the two middle ones. It makes the sum of the plain distances $\sum |x_i - c|$ as small as possible. For the ten deliveries it is $(26 + 28)/2 = 27$ minutes.

</details>

<details>
<summary>The largest of ten delivery times, 55, is typed as 550. What happens to the mean and to the median?</summary>

The mean jumps from 30 to 79.5 minutes, the median stays at 27. A single wrong value can carry the mean anywhere, while the median only depends on what stands in the middle.

</details>

<details>
<summary>When is the mode the right measure of centre?</summary>

For categories without an order it is the only one, for example for the most popular pizza. For data with two humps it is more honest to name both modes than one mean between them, where hardly any value lies.

</details>

<details>
<summary>Prices rise by 50% and then fall by 50%. What is the average change per year?</summary>

A loss of 13.4%. Factors are multiplied, $1.5 \cdot 0.5 = 0.75$, so the right average is the geometric mean $\sqrt{0.75} = 0.866$. The arithmetic mean of the changes, zero, hides that a quarter is gone.

</details>

## Measures of Dispersion

<details>
<summary>What is the range, and what is its weakness?</summary>

The largest minus the smallest value, $55 - 18 = 37$ minutes for the deliveries. It depends on two values only, and it tends to grow the longer one collects data.

</details>

<details>
<summary>How do you calculate the sample variance?</summary>

Square the distances from the mean, add them up and divide by $n - 1$:

$s^2 = \dfrac{1}{n-1} \sum (x_i - \bar{x})^2$

For the deliveries this is $1072/9 = 119.1$ square minutes.

</details>

<details>
<summary>Why does the sample variance divide by n − 1?</summary>

The distances are measured from $\bar{x}$, which lies as close to its own data as any number can. So the sum of squares is too small, on average $(n-1)\sigma^2$ instead of $n\sigma^2$. Dividing by $n - 1$ makes $s^2$ right on average.

</details>

<details>
<summary>Why is the standard deviation reported more often than the variance?</summary>

It has the unit of the data: $s = \sqrt{119.1} = 10.9$ minutes can be compared with the delivery times, 119.1 square minutes cannot. The variance is the better quantity for calculating, because the variances of independent variables add up.

</details>

<details>
<summary>What happens to the mean and the standard deviation if you add 5 to all values, or multiply all by 60?</summary>

Adding 5 moves the mean by 5 and leaves the standard deviation alone, because no distance changes. Multiplying by 60 multiplies both by 60, and the variance by $60^2 = 3{,}600$.

</details>

## Data Distribution

<details>
<summary>What does a histogram show, and what can its bins hide?</summary>

It shows how many values fall into each class of a numerical variable, and so centre, spread and shape. Wide bins can merge two humps into one, and very narrow ones show mostly accidents of the sample, so try several widths.

</details>

<details>
<summary>What is skewness?</summary>

The average of the cubed z-scores, a measure of asymmetry. It is positive for a longer tail on the right, as for incomes, and negative for a longer tail on the left. The deliveries have 1.23, and most of it comes from the single late pizza.

</details>

<details>
<summary>What does the kurtosis measure?</summary>

The weight of the tails: it is the average fourth power of the z-scores, and values far out dominate it. A normal distribution has 3. Many programs subtract this 3 and report the excess kurtosis.

</details>

<details>
<summary>Does a skewness of zero mean that a distribution is symmetric?</summary>

No. A symmetric distribution has skewness 0, but not the other way round. The values $-4$, $1$ and $5$ with probabilities $1/3$, $1/2$ and $1/6$ have mean 0 and skewness 0 and are not symmetric.

</details>

## Percentiles and Quartiles

<details>
<summary>What is a percentile?</summary>

The value below which a given share of the data lies. If the 90th percentile of the delivery times is 41.5 minutes, about nine of ten deliveries are faster. A percentile gives a place in the order, not a share of the maximum.

</details>

<details>
<summary>Why do two programs report different quartiles for the same data?</summary>

There are at least nine conventions for the gaps between the sorted values. The default of NumPy and R takes the position $1 + (n-1)p$ in the sorted list. For the ten deliveries the 90th percentile is 41.5 with it and 53.5 with another common one. For large samples the differences vanish.

</details>

<details>
<summary>What is the interquartile range?</summary>

The distance between the quartiles, $Q_3 - Q_1$, so the width of the middle half of the data. For the deliveries it is $33.25 - 23.25 = 10$ minutes, and it would still be 10 if the largest value were 550.

</details>

## Z-scores

<details>
<summary>What is a z-score?</summary>

The distance of a value from the mean in standard deviations, $z = (x - \mu)/\sigma$. A score of 85 in a group with mean 70 and standard deviation 10 has $z = 1.5$. The sign shows the side.

</details>

<details>
<summary>What does standardizing do to the shape of a distribution?</summary>

Nothing. The z-scores have mean 0 and standard deviation 1, but a skewed distribution stays skewed. So a z-score may be turned into a share with the normal table only if the data are roughly normal.

</details>

<details>
<summary>Why can "more than 3 standard deviations from the mean" never flag a value in a sample of ten?</summary>

A wild value inflates the standard deviation by which it is measured. In a sample of $n$ values no z-score exceeds $(n-1)/\sqrt{n}$, which is 2.85 for $n = 10$. Rules based on the median or on the quartiles do not have this problem.

</details>

## Outliers

<details>
<summary>What is the boxplot rule for outliers?</summary>

Flag everything below $Q_1 - 1.5 \cdot \text{IQR}$ or above $Q_3 + 1.5 \cdot \text{IQR}$. For the deliveries the upper fence is $33.25 + 15 = 48.25$, so the 55 is flagged.

</details>

<details>
<summary>What should you do with a value that an outlier rule has flagged?</summary>

Look at it. Correct it if it is a mistake, and keep it if it is real, because rare events belong to the data. Even in a perfect normal distribution 0.7% of the values lie outside the boxplot fences. If you leave a value out, say so and show both results.

</details>

## Graphical Summaries

<details>
<summary>How does a histogram differ from a bar chart?</summary>

A histogram shows a numerical variable: its bars cover neighbouring intervals, touch each other and cannot be reordered. A bar chart shows counts for separate categories. In a histogram with unequal classes the area of a bar, not its height, stands for the count.

</details>

<details>
<summary>What does a boxplot show?</summary>

The box reaches from the first to the third quartile, with a line at the median. The whiskers end at the last values within 1.5 IQR of the box, and values beyond are drawn as points. It is good for comparing many groups, but it hides whether a distribution has two humps.

</details>

<details>
<summary>What should you draw for two numerical variables?</summary>

A scatter plot, with one variable on each axis. It shows direction, shape and strength of the connection and also single points far away from the others, which a correlation coefficient hides.

</details>

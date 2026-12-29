# Correlation

On hot days the kiosk sells more ice cream. How closely do temperature and sales go together? We want one number that does not depend on the units, so that it stays the same whether the temperature is given in Celsius or Fahrenheit and the sales in portions or in euros.

Take seven days (made up, as before):

| Temperature $x$ (°C) | 14 | 16 | 18 | 20 | 22 | 24 | 26 |
|---|--:|--:|--:|--:|--:|--:|--:|
| Portions $y$ | 20 | 35 | 30 | 50 | 45 | 70 | 65 |

There are three common answers. Pearson's coefficient asks how close the points are to a straight line. Spearman's asks the same about the ranks. Kendall's asks how often two days are in the same order in both rows. For these data they are 0.93, 0.89 and 0.71. We shall calculate all three, see where they part, and see what none of them can tell.

## Pearson's coefficient

The [covariance](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/covariance.md) averages the products of the deviations from the means. Its unit is the product of the units, here degrees times portions. Divide by both standard deviations and the units disappear:

$$
r=\frac{s_{xy}}{s_xs_y}=\frac{\sum(x_i-\bar x)(y_i-\bar y)}{\sqrt{\sum(x_i-\bar x)^2}\sqrt{\sum(y_i-\bar y)^2}} .
$$

The factors $1/(n-1)$ of covariance and variances cancel. (If one variable never changes, the quotient is $0/0$ and $r$ is not defined.) For the seven days $\bar x=20$ and $\bar y=45$:

| $x_i$ | $y_i$ | $x_i-20$ | $y_i-45$ | product |
|--:|--:|--:|--:|--:|
| 14 | 20 | −6 | −25 | 150 |
| 16 | 35 | −4 | −10 | 40 |
| 18 | 30 | −2 | −15 | 30 |
| 20 | 50 | 0 | 5 | 0 |
| 22 | 45 | 2 | 0 | 0 |
| 24 | 70 | 4 | 25 | 100 |
| 26 | 65 | 6 | 20 | 120 |
| | **sum of squares** | **112** | **2000** | **sum 440** |

$$
r=\frac{440}{\sqrt{112\cdot2000}}=0.930 .
$$

One can also standardize first. Express every value as the number of standard deviations above its mean, and $r$ is the average product of the two standardized values (divided by $n-1$, as always for a sample).

For random variables the same quotient, $\rho=\mathrm{Cov}(X,Y)/(\sigma_X\sigma_Y)$, is the *population correlation*. The number $r$ is its estimate.

## What the number says

The covariance can never exceed the product of the standard deviations, as the [previous note](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/covariance.md) derived. So $r$ lies between $-1$ and 1. It reaches 1 only if all points lie on a rising straight line, and $-1$ only on a falling one. A change of units multiplies the covariance and a standard deviation by the same factor, and $r$ remains. If one scale is reversed, $r$ changes its sign.

![Simulated clouds of 200 points with correlations 0, 0.3, 0.6 and 0.93](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/joint_distributions_and_covariance/correlation_clouds.svg)

The clouds help to develop a feeling. A correlation of 0.3 is hard to see with the naked eye, and at 0.6 the trend is clear but individual points are still all over the place. Books often call values above 0.7 strong and below 0.3 weak. Do not take these words too seriously. Two thermometers in the same room should do much better than 0.9, while a test that correlates 0.3 with success at work can already help an employer who has to choose among many applicants.

Two misunderstandings are frequent. First, $r=0.93$ does not mean that 93 percent of the days follow a pattern. The square has a meaning: $r^2=0.86$ is the share of the variation of $y$ that a straight line in $x$ accounts for. The [regression note](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/simple_linear_regression.md) proves it. A correlation of 0.3 thus explains 9 percent.

Second, $r$ says nothing about how *steep* the line is. The slope here is $440/112=3.9$ portions per degree. If all sales were doubled, the slope would double and $r$ would stay.

## Spearman's rank correlation

Replace each value by its rank, 1 for the smallest, 2 for the next, and so on. The temperatures have the ranks 1 to 7. The sales have

| Portions | 20 | 35 | 30 | 50 | 45 | 70 | 65 |
|---|--:|--:|--:|--:|--:|--:|--:|
| Rank of $x$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| Rank of $y$ | 1 | 3 | 2 | 5 | 4 | 7 | 6 |
| Difference $d$ | 0 | −1 | 1 | −1 | 1 | −1 | 1 |

Spearman's $r_s$ is Pearson's coefficient of the two rows of ranks. Without ties there is a shortcut. Both rows contain the numbers 1 to $n$, so both have the same sum of squared deviations, $Q=n(n^2-1)/12$. The differences of the ranks are also the differences of their deviations $a_i-b_i$ from the common mean, and

$$
\sum d_i^2=\sum(a_i-b_i)^2=Q+Q-2\sum a_ib_i .
$$

Solve for $\sum a_ib_i$ and divide by $Q$:

$$
r_s=1-\frac{\sum d_i^2}{2Q}=1-\frac{6\sum d_i^2}{n(n^2-1)}=1-\frac{6\cdot6}{7\cdot48}=0.893 .
$$

If values are equal, they share the average of their ranks: 10, 10, 30 get the ranks 1.5, 1.5 and 3. Then the shortcut is no longer exact, and one calculates Pearson's coefficient of the ranks.

## Kendall's tau

Take two different days. Was the hotter one also the better one for the kiosk? With seven days there are $7\cdot6/2=21$ pairs. In 18 of them the answer is yes, and in 3 (35 before 30, 50 before 45, 70 before 65) it is no. Kendall's coefficient is the difference of the two shares:

$$
\tau=\frac{18-3}{21}=0.714 .
$$

It has the plainest meaning of the three: two days chosen at random are in the same order with a probability of 86 percent and in the opposite order with 14. (With ties, the usual version $\tau_b$ corrects the denominator. SciPy does this by default.)

Kendall's number is usually closer to zero than the others. That is a matter of scale and does not mean that it sees a weaker relation. For normally distributed pairs with $\rho=0.93$ one expects $\tau=\frac2\pi\arcsin\rho=0.76$. Never compare a tau from one study with an $r$ from another.

```python
from scipy.stats import kendalltau, pearsonr, spearmanr

temperature = [14, 16, 18, 20, 22, 24, 26]
sold = [20, 35, 30, 50, 45, 70, 65]
for method in (pearsonr, spearmanr, kendalltau):
    print(f"{method.__name__:11} {method(temperature, sold).statistic:.3f}")
```

```text
pearsonr    0.930
spearmanr   0.893
kendalltau  0.714
```

## Where they part

![Four scatter plots with their three coefficients: the seven days, the same with one typing error, sales that double every two degrees, and sales that rise and fall again](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/joint_distributions_and_covariance/correlation_four_cases.svg)

*A mistake in the data.* Somebody types 650 instead of 65. Pearson's $r$ falls from 0.93 to 0.66, because one deviation dominates all sums. For the ranks, 650 is only "the largest", one place higher than 65 was. The rank coefficients even rise a little.

*A curve that always rises.* If the sales double every 2 degrees, temperature determines them completely. Both rank coefficients are 1. Pearson's $r$ is 0.88, because the points do not lie on a *straight* line. It becomes 1 if we take the logarithm of the sales. Rank coefficients do not react to such a transformation at all, as long as it keeps the order.

*A curve that turns.* On cold days nobody wants ice cream, and on very hot days nobody comes to the beach at noon. Here all three are 0, although the temperature again determines the sales. Rank methods find relations that go in one direction. A rise followed by a fall is invisible to them, too.

So which one? Pearson's $r$ belongs to straight lines, to $r^2$ and to regression. Take it when a line describes the points well. Ranks are the better choice for ordered categories such as school grades, for curved but rising relations, and for data with extreme values that you cannot check. Between Spearman and Kendall the difference is mostly habit, and tau has the simpler interpretation.

The data need not be normally distributed for any of the three. Normality matters only for some of the tests below.

## Always look at the points

In 1973 the statistician Francis Anscombe published four small data sets with nearly the same means, variances, correlation and regression line, which look completely different when plotted. ("Graphs in Statistical Analysis", *The American Statistician* 27, pages 17–21.) The following four are built on the same idea. In each, both means, both standard deviations, the line and $r=0.80$ agree exactly.

![Four data sets with Pearson correlation 0.80 and the same line: a noisy line, a curve, an exact line with one mistake, and two groups](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/joint_distributions_and_covariance/correlation_same_r.svg)

Only for the first is $r=0.80$ a good description. In the second a curve would fit almost perfectly. In the third nine points lie on a line and one is wrong. In the fourth there are two groups, and *within* each of them $y$ falls as $x$ rises. The relation there is between the groups. (The reversal is known as Simpson's paradox, see [lesson 5](https://github.com/djeada/Statistics-Notes/blob/main/course/05-sampling-bias-and-simpson-s-paradox/theory.md) of the course.)

The rank coefficients differ among the four, which is a useful hint. A large gap between Pearson and Spearman says: look here. A plot says why.

The *range* matters as well. Of the seven days take only the middle three, with 18 to 22 degrees. Their correlation is 0.72 and no longer 0.93, though the kiosk is the same. The scatter around the line has remained, but the temperature varies less. For the same reason an entrance examination may look useless in a selective school. Those with low scores were never admitted, and we do not see how they would have done.

## How sure can we be with seven days?

If temperature had no influence, seven days could still show some correlation by accident. For independent, normally distributed pairs with $\rho=0$, the quantity

$$
t=r\sqrt{\frac{n-2}{1-r^2}}=0.930\sqrt{\frac5{1-0.864}}=5.64
$$

follows a [t distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md) with $n-2=5$ degrees of freedom. The p-value is 0.002, so chance is a poor explanation. It is the same test as that of the slope in regression. If normality is doubtful, a [permutation test](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/resampling.md) needs less: shuffle the sales many times and see how often $r$ comes out as large.

That $\rho$ is not 0 was no surprise. More interesting is how large it is. The distribution of $r$ is skewed near 1, since it cannot pass it. R. A. Fisher found that the transformation $z=\frac12\ln\frac{1+r}{1-r}$ makes it nearly normal, with a standard error of about $1/\sqrt{n-3}$. Here $z=1.656$ with the standard error $0.5$. The interval $1.656\pm1.960\cdot0.5$, transformed back, runs from 0.59 to 0.99. Seven days are compatible with a moderate relation and with a nearly perfect one.

With a large sample it is the other way round. For 400 pairs, $r=0.2$ is highly significant ($t=4.07$) and yet explains only 4 percent of the variation. A small p-value says that a relation exists, not that it is strong.

## Correlation is not causation

In summer more ice cream is sold and more people drown. Neither causes the other. Heat drives both, and is called a *confounder*. The same happens whenever two things grow over time: almost any two series with a trend correlate, as [lesson 14](https://github.com/djeada/Statistics-Notes/blob/main/course/14-spurious-correlation-and-autocorrelation/theory.md) shows. The direction may also be reversed. Towns with more police may have more crime because crime brings the police.

And there is plain chance. Twenty unrelated variables have 190 pairs. At the 5 percent level we expect 9 or 10 "significant" correlations among them. Whoever searches long enough will find something, which is the subject of the note on [multiple comparisons](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md).

A correlation is a reason to ask further. An experiment answers best. Without one, [multiple regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/multiple_regression.md) can compare cases with the same value of a confounder, provided that one has thought of it and measured it. Relations with a delay between cause and effect are treated in [lesson 11](https://github.com/djeada/Statistics-Notes/blob/main/course/11-correlation-and-lagged-relationships/theory.md).

## Questions

**1.** An eighth day follows with 28 °C and a thunderstorm. Only 5 portions are sold. The coefficients drop to 0.21, 0.26 and 0.29. Why do the ranks not help this time?

<details>
<summary>Answer</summary>

In the case of the typing error the point was extreme in *size* but had the right place in the order. Now the hottest day has the smallest sales, which is the greatest possible disorder: rank 8 against rank 1. Ranks protect from values that are too far away, not from points that contradict the pattern. And should they? The thunderstorm really happened. Better than hiding it is to include the weather as a second variable.

</details>

**2.** Convert the temperatures to Fahrenheit with $F=1.8C+32$, and replace the portions by the number of portions *left over* from a stock of 100. What happens to $r$, $r_s$ and $\tau$?

<details>
<summary>Answer</summary>

The conversion has a positive factor and changes nothing. The leftovers $100-y$ reverse one scale, so all three keep their size and change the sign: $-0.93$, $-0.89$ and $-0.71$.

</details>

**3.** Five patients show $r=0.70$ between dose and effect. A colleague speaks of a strong relation. What do you say?

<details>
<summary>Answer</summary>

$t=0.70\sqrt{3/(1-0.49)}=1.70$ with 3 degrees of freedom gives a p-value of 0.19. Fisher's interval has the standard error $1/\sqrt2$ and runs from $-0.48$ to $0.98$. The relation may be strong, absent or even reversed. The estimate is 0.70, but five patients cannot tell.

</details>

**4.** A school admits pupils if their marks in mathematics and music *together* are high enough. In the whole town the two are uncorrelated. What will the school see among its pupils?

<details>
<summary>Answer</summary>

A negative correlation. A pupil who was admitted with poor marks in music must have been good at mathematics, and the other way round. Those who are weak in both are missing. The school might conclude that music harms mathematics, but the relation was created by the selection.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/joint_distributions_and_covariance/correlation.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/joint_distributions_and_covariance/correlation.ipynb).

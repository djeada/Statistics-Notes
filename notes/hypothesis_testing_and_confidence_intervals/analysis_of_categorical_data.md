# Analysis of Categorical Data

Does ginger help against seasickness? On a rough crossing 120 volunteers swallow a capsule. By lot, 60 of them get ginger and 60 a placebo. At the other shore we count (the numbers are invented):

| | Sick | Well | Total |
| --- | ---: | ---: | ---: |
| Ginger | 18 | 42 | 60 |
| Placebo | 30 | 30 | 60 |
| Total | 48 | 72 | 120 |

Nothing has been measured here. Each person falls into a category, sick or well, ginger or placebo, and all we have are counts. Such a table is called a *contingency table*. In the ginger group 30% were sick, in the placebo group 50%. Can lots alone produce such a difference?

To find out, we calculate the table that we would expect if ginger did nothing, and measure how far the real table is from it.

## The table we would expect

If ginger has no effect, the two groups differ in name only and share one risk. The best estimate of it comes from everybody together, $48/120=0.40$. So among 60 people we expect $60\cdot0.40=24$ sick and 36 well, in either group.

In general, the expected count of a cell is the size of its row times the overall share of its column:

$$
E=\text{row total}\cdot\frac{\text{column total}}{N}=\frac{\text{row total}\cdot\text{column total}}{N},
$$

where $N$ is the number of all observations. The expected counts have the same totals as the observed ones. They need not be whole numbers.

| Observed (expected) | Sick | Well |
| --- | ---: | ---: |
| Ginger | 18 (24) | 42 (36) |
| Placebo | 30 (24) | 30 (36) |

## The chi-square statistic

Every cell is off by 6. Is that much? In a cell where 10,000 people are expected, 6 would be nothing. Where 4 are expected, it would be a sensation. The usual scatter of a count grows like the square root of its expected value. So we divide each difference by $\sqrt E$, which gives the *residual* of the cell, and add up the squares, so that plus and minus do not cancel:

$$
X^2=\sum_{\text{cells}}\frac{(O-E)^2}{E} .
$$

Here $O$ is the observed count. For the ferry,

$$
X^2=\frac{36}{24}+\frac{36}{36}+\frac{36}{24}+\frac{36}{36}=1.5+1+1.5+1=5.0 .
$$

Why exactly $E$ in the denominator, and which values of $X^2$ are large? For a table with two rows and two columns this can be seen directly. As soon as we know that 18 people in the ginger group are sick, the totals determine the other three cells. Only one number is free, and all four cells miss their expectation by the same distance $d$. Hence

$$
X^2=d^2\left(\frac1{24}+\frac1{36}+\frac1{24}+\frac1{36}\right)=\frac{d^2}{7.2} .
$$

Now suppose that ginger does nothing. Then 48 people get sick in any case, and the lots only decide how many of them are in the ginger group. This number has the mean 24 and, by the formula for drawing without replacement, the variance $60\cdot0.4\cdot0.6\cdot\frac{60}{119}=7.26$. That is almost exactly the 7.2 from above. So $X^2$ is the square of a deviation divided by its variance. If the count is roughly normal, $X^2$ is the square of a standard normal variable, which by definition has the [chi-square distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/chi_square_distribution.md) with one degree of freedom.

![Left: 18 of 60 sick with ginger and 30 of 60 with placebo, 40% overall. Right: the number of sick people in the ginger group when labels are shuffled, a bell shape around 24 in which 4.0% of the cases are at least 6 away](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data_ferry.svg)

The probability that this distribution exceeds 5.0 is 0.025, and that is the p-value. (Its square root 2.236 is the $z$ value of the test that compares the two proportions 0.30 and 0.50 with a common standard error. For a table with two rows and two columns the two tests are one.)

The right panel checks the result by brute force. In 200,000 random reassignments of the labels, 4.0% are at least as far from 24 as the observed 18, not 2.5%. Counts move in whole steps, and the bar of 18 reaches from 17.5 to 18.5. The smooth curve should therefore be cut at a distance of 5.5 and not 6. This is *Yates' correction*. It gives $5.5^2/7.2=4.20$ and the p-value 0.040, in agreement with the shuffles. SciPy applies it by default:

```python
from scipy.stats import chi2_contingency

ferry = [[18, 42], [30, 30]]
print(chi2_contingency(ferry).pvalue)                      # 0.0404
print(chi2_contingency(ferry, correction=False).pvalue)    # 0.0253
```

At the level 0.05 we reject the hypothesis that ginger makes no difference. Because lots decided who got what, the difference can be put down to the ginger.

## How large is the effect?

The p-value does not answer this, and neither does $X^2$, which grows with the number of people. Ten times as many passengers with the same percentages would give $X^2=50$. There are three common ways to compare the risks $\hat p_1=0.30$ and $\hat p_2=0.50$.

| Measure | Calculation | Estimate | 95% interval |
| --- | --- | ---: | ---: |
| Risk difference | 0.30 − 0.50 | −0.20 | −0.37 to −0.03 |
| Risk ratio | 0.30 / 0.50 | 0.60 | 0.38 to 0.95 |
| Odds ratio | (18/42) / (30/30) | 0.43 | 0.20 to 0.91 |

The *risk difference* is the most useful for a decision. Of 100 passengers, ginger saves about 20 from getting sick. Turned around, $1/0.20=5$ people have to take it for one to benefit. Its interval, 3 to 37 of 100, shows how vague our knowledge still is. The standard error for the interval is $\sqrt{0.3\cdot0.7/60+0.5\cdot0.5/60}=0.088$. It does not use the common risk of 40%, because we no longer assume that the risks are equal.

The *odds* of an event are its probability divided by the probability that it does not happen. With ginger they are 18 to 42, with placebo 30 to 30. The *odds ratio* can be read off the table as

$$
\mathrm{OR}=\frac{18\cdot30}{42\cdot30}=0.43 .
$$

Ratios scatter asymmetrically, since they cannot fall below 0. Their logarithm behaves better. For a proportion $\hat p$ from $n$ people, the variance of $\log\frac{\hat p}{1-\hat p}$ is approximately the variance of $\hat p$ times the squared slope of the logarithm:

$$
\frac{p(1-p)}n\cdot\left(\frac1{p(1-p)}\right)^2=\frac1{np(1-p)}=\frac1{np}+\frac1{n(1-p)} .
$$

These are the reciprocals of the two expected counts. For the logarithm of the odds ratio, the variances of both groups add up:

$$
\mathrm{SE}=\sqrt{\frac1{18}+\frac1{42}+\frac1{30}+\frac1{30}}=0.382 .
$$

So the interval for the logarithm is $\log0.4286\pm1.96\cdot0.382$, from $-1.596$ to $-0.098$, and the exponential function turns it into 0.20 to 0.91.

An odds ratio of 0.43 does not mean 57% fewer sick passengers. The risk fell by 40%, from 0.50 to 0.30. The two numbers are close only when the event is rare.

![The risk ratio that belongs to an odds ratio of 0.43 rises from 0.43 for rare events to 0.60 at a placebo risk of 50% and towards 1 for common events](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data_odds.svg)

Why use it at all? First, because [logistic regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/logistic_regression.md) works with odds. Second, because sometimes nothing else can be calculated. In Beijing, 161 people with lung cancer and 161 without were asked whether they smoked (Z. Liu, *International Journal of Epidemiology* 21, 1992; the table comes with the Python package statsmodels):

| | Lung cancer | No lung cancer |
| --- | ---: | ---: |
| Smoker | 126 | 100 |
| Non-smoker | 35 | 61 |

Of the 226 smokers 56% had cancer. This says nothing about the risk of smoking, because the researchers themselves decided to include as many sick as healthy people. In such a *case-control study* the risks, their difference and their ratio are out of reach. But the odds ratio $126\cdot61/(100\cdot35)=2.20$ is the same whether one compares the odds of cancer between smokers and non-smokers or the odds of smoking between the sick and the healthy. The second comparison is legitimate here. And because lung cancer is rare in the population, the odds ratio is close to the risk ratio: smokers in this study had about twice the risk (95% interval 1.34 to 3.59).

## One variable: goodness of fit

Were the seats equally bad? A third of the passengers sat in the bow, a third in the middle and a third in the stern. If the place did not matter, we would expect 16 of the 48 sick passengers from each part. We find 22, 10 and 16. The same statistic applies:

$$
X^2=\frac{6^2}{16}+\frac{(-6)^2}{16}+\frac{0^2}{16}=4.5 .
$$

This is the *goodness-of-fit test*, which compares counts with given proportions. With $k$ categories, $k-1$ counts can be chosen freely before the total fixes the last one, so there are $k-1=2$ degrees of freedom. The p-value is 0.105. The data do not show that the place matters, and they do not show that it doesn't: with 48 people only large differences would stand out. If the expected proportions themselves are estimated from the counts, one more degree of freedom is lost for each estimated parameter.

## Larger tables

For $r$ rows and $c$ columns the recipe is unchanged. Only the degrees of freedom have to be counted. The totals are given, so within each row the last entry is determined, and within each column as well. What can be filled in freely is a block of $(r-1)(c-1)$ cells.

Here is a real table with five rows. It contains the answers of 6,366 married women to a questionnaire in a magazine, published by Ray Fair in 1978 and available in statsmodels as `fair`. They rated their marriage and reported whether they had had an affair.

| Marriage | No affair | Affair | Share with affair |
| --- | ---: | ---: | ---: |
| very poor | 25 | 74 | 75% |
| poor | 127 | 221 | 64% |
| fair | 446 | 547 | 55% |
| good | 1,518 | 724 | 32% |
| very good | 2,197 | 487 | 18% |

With $(5-1)(2-1)=4$ degrees of freedom, 95% of all tables without an association stay below 9.5. This one has $X^2=718.8$. There is no doubt that the two answers are associated. But a table can differ from its expectation in many ways, and one number does not say in which. For this one looks at the residuals $(O-E)/\sqrt E$.

![Left: the share of women with an affair falls from 75% for very poor marriages to 18% for very good ones. Right: residuals of all ten cells, strongly positive for affairs in the three lower ratings and strongly negative for very good marriages](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data_marriage.svg)

Without an association most residuals would lie between $-2$ and 2. Here the marriages called "good" fit the average, the unhappier ones have far more affairs than expected, and the very good ones far fewer. A measure for the strength of the association is *Cramér's V*,

$$
V=\sqrt{\frac{X^2}{N\cdot\min(r-1,c-1)}}=\sqrt{\frac{718.8}{6366}}=0.34,
$$

which lies between 0 (independent) and 1 (one variable determines the other). For the ferry it is $\sqrt{5/120}=0.20$, although its $X^2$ is more than a hundred times smaller.

The test does not know that the ratings have an order. If the rows were shuffled, $X^2$ would be the same. It cannot tell either what is cause and what is effect, whether unhappy wives have affairs or affairs make a marriage unhappy. And these women chose to answer. How the readers who threw the questionnaire away would have replied is not in the table, however small the p-value.

The ferry table and the marriage table come from different designs. On the ferry the size of the two groups was fixed, and we asked whether the distribution of sick and well is the same in both. This is called a test of *homogeneity*. In the survey one sample was classified by two variables, and we asked whether they are *independent*. The names differ, the calculation is the same.

## Small counts: Fisher's exact test

Before the big crossing there was a trial run with 8 passengers in each group. One got sick with ginger and 6 with placebo. The expected counts are only 3.5 and 4.5. The statistic is $X^2=6.35$, with a p-value of 0.012. But with such small numbers the smooth curve is a poor picture of what the lots can do.

There is no need for a curve. If ginger does nothing, 7 of the 16 passengers get sick in any case. The lots choose 8 of the 16 for the ginger group, and the number of sick ones among them follows the *hypergeometric distribution*:

$$
P(a\text{ sick with ginger})=\frac{\binom7a\binom9{8-a}}{\binom{16}8} .
$$

For $a=1$ this is $7\cdot36/12{,}870=0.0196$, and for $a=0$ it is $9/12{,}870=0.0007$. The other side, 6 or 7 sick with ginger, is just as probable. The sum of all four, that is of all tables which are at most as probable as the observed one, is the p-value of *Fisher's exact test*, 0.041. It is more than three times the 0.012 from the chi-square test.

![Left: hypergeometric probabilities with the four rare outcomes in red. Right: with 8 people per group the chi-square test rejects a true null hypothesis in up to 7.7% of the cases, Fisher's test in at most 2.1%](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data_small.svg)

The right panel compares the methods for groups of 8 when both have the same risk. The chi-square test at the level 0.05 raises a false alarm in up to 7.7% of the cases. Fisher's test keeps the level, but it is overly careful: its rate never exceeds 2.1%, and so it also misses more real effects. With Yates' correction the chi-square test behaves the same way.

A common rule says that the chi-square test may be used if all expected counts are at least 5. (The *expected* counts, not the observed ones.) It is a rule of thumb and rather strict. In large tables a few smaller values do little harm. If in doubt, use `scipy.stats.fisher_exact`, or shuffle the labels as we did above, which works for tables of any size.

It is tempting to merge categories until every count is large enough. That changes the question. Merging "poor" with "very poor" may be reasonable, but it should be decided by the meaning of the categories and not by looking at which version gives the smaller p-value. A cell that must be empty by definition, such as widows among those who never married, is another matter. It has no expected count, and the ordinary formula does not apply.

## What a table of counts cannot show

The test assumes that every person appears in the table exactly once and that the people do not influence each other. If 30 of the passengers belong to one travel group that ate the same spoiled fish, they count as 30 witnesses but are only one. If the same person is asked twice, the two answers belong together (question 2).

An association in a table can also come from a third variable, and in rare cases it even reverses when the table is split up. [Lesson 5](https://github.com/djeada/Statistics-Notes/blob/main/course/05-sampling-bias-and-simpson-s-paradox/theory.md) of the course shows such a case. Drawing lots, as on the ferry, protects against this. A survey has no such protection.

## Questions

**1.** A colleague enters the percentages of the ferry, 30, 70, 50 and 50, into the chi-square test and gets $X^2=8.33$ with $p=0.004$. What went wrong?

<details>
<summary>Answer</summary>

The test took the percentages for counts, as if there had been 100 people in each group instead of 60. The statistic is proportional to the number of people, so it is too large by the factor $100/60$: $5.0\cdot100/60=8.33$. With percentages from groups of 1,000 the error would go the other way. The test needs the original counts.

</details>

**2.** In another study 60 people make two crossings, once with ginger and once with placebo, in random order. With ginger 18 are sick, with placebo 30. In detail: 10 are sick both times, 8 only with ginger, 20 only with placebo and 22 never. Why is the ferry table the wrong one, although it has the same numbers? What is the right test?

<details>
<summary>Answer</summary>

The table would contain 120 entries from 60 people, and the two entries of a person are not independent. Only the 28 people whose two results differ say anything about ginger. If ginger did nothing, each of them would be equally likely to fall on either side, so we compare 20 to 8 with 14 to 14:

```math
X^2=\frac{(20-14)^2}{14}+\frac{(8-14)^2}{14}=\frac{(20-8)^2}{20+8}=5.14,
```

with one degree of freedom, $p=0.023$. This is *McNemar's test*. The exact version uses the binomial distribution with 28 trials and gives 0.036.

</details>

**3.** A student hands in the results of 120 throws of a die: 20, 20, 20, 20, 19 and 21. The chi-square statistic for a fair die is 0.1 with 5 degrees of freedom. Is this good evidence that the die is fair?

<details>
<summary>Answer</summary>

It rather suggests that nobody threw a die. The expected value of a chi-square variable with 5 degrees of freedom is 5. For a fair die, a result this close to the expectation has a probability of only 0.0004, about once in 2,500 attempts. The p-value of the goodness-of-fit test is close to 1, because it only looks for deviations that are too large. Here the left tail is the interesting one.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data.ipynb).

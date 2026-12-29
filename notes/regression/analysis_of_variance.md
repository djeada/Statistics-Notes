# Analysis of Variance

Does it help students to correct each other's work? Fifteen students are divided at random into three groups of five. The first gets no homework. The second does homework. The third does homework and then assesses that of a fellow student. At the end all write the same examination. The marks (made up, out of 100) are:

| | | | | | | mean |
|---|--:|--:|--:|--:|--:|--:|
| No homework | 52 | 60 | 61 | 67 | 70 | 62 |
| Homework | 61 | 66 | 70 | 72 | 81 | 70 |
| Homework and peer assessment | 66 | 71 | 76 | 80 | 82 | 75 |

The means rise: 62, 70, 75. But within each group the marks differ by about 20 points although everybody was treated alike. Three groups of five drawn from the *same* class would also have different means. Are these differences larger than that?

For two groups one would use a t test. For three or more there is the *analysis of variance*, ANOVA for short. The name is confusing at first, because the question is about means. The idea is this: chance alone makes the group means scatter, and from the scatter *inside* the groups we know by how much. If the means scatter more than that, something besides chance is at work.

## The idea in one line

Suppose that all three ways of learning are equally good, and that single marks have the variance $\sigma^2$. Then each group mean has the variance $\sigma^2/5$. The three means have the sample variance

$$
\frac{(62-69)^2+(70-69)^2+(75-69)^2}{3-1}=\frac{49+1+36}2=43 .
$$

So 43 should be about $\sigma^2/5$, and $\sigma^2$ about $5\cdot43=215$. But the marks inside the groups tell us directly how large $\sigma^2$ is, and the answer will be 49. The two estimates of the same number differ by the factor $215/49=4.39$. This factor is the *F statistic*. The rest of this note explains when it is too large to be an accident, and what follows if it is, or if it is not.

## Splitting the variation

Number the groups by $j=1,\ldots,k$ and the students inside a group by $i$. The mark of a student differs from the grand mean $\bar y=69$ for two reasons: the group is better or worse than average, and the student is better or worse than the group.

$$
y_{ij}-\bar y=(\bar y_j-\bar y)+(y_{ij}-\bar y_j) .
$$

For the student with 82 marks this reads $13=6+7$. Square and add over all students. Inside each group the deviations $y_{ij}-\bar y_j$ add up to zero while $\bar y_j-\bar y$ is constant, so the mixed terms disappear, and

$$
\underbrace{\sum_{j}\sum_i(y_{ij}-\bar y)^2}_{\mathrm{SST}}=\underbrace{\sum_jn_j(\bar y_j-\bar y)^2}_{\mathrm{SSB}}+\underbrace{\sum_j\sum_i(y_{ij}-\bar y_j)^2}_{\mathrm{SSW}} .
$$

The total variation SST is the sum of the variation *between* the groups and that *within* them. (Books and programs also call SSB "treatment" and SSW "error" or "residual".) In our example

$$
\mathrm{SSB}=5\cdot(49+1+36)=430,\qquad\mathrm{SSW}=194+222+172=588,\qquad\mathrm{SST}=1018 .
$$

![Left: the marks of the three groups with group means and grand mean, and one mark split into two parts; right: the F distribution with the observed value 4.39 in the upper 5 percent](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/regression/analysis_of_variance_decomposition.svg)

A sum of squares grows with the number of its terms. To compare them, divide by the *degrees of freedom*, the number of values that can vary freely. The three deviations of the group means add up to zero, which leaves $k-1=2$. Inside the groups each of the three means takes one away from the 15 students, which leaves $N-k=12$. The quotients are called mean squares:

| Source | Sum of squares | df | Mean square | F |
|---|--:|--:|--:|--:|
| between groups | 430 | 2 | MSB = 215 | 4.39 |
| within groups | 588 | 12 | MSW = 49 | |
| total | 1018 | 14 | | |

## Why the quotient works

What do the two mean squares estimate? The model says that every mark is the true mean of its group plus an error, $Y_{ij}=\mu_j+\varepsilon_{ij}$, and that all errors are independent with mean 0 and the same variance $\sigma^2$. Often one writes $\mu_j=\mu+\tau_j$, where $\mu$ is the mean of the $\mu_j$ weighted by the group sizes and $\tau_j$ is the *effect* of treatment $j$. The null hypothesis $H_0$ says that all $\mu_j$ are equal, or that all $\tau_j$ are 0.

MSW averages the variances of the groups, $s_1^2$, $s_2^2$ and $s_3^2$. Each of them estimates $\sigma^2$, whether or not the means are equal.

For SSB write $\mathrm{SSB}=\sum n_j\bar Y_j^2-N\bar Y^2$ and use the rule $E[Z^2]=E[Z]^2+\mathrm{Var}(Z)$. A group mean has the variance $\sigma^2/n_j$ and the grand mean $\sigma^2/N$. So

$$
E[\mathrm{SSB}]=\sum_jn_j\mu_j^2+k\sigma^2-N\mu^2-\sigma^2=(k-1)\sigma^2+\sum_jn_j(\mu_j-\mu)^2 .
$$

Divided by $k-1$ this is

$$
E[\mathrm{MSB}]=\sigma^2+\frac{\sum_jn_j\tau_j^2}{k-1} .
$$

MSB estimates $\sigma^2$ *plus* something that is zero under $H_0$ and positive otherwise. This is how a comparison of variances tests a comparison of means. Only large values of $F=\mathrm{MSB}/\mathrm{MSW}$ speak against $H_0$, so the test has one tail, although the means may differ in any direction.

If the errors are normal and $H_0$ is true, the quotient follows an [F distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/f_distribution.md) with $k-1$ and $N-k$ degrees of freedom, here 2 and 12. It exceeds 3.89 with a probability of 5 percent. Our 4.39 lies beyond, with the p-value 0.037. At the 5 percent level we reject $H_0$: such large differences would rarely arise if the three ways were equally good.

![The same three means with half the spread inside the groups, with the actual spread, and with twice the spread; F is 17.55, 4.39 and 1.10](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/regression/analysis_of_variance_spread.svg)

The figure shows that the means alone decide nothing. They are 62, 70 and 75 in all three panels. With half the spread the differences are obvious, with twice the spread they drown.

```python
from scipy.stats import f_oneway, tukey_hsd

none = [52, 60, 61, 67, 70]
homework = [61, 66, 70, 72, 81]
peers = [66, 71, 76, 80, 82]
print(f_oneway(none, homework, peers))
print(tukey_hsd(none, homework, peers))
```

The first line prints $F=4.388$ and the p-value 0.0371. We shall need the second.

## Which groups differ?

A small p-value says that *not all* means are equal. It does not say which. The obvious next step is to compare the pairs. The difference of two group means has the estimated standard error

$$
\mathrm{SE}=\sqrt{\mathrm{MSW}\Bigl(\frac1{n_i}+\frac1{n_j}\Bigr)}=7\sqrt{\frac25}=4.43 ,
$$

with all three groups contributing to MSW, and hence 12 degrees of freedom.

But whoever makes several tests has several chances of a false alarm. If all means are equal and each of the three pairs is tested at 5 percent, at least one test rejects with a probability of 11.6 percent. (The often quoted $1-0.95^3=14.3$ percent would hold for independent tests. These share the same groups.) With ten groups of five there are 45 pairs, and the probability is 59 percent.

The simplest remedy is *Bonferroni's*: multiply each p-value by the number of comparisons. *Tukey's* method is made for all pairs. It compares $\sqrt2|t|$ with the *studentized range* distribution, which describes the distance between the largest and the smallest of $k$ means, and gives intervals that are *all* right at the same time with a probability of 95 percent.

| Difference | | t | p-value, single | Bonferroni | Tukey |
|---|--:|--:|--:|--:|--:|
| peers − none | 13 | 2.94 | 0.012 | 0.037 | 0.031 |
| homework − none | 8 | 1.81 | 0.096 | 0.288 | 0.209 |
| peers − homework | 5 | 1.13 | 0.281 | 0.842 | 0.515 |

![Tukey's intervals for the three differences; only the one for peers minus none lies entirely above zero](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/regression/analysis_of_variance_pairs.svg)

Each interval reaches 11.8 marks to both sides. For homework with peer assessment against no homework it runs from 1.2 to 24.8. So this combination helps, by an amount that is known only very roughly. The question we started with, whether *peer assessment* adds something to homework, remains open. The interval from $-6.8$ to 16.8 allows a slight harm and a large benefit.

If you know beforehand which comparison matters, make only that one. Such a *planned contrast* needs neither a correction nor a significant F test first. For example, homework of either kind against none: the mean of the two homework groups is 72.5, which is 10.5 above 62, with the standard error $7\sqrt{\frac15+\frac1{10}}=3.83$. That gives $t=2.74$ and the p-value 0.018. It has to be fixed before looking at the data. More on this in [multiple comparisons](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md).

## If the test does not reject

Another study of the same question (made up as well) reports only its table. There were 41 students, $\mathrm{SSB}=98.4$ and $\mathrm{SSW}=723.8$, so

$$
F=\frac{98.4/2}{723.8/38}=\frac{49.2}{19.05}=2.58,\qquad\text{p-value }0.089 .
$$

It is tempting to write: "there is no difference between the groups." This is wrong. The test has *not found* one, and that is something else. A test can miss a difference that is there, and we can calculate how often.

Suppose that the true means in our own experiment are exactly 62, 70 and 75, with $\sigma=7$. Then peer assessment and homework are worth many marks. How often does an experiment with five students per group reject $H_0$?

![Probability of rejecting for 2 to 20 students per group when the true means are 62, 70 and 75; with 5 per group it is 0.64](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/regression/analysis_of_variance_power.svg)

Only in 64 of 100 cases. More than a third of such experiments end with a p-value above 0.05, although the difference is large and real. Whoever writes "no difference" each time is wrong each time. With ten students per group the *power* rises to 95 percent. The note on [errors of the first and second kind](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.md) shows how to choose the number of observations in advance.

So what can be said after $p=0.089$? "The data are compatible with equal means, and also with differences of the following size", followed by the intervals. For the study with 41 students we can estimate them. If the groups had about 14 members each, a difference of two means has the standard error $\sqrt{19.05\cdot2/14}=1.65$. A single 95% interval then reaches 3.3 marks to both sides. Whether 3 marks matter is for teachers to decide, not for the test. The summary table contains neither the means nor the group sizes, and so it cannot answer the interesting question at all. Report both.

## How large is the effect?

The share of the variation that goes with the groups is

$$
\eta^2=\frac{\mathrm{SSB}}{\mathrm{SST}}=\frac{430}{1018}=0.42 .
$$

This is too optimistic. Even if all means are equal, the group means differ by accident, and with 15 students and 3 groups $\eta^2$ is then $2/14=0.14$ on average. A correction subtracts what chance contributes:

$$
\omega^2=\frac{\mathrm{SSB}-(k-1)\mathrm{MSW}}{\mathrm{SST}+\mathrm{MSW}}=\frac{430-98}{1018+49}=0.31 .
$$

## It is a regression

Give each student two predictors: $x_1=1$ for homework only, else 0, and $x_2=1$ for homework with peer assessment, else 0. The [regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/multiple_regression.md) is

$$
\hat y=62+8x_1+13x_2 .
$$

The intercept is the mean of the group without homework, and the coefficients are the differences from it. The fitted value of each student is the group mean. So SSE is our SSW, SSR is SSB, $R^2$ is $\eta^2$, and the overall F test of the regression is the F test above. (A third column for the first group would make the columns add up to the column of ones, and the coefficients would no longer be determined.)

For this reason programs treat both with the same code, and one can combine them: groups together with a numerical predictor such as last year's mark, or two groupings at once, such as homework and school, with their interaction.

## What has to be true

*Independence* is the most important condition. Five students who sit in the same classroom with the same teacher are not five independent tests of a method. If whole classes are assigned to a method, then the class is the unit, and three classes give three observations, however many students they have. No calculation can repair this afterwards.

*Equal variances.* Our groups have the standard deviations 7.0, 7.4 and 6.6, which is harmless. How bad would it be if one were three times as large as the others? A simulation with equal means and 100,000 repetitions shows the share of false alarms at the 5 percent level:

| Group sizes | Standard deviations | F test | Welch's test |
|---|---|--:|--:|
| 5, 5, 5 | 7, 7, 21 | 8% | 5% |
| 5, 10, 20 | 21, 7, 7 | 24% | 6% |
| 5, 10, 20 | 7, 7, 21 | 1% | 5% |

With equal group sizes the damage is limited. If a *small* group has the large variance, MSW underestimates the noise, and every fourth test gives a false alarm. *Welch's* version does not assume equal variances and costs little when they are equal (`equal_var=False` in recent versions of `f_oneway`). It is a good default. For our fifteen students it gives the p-value 0.054 instead of 0.037, which shows how little one should make of the exact limit 0.05. The common advice, to test the variances first with Levene's test and then choose, works poorly in small groups, because that test rarely notices anything there. A rule of thumb accepts the ordinary F test if the largest standard deviation is at most twice the smallest and the groups are of similar size.

*Normal errors* make the F distribution exact. Look at the residuals $y_{ij}-\bar y_j$, not at all marks together, since those have three different centres. In moderately large groups the test tolerates deviations well, except for extreme values. With such data a test on ranks (Kruskal-Wallis) or a [permutation test](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/resampling.md) is an alternative.

## Questions

**1.** After the tests somebody summarizes: "no homework and homework do not differ, homework and peer assessment do not differ, but no homework and peer assessment do." How can that be?

<details>
<summary>Answer</summary>

As a statement about the true means it cannot: if the first two pairs were equal, the third would be, too. The mistake is to translate "not shown" by "does not differ". Correct is: the data show that 13 marks are more than chance, but for 8 and for 5 marks they do not decide. All three intervals are compatible with means of 62, 70 and 75.

</details>

**2.** Take only the first and the third group. Calculate a t test with a pooled variance and an analysis of variance, and compare.

<details>
<summary>Answer</summary>

$\mathrm{SSW}=194+172=366$ with 8 degrees of freedom gives the pooled variance $45.75$. The standard error is $\sqrt{45.75\cdot2/5}=4.28$ and $t=13/4.28=3.04$. For the analysis of variance the grand mean is 68.5, $\mathrm{SSB}=2\cdot5\cdot6.5^2=422.5$ and $F=422.5/45.75=9.23$. That is $t^2$ (before rounding), and the p-values agree (0.016). For two groups ANOVA is the two-sided t test.

</details>

**3.** An analysis of variance gives $F=0.05$ with 2 and 12 degrees of freedom. The groups are thus remarkably equal. Is that good news for $H_0$?

<details>
<summary>Answer</summary>

It does not speak against $H_0$, but it is suspicious. If $H_0$ is true, MSB and MSW estimate the same variance, and F is usually around 1. A value of 0.05 or less has a probability of only 5 percent. Perhaps the groups were not formed at random but balanced by hand, or the observations are not independent, or the data were tidied up.

</details>

**4.** The experiment is repeated with ten students per group, and by coincidence the group means and the variances $s_j^2$ are the same as before. What are F and the length of the intervals now?

<details>
<summary>Answer</summary>

MSB doubles to 430, because the same differences are now based on twice as many students. MSW stays at 49, so $F=8.78$ with 2 and 27 degrees of freedom and a p-value of 0.001. The standard error of a difference falls from 4.43 to $7\sqrt{2/10}=3.13$. The means are no more different than before. We only know them better.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/regression/analysis_of_variance.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/regression/analysis_of_variance.ipynb).

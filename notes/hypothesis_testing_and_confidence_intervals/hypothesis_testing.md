# Hypothesis Testing

A farmer wants to know whether a new fertilizer is worth its higher price. She splits each of her eight fields in two halves and tosses a coin to decide which half gets the new product. At harvest she weighs the grain. The numbers, in tonnes per hectare, are invented:

| Field | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Mean |
| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| Old fertilizer | 5.1 | 6.8 | 4.4 | 7.2 | 5.9 | 6.3 | 4.9 | 7.8 | 6.05 |
| New fertilizer | 5.5 | 6.9 | 4.9 | 7.1 | 6.2 | 6.9 | 4.9 | 8.0 | 6.30 |
| Difference | 0.4 | 0.1 | 0.5 | −0.1 | 0.3 | 0.6 | 0.0 | 0.2 | 0.25 |

The new halves yielded 0.25 tonnes more on average. But the two halves of a field never yield exactly the same, whatever is spread on them. Is 0.25 more than this natural unevenness would produce by itself?

A hypothesis test compares the observed effect with the effects that chance alone would bring about. The logic of this comparison, and the meaning of its result, the *p-value*, are the subject of the note on the [null hypothesis](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/null_hypothesis.md). Here we go through the whole procedure once, and then ask how to pick a test for other data.

## Before the harvest

Some decisions have to be made before anyone sees the data, because each of them could be bent afterwards until the result looks good.

*The quantity.* The farmer is paid by weight, so she cares about the mean difference in yield, $\mu_d$, over the kind of fields and seasons that hers represent.

*The hypotheses.* The null hypothesis is that the fertilizers are equally good, $H_0:\mu_d=0$. The alternative is $H_1:\mu_d\neq0$. This is the *two-sided* form, and it admits that the new product might be worse. A one-sided alternative, $\mu_d>0$ or $\mu_d<0$, is justified if a difference in the other direction would be treated just like no difference at all, and if this was decided in advance.

*The level.* She will reject $H_0$ if the p-value is at most $\alpha=0.05$. This limits the rate of false alarms to 5%. The number is a convention, not a law of nature. If a false alarm is expensive, choose a smaller one. How many fields are needed to find a real difference is the subject of the note on [type I and type II errors](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.md).

*The design.* Every field gets both products, and a coin decides which half gets which. We shall see how much depends on this.

## The statistic

Only the differences $d_1,\ldots,d_8$ matter for the question. Their mean is $\bar d=0.25$. To judge its size we need to know how much such a mean varies from experiment to experiment, and that is what the [standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md) measures.

The squared deviations of the eight differences from 0.25 add up to 0.42. So their standard deviation is $s_d=\sqrt{0.42/7}=0.245$, and the estimated standard error of the mean is $0.245/\sqrt8=0.0866$. The test statistic is the ratio

$$
t=\frac{\bar d-0}{s_d/\sqrt n}=\frac{0.25}{0.0866}=2.89 .
$$

The observed difference is almost three times as large as the usual error of such a mean. Most test statistics have this form: the distance between the estimate and the value under $H_0$, measured in standard errors. The unit cancels, and a yield in kilograms would give the same 2.89.

## The reference distribution

Is 2.89 a lot? If the differences are independent and normally distributed with mean 0, this ratio follows the [t distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md) with $n-1=7$ degrees of freedom. Its quantile $t_{0.975,7}$ is 2.365, so only 5% of all experiments without any effect end outside the range from $-2.365$ to 2.365. This outer part is the *rejection region*.

The coin offers a second way that needs no normal distribution. If the fertilizer has no influence, each field would have yielded the same on both halves as it did, and only the coin decided which half was called "new". Had it fallen the other way in field 1, the difference would have been $-0.4$ instead of $0.4$. The eight coins could have fallen in $2^8=256$ equally likely ways. The gray bars show the $t$ values of all of them.

![The 256 values of the statistic from all coin patterns follow the t curve with 7 degrees of freedom; the observed 2.89 lies in the rejection region on the right](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/hypothesis_testing_reference.svg)

The t distribution gives a p-value of 0.023. Of the 256 coin patterns, 12 lead to a value at least as far from 0 as ours, which is a p-value of $12/256=0.047$. With only eight fields the two do not agree closely, but both lie below 0.05. The second method is a [permutation test](https://github.com/djeada/Statistics-Notes/blob/main/course/18-permutation-tests/theory.md).

```python
import numpy as np
from scipy import stats

old = np.array([5.1, 6.8, 4.4, 7.2, 5.9, 6.3, 4.9, 7.8])
new = np.array([5.5, 6.9, 4.9, 7.1, 6.2, 6.9, 4.9, 8.0])
result = stats.ttest_rel(new, old)
print(result.statistic, result.pvalue)      # 2.887 and 0.0234
print(result.confidence_interval())         # 0.045 to 0.455
```

What if the farmer had planned a one-sided test, with $H_0:\mu_d\leq0$? Then $H_0$ contains many values, and it is not obvious which one to calculate with. Split the statistic for a true mean $\mu_d$:

$$
\frac{\bar d}{s_d/\sqrt n}=\frac{\bar d-\mu_d}{s_d/\sqrt n}+\frac{\mu_d}{s_d/\sqrt n} .
$$

The first part has the same t distribution whatever $\mu_d$ is. The second part is negative for $\mu_d<0$ and makes large values rarer. So within $H_0$ false alarms are most frequent at the border $\mu_d=0$. If we calculate there, the level holds for all the other values too. The one-sided p-value is $0.023/2=0.012$.

## What to conclude, and what to write down

Since $0.023\leq0.05$, the farmer rejects $H_0$. Had the p-value been larger, she would *not have rejected* it, which is not the same as showing that the products are equally good.

Is the new fertilizer worth its price? Suppose it pays off from 0.15 tonnes per hectare on. The test has nothing to say about this number. The [confidence interval](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md) does:

$$
0.25\pm2.365\cdot0.0866=0.25\pm0.205,
$$

that is, from 0.05 to 0.45 tonnes.

![Left: yields of the eight fields, joined by lines that mostly rise a little. Right: the eight differences, their mean 0.25 and the 95% interval, which excludes 0 but contains the profitable 0.15](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/hypothesis_testing_fields.svg)

Zero lies outside, so an effect is likely. But 0.15 lies inside, so it remains open whether the effect is large enough. A useful report would be: "The new fertilizer yielded 0.25 tonnes per hectare more (95% interval 0.05 to 0.45; paired t test, $t=2.89$ with 7 degrees of freedom, $p=0.023$)." It contains the size, its uncertainty and the method. "The difference was significant" contains none of these.

The opposite case is common with large data sets. With 1,000 fields and the same scatter, a mean difference of 0.02 tonnes would give $t=2.58$ and $p=0.010$. It would be significant and of no use to anybody.

## How much the design decides

What if we overlook that the numbers belong together in pairs, and compare eight "old" with eight "new" halves as two independent groups? The means still differ by 0.25. But now the standard error is

$$
\sqrt{\frac{s_{\mathrm{old}}^2+s_{\mathrm{new}}^2}{n}}=\sqrt{\frac{1.194^2+1.122^2}8}=0.579,
$$

nearly seven times as large. The statistic drops to $t=0.43$ with $p=0.67$, and the same 16 numbers show nothing.

The reason is that some fields yield 5 tonnes and others 8. In the comparison of two groups this enters as noise. In the differences it cancels, because each field is compared with itself. The variance of a difference is

$$
\mathrm{Var}(\text{new}-\text{old})=\sigma_{\mathrm{new}}^2+\sigma_{\mathrm{old}}^2-2\rho\thinspace\sigma_{\mathrm{new}}\sigma_{\mathrm{old}},
$$

and here the two halves of a field have a correlation of $\rho\approx0.98$. The last term removes nearly everything. Without correlation it removes nothing, and pairing brings no gain.

The analysis must follow the design and not the other way round. Pairs have to be analyzed as pairs. Independent groups must not be joined into pairs that do not exist.

## Choosing a test

Three questions lead to a test. What quantity is the question about: a mean, a proportion, a whole distribution, a relation between two variables? How were the data collected: one group, pairs, independent groups? And is the reference distribution believable for these data?

| Question | Data | Usual test | $H_0$ |
| --- | --- | --- | --- |
| Mean against a fixed value | one sample | one-sample t test | $\mu=\mu_0$ |
| Mean change | pairs | paired t test | $\mu_d=0$ |
| | | Wilcoxon signed-rank test | the differences are distributed symmetrically around 0 |
| Difference of two means | two independent groups | Welch's t test | $\mu_1=\mu_2$ |
| Do values in one group tend to be larger? | two independent groups | Mann-Whitney U test | both groups have the same distribution |
| Several means | independent groups | [analysis of variance](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/analysis_of_variance.md), one-way or two-way | all means are equal |
| Do some groups tend to be larger? | several independent groups | Kruskal-Wallis test | all groups have the same distribution |
| | several measurements on the same subjects | Friedman test | the conditions do not matter for the ranking |
| Proportions, frequencies, association of categories | counts | [chi-square test, Fisher's exact test](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data.md) | given proportions, or independence |
| Linear or monotone relation | two numerical variables | test of [Pearson's or Spearman's correlation](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/correlation.md) | the correlation is 0 |

The rank tests (Wilcoxon, Mann-Whitney, Kruskal-Wallis, Friedman, Spearman) replace the values by their order. They are little disturbed by outliers and need no normal distribution. But they are not a spare version of the t test. The Mann-Whitney test asks whether a value from one group tends to exceed a value from the other. It says nothing about means, and about medians only if the two distributions have the same shape. So choose by the quantity you want to know. If you pay a courier by the hour, his mean time counts, however skewed the times are.

For two independent means there are two t tests. The older one assumes equal variances in both groups and merges them into a *pooled* variance. Welch's version estimates them separately. The figure shows what happens if the assumption is wrong. The group sizes are 10 and 40, the means are equal, and each point comes from 20,000 simulated experiments.

![False alarm rates: Welch's test stays at 5% for all ratios of the standard deviations, the pooled test ranges from almost 0 to 29%](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/hypothesis_testing_false_alarms.svg)

If the small group has the larger spread, the pooled test raises a false alarm in up to 29% of the experiments. When the variances are equal, Welch's test gives away only a little power. So use it as the default. In SciPy this has to be requested with `ttest_ind(a, b, equal_var=False)`.

It is tempting to test the data for normality first and to choose the t test only if they pass. But small samples pass because the check hardly notices anything, and large ones fail because of deviations that do not matter for a mean. Look at a plot, think about how the data arise, and compare with a permutation test when in doubt.

The assumption that no test can repair is independence. If the farmer had weighed ten samples from each half, she would have 160 numbers, but still only eight fields.

## The size of an effect

Tonnes per hectare can be compared with a price. Points on a questionnaire cannot, and then one often divides the difference by a standard deviation. *Cohen's d* for two groups is

$$
d=\frac{\bar x_1-\bar x_2}{s_p},\qquad s_p=\sqrt{\frac{(n_1-1)s_1^2+(n_2-1)s_2^2}{n_1+n_2-2}} .
$$

Unlike $t$, it does not grow with the sample size. By a convention that goes back to Jacob Cohen, 0.2 is called small, 0.5 medium and 0.8 large.

Our fields show how little such labels can carry. Compared with the spread between fields, $s_p=1.16$, the fertilizer has $d=0.25/1.16=0.22$, a small effect. Compared with the spread of the differences, as is often done for pairs, it is $0.25/0.245=1.02$, a large one. The fertilizer is the same. Always say which standard deviation was used, and give the difference in its own unit when it has one.

## Questions

**1.** On 25 plots with a new fertilizer the mean yield is 2.1 tonnes per hectare with $s=0.3$. The old product is known to yield 2.0. The one-sided test gives $t=1.67$ and $p=0.054$. The project leader writes: "The fertilizer has no effect." What would you write? And what is missing in the design?

<details>
<summary>Answer</summary>

The estimated gain is 0.10 tonnes, with the standard error $0.3/\sqrt{25}=0.06$ and the 95% interval $0.10\pm2.064\cdot0.06$, from $-0.02$ to 0.22. The data are compatible with no gain, and equally with a gain of 0.2. They do not decide the question. In the design a comparison is missing. The 2.0 come from other years or other plots, so weather and soil could account for a difference as well as the fertilizer. The old product should have been used in the same season, with a coin or a random number deciding on which plots.

</details>

**2.** Bag A contains black and white marbles in equal numbers, bag B only black ones. You hold one of the bags, draw ten marbles with replacement and get 9 black ones. What is the p-value of $H_0$: "it is bag A"? Which bag is it?

<details>
<summary>Answer</summary>

With bag A, 9 or 10 black marbles have the probability $(10+1)/1024=0.011$. So $H_0$ is rejected at the level 0.05. But a white marble cannot come from bag B, so it certainly is bag A. A small p-value says that the data fit $H_0$ badly. Whether they fit the alternative any better has to be checked too.

</details>

**3.** Which test would you choose? (a) Blood pressure of 20 patients before and after a treatment. (b) Which of two couriers has the lower mean delivery time, from 60 and 80 deliveries with some very long ones. (c) Visitors of a website see one of two versions, and either click or do not. (d) Ratings from 1 to 5 in three branches of a shop.

<details>
<summary>Answer</summary>

(a) A paired t test on the 20 differences. To learn whether the treatment caused the change, a control group is needed. (b) Welch's t test, since the question is about means and the samples are not small. A permutation test or a bootstrap interval would be a good check because of the long deliveries. A Mann-Whitney test would answer another question. (c) A comparison of two proportions: a chi-square test, or Fisher's exact test if there are few clicks. [Lesson 19](https://github.com/djeada/Statistics-Notes/blob/main/course/19-a-b-testing-and-effect-sizes/theory.md) works through one. (d) A Kruskal-Wallis test, because the order of the ratings is meaningful but their distances may not be.

</details>

**4.** After the harvest the farmer notices that field 6 has the largest gain, 0.6. She repeats the test with field 6 left out "because it is an outlier", and then again without field 4, where the gain is negative. She reports the smallest p-value of the three. What is wrong?

<details>
<summary>Answer</summary>

The level of 5% holds for one test that was fixed in advance. Among several analyses of the same data, the smallest p-value is below 0.05 more often than that, even if the fertilizer does nothing. A field may be left out for a reason that has nothing to do with its result, such as a flooded half, and best before the harvest is weighed. Otherwise report the planned analysis and mention the others.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/hypothesis_testing_and_confidence_intervals/hypothesis_testing.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/hypothesis_testing_and_confidence_intervals/hypothesis_testing.ipynb).

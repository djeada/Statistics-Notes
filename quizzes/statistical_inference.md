# Statistical Inference Quiz

Notes: [Hypothesis Testing](../notes/hypothesis_testing_and_confidence_intervals/hypothesis_testing.md), [Null Hypothesis and P-value](../notes/hypothesis_testing_and_confidence_intervals/null_hypothesis.md), [Confidence Intervals](../notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md), [Type I and Type II Errors](../notes/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.md), [Multiple Comparisons](../notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md), [Analysis of Categorical Data](../notes/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data.md), [Analysis of Variance](../notes/regression/analysis_of_variance.md), [Student's t Distribution](../notes/sampling_and_sampling_distributions/student_t_distribution.md), [F Distribution](../notes/sampling_and_sampling_distributions/f_distribution.md), [Resampling](../notes/resampling_and_model_assessment/resampling.md), [Bayesian vs Frequentist Statistics](../notes/extensions/bayesian_vs_frequentist.md)

Questions on p-values, confidence intervals, error rates and power, on the usual tests, and on what happens when many tests are made.

#### Q. A shop compares the delivery times of two couriers. Which statement can serve as the **null hypothesis** of a test?

* [x] $\mu_1 = \mu_2$
* [ ] $\bar x_1 = \bar x_2$
* [ ] $\mu_1 \neq \mu_2$
* [ ] $\bar x_1 - \bar x_2$ is small

> **Explanation:** A hypothesis is about the process that produces the data, not about the sample. The sample means are known, so there is nothing to test about them. The statement $\mu_1 \neq \mu_2$ does not say how large the difference is, so it does not predict what the data should look like.

#### Q. A supplier promises that a battery lasts 10 hours on average. A consumer group wants to show that it lasts **less** and says so before the test. Which alternative hypothesis fits?

* [ ] $H_1: \mu = 10$
* [ ] $H_1: \mu > 10$
* [ ] $H_1: \bar x < 10$
* [x] $H_1: \mu < 10$

> **Explanation:** The alternative is what one would conclude if the null hypothesis is rejected, here that the mean of all batteries is below 10 hours. A statement about $\bar x$ can be read off the data and needs no test. If a longer life mattered as well, the alternative would be $\mu \neq 10$.

#### Q. A die shows nine sixes in 24 rolls. The one-sided **p-value** for the hypothesis that it is fair is 0.012. What has this probability?

* [x] A fair die showing nine or more sixes in 24 rolls
* [ ] The die being fair, given that nine sixes were rolled
* [ ] A fair die showing exactly nine sixes in 24 rolls
* [ ] A loaded die showing nine or more sixes in 24 rolls

> **Explanation:** The p-value is calculated as if $H_0$ were true, and it counts every result at least as extreme as the observed one. It cannot say how probable it is that $H_0$ is true. For that one would have to know how common loaded dice are.

#### Q. A two-sided z test gives $z = -2.5$. What is the p-value?

* [ ] 0.0062
* [x] 0.0124
* [ ] 0.0500
* [ ] 0.9938

> **Explanation:** A standard normal variable falls below $-2.5$ with probability 0.0062. A two-sided test also counts the values above 2.5, so the p-value is $2 \cdot 0.0062 = 0.0124$. The sign of $z$ only tells the direction.

#### Q. A two-sided test gives p = 0.06. The researcher notices that the effect points in the direction he hoped for, switches to a one-sided test and reports p = 0.03. What is wrong?

* [ ] The one-sided p-value would be 0.12 and not 0.03
* [ ] A one-sided test needs twice as many observations
* [ ] One-sided tests are only allowed if the standard deviation is known
* [x] With the side chosen afterwards, false alarms occur in 10% of cases

> **Explanation:** Whoever picks the side after seeing the data uses both tails, with 5% in each. The one-sided value of 0.03 is calculated correctly, but it may only be used if the direction was fixed in advance and a result on the other side would have been treated like no effect.

#### Q. A study with 12 patients per group compares a new drug with the usual one and gets p = 0.08. The level was 0.05. Which sentence belongs in the report?

* [x] The data do not decide which drug is better
* [ ] The new drug works no better than the usual one
* [ ] The new drug is better with a probability of 92%
* [ ] The new drug is better, only not quite significantly

> **Explanation:** A p-value above 0.05 means that the evidence is too weak to reject $H_0$, not that $H_0$ is true. With 12 patients per group even a useful effect is easily missed. The confidence interval for the difference shows which effects are still possible.

#### Q. Many studies test hypotheses that are in fact true, with a continuous test statistic. What does the histogram of their **p-values** look like?

* [x] Flat between 0 and 1
* [ ] Bell-shaped around 0.5
* [ ] Highest near 1
* [ ] Highest near 0.05

> **Explanation:** Under $H_0$ every p-value is equally likely. That is why the level 0.05 gives a false alarm in 5% of the cases. A peak near 0 in such a histogram is a sign that some of the hypotheses are false.

#### Q. A field tests 1,000 ideas, of which 100 are right. The level is 0.05 and the power 0.80. What share of the **significant** results is wrong?

* [ ] 5%
* [ ] 20%
* [x] 36%
* [ ] 90%

> **Explanation:** Of the 900 wrong ideas $900 \cdot 0.05 = 45$ come out significant, and of the 100 right ones $100 \cdot 0.80 = 80$. So 45 of 125 significant results are wrong, which is 36%. The level of 5% is a share of the wrong ideas, not of the significant results.

#### Q. A trial with 200,000 participants finds that a drug lowers blood pressure by 0.3 mmHg, with p < 0.001. How should this be read?

* [ ] The tiny p-value shows that the drug is a strong one
* [ ] The drug works with a probability of more than 99.9%
* [ ] The result is a false alarm because the effect is so small
* [x] The drug has an effect, but it is too small to help anyone

> **Explanation:** With enough data even a trivial effect becomes significant. The p-value mixes the size of the effect with the amount of data. Whether 0.3 mmHg matters is a medical question, and one looks at the estimate and its interval to answer it.

#### Q. Two studies of the same drug get p = 0.04 and p = 0.06, with similar estimates. Which conclusion is reasonable?

* [ ] The second study refutes the first
* [ ] One of the studies must contain a mistake
* [ ] The drug helps only the patients of the first study
* [x] The two studies agree and can be combined

> **Explanation:** "One is significant and the other is not" does not mean that they differ from each other. The two p-values lie on different sides of a threshold but are almost the same. To compare studies, compare the estimates and their intervals.

#### Q. The 95% confidence interval for a difference $\mu_1 - \mu_2$ goes from $-0.4$ to 3.2. What does the matching two-sided test of $\mu_1 = \mu_2$ at the level 0.05 say?

* [x] It does not reject, since 0 lies in the interval
* [ ] It rejects, since most of the interval is positive
* [ ] It rejects, since the center of the interval is not 0
* [ ] The interval alone does not tell

> **Explanation:** The interval contains exactly those values that the test at the level 0.05 does not reject. It says more than the test: a difference of 0 is possible, and so is one of 3.

#### Q. Two kitchen scales are compared, and a difference of up to 5 g would not matter. Which result supports the statement that they **agree well enough**?

* [ ] A p-value of 0.70 from three weighings
* [ ] A 95% interval for the difference from $-30$ to 28 g
* [ ] A 95% interval for the difference from 1 to 9 g
* [x] A 95% interval for the difference from $-1$ to 2 g

> **Explanation:** To show that a difference is small, the whole interval has to lie between $-5$ and 5 g. That it contains 0 is neither enough nor necessary. A large p-value from three weighings only shows that there were few data.

#### Q. The 95% confidence interval for the mean weight of coffee bags goes from 246.6 to 250.2 g. What does the 95% refer to?

* [x] The share of samples for which the method catches the true mean
* [ ] The share of bags that weigh between 246.6 and 250.2 g
* [ ] The chance that the next sample mean falls between 246.6 and 250.2 g
* [ ] The share of the time during which the true mean lies in the interval

> **Explanation:** The true mean is fixed, and the interval varies from sample to sample. About 95 of 100 such intervals catch it, and nobody can see whether this one does. Single bags scatter much more, and the mean of a new sample falls into the interval less often than in 95% of the cases.

#### Q. An interval shall have the confidence level 99% instead of 95% but keep its length. How many more observations are needed? The normal quantiles are 2.576 and 1.960.

* [ ] About 4% more
* [ ] About 31% more
* [ ] About 300% more
* [x] About 73% more

> **Explanation:** The length is proportional to the quantile divided by $\sqrt n$. The quantile grows by the factor $2.576/1.960 = 1.314$, so $\sqrt n$ has to grow by the same factor and $n$ by its square, 1.73.

#### Q. A sample of 25 values has the mean 100, and the population standard deviation is known to be 15. What is the 95% confidence interval for the mean?

* [ ] 70.6 to 129.4
* [x] 94.1 to 105.9
* [ ] 95.1 to 104.9
* [ ] 97.0 to 103.0

> **Explanation:** The standard error is $15/\sqrt{25} = 3$ and the margin $1.96 \cdot 3 = 5.88$. The widest option uses 15 instead of the standard error. The range from 95.1 to 104.9 is the 90% interval, and 97 to 103 adds just one standard error.

#### Q. Nine measurements have the mean 20 and the sample standard deviation $s = 3$. The 0.975 quantile is 2.306 for 8 degrees of freedom and 1.960 for the normal distribution. What is the 95% interval for the mean?

* [ ] 13.08 to 26.92
* [x] 17.69 to 22.31
* [ ] 18.04 to 21.96
* [ ] 19.00 to 21.00

> **Explanation:** The estimated standard error is $3/\sqrt 9 = 1$. Because $s$ is only an estimate, the quantile of the t distribution belongs here, and the margin is 2.306. With 1.960 the interval is too short, and 13.08 to 26.92 forgets the root of $n$.

#### Q. In a random sample of 100 people, 40 support a proposal. What is the margin of error of the usual 95% interval for the share of supporters?

* [ ] 0.049
* [x] 0.096
* [ ] 0.240
* [ ] 0.400

> **Explanation:** The estimated standard error is $\sqrt{0.4 \cdot 0.6/100} = 0.049$, and the margin is 1.96 times as large. So the poll says 40% give or take about 10 percentage points.

#### Q. None of 50 inspected parts is broken. What does the formula $\hat p \pm 1.96\sqrt{\hat p(1-\hat p)/n}$ give for the share of broken parts?

* [x] From 0 to 0, which claims far too much
* [ ] From 0 to 0, which is right because no part was broken
* [ ] From $-0.06$ to 0.06, of which only the upper half counts
* [ ] Nothing, because one would have to divide by zero

> **Explanation:** The standard error is calculated from $\hat p = 0$ and becomes 0 as well. But a share of 5% would give 50 good parts in a row with probability $0.95^{50} = 0.077$, so it is not excluded. The Wilson interval or an exact interval gives a sensible upper limit.

#### Q. Instead of 100 bags of coffee 10,000 are weighed. What happens to the 95% intervals for the mean of all bags and for the weight of the **next bag**?

* [ ] Both shrink to about a tenth
* [ ] Both shrink to about a hundredth
* [ ] The second shrinks to a tenth, the first hardly changes
* [x] The first shrinks to a tenth, the second hardly changes

> **Explanation:** The error of the mean is $\sigma/\sqrt n$ and becomes ten times as small. The next bag has the variance $\sigma^2$ of a single bag, however well the mean is known, so its interval stays near $\pm 1.96\sigma$.

#### Q. A scale always shows 1 g too much. What happens to the confidence interval for the mean weight when more and more bags are weighed on it?

* [x] It closes in on a value 1 g too high
* [ ] It closes in on the true mean
* [ ] It becomes 1 g wider to allow for the error
* [ ] It keeps its length but moves by 1 g

> **Explanation:** The margin of error describes only the luck of the draw. An error that is the same in every measurement does not average out, and more data make us more certain of the wrong value.

#### Q. The standard deviation is about 12 minutes, and the 95% interval for the mean shall have a margin of at most 3 minutes. How many observations are needed?

* [ ] 8
* [ ] 16
* [x] 62
* [ ] 246

> **Explanation:** From $1.96 \cdot 12/\sqrt n \leq 3$ follows $n \geq 7.84^2 = 61.5$, rounded up to 62. Someone who forgets to square gets 8, and 246 would be needed for a margin of 1.5 minutes.

#### Q. A smoke alarm tests the hypothesis "there is no fire". Its owner makes it less sensitive, so that burnt toast no longer sets it off. What happens to the errors?

* [ ] Both type I and type II errors become rarer
* [ ] Type I errors become more common, type II errors rarer
* [ ] Type I errors become rarer, type II errors stay as they were
* [x] Type I errors become rarer, type II errors more common

> **Explanation:** A false alarm is a type I error, a missed fire a type II error. Moving the threshold trades one for the other. Only a better detector reduces both, just as a study needs more or better data.

#### Q. One hundred laboratories test the same useless drug at the level 0.05. How many of them find a significant effect, and how many would it be with **twice as many patients** each?

* [x] About 5, and again about 5 with twice the patients
* [ ] About 5, and about 2 or 3 with twice the patients
* [ ] About 5, and about 10 with twice the patients
* [ ] None, and none with twice the patients

> **Explanation:** If the drug does nothing, the level alone decides how often there is a false alarm, whatever the sample size. More patients raise the power, that is, the chance to find an effect that exists.

#### Q. A study with a given number of patients is planned at the level 0.05. Which change raises its **power** and keeps the promised rate of false alarms?

* [ ] Testing at the level 0.01
* [x] Averaging three measurements per patient
* [ ] Aiming at a smaller effect
* [ ] Testing every week and stopping when p < 0.05

> **Explanation:** Averages of three measurements scatter less, so the same effect stands out more clearly. A lower level and a smaller effect reduce the power. Testing every week finds more, but it also gives a false alarm in far more than 5% of the studies without an effect.

#### Q. A study has the power 0.80 for a true difference of 5. What does this mean?

* [ ] A significant result is right with probability 0.80
* [ ] The true difference is at least 5 with probability 0.80
* [x] A true difference of 5 is missed with probability 0.20
* [ ] Without a true difference the result is significant with probability 0.20

> **Explanation:** Power is the probability of rejecting $H_0$ if the true difference has a certain size, so $\beta = 1 - 0.80 = 0.20$ belongs to the difference 5. For a smaller difference the power is lower. Without any difference the test rejects with the probability $\alpha$.

#### Q. A two-sided z test for one mean at the level 0.05 shall find a shift of 5 with a power of 0.80. The standard deviation is 10. How many observations are needed? Use $z_{0.975} = 1.96$ and $z_{0.80} = 0.84$.

* [ ] 6
* [ ] 16
* [x] 32
* [ ] 63

> **Explanation:** The formula is $n = (1.96 + 0.84)^2 \cdot 100/25 = 31.4$, rounded up to 32. For two groups the variances of both means add up, so 63 per group are needed. Leaving out the 0.84 gives 16, but then the power is only one half.

#### Q. The standard error of a difference is 2, and the true difference is 4. What is the power of a two-sided z test at the level 0.05?

* [ ] 0.05
* [ ] 0.25
* [x] 0.52
* [ ] 0.95

> **Explanation:** The result is significant if the observed difference exceeds $1.96 \cdot 2 = 3.92$. The observed differences scatter around 4, so a little more than half of them lie above this threshold. For a power of 0.80 the true difference has to be about 2.8 standard errors.

#### Q. The true difference is 2, and the standard error of each study is also 2. What do the studies with a **significant** result (two-sided, level 0.05) report?

* [ ] A difference close to 2 on average, since the estimate is unbiased
* [ ] A difference closer to 2 than that of the other studies
* [ ] A difference below 2, since large differences are rare
* [x] A difference of at least 3.9 in one direction or the other

> **Explanation:** To be significant, the estimate has to be at least $1.96 \cdot 2 = 3.92$ in size, about twice the truth. The average over all studies is right, but the significant ones are a selection. So if only these are published, small studies exaggerate.

#### Q. A researcher plans 100 patients, tests after every tenth one, and stops as soon as p < 0.05. The drug does nothing. How often will he report an effect?

* [x] In about 19% of such studies
* [ ] In less than 5% of such studies
* [ ] In exactly 5% of such studies
* [ ] In about 40% of such studies

> **Explanation:** Each look gives chance another opportunity. With ten independent tests it would be $1 - 0.95^{10} = 0.40$, but the ten looks share most of their data, so it is less. The level holds for one test at the planned size.

#### Q. A sample of 36 values has the mean 52 and the standard deviation 6. What is the t statistic for $H_0: \mu = 50$?

* [ ] 0.33
* [ ] 0.50
* [x] 2.00
* [ ] 12.0

> **Explanation:** The estimated standard error is $6/\sqrt{36} = 1$, and the mean is 2 above the claimed value, so $t = 2$ with 35 degrees of freedom. Dividing by $s$ instead of the standard error gives 0.33, which describes the size of the effect and not the evidence.

#### Q. For five measurements a 95% interval uses the factor 2.776 instead of 1.96. What is the reason?

* [ ] The mean of five measurements is biased
* [x] Now and then the five values lie close together by luck
* [ ] The t distribution leans to the side of the larger values
* [ ] Five measurements have a larger standard deviation than fifty

> **Explanation:** The interval is measured with $s$, and $s$ itself scatters. When the five values happen to lie close together, they suggest a precision that is not there. The larger factor makes up for such samples, so that 95% of the intervals still catch the mean.

#### Q. In 25 patients the differences between two treatments have the mean 1.5 and the standard deviation 3. What is the statistic of the **paired t test**?

* [ ] 0.5
* [x] 2.5
* [ ] 7.5
* [ ] 12.5

> **Explanation:** A paired test is a one-sample test on the differences. The estimated standard error is $3/\sqrt{25} = 0.6$, and $t = 1.5/0.6 = 2.5$ with 24 degrees of freedom.

#### Q. Two kinds of soles are compared. In which design is a **paired** t test right?

* [ ] 20 runners get sole A and 20 other runners sole B
* [ ] 20 runners get sole A and 20 runners of the same average age sole B
* [x] 20 runners wear sole A on one foot and sole B on the other
* [ ] 20 soles are taken from factory A and 20 from factory B

> **Explanation:** Pairs arise when each value of one sample belongs to one particular value of the other, here through the runner. The differences then no longer contain that some people run more than others. Equal average ages make groups similar but form no pairs.

#### Q. Blood pressure before and after a treatment has the standard deviation 10 each time, and the two values of a person have the correlation 0.9. What is the standard deviation of the **differences**?

* [ ] 1.00
* [x] 4.47
* [ ] 14.1
* [ ] 20.0

> **Explanation:** The variance of a difference is $100 + 100 - 2 \cdot 0.9 \cdot 10 \cdot 10 = 20$, with the root 4.47. Without correlation it would be 200, with the root 14.1. This is what pairing gains, and with little correlation it gains little.

#### Q. Group A has 10 values with $s = 12$, group B has 40 values with $s = 4$. Which test should compare the means?

* [ ] The pooled t test
* [ ] The paired t test
* [ ] The Wilcoxon signed-rank test
* [x] Welch's t test

> **Explanation:** Pooling lets the 40 even values speak for the 10 scattered ones. The pooled standard error is 2.24, while the honest one, $\sqrt{144/10 + 16/40}$, is 3.85. The pooled test would therefore raise far too many false alarms. The other two tests need pairs.

#### Q. Two groups of 11 and 21 values have the sample variances 4 and 10. What is the **pooled variance**?

* [ ] 2.83
* [ ] 7.00
* [x] 8.00
* [ ] 14.0

> **Explanation:** The variances are weighted with their degrees of freedom, $(10 \cdot 4 + 20 \cdot 10)/30 = 8$. The plain average 7 treats both groups alike although the second one knows more, and 2.83 is the pooled standard deviation.

#### Q. The guests of two hotels, different people in each, give ratings from 1 to 5. Which test uses only the **order** of the ratings?

* [x] Mann-Whitney U test
* [ ] Welch's t test
* [ ] Wilcoxon signed-rank test
* [ ] Friedman test

> **Explanation:** The Mann-Whitney test compares two independent groups by their ranks. The signed-rank test is made for pairs, and the Friedman test for several ratings by the same people. Welch's test calculates means, which takes the step from 1 to 2 to be as large as the one from 4 to 5.

#### Q. In one of two groups the largest of all values, 90, was typed as 900. Which result does **not** change?

* [ ] The statistic of Welch's t test
* [ ] The statistic of the pooled t test
* [ ] The ratio of the two sample variances
* [x] The statistic of the Mann-Whitney test

> **Explanation:** The Mann-Whitney test only uses ranks, and the largest value stays the largest. The mean and above all the variance of the group change a lot. In the t tests such an outlier makes the standard error large, so that a real difference may be hidden.

#### Q. Two large samples come from the same strongly skewed distribution. How does the classical **F test for equal variances** at the level 0.05 behave?

* [ ] It rejects in 5% of cases, since the variances are equal
* [ ] It rejects in 5% of cases, since the samples are large
* [x] It rejects far more often than in 5% of cases
* [ ] It practically never rejects, since skewness hides differences

> **Explanation:** The F distribution of $S_1^2/S_2^2$ needs normal data. Variances of data with a long tail scatter more than it allows, and larger samples do not cure this. The analysis of variance uses the same distribution for means and is much sturdier.

#### Q. Two groups of 20 have the means 105 and 100, and the standard deviation is 10. In a repetition with 80 per group, means and standard deviation are the same. What happens to $t$ and to **Cohen's d**?

* [ ] Both double
* [x] $t$ doubles, $d$ stays the same
* [ ] Both stay the same
* [ ] $d$ doubles, $t$ stays the same

> **Explanation:** Cohen's $d = 5/10 = 0.5$ measures the difference in standard deviations and has no $n$ in it. The standard error is halved by four times the data, so $t$ grows from 1.58 to 3.16. The effect is no larger, only better known.

#### Q. An analysis of variance with four groups gives p = 0.003. What may be concluded?

* [x] The four population means are not all equal
* [ ] Each of the four population means differs from the others
* [ ] The group with the largest sample mean has the largest population mean
* [ ] The variances of the four populations are not all equal

> **Explanation:** The F test asks one question, whether all means are equal. It does not say which ones differ. Three equal means and one that stands out can give the same p-value as four different ones. Comparisons of pairs come afterwards.

#### Q. An analysis of variance with 3 groups and 30 observations gives SSB = 60 and SSW = 270. What is F?

* [ ] 0.22
* [ ] 2.00
* [x] 3.00
* [ ] 6.00

> **Explanation:** Each sum of squares is divided by its degrees of freedom: $\mathrm{MSB} = 60/2 = 30$ and $\mathrm{MSW} = 270/27 = 10$, so $F = 3$ with 2 and 27 degrees of freedom. The quotient 0.22 of the raw sums means little, because they have different numbers of terms.

#### Q. All population means are equal. What value of the **F statistic** does one expect in an analysis of variance?

* [ ] About 0, because the groups do not differ
* [x] About 1, because MSB and MSW estimate the same variance
* [ ] About 4, because this is the usual critical value
* [ ] About the number of groups minus 1

> **Explanation:** Sample means differ even when the population means do not, by about as much as the scatter within the groups lets us expect. If they were much more alike, with F close to 0, one would ask whether the data arose at random.

#### Q. Five varieties are compared in pairs, with a t test at the level 0.05 for each pair. What is the problem?

* [x] There are 10 pairs, so a false alarm somewhere is likely
* [ ] There are 5 pairs, so a false alarm somewhere is likely
* [ ] A t test for two groups must not be used if other groups exist
* [ ] The tests have too little power, because each uses all the data

> **Explanation:** Five groups form $5 \cdot 4/2 = 10$ pairs, and each test has its own chance of a false alarm. An analysis of variance asks one question about all means, and Tukey's or Bonferroni's method allows the pairs to be compared afterwards.

#### Q. In an experiment with five equally good varieties somebody looks for the largest and the smallest mean and runs an ordinary t test **on these two only**. Why is the p-value too small?

* [ ] The t test needs the data of all five varieties
* [ ] Extreme means have a smaller standard error than the others
* [x] Picking the extremes amounts to making all ten comparisons
* [ ] The p-value is right, since only one test was made

> **Explanation:** The largest of ten differences was chosen after looking at the data, and it is large even if nothing is going on. Tukey's method uses the distribution of exactly this quantity, the distance between the largest and the smallest of several means.

#### Q. In a table with 200 people a row has the total 60 and a column the total 50. What is the **expected count** of their common cell if rows and columns are independent?

* [ ] 12.5
* [x] 15.0
* [ ] 25.0
* [ ] 55.0

> **Explanation:** The column holds $50/200 = 0.25$ of all people. Under independence it also holds this share of the row, $60 \cdot 0.25 = 15$. In general it is row total times column total divided by the number of all people.

#### Q. A coin shows 30 heads in 50 tosses. What is the **chi-square statistic** for a fair coin?

* [ ] 1.0
* [x] 2.0
* [ ] 5.0
* [ ] 10.0

> **Explanation:** One expects 25 heads and 25 tails, so the statistic is $25/25 + 25/25 = 2$ with one degree of freedom. It is below 3.84, the value that a fair coin exceeds in 5% of cases. Forgetting the tails gives 1.

#### Q. In a chi-square test one cell has the observed count 1 and the expected count 9. All other counts are larger. Does this break the rule of thumb about **small counts**?

* [ ] Yes, because every observed count should be at least 5
* [ ] Yes, because observed and expected count differ by more than 5
* [ ] No, because the rule only applies to tables with two rows
* [x] No, because the rule is about the expected counts

> **Explanation:** The curve is a good approximation if the expected counts are not too small, usually at least 5. An observed count of 1 where 9 were expected is not a flaw of the test but a hint that $H_0$ may be wrong.

#### Q. Which question fits a **chi-square test of independence**?

* [ ] Do coffee drinkers sleep fewer hours on average than tea drinkers?
* [ ] Do people sleep less, the more cups of coffee they drink?
* [x] Do men and women choose coffee, tea and water in different proportions?
* [ ] Did the same 50 people switch from coffee to tea after a campaign?

> **Explanation:** The test needs a table of counts in which every person appears once, here sex against drink. Hours of sleep call for a t test or a correlation. If the same people are asked twice, the two answers belong together, and McNemar's test is the right one.

#### Q. In one group 50% fall ill, in the other 20%. What is the **odds ratio**?

* [ ] 0.3
* [ ] 2.5
* [x] 4.0
* [ ] 5.0

> **Explanation:** The odds are $0.5/0.5 = 1$ and $0.2/0.8 = 0.25$, with the ratio 4. The risk is only 2.5 times as large. The two numbers are close to each other only if the event is rare, so an odds ratio of 4 must not be read as four times the risk.

#### Q. Ten independent tests are made at the level 0.05, and all ten null hypotheses are true. What is the probability of **at least one** false alarm?

* [ ] 0.05
* [ ] 0.10
* [x] 0.40
* [ ] 0.50

> **Explanation:** All ten tests stay quiet with probability $0.95^{10} = 0.60$, so at least one gives an alarm with probability 0.40. The product $10 \cdot 0.05 = 0.50$ is the expected number of false alarms and an upper limit for this probability.

#### Q. Four tests have the p-values 0.010, 0.014, 0.030 and 0.040. How many hypotheses do **Bonferroni**, **Holm** and **Benjamini-Hochberg** reject at 0.05, in this order?

* [ ] 1, 1 and 2
* [x] 1, 2 and 4
* [ ] 2, 2 and 4
* [ ] 4, 2 and 1

> **Explanation:** Bonferroni compares all with $0.05/4 = 0.0125$ and rejects one. Holm compares the second with $0.05/3 = 0.0167$ and rejects it too, but 0.030 is above $0.05/2$, and it stops. For Benjamini-Hochberg the largest p-value has to be at most 0.05, which it is, so all four are rejected.

#### Q. Five tests have the p-values 0.001, 0.012, 0.031, 0.038 and 0.300. How many does the **Benjamini-Hochberg** method reject at the level 0.05?

* [ ] 1
* [ ] 2
* [ ] 3
* [x] 4

> **Explanation:** The thresholds are 0.01, 0.02, 0.03, 0.04 and 0.05. The third p-value is above its threshold, but the fourth, 0.038, is below 0.04. What counts is the largest rank below the line, and everything before it is rejected as well.

#### Q. A laboratory tests 20,000 genes and will examine the hits again in a second experiment. A few false hits are acceptable, but as many real ones as possible should be found. What fits best?

* [ ] No correction, at the level 0.05
* [ ] Bonferroni, at the level 0.05
* [ ] Holm, at the level 0.05
* [x] Benjamini-Hochberg, at the level 0.05

> **Explanation:** Benjamini-Hochberg limits the expected share of false hits in the list. Bonferroni and Holm guard against even a single one and miss most real effects at such a number of tests. Without a correction up to $20{,}000 \cdot 0.05 = 1{,}000$ false hits would flood the second experiment.

#### Q. Ten outcomes are so strongly correlated that all ten tests always give the **same p-value**. All null hypotheses are true, and Bonferroni's method is used with 0.05. How often is there a false alarm?

* [x] In 0.5% of cases
* [ ] In 4.9% of cases
* [ ] In 5% of cases
* [ ] In 40% of cases

> **Explanation:** Each test uses the level $0.05/10 = 0.005$, and since all tests agree, ten tests have no more chances than one. For independent tests it would be $1 - 0.995^{10} = 0.049$. Bonferroni always keeps its promise, but with dependent tests one pays for alarms that never come.

#### Q. Ten patients were assigned by lot to a drug or a placebo. What does a **permutation test** of the difference in means shuffle?

* [ ] The measurements within each group, with the labels kept
* [x] The labels "drug" and "placebo", with all measurements kept
* [ ] The signs of the measurements, with their sizes kept
* [ ] The patients of each group, drawn with replacement

> **Explanation:** If the drug does nothing, each patient would have had the same result with the other label. So every assignment that the lots could have produced is equally likely, and the p-value is the share of them with a difference at least as large. Shuffling within a group changes no mean, and drawing with replacement is the bootstrap.

#### Q. A **bootstrap** of the median of 12 repair times uses 1,000 resamples. What does one gain by using 100,000?

* [ ] The standard error of the median becomes ten times as small
* [ ] The interval catches the true median in more than 95% of cases
* [x] The result hardly depends on the random numbers any more
* [ ] The median itself becomes a better estimate

> **Explanation:** More resamples describe more sharply what the 12 values imply, and nothing else. The uncertainty that comes from having only 12 repairs stays the same. Only more repairs reduce it.

#### Q. A player hits 9 of 12 throws, and $p$ is his true rate. Which statement needs a **prior distribution**?

* [ ] The likelihood is largest at $p = 0.75$
* [x] $p$ exceeds one half with a probability of 90%
* [ ] For $p = 0.5$, nine or more hits have a probability of 7%
* [ ] The method used catches $p$ in at least 95% of all series

> **Explanation:** A probability for $p$ itself exists only if one starts with a distribution of $p$ and updates it with the data. The other statements treat $p$ as fixed: they say how probable data are for a given $p$ or how reliable a method is.

#### Q. Blood pressure is measured on 10 days in each of 20 patients, and the 200 values are treated as **independent**. What happens to the tests?

* [ ] They lose power, since the values of a patient are alike
* [ ] They stay valid, since the mean is still estimated without bias
* [ ] They reject too rarely, since the standard error is too large
* [x] They reject too often, since the standard error is too small

> **Explanation:** Ten values of one patient resemble each other and carry less information than values of ten patients. The formula $s/\sqrt{200}$ counts them as if they were 200 witnesses. Work with one mean per patient, or use a model that knows about the patients.

#### Q. In a survey people who own a dog are healthier than others, with p = 0.0001. What does this small p-value rule out?

* [x] That chance alone is a good explanation for the difference
* [ ] That owners differ from others in age or income
* [ ] That healthy people are more likely to get a dog
* [ ] That the difference is too small to matter

> **Explanation:** A test only deals with the luck of the draw. Dog owners may be younger or richer, or people may get a dog because they are fit. Such explanations are removed by assigning the groups by lot, not by a smaller p-value.

# Quizzes on Statistical Inference

Cards on tests, p-values, confidence intervals and errors, with one question each and a short answer behind it. The numbers in the examples are made up.

## Hypothesis Testing

<details>
<summary>What is a null hypothesis?</summary>

It is a statement about the process behind the data that is exact enough to predict what the data should look like, such as "she guesses", $p = 0.5$, or "both means are equal", $\mu_1 = \mu_2$. A test asks whether the data fit this prediction.

</details>

<details>
<summary>Why does a hypothesis never mention the sample mean?</summary>

The sample mean is known, so there is nothing to test about it. Hypotheses are about the unknown population: $\mu = 250$ is one, $\bar x = 250$ is not.

</details>

<details>
<summary>What can you conclude when a test does not reject the null hypothesis?</summary>

Only that the data are compatible with it. They are usually compatible with many other values as well, and the confidence interval shows which ones. With few data hardly anything is rejected, whatever the truth is.

</details>

<details>
<summary>What does a test statistic measure?</summary>

How far the data are from the null hypothesis, in units of what chance usually does. For a mean it is $t = \dfrac{\bar x - \mu_0}{s/\sqrt n}$. With $\bar x = 52$, $\mu_0 = 50$, $s = 6$ and $n = 36$ the mean lies 2 estimated standard errors above the claimed value.

</details>

<details>
<summary>When is a one-sided test justified?</summary>

When a result in the other direction would be treated just like no effect, and this was decided before the data were seen. Whoever chooses the side afterwards uses both tails and has twice as many false alarms, 10% instead of 5%.

</details>

<details>
<summary>Which decisions belong before the data are collected?</summary>

The quantity to be compared, the hypotheses, the level, the number of observations and the test. Each of them could otherwise be bent until the result looks good, and then the level no longer means anything.

</details>

## Confidence Intervals

<details>
<summary>What does the 95% of a confidence interval refer to?</summary>

To the method. If the study were repeated many times, about 95% of the intervals would contain the true value. Whether the one interval at hand is among them, nobody can see.

</details>

<details>
<summary>How do you calculate a 95% interval for a mean?</summary>

Go $t_{0.975,n-1} \cdot s/\sqrt n$ to both sides of $\bar x$. For nine values with mean 20 and $s = 3$ the quantile is 2.306 and the interval goes from 17.7 to 22.3.

</details>

<details>
<summary>Why is the t quantile larger than the normal one?</summary>

Because $s$ is only an estimate and is sometimes too small by luck. For five values the factor is 2.78 instead of 1.96. With 100 values it is 1.98, and the difference no longer matters.

</details>

<details>
<summary>How many more data does an interval of half the length need?</summary>

Four times as many. The length is proportional to $1/\sqrt n$, so ten times the precision costs a hundred times the data.

</details>

<details>
<summary>What is the connection between a 95% interval and a test at the level 0.05?</summary>

The interval contains exactly the values that the two-sided test does not reject. An interval from $-0.4$ to 3.2 for a difference includes 0, so the test does not reject "no difference". The interval also shows that a difference of 3 is possible.

</details>

<details>
<summary>Does a 95% interval for the mean contain 95% of the single values?</summary>

No. It is about the mean and shrinks with more data, while single values keep their scatter $\sigma$. A range for the next value is called a prediction interval, and with many data it is about $\bar x \pm 1.96\sigma$ if the values are normal.

</details>

## Type I and Type II Errors

<details>
<summary>What is a type I error?</summary>

A false alarm: the null hypothesis is true, and the test rejects it. The level $\alpha$ limits how often this happens. Of 100 studies of a useless drug about 5 find an effect at the level 0.05, however many patients they have.

</details>

<details>
<summary>What is a type II error?</summary>

A missed effect: the null hypothesis is false, and the test does not reject it. Its probability $\beta$ depends on how large the effect is, so it can only be given for a particular effect.

</details>

<details>
<summary>What happens to type II errors when the level is lowered?</summary>

They become more common. With $\alpha = 0.01$ instead of 0.05 the evidence has to be stronger, and more real effects are missed. Only better or more data reduce both errors.

</details>

<details>
<summary>Why may you not test again and again while the data come in?</summary>

Each look is another opportunity for a false alarm. With ten equally spaced looks and stopping at the first p < 0.05, about 19% of the studies without any effect end with a significant result.

</details>

## P-values

<details>
<summary>What is a p-value?</summary>

The probability, calculated as if the null hypothesis were true, of a result at least as extreme as the observed one. If someone guesses the right one of two glasses 12 times out of 16, the one-sided p-value is $2517/65536 = 0.038$, because guessers do this or better in 3.8% of cases.

</details>

<details>
<summary>Is the p-value the probability that the null hypothesis is true?</summary>

No. It takes the hypothesis for true and asks about the data. If 900 of 1,000 tested ideas are wrong, the level is 0.05 and the power 0.80, then 45 of the 125 significant results are false alarms, that is 36%.

</details>

<details>
<summary>Does a small p-value mean a large effect?</summary>

No, it mixes the size of the effect with the amount of data. In a trial with 200,000 people a difference of 0.3 mmHg in blood pressure can have p < 0.001 and still help nobody. Look at the estimate and its interval.

</details>

<details>
<summary>How are p-values distributed when the null hypothesis is true?</summary>

Evenly between 0 and 1, if the statistic is continuous. So 5% of them fall below 0.05, and this is why the level is the rate of false alarms.

</details>

## Significance Levels

<details>
<summary>What does the significance level promise?</summary>

That a true null hypothesis is rejected in at most the share $\alpha$ of all cases. It says nothing about how many of the significant results are right, and it holds only for a test that was fixed in advance.

</details>

<details>
<summary>Is 0.05 a law of nature?</summary>

No, it is a custom. If a false alarm would be expensive, a smaller level is sensible, and if a missed effect would be worse, a larger one. In either case p = 0.049 and p = 0.051 say practically the same.

</details>

## Power of a Test

<details>
<summary>What is the power of a test?</summary>

The probability that the test rejects the null hypothesis if there is an effect of a given size, $1 - \beta$. A power of 0.80 for a difference of 5 means that a true difference of 5 is missed in one of five studies.

</details>

<details>
<summary>What raises the power of a study?</summary>

More observations, less scatter, a larger effect to look for, or a higher level. Less scatter is often the cheapest: comparing each patient with himself can save more than half of the patients.

</details>

<details>
<summary>How many patients per group does a comparison of two means need?</summary>

About $n = 2(z_{1-\alpha/2} + z_{1-\beta})^2\sigma^2/\Delta^2$, where $\Delta$ is the smallest difference that matters. For $\Delta = 5$, $\sigma = 10$, the level 0.05 and the power 0.80 this gives 63. Half the difference needs four times as many.

</details>

<details>
<summary>Why do small studies with a significant result exaggerate?</summary>

Because only an exaggerated estimate gets over the threshold. If the true difference is 2 and the standard error is 2 as well, an estimate has to be at least $1.96 \cdot 2 = 3.9$ in size to be significant at the level 0.05.

</details>

## Multiple Testing

<details>
<summary>Why is it a problem to run many tests?</summary>

Every test has its own chance of a false alarm. With $m$ independent tests of true null hypotheses, at least one is significant with probability $1 - (1 - \alpha)^m$. At the level 0.05 this is 40% for ten tests and 64% for twenty.

</details>

<details>
<summary>How does the Bonferroni correction work?</summary>

Each of the $m$ tests uses the level $\alpha/m$, so ten tests use 0.005 instead of 0.05. Then even a single false alarm has at most the probability $\alpha$, whether the tests are independent or not. The price is that more real effects are missed.

</details>

<details>
<summary>What does the false discovery rate control?</summary>

The expected share of false alarms among the rejected hypotheses. The method of Benjamini and Hochberg sorts the p-values, looks for the largest rank $k$ whose p-value is at most $k\alpha/m$, and rejects the first $k$. It suits long lists of candidates that will be checked again.

</details>

## Common Tests

<details>
<summary>When do you use a paired test?</summary>

When each value of one sample belongs to one particular value of the other, such as before and after in the same patient. One tests the differences. If the two values of a pair are strongly correlated, the differences scatter much less than the values themselves.

</details>

<details>
<summary>Why is Welch's t test the safer choice for two independent groups?</summary>

It does not assume equal variances. If the smaller group scatters more, the pooled t test makes its standard error too small and gives far too many false alarms. If the variances happen to be equal, Welch's test loses almost nothing.

</details>

<details>
<summary>What do rank tests gain and lose?</summary>

They use only the order of the values, so an outlier has little influence and the data need not be normal. But they no longer compare means. If the mean is what counts, such as the total cost of all repairs, a rank test answers another question.

</details>

<details>
<summary>What does a chi-square test compare?</summary>

Observed counts $O$ with the counts $E$ that one expects under the null hypothesis, by $\sum (O - E)^2/E$. For 30 heads in 50 tosses this is $25/25 + 25/25 = 2$. The entries must be counts and not percentages, and every person may appear only once.

</details>

<details>
<summary>What does the F statistic of an analysis of variance compare?</summary>

The scatter between the group means with the scatter within the groups: $F = \mathrm{MSB}/\mathrm{MSW}$, where each sum of squares was divided by its degrees of freedom, $k - 1$ and $N - k$. If all population means are equal, F is usually near 1.

</details>

<details>
<summary>What does a significant analysis of variance leave open?</summary>

Which of the means differ. It only says that they are not all equal. Tukey's method then compares all pairs and keeps the probability of even one false alarm at the chosen level.

</details>

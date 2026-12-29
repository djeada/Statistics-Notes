# Multiple Comparisons

"Supplement lifts the mood", says the advertisement, "scientifically proven, $p=0.041$." The study behind it compared the supplement with a placebo, and it did not only measure mood. It measured ten things. (Study and numbers are invented.)

| Rank | Outcome | p-value |
| ---: | --- | ---: |
| 1 | iron level | 0.001 |
| 2 | fatigue | 0.004 |
| 3 | reaction time | 0.006 |
| 4 | grip strength | 0.012 |
| 5 | sleep | 0.026 |
| 6 | memory | 0.028 |
| 7 | mood | 0.041 |
| 8 | weight | 0.09 |
| 9 | pulse | 0.35 |
| 10 | skin | 0.72 |

If the supplement had no effect at all, each of these tests would still have a chance of 5% to fall below 0.05. With ten tests there are ten such chances. How small must a p-value be to count, when it is one of ten?

The answer depends on what we want to be protected from. One can ask that the whole study contains no false alarm at all. Or one can accept some, as long as they are a small part of all discoveries. This note derives a method for each: Bonferroni and Holm for the first, Benjamini and Hochberg for the second.

## Ten chances for a false alarm

Suppose all $m$ null hypotheses are true and the tests are independent. Each one stays silent with probability $1-\alpha$, all of them with probability $(1-\alpha)^m$. So the probability of at least one false alarm is

$$
1-(1-\alpha)^m .
$$

For $\alpha=0.05$ this is 40% with ten tests and 64% with twenty. It is called the *family-wise error rate*, because it belongs to the family of tests as a whole.

![The chance of at least one false alarm rises from 5% to 40% at ten tests and 64% at twenty; with correlated tests it rises more slowly; with the level divided by m it stays at 5%](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/multiple_comparisons_family.svg)

Outcomes of the same people are usually correlated. Then false alarms tend to come together, and the probability of having any is lower. For ten tests with correlations of 0.5 it is 29% in a simulation. The *expected number* of false alarms does not care about correlation. It is always $m\alpha$. In 800 tests of true null hypotheses at the level 0.01, one expects 8 false alarms.

Physicists call this the *look-elsewhere effect*: a bump in the data is less remarkable when one has looked for bumps in many places.

## Bonferroni: divide the level

The simplest remedy is to test each hypothesis at the level $\alpha/m$. Why does this work? Of the $m$ null hypotheses let $m_0$ be true. We do not know how many or which. The probability that at least one of several events happens is at most the sum of their probabilities, no matter how the events depend on each other. Hence

$$
P(\text{at least one false alarm})\leq m_0\cdot\frac{\alpha}{m}\leq\alpha .
$$

For the supplement the level becomes $0.05/10=0.005$. Iron and fatigue pass. Mood does not come close.

The same rule can be written with the p-values. Multiply each by $m$, cut off at 1, and compare with $\alpha$. This *adjusted p-value* is $10\cdot0.041=0.41$ for mood.

The proof uses no assumption about dependence, and that is the strength of the method. For independent tests hardly anything is wasted: ten tests at the level 0.005 give a false alarm with probability $1-0.995^{10}=0.049$. For strongly correlated tests the bound is loose, and one pays for false alarms that would not have occurred.

## Holm: the same promise, more rejections

Bonferroni divides by 10 because all ten null hypotheses might be true. But after iron has been rejected, we act as if at most nine are. So why not divide by 9 from then on?

Holm's method goes through the p-values from the smallest to the largest. The one with rank $i$ is compared with

$$
\frac{\alpha}{m-i+1},
$$

that is, with $\alpha/m$, then $\alpha/(m-1)$, and so on. It stops at the first p-value that fails, and everything from there on is not rejected.

| Rank | Outcome | p-value | Holm's threshold | |
| ---: | --- | ---: | ---: | --- |
| 1 | iron level | 0.001 | 0.05/10 = 0.0050 | rejected |
| 2 | fatigue | 0.004 | 0.05/9 = 0.0056 | rejected |
| 3 | reaction time | 0.006 | 0.05/8 = 0.0063 | rejected |
| 4 | grip strength | 0.012 | 0.05/7 = 0.0071 | stop |

Reaction time is gained in comparison with Bonferroni.

It may look like cheating to relax the threshold on the way. The proof shows that it is not. Among the $m_0$ true null hypotheses look at the one with the smallest p-value, and let $i$ be its rank. All hypotheses before it are false, and there are at most $m-m_0$ of these. So $i\leq m-m_0+1$, and its threshold satisfies

$$
\frac{\alpha}{m-i+1}\leq\frac{\alpha}{m_0} .
$$

For a false alarm to happen, the procedure must get past this one. Then some true null hypothesis has a p-value of at most $\alpha/m_0$. There are $m_0$ of them, and by the sum of probabilities this happens with probability at most $m_0\cdot\alpha/m_0=\alpha$.

Holm's thresholds are never below Bonferroni's, and the promise and the assumptions are the same. So for tests there is no reason to prefer Bonferroni, except that it can be done in the head. Its other merit is that it carries over directly to confidence intervals: ten intervals with a level of 99.5% each are all right at once with probability at least 95%.

## Benjamini-Hochberg: another promise

Suppose a laboratory tests 1,000 genes to choose candidates for further study. It can live with a few false ones on the list. What it cannot afford is to miss most of the real ones, because the threshold is $0.05/1000$.

Let $R$ be the number of rejected hypotheses and $V$ the number of false alarms among them. The share $V/R$ (taken as 0 if nothing is rejected) is the *false discovery proportion*. In a real study it is unknown. Its expected value

$$
\mathrm{FDR}=E\left[\frac{V}{\max(R,1)}\right]
$$

is the *false discovery rate*, and this is what the method of Benjamini and Hochberg keeps below $\alpha$.

The idea can be seen without a proof. Suppose we reject everything up to a p-value of $c$. Then we expect about $m_0c\leq mc$ false alarms. If $k$ hypotheses are rejected in total, the share of false ones is roughly at most $mc/k$. This is at most $\alpha$ if $c\leq k\alpha/m$. So the more we reject, the more generous the threshold may be.

The procedure: sort the p-values, compare the one of rank $k$ with $k\alpha/m$, find the *largest* rank for which it is at or below this line, and reject this hypothesis and all before it.

![Ten sorted p-values with the lines of three methods: Bonferroni is flat, Holm rises late, Benjamini-Hochberg is a straight line under which the sixth p-value lies](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/multiple_comparisons_thresholds.svg)

For the supplement the thresholds rise in steps of 0.005. Look at the critical ranks:

| Rank | Outcome | p-value | $k\cdot0.05/10$ | |
| ---: | --- | ---: | ---: | --- |
| 4 | grip strength | 0.012 | 0.020 | below |
| 5 | sleep | 0.026 | 0.025 | above |
| 6 | memory | 0.028 | 0.030 | below, the last one |
| 7 | mood | 0.041 | 0.035 | above |

The largest rank below the line is 6, so the first six are rejected. Sleep is among them, although it misses its own threshold. In contrast to Holm, the procedure does not stop at the first failure. It would be odd to reject memory and not sleep, which has the smaller p-value.

In Python:

```python
from statsmodels.stats.multitest import multipletests

p = [0.001, 0.004, 0.006, 0.012, 0.026, 0.028, 0.041, 0.09, 0.35, 0.72]
for method in ("bonferroni", "holm", "fdr_bh"):
    reject, adjusted, *_ = multipletests(p, alpha=0.05, method=method)
    print(method, reject.sum(), adjusted[6].round(3))
# bonferroni 2 0.41
# holm 3 0.164
# fdr_bh 6 0.059
```

So seven outcomes are significant without a correction, six after Benjamini-Hochberg, three after Holm and two after Bonferroni. Mood, the one in the advertisement, survives none of them.

For independent tests the proof is short. Take one true null hypothesis with p-value $p_i$. Let $r$ be the number of rejections there would be if $p_i$ were replaced by 0. This number depends only on the other p-values. If hypothesis $i$ is rejected, then lowering its p-value further changes nothing, so $R=r$. One can check that it is rejected exactly if $p_i\leq r\alpha/m$. In that case it contributes $1/r$ to the share of false discoveries, otherwise nothing. Since $p_i$ is [spread evenly](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/null_hypothesis.md) between 0 and 1 and independent of $r$, its expected contribution is

$$
\frac1r\cdot P\left(p_i\leq\frac{r\alpha}{m}\right)=\frac1r\cdot\frac{r\alpha}{m}=\frac{\alpha}{m} .
$$

The number $r$ cancels, and that is the reason for the straight line. There are $m_0$ true null hypotheses, so $\mathrm{FDR}=\alpha m_0/m\leq\alpha$.

The guarantee also holds for certain kinds of positive dependence, but not for every kind. A variant by Benjamini and Yekutieli holds always. It divides $\alpha$ by $1+\frac12+\cdots+\frac1m$, which is 2.93 for $m=10$, and rejects only iron in our example.

## What the promises are worth

We simulated 1,000 studies with 1,000 independent tests each. In every study 100 effects are real, and an uncorrected test at the level 0.05 finds such an effect with a probability of 85%.

![Left: without correction 85 real and 45 false rejections, with Bonferroni and Holm 15 real and almost no false ones, with Benjamini-Hochberg 50 real and 2 false. Right: the share of false discoveries varies from study to study between 0 and about 15%](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/multiple_comparisons_simulation.svg)

Without a correction the list contains 85 real effects and 45 false ones. Every third discovery is wrong. Bonferroni and Holm make the list clean, but 85 of the 100 real effects are missing. When only few of many hypotheses are false, Holm gains almost nothing over Bonferroni, because $m-i+1$ stays close to $m$. Benjamini-Hochberg finds 50 real effects with 2 false ones among them.

The right panel is a warning. The 5% are an average over many studies. In 39% of the simulated studies more than 5% of the discoveries were false, in some about 15%. Nor does the promise hold for a single item on the list. The hypotheses just below the line are far less certain than those at the top.

Which method to use follows from what happens after the test. If each rejection has consequences of its own, such as the approval of a drug, use Holm. If the rejections are candidates that will be tested again, use Benjamini-Hochberg. If all null hypotheses are true, every rejection is a false one, the share $V/R$ is 1 as soon as anything is rejected, and the two error rates are the same.

## Which tests belong to the family?

The formulas need $m$, and $m$ is easier to calculate with than to determine.

Sometimes it is plain. To compare five groups in pairs, one makes $5\cdot4/2=10$ comparisons. (For means there is a sharper method for exactly this case, Tukey's. An [analysis of variance](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/analysis_of_variance.md) tests all means at once.)

Often the family is invisible. Someone tries three definitions of the outcome, looks at men and women separately, leaves out two outliers, and reports the version that worked. The article shows one p-value, but many were possible. No correction can repair this afterwards, because nobody knows the number. This is called *data snooping*, and it does not require bad intentions. John Ioannidis argued in [a well-known essay](https://journals.plos.org/plosmedicine/article?id=10.1371/journal.pmed.0020124) that under plausible assumptions about power, bias and the number of attempts most published findings may be false. That is a calculation in a model, not a count of wrong articles, but the model shows which habits do the damage.

Two habits help. The first is to write down the main question and its analysis before the data are seen, and to call everything else exploration. The second is to split the data. Search in one part as freely as you like, and then test the few surviving ideas once in the other part. The family is then as small as the number of these ideas. "Once" matters. Whoever returns to the second part with an improved idea has turned it into search material. The note on [model validation](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/validation_and_model_selection.md) treats the same problem for predictions. Repeated looks at growing data are another hidden family, see [type I and type II errors](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.md).

A correction has a price as well. It turns false alarms into missed effects, and it does so for every question that was added out of curiosity. The best protection against multiple comparisons is to ask fewer questions.

## Questions

**1.** The company replies: "We were only interested in mood. The other nine outcomes were recorded for completeness, so no correction is needed." When is this a valid argument?

<details>
<summary>Answer</summary>

If mood was named as the only main outcome before the data were seen, and this can be proved, for instance by an entry in a public register. Then $m=1$ for the main question, and 0.041 may be compared with 0.05. If mood was chosen afterwards, the argument would have worked for any of the ten outcomes, and that is the family of ten. It is suspicious that iron, fatigue and reaction time have smaller p-values and are not mentioned.

</details>

**2.** Three independent tests have the p-values 0.047, 0.048 and 0.049. What do Bonferroni, Holm and Benjamini-Hochberg decide at $\alpha=0.05$? Does the result make sense?

<details>
<summary>Answer</summary>

Bonferroni and Holm compare the smallest one with $0.05/3=0.0167$ and reject nothing. Benjamini-Hochberg starts at the other end. The largest p-value has the threshold $3\cdot0.05/3=0.05$, and $0.049\leq0.05$, so all three are rejected. If all three null hypotheses were true, all three p-values would be at most 0.05 with probability $0.05^3=0.000125$. So taken together the three do say something, although no single one is convincing.

</details>

**3.** A drug is approved only if it improves *both* pain and mobility, each tested at the level 0.05. Must the level be corrected for two tests?

<details>
<summary>Answer</summary>

No. The corrections protect against "at least one false alarm is enough". Here one is not enough. Suppose the drug does not help against pain. Then an approval requires a false alarm in the pain test, whose probability is at most 0.05, whatever happens with mobility. What suffers is the power. If both effects are real and each test finds its effect with probability 0.8, independent tests both succeed only with probability 0.64.

</details>

**4.** Benjamini-Hochberg with $\alpha=0.05$ returns a list of 200 genes. A colleague concludes: "At most 10 of them are false, and each gene is real with a probability of 95%." Correct both statements.

<details>
<summary>Answer</summary>

The average share of false discoveries over many such studies is at most 5%. In this one it can be larger, so 10 is a rough expectation and not a limit. The second statement treats all genes alike. Those with tiny p-values are very likely real, while among those close to the threshold the share of false ones is much higher than 5%.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/hypothesis_testing_and_confidence_intervals/multiple_comparisons.ipynb).

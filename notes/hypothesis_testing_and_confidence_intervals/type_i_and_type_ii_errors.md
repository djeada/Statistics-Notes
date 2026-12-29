# Type I and Type II Errors

A new drug is said to lower blood pressure by 5 mmHg more than the usual one. From patient to patient the reduction varies with a standard deviation of about 10 mmHg. A clinic plans to try it on 20 patients and to give the usual drug to 20 others. (Drug and numbers are invented.)

Suppose the drug is exactly as good as promised. What is the chance that this study will find a significant difference? It is 35%. In two of three cases the clinic will report that no significant difference was found, about a drug that works. This can be calculated before the first patient is asked, and then it can be avoided.

## Two ways to be wrong

A [test](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/hypothesis_testing.md) of the null hypothesis $H_0$ ("no difference") either rejects it or does not. Reality has two possibilities as well, which makes four cases.

| | $H_0$ rejected | $H_0$ not rejected |
| --- | --- | --- |
| $H_0$ is true | type I error, false alarm | right |
| $H_0$ is false | right | type II error, missed effect |

A court faces the same two dangers. It can convict an innocent person or acquit a guilty one. Demanding more evidence prevents the first and makes the second more frequent. Only better evidence helps against both.

The probability of a type I error is limited by the level $\alpha$, which we choose. The probability of a type II error is called $\beta$, and $1-\beta$, the probability of finding an effect that exists, is the *power* of the test.

The two are not of the same kind. "No difference" is one exact statement, so there is one $\alpha$. "There is a difference" may mean 1 mmHg or 20 mmHg, and a large difference is easier to find than a small one. So there is no such thing as *the* $\beta$ of a study. It has to be calculated for a particular true difference.

## Both errors in one picture

Let $\Delta$ be the true difference between the mean reductions of the two drugs, and $\sigma=10$ the standard deviation in either group. With $n$ patients per group the observed difference $D$ of the two means has the [standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md)

$$
\mathrm{SE}=\sqrt{\frac{\sigma^2}n+\frac{\sigma^2}n}=\sigma\sqrt{\frac2n},
$$

which is $10\sqrt{2/20}=3.16$ for $n=20$. We take $\sigma$ as known for the moment, so that $D$ is compared with the normal distribution.

If the drugs are equally good, $D$ scatters around 0. The two-sided test at the level 0.05 rejects $H_0$ when $D$ is more than $1.96\cdot3.16=6.20$ away from 0. This happens in 5% of the cases, the red areas in the upper picture.

If the new drug is better by $\Delta=5$, then $D$ scatters around 5, with the same standard error. The threshold does not move, since it was calculated from $H_0$. But 6.20 is now $(6.20-5)/3.16=0.38$ standard errors *above* the center. Only a share of $1-\Phi(0.38)=0.35$ of the blue curve lies beyond it, where $\Phi$ is the distribution function of the standard normal distribution. The study needs a result better than the truth to notice the truth.

![Two bell curves around 0 and 5: with 20 patients per group they overlap strongly and only 35% of the right one lies beyond the threshold 6.2, with 63 patients they are narrower and 80% lies beyond 3.5](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors_distributions.svg)

The lower picture has 63 patients per group. The centers are the same, but the curves are narrower, the threshold moves in to 3.49, and 80% of the blue curve lies beyond it.

For any true difference the same argument gives

$$
\text{power}(\Delta)=\Phi\left(\frac{\Delta}{\mathrm{SE}}-z_{1-\alpha/2}\right)+\Phi\left(-\frac{\Delta}{\mathrm{SE}}-z_{1-\alpha/2}\right).
$$

The second term is the chance of a significant result in the wrong direction. In our example it is 0.0002, and one usually leaves it out.

## How many patients are needed

Turn the calculation around: the power is given, and $n$ is wanted. Let $c$ be the threshold for $D$. It has to satisfy two conditions.

- Under $H_0$, only the share $\alpha/2$ may lie above it. So $c$ is $z_{1-\alpha/2}$ standard errors above 0.
- Under the true difference $\Delta$, the share $1-\beta$ should lie above it. So $c$ is $z_{1-\beta}$ standard errors below $\Delta$.

From 0 to $c$ and from $c$ to $\Delta$ makes the whole way from 0 to $\Delta$:

$$
\Delta=\bigl(z_{1-\alpha/2}+z_{1-\beta}\bigr)\thinspace\mathrm{SE}=\bigl(z_{1-\alpha/2}+z_{1-\beta}\bigr)\thinspace\sigma\sqrt{\frac2n} .
$$

Square this and solve for $n$:

$$
n=\frac{2\bigl(z_{1-\alpha/2}+z_{1-\beta}\bigr)^2\sigma^2}{\Delta^2}\quad\text{per group.}
$$

For $\alpha=0.05$ and a power of 0.80 the quantiles are $z_{0.975}=1.960$ and $z_{0.80}=0.842$. The square of their sum is 7.85, so

$$
n=\frac{2\cdot7.85\cdot10^2}{5^2}=62.8,
$$

rounded up to 63 patients per group. As a rule of thumb, take $16\sigma^2/\Delta^2$, which gives 64.

In practice $\sigma$ is estimated and the t test is used. Its thresholds are a little wider, so it needs a little more:

```python
from statsmodels.stats.power import TTestIndPower

n = TTestIndPower().solve_power(effect_size=5 / 10, alpha=0.05, power=0.80)
print(n)   # 63.77, so 64 per group
```

The planned size grows quickly when the effect is small. For $\sigma=10$ the formula gives these numbers per group:

| True difference $\Delta$ | Power 80% | Power 90% | Power 95% |
| ---: | ---: | ---: | ---: |
| 10 | 16 | 22 | 26 |
| 5 | 63 | 85 | 104 |
| 2.5 | 252 | 337 | 416 |

Half the difference costs four times the patients. The formula is easily adapted. In a one-sided test, $z_{1-\alpha}$ takes the place of $z_{1-\alpha/2}$, and 50 patients per group would do. A single sample compared with a fixed value has no second mean that scatters, so the factor 2 disappears and 32 patients are enough. For proportions, [lesson 19](https://github.com/djeada/Statistics-Notes/blob/main/course/19-a-b-testing-and-effect-sizes/theory.md) of the course does the calculation.

Which $\Delta$ belongs into the formula? Not the one we hope for, but the smallest one that would matter to a patient. If the drug turns out to be better than that, so much the better for the power. The value of $\sigma$ has to come from earlier data, and a wrong guess is costly. If it is 12 instead of 10, the power of the study with 63 patients per group is not 80% but 65%. Patients who drop out have to be added as well.

## What the power depends on

The left panel shows the power for all possible truths. The curves meet at $\Delta=0$, where "power" is just the false alarm rate $\alpha$. From there they rise, the faster the larger the study.

![Left: power curves for 20, 63 and 200 patients per group, all with minimum 5% at zero difference. Right: the type II error probability falls as the level rises, on a lower curve for larger samples](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors_power.svg)

The right panel shows the trade. A stricter level moves the threshold outward, and more real effects stay below it. With 20 patients per group the power for $\Delta=5$ is 48% at the level 0.10, 35% at 0.05, and only 16% at 0.01. Along one curve, one error can only be reduced at the cost of the other. To reduce both you need a lower curve.

More patients are one way to get there. The other is less scatter. If $\sigma$ falls by half, a quarter of the patients is enough. A quieter measuring room, the mean of several readings, or a comparison of each patient with himself can achieve more than a second hospital. Question 1 has an example.

The usual pair, $\alpha=0.05$ and $\beta=0.20$, treats a false alarm as four times as bad as a missed effect. This is a habit, and it does not suit every case. In a first search among many substances a miss may be final, while a false alarm will be discovered in the next study. A drug with severe side effects is the opposite case. Think about the costs and then choose the point on the curve.

## Small studies exaggerate

A study with low power has a second fault, and it appears when the study succeeds. With 20 patients per group only observed differences above 6.20 are significant. The truth is 5. So *every* significant result in favor of the drug overstates its effect. The figure shows 10,000 simulated studies of each size.

![Histograms of simulated differences: with 20 patients per group the significant ones average 8.3 although the truth is 5, with 63 patients they average 5.6](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors_exaggeration.svg)

The significant results of the small studies average 8.3 mmHg, two thirds more than the truth. With 63 patients the average is 5.6. If only significant studies are published, the literature reports the 8.3, and a new study that is planned with this number will again be too small. The estimates themselves are not biased. The selection makes them so.

For the same reason nothing is gained by calculating the power *after* the study from the observed difference. If the result is exactly on the threshold, with $p=0.05$, this calculation gives a power of 50%, whatever the study was about. It repeats the p-value in other words. After the study, the [confidence interval](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md) tells which differences remain possible.

## Looking before the end

The level holds for one test, at the planned size. Suppose the clinic is impatient, tests after every tenth of the patients, and stops as soon as the result is significant. Even if the two drugs are identical, it gives chance ten opportunities.

![Share of false alarms against the number of looks: 5% for one look, 14% for five, 19% for ten, 25% for twenty](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors_peeking.svg)

In 200,000 simulated studies without any effect, 19% were significant at one of ten equally spaced looks, and 14% at one of five. The looks are not independent, since later data contain the earlier ones. Ten independent ones would raise a false alarm with probability $1-0.95^{10}=0.40$. To be allowed to look, one has to plan the looks and use stricter thresholds for them, in a so-called *group sequential design*. Testing several outcomes instead of several times has the same effect, see [multiple comparisons](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md).

## Questions

**1.** Instead of forming two groups, the clinic gives both drugs to every patient, in random order and with a pause in between. The standard deviation is again 10 for each drug, and the two results of a patient have the correlation 0.6. How many patients are needed for a power of 80%?

<details>
<summary>Answer</summary>

The difference within a patient has the variance $10^2+10^2-2\cdot0.6\cdot10\cdot10=80$. Now there is one sample of differences, so the factor 2 disappears: $n=7.85\cdot80/25=25.1$, or 26 patients in total instead of 126. The t test needs two or three more. The design requires that the first drug has no effect left when the second one is given.

</details>

**2.** The 63 patients per group are recruited in clusters of 10 from the same practice, and each practice uses one drug. Patients of the same practice resemble each other with a correlation of 0.05. Are 63 still enough?

<details>
<summary>Answer</summary>

No. The mean of $m$ values with correlation $\rho$ has the variance $\frac{\sigma^2}m\bigl(1+(m-1)\rho\bigr)$. For $m=10$ and $\rho=0.05$ the factor in brackets is 1.45. So 45% more patients are needed, $1.45\cdot62.8=91$, that is, ten practices per drug instead of seven. A correlation too small to notice costs almost half a study.

</details>

**3.** To be on the safe side, a colleague uses $\alpha=0.001$ in the study with 20 patients per group. What is the power for $\Delta=5$?

<details>
<summary>Answer</summary>

The quantile is $z_{0.9995}=3.291$, and $\Delta/\mathrm{SE}=5/3.162=1.581$. The power is $\Phi(1.581-3.291)=\Phi(-1.71)=0.044$. The study misses the effect in 96% of the cases. It is safe only from finding anything.

</details>

**4.** A study finds $p=0.05$. Another team repeats it with the same number of patients. Assume that the true difference is exactly the one observed in the first study. What is the chance that the repetition is significant at the level 0.05? Is a failure a contradiction?

<details>
<summary>Answer</summary>

About 50%. The observed difference lay on the threshold, and the second result falls above or below it with equal probability. If the first estimate was exaggerated, as significant estimates tend to be, the chance is lower still. A failed repetition of the same size is thus no contradiction. Combine the two estimates, or plan the second study with enough power.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.ipynb).

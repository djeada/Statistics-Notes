# Evaluation Metrics: Exercises

These problems belong to the note [Evaluation Metrics](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/metrics.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/resampling_and_model_assessment/metrics.ipynb).

## 1. Who asks for which number?

A test for a disease was tried on 200 people. Of the 50 ill ones it found 40, and of the 150 healthy ones it alarmed 20. Calculate accuracy, precision, recall, specificity and $F_1$. Which of these numbers interests (a) the health office that fears overlooked cases, (b) a person who has just been alarmed, (c) the laboratory that has to pay for checking each healthy person who was alarmed?

<details>
<summary>Solution</summary>

Here TP = 40, FN = 10, FP = 20 and TN = 130. The accuracy is $170/200=0.85$, the precision $40/60=0.67$, the recall $40/50=0.80$, the specificity $130/150=0.87$, and $F_1=80/(80+20+10)=0.73$.

(a) The office wants the recall. Every fifth ill person was overlooked. (b) The alarmed person wants the precision, the share of ill people among the alarmed. (c) The laboratory wants the specificity, or rather its complement, since 13% of all healthy people will be sent for a check.

For the person in (b) there is a catch. The 0.67 is true if a quarter of those tested are ill, as in this trial. If hardly anybody is ill, most alarms are false. Recall and specificity may be carried over to another population, the precision may not.

</details>

## 2. Two branches

A delivery service has two branches. The first made 100 deliveries with an MAE of 3 and an RMSE of 4 minutes, the second 300 deliveries with an MAE of 5 and an RMSE of 8 minutes. What are MAE and RMSE for the whole service? Which branch has the more even errors?

<details>
<summary>Solution</summary>

The MAE is an ordinary mean, so the weighted mean is right: $(100\cdot3+300\cdot5)/400=4.5$ minutes.

For the RMSE one has to go back to the squares, because these are what was averaged:

```math
\sqrt{\frac{100\cdot4^2+300\cdot8^2}{400}}=\sqrt{52}=7.2\text{ minutes}.
```

The weighted mean of the two RMSE values would be 7.0, which is too small. A mean of roots is never larger than the root of the mean.

In the first branch the variance of the absolute errors is $4^2-3^2=7$, in the second it is $8^2-5^2=39$. The second branch therefore has errors of very different sizes, probably many small ones and some very large ones.

</details>

## 3. A forecast for the whole year

A weather service praises its temperature forecast: $R^2=0.95$ over the whole year. The temperatures have a standard deviation of 8 degrees over the year, but only 2 degrees within July. The RMSE is 1.8 degrees in every month. What is $R^2$ in July? What has the service really shown?

<details>
<summary>Solution</summary>

$R^2$ is one minus the ratio of the mean squared error to the variance. Over the year this is $1-1.8^2/8^2=0.95$, and in July $1-1.8^2/2^2=0.19$.

The errors are the same. What differs is the opponent. Over the year the forecast is compared with somebody who predicts the annual mean every day, in January and in July. A calendar is enough to beat him. In July the opponent knows at least the typical temperature of the month, and against him the forecast has only a small advantage.

So the 0.95 shows mostly that summer is warmer than winter. A useful comparison is with a simple forecast that a person could make without the service, such as the usual temperature of the date, or the temperature of the day before.

</details>

## 4. Mark everything

A lazy filter marks every case as positive. Show that its $F_1$ is $2\pi/(1+\pi)$, where $\pi$ is the share of positives. Calculate it for $\pi=0.5$, 0.1 and 0.01. A colleague reports $F_1=0.65$ on test data with as many positives as negatives and calls it "decent". What do you say?

<details>
<summary>Solution</summary>

If everything is marked, no positive is missed, so the recall is 1. The precision is the share of positives, $\pi$. The harmonic mean of the two is

```math
F_1=\frac{2\cdot1\cdot\pi}{1+\pi} .
```

This gives 0.67 for $\pi=0.5$, 0.18 for $\pi=0.1$ and 0.02 for $\pi=0.01$.

The colleague's filter is worse than one that does not look at the data. On balanced data an $F_1$ of 0.65 is nothing, while with 1% positives it would be impressive.

The formula also shows a lack of symmetry. If the names of the two classes are exchanged, $F_1$ changes, and the lazy filter that marks nothing gets 0. Always say which class was called positive.

</details>

## 5. Two visits a day

An inspector can visit two restaurants a day. Two models give scores for eight restaurants, of which four have a problem:

| | with a problem | without a problem |
|---|---|---|
| Model A | 0.90, 0.80, 0.35, 0.25 | 0.70, 0.50, 0.30, 0.20 |
| Model B | 0.80, 0.70, 0.60, 0.50 | 0.95, 0.30, 0.20, 0.10 |

Calculate the AUC of both by counting pairs. Which model should the inspector use? Which one would you choose if he could visit five?

<details>
<summary>Solution</summary>

For model A the four problem cases beat 4, 4, 2 and 1 of the others, together 11 of 16 pairs, and the AUC is 0.69. For model B each beats three of the four, 12 of 16, and the AUC is 0.75.

With two visits only the top of the list matters. Model A sends the inspector to two restaurants with a problem. Model B wastes the first visit on the one with 0.95. So A is better for him, although its AUC is lower. With five visits A finds three problems and B all four.

The AUC averages over all possible lengths of the list, also those that nobody would use. If the number of cases that can be examined is known, judge the models by the precision among exactly that many.

</details>

## 6. Seventy percent rain

In a rainy season it rains on 7 of 10 days. Forecaster A says 0.7 every day. Forecaster B says 0.9 on seven days, of which six are rainy, and 0.3 on three days, of which one is rainy. Forecaster C says "it will rain" every day, that is 1.0. Compare their Brier scores. Is A well calibrated? Is that enough?

<details>
<summary>Solution</summary>

For A the score is $0.7\cdot0.3^2+0.3\cdot0.7^2=0.21$. For B it is

```math
\frac{6\cdot0.1^2+1\cdot0.9^2+1\cdot0.7^2+2\cdot0.3^2}{10}=0.154 .
```

For C it is 0.30, and his log loss is infinite, because he called something impossible that happened.

A is perfectly calibrated: when he says 0.7, it rains in 70% of the cases. Yet he tells nobody whether to take an umbrella *today*. B is calibrated approximately (0.86 where he says 0.9, and 0.33 where he says 0.3), and in addition he separates the days. The Brier score rewards both properties.

Calibration alone is cheap, since the long-run share achieves it.

</details>

## 7. Errors in percent

Demand is 50 or 150 units, each with probability 1/2. A forecast $c$ is judged by the mean absolute *percentage* error, the average of $|y-c|/y$. Compare the forecasts 50, 100 and 150. Which one wins, and what will happen in a company that rewards its planners by this metric?

<details>
<summary>Solution</summary>

For $c=50$ the errors are 0 and $100/150$, on average 33%. For $c=100$ they are $50/50$ and $50/150$, on average 67%. For $c=150$ they are $100/50$ and 0, on average 100%.

The lowest forecast wins. The division by the *actual* value makes an error expensive when demand turned out small. A forecast that is too low can never be wrong by more than 100%, while one that is too high has no such limit. Planners who are paid by this metric will learn to forecast low, and the shelves will be empty.

If relative errors are what counts, one can compare the logarithms, $|\log y-\log c|$. There, half and double are equally bad. If units count, use the MAE or the RMSE, which do not favor low forecasts.

</details>

# Modeling and Diagnostics: Exercises

These problems belong to two notes:

- [Time Series Modeling](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/time_series_modeling.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/time_series_modeling.ipynb))
- [Randomness and Trend Tests](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/randomness_tests.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/randomness_tests.ipynb))

## 1. Too regular

Eight packets from a machine weigh 503, 497, 505, 498, 502, 495, 504 and 496 g, in this order. Count the runs above and below the median 500 and the turning points, and find the probability of so many in a random order. The rank correlation with time is $-0.33$. What may have happened?

<details>
<summary>Solution</summary>

The signs are + − + − + − + −, which makes eight runs, the largest possible number. Of the $\binom84=70$ arrangements of four plus and four minus signs only two have eight runs, so the probability is $2/70=0.029$. All six inner values are turning points. Among all $8!=40{,}320$ orders this happens in 2,770, or 6.9%.

A good mixture is irregular, and this series is too regular for it. The runs test sees it best here. The rank correlation sees nothing, because there is no trend. The machine probably has two outlets, or two scales are used in turn. Then one should look at the odd and the even packets separately, 503.5 g and 496.5 g on average.

If one asks for "unusually many or unusually few runs", the probability doubles to 0.057. The direction must be chosen before the data are seen, not after.

</details>

## 2. 97 percent explained

The daily level of a reservoir varies with a standard deviation of 40 cm. A model that predicts each day from the day before has the residual standard deviation 6.9 cm. "An $R^2$ of 97%, an excellent model." The level changes from one day to the next by 7.0 cm (root of the mean square). Judge the model.

<details>
<summary>Solution</summary>

The number is right: $1-6.9^2/40^2=0.970$. It compares the model with the forecast "always the mean", and nobody would forecast a reservoir like this.

The rule "same as yesterday" has the error 7.0 cm and thus $1-7.0^2/40^2=0.969$ without any model. Against this rule the model explains $1-6.9^2/7.0^2=0.028$, not quite 3% of the variance, and the typical error falls by 1.4%.

For a series that moves slowly every sensible rule gets a high $R^2$, because the level varies so much more than the changes. It says something about the reservoir and little about the model. State the improvement over the simplest rule instead.

</details>

## 3. One voice in the crowd

The residuals of a model for 120 months have the autocorrelation 0.30 at lag 12. At the other lags they behave like noise, so that each of them contributes about 1 to the Ljung-Box statistic. Calculate the contribution of lag 12 and the p-values of the test with 12 and with 24 lags (no degrees of freedom are lost). What do you learn about the choice of the number of lags?

<details>
<summary>Solution</summary>

The contribution is

```math
n(n+2)\frac{\hat\rho(12)^2}{n-12}=120\cdot122\cdot\frac{0.09}{108}=12.2 .
```

With 12 lags $Q\approx11+12.2=23.2$, and the p-value from the chi-square distribution with 12 degrees of freedom is 0.026. With 24 lags $Q\approx23+12.2=35.2$, and the p-value is 0.065. With 10 lags the test would not see the season at all. Lag 12 alone, with one degree of freedom, has the p-value 0.0005.

The same fact looks convincing, doubtful or invisible, depending on the company it is in. For monthly data lag 12 is a suspect from the start and deserves its own look. This is not the same as picking the largest of 24 bars afterwards.

</details>

## 4. A typing error or a shock?

An AR(1) model with $\phi=0.7$ and residual standard deviation 1 fits a series well, except for the residuals 8.1 on day 40 and $-5.9$ on day 41. Another series with the same model has a single large residual, 8.0. What has happened in each case? What should be done with the values?

<details>
<summary>Solution</summary>

Suppose the value of day 40 was recorded too high by $A$, while the process went on normally. The residual of day 40 is then too high by $A$. On day 41 the model expects $0.7A$ too much, so that residual is too low by $0.7A$. We see $-5.9/8.1=-0.73$, just this pattern. Both residuals together give the least squares estimate

```math
A=\frac{8.1+0.7\cdot5.9}{1+0.7^2}=8.2 .
```

It is an error in the record. Correct it, or treat the value as missing.

A real shock of size 8 stays in the system and fades by 30% per day, just as the model says. It leaves only one large residual. The values are right and must not be "cleaned", since all later days contain a part of the shock. The residual says that something happened on this day, and somebody should find out what.

</details>

## 5. Two currencies

Two models for the same 50 months of sales are compared. The first describes the sales $x_t$ and has the AIC 412. The second describes $\ln x_t$ and has the AIC $-61$. "The second is better by 473." The mean of the logarithms is 4.6. Make the comparison fair.

<details>
<summary>Solution</summary>

A likelihood is a density, and a density depends on the unit. If $y=\ln x$ has the density $f$, then $x$ has the density $f(\ln x)\cdot\frac1x$, because an interval around $x$ becomes shorter by the factor $1/x$ on the logarithmic scale. Every month adds a term to $-2\ln L$:

```math
-2\ln L_x=-2\ln L_{\ln x}+2\sum\ln x_t,\qquad2\cdot50\cdot4.6=460 .
```

As a model for the sales the second has the AIC $-61+460=399$, against 412. It is better by 13, which is still clear.

The correction works for any transformation that is applied to each value. It does not help if one model describes the values and the other the differences, since these are different data. Then compare forecasts of the sales on later months.

</details>

## 6. The price of a lag

One more lag is added to an autoregressive model. Its partial autocorrelation is $r$, so the residual variance falls by the factor $1-r^2$. How large must $|r|$ be for the AIC to accept the lag, and how large for the BIC? Compare with the band $\pm1.96/\sqrt n$ for $n=230$. How many of 20 useless lags does the AIC let in, if each is examined on its own?

<details>
<summary>Solution</summary>

$-2\ln L$ contains $n\ln(\mathrm{SSE}/n)$, so it falls by $-n\ln(1-r^2)\approx nr^2$. The AIC demands more than 2 and the BIC more than $\ln n$:

```math
|r|>\frac{\sqrt2}{\sqrt n}=0.093,\qquad|r|>\sqrt{\frac{\ln n}n}=0.154,\qquad\text{band: }\frac{1.96}{\sqrt n}=0.129 .
```

The estimated $r$ of a useless lag is roughly normal with the standard deviation $1/\sqrt n$. It passes the AIC with probability $P(|Z|>1.41)=0.157$, about three of 20 lags. The BIC becomes stricter with growing $n$, the AIC never does.

So "the lag improves the AIC" is weaker evidence than "it is significant at 5%". The AIC does not try to find the true lags. It asks what helps a forecast, and there a useless lag costs less than a useful one that is missing.

</details>

## 7. Right on average

The residuals of a model have the standard deviation 1. In half of the months it is 0.5, in the other half it is larger, and one knows in advance which months are the restless ones. How often do the intervals $\pm1.96$ contain the value in each half, and overall? The overall number looks good. Who should be worried?

<details>
<summary>Solution</summary>

The mean of the two variances is 1, so the restless months have the variance $2-0.25=1.75$, a standard deviation of 1.32.

In the calm months $\pm1.96$ is $\pm3.92$ standard deviations and contains practically everything, 99.99%. In the restless ones it is $\pm1.48$ standard deviations and contains 86%. The average is 93%.

A test of the coverage finds hardly anything. But whoever keeps a safety stock is let down in 14% of the restless months instead of 5%, exactly when it matters, and holds too much in the calm ones. The mean of the squared residuals by season, or the autocorrelations of the squares, show the problem. The forecasts themselves may be fine. Only the statement about their error has to depend on the month.

</details>

## 8. The best of twelve

A series is pure noise. Somebody has 72 values, tries each lag from 1 to 12 as the only predictor for the last 60, and keeps the best one. How often does it look significant? What is the model worth on later data? Simulate it.

<details>
<summary>Solution</summary>

```python
import numpy as np

rng = np.random.default_rng(4)
found, old, new = [], [], []
for _ in range(2_000):
    x = rng.normal(size=172)
    now, later = np.arange(12, 72), np.arange(72, 172)
    r = [np.corrcoef(x[now], x[now - h])[0, 1] for h in range(1, 13)]
    h = 1 + np.argmax(np.abs(r))
    slope, start = np.polyfit(x[now - h], x[now], 1)
    found.append(abs(r[h - 1]) > 1.96 / np.sqrt(60))
    for t, errors in ((now, old), (later, new)):
        model = np.mean((x[t] - start - slope * x[t - h]) ** 2)
        errors.append(model / np.mean((x[t] - x[now].mean()) ** 2))
print(f"significant: {np.mean(found):.0%}")
print(f"error variance against the mean: fitted {np.mean(old):.2f}, later {np.mean(new):.2f}")
```

```text
significant: 44%
error variance against the mean: fitted 0.93, later 1.07
```

In 44% of the series the best lag lies outside the 95% band, close to $1-0.95^{12}=0.46$ for independent looks. On the fitted values the model seems to remove 7% of the variance. On later values it adds 7%. What the search has gained, it pays back.

The band is right for a lag that was named in advance. After a search, count all the lags that were tried, or test the winner on data that took no part in the choice.

</details>

## 9. White and still wrong

The 120 residuals of a model have the mean 0 and the standard deviation 1, and the Ljung-Box test gives $p=0.4$. The last eight residuals have the mean 0.9. Tomorrow a forecast is due. Is this a problem?

<details>
<summary>Solution</summary>

The mean of eight independent residuals has the standard error $1/\sqrt8=0.354$, so 0.9 is 2.55 of them away from zero, with the p-value 0.011. For the last eight values, which one had reason to look at, this is a warning. For *some* group of eight it would not be: among the 15 groups of the record one that extreme is found with probability $1-0.989^{15}=0.15$.

The Ljung-Box test takes an average over the whole record, in which eight values hardly count. A forecast starts from the end, and if the level has moved there, all forecasts will be too low by about 0.9.

One should look for a reason, such as a new price or a new instrument. If there is one, a step belongs in the model. If not, compare the model on the next values with one that adapts faster, for instance exponential smoothing of its residuals.

</details>

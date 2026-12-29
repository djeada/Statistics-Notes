# Dynamic Regression

In the third quarter of 2009 the output of the US economy was growing again, by 0.7%. In the same quarter the unemployment rate rose once more, from 9.2% to 9.6%. Had growth lost its effect on jobs?

![Growth and unemployment from 2007 to 2009: output falls until the second quarter of 2009, unemployment still rises in the third, when output grows again](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/dynamic_regression_recession.svg)

No, it was late. Firms wait before they dismiss people, and they wait again before they hire. What happens to unemployment today is an answer to the growth of several past quarters. A regression that looks only at the same quarter misses most of this. *Dynamic regression* lets the effect of a predictor arrive over time.

The note uses this one example throughout: the quarterly growth of real GDP in percent, called $x_t$, and the change of the unemployment rate in percentage points, called $y_t$, for the United States from 1959 to 2009. The numbers come with the Python package statsmodels (`macrodata`). Three questions have to be answered: how large the effect is once it has fully arrived, how many quarters that takes, and whether any of this helps to forecast.

## An effect that arrives in instalments

Let the growth of the current quarter and of $r$ earlier ones act on unemployment, each with its own weight:

$$
y_t=c+\beta_0x_t+\beta_1x_{t-1}+\cdots+\beta_rx_{t-r}+u_t .
$$

This is called a *distributed lag* model. It is an ordinary [multiple regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/multiple_regression.md) whose columns are the same series, shifted. Fitted to the 198 quarters from 1960 on, with more and more columns, it gives

| Quarters used | $b_0$ | $b_1$ | $b_2$ | $b_3$ | Sum | Share explained |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| same quarter | $-0.265$ | | | | $-0.265$ | 46% |
| and one before | $-0.214$ | $-0.158$ | | | $-0.372$ | 60% |
| and two before | $-0.199$ | $-0.136$ | $-0.085$ | | $-0.420$ | 65% |
| and three before | $-0.201$ | $-0.127$ | $-0.074$ | $-0.045$ | $-0.447$ | 66% |

A fourth earlier quarter gets the weight 0.003 and changes nothing, so we stop at three. The constant is 0.368.

Now the puzzle of 2009 can be solved with numbers. Growth was 0.69 in the third quarter and $-0.19$, $-1.66$ and $-1.38$ in the three before. The regression expects the change

$$
0.368-0.201\cdot0.69-0.127\cdot(-0.19)-0.074\cdot(-1.66)-0.045\cdot(-1.38)=0.44
$$

points, and 0.4 were observed. The new growth pushed unemployment down by 0.14, but the two disastrous quarters in winter still pushed it up by 0.18.

## Pulse, step and long-run effect

What does the row of weights mean? Think of two experiments.

*A pulse.* Growth is one percent higher in a single quarter and then as before. Unemployment changes by $-0.201$ points in that quarter, by another $-0.127$ in the next, then by $-0.074$ and $-0.045$. After a year the effect is complete, and the unemployment rate is lower by the sum,

$$
\beta_0+\beta_1+\beta_2+\beta_3=-0.447\text{ points.}
$$

*A step.* Growth is one percent higher in every quarter from now on. In the first quarter only $\beta_0$ acts, in the second $\beta_0+\beta_1$, and from the fourth on all of them. The sum is now the lasting change of $y_t$, 0.447 points in every quarter.

In both cases the sum is what counts in the end, and it is called the *long-run effect*. The regression on the same quarter alone would have promised 0.265, which is 41% too little.

The sum is also easier to estimate than its parts. If the predictor changes slowly, neighbouring columns look alike, and the regression cannot decide which of them deserves the credit. One weight comes out too large and the next too small, sometimes even with the wrong sign, while their sum hardly moves. (Question 2 has numbers.) So do not read a story into single weights. Here the standard error is 0.018 for each weight and 0.025 for the sum of all four.

A by-product: unemployment stays constant if $0.368-0.447x=0$, that is for a growth of 0.82% per quarter, or 3.3% a year. Output has to grow that fast only to keep pace with a growing labour force and rising productivity.

## Finding the lags

With one predictor we can simply add lags until nothing changes. A picture of the possible lags would be welcome, though, and the obvious one is the *cross-correlation*, the correlation of $y_t$ with $x_{t-k}$ for every shift $k$. ([Lesson 11](https://github.com/djeada/Statistics-Notes/blob/main/course/11-correlation-and-lagged-relationships/theory.md) of the course introduces it.)

![Cross-correlations of growth and unemployment change. Left, raw series: large from lag -1 to lag 3. Right, after prewhitening: lags 0 to 2 stand out, lag 3 is at the limit, and lag -1 is halved](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/dynamic_regression_prewhitening.svg)

The left panel shows it for the raw series. It is hard to read. The correlations fade slowly, and even at $k=-1$ there is a large value. Does unemployment move before output does?

The picture is smeared by the memory of growth itself. Put the model into the covariance, with $\gamma_x$ for the [autocovariance](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocovariance_function.md) of the predictor:

$$
\mathrm{Cov}(y_t,x_{t-k})=\beta_0\gamma_x(k)+\beta_1\gamma_x(k-1)+\cdots+\beta_r\gamma_x(k-r) .
$$

Every weight shows up at every shift. The autocorrelations of growth are 0.30, 0.24, 0.09 and 0.08 at the lags 1 to 4. For $k=-1$ the weights alone produce

$$
-0.201\cdot0.30-0.127\cdot0.24-0.074\cdot0.09-0.045\cdot0.08=-0.10,
$$

and multiplied by the ratio of the standard deviations, $0.880/0.344$, this is a correlation of $-0.26$. So most of the $-0.36$ in the picture does not mean that unemployment comes first. It is an echo.

If the predictor were white noise, $\gamma_x(h)$ would be zero except for $h=0$, and the covariance at shift $k$ would be $\beta_k\sigma_x^2$, one weight at a time. This suggests a trick, called *prewhitening*:

1. Fit an autoregression to the predictor. Here it is $x_t=0.27x_{t-1}+0.16x_{t-2}+w_t$, after subtracting the mean.
2. Replace $x_t$ by $x_t-0.27x_{t-1}-0.16x_{t-2}$, which is close to white noise.
3. Send $y_t$ through the *same* filter. Both sides of the regression are filtered alike, so the weights $\beta_j$ remain what they were.
4. Plot the cross-correlations of the filtered series.

The right panel is the result. The values at the lags 0, 1, 2 and 3 are $-0.57$, $-0.34$, $-0.23$ and $-0.13$, and the later ones are close to zero. (The grey band $\pm2/\sqrt{n}=\pm0.14$ holds about 95% of the values that two unrelated white noises would give. The one at lag 3 is just inside.) Multiplied by the ratio of the two standard deviations after filtering, they give $-0.197$, $-0.118$, $-0.079$ and $-0.044$, almost exactly the weights of the regression. At lag $-1$ a small value of $-0.17$ remains. Perhaps firms do dismiss some people before their output falls. Such feedback is a warning, and we return to it at the end.

## What the errors still know

The regression has a Durbin-Watson statistic of 1.43, so its errors resemble their neighbours. The note on [regression with ARMA errors](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/regression_with_arma_errors.md) explains what this does to standard errors and how to put it into the model, $u_t=\phi u_{t-1}+w_t$. With AR(1) errors we get $\hat\phi=0.29$ and the weights $-0.186$, $-0.127$, $-0.076$ and $-0.046$, with the sum $-0.435$. Little has changed. That is how it should be when the lags are right.

But suppose we had been in a hurry, used only the growth of the same quarter, seen the correlated residuals and repaired them with AR(1) errors. This model gives $\hat\phi=0.58$ and an effect of $-0.140$, *a third* of the true long-run effect. Its innovations look like white noise. No residual plot would complain.

What went wrong? In this model the effect of growth is over at the end of the quarter, and whatever comes later is booked as memory of the errors. The estimate then uses only those movements of unemployment that follow at once. An error model is no replacement for missing lags. Look for lags of the predictors first and describe the rest afterwards.

## Letting yesterday's outcome carry the effect

Instead of many weights, one can let part of last quarter's change return:

$$
y_t=c+\delta y_{t-1}+\beta_0x_t+\beta_1x_{t-1}+w_t .
$$

Follow a pulse through this equation. In its own quarter it adds $\beta_0$. In the next, $\delta\beta_0$ of this is still there and $\beta_1$ is new. After that only the share $\delta$ survives from quarter to quarter. The fit is

$$
\hat\delta=0.376,\qquad b_0=-0.186,\qquad b_1=-0.067 .
$$

So the instalments are $-0.186$, then $0.376\cdot(-0.186)-0.067=-0.137$, then $-0.051$, $-0.019$ and so on, close to the free weights with one parameter less. For the long-run effect, set $y$ and $x$ constant and solve for $y$:

$$
\frac{\beta_0+\beta_1}{1-\delta}=\frac{-0.186-0.067}{1-0.376}=-0.41 .
$$

![Left: the four weights with 95% intervals, shrinking from -0.20 to -0.05. Right: unemployment after a lost percent of output rises by 0.45 or 0.41 points in the two models with lags, by only 0.14 in the model with AR(1) errors and no lags](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/dynamic_regression_effects.svg)

A frequent mistake is to report $b_0=-0.186$ as "the effect of growth". In this equation it is only the first instalment.

The equation also tells us why the hurried model failed. Write regression with AR(1) errors, $y_t=\beta x_t+u_t$, without the $u$: subtract $\phi$ times the equation of the last quarter and get

$$
y_t=\phi y_{t-1}+\beta x_t-\phi\beta x_{t-1}+w_t .
$$

This is the same equation with a restriction, $\beta_1=-\delta\beta_0$. For our numbers it would require $\beta_1=+0.070$. The free estimate is $-0.067$ with a standard error of 0.022. The data reject the restriction clearly.

Names do not help here. "ARIMAX" is used for both kinds of models, and programs differ. In statsmodels, `ARIMA(y, exog=x, order=(1, 0, 0))` is a regression with AR(1) errors, *not* the equation with $\delta y_{t-1}$. Write down the equation, and then find the program that fits it.

One caution about $y_{t-1}$ on the right side. If the errors of this equation are still correlated, $y_{t-1}$ contains last quarter's error and is therefore correlated with the present one. Then least squares is biased, however long the series. So check the residuals of this model with special care. (Here the values at lag 1 and beyond are inconspicuous, and the Durbin-Watson statistic is 2.1. It is a weak witness, however, as soon as $y_{t-1}$ is a predictor.)

The general form, with polynomials in the backshift operator $B$, is called a *transfer function*: $y_t=c+\frac{\omega(B)}{\delta(B)}x_t+u_t$. Events fit into it as well. A strike in one quarter is a predictor that is 1 in this quarter and 0 otherwise, and a new law is one that jumps from 0 to 1 and stays.

## The forecast needs the future of the predictor

The regression explains 66% of the changes in unemployment. Is it then a good tool for forecasting? For next quarter's $y_{t+1}$ the equation needs $x_{t+1}$, the growth of the next quarter. Nobody knows it.

This is easily overlooked, because in a test on old data the "future" growth is standing in the table. The figure shows such a test. We go through 119 quarters from 1979 on, fit everything only to the data up to that quarter, forecast the unemployment rate up to four quarters ahead and compare.

![Error of unemployment forecasts one to four quarters ahead: after four quarters 0.52 points with the true future growth, 0.96 with forecast growth, 0.98 from unemployment alone, 1.07 for no change](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/dynamic_regression_backtest.svg)

With the true future growth, the typical error after four quarters is 0.52 points, half of what the forecast "no change" gives. But this forecast cannot be made. If growth is itself forecast by an autoregression, the error is 0.96. A model that has never heard of growth and uses only the past of unemployment gets 0.98. The predictor explains a lot and helps almost nothing, because it is as hard to forecast as the thing we want to know.

So ask of every predictor what will be known on the day of the forecast.

- The weekday, a holiday or a planned promotion is known in advance. Such predictors can be used without reservations.
- A predictor that acts with a delay of $k$ periods is known for the first $k$ steps. This is what makes lagged effects valuable for forecasting.
- Weather, prices and economic growth must be forecast themselves, and the test has to use those forecasts, as they were at the time.

Even the past can be a trap. The GDP of a quarter is published some weeks after its end and is revised later. Our table contains the revised numbers of 2009, not those that a forecaster of 1985 had on the desk. So even the 0.96 is a little flattering.

The interval printed with such a forecast usually treats the given future $x$ as certain. That is right for a scenario ("if growth is zero for a year") and too narrow for a forecast. To include the uncertainty, simulate many future paths of the predictor, forecast $y$ along each, and take the spread of all results. Question 3 does it with a formula. How to organise a fair test is the subject of [forecast evaluation](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecast_evaluation.md).

## What the long-run effect does not say

Can a government reduce unemployment by 0.45 points if it raises output by one percent? The regression cannot promise that. It describes how the two moved together from 1960 to 2009, whatever moved them. A collapse of credit, for example, hits both directly. Growth that is created by other means may employ fewer people or more.

The small correlation at lag $-1$ was a hint in the same direction. If unemployment also acts on later growth, because the unemployed buy less, then "raise $x$ and leave everything else as it is" describes an experiment that the economy never performs. In that case it is better to give each series its own equation, as in a [vector autoregression](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/multivariate_time_series.md).

## Questions

**1.** A shop finds $y_t=10+0.6y_{t-1}+2x_t+w_t$ for its weekly sales $y$ and advertising $x$. What does one additional unit of advertising in a single week bring in total? After how many weeks have at least 90% of it arrived?

<details>
<summary>Answer</summary>

The instalments are 2, then $0.6\cdot2=1.2$, then 0.72, and so on, a geometric series with the sum $2/(1-0.6)=5$. After $m$ weeks the share $1-0.6^m$ has arrived. For $m=4$ this is 87%, for $m=5$ it is 92%. So it takes five weeks, counting the week of the advertisement. Someone who stops after reading "coefficient 2" underestimates the effect by more than half.

</details>

**2.** Heating depends on today's and yesterday's temperature, whose correlation is 0.95. How much larger are the standard errors of the two weights than they would be for uncorrelated columns? And the standard error of their sum?

<details>
<summary>Answer</summary>

For two columns with correlation $r$ the variance of each weight is multiplied by $1/(1-r^2)=1/0.0975=10.3$, so the standard error is 3.2 times as large. The two estimates are negatively correlated, with $-r$. The variance of their sum is therefore $2(1-r)/(1-r^2)=2/(1+r)=1.03$ in the same units, against 2 for uncorrelated columns. The sum is even estimated *better*. Report the long-run effect and leave the division between the days open.

</details>

**3.** Ice cream sales follow the temperature of the day with 3 boxes per degree. If the temperature is known, the forecast error has a standard deviation of 5 boxes. The weather forecast has an error with the standard deviation 1.5 degrees for tomorrow and 4 degrees for a day next week. How large are the errors of the sales forecasts?

<details>
<summary>Answer</summary>

If the two errors are independent, the variances add. For tomorrow it is $\sqrt{5^2+3^2\cdot1.5^2}=6.7$ boxes, for next week $\sqrt{5^2+3^2\cdot4^2}=13$. A test with measured temperatures would report 5 in both cases. The formula also shows where work pays off. For next week a better sales model is nearly useless, since the weather makes up 85% of the variance.

</details>

**4.** Suppose growth is 1.0% in the fourth quarter of 2009. Which change of the unemployment rate does the regression with four weights expect? Growth of 1.0% is more than the 0.82% that keep unemployment constant. Why does it not fall?

<details>
<summary>Answer</summary>

The equation gives $0.368-0.201\cdot1.0-0.127\cdot0.69-0.074\cdot(-0.19)-0.045\cdot(-1.66)=0.17$, another rise. The 0.82% would have to hold for four quarters in a row. The bad winter is still in the sum with its last instalment, and so is the weak second quarter.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/dynamic_regression.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/dynamic_regression.ipynb).

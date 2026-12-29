# Time Series Quiz

Notes: [Time Series Analysis](../notes/time_series/time_series.md), [Stationarity](../notes/time_series/stationarity.md), [Stochastic Processes and White Noise](../notes/time_series/stochastic_processes_and_white_noise.md), [Random Walk](../notes/time_series/random_walk.md), [Autocorrelation Function](../notes/time_series/autocorrelation_function.md), [Backward Shift Operator](../notes/time_series/backward_shift_operator.md), [Autoregressive Models](../notes/time_series/autoregressive_models.md), [Moving Average Models](../notes/time_series/moving_average_models.md), [Invertibility](../notes/time_series/invertibility.md), [ARIMA and Seasonal ARIMA Models](../notes/time_series/arima_models.md), [Seasonality and Trends](../notes/time_series/seasonality_and_trends.md), [Randomness and Trend Tests](../notes/time_series/randomness_tests.md), [Forecasting with Time Series](../notes/time_series/forecasting.md), [Forecast Evaluation and Backtesting](../notes/time_series/forecast_evaluation.md), [Financial Time Series Models](../notes/time_series/financial_time_series_models.md), [Multivariate Time Series](../notes/time_series/multivariate_time_series.md), [State-Space Models and the Kalman Filter](../notes/time_series/state_space_models.md), [Frequency-Domain Analysis](../notes/time_series/frequency_domain_analysis.md)

Questions on stationarity, autocorrelation, AR, MA and ARIMA models, forecasts and their errors. In the formulas $w_t$ is white noise with the variance $\sigma_w^2$, and moving averages are written with plus signs.

#### Q. Somebody shuffles the yearly flows of a river from 100 years. What can **no longer** be found out from the numbers?

* [x] Whether wet years follow wet years
* [ ] The mean flow
* [ ] How often the flow was below 700
* [ ] The standard deviation of the flow

> **Explanation:** Mean, spread and histogram do not depend on the order. What makes a list a time series is that the order carries information, and shuffling destroys just this. A permutation test uses it: if the shuffled series look like the original one, the order was worthless.

#### Q. Which of these patterns is a **season** and not merely a cycle?

* [ ] Sunspots that peak every 9 to 14 years
* [ ] Booms and recessions that take turns
* [ ] A population of hares that swells and collapses
* [x] Bread sales that peak every Saturday

> **Explanation:** A season has a fixed and known period, so one knows the date of the next peak. Cycles go up and down as well, but at intervals that nobody knows beforehand. Seasonal models can only describe the fixed kind.

#### Q. To test a forecasting method, a colleague deletes 60 **random** months from a series and predicts each from all the others. The errors are tiny. What went wrong?

* [ ] Sixty months are too few for a test
* [ ] The deleted months should have been set to zero
* [ ] Random gaps make the errors look too large
* [x] The method knew the months after each gap

> **Explanation:** Filling a gap between two known neighbours is easy, and the future has neighbours on one side only. Forecasts must be tested on data that come after everything the method has seen.

#### Q. A file with the daily sales of a shop has empty cells. What should be done **first**?

* [x] Find out what an empty cell means
* [ ] Put a zero into every empty cell
* [ ] Fill each gap with the mean of its neighbours
* [ ] Delete the days with empty cells from the file

> **Explanation:** Empty can mean that the shop was closed, that nothing was sold, or that somebody forgot to write it down. Only the second is a zero, and only the third calls for an estimate. Deleting days shifts the weekdays against each other.

#### Q. In a series of daily temperatures the autocorrelation at lag $h$ is $0.6^h$. How does the true standard error of the mean of many days compare with $s/\sqrt n$?

* [x] It is about twice as large
* [ ] It is about half as large
* [ ] It is the same
* [ ] It is about four times as large

> **Explanation:** Neighbouring days repeat each other, so they carry less information than independent ones. The variance of the mean is larger by the factor $(1 + 0.6)/(1 - 0.6) = 4$, and the standard error by its root, 2.

#### Q. Which process is **stationary**?

* [ ] $x_t = 5 + 0.8t + w_t$
* [ ] $x_t = x_{t-1} + w_t$
* [ ] $x_t = 5 + t \cdot w_t$
* [x] $x_t = 5 + w_t + 0.8w_{t-1}$

> **Explanation:** A sum of finitely many noise terms always has the same mean, variance and covariances. With $0.8t$ the mean moves. The variance of the random walk $x_{t-1} + w_t$ grows with the time, and so does the scatter of $t \cdot w_t$.

#### Q. A series is a straight line plus white noise, $x_t = 3 + 2t + w_t$. What comes out if one takes **first differences**?

* [ ] White noise around the value 2
* [ ] A random walk with the drift 2
* [x] A series with autocorrelation $-0.5$ at lag 1
* [ ] A series with autocorrelation $+0.5$ at lag 1

> **Explanation:** The differences are $2 + w_t - w_{t-1}$. The trend is gone, but each shock now appears twice, once with plus and once with minus, and the variance has doubled. For a line with noise it is better to fit the line and subtract it.

#### Q. A series follows $x_t = 0.4 + x_{t-1} + w_t$. Which operation makes it stationary?

* [ ] Subtracting its mean
* [ ] Subtracting a fitted straight line
* [ ] Taking logarithms
* [x] Taking first differences

> **Explanation:** This is a random walk with drift, and its differences are $0.4 + w_t$. If one subtracts a line, the result looks tamer, but the shocks are still added up and never fade.

#### Q. For 60 monthly values neither the **ADF test** nor the **KPSS test** rejects its null hypothesis. What follows?

* [x] The data do not decide between a unit root and a stationary series
* [ ] The series has a unit root, since the ADF test does not reject
* [ ] The series is stationary, since the KPSS test does not reject
* [ ] One of the two tests must have been calculated wrongly

> **Explanation:** The null hypothesis of the ADF test is a unit root, that of the KPSS test is stationarity. A test that does not reject has not shown its null hypothesis. Short series often leave both possibilities open, and then one should say so.

#### Q. A share price that behaves like a **random walk without drift** rose from 100 to 105 in five days. What is the best forecast for ten days from now?

* [ ] 100, since prices fall back
* [ ] 102.5, the mean of the range
* [x] 105, the last price
* [ ] 115, since it rose by 1 a day

> **Explanation:** Each step is new and has the mean 0, so the expected change is zero, however far one looks ahead. The rise is neither a trend that goes on nor a deviation that must be corrected.

#### Q. A price follows a random walk, and the 95% interval for tomorrow reaches 4 euro to both sides. How far does the interval for **nine days ahead** reach?

* [ ] 4 euro
* [x] 12 euro
* [ ] 36 euro
* [ ] 324 euro

> **Explanation:** The error after nine days is the sum of nine independent steps. Its variance is nine times as large, so the standard deviation and the interval are $\sqrt 9 = 3$ times as large.

#### Q. The prices of coffee and of a share both wander, and over 200 days their correlation is 0.9. Which check tells best whether they have **anything to do with each other**?

* [ ] The p-value that belongs to the correlation 0.9
* [ ] The correlation of the prices over 400 days
* [ ] The rank correlation of the prices
* [x] The correlation of their daily changes

> **Explanation:** Two independent random walks often have large correlations, and longer series do not help. The usual p-value assumes independent observations and declares most such pairs significant. The daily changes have no memory, and there an ordinary test works.

#### Q. After one difference a series has the standard deviation 0.41 and the autocorrelation $-0.29$ at lag 1. After a second difference it is 0.65 and $-0.61$. What does this suggest?

* [x] The second difference was one too many
* [ ] A third difference is needed
* [ ] The second difference made the series stationary
* [ ] The first difference was already one too many

> **Explanation:** A needed difference makes the scatter smaller. An unnecessary one adds noise and pushes the first autocorrelation far below zero, to $-0.5$ if the series was white noise before. A value of $-0.29$ alone is no alarm, since a moving average term can describe it.

#### Q. For 100 values of a series you calculate some autocorrelations. Which one lies **outside** the usual band for white noise?

* [ ] 0.08
* [ ] $-0.12$
* [ ] 0.17
* [x] $-0.31$

> **Explanation:** For independent values an autocorrelation scatters with about $1/\sqrt n = 0.1$, so the band goes from $-0.196$ to 0.196. The band is meant for a single lag. Among 20 lags of pure noise one is expected to lie outside.

#### Q. A process follows $x_t = -0.5x_{t-1} + w_t$. What are its autocorrelations at the lags 2 and 3?

* [ ] $-0.25$ and $-0.125$
* [x] 0.25 and $-0.125$
* [ ] 0.25 and 0.125
* [ ] Zero at both lags

> **Explanation:** For an AR(1) process $\rho(h) = \phi^h$, here $(-0.5)^2 = 0.25$ and $(-0.5)^3 = -0.125$. The process jumps from side to side, so values two steps apart are on the same side more often than not.

#### Q. The autocorrelations of a series are large at the lags 1 and 2 and inside the band afterwards. The partial autocorrelations fade slowly. Which model is the first candidate?

* [ ] AR(2)
* [ ] ARMA(2, 2)
* [ ] A random walk
* [x] MA(2)

> **Explanation:** In an MA(2) process values three steps apart share no shock, so the autocorrelations stop after lag 2. For an AR(2) it would be the other way round: the partial ones stop. For a random walk the autocorrelations fall very slowly.

#### Q. The **partial** autocorrelations of a series are 0.82 and $-0.65$ at the lags 1 and 2, and close to zero afterwards. The ordinary ones form fading waves. Which model is the first candidate?

* [x] AR(2)
* [ ] MA(2)
* [ ] AR(1)
* [ ] A model with a season of period 2

> **Explanation:** The partial autocorrelation at lag $h$ says what this lag adds when all shorter ones are already used. Here only two lags add something. The minus sign at lag 2 makes the series swing, like the sunspots.

#### Q. In an AR(1) process with $\phi = 0.7$, values two steps apart have the correlation 0.49. What is the **partial** autocorrelation at lag 2?

* [ ] $-0.49$
* [x] 0
* [ ] 0.49
* [ ] 0.70

> **Explanation:** The 0.49 is only handed on: $0.7 \cdot 0.7$ through the value in between. Once that is known, the older value adds nothing. This is what the partial autocorrelation shows.

#### Q. What is the autocorrelation at lag 1 of $x_t = w_t + 2w_{t-1}$?

* [ ] 0.2
* [x] 0.4
* [ ] 0.5
* [ ] 2.0

> **Explanation:** Neighbours share one shock, with the weights 1 and 2, and the variance is $1 + 4 = 5$ times $\sigma_w^2$. So $\rho(1) = \theta/(1 + \theta^2) = 2/5$. The coefficient $\theta = 0.5$ gives the same value, and no MA(1) gets beyond 0.5.

#### Q. An MA(1) with $\theta = 0.5$ and one with $\theta = 2$ have the same autocorrelations. Why do programs report the one with $\theta = 0.5$?

* [ ] It is the only one of the two that is stationary
* [ ] It has the smaller standard deviation
* [x] Its shocks can be calculated from the past values
* [ ] It fits the data better

> **Explanation:** Solved for the shock, the model reads $w_t = x_t - 0.5w_{t-1}$, and an error at the start fades with the factor 0.5. With $\theta = 2$ it would double at every step. A model whose shocks can be recovered in this way is called invertible. Both models are stationary, and the data cannot tell them apart.

#### Q. What is the mean of the stationary process $x_t = 6 + 0.4x_{t-1} + w_t$?

* [ ] 2.4
* [ ] 6.0
* [ ] 8.4
* [x] 10.0

> **Explanation:** The mean must satisfy $\mu = 6 + 0.4\mu$, so $\mu = 6/0.6 = 10$. The constant in the equation is not the mean, and programs differ in which of the two they call "const".

#### Q. An AR(1) process has $\phi = 0.6$ and $\sigma_w^2 = 16$. What is the **variance of the process**?

* [ ] 16
* [ ] 22
* [x] 25
* [ ] 40

> **Explanation:** The variance satisfies $\gamma(0) = 0.6^2\gamma(0) + 16$, so it is $16/(1 - 0.36) = 25$. Dividing by $1 - \phi$ instead gives 40. The more memory a process has, the more it scatters with the same shocks.

#### Q. A stationary AR(1) process has the mean 10 and $\phi = 0.5$. Today's value is 18. What is the forecast for the **day after tomorrow**?

* [ ] 10
* [x] 12
* [ ] 14
* [ ] 18

> **Explanation:** The deviation of 8 is halved at every step: 14 tomorrow and $10 + 0.5^2 \cdot 8 = 12$ the day after. In the long run every stationary model forecasts its mean.

#### Q. Which pair of coefficients belongs to a **stationary** AR(2) process?

* [x] $\phi_1 = 1.3$ and $\phi_2 = -0.7$
* [ ] $\phi_1 = 0.7$ and $\phi_2 = 0.4$
* [ ] $\phi_1 = 0.5$ and $\phi_2 = 0.5$
* [ ] $\phi_1 = 0.2$ and $\phi_2 = -1.1$

> **Explanation:** One needs $\phi_1 + \phi_2 < 1$, $\phi_2 - \phi_1 < 1$ and $\phi_2$ between $-1$ and 1. The value 1.3 looks dangerous, but the second lag pulls back, and the sum is only 0.6. Pairs with the sum 1.1 or 1 fail, and $\phi_2 = -1.1$ makes the swings grow.

#### Q. How does the 95% forecast interval of a **stationary** AR(1) model behave when one looks further and further ahead?

* [ ] It keeps the same width at all distances
* [x] It widens at first and then approaches a fixed width
* [ ] It widens without limit, like the square root of the distance
* [ ] It narrows, because the forecast approaches the mean

> **Explanation:** After $h$ steps the error variance is $\sigma_w^2(1 + \phi^2 + \phi^4 + \cdots)$ with $h$ terms, and this sum has a limit, the variance of the process. Without limit it grows for a random walk, where no shock is ever forgotten.

#### Q. The series is 5, 9, 12, 20. What is $(1 - B)^2x_t$ for the last value?

* [ ] 3
* [x] 5
* [ ] 8
* [ ] 11

> **Explanation:** $(1 - B)^2$ is the difference of the differences: the last two changes are 8 and 3, and $8 - 3 = 5$. The value 11 is $20 - 9$, that is $(1 - B^2)x_t$, a single difference over two steps.

#### Q. A quarterly series is differenced once in the ordinary way and once with the season, $(1 - B)(1 - B^4)x_t$. How many values are lost at the beginning?

* [ ] 2
* [ ] 4
* [x] 5
* [ ] 8

> **Explanation:** The product is $1 - B - B^4 + B^5$, which reaches five quarters back. So the first five quarters have no differenced value. With monthly data it would be 13.

#### Q. An ARIMA(0,1,1) model has $\theta = -0.7$, that is $x_t = x_{t-1} + w_t - 0.7w_{t-1}$. Its forecasts are those of **simple exponential smoothing**. With which $\alpha$?

* [x] 0.3
* [ ] 0.5
* [ ] 0.7
* [ ] 1.7

> **Explanation:** Of each surprise $w_t$ the share $1 + \theta = 0.3$ stays in the level and the rest is taken back at the next step. This is the rule of exponential smoothing with $\alpha = 0.3$. With $\theta = 0$ one has a random walk, and $\alpha = 1$ is the naive forecast.

#### Q. A monthly series was differenced and is now $(1 + \theta B)(1 + \Theta B^{12})w_t$. At which lags is its autocorrelation **not zero**?

* [ ] 1 and 12
* [ ] 1, 12 and 13
* [x] 1, 11, 12 and 13
* [ ] 1 to 13

> **Explanation:** Multiplied out, the series is a sum of the shocks at the lags 0, 1, 12 and 13. Two values are correlated if they share a shock, and the distances between these four numbers are 1, 11, 12 and 13. Small bars at 11 and 13 beside a large one at 12 are typical of this model.

#### Q. Two models are fitted to the same data. Model A has 3 parameters and $\log L = -210$, model B has 5 parameters and $\log L = -209$. Which one does the **AIC** prefer?

* [ ] B, with 419 against 423
* [ ] B, since its likelihood is larger
* [x] A, with 426 against 428
* [ ] Neither, since the likelihoods are almost equal

> **Explanation:** The AIC is $-2\log L + 2k$: $420 + 6 = 426$ for A and $418 + 10 = 428$ for B, and the smaller value wins. The two extra parameters raised the likelihood, as they always do, but not enough to pay their price.

#### Q. For the same series a model with $d = 0$ has the AIC 540 and one with $d = 1$ the AIC 512. What does this say?

* [ ] The model with $d = 1$ is better, since its AIC is smaller
* [ ] The model with $d = 0$ is better, since it needs no difference
* [ ] The difference of 28 is too small to matter
* [x] Nothing, since the two models describe different data

> **Explanation:** One likelihood belongs to the values and the other to their changes, so the two numbers cannot be compared. The number of differences is chosen from plots and tests. After that the AIC compares models with the same differences.

#### Q. The residuals of a model for **monthly** data have a single large autocorrelation, 0.35 at lag 12. All others lie inside the band. What should be tried?

* [ ] One more ordinary difference
* [x] A seasonal term at lag 12
* [ ] All lags from 1 to 12
* [ ] Nothing, since one bar in twenty may lie outside

> **Explanation:** One bar outside the band is usually chance, but not when it is large and sits exactly at the length of the season. A seasonal AR or MA term costs one parameter. Twelve lags would cost twelve and mostly fit noise.

#### Q. Daily returns show no autocorrelation, but their **squares** do. What can be predicted?

* [ ] Nothing, since the returns are white noise
* [ ] The direction of tomorrow's move, but not its size
* [x] The size of tomorrow's move, but not its direction
* [ ] Both the size and the direction of tomorrow's move

> **Explanation:** Wild days follow wild days, up or down. In the ordinary autocorrelation gains and losses cancel, and the squares reveal the pattern. ARCH and GARCH models describe it by a variance that depends on the past.

#### Q. The numbers $z_t$ are independent and standard normal, and $w_t = z_t \cdot z_{t-1}$. Which statement about $w_t$ is true?

* [ ] It is not white noise, since neighbours share a factor
* [ ] It is white noise, so its values are independent
* [ ] It is an MA(1) process with $\theta = 1$
* [x] It is white noise, but its values are not independent

> **Explanation:** Mean and correlations are zero, and the variance is always 1. This is all that white noise requires. But neighbours share the factor $z_{t-1}$, and if it is large, both tend to be large in size. A test of the autocorrelations would not notice.

#### Q. The summer peak of a shop was 10 above the winter value when the level was 50, and 30 above it when the level was 150. How should trend and season be put together?

* [x] They should be multiplied
* [ ] They should be added
* [ ] The season should be removed by a first difference
* [ ] The season should be ignored, since it keeps changing

> **Explanation:** The swing is always 20% of the level, so the season is a factor. Taking logarithms turns the product into a sum, and all additive methods can be used. With an added season the remainder would contain a leftover pattern that grows with the level.

#### Q. An ice cream shop sold for 60 thousand euro in the third quarter and for 30 thousand in the fourth. The seasonal factors are 1.5 and 0.6. How did the **seasonally adjusted** sales develop?

* [ ] They fell from 60 to 30
* [ ] They fell from 90 to 18
* [x] They rose from 40 to 50
* [ ] They stayed the same

> **Explanation:** Adjusting means dividing by the factor: $60/1.5 = 40$ and $30/0.6 = 50$. The fourth quarter was weak only because winters are. Compared with an ordinary winter, business was better than before.

#### Q. Somebody draws the mean of the **last** twelve months as the trend of a series. What is the disadvantage compared with a mean centered on each month?

* [ ] It still contains the yearly season
* [ ] It is noisier than the centered mean
* [ ] It exists only for a part of the last year
* [x] It lags about half a year behind

> **Explanation:** The twelve months lie on average 5.5 months back, so turning points show up late. Both means cover a full year and remove the season. The centered one has the other disadvantage: it does not exist for the last six months.

#### Q. A 9-day moving average is applied to **pure noise**. What does the result look like?

* [ ] Like noise again, only with smaller values
* [x] Like slow waves with seeming ups and downs
* [ ] Like a nearly straight line without any pattern
* [ ] Like a wave with a period of exactly 9 days

> **Explanation:** Neighbouring averages share eight of nine values and have the correlation $8/9 = 0.89$. So the curve wanders smoothly and seems to have booms and recessions. Whoever smooths first and then looks for cycles finds what the smoothing has put there.

#### Q. In **simple exponential smoothing** with $\alpha = 0.2$ the level is 50, and the new value is 60. What is the new level?

* [ ] 50
* [x] 52
* [ ] 55
* [ ] 58

> **Explanation:** The surprise is 10, and the level moves by the share 0.2 of it. A value of 58 would mean moving by 0.8. With a small $\alpha$ the level is calm but slow to notice a real change.

#### Q. In simple exponential smoothing with $\alpha = 0.5$, which weight does the value from **two steps before** the newest one have?

* [ ] 0.500
* [ ] 0.333
* [ ] 0.250
* [x] 0.125

> **Explanation:** The weights are $\alpha$, $\alpha(1 - \alpha)$, $\alpha(1 - \alpha)^2$ and so on, here 0.5, 0.25 and 0.125. Every older value counts half as much as the next newer one, and together the weights add up to 1.

#### Q. Monthly sales grow and peak every December. What does **simple exponential smoothing** forecast for the next twelve months?

* [x] The same value for all twelve months
* [ ] A rising line without a December peak
* [ ] A rising line with a December peak
* [ ] A December peak on a constant level

> **Explanation:** The method knows only a level, and the forecast is this level at every distance. Holt's method adds a slope, and Holt-Winters a slope and a season. These sales call for Holt-Winters or a seasonal ARIMA model.

#### Q. Actual values are 10, 12 and 8, and the forecasts were 11, 10 and 8. What are **MAE** and **RMSE**?

* [ ] 0.33 and 1.29
* [ ] 1.00 and 1.00
* [x] 1.00 and 1.29
* [ ] 1.00 and 1.67

> **Explanation:** The errors, actual minus forecast, are $-1$, 2 and 0. Their absolute values have the mean 1, and their squares the mean $5/3 = 1.67$ with the root 1.29. The RMSE is never smaller than the MAE, and the gap shows how uneven the errors are.

#### Q. A model has a mean absolute error of 6 on the test data. On the training data the rule "same as last year" had a mean absolute error of 4. What is the **MASE** of the model?

* [ ] 0.67
* [x] 1.50
* [ ] 2.00
* [ ] 10.0

> **Explanation:** The MASE divides the error of the model by that of the simple rule, $6/4 = 1.5$. Before calling the model bad, calculate the simple rule on the test data as well. If those months were unusually hard, it may have done even worse.

#### Q. Sales will be 50 or 150, each with probability one half. Which forecast has the smallest expected **percentage error** (MAPE)?

* [x] 50
* [ ] 75
* [ ] 100
* [ ] 150

> **Explanation:** The forecast 50 is off by 0% or by $100/150$, that is 67%, on average 33%. The forecast 100 is off by 100% or by 33%, on average 67%. Dividing by the actual value punishes forecasts that are too high, so whoever is judged by the MAPE will order too little.

#### Q. A method is tested on past data. Which step lets **knowledge from the future** into the test?

* [ ] Fitting the model again at every starting point
* [x] Removing the season with factors from the whole series
* [ ] Using only the last five years before every starting point
* [ ] Reporting the errors separately for every distance

> **Explanation:** Seasonal factors from the whole series contain the years that are to be forecast. Everything that is estimated, also means and scales, must come from the data before the starting point. The other three steps are good practice.

#### Q. The 80% forecast intervals of a method contained 96 of 100 later values. What does this say?

* [ ] The intervals are excellent, since they are nearly always right
* [ ] The intervals are too narrow
* [ ] The forecasts are too high on average
* [x] The intervals are wider than they need to be

> **Explanation:** Intervals of 80% should miss about 20 of 100 values. Intervals that hardly ever miss promise too little, and an order based on them is too cautious. Among methods with the right share, the one with the narrower intervals is better.

#### Q. An autoregression with the lags 1 to 20 fits the past better than one with the lags 1, 2 and 9 only. Will it also **forecast** better?

* [ ] Yes, since it knows more about the past
* [ ] Yes, provided that all 20 lags are significant together
* [x] Not necessarily, since extra lags always improve the fit
* [ ] No, since a model with more lags always forecasts worse

> **Explanation:** Least squares could set every extra coefficient to zero, so the error on the training years never grows. What the 17 further lags pick up may be noise that does not come back. An information criterion or later data have to decide.

#### Q. A **random forest** is trained on sales that rose steadily from 20 to 100, with the date and past sales as inputs. What does it forecast when the growth goes on?

* [x] Values that stay at 100 or below
* [ ] Values that follow the rise far beyond 100
* [ ] Values near the mean of all sales
* [ ] Values that jump at random between 20 and 100

> **Explanation:** A tree predicts averages of training values, so nothing larger than the largest of them can come out. One can train it on the changes or on the ratio to last year instead. Simple methods with a slope continue a trend by themselves.

#### Q. A share gains 20% on one day and loses 20% on the next. What is the change over both days?

* [x] −4%
* [ ] −2%
* [ ] 0%
* [ ] +4%

> **Explanation:** Simple returns multiply: $1.2 \cdot 0.8 = 0.96$. Logarithmic returns can be added, and here $\log 1.2 + \log 0.8 = \log 0.96$ is negative. That is why they are used to add returns over time.

#### Q. In a GARCH(1,1) model $h_t = 0.1 + 0.1\varepsilon_{t-1}^2 + 0.85h_{t-1}$, in percent squared. Today's variance is 2 and today's shock is −4%. What is **tomorrow's variance**?

* [ ] 1.4
* [ ] 2.0
* [x] 3.4
* [ ] 16.0

> **Explanation:** One gets $0.1 + 0.1 \cdot 16 + 0.85 \cdot 2 = 3.4$. Since the shock is squared, a gain of 4% would give the same. Without further shocks of this size the variance returns to its long-run value $0.1/(1 - 0.95) = 2$.

#### Q. With hourly data, the crowing of a cock **Granger-causes** the brightness outside. What does this mean?

* [ ] The sun would rise later without the cock
* [ ] The brightness and the crowing are perfectly correlated
* [ ] The brightness of the last hours has no influence
* [x] The crowing helps to predict the brightness

> **Explanation:** Granger causality compares two forecasts of the brightness, one from its own past and one that also uses the past of the crowing. If the second is better, the answer is yes. It is a statement about prediction. A common cause or an announcement is enough.

#### Q. The wheat prices of two towns both wander like random walks, but their difference always returns to about zero. What should a model for both prices contain?

* [ ] Only the daily changes, since both prices have to be differenced
* [ ] Only the levels, as in an ordinary regression
* [x] The daily changes and yesterday's gap between the prices
* [ ] Two separate random walks

> **Explanation:** Such series are called cointegrated. The gap says which price has to move, and this information is lost if one only takes differences. Two separate walks would drift apart, which these prices never do.

#### Q. A **Kalman filter** predicts the level 20 with the variance 4. A measurement with the error variance 12 shows 24. What is the new estimate of the level?

* [x] 21
* [ ] 22
* [ ] 23
* [ ] 24

> **Explanation:** The weight of the measurement is $K = 4/(4 + 12) = 0.25$, the share of the *other* uncertainty. So the estimate moves by a quarter of the difference, from 20 to 21. The new variance is 3, smaller than either of the two.

#### Q. The periodogram of 364 **daily** values has its highest peak at $k = 52$ cycles in the record. Which period is this?

* [ ] 52 days
* [x] 7 days
* [ ] 12 months
* [ ] 0.14 days

> **Explanation:** With 52 cycles in 364 days, one cycle takes $364/52 = 7$ days. The frequency is $52/364 = 0.14$ cycles per day, and the period is its reciprocal. Always translate a peak into a period before you interpret it.

#### Q. A temperature is recorded **once a day** at noon. What is the shortest period that a wave in the data can have?

* [ ] 12 hours
* [ ] 1 day
* [x] 2 days
* [ ] 7 days

> **Explanation:** One needs a value for the up and one for the down, that is two days. A faster wave does not vanish but appears as a slow one, which is called aliasing. The change between day and night looks like a constant here, because every noon has the same phase.

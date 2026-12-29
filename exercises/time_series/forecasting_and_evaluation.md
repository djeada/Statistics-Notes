# Forecasting and Evaluation: Exercises

These problems belong to two notes:

- [Forecasting with Time Series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecasting.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/forecasting.ipynb))
- [Forecast Evaluation and Backtesting](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecast_evaluation.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/forecast_evaluation.ipynb))

## 1. Fast or calm

A delivery service has 100 orders a day on average, with independent daily fluctuations of standard deviation 5. It forecasts by simple exponential smoothing. Then a new district is added, and the average jumps to 120 for good. After how many days is the forecast within one order of the new average (apart from the fluctuations), for $\alpha=0.2$ and for $\alpha=0.5$? What does the faster $\alpha$ cost in quiet times?

<details>
<summary>Solution</summary>

Each day the distance from the new average shrinks by the factor $1-\alpha$. For $\alpha=0.2$ we need $20\cdot0.8^k<1$, which takes 14 days. For $\alpha=0.5$ it takes 5 days.

In quiet times the level is a weighted sum of the past fluctuations with the weights $\alpha(1-\alpha)^k$. Its variance is

```math
\sigma^2\alpha^2\bigl(1+(1-\alpha)^2+(1-\alpha)^4+\cdots\bigr)=\frac{\alpha}{2-\alpha}\thinspace\sigma^2 .
```

That is $\frac19\cdot25$ or $\frac13\cdot25$, a standard deviation of 1.7 or 2.9 orders around the true level. A forecast that learns fast also learns from noise. For the error of tomorrow's forecast the difference is small, 5.3 against 5.8 orders, because most of it is tomorrow's own fluctuation. If jumps are expected, the fast one is cheap insurance.

</details>

## 2. The best forecast is that nothing will be sold

A garage stocks a rare spare part. In ten months it needed 0, 0, 0, 5, 0, 0, 0, 0, 10 and 0 pieces. Compare the forecast "0 every month" with "1.5 every month" by MAE and by RMSE. The first one wins by MAE. What should the garage conclude?

<details>
<summary>Solution</summary>

For the forecast 0 the MAE is $15/10=1.5$ and the RMSE $\sqrt{(25+100)/10}=3.54$. For the forecast 1.5, the mean, the errors are 1.5 eight times, 3.5 and 8.5, so the MAE is $24/10=2.4$ and the RMSE $\sqrt{(8\cdot2.25+12.25+72.25)/10}=3.20$.

The MAE is smallest for the median, and the median of these months is 0. The RMSE is smallest for the mean. Both are right answers to different questions, and neither is the question of the garage. With the forecast 0 it would never order anything.

It needs to know how many pieces must lie on the shelf so that a customer rarely has to wait. That is a high quantile of the demand during the delivery time, and it should be judged as a quantile, by counting how often the shelf was empty.

</details>

## 3. How many loaves?

A bakery expects 200 customers for its special loaf tomorrow, with a normal forecast error of standard deviation 30. A loaf costs 0.60 euro to bake and is sold for 2.00 euro. What is left over is thrown away. How many should be baked? How much does it cost to bake 200, the "best forecast", instead?

<details>
<summary>Solution</summary>

Consider one more loaf. It is sold if the demand is larger than the number baked so far, and then it earns 1.40 euro. Otherwise it loses 0.60. It pays as long as $1.40\thinspace P(\text{sold})>0.60\thinspace P(\text{not sold})$, that is until

```math
P(\text{demand}\leq q)=\frac{1.40}{1.40+0.60}=0.7 .
```

The 70% quantile is $200+0.524\cdot30=216$ loaves.

For a normal error, the expected cost of all misses is $2.00\cdot30\cdot\varphi(0)=23.9$ euro a day with 200 loaves and $2.00\cdot30\cdot\varphi(0.524)=20.9$ with 216, where $\varphi$ is the normal density. The difference is 3.1 euro a day, about 1,100 euro a year. It needs no better forecast, only a forecast that says how uncertain it is.

</details>

## 4. Find the leaks

A team forecasts the electricity demand of the next day and tests on the last of four years. (a) Gaps are filled by a line between the neighbours. (b) Logarithms are taken. (c) Every value is divided by the factor of its weekday, calculated from all four years. (d) Days far from the median of the seven days around them are deleted as outliers, also in the test year. (e) The measured temperature of the next day is a predictor. (f) Ten values of a smoothing parameter are tried, and the smallest error of the test year is reported. Which steps use the future, and how can they be repaired?

<details>
<summary>Solution</summary>

(b) is harmless, because it treats each value on its own.

(a) uses the value after the gap. Fill it with a forecast from the values before. (c) contains the test year. Calculate the factors anew at every origin, or from the first three years. (d) looks three days ahead, and worse, it removes the difficult days from the test. Clean the training data with past values only, and never delete a day from the evaluation. (e) nobody knows tomorrow's temperature. Use the weather forecast that was available on the day. (f) lets the test year choose. Choose with the third year, and use the fourth once.

(c) probably makes little difference, (d) and (e) a large one. A safe way to catch all of them is a function that receives nothing but the values up to the origin and returns a forecast.

</details>

## 5. A forecast that only goes up

For the sales in December a firm published five forecasts from August to December: 100, 104, 107, 111 and 113. "Our forecast improves with every month." Why is this pattern a sign of a bad forecast? Show with an AR(1) model how good revisions behave.

<details>
<summary>Solution</summary>

A good forecast already contains everything that is known. It changes only when there is news, and news is as often good as bad. If four revisions in a row go up, the firm could have guessed in October that November's number would be higher. Then it should have said so in October.

In the AR(1) model with mean 0 the forecast for time $T$ made at time $t$ is $\phi^{T-t}x_t$. One step later it is $\phi^{T-t-1}x_{t+1}$, and since $x_{t+1}=\phi x_t+w_{t+1}$, the revision is

```math
\phi^{T-t-1}(\phi x_t+w_{t+1})-\phi^{T-t}x_t=\phi^{T-t-1}w_{t+1} .
```

It contains only the new shock. So the revisions of a good forecast have the mean 0 and are uncorrelated with each other. This can be tested without waiting for December. Four revisions prove little, of course. If up and down are equally likely, the probability of four equal signs is $2/16$.

</details>

## 6. Twenty intervals

A model gives 95% intervals for the next day. After 20 days 17 of the values were inside. "85%, the intervals are wrong." How probable are 17 or fewer if the intervals are right? How probable are 18 or more if the true coverage is only 85%? What follows for the test?

<details>
<summary>Solution</summary>

Take the days as independent. If the coverage is 95%, the number inside is binomial with $n=20$ and $p=0.95$, and $P(X\leq17)=0.075$. This is unusual but not enough to condemn the model.

With a true coverage of 85%, $P(X\geq18)=0.40$. In four of ten cases the bad intervals would look perfectly fine.

Twenty days cannot decide the question in either direction. Misses are rare, and it is the number of misses that carries the information. With 200 days and the same shares the two cases are clearly separated: 10 misses are expected from good intervals and 30 from bad ones, with standard deviations of 3 and 5.

</details>

## 7. Can a worse forecast help?

Two unbiased forecasts have errors with the standard deviations 3 and 4 and the correlation $\rho$. How good is their plain average for $\rho=0$ and for $\rho=0.5$? Now give the worse one a small weight $a$ and the better one $1-a$. For which $\rho$ does this help at all?

<details>
<summary>Solution</summary>

The average has the variance $\frac14(9+16+2\rho\cdot12)$. For $\rho=0$ the standard deviation is $\sqrt{25}/2=2.5$, better than both. For $\rho=0.5$ it is $\sqrt{37}/2=3.04$, slightly worse than the better one alone.

With the weights the variance is

```math
9(1-a)^2+16a^2+2a(1-a)\cdot12\rho=9+a(24\rho-18)+\text{terms with }a^2 .
```

For small $a$ the linear term decides. It is negative if $\rho<0.75$, and in general if $\rho<\sigma_1/\sigma_2$. The worse forecast helps as long as the errors are less correlated than the quotient of the standard deviations.

If the second forecast makes the same mistakes as the first, only larger ones, it is worth nothing. If it makes different mistakes, it deserves some weight even though it is worse. So when you look for a partner for your model, look for a different one rather than for a good one.

</details>

## 8. How much of the past after a break?

A series fluctuates around a constant with standard deviation 1. Four values ago the constant jumped by $\Delta$. You estimate the new level by the mean of the last $4+j$ values, so that $j$ of them are old. Find the mean squared error of this estimate. Compare $j=0$, 4 and 20 for $\Delta=2$ and $\Delta=0.5$. When is it worth including at least one old value?

<details>
<summary>Solution</summary>

The mean is off by the share of old values times the jump, and it has the variance $1/(4+j)$. Together

```math
\mathrm{MSE}(j)=\Bigl(\frac{j\Delta}{4+j}\Bigr)^2+\frac1{4+j} .
```

| $j$ | 0 | 4 | 20 |
|---|--:|--:|--:|
| $\Delta=2$ | 0.25 | 1.13 | 2.82 |
| $\Delta=0.5$ | 0.25 | 0.19 | 0.22 |

After the large jump the old values are poison. After the small one they help, even all 20 of them, since four values are so noisy that a slightly wrong old value is welcome.

One old value is worth including if $\Delta^2/25+\frac15<\frac14$, so for $\Delta<1.12$. With $m$ new values the limit is $\sqrt{1+1/m}$, always a little more than one standard deviation. That a break exists, and even that it is significant, does not yet mean that the old data must go.

</details>

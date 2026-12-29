# Dynamic Regression: Exercises

These problems belong to two notes:

- [Regression with ARMA Errors](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/regression_with_arma_errors.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/regression_with_arma_errors.ipynb))
- [Dynamic Regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/dynamic_regression.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/dynamic_regression.ipynb))

## 1. Tomorrow's electricity

The daily demand of a small town follows $y_t=300-8x_t+u_t$ MWh, where $x_t$ is the temperature. The errors are $u_t=0.6u_{t-1}+w_t$ with $\sigma_w=10$. Today it was 5 °C and the demand was 278. For tomorrow 2 °C is forecast, with an error of standard deviation 1.5 °C. Forecast the demand and give its standard error. What would improve the forecast most?

<details>
<summary>Solution</summary>

For today the line gives $300-40=260$, so the error was $u=18$. Tomorrow 60% of it is still there:

```math
\hat y=300-8\cdot2+0.6\cdot18=294.8\text{ MWh} .
```

Two independent things can go wrong. The new shock has the standard deviation 10, and the error of the temperature enters as $8\cdot1.5=12$. The standard error is $\sqrt{10^2+12^2}=15.6$.

The temperature is responsible for $144/244=0.59$ of the variance. A better weather forecast would help more than a better model of the demand. Whoever tests the model with measured temperatures will promise 10 and deliver 15.6.

</details>

## 2. The promotion that borrows

A shop lowers the price of coffee for one week. The regression of weekly sales on a promotion indicator and its lags gives $+30$ packets in the same week, $-12$ in the next, $-10$ in the one after, and 0 from then on. The shop reports 30 additional packets. What is the long-run effect, and what has happened? What would a regression without lags have found?

<details>
<summary>Solution</summary>

The sum of the weights is $30-12-10=8$ packets. The customers filled their shelves and then bought less for two weeks. Of the 30 packets 22 were only sold earlier, at a lower price, and 8 are really additional.

If promotions are rare, a regression on the indicator alone finds about 30, slightly more, because the bad weeks afterwards lower the "normal" weeks to which it compares. Its residuals are too low in the two weeks after each promotion.

Weights with changing signs are typical where people can store something or bring a purchase forward. The immediate effect is then a poor guide, and it even has the wrong size for the question of the shop, which is about profit over the whole month.

</details>

## 3. What lies on the desk

A firm wants to forecast its sales month by month. (a) New orders act on sales after 3 months and are known 1 month after the end of their month. (b) A confidence index acts after 2 months and is published with a delay of 2 months. (c) Prices act at once and are fixed 6 months in advance. For how many months ahead is each predictor a known number?

<details>
<summary>Solution</summary>

Suppose month $t$ has just ended. The sales of month $t+h$ depend on the predictor of month $t+h-k$, where $k$ is the lag. Known are the months up to $t-d$, where $d$ is the delay. So we need $h\leq k-d$.

(a) $h\leq3-1=2$ months. (b) $h\leq2-2=0$, so this index never arrives in time. It describes the past well and must be forecast itself. (c) $k=0$ and $d=-6$, so $h\leq6$ months.

A predictor is useful for forecasting if it acts *late* and is known *early*. The correlation with sales says nothing about this. In a table of old data all three columns look equally complete.

</details>

## 4. The same two numbers

Two programs analyse the same kind of data and both report "effect 2.0, autoregressive coefficient 0.8". Program A fits $y_t=2x_t+u_t$ with $u_t=0.8u_{t-1}+w_t$. Program B fits $y_t=0.8y_{t-1}+2x_t+w_t$. Now $x$ is raised by 1 for good. What happens to $y$ in the first three periods and in the long run, according to each program?

<details>
<summary>Solution</summary>

In A the effect is $+2$ from the first period on and never changes. The 0.8 concerns only the shocks.

In B the first period brings 2, the second $0.8\cdot2+2=3.6$, the third $0.8\cdot3.6+2=4.88$, and the limit is $2/(1-0.8)=10$.

The two outputs look the same, and the conclusions differ by a factor of five. In A the predictor works at once and disturbances linger. In B everything lingers, whatever its origin. Which one is right can be asked of the data: write A without $u_t$, $y_t=0.8y_{t-1}+2x_t-1.6x_{t-1}+w_t$. Add $x_{t-1}$ to the model B. If its coefficient is near $-1.6$, A is right, and if it is near 0, B is.

</details>

## 5. The law that saved nobody

A city has 98 accidents in the first month of a record, and the number falls by 2 every month for two years, without any noise. After 12 months a new speed limit is introduced. The mayor compares the mean of the year before with that of the year after. What does he find? Which regression would have protected him?

<details>
<summary>Solution</summary>

The means belong to months that lie 12 months apart, so the second is lower by $12\cdot2=24$. In numbers, $87-63=24$. The mayor announces 24 accidents fewer per month. But the numbers fell before the law just as fast as after it.

The regression needs a line for the time and a step that is 0 before the law and 1 after it:

```math
y_t=\beta_0+\beta_1t+\delta D_t+u_t .
```

Here $\delta=0$ and $\beta_1=-2$. A second indicator that counts the months since the law can show a change of the slope.

Even this answers only the question whether something happened at that time. If a warm winter or a new road came in the same month, $D_t$ gets the credit. A neighbouring city without the law is the better witness. And the errors of such a series have a memory, so the standard error of $\delta$ needs the care of the note.

</details>

## 6. Heating has no effect

On four days the outside temperature is −5, 0, 5 and 10 °C. A thermostat keeps a room at exactly 20 °C. The power $x$ of the heating is measured in degrees by which it warms the room. An analyst regresses the room temperature on $x$, then $x$ on the outside temperature. What does he find and what does he conclude?

<details>
<summary>Solution</summary>

The heating delivers 25, 20, 15 and 10 degrees, and the room is always at 20. The slope of the room temperature on the heating is 0. The correlation of the heating with the outside temperature is $-1$. He concludes that heating does not warm the room, and that running it seems to be a consequence of the weather.

The second half is true, and the first is absurd. The thermostat reacts to the weather in such a way that its effect cancels the weather. The better it works, the less is seen of its effect.

The same happens whenever $x$ is chosen in response to what threatens $y$: medicine is given to those who are ill, interest rates are raised when inflation is expected. The errors of the regression are then not independent of the predictor, and no lag and no ARMA term repairs that. With the outside temperature as a second predictor both coefficients would be 1, but here even that fails, because the two columns determine each other completely. One would have to switch the heating off for a day.

</details>

## 7. The middle value counts half

You estimate a constant mean from three successive values whose errors are AR(1) with $\phi=0.5$ and variance 1. Use the weights $a$, $1-2a$, $a$. Find the $a$ with the smallest variance. How much better is it than the plain mean? Why does the middle value count less?

<details>
<summary>Solution</summary>

The covariances are 0.5 for neighbours and 0.25 for the outer pair. So the variance is

```math
2a^2+(1-2a)^2+2\cdot2a(1-2a)\cdot0.5+2a^2\cdot0.25=2.5a^2-2a+1 .
```

The minimum is at $a=0.4$, with the weights 0.4, 0.2, 0.4 and the variance 0.6. The plain mean has $5.5/9=0.611$. The gain is tiny.

This is generalized least squares in its smallest form. The middle value has two neighbours, and much of what it says is already contained in them. The outer ones have only one. In a longer record all inner values get the same weight, $1-\phi$ times that of the two ends.

The lesson is twofold. For a mean, the ordinary estimate is almost as good as the best one. What goes wrong is its standard error, which the usual formula puts at $\sqrt{1/3}=0.58$ instead of 0.78.

</details>

## 8. How to test a price

A shop has 40 weeks to compare two prices, 20 weeks for each. Weekly sales have AR(1) errors with $\phi=0.7$ and standard deviation 10. Plan 1: the old price for 20 weeks, then the new one. Plan 2: the price changes every week. Compare the standard errors of the difference with the usual formula. Is there an argument against plan 2?

<details>
<summary>Solution</summary>

The usual formula gives $\sqrt{100/20+100/20}=3.16$ for both plans. According to the note its square has to be multiplied by $1+2\sum\phi^hr_x(h)$, where $r_x$ is the autocorrelation of the price.

In plan 1 neighbours mostly have the same price, and counting pairs gives $r_x(h)=1-\frac{3h}{40}$. With $\sum\phi^h=\frac{\phi}{1-\phi}=2.33$ and $\sum h\phi^h=\frac{\phi}{(1-\phi)^2}=7.78$ the factor is $1+2(2.33-0.075\cdot7.78)=4.5$. The standard error is $3.16\sqrt{4.5}=6.7$.

In plan 2 $r_x(h)=(-1)^h(1-\frac h{40})$. The same sums with $-0.7$ are $-0.412$ and $-0.242$, so the factor is $1+2(-0.412+0.006)=0.19$, and the standard error 1.4.

The same 40 weeks are almost five times as precise, because a good or bad phase hits both prices equally. The formula warns of a danger in plan 1 and shows a chance in plan 2.

The argument against it is the coffee of problem 2. If customers buy ahead when the price is low, each cheap week spoils the next expensive one, and the difference looks too large. Then use blocks of a few weeks, in random order, and leave out the first week of each.

</details>

# Dependence and Identification: Exercises

These problems belong to seven notes:

- [Stationarity](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/stationarity.ipynb))
- [Autocovariance Function](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocovariance_function.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/autocovariance_function.ipynb))
- [Autocorrelation Function](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/autocorrelation_function.ipynb))
- [Autoregressive Models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/autoregressive_models.ipynb))
- [Moving Average Models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/moving_average_models.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/moving_average_models.ipynb))
- [Invertibility](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/invertibility.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/invertibility.ipynb))
- [Yule-Walker Equations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/yule_walker_equations.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/yule_walker_equations.ipynb))

## 1. Three numbers make a model

The noon temperature in a valley varies around 20 °C with a standard deviation of 5 °C, and neighbouring days have the correlation 0.6. Write down an AR(1) model with these properties, with its intercept and the variance of its noise. Today it is 30 °C. Between which limits will tomorrow's value lie with 95% probability, if the noise is normal?

<details>
<summary>Solution</summary>

The correlation of neighbours is $\phi=0.6$. From $\mu=c/(1-\phi)$ we get $c=20\cdot0.4=8$, and from $\gamma(0)=\sigma_w^2/(1-\phi^2)$ we get $\sigma_w^2=25\cdot0.64=16$. So

```math
X_t=8+0.6\thinspace X_{t-1}+w_t,\qquad\sigma_w=4 .
```

Tomorrow's forecast is $8+18=26$ °C, and the limits are $26\pm1.96\cdot4$, from 18.2 to 33.8 °C. Without today's value they would be $20\pm9.8$. Knowing today moves the center by 6 degrees but narrows the interval by only a fifth, since $\sqrt{1-0.6^2}=0.8$.

</details>

## 2. A correlogram without chance

A canteen serves 100 meals on each day from Monday to Friday and 30 on Saturday and on Sunday, week after week. Find the autocorrelations at lags 1 to 7 for a long record. A colleague sees the value at lag 1 and proposes an AR(1) model. What do you say?

<details>
<summary>Solution</summary>

The mean is 80, the deviations are 20 on weekdays and $-50$ at the weekend. The mean square is $(5\cdot400+2\cdot2500)/7=1000$.

Among the seven pairs of neighbouring days in a week, four are weekday with weekday, one is Sunday with Saturday, and two are mixed. The sum of the products is $4\cdot400+2500-2\cdot1000=2100$, so $\rho(1)=2100/7/1000=0.3$. At lag 2 there are three pairs of weekdays and four mixed ones, $1200-4000=-2800$, so $\rho(2)=-0.4$. Continuing like this gives

```math
0.3,\quad-0.4,\quad-0.4,\quad-0.4,\quad-0.4,\quad0.3,\quad1 .
```

An AR(1) would need $0.3^2=0.09$ at lag 2. Nothing is handed on from day to day here. The whole correlogram is a picture of the calendar, and after subtracting the mean of each weekday nothing is left. The value 1 at lag 7 says where to look.

</details>

## 3. The same game all the time?

Let $w_1$ and $w_2$ be independent with mean 0 and variance 1, drawn once at the beginning. Which of these processes are weakly stationary? (a) $x_t=w_1\cos(30^\circ t)$. (b) $x_t=w_1\cos(30^\circ t)+w_2\sin(30^\circ t)$. (c) $y_t=(-1)^tx_t$, where $x_t$ is any stationary process.

<details>
<summary>Solution</summary>

(a) No. The variance is $\cos^2(30^\circ t)$. At $t=3$ it is zero, at $t=6$ it is 1.

(b) Yes. The variance is $\cos^2+\sin^2=1$ at all times, and the covariance of two times is

```math
\cos(30^\circ t)\cos(30^\circ(t+h))+\sin(30^\circ t)\sin(30^\circ(t+h))=\cos(30^\circ h) .
```

It depends only on the distance. Still, after two observations every future value is known exactly. Stationary does not mean unpredictable.

(c) It depends on the mean. The covariance $(-1)^h\gamma(h)$ depends only on $h$. But the mean is $(-1)^t\mu$, which jumps back and forth unless $\mu=0$.

</details>

## 4. What is "not rejected" worth?

You have many series of 100 values. Half of them are random walks, half are stationary with $\phi=0.9$. According to the table in the note on stationarity, the ADF test rejects the unit root for 5% of the first kind and 34% of the second. The test does not reject. How probable is a random walk now? And if it does reject, how probable is the stationary model?

<details>
<summary>Solution</summary>

Of 200 series, 100 of each kind, the test does not reject $95+66=161$, and 95 of these are random walks: 59%. Before the test it was 50%, so we have learned very little.

It rejects $5+34=39$, and 34 of these are stationary: 87%. A rejection carries weight, a non-rejection hardly any. The usual habit "not rejected, so we take differences" treats 59% as if it were certainty. That may still be a sensible decision for a forecast of one or two steps, where both models say nearly the same. It is not a finding about the series.

</details>

## 5. A report that cannot be true

A report on a stationary series gives $\rho(1)=0.9$ and $\rho(2)=0.5$. Show that this is impossible. Which values of $\rho(2)$ are possible with $\rho(1)=0.9$? How can such numbers come out of real data?

<details>
<summary>Solution</summary>

The partial autocorrelation at lag 2 would be

```math
\frac{0.5-0.9^2}{1-0.9^2}=\frac{-0.31}{0.19}=-1.63 ,
```

but it is a correlation and must lie between $-1$ and 1. The lower limit is reached when $\rho(2)-0.81=-0.19$, so $\rho(2)$ must lie between 0.62 and 1. If both neighbours resemble the middle day so strongly, they cannot differ much from each other.

Usually the two numbers were not calculated from the same values, for instance because of gaps in the record, or because each lag was divided by its own number of pairs. With sums over the same deviations and the divisor $n$ it cannot happen.

</details>

## 6. The sum forgets

A company has two shops. Their weekly sales deviate from the mean by $x_t=w_t+0.5w_{t-1}$ and $y_t=v_t-0.5v_{t-1}$, with independent shocks of variance 1. Head office looks only at the total $x_t+y_t$. What autocorrelations does it see? Compare the best forecasts for next week with and without the numbers of the single shops.

<details>
<summary>Solution</summary>

Each shop has the variance 1.25. The covariances of neighbouring weeks are $+0.5$ and $-0.5$. For independent series covariances add up, so the total has the variance 2.5, the covariance $0.5-0.5=0$ at lag 1 and zero afterwards. The total is white noise.

Head office can only forecast the mean, with the error variance 2.5. Whoever has both records can calculate the last shocks and forecasts $0.5w_t-0.5v_t$. Only the new shocks remain, with the variance 2.

"The total is white noise, so there is nothing to forecast" is true only for someone who knows nothing but the total. By adding up one can lose information that no method brings back.

</details>

## 7. A longer memory than it seems

A quantity follows an AR(1), but it is measured with an independent error each day. The autocorrelations of the *measurements* are 0.60, 0.48 and 0.384 at lags 1 to 3. Find $\phi$ and the share of the error in the variance. What goes wrong if somebody fits an AR(1) directly to the measurements?

<details>
<summary>Solution</summary>

The errors add to the variance but not to the covariances. If the quantity has the share $k$ of the variance, then $\rho(h)=k\phi^h$. The quotient of neighbouring values gives $\phi=0.48/0.60=0.8$, and $k=0.60/0.8=0.75$. A quarter of the variance is measurement error.

A fitted AR(1) has $\phi=0.6$. After five days it keeps $0.6^5=0.08$ of a deviation, while the quantity itself keeps $0.8^5=0.33$. The sign that something is wrong is lag 2, where the AR(1) expects 0.36 and we see 0.48. A pure AR(1) falls geometrically from 1. This one falls geometrically too, but from 0.75. It is the correlogram of an ARMA(1,1).

</details>

## 8. Averages make memory

A price is a random walk from day to day. A magazine publishes the mean of each pair of days, $M_1=\frac12(x_1+x_2)$, $M_2=\frac12(x_3+x_4)$ and so on. Show that the changes $M_2-M_1$ and $M_3-M_2$ have the correlation $\frac16$. For means of 21 days it is 0.249. An analyst finds this number in monthly mean prices and wants to trade on it.

<details>
<summary>Solution</summary>

Write the change with the daily steps: $x_3-x_1=w_2+w_3$ and $x_4-x_2=w_3+w_4$, so

```math
M_2-M_1=\tfrac12(w_2+2w_3+w_4),\qquad M_3-M_2=\tfrac12(w_4+2w_5+w_6) .
```

The variance is $\frac14(1+4+1)=\frac32$ in units of $\sigma_w^2$. The shared shock $w_4$ gives the covariance $\frac14$, and $\frac14/\frac32=\frac16$. The published changes are an MA(1).

The memory was made by averaging. The analyst cannot earn anything with it, because nobody can buy at last month's mean. When it is published, the price has already moved on, and from there the walk has no memory. Use the prices at the end of each month, and the correlation is zero.

</details>

## 9. Removing an echo

A recording contains the voice $s_t$ and its echo half a second later with 80% of the strength, $y_t=s_t+0.8s_{t-1}$ (one step is half a second). How do you calculate the voice, and after how many seconds is a wrong start below 1%? What do you do in a strange hall, where the echo is *louder* than the voice, $y_t=s_t+1.25s_{t-1}$?

<details>
<summary>Solution</summary>

Solve for the present, $s_t=y_t-0.8s_{t-1}$. An error is multiplied by $-0.8$ in each step. From $0.8^{20}=0.012$ and $0.8^{21}=0.009$ it takes 21 steps, or 10.5 seconds. If the recording begins before anybody speaks, the start $s_0=0$ is right and there is no error at all.

In the strange hall errors grow by the factor 1.25, almost tenfold in ten steps, so even the noise of the microphone explodes. But the recording is complete. Start at its end and go backwards, $s_{t-1}=(y_t-s_t)/1.25$. Now errors shrink by the factor 0.8. The model is not invertible, which only means that the *past* of $y$ does not suffice. With a live transmission there would be no remedy without a delay.

</details>

## 10. What the changes tell about the level

Let $X_t$ be an AR(1) with coefficient $\phi$. Show that the first autocorrelation of its differences is $-(1-\phi)/2$. Someone finds $r_1=-0.05$ for the differences of 100 values and says: "The changes are uncorrelated, so the level is a random walk." What does the formula say?

<details>
<summary>Solution</summary>

With $D_t=X_t-X_{t-1}$ and $\gamma(h)=\phi^h\gamma(0)$,

```math
\mathrm{Var}(D_t)=2\gamma(0)-2\gamma(1)=2\gamma(0)(1-\phi),
```

```math
\mathrm{Cov}(D_t,D_{t-1})=2\gamma(1)-\gamma(0)-\gamma(2)=-\gamma(0)(1-\phi)^2 .
```

The quotient is $-(1-\phi)/2$. For $\phi=0$ it is $-0.5$, as for differenced noise, and for $\phi\to1$ it goes to zero.

Solved for the coefficient, $\phi=1+2r_1=0.9$. But $r_1$ has an error of about $1/\sqrt{100}=0.1$, so $\phi$ has one of about 0.2. A random walk fits, and so does $\phi=0.7$. A pull back to the mean leaves only a faint trace in the changes, and 100 values are too few to see it.

</details>

## 11. Two heads take turns

A machine fills bottles with two heads in turn. Each head has its own memory, and the two know nothing of each other. The weights follow $X_t=0.6X_{t-2}+w_t$. Find the autocorrelations and carry out the first two steps of the Levinson-Durbin recursion. What does somebody conclude who checks only neighbouring bottles?

<details>
<summary>Solution</summary>

Even and odd bottles are two separate AR(1) series. So $\rho$ is zero at odd lags and 0.6, 0.36, 0.216 at lags 2, 4, 6.

Step 1: $\phi_{1,1}=\rho(1)=0$, and the noise share stays 1. Step 2: $\phi_{2,2}=(0.6-0)/1=0.6$, and the noise share falls to $1-0.36=0.64$. The first lag explains nothing and the second 36%.

Whoever stops after the first lag, or looks only at the Durbin-Watson statistic, reports that the bottles are independent. A rule like "add lags until one of them is not significant" would stop at zero lags. It is better to look at a dozen lags at once, and at how the machine works.

</details>

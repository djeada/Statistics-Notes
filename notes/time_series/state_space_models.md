# State-Space Models and the Kalman Filter

These are the first seven values of the yearly flow of the Nile at Aswan, in units of $10^8$ cubic metres:

```text
1871  1872  1873  1874  1875  1876  1877
1120  1160   963  1210  1160  1160   813
```

In 1877 far less water came than in the years before. Has the river changed, or was it one dry year? Someone who plans a dam has to answer this at once, without waiting for 1878.

A *state-space model* keeps the two possibilities apart. Behind the measurements there is a *state* that we cannot see, here the normal level of the river, which may change slowly. What we see is this level plus the accident of a single year. The *Kalman filter* follows the hidden level. Every year it asks how sure it was before and how reliable the new number is, and moves its estimate accordingly. All of this rests on a single rule: how to combine two uncertain numbers.

## Two uncertain numbers

We have an estimate $a$ of the level with the variance $P$, and a measurement $y$ of the same level with the variance $R$. The errors are independent, and neither is systematically too high or too low. Take a compromise that goes the share $K$ of the way from $a$ to $y$:

$$
m=a+K(y-a)=(1-K)a+Ky .
$$

Its variance is $(1-K)^2P+K^2R$. Which $K$ makes it smallest? Set the derivative $-2(1-K)P+2KR$ to zero:

$$
K=\frac{P}{P+R} .
$$

The weight of the measurement is the share of the *other* uncertainty. If the old estimate is vague, $P$ is large and we follow the measurement. If the measurement is poor, $R$ is large and we hardly move. Put this $K$ into the variance, and after some algebra it becomes

$$
(1-K)P=\frac{PR}{P+R},\qquad\text{or}\qquad\frac{1}{\text{new variance}}=\frac1P+\frac1R .
$$

Reciprocal variances add up. The combination is better than either of the two, always.

## The local level model

Now the river. The level $\mu_t$ changes a little every year, and a single year deviates from it:

$$
\mu_t=\mu_{t-1}+w_t,\qquad y_t=\mu_t+v_t .
$$

The first equation describes the state, the second the observation. Both disturbances are independent white noise. A $w_t$ changes the level and is felt in all later years. A $v_t$ concerns one year only. How strong they are is given by their variances $Q=\sigma_w^2$ and $R=\sigma_v^2$. For the Nile we use

$$
Q=1470,\qquad R=15100 .
$$

So the level moves by about 38 units a year, and a single year deviates from it by about 123. (Where these numbers come from is explained below.)

The filter alternates between two steps.

*Predict.* From one year to the next the best guess of the level does not change, because $w_t$ is as likely to be positive as negative. But we become less certain: the variance grows from $P$ to $P+Q$.

*Update.* Combine this prediction with the new measurement by the rule above.

### Some steps by hand

In 1871 we know nothing but the first number. The estimate is 1120, with the variance 15,100.

*1872.* Predicted level 1120, variance $15100+1470=16570$. The measurement is 1160. The weight is $K=16570/(16570+15100)=0.523$. The new level is $1120+0.523\cdot40=1140.9$ and its variance $(1-0.523)\cdot16570=7900$.

![Bell curves for the level in 1872: the prediction 1120 with standard deviation 129 and the measurement 1160 with 123 combine to 1141 with 89](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/state_space_models_combine.svg)

*1873.* Predicted level 1140.9, variance $7900+1470=9370$. The measurement 963 is much lower. Now $K=9370/(9370+15100)=0.383$, less than before, because two years have made us more certain. The level becomes $1140.9+0.383\cdot(963-1140.9)=1072.8$.

And so on. The computer does the same with a few lines:

```python
import statsmodels.api as sm

nile = sm.datasets.nile.load_pandas().data
flow = nile["volume"]
q, r = 1470, 15100
level, variance = flow[0], r
for t in range(1, 7):
    before = variance + q
    gain = before / (before + r)
    level = level + gain * (flow[t] - level)
    variance = (1 - gain) * before
    print(f"{nile['year'][t]:.0f}  weight {gain:.3f}  level {level:.1f}  variance {variance:.0f}")
```

```text
1872  weight 0.523  level 1140.9  variance 7900
1873  weight 0.383  level 1072.8  variance 5782
1874  weight 0.324  level 1117.3  variance 4899
1875  weight 0.297  level 1130.0  variance 4480
1876  weight 0.283  level 1138.5  variance 4268
1877  weight 0.275  level 1048.8  variance 4158
```

This is the answer for 1877. The flow was 325 below the prediction, and the filter believes about a quarter of it. The estimated level falls from 1138 to 1049. Before the measurement, the variance of the difference between flow and prediction was $5738+15100=20838$, which gives a standard deviation of 144. So 1877 was $-325/144=-2.3$ standard deviations away. That is unusual, but not enough to conclude that the river has changed. And 1878 brought 1230.

![Left: yearly flows and the filtered level with a 95% band, falling from about 1100 to 850 around 1900. Right: the weight of a new year falls from 0.52 to 0.267 within a few years](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/state_space_models_filter.svg)

The band in the figure belongs to the hidden level, not to the single years. Many points lie outside it, as they should.

## The weight settles down

The weight falls from 0.523 to 0.267 and stays there. In every year the measurement removes some uncertainty and the drift of the level adds some, until the two are in balance. Let $P$ be the variance of the prediction in this balance. An update turns it into $PR/(P+R)$, and the drift adds $Q$. Then we are back at $P$:

$$
\frac{PR}{P+R}+Q=P\quad\Rightarrow\quad P^2-QP-QR=0\quad\Rightarrow\quad P=\frac{Q+\sqrt{Q^2+4QR}}{2} .
$$

For the Nile this gives $P=5503$ and $K=5503/(5503+15100)=0.267$. From then on the filter is simply

$$
a_t=a_{t-1}+0.267\thinspace(y_t-a_{t-1}) .
$$

This is [simple exponential smoothing](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecasting.md) with the smoothing parameter 0.267. The old recipe turns out to be the best method for a level that wanders like a random walk, and the parameter has got a meaning. It depends only on the ratio $Q/R$, on how restless the level is compared with the noise. If $Q$ were ten times smaller, the weight would be 0.094, and if it were ten times larger, 0.613. The Kalman filter adds two things to the recipe: a start that is not arbitrary, and a variance for every year.

The local level model is also an [ARIMA(0,1,1)](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md) model with $\theta=-(1-K)$. Fitting that to the same data gives $\hat\theta=-0.733$, as it should.

## A year without a measurement

If a value is missing, there is nothing to combine. Skip the update and only predict: the level stays, and its variance grows by $Q$. No value has to be invented.

![The filter with the years 1891 to 1910 and 1931 to 1950 removed: the level stays constant in the gaps and after 1970 while its band widens; the smoother connects the ends of the gaps](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/state_space_models_missing.svg)

Suppose that the years 1891 to 1910 were lost. The standard deviation of the level grows from 64 to 183 during the gap. When the measurements return, the variance of the prediction is 34,903, and the first new year gets the weight $34903/(34903+15100)=0.698$ instead of 0.267. After a long silence the filter listens more closely, without being told to.

A forecast is a gap at the end. For 1971 and all later years, the expected flow is the last level, 798. The uncertainty of a single future flow consists of three parts: what we do not know about the level today, its later drift, and the accident of the year itself. After $h$ years that is

$$
\mathrm{Var}=4033+1470h+15100 .
$$

The square root is 144 for 1971, so the 95% interval runs from 517 to 1080. For 1980 it runs from 438 to 1159.

## Looking back: the smoother

The filter estimates the level of 1900 from the years up to 1900. Somebody who looks back from 1970 knows more. Improving the past estimates with later data is called *smoothing*, and the rule of combination does this job, too.

Suppose we knew the level of the next year, $\mu_{t+1}$, exactly. It would be a measurement of this year's level with the error $w_{t+1}$, whose variance is $Q$. So combine it with the filtered estimate $a_t$ and its variance $P_t$, with the weight $C=P_t/(P_t+Q)$. In reality we know $\mu_{t+1}$ only through its own smoothed estimate $s_{t+1}$. Put that in its place:

$$
s_t=a_t+C(s_{t+1}-a_t) .
$$

This runs backwards. In the last year there is no future, so $s_{1970}=a_{1970}=798.4$. For 1969 the filter had 819.6 with the variance 4033. The weight is $C=4033/5503=0.733$, and

$$
s_{1969}=819.6+0.733\cdot(798.4-819.6)=804.0 .
$$

The variance has two parts: what would remain if the next level were known, and the share $C^2$ of the uncertainty about the next level. For 1969 this is $(1-0.733)\cdot4033+0.733^2\cdot4033=3244$. In the middle of the series, with many years on both sides, the standard deviation is 48 instead of 64.

![Filter and smoother around 1899: the filter falls after the low years, the smoother falls before them, and both turn the sudden step into a slope](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/state_space_models_smooth.svg)

The figure shows the price. In 1898 the smoothed level is already down at 1000, although no low year had occurred yet. It knows what comes. For history this is right. For testing a forecasting method it is a serious mistake: a "forecast" that starts from a smoothed level has seen the future.

## Where the variances come from

$Q$ and $R$ are not known in advance. But for each choice the filter makes a prediction every year, with an error $e_t$ and a variance $F_t=P_{t-1}+Q+R$. If the disturbances are normal, these errors are independent, and the logarithm of the [likelihood](https://github.com/djeada/Statistics-Notes/blob/main/notes/estimation/point_estimation.md) is

$$
\ell(Q,R)=-\frac12\sum_{t\geq2}\Bigl[\log(2\pi F_t)+\frac{e_t^2}{F_t}\Bigr] .
$$

The second term punishes errors that are large compared with what was announced. The first punishes those who announce large errors to be on the safe side. The computer looks for the maximum and finds $Q=1469$ and $R=15099$, which we rounded.

The same quantities tell whether the model fits. The standardized errors $e_t/\sqrt{F_t}$ should be white noise with variance 1. For the Nile four of the 99 are beyond $\pm2$, in 1877, 1899, 1913 and 1916. About five are expected. The errors show no significant autocorrelation either.

Nothing in the derivation of the weights needed a normal distribution. The filter always gives the best *linear* estimate. With normal disturbances no other estimate is better. With occasional gross errors in the measurements it can be far from the best, since it follows an outlier with the same 27% as any other value.

## The same machine for other models

The state may consist of several numbers. Collect them in a vector $x_t$ and write

```math
x_t=T\thinspace x_{t-1}+w_t,\qquad y_t=Z\thinspace x_t+v_t,\qquad \mathrm{Cov}(w_t)=Q,\quad \mathrm{Cov}(v_t)=R .
```

The matrix $T$ says how the state develops by itself, and $Z$ says what of it we get to see. With $a$ and $P$ for the estimated state and its covariance matrix, the two steps are

```math
\begin{aligned}
\text{predict:}\quad & a\leftarrow Ta, & P&\leftarrow TPT^\top+Q,\\
\text{update:}\quad & K=PZ^\top(ZPZ^\top+R)^{-1}, & a&\leftarrow a+K(y-Za),\quad P\leftarrow P-KZP .
\end{aligned}
```

For $T=Z=1$ these are our formulas. Many familiar models fit into this form:

| Model | State | $T$ | $Z$ |
| --- | --- | --- | --- |
| level that drifts | level | 1 | 1 |
| level with changing slope | (level, slope) | rows (1, 1) and (0, 1) | (1, 0) |
| AR(2) | (value, previous value) | rows $(\phi_1,\phi_2)$ and (1, 0) | (1, 0) |
| regression $y_t=\beta_tx_t+v_t$ with drifting $\beta_t$ | coefficient | 1 | $x_t$ |

Here $x_t$ in the last row is the predictor. Seasonal patterns, [regressions with ARMA errors](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/regression_with_arma_errors.md) and sums of all these work in the same way. This is why programs calculate the likelihood of ARIMA models with a Kalman filter, and why they can cope with missing values. In statsmodels the local level model is `UnobservedComponents(flow, "local level")`. Its estimates differ slightly from ours, 1479 and 15078, because it treats the first year in another way.

## What the model cannot see

The local level model knows only small changes. In 1899 the flow of the Nile fell from an average of 1098 to one of 850 and stayed there. The filter needed several years to follow, and the smoother draws a gentle slope from 1895 to 1902, where in truth there was a cliff. No warning light goes on. The error of 1899 is $-2.5$ standard deviations, not even the largest.

If we tell the model about the step, by adding a predictor that is 0 before 1899 and 1 from then on, it estimates a fall of 247 and changes its mind about everything else. The variance $Q$ becomes 0. Apart from this one year the level did not move at all, and the "restless river" with $Q=1470$ was the attempt of the model to explain a single jump. The log-likelihood improves from $-632.5$ to $-622.4$.

So a smooth curve from a Kalman filter is a consequence of the assumed state equation at least as much as of the data. Ask what kind of change is plausible, and look at the data for others. [Lesson 27](https://github.com/djeada/Statistics-Notes/blob/main/course/27-change-point-detection/theory.md) of the course shows how to search for a jump.

## Questions

**1.** One thermometer shows 20.0 degrees and has an error with the standard deviation 0.5. A cheaper one shows 21.2 with the standard deviation 1.0. What is the best estimate, and how accurate is it? What changes if both hang in the sun?

<details>
<summary>Answer</summary>

The weight of the second is $0.5^2/(0.5^2+1.0^2)=0.2$, so the estimate is $20.0+0.2\cdot1.2=20.24$. The variance is $0.8\cdot0.25=0.20$ and the standard deviation 0.45. Even the poor instrument helps a little. In the sun both are too high by a similar amount. Then the errors are neither independent nor centered at zero, and the 0.45 is an illusion. The rule reduces only independent errors.

</details>

**2.** What does the filter do if $Q=0$? And if $R=0$?

<details>
<summary>Answer</summary>

If $Q=0$, the level is a constant. Starting with $P=R$, the weights are $R/(R+R)=\frac12$, then $\frac13$, $\frac14$ and so on, and the filter calculates the ordinary mean of all observations so far. If $R=0$, the measurements are exact. Then $K=1$, and the estimate is always the last observation, which is the naive forecast for a random walk. All other cases lie between the mean and the last value.

</details>

**3.** From a certain year on, a second gauge measures the same flow with an independent error of twice the variance, 30,200. The filter is in balance. How large are the variance of the level and the weight of the second gauge, if the first is processed as usual and the second afterwards?

<details>
<summary>Answer</summary>

After the first gauge the variance is 4033, as in every year. Between the two there is no time for drift, so nothing is added. The weight of the second is $4033/(4033+30200)=0.118$, and the variance falls to $0.882\cdot4033=3558$. In the following years the balance shifts to a slightly smaller value. (Strictly, this assumes that both gauges differ from the *level* independently. A dry year is dry for both, and then the second gauge helps much less.)

</details>

**4.** A colleague tests his method for predicting the Nile. He smooths the whole series, takes the smoothed level of each year as the forecast for the next, and finds smaller errors than the filter. Is his method better?

<details>
<summary>Answer</summary>

No. The smoothed level of 1898 uses the flows of 1899, 1900 and so on, so his forecast for 1899 contains the answer. In 1898 nobody could have calculated it. For a fair comparison each forecast must use only earlier years, and this is what the filter does. In the last year, where no future is available, his forecast and that of the filter are identical.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/state_space.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/state_space_models.ipynb).

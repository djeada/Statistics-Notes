# Multivariate Time Series

Growth of the economy moves unemployment. The note on [dynamic regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/dynamic_regression.md) measured this and ended with two open problems. To forecast unemployment one needs the future growth, which nobody knows. And unemployment seemed to act back on growth, so that neither of the two is simply "the predictor".

Both problems disappear if we stop asking which series explains which. Give every series its own equation, and let each equation use the past of all series. Such a system forecasts everything it needs by itself.

This note builds the system for two series, works out one forecast by hand, and asks when it settles down. Then come two ideas that belong to several series only: that one series helps to *predict* another, which is less than it sounds, and that two series can wander without limit and still never part.

## Two equations instead of one

Let $g_t$ be the growth of real GDP in the United States in percent per quarter and $d_t$ the change of the unemployment rate in points. (The data run from 1959 to 2009 and come with statsmodels.) A *vector autoregression* with one lag, VAR(1), consists of the equations

$$
g_t=c_1+a_{11}g_{t-1}+a_{12}d_{t-1}+w_{1,t},
$$

$$
d_t=c_2+a_{21}g_{t-1}+a_{22}d_{t-1}+w_{2,t} .
$$

The right sides contain only values of the last quarter. So each equation is an ordinary regression and can be fitted by itself. The estimates from 201 quarters are

| Equation for | Constant | $g_{t-1}$ | $d_{t-1}$ |
| --- | ---: | ---: | ---: |
| growth $g_t$ | 0.698 | $0.105$ (0.090) | $-0.734$ (0.231) |
| unemployment $d_t$ | 0.080 | $-0.085$ (0.028) | $0.500$ (0.072) |

with standard errors in brackets. The second row is no surprise: after growth, unemployment falls. The first row is. Growth hardly depends on the growth before, but it is lower by 0.73 after a quarter in which the unemployment rate rose by one point.

In matrix form, with $y_t=(g_t,d_t)^\top$, the same system is

```math
y_t=c+A\thinspace y_{t-1}+w_t,\qquad
c=\begin{pmatrix}0.698\\0.080\end{pmatrix},\qquad
A=\begin{pmatrix}0.105&-0.734\\-0.085&0.500\end{pmatrix}.
```

The errors $w_t$ are white noise in time: they are not correlated with anything in the past. Within one quarter the two of them *are* correlated, with $-0.63$. A surprise in output and a surprise in jobs usually come together.

With $k$ series and $p$ lags the model is $y_t=c+A_1y_{t-1}+\cdots+A_py_{t-p}+w_t$ and has $k+k^2p$ coefficients. Two series and one lag need 6. Ten series and four lags need 410, twice as many as we have quarters. This is the real limit of these models. The number of lags is chosen with the [information criteria](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) known from single series. Here BIC recommends one lag and AIC two. The residuals of the VAR(1) still have some autocorrelation, so for serious work two lags are better. We keep one, because it can be calculated by hand.

## One step by hand

In the third quarter of 2009, the last of the data, growth was 0.69 and the change of unemployment 0.40. The forecast for the next quarter puts these numbers into both equations:

$$
\hat g=0.698+0.105\cdot0.69-0.734\cdot0.40=0.48,
$$

$$
\hat d=0.080-0.085\cdot0.69+0.500\cdot0.40=0.22 .
$$

For the quarter after that, put these *forecasts* into the same equations. The result is 0.59 and 0.15, and then 0.65 and 0.11. No future predictor is missing anywhere.

```python
import numpy as np
import statsmodels.api as sm
from statsmodels.tsa.api import VAR

data = sm.datasets.macrodata.load_pandas().data
growth = 100 * np.diff(np.log(data["realgdp"]))
change = np.diff(data["unemp"])
y = np.column_stack([growth, change])

print(VAR(y).fit(1).forecast(y[-1:], steps=5).round(2))
```

```text
[[0.48 0.22]
 [0.59 0.15]
 [0.65 0.11]
 [0.69 0.08]
 [0.71 0.06]]
```

## Does it settle down?

The forecasts move towards something. If the system comes to rest at $\mu$, then $\mu=c+A\mu$, so $\mu=(I-A)^{-1}c$, which is 0.75 for growth and 0.03 for unemployment. Subtract this equation from the model, and the distance from rest follows the rule

$$
\hat y_{t+h}-\mu=A^h(y_t-\mu) .
$$

Everything depends on whether the powers of $A$ shrink. For a single series this is the condition $|\phi|<1$. For a matrix the *eigenvalues* play the role of $\phi$. They are the factors by which $A$ stretches or shrinks certain special directions. They solve $\lambda^2-(a_{11}+a_{22})\lambda+(a_{11}a_{22}-a_{12}a_{21})=0$, here

$$
\lambda^2-0.605\lambda-0.010=0,\qquad\lambda_1=0.62,\quad\lambda_2=-0.02 .
$$

Both are smaller than 1 in absolute value, so the system is *stable*, which means [stationary](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md). What remains of a disturbance shrinks to 62% with each quarter.

It is not enough to look at the entries of $A$. Question 1 shows a matrix with harmless entries that explodes. With several lags, put the lags into a longer vector $(y_t,y_{t-1},\ldots)$. It follows a VAR(1) with a larger matrix, the *companion matrix*, and the eigenvalues of that one count. Many programs print the roots of $\det(I-A_1z-\cdots-A_pz^p)=0$ instead. These are the reciprocals and have to lie *outside* the unit circle.

## What a shock does

Suppose growth is one point higher than expected. Without further shocks the consequences are $A$, $A^2$, $A^3$ and so on, applied to the shock. This sequence is the *impulse response*. But which shock? "Growth one point higher" is an incomplete description, because the two surprises are correlated.

- If only output is surprised, the shock is $(1,0)$. In the next quarter growth is higher by 0.105 and the change of unemployment lower by 0.085.
- If output is surprised in the usual way, unemployment is surprised as well. A regression of one residual on the other gives $-0.195$ points for each point of growth, so the shock is $(1,-0.195)$. The next quarter then has $0.105+0.734\cdot0.195=0.248$ and $-0.085-0.500\cdot0.195=-0.182$.

![Accumulated responses of output and unemployment over eight quarters: if unemployment falls in the same quarter, output ends 1.67 higher and unemployment 0.67 lower, otherwise 1.30 and 0.22](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/multivariate_time_series_shock.svg)

The figure adds up the responses. In the usual case output ends 1.67% higher and the unemployment rate 0.67 points lower. That is 0.40 points for each percent of output, close to the 0.45 and 0.41 found by dynamic regression. If output alone is shocked, unemployment falls by only 0.22.

Which curve is right cannot be learned from the data. The VAR knows that the two surprises occur together. It does not know whether output moved jobs, jobs moved output, or a third thing moved both. Programs that print an "orthogonalized" impulse response decide this by the *order* of the variables: the first may act on the second within the quarter but not the other way round. Exchange the columns and the picture changes. Whoever shows such a curve should say which order was used and why.

## Granger predictability

Does unemployment help to predict growth? Fit the growth equation with and without $d_{t-1}$ and compare the sums of squared residuals. They are 131.7 with it and 138.4 without. The [F statistic](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/f_distribution.md) for one additional coefficient is

$$
F=\frac{(138.44-131.72)/1}{131.72/198}=10.1,\qquad p=0.002 .
$$

In the other direction, growth helps to predict unemployment with $F=9.2$ and $p=0.003$. One says that each series *Granger-causes* the other, after Clive Granger. With $p$ lags, all $p$ coefficients are tested together.

The word is unfortunate. The test asks a question about forecasts: do the past values of $x$ improve the forecast of $y$ beyond what the past of $y$ and of the other included series provides? A yes means just this.

### It does not mean cause

A made-up town sells umbrellas and has a river. In 200 simulated days the umbrellas sold yesterday predict the river level today very well, with $F=146$. The river does not predict the umbrellas ($p=0.49$). Precedence, significance, one clear direction: it looks like a textbook case.

![River level against umbrellas sold on the day before. As it happened, the level rises with the umbrellas; when umbrellas are given away at random, there is no relation](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/multivariate_time_series_river.svg)

It rains, people buy umbrellas at once, and the water reaches the river a day later. If the mayor gives umbrellas away on random days, as in the right panel, the river does not care. If the rain is added to the system, the umbrellas lose their value. In 2,000 repetitions of the simulation they were still "significant" in 4%, no more than chance allows.

So the answer depends on which series are in the system, and the missing one may be the one that matters. The reverse conclusion is not safe either. A thermostat that keeps a room at exactly 20 degrees makes the heating useless for predicting the temperature, although the heating is what keeps it there.

### It may not mean a better forecast

The p-value of 0.002 was calculated from all 201 quarters. Let us use the VAR as a forecaster would, with only the data up to each quarter, for 119 quarters from 1979 on. The typical error for the growth of the next quarter is 0.68, against 0.71 for an AR(1) of growth alone. For unemployment four quarters ahead it is 0.96 against 0.97. A relation can be real and significant and still save only a few percent of the error. If forecasts are the goal, judge by [forecast errors](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecast_evaluation.md) and compare with one equation per series.

## Series that wander together

So far both series were stationary. Prices, incomes and interest rates usually are not. They behave like [random walks](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/random_walk.md) and have no level to return to. The standard advice is to take differences first. For several series this can throw away the best part.

Take the price of wheat in two towns. (The example is made up.) Both prices follow the world market and wander. But if wheat costs 104 in A and 100 in B, merchants buy in B and sell in A. Suppose that each day the price in A gives up 20% of the gap and the price in B rises by 10% of it:

$$
\Delta p_{A,t}=-0.2(p_{A,t-1}-p_{B,t-1})+w_{A,t},
$$

$$
\Delta p_{B,t}=+0.1(p_{A,t-1}-p_{B,t-1})+w_{B,t} .
$$

With 104 and 100 the gap is 4. Without new shocks A falls by 0.8 to 103.2 and B rises by 0.4 to 100.4. The gap is now 2.8, which is 70% of the old one. Subtract the second equation from the first to see that this holds in general:

$$
p_{A,t}-p_{B,t}=(1-0.2-0.1)(p_{A,t-1}-p_{B,t-1})+(w_{A,t}-w_{B,t}) .
$$

The gap is an AR(1) process with $\phi=0.7$, hence stationary, although each price is not. A has moved twice as far as B, so they meet at $(104+2\cdot100)/3=101.33$. The weighted mean $(p_A+2p_B)/3$ is not touched by the gap at all. It is a random walk, and both prices follow it.

![Two simulated prices with the same daily shocks. Without trade they drift up to 17 apart; with trade they wander together and the gap stays around zero](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/multivariate_time_series_towns.svg)

Both columns of the figure use the same shocks. Without the terms in the gap, the prices drift 17 apart. With them, the gap never exceeds 6.

Series that need one difference to become stationary, but have a combination that is stationary without it, are called *cointegrated*. The equations above are an *error correction model*. If we had taken differences and fitted a VAR to them, the terms with the gap would be missing, and with them the only thing that is predictable here. The opposite mistake is worse: to assume a tie where there is none. Two independent random walks often look related for a long time.

### The matrix behind it

Take any VAR(1) without a constant and subtract $y_{t-1}$ from both sides:

$$
\Delta y_t=(A-I)y_{t-1}+w_t=\Pi y_{t-1}+w_t .
$$

For the two towns the matrix is

```math
\Pi=\begin{pmatrix}-0.2&0.2\\0.1&-0.1\end{pmatrix}
=\begin{pmatrix}-0.2\\0.1\end{pmatrix}\begin{pmatrix}1&-1\end{pmatrix}=\alpha\beta^\top .
```

The row $\beta^\top=(1,-1)$ says which combination is stationary, and the column $\alpha$ says how each series reacts to it. The number of independent rows in $\Pi$, its *rank*, sorts all cases:

- Rank 0: $\Pi$ is zero, no levels appear, and the series are separate random walks. Use a VAR in differences.
- Full rank: every combination is stationary, so the series themselves are. Use a VAR in levels.
- In between: the rank is the number of ties, and the error correction model is the right one.

With more lags, terms in $\Delta y_{t-1}$, $\Delta y_{t-2}$ and so on are added, and the model is called a VECM. For the eigenvalues of $A$, a tie between two random walks means that one is 1 (the common walk) and the other is smaller, here 0.7.

### Testing for a tie

If the combination is known beforehand, like the difference of two prices, form it and apply a [unit root test](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md). Usually it has to be estimated. Engle and Granger proposed to regress one series on the other and to test the residuals. Then the usual critical values are wrong. The regression has already searched for the combination that looks most stationary. In 20,000 simulated pairs of independent random walks with 200 values, the usual 5% limit of $-2.88$ calls the residuals stationary in 15% of the cases. The right limit is $-3.37$.

Johansen's *trace test* examines the rank of $\Pi$ directly and treats all series alike. It also depends on choices, above all on the number of lags and on whether a constant or a trend is allowed inside the relation.

### A real pair: interest and inflation

![German long-term interest rate and inflation from 1972 to 1998: both wander between 0 and 11 percent, and the interest rate stays about four points above inflation](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/multivariate_time_series_germany.svg)

The long-term interest rate $R_t$ and the inflation rate $P_t$ in Germany, in percent per year, are also part of statsmodels. Economists expect that lenders want compensation for inflation plus a more or less constant real return. An error correction model with three lagged changes and a seasonal pattern finds the stationary combination

$$
R_t-1.00P_t-4.26 .
$$

The coefficient of inflation has a standard error of 0.16. One more point of inflation goes with one more point of interest, and the real return is 4.3% on average. The reactions are $\hat\alpha=(-0.10,0.63)$. If interest is one point too high compared with inflation, the interest rate falls by 0.10 points in the next quarter, and inflation rises by 0.63. Most of the correction happens on the side of inflation. (Quarterly inflation is a jumpy series, and much of this is a return to its own path after a jump.)

The evidence is not overwhelming. The trace statistic is 17.2 against a critical value of 15.5. The data are only 107 quarters, in which the pair crossed its usual distance a few dozen times. And the relation belongs to its period. Nothing in the method guarantees that a real return of 4.3% continues after 1998.

## Questions

**1.** Two series follow $y_t=Ay_{t-1}+w_t$, where all entries of $A$ are smaller than 1: 0.5 on the diagonal and 0.6 elsewhere. Is the system stable?

<details>
<summary>Answer</summary>

No. The equation for the eigenvalues is $\lambda^2-\lambda+(0.25-0.36)=0$ with the solutions 1.1 and $-0.1$. If both series start at 1, the next values are $0.5+0.6=1.1$ for both, then 1.21, and so on. Each series alone would calm down, but they keep pushing each other up.

</details>

**2.** An analyst has 20 years of monthly data for 6 series and wants 12 lags, to cover the season. How many coefficients does each equation have, and how many the system? What would you advise?

<details>
<summary>Answer</summary>

Each equation has $1+6\cdot12=73$ coefficients, and the system has 438. After losing 12 months at the start, 228 months remain, about three observations per coefficient of an equation. The fit will look splendid and the forecasts will be poor. Better treat the season with monthly dummies or seasonal differences, use one to three lags, and drop series that do not improve the forecasts. (Bayesian VARs, which pull most coefficients towards zero, are another way out.)

</details>

**3.** Wheat costs 110 in A and 101 in B. How large is the gap after three days without new shocks? Where will the prices settle?

<details>
<summary>Answer</summary>

The gap is 9 and shrinks to $9\cdot0.7^3=3.09$. The prices meet at $(110+2\cdot101)/3=104$. So A falls by 6 and B rises by 3, in the ratio of the reactions 0.2 and 0.1.

</details>

**4.** A colleague tests whether ice cream sales Granger-cause drowning accidents with daily data, finds $p<0.001$, and replies to all objections: "But the ice cream comes *before* the accidents." What should be added to the system, and what do you expect?

<details>
<summary>Answer</summary>

The temperature. A hot spell lasts for several days, so hot weather yesterday, with much ice cream, announces hot weather today, with many swimmers. The order in time is real, but it is the order of two consequences of the same cause. With yesterday's temperature in the equation, the ice cream should lose its effect. If it does not, look for other common causes, such as weekends and holidays, before you suspect the ice cream.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/multivariate.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/multivariate_time_series.ipynb).

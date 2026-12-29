# Seasonality and Trends

An ice cream parlour took in 52 thousand euro in the third quarter and 24 thousand in the fourth. Should the owner be worried? Of course not, it is winter. But how good or bad is 24 for a winter quarter of a business that is growing? To answer that we have to take the number apart into what the growth contributes, what the season contributes, and what is left.

These are the sales of three years in thousand euro. They are made up.

| | Q1 | Q2 | Q3 | Q4 |
|---|--:|--:|--:|--:|
| Year 1 | 22 | 38 | 52 | 24 |
| Year 2 | 27 | 47 | 66 | 30 |
| Year 3 | 35 | 58 | 79 | 37 |

The slow movement of the level is called the *trend*. A pattern with a fixed and known period, here four quarters, is the *season*. What neither of them explains is the *remainder*. This note takes the series apart by hand, then shows how it is done with real data, and ends with differencing, which removes trend and season without estimating them.

## The trend: average over exactly one year

The trend should not contain the season. The trick is to average over a whole year. Every such average contains one winter and one summer, so whatever the seasons add and take away cancels.

With four quarters there is a small difficulty. The average of Q1 to Q4 belongs to the middle of the year, between two quarters. We want a value for a quarter itself. So we take five quarters and give the two outer ones, which are the same season, half the weight. For the third quarter of year 1,

$$
\frac{\frac12\cdot22+38+52+24+\frac12\cdot27}{4}=\frac{138.5}{4}=34.6 .
$$

For the next quarters the window moves on by one step, and the trend is

```text
year 1 Q3  year 1 Q4  year 2 Q1  Q2     Q3     Q4     year 3 Q1  Q2
34.6       36.4       39.3       41.8   43.5   45.9   48.9       51.4
```

It rises in every quarter, also from the 52 to the 24. This is a *centred moving average*. For an odd period such as the seven days of a week, plain equal weights are enough. For twelve months one uses 13 values, with half weights at both ends.

The length of the window is not a matter of taste. If we average over three quarters, the summers are not balanced, and the "trend" becomes 37.3, 38.0, 34.3, 32.7, 46.7, 47.7, … It goes up and down by itself. A window must cover one full period, or a multiple of it.

Averaging also reduces noise. The variance of independent errors is multiplied by the sum of the squared weights, here $(1+1+1+\frac14+\frac14)/16\approx0.22$. A longer window is smoother, but it cuts off peaks and rounds off turning points.

And there is a price at the edges. Two quarters at each end have no complete window, so there is no trend for the two quarters that interest the owner most. An average of the *last* four quarters would exist, but it describes the situation one and a half quarters ago. (By the way, a moving average as a smoother has little to do with the [moving average model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/moving_average_models.md), in which unseen noise terms are averaged.)

## The season: compare like with like

Subtract the trend from the sales. For the eight quarters in the middle this leaves

```text
         Q1      Q2      Q3      Q4
year 1                  17.4   -12.4
year 2  -12.3    5.3    22.5   -15.9
year 3  -13.9    6.6
```

Averaging the two values of each season gives −13.1, 5.9, 19.9 and −14.1. The effects of a season should add up to zero over the year, because otherwise a part of the level would be hidden in them. These add up to −1.3, so we subtract a quarter of that from each and obtain the *seasonal effects* −12.7, 6.3, 20.3 and −13.8.

What is the remainder? For the third quarter of year 1 it is $52-34.6-20.3=-2.9$, and one year later $66-43.5-20.3=2.2$. In the first year the summer was weaker than the model says, in the second stronger. In the fourth quarters it is the other way round, 1.4 and −2.1. This is not chance. The seasonal swing grows, and our model has assumed that it stays the same.

## Added or multiplied?

If an ice cream parlour doubles its business, the summer peak doubles as well. Then it is more natural to say that summer brings "51% more than usual" and not "20 thousand more". The two ways to put the parts together are

$$
x_t=T_t+S_t+R_t\qquad\text{or}\qquad x_t=T_t\cdot S_t\cdot R_t .
$$

The first is called *additive*, the second *multiplicative*. For the second we divide by the trend instead of subtracting it. The ratios of the third quarters are $52/34.6=1.50$ and $66/43.5=1.52$, nearly the same. Average them for each season and rescale them so that their mean is 1:

$$
S=0.70,\quad1.13,\quad1.51,\quad0.66 .
$$

![Remainders for eight quarters. With an added season they reach nearly 3 thousand euro and follow a pattern. With a multiplied season they stay below 0.7](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/seasonality_and_trends_remainders.svg)

The typical size of the remainder (the root of the mean square) falls from 1.67 to 0.35 thousand euro. With the same number of seasonal values the multiplicative form describes the sales almost five times better. The plot shows it even without a calculation: if the swings grow with the level, multiply.

Logarithms turn one form into the other, since $\log(TSR)=\log T+\log S+\log R$. So one can take the logarithm of the series and then use any additive method. (The Box-Cox transformation $(x^\lambda-1)/\lambda$ contains the logarithm as the case $\lambda\to0$ and offers steps in between.) All of this requires positive values and a meaningful zero. For temperatures in degrees Celsius it makes no sense.

Now back to the owner. Divide each value by its seasonal factor:

```text
31.3  33.7  34.4  36.5  38.4  41.6  43.7  45.6  49.8  51.4  52.3  56.3
```

This is the *seasonally adjusted* series. It answers the question from the beginning: the 24 of the fourth quarter correspond to 36.5 in a season-free world, and that is *more* than the 34.4 of the summer. It was a good winter.

![Bars of the quarterly sales with high summers and low winters. The trend and the seasonally adjusted values rise steadily through them](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/seasonality_and_trends_sales.svg)

The same in Python:

```python
import numpy as np
from statsmodels.tsa.seasonal import seasonal_decompose

sales = np.array([22, 38, 52, 24, 27, 47, 66, 30, 35, 58, 79, 37.0])
parts = seasonal_decompose(sales, period=4, model="multiplicative")
print(parts.trend[2:6])
print(parts.seasonal[:4].round(2))
```

```text
[34.625 36.375 39.25  41.75 ]
[0.7  1.13 1.51 0.66]
```

One should not be blinded by the small remainder. Four seasonal factors and eight trend values were estimated from twelve numbers. With two values per season an accident is easily taken for a season. For a pattern that one wants to rely on, more years are needed. The course lesson on [trend, seasonality and noise](https://github.com/djeada/Statistics-Notes/blob/main/course/07-trend-seasonality-and-noise/theory.md) works with 21 weeks of daily data.

## A season that changes: STL

The classical method assumes that every January is like every other. Over decades this is doubtful. The carbon dioxide in the air over Hawaii has been measured since 1958, and plants in the northern hemisphere take it up in summer and release it in winter.

*STL* (seasonal and trend decomposition using Loess) lets the season change slowly. *Loess* is a smoother that fits a line to the neighbours of each point, with less weight for the distant ones. STL puts all Januaries in a row and smooths them, then all Februaries, and so on. It subtracts the result, smooths what is left to get the trend, and repeats both steps a few times. How many neighbours are used decides how fast the season and the trend may change, and this is a choice of the user.

![Four panels for carbon dioxide from 1958 to 2001: the series, a smooth trend that becomes steeper, a yearly wave that becomes slightly higher, and a small remainder](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/seasonality_and_trends_stl.svg)

The panels have different scales. The swing between the highest and the lowest month was 5.4 ppm in the years 1959 to 1963 and 6.2 ppm from 1997 to 2001. The rise became faster too, from 0.86 ppm per year between 1959 and 1969 to 1.53 between 1991 and 2001. The remainder has a standard deviation of only 0.25 ppm.

STL has a second advantage. Suppose somebody mistypes one value, June 1980, by 10 ppm. The classical method spreads the mistake. The trend is wrong by 0.83 ppm for a whole year, and the effect of June changes in *all* years by 0.21 ppm. STL in its robust version notices that the point fits nowhere and gives it almost no weight. Trend and season change by at most 0.02 ppm, and the mistake appears where it belongs, as a remainder of 10.1 ppm. Such a remainder is a good [alarm for unusual values](https://github.com/djeada/Statistics-Notes/blob/main/course/28-time-series-anomaly-detection/theory.md).

STL is additive. For a season that grows in proportion to the level, take logarithms first.

## Fitting curves

Instead of smoothing, one can describe the trend by a formula and estimate it with a [regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/multiple_regression.md), for example

$$
x_t=\beta_0+\beta_1t+\delta_1D_{1,t}+\delta_2D_{2,t}+\delta_3D_{3,t}+w_t .
$$

The variable $D_{1,t}$ is 1 in the first quarter and 0 otherwise, and so on. The fourth quarter needs no variable of its own, since it serves as the reference. For long periods, such as 365 days, a few sine and cosine waves are more economical than 364 indicators. A regression also takes up effects that do not follow the calendar strictly, such as Easter or the number of Sundays in a month.

The formula has the advantage that it can be continued into the future, and this is also its danger. We remove the season from the carbon dioxide data, fit polynomials to the years before 1986, and see how they go on.

![Season-free carbon dioxide with polynomials of degree 1, 2 and 8 fitted until 1985. All follow the data there. After 1986 the line falls behind, the parabola rises too fast, and the curve of degree 8 shoots upwards](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/seasonality_and_trends_polynomials.svg)

| Degree | Typical error before 1986 | Typical error 1986 to 2001 |
|---|--:|--:|
| 1 | 1.23 ppm | 5.9 ppm |
| 2 | 0.43 ppm | 3.9 ppm |
| 8 | 0.40 ppm | 1,366 ppm |

The curve of degree 8 is the best one where it was fitted, and five years later it is absurd. The term $t^8$ was hardly noticeable within the data and dominates everything outside. A trend that fits well is a description. That it will continue is an assumption, and it needs a reason that is not in the fit.

## Differencing

Sometimes one does not want to know the trend or the season, only to be rid of them. Then subtract an earlier value:

$$
\nabla x_t=x_t-x_{t-1},\qquad\nabla_sx_t=x_t-x_{t-s} .
$$

The first is the ordinary difference, the second the *seasonal difference* with the period $s$. For a straight line $a+bt$ the ordinary difference is the constant $b$. For a parabola it is a line, and a second difference makes it constant. Each difference lowers the degree of a polynomial by one.

A season that repeats exactly has $S_t=S_{t-s}$ and disappears in the seasonal difference. For the ice cream parlour with $s=4$ it is

```text
5  9  14  6  8  11  13  7
```

Each number says how much more was sold than in the same quarter of the year before. The largest still belong to the summers, because the season is multiplicative. The *ratios* to the year before are 1.23, 1.24, 1.27, 1.25, 1.30, 1.23, 1.20 and 1.23, without a visible season. This is the familiar "23% more than last year", the simplest seasonal adjustment of all. It costs a whole year of data at the beginning.

The trend does not vanish in a seasonal difference. A line with the slope $b$ leaves $sb$, the growth of one year. If this growth wanders itself, take both differences:

$$
\nabla\nabla_{12}x_t=x_t-x_{t-1}-x_{t-12}+x_{t-13} .
$$

![Carbon dioxide and three kinds of differences. Subtracting the month before leaves the season, subtracting the same month of last year leaves a level around 1.3 that wanders, and doing both leaves irregular values around zero](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/seasonality_and_trends_differences.svg)

For the carbon dioxide the difference to the month before still contains the full season. The difference to the year before fluctuates around 1.29 ppm, the average yearly rise. After both, only irregular values around zero with a standard deviation of 0.41 ppm are left.

Nothing is free here either. If the remainder was independent noise $w_t$, both differences together contain four noise terms, $w_t-w_{t-1}-w_{t-12}+w_{t-13}$, with the variance $4\sigma_w^2$. Values that are one month or 12 months apart share noise with opposite signs, and the products give the autocorrelation $-2/4=-0.5$ at both distances. The data show −0.30 and −0.41. Negative values there are the traces of the differencing, not a property of the air. The [ARIMA models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md) contain terms that account for exactly this.

When should one subtract an estimated trend, and when take differences? It depends on whether the series returns to its trend after a shock or stays where the shock has put it. The note on [stationarity](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md) shows what goes wrong if one chooses the wrong cure, and how to test for it. The course lesson on [differencing and growth rates](https://github.com/djeada/Statistics-Notes/blob/main/course/09-differencing-and-growth-rates/theory.md) treats percentages and logarithms.

## What a decomposition cannot do

The three parts always add up to the data, however bad the method is. That the sum is right proves nothing. A slow cycle can be put into the trend or into the remainder, depending on the length of the window, and the data do not object. So a decomposition is a description with a point of view, and one should say which method and which window produced it.

The remainder is not automatically noise. For the carbon dioxide its neighbouring values have a correlation of 0.39, so there is still something to be modelled. Look at its [autocorrelations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) before you treat it as chance.

And a decomposition is not a forecast. It says nothing about how trend and season will go on, and the values at the end of the trend will still change when new data arrive. If one tests a forecasting method on past data, the decomposition has to be calculated anew from the data that were known at each moment. Otherwise the trend of a month already contains the months after it. Methods that carry trend and season forward, such as exponential smoothing, are described in the note on [forecasting](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecasting.md).

Finally, some series have several seasons. The demand for electricity has a daily, a weekly and a yearly one. They can be removed one after the other, from the shortest to the longest.

## Questions

**1.** In year 4 the first quarter brings 41 thousand euro. Is that a good quarter? Use the multiplicative factors and the values of the year before.

<details>
<summary>Answer</summary>

Without the season it is $41/0.703\approx58$ thousand euro. The adjusted value of the quarter before was 56.3, so the growth goes on, by about the usual step. Compared with the first quarter of year 3 it is $41/35=1.17$, or 17% more. This is less than the 20% to 30% of the years before. Both statements are right. The sales are still growing by similar amounts, but in percent the growth has become slower.

</details>

**2.** A shop has a strong weekly pattern. Somebody smooths the daily sales with a 10-day average and finds a wave in the result. Where does it come from?

<details>
<summary>Answer</summary>

Ten days contain one full week and three extra days. If the three are a weekend with its peak, the average is high, and a few days later it is low. The window lets a part of the weekly pattern through, with the period of a week. Averages over 7 or 14 days do not have this problem.

</details>

**3.** A report gives the seasonal effects −10, 8, 24 and −10 thousand euro for the four quarters. What is wrong with them, and how can they be repaired without changing the fitted sales?

<details>
<summary>Answer</summary>

They add up to 12 and not to 0. On average the "season" lifts every quarter by 3 thousand euro, although the level is the business of the trend. Subtract 3 from each effect, which gives −13, 5, 21 and −13, and add 3 to the trend. All sums stay the same. This is also the reason why the rule is needed: any constant could be moved from one part to the other, and the data would not object. For factors the rule is that their mean is 1.

</details>

**4.** The filter which the actuary John Spencer published in 1904 averages 15 values with the weights $-3,-6,-5,3,21,46,67,74,67,46,21,3,-5,-6,-3$, divided by 320. Why would anyone use negative weights?

<details>
<summary>Answer</summary>

A plain average of 15 values cuts off every peak, because the neighbours of a peak are all lower. The negative weights at the edge correct for this. With these weights a parabola, and even a curve of the third degree, passes through the filter unchanged, which one can check by putting in $t^2$ and $t^3$. The price is less smoothing. The variance of independent noise is reduced to 19% instead of $1/15$, about 7%.

</details>

**5.** The noise-free series $x_t=5+2t+S_t$ has a season of period 4. What remains after the seasonal difference, and what after the ordinary difference as well? What does this say about the remainder of 0 that one gets?

<details>
<summary>Answer</summary>

The seasonal difference gives $2t-2(t-4)=8$, the growth of one year. A further ordinary difference gives 0. It was not necessary, since a constant is already free of trend and season. With real, noisy data the second step would only have doubled the variance of the noise. One takes as few differences as possible.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/arima_and_seasonality.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/seasonality_and_trends.ipynb).

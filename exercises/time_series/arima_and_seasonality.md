# ARIMA and Seasonality: Exercises

These problems belong to three notes:

- [Backward Shift Operator](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/backward_shift_operator.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/backward_shift_operator.ipynb))
- [Seasonality and Trends](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/seasonality_and_trends.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/seasonality_and_trends.ipynb))
- [ARIMA and Seasonal ARIMA Models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/arima_models.ipynb))

## 1. Inflation falls and prices rise

The price index of a country was 100 in January and 104 in February of last year. This year it is 106 in January and 107 in February. "Inflation has more than halved, life is getting cheaper", says a minister. Calculate the yearly rates for both months. Write the change of the yearly difference with the operator $B$, and show where it comes from.

<details>
<summary>Solution</summary>

The yearly rates are $106/100-1=0.060$ and $107/104-1=0.029$, that is 6.0% and 2.9%. So the rate has indeed halved. But from January to February prices went *up*, from 106 to 107.

The yearly difference is $(1-B^{12})x_t$, and its change from one month to the next is

```math
(1-B)(1-B^{12})x_t=(107-106)-(104-100)=1-4=-3 .
```

The change of a yearly rate has two sources, this month and the same month a year ago. Here the second did the work. The jump of last February has moved into the base of the comparison. The rate says how much prices rose in twelve months, and it can fall for a reason that is a year old.

</details>

## 2. Easter moves

A chocolate shop sold 100 boxes in March and 130 in April of last year, when Easter was in April. This year Easter was in March, and it sold 128 and 104. The report says: "March +28%, April −20%, the business has collapsed." What do you say? What would a seasonal ARIMA model with $s=12$ make of it?

<details>
<summary>Solution</summary>

Both months together brought 230 boxes last year and 232 this year, a plus of 0.9%. Nothing has happened, except that about 25 boxes have moved with the feast from one month to the other.

A season in the sense of these models has a fixed period, and Easter has none. The model expects a strong April and a weak March. It sees one large positive surprise, one large negative one, and carries a part of both into the next year. The remedy is a regressor that says how many days before Easter fall into each month. Any model that compares equal months needs it, and so does a reader of reports.

</details>

## 3. One strike, five years

A factory reports its output for five years by quarters. In the second quarter of year 3 a strike cost 40 units. Apart from that everything is regular. The series is decomposed with the centred average over a year and an added season, averaged over the four available values of each quarter. How far does the strike distort the trend and the four seasonal effects?

<details>
<summary>Solution</summary>

All steps are sums, so it is enough to follow the $-40$ alone. The weights of the average are $\frac18,\frac14,\frac14,\frac14,\frac18$. So the trend is wrong by $-5,-10,-10,-10,-5$ in the five quarters around the strike.

Subtract the trend. The strike quarter keeps $-40+10=-30$, its two neighbours get $+10$, and the quarters two steps away $+5$. Each season is averaged over four years:

```math
\text{Q2: }\frac{-30}4=-7.5,\qquad\text{Q1 and Q3: }\frac{10}4=2.5,\qquad\text{Q4: }\frac{5+5}4=2.5 .
```

They add up to zero, as they should. The second quarter now looks weaker by 7.5 units in *every* year, and the adjusted values of all normal second quarters are 7.5 too high. A single event has been taken for a habit. With the median over the years in place of the mean, the second quarter would keep its true effect.

</details>

## 4. Removing a season without a difference

A quarterly series consists of a level, a season that repeats exactly and adds up to zero over the year, and white noise with the variance $\sigma_w^2$. Compare the operators $\frac14(1+B+B^2+B^3)$ and $1-B^4$. What does each do to the level, to the season and to the noise? What is the relation between them?

<details>
<summary>Solution</summary>

The first takes the mean of the last four quarters. The level stays, the season is gone, because each quarter occurs once and the effects add up to zero, and the noise has the variance $\sigma_w^2/4$.

The second subtracts the value of the year before. The season is gone, and so is the level. The noise has the variance $2\sigma_w^2$, eight times as much. They are related by

```math
1-B^4=(1-B)(1+B+B^2+B^3) .
```

The seasonal difference is four times the *change* of the yearly mean. That is why it removes a trend as well, and why it is so noisy. To see how the business is doing, take the mean. If the level wanders and a stationary series is needed for a model, take the difference.

</details>

## 5. Reading the traces

Four monthly series with 144 values were differenced. Suggest a model for each *original* series. All autocorrelations that are not mentioned lie inside the band.

| Series | Difference taken | Autocorrelations after it |
|---|---|---|
| A | $1-B$ | $-0.49$ at lag 1. The standard deviation rose from 2.0 to 2.8 |
| B | $1-B$ | 0.62, 0.40, 0.23 at lags 1 to 3 |
| C | $1-B^{12}$ | $-0.42$ at lag 12 |
| D | $(1-B)(1-B^{12})$ | $-0.40$ at lags 1 and 12, 0.16 at lags 11 and 13 |

<details>
<summary>Solution</summary>

A was white noise around a constant. Differencing has doubled the variance ($2.8^2/2.0^2\approx2$) and produced the $-0.5$. Take the difference back.

B falls geometrically by the factor 0.6, so the changes are an AR(1): ARIMA(1,1,0) with $\phi\approx0.6$.

C has a single trace at the season. The model is $(0,0,0)(0,1,1)_{12}$. From $\Theta/(1+\Theta^2)=-0.42$ follows $\Theta=-0.54$. (The other solution, $-1.84$, is not invertible.)

D has the pattern of $(0,1,1)(0,1,1)_{12}$, since $0.16=(-0.40)^2$. From $\theta/(1+\theta^2)=-0.40$ we get $\theta=\Theta=-0.5$.

With 144 values the band is $\pm0.16$, so the bars of D at 11 and 13 are borderline. One looks for them only because the model predicts them there.

</details>

## 6. Three futures from one past

The mean of a series is 100, its last value 130, and the last change was $+4$. Three models are possible: white noise around the mean ($d=0$), a random walk ($d=1$), and random changes of the change ($d=2$). Each has the noise standard deviation 3. Forecast 25 steps ahead with 95% intervals.

<details>
<summary>Solution</summary>

For $d=0$ the forecast is 100 with the standard error 3, so $100\pm5.9$.

For $d=1$ it is 130 with $3\sqrt{25}=15$, so $130\pm29$.

For $d=2$ the last change goes on: $130+25\cdot4=230$. A surprise changes the slope and counts 1, 2, 3, … after as many steps. The sum of the squares is $1^2+2^2+\cdots+25^2=5525$, so the standard error is $3\sqrt{5525}=223$, and the interval is $230\pm437$.

All three make the same typical error one step ahead. For the 25th step they disagree completely, about the center and even more about the width. Choosing $d$ is a claim about the distant future that the last few values cannot support. The interval of $d=2$ at least admits that nothing is known.

</details>

## 7. What a surprise means

Two shops use the model $(0,1,1)(0,1,1)_{12}$ for their monthly sales. Shop A has $\theta=-0.9$ and $\Theta=-0.2$, shop B has $\theta=-0.2$ and $\Theta=-0.9$. This January both sold 100 pieces more than forecast. By how much do their forecasts rise for this February, next January and next February?

<details>
<summary>Solution</summary>

Divide each side by its differences. The factor $\frac{1+\theta B}{1-B}$ gives the weights 1, then $1+\theta$ forever. The factor $\frac{1+\Theta B^{12}}{1-B^{12}}$ gives 1, then $1+\Theta$ every twelve months. In the product the weight after one month is $1+\theta$, after twelve months $(1+\theta)+(1+\Theta)$, and after thirteen $(1+\theta)+(1+\theta)(1+\Theta)$.

| | This February | Next January | Next February |
|---|--:|--:|--:|
| Shop A | 10 | 90 | 18 |
| Shop B | 80 | 90 | 88 |

Both expect 90 more for next January, for different reasons. A believes that January has changed, B that the business has grown. So $1+\theta$ says how fast the level learns and $1+\Theta$ how fast the season learns.

</details>

## 8. Last December, or all Decembers?

You want to forecast this December and have ten past ones. Rule L takes last December, rule M the mean of all ten. Suppose first that December has a fixed value plus independent noise of variance $\sigma^2$. Then suppose that it moves from year to year like a random walk with steps of variance $\tau^2$. Compare the error variances. Which mistake is more expensive?

<details>
<summary>Solution</summary>

Fixed December: the error of L contains two noises, $2\sigma^2$. The error of M is $\sigma^2(1+\frac1{10})=1.1\sigma^2$. In the typical error, L is worse by the factor $\sqrt{2/1.1}=1.35$.

Wandering December: L misses only the newest step, $\tau^2$. The error of M contains the newest step fully, the one before with the weight $\frac9{10}$, since nine of the ten values lack it, and so on:

```math
\tau^2\thinspace\frac{10^2+9^2+\cdots+1^2}{10^2}=3.85\thinspace\tau^2,
```

a typical error 1.96 times as large as that of L.

With ten years, trusting an old season is thus the more expensive mistake, and it becomes worse with every further year, while the loss of L can never exceed $\sqrt2$. The seasonal MA coefficient chooses between the two: $\Theta=0$ is rule L, and $\Theta$ near $-1$ is rule M.

</details>

## 9. How far does a slope carry?

A yearly series rose from 200 to 278 in 39 steps. It is modelled as a random walk with drift, and the steps have the standard deviation 6. Estimate the drift and its standard error. Forecast ten years ahead, with and without the uncertainty of the drift. From which horizon on does this uncertainty dominate?

<details>
<summary>Solution</summary>

The drift is $78/39=2$ per year with the estimated standard error $6/\sqrt{39}=0.96$. The forecast is $278+20=298$.

The coming steps have the variance $10\cdot36=360$, a standard error of 19.0. The error of the drift is multiplied by ten and adds $(10\cdot0.96)^2=92$. Together that is $\sqrt{452}=21.3$. After ten years the slope matters little.

In general the two parts are $h\sigma_w^2$ and $h^2\sigma_w^2/n$. They are equal at $h=n$, here after 39 years. Beyond that the forecast depends mainly on a slope that we do not know well enough. A plain rule follows: do not look further ahead than you can look back. Most programs do not add the second part, and their intervals are too narrow for long horizons.

</details>

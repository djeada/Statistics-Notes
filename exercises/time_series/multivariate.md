# Multivariate Time Series: Exercises

These problems belong to the note [Multivariate Time Series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/multivariate_time_series.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/multivariate_time_series.ipynb).

## 1. Two shops in one street

The daily sales of two neighbouring shops follow

$$
x_t=8+0.5x_{t-1}+0.2z_{t-1}+w_{1,t},\qquad z_t=12+0.3x_{t-1}+0.4z_{t-1}+w_{2,t} .
$$

At which values does the system rest, and is it stable? Today the first shop had an excellent day with 40, the second a normal one with 35. Forecast two days.

<details>
<summary>Solution</summary>

At rest $0.5x-0.2z=8$ and $-0.3x+0.6z=12$. The solution is $x=30$ and $z=35$. The eigenvalues solve $\lambda^2-0.9\lambda+0.14=0$ and are 0.7 and 0.2, so the system is stable.

Tomorrow $8+20+7=35$ and $12+12+14=38$. The day after $8+17.5+7.6=33.1$ and $12+10.5+15.2=37.7$.

The first shop falls back towards 30. The second rises above its normal value although nothing has happened there. Customers who came to the first shop yesterday seem to come back to the street. An AR(1) for the second shop alone, which has just had its usual day, would forecast 35.

</details>

## 2. Useless tomorrow, useful the day after

Snow melts in the mountains ($x$), fills a lake ($z$), and the lake feeds a mill stream ($y$). In deviations from the mean, $x_t=w_{1,t}$, $z_t=0.5z_{t-1}+0.8x_{t-1}+w_{2,t}$ and $y_t=0.6y_{t-1}+0.5z_{t-1}+w_{3,t}$. Does $x$ Granger-cause $y$ in this system? Does it help to forecast $y$ two days ahead? What changes if nobody measures the lake?

<details>
<summary>Solution</summary>

In the equation for $y$ the snow does not appear. With the stream and the lake of today in hand, today's snow adds nothing to the forecast for tomorrow. The usual test of the coefficients finds nothing.

For the day after tomorrow put the equation of the lake into that of the stream:

```math
\hat y_{t+2}=0.6\thinspace\hat y_{t+1}+0.5\thinspace(0.5z_t+0.8x_t) .
```

Today's snow enters with the weight $0.5\cdot0.8=0.4$, the entry of $A^2$ for this pair. The way through the lake takes two days.

Without the lake in the system the snow of the day before yesterday predicts the stream directly, and with two lags the test finds it. "Does $x$ help to predict $y$?" has no answer until one says how far ahead and what else is known.

</details>

## 3. Foxes and hares

In deviations from their normal numbers, hares $x$ and foxes $y$ follow $x_t=0.8x_{t-1}-0.4y_{t-1}$ and $y_t=0.4x_{t-1}+0.8y_{t-1}$, apart from shocks. Start with $x=10$ and $y=0$ and calculate four steps. What would each animal do without the other? Find the period and the damping.

<details>
<summary>Solution</summary>

The pairs are $(10,0)$, $(8,4)$, $(4.8,6.4)$, $(1.28,7.04)$, $(-1.79,6.14)$. Many hares feed many foxes, the foxes reduce the hares, and the foxes have their maximum three steps after the hares.

Alone each would return to normal by the factor 0.8 per step, without any swing. The wave comes from the coupling, because the two influences have opposite signs. The eigenvalues are

```math
\lambda=0.8\pm0.4\thinspace i,\qquad|\lambda|=\sqrt{0.64+0.16}=0.894 .
```

The angle has the tangent $0.4/0.8$, so it is 26.6 degrees. One round takes $360/26.6=13.6$ steps, and each step shrinks the wave by 11%. In a univariate AR(1) this is impossible. Whoever records only the hares sees a series that needs two lags. The second lag stands for the foxes that nobody has counted.

</details>

## 4. Who leads?

A share is traded at two exchanges. The large one ignores the small one. The small one closes a quarter of the gap each day:

$$
\Delta p_{A,t}=w_{A,t},\qquad\Delta p_{B,t}=0.25\thinspace(p_{A,t-1}-p_{B,t-1})+w_{B,t} .
$$

Both prices are 100. What happens in the long run if the price at A jumps by 8, and what if the price at B does? How long does it take until half of a gap is closed? Compare with the two wheat towns of the note.

<details>
<summary>Solution</summary>

If A jumps to 108, A stays there and B follows: 102, 103.5 and so on, up to 108. If B jumps to 108, B comes back to 100. The gap shrinks by the factor 0.75 per day, and half of it is closed after $\ln0.5/\ln0.75=2.4$ days.

So only surprises at A are lasting. The common random walk *is* the price at A, and B is this price plus a temporary error. A sudden move at B says nothing about the value of the share.

In the wheat example the towns reacted with 0.2 and 0.1. There a jump of 9 in town A leaves 3 for good and a jump in B leaves 6, because the walk is $(p_A+2p_B)/3$. The one that reacts less has more to say. The reactions $\alpha$ thus answer a question that the correlation of the prices cannot answer.

</details>

## 5. How many walks are there?

Three series are given, and each of them needs one difference to become stationary. How large is the rank of $\Pi$, and how many independent random walks stand behind the three series? (a) The price of wheat in three towns that trade with each other. (b) The logarithms of the exchange rates euro in dollars, dollar in yen, and euro in yen. (c) The logarithms of three shares that have nothing to do with each other.

<details>
<summary>Solution</summary>

(a) The gaps $p_A-p_B$ and $p_B-p_C$ are stationary. The third gap is their sum and brings nothing new. The rank is 2, and one walk remains, the world market.

(b) One euro in yen is one euro in dollars times one dollar in yen, so the logarithms satisfy $c=a+b$, up to tiny deviations. That is one tie. The rank is 1, and two walks remain.

(c) No tie, rank 0, three walks.

Rank and number of walks always add up to the number of series. Each tie saves one walk. In (b) the tie is an identity of the market and holds within seconds. If it is put into a VAR with daily data, the third residual is practically the sum of the other two, and the estimation breaks down. Leave one of the three out.

</details>

## 6. Who gets the credit?

In a VAR the surprises of $x$ and $y$ have the variance 1 each and the correlation 0.5. How much of the error variance of the one-step forecast of $y$ is "explained by $x$", if $x$ comes first in the ordering, and how much if $y$ comes first? What do you write in the report?

<details>
<summary>Solution</summary>

With $x$ first, the part of the surprise in $y$ that goes along with $x$ is credited to $x$. That is $0.5w_x$ with the variance 0.25, so 25%. The remaining 75% belong to $y$. With $y$ first the surprise of $y$ is entirely its own, and $x$ explains 0%. Now it is $x$ that has 25% explained by $y$.

The data are the same, and so are the coefficients and the forecasts. Only the decision who is named first has changed. The common part of the two surprises belongs to both, and the VAR cannot divide it.

The report should give both numbers, 0% and 25%, or a reason from outside for one order. A good reason is a delay, for example that $y$ is decided in the morning and $x$ is known only in the evening. If the correlation of the surprises is near zero, the order does not matter, so look at it first.

</details>

## 7. Ten shares, forty-five pairs

A trader tests all pairs of ten shares for cointegration at the 5% level and finds three pairs. He buys the cheap and sells the dear one of each pair whenever they are far apart. How many pairs would he find if no share were tied to any other? What should he do before he risks money?

<details>
<summary>Solution</summary>

There are $\binom{10}2=45$ pairs, and by chance $45\cdot0.05=2.25$ of them are found on average. Three are no evidence of anything. (The tests share the same series, so their number varies even more than with independent tests.)

The pairs found have another flaw. They were chosen because their gap has always closed in the past, so the past profit of the strategy is guaranteed by the choice.

He can demand a reason, such as two classes of shares of the same company. He can use a stricter level, $0.05/45=0.001$ per pair. And he can choose with the first years and trade on paper in the later ones. If the ties are accidental, the gaps will open there and not close.

</details>

## 8. A walk that can be predicted

The monthly series $y_t$ is a random walk, so its changes cannot be predicted. A second series $x_t$ contains the values of $y$ at the end of each quarter, and the months between are filled in on a straight line. An analyst finds that $\Delta x_{t-1}$ predicts $\Delta y_t$ and that $x$ Granger-causes $y$. How large is the share of the variance that it "explains"?

<details>
<summary>Solution</summary>

Let the steps of a quarter be $w_1,w_2,w_3$ with variance 1. On the straight line $x$ rises by $(w_1+w_2+w_3)/3$ in each month of the quarter. This has the variance $\frac13$.

For the second and the third month of the quarter $\Delta x_{t-1}$ belongs to the same quarter and contains a third of the step that is still to come. The covariance with $\Delta y_t$ is $\frac13$. For the first month of a quarter it is 0. On average the covariance is $\frac29$, and the share explained is

```math
\frac{(2/9)^2}{1/3}=\frac4{27}=0.15 .
```

With 120 months this is highly significant and quite worthless. The filled values of January and February were calculated with the value of March. Filling gaps with a line, revised figures and centred averages all carry the future into the past. Before you believe that one series leads another, ask how each number was made, and when.

</details>

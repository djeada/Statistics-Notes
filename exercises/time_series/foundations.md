# Foundations of Time Series: Exercises

These problems belong to six notes:

- [Sequences and Series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/series.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/series.ipynb))
- [Difference Equations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/difference_equations.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/difference_equations.ipynb))
- [Time Series Analysis](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/time_series.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/time_series.ipynb))
- [Statistical Moments and Time Series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/statistical_moments_and_time_series.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/statistical_moments_and_time_series.ipynb))
- [Stochastic Processes and White Noise](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stochastic_processes_and_white_noise.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/stochastic_processes_and_white_noise.ipynb))
- [Random Walk](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/random_walk.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/random_walk.ipynb))

## 1. The bouncing ball

A ball falls from a height of 1 m. After each bounce it reaches 64% of the height before. How far does it travel until it lies still? It bounces infinitely often. Does that take infinitely long? (Falling from the height $h$ takes $\sqrt{2h/g}$ with $g=9.81$ m/s², and rising takes as long as falling.)

<details>
<summary>Solution</summary>

After the first fall every height is travelled twice, up and down:

```math
1+2\thinspace(0.64+0.64^2+\cdots)=1+2\cdot\frac{0.64}{1-0.64}=4.56\text{ m}.
```

The first fall takes $\sqrt{2/9.81}=0.452$ s. The time grows with the root of the height, so its ratio is $\sqrt{0.64}=0.8$, and the total is $0.452\thinspace(1+2\cdot0.8/0.2)=9\cdot0.452=4.06$ s. Infinitely many bounces fit into four seconds, because they get shorter fast enough.

One ball, two ratios. In the note on series the same pair appears as the sum of the weights and the sum of their squares.

</details>

## 2. A loan that wants to grow

Somebody borrows 200,000 euro at 0.3% interest per month and pays back 1,000 euro at the end of each month. Write the debt $x_t$ as a difference equation and find its level $x^\star$. The factor is larger than 1. Is that bad news? After how many months is the debt gone, and how many does an extra 100 euro per month save?

<details>
<summary>Solution</summary>

From $x_t=1.003x_{t-1}-1000$ we get $x^\star=1000/0.003=333{,}333$ euro. There the payment covers exactly the interest. The solution is

```math
x_t=333{,}333-133{,}333\cdot1.003^t .
```

The distance from the level grows, and this is good. The debt starts *below* the level and is driven away from it, down to zero. Whoever starts above it never finishes.

The debt is gone when $1.003^t=333{,}333/133{,}333=2.5$, so $t=\ln2.5/\ln1.003=305.9$, that is 306 months. With 1,100 euro the level is 366,667, the quotient 2.2, and $t=263.2$. Ten percent more per month saves 42 of the 306 payments.

</details>

## 3. February was bad, or was it?

A bakery that is open every day sold 2,800 loaves in February (28 days) and 3,007 in March. "Sales went up by 7.4%." On 24 March the file says 0 and on 25 March the cell is empty. What would you ask, and what would you say about March?

<details>
<summary>Solution</summary>

A monthly total also counts the days. Per day it is $2800/28=100$ loaves in February and $3007/31=97$ in March. Sales *fell* by 3%.

A zero can mean that the shop was closed or that nothing was entered, and the empty cell may be a day whose sales are missing in the total. If both days were normal and only not recorded, March had $3007/29=103.7$ loaves per day, and sales rose after all. The answer depends on the meaning of two cells, and no method can find that out from the numbers. Somebody has to ask the bakery.

</details>

## 4. A wave that does not fade

Take any two numbers and continue with the rule $x_t=x_{t-1}-x_{t-2}$. What do you notice? Prove it without roots, then explain it with them. Now a random push with the variance $\sigma_w^2$ is added at each step, starting from rest. What is the variance after 60 steps?

<details>
<summary>Solution</summary>

From 2 and 5 we get 2, 5, 3, −2, −5, −3, 2, 5 and so on. Everything returns after six steps. Put the rule into itself:

```math
x_t=x_{t-1}-x_{t-2}=(x_{t-2}-x_{t-3})-x_{t-2}=-x_{t-3} .
```

After three steps the sign is reversed, after six it is restored. The roots of $r^2-r+1=0$ are $\frac12\pm\frac{\sqrt3}2i$. Their distance from zero is exactly 1, so nothing fades, and their angle is 60 degrees, a sixth of a circle.

A push of 1 echoes as 1, 1, 0, −1, −1, 0, forever. The squares add up to 4 in six steps, so after 60 steps the variance is $10\cdot4\thinspace\sigma_w^2=40\sigma_w^2$ and still growing, as in a random walk. A root *on* the circle is enough to destroy stationarity, whatever its angle.

</details>

## 5. Eight silent hours

A thermometer in a lake shows 20.0 °C at 8:00 and 23.0 °C at 16:00. In between it was broken. Suppose the temperature is a random walk with hourly steps of standard deviation 0.5 °C. What is the best guess for 12:00, and how uncertain is it? And for 10:00? Somebody fills the gap with a straight line and later estimates the size of the hourly steps from the file. What happens?

<details>
<summary>Solution</summary>

From the morning alone, noon is 20 with the variance $4\cdot0.25=1$. From the afternoon alone, looking backwards, it is 23, also with the variance 1. The two errors come from different steps, so they are independent. The mean, 21.5, has the variance $\frac12$ and the standard deviation 0.71 °C, against 1 °C for a forecast from the morning.

At 10:00 the two sources have the variances 0.5 and 1.5. With weights in inverse proportion, $\frac34$ and $\frac14$, the guess is $\frac34\cdot20+\frac14\cdot23=20.75$, with the variance $1/(1/0.5+1/1.5)=0.375$ and the standard deviation 0.61. So the best guesses lie on the straight line.

But the true temperature does not run along that line. The filled gap contains eight equal steps of 0.375 °C without any scatter, and makes the lake look calmer than it is.

</details>

## 6. Noise that is known in advance

Let $z_t$ be independent standard normal numbers. On odd days $w_t=z_t$. On even days $w_t=(w_{t-1}^2-1)/\sqrt2$. Show that this is white noise. How large is the mean squared error of the best forecast? How could one have noticed?

<details>
<summary>Solution</summary>

On even days the mean is $(1-1)/\sqrt2=0$ and the variance $E[(z^2-1)^2]/2=(3-2+1)/2=1$, because $E[z^4]=3$. An odd day and the even day after it have the covariance $E[z^3-z]/\sqrt2=0$. All other pairs are independent. So the mean is 0, the variance 1, and nothing is correlated.

And yet every even day is known exactly the evening before. The error is 0 on even and 1 on odd days, on average 0.5. The best *linear* forecast is always 0 and has the error 1.

The autocorrelations show nothing. A plot of each value against the one before shows a parabola in half of the points. A histogram helps too: no even day is ever below $-1/\sqrt2=-0.71$.

</details>

## 7. How often should one take a sample?

The nitrate in a river varies around its mean with the standard deviation 2 mg/l. Values of neighbouring days have the correlation 0.6, and it falls geometrically. The mean is to be known with a standard error of 0.25 mg/l. How many daily samples are needed? How many if one samples every third day? What would you recommend if a sample costs 80 euro?

<details>
<summary>Solution</summary>

Independent samples: $n=(2/0.25)^2=64$. For daily samples the bracket is $(1+0.6)/(1-0.6)=4$, so 256 samples in 256 days are needed.

Every third day the correlation of neighbouring samples is $0.6^3=0.216$ and the bracket $1.216/0.784=1.55$. That makes $64\cdot1.55=99.3$, so 100 samples in 298 days.

The first plan costs 20,480 euro, the second 8,000 euro and six weeks more. Samples that are close together partly repeat each other, and it is cheaper to wait. If the nitrate has a season, neither plan gives the mean of a year before twelve months are over.

</details>

## 8. The urn that remembers

An urn contains one red and one blue ball. One ball is drawn and put back together with *another one of the same colour*, and so on. Let $x_t$ be 1 if draw $t$ is red and 0 otherwise. Find the probability of red in the second draw, the correlation of the first two draws, and explain why a record of a million draws does not reveal the mean $\frac12$.

<details>
<summary>Solution</summary>

After a red ball the chance for red is $\frac23$, after a blue one $\frac13$. So for the second draw it is $\frac12\cdot\frac23+\frac12\cdot\frac13=\frac12$ again. By symmetry it is $\frac12$ in every draw.

The covariance is $\frac12\cdot\frac23-\frac14=\frac1{12}$ and the variance $\frac14$, so the correlation is $\frac13$. The same holds for *any* two draws, however far apart they are. So

```math
\mathrm{Var}(\bar x)=\frac1{n^2}\left(\frac n4+\frac{n(n-1)}{12}\right)=\frac1{12}+\frac1{6n} .
```

It does not go to zero. In every history the share of red settles down, but each time at a different value: after $n$ draws all numbers of red balls from 0 to $n$ are equally likely. The first few draws decide, and one urn alone does not tell that it could have gone otherwise. The process is stationary and not ergodic.

</details>

## 9. "In the long run shares are safe"

The logarithm of a share price is a random walk with drift. Per year the drift is 5% and the standard deviation 20% (made-up but realistic). Calculate the probability of a loss after 1, 4, 16 and 25 years. An adviser concludes that the risk disappears if one waits long enough. Compare the worst 5% of the cases after 1 and after 16 years.

<details>
<summary>Solution</summary>

After $t$ years the logarithm has gained $0.05t$ on average, with the standard deviation $0.2\sqrt t$. The probability of a loss is $\Phi(-0.05t/(0.2\sqrt t))=\Phi(-0.25\sqrt t)$, that is 40%, 31%, 16% and 11%. It really falls.

The limit for the worst 5% is $0.05t-1.645\cdot0.2\sqrt t$. After one year this is $-0.279$, a factor $e^{-0.279}=0.76$, a loss of 24%. After 16 years it is $0.8-1.316=-0.516$, a loss of 40%. Losses become rarer, and those that happen become larger. The drift grows like $t$ and wins in the end, but "the end" is far away.

</details>

## 10. How much autocorrelation does a step make?

In the note on time series the flow of the Nile has the autocorrelation 0.50. The mean was 1098 in the first 28 years and 850 in the other 72, and within the two periods the variance is about 15,975. Suppose the years are independent apart from this step. Which autocorrelation does the step alone produce? How would it look at a distance of five years?

<details>
<summary>Solution</summary>

Let the shares of the periods be $p=0.28$ and $1-p=0.72$ and the step $\Delta=248$. A random year has the variance $p(1-p)\Delta^2$ from its level, $0.28\cdot0.72\cdot248^2=12{,}399$, plus 15,975 within the period. Two neighbours are nearly always in the same period. They share the level and nothing else, so their covariance is also about 12,399, and

```math
\rho(1)\approx\frac{12{,}399}{12{,}399+15{,}975}=0.44 .
```

That is most of the 0.50. Nothing in this argument depends on the distance being one year. After five years the two are still mostly in the same period, and the autocorrelation should be nearly as high. If instead each year influenced only the next one, one would expect $0.5^5=0.03$. The data have 0.23. Autocorrelations that start at a middle height and then hardly fall are a typical sign of a level that has moved.

</details>

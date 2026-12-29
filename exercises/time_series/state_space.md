# State-Space Models and the Kalman Filter: Exercises

These problems belong to the note [State-Space Models and the Kalman Filter](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/state_space_models.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/state_space_models.ipynb).

## 1. A ship in the fog

At noon a ship knows that it is at kilometre 50 of its course, with a standard deviation of 0.5 km. It sails 20 km per hour. Currents add an independent error with a standard deviation of 1 km in each hour. At 15:00 a lighthouse appears, and a bearing puts the ship at kilometre 107, with a standard deviation of 2 km. Where is the ship, and how sure is that? How much better did the bearing make it?

<details>
<summary>Solution</summary>

By the speed alone the ship is at $50+3\cdot20=110$ km. The variance has grown from 0.25 to $0.25+3\cdot1=3.25$. There were three predictions without an update.

The bearing has the variance 4, so its weight is $K=3.25/(3.25+4)=0.448$, and

```math
110+0.448\cdot(107-110)=108.7,\qquad(1-0.448)\cdot3.25=1.79 .
```

The ship is at kilometre 108.7 with a standard deviation of 1.34 km, against 1.80 km before.

The bearing is less accurate than the calculated position and still improves it by a quarter. The known speed moves the state but adds nothing to the uncertainty. It enters the prediction and not the variance.

</details>

## 2. The boastful and the timid

Three filters predicted the same series, and by chance they made the same errors: 1, −2, 3 and −1. They differ in the variance $F$ that they announced for their errors, always 1, always 4 and always 25. Rank them by the likelihood, that is, by the sum of $\ln F+e^2/F$. Which $F$ would have been best?

<details>
<summary>Solution</summary>

The squares add up to $1+4+9+1=15$. The sums are

| Announced variance | $4\ln F$ | $15/F$ | Sum |
|---|--:|--:|--:|
| 1 | 0 | 15 | 15.0 |
| 4 | 5.5 | 3.75 | 9.3 |
| 25 | 12.9 | 0.6 | 13.5 |

The smallest sum wins, the second filter. The first boasts with an accuracy that it does not have and is punished by the squares. The third is on the safe side and is punished by the logarithm.

For $n$ errors the derivative of $n\ln F+\sum e^2/F$ is zero at $F=\sum e^2/n$, here 3.75. So the likelihood rewards those who announce exactly the errors that they make. This is how $Q$ and $R$ can be found although the level itself is never observed.

</details>

## 3. Two numbers are enough

The yearly changes of a series, $y_t-y_{t-1}$, have the variance 3.0 and the covariance $-1.2$ between neighbours. Assume a local level model. Find $Q$, $R$ and the weight $K$ of a new observation in the long run. What would you conclude from a covariance of $+0.5$?

<details>
<summary>Solution</summary>

The change is $w_t+v_t-v_{t-1}$. Its variance is $Q+2R$. Neighbouring changes share $v_{t-1}$ with opposite signs, so their covariance is $-R$. Hence $R=1.2$ and $Q=3.0-2.4=0.6$.

In the balance

```math
P=\frac{Q+\sqrt{Q^2+4QR}}2=\frac{0.6+\sqrt{0.36+2.88}}2=\frac{0.6+1.8}2=1.2,\qquad K=\frac{1.2}{1.2+1.2}=0.5 .
```

Each new value counts half.

A positive covariance would mean $R<0$, which is impossible. In a local level model the correlation of neighbouring changes lies between $-0.5$ (no drift, $Q=0$) and 0 (no noise, $R=0$). If the changes continue in the same direction, the state needs a slope. A program that is forced to fit a local level will report $R=0$, and that is a hint to look for another model.

</details>

## 4. What does your alpha claim?

A colleague smooths all series with exponential smoothing and $\alpha=0.2$, "a good value". In the local level model $\alpha$ is the long-run weight $K$. Show that $Q/R=K^2/(1-K)$, and say what he claims about each series. Compare with $\alpha=0.8$.

<details>
<summary>Solution</summary>

In the balance an update leaves the variance $(1-K)P$, and this is also $KR$, since $PR/(P+R)=KR$. So $P=KR/(1-K)$. The drift fills the difference:

```math
Q=P-KR=KR\Bigl(\frac1{1-K}-1\Bigr)=\frac{K^2}{1-K}\thinspace R .
```

For $K=0.2$ this is $0.04/0.8=0.05$. In standard deviations the level moves by $\sqrt{0.05}=0.22$ of the noise per step. For $K=0.8$ it is $0.64/0.2=3.2$, and the level moves 1.8 times as much as the noise.

So the first claims a calm level behind noisy measurements, the second a restless level that is measured well. The same number for body weight, share prices and visitors of a museum cannot be right. And it depends on the time step: if one measures weekly instead of daily, $Q$ is seven times as large and $R$ stays, so the weight has to grow.

</details>

## 5. The filter that fell asleep

An engineer assumes that a level is constant and sets $Q=0$, with $R=1$. After 100 measurements around 50 the level jumps to 60. What does the filter say after 20 more measurements, and how sure is it? What would a filter with the constant weight 0.2 say? How does one notice the problem without knowing the truth?

<details>
<summary>Solution</summary>

With $Q=0$ the filter calculates the mean of all values. After 120 measurements that is about

```math
\frac{100\cdot50+20\cdot60}{120}=51.7,
```

and it reports a standard deviation of $1/\sqrt{120}=0.09$. It is wrong by 8.3, more than 90 of its own standard deviations. With each quiet measurement it has become more certain, and its weight has fallen to less than 1%. Now it hardly listens any more.

With the weight 0.2 the remaining error is $10\cdot0.8^{20}=0.1$.

The prediction errors show it. They should scatter around zero with a standard deviation near 1. Since the jump all of them are positive and between 8 and 10. Always look at them, and never set $Q=0$ only because the level has been calm so far. A little $Q$ keeps the filter awake.

</details>

## 6. Learning what is never measured

A tank has an unknown level and an unknown inflow per hour, the slope. At the start the errors of the two estimates are independent and have the variance 1 each. The predicted level for the next hour is 10 and the slope 1. The level is measured as 13, with $R=2$, and there is no further disturbance ($Q=0$). Find the covariance matrix of the prediction, both weights and both new estimates. How can the slope change if nobody measured it?

<details>
<summary>Solution</summary>

The new level is the old level plus the slope. Its variance is $1+1=2$. Its covariance with the slope is 1, because the slope is contained in it:

```math
P=\begin{pmatrix}2&1\\1&1\end{pmatrix},\qquad F=2+R=4,\qquad K=\begin{pmatrix}2/4\\1/4\end{pmatrix}.
```

The surprise is $13-10=3$. The level becomes $10+0.5\cdot3=11.5$ and the slope $1+0.25\cdot3=1.75$. The variance of the slope falls from 1 to $1-1^2/4=0.75$.

If the level is higher than expected, one reason may be that more flows in than was thought. The covariance says how often this is the reason. In general the filter improves every hidden quantity whose error is correlated with the error of what is measured. In the same way a navigation device finds the speed from positions only.

</details>

## 7. Many poor measurements or few good ones?

A level drifts with $Q=1$ per day. For the same money you can have a cheap gauge every day with $R=4$, or a good one every fourth day with $R=1$. Without drift both would give the same information. Compare the variance of the estimate in the long run.

<details>
<summary>Solution</summary>

Every day: $P=\frac12(1+\sqrt{1+16})=2.56$, and after the update $2.56\cdot4/6.56=1.56$. This holds on all days.

Every fourth day: the drift between two measurements is $Q=4$, so $P=\frac12(4+\sqrt{16+16})=4.83$, and after the update $4.83/5.83=0.83$. Then it grows by 1 per day, to 1.83, 2.83 and 3.83. The mean over the four days is 2.33.

The cheap gauge is better on average. The good one is better only on the day of the measurement. A level that moves makes old information worthless, however precise it was, so it pays to look often. If the drift is slow, say $Q=0.01$, both plans give a mean variance of about 0.195, and other things may decide, for instance that a cheap gauge has a constant error of its own. The filter knows nothing of that, and no number of readings removes it.

</details>

## 8. Locked out

To protect the filter from gross errors, a programmer lets it ignore every measurement that is more than three standard deviations away from the prediction. In the balance $Q=0.5$ and $R=1$, so the variance of the prediction is $P=1$. Now the level really jumps by 20. For how many steps does the filter ignore the truth? Suggest a better rule.

<details>
<summary>Solution</summary>

The prediction error has the variance $P+R=2$, so the limit is $3\sqrt2=4.2$, and 20 is ignored. If a measurement is skipped, $P$ grows by $Q=0.5$. After $k$ skipped ones the limit is

```math
3\sqrt{2+0.5k}\geq20\quad\Longrightarrow\quad k\geq\frac{(20/3)^2-2}{0.5}=84.9 .
```

For 85 steps the filter calls all measurements wrong. In the end it wakes up only because it has become so uncertain.

A gross error comes alone, a jump stays. So one may ignore a first strange value, but if the next one or two agree with it, the level has changed. Then start again there, with a large $P$. The price is that a real jump is noticed one or two steps later. Another way is to give strange values less weight instead of none.

</details>

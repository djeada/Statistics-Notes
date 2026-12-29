# Kriging: Exercises

These problems belong to the note [Kriging](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/kriging.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/kriging.ipynb).

## 1. Joining the dots

Along a line the semivariogram is $\gamma(h)=h$, with $h$ in meters. The readings are 4 at 0 m and 10 at 10 m. Solve the system of ordinary kriging for the places at 3 m and at 15 m. Which old acquaintance do you meet?

<details>
<summary>Solution</summary>

At 3 m the equations are

```math
10\lambda_2+\nu=3,\qquad10\lambda_1+\nu=7,\qquad\lambda_1+\lambda_2=1 .
```

The difference of the first two gives $\lambda_1-\lambda_2=0.4$, so $\lambda_1=0.7$, $\lambda_2=0.3$ and $\nu=0$. The prediction is $0.7\cdot4+0.3\cdot10=5.8$ and the variance $0.7\cdot3+0.3\cdot7+0=4.2$.

This is plain linear interpolation. Whoever joins two points with a ruler does ordinary kriging for a random walk. What the ruler does not provide is the variance.

At 15 m the right sides are 15 and 5. Now $\lambda_1=0$, $\lambda_2=1$ and $\nu=5$. The prediction stays at 10 and does not continue the line, and the variance is $5+5=10$. A random walk has no slope that one could follow.

</details>

## 2. One more sample

The situation is the same, but there are samples at 0, 4 and 10 m. For this semivariogram only the nearest sample on each side matters. In a gap of the width $g$, the variance at the distance $x$ from one end is $2x(g-x)/g$. You may take one more sample. Where? Compare the places 2 and 7 m by the largest and by the mean variance. Why can you decide this before you know a single reading?

<details>
<summary>Solution</summary>

In the middle of a gap the variance is $g/2$, and its mean over the gap is $g/3$. At present the largest value is 3, at 7 m. The mean over the whole line is $(4\cdot\frac43+6\cdot\frac63)/10=1.73$.

A sample at 2 m makes gaps of 2, 2 and 6. The largest variance stays 3 and the mean falls to 1.47. A sample at 7 m makes gaps of 4, 3 and 3. The largest variance falls to 2 and the mean to 1.13. So take the middle of the largest gap.

The readings do not appear in the variance, only the places and the semivariogram. That is also a limit: if the reading at 4 m turned out to be strange, you would like to dig next to it, and the formula would not tell you so.

</details>

## 3. A mean from the textbook

For simple kriging somebody takes the mean 20 from a textbook. The weights at a certain place are 0.3 and 0.2, and the readings are 24 and 18. What is the prediction? In truth the mean of this region is 22. By how much are the predictions at such places wrong on average? And where the weights add up to 0.95?

<details>
<summary>Solution</summary>

The prediction is $20+0.3\cdot4+0.2\cdot(-2)=20.8$.

The weights add up to 0.5, and the other half rests on the assumed mean. If that is too low by 2, the prediction is too low by $0.5\cdot2=1$ on average. With 0.95 it is only $0.05\cdot2=0.1$.

Next to the samples a wrong mean does little harm. In the gaps it comes through, and the stated variance does not know of it. Ordinary kriging pays a little variance to be safe from this error. Simple kriging is worth it if the mean is really known, for instance from thousands of earlier samples.

</details>

## 4. Less than nothing

On a kriged map of lead in the soil one place has the value $-0.7$ mg/kg. The program used the readings 2, 6 and 1 with the weights 1.3, $-0.6$ and 0.3. Is the program broken? A colleague sets all negative values to zero. Does that help?

<details>
<summary>Solution</summary>

The calculation is correct: $1.3\cdot2-0.6\cdot6+0.3\cdot1=-0.7$, and the weights add up to 1. Nothing in the derivation asks them to be positive. A sample behind a closer one may get a negative weight, and then the prediction can leave the range of the readings. Kriging has read off the steep fall from 6 to 2 and continued it. It does not know that lead contents cannot be negative.

Cutting off at zero only hides the symptom. A prediction of 0.3 at the next place is just as doubtful.

Look at the semivariogram near the origin first. Such weights are typical of a very smooth model such as the Gaussian one without a nugget, and the data seldom justify it. If the contents are skewed, with many small and a few large ones, kriging their logarithms is a good alternative and gives positive results by itself.

</details>

## 5. To fertilize or not

A field needs fertilizer where the phosphorus is below 10 mg/kg. At one square the prediction is 10.5 with a standard deviation of 0.9 and a normal error. Fertilizing a square costs 10 euros. Leaving it out where it was needed costs 50 euros of harvest. What should the farmer do? Up to which prediction should he fertilize, here and in a gap where the standard deviation is 1.6?

<details>
<summary>Solution</summary>

The content is below 10 with probability $P(Z<-0.5/0.9)=0.29$. Leaving the square out costs $0.29\cdot50=14.5$ euros on average, more than the 10 euros for the fertilizer. So he should fertilize, although the prediction is above the limit.

In general it pays if $50p>10$, that is, if $p>0.2$. With $z_{0.80}=0.842$ this holds up to a prediction of $10+0.842\cdot0.9=10.76$. In the gap this becomes $10+0.842\cdot1.6=11.35$.

A map of the predictions alone would have led to the wrong decision. The less we know about a place, the more caution is worth.

</details>

## 6. Errors larger than promised

One sample after the other is left out and predicted. The errors divided by their kriging standard deviations have the root mean square 1.6. How many of the 95% intervals will contain the reading, if the errors are normal? Somebody multiplies the semivariogram by $1.6^2=2.56$. Show what this does to the weights and to the variance. Is the problem solved?

<details>
<summary>Solution</summary>

An interval of $\pm1.96$ stated standard deviations is only $\pm1.96/1.6=\pm1.225$ true ones. It contains the reading with probability 0.78.

Multiply $\Gamma$ and $\gamma_0$ in the system by $k$. The old weights together with $k\nu$ solve the new equations. So the weights and the map stay the same, and the variance $\lambda^T\gamma_0+\nu$ becomes $k$ times as large. With $k=2.56$ all standard deviations grow by 1.6, and the ratios are right on average.

That is a repair if only the height of the curve was wrong. If its *shape* is wrong, say because a trend was forgotten, the intervals are now too wide in one place and still too narrow in another. Plot the ratios against the distance to the nearest sample and on the map before you believe the factor.

</details>

## 7. The map is not the soil

A student kriges a map from 60 samples, reads 10,000 values from it, and calculates their semivariogram. The curve is beautifully smooth, but its sill is far too low. Show for simple kriging that $\mathrm{Var}(\hat Z_0)=C(0)-\sigma_K^2$, and explain what happened. ($C(0)$ is the variance of the field, and the weights solve $C\lambda=c_0$.)

<details>
<summary>Solution</summary>

The variance of the prediction is $\lambda^TC\lambda=\lambda^Tc_0$. The variance of the error is

```math
\sigma_K^2=C(0)-2\lambda^Tc_0+\lambda^TC\lambda=C(0)-\lambda^Tc_0 .
```

The two add up to $C(0)$. What we do not know about a place is missing from the variation of the map. With a single sample whose correlation with the target is 0.5, and with $C(0)=4$, the prediction has the variance 1 and the error 3.

So the map is calm where little is known, and its semivariogram describes this calm and not the soil. The 10,000 values contain no more than the 60 readings. For the same reason kriged values should not be entered into a regression as if they had been measured.

</details>

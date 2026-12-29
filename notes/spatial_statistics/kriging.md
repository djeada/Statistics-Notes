# Kriging

In the [note on geostatistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/geostatistics.md) a farmer took 60 soil samples and found out how the similarity of two places fades with their distance. Now he wants a map. What is the phosphorus content at a place where nobody has dug, and how far off may the answer be?

An obvious idea is to average the samples nearby and to give the closer ones more weight. But how much more? And should two samples right next to each other count twice, although they say nearly the same thing? *Kriging* answers both questions with one principle: choose the weights that make the expected squared error as small as possible. The semivariogram contains all that is needed for this.

## The best weights

We predict the value $Z_0$ at the target from the samples $Z_1,\ldots,Z_n$ by a weighted sum $\hat Z_0=\sum_i\lambda_iZ_i$. Assume that the mean $\mu$ is the same everywhere, but unknown. This is the setting of *ordinary kriging*. The expected value of the prediction is $\mu\sum_i\lambda_i$. It equals $\mu$, whatever $\mu$ is, only if

$$
\sum_i\lambda_i=1 .
$$

The prediction error $Z_0-\sum_i\lambda_iZ_i$ is then a combination of values whose coefficients, 1 and the $-\lambda_i$, add up to zero. For such combinations the previous note gave the variance in terms of the semivariogram $\gamma$. Let $\Gamma$ be the matrix of the semivariances between the samples, and $\gamma_0$ the vector of those between each sample and the target. Then

$$
V(\lambda)=2\lambda^T\gamma_0-\lambda^T\Gamma\lambda .
$$

The first term is large if the samples are far from the target. The second is subtracted, so it pays to use samples that differ *from each other*. That is how redundancy enters.

We need the minimum of $V$ among all weights that add up to 1. The method of Lagrange handles the side condition with an extra unknown $\nu$, the multiplier. We look for the point where all derivatives of

$$
2\lambda^T\gamma_0-\lambda^T\Gamma\lambda+2\nu\Bigl(1-\sum_i\lambda_i\Bigr)
$$

vanish. The derivatives with respect to the weights give $\Gamma\lambda+\nu\mathbf1=\gamma_0$, where $\mathbf1$ is a column of ones. The derivative with respect to $\nu$ gives back the side condition. The solution is a minimum and not a maximum, because $V$ is a variance and cannot fall below zero. Together these are $n+1$ linear equations:

```math
\begin{bmatrix}\Gamma&\mathbf1\\\mathbf1^T&0\end{bmatrix}
\begin{bmatrix}\lambda\\\nu\end{bmatrix}
=\begin{bmatrix}\gamma_0\\1\end{bmatrix}.
```

For the variance at the minimum, replace $\Gamma\lambda$ in $V$ by $\gamma_0-\nu\mathbf1$. What remains is the *kriging variance*

$$
\sigma_K^2=\lambda^T\gamma_0+\nu .
$$

Some books define the multiplier with the opposite sign. Then the sign changes in the system and in the variance alike. Mixing the two conventions is a classic mistake.

Because $\hat Z_0$ is linear in the data, has no systematic error, and has the least variance among all such predictions, it is called the *best linear unbiased predictor*. None of this needed a normal distribution.

## Three samples by hand

Use only three samples from the corner of the field, A at (0, 0) with 10 mg/kg, B at (1, 0) with 12 and C at (0, 1) with 11. The unit of length is 100 m, and the target is the point (0.5, 0.5). We take the semivariogram from which the data were made,

$$
\gamma(h)=0.2+2.8\bigl(1-e^{-h/1.5}\bigr)\quad(h>0),\qquad\gamma(0)=0 .
$$

A is at the distance 1 from B and from C, B and C are $\sqrt2$ apart, and all three are $\sqrt{0.5}$ away from the target. The curve gives $\gamma(1)=1.5624$, $\gamma(\sqrt2)=1.9093$ and $\gamma(\sqrt{0.5})=1.2524$. So the system is

```math
\begin{bmatrix}0&1.5624&1.5624&1\\1.5624&0&1.9093&1\\1.5624&1.9093&0&1\\1&1&1&0\end{bmatrix}
\begin{bmatrix}\lambda_A\\\lambda_B\\\lambda_C\\\nu\end{bmatrix}
=\begin{bmatrix}1.2524\\1.2524\\1.2524\\1\end{bmatrix}.
```

B and C have the same position relative to everything else, so $\lambda_B=\lambda_C$. Subtracting the second row from the first leaves $1.2156\lambda_B-1.5624\lambda_A=0$, hence $\lambda_A=0.7780\lambda_B$. With $\lambda_A+2\lambda_B=1$ we get $\lambda_B=\lambda_C=0.3600$ and $\lambda_A=0.2801$. The first row then gives $\nu=1.2524-3.1249\cdot0.3600=0.1276$. The prediction is

$$
\hat Z_0=0.2801\cdot10+0.3600\cdot12+0.3600\cdot11=11.08,
$$

and its variance is $\sigma_K^2=1.2524+0.1276=1.380$, because $\lambda^T\gamma_0=1.2524$ when all entries of $\gamma_0$ are equal. The standard deviation is 1.17 mg/kg.

```python
import numpy as np
from scipy.spatial.distance import cdist

sites, z = np.array([[0, 0], [1, 0], [0, 1]]), np.array([10, 12, 11])
gamma = lambda h: np.where(h > 0, 0.2 + 2.8 * (1 - np.exp(-h / 1.5)), 0)
system = np.block([[gamma(cdist(sites, sites)), np.ones((3, 1))], [np.ones(3), 0]])
right = np.append(gamma(cdist(sites, [[0.5, 0.5]])), 1)
solution = np.linalg.solve(system, right)
print(solution[:3] @ z, solution @ right)   # 11.0799 1.3800
```

All three samples are equally far from the target, and yet A counts less. It lies closer to the other two and shares more of their information.

If the errors are normally distributed, a 95% interval is $11.08\pm1.96\cdot1.17$, from 8.8 to 13.4. That is wide. Three samples at 70 m do not say much about this soil.

## What moves the weights

![Weights in three arrangements: 0.28, 0.36, 0.36 for A, B and C; two twins get 0.27 each against 0.47 for a single sample opposite; a sample hidden behind a closer one gets only 0.09](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/kriging_weights.svg)

The gray numbers in brackets come from a common rule of thumb, weights proportional to the inverse squared distance. It looks only at the target. Kriging also looks at the samples among themselves.

In the middle, two samples lie 20 m apart on one side of the target, and a third one on the other side, all at a distance of about 100 m. The twins get 0.27 each and the single one 0.47. The two are treated almost like one sample measured twice.

On the right, two samples lie at 100 m, one to the west and one to the east. The eastern one has a closer sample in front of it, which has already told most of what it could tell. Its weight drops to 0.09, while its western counterpart gets 0.34.

Weights can even be negative. With a Gaussian semivariogram, which describes a very smooth field (sill 3, scale 1.5, no nugget), the weights on the right become 1.34, $-0.59$ and 0.26. From the two eastern samples kriging reads off a slope and continues it towards the target. That is no error, but large weights of both signs are a warning that the result hangs on small differences.

## The map

Repeat the calculation for every point of a fine grid, now with all 60 samples.

![Left: predicted phosphorus, high in a band through the west and in the north, low at the north-western edge. Right: the kriging standard deviation, about 0.4 at the samples and 1.7 in the empty north-eastern corner](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/kriging_maps.svg)

The matrix is the same for every grid point and only the right-hand side changes, so a program factorizes it once. For $n$ samples this takes on the order of $n^3$ operations. That is nothing for 60 and becomes a burden at some ten thousand. The usual way out is to use only the nearest samples of each target. At our point (0.5, 0.5) the five samples A to E alone give 11.75, and all 60 give 11.72 with nearly the same variance: near samples hide the distant ones. If the neighborhood is too small, however, the map gets visible jumps where a sample enters or leaves it.

The right-hand map deserves as much attention as the left one. The left one is equally smooth everywhere and does not show where it is guessing. The standard deviation grows in the gaps and towards the corners. Notice what it does *not* depend on. The measured values appear neither in the system nor in the variance, only the places and the semivariogram. This has a practical use: you can calculate the map of the uncertainty before digging and see where another sample would help most. It also has a weak side. The formula cannot notice that some part of the field is more restless than the model says.

![A line through the field: the kriging prediction is a smooth curve inside a 95% band, while two possible fields jump up and down within it](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/kriging_transect.svg)

A second look shows how smooth the map is. The orange line is the prediction along one line through the field. The other two are random fields that fit the model and all 60 samples. The real soil looks like them, not like the orange line. Kriging gives the best guess for each point, and best guesses are always calmer than reality. On the map, 1% of the field exceeds 14 mg/kg. According to the model, about 7% of the soil does. For such questions one draws many possible fields and counts in each of them.

## What do we predict: the soil or the next reading?

"Kriging passes exactly through the data," one often reads. That depends on the target.

Suppose the nugget 0.2 is error of the laboratory, as in our made-up data. Then there are two things to predict at a new place. The variance 1.380 belongs to another *reading*, with a laboratory error of its own. For the *soil itself* this error does not count. The weights stay the same, and the variance is $1.380-0.2=1.180$. The maps above are of this second kind.

At a place that has been sampled, the difference becomes visible. Our highest reading is 15.3. The reading itself is known, and predicting it again is pointless. But the soil below it is predicted at 14.7 with a standard deviation of 0.40, because the neighbors suggest that the laboratory erred upwards. If the nugget were true variation of the soil over centimeters, the 15.3 would be right, and the map should pass through it.

Often the target is not a point at all. A spreader doses fertilizer for a square of 100 by 100 m, so the farmer needs the mean of that square. In the square between A and D the mean of the point predictions is 11.72. The predictions for single points have a standard deviation of about 0.93, but the mean of the square one of only 0.57, since errors at different points partly cancel. To calculate it one needs the covariances of the errors. Averaging the variances of the points is wrong, and dividing by the number of points is even more wrong.

## Known mean, unknown mean, trend

Ordinary kriging assumes a constant mean that is unknown. There is a variant on each side.

If the mean $m$ is *known*, we can predict the deviation from it, $\hat Z_0=m+\sum_i\lambda_i(Z_i-m)$. This is *simple kriging*. No side condition is needed, since the expected value is right for all weights. With $C$ for the covariances between the samples and $c_0$ for those with the target, the weights solve $C\lambda=c_0$.

One sample shows the difference. Let the mean be 10, the variance 4, the sample 12, and its correlation with the target $r=0.5$. Simple kriging gives the sample the weight $r$ and predicts $10+0.5\cdot2=11$, with the variance $4(1-r^2)=3$. Ordinary kriging must give its only sample the weight 1. It predicts 12 with the variance $2\cdot4(1-r)=4$. Far away, where $r=0$, the first returns to 10 with the variance 4, and the second still says 12, with the variance 8. This is the price of not knowing the mean.

If the mean follows a trend, say $\beta_0+\beta_1x+\beta_2y$ with unknown coefficients, the prediction must be right on average for all of them. This gives three side conditions, one for each coefficient:

$$
\sum_i\lambda_i=1,\qquad\sum_i\lambda_ix_i=x_0,\qquad\sum_i\lambda_iy_i=y_0 .
$$

That is *universal kriging*. The result is the same as estimating the trend by [generalized least squares](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_regression.md) and adding the kriged residual. Instead of coordinates, the trend can use anything known at every point, such as height or soil type.

| Our target, from A, B and C | Weights | Prediction | Variance (reading) |
|---|---|---:|---:|
| simple, mean 11.5 known | 0.26, 0.34, 0.34 | 11.11 | 1.371 |
| ordinary | 0.28, 0.36, 0.36 | 11.08 | 1.380 |
| universal, plane | 0, 0.50, 0.50 | 11.50 | 1.550 |

The weights of simple kriging add up to 0.93, and the missing 0.07 goes to the known mean. Universal kriging with a plane has three conditions for three weights, so nothing is left to optimize: the target lies halfway between B and C.

![Predictions from A to E along the southern edge: beyond the last sample simple kriging returns to 11.5, ordinary kriging settles near 12, universal kriging climbs to 22 and its standard deviation grows without limit](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/kriging_means.svg)

Between the samples the three nearly agree. With all 60 samples, each of them predicts 11.72 at our target. They part ways where the samples end. In the figure they see only A to E. At 500 m from the last sample, universal kriging has followed a slope learned from five points up to 22.4, with a standard deviation of 6.3. Such a trend is a strong claim. Make it if there is a reason for it beyond the pattern in the data, and do not trust it outside the sampled area. If a real trend is left out, on the other hand, it ends up in the semivariogram as a range that is much too long. For a map inside a well-sampled region, ordinary kriging is a sensible start.

## How far to believe the variance

The kriging variance takes the semivariogram as known. In truth it is fitted. The previous note found three curves that fit our 60 samples equally well. In the calculation with A, B and C they give

| Fitted curve | Prediction | Variance |
|---|---:|---:|
| exponential | 11.09 | 1.30 |
| spherical | 11.10 | 1.23 |
| Gaussian | 11.12 | 1.15 |

The prediction hardly moves, but the variance changes by more than a tenth. This is typical, and it means that the intervals deserve less trust than the map. A wrong mean, a neglected direction or a river through the field do more harm still, and a small $\sigma_K$ will not reveal it.

So compare with data. Leave out one sample, predict its reading from the other 59, and do this for each of them. The root mean squared error is 1.22 mg/kg. The mean of the other samples would give 1.65, the nearest sample 1.45, and inverse squared distances 1.29. Next, divide each error by the kriging standard deviation of its reading. The root mean square of these ratios is 1.01, close to the 1 that it should be. A value well above 1 would mean that the stated errors are too small. Plot the errors on the map too: a patch where all of them are positive points to a trend that was missed.

This used the true curve. With the fitted exponential one we get 1.23 and 1.07. Strictly, the curve should be fitted again without the sample that is left out. And the test says how well we fill gaps *between* samples. Whether the model works in the next valley is another question, treated in the [note on spatial validation](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_validation.md).

## Questions

**1.** Somebody proposes the weights 0.2, 0.5 and 0.4 for ordinary kriging. The mean of the field is 11.5. What is wrong with them?

<details>
<summary>Answer</summary>

They add up to 1.1. The prediction has the expected value $1.1\cdot11.5=12.65$ and is too high by 1.15 on average. If the values were measured from another zero point, the error would be different, which shows that these weights have no meaning for an unknown mean.

</details>

**2.** The semivariogram is flat: $\gamma(h)=3$ for every $h>0$. What does ordinary kriging predict from $n$ samples, and with which variance?

<details>
<summary>Answer</summary>

No sample is closer than any other in terms of the semivariogram, so all weights are $1/n$, and the prediction is the ordinary mean at every new place. The system gives $\nu=3-3(n-1)/n=3/n$ and $\sigma_K^2=3(1+1/n)$. This is the familiar variance for predicting one further observation from a random sample.

</details>

**3.** Two instruments measure the same soil sample. The errors have the variances 1 and 9, and the readings are 12 and 9. The field has the known mean 10 and the variance 4. What does simple kriging say about the true value?

<details>
<summary>Answer</summary>

The covariance matrix of the readings has 5 and 13 on the diagonal and 4 beside it. The covariance of each reading with the true value is 4. The equations $5\lambda_1+4\lambda_2=4$ and $4\lambda_1+13\lambda_2=4$ have the solution $\lambda_1=36/49$, $\lambda_2=4/49$. The prediction is $10+\frac{36}{49}\cdot2-\frac4{49}\cdot1=11.39$, with the variance $4-4(\lambda_1+\lambda_2)=0.73$. The precise instrument counts nine times as much as the other. If both were free of error, the matrix would have two equal rows and no unique solution. Duplicates must be merged first.

</details>

**4.** In one part of the map $\sigma_K$ is very small, but the errors from leaving out samples there are all positive. How can that be?

<details>
<summary>Answer</summary>

The small $\sigma_K$ only says that there are many samples nearby *if the model is right*. It does not look at the values. Errors of one sign say that the model is wrong there, for instance because the mean is higher in that part than elsewhere. Add what causes this to the trend and calculate the semivariogram again.

</details>

**5.** The logarithm of a gold content is kriged. At one point the result is 2 with the variance 0.25, and the error is normal. What gold content do you expect there?

<details>
<summary>Answer</summary>

$e^2=7.39$ is the median: the content is above it with probability one half. The expected value of a log-normal variable is $e^{2+0.25/2}=8.37$, because the large values pull it up. For the total amount of gold in the ground the second number is needed. The ends of a 95% interval may simply be exponentiated.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/spatial_statistics/kriging.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/kriging.ipynb).

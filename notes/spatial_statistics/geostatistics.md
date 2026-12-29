# Geostatistics

A farmer has 60 soil samples from a field of 1000 by 800 m, each analysed for phosphorus. How much phosphorus is there *between* the samples?

![Map of 60 sampling sites colored by phosphorus; low values gather at the western edge, high ones in the north-east and around the middle left](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/geostatistics_samples.svg)

The map gives some hope. Samples close to each other tend to have similar values, and the low ones gather at the western edge. If a sample tells us something about the soil ten steps away, it should tell us a little about the soil a hundred steps away, and perhaps nothing about the far end of the field. Geostatistics turns this into numbers. This note asks how alike two places are at a given distance. The [note on kriging](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/kriging.md) uses the answer to fill in the map.

The data are made up. We chose the values of five samples and let the computer draw the other 55 from a model with known parameters. So at the end we can check what 60 samples are able to reveal.

## Many places, one map

Let $Z(s)$ be the phosphorus content at the place $s$, in mg per kg of soil. We treat it as a random variable, one for every place in the field, and call the whole collection a *random field*. That does not mean that the soil is rolling dice. It expresses what we do not know about places where nobody has dug.

Here we meet a difficulty that ordinary samples do not have. To estimate how $Z(s)$ and $Z(t)$ vary together, we would like to see many fields. We have one. Suppose five pairs of samples lie 100 m apart. Each pair is a single observation of its own two places. They become five observations of the same thing only if we *assume* that the relation between two places depends on the step between them and not on where they are.

This assumption is called *stationarity*. In its usual form, second-order stationarity, it says that the mean is the same everywhere, and that the covariance depends only on the step $h$:

$$
E[Z(s)]=\mu,\qquad \mathrm{Cov}[Z(s),Z(s+h)]=C(h) .
$$

If the direction of the step does not matter either, the field is *isotropic* and $h$ is just a distance. Both are decisions of ours, not properties of nature. A slope, a riverbank or an old field boundary can break them. We come back to that below.

## From pairs to a curve

How different are two samples 100 m apart? Take the five samples A to E in the corner of the map, with coordinates in units of 100 m.

| Sample | Place | Phosphorus (mg/kg) |
|---|---|---:|
| A | (0, 0) | 10 |
| B | (1, 0) | 12 |
| C | (0, 1) | 11 |
| D | (1, 1) | 14 |
| E | (2, 0) | 13 |

Five pairs have the distance 1: AB, AC, BD, BE and CD. Their differences are $-2,-1,-2,-1,-3$. We square them so that signs do not cancel, take the mean, and halve it:

$$
\hat\gamma(1)=\frac12\cdot\frac{4+1+4+1+9}{5}=1.9 .
$$

This is the *empirical semivariance* at the distance 1. In general, with $N(h)$ for the set of pairs at the distance $h$ and $|N(h)|$ for their number,

$$
\hat\gamma(h)=\frac{1}{2|N(h)|}\sum_{(i,j)\in N(h)}\bigl(z_i-z_j\bigr)^2 .
$$

The three pairs along diagonals, AD, BC and DE, have the squared differences 16, 1 and 1, so $\hat\gamma(\sqrt2)=18/6=3.0$.

```python
import numpy as np
from scipy.spatial.distance import pdist

sites = np.array([[0, 0], [1, 0], [0, 1], [1, 1], [2, 0]])
values = np.array([[10], [12], [11], [14], [13]])
h, half = pdist(sites), pdist(values, "sqeuclidean") / 2
print(half[h == 1].mean(), half[np.isclose(h, 2**0.5)].mean())   # 1.9 3.0
```

Why the half? The quantity being estimated is the *semivariogram*

$$
\gamma(h)=\frac12\mathrm{Var}[Z(s+h)-Z(s)] .
$$

The variance of a difference is $\mathrm{Var}(Z(s+h))+\mathrm{Var}(Z(s))-2\mathrm{Cov}(Z(s+h),Z(s))$, which under stationarity is $C(0)+C(0)-2C(h)$. The half makes this simple:

$$
\gamma(h)=C(0)-C(h) .
$$

So the semivariogram is the covariance turned upside down. It starts at zero, because a place does not differ from itself, and rises as the covariance fades. Where nothing is left of the covariance, it reaches $C(0)$, the variance of the field.

Then why not estimate the covariance directly? A covariance is measured from the mean, which would have to be estimated from the same dependent data. In a difference the mean cancels. The semivariogram also exists in cases where the covariance does not. Think of a random walk along a line, each step adding an independent amount with variance $\sigma^2$. The variance of the position keeps growing, so there is no $C(0)$. But the difference over $h$ steps always has the variance $h\sigma^2$, and $\gamma(h)=h\sigma^2/2$ is a straight line that never levels off. Fields for which only the differences are stationary are called *intrinsically stationary*.

## All pairs of the field

Sixty samples form 1770 pairs, and hardly any two of them have the same distance. We therefore collect the distances in bins, here 75 m wide, and average within each bin.

![Left: the half squared differences of all pairs scatter widely, with bin means rising from 1 to 3. Right: the bin means with a fitted exponential curve, its sill of 2.95 and its practical range of 3.99](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/geostatistics_variogram.svg)

The left panel shows why averaging is needed. At every distance there are pairs that agree and pairs that differ greatly. Only the means show the pattern on the right. The semivariance rises from 0.92 for pairs about 50 m apart to 2.8 at 340 m, and then it hardly rises any more.

We stop at 600 m, about half of the longest distance. Beyond that all pairs connect opposite edges of the field, and we would learn about these edges, not about distance. The width of the bins is a compromise. Wide bins blur the rise, narrow ones hold few pairs. If a conclusion changes with a sensible change of the bins, it was not in the data.

## Fitting a curve, and which curves are allowed

Kriging needs $\gamma$ at every distance, so we put a curve through the points. A popular one is the *exponential* model, for $h>0$:

$$
\gamma(h)=c_0+c\bigl(1-e^{-h/a}\bigr),\qquad\gamma(0)=0 .
$$

Its three numbers have names. The jump $c_0$ at the origin is the *nugget*. The height $c_0+c$ at which it levels off is the *sill*, and $c$ alone is the *partial sill*. The scale $a$ says how fast the curve gets there. It is not the distance at which dependence ends, as an exponential never quite arrives. One therefore quotes the *practical range*, where 95% of the partial sill is reached. From $e^{-h/a}=0.05$ follows $h=a\ln20\approx3a$.

For our samples, the fit by least squares gives $c_0=0$, $c=2.95$ and $a=1.33$, so a practical range of 399 m. Each squared misfit was divided by the square of the curve and multiplied by the number of pairs. The next section shows the reason.

Two other models are common. The *spherical* one, $c_0+c\bigl(\tfrac32\tfrac ha-\tfrac12(\tfrac ha)^3\bigr)$ up to $h=a$, reaches the sill exactly at $a$ and is flat from there on. The *Gaussian* one, $c_0+c\bigl(1-e^{-(h/a)^2}\bigr)$, starts horizontally, which describes a very smooth field, and has the practical range $1.73a$. The letter $a$ thus means something different in each of them. Compare ranges, not scales.

![Exponential, spherical and Gaussian curves run through the same eight points and differ mainly below 50 m, where their nuggets are 0, 0.37 and 0.73](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/geostatistics_families.svg)

All three fit our points about equally well, but they disagree about short distances. The nugget is an extrapolation: only 13 of the 1770 pairs are closer than 50 m.

Could we use any curve that looks right, say a polynomial? No. A semivariogram fixes the variance of every combination of values whose weights $a_i$ add up to zero, through

$$
\mathrm{Var}\Bigl(\sum_ia_iZ(s_i)\Bigr)=-\sum_i\sum_ja_ia_j\gamma(s_i-s_j),
$$

and a variance must not be negative. Take $\gamma(h)=h^4$, a smooth and rising curve, and three places at 0, 1 and 2 on a line with the weights $1,-2,1$. The two pairs at the distance 1 have $a_ia_j=-2$, and the pair at the distance 2 has $a_ia_j=1$. Each pair counts twice, so the variance of $Z(0)-2Z(1)+Z(2)$ would be $-2(-2\cdot1-2\cdot1+1\cdot16)=-24$. No field can do that. The three models above are safe for straight-line distances in the plane. With travel times or road distances even they can fail.

## What the nugget means

Two samples from practically the same spot may still differ, for two reasons. The laboratory makes errors, or the soil itself varies over centimeters. Both raise the curve at once, and the semivariogram cannot tell them apart.

Repeated measurements can. If the same soil is analysed twice and the errors are independent with variance $\tau^2$, the soil cancels in the difference, and half the mean squared difference estimates $\tau^2$ alone. What remains of the nugget is variation of the soil at distances shorter than those sampled. For a map it matters which it is. A laboratory error should be smoothed away, a real peak should not.

## How far to trust the points

The bin means look like data for an ordinary regression. They are much less certain than they look.

For a single pair, $D=Z(s)-Z(t)$ has mean 0 and variance $2\gamma$. If it is normal, then $E[D^4]=3(2\gamma)^2$, and the half square $D^2/2$ has mean $\gamma$ and variance

$$
\frac{E[D^4]-(2\gamma)^2}{4}=\frac{3(2\gamma)^2-(2\gamma)^2}{4}=2\gamma^2 .
$$

The mean of $m$ independent pairs would have the standard error $\gamma\sqrt{2/m}$. This is why the fit measures misfits relative to the curve and counts them by the number of pairs. For our first five pairs it is 63% of $\gamma$, so the 1.9 is only a rough hint. For the 201 pairs in the last bin it would be 10%.

But the pairs are not independent. Each sample belongs to 59 of them, and neighboring pairs see the same patch of soil. To find the real uncertainty, we drew 1000 other fields from the same model and sampled each at our 60 sites.

![Empirical semivariograms of 40 simulated fields spread widely around the model curve; at 560 m nine out of ten lie between 1.6 and 4.9](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/geostatistics_spread.svg)

In the last bin the values scatter by about 35% instead of 10%. The 201 pairs are worth about as much as 16 independent ones. And a curve that rises or falls smoothly proves little, since neighboring points err together.

Our samples happen to follow the model closely, which is $c_0=0.2$, $c=2.8$ and $a=1.5$. Others are less lucky. We fitted the exponential curve to 500 of the simulated data sets. In about half of them the nugget came out as zero, although it is 0.2. The practical range, in truth 449 m, came out below about 210 m in a tenth of them, and about every seventh curve did not level off within 2 km. So 60 samples show that there is dependence over some hundred meters. They do not show whether it is 250 or 500 m.

A fit by maximum likelihood uses the 60 values directly instead of binned pairs. It needs the assumption of a normal field, and it does not create information either.

## A trend, and directions

So far the mean was constant. Let it now change with the place, $m(s)$. The expected half square then has a second part:

$$
\frac12E\bigl[(Z(s+h)-Z(s))^2\bigr]=\gamma(h)+\frac12\bigl(m(s+h)-m(s)\bigr)^2 .
$$

Suppose we add a slope of 0.8 mg/kg per 100 m from west to east to our samples. For two places 300 m apart in that direction this contributes $\frac12\cdot2.4^2=2.88$, as much as the whole sill. And it grows with the square of the distance.

![Left: with a slope added the semivariance climbs to 10 and does not level off; after removing a fitted plane it is back at the original points. Right: ellipses of equal correlation, 0.72 at 100 m along the flow and 0.37 across it](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/geostatistics_trend_and_direction.svg)

The red curve suggests dependence over kilometers, but it only shows the slope. After a plane has been fitted and subtracted, the residuals show the old picture again. So look at the map first, plot the values against the coordinates and against anything that might drive them, such as height or land use, and calculate the semivariogram from what is left. The separation is never perfect. A fitted trend also swallows a bit of the real variation, and in a small field a gentle slope and a dependence with a long range look the same.

The right panel shows the other broken assumption. Along a river or a groundwater flow, places influence each other further than across it. A simple model for such *anisotropy* uses a different scale for each direction. With $a=3$ along the flow and $a=1$ across it, two wells 100 m apart have the correlation $e^{-1/3}=0.72$ in the first case and $e^{-1}=0.37$ in the second. To look for this, calculate one semivariogram from the pairs that lie roughly in one direction and another from those across it. Each has far fewer pairs, so remember the gray curves above before you believe in a difference.

## Where to dig

The semivariogram can only describe distances that occur in the sample. A regular grid spreads the samples nicely, but no pair is closer than the grid spacing, and nothing is learned about the nugget. If all samples lie within one hectare, nothing is learned about 500 m. A useful design covers the whole field and adds a few samples very close to others. If one corner is sampled densely, its pairs dominate the short bins, and the curve describes that corner.

What a sample is counts too. A value averaged over a square of 20 m varies less than a spoonful of soil, and its semivariogram is lower. The [note on spatial data](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_data_and_distance.md) explains this change of support. Do not mix the two in one analysis.

With the curve in hand we can return to the farmer. The [next note](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/kriging.md) predicts the phosphorus between the samples and says how wrong the prediction may be.

## Questions

**1.** An empirical semivariogram of nitrate in wells jumps to about 0.4 near the origin, rises until about 60 m, and stays near 3.0. Write down an exponential model. What correlation does it give for two readings 20 m apart?

<details>
<summary>Answer</summary>

The nugget is 0.4 and the sill 3.0, so the partial sill is 2.6. The practical range of 60 m is about $3a$, so $a=20$ m, and $\gamma(h)=0.4+2.6(1-e^{-h/20})$. The covariance at 20 m is $C(0)-\gamma(20)=2.6e^{-1}=0.96$, and the correlation $0.96/3.0=0.32$. That is a first sketch, to be compared with the points and with the map.

</details>

**2.** An empirical semivariogram keeps rising over the whole range of distances. Name three explanations. How could you tell them apart?

<details>
<summary>Answer</summary>

There may be a trend in the mean, the field may be too small to show the sill, or the process may have none, like the random walk. A trend shows on the map and in plots against the coordinates, grows roughly with the square of the distance, and disappears from residuals. The other two cannot be told apart from inside the field. You need samples from a larger area.

</details>

**3.** Three soil samples were each analysed twice, with the results (10, 12), (14, 13) and (8, 9). A semivariogram of single analyses from the same field has the nugget 1.6. How much of it is laboratory error?

<details>
<summary>Answer</summary>

The half squared differences are 2, 0.5 and 0.5, with the mean 1.0. So about 1.0 of the 1.6 is error of the laboratory and 0.6 is variation of the soil over very short distances. With three pairs the estimate has a relative standard error of $\sqrt{2/3}$, or 82%, so this is only a start. It also misses any error that both analyses share.

</details>

**4.** The value 14 of sample D was typed as 41. What happens to the semivariogram of all 60 samples?

<details>
<summary>Answer</summary>

Sample D takes part in 59 pairs, and each of them now has a squared difference of several hundred. The first bin mean jumps from 0.92 to 14.4, the second from 1.54 to 32.5, and all the others except the third to values between 11 and 21. (D has no partner at the distances of the third bin.) No curve is left to see. Squares make the estimate very sensitive to single values. Look at the map and at the single pairs before averaging.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/spatial_statistics/geostatistics.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/geostatistics.ipynb).

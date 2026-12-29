# Geostatistics: Exercises

These problems belong to the note [Geostatistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/geostatistics.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/geostatistics.ipynb).

## 1. Ridges and furrows

A potato field has ridges with furrows between them. Soil moisture is measured every half meter straight across them, with the results 5, 9, 5, 9, 5, 9. Calculate $\hat\gamma$ for 0.5, 1 and 1.5 m. What does the usual story, "similarity fades with distance", say about this curve? What would somebody find who samples every meter?

<details>
<summary>Solution</summary>

At 0.5 m there are five pairs with the difference 4, so $\hat\gamma=16/2=8$. At 1 m all four pairs are equal and $\hat\gamma=0$. At 1.5 m it is 8 again.

The similarity does not fade here, it comes back. A semivariogram may go up and down if the ground has a rhythm: tillage, drains, dunes. An exponential curve through these points would miss the only interesting thing about them.

Whoever samples every meter always hits a ridge, or always a furrow. He finds the same value everywhere, a semivariance of zero, and a mean that is wrong by 2. If a rhythm is possible, do not sample in step with it, and vary the distances.

</details>

## 2. Reading a curve

A semivariogram of the zinc content (mg/kg) is $\gamma(h)=0.3+2.7(1-e^{-h/15})$ for $h>0$ in meters. Which correlation do two samples 15 m apart have? At which distance is the correlation one half? What happens to the numbers 0.3, 2.7 and 15 and to the correlations if the zinc is given in µg/kg and the distance in kilometers?

<details>
<summary>Solution</summary>

The sill is 3.0, and the covariance at $h>0$ is $2.7e^{-h/15}$. At 15 m the correlation is $2.7e^{-1}/3.0=0.33$. It is one half where $2.7e^{-h/15}=1.5$, that is at $h=15\ln1.8=8.8$ m. Because of the nugget it does not start at 1 but at $2.7/3.0=0.9$.

In µg the values are 1000 times larger, so all semivariances are a *million* times larger: 300,000 and 2,700,000. The scale becomes 0.015 km. The correlations stay as they are. The height of a semivariogram therefore says nothing by itself. Compare it with the sill, or with an error that would matter in practice.

</details>

## 3. The same range

Two fields have the sill 1, no nugget and the practical range 150 m. The semivariogram of the first is exponential, that of the second Gaussian. Find the scale $a$ of each and the correlations at 10, 75 and 150 m. What would you see on the ground?

<details>
<summary>Solution</summary>

For the exponential curve $a=150/\ln20=50.1$ m, for the Gaussian one $a=150/\sqrt{\ln20}=86.7$ m.

| distance | exponential $e^{-h/a}$ | Gaussian $e^{-(h/a)^2}$ |
|---|---:|---:|
| 10 m | 0.82 | 0.99 |
| 75 m | 0.22 | 0.47 |
| 150 m | 0.05 | 0.05 |

The practical range fixes only one point of the curve. Ten meters away, the difference has the variance $2(1-0.819)=0.362$ in the first field and $2(1-0.987)=0.026$ in the second, about fourteen times less. The first field is rough at every step, the second rolls gently like a surface of water. A report should name the model along with the range.

</details>

## 4. Digging or analyzing?

At each site the nugget consists of variation of the soil over a few centimeters with the variance 1.2 and an error of the laboratory with the variance 0.4. You can take several spadefuls close together and mix them, or analyze the same spadeful several times. Compare four mixed spadefuls with one analysis, and one spadeful with four analyses. Which is better, and when would it be the other way round?

<details>
<summary>Solution</summary>

One spadeful and one analysis have the nugget $1.2+0.4=1.6$.

Mixing four spadefuls averages the soil and leaves the laboratory as it is: $1.2/4+0.4=0.7$. Four analyses do the opposite: $1.2+0.4/4=1.3$. Mixing is better, and it is cheaper too, since digging costs minutes and an analysis costs money.

In general work on the larger part of the variance. With 0.4 for the soil and 1.2 for the laboratory the two results would change places. To know the parts one has to analyze some spadefuls twice.

Mixing has a price. The value now stands for a small area and not for a point, and the variation over centimeters can no longer be studied. If a single hot spot of a poison matters, do not mix it away.

</details>

## 5. A flat line

A geologist takes 80 samples on a regular grid with a spacing of 200 m. The empirical semivariogram is flat from the first point on. He writes: "The nugget is equal to the sill. The metal content is spatially independent, and a map is impossible." Suppose the truth is exponential with $a=50$ m and no nugget. What does he see? How should ten additional samples be placed?

<details>
<summary>Solution</summary>

At 200 m the correlation is $e^{-200/50}=0.018$. His first point is already at 98% of the sill, and all others are higher still. The flat line is just what one must expect.

He knows that there is no dependence left *beyond* 200 m. Between 0 and 200 m he has no data, and the "nugget" is an extrapolation. The variation may just as well have a range of 150 m. With his grid a map is indeed impossible, but this is a property of the grid and not of the metal.

Put the ten new samples next to old ones, in different parts of the area and at different distances, say 5, 10, 20, 50 and 100 m, each twice. Ten more points of the regular grid would teach nothing new.

</details>

## 6. The variance of the sample

Three samples have the values 8, 11 and 14. Calculate $s^2$, and then the mean of the half squared differences over *all* pairs. Show that the two always agree. Why is the variance of the samples in a small field usually smaller than the sill?

<details>
<summary>Solution</summary>

The mean is 11 and $s^2=(9+0+9)/2=9$. The half squared differences are 4.5, 4.5 and 18, with the mean 9.

In general, with the deviations $z_i$ from the mean, the sum over all ordered pairs is

```math
\sum_{i,j}\frac12(z_i-z_j)^2=n\sum_iz_i^2-\Bigl(\sum_iz_i\Bigr)^2=n\sum_iz_i^2 .
```

Dividing by the $n(n-1)$ pairs of different samples gives $\sum_iz_i^2/(n-1)=s^2$.

So $s^2$ is a mean of semivariances over all distances that occur in the sample. If many of them are shorter than the range, they lie below the sill and pull the mean down. In the extreme case, a handful of samples within a few meters, $s^2$ is little more than the nugget. A sill that lies above $s^2$ is therefore no contradiction, and $s^2$ from a small field is no estimate of the sill.

</details>

## 7. Twice the distance

Show that for differences with the mean 0, whose variance depends only on the step, $\gamma(2h)\leq4\gamma(h)$. (Hint: the standard deviation of a sum is at most the sum of the standard deviations.) Which of the curves $h$, $h^{1.5}$, $h^2$ and $h^3$ are ruled out? When is the equality reached?

<details>
<summary>Solution</summary>

Divide the step into two halves:

```math
Z(s+2h)-Z(s)=\bigl[Z(s+2h)-Z(s+h)\bigr]+\bigl[Z(s+h)-Z(s)\bigr] .
```

Each bracket has the standard deviation $\sqrt{2\gamma(h)}$. So $\sqrt{2\gamma(2h)}\leq2\sqrt{2\gamma(h)}$, and squaring gives the claim.

Doubling the distance multiplies the four curves by 2, 2.83, 4 and 8. Only $h^3$ is ruled out. (That the others pass this test does not yet prove that they are allowed, but $h$ and $h^{1.5}$ are, and $h^2$ is the limit.)

Equality requires that both halves always change by the same amount. The field is then a straight slope with a random steepness. If the points of an empirical semivariogram grow like $h^2$, this points to a trend and not to dependence.

</details>

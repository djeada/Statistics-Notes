# Spatial Autocorrelation

Here is once more the [town of the previous notes](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_weights.md), nine made-up districts with their temperatures on a hot evening. The north is cool and the south-west is hot, or so it seems. But nine numbers can always be read as some pattern. If one dealt out the same nine temperatures at random, like cards, how often would the map look at least as orderly as this one?

To answer this we need two things: a number that says how much neighbours resemble each other, and the values this number takes when chance deals the cards. A map in which neighbours resemble each other more than that is said to have *positive spatial autocorrelation*. If neighbours differ more than by chance, like the fields of a chessboard, it is negative.

## Moran's I on nine districts

The mean is 27 °C. Write the deviation from it into each district, $z_i=x_i-27$. If two neighbours are both warm or both cool, the product of their deviations is positive. If one is warm and the other cool, it is negative. Calculate it for each pair with a common side.

![The nine districts with their deviations from the mean and the twelve products of neighbours, eight positive and four negative](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_autocorrelation_links.svg)

The twelve products add up to 32, so the mean product of neighbours is $32/12=2.67$. Is this much? It depends on how strongly the temperatures vary at all. The squares of the deviations add up to $9+4+16+1+16+1+9+16+4=76$, and their mean is $76/9=8.44$. The quotient is *Moran's I*:

$$
I=\frac{\text{mean product of neighbours}}{\text{mean square of all}}=\frac{32/12}{76/9}=0.316 .
$$

For general [weights](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_weights.md) $w_{ij}$ the mean over the links becomes a weighted mean. With $S_0=\sum_{i,j}w_{ij}$, the sum of all weights,

$$
I=\frac{\sum_{i,j}w_{ij}z_iz_j/S_0}{\sum_iz_i^2/n}=\frac n{S_0}\cdot\frac{\sum_{i,j}w_{ij}z_iz_j}{\sum_iz_i^2} .
$$

In the double sum every link appears twice, as $ij$ and as $ji$, above and in $S_0=24$, so nothing changes. If each row of the weights is divided by its sum, the result is 0.325. The unit cancels, and in degrees Fahrenheit $I$ is the same.

```python
import numpy as np

heat = np.array([24, 25, 23, 28, 31, 26, 30, 31, 25])          # A to I, row by row
row, column = np.divmod(np.arange(9), 3)
W = (abs(row[:, None] - row) + abs(column[:, None] - column) == 1).astype(float)
z = heat - heat.mean()
print(len(z) / W.sum() * (z @ W @ z) / (z @ z))
```

```text
0.3157894736842105
```

## Is 0.316 large?

The formula looks like a correlation, and one is tempted to compare 0.316 with 1. But a product of neighbours is not a product of two free variables, and $I$ has its own limits. They depend on the map and the weights and follow from the eigenvalues of $W$. For our nine districts and common sides they are $-1.06$ and $0.53$. No set of nine temperatures whatever can reach 0.6. (The reason is that a district cannot resemble all its neighbours as long as the deviations have to add up to zero. Somewhere the warm and the cool side must meet, and on a small map this seam takes many links.)

So 0.316 is large for this map, and it is not comparable with a value from another map or from other weights. To judge it we have to ask what chance does.

## Dealing the cards again

Keep the districts and the weights, and give the nine temperatures to the districts in every possible order. There are $9!=362{,}880$ orders (two pairs of temperatures are equal, but that does no harm). The mean and the sum of squares never change. Only the products of neighbours do.

![Histogram of Moran's I over all arrangements, from minus 0.99 to 0.50, centred near minus 0.125, with the 3.4 percent at or above the observed 0.32 in red, and the two extreme arrangements](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_autocorrelation_permutations.svg)

In 12,224 of the arrangements $I$ is at least as large as in our town. That is 3.4 percent, and this share is the [p-value](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/null_hypothesis.md) for the question whether neighbours are *more alike* than chance makes them. If we had not known beforehand which direction we were looking for, we would also have to count the arrangements that lie as far from the centre on the other side. Then it is 7.9 percent. Such a small map can hardly give strong evidence, however orderly it looks.

The centre is not at zero, and we can see why. Take two *different* districts at random. What is the mean of $z_iz_j$ over all such pairs? Since the deviations add up to zero,

$$
0=\Bigl(\sum_iz_i\Bigr)^2=\sum_iz_i^2+\sum_{i\neq j}z_iz_j .
$$

So the products of all $n(n-1)$ ordered pairs add up to $-\sum z_i^2$, and their mean is $-\frac1{n(n-1)}\sum z_i^2$. Under random dealing every link shows an average pair. Divide by the mean square $\frac1n\sum z_i^2$:

$$
E[I]=-\frac1{n-1} .
$$

For nine districts this is $-0.125$, for a thousand nearly zero. Whoever is warmer than the mean meets neighbours who are, on average, a little cooler than it, because he himself is not among them. The derivation needs zeros on the diagonal of $W$ (question 2).

For 30 districts there are more orders than any computer can go through. One then draws, say, $M=999$ of them at random and counts the $R$ that reach the observed value. The p-value is

$$
\frac{R+1}{M+1} ,
$$

because under the hypothesis the observed map is itself one of the $M+1$ equally likely maps. This also prevents a p-value of zero, which no finite number of trials could justify. In one such run for our town we got $R=30$ and the p-value 0.031, close to the exact 0.034. Course lesson 18 has [more on permutation tests](https://github.com/djeada/Statistics-Notes/blob/main/course/18-permutation-tests/theory.md).

A complete report names all choices: "Districts with a common side had more similar temperatures than expected if the temperatures were assigned at random (Moran's $I=0.32$, weights 0 and 1, exact one-sided permutation test, p-value 0.034)."

## Geary's C

One can also measure likeness by differences. Take half the squared difference of two neighbours, average over the links, and compare with the variance $s^2$, divided by $n-1$. This is *Geary's C*:

$$
C=\frac{(n-1)\sum_{i,j}w_{ij}(x_i-x_j)^2}{2S_0\sum_iz_i^2} .
$$

In our town the twelve squared differences add up to 142. Half their mean is $142/24=5.92$, the variance is $76/8=9.5$, and $C=5.92/9.5=0.62$. Why half? Because for two randomly chosen different districts the mean of $\frac12(x_i-x_j)^2$ is exactly $s^2$. So $C$ is 1 on average under random dealing. Values *below* 1 mean likeness, the opposite direction from $I$. The quantity $\frac12(x_i-x_j)^2$, as a function of the distance, will return in [geostatistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/geostatistics.md) under the name of variogram.

How are the two related? Multiply out the squares, with $d_i$ for the number of neighbours of $i$:

$$
\sum_{\text{links}}(z_i-z_j)^2=\sum_id_iz_i^2-2\sum_{\text{links}}z_iz_j=206-2\cdot32=142 .
$$

If every place had the same number of neighbours, the first sum would be fixed and $C=\frac{n-1}n(1-I)$ would carry the same information as $I$. Otherwise $C$ also depends on *where* the extreme values sit, and an extreme value in a well-connected place raises it. Over all arrangements of our town the correlation of $I$ and $C$ is $-0.97$. The p-value of $C$ is 0.048. Most people report $I$. $C$ is worth a look if single jumps between neighbours matter more than the broad pattern.

## Each district by itself

One number for the whole map can hide a lot. So plot, for each district, the mean deviation of its neighbours against its own. From here on the rows of $W$ are divided by their sums.

![Left: scatterplot of the neighbours' mean against each district's own deviation, with a line of slope 0.32. Right: the map with the local statistics, all positive except for district I](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_autocorrelation_scatter.svg)

This is the *Moran scatterplot*. The line through the origin with least squares has the slope $\sum z_i(Wz)_i/\sum z_i^2$. That is $I$ again, 0.325, because $S_0=n$ if all rows add up to 1. It is not the correlation of the points, which is 0.72. The means of the neighbours vary less than the values themselves, and this makes the slope flat.

The four quadrants have names. Eight districts lie in *warm among warm* or *cool among cool*. District I with $-2$ is cool among warm: its neighbours F and H have the mean deviation 1.5. The share of each district in the slope is its *local Moran statistic*

$$
I_i=\frac{z_i(Wz)_i}{\frac1n\sum_kz_k^2} ,\qquad\text{for I}\quad\frac{(-2)\cdot1.5}{8.44}=-0.36 .
$$

The mean of the nine local values is the global $I$. (Some programs divide by the variance with $n-1$, so compare the formulas before you compare the numbers.) G has the largest contribution, 0.89, and F the smallest positive one, 0.08.

A quadrant is a description and not a finding. Every point lies in some quadrant, also on a map of pure chance. For a test, hold the district's own value fixed and deal out the other eight. G has two neighbours, and there are $\binom82=28$ possible pairs for them. Three pairs have a mean at least as high as the observed one, which gives $3/28=0.11$. No district of our town comes below 0.07. A corner could never get below $1/28=0.036$, even with the most extreme neighbours. On so small a map a local test cannot succeed.

## Many local tests

On larger maps the difficulty is the opposite. Then there is a test for each place, and by chance some of them will succeed. With 100 places, no pattern at all and the level 0.05 one expects 5 "clusters".

![Two simulated maps of 15 by 15 cells. On the map of noise 11 cells are marked as significant and none after correction. On the map with a warm patch 23 cells of the patch and 13 others are marked, and five cells of the patch remain after correction](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_autocorrelation_local.svg)

The left map consists of random numbers. Of its 225 local tests 11 have a p-value below 0.05, just as expected, and some of them form little groups as if there were something. They do so because neighbouring tests use the same data. On the right a warm patch of 25 cells has been added. Now 23 cells of the patch are marked, but also 13 cells outside it, and without the orange frame the reader could not tell which are which.

The remedy is one of the methods for [multiple comparisons](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md). The dots show what is left after the procedure of Benjamini and Hochberg with a false discovery rate of 5 percent: nothing on the left, and on the right five cells, all in the patch. The price is that most of the real patch goes unmarked. (This procedure is proved for independent tests and for certain kinds of positive dependence, and it is not clear that local statistics belong to them. Holm's method needs no such assumption but finds even less.) Without a correction a map of local p-values is a list of places to look at more closely, and should be called that.

## Which chance do we mean?

Dealing the cards assumes that every value could just as well have occurred in every place. If this is not plausible even without any influence between neighbours, the test answers a question that nobody asked.

*Rates.* In a district with few residents a rate varies more than in a large one, as we saw in the [note on spatial data](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_data_and_distance.md). So extreme rates belong to small districts and may not be dealt out freely. It is better to keep the populations, draw new case numbers with the common rate in each district, and calculate $I$ for these maps.

*A trend.* Suppose the temperature rises steadily by the same amount from the northern row to the middle and from there to the southern, and nothing else happens. Then $I=0.50$, although no district has any influence on another. Something that varies slowly across the map, like altitude or the distance from the sea, makes neighbours alike. Moran's $I$ of the raw values asks whether there is a pattern. Whether a pattern *remains* when known causes have been taken into account is a question about the residuals of a [regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_regression.md).

*Residuals.* But residuals may not be dealt out either. They were fitted, so they are correlated and unequally variable even if the errors are not, with the covariance matrix $\sigma^2(I_n-H)$, where $H$ is the matrix that turns the observations into the fitted values. The expectation $-1/(n-1)$ is wrong for them, sometimes by a lot (question 3). The way out is to simulate: draw independent errors, fit the same regression to them, calculate $I$ of the residuals, and repeat.

## What a small p-value does not say

It says that the arrangement would be unusual if values were assigned to places at random. It does not say that neighbours influence each other. A common cause, a trend or a wrong model can do the same, and [the next note](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_regression.md) tries to tell them apart. It does not say that the weights were the right ones either, and with other weights the answer can differ.

Finally, Moran's $I$ is about values at given places. Whether the places themselves crowd together, as burglaries or trees may do, is a question for [point processes](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/point_processes.md).

## Questions

**1.** Two studies report $I=0.20$, one for 9 districts and one for 225 cells of a grid, both with neighbours by common sides. Is the evidence for a pattern equally strong?

<details>
<summary>Answer</summary>

No. Under random dealing $I$ has a standard deviation of about 0.25 on our map of nine districts and only 0.05 on a grid of 15 by 15. For the small map 0.20 lies 1.3 standard deviations above the expectation of $-0.125$, for the large one about 4 above $-0.004$. The size of $I$ describes the pattern, the p-value the evidence, and neither replaces the other.

</details>

**2.** A program counts each district as its own neighbour, with ones on the diagonal. For our town it reports $I=0.50$ instead of 0.32. Has the likeness increased?

<details>
<summary>Answer</summary>

No, each district has been compared with itself, and nobody is more alike. The numerator gains the 9 squares, $64+76=140$, and the sum of the weights becomes $24+9=33$, so $I=\frac9{33}\cdot\frac{140}{76}=0.50$. The expectation under chance changes too. The diagonal contributes 76 and the 24 other weights $24\cdot(-76/72)=-25.3$, which gives $\frac9{33}\cdot\frac{50.7}{76}=0.18$. Compared with $-0.125$, the value 0.50 looks better than it is.

</details>

**3.** From the temperatures of the town a plane is removed, that is, a steady change from north to south and from west to east. The residuals have $I=0.02$, close to zero. Is nothing left of the pattern?

<details>
<summary>Answer</summary>

On the contrary. Fitting three numbers to nine values forces the residuals to change sign often. If the errors are independent, $I$ of the residuals has the expectation $-0.33$ here, and a simulation gives values of 0.02 or more in only about 0.3 percent of the cases. The hot centre and the cool corner I do not fit a plane. The comparison with 0 or with $-0.125$ would have missed this.

</details>

**4.** Someone tries ten definitions of "neighbour" and reports the one with the smallest p-value, 0.03. What do you make of it?

<details>
<summary>Answer</summary>

Not much. The best of ten p-values is below 0.05 far more often than in 5 percent of the cases, how often depends on how different the definitions are. A fair test repeats the whole search on each random arrangement: calculate all ten p-values there, take the smallest, and see how often it reaches 0.03. Or decide on one definition beforehand and show the others as a check.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/spatial_statistics/spatial_autocorrelation.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/spatial_autocorrelation.ipynb).

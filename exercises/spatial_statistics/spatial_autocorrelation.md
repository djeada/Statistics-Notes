# Spatial Autocorrelation: Exercises

These problems belong to the note [Spatial Autocorrelation](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_autocorrelation.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/spatial_autocorrelation.ipynb).

## 1. Four houses in perfect order

Four houses in a row have the values 4, 5, 9 and 10. Houses next to each other are neighbours. Calculate Moran's $I$ and its expectation under random dealing. How small is the one-sided p-value? Can four houses ever give a p-value below 0.05?

<details>
<summary>Solution</summary>

The mean is 7 and the deviations are $-3,-2,2,3$. The products of the three pairs of neighbours are 6, $-4$ and 6, with the mean $8/3$. The mean square is $26/4=6.5$. So

```math
I=\frac{8/3}{6.5}=0.41,\qquad E[I]=-\frac13 .
```

There are $4!=24$ orders. The two ends contribute one product each and the inner houses two, so the sum is largest if the values rise or fall steadily. Only these two orders reach 0.41, and the p-value is $2/24=0.083$.

The order is as perfect as it can be, and still it is no evidence at the level of 5%. Reading a row from the other end never changes $I$, so with four houses no p-value can be below $2/24$. A large p-value from a tiny map says nothing against a pattern.

</details>

## 2. The invisible chessboard

Give the 32 black squares of a chessboard the value 1 and the 32 white ones the value 0. Calculate $I$ if a common side makes two squares neighbours, and again if a corner is enough. (There are 112 links over sides and 98 over corners.) What do you conclude?

<details>
<summary>Solution</summary>

The deviations are $\pm\frac12$, so every product is $\pm\frac14$ and the mean square is $\frac14$. Moran's $I$ is simply the mean of the signs.

Over the sides all 112 pairs have different colours, and $I=-1$. Over the corners all 98 pairs have the same colour. With both kinds

```math
I=\frac{98-112}{210}=-0.067 .
```

The expectation under chance is $-1/63=-0.016$ and the standard deviation about 0.065, so this value is entirely unremarkable. The most regular map there is looks like noise, because two kinds of neighbours cancel. $I$ is an average over the links, and whoever mixes links of different meaning may average the pattern away. "No autocorrelation" always means "none on average over *these* neighbours".

</details>

## 3. An impossible p-value

A paper reports: "Moran's $I=0.21$, permutation test with 199 permutations, one-sided p-value 0.048." How can you tell without the data that something is wrong? Suppose the p-value is in truth close to 0.05. How much would it vary from run to run, and how many permutations bring the standard error down to 0.002?

<details>
<summary>Solution</summary>

The p-value is $(R+1)/200$ with a whole number $R$. Possible values are 0.045 and 0.050, but not 0.048, which would need $R=8.6$. Either the number of permutations is wrong, or the p-value comes from another method.

With the true value 0.05 the standard error is $\sqrt{0.05\cdot0.95/199}=0.015$. The next run may give 0.03 or 0.07. For 0.002 one needs $0.05\cdot0.95/0.002^2=11{,}875$ permutations. For a map of ordinary size that takes a few seconds, so there is no reason to let the random numbers decide on which side of 0.05 the result falls.

</details>

## 4. A very smooth map

An agency has 20 stations. It interpolates their readings to a grid of 10,000 cells, calculates Moran's $I=0.99$ for the grid with a p-value of 0.001, and writes: "The pollution is strongly clustered." What is wrong? What would you do?

<details>
<summary>Solution</summary>

The interpolation made the likeness. It gives neighbouring cells nearly the same mixture of the same stations. Twenty *random numbers* treated in this way would also yield an $I$ close to 1.

The p-value answers the question whether 10,000 values were dealt out at random. They certainly were not, but we knew this before, since we calculated them from 20 numbers. The size of the sample is 20.

Calculate $I$ from the 20 readings, with weights that fit the positions of the stations. If a test on the grid is wanted, shuffle the *readings* among the stations, interpolate each time anew, and compare the 0.99 with these maps.

</details>

## 5. The better satellite

A square region is warm in the western half and cool in the eastern half, nothing else. A satellite sees it as $n$ by $n$ cells, with $n$ even. Find Moran's $I$ for neighbours with a common side. An old satellite had $n=8$, the new one has $n=32$. Has the autocorrelation become stronger?

<details>
<summary>Solution</summary>

As in problem 2, $I$ is the mean of the signs. There are $2n(n-1)$ links, and only the $n$ links across the middle join a warm and a cool cell. Each of them turns a $+1$ into a $-1$, so

```math
I=1-\frac{2n}{2n(n-1)}=1-\frac1{n-1} .
```

This is 0.86 for $n=8$ and 0.97 for $n=32$. The region has not changed. A finer grid has more pairs within the halves and relatively fewer at the border, and "neighbour" now means a smaller distance.

Any map with large patches approaches 1 if one only cuts it finely enough. Values of $I$ can be compared only for the same cells and the same weights. If the resolution differs, compare the likeness at equal *distances in kilometres*.

</details>

## 6. Thirty clusters

A map of 200 districts has 30 local statistics with p-values below 0.05. "By chance we would expect 10, with a standard deviation of 3.1. Thirty are more than six standard deviations above that, so the clusters are real." Check the numbers. Which assumption is hidden here? Imagine as an extreme that the districts form 20 groups of ten whose tests always succeed or fail together.

<details>
<summary>Solution</summary>

For independent tests the mean is $200\cdot0.05=10$ and the standard deviation $\sqrt{200\cdot0.05\cdot0.95}=3.08$. The calculation is right, but tests of neighbouring districts share their data and are not independent.

In the extreme case there are only 20 tests, each counting ten times. The mean is still 10, because means add up whether or not there is dependence. The standard deviation is $10\sqrt{20\cdot0.05\cdot0.95}=9.7$. Thirty or more marked districts need at least three of the 20 groups, and this has the probability 0.075.

The truth lies between the extremes, and nobody knows where. One can find out by shuffling the values over the whole map, counting the marked districts each time, and comparing the 30 with these counts.

</details>

## 7. Everybody is a neighbour

Somebody chooses so wide a distance band that all $n$ places are neighbours of each other. Show that Moran's $I$ is then the same for every map. Find the value, and also that of Geary's $C$. What follows for the choice of a band?

<details>
<summary>Solution</summary>

The sum over all ordered pairs of different places is

```math
\sum_{i\neq j}z_iz_j=\Bigl(\sum_iz_i\Bigr)^2-\sum_iz_i^2=-\sum_iz_i^2 .
```

There are $S_0=n(n-1)$ such pairs, so $I=\frac n{n(n-1)}\cdot(-1)=-\frac1{n-1}$, whatever the values are. This is the expectation under random dealing, and here it is reached by every single arrangement. Shuffling changes nothing, and the p-value is 1.

Likewise the mean of $\frac12(x_i-x_j)^2$ over all pairs is exactly the variance $s^2$, so $C=1$.

A wide band thus does not make the test safer. The more pairs count as neighbours, the closer $I$ is pulled to $-1/(n-1)$, and in the end the statistic compares the map with itself. A useful band is short compared with the size of the map.

</details>

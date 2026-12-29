# Spatial Weights

The town from the [previous note](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_data_and_distance.md) has nine districts, A to I, and on a hot evening its centre E has 31 °C. The mean of the town is 27 °C. Does E lie in a warm neighbourhood or in a cool one?

Four districts share a side with E. Their mean is $(25+28+26+31)/4=27.5$ °C, a little warmer than the town. If we also count the four districts that touch E at a corner, the mean is 26.5 °C, a little cooler. The temperatures are the same. Only the word *neighbour* has changed.

Statistics about neighbours therefore begin with a decision, and this decision is written down as a table of numbers, the *weight matrix* $W$. The formulas of the following notes all contain it.

## Neighbours as a matrix

Give every ordered pair of districts a number $w_{ij}$ that says how much district $j$ counts in the neighbourhood of district $i$. Row $i$ belongs to the district whose neighbourhood we describe, column $j$ to the one that contributes. The simplest numbers are 1 for neighbours and 0 for all others. The diagonal is 0, because we want to compare a district with its surroundings and not with itself.

![Left and middle: the links between the nine districts if a common side counts, and if a corner counts too. Right: the nine by nine matrix for common sides, with weights one half, one third and one quarter](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_weights_graph.svg)

Two rules are common for areas, and both are named after chess pieces. For *rook* neighbours a common side is needed, for *queen* neighbours a common corner is enough. On our square map the first rule gives 12 links and the second 20. On a map of real municipalities, where usually three borders meet in a point, the two hardly differ.

Now let $x_1,\ldots,x_n$ be the values of the districts. The *spatial lag* of district $i$ is

$$
(Wx)_i=\sum_jw_{ij}x_j ,
$$

the product of row $i$ with the list of values. With weights 0 and 1 it is the sum over the neighbours, for E $25+28+26+31=110$.

## Sum or mean

![Three maps: the temperatures, the sums over the neighbours, which are largest in the centre and smallest in the corners, and the means of the neighbours](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_weights_lag.svg)

The map of the sums shows hardly more than the number of neighbours. The corner A has 53 and the centre 110, but nobody would call the surroundings of E twice as hot. For temperatures we want the mean. We get it by dividing each row by its sum, so that all rows add up to 1:

$$
w_{ij}^\ast=\frac{w_{ij}}{\sum_kw_{ik}} .
$$

This is called *row standardisation*. The right panel of the first figure shows the result: a corner gives each neighbour the weight 1/2, an edge district 1/3 and the centre 1/4. The lag of A becomes $\frac12\cdot25+\frac12\cdot28=26.5$. It is a mean, so it always lies between the smallest and the largest value of the neighbours.

```python
import numpy as np

heat = np.array([24, 25, 23, 28, 31, 26, 30, 31, 25])          # A to I
row, column = np.divmod(np.arange(9), 3)
steps = abs(row[:, None] - row) + abs(column[:, None] - column)
W = (steps == 1).astype(float)                                 # common side
W_mean = W / W.sum(axis=1, keepdims=True)
print(W @ heat)
print((W_mean @ heat).round(1))
```

```text
[ 53.  78.  51.  85. 110.  79.  59.  86.  57.]
[26.5 26.  25.5 28.3 27.5 26.3 29.5 28.7 28.5]
```

The sum is not always the wrong choice. If the neighbours are sources of noise or of infection, four of them do more than two, and a mean would hide that. The two versions answer two questions: what are my neighbours like, and how much reaches me from them?

Dividing the rows has consequences that are easily overlooked.

The matrix is no longer symmetric. A counts 1/3 in the row of B, but B counts 1/2 in the row of A. The map is as symmetric as before, only the numbers are not. (Its eigenvalues are still real numbers, because $W$ was symmetric and $W^\ast$ differs from a symmetric matrix only by a rescaling of rows and columns. This will matter in [regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_regression.md).)

The mean is not preserved either. The temperatures have the mean 27, the nine lags have 27.43. The centre enters four of the lags, with the weights $4\cdot\frac13=1.33$ altogether, a corner only two with $2\cdot\frac13=0.67$. Since E is hot, the mean goes up. So the lag is not just a smoothed copy of the map.

## Points instead of areas

Nine thermometers have no common borders. Here distance must decide, and there are two simple rules.

![The nine thermometers with three sets of links: within 1 km, where two of them have none; within 1.5 km; and arrows from each to its two nearest](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_weights_points.svg)

The *distance band* calls two points neighbours if they are at most $d_0$ apart. This fits a process with a known reach, such as noise or the flight of an insect. The reach is then the same everywhere, but the number of neighbours is not. With $d_0=1$ km thermometer 5 has four neighbours, and thermometers 1 and 9 have none. Such points are called *islands*.

The other rule takes the $k$ *nearest neighbours*. Everybody has the same number of them, and islands cannot occur. In exchange the distance varies. In a city the fifth neighbour may be 200 metres away and in the country 20 kilometres. The relation is also one-sided. Thermometer 9 looks to 8 and 6, but nobody looks to 9, while 5 is chosen five times. If a symmetric matrix is needed, one can link two points if either has chosen the other, or only if both have. The second rule makes islands again, here of 3 and 9.

Instead of a yes or no the weight can fall with the distance, for example $w_{ij}=d_{ij}^{-\alpha}$. Of two neighbours at 1 and 2 km the nearer one then gets 2/3 of the weight for $\alpha=1$ and 4/5 for $\alpha=2$.

Three practical traps belong to distances. If two instruments stand on the same mast, $1/d$ is infinite. Average them, or decide on a smallest distance, but first find out whether the coordinates were merely rounded. In a band rule written as $0<d\leq d_0$ the same pair silently does not count as neighbours. And units matter: changing from kilometres to metres divides all $1/d$ by 1000, which row standardisation cancels, but a threshold of 1 that nobody converts turns every point into an island.

Weights need not come from geometry at all. One can use the length of the common border, the number of commuters, or the direction of a river, where the upper station affects the lower one and not the reverse. The question is always what connects two places in the process at hand.

## Places without neighbours

The row of an island contains only zeros. It cannot be divided by its sum, and its lag is 0. In a list of temperatures this 0 looks like frost. In a list of deviations from the mean it looks like a perfectly average neighbourhood. In truth nothing is known.

One can enlarge the band until every point has a neighbour. For our thermometers 1.2 km suffices. But in the simulated example below, with 100 stations, a band of 1 km leaves 7 islands, and the last one disappears only at 2 km, where a station has 10 neighbours on average. One remote station should not decide what "near" means for all others. The alternatives are to give islands their nearest neighbour, to leave their rows at zero and say so, or, with a reason, to leave them out.

A map can also fall into several parts without links between them, like the towns of an archipelago. That may be quite right. One should only know it, because no statistic built on $W$ will then compare the parts.

## How much depends on the choice

*Moran's I*, the subject of the [next note](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_autocorrelation.md), is a single number that is large if neighbours are alike. The last column says how often the nine temperatures, dealt out at random to the districts, would give a value at least as large.

| neighbours | value for E | Moran's I | p-value |
|---|--:|--:|--:|
| common side, sum | 110 | 0.32 | 0.034 |
| common side, mean | 27.5 | 0.32 | 0.044 |
| side or corner, sum | 212 | 0.05 | 0.13 |
| side or corner, mean | 26.5 | 0.06 | 0.14 |
| all others, weights $1/d$, mean | 26.7 | −0.02 | 0.07 |

With one rule the town seems to have a pattern, with the other it is hard to tell. This does not mean that one of them is wrong. The town has a cool north and a hot south-west, and corner neighbours reach further across the border between the two. Values of $I$ for different matrices are not even on the same scale. With common sides the largest possible value on this map is 0.53, with corners only 0.32. So one cannot conclude from 0.32 and 0.05 alone that the pattern is six times weaker.

A larger map shows what is behind this. On the left are 100 simulated stations in a region of 10 by 10 km, with warm and cool patches of a few kilometres.

![Left: 100 stations with simulated values that form patches. Right: Moran's I falls from 0.67 for neighbours within 1 km to about zero beyond 5 km, while the range of patternless maps narrows](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_weights_scale.svg)

If only stations within 1 km are neighbours, $I=0.67$. With 3 km it is 0.18, and beyond 5 km nearly zero. As the band grows, more and more pairs from different patches are called neighbours, until everybody is a neighbour of nearly everybody. Each threshold asks at its own scale. The curve is more informative than any of its points.

It is also a temptation. We drew 4,000 maps without any pattern and tested each of them at the 5 percent level with all 15 thresholds. A single threshold gave a false alarm in 5 percent of the maps, as it should. The best of the 15 gave one in about 20 percent. So choose $W$ from what is known about the process before looking at the result, show the plausible alternatives, and do not report only the one with the smallest p-value. (More on this in the note on [multiple comparisons](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md).)

## Check the matrix before using it

A wrong matrix causes no error message. The worst mistake is a different order of the rows. Suppose the weights are in the order A to I, but the table of temperatures has been sorted by value. The product $Wx$ still gives nine numbers. They now describe a town in which the temperature rises steadily from A to I, and Moran's I jumps from 0.32 to 0.55, close to the largest possible value of 0.59. Sorting has invented a pattern. If the order of the values is changed, the rows *and* the columns of $W$ must be changed in the same way. Join by the names of the places, never by their position in a file.

So look at the matrix as at any other data: Are the names in the same order? Is the diagonal zero? What are the smallest and largest numbers of neighbours, and who has none? How long is the longest link? Do the rows add up to 1, if they should? A map with the links drawn in answers most of this at a glance. And in the report, "we used spatial weights" is not enough. Say which rule, which threshold or $k$, which standardisation, and what was done with islands.

## What the matrix is not

The weights look like correlations between places, but they are not. A covariance matrix has variances on its diagonal, and ours has zeros. The mistake would be noticed at once: for two districts that are each other's only neighbour,

```math
W=\begin{bmatrix}0&1\\1&0\end{bmatrix},
```

the "variance" of the difference of the two values would be $0+0-2\cdot1=-2$.

The same matrix plays three different parts in the next notes. In Moran's I it only *describes* which values are compared. In the spatial error model it spreads *disturbances* from one place to the next, and a proper covariance results from that. In the spatial lag model it lets the *outcome* of one place act on its neighbours. The geography supplies the links. What travels along them is an assumption of the model, and it has to be argued separately.

## Questions

**1.** Two researchers study infections per district. One takes the sum of the cases in neighbouring districts, the other the mean of the infection rates there. When do they come to different conclusions?

<details>
<summary>Answer</summary>

When the number or the size of the neighbours differs. A district with eight neighbours of average rate has a large sum and an average mean. If infection comes with every contact across a border, the sum describes the danger better. If the question is whether the surroundings are more affected than usual, the mean of the rates does, preferably weighted by population. The matrix is a part of the hypothesis.

</details>

**2.** Let only the centre E have the value 1 and all others 0, and use the means of the side neighbours. What are $W^\ast x$, $W^\ast W^\ast x$ and the third lag? Does repeated averaging smooth the map?

<details>
<summary>Answer</summary>

The first lag is 1/3 in B, D, F and H and 0 elsewhere. The second is 1/3 in the corners *and in E*, and 0 in the edge districts. The third equals the first, and so it goes on for ever. Colour the map like a chessboard, and every step leads from one colour to the other, so the value returns to E and is never spread evenly. The second lag is thus not "the neighbours of second order", since it contains the way back. If each district keeps half of its value in each step, the map does settle, at 1/6 everywhere. This is not the mean 1/9, because E has more links than the others.

</details>

**3.** Someone uses the four nearest neighbours to study the noise of wind turbines in a region with a dense coast and an empty inland. What would you object?

<details>
<summary>Answer</summary>

Noise has a reach of a few kilometres. On the coast the four nearest turbines may cover only a part of those within reach, and inland the fourth may be 30 km away and inaudible. A distance band says what is meant. Turbines without neighbours are then no defect of the matrix but the correct statement that nobody else is heard there. And the sum fits better than the mean, or a weight that falls with the distance.

</details>

**4.** For a symmetric matrix of zeros and ones, one can write the sum of all lags as $\sum_id_ix_i$, where $d_i$ is the number of neighbours of $i$. Show this, and check it with the town.

<details>
<summary>Answer</summary>

$\sum_i\sum_jw_{ij}x_j=\sum_jx_j\sum_iw_{ij}$, and the inner sum is the number of rows in which $j$ appears, which is $d_j$ by symmetry. In the town the corners count twice, the edges three times and the centre four times: $2\cdot102+3\cdot110+4\cdot31=658$, and $53+78+51+85+110+79+59+86+57=658$. A place with many links has much influence on everything that is calculated from $Wx$.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/spatial_statistics/spatial_weights.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/spatial_weights.ipynb).

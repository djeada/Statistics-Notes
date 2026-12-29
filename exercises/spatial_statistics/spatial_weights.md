# Spatial Weights: Exercises

These problems belong to the note [Spatial Weights](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_weights.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/spatial_weights.ipynb).

## 1. Four villages on a road

Four villages lie along a road and have 10, 20, 40 and 30 guest beds (invented). Neighbours on the road count as neighbours. Write down $W$ with zeros and ones, calculate the lag as a sum and as a mean, and compare the mean of the second lag with the mean of the values.

<details>
<summary>Solution</summary>

```math
W=\begin{bmatrix}0&1&0&0\\1&0&1&0\\0&1&0&1\\0&0&1&0\end{bmatrix}
```

The sums are 20, 50, 50, 40. The rows add up to 1, 2, 2, 1, so the means are 20, 25, 25, 40.

The values have the mean 25 and the lags 27.5. The two inner villages are neighbours of two others and one of them has the largest value. At the ends of the road a single neighbour gets the whole weight, so the 40 counts fully in the lag of the last village and half in that of the second.

</details>

## 2. Kings and rooks

A region is divided into squares like a chessboard, 8 by 8. How many links are there if a common side counts, and how many if a corner is enough? How many neighbours has a square on average? For which share of the squares are some neighbours missing, and why is this share a problem?

<details>
<summary>Solution</summary>

In each of the 8 rows there are 7 links side by side, and the same holds for the columns. That makes $2\cdot8\cdot7=112$. Each of the $7\cdot7=49$ inner crossings adds two diagonal links, so with corners there are $112+98=210$.

Every link gives a neighbour to two squares. The averages are $224/64=3.5$ and $420/64=6.6$, not 4 and 8, because 28 of the 64 squares (44%) lie on the border.

The land does not end at the border of the study, only the data do. For nearly half of the squares the lag describes just a part of the true surroundings. Dividing by the number of neighbours hides the gap and does not fill it. If possible, collect data in a strip around the region and use them only as neighbours.

</details>

## 3. Near and less near

Three stations around a house measure fine dust: 60 units at a distance of 0.5 km, 50 at 1 km and 20 at 4 km. Calculate the weighted mean with the weights $1$, $1/d$ and $1/d^2$. What changes if the distances are given in metres?

<details>
<summary>Solution</summary>

With equal weights the mean is $130/3=43.3$. With $1/d$ the weights are 2, 1 and 0.25, and the mean is $(120+50+5)/3.25=53.8$. With $1/d^2$ they are 4, 1 and 0.0625, and the mean is $291.25/5.0625=57.5$.

The higher the power, the more the nearest station decides alone. The power is an assumption about how fast the influence falls, and here it changes the result by 14 units.

In metres all weights $1/d$ become 1000 times smaller and all weights $1/d^2$ a million times. After the division by their sum nothing has changed. Without the division the lag would be smaller by these factors, and a coefficient estimated with it larger by the same factors.

</details>

## 4. Who looks at whom?

Four farms lie on a straight road at 0, 1, 3 and 7 km. Find the nearest neighbour of each. Which links remain if one counts a link when *either* farm has chosen the other, and which if *both* have? Compare with a band of 2 km. Which band leaves no island?

<details>
<summary>Solution</summary>

The first and the second farm choose each other. The third chooses the second (2 km, against 4 km to the fourth), and the fourth chooses the third.

With "either" there are three links, 1-2, 2-3 and 3-4, and the road is connected. With "both" only 1-2 remains, and farms 3 and 4 are islands. The band of 2 km gives 1-2 and 2-3 and leaves farm 4 alone.

A band has to reach 4 km to include the last farm. Then the first three farms are all neighbours of each other. One remote farm has changed what "near" means for the others. Before choosing, ask what travels along the road. If it is a plant disease that reaches 2 km, farm 4 is an island in reality, and the matrix should say so.

</details>

## 5. The rate next door

A district has two neighbours: a city with 100,000 workers and 4% unemployment, and a village with 5,000 workers and 20%. A report says: "Unemployment in the surroundings is 12%." Is this right? When would you defend the number?

<details>
<summary>Solution</summary>

The 12% is the row-standardised lag, the mean of the two *rates*. It treats the city and the village alike. Among the workers in the surroundings $4000+1000=5000$ of 105,000 are unemployed, which is 4.8%. As a sentence about people the report is wrong by more than a factor of two.

For this purpose the weights should be proportional to the number of workers. They are still zero for places that are not neighbours, and each row still adds up to 1.

The 12% can be defended if the districts themselves are the subject, for instance if one asks whether local governments copy each other's policy. Then a village council is one neighbour just like a city council. But the rate of a small place also scatters more, and the plain mean gives this noise the full weight.

</details>

## 6. A perfectly average neighbourhood

In an analysis with the deviations from the mean, seven of 100 stations have a lag of exactly 0. The author writes: "The surroundings of these seven stations are perfectly average." What do you suspect, and how do you check it?

<details>
<summary>Solution</summary>

A mean of measured deviations is hardly ever *exactly* zero. Seven such cases point to seven islands, rows of $W$ without any neighbour. Their lag is an empty sum, and it says nothing about the surroundings.

Look at the row sums of $W$. If they are 0 for these seven stations, the suspicion is confirmed. A histogram of the numbers of neighbours, made before the analysis, would have shown it.

The mistake is not harmless. In a plot of the lag against the value, the seven points lie on the horizontal axis and pull the slope towards zero. The report should say how many stations have no neighbour within the band, and what was done with them.

</details>

## 7. Down the river

Stations 1, 2 and 3 follow each other down a river, and a side river with station 4 joins between 2 and 3. Let $w_{ij}=1$ if the water flows from $j$ directly to $i$. Which entries of $W$, $W^2$ and $W^3$ are not zero, and what do they mean? What is different if the links are made symmetric?

<details>
<summary>Solution</summary>

In $W$ the entries $w_{21}$, $w_{32}$ and $w_{34}$ are 1. Station 1 and station 4 have no neighbour above them, so their rows are empty. Here this is no defect. It says that they are sources.

An entry of $W^2$ is $\sum_kw_{ik}w_{kj}$ and counts the ways from $j$ to $i$ in two steps. There is one, from 1 over 2 to 3. $W^3$ is zero, because no way has three steps. Whatever enters the river has left the system after two steps.

With symmetric links there are always ways back. The diagonal of $W^2$ is then 1, 2, 2, 1, the number of neighbours of each station, and no power of $W$ is ever zero. A poison would travel upstream in such a model. The direction belongs in the matrix if the process has one.

</details>

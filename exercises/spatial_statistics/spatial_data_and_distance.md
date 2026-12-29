# Spatial Data and Distance: Exercises

These problems belong to the note [Spatial Data and Distance](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_data_and_distance.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/spatial_data_and_distance.ipynb).

## 1. Two decimals

To protect the patients, a hospital in Oslo (60° N) rounds the coordinates of their homes to two decimals of a degree. How large is the area that ends up at the same point? How far from the point can a home be? Can one still say in which district of 1 km width a patient lives, and how many decimals would keep the error below 10 m?

<details>
<summary>Solution</summary>

A hundredth of a degree of latitude is 1.112 km. A hundredth of a degree of longitude is $1.112\cos60^\circ=0.556$ km. So the homes come from a rectangle 1.1 km high and 0.56 km wide. The farthest ones sit in its corners, at a distance of

```math
\sqrt{0.556^2+0.278^2}=0.62\text{ km} .
```

That is too coarse for districts of 1 km. Many patients would end up next door. Each further decimal makes the error ten times smaller: 62 m with three, 6 m with four. But four decimals are enough to find the house, which is what the hospital wanted to avoid.

</details>

## 2. Halfway around the world

Two weather stations in Fiji lie at 17° S, one at 179.9° E and the other at 179.8° W, stored as $179.9$ and $-179.8$. A program finds the difference of the longitudes, multiplies it by $111.2\cos17^\circ$, and reports the distance and the mean longitude of the two. What does it report, and what is right? Does the haversine formula need a repair?

<details>
<summary>Solution</summary>

The program calculates a difference of 359.7° and a distance of 38,251 km, almost once around the earth. The mean longitude is 0.05°, a point in the South Atlantic. In truth the stations are 0.3° or 31.9 km apart, and their middle lies near 180°.

The haversine formula is safe. It uses the longitudes only in $\sin^2(\Delta\lambda/2)$, and $\sin^2(179.85^\circ)=\sin^2(0.15^\circ)$. The mean is not safe in any formula that averages the angles. Add 360 to the negative longitudes first, or average the direction vectors.

Data from Europe never show this mistake, so it can sit in a program for years.

</details>

## 3. A perfect correlation

Four blocks form a square. Their temperatures (°C) and green areas (in units of 10 percentage points) are

| | west | east |
|---|---|---|
| north | 21 and 5 | 23 and 1 |
| south | 27 and 4 | 29 and 3 |

One clerk averages the two rows, another the two columns. Which correlations do they find? How much of the variance of the temperature (divided by $n$) does each of them keep?

<details>
<summary>Solution</summary>

The rows have the temperatures 22 and 28 and the green areas 3 and 3.5. More green goes with more heat, and the correlation is $+1$. The columns have 24 and 26 with 4.5 and 2, and the correlation is $-1$.

Neither says anything. Two points always lie on a line, so with two units a correlation is $+1$ or $-1$. For the four blocks it is $-0.11$. Before you admire a high correlation of averages, count the units.

The variance of the four temperatures is 10. The row means keep 9 of it and the column means 1. The rest, 1 and 9, has disappeared inside the units.

</details>

## 4. The lake

A census tract has 1,000 residents and an unemployment rate of 8%. A new border gives 30% of its area to the northern district. How many residents and which rate would you pass on? Then you learn that a lake covers 20% of the tract, all of it in the northern part. What changes?

<details>
<summary>Solution</summary>

Divided by area, 300 residents go north. This assumes that people are spread evenly over the tract, and nobody lives on a lake. Of the 80% that are land only 10% lie in the northern part, one eighth. So 125 residents is the better estimate.

The rate is not divided. Counts are split between the parts, while a rate is copied: 8% here and 8% there. That assumes that both parts resemble the whole, and the data of the tract cannot test it.

</details>

## 5. Hot spots that vanish

On a hot afternoon the temperature at a random place in a city is normally distributed with the mean 30 °C and the variance 16. A satellite reports averages over squares of 1 km, which are normal with the same mean and the variance 9. Which share of the places is above 38 °C, and which share of the squares? A newspaper concludes that thermometers exaggerate. Is it right? How much of a square with the average 36 °C is above 38?

<details>
<summary>Solution</summary>

For the places $z=8/4=2$ and the share is 2.3%. For the squares $z=8/3=2.67$ and the share is 0.4%, six times less.

No, both are right. The missing variance of $16-9=7$ is the average variance *within* a square. A hot car park and the river next to it end up in the same number. "The share of the city above 38 °C" has no meaning until one says over what area the temperature is averaged.

If the values within a square are normal with the variance 7, the share above 38 in a square with the average 36 is $P(Z>2/\sqrt7)=0.22$. The map shows a harmless 36, and more than a fifth of the ground lies above the limit. For people on the street, the small support counts.

</details>

## 6. Where should the ambulance stand?

Three villages with 100, 100 and 300 residents lie on a road at 0, 2 and 10 km. Where should an ambulance stand if (a) the mean way to a resident, (b) the mean *squared* way, or (c) the longest way is to be as small as possible? Which would you choose?

<details>
<summary>Solution</summary>

(a) In the large village. Moving the ambulance 1 km towards the others would shorten the way to 200 residents and lengthen it for 300. The best place is the weighted *median*, and the mean way is $(100\cdot10+100\cdot8)/500=3.6$ km.

(b) At the weighted *mean*, $(0+200+3000)/500=6.4$ km.

(c) In the middle, at 5 km, regardless of how many people live where. No way is longer than 5 km, but the mean way is 4.6 km.

The distances are the same each time. What differs is the price of a long way. In the first solution the first village waits for 10 km. The rule "nobody farther than 8 km" allows every place from 2 to 8 km, and among these the mean way is shortest at 8, with 4.0 km. The limit itself is a political decision, not a statistical one.

</details>

## 7. How far is a street from itself?

A street is 1 km long. Two places in it at the distance $d$ have the covariance $\sigma^2(1-d)$. For the variance of the mean temperature of the whole street, a programmer represents the street by its midpoint and inserts $d=0$. What does he get, and what is right? Would the mean distance always be the correct replacement?

<details>
<summary>Solution</summary>

He gets $\sigma^2$, as if the whole street had a single temperature.

The variance of the mean is the average covariance over all pairs of places in the street. Two random places are more than $t$ apart with probability $(1-t)^2$, so their mean distance is $\int_0^1(1-t)^2dt=\frac13$ km. The average covariance is $\sigma^2(1-\frac13)=\frac23\sigma^2$. A third of the variance is lost by averaging, and the midpoint hides it.

The mean distance is the right replacement only because this covariance is a straight line. For $\sigma^2e^{-d}$ the average over all pairs is $2e^{-1}\sigma^2=0.736\sigma^2$, while the mean distance gives $e^{-1/3}\sigma^2=0.717\sigma^2$. In general one has to average the covariances, not the distances.

</details>

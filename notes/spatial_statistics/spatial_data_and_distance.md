# Spatial Data and Distance

On a hot evening a town of 3 by 3 kilometres measures two things in each of its 36 blocks: the share of green area and the air temperature. (Town and numbers are made up.) Are green places cooler?

One clerk takes the 36 blocks and finds the correlation $-0.47$. A second takes the averages of the nine districts and finds $-0.78$. A third averages over the six rows of the map from north to south and finds $-0.95$. Nobody has made a mistake.

A number on a map belongs to a place of a certain size and shape. Change the size or the shape, and you have another variable with another correlation. This note is about what has to be settled before the first formula: what a dot on the map stands for, how far apart two dots are, and what area a value describes.

## The same dots, three meanings

![Three maps of the town: nine thermometers with their readings, crosses for ambulance calls, and nine square districts coloured by mean temperature](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_data_and_distance_objects.svg)

On the left, somebody chose nine places and hung up thermometers. The places are fixed and the readings are random. Between the thermometers there is a temperature too, only nobody has read it. Such *point-referenced* data are the subject of [geostatistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/geostatistics.md) and [kriging](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/kriging.md).

In the middle, each cross is a place where an ambulance picked up a patient. Here the places themselves are random, and so is their number. An empty spot is not a missing value but information. This is a *point pattern*, and it is treated in the [note on point processes](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/point_processes.md).

On the right, each value belongs to a whole district. These are *areal* data, and a satellite image with its pixels is of the same kind. People often draw such a value as a dot in the middle of the district, and then the map looks like the first one. But no thermometer hangs there. The questions about areal data are how [neighbours](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_weights.md) are defined and whether [neighbours are alike](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_autocorrelation.md).

Two warnings belong here, because no later calculation can repair them.

The first concerns who chose the places. The mean of all 36 blocks is 27 °C. If thermometers had been hung only where people complain about the heat, at the three red dots, their mean would be 30.7 °C. Exact coordinates do not help against a choice of places that depends on the values.

The second concerns rates. Suppose 1 percent of the residents of every district fall ill. In a district with $n$ residents the observed rate still varies, with the standard deviation $\sqrt{p(1-p)/n}$. That is 0.44 percentage points for 500 residents and 0.04 for 50,000. On a map of rates the smallest districts will therefore show the highest and the lowest values even if there is nothing to see. Keep the counts and the populations, not only the rates. A Poisson regression of the counts with the logarithm of the population as a fixed term (an *offset*) uses both.

## Degrees are not kilometres

Coordinates mean nothing without a *coordinate reference system*, which says how numbers become places. Longitude and latitude are angles. Berlin lies near 52.5° N, 13.4° E and Warsaw near 52.2° N, 21.0° E. Pythagoras gives $\sqrt{0.3^2+7.6^2}=7.61$, but 7.61 what?

Take the earth as a sphere with the radius $R=6371$ km. One degree along a great circle, for example one degree of latitude, is

$$
\frac{2\pi\cdot6371}{360}=111.2\text{ km} .
$$

A degree of longitude is that long only at the equator. The circle of latitude $\phi$ has the radius $R\cos\phi$, so one degree on it measures $111.2\cos\phi$ km. This is 78.6 km at 45°, 67.7 km in Berlin and 55.6 km in Oslo at 60°.

![Left: the length of a degree of longitude falls from 111 km at the equator to zero at the pole. Right: around Berlin, all places within 200 km form an ellipse in degrees, much wider than a circle of 1.8 degrees](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_data_and_distance_degrees.svg)

Multiplying 7.61 by 111.2 gives 846 km from Berlin to Warsaw. The right answer is 517 km. If we shrink the east-west part first, we get close:

$$
111.2\cdot\sqrt{0.3^2+(7.6\cos52.35^\circ)^2}=517\text{ km} .
$$

The right panel shows what the error does to a rule such as "all stations within 200 km". A circle drawn in degrees misses the places in the east and west.

For a town or a region one *projects* the coordinates onto a plane and gets metres. The points $(500000, 5700000)$ and $(500300, 5700400)$ are then $\sqrt{300^2+400^2}=500$ m apart. But no flat map can keep all areas, angles and distances of a sphere, and metres on paper need not be metres on the ground. The projection of most web maps stretches every length by $1/\cos\phi$, which is a factor of 1.64 in Berlin. The question is therefore not whether the data are projected, but whether the projection suits this region and this measurement.

## The distance on the globe

For large regions we leave the plane and calculate on the sphere. The shortest path between two points on it is an arc of a great circle. If the arc covers the angle $c$, seen from the centre of the earth, its length is $Rc$. So we need the angle between two directions, and for that there is the dot product.

The point with latitude $\phi$ and longitude $\lambda$ lies in the direction

$$
v=(\cos\phi\cos\lambda,\enspace\cos\phi\sin\lambda,\enspace\sin\phi) .
$$

For two such vectors of length 1 the dot product is the cosine of the angle between them. With $\cos\lambda_1\cos\lambda_2+\sin\lambda_1\sin\lambda_2=\cos(\lambda_2-\lambda_1)$ we get

$$
\cos c=\sin\phi_1\sin\phi_2+\cos\phi_1\cos\phi_2\cos\Delta\lambda ,\qquad\Delta\lambda=\lambda_2-\lambda_1 .
$$

This is already the answer, but not a good one for a computer. If the two points are close, $\cos c$ is almost 1, and the difference from 1 is lost in rounding. For two points 10 cm apart the formula gives 13 cm.

The cure is to replace each cosine by a squared sine, with $\cos u=1-2\sin^2(u/2)$. First do it for $\Delta\lambda$. The terms without the sine combine to $\cos(\phi_2-\phi_1)$:

$$
\cos c=\cos\Delta\phi-2\cos\phi_1\cos\phi_2\sin^2\frac{\Delta\lambda}2 .
$$

Now do it for $c$ and $\Delta\phi$. The ones cancel, and after dividing by $-2$ there remains

$$
\sin^2\frac c2=\sin^2\frac{\Delta\phi}2+\cos\phi_1\cos\phi_2\sin^2\frac{\Delta\lambda}2 .
$$

This is the *haversine formula*. Call the right side $h$. Then the distance is $d=2R\arcsin\sqrt h$. Nothing is subtracted from 1 any more, and two points 10 cm apart come out as 10 cm. For small angles each sine is nearly the angle itself, and we are back at $d^2\approx R^2(\Delta\phi^2+\cos^2\phi\Delta\lambda^2)$, the shrunk Pythagoras from above.

```python
import numpy as np

def great_circle(lat1, lon1, lat2, lon2, R=6371):
    lat1, lon1, lat2, lon2 = np.radians([lat1, lon1, lat2, lon2])
    h = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 2 * R * np.arcsin(np.sqrt(min(h, 1)))

print(round(great_circle(52.5, 13.4, 52.2, 21.0), 1))
```

```text
517.0
```

The angles must be in radians, and the `min` protects against a rounding error for points on opposite sides of the earth. How good is the sphere? The real earth is flattened. A degree of latitude measures 110.6 km at the equator and 111.7 km at the poles, so expect errors of up to about half a percent. Where that matters, use the geodesic of an ellipsoid, for example with [GeographicLib](https://geographiclib.sourceforge.io/html/python/geodesics.html).

## Which distance does the process know?

A correct distance can still be the wrong one. Two houses face each other across a river, 500 m apart, but the next bridge makes it 6 km by car. For noise the 500 m count, for the ambulance the 6 km, or better the minutes, since 10 km on a motorway and 10 km through the old town are not the same. A pollutant follows the river, and two sites on different tributaries may have no connection at all, however close they are. Animals and seeds cross a forest more easily than a motorway, and ecologists speak of *resistance distance*.

Even in open country directions can differ. If the wind blows from the west, a plume may reach twice as far to the east as to the north. One then measures with a different scale $a_x$ or $a_y$ in each direction,

$$
d=\sqrt{\left(\frac{\Delta x}{a_x}\right)^2+\left(\frac{\Delta y}{a_y}\right)^2} ,
$$

and with $a_x=2$ and $a_y=1$ two kilometres along the wind count as much as one across it. This is called *anisotropy*.

The choice travels through everything that follows. It decides who is a neighbour, how fast a covariance falls, and which places count as far enough away for an honest [validation](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_validation.md).

There is one trap. A formula for the covariance that is valid for straight-line distances may break down for others. Four houses stand at the corners of a square pond with sides of 1 km. Let the covariance of two temperatures be $e^{-(d/2)^2}$. Along the shore, neighbours are 1 km apart and opposite houses 2 km. The contrast $Z_1-Z_2+Z_3-Z_4$ then has the variance

$$
4\bigl(1-2e^{-1/4}+e^{-1}\bigr)=-0.76 ,
$$

and a negative variance is nonsense. With the straight line of $\sqrt2$ km between opposite houses the same formula gives $+0.20$. So a new distance needs a covariance that is valid for it, not just a new number in the old formula.

## What a value stands for

The region over which a value is measured or averaged is its *support*. A thermometer has practically a point as its support, a satellite pixel a square kilometre, an admission rate a whole district. A pixel whose centre lies exactly on the thermometer still measures something else.

Averages vary less than their parts, but how much less depends on how alike the parts are. For $m$ values with variance $\sigma^2$ and correlation $\rho$ between any two of them, the mean has the variance

$$
\mathrm{Var}(\bar Z)=\frac{\sigma^2}m\bigl(1+(m-1)\rho\bigr) ,
$$

as derived in the [note on covariance](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/covariance.md). Four sensors in one street, each with variance 16 and with $\rho=0.75$, give a mean with variance $4\cdot3.25=13$, not 4. They are worth 1.2 independent sensors. If each instrument also has its own error with variance $\tau^2$, averaging reduces that part to $\tau^2/4$. Better instruments and more places are two different improvements.

For the average over an area $A$, $Z_A=\frac1{|A|}\int_AZ(s)\thinspace ds$, the sum over pairs of sensors becomes a double integral of the covariance $C(s,t)$ over pairs of points, $\mathrm{Var}(Z_A)=\frac1{|A|^2}\int_A\int_AC(s,t)\thinspace ds\thinspace dt$. A covariance that was fitted to thermometers therefore does not describe pixels.

In our town we can watch this happen.

![Two maps of the 36 blocks, green area and temperature, with the borders of the nine districts](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_data_and_distance_blocks.svg)

The variance of the 36 temperatures (divided by $n$) is 12.33. The nine district means have the variance 8.44, and the average variance inside the districts is 3.89. The two add up to 12.33, as they always do for districts of equal size. Averaging removes the inner part, and only that. If the blocks of a district had all been equal, nothing would have been lost.

## Where the borders run

Now back to the three clerks. The slope of the [regression line](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/simple_linear_regression.md) says how the temperature changes per 10 percentage points of green.

| unit | number | correlation | slope (°C) |
|---|--:|--:|--:|
| block | 36 | −0.47 | −0.76 |
| three blocks side by side | 12 | −0.51 | −0.88 |
| square district | 9 | −0.78 | −1.45 |
| row of the map | 6 | −0.95 | −1.60 |
| column of the map | 6 | −0.44 | −0.96 |
| quarter of the town | 4 | −0.66 | −1.17 |

Two things change the result: the size of the units (the *scale effect*) and, for rows and columns of the same size, the course of the borders (the *zoning effect*). Together they are called the *modifiable areal unit problem*, MAUP for short.

Why does it happen? Write the deviation of a block from the town mean as its deviation from the district mean plus that of the district mean from the town mean. Multiply out the sums of squares and products. The mixed terms vanish, because the deviations inside a district add up to zero. So both $S_{xx}$ and $S_{xy}$ split into a part inside and a part between districts, and the slope $S_{xy}/S_{xx}$ is a weighted average of two slopes. The weights are the shares of the variation in green, here 0.488 inside and 0.512 between:

$$
0.488\cdot(-0.04)+0.512\cdot(-1.45)=-0.76 .
$$

Inside the districts there is practically no relation. A block with a park is not cooler than the block next to it. But green districts are cooler than grey ones. In a real town this could mean that the air mixes over some hundred metres, so that the green of the whole neighbourhood counts. Redraw the borders, and part of the variation moves from inside to between or back. The correlation moves with it.

How far can it go? There are exactly 178,939 ways to divide the 36 blocks into nine connected districts of four blocks. We tried them all.

![Histogram of the correlations for all zonings, from minus 0.91 to minus 0.22, with the values for blocks and square districts marked, and maps of the two extreme zonings](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_data_and_distance_zonings.svg)

The correlation runs from $-0.91$ to $-0.22$, and 90 percent of the zonings lie between $-0.78$ and $-0.53$. All of them are averages of the same blocks. With borders chosen after a look at the data one could tell nearly any story, and electoral districts have been drawn in this way.

So "green areas are cooler" is an incomplete result. "Across the nine districts, 10 points more green go with a temperature lower by 1.5 °C" is a complete one. It does not say what happens when one block plants trees, and it says nothing about single persons either. To conclude from groups to their members is the *ecological fallacy*. The groups can even show the opposite of what holds in each of them (question 2, and the [lesson on Simpson's paradox](https://github.com/djeada/Statistics-Notes/blob/main/course/05-sampling-bias-and-simpson-s-paradox/theory.md)).

## Joining maps that do not match

Temperatures come in pixels, hospital admissions in districts, incomes in census tracts. To compare them we must bring them to common units, and the weights depend on the question.

Say a tenth of a district is hot, with 30 °C, and the rest has 20 °C. Weighted by area the district has $0.1\cdot30+0.9\cdot20=21$ °C. But 900 of its 1000 residents live in the hot tenth. Weighted by population it has $0.9\cdot30+0.1\cdot20=29$ °C. The first number describes the land, the second what people are exposed to, and only the second belongs next to a rate of heat strokes.

Rates are joined through their counts. One case among 10 people and nine among 990 make 10 among 1000, or 1.0 percent. The mean of the two rates, 10.0 and 0.9 percent, would be 5.5 percent, since it gives ten people as much say as 990.

Also ask what the counts count. Do the admissions refer to the home of the patients or to the hospital? Does a second stay count again? Do temperature and admissions refer to the same days?

## Where the map ends

Of the nine districts only the central one has neighbours on all sides in the data. More than half of the town, five ninths of its area, lies within 500 m of the border. The heat does not stop there, and neither do groundwater, commuters or wildlife. A district at the edge has neighbours that we do not see, and an ambulance call at the edge has nearby calls missing from the file. If such data can be had, include a strip around the study area. If not, say so.

Before a spatial method is applied, one should be able to answer in a sentence each: what is random here, in which coordinates and units, what area does a value describe, where does the map end and why there, what does "near" mean for this process, and about which units will the conclusion speak?

## Questions

**1.** Two places at 60° N lie on opposite sides of the earth, 180° of longitude apart. How long is the way along the circle of latitude, and how long is the shortest way?

<details>
<summary>Answer</summary>

Along the circle it is $180\cdot55.6$, about 10,000 km. The great circle runs over the pole. From 60° to the pole are 30 degrees, and down again another 30, so the way is $60\cdot111.2=6670$ km. The haversine formula agrees: $\Delta\phi=0$ gives $h=\cos^260^\circ=0.25$, hence $c=2\arcsin0.5=60^\circ$.

</details>

**2.** In each of two districts live 100 people. In A, 80 are exposed to noise and 16 of them sleep badly, as do 2 of the other 20. In B, 20 are exposed and 16 of them sleep badly, as do 56 of the other 80. What do you find inside the districts, and what with one pair of numbers per district?

<details>
<summary>Answer</summary>

Inside A the shares are $16/80=0.20$ and $2/20=0.10$, inside B $16/20=0.80$ and $56/80=0.70$. In both, bad sleep is 10 points more frequent among the exposed. The district numbers are 0.80 exposed and 0.18 sleeping badly for A, and 0.20 and 0.72 for B. The line through them has the slope $(0.72-0.18)/(0.20-0.80)=-0.9$, as if noise were good for sleep. B sleeps worse for some other reason. Neither calculation alone shows what noise causes.

</details>

**3.** The six rows of the map give a correlation of $-0.95$, the six columns only $-0.44$. Look at the maps. Where does the difference come from?

<details>
<summary>Answer</summary>

The town gets hotter and less green from north to south. Rows collect blocks of similar latitude, so this change stays between the units. The row means of the temperature have the variance 4.65. A column runs through the cool north and the hot south, and averaging mixes them. The column means have only the variance 3.57, and what is left between them is a weaker, different pattern.

</details>

**4.** A town can afford eight thermometers for the mean temperature of its 36 blocks. Is it better to put two in each of four blocks, or one in each of eight blocks? When does it not matter?

<details>
<summary>Answer</summary>

Spread them. Two thermometers in one block share the temperature of that block. If they have the correlation $\rho$ and different blocks are independent, the mean of eight has the variance $\frac{\sigma^2}8(1+\rho)$ in the first case and $\frac{\sigma^2}8$ in the second. It does not matter if $\rho=0$, that is, if the readings differ only by errors of the instruments and not from block to block.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/spatial_statistics/spatial_data_and_distance.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/spatial_data_and_distance.ipynb).

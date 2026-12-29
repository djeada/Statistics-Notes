# Point Processes

A forester has mapped all young beeches on three plots of one hectare. Each plot has 90 of them.

![Three maps with 90 trees each: plot 1 shows small groups and gaps, plot 2 distinct groups with large empty areas, plot 3 an even spread](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/point_processes_patterns.svg)

On one of the plots the trees stand where pure chance has put them. Which one? Most people hesitate between plot 1, which seems to have little groups, and plot 3, which looks so even. This note gives the forester better tools than the eye. (The answer is plot 1. All plots are made up, so we know.)

In [geostatistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/geostatistics.md) the places are chosen and a value is measured at each. Here the places themselves are the result, and so is their number. Trees, nests, lightning strikes, shops and cases of a disease are data of this kind. We call the random set of places a *point process*.

Such a map means nothing without its frame, the *window* $W$ that has been searched. That no tree stands in a corner is information, but only if somebody has looked there. So record the border of the window along with the points.

## What chance looks like

How many trees do we expect in a region $B$? The *intensity* $\lambda$ is the expected number per unit of area. If it is the same everywhere, a region of the area $|B|$ holds $\lambda|B|$ trees on average. The natural estimate is the number of points divided by the area, here $\hat\lambda=90/10{,}000=0.009$ trees per square meter.

The model of pure chance is the *homogeneous Poisson process*, also called complete spatial randomness. The number of trees in $B$, written $N(B)$, follows a [Poisson distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/poisson_distribution.md) with the mean $\lambda|B|$, and the numbers in regions that do not overlap are independent. One tree tells nothing about the next.

If we know that $W$ contains exactly $n$ trees, each of them lies anywhere in $W$ with equal probability, independently of the others. That is how plot 1 was made: 90 uniform points. Note the difference. In the full process the number varies from plot to plot. With $n$ fixed, the counts in two halves of the plot are no longer independent, since what one half has the other must lack. We shall compare with plots that also have 90 trees. This asks whether the *arrangement* is random and leaves the number aside.

A first test needs only counting. Divide plot 2 into 100 squares of 10 by 10 m. A square should hold 0.9 trees on average, so it should be empty with probability $e^{-0.9}=0.41$, and so on:

| Trees in the square | 0 | 1 | 2 | 3 | 4 or more |
|---|---:|---:|---:|---:|---:|
| Expected number of squares | 40.7 | 36.6 | 16.5 | 4.9 | 1.3 |
| Plot 2 | 55 | 19 | 14 | 7 | 5 |

There are too many empty squares and too many full ones. The variance of the counts is 1.57, while a Poisson distribution has a variance equal to its mean, 0.9. But the squares are arbitrary. Their size decides what can be seen, and it does not matter to the count whether two full squares are neighbors. It is better to look at distances between the trees.

## The nearest neighbor

Take a tree and ask how far its nearest neighbor is. Under pure chance this has a simple answer. The nearest neighbor is farther away than $r$ if the disk of radius $r$ around our tree contains no other tree. The disk has the area $\pi r^2$, and the number of others in it is a Poisson variable with the mean $\lambda\pi r^2$. It is zero with probability $e^{-\lambda\pi r^2}$. So the distance $D$ has the distribution function

$$
G(r)=P(D\leq r)=1-e^{-\lambda\pi r^2},
$$

and its expected value is $E[D]=\int_0^\infty e^{-\lambda\pi r^2}dr=1/(2\sqrt\lambda)$. For our plots this is $1/(2\sqrt{0.009})=5.27$ m. Within 3 m we expect $G(3)=0.225$ of the trees to have a neighbor, about 20 of 90.

![Share of trees with a neighbor within r: plot 2 rises above the band of simulated random plots, plot 3 stays at zero up to 6 m](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/point_processes_nearest.svg)

In plot 2 there are 37 instead of 20. In plot 3 there is none. No tree there has a neighbor within 6 m. That is how plot 3 was made: a new tree was rejected if it came closer than 6 m to an earlier one. Territorial birds and plants that shade each other give such patterns.

The mean distance in plot 2 is 4.42 m. The formula says 5.27, but that is not quite the right number to compare with. A tree near the border may have its nearest neighbor outside, where nobody looked, and then a farther one is taken for the nearest. We simulated 9999 random plots with 90 trees in the same window. Their mean distance was 5.52 m on average, with a standard deviation of 0.33 m, and only 6 of them had one as small as plot 2. Simulated plots suffer from the same border, so the comparison is fair without any correction.

## Counting neighbors at every distance

The nearest neighbor sees only the closest tree. Ripley's function $K$ counts all of them:

$$
\lambda K(r)=E[\text{number of other trees within }r\text{ of a typical tree}] .
$$

Under pure chance this number is $\lambda\pi r^2$, hence $K(r)=\pi r^2$. A larger value means more company than chance would give, which is called *clustering*. A smaller one means *inhibition*. Since it is hard to see a deviation from a parabola, one usually draws

$$
L(r)-r\qquad\text{with}\qquad L(r)=\sqrt{K(r)/\pi},
$$

which is zero under pure chance.

To estimate $K$, count the pairs. Let us do it by hand for five trees in a plot of 10 by 10 m, at (1.2, 3.0), (2.5, 7.1), (4.8, 4.4), (6.3, 8.2) and (8.1, 2.7). Of the ten pairs, four are closer than 4 m: 1 and 3 with 3.86 m, 2 and 3 with 3.55 m, 2 and 4 with 3.96 m, 3 and 5 with 3.71 m. Seen from each tree, these are 8 neighbors for 5 trees. Divide by the 5 trees and by the intensity of the others, $4/100$:

$$
\hat K(4)=\frac{100}{5\cdot4}\cdot8=40 .
$$

Chance gives $\pi\cdot4^2=50.3$. So there are too few neighbors, it seems.

![Left: the disk of radius 4 m around tree 1 reaches out of the plot, where nobody looked. Right: a pair with the step from tree 1 to tree 3 can only start in 55 of the 100 square meters](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/point_processes_edges.svg)

But a good part of the disk around tree 1 lies outside the plot. Neighbors there are missed, and the count is too low. The *translation correction* repairs this on average. The step from tree 1 to tree 3 is 3.6 m to the east and 1.4 m to the north. A pair with this step fits into the plot only if it starts in the colored part of the right panel, which has $(10-3.6)(10-1.4)=55.04$ of the 100 m². We see only that share of such pairs, so each one we do see counts $100/55.04=1.82$ times. The other three pairs get the weights 1.78, 1.81 and 1.80. Now

$$
\hat K(4)=\frac{100}{5\cdot4}\cdot2(1.82+1.78+1.81+1.80)=72.1 .
$$

The correction has turned "too few" into "too many".

```python
import numpy as np

trees = np.array([[1.2, 3.0], [2.5, 7.1], [4.8, 4.4], [6.3, 8.2], [8.1, 2.7]])
i, j = np.triu_indices(5, 1)
step = np.abs(trees[i] - trees[j])
near = np.hypot(*step.T) <= 4
weight = 100 / np.prod(10 - step, axis=1)
print(100 / 20 * 2 * near.sum(), 100 / 20 * 2 * weight[near].sum())   # 40.0 72.06
```

Neither number says much about the wood, of course. At $r=3.5$ m the estimate is still 0. With five trees everything hangs on a few pairs. And at distances comparable to the plot the weights become huge, so one rarely goes beyond a quarter of its side. Another correction, the border method, simply uses as centers only trees that are at least $r$ away from the border. It is easier to explain and throws more data away.

## Is it more than chance?

For the large plots we compare the curve with those of 999 simulated random plots.

![L(r) minus r for the three plots: plot 1 stays near zero, plot 2 rises to 3.5 m at a distance of about 10 m and leaves the band, plot 3 falls far below it at short distances](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/point_processes_envelope.svg)

The gray area contains, for each distance separately, the middle 95% of the simulated values. It is tempting to call every excursion from it significant. But we look at 50 distances at once. In a second set of 2000 simulated random plots, 44% left the gray area somewhere. This is the problem of [multiple comparisons](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md) again.

One way out is to judge the curve as a whole. Take its largest distance from the average of the simulated curves, and find out how often a random plot reaches as much. The dashed lines are drawn such that 95% of the random plots stay between them *everywhere*. They lie 1.66 m above and below that average. Plot 2 deviates by up to 3.5 m, more than all 999 random plots, so its p-value is $1/1000$. Plot 1 stays well inside.

At which distance do the trees of plot 2 gather? Not at every distance at which the curve is high. $K(r)$ counts all neighbors *up to* $r$, so an excess at 5 m remains in the sum at 10 and 20 m. We know how plot 2 was made. Unseen seed trees stand at random, with the intensity $\kappa=0.003$ per m². Each has a Poisson number of young trees around it, scattered normally with the standard deviation $\sigma=4$ m in both directions. For this *Thomas process*

$$
K(r)=\pi r^2+\frac1\kappa\Bigl(1-e^{-r^2/(4\sigma^2)}\Bigr) .
$$

The first term counts the trees of other families, which are placed by chance. The second counts the siblings. A young tree has on average as many of them as a family has members, and this number cancels when we divide by $\lambda$. Two siblings are apart by the difference of two normal steps, with the variance $2\sigma^2$ in each direction, and such a distance is below $r$ with probability $1-e^{-r^2/(4\sigma^2)}$. At 20 m there are practically no new siblings to be found, and yet $K$ is 1589 instead of 1257 m². To see *where* the extra neighbors are, use the slope of $K$. The *pair correlation* $g(r)=K'(r)/(2\pi r)$ counts neighbors at the distance $r$ and not up to it. It is 1 under pure chance. For our Thomas process it is 1.35 at 10 m and 1.003 at 20 m. Estimated from data, it is noisier than $K$, as slopes always are.

## Family or good soil?

Plot 2 is not the result of trees falling anywhere. Does it follow that beeches attract each other? Look at a fourth plot, again with 90 trees.

![Plots 2 and 4 with their curves: against equal density both leave the band; against a fitted gradient plot 4 lies inside and plot 2 still outside](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/point_processes_gradient.svg)

Its curve leaves the gray band even further than that of plot 2. But here no tree knows about any other. We placed them independently, only with a density that falls from west to east, perhaps because the soil gets drier. This is an *inhomogeneous* Poisson process with an intensity $\lambda(s)$ that depends on the place $s$. The expected number in $B$ is then $\int_B\lambda(s)ds$. Where many trees are expected, trees have many neighbors, and this is all that $K$ has noticed.

So the first question is always whether the density varies, and the second whether the trees are closer than this density explains. It is the same order as with trend and dependence in geostatistics. Let us fit the intensity $\lambda(s)=ae^{-bx/100}$, where $x$ is the distance from the western edge in meters. The likelihood of a Poisson process follows from cutting the window into tiny cells with the area $\Delta$. A cell is empty with probability $e^{-\lambda(s)\Delta}$, and it contains one tree with probability $\lambda(s)\Delta e^{-\lambda(s)\Delta}$. Multiply over all cells and take the logarithm:

$$
\ell=\sum_{i=1}^n\log\lambda(s_i)-\int_W\lambda(s)ds+\text{constant} .
$$

The sum rewards a high intensity where trees stand. The integral charges for it everywhere, also where none stand. For a constant intensity this is $n\log\lambda-\lambda|W|$, with the maximum at $\hat\lambda=n/|W|$, the estimate we started with. For the gradient of plot 4 the maximum lies at $b=3.45$. (We had used 2.5.)

Now simulate from the fitted intensity, always with 90 trees, and draw the band again, in orange. Plot 4 lies inside, with a p-value of 0.14. The gradient is enough to explain it. For plot 2 the fitted gradient is slight and explains nothing, and the p-value stays at 0.001. (Such a p-value is approximate, because the simulated plots come from a curve fitted to the very same data.)

Even then we have not shown that seed trees exist. Suppose that small patches of good soil lie scattered at random, each with the shape of a bell, and that trees settle there independently. If the patches have the size and the number of our families, the maps have *exactly* the same distribution. A family with a Poisson number of members is nothing else than a Poisson process with a bump in its intensity. A process whose intensity is itself random is called a *Cox process*, and the Thomas process is one. No analysis of a single map can separate the two stories. For that you need measurements of the soil, or the genes of the trees.

## Who was looking?

What we map is what somebody has found. If a tree at $s$ is noticed with probability $q(s)$, independently of the others, we see the intensity $q(s)\lambda(s)$. From the points alone the two factors cannot be separated. Sightings of deer gather along roads, where the observers drive. Cases of a disease gather where people live, so a map of cases is first a map of the population. If the effort or the population $E(s)$ is known, put it into the model as a factor, $\lambda(s)=E(s)e^{\beta_0+\beta_1x(s)}$, and interpret the rest.

Points can also carry a value or a type, called a *mark*: the species of a tree, the strength of an earthquake. Whether large trees stand next to large trees is a different question from whether trees stand in groups. To test it, keep the places and shuffle the marks among them.

## Questions

**1.** For $\lambda=0.1$ per m² and an unlimited plane, what share of the points has a neighbor within 1.5 m? How does the mean distance to the nearest neighbor change if the intensity becomes four times as large?

<details>
<summary>Answer</summary>

$G(1.5)=1-e^{-0.1\pi\cdot2.25}=1-e^{-0.707}=0.51$. The mean distance is $1/(2\sqrt\lambda)$, so it is halved, from 1.58 to 0.79 m.

</details>

**2.** A careless assistant overlooks every second tree at random, in all parts of the plot alike. What happens to the intensity, to $K$ and to the nearest-neighbor distances?

<details>
<summary>Answer</summary>

The intensity is halved. A tree now has half as many visible neighbors within $r$, and dividing by half the intensity gives the same $K$. So $K$ survives a uniform loss of points and only its estimate becomes noisier. The distances to the nearest neighbor grow. If trees in dense shrubs are overlooked more often, $K$ changes as well.

</details>

**3.** The expected number of events in a district is 2 in quiet years and 10 in busy years, each with probability one half, and in both cases the number is a Poisson variable. Find the mean and the variance of the number over all years.

<details>
<summary>Answer</summary>

The mean is 6. The variance is the mean of the Poisson variances plus the variance of the means, $6+16=22$. A single Poisson distribution with the mean 6 has the variance 6. Too large a variance is therefore no proof that events cause each other. A hidden condition that changes from year to year does the same.

</details>

**4.** Four trees form two close pairs. Both trees of the first pair are oaks and both of the second are birches. Do like species stand together?

<details>
<summary>Answer</summary>

Keep the places and distribute the two labels "oak" at random over the four trees. There are $\binom42=6$ ways, and in 2 of them both pairs are pure. The p-value is $2/6=0.33$. The pattern is as strong as it can be, but four trees are not enough evidence. The test also says nothing about why the trees stand in pairs, since the places were held fixed.

</details>

**5.** Cafés are concentrated in the city center. Name two explanations that lead to the same map, and data that could separate them.

<details>
<summary>Answer</summary>

Cafés may go where the guests are, independently of each other, so that the intensity is high in the center. Or a café may attract others, because a street with several of them draws more guests. The number of people passing by would serve as a covariate: fit an intensity with it and see whether an excess of close pairs remains. Dates of opening help even more, since attraction works only from older cafés on newer ones.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/spatial_statistics/point_processes.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/point_processes.ipynb).

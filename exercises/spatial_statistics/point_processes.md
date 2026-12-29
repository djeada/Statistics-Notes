# Point Processes: Exercises

These problems belong to the note [Point Processes](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/point_processes.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/point_processes.ipynb).

## 1. In search of a spring

In a region of 8 by 5 km there are 60 springs, and we assume that they lie there by pure chance. A hiker stands anywhere. With which probability is there no spring within 1 km? How far must he be able to walk to find one with probability 95%?

<details>
<summary>Solution</summary>

The estimated intensity is $60/40=1.5$ per km². A disk of radius 1 km holds $1.5\pi=4.71$ springs on average, so it is empty with probability $e^{-4.71}=0.009$.

The disk of radius $r$ is empty with probability $e^{-1.5\pi r^2}$. Setting this to 0.05 gives

```math
r=\sqrt{\frac{\ln20}{1.5\pi}}=0.80\text{ km} .
```

It makes no difference here whether he starts at a random place or at a spring and looks for the next one, because under pure chance a spring tells nothing about the others. If springs lie in groups, it makes a large difference. From a spring the next one is near, while a random place is probably in a gap.

</details>

## 2. Two grids

A plot is divided into 16 squares. The counts of trees are

| | | | |
|--:|--:|--:|--:|
| 4 | 0 | 0 | 4 |
| 0 | 0 | 0 | 0 |
| 0 | 0 | 0 | 0 |
| 0 | 4 | 4 | 0 |

Calculate the variance of the counts (divided by $n-1$) and compare it with the mean. Then do the same for the four quarters of the plot. Are the trees clustered or evenly spread?

<details>
<summary>Solution</summary>

The mean of the 16 counts is 1. The variance is $(4\cdot3^2+12\cdot1^2)/15=3.2$, far more than the 1 of a Poisson distribution. The trees are clustered.

Each quarter contains exactly 4 trees. The variance is 0, far less than 4. The trees are evenly spread.

Both are true. The trees stand in groups, and the *groups* are distributed evenly. "Clustered" without a distance is an incomplete sentence. The size of the squares selects one scale and is blind to the others, and that is why one looks at $K(r)$ for many $r$.

</details>

## 3. Around the chimney

A town has a million residents and 200 cases of a rare disease. Around a factory a citizens' group finds 12 cases among 30,000 residents. How many would one expect, and what is the probability of 12 or more? The group had looked at the surroundings of 50 factories and chosen the worst. What now?

<details>
<summary>Solution</summary>

In proportion to the population we expect $200\cdot30{,}000/1{,}000{,}000=6$ cases. For a Poisson variable with the mean 6, $P(N\geq12)=0.020$. That looks suspicious.

But if all 50 surroundings are alike and nothing is wrong anywhere, one expects $50\cdot0.020=1$ place with 12 or more, and there is at least one with probability $1-0.98^{50}=0.64$. The circle was drawn around the cases after they had been seen.

This does not acquit the factory. It means that these 12 cases, which raised the suspicion, cannot also prove it. One can test the hypothesis on new cases, or at other factories with the same emissions. The ages should be compared too, since most diseases are more frequent among old people.

</details>

## 4. Square or strip?

You can map 10,000 m² of forest, as a square of 100 by 100 m or as a strip of 20 by 500 m. For $K(5)$ the border method uses only trees at least 5 m away from the border as centers. Which share of the trees remains in each case? And for $K(10)$? Why do foresters like strips nevertheless?

<details>
<summary>Solution</summary>

In the square the inner part for 5 m has $90\cdot90=8100$ m², so 81% remain. In the strip it has $10\cdot490=4900$ m², or 49%. For 10 m the square keeps 64%, and the strip has no interior at all.

A compact window has the shortest border for its area and serves best to study the arrangement of the trees.

For the *intensity* there is no such loss, since every tree counts wherever it stands. A long strip crosses wet and dry ground, slopes and valleys, and its count represents the forest better than a square that happens to lie in one hollow. The shape follows from the question.

</details>

## 5. Twins

Every tree has exactly one twin at a distance of 1 m, in a random direction. The pairs lie by pure chance, with $\lambda=0.009$ trees per m². Derive $K(r)$ for $r\geq1$. Calculate $L(r)-r$ for 2, 5 and 20 m. Does the value at 20 m mean that there is clustering at this distance?

<details>
<summary>Solution</summary>

Within $r$ of a typical tree there is its twin and, from the other pairs, $\lambda\pi r^2$ trees on average, as under pure chance. So $\lambda K(r)=1+\lambda\pi r^2$ and

```math
K(r)=\pi r^2+\frac1\lambda=\pi r^2+111\text{ m}^2 .
```

At 2 m this is 123.7 m², hence $L=\sqrt{123.7/\pi}=6.27$ and $L(r)-r=4.27$. At 5 m the difference is 2.77 and at 20 m still 0.87.

All of this comes from a single neighbor at 1 m. Between 19 and 20 m there are exactly as many trees as chance puts there. $K$ never forgets, because it counts everything up to $r$. To find the distance of the gathering, look at where the curve $K(r)-\pi r^2$ *rises*: here only at 1 m.

</details>

## 6. A mixed forest

Two species are equally frequent. Within its own species every tree keeps a distance of at least 6 m, but the two species ignore each other completely. What is $K(5)$ for the whole forest, compared with pure chance? And with ten such species, all equally frequent? What does this say about a map without the species?

<details>
<summary>Solution</summary>

Within 5 m of a tree there is none of its own species. The other species has the intensity $\lambda/2$ and does not care, so it contributes $\frac\lambda2\pi\cdot25$ trees. Hence

```math
K(5)=\frac12\cdot25\pi=39.3\text{ m}^2,
```

half of the 78.5 m² under pure chance.

With ten species nine tenths of the trees are indifferent, and $K(5)$ reaches 90% of the value for chance. A test on one plot would hardly notice the difference, although every tree strictly keeps its distance.

So a pattern that looks like pure chance does not prove that there are no rules. Many independent patterns laid on top of each other approach a Poisson process, whatever each of them is like. If marks are available, analyze the species one by one.

</details>

## 7. Better soil in the west?

In the western half of a plot stand 60 trees, in the eastern half 30. Under pure chance, how unusual is this difference? Suppose now that the trees come in families, with a Poisson number of members with the mean 3, and that the families are small compared with the plot. Show that the variance of a count is then four times as large, and repeat the test.

<details>
<summary>Solution</summary>

Under pure chance the difference of two independent Poisson counts with equal means has the mean 0 and, as its variance, the sum of the two means, estimated by 90. So $z=30/\sqrt{90}=3.16$, and the two-sided p-value is 0.002.

With families, let a half contain $F$ families, a Poisson variable with the mean $m$. Given $F$, the number of trees is Poisson with the mean $3F$. Its variance is the mean of the variances plus the variance of the means,

```math
3m+3^2m=12m ,
```

four times the mean number of trees $3m$. Now $z=30/\sqrt{360}=1.58$, and the p-value is 0.11.

The 90 trees count for less than 90 independent ones, because they arrived in groups. A test for a gradient that assumes independence will find "better soil" in clustered forests far too often. Density and clustering cannot be judged separately.

</details>

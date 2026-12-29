# Geometric Probability

Two friends want to meet for lunch between noon and one o'clock. They have not agreed on a time. Each of them comes at a random moment, waits 15 minutes for the other, and leaves. How likely is it that they meet?

There is nothing to count here. A moment can be any point of an interval, and there are infinitely many. But we can draw a picture. Let one axis be the arrival of the first friend and the other axis that of the second. Every possible lunch hour is then a point of a square. The friends meet if the two times are less than 15 minutes apart, and these points form a band along the diagonal. If all points are equally likely, the probability is the share of the area that the band covers.

## Probability as area

A point is chosen *uniformly* from a region $S$ if equally large parts of $S$ are hit equally often, wherever they lie and whatever shape they have. Then for a part $A$

$$
P(A)=\frac{\text{area of }A}{\text{area of }S} .
$$

On a line the length takes the place of the area, and in space the volume. This is the formula "favorable by possible" from the [first note](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/introduction_to_probability.md), with measuring instead of counting.

For the two friends take the hour as the unit. Let $X$ and $Y$ be the two arrival times, uniform between 0 and 1 and independent. They miss each other if $|X-Y|>\frac14$. In the square these are two triangles in the corners, with legs of length $\frac34$. Put together they are a square with the side $\frac34$. So

$$
P(\text{they meet})=1-\left(\frac34\right)^2=\frac7{16}\approx0.438 .
$$

![Two squares with a band around the diagonal. On the left the simulated points are spread evenly and the band holds 7/16 of the area. On the right the points crowd around 12:30, and more of them lie in the band](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/geometric_probability_meeting.svg)

If each waits for a share $w$ of the hour, it is $1-(1-w)^2$. For an even chance they need $(1-w)^2=\frac12$, so $w=1-\sqrt{1/2}\approx0.293$, which is about 17.6 minutes.

Is a wait of exactly 15 minutes enough? The question has no influence on the result. The points with $|X-Y|=\frac14$ form two line segments, and a line has no area. In such models we may write $<$ or $\leq$ as we like.

## Uniform is an assumption

The area is the probability only because all moments were taken to be equally likely. Real friends are more likely to come around half past twelve. Suppose that the density of each arrival time rises in a straight line from 0 at noon to its peak at 12:30 and falls back to 0 at one o'clock. The band is still the same, but its middle is now more valuable than its ends. The probability is no longer the area of the band but the volume above it, the integral of the joint density:

$$
P(A)=\iint_Af(x,y)\thinspace dx\thinspace dy .
$$

It is $115/192\approx0.599$ here (right panel). A small region with high density can be more probable than a large one with low density. When somebody says "at random" without saying how, a piece of information is missing. The end of this note shows how much that can matter.

## Distance from a corner

A point is chosen uniformly from a square with side 1. How likely is it that it lies within the distance $r$ of the lower left corner?

![Left: a quarter circle with radius 0.8 inside the unit square. Right: a circle with radius 1.2 is cut off by the square, and the area is divided into a sector and two right triangles](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/geometric_probability_corner.svg)

Up to $r=1$ the event is a quarter of a disk, and the probability is $\pi r^2/4$. For $r=0.8$ this is $0.16\pi\approx0.503$. For $r=1$ it is $\pi/4\approx0.785$, which means that one can measure $\pi$ by throwing random points into a square and counting.

For a radius between 1 and $\sqrt2$, the arc leaves the square. No integral is needed if we cut the region along the two lines from the corner to the points where the arc meets the sides. Two right triangles appear. Their long leg is 1 and their hypotenuse is $r$, so by Pythagoras the short leg is $\sqrt{r^2-1}$. Both together have the area $\sqrt{r^2-1}$. Between them lies a sector. The angle of each triangle at the corner is $\arccos(1/r)$, so $\frac\pi2-2\arccos(1/r)$ is left for the sector, and a sector with the angle $\varphi$ has the area $\frac12r^2\varphi$. Hence

$$
P(D<r)=\sqrt{r^2-1}+\frac{r^2}2\left(\frac\pi2-2\arccos\frac1r\right)\qquad\text{for }1\leq r\leq\sqrt2 .
$$

For $r=1.2$ the triangles contribute $\sqrt{0.44}=0.6633$. The angle is $1.5708-2\cdot0.5857=0.3994$ and the sector $0.72\cdot0.3994=0.2876$. Together this is $0.951$.

A formula with several cases should be tested where the cases meet. At $r=1$ the triangles vanish and $\pi/4$ remains, as before. At $r=\sqrt2$ the triangles fill the square, the angle is 0, and the probability is 1. It stays 1 for every larger $r$.

## Buffon's needle

A floor is made of boards of width $d$. A needle of length $\ell$, not longer than $d$, falls on it. How likely is it to lie across a joint between two boards? The Count of Buffon asked this in the 18th century. The answer contains $\pi$, although there is no circle in sight.

Two numbers describe how the needle lies. One is the distance $x$ of its center from the nearest joint, between 0 and $d/2$. The other is the angle $\theta$ between needle and joints, from 0 to 90 degrees, or $\frac\pi2$. We assume that both are uniform and independent. Again each throw is a point in a rectangle, here with the area $\frac d2\cdot\frac\pi2$.

From its center, the needle reaches $\frac\ell2\sin\theta$ in the direction across the boards. It crosses the joint if this is at least $x$. So the event is the region below the curve $x=\frac\ell2\sin\theta$, and its area is

$$
\int_0^{\pi/2}\frac\ell2\sin\theta\thinspace d\theta=\frac\ell2\Bigl(\cos0-\cos\frac\pi2\Bigr)=\frac\ell2 .
$$

Dividing by the area of the rectangle gives

$$
P(\text{crosses})=\frac{\ell/2}{\pi d/4}=\frac{2\ell}{\pi d} .
$$

![Left: 60 simulated needles on a floor with parallel lines, 39 of them cross a line. Right: the rectangle of all angles and distances, with the region of the crossing needles under a sine curve](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/geometric_probability_buffon.svg)

The figure shows the case $\ell=d=1$. If the needle is as long as the boards are wide, the probability is $2/\pi\approx0.637$.

**Where does the $\pi$ come from?** A second derivation shows the circle, and it needs no integral. Ask for the average *number* of crossings. Think of a wire as made of many tiny straight pieces. Each has the same average number of crossings, wherever it is in the wire and however the wire is bent, and averages may be added even if the pieces depend on each other. So the average number of crossings is proportional to the length: $c\ell$ with some constant $c$. To find $c$, bend a wire into a circle with the diameter $d$. However it falls, it meets the joints in exactly two points (or touches two neighboring ones). Its length is $\pi d$, so $c\pi d=2$ and $c=\frac2{\pi d}$. A straight needle that is not longer than $d$ crosses at most once, and then the average number of crossings is the probability of a crossing.

**A slow way to $\pi$.** Throw $n$ needles with $\ell=d$, count the hits, and $2n/\text{hits}$ estimates $\pi$. Our simulation of 10,000 throws had 6,437 hits, which gives $3.107$. That is not bad luck. The [standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md) of the estimate is $0.024$ for this $n$, and it falls only with $\sqrt n$. Each further decimal place costs a hundred times as many needles. As a method to calculate a number, chance is the last resort. When no formula exists, it is often the only one, and the course lesson on [Monte Carlo simulation](https://github.com/djeada/Statistics-Notes/blob/main/course/20-monte-carlo-simulation/theory.md) shows how it is used.

## Bertrand's paradox

Draw a random chord in a circle of radius $R$. How likely is it to be longer than the side of the equilateral triangle that fits into the circle? Joseph Bertrand asked this in 1889 and gave three answers.

First some geometry. A chord at the distance $t$ from the center has the length $2\sqrt{R^2-t^2}$. The side of the triangle is $\sqrt3R$. The chord is longer if $4(R^2-t^2)>3R^2$, that is, if $t<\frac R2$. A chord is long when it passes close to the center.

1. *Two random points on the circle.* Put a corner of the triangle at the first point. Its three corners divide the circle into three equal arcs. The chord is longer than the side if the second point falls on the opposite arc. The probability is $\frac13$.
2. *A random point on a radius.* Choose a direction, then a distance $t$ uniformly between 0 and $R$, and draw the chord at a right angle to the radius. The probability of $t<\frac R2$ is $\frac12$.
3. *A random midpoint.* Choose the midpoint of the chord uniformly from the disk. It must lie in the inner disk with half the radius, which has a quarter of the area. The probability is $\frac14$.

![Ninety random chords for each of the three methods, with the inscribed triangle. Chords longer than the side of the triangle are orange. The third method leaves the middle of the circle rather empty](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/geometric_probability_bertrand.svg)

All three calculations are right, and the pictures show that the chords really are different. The methods spread the distance $t$ differently, and with that every probability changes:

| Method | $P(\text{distance}\leq t)$ | Longer than $\sqrt3R$ | Longer than $R$ |
|---|:-:|--:|--:|
| two random endpoints | $\frac2\pi\arcsin\frac tR$ | 1/3 | 2/3 ≈ 0.667 |
| random point on a radius | $\frac tR$ | 1/2 | $\frac{\sqrt3}2$ ≈ 0.866 |
| random midpoint | $\frac{t^2}{R^2}$ | 1/4 | 3/4 = 0.750 |

(A chord is longer than $R$ if $t<\frac{\sqrt3}2R$.) A simulation agrees with all three:

```python
import numpy as np

rng = np.random.default_rng(1)
n = 1_000_000

endpoints = np.cos(rng.uniform(0, np.pi, n) / 2)  # from the angle between the two points
radius = rng.uniform(0, 1, n)
midpoint = np.hypot(*rng.uniform(-1, 1, (2, n)))
midpoint = midpoint[midpoint < 1]  # keep the points inside the disk

for distance in (endpoints, radius, midpoint):
    print(f"{np.mean(distance < 0.5):.2f}")
```

```text
0.33
0.50
0.25
```

So there is no paradox in the theory, only a gap in the question. "A random chord" does not name an experiment. As soon as somebody says how the chord is made, there is one answer. For a spinner that is turned twice it is the first. Now throw long straws from far away onto a floor on which a small circle is drawn. As with Buffon's needles, the distance of the center from the straw is then uniform, and the straws that hit the circle follow the second method. In 1973 the physicist Edwin Jaynes argued that this is also the only one of the three whose answer stays the same when the circle is moved a little or made smaller. That is a good reason to prefer it for straws. It is not a law for all chords.

The lesson reaches far beyond circles. "I know nothing, so I take all possibilities as equally likely" does not determine a model, because one has to say equally likely *in what*: angle, distance or area.

## No uniform choice from everything

The formula divides by the area of $S$, so this must be finite. There is no uniform choice from the whole plane or from the whole number line. It fails for the same reason as the uniform choice from all whole numbers in the note on the [axioms](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/axioms_of_probability.md): infinitely many unit squares would need equal probabilities with the sum 1. For quantities without a natural limit one needs a density that falls off, such as the [normal distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/normal_distribution.md).

## Questions

**1.** $X$ and $Y$ are independent and uniform between 0 and 1. How likely is $X+Y<1$? And that both are less than $\frac12$?

<details>
<summary>Answer</summary>

The points with $x+y<1$ lie below the diagonal from the upper left to the lower right corner, which cuts the square in half. The probability is $\frac12$, and replacing $X$ by $1-X$ and $Y$ by $1-Y$ swaps the halves, so this could also be seen without a drawing. The second region is a square with side $\frac12$. Its probability is $\frac14$.

</details>

**2.** A machine cuts square tiles with a random size between 0 and 1. What is the probability that a tile has a side shorter than $\frac12$, if (a) the side, (b) the area is uniform?

<details>
<summary>Answer</summary>

(a) $\frac12$. (b) The side is shorter than $\frac12$ if the area is less than $\frac14$, so $\frac14$. Side and area cannot both be uniform. This is Bertrand's paradox without a circle, and here too only the machine can tell.

</details>

**3.** In 1901 Mario Lazzarini reported that he had thrown 3,408 needles, with $\ell=\frac56d$, and had counted 1,808 hits. That gives $\pi\approx3.1415929$, right to six decimals. What do you think of it?

<details>
<summary>Answer</summary>

The estimate is $\frac{2\ell n}{d\cdot\text{hits}}=\frac53\cdot\frac{3408}{1808}=\frac{355}{113}$, a famous fraction for $\pi$. The probability of a hit is $\frac{5}{3\pi}\approx0.53$, and with 3,408 throws the standard error of the estimate is about $0.05$. One hit more or less changes the result by $0.002$. To land within $0.0000003$ of $\pi$ takes an incredible stroke of luck, or a number of throws that was chosen with the result in view. If one stops whenever the count fits, the result says nothing about chance.

</details>

**4.** A needle is twice as long as the boards are wide. The formula gives $2\ell/(\pi d)=4/\pi\approx1.27$. What does this number mean?

<details>
<summary>Answer</summary>

It cannot be a probability. It is the average number of joints that the needle crosses, for which the derivation with the wire holds at any length. A long needle can cross two joints, so the probability of at least one crossing is smaller. A longer integral gives $0.837$ for it.

</details>

**5.** Three friends arrive uniformly and independently within the hour. How likely is it that all three arrivals lie within 15 minutes?

<details>
<summary>Answer</summary>

Let $t$ be the time of the first arrival. There are three choices for who it is. The two others must come in the following quarter of an hour, each with probability $\frac14$. That holds for $t$ up to $\frac34$. Later only $1-t$ is left of the hour. So

```math
3\int_0^{3/4}\left(\frac14\right)^2dt+3\int_{3/4}^1(1-t)^2\thinspace dt=\frac9{64}+\frac1{64}=\frac5{32}\approx0.156 .
```

For two friends the same method gives $2\cdot\frac34\cdot\frac14+\frac1{16}=\frac7{16}$, as before.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/probability/geometric_probability.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/probability/geometric_probability.ipynb).

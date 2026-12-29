# Geometric Probability: Exercises

These problems belong to the note [Geometric Probability](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/geometric_probability.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/probability/geometric_probability.ipynb). Where nothing else is said, "at random" means uniform.

## 1. Darts

A dart hits a board with a radius of 20 cm at a random point. How probable are the bull's-eye with a radius of 2 cm and the ring between 10 and 20 cm? You want to divide the board into four zones with the same probability, a disk and three rings. Where do the borders lie? For whom would this be a fair board?

<details>
<summary>Solution</summary>

Areas grow with the square of the radius. The bull's-eye has $(2/20)^2=0.01$ and the outer ring $1-(10/20)^2=0.75$.

The disk up to radius $r$ has probability $(r/20)^2$, and this must be $\frac14$, $\frac24$ and $\frac34$. So $r=20\sqrt{1/4}=10$, $20\sqrt{1/2}=14.1$ and $20\sqrt{3/4}=17.3$ cm. The outer zone is a ring of less than 3 cm.

The four zones are equally likely only for somebody who hits every spot of the board equally often, which means somebody who cannot aim at all but never misses the board. For a player who aims, the center is much more probable.

</details>

## 2. A coin on the tiles

A coin with a diameter of 2 cm falls on a floor of square tiles with a side of 5 cm. You win if it lies completely inside one tile. How probable is that? How large must the tiles be for a fair game?

<details>
<summary>Solution</summary>

Only the center of the coin matters. It is uniform in some tile, and the coin lies inside if the center is at least 1 cm away from every side. That leaves a square with the side $5-2=3$, so

```math
P=\left(\frac35\right)^2=0.36 .
```

For tiles with side $a$ the condition is $(1-2/a)^2=\frac12$, so $a=2/(1-\sqrt{1/2})=6.83$ cm. The game looks better than it is, because one compares the coin with the tile and not the coin with the thin border in which it must not lie. Here a border of 1 cm takes 64% of the area.

</details>

## 3. Who should wait longer?

Two friends come at random moments between noon and one o'clock, as in the note. Now she waits 20 minutes and he only 10. How probable is it that they meet? Together they are ready to wait 30 minutes. Would 15 minutes each be better?

<details>
<summary>Solution</summary>

They miss each other if he comes more than 20 minutes after her, or she comes more than 10 minutes after him. In the square these are two triangles with legs of 40 and 50 minutes:

```math
P(\text{meet})=1-\frac12\left(\frac{40}{60}\right)^2-\frac12\left(\frac{50}{60}\right)^2=1-0.222-0.347=0.431 .
```

With 15 minutes each it was $\frac7{16}=0.438$, which is slightly better. In general, let them wait the shares $a$ and $b$ of the hour. The loss is $\frac12(1-a)^2+\frac12(1-b)^2$. For a fixed sum $a+b$, two squares add up to the least when they are equal. So equal waiting is always best, but the gain is small.

</details>

## 4. Sum and product

$X$ and $Y$ are independent and uniform between 0 and 1. Find $P(X+Y<1.5)$ and $P(XY<\frac14)$. The mean of $X$ is $\frac12$, and so is the mean of $Y$. Why is the second probability more than one half?

<details>
<summary>Solution</summary>

The sum exceeds $1.5$ in a triangle at the upper right corner with legs $\frac12$, whose area is $\frac18$. So the first probability is $\frac78=0.875$.

For the product, every $y$ is allowed if $x\leq\frac14$. For larger $x$ we need $y<\frac1{4x}$:

```math
P\left(XY<\tfrac14\right)=\frac14+\int_{1/4}^1\frac{dx}{4x}=\frac14+\frac14\ln4=0.597 .
```

The mean of the product is $\frac12\cdot\frac12=\frac14$, but the mean is not the median. The product is small as soon as one factor is small, and large only if both are large. So it has a long tail to the right, and values below the mean are more common than values above it.

</details>

## 5. Too many in the middle

A program should choose a random point in a disk of radius 1. The programmer takes a random angle and a random distance from the center, uniform between 0 and 1. How probable is it that the point lies within half the radius? What should it be? Repair the program.

<details>
<summary>Solution</summary>

The distance is below $\frac12$ with probability $\frac12$. But the inner disk has only a quarter of the area, so it should be $\frac14$. The points crowd around the center. This is method 2 in Bertrand's paradox, where method 3 was wanted.

For a uniform point, $P(D\leq r)=r^2$. We need a rule that turns a uniform number $U$ into such a $D$. Take $D=\sqrt U$, since then

```math
P(D\leq r)=P(U\leq r^2)=r^2 .
```

So one square root repairs the program. Another way is the one in the note: choose points in the surrounding square and throw away those outside the disk. That needs no formula but loses $1-\frac\pi4=21$% of the points.

</details>

## 6. Two ways to break a stick

A stick of length 1 is broken into three pieces. How probable is it that they can form a triangle, (a) if both breaking points are chosen at random on the stick, (b) if it is first broken at a random point and then the *longer* part is broken at a random point?

<details>
<summary>Solution</summary>

A triangle is possible if no piece is longer than the two others together, so every piece must be shorter than $\frac12$.

(a) Let $x<y$ be the breaking points. These pairs fill half of the unit square, with area $\frac12$. The conditions are $x<\frac12$, $y>\frac12$ and $y-x<\frac12$. They leave the triangle with the corners $(0,\frac12)$, $(\frac12,\frac12)$ and $(\frac12,1)$ and the area $\frac18$. The probability is $\frac18/\frac12=\frac14$.

(b) The longer part has a length $\ell$ that is uniform between $\frac12$ and 1. Break it at the distance $u$ from one end. Both $u$ and $\ell-u$ must be below $\frac12$, so $u$ lies between $\ell-\frac12$ and $\frac12$, an interval of length $1-\ell$. That has probability $(1-\ell)/\ell$. The average over $\ell$, with density 2, is

```math
2\int_{1/2}^1\left(\frac1\ell-1\right)d\ell=2\ln2-1=0.386 .
```

"Broken at random" is not enough to define the problem. In (b) the case that the longer part stays whole, which can never give a triangle, has been removed.

</details>

## 7. From needles to frames

In the note, a wire of length $\ell$ on a floor with joints at distance $d$ has $2\ell/(\pi d)$ crossings on average, whatever its shape is. Use this to find the probability that (a) a square frame with side $s$, (b) a coin with diameter $D$ touches a joint. Both are so small that they never reach two joints. What is the general rule?

<details>
<summary>Solution</summary>

A closed frame without dents meets a joint either not at all or in exactly two points, once on the way in and once on the way out. (Touching at a corner has probability 0.) So the average number of crossings is $2\cdot P$, and

```math
P=\frac12\cdot\frac{2\cdot\text{perimeter}}{\pi d}=\frac{\text{perimeter}}{\pi d} .
```

(a) The perimeter is $4s$, so $P=4s/(\pi d)$. For $s=\frac d2$ this is $2/\pi=0.637$. (b) The perimeter is $\pi D$, so $P=D/d$. That can be checked directly: the coin covers a joint if its center is less than $D/2$ away from it, on either side.

The shape matters only through its perimeter. A needle fits in as well: seen as a very flat frame, it has the perimeter $2\ell$, and we are back at Buffon's formula. The condition about two joints is needed. If the frame can reach two joints, four crossings are possible, and the rule gives only the average number again.

</details>

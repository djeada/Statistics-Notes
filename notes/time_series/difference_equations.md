# Difference Equations

Take the rule "one and a half times the last value, minus three quarters of the one before":

$$
x_t=1.5x_{t-1}-0.75x_{t-2}.
$$

Let everything be at rest, give the system a push of 1 at time 0, and follow the rule. You get

$$
1,\quad1.5,\quad1.5,\quad1.125,\quad0.563,\quad0,\quad-0.422,\quad-0.633,\quad-0.633,\quad-0.475,\quad-0.237,\quad0,\quad\ldots
$$

It is a wave. It crosses zero at step 5, again at step 11, then at 17 and 23, every six steps exactly. The numbers 1.5 and 0.75 do not look like 6 or 12, and no calendar is hidden anywhere. Where does the period come from?

A rule that calculates the next value of a sequence from the previous ones is a *difference equation* or recurrence. Anyone who works with time series meets them everywhere: an [autoregressive model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) is one with random pushes, and its autocorrelations obey the same rule. If you can solve it, you know whether shocks fade, how fast, and whether they come back in waves.

## One step back

The simplest case first. A patient takes 2 mg of a medicine every day, and 70% of what is in the body remains until the next day (made-up numbers). With a first dose of 10 mg,

$$
x_t=0.7x_{t-1}+2,\qquad x_0=10,
$$

so $x_1=0.7\cdot10+2=9$, $x_2=0.7\cdot9+2=8.3$, $x_3=7.81$. Where does this end? At a level $x^\star$ that reproduces itself, $x^\star=0.7x^\star+2$, which gives $x^\star=2/0.3=6.67$ mg. There the body loses each day exactly what the tablet adds.

Now look at the distance from this level. Subtract the equation for $x^\star$ from the rule, and the 2 disappears:

$$
x_t-x^\star=0.7(x_{t-1}-x^\star),\qquad\text{hence}\qquad x_t=x^\star+0.7^t(x_0-x^\star).
$$

This splits the solution into two parts that will appear in every later case. One is a level at which the system could stay for ever. The other is a deviation that follows the rule *without* the constant, called the *homogeneous* equation. The starting value matters only for the second part, and it is forgotten: after ten days $0.7^{10}=0.03$ of it is left.

![Left: the amount in the body approaches 6.67 mg from above after a first dose of 10 mg and from below without one; right: a deviation of 1 fades for a = 0.7, alternates and fades for a = -0.7, and grows for a = 1.05](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/difference_equations_first_order.svg)

For a general factor $a$ the deviation is multiplied by $a^t$. It fades if $|a|<1$, alternates in sign if $a$ is negative, and grows if $|a|>1$. With $a=1$ there is no such level at all, and the constant is added again and again.

## Two steps back

In the first-order case the solution was a power. So for

$$
x_t=\phi_1x_{t-1}+\phi_2x_{t-2}
$$

we try a power too, $x_t=r^t$. Insert it and divide by $r^{t-2}$:

$$
r^2-\phi_1r-\phi_2=0 .
$$

This is the *characteristic equation*. A power solves the recurrence exactly if $r$ is one of its roots. Since the rule contains only multiples and sums, any combination $c_1r_1^t+c_2r_2^t$ of two solutions is a solution as well. The two constants are determined by the two starting values. There are three cases.

### Two different real roots

For $x_t=5x_{t-1}-6x_{t-2}$ with $x_0=4$ and $x_1=10$, the characteristic equation $r^2-5r+6=0$ has the roots 2 and 3. So $x_t=c_12^t+c_23^t$. The start requires $c_1+c_2=4$ and $2c_1+3c_2=10$, which gives $c_1=c_2=2$:

$$
x_t=2\cdot2^t+2\cdot3^t .
$$

Check it: the formula gives $x_2=8+18=26$, the rule gives $5\cdot10-6\cdot4=26$. Both parts grow here. After a while the larger root wins, since $3^t$ outruns $2^t$ by any margin.

### A double root

For $x_t=x_{t-1}-0.25x_{t-2}$ the equation is $(r-0.5)^2=0$. There is only one power, $0.5^t$, but two starting values have to be met. The second solution is $t\cdot0.5^t$. It can be found by letting two different roots approach each other. For the roots $r$ and $r+d$, the combination $\bigl((r+d)^t-r^t\bigr)/d$ is a solution, however small $d$ is. In the limit it becomes the derivative $t\thinspace r^{t-1}$.

With $x_0=x_1=1$ the solution is $x_t=(1+t)\thinspace0.5^t$, that is 1, 1, 0.75, 0.5, 0.3125 and so on. The factor $t$ delays the decay at the beginning, but no power of $t$ can stop $0.5^t$ in the end.

### Two complex roots

For the rule from the beginning the equation is $r^2-1.5r+0.75=0$, with the solutions

$$
r=0.75\pm\sqrt{0.75^2-0.75}=0.75\pm0.433\thinspace i .
$$

A complex number is described by its distance from zero and its direction. The distance is $R=\sqrt{0.75^2+0.433^2}=\sqrt{0.75}=0.866$. The direction $\omega$ has the cosine $0.75/0.866=0.866$, so $\omega$ is 30 degrees. Taking the power $t$ of a complex number raises the distance to the power $t$ and multiplies the angle by $t$. So $r^t$ circles around zero, 30 degrees per step, and comes closer by the factor 0.866 each time. After 12 steps it has gone full circle. This is the 12 we were looking for, and zero is crossed twice in every round.

The two roots mirror each other, and in the sum the imaginary parts cancel. What remains is real:

$$
x_t=R^t\bigl(A\cos(\omega t)+B\sin(\omega t)\bigr),\qquad
R=\sqrt{-\phi_2},\qquad\cos\omega=\frac{\phi_1}{2\sqrt{-\phi_2}},\qquad\text{period}=\frac{2\pi}\omega .
$$

This case occurs when $\phi_1^2+4\phi_2<0$. For the push at the beginning, the constants can be combined into $x_t=0.866^t\sin\bigl(30^\circ(t+1)\bigr)/\sin30^\circ$. For $t=5$ the sine is that of 180 degrees, which is exactly zero.

![Above the roots of three equations in the complex plane inside the unit circle, below the response of each to a push of 1: a decay for the roots 0.8 and -0.3, a delayed decay for the double root 0.5, a fading wave of period 12 for the complex roots](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/difference_equations_roots.svg)

```python
import numpy as np

r = np.roots([1, -1.5, 0.75])             # r^2 - 1.5 r + 0.75
print(np.abs(r), np.degrees(np.angle(r))) # 0.866, 0.866 and 30, -30 degrees
print(360 / np.degrees(np.angle(r[0])))   # period 12
```

## When does it fade?

Longer rules $x_t=\phi_1x_{t-1}+\ldots+\phi_px_{t-p}$ give an equation of degree $p$ and $p$ roots. The solution is a sum of parts like the three above, each real root contributing a power and each complex pair a wave. All of them fade if, and only if, every root is smaller than 1 in absolute value, which means that it lies inside the *unit circle*. The root closest to the circle fades most slowly and decides what one sees after a while.

It is not enough to look at the coefficients. In $x_t=0.5x_{t-1}+0.6x_{t-2}$ both are smaller than 1, but one root is 1.06, and the sequence grows by 6% in each step.

Books on time series usually state the condition the other way round: the zeros of $\phi(z)=1-\phi_1z-\ldots-\phi_pz^p$ must lie *outside* the unit circle. It is the same condition. Divide the characteristic equation by $r^p$ and write $z=1/r$, and you have $\phi(z)=0$. So these zeros are the reciprocals of our roots. $\phi(B)$ is the polynomial in the [backward shift operator](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/backward_shift_operator.md).

Readers who know differential equations will recognize the method. There the trial solution is $e^{\lambda t}$, and it fades if the real part of $\lambda$ is negative. Observed at whole time steps it is the power $r^t$ with $r=e^\lambda$, and $|r|<1$ says the same as a negative real part.

## The autocorrelations are a solution

Let us add noise. In the model

$$
X_t=\phi_1X_{t-1}+\phi_2X_{t-2}+w_t
$$

each $w_t$ is a new random push, independent of the past. Multiply the equation by an earlier value $X_{t-h}$ and take expectations. The push has nothing to do with the earlier value, so its term vanishes. The products of the $X$ become autocovariances, and after division by the variance

$$
\rho(h)=\phi_1\rho(h-1)+\phi_2\rho(h-2)\qquad\text{for }h\geq1 .
$$

The [autocorrelations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) follow the same rule as the series, without the noise. The starting values are $\rho(0)=1$ and, from $h=1$ with $\rho(-1)=\rho(1)$,

$$
\rho(1)=\phi_1+\phi_2\rho(1)\qquad\Longrightarrow\qquad\rho(1)=\frac{\phi_1}{1-\phi_2}.
$$

For our example $\rho(1)=1.5/1.75=0.857$, then $\rho(2)=1.5\cdot0.857-0.75=0.536$, then 0.161, $-0.161$, $-0.362$ and $-0.422$ at lag 6. The formula with sine and cosine needs $A=1$ for $\rho(0)$ and $B=0.247$ for $\rho(1)$:

$$
\rho(h)=0.866^h\bigl(\cos(30^\circ h)+0.247\sin(30^\circ h)\bigr).
$$

Now the waves in a correlogram have an explanation. Real roots give a decay without waves, complex roots give waves whose period and damping can be read from $\phi_1$ and $\phi_2$. The general form of these equations and their use for estimation is the subject of the note on the [Yule-Walker equations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/yule_walker_equations.md).

## A cycle without a clock

![Above a simulated series of 200 steps that swings irregularly, crossing zero upward at intervals between 5 and 15 steps; below left its autocorrelations as a wave of period 12 that fades within three rounds; below right those of the sunspots, which keep swinging while the model with two lags has faded](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/difference_equations_cycle.svg)

The upper picture shows the rule with a random push at every step. Each push starts its own fading wave, and the series is the sum of all of them. It swings up and down in an irregular way. The time from one upward crossing of zero to the next varies between 5 and 15 steps. There is a typical length but no timetable, because each push shifts the rhythm a little. Such models have been used for business cycles and for the numbers of animals. A season is something else, since it returns in the same month each year.

The yearly sunspot numbers make a good test. Their first two autocorrelations are 0.820 and 0.451. The only model with two lags that has these values is $\phi_1=1.375$ and $\phi_2=-0.677$. (Solve the equations for $\rho(1)$ and $\rho(2)$, as in the note on the Yule-Walker equations.) It has complex roots with $R=0.823$ and an angle of 33.3 degrees, so the period is $360/33.3=10.8$ years. The model was told nothing about cycles, only the correlation of years one and two apart, and it comes up with the famous period of about 11 years.

The lower right picture shows its limits. After 11 years the model expects an autocorrelation of 0.12, while the data have 0.65. The sun keeps its rhythm much better than a system with two lags and random pushes. A model with more lags does better, as the note on [autoregressive models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) shows.

And the word period needs care. $2\pi/\omega$ is the period of the fading wave in the autocorrelations. The average distance between crossings or between peaks in the series itself is somewhat different, because the pushes add short ripples. The more strongly the waves are damped, the less the period means (question 2). To measure cycles in data, use the methods of [frequency analysis](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/frequency_domain_analysis.md).

## Questions

**1.** A sequence starts with 2 and 3, and each further number is the sum of the two before. Find the long-run growth factor. Could an autoregressive model with these coefficients be stationary?

<details>
<summary>Answer</summary>

The characteristic equation is $r^2-r-1=0$ with the roots $(1\pm\sqrt5)/2$, that is 1.618 and $-0.618$. The second part fades with alternating signs, so the growth factor is 1.618, the golden ratio. The sequence 2, 3, 5, 8, 13, 21, 34, 55 shows it already: $55/34=1.6176$. With a root outside the unit circle every push would grow for ever. No stationary series can be built from past pushes in this way.

</details>

**2.** The model $X_t=0.6X_{t-1}-0.2X_{t-2}+w_t$ has complex roots. What is the period? Would you see cycles in the series?

<details>
<summary>Answer</summary>

$R=\sqrt{0.2}=0.447$ and $\cos\omega=0.6/(2\cdot0.447)=0.671$, so $\omega=47.9$ degrees and the period is 7.5 steps. But after one period the wave has shrunk to $0.447^{7.5}=0.002$ of its size. It is gone before it can come round. Complex roots do not make a visible cycle unless $R$ is close to 1.

</details>

**3.** The doctor wants the medicine to settle at 8 mg. What daily dose is needed, and how large should the first dose be to reach the level at once?

<details>
<summary>Answer</summary>

The level must reproduce itself, $8=0.7\cdot8+d$, so $d=2.4$ mg per day. If the first dose is 8 mg, the deviation is zero from the beginning and stays zero. With 2.4 mg from the first day the deviation starts at $-5.6$ and shrinks by 30% a day. After five days it is still $-5.6\cdot0.7^5=-0.94$. This is why some treatments begin with a larger loading dose.

</details>

**4.** Construct a rule with two lags whose waves have a period of 7 steps and lose 5% of their size per step.

<details>
<summary>Answer</summary>

Choose the roots, then calculate the coefficients. $R=0.95$ and $\omega=360/7=51.4$ degrees. From the formulas $\phi_2=-R^2=-0.9025$ and $\phi_1=2R\cos\omega=1.9\cdot0.6235=1.185$. The rule is $x_t=1.185x_{t-1}-0.9025x_{t-2}$. Without damping, $R=1$, it would swing for ever: $\phi_2=-1$ and $\phi_1=1.247$.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/foundations.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/difference_equations.ipynb).

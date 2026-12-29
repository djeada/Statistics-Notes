# Yule-Walker Equations

In the yearly sunspot numbers from 1700 to 2008, neighboring years have the autocorrelation 0.820, and years two apart 0.451. Suppose you know only these two numbers and want an [autoregressive model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) with two lags. Do you need the 309 years?

No. The two numbers are enough, because the coefficients of the model and its [autocorrelations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) are tied together by linear equations. One can go through them in both directions: from a model to the correlations it produces, and from observed correlations to a model. They are named after Udny Yule, who fitted such a model to the sunspots in 1927, and Gilbert Walker, who extended the method a few years later.

## The equations

Take a [stationary](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md) model with $p$ lags for the deviations from the mean,

$$
X_t=\phi_1X_{t-1}+\ldots+\phi_pX_{t-p}+w_t,
$$

where the noise $w_t$ has the variance $\sigma_w^2$ and is uncorrelated with all earlier values. Multiply both sides by an earlier value $X_{t-h}$ and take expectations. On the left we get $E[X_tX_{t-h}]=\gamma(h)$. On the right, $E[X_{t-j}X_{t-h}]$ is the covariance of two values that are $h-j$ steps apart, $\gamma(h-j)$. The last term is $E[w_tX_{t-h}]=0$, since the noise knows nothing of the past. So for every $h\geq1$

$$
\gamma(h)=\phi_1\gamma(h-1)+\phi_2\gamma(h-2)+\ldots+\phi_p\gamma(h-p).
$$

Division by $\gamma(0)$ turns the covariances into correlations. The first $p$ of these equations are the Yule-Walker equations. For $p=2$, with $\rho(0)=1$ and $\rho(-1)=\rho(1)$, they read

$$
\rho(1)=\phi_1+\phi_2\rho(1),\qquad\rho(2)=\phi_1\rho(1)+\phi_2 .
$$

For $h=0$ something is different. $X_t$ contains $w_t$ itself, so $E[w_tX_t]=\sigma_w^2$, and

$$
\gamma(0)=\phi_1\gamma(1)+\ldots+\phi_p\gamma(p)+\sigma_w^2,\qquad\text{or}\qquad
\sigma_w^2=\gamma(0)\bigl(1-\phi_1\rho(1)-\ldots-\phi_p\rho(p)\bigr).
$$

This gives the variance of the noise, once the coefficients are known.

## From the model to the correlations

Take $\phi_1=0.6$ and $\phi_2=-0.2$. The first equation contains $\rho(1)$ twice. Solved for it,

$$
\rho(1)=\frac{\phi_1}{1-\phi_2}=\frac{0.6}{1.2}=0.5,
$$

and the second gives $\rho(2)=0.6\cdot0.5-0.2=0.1$. All later ones follow from the recursion: $\rho(3)=0.6\cdot0.1-0.2\cdot0.5=-0.04$, and so on. The noise has the share $1-0.6\cdot0.5+0.2\cdot0.1=0.72$ of the variance. Noise with the variance 1 thus leads to a series with the variance $1/0.72=1.39$. What the sequence of the $\rho(h)$ looks like in general, with its decays and waves, is the subject of the note on [difference equations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/difference_equations.md).

## From the correlations to the model

Now the other way, for the sunspots. We put the observed $r_1$ and $r_2$ in place of $\rho(1)$ and $\rho(2)$.

With one lag there is one equation, $\phi=\rho(1)$. The estimate is 0.820. The series has the variance 1631 (divided by $n$), so the noise has $1631\cdot(1-0.820^2)=534$, a standard deviation of 23.1.

With two lags, two straight lines have to be intersected.

![The two equations as lines in the plane of the coefficients; they cross at (1.375, -0.677) inside the triangle of stationary models](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/yule_walker_equations_lines.svg)

Eliminate $\phi_1$ by subtracting $\rho(1)$ times the first equation from the second. This leaves $\rho(2)-\rho(1)^2=\phi_2\bigl(1-\rho(1)^2\bigr)$, and so

$$
\phi_2=\frac{\rho(2)-\rho(1)^2}{1-\rho(1)^2}=\frac{0.451-0.673}{1-0.673}=-0.68,\qquad
\phi_1=\rho(1)\thinspace(1-\phi_2)=0.820\cdot1.68=1.38 .
$$

With unrounded numbers the result is 1.375 and $-0.677$. The noise now has a standard deviation of 17.0. In general the equations form a system with the matrix of the correlations,

```math
\begin{bmatrix}
1&\rho(1)&\cdots&\rho(p-1)\\
\rho(1)&1&\cdots&\rho(p-2)\\
\vdots&\vdots&\ddots&\vdots\\
\rho(p-1)&\rho(p-2)&\cdots&1
\end{bmatrix}
\begin{bmatrix}\phi_1\\ \phi_2\\ \vdots\\ \phi_p\end{bmatrix}
=\begin{bmatrix}\rho(1)\\ \rho(2)\\ \vdots\\ \rho(p)\end{bmatrix}.
```

```python
import statsmodels.api as sm
from statsmodels.regression.linear_model import yule_walker

spots = sm.datasets.sunspots.load_pandas().data["SUNACTIVITY"]
result = yule_walker(spots, order=2, method="mle")
print(result[0].round(3), result[1].round(1))   # [1.375 -0.677] 17.0
```

(With `method="mle"` the function divides the covariances by $n$, as we do here. It is not a maximum likelihood estimate. The default divides by the number of pairs and can produce an impossible matrix, see the note on the [autocovariance](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocovariance_function.md).)

## One lag more, without starting again

Usually the order is unknown and one wants the solutions for $p=1,2,3,\ldots$ The matrix has the same entry along each diagonal, and because of this the solution for $k$ lags can be obtained from the one for $k-1$ by a small correction. This is the *Levinson-Durbin recursion*.

Let $\phi_{k,1},\ldots,\phi_{k,k}$ be the coefficients of the model with $k$ lags, and $s_k$ the share of the variance that remains as noise. What can the new, oldest value $X_{t-k}$ contribute? Only the part of it that the values in between do not already contain. By symmetry in time, the best prediction of $X_{t-k}$ from the values *after* it has the same coefficients as the prediction of $X_t$ from the values before it, in reverse order. So the new information is

$$
X_{t-k}-\phi_{k-1,1}X_{t-k+1}-\ldots-\phi_{k-1,k-1}X_{t-1},
$$

and its variance is the share $s_{k-1}$. The coefficient of this new information is its covariance with $X_t$ divided by its variance:

$$
\phi_{k,k}=\frac{\rho(k)-\phi_{k-1,1}\rho(k-1)-\ldots-\phi_{k-1,k-1}\rho(1)}{s_{k-1}} .
$$

The older coefficients must be corrected, because the new information contains the values in between with minus signs. And the noise shrinks as in every regression, by the square of a correlation:

```math
\phi_{k,j}=\phi_{k-1,j}-\phi_{k,k}\thinspace\phi_{k-1,k-j},\qquad s_k=s_{k-1}\bigl(1-\phi_{k,k}^2\bigr).
```

Try it with the correlations 0.5, 0.1 and $-0.04$ from above, pretending that we do not know the model.

| Step | New coefficient | Older coefficients | Noise share |
| --- | --- | --- | --- |
| 1 | $0.5$ | | $1-0.25=0.75$ |
| 2 | $(0.1-0.5\cdot0.5)/0.75=-0.2$ | $0.5+0.2\cdot0.5=0.6$ | $0.75\cdot0.96=0.72$ |
| 3 | $(-0.04-0.6\cdot0.1+0.2\cdot0.5)/0.72=0$ | $0.6$ and $-0.2$ | $0.72$ |

In the third step the new coefficient is zero and nothing changes any more. The recursion has discovered that two lags are enough. The new coefficients $\phi_{k,k}$ are the [partial autocorrelations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md), and we get them on the way without extra work.

```python
import numpy as np

def levinson(rho):
    phi, share = np.array([]), 1.0
    for k in range(1, len(rho)):
        new = (rho[k] - phi @ rho[k - 1:0:-1]) / share
        phi = np.append(phi - new * phi[::-1], new)
        share *= 1 - new**2
        print(k, phi.round(3), round(share, 3))

levinson(np.array([1, 0.5, 0.1, -0.04]))
```

For the sunspots the recursion gives this:

![Left: the newest coefficient of each order, large at 1 and 2, small, then between 0.17 and 0.25 at orders 6 to 9 and nearly zero afterwards; right: the standard deviation of the noise falls from 40.4 to 23.1, 17.0 and slowly to 15.3 at order 9](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/yule_walker_equations_orders.svg)

Two lags take away most of the uncertainty. Orders 3 to 5 bring almost nothing, 6 to 9 a little more each. Looking only at the step from 3 to 4 lags one would stop too early.

## Compared with least squares and maximum likelihood

The same model can be estimated in other ways. *Least squares* regresses each value on the two before it. *Maximum likelihood* finds the parameters under which the observed series, taken as normally distributed, has the highest density. For the sunspots there is little difference:

| Method | $\phi_1$ | $\phi_2$ |
| --- | ---: | ---: |
| Yule-Walker | 1.375 | −0.677 |
| Least squares | 1.392 | −0.690 |
| Maximum likelihood | 1.391 | −0.689 |

The estimated standard error of each coefficient is 0.04, so the methods agree within a fraction of it. In long series they are equivalent.

But the direction of the difference is no accident. The Yule-Walker estimate can be written as a least squares fit too, namely to a series that has been extended by zeros at both ends (as deviations from the mean). The products that are "missing" in the numerator of $r_h$ are the products with these zeros. So the method pretends that the series starts from its mean and drops back to it at the end. That makes the dependence look weaker than it is. The error is small if the series is long, or if the correlations are weak. It is large for a short series with a strong rhythm.

![Histograms of estimates of phi_2 = -0.9025: for 50 values the Yule-Walker estimates are centered at -0.76 and spread far to the right, those of least squares near -0.88 with a few beyond -1; for 300 values both are close to the truth](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/yule_walker_equations_comparison.svg)

Here the true model has a wave of period 12 that loses only 5% per step, $\phi_1=1.645$ and $\phi_2=-0.9025$. In 2,000 simulated series of 50 values, Yule-Walker finds $\phi_2=-0.76$ on average, least squares $-0.88$. Converted into the damping per step, the first says 0.87 instead of 0.95. A forecast from that model would lose the rhythm much too soon.

On the other side, the Yule-Walker estimate is never unstable. The matrix of the $r_h$ is positive definite if one divides by $n$, and one can show that the resulting model is then always stationary. Least squares has no such guarantee. In the simulation about 1% of the fits with 50 values were explosive. In practice, take maximum likelihood for the final estimate, or *Burg's method* for short series, which in this simulation was as accurate as least squares and never unstable. Yule-Walker remains useful as a quick start for other methods, for calculating partial autocorrelations, and for understanding what an autoregressive model says about correlations.

Two limits apply to the equations as such. They are linear only for autoregressive models. With [moving average](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/moving_average_models.md) terms the noise is correlated with recent values, and the simple derivation holds only for lags beyond the order $q$. And if the series has a trend or a jump, the $r_h$ describe that and not a memory. The equations will return a perfectly stationary model for it, without a warning.

## Questions

**1.** A series has $r_1=0.6$ and $r_2=0.5$. Estimate the models with one and with two lags, and the share of the variance that remains as noise in each.

<details>
<summary>Answer</summary>

One lag: $\phi=0.6$, noise share $1-0.36=0.64$. Two lags: $\phi_2=(0.5-0.36)/0.64=0.219$ and $\phi_1=0.6\cdot(1-0.219)=0.469$. The noise share is $0.64\cdot(1-0.219^2)=0.609$. The second lag reduces the noise only a little, though $r_2$ is large. Most of it had been handed on by the first lag.

</details>

**2.** Insert $\phi_1=3$ and $\phi_2=2$ into the equations. What do they give for $\rho(1)$, and what does this mean?

<details>
<summary>Answer</summary>

$\rho(1)=3/(1-2)=-3$, which is not possible for a correlation. The derivation assumed a stationary series whose noise is uncorrelated with the past, and for these coefficients there is none. One root of $r^2-3r-2=0$ is 3.56, far outside the unit circle. The equations can be solved, but the solution describes nothing.

The contradiction does not always show at once. For $\phi_1=0.5$ and $\phi_2=2$ one gets $\rho(1)=-0.5$, which looks fine, and only $\rho(2)=0.5\cdot(-0.5)+2=1.75$ gives the model away. It is safer to check the roots first.

</details>

**3.** Estimate one lag for the eight temperatures 3, 5, 4, 6, 8, 7, 5, 2 with Yule-Walker. Least squares gives 0.40. Why is the first estimate smaller?

<details>
<summary>Answer</summary>

$r_1=8/28=0.29$. Both use the products of seven neighboring pairs. Yule-Walker divides by the squares of all eight days, with deviations from the mean of all eight. Least squares uses as denominator only the first seven days, those that serve as predictors, with their own mean. The last day has the largest deviation of all, $-3$, and its square, 9 of 28, is missing in the second denominator. With eight values the ends of the series are a large part of it.

</details>

**4.** Two neighboring values of a series have the correlation 0.99. How sensitive are the coefficients of a model with two lags to errors in $r_2$?

<details>
<summary>Answer</summary>

$\phi_2=(r_2-0.9801)/0.0199$. An error of 0.001 in $r_2$ changes $\phi_2$ by 0.05, fifty times as much, and $\phi_1$ by the same amount in the other direction. The two predictors are almost the same, so the data say much about the sum of the coefficients and little about each of them. For a series that moves this slowly, look at its [differences](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/backward_shift_operator.md) first.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/dependence_and_identification.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/yule_walker_equations.ipynb).

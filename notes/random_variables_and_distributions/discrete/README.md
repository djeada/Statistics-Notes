# Discrete Distributions

Distributions for things that are counted. Which one fits depends on what is fixed in advance, and on what is counted.

| You ask | Fixed in advance | Distribution | The value is |
|---|---|---|---|
| How many of the $n$ attempts succeed? | the number of attempts | [Binomial](binomial_distribution.md) | the number of successes, 0 to $n$ |
| When does the first success come? | one success | [Geometric](geometric_distribution.md) | the number of that attempt, from 1 |
| How many failures come before the $r$-th success? | $r$ successes | [Negative binomial](negative_binomial_distribution.md) | the number of failures, from 0 |
| How many events happen in an hour, on a page, in a square kilometre? | the hour, the page, the area | [Poisson](poisson_distribution.md) | the number of events, from 0 |

They are related. The number of failures before the first success is the negative binomial distribution with $r=1$, and it is one less than the geometric distribution as it is defined here. With many attempts and a small chance in each, the binomial distribution comes close to the Poisson distribution with $\lambda=np$.

"More than 3" does not contain the 3, "at least 3" does. For counts this changes the answer, so read the question twice.

Back to [all distributions](../README.md).

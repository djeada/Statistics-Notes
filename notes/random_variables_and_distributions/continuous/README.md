# Continuous Distributions

Distributions for things that are measured. A single value has probability 0 here, and probabilities are areas under the density. The density itself can be larger than 1.

| Situation | Distribution | Possible values |
|---|---|---|
| Every place in an interval is as likely as every other | [Uniform](uniform_distribution.md) | from $a$ to $b$ |
| Waiting for the next event, when events come at a constant rate | [Exponential](exponential_distribution.md) | above 0 |
| Waiting for several such events, or another positive quantity with one peak | [Gamma](gamma_distribution.md) | above 0 |
| Many small influences are added up | [Normal](normal_distribution.md) | every number |
| Many small influences are multiplied | [Log-normal](log_normal_distribution.md) | above 0 |
| A share or a probability that is itself uncertain | [Beta](beta_distribution.md) | from 0 to 1 |

They are related. The exponential distribution is the gamma distribution with shape 1. The sum of independent waiting times with the same rate has a gamma distribution. If $Y$ is normal, then $e^Y$ is log-normal, and its mean is *larger* than $e$ to the mean of $Y$.

The gamma distribution is written with a shape $\alpha$ and a **rate** $\lambda$ here. SciPy and NumPy want the *scale* $1/\lambda$ instead.

Student's t, chi-square and F belong to calculations with samples and are in [Sampling and Sampling Distributions](../../sampling_and_sampling_distributions/README.md). Back to [all distributions](../README.md).

# Type I and Type II Errors: Exercises

These problems belong to the note [Type I and Type II Errors](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.ipynb).

## 1. Who notices the mistake?

Say in each case what a type I and a type II error would be, and who would notice it.

(a) A spam filter, with $H_0$: the message is legitimate.

(b) A factory checks deliveries, with $H_0$: the delivery is good.

(c) A trial of a new drug, with $H_0$: the drug does nothing.

<details>
<summary>Solution</summary>

(a) Type I: a real message disappears in the spam folder. Often nobody notices, neither the sender nor the receiver. Type II: spam arrives in the inbox and is seen at once.

(b) Type I: a good delivery is sent back. The supplier will complain. Type II: a bad one is accepted, and the customers notice it later.

(c) Type I: a useless drug is considered effective. Later studies may reveal it. Type II: a good drug is given up. This is hardly ever discovered, because nobody goes on studying it.

Errors that are noticed get corrected, and the test is adjusted until the complaints stop. The silent errors remain. So when the level is chosen, one should think hardest about the error that nobody will report.

</details>

## 2. A reading program

The scores of a reading test have the mean 100 and the standard deviation 15. A program is tried with 36 children. Suppose it raises the mean to 105. Calculate the threshold for the mean score and the power for a one-sided test at 0.05, a two-sided test at 0.05 and a two-sided test at 0.01. What happens in the one-sided test if the program *harms* and the true mean is 95?

<details>
<summary>Solution</summary>

The standard error is $15/\sqrt{36}=2.5$ points, so the true effect is two standard errors.

| Test | Threshold | Power |
| --- | ---: | ---: |
| one-sided, 0.05 | $100+1.645\cdot2.5=104.1$ | $1-\Phi(-0.355)=0.64$ |
| two-sided, 0.05 | $100+1.960\cdot2.5=104.9$ | $1-\Phi(-0.040)=0.52$ |
| two-sided, 0.01 | $100+2.576\cdot2.5=106.4$ | $1-\Phi(0.576)=0.28$ |

The one-sided test sees the improvement more often, because it spends its whole 5% on that side. The price appears when the program harms. With a true mean of 95 the one-sided test rejects with probability 0.0001. The result "not significant" then hides the damage. A one-sided test is right only if harm and no effect would lead to the same decision.

</details>

## 3. Twenty bulbs from the box

A dealer accepts a large delivery of light bulbs if at most one of 20 tested bulbs is defective. A share of 2% defective bulbs is considered good, 15% is unacceptable. Calculate the probabilities of both errors. How does the plan "test 40, reject if three or more are defective" compare?

<details>
<summary>Solution</summary>

A good delivery is rejected if two or more bulbs are defective. The probabilities of none and of one are $0.98^{20}=0.668$ and $20\cdot0.02\cdot0.98^{19}=0.272$, so the type I error has the probability $1-0.668-0.272=0.060$.

For a bad delivery the same terms are $0.85^{20}=0.039$ and $20\cdot0.15\cdot0.85^{19}=0.137$. It is accepted with probability $\beta=0.18$, and the power is 0.82.

With 40 bulbs and the limit 3, the errors are 0.046 and 0.05. Both have become smaller at the same time, which no shift of the limit with 20 bulbs could achieve. A level of exactly 0.05 cannot be reached, because counts jump.

</details>

## 4. Only eighty patients

A clinic can recruit 40 patients per group, and $\sigma=10$. Which true difference would the study find with a power of 80%? The doctors say that a difference of 3 points would already matter to patients. What do you advise?

<details>
<summary>Solution</summary>

The standard error of the difference is $10\sqrt{2/40}=2.24$. For a power of 80% the true difference must be $(1.960+0.842)\cdot2.24=6.3$ points, twice as much as what matters.

For a difference of 3 points the power is $\Phi(3/2.24-1.96)=\Phi(-0.62)=0.27$. In three of four cases a useful treatment would be missed, and if it is found, its size will be exaggerated. To find 3 points with 80%, one needs $2\cdot7.85\cdot10^2/3^2=174.4$, so 175 patients per group.

So: join forces with other clinics, reduce the scatter with a comparison within each patient, or do not start. It is no solution to write 6.3 into the application because the numbers then fit. The difference in the formula comes from the patients and not from the budget.

</details>

## 5. Not significant, but not empty either

Two groups of 50 with $\sigma=12$ are compared. The study was planned to find a difference of 8 points. The observed difference is 2 points. One reader says: "No effect." Another says: "Not significant, so we know nothing." Who is right?

<details>
<summary>Solution</summary>

Neither. The standard error is $12\sqrt{2/50}=2.4$, the p-value is 0.40, and the 95% interval goes from $-2.7$ to 6.7 points.

A difference of 8 lies outside. The study would have found it with probability $\Phi(8/2.4-1.96)=0.92$, and it did not. So a large effect is very unlikely, which is worth publishing. A small one remains possible. For a difference of 3 points the power was only 0.24, and 3 lies in the middle of the interval.

What a result without significance is worth depends on the power, and the interval shows it directly: what lies outside no longer fits the data, and what lies inside is still open.

</details>

## 6. Eighty to twenty

A company compares a new product with the old one in a trial with 100 people. To please as many as possible, it gives the new product to 80 and the old one to 20. How many people would a trial with this ratio need in order to be as precise as one with 50 and 50? When is an unequal split a good idea?

<details>
<summary>Solution</summary>

The standard error is $\sigma\sqrt{1/n_1+1/n_2}$. For 50 and 50 the root is 0.20, and for 80 and 20 it is 0.25. The small group dominates, and the 80 others cannot make up for it. Since the error falls like one over the square root of the size, the unequal trial needs $100\cdot(0.25/0.20)^2=156$ people.

For a given total the equal split is the best one: $\frac1{n_1}+\frac1{n_2}=\frac{n_1+n_2}{n_1n_2}$, and the product in the denominator is largest when both factors are equal.

An unequal split makes sense if one group is much cheaper. If patients with the usual treatment are on record anyway, more of them add precision at no cost. And if one group scatters more, it should be the larger one.

</details>

## 7. Checking the coin every ten tosses

A fair coin is tossed up to 100 times. After every ten tosses somebody calculates the two-sided exact p-value and stops if it is at most 0.05. Calculate the exact probability of a false alarm, by following how many heads there can be at each moment.

<details>
<summary>Solution</summary>

The program keeps the probability of every number of heads among the experiments that are still running. At each check it moves the rejected ones to `alarm`.

```python
from scipy.stats import binomtest

running, alarm = {0: 1.0}, 0  # heads so far -> probability
for tosses in range(1, 101):
    step = {}
    for heads, p in running.items():
        for new in (heads, heads + 1):
            step[new] = step.get(new, 0) + p / 2
    if tosses % 10 == 0:
        for heads in list(step):
            if binomtest(heads, tosses).pvalue <= 0.05:
                alarm += step.pop(heads)
        if tosses in (10, 20, 50, 100):
            print(f"after {tosses:3d} tosses: {alarm:.3f}")
    running = step
```

```text
after  10 tosses: 0.021
after  20 tosses: 0.054
after  50 tosses: 0.101
after 100 tosses: 0.143
```

Each single check keeps its level of 5%, and because counts jump, it even stays below it. Together they reach 14%. The second look is already enough to exceed the promised 5%. Without a limit on the number of tosses, the false alarm would come sooner or later with certainty.

</details>

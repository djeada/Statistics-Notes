# Null Hypothesis and P-value: Exercises

These problems belong to the note [Null Hypothesis and P-value](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/null_hypothesis.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/hypothesis_testing_and_confidence_intervals/null_hypothesis.ipynb).

## 1. Twelve pillows

Twelve people sleep for a week on their old pillow and for a week on a new one. Nine sleep better on the new one, two sleep worse, and one notices no difference (invented numbers). State a null hypothesis under which the result is a series of coin tosses, and calculate the one-sided and the two-sided p-value.

<details>
<summary>Solution</summary>

$H_0$: a person who notices a difference is as likely to prefer the old pillow as the new one. The person without a difference says nothing about the direction and is left out. That leaves 11 tosses with 9 heads. The number of ways to get 9, 10 or 11 heads is $55+11+1=67$, so

```math
P(X\geq9)=\frac{67}{2^{11}}=\frac{67}{2048}=0.033 ,
```

and the two-sided p-value is 0.065. Which one counts must be settled before the first night. This is the *sign test*. It does not use how much better anybody slept, and so it wastes information, but it needs no assumption about the distribution of sleep.

$H_0$ also contains the claim that nothing except the pillow could tip the coin. If everybody had the old pillow in the first week and the second week was cooler, it fails for another reason.

</details>

## 2. Too few to convince

Somebody claims to predict coin tosses. You plan a series and will be convinced only if the one-sided p-value is at most 0.05. What is the smallest number of tosses with which this is possible at all? And for 0.01? What is wrong with choosing the smallest number?

<details>
<summary>Solution</summary>

The best result is a perfect series, and its p-value is $0.5^n$. Four tosses give 0.0625, which is not enough. Five give 0.031, and for the level 0.01 one needs seven, with 0.0078. (In a two-sided test the value doubles, and six tosses are needed for 0.05.) An experiment with four tosses is decided before it begins.

With five tosses the claim passes only if *every* prediction is right. Somebody who really predicts 80% of the tosses correctly manages this with probability $0.8^5=0.33$ and fails in two of three cases. The smallest possible experiment protects against guessers, but it does not recognize the skill either.

</details>

## 3. Seven again

In a weekly lottery 6 of 49 numbers are drawn. A newspaper reports that the number 7 has come up in four consecutive weeks: "The probability of this is only 0.00022." The number is calculated correctly. Why is it not a p-value that speaks against a fair lottery?

<details>
<summary>Solution</summary>

In a given week the 7 is drawn with probability $6/49$, and four times in a row with $(6/49)^4=0.00022$.

But nobody had asked about the 7, or about these four weeks, beforehand. The story would have been the same with any other number and in any other month. A year has 49 possible starting weeks, and there are 49 numbers, so the expected number of such series is

```math
49\cdot49\cdot0.00022=0.54\quad\text{per year.}
```

About every second year a fair lottery produces the headline. A p-value answers how often $H_0$ brings about something as extreme, and "something" has to be fixed before looking. Here the data suggested the hypothesis and were then used to test it. The honest test is to watch the 7 in the coming weeks.

</details>

## 4. Six dogs

People say that dogs resemble their owners. A judge gets six photos of owners and six photos of their dogs and has to form six pairs. Three pairs are right. What is the null distribution, and what is the p-value? A student uses the binomial distribution with $n=6$ and $p=1/6$. What does he overlook? (Of the 720 possible arrangements 40 have three right pairs, 15 have four and one has six.)

<details>
<summary>Solution</summary>

A judge who sees no resemblance puts the dogs in random order. All $6!=720$ orders are equally likely, and

```math
P(\text{at least 3 right})=\frac{40+15+0+1}{720}=0.078 .
```

(Exactly five right pairs are impossible, since the sixth would then be right too.)

Every single pair is right with probability $1/6$, but the pairs are not independent. A dog that has been assigned is no longer available for the others. The binomial distribution ignores this and gives 0.062. The null distribution follows from the way the experiment was carried out, not from the probability of a single success.

</details>

## 5. When did you want to stop?

Two friends toss the same coin and get 9 heads and 3 tails. Anna had planned 12 tosses. Ben had planned to toss until the third tail, and that happened at the 12th toss. Both test whether the coin favors heads. Show that Anna's p-value is 0.073 and Ben's 0.033. How can the same tosses give two results?

<details>
<summary>Solution</summary>

For Anna, "at least as extreme" means 9 or more heads in 12 tosses. The number of ways is $220+66+12+1=299$, and $299/4096=0.073$.

For Ben it means that the third tail comes at toss 12 or later. This is the case if the first 11 tosses contain at most two tails, which can happen in $1+11+55=67$ ways, and $67/2048=0.033$.

The observed tosses are the same, but a p-value also adds up results that did *not* occur, and these depend on the plan. That is why the plan belongs in the report, including the rule for stopping. Some statisticians consider this an absurdity and prefer methods that use the observed data only. In [Bayesian statistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/extensions/bayesian_vs_frequentist.md) Anna and Ben come to the same conclusion.

</details>

## 6. Reading forty p-values

A laboratory has tested 40 different substances. Nine p-values are below 0.05 and 16 are above 0.5. Estimate how many of the 40 null hypotheses are true, and how many of the nine significant results are false alarms.

<details>
<summary>Solution</summary>

Under a true null hypothesis the p-value is spread evenly between 0 and 1, so half of these p-values lie above 0.5. Real effects rarely produce p-values that large. The 16 values above 0.5 therefore come almost entirely from true null hypotheses, and there must be about $16/0.5=32$ of those.

Of the 32, a share of 0.05 falls below 0.05, that is $32\cdot0.05=1.6$. So about one or two of the nine discoveries, 18%, are probably false. Nobody can say which. A collection of p-values tells more than each of them alone.

If some real effects are so weak that their p-values exceed 0.5, the number 32 is too large and the estimate errs on the careful side.

</details>

## 7. Two weak studies

Two independent studies of the same question yield one-sided p-values of 0.08 and 0.07. Neither is significant. A colleague multiplies them: "Together the p-value is 0.0056." Show that for two independent p-values under $H_0$

$$
P(UV\leq c)=c\thinspace(1-\ln c),
$$

and use this to correct him.

<details>
<summary>Solution</summary>

Under $H_0$ both $U$ and $V$ are spread evenly between 0 and 1. For a given $U=u$ the product is at most $c$ if $V\leq c/u$. For $u\leq c$ this is certain, and for larger $u$ it has the probability $c/u$. Averaging over $u$ gives

```math
P(UV\leq c)=c+\int_c^1\frac cu\thinspace du=c-c\ln c .
```

For $c=0.08\cdot0.07=0.0056$ this is $0.0056\cdot(1+5.18)=0.035$.

The product of two numbers below 1 is always small, even if nothing is going on. The colleague compared it with 0.05 as if it were spread evenly, which it is not. The right answer is still remarkable: two studies that fail separately can be convincing together. This is *Fisher's method* for combining p-values. It is valid only if all studies are included, not just the promising ones.

</details>

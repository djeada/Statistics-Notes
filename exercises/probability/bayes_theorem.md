# Bayes' Theorem: Exercises

These problems belong to the note [Bayes' Theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/bayes_theorem.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/probability/bayes_theorem.ipynb).

## 1. Who made it?

Three machines make 50%, 30% and 20% of all parts, with 2%, 3% and 5% defective. A defective part is found. How probable is each machine? There is money to overhaul one machine, so that it makes no more defective parts. Which should it be?

<details>
<summary>Solution</summary>

In 1,000 parts there are $500\cdot0.02=10$ defective ones from the first machine, $300\cdot0.03=9$ from the second and $200\cdot0.05=10$ from the third, 29 together. The probabilities are $10/29=0.345$, $9/29=0.310$ and $0.345$.

Overhauling the first or the third removes 10 of 29 defective parts, the second 9. So it hardly matters. The third machine has by far the worst rate, but it makes few parts. The first is the best machine and causes just as much waste. Look at the product of rate and share, and not at the rate alone.

</details>

## 2. The blue cab

In a town 85% of the cabs are green and 15% blue. After an accident at night a cab drove away. A witness says it was blue. Tests show that at night this witness names the right color in 80% of the cases, for both colors. How probable is a blue cab? (This problem comes from the psychologists Daniel Kahneman and Amos Tversky.) What if a second witness also says blue?

<details>
<summary>Solution</summary>

In odds: before the statement $15:85$, and the likelihood ratio is $0.8/0.2=4$. So the odds become $60:85$, and the probability is $60/145=0.41$. The cab was more likely green, in spite of a good witness. Most people answer 80%, because they forget how rare blue cabs are.

A second witness of the same quality multiplies by 4 again, which gives $240:85$ or $0.74$. This is allowed only if the two judged independently. If they talked before they were asked, or if a lamp made every green cab look blue, the second statement adds little or nothing, and we stay near $0.41$.

The prior also needs a thought. If mostly blue cabs drive in that quarter at night, 15% is the wrong number.

</details>

## 3. How to improve a test

One in 100 people of a screening has a disease. The test finds 90% of them and gives a false alarm for 8% of the healthy. (a) What does a positive result mean? (b) The laboratory can do one of three things: find all sick people, halve the false alarms, or offer the test only to a group in which one in 10 is ill. What does each do for a positive result?

<details>
<summary>Solution</summary>

(a) Of 10,000 people, 100 are ill and 90 of these are positive. Of the 9,900 healthy ones 792 are positive. So $90/882=0.102$.

(b) Finding all sick people changes the 90 into 100, and $100/892=0.112$. That hardly helps. Halving the false alarms gives $90/(90+396)=0.185$. In a group with 10% ill, 900 of 1,000 sick people and 720 of 9,000 healthy ones are positive, and $900/1620=0.556$.

For a rare disease the false alarms decide what a positive result means, and the group matters most. But the question was only about positive results. The 10 sick people whom the test misses care about the first improvement. And whoever restricts the screening to a risk group misses the sick people outside it.

</details>

## 4. Prize and meeting

Of the mails you receive, 40% are spam. The word "prize" occurs in 50% of the spam and 5% of the other mails, the word "meeting" in 1% of the spam and 10% of the others. How probable is spam (a) if a mail contains "prize", (b) if it contains both? Which assumption do you need in (b), and when does it fail?

<details>
<summary>Solution</summary>

The prior odds are $40:60=2:3$. The word "prize" has the likelihood ratio $0.50/0.05=10$ and "meeting" has $0.01/0.10=\frac1{10}$.

(a) $20:3$, so $20/23=0.87$. (b) The two factors cancel, and we are back at $2:3$, which is $0.40$.

In (b) the words must be conditionally independent: among spam mails, those with "prize" contain "meeting" as often as the others, and the same among the good mails. A program that treats all words like this is called *naive Bayes*. It fails when words come together. "Prize", "winner" and "congratulations" are one piece of evidence and not three. Multiplying their ratios gives probabilities like $0.99999$ that are far too certain, although the decision, spam or not, is often still right.

</details>

## 5. The lost keys

Your keys are in your coat with probability $0.6$ or in your bag with probability $0.4$. If you search the right place, you find them with probability $0.8$. You search the coat and find nothing. Where are the keys now? You search the coat again, in vain. And now? Where should you have searched the second time?

<details>
<summary>Solution</summary>

"Nothing found in the coat" has probability $0.2$ if they are there and 1 if they are in the bag. So

```math
P(\text{coat}\mid\text{not found})=\frac{0.6\cdot0.2}{0.6\cdot0.2+0.4\cdot1}=\frac{0.12}{0.52}=0.231 .
```

After a second vain search the odds $12:40$ are multiplied by $0.2$ once more: $2.4:40$, or $0.057$.

The second search should have been in the bag. There it succeeds with probability $0.769\cdot0.8=0.62$, compared with $0.231\cdot0.8=0.18$ in the coat. Finding nothing is evidence too. It is strong if the search was careful, and it is worthless if one hardly looked. Search teams for lost ships and planes keep a map of such probabilities and update it after every day at sea.

</details>

## 6. The lazy host

In the game with three doors you pick door 1. The host knows where the car is and always opens another door with a goat. But if he has the choice, he always takes door 3, because it is next to him. How good is switching if he opens door 3? And if he opens door 2? And on average over many games?

<details>
<summary>Solution</summary>

| car behind | probability | he opens |
|---|--:|---|
| 1 | $\frac13$ | 3 (he has the choice) |
| 2 | $\frac13$ | 3 (he must) |
| 3 | $\frac13$ | 2 (he must) |

If he opens door 3, the car is behind 1 or 2, with equal weights. Switching wins with probability $\frac12$. If he opens door 2, he had to, and the car is certainly behind 3. Switching wins with probability 1.

He opens door 3 in two thirds of the games, so the average is $\frac23\cdot\frac12+\frac13\cdot1=\frac23$, as with the usual host. The habit of the host gives us information in some games and takes it away in others. It cannot change the average, because whoever always switches wins exactly when the first pick was wrong.

</details>

## 7. How many positive tests?

A disease has prior probability 1%. A positive test has the likelihood ratio $11.25$, and repeated tests are independent given the state of the person. How many positive results in a row are needed until the disease has a probability of more than 99%? Find a rule for other numbers. What does a single negative result with the ratio $0.109$ do in between?

<details>
<summary>Solution</summary>

The odds must rise from $1:99$ to more than $99:1$, by a factor of more than $99\cdot99=9801$. Since $11.25^3=1424$ and $11.25^4=16018$, four tests are needed. On the way the probability is $0.102$, $0.561$, $0.935$ and $0.994$.

Logarithms turn the products into sums. The number of tests is the smallest whole number above

```math
\frac{\ln9801}{\ln11.25}=\frac{9.19}{2.42}=3.80 .
```

So each result adds a fixed amount to the logarithm of the odds: a positive one $+2.42$, a negative one $\ln0.109=-2.22$. A negative result takes back a little less than one positive result has given. This is why the logarithm is a natural scale for evidence. It is also the scale on which [logistic regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/logistic_regression.md) adds up the contributions of its variables.

</details>

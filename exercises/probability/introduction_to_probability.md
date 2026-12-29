# Introduction to Probability: Exercises

These problems belong to the note [Introduction to Probability](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/introduction_to_probability.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/probability/introduction_to_probability.ipynb).

## 1. Three bets

Two fair dice are thrown. A stall at a fair offers three bets: (a) the sum is 8, (b) the sum is at least 10, (c) both dice show the same number. Each bet costs one euro and pays six euros if it wins. Which of them would you take?

<details>
<summary>Solution</summary>

Count among the 36 equally likely pairs. The sum 8 comes from (2,6), (3,5), (4,4), (5,3) and (6,2), which are 5 pairs. The sums 10, 11 and 12 come from $3+2+1=6$ pairs. There are 6 doubles.

So (a) has probability $5/36=0.139$, and (b) and (c) have $6/36=0.167$. A payment of six euros is worth $6\cdot5/36=0.83$ euros on average in (a) and exactly 1 euro in (b) and (c). The bets (b) and (c) are fair, and (a) loses 17 cents a time. The sum 8 may feel more likely than "three rare sums", but the three together have one pair more.

</details>

## 2. Neither heart nor face

One card is drawn from a deck of 52. What is the probability that it is neither a heart nor a face card (jack, queen, king)?

<details>
<summary>Solution</summary>

It is easier to count what is excluded. There are 13 hearts and 12 face cards, but the jack, queen and king of hearts are in both groups. So $13+12-3=22$ cards are excluded and 30 are left. The probability is $30/52=15/26=0.577$.

Whoever forgets the overlap excludes 25 cards and gets $27/52$. The [axioms](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/axioms_of_probability.md) turn this correction into a general rule.

</details>

## 3. A die that passes a test

A die is loaded: 1 and 2 have probability $0.1$ each, the faces 3 to 6 have $0.2$ each. Check that this is a possible model. Find the probabilities of an even number and of at least 5, and the expected value. Somebody tests the die by counting even numbers in 10,000 throws. What will the test show?

<details>
<summary>Solution</summary>

No number is negative, and the sum is $2\cdot0.1+4\cdot0.2=1$, so the model is possible. An event is the sum of its outcomes:

```math
P(\text{even})=0.1+0.2+0.2=0.5,\qquad P(\text{at least 5})=0.2+0.2=0.4 .
```

The expected value is $0.1\cdot(1+2)+0.2\cdot(3+4+5+6)=3.9$ instead of $3.5$.

The test will show about 5,000 even numbers, just like a fair die. It looks at one event only, and this one has the right probability by accident. To test a die, count all six faces.

</details>

## 4. An argument from the 18th century

How probable is at least one head in two tosses of a fair coin? The mathematician d'Alembert reasoned like this: "If the first toss is a head, the game is over. So there are three cases: H, TH and TT. Two of them are good, and the probability is $2/3$." Where is the mistake, and how can one keep his three cases and still get the right answer?

<details>
<summary>Solution</summary>

The three cases are a correct sample space, but they are not equally likely. H is a whole half of all games. TH and TT share the other half and have $1/4$ each. With these weights

```math
P(\text{at least one head})=\frac12+\frac14=\frac34 .
```

The usual way is to imagine the second toss even if it is not needed. Then HH, HT, TH and TT are equally likely, and three of the four are good. Stopping early changes how long the game lasts and not who wins. It is the same mistake as with the six combinations of dice in the note: listing cases does not make them equal.

</details>

## 5. Greasy keys

A door opens with a code of four digits. The keys 2, 5 and 8 are greasy and all others are clean. How many codes are possible? Compare this with a door that has four greasy keys and one that has two. Which code is the safest against somebody who looks at the keys?

<details>
<summary>Solution</summary>

With three greasy keys one digit appears twice. There are 3 choices for this digit, and four places with two equal digits have $4!/2!=12$ orders. That makes $3\cdot12=36$ codes.

Four greasy keys mean four different digits, and only $4!=24$ orders. With two greasy keys each place has 2 choices, but the two codes with only one digit do not count: $2^4-2=14$. So a repeated digit makes the code safer, which surprises most people. With four greasy keys the thief knows how often each digit is used. With three he does not.

A thief with three tries still opens the door with probability $3/36=1/12$, compared with $3/10{,}000$ on a clean keypad. The best protection is a cloth.

</details>

## 6. The larger die

Two fair dice are thrown. Find the expected value of the larger number (if both are equal, it is that number). What is the expected value of the smaller one?

<details>
<summary>Solution</summary>

The larger number is at most $k$ in $k^2$ pairs, so it is exactly $k$ in $k^2-(k-1)^2=2k-1$ pairs. These are 1, 3, 5, 7, 9 and 11 pairs, 36 together. Hence

```math
E(\text{larger})=\frac{1\cdot1+2\cdot3+3\cdot5+4\cdot7+5\cdot9+6\cdot11}{36}=\frac{161}{36}=4.47 .
```

For the smaller number no new count is needed. In every pair the larger and the smaller add up to the sum, and the sum has the average 7. So the smaller one has the average $7-161/36=91/36=2.53$. Averages may be added and subtracted even if the two quantities depend on each other, as they clearly do here.

</details>

## 7. The forecaster's record

Last year a forecaster said "rain with probability 70%" on 40 days, and it rained on 22 of them. She said "20%" on 60 days, and it rained on 12. What do you think of her forecasts?

<details>
<summary>Solution</summary>

A probability for a single day can be neither right nor wrong, but a collection of days can be checked. In the second group it rained on $12/60=20$% of the days, exactly as announced. In the first group it rained on $22/40=55$% instead of 70%, on 22 days instead of the expected 28.

Could that be bad luck? If the 70% were right and the days independent, 22 or fewer rainy days would occur with probability $0.03$. That is a reason for doubt. But rainy days come in spells, so the 40 days are worth fewer independent ones, and the probability is really larger. Look at more years before you blame her.

A good record alone does not make a useful forecast either. Somebody who says "34%" every day would also be right on average for these 100 days, and nobody would learn when to take an umbrella.

</details>

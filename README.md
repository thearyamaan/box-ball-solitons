# Box-ball solitons

If each of n boxes starts with a ball with probability p, how long is the longest soliton? In
simulations it grows like log n when p is below 50%, like √n at exactly 50%, and in step with n
above 50%. Below 50%, the number of solitons of every size also matches the known formula: at 30%,
every 1,000 boxes hold about 154 solitons of size 1, 36 of size 2, 12 of size 3 and 5 of size 4.
Clumping the same number of balls together makes the longest soliton grow faster, at the rate theory gives.

**Try it:** [an interactive version](https://thearyamaan.github.io/box-ball-solitons/) in your browser.

<img src="figures/graph2_growth.png" width="620" alt="Average longest soliton against number of boxes, on log scales, for five values of p">

Dots are averages over 200 random rows. Dotted lines are the predictions, with nothing fitted.

## The rules

A carrier walks along a row of boxes from left to right, picking up every ball it meets and
dropping one ball into each empty box while it is holding any. One full walk is one time step.
After many steps the balls settle into groups, called solitons, that move at a speed equal to
their size and [come out of collisions unchanged](figures/graph1_solitons.png).

## Why a random walk gives the answer

The longest soliton is as long as the most balls the carrier holds on its first walk. That load
goes up by 1 at a ball and down by 1 at an empty box, but never below 0, so with random balls it
is a random walk with a floor at 0. Below 50% it keeps falling back to 0, and each extra ball of
height is harder to reach by a constant factor, which gives log n. At 50% it wanders, and
reaches about 1.25√n. Above 50% it climbs by 2p − 1 per box, which gives (2p − 1)n.

[The notebook](experiments.ipynb) ends with a full proof of the log n part.

## How close to 50% counts as 50%?

<img src="figures/graph3_one_curve.png" width="620" alt="Longest soliton divided by root n, against (2p − 1) times root n, for three row lengths">

**Answer:** it depends on the length of the row. What matters is the gap 2p − 1 compared with
1/√n. At 49%, the longest soliton is about three quarters of its 50% length with 1,000 boxes, but
less than a sixth of it with 1,000,000.

## How many solitons of each size?

<img src="figures/graph4_sizes.png" width="620" alt="Solitons in every 1,000 boxes against their size, on a log scale, for three values of p">

You can list every soliton without moving a ball. Remove every ball that has an empty box straight
after it, together with that box, and repeat until no balls are left. Round 1 removes one pair for
every soliton, round 2 one for every soliton of size 2 or more, and so on.

Counted that way on 100 random rows of 100,000 boxes, sizes 1 to 4 agree with Ferrari and
Gabrielli's formula to within 0.2%. The rare large sizes are the least certain.

## What if neighbouring boxes are linked?

<img src="figures/graph5_linked.png" width="620" alt="Average longest soliton against number of boxes, for three amounts of clumping with 30% balls">

Let the chance of a ball be a after a ball and b after an empty box. From the second ball on, each extra
ball the carrier holds is then a / (1 − b) times as likely, instead of p / (1 − p).
[The notebook](experiments.ipynb) has the working, which was saved before any linked row was measured.

With 30% balls in every row, each tenfold longer row adds:

| a | Predicted | Measured |
|---|---|---|
| 0.3 (not linked) | 2.72 | 2.74 ± 0.05 |
| 0.6 | 7.13 | 7.09 ± 0.14 |
| 0.8 | 17.24 | 17.26 ± 0.28 |

The number after ± is the standard error. Two rows can have the same number of balls and very different
solitons, because what matters is how the balls are arranged.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest
jupyter notebook experiments.ipynb
```

The tests include running 300 random rows until their solitons separate, to check that the
carrier's biggest load really is the longest soliton, and that the list of sizes is right. The notebook takes under a minute.

## Limits

These are known results, checked by simulation, and the log n growth is also proved. None of them is new. They cover two kinds of random start:
every box filled independently, and boxes linked only to the one before. The linked rows were measured
at 30% balls only.

## Papers

- Levine, Lyu and Pike, [Double jump phase transition in a soliton cellular automaton](https://lionellevine.github.io/box-ball.pdf). It proves the three kinds of growth, and its Lemma 2.2 is the shortcut used here.
- Ferrari and Gabrielli, [BBS invariant measures with independent soliton components](https://arxiv.org/abs/1812.02437). The formula for the number of solitons of each size. It covers linked starts too.
- Mucciconi, Sasada, Sasamoto and Suda, [Relationships between two linearizations of the box-ball system](https://www.cambridge.org/core/journals/forum-of-mathematics-sigma/article/relationships-between-two-linearizations-of-the-boxball-system-kerovkirillovreschetikhin-bijection-and-slot-configuration/24D773C52EF01F6C1A4954BA9EA23CE4)
- Imamura, Mucciconi, Sasamoto and Scrimshaw, [Skew column RSK dynamics and the box-ball system](https://arxiv.org/abs/2606.17525)
- Croydon, Kato, Sasada and Tsujimoto, [Dynamics of the box-ball system with random initial conditions via Pitman's transformation](https://arxiv.org/abs/1806.02147)

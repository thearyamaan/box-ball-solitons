"""The box-ball system.

A row is a list of 0s and 1s: 1 is a box holding a ball, 0 is an empty box.
Every box past the right-hand end of the row counts as empty.
"""

import numpy as np


def step(row):
    """Return the row after one walk of the carrier, from left to right."""
    new_row = []
    load = 0  # how many balls the carrier is holding
    for box in row:
        if box == 1:  # pick the ball up, leaving the box empty
            load += 1
            new_row.append(0)
        elif load > 0:  # empty box: drop one ball into it
            load -= 1
            new_row.append(1)
        else:  # empty box and nothing to drop
            new_row.append(0)
    # Keep walking into the empty boxes on the right until nothing is left.
    return new_row + [1] * load


def run(row, steps):
    """Return the row at times 0, 1, ..., steps, as one 2D array (one line per time)."""
    rows = [list(row)]
    for _ in range(steps):
        rows.append(step(rows[-1]))
    width = len(rows[-1])  # rows never get shorter, so the last is the widest
    return np.array([r + [0] * (width - len(r)) for r in rows])


def longest_soliton(row):
    """Return the length of the longest soliton: the carrier's biggest load.

    A ball counts +1 and an empty box -1. The load is the running total minus
    its lowest value so far, counting the 0 at the start. Subtracting that
    lowest value is what stops the load from going below 0.
    """
    moves = 2 * np.asarray(row, dtype=np.int32) - 1
    total = np.concatenate(([0], np.cumsum(moves, dtype=np.int32)))
    load = total - np.minimum.accumulate(total)
    return int(load.max())


def count_solitons(row):
    """Return the number of solitons: the balls followed by an empty box."""
    row = list(row) + [0]  # so that a ball in the last box is counted too
    return sum(a == 1 and b == 0 for a, b in zip(row, row[1:]))


def soliton_sizes(row):
    """Return the size of every soliton in the row, biggest first, without moving a ball.

    Each round removes every ball that has an empty box straight after it,
    together with that box, and closes the row up. The number of pairs removed
    in round k is the number of solitons of size k or more.
    """
    row = np.asarray(row, dtype=np.int8)
    removed = []  # how many pairs each round takes out
    while row.any():
        row = np.append(row, 0)  # the box past the end is empty, so a last ball has a pair
        ball = np.flatnonzero((row[:-1] == 1) & (row[1:] == 0))
        removed.append(len(ball))
        row = np.delete(row, np.concatenate((ball, ball + 1)))
    sizes = []
    for size in range(len(removed), 0, -1):
        # This round's pairs include one for each bigger soliton, which is already listed.
        sizes += [size] * (removed[size - 1] - len(sizes))
    return sizes


def group_sizes(row):
    """Return the sizes of the groups of touching balls, from left to right.

    These are the soliton sizes only once the solitons have separated.
    """
    sizes = []
    size = 0
    for box in list(row) + [0]:
        if box == 1:
            size += 1
        elif size > 0:
            sizes.append(size)
            size = 0
    return sizes


def random_row(n, p, rng):
    """Return n boxes, each holding a ball with probability p."""
    return (rng.random(n) < p).astype(np.int8)


def linked_row(n, a, b, rng):
    """Return n boxes where the chance of a ball depends on the box before.

    It is a straight after a ball and b straight after an empty box, so the
    share of balls is b / (1 - a + b). When a is bigger than b, balls clump.

    A run of balls goes on with chance a each time, and a run of empty boxes
    with chance 1 - b, so the run lengths are geometric. Drawing whole runs
    gives the same rows as drawing box by box, but much faster.
    """
    ball_first = rng.random() < b / (1 - a + b)
    is_ball = np.arange(n) % 2 == (0 if ball_first else 1)  # runs take turns
    lengths = np.where(is_ball, rng.geometric(1 - a, n), rng.geometric(b, n))
    needed = np.searchsorted(np.cumsum(lengths), n) + 1  # enough runs to fill n boxes
    return np.repeat(is_ball[:needed], lengths[:needed])[:n].astype(np.int8)


def average_longest(n, p, repeats, rng):
    """Return the average longest soliton over many random rows, and its standard error."""
    longest = [longest_soliton(random_row(n, p, rng)) for _ in range(repeats)]
    return np.mean(longest), np.std(longest, ddof=1) / np.sqrt(repeats)


def expected_counts(p, largest=50):
    """Return how many solitons of size 1, 2, ..., largest to expect per box.

    This is Ferrari and Gabrielli's formula for boxes filled independently with
    chance p, which must be below 50%. Position 0 of the answer is size 1.
    """
    if not 0 < p < 0.5:
        raise ValueError("the formula needs p between 0 and 50%")
    size = np.arange(1, largest + 1)
    q = np.zeros(largest)
    for k in size:  # from the smallest size up
        smaller = size[: k - 1]
        q[k - 1] = (p * (1 - p)) ** k / np.prod((1 - q[: k - 1]) ** (2 * (k - smaller)))
    counts = np.zeros(largest)
    for k in size[::-1]:  # from the largest size down
        room = 1 - 2 * p + np.sum(2 * (size[k:] - k) * counts[k:])
        counts[k - 1] = q[k - 1] / (1 - q[k - 1]) * room
    return counts

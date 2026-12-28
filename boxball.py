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


def average_longest(n, p, repeats, rng):
    """Return the average longest soliton over many random rows, and its standard error."""
    longest = [longest_soliton(random_row(n, p, rng)) for _ in range(repeats)]
    return np.mean(longest), np.std(longest, ddof=1) / np.sqrt(repeats)

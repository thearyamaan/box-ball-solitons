"""Checks for boxball.py. Run them with: pytest"""

import numpy as np

from boxball import count_solitons, group_sizes, longest_soliton, random_row, run, step


def boxes(text):
    return [int(c) for c in text]


def test_step_moves_the_balls_as_worked_out_by_hand():
    first = step(boxes("11100001"))
    assert first == boxes("000111001")
    assert step(first) == boxes("00000011011")


def test_step_ignores_empty_boxes_on_the_right():
    assert step(boxes("11100001" + "00000")) == boxes("000111001" + "0000")


def test_a_lone_soliton_moves_its_own_length_each_step():
    for size in range(1, 6):
        after_four = run([1] * size, 4)[-1]
        assert list(np.flatnonzero(after_four)) == list(range(4 * size, 5 * size))


def test_run_never_gains_or_loses_a_ball():
    rng = np.random.default_rng(1)
    history = run(random_row(200, 0.45, rng), 50)
    assert len(history) == 51
    assert set(history.sum(axis=1)) == {history[0].sum()}


def test_longest_soliton_small_rows():
    assert longest_soliton(boxes("11100001")) == 3
    assert longest_soliton(boxes("11011")) == 3  # not 2
    assert longest_soliton(boxes("00000")) == 0
    assert longest_soliton([]) == 0


def test_longest_soliton_matches_counting_the_load_one_box_at_a_time():
    rng = np.random.default_rng(2)
    for p in (0.3, 0.5, 0.7):
        row = random_row(5_000, p, rng)
        load = biggest = 0
        for box in row:
            load = load + 1 if box == 1 else max(load - 1, 0)
            biggest = max(biggest, load)
        assert longest_soliton(row) == biggest


def test_count_solitons():
    assert count_solitons(boxes("11100001")) == 2  # the last ball counts
    assert count_solitons(boxes("00000")) == 0
    rng = np.random.default_rng(3)
    n, p = 100_000, 0.4
    assert abs(count_solitons(random_row(n, p, rng)) / (p * (1 - p) * n) - 1) < 0.02


def test_shortcut_agrees_with_running_the_system():
    """The main check: 300 random rows, each run until its solitons separate.

    step() adds empty boxes when it needs them, so no padding is added here.
    """
    rng = np.random.default_rng(4)
    for _ in range(300):
        row = random_row(30, 0.4, rng)
        final = row
        for _ in range(100):
            final = step(final)
        sizes = group_sizes(final)
        assert max(sizes, default=0) == longest_soliton(row)
        assert len(sizes) == count_solitons(row)

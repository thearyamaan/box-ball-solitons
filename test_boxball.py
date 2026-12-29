"""Checks for boxball.py. Run them with: pytest"""

import numpy as np
import pytest

from boxball import (count_solitons, expected_counts, group_sizes, linked_row, longest_soliton,
                     random_row, run, soliton_sizes, step)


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


def test_soliton_sizes_small_rows():
    assert soliton_sizes(boxes("1101000100")) == [2, 1, 1]  # worked out by hand
    assert soliton_sizes(boxes("11011")) == [3, 1]  # the balls at the end count too
    assert soliton_sizes(boxes("00000")) == []
    assert soliton_sizes([]) == []


def test_soliton_sizes_fit_the_other_functions():
    rng = np.random.default_rng(5)
    for p in (0.2, 0.4, 0.5, 0.7):
        row = random_row(2_000, p, rng)
        sizes = soliton_sizes(row)
        assert sum(sizes) == row.sum()
        assert sizes[0] == longest_soliton(row)
        assert len(sizes) == count_solitons(row)


def test_soliton_sizes_agree_with_running_the_system():
    """300 random rows, each run until its solitons separate, comparing every size."""
    rng = np.random.default_rng(6)
    for _ in range(300):
        row = random_row(30, 0.4, rng)
        final = row
        for _ in range(100):
            final = step(final)
        assert sorted(group_sizes(final), reverse=True) == soliton_sizes(row)


def test_expected_counts_add_up():
    for p in (0.1, 0.2, 0.3, 0.4):
        counts = expected_counts(p)
        assert len(counts) == 50
        # One ball-then-empty pair for each soliton, and each soliton of size k has k balls.
        assert counts.sum() == pytest.approx(p * (1 - p), rel=1e-6)
        assert counts @ np.arange(1, 51) == pytest.approx(p, rel=1e-6)


def test_expected_counts_match_simulated_rows():
    rng = np.random.default_rng(7)
    n, repeats = 100_000, 10
    for p in (0.2, 0.3, 0.4):
        counts = sum(np.bincount(soliton_sizes(random_row(n, p, rng)), minlength=5)[1:5]
                     for _ in range(repeats)) / (n * repeats)
        assert counts == pytest.approx(expected_counts(p)[:4], rel=0.05)


def test_expected_counts_refuses_half_full_or_more():
    for p in (0.5, 0.7):
        with pytest.raises(ValueError):
            expected_counts(p)


def test_linked_row_follows_its_two_chances():
    rng = np.random.default_rng(8)
    n = 1_000_000
    for a, b in ((0.6, 0.3 * 0.4 / 0.7), (0.8, 0.3 * 0.2 / 0.7), (0.1, 0.5)):
        row = linked_row(n, a, b, rng)
        before, after = row[:-1], row[1:]
        assert len(row) == n
        assert row.mean() == pytest.approx(b / (1 - a + b), abs=0.005)
        assert after[before == 1].mean() == pytest.approx(a, abs=0.005)
        assert after[before == 0].mean() == pytest.approx(b, abs=0.005)


def test_linked_row_starts_like_any_other_box():
    rng = np.random.default_rng(9)
    first = [linked_row(3, 0.8, 0.3 * 0.2 / 0.7, rng)[0] for _ in range(20_000)]
    assert np.mean(first) == pytest.approx(0.3, abs=0.015)


def test_linked_row_with_equal_chances_is_an_ordinary_row():
    """With a = b = p, every pattern of three boxes is as common as in an independent row."""
    rng = np.random.default_rng(10)
    p = 0.3
    rows = np.array([linked_row(3, p, p, rng) for _ in range(40_000)])
    for pattern in np.ndindex(2, 2, 2):
        share = np.mean((rows == pattern).all(axis=1))
        assert share == pytest.approx(np.prod([p if box else 1 - p for box in pattern]), abs=0.01)

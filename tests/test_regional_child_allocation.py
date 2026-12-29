"""Small independent oracles for the offline under-15 exchange study."""

from itertools import product
from pathlib import Path
from runpy import run_path

import numpy as np
import pytest

study = run_path(
    str(Path(__file__).parents[1] / "scripts/regional_child_allocation.py")
)
allocation = study["child_allocation"]
pairs = study["complementary_pairs"]
screen = study["training_screen"]
shares = study["fractional_child_shares"]


def test_local_child_preferences_recover_the_weighted_total_and_keep_empty_sizes():
    size = np.array([1, 5, 5, 5, 7, 3])
    kids = np.array([0, 0, 1, 1, 6, 2])
    weights = np.array([2, 0.5, 1, 0.5, 1, 0])
    training = np.eye(7, dtype=int)
    actual = shares(size, kids, weights, training)
    expected = np.eye(7)
    expected[4] = [0.25, 0.75, 0, 0, 0, 0, 0]
    np.testing.assert_array_equal(actual, expected)
    np.testing.assert_array_equal(training, np.eye(7))
    mass = np.bincount(size - 1, weights=weights, minlength=7)
    assert mass @ actual @ np.arange(7) == weights @ kids


@pytest.mark.parametrize(
    ("size", "kids", "weight"),
    [(8, 1, 1), (5, 5, 1), (5, -1, 1), (5, 1, -1), (5, 1, np.nan), (5, 1, 0)],
)
def test_local_child_preferences_reject_invalid_inputs(size, kids, weight):
    with pytest.raises(ValueError, match="fractional weights"):
        shares(np.array([size]), np.array([kids]), np.array([weight]), np.eye(7))


def test_adjust_to_selected_homes_without_borrowing_between_tenures():
    result = allocation(
        np.array([3, 3, 3, 3, 7]),
        np.array([1, 1, 2, 2, 2]),
        np.array([0, 2, 0, 2, 6]),
        np.array([1.0, 3.0, 3.0, 1.0, 0.0]),
        np.array([2, 0, 0, 2, 0]),
    )
    np.testing.assert_array_equal(result.fractional[:, 2, :3], [[1, 0, 3], [3, 0, 1]])
    np.testing.assert_array_equal(
        result.conditional[:, 2, :3], [[0.5, 0, 1.5], [1.5, 0, 0.5]]
    )
    np.testing.assert_array_equal(result.actual[:, 2, :3], [[2, 0, 0], [0, 0, 2]])
    assert np.isfinite(result.conditional).all() and not result.conditional[:, 6].any()
    lower, upper = result.movement_bounds()
    assert lower[1, 2] == -2 and upper[0, 2] == 3
    template = np.eye(7)
    template[2] = [0.5, 0, 0.5, 0, 0, 0, 0]
    # The pooled score alone cannot see the opposite tenure discrepancies.
    assert not result.template_residual(template).any()
    for invalid in (np.eye(6), template * 2, template[::-1]):
        with pytest.raises(ValueError, match="distribution"):
            result.template_residual(invalid)


@pytest.mark.parametrize("weights", [[0.5, 0.5], [3.0, 1.0], [4.0, 1.1]])
def test_no_move_on_tie_or_conflicting_references(weights):
    result = allocation(
        np.array([2, 2]),
        np.ones(2, int),
        np.array([0, 1]),
        np.array(weights),
        np.array([0, 1]),
    )
    assert all(not b.any() for b in result.movement_bounds())


@pytest.mark.parametrize(
    "field,value",
    [
        (0, [0]),
        (0, [8]),
        (1, [3]),
        (2, [2]),
        (2, [-1]),
        (3, [0]),
        (3, [-1]),
        (3, [np.inf]),
        (3, [np.nan]),
        (4, [-1]),
        (4, [1.5]),
        (4, [1, 2]),
    ],
)
def test_reject_invalid_or_unsupported_households(field, value):
    inputs = [np.array([i]) for i in (2, 1, 1, 1.0, 1)]
    inputs[field] = np.array(value)
    with pytest.raises(ValueError):
        allocation(*inputs)


def test_exact_pairs_match_exhaustive_search_including_repeats():
    delta = np.array(
        [
            [2, 1, -1],
            [-2, -1, 1],
            [-2, -1, 1],
            [2, 1, -1],
            [-2, -1, 0],
            [0, 0, 0],
            [1, 2, 3],
            [-1, -2, -3],
        ]
    )
    expected = {
        (i, j)
        for i, j in product(range(len(delta)), repeat=2)
        if delta[i, 0] > 0 and not (delta[i] + delta[j]).any()
    }
    ix = pairs(delta, limit=100, rng=np.random.default_rng(1))
    assert set(zip(*ix, strict=True)) == expected
    assert len(ix[0]) == len(expected)
    for d in (delta[:0], delta[:1], delta[[0, 4]]):
        assert all(not len(a) for a in pairs(d, limit=2, rng=np.random.default_rng(1)))


def test_pair_budget_per_difference_is_distinct_and_reproducible():
    delta = np.repeat(np.array([[1, 2], [-1, -2], [3, 1], [-3, -1]]), 500, axis=0)
    a, b = pairs(delta, limit=7, rng=np.random.default_rng(73))
    assert len(a) == len(set(zip(a, b, strict=True))) == 14
    np.testing.assert_array_equal(delta[a], -delta[b])
    np.testing.assert_array_equal(
        (a, b), pairs(delta, limit=7, rng=np.random.default_rng(73))
    )
    for d in (delta.ravel(), delta.astype(float), delta * 4):
        with pytest.raises(ValueError, match="signed"):
            pairs(d, limit=7, rng=np.random.default_rng(1))


def test_training_screen_preserves_histogram_and_total_independently():
    residual = np.zeros((2, 7, 7))
    residual[0, 3, :4] = [2, -1, 0, -1]
    eligible = np.ones((2, 7), bool)
    # Move one household from 0 children to 3, or make an adverse change.
    start = np.array([21, 24, 22, 73])
    end = np.array([24, 21, 23, 72])
    eligible[1, 3] = False
    np.testing.assert_array_equal(
        screen(residual, eligible, start, end), [True, False, False, True]
    )
    # Histogram improves, but the total moves away from a perfect match.
    residual[0, 3, :4] = [1, -2, 1, 0]
    assert not screen(residual, eligible, np.array([21]), np.array([22]))[0]
    with pytest.raises(ValueError, match="tenure"):
        screen(residual, eligible, start, start + 7)
    with pytest.raises(ValueError, match="indices"):
        screen(residual, eligible, start, end - 100)

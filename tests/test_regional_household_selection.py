"""Small, synthetic examples for the three-region household experiment."""

from itertools import product
from pathlib import Path
from runpy import run_path

import numpy as np
import pytest

pilot = run_path(
    str(Path(__file__).parents[1] / "scripts" / "regional_household_selection.py")
)
references = pilot["renter_size_references"]
alternatives = pilot["unused_alternatives"]
cover_sevens = pilot["include_seven_person_support"]


def test_ranked_shortlist_restores_only_underrepresented_seven_person_groups():
    # Both highest-ranked households satisfy five-plus. Neither covers a seven.
    ranked = np.array([0, 1, 4, 3, 2, 6, 5])
    sizes = np.array([5, 6, 7, 7, 7, 7, 7, 7])
    tenure = np.array([1, 2, 1, 1, 1, 2, 2, 2])
    selected = np.array([0, 1, 5])
    actual = cover_sevens(ranked, selected, sizes, tenure, owners=1, renters=1, quota=2)
    # Keep existing IDs, respect score order and never reintroduce excluded ID 7.
    assert actual.tolist() == [0, 1, 3, 4, 5]
    assert selected.tolist() == [0, 1, 5]
    assert (
        cover_sevens(
            ranked, actual, sizes, tenure, owners=1, renters=1, quota=3
        ).tolist()
        == actual.tolist()
    )


def test_seven_person_support_does_not_require_one_distinct_candidate_per_copy():
    args = (np.array([0, 1]), np.array([0]), np.array([5, 7]), np.array([2, 2]))
    assert cover_sevens(*args, owners=0, renters=2, quota=1).tolist() == [0, 1]
    with pytest.raises(ValueError, match="seven-person owner"):
        cover_sevens(*args, owners=1, renters=0, quota=1)


@pytest.mark.parametrize(
    ("ranked", "selected"), [([1, 1], [1]), ([0], [1]), ([-1], [0]), ([0, 2], [0])]
)
def test_seven_person_shortlist_rejects_invalid_candidate_ids(ranked, selected):
    with pytest.raises(ValueError):
        cover_sevens(
            np.array(ranked),
            np.array(selected),
            np.array([7, 7]),
            np.array([1, 2]),
            owners=1,
            renters=1,
            quota=1,
        )


def test_order_sensitivity_permutations_cover_the_entire_draw():
    areas = ["z", "a", "y", "b", "c", "d", "e"]
    orders = pilot["municipal_orders"](areas, seed=20261263)
    assert orders["forward"] == tuple(areas)
    assert orders["reverse"] == tuple(reversed(areas))
    assert sorted(orders["shuffle"]) == sorted(areas)
    assert len(set(orders.values())) == 3
    assert orders == pilot["municipal_orders"](areas, seed=20261263)
    assert set(pilot["municipal_orders"](["a"], seed=2).values()) == {("a",)}


@pytest.mark.parametrize("areas", [[], ["a", "b", "a"]])
def test_municipal_order_requires_unique_sites(areas):
    with pytest.raises(ValueError, match="distinct municipalities"):
        pilot["municipal_orders"](areas, seed=1)


def test_size_arithmetic_respects_owners_floors_and_renter_support():
    # Ten 5+ homes with 20 extra people require ten sevens, nine already owners.
    # In the final area only one extra person remains, so a seven is impossible.
    actual = references(
        np.array([10, 10, 4, 5]),
        np.array([20, 15, 5, 1]),
        np.array([9, 5, 1, 0]),
        np.array([0.8, 0.1, 1.4, 0.3]),
        np.array([1, 0, 4, 4]),
    )
    assert actual.tolist() == [1, 0, 1, 0]


def test_rounding_preserves_regional_total_and_breaks_ties_in_area_order():
    counts = np.array([4, 4, 4])
    result = references(counts, counts, np.zeros(3, int), np.full(3, 0.5), counts)
    assert result.tolist() == [1, 1, 0]


def test_bounded_apportionment_minimizes_squared_error_for_small_cohorts():
    # Exercise both an active lower bound and caps needing redistribution.
    large = np.array([4, 6, 5])
    extra = np.array([7, 6, 7])
    owners = np.array([2, 0, 1])
    cap = np.array([3, 2, 5])
    possible = np.array(list(product([1], range(3), [1, 2])))
    for weights in product([0.05, 1.25, 2.9], repeat=3):
        expected = np.array(weights)
        actual = references(large, extra, owners, expected, cap)
        goal = min(5, max(2, int(sum(weights) + 0.5)))
        feasible = possible[possible.sum(axis=1) == goal]
        assert (actual == feasible).all(axis=1).any()
        optimum = ((feasible - expected) ** 2).sum(axis=1).min()
        assert ((actual - expected) ** 2).sum() == pytest.approx(optimum)


@pytest.mark.parametrize(
    ("extra", "owners", "expected", "capacity"),
    [(9, 0, 0.1, 4), (8, 0, 0.1, 3), (1, 1, 0.2, 4), (1, 0, np.nan, 3), (1, 0, -1, 0)],
)
def test_impossible_sizes_and_invalid_weights_fail(extra, owners, expected, capacity):
    with pytest.raises(ValueError):
        references(*(np.array([v]) for v in (4, extra, owners, expected, capacity)))


def test_shortlist_reopens_unused_control_equivalents_only():
    groups = np.array([1, 1, 1, 1, 2, 2, 3, 2])
    repeated = np.array([True, False, False, False, True, False, False, False])
    fresh = ~repeated
    fresh[3] = False
    weights = np.array([1, 0.003, 0.003, 3, 1, 0, 6, 0.005])
    assert alternatives(groups, repeated, fresh, weights, per_group=1).tolist() == [
        1,
        7,
    ]
    assert alternatives(groups, repeated, fresh, weights, per_group=5).tolist() == [
        1,
        2,
        7,
    ]
    assert not alternatives(groups, repeated, fresh, 0 * weights, per_group=3).size
    with pytest.raises(ValueError):
        alternatives(groups, repeated, repeated, weights, per_group=1)


remaining = pilot["remaining_copies"]
reuse = pilot["household_reuse"]


def test_shared_draw_reserves_later_cohorts_and_keeps_the_anchor_available():
    used = np.array([4, 0, 1, 0], dtype=np.uint8)
    later = np.array([3, 2, 7, 0], dtype=np.uint8)
    anchor = np.array([1, 5, 0, 0], dtype=np.uint8)
    veto = np.array([False, False, False, True])
    limit = remaining(used, later, anchor, veto)
    np.testing.assert_array_equal(limit, [1, 6, 0, 0])
    assert (limit >= anchor).all()
    # After committing all available copies, later fallbacks are still possible.
    np.testing.assert_array_equal(
        remaining(used + limit, 0 * later, later, veto), later
    )


def test_shared_capacity_matches_all_small_unsigned_allocations():
    for used, reserved, anchor in product(range(4), repeat=3):
        counts = [np.array([n], dtype=np.uint8) for n in (used, reserved, anchor)]
        veto = np.zeros(1, bool)
        if used + reserved + anchor > 3:
            with pytest.raises(ValueError, match="fallbacks"):
                remaining(*counts, veto, cap=3)
        else:
            assert remaining(*counts, veto, cap=3).item() == 3 - used - reserved


@pytest.mark.parametrize("index", range(3))
def test_veto_cannot_hide_existing_copies_or_reservations(index):
    inputs = np.zeros((3, 2), dtype=int)
    inputs[index, 1] = 1
    with pytest.raises(ValueError, match="fallbacks"):
        remaining(*inputs, np.array([False, True]))


@pytest.mark.parametrize(
    "bad",
    [
        np.array([-1]),
        np.array([9]),
        np.array([2**64 - 1], dtype=np.uint64),
        np.array([1.0]),
        np.array([True]),
        np.array([1, 2]),
        np.array([[1]]),
    ],
)
def test_shared_capacity_rejects_invalid_counts(bad):
    zero = np.zeros(1, int)
    with pytest.raises(ValueError, match="Align"):
        remaining(zero, bad, zero, np.zeros(1, bool))


@pytest.mark.parametrize("cap", [0, -1, 1.5, True, 2**64])
def test_shared_capacity_rejects_invalid_limits(cap):
    zero = np.zeros(1, int)
    with pytest.raises(ValueError):
        remaining(zero, zero, zero, np.zeros(1, bool), cap=cap)


def test_reuse_across_cohorts_counts_areas_separately_from_local_copies():
    first = np.array([[2, 0, 0, 1], [1, 1, 0, 0]])
    second = np.array([[2, 1, 0, 0]])
    assert reuse(first) == (1, 1)
    assert reuse(second) == (0, 1)
    assert reuse(np.vstack((first, second))) == (3, 2)
    assert reuse(np.zeros((0, 4), int)) == (0, 0)
    assert reuse(np.zeros((3, 0), int)) == (0, 0)


def test_reuse_is_invariant_to_order_and_conserves_placements():
    rng = np.random.default_rng(4401)
    x = rng.integers(0, 4, size=(12, 50), dtype=np.uint8)
    cross, local = reuse(x)
    assert (cross, local) == reuse(x[::-1, ::-1])
    assert cross + local + np.any(x, axis=0).sum() == x.sum()
    assert cross == sum(max(0, np.count_nonzero(column) - 1) for column in x.T)


@pytest.mark.parametrize(
    "bad", [np.array([1]), np.array([[1.0]]), np.array([[-1]]), np.array([[True]])]
)
def test_reuse_rejects_invalid_placements(bad):
    with pytest.raises(ValueError):
        reuse(bad)

"""Local matched proposals must keep the municipal safeguards and the roster."""

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest

from synthpopcan import _regional_repeats as repeats
from synthpopcan._municipal_fit import Municipality, Pool, build_model
from synthpopcan._regional_repeats import (
    match_labels,
    preserves_matches,
    replace_repeats,
)


def test_match_labels_accept_both_rosters_for_the_same_counts_and_empty_inputs():
    # Two adults and a child with flags A, A, B. The child can have A or B.
    cells = np.zeros((54, 2), dtype=np.uint8)
    cells[[34, 51]] = 1
    cells[[36, 50]] = 2
    labels = match_labels(cells, np.array([True, False]))
    assert labels[0] != labels[1]
    assert not preserves_matches(cells, labels, np.array([2, 0]), np.ones(2, int))
    assert match_labels(cells[:, :0], np.array([], dtype=bool)).size == 0


@pytest.mark.parametrize(
    ("adults", "languages", "match"),
    [
        (2, [1, 1], True),  # No children, even with mixed flags.
        (1, [2, 0], True),  # Unanimous, with an adult.
        (3, [2, 2], True),  # Both language groups outnumber the one child.
        (1, [1, 1], False),  # One adult cannot cover both flags.
        (0, [2, 0], False),  # No adult to match.
    ],
)
def test_match_labels_require_the_only_possible_answer(adults, languages, match):
    cells = np.zeros((54, 1), dtype=int)
    cells[34], cells[36] = sum(languages) - adults, adults
    cells[50:52, 0] = languages
    match_labels(cells, np.array([match]))
    with pytest.raises(ValueError, match="child matches"):
        match_labels(cells, np.array([not match]))


@pytest.mark.parametrize("flags", [None, [True], np.array([[True]]), np.array([1])])
def test_match_labels_require_a_boolean_vector(flags):
    with pytest.raises(ValueError, match="Boolean"):
        match_labels(np.zeros((54, 1), dtype=int), flags)


@pytest.fixture
def draw():
    pytest.importorskip("scipy.optimize")
    # One owner and two copies of one renter, all with a compatible alternative.
    cells = np.zeros((54, 4), dtype=np.int16)
    cells[[1, 7, 12]] = 1
    cells[5, :2] = cells[6, 2:] = 1
    cells[[36, 50]] = 2
    start = np.array([1, 0, 2, 0])
    site = Municipality(
        cells=cells,
        targets=cells @ start,
        weights=np.array([0.5, 0.5, 1.0, 1.0]),
        baseline=start,
        adult_reference=start,
        adults=cells[36:40],
        shelter=np.full(4, 900.0),
        seven_owners=0,
        seven_renters=0,
        moments=np.zeros((4, 4)),
        degree=np.zeros((3, 4)),
        degree_targets=np.zeros(3),
        child_shares=np.eye(7)[:, [0] * 7].T,
        penalty=np.zeros(4),
        two_person_tenure=(1, 2),
    )
    zero = np.zeros_like(start)
    pool = Pool(zero, zero, zero.astype(bool), start)
    return site, pool, start, zero, np.ones(4, dtype=bool)


@pytest.mark.parametrize(("source", "changed"), [(7, 8), (12, 16)])
def test_compensating_owner_change_cannot_hide_rental_housing_drift(
    draw, source, changed
):
    site, pool, start, _, matched = draw
    site.cells[source, [0, 3]] = 0
    site.cells[changed, [0, 3]] = 1
    site.targets[:] = site.cells @ start
    # Moving the owner and splitting the renters balances all broad cells
    # and improves the score, but shifts a rental bedroom or detached count.
    alternate = np.array([0, 1, 1, 1])
    np.testing.assert_array_equal(site.cells @ alternate, site.targets)
    copies, model = build_model(site, pool)
    assert model.cost @ model.reconstruct(copies.encode(alternate)) < (
        model.cost @ model.reconstruct(copies.encode(start))
    )
    labels = match_labels(site.cells, matched)
    assert not preserves_matches(site.cells, labels, start, alternate)
    np.testing.assert_array_equal(replace_repeats(*draw), start)


@pytest.mark.parametrize(("seconds", "expected"), [(0.1, [0.1] * 3), (60, [3, 10, 25])])
def test_bad_incumbents_retain_the_start_and_each_search_has_a_cap(
    draw, monkeypatch, seconds, expected
):
    limits = []

    def no_solution(cost, *, options, **kwargs):
        limits.append(options["time_limit"])
        values = [None, np.full_like(cost, np.nan), np.zeros_like(cost)]
        return SimpleNamespace(status=1, x=values[len(limits) - 1], fun=0)

    monkeypatch.setattr(repeats, "run_milp", no_solution)
    np.testing.assert_array_equal(replace_repeats(*draw, seconds=seconds), draw[2])
    assert limits == expected


def test_dollar_recount_failure_retains_verified_start(draw, monkeypatch):
    site, _, start, _, _ = draw
    np.testing.assert_array_equal(replace_repeats(*draw), [1, 0, 1, 1])
    original = repeats.check_allocation

    def recount(item, counts):
        original(item, counts)
        if not np.array_equal(counts, start):
            raise ArithmeticError("outside dollar tolerance")

    monkeypatch.setattr(repeats, "check_allocation", recount)
    np.testing.assert_array_equal(replace_repeats(*draw), site.baseline)


def test_decoded_option_is_rechecked_against_actual_cross_area_use(draw, monkeypatch):
    site, pool, start, _, matched = draw
    copies, _ = build_model(site, pool)
    blocked = copies.encode(np.array([1, 0, 1, 1]))
    monkeypatch.setattr(repeats, "_search", lambda *args: blocked)
    others = np.array([0, 0, 0, 1])
    result = replace_repeats(site, pool, start, others, matched)
    np.testing.assert_array_equal(result, start)


def test_invalid_start_or_time_limit_fails_before_search(draw):
    site, pool, start, others, matched = draw
    with pytest.raises(ValueError, match="time limit"):
        replace_repeats(*draw, seconds=float("nan"))
    site = replace(site, weights=np.array([1.0, 0.0, 1.0, 1.0]))
    unsupported = start[[1, 0, 2, 3]]
    with pytest.raises(ValueError, match="feasible allocation"):
        replace_repeats(site, pool, unsupported, others, matched)


def test_nearest_500_include_lower_unsigned_shelter_cost(draw):
    site = draw[0]
    # One close alternative below $900 and 500 more expensive ones above.
    costs = np.array([900, 899] + [1400] * 500, dtype=np.uint16)
    cells = np.repeat(site.cells[:, :1], costs.size, axis=1)
    site = replace(site, cells=cells, weights=np.ones(costs.size), shelter=costs)
    empty = np.zeros(costs.size, dtype=int)
    pool = Pool(empty, empty, empty.astype(bool), empty)
    start = empty.copy()
    start[0] = 2
    expanded = repeats._expand_pool(
        site, pool, start, empty, empty, np.flatnonzero(start > 1)
    )
    assert expanded.protected[1] == 1
    assert np.count_nonzero(expanded.protected[1:]) == 500

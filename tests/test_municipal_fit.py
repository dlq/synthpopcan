"""Tiny linked households for the common municipal fit."""

import sys
from dataclasses import replace

import numpy as np
import pytest

from scripts.regional_repeat_exchange import replace_repeats
from synthpopcan._municipal_fit import (
    Municipality,
    Pool,
    check_allocation,
    fit,
    shortlist,
)
from synthpopcan._regional_repair import regional_alternative, rental_distance


@pytest.fixture
def case():
    # Two alternatives each for two-person owners and renters.
    a = np.zeros((54, 4), dtype=int)
    a[[1, 7, 12]] = 1
    a[5, :2] = a[6, 2:] = 1
    a[[36, 50]] = 2
    current = np.array([1, 0, 1, 0])
    zero = np.zeros(4, dtype=int)
    site = Municipality(
        cells=a,
        targets=a @ current,
        baseline=current,
        adult_reference=current.copy(),
        weights=np.full(4, 0.5),
        adults=a[36:40],
        shelter=np.array([800.0, 800.0, 900.0, 900.0]),
        seven_owners=0,
        seven_renters=0,
        moments=np.zeros((4, 4)),
        degree=np.zeros((3, 4)),
        degree_targets=np.zeros(3),
        child_shares=np.eye(7)[:, [0] * 7].T,
        penalty=10 * current,
        two_person_tenure=(1, 1),
    )
    return site, Pool(zero.copy(), zero.copy(), zero.astype(bool), current.copy())


def test_both_tenures_improve_and_all_cells_hold(case):
    pytest.importorskip("scipy.optimize")
    site, pool = case
    counts, choice = fit(site, pool)
    np.testing.assert_array_equal(counts, [0, 1, 0, 1])
    np.testing.assert_array_equal(site.cells @ counts, site.targets)
    np.testing.assert_array_equal(site.baseline, [1, 0, 1, 0])
    assert choice.initial - choice.objective == pytest.approx(20)


@pytest.mark.parametrize(
    "block", [None, "other municipality", "veto", "score", "match"]
)
def test_offline_exchange_preserves_composition_and_falls_back_safely(case, block):
    pytest.importorskip("scipy.optimize")
    site, pool = case
    # Owners have two adults and a child. Their flag counts agree, but
    # the child's match with an adult depends on the linked roster.
    a = site.cells.copy()
    a[1, :2] = 0
    a[[2, 34, 51], :2] = 1
    start = np.array([2, 0, 1, 0])
    others = np.zeros_like(start)
    matched = np.ones(4, dtype=bool)
    penalty = np.zeros(4)
    if block == "other municipality":
        others[1] = 1
    elif block == "veto":
        pool.veto[1] = True
    elif block == "score":
        penalty[1] = 100
    elif block == "match":
        matched[1] = False
    site = replace(
        site,
        cells=a,
        targets=a @ start,
        baseline=start,
        adult_reference=start,
        weights=np.array([1.0, 1.0, 0.5, 0.5]),
        penalty=penalty,
    )
    result = replace_repeats(site, pool, start, others, matched)
    np.testing.assert_array_equal(result, start if block else [1, 1, 1, 0])
    np.testing.assert_array_equal(a @ result, site.targets)
    np.testing.assert_array_equal(start, [2, 0, 1, 0])
    np.testing.assert_array_equal(pool.protected, [1, 0, 1, 0])


def test_offline_exchange_checks_inputs_even_for_unique_placements(case):
    site, pool = case
    other = np.zeros(4, dtype=int)
    matched = np.ones(4, dtype=bool)
    with pytest.raises(ValueError, match="placement counts"):
        replace_repeats(site, pool, site.baseline, other - 1, matched)
    with pytest.raises(ValueError, match="child matches"):
        replace_repeats(site, pool, site.baseline, other, matched[1:])
    result = replace_repeats(site, pool, site.baseline, other, matched)
    np.testing.assert_array_equal(result, site.baseline)


@pytest.mark.parametrize("block", ["prior", "later", "veto", "unsupported"])
def test_positive_support_and_available_capacity_required(case, block):
    site, pool = case
    if block == "prior":
        pool.used[1] = 8
    elif block == "later":
        pool.reserved[1] = 8
    elif block == "veto":
        pool.veto[1] = True
    else:
        site.weights[:2] = [1.0, 0.0]
    copies = shortlist(site, pool, 4000)
    assert 1 not in copies.source
    np.testing.assert_array_equal(
        copies.decode(copies.encode(site.baseline), 4), site.baseline
    )


@pytest.mark.parametrize("change", ["reprice", "adult", "future"])
def test_price_and_composition_guards_override_soft_goals(case, change):
    pytest.importorskip("scipy.optimize")
    site, pool = case
    if change == "reprice":
        # Both alternative means exceed the $10 baseline allowance.
        site.shelter[1::2] += 15
    elif change == "adult":
        site = replace(site, adults=np.array([[0, 1, 0, 1]]))
    else:
        pool.reserved[1::2] = 8
    result, choice = fit(site, pool)
    np.testing.assert_array_equal(result, site.baseline)
    assert choice.stage == "baseline"


def test_shortlist_keeps_baseline_even_below_ranking_cutoff(case):
    site, pool = case
    copies = shortlist(site, pool, 1)
    assert {0, 2} <= set(copies.source)
    site.cells[17, 1] = 1
    with pytest.raises(ValueError, match="zero"):
        shortlist(site, pool, 4000)


def test_conflicting_controls_and_capacity_fail_before_solving(case, monkeypatch):
    pytest.importorskip("scipy.optimize")
    site, pool = case
    monkeypatch.setattr(
        "scipy.optimize.milp",
        lambda *_args, **_kwargs: pytest.fail("unexpected solver call"),
    )
    with pytest.raises(ValueError, match="54 targets"):
        fit(replace(site, targets=site.targets + 1), pool)
    pool.reserved[0] = 8
    with pytest.raises(ValueError, match="fallbacks"):
        fit(site, pool)


def test_shelter_validation_uses_unscaled_dollar_tolerance(case):
    site, _ = case
    site.shelter[1] = 820.0
    site.weights[:2] = [0.500025, 0.499975]
    # $820 exceeds the fractional mean + $10 by $0.0005.
    with pytest.raises(ArithmeticError, match="dollars"):
        check_allocation(site, np.array([0, 1, 1, 0]))


def test_seven_earlier_uses_cannot_overflow_shortlist_ranking(case):
    site, pool = case
    site.penalty[:] = 500
    site.penalty[1] = 0
    pool.used[1] = 7
    small = replace(pool, used=pool.used.astype(np.int8))
    assert 1 in shortlist(site, small, 1).source
    np.testing.assert_array_equal(
        shortlist(site, small, 1).source, shortlist(site, pool, 1).source
    )


@pytest.mark.parametrize("bad", [[1.0, 0.1, 1.0, 0.0], [1, -1, 1, 0], [1]])
def test_adult_reference_requires_one_whole_count_per_candidate(case, bad):
    site, pool = case
    with pytest.raises(ValueError, match="adult reference"):
        shortlist(replace(site, adult_reference=np.array(bad)), pool, 4000)


@pytest.mark.parametrize("blocked", [True, False])
def test_regional_offer_respects_the_rest_of_the_draw(case, blocked):
    pytest.importorskip("scipy.optimize")

    site, pool = case
    if blocked:
        pool.used[1::2] = 6
        pool.reserved[1::2] = 2
    counts, decision = regional_alternative(site, pool)
    assert (decision.stage == "baseline") == blocked
    np.testing.assert_array_equal(counts, site.baseline if blocked else [0, 1, 0, 1])
    np.testing.assert_array_equal(site.cells @ counts, site.targets)


def test_rental_distance_does_not_overflow_compact_archived_counts(case):
    site, _ = case
    site = replace(site, cells=np.tile(site.cells, 100))
    assert rental_distance(site, np.ones(400, dtype=np.int8)) == 398


def test_compact_counts_recount_full_totals_and_reject_wraparound(case):
    site, _ = case
    cells = np.tile(site.cells, 100).astype(np.int8)
    counts = np.tile(site.baseline, 100).astype(np.int8)
    site = replace(
        site,
        cells=cells,
        targets=100 * site.targets,
        weights=np.tile(site.weights, 100),
        shelter=np.tile(site.shelter, 100),
    )
    check_allocation(site, counts)
    with pytest.raises(ArithmeticError, match="controls"):
        check_allocation(replace(site, targets=cells @ counts), counts)


@pytest.mark.parametrize("counts", [[0.5] * 4, [2, -1, 0, 1], [9, 0, 0, 1]])
def test_whole_copy_check_rejects_invalid_placements(case, counts):
    site, _ = case
    with pytest.raises(ArithmeticError, match="whole copies"):
        check_allocation(site, np.array(counts))


@pytest.mark.parametrize("routine", [fit, regional_alternative])
def test_scipy_required_only_for_fitting(case, monkeypatch, routine):
    monkeypatch.setitem(sys.modules, "scipy.optimize", None)
    with pytest.raises(ValueError, match=r"synthpopcan\[performance\]"):
        routine(*case)


def test_archive_and_installed_fit_use_the_same_solver():
    from scripts import household_solver, municipal_fit, regional_repair
    from synthpopcan._household_solver import CopyModel

    assert household_solver.CopyModel is CopyModel
    assert municipal_fit.fit is fit
    assert regional_repair.regional_alternative is regional_alternative

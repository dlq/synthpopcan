"""Default behavior for one shared pool, from feasible starts to final counts."""

import json
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest

from synthpopcan import _household_solver, regional
from synthpopcan.regional import Municipality, RegionalInput, fit_region


@pytest.fixture
def draw():
    # One owner and one renter, each with two eligible candidates. The
    # second municipality can only use the first of each pair.
    cells = np.zeros((54, 4), dtype=np.int16)
    cells[[1, 7, 11, 14, 17, 22, 24, 32]] = 1
    cells[5, :2] = cells[6, 2:] = 1
    cells[[36, 40, 42, 47, 49, 50]] = 2
    start = np.array([1, 0, 1, 0], dtype=np.int8)
    site = Municipality(
        cells=cells,
        targets=cells @ start,
        baseline=start,
        adult_reference=start.copy(),
        weights=np.full(4, 0.5),
        adults=cells[36:40],
        shelter=np.array([800, 800, 900, 900]),
        seven_owners=0,
        seven_renters=0,
        moments=np.zeros((4, 4)),
        degree=np.zeros((3, 4)),
        degree_targets=np.zeros(3),
        child_shares=np.eye(7)[:, [0] * 7].T,
        penalty=10 * start,
        two_person_tenure=(3, 1),
    )
    first = RegionalInput(site=site, veto=np.zeros(4, dtype=bool), protected=start)
    other = replace(
        first, site=replace(site, weights=start.astype(float), two_person_tenure=(1, 1))
    )
    return {"West": first, "East": other}


def timeout_first_fit(monkeypatch):
    """Lose the first municipality's integer incumbents, then use real solves."""
    real = _household_solver.run_milp
    calls = 0

    def solve(*args, **kwargs):
        nonlocal calls
        if "integrality" not in kwargs:
            calls += 1
        elif calls == 1:
            return SimpleNamespace(status=1, x=None, fun=None)
        return real(*args, **kwargs)

    monkeypatch.setattr(_household_solver, "run_milp", solve)


def test_default_recovers_timeout_and_reprices_the_entire_draw(draw, monkeypatch):
    pytest.importorskip("scipy.optimize")
    timeout_first_fit(monkeypatch)
    result = fit_region(draw)
    assert list(result.counts) == ["West", "East"]
    np.testing.assert_array_equal(result.counts["West"], [0, 1, 0, 1])
    np.testing.assert_array_equal(result.counts["East"], [1, 0, 1, 0])
    for name, item in draw.items():
        np.testing.assert_array_equal(item.site.baseline, [1, 0, 1, 0])
        np.testing.assert_array_equal(
            item.site.cells @ result.counts[name], item.site.targets
        )
    report = json.loads(json.dumps(result.report, allow_nan=False))
    assert report["policy"] == "regional"
    assert report["initial_usage"]["cross_area_repeats"] == 2
    assert report["usage"] == {
        "cross_area_repeats": 0,
        "local_copies": 0,
        "peak": 1,
        "sum_squared_uses": 4,
    }
    assert report["repaired"] == report["retained"] == 1
    west, east = report["municipalities"].values()
    assert west["repaired"] and west["initial"]["outcome"] == "no incumbent"
    assert len(west["attempts"]) == 1
    assert len(east["attempts"]) == 2 and not east["repaired"]
    assert report["renter_error_pp"] == {
        "n": 2,
        "mean": 12.5,
        "median": 12.5,
        "p95": 23.75,
        "maximum": 25.0,
    }


def test_municipal_only_keeps_the_verified_result(draw, monkeypatch):
    pytest.importorskip("scipy.optimize")
    timeout_first_fit(monkeypatch)
    report = fit_region(draw, repair=False).report
    assert report["policy"] == "municipal"
    assert report["duplicate_removal"]["status"] == "municipal_only"
    assert report["initial_usage"] == report["usage"]
    assert report["retained"] == 2 and not report["repaired"]
    assert all(not m["attempts"] for m in report["municipalities"].values())


def _owner_draw(draw, later, *, income=0.0):
    """Only the middle seven-person owner is available as a replacement."""
    item = draw["West"]
    cells = item.site.cells.copy()
    cells[[1, 6]] = 0
    cells[[4, 5]] = 1
    cells[[36, 40, 42, 47, 49, 50]] = 7
    moments = np.zeros((4, 4))
    moments[0, 1] = income
    moments[2] = 1

    def area(baseline, weights):
        start = np.array(baseline)
        site = replace(
            item.site,
            cells=cells,
            targets=cells @ start,
            baseline=start,
            adult_reference=start,
            weights=np.array(weights, dtype=float),
            adults=cells[36:40],
            shelter=np.full(4, 800),
            moments=moments,
            seven_owners=int(start.sum()),
            penalty=np.zeros(4),
        )
        return replace(item, site=site, protected=start)

    inputs = {
        "West": area([2, 0, 0, 0], [1, 1, 0, 0]),
        "East": area(later, [0, 1, sum(later) - 1, 0]),
    }
    prepared, starts = regional._prepare(inputs)
    items = list(prepared.values())
    totals = regional._reprice(items, starts, starts, [0.0], 0)
    assert totals is not None
    return items, starts, totals


@pytest.mark.parametrize(
    ("later", "status"),
    [([0, 1, 0, 0], "no_improvement"), ([0, 0, 2, 0], "applied")],
)
def test_matched_pass_protects_later_uses_and_new_selections(draw, later, status):
    pytest.importorskip("scipy.optimize")
    items, starts, totals = _owner_draw(draw, later)
    result, report = regional._remove_repeats(
        items, starts, starts.copy(), totals, np.ones(4, dtype=bool), 25
    )
    assert report["status"] == status
    # If the middle candidate is free, West can use it and East cannot
    # subsequently claim it. Otherwise West must retain its duplicate.
    expected = [1, 1, 0, 0] if status == "applied" else [2, 0, 0, 0]
    np.testing.assert_array_equal(result, [expected, later])
    np.testing.assert_array_equal(starts[0], [2, 0, 0, 0])
    assert regional._usage(result)["cross_area_repeats"] == 0


def test_matched_pass_reverts_regional_gain_if_unchanged_neighbour_loses(draw):
    pytest.importorskip("scipy.optimize")
    # Changing West's income mix changes East's carry-forward cost, even
    # though East keeps the same ID. The aggregate benefit cannot excuse it.
    items, starts, totals = _owner_draw(draw, [0, 0, 2, 0], income=1.0)
    proposed = starts.copy()
    proposed[0] = [1, 1, 0, 0]
    revised = regional._reprice(items, starts, proposed, totals, 0)
    assert revised[-1] < totals[-1]
    assert np.diff(revised)[1] > np.diff(totals)[1]
    result, report = regional._remove_repeats(
        items, starts, starts.copy(), totals, np.ones(4, dtype=bool), 25
    )
    np.testing.assert_array_equal(result, starts)
    assert report["status"] == "rejected"
    assert report["removed"] == report["replacements"] == 0


def test_reuse_gain_alone_cannot_override_original_prefix_score(draw):
    pytest.importorskip("scipy.optimize")
    first = draw["West"]
    # A different pair costs more on an empty prefix. When the second site
    # already occupies the first pair, switching looks cheaper to the search.
    draw["West"] = replace(
        first, site=replace(first.site, penalty=np.array([0, 1, 0, 1]))
    )
    result = fit_region(draw)
    assert (
        result.report["municipalities"]["West"]["attempts"][0]["outcome"] == "selected"
    )
    assert result.report["retained"] == 2
    assert result.report["usage"] == result.report["initial_usage"]


@pytest.mark.parametrize("reject_last", [False, True])
def test_middle_repair_reuses_only_the_unchanged_prefix(draw, monkeypatch, reject_last):
    pytest.importorskip("scipy.optimize")
    items = [draw["East"], draw["West"], draw["East"]]
    starts = np.stack([item.site.baseline for item in items]).astype(np.int64)
    proposed = starts.copy()
    proposed[1] = [0, 1, 0, 1]
    totals = regional._reprice(items, starts, starts, [0.0], 0)
    expected = regional._reprice(items, starts, proposed, [0.0], 0)
    assert totals is not None and expected is not None
    # Reusing fewer candidates changes the last price even with the same row.
    assert expected[3] - expected[2] != totals[3] - totals[2]
    saved = totals.copy()
    price = regional._price
    calls = []

    def record(item, used, pending, row):
        calls.append(item)
        if reject_last and item is items[-1]:
            return None
        return price(item, used, pending, row)

    monkeypatch.setattr(regional, "_price", record)
    options = [[starts[0]], [starts[1], proposed[1]], [starts[2]]]
    result = regional._select(items, starts, options, totals)
    assert calls == items[1:]
    assert totals == saved
    if reject_last:
        assert result is None
    else:
        assert result is not None
        np.testing.assert_array_equal(result[0], proposed)
        assert result[1] == expected


def test_single_municipality_and_no_two_person_denominator(draw):
    pytest.importorskip("scipy.optimize")
    item = draw["West"]
    cells = item.site.cells.copy()
    cells[0], cells[1] = 1, 0
    cells[[36, 40, 42, 47, 49, 50]] = 1
    site = replace(
        item.site, cells=cells, targets=cells @ item.site.baseline, adults=cells[36:40]
    )
    report = fit_region({"West": replace(item, site=site)}).report
    assert report["renter_error_pp"]["n"] == 0
    assert report["renter_error_pp"]["mean"] is None
    assert report["municipalities"]["West"]["renter_error_pp"] is None


@pytest.mark.parametrize(
    ("field", "bad", "msg"),
    [
        ("weights", np.zeros(0), "nonempty"),
        ("degree", np.zeros((2, 4)), "degree"),
        ("child_shares", np.full((7, 7), 2), "shares"),
        ("penalty", np.full(4, -1), "nonnegative"),
        ("adults", np.empty((0, 4)), "adult composition"),
        ("adults", np.ones((4, 4)) * 1.25, "whole candidate"),
        ("two_person_tenure", (1, -1), "owner and renter"),
        ("seven_owners", 0.3, "owner and renter"),
        ("cells", np.zeros((54, 4)), "household size"),
        ("shelter", np.full(4, np.nan), "shelter"),
    ],
)
def test_invalid_input_rejected_before_search(draw, field, bad, msg):
    first = draw["West"]
    draw["West"] = replace(first, site=replace(first.site, **{field: bad}))
    with pytest.raises(ValueError, match=msg):
        fit_region(draw)


def test_reject_unaligned_and_overbooked_draws(draw):
    with pytest.raises(ValueError, match="at least one"):
        fit_region({})
    first = draw["West"]
    cells = first.site.cells[:, ::-1].copy()
    draw["East"] = replace(first, site=replace(first.site, cells=cells))
    with pytest.raises(ValueError, match="East.*align"):
        fit_region(draw)
    with pytest.raises(ValueError, match="reservations"):
        fit_region({str(i): first for i in range(9)})


def test_veto_conflict_names_the_affected_site(draw):
    pytest.importorskip("scipy.optimize")
    draw["West"].veto[0] = True
    with pytest.raises(ValueError, match="West.*fallbacks"):
        fit_region(draw)


def test_repricing_rejects_unsupported_or_infeasible_placements(draw):
    pytest.importorskip("scipy.optimize")
    zero = np.zeros(4, dtype=int)
    with pytest.raises(ArithmeticError, match="support"):
        regional._price(draw["East"], zero, zero, np.array([0, 1, 0, 1]))
    with pytest.raises(ArithmeticError, match="safeguard"):
        regional._price(draw["East"], zero, zero, zero)


def test_impossible_margin_or_protected_start_fails_before_fitting(draw):
    site = draw["West"].site
    site.cells[40, 1] = 0
    with pytest.raises(ValueError, match="West.*rows 40 to 41"):
        fit_region(draw)
    site.cells[40, 1] = 2
    site.targets[50] += 1
    with pytest.raises(ValueError, match="West.*54 targets"):
        fit_region(draw)


def test_top_coded_size_still_requires_at_most_seven_linked_people(draw):
    cells = draw["West"].site.cells
    cells[[1, 4], 0] = [0, 1]
    cells[[36, 37], 0] = 4
    with pytest.raises(ValueError, match="West.*seven people"):
        fit_region(draw, child_language_match=np.ones(4, dtype=bool))

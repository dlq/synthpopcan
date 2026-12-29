"""Whole-household integer selection for a prepared 2021 municipal candidate pool.

The input order defines the traversal. All candidates share a column index.
This step takes fractional weights and feasible whole starts, and returns
candidate multiplicities. It does not generate or edit household rosters.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from numbers import Integral
from typing import Literal, TypeAlias, TypedDict, TypeGuard

import numpy as np
from numpy.typing import NDArray

from ._household_solver import Choice, feasible
from ._municipal_fit import Municipality, Pool, build_model, check_allocation, fit
from ._regional_repair import (
    ranked_plans,
    regional_alternative,
    rental_distance,
    reservation_headroom,
)
from ._regional_repeats import match_labels, replace_repeats

__all__ = ["Municipality", "RegionalInput", "RegionalResult", "fit_region"]

# The preparation step widens whole placements before any regional totals.
_Counts: TypeAlias = NDArray[np.int64]


class _Usage(TypedDict):
    cross_area_repeats: int
    local_copies: int
    peak: int
    sum_squared_uses: int


class _DuplicateRemoval(TypedDict):
    status: Literal[
        "municipal_only",
        "already_unique",
        "missing_child_language_match",
        "no_improvement",
        "rejected",
        "applied",
    ]
    before_usage: _Usage
    removed: int
    replacements: int
    changed_municipalities: int


class _RentalErrors(TypedDict):
    n: int
    mean: float | None
    median: float | None
    p95: float | None
    maximum: float | None


class _Attempt(TypedDict):
    stage: str
    outcome: str
    solver_status: int


class _MunicipalReport(TypedDict):
    initial: _Attempt
    attempts: list[_Attempt]
    repaired: bool
    renter_error_pp: float | None


class RegionalReport(TypedDict):
    """Diagnostics shared by the Python result, CLI summary and saved JSON."""

    policy: Literal["regional", "municipal"]
    order: list[str]
    matched_control_cells: int
    initial_usage: _Usage
    duplicate_removal: _DuplicateRemoval
    usage: _Usage
    repaired: int
    retained: int
    renter_error_pp: _RentalErrors
    municipalities: dict[str, _MunicipalReport]


@dataclass(frozen=True, kw_only=True)
class RegionalInput:
    """One municipality, its excluded candidates and extra shortlist inclusions."""

    site: Municipality
    veto: NDArray[np.bool_]
    protected: np.ndarray


@dataclass(frozen=True)
class RegionalResult:
    """Whole counts for each municipality, plus JSON-compatible diagnostics."""

    counts: dict[str, _Counts]
    report: RegionalReport


def _is_array(value: object) -> TypeGuard[np.ndarray]:
    return isinstance(value, np.ndarray)


def _numeric(
    name: str, values: object, shape: tuple[int, ...], kinds: str = "iuf"
) -> None:
    if (
        not _is_array(values)
        or values.shape != shape
        or values.dtype.kind not in kinds
        or not np.isfinite(values).all()
    ):
        raise ValueError(f"Supply finite {name} values with shape {shape}.")


def _check_input(item: RegionalInput, n: int) -> None:
    site = item.site
    _numeric("veto", item.veto, (n,), "b")
    _numeric("protected", item.protected, (n,), "iu")
    _numeric("baseline", site.baseline, (n,), "iu")
    _numeric("adult_reference", site.adult_reference, (n,), "iu")
    _numeric("shelter", site.shelter, (n,))
    _numeric("penalty", site.penalty, (n,))
    _numeric("weights", site.weights, (n,))
    _numeric("moments", site.moments, (4, n))
    _numeric("degree", site.degree, (3, n))
    _numeric("degree_targets", site.degree_targets, (3,))
    _numeric("child_shares", site.child_shares, (7, 7))
    _numeric("targets", site.targets, (54,))
    _numeric("cells", site.cells, (54, n))
    if not _is_array(site.adults) or site.adults.ndim != 2 or not site.adults.size:
        raise ValueError("Supply adult composition rows for every candidate.")
    _numeric("adults", site.adults, (len(site.adults), n))
    if any((a < 0).any() for a in (site.adults, site.penalty, item.protected)):
        raise ValueError(
            "Adult counts, penalties and protected counts must be nonnegative."
        )
    if (site.child_shares < 0).any() or (site.child_shares > 1).any():
        raise ValueError("Supply child shares between zero and one.")
    _check_counts(site)


def _whole_count(value: object) -> bool:
    return (
        not isinstance(value, bool) and isinstance(value, Integral) and int(value) >= 0
    )


def _check_counts(site: Municipality) -> None:
    counts = (site.seven_owners, site.seven_renters, *site.two_person_tenure)
    if len(counts) != 4 or not all(map(_whole_count, counts)):
        raise ValueError(
            "Supply nonnegative whole owner and renter counts for both sizes."
        )
    for a in (site.cells, site.adults):
        if (
            (a < 0).any()
            or (a > 7).any()
            or (a.dtype.kind == "f" and not np.array_equal(a, np.floor(a)))
        ):
            raise ValueError("Supply whole candidate counts from zero through seven.")
    sizes = site.cells[34:40].sum(axis=0)
    if (sizes > 7).any():
        raise ValueError("Limit each linked household roster to seven people.")
    size_rows = np.arange(1, 6)[:, None] == np.minimum(sizes, 5)
    if (
        not np.array_equal(site.cells[:5], size_rows)
        or not (site.cells[5:7].sum(axis=0) == 1).all()
    ):
        raise ValueError("Check household size, tenure and linked age counts.")
    _check_margins(site.cells, sizes)


def _check_margins(cells: np.ndarray, sizes: np.ndarray) -> None:
    """Reconcile every indicator and every member count before solving."""
    for boundaries, required in (
        ((7, 10, 12, 17, 22, 24, 32, 34), 1),
        ((40, 42, 45, 48, 50, 54), sizes),
    ):
        for start, end in zip(boundaries[:-1], boundaries[1:], strict=True):
            if not (cells[start:end].sum(axis=0) == required).all():
                raise ValueError(
                    f"Check candidate counts in rows {start} to {end - 1} "
                    "against the household and person totals."
                )


def _valid_name(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _prepare(
    inputs: Mapping[str, RegionalInput],
) -> tuple[dict[str, RegionalInput], _Counts]:
    if not inputs or not all(map(_valid_name, inputs)):
        raise ValueError("Supply at least one municipality with a nonempty name.")
    shared = next(iter(inputs.values()))
    first = shared.site
    if not _is_array(first.weights) or not first.weights.size:
        raise ValueError("Supply a nonempty shared household candidate pool.")
    prepared: dict[str, RegionalInput] = {}
    cells = None
    for name, item in inputs.items():
        try:
            _check_input(item, first.weights.size)
        except ValueError as exc:
            raise ValueError(f"{name}: {exc}") from exc
        if not np.array_equal(item.site.cells, first.cells) or not np.array_equal(
            item.veto, shared.veto
        ):
            raise ValueError(
                f"{name}: align the shared candidate columns, vetoes and 54 rows."
            )
        if cells is None:
            cells = first.cells.astype(np.int16, copy=False)
        targets = cells @ item.site.baseline.astype(np.int64)
        if not np.array_equal(targets, item.site.targets):
            raise ValueError(f"{name}: the protected start must match all 54 targets.")
        prepared[name] = replace(
            item, site=replace(item.site, cells=cells, targets=targets)
        )
    starts = np.stack([item.site.baseline for item in inputs.values()])
    reservation_headroom(starts, starts)
    return prepared, starts.astype(np.int64, copy=False)


def _error(site: Municipality, counts: _Counts) -> float | None:
    total = int(site.targets[1])
    if total == 0:
        return None
    return (
        100
        * rental_distance(site, counts)
        / (total * sum(map(int, site.two_person_tenure)))
    )


def _usage(counts: _Counts) -> _Usage:
    used = counts.sum(axis=0, dtype=np.int64)
    occupied = int(np.count_nonzero(counts))
    return {
        "cross_area_repeats": occupied - int(np.count_nonzero(used)),
        "local_copies": int(used.sum()) - occupied,
        "peak": int(used.max()),
        "sum_squared_uses": int(used @ used),
    }


def _errors(values: list[float]) -> _RentalErrors:
    return {
        "n": len(values),
        "mean": float(np.mean(values)) if values else None,
        "median": float(np.median(values)) if values else None,
        "p95": float(np.percentile(values, 95)) if values else None,
        "maximum": max(values, default=None),
    }


def _trace(choice: Choice) -> _Attempt:
    last = choice.trials[-1]
    return {
        "stage": choice.stage,
        "outcome": last.outcome,
        "solver_status": last.status,
    }


def _initial(
    inputs: Mapping[str, RegionalInput], starts: _Counts, seconds: float
) -> tuple[_Counts, list[float], list[_MunicipalReport]]:
    current = np.empty_like(starts)
    pending = starts.sum(axis=0)
    used = np.zeros_like(pending)
    details: list[_MunicipalReport] = []
    totals = [0.0]
    for i, (name, item) in enumerate(inputs.items()):
        pending -= starts[i]
        pool = Pool(used, pending, item.veto, item.protected)
        try:
            counts, choice = fit(item.site, pool, seconds=seconds)
        except ValueError as exc:
            raise ValueError(f"{name}: {exc}") from exc
        current[i] = counts
        used += counts
        totals.append(totals[-1] + choice.objective)
        details.append(
            {
                "initial": _trace(choice),
                "attempts": [],
                "repaired": False,
                "renter_error_pp": None,
            }
        )
    return current, totals, details


def _price(
    item: RegionalInput, used: _Counts, pending: _Counts, row: _Counts
) -> float | None:
    """Reconstruct the exact model at the changed prefix, including later sites."""
    site = item.site
    pool = Pool(used, pending, item.veto, np.maximum(item.protected, row))
    copies, model = build_model(site, pool)
    take = copies.encode(row)
    if not np.array_equal(copies.decode(take, len(row)), row):
        raise ArithmeticError("Regional selection lost candidate support or capacity.")
    vector = model.reconstruct(take)
    if not feasible(vector, np.zeros_like(vector), model.upper, model.constraints):
        raise ArithmeticError("Regional selection violated a municipal safeguard.")
    check_allocation(site, row)
    cost = float(model.cost @ vector)
    if not np.array_equal(row, site.baseline):
        start = model.reconstruct(copies.encode(site.baseline))
        if cost >= float(model.cost @ start) - 1e-7:
            return None
    return cost


def _reprice(
    items: Sequence[RegionalInput],
    starts: _Counts,
    proposed: _Counts,
    totals: list[float],
    first: int,
) -> list[float] | None:
    """Reuse the verified prefix. Every later price depends on earlier picks."""
    revised = totals[: first + 1]
    pending = starts[first:].sum(axis=0)
    used = proposed[:first].sum(axis=0)
    for i in range(first, len(items)):
        pending -= starts[i]
        cost = _price(items[i], used, pending, proposed[i])
        if cost is None:
            return None
        revised.append(revised[-1] + cost)
        used += proposed[i]
    return revised


def _options(
    items: Sequence[RegionalInput],
    starts: _Counts,
    current: _Counts,
    active: Sequence[int],
    details: Sequence[_MunicipalReport],
    seconds: float,
) -> list[list[_Counts]]:
    total = current.sum(axis=0)
    space = reservation_headroom(current, starts)
    options: list[list[_Counts]] = [[row] for row in current]
    for i in active:
        item = items[i]
        # Charge every other actual placement. Only reserve exposure above
        # that total which occurs while later starts are still protected.
        pool = Pool(total - current[i], 8 - space[i] - total, item.veto, item.protected)
        row, decision = regional_alternative(item.site, pool, seconds=seconds)
        details[i]["attempts"].append(_trace(decision))
        if decision.stage != "baseline":
            options[i].append(row)
    return options


def _select(
    items: Sequence[RegionalInput],
    starts: _Counts,
    options: Sequence[Sequence[_Counts]],
    totals: list[float],
) -> tuple[_Counts, list[float], tuple[int, ...]] | None:
    errors = [
        [_error(item.site, row) or 0.0 for row in rows]
        for item, rows in zip(items, options, strict=True)
    ]
    for plan in ranked_plans(starts, options, errors):
        if not plan.changed:
            return None
        proposed = np.stack(
            [rows[j] for rows, j in zip(options, plan.choices, strict=True)]
        )
        first = next(i for i, pick in enumerate(plan.choices) if pick)
        revised = _reprice(items, starts, proposed, totals, first)
        if revised is not None and revised[-1] < totals[-1] - 1e-7:
            return proposed, revised, plan.choices
    raise ArithmeticError("Regional search failed to retain its incumbent.")


def _repair(
    items: Sequence[RegionalInput],
    starts: _Counts,
    current: _Counts,
    totals: list[float],
    details: Sequence[_MunicipalReport],
    seconds: float,
) -> tuple[_Counts, list[float]]:
    """Freeze accepted changes and retry only when neighbours changed."""
    outstanding: list[int] = [
        i for i, row in enumerate(details) if row["initial"]["stage"] == "baseline"
    ]
    revision = 0
    last_attempt = [-1] * len(items)
    while outstanding:
        # Limit enumeration to 256 portfolios at once. Include the *entire*
        # draw in every check, even when there are many retained starts.
        for offset in range(0, len(outstanding), 8):
            active = outstanding[offset : offset + 8]
            for i in active:
                last_attempt[i] = revision
            options = _options(items, starts, current, active, details, seconds)
            choice = _select(items, starts, options, totals)
            if choice is not None:
                revision += 1
                current, totals, picks = choice
                for i in active:
                    details[i]["repaired"] = bool(picks[i])
        outstanding = [
            i
            for i in outstanding
            if not details[i]["repaired"] and last_attempt[i] < revision
        ]
    return current, totals


def _propose_distinct(
    items: Sequence[RegionalInput],
    starts: _Counts,
    current: _Counts,
    matched: NDArray[np.bool_],
    seconds: float,
) -> _Counts:
    """Reserve future starts and avoid sharing any newly chosen household."""
    proposed = current.copy()
    pending = starts.sum(axis=0)
    later = current.sum(axis=0)
    used = np.zeros_like(pending)
    for i, item in enumerate(items):
        before = current[i]
        pending -= starts[i]
        later -= before
        if before.max() > 1:
            pool = Pool(used, pending, item.veto, item.protected)
            proposed[i] = replace_repeats(
                item.site, pool, before, used + later, matched, seconds=seconds
            )
        used += proposed[i]
    return proposed


def _removal_report(current: _Counts) -> _DuplicateRemoval:
    return {
        "status": "municipal_only",
        "before_usage": _usage(current),
        "removed": 0,
        "replacements": 0,
        "changed_municipalities": 0,
    }


def _remove_repeats(
    items: Sequence[RegionalInput],
    starts: _Counts,
    current: _Counts,
    totals: list[float],
    matched: NDArray[np.bool_] | None,
    seconds: float,
) -> tuple[_Counts, _DuplicateRemoval]:
    """Accept the complete set of exchanges only if no municipality loses."""
    report = _removal_report(current)
    before = report["before_usage"]
    if not before["local_copies"]:
        report["status"] = "already_unique"
        return current, report
    if matched is None:
        report["status"] = "missing_child_language_match"
        return current, report
    proposed = _propose_distinct(items, starts, current, matched, seconds)
    changed = np.flatnonzero((proposed != current).any(axis=1))
    if not changed.size:
        report["status"] = "no_improvement"
        return current, report
    # Later municipalities may have a different cost even for unchanged rows.
    # Check their actual prices, not just the aggregate objective.
    after = _usage(proposed)
    revised = _reprice(items, starts, proposed, totals, int(changed[0]))
    if (
        revised is None
        or revised[-1] >= totals[-1] - 1e-7
        or (np.diff(revised) > np.diff(totals) + 1e-7).any()
        or after["local_copies"] >= before["local_copies"]
        or after["cross_area_repeats"] > before["cross_area_repeats"]
        or after["peak"] > before["peak"]
        or after["sum_squared_uses"] > before["sum_squared_uses"]
    ):
        report["status"] = "rejected"
        return current, report
    report["status"] = "applied"
    report["removed"] = before["local_copies"] - after["local_copies"]
    report["replacements"] = int(np.maximum(proposed - current, 0).sum())
    report["changed_municipalities"] = int(changed.size)
    return proposed, report


def fit_region(
    inputs: Mapping[str, RegionalInput],
    *,
    repair: bool = True,
    seconds: float = 25,
    child_language_match: NDArray[np.bool_] | None = None,
) -> RegionalResult:
    """Fit a shared candidate pool in mapping order with regional repair by default.

    Supply the 54 adjusted counts and a verified feasible start for every
    municipality. The optional performance extra provides SciPy. The time
    limit applies to each integer call. A time limit can retain the original
    feasible households. Set repair=False to compare the municipal pass.

    For matched duplicate removal, supply one Boolean per shared candidate.
    True means every child under 15 shares a mother-tongue category with
    someone aged 15+ in the household, including True for childless households.
    """
    inputs, starts = _prepare(inputs)
    items = list(inputs.values())
    if child_language_match is not None:
        match_labels(items[0].site.cells, child_language_match)
    current, totals, details = _initial(inputs, starts, seconds)
    initial = _usage(current)
    if repair:
        if len(items) > 1:
            current, totals = _repair(items, starts, current, totals, details, seconds)
        current, removal = _remove_repeats(
            items, starts, current, totals, child_language_match, seconds
        )
    else:
        removal = _removal_report(current)
    reservation_headroom(current, starts)
    errors: list[float] = []
    for item, row, detail in zip(items, current, details, strict=True):
        error = _error(item.site, row)
        detail["renter_error_pp"] = error
        if error is not None:
            errors.append(error)
    retained = int(np.count_nonzero((current == starts).all(axis=1)))
    return RegionalResult(
        counts=dict(zip(inputs, current, strict=True)),
        report={
            "policy": "regional" if repair else "municipal",
            "order": list(inputs),
            "matched_control_cells": 54 * len(items),
            "initial_usage": initial,
            "duplicate_removal": removal,
            "usage": _usage(current),
            "repaired": sum(d["repaired"] for d in details),
            "retained": retained,
            "renter_error_pp": _errors(errors),
            "municipalities": dict(zip(inputs, details, strict=True)),
        },
    )

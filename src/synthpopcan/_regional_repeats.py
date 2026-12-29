"""Propose distinct placements in a verified municipal allocation."""

from dataclasses import replace
from math import prod
from time import monotonic
from typing import TypeGuard

import numpy as np
from numpy.typing import NDArray

from synthpopcan._household_solver import MAX_GAP, CopyModel, Trial, feasible, run_milp
from synthpopcan._municipal_fit import (
    Copies,
    Municipality,
    Pool,
    build_model,
    check_allocation,
)
from synthpopcan._regional_scipy import optimize, sparse

_GROUP_SHAPE = (8, 2, 8, 2, 2)


def _is_array(values: object) -> TypeGuard[np.ndarray]:
    return isinstance(values, np.ndarray)


def match_labels(cells: np.ndarray, matched: NDArray[np.bool_]) -> NDArray[np.intp]:
    """Group by size, tenure, child count, unanimity and child language match.

    A child matches when someone 15+ has the same pair of language flags.
    Childless households always match. Linked rosters are needed to distinguish
    the possible matches in a multilingual household with enough adults.
    """
    size = cells[34:40].sum(axis=0, dtype=np.int64)
    children = cells[34:36].sum(axis=0, dtype=np.int64)
    adults = size - children
    flags = cells[50:54]
    languages = np.count_nonzero(flags, axis=0)
    unanimous = languages == 1
    # For a mismatch, one entire language group must consist of children.
    possible_mismatch = ((flags > 0) & (flags <= children)).any(axis=0)
    if (
        not _is_array(matched)
        or matched.shape != size.shape
        or matched.dtype.kind != "b"
        or ((languages > adults) & matched).any()
        or (~possible_mismatch & ~matched).any()
    ):
        raise ValueError(
            "Check child matches against the linked language flags. Supply "
            "child_language_match as one Boolean per candidate, true when every "
            "child has the same pair of flags as someone 15+ in the household "
            "or when there are no children."
        )
    return np.ravel_multi_index(
        (size, cells[6].astype(np.intp), children, unanimous, matched), _GROUP_SHAPE
    )


def renter_housing(cells: np.ndarray) -> NDArray[np.int64]:
    """Two-person renters, detached units and counts in each bedroom band."""
    renters = (cells[1] == 1) & (cells[6] == 1)
    return np.vstack((renters, cells[[7, 12, 13, 14, 15, 16]] * renters)).astype(
        np.int64
    )


def preserves_matches(
    cells: np.ndarray, groups: NDArray[np.intp], before: np.ndarray, after: np.ndarray
) -> bool:
    """Recount exactly on changed candidates after decoding the binary copies."""
    changed = np.flatnonzero(before != after)
    delta = after[changed].astype(np.int64) - before[changed].astype(np.int64)
    totals = np.zeros(prod(_GROUP_SHAPE), dtype=np.int64)
    np.add.at(totals, groups[changed], delta)
    return not totals.any() and not (renter_housing(cells[:, changed]) @ delta).any()


def _distance(cells: np.ndarray, row: np.intp, ids: np.ndarray) -> NDArray[np.int64]:
    return np.abs(
        cells[:, ids].astype(np.int64) - cells[:, row, None].astype(np.int64)
    ).sum(axis=0)


def _expand_pool(
    site: Municipality,
    pool: Pool,
    before: np.ndarray,
    others: np.ndarray,
    groups: NDArray[np.intp],
    repeated: NDArray[np.intp],
) -> Pool:
    """Include up to 500 unused close matches for each repeated source."""
    include = np.maximum(pool.protected, before)
    unused = (site.weights > 0) & (before == 0) & (others == 0) & ~pool.veto
    # Subtract in dollars without wrapping unsigned archive fields.
    shelter = site.shelter.astype(float, copy=False)
    for row in repeated:
        ids = np.flatnonzero(unused & (groups == groups[row]))
        order = np.lexsort(
            (
                np.abs(shelter[ids] - shelter[row]),
                _distance(site.cells, row, ids),
            )
        )
        include[ids[order[:500]]] = 1
    return replace(pool, protected=include)


def _guard_model(
    cells: np.ndarray,
    groups: NDArray[np.intp],
    copies: Copies,
    model: CopyModel,
    start: np.ndarray,
    initial: float,
) -> tuple[CopyModel, NDArray[np.bool_]]:
    opt, sp = optimize(), sparse()
    ids, n = copies.source, model.copies
    labels, index = np.unique(groups[ids], return_inverse=True)
    counts = sp.csc_matrix(
        (np.ones(n), (index, np.arange(n))), shape=(len(labels), len(start))
    )
    totals = counts @ start
    rental = renter_housing(cells[:, ids])
    housing = sp.hstack([rental, sp.csc_matrix((len(rental), len(start) - n))])
    targets = housing @ start
    constraints = [
        *model.constraints,
        opt.LinearConstraint(counts, totals, totals),
        opt.LinearConstraint(housing, targets, targets),
        opt.LinearConstraint(model.cost, -np.inf, initial - 1e-4),
    ]
    return replace(model, constraints=constraints), totals[index] > 0


def _search(
    model: CopyModel,
    start: np.ndarray,
    initial: float,
    allowed: NDArray[np.bool_],
    nearest: NDArray[np.int64],
    cost: np.ndarray,
    seconds: float,
) -> np.ndarray | None:
    """Minimize disruptions within the first successful search window."""
    opt = optimize()
    n = model.copies
    nearest[~allowed] = np.iinfo(np.int64).max
    nearest[start[:n] > 0] = 0
    order = np.argsort(nearest, kind="stable")
    low = np.zeros_like(start)
    for width, limit in ((120, 3), (800, 10), (n, 25)):
        upper = model.upper.copy()
        upper[:n] = allowed
        upper[order[width + int(start[:n].sum()) :]] = 0
        bounds = opt.Bounds(low, upper)
        begin = monotonic()
        result = run_milp(
            cost,
            integrality=(np.arange(len(start)) < n).astype(int),
            bounds=bounds,
            constraints=model.constraints,
            options={"time_limit": min(seconds, limit), "mip_rel_gap": MAX_GAP},
        )
        trial = Trial(
            "distinct",
            result.status,
            int(upper[:n].sum()),
            monotonic() - begin,
            result.fun,
        )
        # Reconstruct and reprice under the same window, including the ban on
        # new shared candidates. The search objective only counts disruptions.
        _, realized = replace(model, upper=upper).check_proposal(
            trial, result.x, bounds, initial, None
        )
        if realized is not None:
            return realized[:n]
    return None


def replace_repeats(
    site: Municipality,
    pool: Pool,
    before: np.ndarray,
    others: np.ndarray,
    matched: NDArray[np.bool_],
    *,
    seconds: float = 25,
) -> NDArray[np.intp]:
    """Propose a strictly cheaper allocation with no local repeats.

    Keep the incumbent on search failure. The caller must reprice the complete
    region and verify reservations before accepting any changes.
    """
    check_allocation(site, before)
    if (
        others.shape != before.shape
        or others.dtype.kind not in "iu"
        or (others < 0).any()
    ):
        raise ValueError("Align the other municipalities' whole placement counts.")
    if not np.isfinite(seconds) or seconds <= 0:
        raise ValueError("Supply a positive finite time limit per solve.")
    groups = match_labels(site.cells, matched)
    repeated = np.flatnonzero(before > 1)
    if not repeated.size:
        return before
    expanded = _expand_pool(site, pool, before, others, groups, repeated)
    copies, model = build_model(site, expanded)
    ids, n = copies.source, model.copies
    start = model.reconstruct(copies.encode(before))
    if not np.array_equal(
        copies.decode(start[:n], before.size), before
    ) or not feasible(start, np.zeros_like(start), model.upper, model.constraints):
        raise ValueError("Supply a feasible allocation from this prepared pool.")

    initial = float(model.cost @ start)
    model, allowed = _guard_model(site.cells, groups, copies, model, start, initial)
    allowed &= (copies.rank == 0) & ((others[ids] == 0) | (before[ids] > 0))
    nearest = np.full(n, np.iinfo(np.int64).max)
    for row in repeated:
        nearest = np.minimum(nearest, _distance(site.cells, row, ids))
    cost = np.r_[(before[ids] == 0).astype(float), np.zeros(len(start) - n)]
    take = _search(model, start, initial, allowed, nearest, cost, seconds)
    if take is None:
        return before
    proposal = copies.decode(take, before.size)
    if (
        (proposal > 1).any()
        or ((others > 0) & (before == 0) & (proposal > 0)).any()
        or not preserves_matches(site.cells, groups, before, proposal)
    ):
        return before
    try:
        check_allocation(site, proposal)
    except ArithmeticError:
        # Recount in dollars, where solver tolerances on scaled rows can fail.
        return before
    return proposal

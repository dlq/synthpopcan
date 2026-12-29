"""Offline search for distinct placements in a verified municipal allocation."""

from dataclasses import replace

import numpy as np

from synthpopcan._household_solver import MAX_GAP, feasible, run_milp
from synthpopcan._municipal_fit import Municipality, Pool, build_model, check_allocation
from synthpopcan._regional_scipy import optimize, sparse


def _labels(a: np.ndarray, matched: np.ndarray) -> np.ndarray:
    """Group by size, tenure, child count and the two agreement measures."""
    size = a[34:40].sum(axis=0, dtype=np.int64)
    children = a[34:36].sum(axis=0, dtype=np.int64)
    unanimous = a[50:54].max(axis=0) == size
    if (
        matched.shape != size.shape
        or matched.dtype.kind != "b"
        or (unanimous & (children > 0) & ~matched).any()
    ):
        raise ValueError("Check child matches against the linked language flags.")
    return np.ravel_multi_index(
        (size, a[6], children, unanimous, matched), (8, 2, 8, 2, 2)
    )


def _distance(a: np.ndarray, row: np.intp, ids: np.ndarray) -> np.ndarray:
    return np.abs(a[:, ids].astype(np.int64) - a[:, row, None]).sum(axis=0)


def replace_repeats(
    site: Municipality,
    pool: Pool,
    before: np.ndarray,
    others: np.ndarray,
    matched: np.ndarray,
) -> np.ndarray:
    """Propose a strictly cheaper allocation with no local repeats.

    Use prepared integer cells, verified whole counts and actual placements
    in all other municipalities. Keep the incumbent on search failure.
    The caller must reprice the complete region and verify reservations
    before accepting any changes.
    """
    check_allocation(site, before)
    if (
        others.shape != before.shape
        or others.dtype.kind not in "iu"
        or (others < 0).any()
    ):
        raise ValueError("Align the other municipalities' whole placement counts.")
    groups = _labels(site.cells, matched)
    repeated = np.flatnonzero(before > 1)
    if not repeated.size:
        return before
    include = np.maximum(pool.protected, before)
    unused = (site.weights > 0) & (before == 0) & (others == 0) & ~pool.veto
    for row in repeated:
        ids = np.flatnonzero(unused & (groups == groups[row]))
        order = np.lexsort(
            (
                np.abs(site.shelter[ids] - site.shelter[row]),
                _distance(site.cells, row, ids),
            )
        )
        include[ids[order[:500]]] = 1
    copies, model = build_model(site, replace(pool, protected=include))
    ids, n = copies.source, model.copies
    start = model.reconstruct(copies.encode(before))
    low = np.zeros_like(start)
    if not np.array_equal(
        copies.decode(start[:n], before.size), before
    ) or not feasible(start, low, model.upper, model.constraints):
        raise ValueError("Supply a feasible allocation from this prepared pool.")

    opt = optimize()
    labels, index = np.unique(groups[ids], return_inverse=True)
    counts = sparse().csc_matrix(
        (np.ones(n), (index, np.arange(n))), shape=(len(labels), len(start))
    )
    totals = counts @ start
    initial = float(model.cost @ start)
    constraints = [
        *model.constraints,
        opt.LinearConstraint(counts, totals, totals),
        opt.LinearConstraint(model.cost, -np.inf, initial - 1e-4),
    ]
    allowed = (copies.rank == 0) & ((others[ids] == 0) | (before[ids] > 0))
    allowed &= totals[index] > 0
    nearest = np.full(n, np.iinfo(np.int64).max)
    for row in repeated:
        nearest = np.minimum(nearest, _distance(site.cells, row, ids))
    nearest[~allowed] = np.iinfo(np.int64).max
    nearest[start[:n] > 0] = 0
    order = np.argsort(nearest, kind="stable")
    # Minimize disruptions within the first successful search window.
    cost = np.r_[(before[ids] == 0).astype(float), np.zeros(len(start) - n)]
    for width, seconds in ((120, 3), (800, 10), (n, 25)):
        upper = model.upper.copy()
        upper[:n] = allowed
        upper[order[width + int(before.sum()) :]] = 0
        result = run_milp(
            cost,
            integrality=(np.arange(len(start)) < n).astype(int),
            bounds=opt.Bounds(low, upper),
            constraints=constraints,
            options={"time_limit": seconds, "mip_rel_gap": MAX_GAP},
        )
        if (
            result.status not in (0, 1)
            or result.x is None
            or result.fun is None
            or not np.isfinite(result.fun)
            or not np.isfinite(result.x).all()
        ):
            continue
        rounded = result.x.copy()
        rounded[:n] = np.rint(rounded[:n])
        if not feasible(rounded, low, upper, constraints):
            continue
        realized = model.reconstruct(rounded[:n])
        if (
            feasible(realized, low, upper, constraints)
            and max(model.cost @ rounded, model.cost @ realized) < initial - 1e-7
        ):
            proposal = copies.decode(realized[:n], before.size)
            check_allocation(site, proposal)
            return proposal
    return before

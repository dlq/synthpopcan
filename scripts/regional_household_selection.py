"""Offline checks for the 2021 municipal household experiments.

The hierarchical file represents seven or more residents with seven rows.
Keep the synthetic roster and the observed top-coded category distinct.
"""

from collections.abc import Sequence

import numpy as np

from synthpopcan._regional_constraints import (
    remaining_copies as remaining_copies,
)


def municipal_orders(
    municipalities: Sequence[str], *, seed: int
) -> dict[str, tuple[str, ...]]:
    """Vary processing order over a whole shared pool, including later cohorts.

    Use the same regional shuffle seed across population draws and methods.
    Keep a copy of each order so that downstream matching can replay it.
    """
    forward = tuple(municipalities)
    if not forward or len(set(forward)) != len(forward):
        raise ValueError("Supply a nonempty sequence of distinct municipalities.")
    indices = np.random.default_rng(seed).permutation(len(forward))
    return {
        "forward": forward,
        "reverse": forward[::-1],
        "shuffle": tuple(forward[i] for i in indices),
    }


def renter_size_references(
    five_plus: np.ndarray,
    extra_people: np.ndarray,
    seven_owners: np.ndarray,
    fractional_renters: np.ndarray,
    capacity: np.ndarray,
) -> np.ndarray:
    """Balance seven-person renters while keeping the fixed owner counts.

    Pass CSDs in geographic order for stable ties. Extra people are those
    left after counting all five-plus households as five. With only sizes
    5, 6 and 7, sixes plus twice sevens must equal that excess. Limit the
    renter reference by this identity and available renter support.

    These are search goals. Actual feasibility also depends on all other
    controls and on the households used in other areas.
    """
    counts = (five_plus, extra_people, seven_owners, capacity)
    expected = np.asarray(fractional_renters, dtype=float)
    if expected.ndim != 1 or any(
        x.shape != expected.shape or x.dtype.kind not in "iu" for x in counts
    ):
        raise ValueError(
            "Align integer size counts with one fractional count per area."
        )
    if (
        not np.isfinite(expected).all()
        or (expected < 0).any()
        or any((x < 0).any() for x in counts)
    ):
        raise ValueError("Supply finite, nonnegative size counts and renter weights.")
    large, excess, owners, available = (x.astype(np.int64) for x in counts)
    low = np.maximum(0, excess - large - owners)
    high = np.minimum(available, excess // 2 - owners)
    if (low > high).any():
        raise ValueError("Check five-plus totals, protected owners and renter support.")
    target = int(np.clip(np.floor(expected.sum() + 0.5), low.sum(), high.sum()))
    out = np.clip(np.floor(expected).astype(np.int64), low, high)
    # The smallest marginal squared error also handles binding local bounds.
    while (delta := target - int(out.sum())) != 0:
        step = 1 if delta > 0 else -1
        eligible = out < high if step > 0 else out > low
        cost = np.where(eligible, step * (out - expected), np.inf)
        out[int(cost.argmin())] += step
    return out


def include_seven_person_support(
    ranked: np.ndarray,
    selected: np.ndarray,
    sizes: np.ndarray,
    tenure: np.ndarray,
    *,
    owners: int,
    renters: int,
    quota: int,
) -> np.ndarray:
    """Cover both protected seven-person counts before fitting an initial start.

    Pass eligible IDs in score order after screening for support, vetoes,
    adults and remaining capacity. The five-plus margin alone can miss an
    entire required stratum. Add its leading candidates without displacing
    any current choices. The solver still enforces all individual copy limits.
    """
    if (
        sizes.ndim != 1
        or sizes.shape != tenure.shape
        or any(
            a.ndim != 1
            or a.dtype.kind not in "iu"
            or (a < 0).any()
            or (a >= sizes.size).any()
            for a in (ranked, selected)
        )
        or any(
            isinstance(v, bool) or not isinstance(v, (int, np.integer))
            for v in (owners, renters, quota)
        )
        or min(owners, renters) < 0
        or quota < 1
    ):
        raise ValueError(
            "Check candidate indices, seven-person counts and shortlist quota."
        )
    available = np.zeros(sizes.size, dtype=bool)
    available[ranked] = True
    if available.sum() != len(ranked) or not available[selected].all():
        raise ValueError(
            "Supply distinct eligible IDs covering every selected household."
        )
    keep = np.zeros_like(available)
    keep[selected] = True
    for code, goal in ((1, owners), (2, renters)):
        if not goal:
            continue
        group = (sizes == 7) & (tenure == code)
        if np.count_nonzero(group & keep) < goal:
            pool = ranked[group[ranked]]
            if not pool.size:
                label = "owner" if code == 1 else "renter"
                raise ValueError(
                    f"No eligible seven-person {label} household. Check candidate "
                    "support and remaining copy limits before fitting."
                )
            keep[pool[: max(goal, quota)]] = True
    return np.flatnonzero(keep)


def unused_alternatives(
    groups: np.ndarray,
    repeated: np.ndarray,
    available: np.ndarray,
    weights: np.ndarray,
    *,
    per_group: int,
) -> np.ndarray:
    """Include unused whole households matching the repeated control columns.

    Group identifiers describe full household and linked person counts for
    all active controls. Positive weight and identical counts are necessary
    for a direct substitute. Callers still check composition and cost bounds.
    """
    if (
        groups.ndim != 1
        or per_group < 1
        or any(x.shape != groups.shape for x in (repeated, available, weights))
        or groups.dtype.kind not in "iu"
        or repeated.dtype != bool
        or available.dtype != bool
        or (repeated & available).any()
        or not np.isfinite(weights).all()
        or (weights < 0).any()
    ):
        raise ValueError(
            "Check candidate groups, disjoint flags, weights and search width."
        )
    wanted = np.unique(groups[repeated])
    positions = np.flatnonzero(available & (weights > 0) & np.isin(groups, wanted))
    if not positions.size:
        return positions
    ordered = positions[np.lexsort((-weights[positions], groups[positions]))]
    keys = groups[ordered]
    rank = np.arange(len(keys)) - np.searchsorted(keys, keys)
    return ordered[rank < per_group]


def household_reuse(placements: np.ndarray) -> tuple[int, int]:
    """Count additional municipal uses and additional copies inside municipalities.

    Rows must cover distinct municipalities using the same ordered candidate
    draw. Never combine generation seeds or reconciliation alternatives.
    """
    if (
        placements.ndim != 2
        or placements.dtype.kind not in "iu"
        or (placements < 0).any()
    ):
        raise ValueError("Use a nonnegative integer municipality by candidate matrix.")
    appearances = int(np.count_nonzero(placements))
    distinct = int(np.count_nonzero(placements.any(axis=0)))
    return appearances - distinct, sum(map(int, placements[placements > 1] - 1))

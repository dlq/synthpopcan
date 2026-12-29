"""Offline preferences for linked households in the regional fitting study."""

import numpy as np


def first_or_protected(
    source: np.ndarray, rank: np.ndarray, baseline: np.ndarray
) -> np.ndarray:
    """Keep one option per ID plus every copy needed by the verified start."""
    if (
        source.ndim != 1
        or source.shape != rank.shape
        or baseline.ndim != 1
        or any(
            a.dtype.kind not in "iu" or (a < 0).any() for a in (source, rank, baseline)
        )
        or (source >= baseline.size).any()
    ):
        raise ValueError("Align candidate indices, copy ranks and protected counts.")
    return (rank == 0) | (rank < baseline[source])


def agreement_rows(
    language: np.ndarray,
    renter: np.ndarray,
    children: np.ndarray,
    matched: np.ndarray,
    training: np.ndarray,
) -> np.ndarray:
    """Return signed deviations for agreement by exact size and tenure.

    Columns are candidate copies. Language rows count the four pairs of
    mother-tongue flags. Matched means every child shares flags with
    someone aged 15+ in that home. Training counts by size and tenure
    are homes, unanimous homes, homes with children, and matched homes
    with children. Only use strata with ten or more eligible homes.
    """
    n = renter.size
    if (
        language.shape != (4, n)
        or renter.shape != (n,)
        or children.shape != (n,)
        or matched.shape != (n,)
        or matched.dtype.kind != "b"
        or training.shape != (7, 2, 4)
        or any(
            a.dtype.kind not in "iu" or (a < 0).any()
            for a in (language, renter, children, training)
        )
        or (renter > 1).any()
    ):
        raise ValueError("Check language counts, tenure, children and training counts.")
    sizes = language.sum(axis=0)
    if (sizes > 7).any() or (children >= sizes).any():
        raise ValueError("Check household sizes and the presence of a member aged 15+.")
    homes, same, families, matches = training.T
    if (
        (same > homes)
        | (families > homes)
        | (matches > families)
        | (families - matches > homes - same)
    ).any():
        raise ValueError(
            "Check the agreement numerators and eligible household totals."
        )
    unanimous = language.max(axis=0) == sizes
    if (unanimous & (children > 0) & ~matched).any():
        raise ValueError("Children in unanimous households must match an adult.")
    rows = []
    for size in range(2, 8):
        for tenure in range(2):
            mask = (sizes == size) & (renter == tenure)
            total, common, with_kids, linked = training[size - 1, tenure]
            if total >= 10 and mask.any():
                rows.append(mask * (unanimous - common / total))
            # With two members a child-adult match is already unanimity.
            eligible = mask & (children > 0)
            if size > 2 and with_kids >= 10 and eligible.any():
                rows.append(eligible * (matched - linked / with_kids))
    return np.vstack(rows) if rows else np.empty((0, n))

"""Under-15 allocation diagnostics for whole-household exchanges in the 2021 pilot."""

from dataclasses import dataclass

import numpy as np


def _check_template(template: np.ndarray) -> None:
    if (
        template.shape != (7, 7)
        or not np.isfinite(template).all()
        or (template < 0).any()
        or np.triu(template, 1).any()
        or not np.allclose(template.sum(axis=1), 1)
    ):
        raise ValueError("Supply one child-count distribution for each size.")


def fractional_child_shares(
    size: np.ndarray,
    children: np.ndarray,
    weights: np.ndarray,
    template: np.ndarray,
) -> np.ndarray:
    """Estimate local under-15 preferences by size from the fractional fit.

    Use the training row only for sizes with no positive weight. The
    resulting proportions are soft preferences for integer selection.
    Never substitute them for the observed municipal age counts.
    """
    _check_template(template)
    if (
        size.ndim != 1
        or size.shape != children.shape
        or size.shape != weights.shape
        or size.dtype.kind not in "iu"
        or children.dtype.kind not in "iu"
        or ((size < 1) | (size > 7)).any()
        or ((children < 0) | (children >= size)).any()
        or not np.isfinite(weights).all()
        or (weights < 0).any()
        or not (weights > 0).any()
    ):
        raise ValueError(
            "Check household sizes, under-15 counts and fractional weights."
        )
    keys = np.ravel_multi_index((size - 1, children), (7, 7))
    counts = np.bincount(keys, weights=weights, minlength=49).reshape(7, 7)
    mass = counts.sum(axis=1, keepdims=True)
    return np.divide(counts, mass, out=template.astype(float), where=mass > 0)


@dataclass(frozen=True)
class ChildAllocation:
    """Counts indexed by tenure, household size minus one and number under 15."""

    actual: np.ndarray
    fractional: np.ndarray
    conditional: np.ndarray

    def movement_bounds(self) -> tuple[np.ndarray, np.ndarray]:
        """Allow moves towards both local references, stopping at nearest integers.

        A placement may change the number of children in an owner or renter
        size group only in a direction supported by both the original fractional
        totals and the conditional distribution at the selected size counts.
        Keep exact half-child ties at the current count. Columns are size 1–7.
        """
        children = np.arange(7)
        actual = self.actual @ children
        raw = self.fractional @ children
        fixed = self.conditional @ children
        low = np.minimum(0, np.floor(np.maximum(raw, fixed) - actual + 0.5))
        high = np.maximum(0, np.ceil(np.minimum(raw, fixed) - actual - 0.5))
        return low.astype(int), high.astype(int)

    def template_residual(self, template: np.ndarray) -> np.ndarray:
        """Return the original pooled composition residuals for each size."""
        _check_template(template)
        pooled = self.actual.sum(axis=0)
        return pooled - template * pooled.sum(axis=1, keepdims=True)


def child_allocation(
    size: np.ndarray,
    tenure: np.ndarray,
    children: np.ndarray,
    weights: np.ndarray,
    selected: np.ndarray,
) -> ChildAllocation:
    """Compare local fractional weights and realized whole households.

    Condition on the selected number of dwellings within each size and
    tenure to separate changes in their mix from changes in child counts
    within them. These are diagnostics, never additional Census controls.
    """
    if (
        size.ndim != 1
        or not size.size
        or any(x.shape != size.shape for x in (tenure, children, weights, selected))
        or any(x.dtype.kind not in "iu" for x in (size, tenure, children, selected))
        or ((size < 1) | (size > 7)).any()
        or ((tenure != 1) & (tenure != 2)).any()
        or ((children < 0) | (children >= size)).any()
    ):
        raise ValueError("Check linked size, tenure and under-15 counts.")
    if (
        not np.isfinite(weights).all()
        or (weights < 0).any()
        or (selected < 0).any()
        or ((selected > 0) & (weights == 0)).any()
    ):
        raise ValueError(
            "Check nonnegative selections and positive fractional support."
        )
    keys = np.ravel_multi_index((tenure - 1, size - 1, children), (2, 7, 7))
    actual = np.bincount(keys, weights=selected, minlength=98).reshape(2, 7, 7)
    fractional = np.bincount(keys, weights=weights, minlength=98).reshape(2, 7, 7)
    totals = fractional.sum(axis=2, keepdims=True)
    proportions = np.divide(
        fractional, totals, out=np.zeros_like(fractional), where=totals > 0
    )
    return ChildAllocation(
        actual, fractional, proportions * actual.sum(axis=2, keepdims=True)
    )


def complementary_pairs(
    differences: np.ndarray,
    *,
    limit: int,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray]:
    """Match whole-household replacements with exactly opposite control changes.

    Each row is an eligible replacement's signed integer change, beginning
    with its under-15 count. Include all controlled person cells, protected
    composition counts and monetary reporting counts. The caller has already
    matched housing controls, size and tenure within each replacement.
    Screen IDs, weights, local limits and aggregate reuse after pairing.

    Return indices into the difference matrix. Bound the product of choices
    per distinct change without materializing all combinations.
    """
    if (
        differences.ndim != 2
        or differences.shape[1] == 0
        or differences.dtype.kind != "i"
        or (differences < -7).any()
        or (differences > 7).any()
        or limit < 1
    ):
        raise ValueError("Supply signed household count changes and a positive limit.")
    up = np.flatnonzero(differences[:, 0] > 0)
    down = np.flatnonzero(differences[:, 0] < 0)
    if not len(up) or not len(down):
        return up[:0], down[:0]
    # Signed bytes are sufficient for the one-to-seven-person candidate pool.
    # Group full row keys to avoid relying on a probabilistic fingerprint.
    aligned = np.ascontiguousarray(
        np.vstack((differences[up], -differences[down])), dtype=np.int8
    )
    keys = aligned.view(f"V{aligned.shape[1]}").ravel()
    left_keys, right_keys = keys[: len(up)], keys[len(up) :]
    left = np.argsort(left_keys, kind="stable")
    right = np.argsort(right_keys, kind="stable")
    common = np.intersect1d(left_keys, right_keys)

    def ranges(values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        starts = np.searchsorted(values, common)
        return starts, np.searchsorted(values, common, side="right") - starts

    start_up, n_up = ranges(left_keys[left])
    start_down, n_down = ranges(right_keys[right])
    pairs = n_up * n_down
    counts = np.minimum(pairs, limit)
    group = np.repeat(np.arange(len(common)), counts)
    position = np.arange(len(group)) - np.repeat(np.cumsum(counts) - counts, counts)
    for i in np.flatnonzero(pairs > limit):
        first = np.searchsorted(group, i)
        position[first : first + limit] = rng.choice(pairs[i], limit, replace=False)
    return (
        up[left[start_up[group] + position // n_down[group]]],
        down[right[start_down[group] + position % n_down[group]]],
    )


def training_screen(
    residual: np.ndarray, supported: np.ndarray, removed: np.ndarray, added: np.ndarray
) -> np.ndarray:
    """Check proposed single replacements against regional training households.

    Residual is the current minus training-expected number of households
    by tenure, size and child count. Supported is a mask for strata with
    at least ten training households. The two index arrays address flattened
    residual cells. Call on each leg of a pair in *distinct* strata. Retain
    existing safeguards in every stratum, including those without a reference.
    """
    if (
        residual.shape != (2, 7, 7)
        or not np.isfinite(residual).all()
        or supported.shape != (2, 7)
        or supported.dtype.kind != "b"
        or removed.ndim != 1
        or added.shape != removed.shape
        or any(
            a.dtype.kind not in "iu" or (a < 0).any() or (a >= residual.size).any()
            for a in (removed, added)
        )
    ):
        raise ValueError("Check the regional reference, coverage and cell indices.")
    group = removed // 7
    if (group != added // 7).any() or (removed == added).any():
        raise ValueError("Change the child count within the same size and tenure.")
    active = supported.ravel()[group]
    before = residual.ravel()[removed]
    after = residual.ravel()[added]
    change = abs(before - 1) + abs(after + 1) - abs(before) - abs(after)
    children = (residual @ np.arange(7)).ravel()[group]
    total = children + added.astype(int) - removed.astype(int)
    return ~active | ((change <= 1e-7) & (abs(total) <= abs(children) + 1e-7))

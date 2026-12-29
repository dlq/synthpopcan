"""Offline regional generation and bounded cost diagnostics for 2021 Québec."""

import numpy as np
import pandas as pd

from synthpopcan._regional_constraints import (
    bounded_tenure_constraint as bounded_tenure_constraint,
)
from synthpopcan._regional_constraints import tenure_cost_bounds as tenure_cost_bounds

_INCOME_FIELDS = ["TOTINC", "EMPIN"]


def peer_means(
    peers: pd.DataFrame, csd: str, households: int, *, local: bool
) -> dict[str, float]:
    """Average other CSDs by size, shrinking same-division means toward size peers."""
    metrics = ["income", "owners", "value", "renters"]
    if (
        len(csd) != 7
        or not csd.startswith("24")
        or not csd.isdigit()
        or households <= 0
        or not peers.csd.str.fullmatch(r"24[0-9]{5}").all()
        or peers.csd.isna().any()
        or peers.csd.duplicated().any()
        or peers.csd.eq(csd).any()
    ):
        raise ValueError(
            "Supply distinct Québec peer codes excluding the evaluation CSD."
        )
    edges = [250, 500, 1000, 2500]
    size = np.digitize(peers.hh, edges) == np.digitize(households, edges)
    reference = peers.loc[size, metrics].mean()
    if local:
        nearby = peers.loc[peers.csd.str.startswith(csd[:4]), metrics]
        reference = (nearby.sum() + 5 * reference) / (nearby.count() + 5)
    if not np.isfinite(reference.to_numpy()).all() or (reference <= 0).any():
        raise ValueError("Missing or invalid economic benchmarks for size peers.")
    return reference.to_dict()


def _tilt(donors: pd.DataFrame, goals: dict[str, float]) -> np.ndarray:
    """Regularize a first-order moment adjustment and limit donor influence."""
    values = donors[list(goals)].to_numpy(dtype=float)
    center = values.mean(axis=0)
    scale = values.std(axis=0)
    scale[scale == 0] = 1
    z = (values - center) / scale
    delta = (np.array(list(goals.values())) - center) / scale
    coefficient = np.linalg.solve(z.T @ z / len(z) + 0.25 * np.eye(len(goals)), delta)
    return np.exp(np.clip(z @ coefficient, -1.5, 1.5))


def _draw_bundles(
    synthetic: pd.DataFrame,
    donors: pd.DataFrame,
    fields: list[str],
    levels: list[list[str]],
    rng: np.random.Generator,
    minimum: int,
) -> tuple[pd.DataFrame, int]:
    """Match within cells, retaining the synthetic rank on the first field."""
    result = synthetic.loc[:, fields].copy()
    pending = synthetic
    for keys in levels:
        if pending.empty:
            break
        source = donors.groupby(keys, sort=False).indices
        matched = []
        for key, positions in pending.groupby(keys, sort=False).indices.items():
            pool = source.get(key)
            if pool is None or len(pool) < minimum:
                continue
            rows = pending.iloc[positions]
            # Randomize ties. Sample a stratified quantile in each rank interval.
            order = np.lexsort((rng.random(len(rows)), rows[fields[0]].to_numpy()))
            index = rows.index[order]
            values = donors.iloc[pool][fields].to_numpy()
            ranks = np.lexsort((rng.random(len(pool)), values[:, 0]))
            quantiles = (np.arange(len(rows)) + rng.random(len(rows))) / len(rows)
            if "_mass" in donors:
                cumulative = np.cumsum(donors["_mass"].to_numpy()[pool][ranks])
                picks = np.searchsorted(cumulative / cumulative[-1], quantiles)
            else:
                picks = (quantiles * len(pool)).astype(int)
            result.loc[index, fields] = values[ranks[picks]]
            matched.extend(index)
        pending = pending.drop(index=matched)
    return result, len(pending)


def _condition_housing(
    h: pd.DataFrame,
    raw: pd.DataFrame,
    region: int | None,
    peers: dict[str, float] | None,
    rng: np.random.Generator,
    minimum: int,
) -> int:
    """Keep zero-cost homes separate even when dropping bedrooms or dwelling type."""
    dwellings = raw.drop_duplicates("HH_ID").copy()
    for table in (dwellings, h):
        table["_beds"] = table["BEDRM"].clip(upper=4)
        table["_zero_cost"] = table["SHELCO"].eq(0)
    base = ["TENUR", "PRESMORTG", "CONDO", "SUBSIDY", "_zero_cost"]
    fields = ["SHELCO", "VALUE", "FCOND"]

    def available(frame: pd.DataFrame):
        return frame["TENUR"].eq(2) | frame["VALUE"].between(1, 88888887)

    use = available(h)
    if peers is not None:
        if (
            region != 999
            or set(peers) != {"income", "owners", "renters", "value"}
            or not all(np.isfinite(v) and v > 0 for v in peers.values())
        ):
            raise ValueError("Check peer benchmarks for Québec outside Montréal.")
        for tenure, goals in [
            (1, {"SHELCO": peers["owners"], "VALUE": peers["value"]}),
            (2, {"SHELCO": peers["renters"]}),
        ]:
            mask = available(dwellings) & dwellings.TENUR.eq(tenure)
            if mask.any():
                dwellings.loc[mask, "_mass"] = _tilt(dwellings.loc[mask], goals)
    bundles, unmatched = _draw_bundles(
        h.loc[use],
        dwellings.loc[available(dwellings)],
        fields,
        [[*base, "DTYPE", "_beds"], [*base, "DTYPE"], base],
        rng,
        minimum,
    )
    h.loc[use, fields] = bundles
    return unmatched


def _condition_income(
    p: pd.DataFrame,
    raw: pd.DataFrame,
    peers: dict[str, float] | None,
    rng: np.random.Generator,
    minimum: int,
) -> int:
    """Draw total and employment income together for eligible residents."""
    for table in (raw, p):
        table["_age"] = np.digitize(table["AGEGRP"], [5, 7, 9, 11])
        table["_degree"] = table["HDGREE"].isin([7, 8])
        table["_work"] = table["LFACT"].isin([1, 2])
        table["_earnings"] = np.where(
            table["EMPIN"].abs() < 88888888, 0, table["EMPIN"]
        )

    def recipient(frame: pd.DataFrame):
        return frame["AGEGRP"].between(3, 13) & ~frame["TOTINC"].abs().isin(
            [0, 88888888, 99999999]
        )

    use = recipient(p)
    valid = recipient(raw) & raw["HDGREE"].between(1, 8) & raw["LFACT"].between(1, 14)
    base = ["TENUR", "_earnings", "GENDER", "_age"]
    if peers is not None and valid.any():
        raw.loc[valid, "_mass"] = _tilt(raw.loc[valid], {"TOTINC": peers["income"]})
    income, missing = _draw_bundles(
        p.loc[use],
        raw.loc[valid],
        _INCOME_FIELDS,
        [[*base, "_degree", "_work"], [*base, "_degree"], base],
        rng,
        minimum,
    )
    p.loc[use, _INCOME_FIELDS] = income
    return missing


def condition_quebec_generation(
    households: pd.DataFrame,
    persons: pd.DataFrame,
    source: pd.DataFrame,
    *,
    region: int | None,
    rng: np.random.Generator,
    minimum: int = 10,
    peers: dict[str, float] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, int]]:
    """Generate economic fields on linked numeric CART draws before selection.

    Use 462 for Montréal, 999 for the rest of Québec or None for pooled.
    Source contains one row per PUMF person, including household fields.
    Retain the original bundle if regional support is insufficient.
    """
    if region not in (462, 999, None) or minimum < 1:
        raise ValueError("Check the Québec region and minimum donor count.")
    hid = "synthetic_household_id"
    h = households.reset_index(drop=True).copy()
    p = persons.reset_index(drop=True).copy()
    ids = pd.Index(h[hid])
    if not ids.is_unique or h.empty or h[hid].isna().to_numpy().any():
        raise ValueError("Supply unique synthetic household IDs.")
    ix = ids.get_indexer(p[hid].to_numpy())
    if (
        (ix < 0).any()
        or not np.array_equal(np.bincount(ix, minlength=len(h)), h["household_size"])
        or not np.array_equal(h["TENUR"].to_numpy()[ix], p["TENUR"])
        or not h["PR"].eq(24).to_numpy().all()
        or not p["PR"].eq(24).to_numpy().all()
    ):
        raise ValueError("Check Québec household membership, size and tenure.")
    raw = source.loc[source["PR"].eq(24) & source["CMA"].isin([462, 999])].copy()
    if region is not None:
        raw = raw.loc[raw["CMA"].eq(region)].copy()
    if raw.empty:
        raise ValueError("No donors for the requested Québec region.")
    unmatched = _condition_housing(h, raw, region, peers, rng, minimum)
    missing = _condition_income(p, raw, peers, rng, minimum)
    # A changed income can collapse two otherwise distinct adult profiles.
    # Restore the whole affected household's income pairs together.
    adult = p["AGEGRP"].between(3, 13)
    profile = [hid, *persons.loc[:, "AGEGRP":"TOTINC"].columns]
    repeated = p.loc[adult].duplicated(profile, keep=False)
    restore = p[hid].isin(p.loc[adult, hid][repeated])
    p.loc[restore, _INCOME_FIELDS] = persons.reset_index(drop=True).loc[
        restore, _INCOME_FIELDS
    ]
    if p.loc[adult].duplicated(profile).any():
        raise ValueError("Check repeated adult profiles before regional generation.")
    return (
        h.loc[:, households.columns],
        p.loc[:, persons.columns],
        {
            "housing_fallback": unmatched,
            "income_fallback": missing,
            "restored_households": int(p.loc[restore, hid].nunique()),
        },
    )

"""Optional offline adjustment of 2021 municipal shelter benchmarks."""

import re

import numpy as np
import pandas as pd

# Shares of households or dwellings in the corresponding Profile margin.
SHARES = (
    "one_person",
    "owner_share",
    "detached",
    "condominium",
    "four_plus_bedrooms",
    "eight_plus_rooms",
    "built_before_1961",
    "built_after_2000",
    "major_repairs",
)
_COSTS = ("owners", "renters")


def _validate(frame: pd.DataFrame, *, training: bool) -> None:
    columns = {"csd", "hh", *SHARES}
    if training:
        columns.update(_COSTS)
    if frame.empty or not frame.columns.is_unique or set(frame) != columns:
        raise ValueError(
            "Supply csd, hh and the nine housing shares. Include the owners and renters columns only for peers."
        )
    if frame.csd.duplicated().any() or not all(
        isinstance(g, str) and re.fullmatch(r"[0-9]{7}", g) for g in frame.csd
    ):
        raise ValueError("Supply distinct seven-digit CSD strings.")
    if any(frame[k].dtype.kind not in "iuf" for k in columns - {"csd"}):
        raise ValueError("Use numeric counts, housing shares and peer costs.")
    hh = frame.hh.to_numpy(dtype=float, na_value=np.nan)
    shares = frame[list(SHARES)].to_numpy(dtype=float, na_value=np.nan)
    if not (np.isfinite(hh) & (hh > 0) & (hh == np.floor(hh))).all():
        raise ValueError("Supply positive whole household counts.")
    if not ((shares >= 0) & (shares <= 1)).all():
        raise ValueError("Supply complete housing shares between zero and one.")


def _predict(peers: pd.DataFrame, sites: pd.DataFrame, cost: str) -> np.ndarray:
    known = peers.dropna(subset=[cost])
    n = len(known)
    if n < 10:
        raise ValueError(f"Supply at least ten reporting CSD peers for {cost}.")
    amounts = known[cost].to_numpy(dtype=float)
    if not (np.isfinite(amounts) & (amounts > 0)).all():
        raise ValueError(
            f"Supply finite positive costs for {cost} or mark unavailable values missing."
        )

    # Apply identical reference weights to costs and predictors, excluding
    # each training CSD from its own size and division reference.
    rows = pd.concat([known, sites], ignore_index=True)
    sizes = np.digitize(rows.hh.to_numpy(dtype=float), [250, 500, 1000, 2500])
    divisions = rows.csd.str[:4].to_numpy()
    same_size = sizes[:, None] == sizes[:n]
    nearby = divisions[:, None] == divisions[:n]
    np.fill_diagonal(same_size, False)
    np.fill_diagonal(nearby, False)
    counts = same_size.sum(axis=1, keepdims=True)
    if (counts == 0).any():
        raise ValueError(
            f"Supply another peer reporting costs for {cost} in each household count band."
        )
    weights = 5 * same_size / counts + nearby
    weights /= weights.sum(axis=1, keepdims=True)
    reference = weights @ amounts
    values = rows[["hh", *SHARES]].to_numpy(dtype=float, copy=True)
    values[:, 0] = np.log(values[:, 0])
    delta = values - weights @ values[:n]
    scale = delta[:n].std(axis=0)
    delta[:, scale < 1e-12] = 0
    delta /= np.where(scale < 1e-12, 1, scale)
    x = delta[:n]
    # Shrink the peer residual adjustment, never extrapolate beyond observed costs.
    coef = np.linalg.solve(
        x.T @ x / n + 0.25 * np.eye(x.shape[1]), x.T @ (amounts - reference[:n]) / n
    )
    return (reference[n:] + delta[n:] @ coef).clip(amounts.min(), amounts.max())


def shelter_benchmarks(
    peers: pd.DataFrame, sites: pd.DataFrame, *, hold_out_divisions: bool
) -> pd.DataFrame:
    """Predict owner and tenant means from one province's non-evaluation peers.

    Supply screened peers excluding the entire evaluation cohort. Keep
    unpublished costs missing. Sites carry broad housing predictors only.
    For division validation, omit all sites' census divisions from peers.
    The results guide new draws only. Rebuild protected starts before fitting.
    """
    if not isinstance(hold_out_divisions, bool):
        raise ValueError("Set hold_out_divisions to True or False.")
    _validate(peers, training=True)
    _validate(sites, training=False)
    if pd.concat([peers.csd, sites.csd]).str[:2].nunique() != 1:
        raise ValueError("Use peers and sites from the same province.")
    if sites.csd.isin(peers.csd).any():
        raise ValueError("Exclude all evaluation CSDs from the peer inputs.")
    if hold_out_divisions and sites.csd.str[:4].isin(peers.csd.str[:4]).any():
        raise ValueError(
            "Exclude each entire evaluation census division from the peers."
        )
    return pd.DataFrame(
        {"csd": sites.csd.to_numpy(), **{k: _predict(peers, sites, k) for k in _COSTS}}
    )

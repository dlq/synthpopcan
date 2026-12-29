"""Blind peer-only housing adjustments for the optional 2021 experiment."""

from pathlib import Path
from runpy import run_path

import numpy as np
import pandas as pd
import pytest

pilot = run_path(str(Path(__file__).parents[1] / "scripts/regional_shelter_peers.py"))
predict = pilot["shelter_benchmarks"]


def housing(codes):
    return pd.DataFrame({"csd": codes}).assign(
        hh=500, **dict.fromkeys(pilot["SHARES"], 0.2)
    )


@pytest.fixture
def peers():
    return housing([f"46{i:02d}001" for i in range(1, 11)]).assign(
        detached=[0.2, 0.8] * 5,
        owners=[800, 1200] * 5,
        renters=[900, 700] * 5,
    )


@pytest.fixture
def sites():
    return housing(["4611001", "4612001"]).assign(detached=[0.8, 0.2])


def test_shrinks_peer_only_differences_and_bounds_predictions(peers, sites):
    # Balanced groups have opposite deviations. At their observed shares
    # ridge retains 1 / 1.25 of each group's difference from the grand mean.
    result = predict(peers, sites, hold_out_divisions=True)
    assert result.csd.tolist() == sites.csd.tolist()
    np.testing.assert_allclose(result.owners, [1160, 840])
    np.testing.assert_allclose(result.renters, [720, 880])
    extreme = predict(peers, sites.assign(detached=[1, 0]), hold_out_divisions=True)
    np.testing.assert_allclose(extreme.owners, [1200, 800])
    np.testing.assert_allclose(extreme.renters, [700, 900])
    assert peers.hh.eq(500).all() and sites.hh.eq(500).all()


def test_constant_features_retain_size_and_division_reference(peers, sites):
    local = sites.iloc[:1].assign(csd="4601002", detached=0.2)
    uniform = peers.assign(detached=0.2)
    result = predict(uniform, local, hold_out_divisions=False)
    assert result.owners.item() == pytest.approx((5 * 1000 + 800) / 6)
    with pytest.raises(ValueError, match="entire evaluation census division"):
        predict(uniform, local, hold_out_divisions=True)


def test_excludes_missing_prices_separately_and_preserves_minimum(peers, sites):
    extra = housing(["4613001"]).assign(owners=500, renters=np.nan)
    augmented = pd.concat([peers, extra])
    result = predict(augmented, sites, hold_out_divisions=True)
    np.testing.assert_allclose(result.renters, [720, 880])
    assert result.owners.iloc[0] != pytest.approx(1160)
    with pytest.raises(ValueError, match="ten reporting CSD peers for renters"):
        predict(augmented.iloc[1:], sites, hold_out_divisions=True)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"owners": 900}, "only for peers"),
        ({"csd": ["4601001", "4612001"]}, "evaluation CSDs"),
        ({"csd": ["5911001", "4612001"]}, "same province"),
        ({"csd": ["4611001", "4611001"]}, "distinct"),
        ({"csd": [4611001, 4612001]}, "seven-digit"),
        ({"detached": np.nan}, "complete housing shares"),
        ({"major_repairs": 1.1}, "complete housing shares"),
        ({"hh": 0}, "positive whole"),
        ({"hh": 1.2}, "positive whole"),
        ({"hh": "500"}, "numeric"),
        ({"hh": 2500}, "household count band"),
    ],
)
def test_rejects_leakage_invalid_predictors_and_no_support(
    peers, sites, change, message
):
    with pytest.raises(ValueError, match=message):
        predict(peers, sites.assign(**change), hold_out_divisions=False)


def test_invalid_prices_and_singleton_training_bands_are_rejected(peers, sites):
    for cost in [0, -2, np.inf]:
        with pytest.raises(ValueError, match="finite positive"):
            predict(peers.assign(owners=cost), sites, hold_out_divisions=True)
    peers.loc[0, "hh"] = 200
    with pytest.raises(ValueError, match="household count band"):
        predict(peers, sites, hold_out_divisions=True)


def test_caller_must_choose_whether_to_withhold_divisions(peers, sites):
    with pytest.raises(ValueError, match="hold_out_divisions"):
        predict(peers, sites, hold_out_divisions=None)

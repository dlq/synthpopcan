"""Regional economic bundles and separate monthly shelter constraints."""

from pathlib import Path
from runpy import run_path

import numpy as np
import pandas as pd
import pytest

pilot = run_path(
    str(Path(__file__).parents[1] / "scripts" / "quebec_regional_generation.py")
)
generate = pilot["condition_quebec_generation"]
bounds = pilot["tenure_cost_bounds"]


@pytest.fixture
def sample():
    h = dict(
        PR=24,
        synthetic_household_id=1,
        household_size=1,
        TENUR=1,
        PRESMORTG=1,
        CONDO=1,
        SUBSIDY=9,
        DTYPE=1,
        BEDRM=2,
        SHELCO=500,
        VALUE=200000,
        FCOND=100,
    )
    p = dict(
        PR=24,
        synthetic_household_id=1,
        synthetic_person_id=2,
        TENUR=1,
        AGEGRP=6,
        GENDER=1,
        HDGREE=7,
        LFACT=1,
        EMPIN=22000,
        TOTINC=25000,
    )
    raw = pd.DataFrame(
        [
            {
                **h,
                **p,
                "HH_ID": i,
                "CMA": region,
                "VALUE": i * 100000,
                "SHELCO": i * 500,
                "FCOND": i * 50,
                "EMPIN": i * 10000,
                "TOTINC": i * 12000,
            }
            for i, region in enumerate([462, 999, 462, 999], start=1)
        ]
    )
    return pd.DataFrame([h]), pd.DataFrame([p]), raw


@pytest.mark.parametrize("region", [462, 999])
def test_regional_generation_keeps_bundles_and_linkage(sample, region):
    h, p, raw = sample
    hh, pp, stats = generate(
        *sample, region=region, minimum=2, rng=np.random.default_rng(2)
    )
    assert not any(stats.values())
    for result, cols in [(hh, ["SHELCO", "VALUE", "FCOND"]), (pp, ["TOTINC", "EMPIN"])]:
        assert tuple(result.loc[0, cols]) in set(
            raw.loc[raw.CMA == region, cols].itertuples(index=False, name=None)
        )
    assert hh.synthetic_household_id.equals(pp.synthetic_household_id)
    assert h.SHELCO.item() == 500 and p.TOTINC.item() == 25000


def test_sparse_regions_keep_original_and_do_not_count_people_as_dwellings(sample):
    h, p, raw = sample
    raw["HH_ID"] = 1
    hh, pp, stats = generate(
        h, p, raw, region=462, minimum=2, rng=np.random.default_rng(7)
    )
    pd.testing.assert_frame_equal(hh, h)
    assert stats["housing_fallback"] == 1 and stats["income_fallback"] == 0
    with pytest.raises(ValueError, match="membership"):
        generate(h, p.assign(TENUR=2), raw, region=462, rng=np.random.default_rng(7))
    with pytest.raises(ValueError, match="region"):
        generate(h, p, raw, region=535, rng=np.random.default_rng(7))


def test_duplicate_adult_draw_restores_household_income_pairs(sample):
    h, p, raw = sample
    persons = pd.concat(
        [p, p.assign(synthetic_person_id=3, TOTINC=28000)], ignore_index=True
    )
    _, result, stats = generate(
        h.assign(household_size=2),
        persons,
        raw.iloc[:1],
        region=462,
        minimum=1,
        rng=np.random.default_rng(1),
    )
    assert stats["restored_households"] == 1
    pd.testing.assert_frame_equal(persons, result)


def test_bounds_keep_fractional_denominator_and_reject_offsetting_changes():
    ten = np.array([1, 1, 2, 2])
    costs = np.array([900, 1100, 600, 800])
    weights = np.array([0.501, 0.501, 0.499, 0.499])
    matrix, lo, hi = bounds(ten, costs, weights, np.array([1, 1]))
    np.testing.assert_allclose(lo, [990, 690])
    np.testing.assert_allclose(hi, [1010, 710])
    actual = matrix @ np.array([1, 0, 0, 1])
    assert actual.sum() == 1700 and actual[0] < lo[0] and actual[1] > hi[1]
    with pytest.raises(ValueError, match="Fractional"):
        bounds(ten, costs, weights, np.array([2, 0]))
    _, lo, hi = bounds(ten, costs, np.array([1.0, 0, 0, 0]), np.array([1, 0]))
    assert lo[1] == hi[1] == 0


def test_cost_rows_use_full_pool_before_expanding_copies():
    pytest.importorskip("scipy")
    constraint = pilot["bounded_tenure_constraint"]
    args = (
        np.array([1, 1, 2]),
        np.array([800, 1200, 600]),
        np.array([1.0, 1.0, 1.0]),
        np.array([2, 1]),
    )
    c = constraint(*args, np.array([2, 0, 0]), 2)
    np.testing.assert_allclose(c.A.toarray(), [[0, 0.8, 0.8, 0, 0], [0.6, 0, 0, 0, 0]])
    np.testing.assert_allclose(c.lb, [1.98, 0.59])
    with pytest.raises(ValueError, match="indices"):
        constraint(*args, np.array([-1]), 0)


def test_peer_benchmarks_exclude_target_and_pool_sparse_divisions():
    peers = pd.DataFrame(
        {
            "csd": ["2411001", "2412002", "2411003"],
            "hh": [340, 410, 2200],
            **{
                key: [10.0, 30.0, 50.0]
                for key in ["income", "value", "owners", "renters"]
            },
        }
    )
    peers.loc[0, "renters"] = np.nan
    means = pilot["peer_means"]
    assert means(peers, "2411002", 300, local=False)["income"] == 20
    local = means(peers, "2411002", 300, local=True)
    assert local["income"] == pytest.approx((10 + 50 + 5 * 20) / 7)
    assert local["renters"] == pytest.approx((50 + 5 * 30) / 6)
    assert means(peers, "2499002", 300, local=True) == means(
        peers, "2499002", 300, local=False
    )
    with pytest.raises(ValueError, match="excluding"):
        means(peers, "2411001", 300, local=True)
    with pytest.raises(ValueError, match="Missing"):
        means(peers, "2411002", 750, local=True)


@pytest.mark.parametrize("tenure", [1, 2], ids=["owner", "renter"])
@pytest.mark.parametrize("broaden", [{}, {"BEDRM": 1}, {"DTYPE": 3}])
def test_housing_draw_keeps_zero_cost_separate_at_every_level(sample, tenure, broaden):
    h, p, raw = sample
    h = pd.concat([h, h], ignore_index=True).assign(
        synthetic_household_id=[1, 2], TENUR=tenure, SHELCO=[0, 500]
    )
    p = pd.concat([p, p], ignore_index=True).assign(
        synthetic_household_id=[1, 2], synthetic_person_id=[3, 4], TENUR=tenure
    )
    raw = pd.concat([raw.iloc[:1]] * 20, ignore_index=True).assign(
        HH_ID=range(20),
        CMA=999,
        TENUR=tenure,
        SHELCO=[0] * 10 + [800] * 10,
        FCOND=[20] * 10 + [30] * 10,
        **broaden,
    )
    fields = ["SHELCO", "VALUE", "FCOND"]
    for donors, fallback in [(raw, 0), (raw.iloc[1:-1], 2)]:
        homes, _, report = generate(
            h, p, donors, region=999, rng=np.random.default_rng(17)
        )
        assert report["housing_fallback"] == fallback
        assert homes.columns.equals(h.columns)
        if fallback:
            pd.testing.assert_frame_equal(homes[fields], h[fields])
        else:
            assert homes[fields].values.tolist() == [[0, 100000, 20], [800, 100000, 30]]


def test_peer_weighting_shifts_whole_bundles_within_region(sample):
    h, p, raw = sample
    h = pd.concat([h] * 100, ignore_index=True)
    p = pd.concat([p] * 100, ignore_index=True)
    h["synthetic_household_id"] = p["synthetic_household_id"] = np.arange(100)
    p["synthetic_person_id"] = np.arange(100)
    peers = dict(income=24000, owners=1000, renters=500, value=200000)
    hh, pp, stats = generate(
        h, p, raw, region=999, minimum=2, peers=peers, rng=np.random.default_rng(77)
    )
    assert not any(stats.values())
    assert hh.SHELCO.mean() < 1500
    assert pp.TOTINC.mean() < 36000
    assert set(hh.SHELCO) == {1000, 2000}
    assert set(pp.TOTINC) == {24000, 48000}
    assert (hh.VALUE == hh.SHELCO * 200).all()
    assert (pp.TOTINC * 5 == pp.EMPIN * 6).all()
    with pytest.raises(ValueError, match="peer benchmarks"):
        generate(
            h, p, raw, region=462, minimum=2, peers=peers, rng=np.random.default_rng(77)
        )

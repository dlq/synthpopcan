"""Joint language draws keep linked profiles and hard composition controls."""

from pathlib import Path
from runpy import run_path

import numpy as np
import pandas as pd
import pytest

pilot = run_path(
    str(Path(__file__).parents[1] / "scripts" / "quebec_household_language.py")
)
rate = pilot["LanguageRate"]
region = pilot["LanguageRegion"]
assign = pilot["assign_joint_language"]
estimate = pilot["language_rates"]
HID = "synthetic_household_id"


def test_estimation_counts_each_home_once_without_partial_or_missing_rosters():
    records = []
    for i, pair in enumerate(["FE", "EE", "FE", "EE", "OO", "EE", "EE"]):
        for j, code in enumerate(pair):
            records.append(
                dict(
                    HH_ID=i,
                    n=2,
                    PR=24,
                    CMA=462 if i == 3 else 999,
                    DTYPE=8 if i == 5 else 1,
                    AGEGRP=88 if (i, j) == (6, 1) else 6,
                    MTNEN=8 if (i, j) == (2, 1) else int(code == "E"),
                    MTNFR=int(code == "F"),
                )
            )
    t = pd.DataFrame(records)
    assert estimate(t, minimum=2) == [rate(2, True, "10", 2, 1)]
    assert estimate(t) == []
    with pytest.raises(ValueError, match="complete"):
        estimate(t.iloc[1:])


def candidates(rows):
    homes = []
    persons = []
    for key, group in enumerate(rows):
        homes.append(
            dict(
                synthetic_household_id=key,
                household_size=len(group),
                DTYPE=1,
                PR=24,
                TENUR=1,
                SHELCO=600 + key,
            )
        )
        for j, code in enumerate(group):
            persons.append(
                dict(
                    synthetic_household_id=key,
                    synthetic_person_id=len(persons) + 1,
                    household_size=len(group),
                    TENUR=1,
                    PR=24,
                    AGEGRP=6 if j < 2 else 2,
                    GENDER=j % 2 + 1,
                    MARSTH=2 if j < 2 else 1,
                    HDGREE=6,
                    LFACT=1,
                    MTNEN=int(code[0]),
                    MTNFR=int(code[1]),
                    mt_flags=code,
                    citizenship_group="a",
                    immigration_status_group="b",
                    generation_status_group="c",
                    visible_minority_group="d",
                    EMPIN=10000 * key,
                    TOTINC=20000 * key,
                )
            )
    return pd.DataFrame(homes), pd.DataFrame(persons)


@pytest.mark.parametrize("response", ["10", "00", "11"])
def test_swaps_move_whole_people_and_preserve_slots(response):
    h, a = candidates([[response, "01"], ["01", response]])
    original = a.copy()
    b, log = assign(
        h, a, [rate(2, True, response, 10, 6)], rng=np.random.default_rng(7)
    )
    assert log.completed.item() == 1
    assert b.groupby(HID).mt_flags.nunique().eq(1).all()
    assert b[HID].ne(a[HID]).sum() == 2
    pd.testing.assert_frame_equal(a, original)
    pd.testing.assert_frame_equal(b.drop(columns=HID), a.drop(columns=HID))
    pd.testing.assert_series_equal(
        b.groupby(HID).GENDER.sum(), a.groupby(HID).GENDER.sum()
    )
    again, _ = assign(
        h, a, [rate(2, True, response, 10, 6)], rng=np.random.default_rng(7)
    )
    pd.testing.assert_frame_equal(b, again)


@pytest.mark.parametrize(
    "field,value",
    [
        ("AGEGRP", 7),
        ("HDGREE", 7),
        ("LFACT", 4),
        ("MARSTH", 1),
        ("GENDER", 2),
        ("immigration_status_group", "other"),
    ],
)
def test_incompatible_cells_cannot_exchange_members(field, value):
    h, a = candidates([["10", "01"], ["01", "10"]])
    a.loc[[0, 3], field] = value
    if field == "GENDER":
        a.loc[3, field] = 1
    b, audit = assign(h, a, [rate(2, True, "10", 10, 6)], rng=np.random.default_rng(0))
    pd.testing.assert_frame_equal(a, b)
    assert not audit.completed.item()


def test_unavailable_last_slot_cancels_entire_exchange():
    h, a = candidates([["10", "01", "01"], ["01", "10", "01"]])
    b, log = assign(h, a, [rate(3, True, "10", 10, 8)], rng=np.random.default_rng(3))
    pd.testing.assert_frame_equal(b, a)
    assert log.completed.item() == 0


def test_existing_profile_blocks_cosmetic_duplicate_and_restores_both_sides():
    h, a = candidates([["10", "01"], ["01", "10"], ["10", "10"]])
    b, log = assign(h, a, [rate(2, True, "10", 10, 8)], rng=np.random.default_rng(0))
    pd.testing.assert_frame_equal(b, a)
    assert log.duplicate_attempts.item() > 0


def test_exchange_for_three_requires_two_other_homes():
    h, a = candidates([["10", "01", "01"], ["01", "10", "01"], ["01", "01", "10"]])
    # Distinct dwelling rows permit two all-01 homes after the exchange.
    h["ROOM"] = [3, 4, 5]
    b, audit = assign(h, a, [rate(3, True, "10", 20, 9)], rng=np.random.default_rng(7))
    assert audit.completed.item() == 1
    assert audit.with_response.item() == audit.all_members.item() == 1
    assert b[HID].ne(a[HID]).sum() == 4
    assert b.groupby(HID).size().eq(3).all()
    assert b.groupby(HID).mt_flags.nunique().eq(1).all()
    pd.testing.assert_frame_equal(a.drop(columns=HID), b.drop(columns=HID))


def test_ambiguous_adult_slots_stay_fixed():
    h, a = candidates([["10", "01"], ["01", "10"]])
    a["GENDER"] = 1
    b, audit = assign(h, a, [rate(2, True, "10", 10, 8)], rng=np.random.default_rng(3))
    pd.testing.assert_frame_equal(b, a)
    assert audit.completed.item() == 0


def modal_candidates(groups):
    homes, people = candidates(groups)
    # Children have the same non-applicable income codes, irrespective of home.
    people.loc[people.AGEGRP.lt(3), ["EMPIN", "TOTINC"]] = 99999999
    return homes, people


def complete_children(homes, people, rates):
    return assign(
        homes, people, rates, rng=np.random.default_rng(3), complete_modal_children=True
    )


def test_modal_completion_is_optional_and_counts_homes_retaining_the_response():
    h, a = modal_candidates([["01", "01", "10"], ["10", "01", "01"]])
    rates = [rate(3, True, "01", 10, 8)]
    unchanged, log = assign(h, a, rates, rng=np.random.default_rng(3))
    pd.testing.assert_frame_equal(unchanged, a)
    assert log.empty
    b, log = complete_children(h, a, rates)
    assert log.completed.item() == 1
    assert log.with_response_at_step.item() == log.with_response.item() == 2
    assert log.all_members_at_step.item() == log.all_members.item() == 1
    assert b.loc[b[HID].ne(a[HID]), "AGEGRP"].tolist() == [2, 2]
    pd.testing.assert_frame_equal(a.drop(columns=HID), b.drop(columns=HID))
    for _, members in b.groupby(HID):
        adult = members.AGEGRP.ge(3)
        assert set(members.mt_flags[~adult]) <= set(members.mt_flags[adult])


@pytest.mark.parametrize("field", ["EMPIN", "TOTINC", "adult_response"])
def test_modal_completion_preserves_child_income_and_requires_a_matching_adult(field):
    h, a = modal_candidates([["01", "01", "10"], ["10", "01", "01"]])
    if field == "adult_response":
        a.loc[3, ["MTNEN", "mt_flags"]] = [0, "00"]
    else:
        a.loc[5, field] = 100
    b, log = complete_children(h, a, [rate(3, True, "01", 10, 8)])
    pd.testing.assert_frame_equal(b, a)
    assert log.completed.item() == 0


def test_modal_completion_requires_distinct_donors_and_reserves_rosters():
    target = ["01", "01", "10", "10"]
    donor = ["10", "10", "01", "01"]
    rates = [rate(4, True, "01", 10, 8)]
    h, a = modal_candidates([target, donor])
    b, log = complete_children(h, a, rates)
    pd.testing.assert_frame_equal(b, a)
    assert log.completed.item() == 0

    h, a = modal_candidates([target, donor, donor, ["01"] * 4])
    h["ROOM"] = [4, 5, 6, 4]
    b, log = complete_children(h, a, rates)
    pd.testing.assert_frame_equal(b, a)
    assert log.duplicate_attempts.item() == 1

    h.loc[3, "ROOM"] = 7
    b, log = complete_children(h, a, rates)
    assert log.completed.item() == 1
    assert b[HID].ne(a[HID]).sum() == 4
    assert b.groupby(HID).size().eq(4).all()


def test_modal_completion_runs_after_sparse_rates_and_leaves_their_moves_intact():
    h, a = modal_candidates(
        [["01", "01", "10"], ["10", "01", "01"], ["01", "10", "01"]]
    )
    h["ROOM"] = [3, 4, 5]
    rates = [rate(3, True, "01", 10, 9), rate(3, True, "10", 20, 9)]
    sparse, _ = assign(h, a, rates, rng=np.random.default_rng(3))
    b, log = complete_children(h, a, rates)
    assert log.response.tolist() == ["10", "01"]
    assert log.completed.tolist() == [1, 0]
    pd.testing.assert_frame_equal(b, sparse)


def test_regional_mode_applies_to_matching_training_and_candidates():
    bc = region(59, "10")
    h, a = modal_candidates([["10", "10", "01"], ["01", "10", "10"]])
    h["PR"] = a["PR"] = 59
    training = a.assign(HH_ID=a[HID], CMA=999, DTYPE=1, n=3)
    training.loc[2, ["MTNEN", "MTNFR"]] = [1, 0]
    rates = estimate(training, region=bc, minimum=2)
    assert rates == [rate(3, True, "10", 2, 1)]
    assert not estimate(training, minimum=2)
    rng = np.random.default_rng(4)
    with pytest.raises(ValueError, match="province"):
        assign(h, a, rates, rng=rng)
    unchanged, log = assign(h, a, rates, region=bc, rng=rng)
    pd.testing.assert_frame_equal(unchanged, a)
    assert log.empty
    b, log = assign(h, a, rates, region=bc, rng=rng, complete_modal_children=True)
    assert log.completed.item() == 1
    assert b.loc[b[HID].eq(0), "mt_flags"].eq("10").all()


@pytest.mark.parametrize("invalid", [region(9, "01"), region(24, "1"), (59, "10")])
def test_malformed_region_is_rejected_before_estimation_or_assignment(invalid):
    h, a = candidates([["01", "10"]])
    with pytest.raises(ValueError, match="province code and modal response"):
        estimate(a, region=invalid)
    with pytest.raises(ValueError, match="province code and modal response"):
        assign(h, a, [], region=invalid, rng=np.random.default_rng(2))


def test_bad_inputs_rejected():
    h, a = candidates([["10", "01"], ["01", "10"]])
    rng = np.random.default_rng(3)
    with pytest.raises(ValueError, match="response group"):
        assign(h, a, [rate(2, True, "10", 3, 4)], rng=rng)
    with pytest.raises(ValueError, match="two-character"):
        assign(h, a.assign(mt_flags=10), [], rng=rng)
    with pytest.raises(ValueError, match="tenure"):
        assign(h, a.iloc[1:], [], rng=rng)
    with pytest.raises(ValueError, match="unique"):
        assign(h, a.assign(synthetic_person_id=0), [], rng=rng)

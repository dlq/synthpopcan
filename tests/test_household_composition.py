"""Synthetic fixtures for household generation and composition in the offline pilot."""

import numpy as np
import pytest

from scripts import household_composition as pilot


def test_composition_preserves_joint_records_and_skips_ineligible_people():
    rows = [
        {"AGEGRP": age, "GENDER": gender, "id": str(index)}
        for index, (age, gender) in enumerate(
            [("88", "1"), ("8", "8"), ("8", "1"), ("1", "2"), ("3", "1"), ("13", "2")]
        )
    ]
    groups, consumed = pilot.draw_member_groups(
        rows,
        size=2,
        child_counts=[1, 0],
        eligible=lambda row: row["GENDER"] != "8",
        rng=np.random.default_rng(1),
    )
    assert consumed == 6
    assert [sum(int(row["AGEGRP"]) < 3 for row in group) for group in groups] == [1, 0]
    assert (
        sorted((r for group in groups for r in group), key=lambda r: r["id"])
        == rows[2:]
    )


@pytest.mark.parametrize("count", [-1, 2])
def test_composition_requires_supported_child_count(count):
    with pytest.raises(ValueError, match="at least one"):
        pilot.draw_member_groups(
            [],
            size=2,
            child_counts=[count],
            eligible=lambda _: True,
            rng=np.random.default_rng(0),
        )


def test_composition_reports_missing_support_without_partial_output():
    with pytest.raises(ValueError, match=r"Still need 1 aged 15\+ and 0 under 15"):
        pilot.draw_member_groups(
            [{"AGEGRP": "2"}, {"AGEGRP": "88"}],
            size=2,
            child_counts=[1],
            eligible=lambda _: True,
            rng=np.random.default_rng(0),
        )


def test_joint_draws_fill_supported_templates_with_whole_records():
    child = {"AGEGRP": "2", "id": "child"}
    adult = {"AGEGRP": "8", "MARSTH": "2", "id": "adult"}
    absent = {"AGEGRP": "13", "MARSTH": "2", "id": "absent"}
    templates = [[(0, "child"), (2, "2")], [(4, "2"), (2, "2")]]
    groups, excluded = pilot.draw_joint_groups(
        templates,
        [(child, 2), (adult, 1), (absent, 0)],
        size=2,
        count=4,
        rng=np.random.default_rng(7),
    )
    assert excluded == 1
    assert len(groups) == 4
    assert all(sorted(g, key=lambda r: r["id"]) == [adult, child] for g in groups)
    assert len({id(row) for g in groups for row in g}) == 8


def test_joint_draws_do_not_impute_unavailable_status():
    with pytest.raises(ValueError, match="No supported size-2"):
        pilot.draw_joint_groups(
            [[(3, "other"), (3, "other")]],
            [({"AGEGRP": "9", "MARSTH": "8"}, 1)],
            size=2,
            count=1,
            rng=np.random.default_rng(7),
        )


@pytest.mark.parametrize("weight", [-1, np.nan, np.inf])
def test_joint_draws_reject_invalid_weights(weight):
    with pytest.raises(ValueError, match="CART weights"):
        pilot.draw_joint_groups(
            [], [({}, weight)], size=2, count=1, rng=np.random.default_rng(7)
        )


def test_templates_preserve_frequencies_and_drop_whole_incomplete_households():
    rows = [
        {"HH_ID": key, "PR": "24", "TENUR": "1", "AGEGRP": age, "MARSTH": status}
        for key in ("a", "b", "c")
        for age, status in [("1", "8"), ("9", "8" if key == "c" else "3")]
    ]
    templates, excluded = pilot.composition_templates(rows)
    assert excluded == 1
    assert templates == {("2", "1"): [((0, "child"), (3, "3"))] * 2}
    rows[1]["TENUR"] = "2"
    with pytest.raises(ValueError, match="Tenure"):
        pilot.composition_templates(rows)


def test_joint_sampling_respects_conditional_cart_weights():
    rows = [
        ({"AGEGRP": "13", "MARSTH": "2", "id": label}, weight)
        for label, weight in [("a", 1), ("b", 9)]
    ]
    groups, excluded = pilot.draw_joint_groups(
        [[(4, "2"), (4, "2")]], rows, size=2, count=1000, rng=np.random.default_rng(4)
    )
    assert excluded == 0
    assert 1700 < sum(row["id"] == "b" for g in groups for row in g) < 1900


def test_distinct_profiles_reset_per_household_and_preserve_children():
    adult = {"AGEGRP": "4", "MARSTH": "2", "label": "a"}
    child = {"AGEGRP": "2", "MARSTH": "8"}
    alternative = dict(adult, AGEGRP="8")
    groups = [[adult, dict(adult, label="b"), child, child] for _ in range(2)]
    result = pilot.resample_repeated_adults(
        groups,
        [
            (adult, 1),
            (alternative, 1),
            (dict(adult, MARSTH="3"), 100),
            (dict(adult, AGEGRP="9"), 100),
            (dict(adult, AGEGRP="5"), 0),
        ],
        profile_fields=("AGEGRP", "MARSTH"),
        rng=np.random.default_rng(3),
    )
    assert result == (2, 0)
    assert groups == [[adult, alternative, child, child]] * 2
    assert groups[0][1] is not groups[1][1]


def test_distinct_profiles_exhaust_support_before_repeating():
    adult = {"AGEGRP": "3", "MARSTH": "1"}
    other = dict(adult, MARSTH="4")
    groups = [[adult, adult, adult]]
    assert pilot.resample_repeated_adults(
        groups,
        [(adult, 1), (other, 1), (other.copy(), 3)],
        profile_fields=("AGEGRP", "MARSTH"),
        rng=np.random.default_rng(3),
    ) == (1, 1)
    assert groups == [[adult, other, adult]]


def test_distinct_profiles_condition_on_remaining_cart_weights():
    first = {"AGEGRP": "4", "MARSTH": "2"}
    groups = [[first, first] for _ in range(1000)]
    assert pilot.resample_repeated_adults(
        groups,
        [(first, 10000), (dict(first, AGEGRP="5"), 1), (dict(first, AGEGRP="6"), 9)],
        profile_fields=("AGEGRP", "MARSTH"),
        rng=np.random.default_rng(4),
    ) == (1000, 0)
    assert 850 < sum(g[1]["AGEGRP"] == "6" for g in groups) < 950


def test_adjacent_draws_preserve_conditions_and_reserve_existing_profiles():
    target = dict(
        PR="24", TENUR="1", household_size="7", AGEGRP="4", MARSTH="1", value="a"
    )
    group = [target] * 3 + [dict(target, value="b")] + [dict(target, AGEGRP="1")] * 3
    donor = dict(target, household_size="6", value="c")
    wrong = dict(donor, value="no")
    outcomes = [
        (dict(wrong, **change), 1)
        for change in (
            dict(PR="35"),
            dict(TENUR="2"),
            dict(household_size="5"),
            dict(AGEGRP="5"),
            dict(MARSTH="4"),
        )
    ]
    outcomes.extend([(wrong, 0), (donor, 1), (dict(donor, value="b"), 1000)])
    replacements = pilot.borrow_adjacent_profiles(
        group,
        outcomes,
        profile_fields=("AGEGRP", "MARSTH", "value"),
        rng=np.random.default_rng(4),
    )
    assert replacements == {1: dict(AGEGRP="4", MARSTH="1", value="c")}
    assert group[1]["value"] == "a"


def test_adjacent_draws_only_use_supported_large_households():
    target = dict(
        PR="24", TENUR="1", household_size="5", AGEGRP="9", MARSTH="3", value="a"
    )
    donor = dict(target, household_size="4", value="b")
    assert not pilot.borrow_adjacent_profiles(
        [target] * 5,
        [(donor, 1)],
        profile_fields=("AGEGRP", "MARSTH", "value"),
        rng=np.random.default_rng(1),
    )
    with pytest.raises(ValueError, match="consistent conditions"):
        pilot.borrow_adjacent_profiles(
            [target] * 4 + [donor],
            [],
            profile_fields=("AGEGRP", "MARSTH"),
            rng=np.random.default_rng(1),
        )


def test_adjacent_draws_weight_sizes_equally_then_condition_on_leaf_weights():
    target = dict(
        PR="24", TENUR="1", household_size="6", AGEGRP="12", MARSTH="2", value="a"
    )
    group = [target, target] + [dict(target, AGEGRP="1")] * 4
    outcomes = [
        (dict(target, household_size=n, value=v), w)
        for n, v, w in [("5", "b", 100), ("7", "c", 1), ("7", "d", 9)]
    ]
    rng = np.random.default_rng(11)
    draws = [
        pilot.borrow_adjacent_profiles(
            group, outcomes, profile_fields=("AGEGRP", "MARSTH", "value"), rng=rng
        )[1]["value"]
        for _ in range(1000)
    ]
    assert 440 < draws.count("b") < 560
    assert 20 < draws.count("c") < 80


def test_conditioning_prefers_similar_donors_without_copying_fields():
    target = dict(
        PR="24",
        TENUR="1",
        household_size="7",
        AGEGRP="9",
        MARSTH="3",
        HDGREE="5",
        TOTINC="100000",
        GENDER="2",
    )
    group = [target, target] + [dict(target, AGEGRP="1")] * 5
    close = dict(target, household_size="6", GENDER="1")
    distant = dict(close, HDGREE="7", TOTINC="30000", GENDER="2")
    rng = np.random.default_rng(34)
    fields = ("AGEGRP", "MARSTH", "HDGREE", "TOTINC", "GENDER")

    def draw(choices):
        return pilot.borrow_adjacent_profiles(
            group,
            choices,
            profile_fields=fields,
            rng=rng,
            condition_education_income=True,
        )[1]

    preferred = {k: close[k] for k in fields}
    assert sum(draw([(close, 1), (distant, 1)]) == preferred for _ in range(100)) >= 95
    assert draw([(distant, 1)]) == {k: distant[k] for k in fields}
    assert group[1] == target


@pytest.mark.parametrize(
    ("education", "income", "expected"),
    [
        ("5", "-15000", 0),
        ("5", "0", 1),
        ("4", "-15000", 1),
        ("7", "-15000", 3),
        ("88", "88888888", 2),
        ("99", "99999999", 2),
        ("5", "200000", 10),
    ],
)
def test_education_income_penalty_handles_missing_values_and_losses(
    education, income, expected
):
    target = dict(HDGREE="5", TOTINC="-15000")
    donor = dict(HDGREE=education, TOTINC=income)
    assert pilot._education_income_penalty(target, donor) == expected


@pytest.mark.parametrize(
    ("weights", "cap", "expected"),
    [
        ([80, 15, 4, 1], 0.4, [0.4, 0.4, 0.16, 0.04]),
        ([10, 1, 1], 0.25, [1 / 3] * 3),
        ([10], 0.25, [1]),
        ([2, 3], 1, [0.4, 0.6]),
    ],
)
def test_cap_redistributes_mass_within_available_support(weights, cap, expected):
    actual = pilot._capped_probabilities(np.array(weights), cap)
    np.testing.assert_allclose(actual, expected)


@pytest.mark.parametrize(
    ("scale", "cap"), [(-1, 1), (1.1, 1), (1, 0), (1, np.nan), (1, 1.1)]
)
def test_adjacent_draw_rejects_invalid_preferences(scale, cap):
    with pytest.raises(ValueError, match="penalty scale"):
        pilot.borrow_adjacent_profiles(
            [],
            [],
            profile_fields=("AGEGRP", "MARSTH"),
            rng=np.random.default_rng(1),
            penalty_scale=scale,
            probability_cap=cap,
        )


def test_cap_applies_to_distinct_remaining_profiles_and_preserves_size_choice():
    target = dict(
        PR="24", TENUR="1", household_size="6", AGEGRP="12", MARSTH="2", value="a"
    )
    group = [target] * 3 + [dict(target, AGEGRP="1")] * 3
    outcomes = [
        (dict(target, household_size="5", value=v), w)
        for v, w in [("b", 90), ("b", 10), ("c", 1), ("d", 1)]
    ]
    outcomes.append((dict(target, household_size="7", value="e"), 1))

    class Draw:
        def choice(self, options, p=None):
            if p is None:
                assert options == [5, 7]
                return 5
            np.testing.assert_allclose(
                p, [0.4, 0.3, 0.3] if options == 3 else [0.5, 0.5]
            )
            return 0

    result = pilot.borrow_adjacent_profiles(
        group,
        outcomes,
        profile_fields=("AGEGRP", "MARSTH", "value"),
        rng=Draw(),
        probability_cap=0.4,
    )
    assert [row["value"] for row in result.values()] == ["b", "c"]


def test_tempering_scales_log_weight_differences():
    target = dict(
        PR="24",
        TENUR="1",
        household_size="7",
        AGEGRP="9",
        MARSTH="3",
        HDGREE="5",
        TOTINC="50000",
    )
    group = [target] * 2 + [dict(target, AGEGRP="1")] * 5
    donors = [
        (dict(target, household_size="6", TOTINC=v), 1) for v in ("35000", "5000")
    ]

    class Draw:
        def choice(self, options, p=None):
            if p is None:
                return 6
            assert p[0] / p[1] == pytest.approx(np.exp(0.7))
            return 0

    pilot.borrow_adjacent_profiles(
        group,
        donors,
        profile_fields=("AGEGRP", "MARSTH", "HDGREE", "TOTINC"),
        rng=Draw(),
        condition_education_income=True,
        penalty_scale=0.35,
    )


@pytest.mark.parametrize(
    ("education", "income", "expected"),
    [
        ("5", "35000", 0.35),
        ("6", "50000", 0.35),
        ("7", "50000", 2.35),
        ("8", "35000", 2.7),
        ("99", "", 0.7),
        ("5", "250000", 3.5),
    ],
)
def test_separate_degree_penalty_and_tempered_income(education, income, expected):
    penalty = pilot._education_income_penalty(
        {"HDGREE": "5", "TOTINC": "50000"},
        {"HDGREE": education, "TOTINC": income},
        education_scale=0.35,
        degree_scale=1,
        income_scale=0.35,
    )
    assert penalty == pytest.approx(expected)


@pytest.mark.parametrize("field", ["education_scale", "degree_scale", "income_scale"])
def test_invalid_component_penalty_is_rejected(field):
    with pytest.raises(ValueError, match="penalty scale"):
        pilot.borrow_adjacent_profiles(
            [],
            [],
            profile_fields=("AGEGRP", "MARSTH"),
            rng=np.random.default_rng(0),
            **{field: np.nan},
        )


@pytest.mark.parametrize(
    ("overrides", "penalty"),
    [
        ({}, 1.4),
        ({"degree_scale": 1}, 2.7),
        ({"education_scale": 1, "degree_scale": 1}, 3.35),
        ({"income_scale": 0, "degree_scale": 0}, 0.35),
    ],
)
def test_adjacent_component_overrides_inherit_other_scales(overrides, penalty):
    target = dict(
        PR="24",
        TENUR="1",
        household_size="7",
        AGEGRP="9",
        MARSTH="3",
        HDGREE="5",
        TOTINC="50000",
        GENDER="1",
    )
    close = dict(target, household_size="6", GENDER="2")
    other = dict(close, HDGREE="7", TOTINC="35000")

    class Draw:
        def choice(self, options, p=None):
            if p is None:
                return 6
            assert p[0] / p[1] == pytest.approx(np.exp(penalty))
            return 0

    pilot.borrow_adjacent_profiles(
        [target, target] + [dict(target, AGEGRP="1")] * 5,
        [(close, 1), (other, 1)],
        profile_fields=("AGEGRP", "MARSTH", "GENDER", "HDGREE", "TOTINC"),
        rng=Draw(),
        condition_education_income=True,
        penalty_scale=0.35,
        **overrides,
    )


_OWNER_FIELDS = ("AGEGRP", "MARSTH", "HDGREE", "GENDER", "TOTINC")


def _owner_group(size=5):
    adult = dict(
        PR="24",
        TENUR="1",
        HH_ID="a",
        household_size=str(size),
        AGEGRP="9",
        MARSTH="3",
        HDGREE="5",
        GENDER="1",
        TOTINC="40000",
    )
    return [adult.copy(), dict(adult, AGEGRP="5")] + [
        dict(adult, AGEGRP="1", MARSTH="1", HDGREE="99", TOTINC="99999999")
        for _ in range(size - 2)
    ]


def _recover(templates, bank, **overrides):
    options = dict(size=7, count=1, supported_count=0, profile_fields=_OWNER_FIELDS)
    options.update(overrides)
    return pilot.recover_owner_templates(
        templates, bank, rng=np.random.default_rng(46), **options
    )


@pytest.mark.parametrize("province", ["10", "12", "24"])
def test_apportion_draws_checks_large_owner_support_before_zeroing_mass(province):
    source = _owner_group(6)
    owner = dict(source[0], PR=province, household_size="5")
    child = dict(source[2], PR=province)
    # No exact-size adult. A repeated profile across donor sizes cannot
    # stand in for two adults. A distinct adult can complete the layout.
    duplicate = dict(owner, household_size="7")
    bank = [(owner, 1), (duplicate, 1), (child, 1)]
    layout = [(3, "3")] * 2 + [(0, "child")] * 4
    exact = {("1", "1"): [[(3, "3")]], ("6", "1"): [], ("6", "2"): [], ("7", "1"): []}
    mass = dict(zip(exact, [3, 1, 1, 1], strict=True))
    templates = {("6", "1"): [layout], ("6", "2"): [layout]}

    def plan():
        return pilot.apportion_template_draws(
            mass, exact, templates, bank, count=100, profile_fields=_OWNER_FIELDS
        )

    assert list(plan().values()) == [100, 0, 0, 0]
    bank.append((dict(owner, GENDER="2"), 1))
    counts = plan()
    assert list(counts.values()) == [75, 25, 0, 0]
    groups, excluded = _recover([layout], bank, size=6, count=counts["6", "1"])
    assert not excluded and len(groups) == 25
    for group in groups.values():
        assert sorted(map(pilot.member_slot, group)) == sorted(layout)
        assert all(x["PR"] == province and x["household_size"] == "6" for x in group)
    mass["6", "1"] = 0
    assert list(plan().values()) == [100, 0, 0, 0]
    mass["6", "1"] = 1
    child["household_size"] = "5"
    assert list(plan().values()) == [100, 0, 0, 0]


def test_apportion_draws_preserves_supported_counts_and_checks_inputs():
    key = ("6", "1")
    exact = {key: [[(3, "3")] * 6]}

    def plan(mass, count=8):
        return pilot.apportion_template_draws(
            mass, exact, {}, [], count=count, profile_fields=_OWNER_FIELDS
        )

    assert plan({key: 0.5}) == {key: 8}
    for bad in ({}, {key: -1}, {key: np.nan}):
        with pytest.raises(ValueError, match="mass"):
            plan(bad)
    with pytest.raises(ValueError, match="whole draw count"):
        plan({key: 1}, count=-1)
    with pytest.raises(ValueError, match="No household mass"):
        plan({key: 0})


@pytest.mark.parametrize("province", ["24", "47", "48"])
def test_owner_recovery_preserves_slots_and_uses_nearest_distinct_adults(province):
    adult, _, child = [dict(row, PR=province) for row in _owner_group(7)[:3]]
    nearby = dict(adult, household_size="6", GENDER="2", TOTINC="50000")
    other = dict(adult, household_size="5", TOTINC="90000")
    bank = [(adult, 1), (child, 1), (nearby, 1), (other, 1000)]
    template = [(3, "3")] * 2 + [(0, "child")] * 5
    groups, excluded = _recover([template], bank)
    assert excluded == 0
    group = groups[0]
    assert sorted(map(pilot.member_slot, group)) == sorted(template)
    assert all(
        (r["PR"], r["TENUR"], r["household_size"]) == (province, "1", "7")
        and "HH_ID" not in r
        for r in group
    )
    assert sorted((r["GENDER"], r["TOTINC"]) for r in group if r["AGEGRP"] == "9") == [
        ("1", "40000"),
        ("2", "50000"),
    ]
    assert len({id(r) for r in group}) == 7
    assert nearby["household_size"] == "6"


def test_owner_recovery_requires_real_slot_capacity_and_exact_size_children():
    adult, _, child = _owner_group(7)[:3]
    template = [(3, "3")] * 2 + [(0, "child")] * 5
    bank = [
        (adult, 1),
        (dict(adult, household_size="5"), 1),
        (dict(adult, GENDER="2"), 0),
        (dict(adult, HDGREE="88"), 1),
        (dict(adult, MARSTH="2"), 1),
        (child, 1),
    ]
    assert _recover([template], bank) == ({}, 1)
    bank[-1] = dict(child, household_size="6"), 1
    bank.append((dict(adult, GENDER="2"), 1))
    assert _recover([template], bank) == ({}, 1)


def test_owner_recovery_counts_training_repeats_and_uses_conditional_cart_weights():
    older_adult, adult, child = _owner_group(7)[:3]
    bank = [
        (dict(older_adult, household_size="5"), 1),
        (dict(older_adult, household_size="5", GENDER="2"), 3),
        (adult, 1),
        (child, 1),
    ]
    two = [(3, "3"), (2, "3")] + [(0, "child")] * 5
    three = [(3, "3"), (3, "3"), (2, "3")] + [(0, "child")] * 4
    missing = [(3, "2")] + [(0, "child")] * 6
    draws, excluded = _recover(
        [two, two, three, missing], bank, count=4000, supported_count=3
    )
    assert excluded == 1
    assert len(draws) / 4000 == pytest.approx(0.5, abs=0.04)
    older = [[r for r in g if r["AGEGRP"] == "9"] for g in draws.values()]
    one = [rows[0] for rows in older if len(rows) == 1]
    assert len(one) / len(draws) == pytest.approx(2 / 3, abs=0.04)
    assert sum(r["GENDER"] == "2" for r in one) / len(one) == pytest.approx(
        0.75, abs=0.04
    )


@pytest.mark.parametrize(
    "change", [dict(PR="48"), dict(TENUR="2"), dict(household_size="4")]
)
def test_owner_recovery_rejects_mixed_banks(change):
    adult = _owner_group()[0]
    with pytest.raises(ValueError, match="one province"):
        _recover([], [(adult, 1), (dict(adult, **change), 1)])


def test_owner_recovery_checks_inputs():
    with pytest.raises(ValueError, match="nonnegative"):
        _recover([], [], supported_count=-1)
    with pytest.raises(ValueError, match="person fields"):
        _recover([], [], profile_fields=(*_OWNER_FIELDS, "CF_ID"))
    with pytest.raises(ValueError, match="member aged 15"):
        _recover([[(0, "child")] * 7], [])


def test_owner_patterns_draw_whole_profiles_and_prefer_degree_match():
    source = _owner_group()
    source[0].update(GENDER="2", HDGREE="7")
    local = dict(source[0], HDGREE="6")
    adjacent = dict(source[0], household_size="6", HDGREE="8", TOTINC="98765")
    wrong_slot = dict(source[0], MARSTH="2")
    outcomes = [(local, 100), (adjacent, 1), (wrong_slot, 1000)]
    model = pilot.OwnerComposition(source, outcomes, _OWNER_FIELDS)
    group = _owner_group()
    changes = model.draw(group, np.random.default_rng(1))
    assert changes == {0: {c: adjacent[c] for c in _OWNER_FIELDS}}
    assert group == _owner_group()
    assert model.stats["adjacent"] == 1
    gender_only = pilot.OwnerComposition(
        source, outcomes, _OWNER_FIELDS, education=False
    )
    assert gender_only.draw(group, np.random.default_rng(1))[0]["HDGREE"] == "6"


def test_unknown_education_is_not_a_negative_degree_target():
    source = _owner_group()
    source[0]["HDGREE"] = "88"
    group = _owner_group()
    group[0]["HDGREE"] = "7"
    model = pilot.OwnerComposition(source, [(source[1], 1)], _OWNER_FIELDS)
    assert model.draw(group, np.random.default_rng(7)) == {}
    assert model.stats["partial_pattern"] == 1
    assert not model.stats["degree_miss"]


def test_owner_profile_exhaustion_uses_distant_size_only_as_last_resort():
    source = _owner_group(7)
    source[1] = source[0].copy()
    distant = dict(source[0], household_size="5", TOTINC="70000")
    for extra, expected in [
        ([], 1),
        ([(dict(distant, household_size="6", TOTINC="80000"), 1)], 0),
    ]:
        model = pilot.OwnerComposition(
            source, [(source[0], 1), (distant, 1000), *extra], _OWNER_FIELDS
        )
        result = model.draw(source, np.random.default_rng(29))
        assert len(result) == 1
        assert next(iter(result.values()))["TOTINC"] == (
            "70000" if expected else "80000"
        )
        assert model.stats["distance_two"] == expected
    unsupported = pilot.OwnerComposition(source, [], _OWNER_FIELDS)
    assert unsupported.draw(source, np.random.default_rng(29)) == {}
    assert unsupported.stats["unsupported_slot"] == 1


@pytest.mark.parametrize(
    ("field", "unknown"), [("AGEGRP", "88"), ("GENDER", "8"), ("MARSTH", "8")]
)
def test_unavailable_owner_slots_do_not_create_patterns(field, unknown):
    source = _owner_group()
    source[0][field] = unknown
    model = pilot.OwnerComposition(source, [], _OWNER_FIELDS)
    assert model.draw(_owner_group(), np.random.default_rng(1)) == {}
    assert model.stats["unsupported_pattern"] == 1


def test_owner_model_checks_context_and_excludes_identifiers():
    make = pilot.OwnerComposition
    source = _owner_group()
    with pytest.raises(ValueError, match="raw person"):
        make(source, [], (*_OWNER_FIELDS, "HH_ID"))
    with pytest.raises(ValueError, match="weights"):
        make(source, [(source[0], np.nan)], _OWNER_FIELDS)
    model = make(source, [], _OWNER_FIELDS)
    source[0]["TENUR"] = "2"
    with pytest.raises(ValueError, match="owner"):
        make(source, [], _OWNER_FIELDS)
    with pytest.raises(ValueError, match="owner"):
        model.draw(source, np.random.default_rng(1))


def test_single_adult_backoff_uses_pooled_rate_and_local_outcomes():
    target = _owner_group(7)
    slots = [(0, "child")] * 4 + [(3, "3")]
    templates = {
        ("5", "1"): [tuple(slots)],
        ("7", "1"): [tuple([(0, "child")] * 5 + [(3, "3")] * 2)],
    }
    bank = [(target[0], 1), (target[2], 1), (dict(target[0], TENUR="2"), 100)]
    draw = pilot.single_adult_backoff
    outputs = draw(templates, bank, size=7, count=10, rng=np.random.default_rng(1))
    assert len(outputs) == 5
    for index, group in outputs.items():
        assert 0 <= index < 10 and len(group) == 7
        assert sum(r["AGEGRP"] == "9" for r in group) == 1
        assert all(r["household_size"] == "7" and r["TENUR"] == "1" for r in group)
    assert not draw(templates, bank[:1], size=7, count=10, rng=np.random.default_rng(1))
    templates[("7", "1")].append(tuple(slots + [(0, "child")] * 2))
    assert not draw(templates, bank, size=7, count=10, rng=np.random.default_rng(1))


def test_single_adult_backoff_does_not_use_teen_only_or_renter_templates():
    target = _owner_group(6)
    templates = {
        ("5", "1"): [tuple([(0, "child")] * 4 + [(1, "other")])],
        ("5", "2"): [tuple([(0, "child")] * 4 + [(3, "3")])],
    }
    bank = [(r, 1) for r in target]
    assert not pilot.single_adult_backoff(
        templates, bank, size=6, count=20, rng=np.random.default_rng(12)
    )


def test_repeated_profile_conditioning_keeps_degree_and_income_signals_soft():
    group = _owner_group()
    group[1] = group[0].copy()
    other = [dict(x, HH_ID="b", HDGREE="7") for x in group]
    choices = [
        (dict(group[0], TOTINC=v, HDGREE=d), 1)
        for d in ("5", "7")
        for v in ("41000", "180000")
    ]
    model = pilot.OwnerComposition(
        group + other, choices, _OWNER_FIELDS, condition_repeats=True
    )
    rng = np.random.default_rng(13)
    draws = [model.draw(group, rng) for _ in range(500)]
    assert 400 < sum(len(x) == 1 for x in draws) < 475
    assert sum(next(iter(x.values()))["TOTINC"] == "41000" for x in draws) > 450
    assert all(len({tuple(v.values()) for v in x.values()}) == len(x) for x in draws)


def test_repeat_preference_leaves_distinct_profiles_unchanged():
    group = _owner_group()
    donor = dict(group[0], GENDER="2")
    records = [dict(group[0], GENDER="2"), *group[1:]]

    def sample(enabled):
        model = pilot.OwnerComposition(
            records, [(donor, 1)], _OWNER_FIELDS, condition_repeats=enabled
        )
        return model.draw(group, np.random.default_rng(1))

    assert sample(False) == sample(True)
    with pytest.raises(ValueError, match="TOTINC"):
        pilot.OwnerComposition(records, [], _OWNER_FIELDS[:-1], condition_repeats=True)


def test_owner_income_terms_center_only_complete_owner_sums():
    terms = pilot.owner_income_terms(
        np.array([True, True, True, False]),
        np.array([-5000, 195000, np.nan, 1_000_000]),
    )
    np.testing.assert_allclose(
        terms, [[-1, 1, 0, 0], [1 / 3, 1 / 3, -2 / 3, 0], [1, 1, 1, 0]]
    )
    targets = pilot.owner_income_targets(
        terms, np.array([0, 6, 0, 0]), np.array([0.1, 0.3, 0.4, 3])
    )
    np.testing.assert_allclose(targets, [-1, -2 / 3, 0.8])


@pytest.mark.parametrize("present", [True, False])
def test_owner_income_terms_handle_empty_support(present):
    terms = pilot.owner_income_terms(np.array([present]), np.array([np.nan]))
    np.testing.assert_equal(terms, [[0], [0], [int(present)]])


def test_owner_income_terms_check_alignment_and_missing_values():
    f = pilot.owner_income_terms
    with pytest.raises(ValueError, match="aligned"):
        f(np.array([True]), np.array([1, 2]))
    with pytest.raises(ValueError, match="finite"):
        f(np.array([True]), np.array([np.inf]))
    with pytest.raises(ValueError, match="non-negative"):
        pilot.owner_income_targets(np.zeros((3, 1)), np.array([0]), np.array([-1]))


@pytest.mark.parametrize(
    ("counts", "expected"),
    [
        ([], []),
        ([0, 1, 3], [0, 1, 3]),
        ([0.25, 0.25], [1, 0]),
        ([1.4, 2.45, 0.35], [1, 3, 0]),
        ([0.6, 0.75, 2.7], [0, 1, 3]),
    ],
)
def test_apportion_counts_preserves_rounded_total(counts, expected):
    actual = pilot.apportion_counts(np.array(counts))
    np.testing.assert_array_equal(actual, expected)
    assert actual.dtype.kind == "i"


@pytest.mark.parametrize("invalid", [[-0.1], [np.inf], [np.nan], [[1.2]], 2])
def test_apportion_counts_rejects_invalid_references(invalid):
    with pytest.raises(ValueError, match="finite nonnegative"):
        pilot.apportion_counts(np.array(invalid))


def test_seven_owner_proposals_start_with_missing_counts_and_keep_inputs():
    counts = np.array([0.0, 1.75, 2.25, 1.0])
    options = np.array([[0, 0], [0, 1], [2, 2], [1, 1]])
    original = options.copy()
    propose = pilot.seven_owner_proposals
    assert propose(counts, options, reserve=0) == {1: 2}
    assert propose(counts, options, reserve=1) == {1: 2, 2: 3}
    assert propose(counts, options) == {1: 2, 2: 3, 3: 2}
    np.testing.assert_array_equal(options, original)


def test_seven_owner_proposals_reduce_excess_without_negative_counts():
    counts = np.array([0.0, 0.1, 1.9])
    options = np.array([[0, 0], [2, 3], [2, 2]])
    assert pilot.seven_owner_proposals(counts, options) == {1: 0, 2: 1}


def test_seven_owner_proposals_leave_discrete_feasibility_to_regional_solver():
    # One is between zero and two, but neither intact option gives one.
    assert pilot.seven_owner_proposals(np.array([1.0]), np.array([[0, 2]])) == {}


@pytest.mark.parametrize(
    "options, reserve",
    [([1], 0), ([[0], [1]], 0), ([[]], 1), ([[-1]], 0), ([[0.5]], 0), ([[1]], -1)],
)
def test_seven_owner_proposals_validate_alternatives(options, reserve):
    with pytest.raises(ValueError, match="alternatives"):
        pilot.seven_owner_proposals(np.array([1.0]), np.array(options), reserve=reserve)


def test_degree_repair_expands_only_with_supported_candidates():
    actual = pilot.degree_repair_candidates(
        np.array([1, 0]), np.array([4, 1, 0, 3]), np.array([0.0, 1.0, 2.0, 0.0, 2.0])
    )
    np.testing.assert_array_equal(actual, [0, 1, 4])


@pytest.mark.parametrize(
    "shortlist, eligible, counts",
    [
        ([0], [1], [1, 2]),
        ([0], [-1, 0], [0]),
        ([0], [0], [1.5]),
        ([0], [0], [8]),
        ([0], [0], [np.nan]),
        ([0], [0, 2], [0]),
    ],
)
def test_degree_repair_rejects_bad_support(shortlist, eligible, counts):
    with pytest.raises(ValueError, match="candidate indices"):
        pilot.degree_repair_candidates(
            np.array(shortlist), np.array(eligible), np.array(counts)
        )


def test_standardized_degree_share_uses_person_weights_and_pools_tail():
    # Three people at 50%, nine at 25%. The raw respondent rate is 2/6.
    share = pilot.standardized_degree_share(
        np.array([1, 2, 4, 5]), np.array([0, 2, 4, 0]), np.array([0, 1, 1, 0])
    )
    assert share == pytest.approx(3.75 / 12)


def test_standardized_degree_share_requires_support():
    with pytest.raises(ValueError, match="No reported education"):
        pilot.standardized_degree_share(
            np.array([2, 4, 5]), np.array([2, 4, 0]), np.array([1, 1, 0]), top_group=5
        )


@pytest.mark.parametrize(
    "row", [(1, 2, 1), (4, 2, 3), (2, 1, -1), (2, 1.5, 1), (0, 0, 0)]
)
def test_standardized_degree_share_validates_counts(row):
    with pytest.raises(ValueError, match="household counts"):
        pilot.standardized_degree_share(*(np.array([n]) for n in row))


def test_owner_references_balance_each_measure_independently():
    refs = pilot.owner_count_references(
        np.array([False, False, True]),
        np.diag([1, 2, 3]),
        np.array([[0.4, 0.3, 0.4], [0.45, 0.3, 0.45]]),
    )
    np.testing.assert_array_equal(refs, [[0, 0, 1, 1], [1, 1, 0, 2]])


@pytest.mark.parametrize(
    ("degrees", "weights"),
    [([0, 0], [1]), ([1, 0, 0], [1]), ([0, 0, 8], [1]), ([0, 0, 2], [-1])],
)
def test_owner_references_reject_inconsistent_candidates(degrees, weights):
    with pytest.raises(ValueError, match="degree"):
        pilot.owner_count_references(
            np.array([True]), np.array(degrees)[:, None], np.array([weights])
        )

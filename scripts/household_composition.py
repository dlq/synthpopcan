"""Offline 2021 household composition studies. These functions never write data."""

from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence

import numpy as np

# Preserve the flat imports used by archived pilot drivers.
if __package__:
    from . import household_exchange, household_search_history
else:
    import household_exchange
    import household_search_history

integer_fit_fixings = household_search_history.integer_fit_fixings
regional_copy_cost = household_search_history.regional_copy_cost
recovery_bounds = household_search_history.recovery_bounds
RecoveryTrial = household_search_history.RecoveryTrial
try_endpoint_recovery = household_search_history.try_endpoint_recovery
SizeFitReference = household_search_history.SizeFitReference
_size_searches = household_search_history._size_searches
try_restricted_integer_fit = household_search_history.try_restricted_integer_fit
ready_for_guarded_search = household_exchange.ready_for_guarded_search
diversify_small_households = household_exchange.diversify_small_households
local_exchange_changes = household_exchange.local_exchange_changes
within_local_limits = household_exchange.within_local_limits
reduce_housing_drift = household_exchange.reduce_housing_drift
choose_local_exchange = household_exchange.choose_local_exchange
search_local_exchange = household_exchange.search_local_exchange
recovery_schedule = household_exchange.recovery_schedule
refine_shared_households = household_exchange.refine_shared_households
select_regional_exchanges = household_exchange.select_regional_exchanges
meets_integer_fit_gap = household_search_history.meets_integer_fit_gap


def draw_member_groups(
    rows: Iterable[dict[str, str]],
    *,
    size: int,
    child_counts: Sequence[int],
    eligible: Callable[[dict[str, str]], bool],
    rng: np.random.Generator,
) -> tuple[list[list[dict[str, str]]], int]:
    """Group whole generated person records from one PR, size and tenure stratum.

    Supply a bounded stream of 2021 hierarchical CART draws. Each count
    specifies the number aged 0–14 in one synthetic household. This pilot
    requires at least one person aged 15+ and never imputes an unknown age.
    """
    if size < 1 or any(not 0 <= count < size for count in child_counts):
        raise ValueError("Each household must have at least one person aged 15+.")
    children = sum(child_counts)
    required = (size * len(child_counts) - children, children)
    pools: tuple[list[dict[str, str]], list[dict[str, str]]] = ([], [])
    consumed = 0
    if len(child_counts) == 0:
        return [], consumed
    for row in rows:
        consumed += 1
        age = row["AGEGRP"]
        if age not in _KNOWN_AGES or not eligible(row):
            continue
        group = int(age in {"1", "2"})
        if len(pools[group]) < required[group]:
            pools[group].append(row)
        if len(pools[0]) == required[0] and len(pools[1]) == required[1]:
            break
    else:
        raise ValueError(
            f"Insufficient eligible size-{size} draws after {consumed} records. "
            f"Still need {required[0] - len(pools[0])} aged 15+ and "
            f"{required[1] - len(pools[1])} under 15. Check stratum support."
        )

    households = []
    for count in child_counts:
        flags = [1] * count + [0] * (size - count)
        rng.shuffle(flags)
        households.append([pools[group].pop() for group in flags])
    return households, consumed


_KNOWN_AGES = frozenset(str(code) for code in range(1, 14))


def member_slot(row: dict[str, str]) -> tuple[int, str] | None:
    """2021 age band and partnership report, with no inferred relationships."""
    age = row["AGEGRP"]
    if age not in _KNOWN_AGES:
        return None
    if age in {"1", "2"}:
        return (0, "child")
    status = row["MARSTH"]
    if status not in {"1", "2", "3", "4"}:
        return None
    code = int(age)
    band = 1 if code == 3 else 2 if code <= 8 else 3 if code <= 11 else 4
    return (band, status if status in {"2", "3"} else "other")


_Slot = tuple[int, str]
_Outcome = tuple[dict[str, str], float]
_Profile = tuple[str, ...]


def _profile(row: dict[str, str], fields: Sequence[str]) -> _Profile:
    return tuple(row[name] for name in fields)


def _supported_outcomes(
    outcomes: Iterable[_Outcome],
) -> Iterator[tuple[_Slot, _Outcome]]:
    """Keep eligible CART draws in leaf order for template and repeat sampling."""
    for row, weight in outcomes:
        if not np.isfinite(weight) or weight < 0:
            raise ValueError("Expected finite non-negative CART weights.")
        slot = member_slot(row)
        if slot is not None and weight > 0:
            yield slot, (row, weight)


def draw_joint_groups(
    templates: Iterable[Sequence[tuple[int, str]]],
    outcomes: Iterable[tuple[dict[str, str], float]],
    *,
    size: int,
    count: int,
    rng: np.random.Generator,
) -> tuple[list[list[dict[str, str]]], int]:
    """Draw compositions first, then whole eligible CART outcomes per slot.

    Supply one size and tenure stratum. Repeated templates carry empirical
    frequency. Report unsupported templates excluded before sampling.
    """
    pools: dict[_Slot, list[_Outcome]] = {}
    for slot, outcome in _supported_outcomes(outcomes):
        pools.setdefault(slot, []).append(outcome)
    supported = []
    excluded = 0
    for template in templates:
        if len(template) != size or not any(band for band, _ in template):
            raise ValueError("Check template size and presence of a member aged 15+.")
        if all(slot in pools for slot in template):
            supported.append(template)
        else:
            excluded += 1
    if not supported:
        raise ValueError(
            f"No supported size-{size} templates. Check CART slot coverage."
        )
    selected = [supported[i] for i in rng.integers(len(supported), size=count)]
    slots = [slot for template in selected for slot in template]
    draws = {}
    for slot, needed in sorted(Counter(slots).items()):
        choices = pools[slot]
        weights = np.array([weight for _, weight in choices], dtype=float)
        indices = rng.choice(len(choices), size=needed, p=weights / weights.sum())
        draws[slot] = [choices[i][0].copy() for i in indices]
    groups = [[draws[slot].pop() for slot in template] for template in selected]
    for members in groups:
        rng.shuffle(members)
    return groups, excluded


def _check_owner_fields(fields: Sequence[str]) -> None:
    required = {"AGEGRP", "MARSTH", "GENDER", "HDGREE"}
    if (
        len(set(fields)) != len(fields)
        or not required.issubset(fields)
        or set(fields)
        & {
            "HH_ID",
            "PP_ID",
            "CF_ID",
            "EF_ID",
            "PR",
            "TENUR",
            "household_size",
            "synthetic_person_id",
            "synthetic_household_id",
        }
    ):
        raise ValueError("Supply raw person fields including gender and education.")


def _known_owner_traits(row: dict[str, str]) -> bool:
    return row["GENDER"] in {"1", "2"} and row["HDGREE"] in set("12345678")


_OwnerPool = dict[_Slot, list[tuple[int, _Profile, _Outcome]]]


def _owner_pool(
    outcomes: Iterable[_Outcome], size: int, fields: Sequence[str]
) -> _OwnerPool:
    """Rank eligible owners by distance from the requested household size."""
    pools: _OwnerPool = {}
    provinces: set[str] = set()
    for slot, (row, weight) in _supported_outcomes(outcomes):
        provinces.add(row["PR"])
        if (
            len(provinces) != 1
            or row["TENUR"] != "1"
            or row["household_size"] not in {"5", "6", "7"}
        ):
            raise ValueError("Use one province and only size 5–7 owner profiles.")
        distance = abs(int(row["household_size"]) - size)
        if (not slot[0] and distance) or (slot[0] and not _known_owner_traits(row)):
            continue
        key = _profile(row, fields)
        donor = dict(zip(fields, key, strict=True))
        donor.update(PR=row["PR"], TENUR="1", household_size=str(size))
        pools.setdefault(slot, []).append((distance, key, (donor, weight)))
    return pools


def _draw_owner_template(
    template: Sequence[_Slot], pools: _OwnerPool, rng: np.random.Generator
) -> list[dict[str, str]]:
    """Use exact-size children and the closest available distinct adults."""
    used: set[_Profile] = set()
    group = []
    for slot in template:
        available = [entry for entry in pools[slot] if entry[1] not in used]
        nearest = min(d for d, _, _ in available)
        choices = [entry for entry in available if entry[0] == nearest]
        weights = np.array([w for _, _, (_, w) in choices], float)
        _, key, (donor, _) = choices[
            int(rng.choice(len(choices), p=weights / weights.sum()))
        ]
        if slot[0]:
            used.add(key)
        group.append(donor.copy())
    rng.shuffle(group)
    return group


def _supported_owner_templates(
    missing: Iterable[Sequence[_Slot]],
    size: int,
    pools: _OwnerPool,
) -> tuple[list[Sequence[_Slot]], int]:
    """Use the same distinct-adult and exact-size child checks at both stages."""
    capacity = {slot: len({key for _, key, _ in pool}) for slot, pool in pools.items()}
    recovered: list[Sequence[_Slot]] = []
    excluded = 0
    for template in missing:
        if len(template) != size or not any(band for band, _ in template):
            raise ValueError("Check template size and presence of a member aged 15+.")
        if all(
            capacity.get(slot, 0) >= (n if slot[0] else 1)
            for slot, n in Counter(template).items()
        ):
            recovered.append(template)
        else:
            excluded += 1
    return recovered, excluded


def apportion_template_draws(
    mass: Mapping[tuple[str, str], float],
    exact: Mapping[tuple[str, str], Sequence[Sequence[_Slot]]],
    templates: Mapping[tuple[str, str], Sequence[Sequence[_Slot]]],
    owners: Sequence[_Outcome],
    *,
    count: int,
    profile_fields: Sequence[str],
) -> dict[tuple[str, str], int]:
    """Check owner recovery before discarding a size and tenure's CART mass.

    Key each input by (size, tenure). Supply exact layouts already checked
    for distinct adult support and all original training layouts. Retain the
    mass once if any layout is drawable. For a positive count without exact
    support, use recover_owner_templates with supported_count=0 for all draws.
    """
    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        raise ValueError("Supply a nonnegative whole draw count.")
    weights = np.array(list(mass.values()), dtype=float)
    if (
        mass.keys() != exact.keys()
        or not np.isfinite(weights).all()
        or (weights < 0).any()
    ):
        raise ValueError("Align finite nonnegative household mass and exact support.")
    _check_owner_fields(profile_fields)
    for i, key in enumerate(mass):
        if exact[key] or not weights[i]:
            continue
        size, tenure = key
        if tenure == "1" and size in {"5", "6", "7"} and templates.get(key):
            pool = _owner_pool(owners, int(size), profile_fields)
            possible, _ = _supported_owner_templates(templates[key], int(size), pool)
            if possible:
                continue
        weights[i] = 0
    if not weights.any():
        raise ValueError("No household mass has supported composition templates.")
    draws = apportion_counts(weights / weights.sum() * count)
    return dict(zip(mass, map(int, draws), strict=True))


def recover_owner_templates(
    missing: Iterable[Sequence[_Slot]],
    outcomes: Iterable[_Outcome],
    *,
    size: int,
    count: int,
    supported_count: int,
    profile_fields: Sequence[str],
    rng: np.random.Generator,
) -> tuple[dict[int, list[dict[str, str]]], int]:
    """Restore exact-size templates that the full owner bank can supply.

    Pass templates excluded by the exact-size draw and the count it kept,
    including repeats in both. Use only eligible CART outcomes from one
    province. As in OwnerComposition, adult slots can use sizes 5–7.
    Select replacement positions in proportion to recovered template mass.
    Return those groups and the number of templates still unsupported.
    """
    if size not in (5, 6, 7) or count < 0 or supported_count < 0:
        raise ValueError("Supply size 5–7 and nonnegative draw and template counts.")
    _check_owner_fields(profile_fields)
    pools = _owner_pool(outcomes, size, profile_fields)
    recovered, excluded = _supported_owner_templates(missing, size, pools)
    if not recovered:
        return {}, excluded
    share = len(recovered) / (supported_count + len(recovered))
    positions = np.flatnonzero(rng.random(count) < share)
    indices = rng.integers(len(recovered), size=len(positions))
    groups = {
        int(i): _draw_owner_template(recovered[j], pools, rng)
        for i, j in zip(positions, indices, strict=True)
    }
    return groups, excluded


def composition_templates(
    rows: Iterable[dict[str, str]],
) -> tuple[dict[tuple[str, str], list[tuple[tuple[int, str], ...]]], int]:
    """Learn anonymous 2021 compositions from complete households in one province.

    Split source household IDs before calling. Only the slot fields must be
    known. No other attributes or source identifiers enter the templates.
    """
    members: dict[str, list[tuple[int, str] | None]] = {}
    tenures: dict[str, str] = {}
    province = None
    for row in rows:
        household = row["HH_ID"]
        if not household:
            raise ValueError("A household ID is required to learn compositions.")
        if province is None:
            province = row["PR"]
        if row["PR"] != province:
            raise ValueError("Learn composition templates separately by province.")
        if tenures.setdefault(household, row["TENUR"]) != row["TENUR"]:
            raise ValueError("Tenure differs within a source household.")
        members.setdefault(household, []).append(member_slot(row))

    templates: dict[tuple[str, str], list[tuple[tuple[int, str], ...]]] = {}
    excluded = 0
    for household, slots in members.items():
        known = tuple(sorted(slot for slot in slots if slot is not None))
        if len(known) != len(slots) or not any(band for band, _ in known):
            excluded += 1
            continue
        key = (str(len(slots)), tenures[household])
        templates.setdefault(key, []).append(known)
    return templates, excluded


def resample_repeated_adults(
    groups: Iterable[list[dict[str, str]]],
    outcomes: Iterable[tuple[dict[str, str], float]],
    *,
    profile_fields: Sequence[str],
    rng: np.random.Generator,
) -> tuple[int, int]:
    """Replace repeated 15+ profiles in place before attaching synthetic IDs.

    Use the same eligible CART leaf as the original draw. Keep the first draw
    for each profile and condition subsequent draws on unused profiles in
    the same slot. Return replacements and unavoidable additional copies.
    """
    if not {"AGEGRP", "MARSTH"}.issubset(profile_fields):
        raise ValueError("Profile fields must include AGEGRP and MARSTH.")

    pools: dict[_Slot, list[tuple[_Profile, dict[str, str], float]]] = {}
    for slot, (row, weight) in _supported_outcomes(outcomes):
        if slot[0]:
            pools.setdefault(slot, []).append(
                (_profile(row, profile_fields), row, weight)
            )
    replaced = exhausted = 0
    for group in groups:
        seen: set[tuple[str, ...]] = set()
        for i, row in enumerate(group):
            slot = member_slot(row)
            if slot is None:
                raise ValueError(
                    "Expected known age and eligible status for each member."
                )
            if not slot[0]:
                continue
            profile = _profile(row, profile_fields)
            if profile in seen:
                options = [
                    entry for entry in pools.get(slot, []) if entry[0] not in seen
                ]
                if not options:
                    exhausted += 1
                    continue
                weights = np.array([entry[2] for entry in options], dtype=float)
                profile, replacement, _ = options[
                    rng.choice(len(options), p=weights / weights.sum())
                ]
                group[i] = replacement.copy()
                replaced += 1
            seen.add(profile)
    return replaced, exhausted


def _education_income_penalty(
    target: dict[str, str],
    donor: dict[str, str],
    *,
    education_scale: float = 1.0,
    degree_scale: float = 1.0,
    income_scale: float = 1.0,
) -> float:
    """Negative log weight adjustment for a complete 2021 donor profile."""
    a, b = target["HDGREE"], donor["HDGREE"]
    penalty = 0.0
    known = frozenset("12345678")
    if a in known and b in known:
        penalty += education_scale * (a != b)
        penalty += 2.0 * degree_scale * ((a in {"7", "8"}) != (b in {"7", "8"}))

    def income(row: dict[str, str]) -> int | None:
        value = row["TOTINC"]
        if not value:
            return None
        amount = int(value)
        return (
            amount if abs(amount) != 88_888_888 and abs(amount) < 99_999_999 else None
        )

    left, right = income(target), income(donor)
    if left is not None and right is not None:
        penalty += income_scale * min(abs(left - right) / 15000, 10)
    elif left is not None or right is not None:
        penalty += 2 * income_scale
    return penalty


def _capped_probabilities(weights: np.ndarray, cap: float) -> np.ndarray:
    """Redistribute excess mass proportionally, relaxing to uniform if necessary."""
    if cap * len(weights) <= 1:
        return np.full(len(weights), 1 / len(weights))
    result = np.zeros_like(weights, dtype=float)
    free = np.ones(len(weights), dtype=bool)
    while free.any():
        result[free] = weights[free] / weights[free].sum() * (1 - result[~free].sum())
        saturated = free & (result > cap)
        if not saturated.any():
            break
        result[saturated] = cap
        free[saturated] = False
    return result


def _repeated_adults(
    group: Sequence[dict[str, str]], fields: Sequence[str]
) -> tuple[set[_Profile], list[int]]:
    """Reserve all distinct profiles before replacing the second and later copies."""
    used: set[_Profile] = set()
    repeats = []
    for i, row in enumerate(group):
        slot = member_slot(row)
        if slot is None or not slot[0]:
            continue
        profile = _profile(row, fields)
        if profile in used:
            repeats.append(i)
        used.add(profile)
    return used, repeats


def _adjacent_pool(
    group: Sequence[dict[str, str]], outcomes: Iterable[_Outcome]
) -> list[tuple[int, dict[str, str], float]]:
    size = len(group)
    province, tenure = group[0]["PR"], group[0]["TENUR"]
    nearby = []
    for row, weight in outcomes:
        if not np.isfinite(weight) or weight < 0:
            raise ValueError("Expected finite non-negative CART weights.")
        n = int(row["household_size"])
        if (
            weight
            and 5 <= n <= 7
            and abs(n - size) == 1
            and row["PR"] == province
            and row["TENUR"] == tenure
        ):
            nearby.append((n, row, weight))
    return nearby


def _adjacent_choices(
    original: dict[str, str],
    nearby: Sequence[tuple[int, dict[str, str], float]],
    fields: Sequence[str],
    used: set[_Profile],
    rng: np.random.Generator,
    *,
    pool_profiles: bool,
) -> list[_Outcome]:
    """Choose a supported size uniformly before weighting its remaining donors."""
    options: dict[int, list[_Outcome]] = {}
    for n, row, weight in nearby:
        if (
            row["AGEGRP"] == original["AGEGRP"]
            and row["MARSTH"] == original["MARSTH"]
            and _profile(row, fields) not in used
        ):
            options.setdefault(n, []).append((row, weight))
    if not options:
        return []
    choices = options[int(rng.choice(sorted(options)))]
    if not pool_profiles:
        return choices
    # The cap applies to each distinct profile, even across repeated CART outcomes.
    pooled: dict[_Profile, _Outcome] = {}
    for donor, weight in choices:
        profile = _profile(donor, fields)
        pooled[profile] = donor, weight + pooled.get(profile, (donor, 0.0))[1]
    return list(pooled.values())


def borrow_adjacent_profiles(
    group: Sequence[dict[str, str]],
    outcomes: Iterable[tuple[dict[str, str], float]],
    *,
    profile_fields: Sequence[str],
    rng: np.random.Generator,
    condition_education_income: bool = False,
    penalty_scale: float = 1.0,
    probability_cap: float = 1.0,
    education_scale: float | None = None,
    degree_scale: float | None = None,
    income_scale: float | None = None,
) -> dict[int, dict[str, str]]:
    """Return replacement person fields for repeats after exact-size exhaustion.

    Supply eligible 2021 CART outcomes with conditioning fields attached.
    Keep all existing distinct profiles. Give each supported adjacent size
    equal mass, then use the leaf's relative weights among unused matches.
    Optionally downweight differences in education and income within each size.
    Each scale defaults to penalty_scale. Degree crossings incur both the
    detailed education mismatch and the additional degree penalty.
    The probability cap applies per distinct profile within the selected
    size on each draw. If support is too small, draw uniformly instead.
    Never transfer household fields, IDs or derived values.
    """
    education = penalty_scale if education_scale is None else education_scale
    degree = penalty_scale if degree_scale is None else degree_scale
    income = penalty_scale if income_scale is None else income_scale
    if (
        not all(0 <= scale <= 1 for scale in (penalty_scale, education, degree, income))
        or not 0 < probability_cap <= 1
    ):
        raise ValueError(
            "Expected penalty scale in [0, 1] and probability cap in (0, 1]."
        )
    fields = set(profile_fields)
    if not {"AGEGRP", "MARSTH"} <= fields or fields & {
        "PR",
        "TENUR",
        "household_size",
        "synthetic_person_id",
        "synthetic_household_id",
    }:
        raise ValueError("Use raw person fields including AGEGRP and MARSTH only.")

    size = len(group)
    if size not in (5, 6, 7):
        return {}
    province, tenure = group[0]["PR"], group[0]["TENUR"]
    if any(
        (row["PR"], row["TENUR"], row["household_size"])
        != (province, tenure, str(size))
        for row in group
    ):
        raise ValueError("Expected one complete household with consistent conditions.")
    used, repeats = _repeated_adults(group, profile_fields)
    if not repeats:
        return {}
    nearby = _adjacent_pool(group, outcomes)
    replacements = {}
    for i in repeats:
        choices = _adjacent_choices(
            group[i],
            nearby,
            profile_fields,
            used,
            rng,
            pool_profiles=probability_cap < 1,
        )
        if not choices:
            continue
        weights = np.array([w for _, w in choices], dtype=float)
        if condition_education_income:
            weights *= np.exp(
                [
                    -_education_income_penalty(
                        group[i],
                        donor,
                        education_scale=education,
                        degree_scale=degree,
                        income_scale=income,
                    )
                    for donor, _ in choices
                ]
            )
        selected = choices[
            rng.choice(len(choices), p=_capped_probabilities(weights, probability_cap))
        ][0]
        used.add(_profile(selected, profile_fields))
        replacements[i] = {name: selected[name] for name in profile_fields}
    return replacements


_Trait = tuple[str, bool | None]
_Pattern = tuple[_Trait, ...]


def _owner_pattern(
    home: Sequence[dict[str, str]], *, education: bool
) -> tuple[tuple[_Slot, ...], _Pattern] | None:
    """Exclude incomplete rosters while retaining unknown degrees as missing."""
    if len(home) not in (5, 6, 7):
        return None
    members: list[tuple[_Slot, _Trait]] = []
    for row in home:
        slot = member_slot(row)
        if slot is None:
            return None
        if not slot[0]:
            continue
        if row["GENDER"] not in {"1", "2"}:
            return None
        degree = (
            row["HDGREE"] in {"7", "8"}
            if education and row["HDGREE"] in set("12345678")
            else None
        )
        members.append((slot, (row["GENDER"], degree)))
    if not members:
        return None
    members.sort(key=lambda x: x[0])
    return tuple(x[0] for x in members), tuple(x[1] for x in members)


def _owner_patterns(
    records: Iterable[dict[str, str]], *, education: bool
) -> dict[int, list[tuple[int, tuple[_Slot, ...], _Pattern]]]:
    """Group complete training patterns by adult count, retaining frequencies."""
    patterns: dict[int, list[tuple[int, tuple[_Slot, ...], _Pattern]]] = {}
    homes: dict[str, list[dict[str, str]]] = {}
    for row in records:
        if row["PR"] != "24" or row["TENUR"] != "1" or not row["HH_ID"]:
            raise ValueError("Expected identified Québec owner households.")
        homes.setdefault(row["HH_ID"], []).append(row)
    for home in homes.values():
        pattern = _owner_pattern(home, education=education)
        if pattern is not None:
            slots, traits = pattern
            patterns.setdefault(len(slots), []).append((len(home), slots, traits))
    return patterns


class OwnerComposition:
    """Offline 2021 Québec pilot for owner households of five to seven.

    Learn anonymous patterns of gender and degree attainment by adult slot.
    Supply only the training households and their eligible person outcomes.
    """

    def __init__(
        self,
        records: Iterable[dict[str, str]],
        outcomes: Iterable[tuple[dict[str, str], float]],
        profile_fields: Sequence[str],
        *,
        education: bool = True,
        condition_repeats: bool = False,
    ) -> None:
        self.condition_repeats = condition_repeats
        if condition_repeats and "TOTINC" not in profile_fields:
            raise ValueError("Include TOTINC to condition repeated profiles.")
        self.education = education
        self.fields = tuple(profile_fields)
        _check_owner_fields(self.fields)
        self.patterns = _owner_patterns(records, education=education)
        self.pools: dict[_Slot, list[tuple[int, dict[str, str], float, _Profile]]] = {}
        for row, w in outcomes:
            if not np.isfinite(w) or w < 0:
                raise ValueError("Expected finite non-negative weights.")
            slot = member_slot(row)
            if (
                not w
                or not slot
                or not slot[0]
                or row["PR"] != "24"
                or row["TENUR"] != "1"
                or row["household_size"] not in {"5", "6", "7"}
            ):
                continue
            if _known_owner_traits(row):
                self.pools.setdefault(slot, []).append(
                    (int(row["household_size"]), row, w, self._key(row))
                )
        self.cache: dict[tuple[int, tuple[_Slot, ...]], list[_Pattern]] = {}
        self.stats: Counter[str] = Counter()

    def _key(self, row: dict[str, str]) -> _Profile:
        return _profile(row, self.fields)

    def _patterns(self, size: int, slots: tuple[_Slot, ...]) -> list[_Pattern]:
        key = (size, slots)
        if key not in self.cache:
            best = None
            found = []
            for n, roles, pattern in self.patterns.get(len(slots), []):
                if abs(n - size) > 1:
                    continue
                # Prefer complete credentials. Use gender alone if no complete
                # pattern exists at this adult count in the local size window.
                cost = (
                    any(d is None for _, d in pattern),
                    2 * abs(n - size)
                    + sum(
                        abs(a - b) + (s != t)
                        for (a, s), (b, t) in zip(slots, roles, strict=True)
                    ),
                )
                if best is None or cost < best:
                    found = []
                    best = cost
                if cost == best:
                    found.append(pattern)
            self.cache[key] = found
        return self.cache[key]

    def _choose_pattern(
        self,
        group: Sequence[dict[str, str]],
        adults: list[tuple[_Slot, int]],
        choices: list[_Pattern],
        rng: np.random.Generator,
    ) -> tuple[_Pattern, set[int]]:
        """Sample a household pattern and flag adult positions for donor conditioning."""
        repeated: set[int] = set()
        if self.condition_repeats:
            counts = Counter(self._key(group[i]) for _, i in adults)
            repeated = {
                j for j, (_, i) in enumerate(adults) if counts[self._key(group[i])] > 1
            }
        if repeated and len(choices) > 1:
            # Retain the degree signal shared by copies without requiring
            # an exact match or fabricating a new household pattern.
            mismatch = np.array(
                [
                    sum(
                        pattern[j][1] is not None
                        and pattern[j][1]
                        != (group[adults[j][1]]["HDGREE"] in {"7", "8"})
                        for j in repeated
                    )
                    for pattern in choices
                ]
            )
            mass = np.exp(-2 * mismatch / len(repeated))
            targets = choices[int(rng.choice(len(choices), p=mass / mass.sum()))]
        else:
            targets = choices[int(rng.integers(len(choices)))]
        if self.education and any(d is None for _, d in targets):
            self.stats["partial_pattern"] += 1
        return targets, repeated

    def _best_donors(
        self,
        slot: _Slot,
        size: int,
        original: dict[str, str],
        target: _Trait,
        used: set[_Profile],
    ) -> list[tuple[dict[str, str], float, _Profile]]:
        """Keep all unused profiles tied at the best rank, in leaf order."""
        gender, degree = target
        best = None
        donors = []
        for n, row, w, k in self.pools.get(slot, []):
            if k in used:
                continue
            # Rank by priority. Try the other end of the 5–7 range
            # only when no unused local or adjacent profile remains.
            cost = (
                abs(n - size) > 1,
                row["GENDER"] != gender,
                degree is not None and ((row["HDGREE"] in {"7", "8"}) != degree),
                n != size,
                row["MARSTH"] != original["MARSTH"],
                row["AGEGRP"] != original["AGEGRP"],
            )
            if best is None or cost < best:
                donors = []
                best = cost
            if cost == best:
                donors.append((row, w, k))
        return donors

    def draw(
        self, group: Sequence[dict[str, str]], rng: np.random.Generator
    ) -> dict[int, dict[str, str]]:
        """Return replacements only. Preserve child records and adult slot counts."""
        size = len(group)
        if size not in (5, 6, 7) or any(
            (r["PR"], r["TENUR"], r["household_size"]) != ("24", "1", str(size))
            for r in group
        ):
            raise ValueError("Supply one complete Québec owner household of size 5–7.")
        adults = []
        for i, row in enumerate(group):
            slot = member_slot(row)
            if slot is None:
                raise ValueError("Expected known household member slots.")
            if slot[0]:
                adults.append((slot, i))
        rng.shuffle(adults)
        adults.sort(key=lambda x: x[0])
        choices = self._patterns(size, tuple(x[0] for x in adults))
        if not choices:
            self.stats["unsupported_pattern"] += 1
            return {}
        targets, repeated = self._choose_pattern(group, adults, choices, rng)
        used = set()
        result = {}
        for j, ((slot, i), (gender, degree)) in enumerate(
            zip(adults, targets, strict=True)
        ):
            original = group[i]
            profile = self._key(original)
            if (
                profile not in used
                and original["GENDER"] == gender
                and (degree is None or (original["HDGREE"] in {"7", "8"}) == degree)
            ):
                used.add(profile)
                continue
            donors = self._best_donors(slot, size, original, (gender, degree), used)
            if not donors:
                self.stats["unsupported_slot"] += 1
                used.add(profile)
                continue
            weights = np.array([v[1] for v in donors], float)
            if j in repeated:
                weights *= np.exp(
                    [
                        -_education_income_penalty(
                            original,
                            donor,
                            education_scale=0.35,
                            degree_scale=1,
                            income_scale=0.35,
                        )
                        for donor, _, _ in donors
                    ]
                )
            chosen, _, k = donors[
                int(rng.choice(len(donors), p=weights / weights.sum()))
            ]
            used.add(k)
            distance = abs(int(chosen["household_size"]) - size)
            self.stats["adjacent"] += int(distance == 1)
            self.stats["distance_two"] += int(distance == 2)
            self.stats["gender_miss"] += int(chosen["GENDER"] != gender)
            self.stats["degree_miss"] += int(
                degree is not None and ((chosen["HDGREE"] in {"7", "8"}) != degree)
            )
            result[i] = dict(zip(self.fields, k, strict=True))
        return result


def single_adult_backoff(
    templates: dict[tuple[str, str], list[tuple[tuple[int, str], ...]]],
    outcomes: Sequence[tuple[dict[str, str], float]],
    *,
    size: int,
    count: int,
    rng: np.random.Generator,
) -> dict[int, list[dict[str, str]]]:
    """Pool single-adult owner patterns only when absent at the target size.

    Use stochastic rounding of the pooled training frequency. Draw every
    member from the target size's eligible outcomes. Only adults aged 20+
    can provide the sole adult slot. Return candidate positions to replace.
    """
    if size not in (5, 6, 7) or count < 0:
        raise ValueError("Expected size 5–7 and a non-negative count.")
    patterns = []
    total = 0
    for n in ("5", "6", "7"):
        for slots in templates.get((n, "1"), []):
            total += 1
            adults = [s for s in slots if s[0]]
            if len(adults) == 1 and adults[0][0] >= 2:
                if int(n) == size:
                    return {}
                patterns.append(tuple([(0, "child")] * (size - 1) + adults))
    if not patterns or not count:
        return {}
    bank = [
        (r, w)
        for r, w in outcomes
        if r["PR"] == "24" and r["TENUR"] == "1" and r["household_size"] == str(size)
    ]
    support = {member_slot(r) for r, w in bank if w > 0}
    eligible = [t for t in patterns if support.issuperset(t)]
    if not eligible:
        return {}
    needed = int(count * len(patterns) / total + rng.random())
    if not needed:
        return {}
    positions = rng.choice(count, size=needed, replace=False)
    draws, _ = draw_joint_groups(eligible, bank, size=size, count=needed, rng=rng)
    return {int(i): g for i, g in zip(positions, draws, strict=True)}


def owner_income_terms(
    seven_person_owners: np.ndarray, summed_income: np.ndarray
) -> np.ndarray:
    """Return centered income, coverage and count rows for the offline pilot.

    Pass one flag and one complete income sum per candidate. Use NaN when
    any member aged 15+ lacks usable income. Dollar units are $100,000.
    Empty support produces zero income and coverage rows.
    """
    owners = np.asarray(seven_person_owners)
    income = np.asarray(summed_income, dtype=float)
    if owners.dtype != bool or owners.ndim != 1 or owners.shape != income.shape:
        raise ValueError("Supply aligned vectors of owner flags and income sums.")
    if np.isinf(income).any():
        raise ValueError("Use finite income sums or NaN for incomplete households.")
    complete = owners & np.isfinite(income)
    centered = np.zeros(len(owners))
    coverage = np.zeros(len(owners))
    if complete.any():
        centered[complete] = (income[complete] - income[complete].mean()) / 100_000
        coverage[owners] = (
            complete[owners].astype(float) - complete.sum() / owners.sum()
        )
    return np.stack([centered, coverage, owners])


def owner_income_targets(
    terms: np.ndarray, usage: np.ndarray, fractional: np.ndarray
) -> np.ndarray:
    """Soft objectives for one area in a three-area allocation batch.

    Carry one third of prior regional imbalance, clipped to one unit.
    Keep the area's fractional count as a separate soft reference.
    """
    if (
        terms.ndim != 2
        or terms.shape[0] != 3
        or usage.shape != (terms.shape[1],)
        or fractional.shape != usage.shape
    ):
        raise ValueError("Align three objective rows with both candidate vectors.")
    if (
        not all(np.isfinite(v).all() for v in (terms, usage, fractional))
        or np.any(usage < 0)
        or np.any(fractional < 0)
    ):
        raise ValueError("Use finite terms and finite non-negative candidate weights.")
    carry = np.clip(terms[:2] @ usage / 3, -1.0, 1.0)
    return np.r_[-carry, terms[2] @ fractional]


def apportion_counts(values: np.ndarray) -> np.ndarray:
    """Round fractional area counts to their nearest regional total, ties up.

    Supply areas in stable geographic order to break equal remainders.
    These are soft selection references for the offline pilot only.
    """
    counts = np.asarray(values, dtype=float)
    if counts.ndim != 1 or not np.isfinite(counts).all() or (counts < 0).any():
        raise ValueError("Expected a vector of finite nonnegative counts")
    base = np.floor(counts).astype(np.int64)
    extra = int(np.floor(counts.sum() + 0.5)) - int(base.sum())
    order = np.argsort(base - counts, kind="stable")
    base[order[:extra]] += 1
    return base


def seven_owner_proposals(
    fractional: np.ndarray,
    options: np.ndarray,
    *,
    reserve: int = 4,
) -> dict[int, int]:
    """Shortlist extra seven-person owner fits for the offline regional pilot.

    Each row holds counts from the available intact municipal fits. Supply
    fractional counts in stable area order. Return area indices and counts to
    try in additional fits only. Never edit the source targets or existing
    fits. Reserve counts are spare units in case proposed fits fail.
    The range ignores copy limits and discrete gaps, so an empty
    result does not establish feasibility. Recheck the full regional solve.
    """
    target = apportion_counts(fractional)
    values = np.asarray(fractional, dtype=float)
    if (
        options.ndim != 2
        or options.shape[0] != values.size
        or not options.shape[1]
        or options.dtype.kind not in "iu"
        or (options < 0).any()
        or not isinstance(reserve, int)
        or reserve < 0
    ):
        raise ValueError(
            "Align nonnegative integer alternatives and use a nonnegative reserve."
        )
    total = int(target.sum())
    low = options.min(axis=1).astype(np.int64)
    high = options.max(axis=1).astype(np.int64)
    if int(low.sum()) <= total <= int(high.sum()):
        return {}
    direction = 1 if high.sum() < total else -1
    edge = high if direction == 1 else low
    gap = abs(total - int(edge.sum()))
    # Prefer areas missing the apportioned count. For backups, choose the
    # smallest increase in absolute error from the fractional count.
    proposals = edge + direction * np.maximum(1, direction * (target - edge))
    cost = np.abs(proposals - values) - np.abs(edge - values)
    ranked = np.argsort(cost, kind="stable")
    result = {}
    for i in ranked:
        if proposals[i] < 0 or (direction == 1 and values[i] == 0):
            continue
        result[int(i)] = int(proposals[i])
        gap -= abs(int(proposals[i] - edge[i]))
        if gap <= -reserve:
            break
    return result


def degree_repair_candidates(
    shortlist: np.ndarray, eligible: np.ndarray, seven_owner_degrees: np.ndarray
) -> np.ndarray:
    """Include rare eligible seven-person owners in a degree repair fit.

    Supply index vectors, with eligibility already restricted to positive
    weight, remaining copies and supported households. The degree row
    counts holders for seven-person owners and is zero elsewhere.
    """
    degrees = np.asarray(seven_owner_degrees)
    if (
        degrees.ndim != 1
        or degrees.dtype.kind not in "iuf"
        or not np.isfinite(degrees).all()
        or (degrees != np.floor(degrees)).any()
        or (degrees < 0).any()
        or (degrees > 7).any()
        or any(
            ids.ndim != 1
            or ids.dtype.kind not in "iu"
            or (ids < 0).any()
            or (ids >= degrees.size).any()
            for ids in (shortlist, eligible)
        )
        or not np.isin(shortlist, eligible).all()
    ):
        raise ValueError(
            "Check eligible candidate indices and seven-person degree counts."
        )
    rare = eligible[degrees[eligible] > 0]
    return np.union1d(shortlist.astype(np.intp), rare.astype(np.intp))


def standardized_degree_share(
    members: np.ndarray,
    reported: np.ndarray,
    degrees: np.ndarray,
    *,
    top_group: int = 4,
) -> float:
    """Estimate a sensitivity scenario among members aged 15+ of one size.

    Each row describes one household. Pool one and two eligible members
    together and top-code at top_group. Assume the degree rate among
    respondents also applies to nonrespondents within each group.
    """
    data = np.asarray([members, reported, degrees], dtype=float)
    if (
        data.ndim != 2
        or not data.shape[1]
        or not np.isfinite(data).all()
        or (data != np.floor(data)).any()
        or (data[0] < 1).any()
        or (data[2] < 0).any()
        or (np.diff(data, axis=0) > 0).any()
        or top_group < 3
    ):
        raise ValueError(
            "Expected household counts with 0 <= degrees <= reported <= members and positive membership, and top_group >= 3"
        )
    groups = np.clip(data[0], 2, top_group)
    total = 0.0
    for group in np.unique(groups):
        people, known, holders = data[:, groups == group].sum(axis=1)
        if not known:
            raise ValueError("No reported education for an occupied group")
        total += people * holders / known
    return float(total / data[0].sum())


def owner_count_references(
    seven_person_owners: np.ndarray,
    degree_counts: np.ndarray,
    fractional_weights: np.ndarray,
) -> np.ndarray:
    """Balance regional totals separately for size seven and three degree rows.

    Inputs share candidate order. Supply degree-holder counts among owner
    households by size (5, 6, 7) and one weight row per sorted municipality.
    Returns four soft references per area. Joint feasibility is not assumed.
    """
    flags = np.asarray(seven_person_owners)
    degrees = np.asarray(degree_counts, dtype=float)
    weights = np.asarray(fractional_weights, dtype=float)
    if (
        flags.ndim != 1
        or flags.dtype != bool
        or degrees.shape != (3, flags.size)
        or weights.ndim != 2
        or weights.shape[1] != flags.size
    ):
        raise ValueError("Align owner flags, three degree rows and area weights")
    if (
        not np.isfinite(weights).all()
        or (weights < 0).any()
        or not np.isfinite(degrees).all()
        or (degrees != np.floor(degrees)).any()
        or (degrees < 0).any()
        or (degrees > np.arange(5, 8)[:, None]).any()
        or (np.count_nonzero(degrees, axis=0) > 1).any()
        or (degrees[2, ~flags] > 0).any()
        or (degrees[:2, flags] > 0).any()
    ):
        raise ValueError("Check fractional weights and degree counts by size")
    totals = np.vstack([flags, degrees]) @ weights.T
    return np.stack([apportion_counts(row) for row in totals], axis=1)

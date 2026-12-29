"""Whole-person language association for the offline 2021 regional pilots."""

from collections import defaultdict
from typing import NamedTuple

import numpy as np
import pandas as pd

_HID = "synthetic_household_id"
_RESPONSES = ("10", "01", "00", "11")


class LanguageRegion(NamedTuple):
    """Pair the province with its modal flag response in the training partition."""

    province: int
    modal_response: str


_QUEBEC = LanguageRegion(24, "01")


def _check_region(region: LanguageRegion) -> None:
    if (
        not isinstance(region, LanguageRegion)
        or not isinstance(region.province, int)
        or not 10 <= region.province <= 99
        or region.modal_response not in _RESPONSES
    ):
        raise ValueError(
            "Supply a two-digit province code and modal response 10, 01, 00 or 11."
        )


class LanguageRate(NamedTuple):
    size: int
    detached: bool
    response: str
    eligible: int
    unanimous: int


def language_rates(
    training: pd.DataFrame, *, minimum: int = 10, region: LanguageRegion = _QUEBEC
) -> list[LanguageRate]:
    """Estimate agreement given at least one response, excluding incomplete homes.

    Use only the training partition from split_households. The two flags
    indicate English and French. Equal flags need not mean equal languages.
    """
    _check_region(region)
    if minimum < 1 or training.empty or training.HH_ID.isna().any():
        raise ValueError("Supply training households and a positive support threshold.")
    group = training.groupby("HH_ID")
    if not group.PR.transform("size").eq(training.n).all():
        raise ValueError("Supply complete training households.")
    good = (
        training.PR.eq(region.province)
        & training.CMA.eq(999)
        & training.AGEGRP.between(1, 13)
        & training.MTNEN.isin([0, 1])
        & training.MTNFR.isin([0, 1])
        & training.DTYPE.isin([1, 2, 3])
        & training.n.between(2, 7)
    )
    rows = training[good.fillna(False).groupby(training.HH_ID).transform("all")].copy()
    rows["detached"] = rows.DTYPE.eq(1)
    rows["response"] = rows.MTNEN.astype(int).astype(str) + rows.MTNFR.astype(
        int
    ).astype(str)
    rows["same"] = rows.groupby("HH_ID").response.transform("nunique").eq(1)
    unique = pd.DataFrame(rows).drop_duplicates(subset=["HH_ID", "response"])
    rates = []
    for _, subset in unique.groupby(["n", "detached", "response"]):
        size, detached, response = subset.iloc[0][["n", "detached", "response"]]
        if len(subset) >= minimum:
            rates.append(
                LanguageRate(
                    int(size),
                    bool(detached),
                    str(response),
                    len(subset),
                    int(subset.same.sum()),
                )
            )
    return rates


def _slots(p: pd.DataFrame, detached: np.ndarray) -> np.ndarray:
    # Keep every non-language broad control and the adult pair characteristics.
    fields = [
        "household_size",
        "TENUR",
        "AGEGRP",
        "GENDER",
        "MARSTH",
        "citizenship_group",
        "immigration_status_group",
        "generation_status_group",
        "visible_minority_group",
    ]
    keys = p[fields].assign(
        detached=detached, degree=p.HDGREE.isin([7, 8]), employed=p.LFACT.isin([1, 2])
    )
    return pd.MultiIndex.from_frame(keys).factorize()[0]


def _membership(
    households: pd.DataFrame, persons: pd.DataFrame, region: LanguageRegion
) -> tuple[pd.Index, np.ndarray]:
    homes = pd.Index(households.synthetic_household_id)
    if (
        not homes.is_unique
        or homes.hasnans
        or homes.empty
        or not persons.synthetic_person_id.is_unique
        or persons.synthetic_person_id.isna().any()
    ):
        raise ValueError("Check unique candidate household and person IDs.")
    ix = homes.get_indexer(persons.synthetic_household_id.to_numpy())
    sizes = households.household_size.to_numpy()
    if (
        (ix < 0).any()
        or not np.array_equal(np.bincount(ix, minlength=len(homes)), sizes)
        or not np.array_equal(sizes[ix], persons.household_size)
        or not np.array_equal(households.TENUR.to_numpy()[ix], persons.TENUR)
        or not persons.PR.eq(region.province).all()
        or not households.PR.eq(region.province).all()
        or not persons.AGEGRP.between(1, 13).all()
        or not households.DTYPE.isin([1, 2, 3]).all()
        or not households.TENUR.isin([1, 2]).all()
        or not households.household_size.between(1, 7).all()
    ):
        raise ValueError(
            "Check linked households, province, ages, dwelling types, sizes and tenure."
        )
    if (
        not persons.MTNEN.isin([0, 1]).all()
        or not persons.MTNFR.isin([0, 1]).all()
        or persons.mt_flags.isna().any()
        or not persons.mt_flags.eq(
            persons.MTNEN.astype(int).astype(str)
            + persons.MTNFR.astype(int).astype(str)
        ).all()
    ):
        raise ValueError(
            "Supply the original binary mother-tongue flags and two-character codes."
        )
    return homes, ix


class _LanguageExchanges:
    """Track rosters, accepted links and protected profiles across rates."""

    def __init__(self, households, persons, homes, ix):
        self.ix = ix
        groups = persons.groupby(_HID, sort=False).indices
        self.members = [groups[hid] for hid in homes]
        # Avoid recreating a retained candidate with different IDs or economic
        # draws. Reserve original combinations as well as accepted changes.
        self.dwellings = pd.MultiIndex.from_frame(
            households.drop(columns=[_HID, "SHELCO", "VALUE", "FCOND"], errors="ignore")
        ).factorize()[0]
        self.profiles = pd.MultiIndex.from_frame(
            persons.drop(
                columns=[_HID, "synthetic_person_id", "EMPIN", "TOTINC"],
                errors="ignore",
            )
        ).factorize()[0]

        self.reserved = {
            self._profile_key(home, {})
            for home, size in enumerate(households.household_size.to_numpy())
            if size > 1
        }
        # Keep identical adult demographic slots fixed. An exchanged adult
        # therefore cannot duplicate another adult after local economic draws.
        self.blocked = (
            persons.duplicated(
                [_HID, "AGEGRP", "GENDER", "MARSTH"], keep=False
            ).to_numpy()
            & persons.AGEGRP.ge(3).to_numpy()
        )
        self.links = ix.copy()
        self.locked = np.zeros(len(homes), bool)
        self.adult_codes = None

    def restrict_to_children(self, persons, slots):
        """Keep adults fixed and require a matching adult in each receiving home."""
        adult = persons.AGEGRP.ge(3).to_numpy()
        self.blocked |= adult
        self.codes = (2 * persons.MTNEN + persons.MTNFR).to_numpy(dtype=int)
        self.adult_codes = np.zeros((len(self.members), 4), dtype=bool)
        # Only untouched homes remain available, so the original links apply.
        self.adult_codes[self.ix[adult], self.codes[adult]] = True
        self.locked |= ~self.adult_codes.any(axis=1)
        return pd.MultiIndex.from_arrays(
            [slots, persons.TOTINC, persons.EMPIN]
        ).factorize()[0]

    def _propose_swaps(self, home, missing, donors, slots):
        """Reserve a distinct donor home per slot, returning skipped rows."""
        swaps = []
        used = {home}
        skipped = []
        for i in missing:
            pool = donors[slots[i]]
            while pool:
                j = pool.pop()
                donor = self.ix[j]
                if self.locked[donor]:
                    continue
                if donor in used or (
                    self.adult_codes is not None
                    and not self.adult_codes[donor, self.codes[i]]
                ):
                    skipped.append(j)
                    continue
                swaps.append((i, j))
                used.add(donor)
                break
            else:
                break
        for j in skipped:
            donors[slots[j]].append(j)
        return swaps

    def _profile_key(self, home, replacements):
        return (
            self.dwellings[home],
            *sorted(self.profiles[replacements.get(i, i)] for i in self.members[home]),
        )

    def try_home(self, home, has, donors, slots) -> tuple[list[int], bool]:
        """Return committed donor homes and whether a duplicate blocked a set."""
        if self.locked[home]:
            return [], False
        missing = [i for i in self.members[home] if not has[i]]
        if any(self.blocked[i] for i in missing):
            return [], False
        ix = self.ix
        swaps = self._propose_swaps(home, missing, donors, slots)
        complete = len(swaps) == len(missing)
        if complete:
            keys = {self._profile_key(home, dict(swaps))}
            keys.update(self._profile_key(ix[j], {j: i}) for i, j in swaps)
            if len(keys) == len(swaps) + 1 and not keys.intersection(self.reserved):
                self.reserved.update(keys)
                for i, j in swaps:
                    self.links[i], self.links[j] = ix[j], home
                    self.locked[ix[j]] = True
                self.locked[home] = True
                return [ix[j] for _, j in swaps], False
        for i, j in reversed(swaps):
            donors[slots[i]].append(j)
        # Only a complete proposal could have failed on duplicate profiles.
        return [], complete


def _language_passes(rates, modal_response, complete_modal_children):
    """Give sparse responses first access. The regional mode goes last."""
    modal = []
    for rate in sorted(rates, key=lambda r: r.eligible):
        if (
            not 0 <= rate.unanimous <= rate.eligible
            or rate.eligible < 1
            or not 2 <= rate.size <= 7
            or rate.response not in _RESPONSES
        ):
            raise ValueError("Invalid training agreement counts or response group.")
        if rate.response == modal_response:
            modal.append(rate)
        else:
            yield rate, False
    if complete_modal_children:
        for rate in modal:
            yield rate, True


def assign_joint_language(
    households: pd.DataFrame,
    persons: pd.DataFrame,
    rates: list[LanguageRate],
    *,
    rng: np.random.Generator,
    region: LanguageRegion = _QUEBEC,
    complete_modal_children: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Exchange entire member records to reproduce within-home agreement.

    IDs and row order stay with people. Only the link to a household changes.
    Keep mixed households when no complete set of disjoint swaps exists.
    Optionally complete the modal response in untouched mixed households.
    Only children under 15 can move in this last pass. Each incoming child
    must share a response with someone aged 15+ in the receiving home.
    Return the revised person pool and a per-stratum support audit.
    """
    _check_region(region)
    homes, ix = _membership(households, persons, region)
    sizes = households.household_size.to_numpy()
    detached = households.DTYPE.eq(1).to_numpy()
    slots = _slots(persons, detached[ix])
    codes = persons.mt_flags.to_numpy()
    exchanges = _LanguageExchanges(households, persons, homes, ix)
    links = exchanges.links
    audit = []
    for rate, child_only in _language_passes(
        rates, region.modal_response, complete_modal_children
    ):
        if child_only and exchanges.adult_codes is None:
            slots = exchanges.restrict_to_children(persons, slots)
        cell = (sizes == rate.size) & (detached == rate.detached)
        has = codes == rate.response
        counts = np.bincount(links[has], minlength=len(homes))
        total = int((cell & (counts > 0)).sum())
        same = int((cell & (counts == rate.size)).sum())
        available = cell & (counts > 0) & (counts < rate.size) & ~exchanges.locked
        donors = defaultdict(list)
        eligible = available[ix] & has & ~exchanges.blocked
        if not child_only:
            eligible &= counts[ix] == 1
        choices = np.flatnonzero(eligible)
        for j in rng.permutation(choices):
            donors[slots[j]].append(j)
        completed = 0
        duplicates = 0
        for home in rng.permutation(np.flatnonzero(available)):
            if same * rate.eligible >= total * rate.unanimous:
                break
            used, duplicate = exchanges.try_home(home, has, donors, slots)
            duplicates += int(duplicate)
            if used:
                same += 1
                completed += 1
                # A modal donor can retain the response after a child moves.
                total -= sum(1 for donor in used if counts[donor] == 1)
        audit.append(
            dict(
                rate._asdict(),
                completed=completed,
                duplicate_attempts=duplicates,
                with_response_at_step=total,
                all_members_at_step=same,
            )
        )
    # Later exchanges may incidentally affect an earlier response category.
    for record in audit:
        size = record["size"]
        cell = (sizes == size) & (detached == record["detached"])
        counts = np.bincount(links[codes == record["response"]], minlength=len(homes))
        record["with_response"] = int((cell & (counts > 0)).sum())
        record["all_members"] = int((cell & (counts == size)).sum())
    result = persons.copy()
    result[_HID] = homes.to_numpy()[links]
    return result, pd.DataFrame(audit)

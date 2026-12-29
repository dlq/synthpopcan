"""Offline agreement goals and the verified copy limit in a shared candidate pool."""

import numpy as np
import pytest

from scripts.regional_language_fit import agreement_rows, first_or_protected


def test_shortlist_preserves_start_without_offering_new_repeats():
    ids = np.array([1, 1, 1, 2, 2, 3, 3])
    ranks = np.array([0, 1, 2, 0, 1, 0, 1])
    baseline = np.array([0, 2, 0, 1])
    keep = first_or_protected(ids, ranks, baseline)
    np.testing.assert_array_equal(ids[keep], [1, 1, 2, 3])
    copies = np.bincount(ids[keep], minlength=4)
    assert (copies >= baseline).all()
    assert (copies <= np.maximum(baseline, 1)).all()


@pytest.mark.parametrize(
    ("source", "rank", "start"),
    [
        ([2], [0], [1]),
        ([-1], [0], [1]),
        ([0], [-1], [0]),
        ([0], [0, 1], [0]),
        ([0], [0], [-1]),
        ([0.5], [0], [0]),
    ],
)
def test_invalid_copy_indices_fail_before_filtering(source, rank, start):
    with pytest.raises(ValueError, match="candidate indices"):
        first_or_protected(np.array(source), np.array(rank), np.array(start))


def _inputs():
    # A unanimous owner home, two mixed owner homes (one without
    # children), a mixed renter home and a two-person owner home.
    language = np.array(
        [[3, 2, 1, 2, 1], [0, 1, 1, 1, 1], [0, 0, 1, 0, 0], [0, 0, 0, 0, 0]]
    )
    renter = np.array([0, 0, 0, 1, 0])
    kids = np.array([1, 1, 0, 1, 1])
    matches = np.array([True, False, True, True, False])
    training = np.zeros((7, 2, 4), dtype=int)
    training[1, 0] = [20, 14, 10, 9]
    training[2, 0] = [20, 15, 10, 9]
    training[2, 1] = [10, 6, 9, 8]
    return language, renter, kids, matches, training


def test_language_rows_use_selected_eligible_households_as_denominators():
    args = _inputs()
    rows = agreement_rows(*args)
    # Only one observation per eligible two-person household. The renter
    # child denominator is below ten. Childless owners cannot contribute
    # to the child-match numerator or denominator.
    np.testing.assert_allclose(
        rows,
        [
            [0, 0, 0, 0, -0.7],
            [0.25, -0.75, -0.75, 0, 0],
            [0.1, -0.9, 0, 0, 0],
            [0, 0, 0, -0.6, 0],
        ],
    )
    np.testing.assert_allclose(
        rows @ [2, 1, 2, 1, 0], [0, 2 - 5 * 0.75, 2 - 3 * 0.9, -0.6], atol=1e-12
    )
    # Neither flag labels nor candidate order should affect the result.
    language, renter, kids, matches, training = args
    actual = agreement_rows(
        language[::-1, ::-1], renter[::-1], kids[::-1], matches[::-1], training
    )
    np.testing.assert_array_equal(actual, rows[:, ::-1])


def test_no_reference_support_produces_no_soft_rows():
    *arrays, training = _inputs()
    assert agreement_rows(*arrays, np.zeros_like(training)).shape == (0, 5)


@pytest.mark.parametrize(
    "invalid",
    [[10, 11, 5, 4], [10, 9, 11, 10], [10, 8, 7, 8], [10, 9, 5, 2], [10, -1, 0, 0]],
)
def test_inconsistent_agreement_counts_fail(invalid):
    *arrays, training = _inputs()
    training[2, 0] = invalid
    with pytest.raises(ValueError, match="(agreement|training)"):
        agreement_rows(*arrays, training)


def test_candidate_linkage_and_shape_checks():
    language, renter, kids, matches, training = _inputs()
    with pytest.raises(ValueError, match="language"):
        agreement_rows(language[:3], renter, kids, matches, training)
    with pytest.raises(ValueError, match="member"):
        agreement_rows(language, renter, kids + 2, matches, training)
    matches[0] = False
    with pytest.raises(ValueError, match="unanimous"):
        agreement_rows(language, renter, kids, matches, training)

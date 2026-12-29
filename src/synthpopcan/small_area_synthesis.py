"""Small-area linked household/person synthesis helpers."""

from __future__ import annotations

__all__ = [
    "GeographyHouseholdFit",
    "calibrate_linked_household_csvs",
    "check_linked_person_calibration_inputs",
    "check_small_area_calibration_inputs",
    "controls_by_geography",
    "estimate_small_area_run",
    "fit_households_by_geography",
    "fit_linked_by_geography",
    "realize_linked_geography_population",
]

import csv
import hashlib
import json
import os
import time
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, TypeVar, cast

import numpy as np

from synthpopcan._joint_calibration import (
    IPUSupport,
    JointCalibrationSystem,
    StructuralZeroSupportError,
    encode_ipu_contributions,
    improve_integer_weights,
)
from synthpopcan._numba_ipu import IPUBackendCache
from synthpopcan.controls import (
    ControlCell,
    ControlMargin,
    ControlTable,
    read_control_table,
)
from synthpopcan.diagnostics import build_ipf_fit_report, relative_error
from synthpopcan.geography import GeographyUniverse
from synthpopcan.ipf import (
    IPFResult,
    NumpyIPFIndex,
    _initial_weights,
    calculate_max_abs_error,
    integerize_weights,
)
from synthpopcan.linked_schema import (
    build_linked_population_contract,
    build_linked_population_contract_from_shapes,
)
from synthpopcan.methodological_validation import (
    build_linked_calibration_validation_profile,
)
from synthpopcan.tabular import format_csv_number

if TYPE_CHECKING:
    import pandas as pd

    import synthpopcan.control_packs

HouseholdRow = dict[str, str]
PersonRow = dict[str, str]


def _record_matches(record: dict[str, str], pairs: Iterable[tuple[str, str]]) -> bool:
    """Return whether *record* equals every ``(dimension, category)`` in *pairs*."""

    return all(record.get(dimension, "") == category for dimension, category in pairs)


@dataclass(frozen=True)
class GeographyHouseholdFit:
    """Fitted candidate-household weights and reports for each target geography."""

    weights_by_geography: dict[str, list[float]]
    reports: dict[str, dict[str, Any]]


_FitItem = TypeVar("_FitItem")


def _resolve_worker_count(n_workers: int | None) -> int:
    """Clamp the geography-fit worker count to the CPU count and a ceiling of 8."""

    return min(n_workers or (os.cpu_count() or 1), 8)


def _collect_geography_fits(
    fit_one: Callable[[_FitItem], tuple[str, list[float], dict[str, Any]]],
    items: Iterable[_FitItem],
    *,
    worker_count: int,
) -> GeographyHouseholdFit:
    """Run ``fit_one`` for each item in a thread pool and collect the results.

    Each geography's IPF is independent and numpy releases the GIL during
    ``bincount`` and array arithmetic, so threading gives real concurrency
    without data races: every fit allocates its own weights array and the
    shared category index is read-only.
    """

    weights_by_geography: dict[str, list[float]] = {}
    reports: dict[str, dict[str, Any]] = {}
    with ThreadPoolExecutor(max_workers=worker_count) as executor:
        for geography, weights, report in executor.map(fit_one, items):
            weights_by_geography[geography] = weights
            reports[geography] = report
    return GeographyHouseholdFit(weights_by_geography, reports)


@dataclass(frozen=True)
class _ConstraintSpec:
    unit: str
    margin: str
    dimensions: tuple[str, ...]
    categories: tuple[str, ...]


@dataclass(frozen=True)
class _LinkedCalibrationIndex:
    specs: tuple[_ConstraintSpec, ...]
    contributions: np.ndarray

    @classmethod
    def build(
        cls,
        households: Sequence[HouseholdRow],
        persons: Sequence[PersonRow],
        household_controls: ControlTable,
        person_controls: ControlTable,
        *,
        household_id_column: str,
    ) -> _LinkedCalibrationIndex:
        specs = tuple(
            _constraint_specs(household_controls, unit="household")
            + _constraint_specs(person_controls, unit="person")
        )
        household_indexes = {
            household[household_id_column]: index
            for index, household in enumerate(households)
        }
        rows: list[np.ndarray] = []
        for spec in specs:
            if spec.unit == "household":
                rows.append(
                    np.fromiter(
                        (
                            _record_matches(
                                household,
                                zip(spec.dimensions, spec.categories, strict=True),
                            )
                            for household in households
                        ),
                        dtype=np.float64,
                        count=len(households),
                    )
                )
                continue
            contribution = np.zeros(len(households), dtype=np.float64)
            for person in persons:
                if not _record_matches(
                    person,
                    zip(spec.dimensions, spec.categories, strict=True),
                ):
                    continue
                household_index = household_indexes.get(
                    person.get(household_id_column, "")
                )
                if household_index is not None:
                    contribution[household_index] += 1.0
            rows.append(contribution)
        return cls(
            specs=specs,
            contributions=np.vstack(rows),
        )

    def targets(
        self,
        household_controls: ControlTable,
        person_controls: ControlTable,
    ) -> np.ndarray:
        targets_by_spec = {
            _constraint_spec_key(spec): target
            for controls, unit in (
                (household_controls, "household"),
                (person_controls, "person"),
            )
            for spec, target in _control_spec_targets(controls, unit=unit)
        }
        expected = {_constraint_spec_key(spec) for spec in self.specs}
        if set(targets_by_spec) != expected:
            raise ValueError(
                "household and person control cells must have the same category "
                "structure in every target geography"
            )
        return np.asarray(
            [targets_by_spec[_constraint_spec_key(spec)] for spec in self.specs],
            dtype=np.float64,
        )


def controls_by_geography(
    controls: ControlTable,
    *,
    geography_dimension: str,
) -> dict[str, ControlTable]:
    """Split normalized controls into one control table per target geography.

    The returned control tables remove ``geography_dimension`` from each margin
    so a candidate household pool can be fitted independently to every target
    geography.
    """

    grouped: dict[str, list[ControlMargin]] = defaultdict(list)
    for margin in controls.margins:
        if geography_dimension not in margin.dimensions:
            raise ValueError(
                f"control margin {margin.name!r} does not include geography "
                f"dimension {geography_dimension!r}"
            )
        reduced_dimensions = tuple(
            dimension
            for dimension in margin.dimensions
            if dimension != geography_dimension
        )
        if not reduced_dimensions:
            raise ValueError(
                f"control margin {margin.name!r} must include at least one "
                f"dimension besides {geography_dimension!r}"
            )

        cells_by_geography: dict[str, list[ControlCell]] = defaultdict(list)
        for cell in margin.cells:
            geography = cell.categories.get(geography_dimension, "")
            if not geography:
                raise ValueError(
                    f"control margin {margin.name!r} has a cell without "
                    f"{geography_dimension!r}"
                )
            cells_by_geography[geography].append(
                ControlCell(
                    categories={
                        dimension: cell.categories[dimension]
                        for dimension in reduced_dimensions
                    },
                    count=cell.count,
                )
            )
        for geography, cells in cells_by_geography.items():
            grouped[geography].append(
                ControlMargin(
                    name=margin.name,
                    dimensions=reduced_dimensions,
                    cells=tuple(cells),
                )
            )

    return {
        geography: ControlTable(
            margins=tuple(margins),
            dimensions=_control_dimensions(margins),
        )
        for geography, margins in grouped.items()
    }


def check_small_area_calibration_inputs(
    households: Sequence[HouseholdRow],
    controls: ControlTable,
    *,
    geography_dimension: str,
) -> dict[str, Any]:
    """Check that household candidates contain the columns and categories needed.

    This preflight catches the common small-area setup errors before IPF starts,
    so users see a workflow-level message rather than a lower-level seed-record
    exception.
    """
    return _check_calibration_inputs(
        households,
        controls,
        geography_dimension=geography_dimension,
        candidate_unit="household",
    )


def check_linked_person_calibration_inputs(
    households: Sequence[HouseholdRow],
    persons: Sequence[PersonRow],
    controls: ControlTable,
    *,
    geography_dimension: str,
    household_id_column: str = "synthetic_household_id",
    person_id_column: str = "synthetic_person_id",
) -> dict[str, Any]:
    """Check person controls and household linkage before linked calibration."""
    report = _check_calibration_inputs(
        persons,
        controls,
        geography_dimension=geography_dimension,
        candidate_unit="person",
    )
    link_issues, linked_households = _candidate_linkage_issues(
        households, persons, household_id_column, person_id_column
    )
    issues = [*link_issues, *report["issues"]]
    report.update(
        {
            "passed": not any(issue["severity"] == "error" for issue in issues),
            "candidate_persons": len(persons),
            "linked_households": linked_households,
            "error_count": sum(issue["severity"] == "error" for issue in issues),
            "warning_count": sum(issue["severity"] == "warning" for issue in issues),
            "issues": issues,
        }
    )
    return report


def _candidate_linkage_issues(
    households: Sequence[HouseholdRow],
    persons: Sequence[PersonRow],
    household_id_column: str,
    person_id_column: str,
) -> tuple[list[dict[str, Any]], int]:
    household_id_counts = Counter(
        household.get(household_id_column, "") for household in households
    )
    household_ids = set(household_id_counts) - {""}
    duplicate_household_ids = sorted(
        identifier
        for identifier, count in household_id_counts.items()
        if identifier and count > 1
    )
    person_id_counts = Counter(person.get(person_id_column, "") for person in persons)
    duplicate_person_ids = sorted(
        identifier
        for identifier, count in person_id_counts.items()
        if identifier and count > 1
    )
    missing_link_count = sum(not person.get(household_id_column) for person in persons)
    orphan_count = sum(
        bool(person.get(household_id_column))
        and person.get(household_id_column) not in household_ids
        for person in persons
    )
    link_issues: list[dict[str, Any]] = []
    if duplicate_household_ids:
        link_issues.append(
            {
                "severity": "error",
                "kind": "duplicate_household_identifier",
                "identifiers": duplicate_household_ids,
                "message": "Candidate household identifiers must be unique.",
                "tip": (
                    "Regenerate or deduplicate linked candidates before calibration."
                ),
            }
        )
    if duplicate_person_ids:
        link_issues.append(
            {
                "severity": "error",
                "kind": "duplicate_person_identifier",
                "identifiers": duplicate_person_ids,
                "message": "Candidate person identifiers must be unique.",
                "tip": (
                    "Regenerate or deduplicate linked candidates before calibration."
                ),
            }
        )
    if missing_link_count:
        link_issues.append(
            {
                "severity": "error",
                "kind": "missing_person_household_id",
                "missing_persons": missing_link_count,
                "message": (
                    f"{missing_link_count} candidate person rows do not have "
                    f"'{household_id_column}'."
                ),
                "tip": "Regenerate or repair linked candidates before calibration.",
            }
        )
    if orphan_count:
        link_issues.append(
            {
                "severity": "error",
                "kind": "orphan_person_household",
                "orphan_persons": orphan_count,
                "message": (
                    f"{orphan_count} candidate person rows refer to households "
                    "outside the candidate household pool."
                ),
                "tip": (
                    "Use household and person CSVs from the same generation run, "
                    "or subsample them together."
                ),
            }
        )
    for entity, counts in (
        ("household", household_id_counts),
        ("person", person_id_counts),
    ):
        missing = sum(
            count
            for identifier, count in counts.items()
            if not identifier or not identifier.strip()
        )
        if missing:
            link_issues.append(
                {
                    "severity": "error",
                    "kind": f"missing_{entity}_identifier",
                    "message": (
                        f"{missing} candidate {entity} rows have blank identifiers."
                    ),
                    "tip": "Regenerate or repair linked candidates before calibration.",
                }
            )
    return link_issues, len(household_ids)


def _check_calibration_inputs(
    candidates: Sequence[dict[str, str]],
    controls: ControlTable,
    *,
    geography_dimension: str,
    candidate_unit: str,
) -> dict[str, Any]:
    candidate_label = (
        "candidate households"
        if candidate_unit == "household"
        else "candidate person rows"
    )
    candidate_columns = set().union(*(candidate.keys() for candidate in candidates))
    issues: list[dict[str, Any]] = []
    missing_dimensions: set[str] = set()
    missing_categories: set[tuple[str, str]] = set()
    for dimension in controls.dimensions:
        if dimension == geography_dimension:
            continue
        if dimension not in candidate_columns:
            issues.append(
                _missing_candidate_column_issue(
                    dimension,
                    candidate_unit=candidate_unit,
                )
            )
            missing_dimensions.add(dimension)
            continue
        candidate_category_counts = Counter(
            str(candidate.get(dimension, "")) for candidate in candidates
        )
        candidate_categories = set(candidate_category_counts)
        control_categories = controls.categories_for(dimension)
        for category in sorted(controls._positive_categories_for(dimension)):
            if category not in candidate_categories:
                missing_categories.add((dimension, category))
                issues.append(
                    {
                        "severity": "error",
                        "kind": "missing_candidate_category",
                        "dimension": dimension,
                        "category": category,
                        "message": (
                            f"For dimension '{dimension}', controls include "
                            f"'{category}', but {candidate_label} do not."
                        ),
                        "tip": _missing_category_tip(candidate_unit),
                    }
                )
        for category in sorted(candidate_categories - control_categories):
            issues.append(
                {
                    "severity": "error",
                    "kind": "uncontrolled_candidate_category",
                    "dimension": dimension,
                    "category": category,
                    "candidate_rows": candidate_category_counts[category],
                    "message": (
                        f"For dimension '{dimension}', {candidate_label} include "
                        f"'{category}', but no control cell constrains it."
                    ),
                    "tip": (
                        "Exclude or explicitly recode missing/inapplicable candidate "
                        "values, or add a scientifically compatible control category."
                    ),
                }
            )

    issues.extend(
        _inconsistent_margin_total_issues(
            controls,
            geography_dimension=geography_dimension,
        )
    )
    issues.extend(
        _structural_zero_issues(
            candidates,
            controls,
            geography_dimension=geography_dimension,
            missing_dimensions=missing_dimensions,
            missing_categories=missing_categories,
            candidate_unit=candidate_unit,
        )
    )
    if not any(issue["severity"] == "error" for issue in issues):
        issues.extend(
            _sparse_support_warnings(
                candidates,
                controls,
                geography_dimension=geography_dimension,
                candidate_unit=candidate_unit,
            )
        )
    candidate_key = f"candidate_{candidate_unit}s"
    return {
        "passed": not any(issue["severity"] == "error" for issue in issues),
        candidate_key: len(candidates),
        "control_margins": len(controls.margins),
        "geography_dimension": geography_dimension,
        "error_count": sum(issue["severity"] == "error" for issue in issues),
        "warning_count": sum(issue["severity"] == "warning" for issue in issues),
        "issues": issues,
    }


def _missing_category_tip(candidate_unit: str) -> str:
    if candidate_unit == "person":
        return (
            "Review person-control category labels and mappings, or treat this "
            "margin as validation-only until linked candidates cover it."
        )
    return (
        "Review category labels and mappings. If this is a Census Profile "
        "household-size control, use household_size_group or run with "
        "--max-household-size 5."
    )


def _inconsistent_margin_total_issues(
    controls: ControlTable,
    *,
    geography_dimension: str,
) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []
    for geography, geography_controls in controls_by_geography(
        controls,
        geography_dimension=geography_dimension,
    ).items():
        margin_totals = {
            margin.name: sum(cell.count for cell in margin.cells)
            for margin in geography_controls.margins
        }
        if len(margin_totals) < 2:
            continue
        totals = list(margin_totals.values())
        if max(totals) - min(totals) <= 1e-6:
            continue
        issues.append(
            {
                "severity": "error",
                "kind": "inconsistent_margin_totals",
                "geography": geography,
                "margin_totals": margin_totals,
                "message": (
                    f"Control margins for geography '{geography}' do not have "
                    "the same total."
                ),
                "tip": (
                    "Use margins for the same population universe and reference "
                    "period, then reconcile suppression or rounding differences."
                ),
            }
        )
    return issues


def _structural_zero_issues(
    candidates: Sequence[dict[str, str]],
    controls: ControlTable,
    *,
    geography_dimension: str,
    missing_dimensions: set[str],
    missing_categories: set[tuple[str, str]],
    candidate_unit: str,
) -> list[dict[str, Any]]:
    unsupported: dict[
        tuple[str, tuple[str, ...], tuple[tuple[str, str], ...]], list[str]
    ] = defaultdict(list)
    for margin in controls.margins:
        dimensions = tuple(
            dimension
            for dimension in margin.dimensions
            if dimension != geography_dimension
        )
        if any(dimension in missing_dimensions for dimension in dimensions):
            continue
        for cell in margin.cells:
            if cell.count <= 0:
                continue
            categories = tuple(
                (dimension, cell.categories[dimension]) for dimension in dimensions
            )
            if any(item in missing_categories for item in categories):
                continue
            if any(_record_matches(candidate, categories) for candidate in candidates):
                continue
            key = (margin.name, dimensions, categories)
            geography = cell.categories.get(geography_dimension, "")
            if geography and geography not in unsupported[key]:
                unsupported[key].append(geography)

    return [
        {
            "severity": "error",
            "kind": "structural_zero",
            "margin": margin,
            "dimensions": list(dimensions),
            "categories": dict(categories),
            "geographies": sorted(geographies),
            "message": (
                f"Control cell {dict(categories)!r} in margin '{margin}' has a "
                f"positive target but no matching candidate {candidate_unit} row."
            ),
            "tip": (
                f"Add candidate {candidate_unit} rows for this category "
                "combination, coarsen the "
                "control, or treat the margin as validation-only."
            ),
        }
        for (margin, dimensions, categories), geographies in unsupported.items()
    ]


def _sparse_support_warnings(
    candidates: Sequence[dict[str, str]],
    controls: ControlTable,
    *,
    geography_dimension: str,
    candidate_unit: str,
) -> list[dict[str, Any]]:
    warnings: list[dict[str, Any]] = []
    sparse_geographies: list[str] = []
    controls_for_geographies = controls_by_geography(
        controls,
        geography_dimension=geography_dimension,
    )
    for geography, geography_controls in controls_for_geographies.items():
        if _first_margin_total(geography_controls) < 50:
            sparse_geographies.append(geography)
    if sparse_geographies:
        target_unit = "households" if candidate_unit == "household" else "people"
        warnings.append(
            {
                "severity": "warning",
                "kind": "sparse_geography",
                "geography_count": len(sparse_geographies),
                "geographies": sorted(sparse_geographies)[:10],
                "message": (
                    f"{len(sparse_geographies)} target geographies contain fewer "
                    f"than 50 {target_unit}."
                ),
                "tip": (
                    "Review residuals and disclosure risk carefully, or use this "
                    "margin only for validation at a broader geography."
                ),
            }
        )

    seen_cells: set[tuple[str, tuple[tuple[str, str], ...]]] = set()
    sparse_cells: list[dict[str, Any]] = []
    for margin in controls.margins:
        dimensions = tuple(
            dimension
            for dimension in margin.dimensions
            if dimension != geography_dimension
        )
        for cell in margin.cells:
            if cell.count <= 0:
                continue
            categories = tuple(
                (dimension, cell.categories[dimension]) for dimension in dimensions
            )
            cell_key = (margin.name, categories)
            if cell_key in seen_cells:
                continue
            seen_cells.add(cell_key)
            support = sum(
                _record_matches(candidate, categories) for candidate in candidates
            )
            if support < 2:
                sparse_cells.append(
                    {
                        "margin": margin.name,
                        "categories": dict(categories),
                        f"candidate_{candidate_unit}s": support,
                    }
                )
    if sparse_cells:
        warnings.append(
            {
                "severity": "warning",
                "kind": "sparse_candidate_support",
                "cell_count": len(sparse_cells),
                "cells": sparse_cells[:10],
                "message": (
                    f"{len(sparse_cells)} positive control cells are represented "
                    f"by fewer than two candidate {candidate_unit} rows."
                ),
                "tip": (
                    "Increase or broaden the candidate pool before relying on "
                    "uncalibrated attributes in those cells."
                ),
            }
        )
    return warnings


def estimate_small_area_run(
    controls: ControlTable,
    *,
    geography_dimension: str,
    candidate_households: int,
    pool_size: int | None = None,
    average_persons_per_household: float = 2.22,
) -> dict[str, Any]:
    """Estimate small-area run scale before generating or calibrating rows.

    The estimate is intentionally simple and file-free: callers provide the
    controls already planned for calibration plus the expected candidate pool
    size. The result is suitable for CLI summaries, notebook checks, and JSON
    automation before launching a large linked synthesis job.
    """
    if candidate_households <= 0:
        raise ValueError("candidate_households must be greater than zero")
    if pool_size is not None and pool_size <= 0:
        raise ValueError("pool_size must be greater than zero")
    if average_persons_per_household < 0:
        raise ValueError("average_persons_per_household cannot be negative")

    controls_for_geographies = controls_by_geography(
        controls,
        geography_dimension=geography_dimension,
    )
    target_households = sum(
        _first_margin_total(geo_controls)
        for geo_controls in controls_for_geographies.values()
    )
    target_households_i = int(round(target_households))
    estimated_persons = int(round(target_households * average_persons_per_household))
    calibration_pool_size = min(pool_size or candidate_households, candidate_households)
    recommended_surface = (
        "web_app_ok"
        if candidate_households <= 10_000
        and target_households_i <= 50_000
        and estimated_persons <= 125_000
        else "cli_or_python_api"
    )
    return {
        "schema_version": "synthpopcan-small-area-performance-estimate-v1",
        "target_geographies": len(controls_for_geographies),
        "target_households": target_households_i,
        "estimated_persons": estimated_persons,
        "estimated_total_output_rows": target_households_i + estimated_persons,
        "candidate_households": candidate_households,
        "calibration_pool_size": calibration_pool_size,
        "candidate_pool_fraction": calibration_pool_size / candidate_households,
        "fits_to_run": len(controls_for_geographies),
        "recommended_surface": recommended_surface,
        "guidance": _small_area_performance_guidance(
            candidate_households=candidate_households,
            calibration_pool_size=calibration_pool_size,
            recommended_surface=recommended_surface,
        ),
    }


def _first_margin_total(controls: ControlTable) -> float:
    if not controls.margins:
        return 0.0
    return sum(cell.count for cell in controls.margins[0].cells)


def _small_area_performance_guidance(
    *,
    candidate_households: int,
    calibration_pool_size: int,
    recommended_surface: str,
) -> list[str]:
    guidance = [
        f"Calibration will fit {calibration_pool_size:,} candidate households "
        "for each target geography."
    ]
    if calibration_pool_size == candidate_households and candidate_households > 10_000:
        guidance.append(
            "Start with --pool-size 10000 for exploratory runs; increase it only "
            "if validation shows poor fit or too little household variety."
        )
    if recommended_surface == "cli_or_python_api":
        guidance.append(
            "Keep the web app for small demos; use the CLI or Python API for "
            "large linked CSV outputs."
        )
    else:
        guidance.append("This is small enough for the web app, CLI, or Python API.")
    return guidance


def _missing_candidate_column_issue(
    dimension: str,
    *,
    candidate_unit: str = "household",
) -> dict[str, Any]:
    if candidate_unit == "household" and dimension == "household_size_group":
        tip = (
            "For Census Profile household-size controls, run "
            "`synthpopcan geo synthesize ... --max-household-size 5`, "
            "or run `geo controls` with candidate recoding so "
            "household_size_group is added."
        )
    else:
        tip = (
            "Choose controls whose non-geography dimensions exist in the candidate "
            f"{candidate_unit} CSV, or add/map this column before calibration."
        )
    message = (
        f"Controls require candidate column '{dimension}', but household "
        "candidates do not have it."
        if candidate_unit == "household"
        else (
            f"Controls require candidate column '{dimension}', but candidate "
            "person rows do not have it."
        )
    )
    return {
        "severity": "error",
        "kind": "missing_candidate_column",
        "dimension": dimension,
        "message": message,
        "tip": tip,
    }


def fit_households_by_geography(
    households: Sequence[HouseholdRow],
    controls: ControlTable,
    *,
    geography_dimension: str,
    household_id_column: str = "synthetic_household_id",
    weight_field: str | None = None,
    max_iterations: int = 100,
    tolerance: float = 1e-6,
    n_workers: int | None = None,
) -> GeographyHouseholdFit:
    """Fit the same candidate household pool to each target geography.

    Parameters
    ----------
    weight_field:
        Optional household column with non-negative starting weights.  Every
        geography fit starts from these weights instead of uniform ``1.0``,
        so candidates that IPF cannot distinguish keep their relative
        starting proportions.
    n_workers:
        Number of threads for parallel geography fitting.  Each geography's
        IPF is independent and numpy releases the GIL during ``bincount``
        and array arithmetic, so threading gives real concurrency.  Defaults
        to ``min(os.cpu_count(), 8)`` when ``None``.
    """

    if not households:
        raise ValueError("at least one candidate household row is required")
    missing_id_rows = [
        index
        for index, household in enumerate(households, start=2)
        if not household.get(household_id_column)
    ]
    if missing_id_rows:
        raise ValueError(
            f"household row {missing_id_rows[0]} requires {household_id_column!r}"
        )

    controls_for_geographies = controls_by_geography(
        controls,
        geography_dimension=geography_dimension,
    )
    if not controls_for_geographies:
        raise ValueError("controls contain no target geographies")

    # Pre-build the numpy index once for the whole candidate pool.
    # All geographies share the same dimension structure; only targets differ.
    first_margins = next(iter(controls_for_geographies.values())).to_ipf_margins()
    numpy_index = NumpyIPFIndex.build(households, first_margins)

    starting_weights: np.ndarray | None = None
    if weight_field is not None:
        starting_weights = np.asarray(
            _initial_weights(households, weight_field), dtype=np.float64
        )

    def _fit_geo(
        geo_ctrl_pair: tuple[str, ControlTable],
    ) -> tuple[str, list[float], dict[str, Any]]:
        geography, geo_controls = geo_ctrl_pair
        ipf_margins = geo_controls.to_ipf_margins()
        # fit() returns a raw ndarray; keep it until compute_totals is done
        # to avoid a tolist() → asarray() round-trip in the report step.
        weights_np, converged, iterations, max_abs_error = numpy_index.fit(
            ipf_margins,
            max_iterations=max_iterations,
            tolerance=tolerance,
            initial_weights=starting_weights,
        )
        # compute_totals uses numpy bincount, replacing the Python weighted_totals loop
        precomputed = numpy_index.compute_totals(weights_np)
        weights_list = weights_np.tolist()
        result = IPFResult(
            households, weights_list, converged, iterations, max_abs_error
        )
        report = build_ipf_fit_report(
            geo_controls, result, precomputed_totals=precomputed
        )
        return geography, weights_list, report

    return _collect_geography_fits(
        _fit_geo,
        controls_for_geographies.items(),
        worker_count=_resolve_worker_count(n_workers),
    )


def fit_linked_by_geography(
    households: Sequence[HouseholdRow],
    persons: Sequence[PersonRow],
    household_controls: ControlTable,
    person_controls: ControlTable,
    *,
    geography_dimension: str,
    household_id_column: str = "synthetic_household_id",
    weight_field: str | None = None,
    max_iterations: int = 100,
    tolerance: float = 1e-6,
    n_workers: int | None = None,
    joint_solver: str = "ipu",
    zero_target_policy: str = "structural",
    integerization: str = "midpoint",
) -> GeographyHouseholdFit:
    """Fit household and linked-person controls with household weights.

    Household-only IPF supplies the initial weights. A joint iterative
    proportional updating pass then adjusts those same household weights using
    household indicators and linked-person category counts. Selecting a
    household therefore always selects all people linked to it.

    ``zero_target_policy='observed'`` first attempts the structural-zero fit.
    If zero controls remove support for a positive target, an approximate fit
    restarts from the original household prior and reports every residual
    against the unchanged published controls.
    """
    _validate_integerization(integerization, linked=True)
    _validate_zero_target_policy(zero_target_policy)
    original_prior = _observed_initial_prior(
        households, weight_field, zero_target_policy
    )
    household_by_geography = controls_by_geography(
        household_controls,
        geography_dimension=geography_dimension,
    )
    person_by_geography = controls_by_geography(
        person_controls,
        geography_dimension=geography_dimension,
    )
    if set(household_by_geography) != set(person_by_geography):
        missing_person = sorted(set(household_by_geography) - set(person_by_geography))
        missing_household = sorted(
            set(person_by_geography) - set(household_by_geography)
        )
        raise ValueError(
            "household and person controls must cover the same geographies; "
            f"missing person controls for {missing_person[:5]!r}, missing household "
            f"controls for {missing_household[:5]!r}"
        )

    _validate_household_size_population(
        household_by_geography,
        person_by_geography,
        households,
        persons,
        household_id_column,
    )
    household_fit = fit_households_by_geography(
        households,
        household_controls,
        geography_dimension=geography_dimension,
        household_id_column=household_id_column,
        weight_field=weight_field,
        max_iterations=max_iterations,
        tolerance=tolerance,
        n_workers=n_workers,
    )
    first_geography = sorted(household_by_geography)[0]
    index = _LinkedCalibrationIndex.build(
        households,
        persons,
        household_by_geography[first_geography],
        person_by_geography[first_geography],
        household_id_column=household_id_column,
    )

    system = JointCalibrationSystem.build(index.contributions)

    def _fit_geography(
        geography: str,
    ) -> tuple[str, list[float], dict[str, Any]]:
        targets = index.targets(
            household_by_geography[geography],
            person_by_geography[geography],
        )
        initial_weights = np.asarray(
            household_fit.weights_by_geography[geography],
            dtype=np.float64,
        )
        weights, converged, iterations, max_abs_error, solver_details = (
            _fit_linked_system_for_geography(
                system,
                geography,
                targets,
                initial_weights,
                max_iterations=max_iterations,
                tolerance=tolerance,
                solver=joint_solver,
                zero_target_policy=zero_target_policy,
                original_prior=original_prior,
                household_total=_first_margin_total(household_by_geography[geography]),
            )
        )
        fitted = index.contributions @ weights
        integer_weights, integerization_details = _realize_control_weights(
            integerization, index.contributions, weights, targets
        )
        realized = index.contributions @ integer_weights
        report = _linked_constraint_report(
            index.specs,
            targets,
            fitted,
            converged=converged,
            iterations=iterations,
            max_abs_error=max_abs_error,
            seed_records=len(households),
        )
        report["joint_solver"] = solver_details
        _attach_zero_target_policy(report, zero_target_policy, solver_details)
        report["household_stage"] = household_fit.reports[geography]
        report["realized"] = _linked_constraint_report(
            index.specs,
            targets,
            realized,
            converged=bool(np.max(np.abs(realized - targets)) <= tolerance),
            iterations=0,
            max_abs_error=float(np.max(np.abs(realized - targets))),
            seed_records=len(households),
            include_issues=False,
        )
        report.update(integerization_details)
        return geography, weights.tolist(), report

    return _collect_geography_fits(
        _fit_geography,
        sorted(household_by_geography),
        worker_count=_resolve_worker_count(n_workers),
    )


def _validate_household_size_population(
    household_by_geography: Mapping[str, ControlTable],
    person_by_geography: Mapping[str, ControlTable],
    households: Sequence[HouseholdRow],
    persons: Sequence[PersonRow],
    household_id_column: str,
) -> None:
    """Reject incompatible household-size and person totals."""
    if not any(
        margin.dimensions == ("household_size_group",)
        for controls in household_by_geography.values()
        for margin in controls.margins
    ):
        return
    sizes = Counter(person.get(household_id_column) for person in persons)
    maxima: dict[str, int] = {}
    for household in households:
        group = household.get("household_size_group")
        if group is not None:
            maxima[group] = max(
                maxima.get(group, 0), sizes[household[household_id_column]]
            )
    for geography, household_controls in household_by_geography.items():
        population = _first_margin_total(person_by_geography[geography])
        for margin in household_controls.margins:
            if margin.dimensions == ("household_size_group",):
                minimum = _minimum_grouped_population(margin)
                if minimum is not None and minimum > population + 1e-9:
                    raise ValueError(
                        f"Geography {geography!r}: household-size targets require at "
                        f"least {minimum:g} people, but the person target is "
                        f"{population:g}. Review Census vintage, private-household "
                        "universe, and rounding. Reconcile and document the targets "
                        "or run without this tract. More candidates cannot resolve "
                        "this conflict."
                    )

                _validate_candidate_population_maximum(
                    geography, margin, population, maxima
                )


def _validate_candidate_population_maximum(geography, margin, population, maxima):
    positive = [cell for cell in margin.cells if cell.count > 0]
    if not positive or any(
        cell.categories["household_size_group"] not in maxima for cell in positive
    ):
        return
    maximum = sum(
        maxima[cell.categories["household_size_group"]] * cell.count
        for cell in positive
    )
    if population > maximum + 1e-9:
        raise ValueError(
            f"Geography {geography!r}: the candidate pool can supply at most "
            f"{maximum:g} people at the requested household-size counts, but "
            f"the person target is {population:g}. Use a model or pool with "
            "larger linked households in the required size groups, review the "
            "household-size and population targets, or exclude this tract."
        )


def _minimum_grouped_population(margin: ControlMargin) -> float | None:
    sizes = {"1": 1, "2": 2, "3": 3, "4": 4, "5": 5}
    if any(
        cell.categories.get("household_size_group") not in sizes
        for cell in margin.cells
    ):
        return None
    return sum(
        sizes[cell.categories["household_size_group"]] * cell.count
        for cell in margin.cells
    )


def _fit_linked_system_for_geography(
    system: JointCalibrationSystem,
    geography: str,
    targets: np.ndarray,
    initial_weights: np.ndarray,
    *,
    max_iterations: int,
    tolerance: float,
    solver: str,
    zero_target_policy: str = "structural",
    original_prior: np.ndarray | None = None,
    household_total: float | None = None,
) -> tuple[np.ndarray, bool, int, float, dict[str, Any]]:
    """Retain the affected area's identity when its linked fit rejects controls."""
    try:
        return _fit_linked_system_with_zero_policy(
            system,
            targets,
            initial_weights,
            max_iterations=max_iterations,
            tolerance=tolerance,
            solver=solver,
            zero_target_policy=zero_target_policy,
            original_prior=original_prior,
            household_total=household_total,
        )
    except StructuralZeroSupportError as exc:
        raise ValueError(
            f"Linked calibration failed for geography {geography!r}: {exc}. "
            "Check which positive targets lost support under the zero controls. "
            "Add eligible linked households or exclude this tract. If the source "
            "zeros are rounded observations, --zero-target-policy observed "
            "can produce an approximate fit with reported residuals."
        ) from exc
    except ValueError as exc:
        raise ValueError(
            f"Linked calibration failed for geography {geography!r}: {exc}"
        ) from exc


def _validate_zero_target_policy(
    zero_target_policy: str, *, has_person_controls: bool = True
) -> None:
    if zero_target_policy not in {"structural", "observed"}:
        raise ValueError("zero_target_policy must be 'structural' or 'observed'")
    if zero_target_policy == "observed" and not has_person_controls:
        raise ValueError("zero_target_policy='observed' requires person_controls_path")


def _observed_initial_prior(
    households: Sequence[HouseholdRow],
    weight_field: str | None,
    zero_target_policy: str,
) -> np.ndarray | None:
    if zero_target_policy == "structural":
        return None
    return np.asarray(_initial_weights(households, weight_field), dtype=np.float64)


def _attach_zero_target_policy(
    report: dict[str, Any], requested: str, solver_details: dict[str, Any]
) -> None:
    if requested == "observed":
        report["zero_target_policy"] = {
            "requested": requested,
            "effective": solver_details.get("zero_target_policy", "structural"),
        }


def _attach_zero_target_policy_summary(
    summary: dict[str, Any], requested: str, reports: Mapping[str, dict[str, Any]]
) -> None:
    if requested == "observed":
        effective = Counter(
            report["zero_target_policy"]["effective"] for report in reports.values()
        )
        summary["zero_target_policy"] = {
            "requested": requested,
            "effective_counts": {
                "structural": effective["structural"],
                "observed": effective["observed"],
            },
        }
        for geography, report in reports.items():
            summary["geographies"][geography]["zero_target_policy"] = report[
                "zero_target_policy"
            ]


def _fit_linked_system_with_zero_policy(
    system: JointCalibrationSystem,
    targets: np.ndarray,
    initial_weights: np.ndarray,
    *,
    max_iterations: int,
    tolerance: float,
    solver: str,
    zero_target_policy: str,
    original_prior: np.ndarray | None,
    household_total: float | None,
) -> tuple[np.ndarray, bool, int, float, dict[str, Any]]:
    strict_budget = max_iterations
    try:
        strict, reason, strict_iterations = _observed_strict_attempt(
            system,
            targets,
            initial_weights,
            max_iterations,
            tolerance,
            solver,
            zero_target_policy == "observed",
        )
        if strict[1] or zero_target_policy != "observed":
            return strict
    except StructuralZeroSupportError as exc:
        if zero_target_policy != "observed":
            raise
        reason = str(exc)
        strict_iterations = 0
    if original_prior is None or household_total is None:
        raise ValueError(
            "observed fallback requires the original prior and household total"
        )
    from synthpopcan._observed_calibration import fit_observed_constraints

    result = fit_observed_constraints(
        system.original,
        targets,
        original_prior,
        household_total=household_total,
        # This solves a different objective from the strict fit. Its bounded
        # numerical budget must not inherit the short strict sweep limit.
        max_iterations=100,
        tolerance=tolerance,
    )
    result[4].update(
        requested=solver,
        candidate_households=system.original.shape[1],
        control_profiles=system.contributions.shape[1],
        fallback_reason=reason,
        strict_iteration_budget=strict_budget,
        strict_iterations=strict_iterations,
    )
    return result


def _observed_strict_attempt(
    system, targets, initial, maximum, tolerance, solver, observed
):
    first_budget = min(maximum, 150) if observed else maximum
    first = system.fit(
        targets,
        initial,
        max_iterations=first_budget,
        tolerance=tolerance,
        solver=solver,
        legacy=_fit_joint_constraints,
    )
    if first[1] or not observed or first_budget == maximum:
        return first, "strict iteration budget exhausted", first[2]
    second_budget = min(maximum - first_budget, 150)
    second = system.fit(
        targets,
        first[0],
        max_iterations=second_budget,
        tolerance=tolerance,
        solver="ipu",
        legacy=_fit_joint_constraints,
    )
    spent = first[2] + second[2]
    scale = max(1.0, float(np.max(np.abs(second[0]))))
    stalled = float(np.max(np.abs(second[0] - first[0]))) <= 1e-10 * scale
    if second[1]:
        return (
            _strict_iteration_result(second, spent, solver),
            "strict fit converged",
            spent,
        )
    if stalled:
        return (
            _strict_iteration_result(second, spent, solver),
            f"strict weights stagnated after {spent} iterations",
            spent,
        )
    remaining = maximum - spent
    if remaining:
        second = system.fit(
            targets,
            second[0],
            max_iterations=remaining,
            tolerance=tolerance,
            solver="ipu",
            legacy=_fit_joint_constraints,
        )
        spent += second[2]
    return (
        _strict_iteration_result(second, spent, solver),
        "strict iteration budget exhausted",
        spent,
    )


def _attach_household_stage_summary(summary, reports):
    for geography, report in reports.items():
        stage = report.get("household_stage")
        if isinstance(stage, dict):
            summary["geographies"][geography]["household_stage"] = {
                key: stage[key] for key in ("converged", "iterations", "max_abs_error")
            }


def _strict_iteration_result(result, spent, solver):
    details = {**result[4], "requested": solver, "strict_iterations": spent}
    return result[0], result[1], spent, result[3], details


def _constraint_specs(
    controls: ControlTable,
    *,
    unit: str,
) -> list[_ConstraintSpec]:
    return [spec for spec, _target in _control_spec_targets(controls, unit=unit)]


def _control_spec_targets(
    controls: ControlTable,
    *,
    unit: str,
) -> list[tuple[_ConstraintSpec, float]]:
    return [
        (
            _ConstraintSpec(
                unit=unit,
                margin=margin.name,
                dimensions=margin.dimensions,
                categories=tuple(
                    cell.categories[dimension] for dimension in margin.dimensions
                ),
            ),
            cell.count,
        )
        for margin in controls.margins
        for cell in margin.cells
    ]


def _constraint_spec_key(
    spec: _ConstraintSpec,
) -> tuple[str, str, tuple[str, ...], tuple[str, ...]]:
    return spec.unit, spec.margin, spec.dimensions, spec.categories


def _encode_linked_contributions(
    contributions: np.ndarray,
) -> tuple[tuple[np.ndarray, np.ndarray], ...]:
    """Compatibility helper for the shared immutable IPU lookup tables."""
    return encode_ipu_contributions(contributions)


def _fit_joint_constraints(
    contributions: np.ndarray,
    targets: np.ndarray,
    *,
    initial_weights: np.ndarray,
    max_iterations: int,
    tolerance: float,
    encoded_contributions: Sequence[tuple[np.ndarray, np.ndarray]] | None = None,
    backend_cache: IPUBackendCache | None = None,
) -> tuple[np.ndarray, bool, int, float]:
    """Run iterative proportional updating over household contribution rows."""
    if max_iterations < 1:
        raise ValueError("max_iterations must be at least 1")
    if tolerance < 0:
        raise ValueError("tolerance must be non-negative")
    if contributions.shape[1] != len(initial_weights):
        raise ValueError("joint calibration contributions do not match households")
    weights = np.asarray(initial_weights, dtype=np.float64).copy()
    if np.any(weights < 0):
        raise ValueError("initial household weights must be non-negative")

    # Linked contributions repeat a few counts (usually 0/1 for households).
    # Evaluate the same exponential once per distinct count, then look it up,
    # instead of recomputing it for every candidate on every iteration.
    encoded_contributions = (
        _encode_linked_contributions(contributions)
        if encoded_contributions is None
        else encoded_contributions
    )

    for row, target in zip(contributions, targets, strict=True):
        if target == 0:
            weights[row > 0] = 0.0
    for row, target in zip(contributions, targets, strict=True):
        if target > 0 and float(row @ weights) <= 0:
            raise StructuralZeroSupportError(
                "a positive linked calibration target has no household support "
                "after applying structural-zero controls"
            )

    support = IPUSupport.prepare(contributions, weights, encoded_contributions)
    if backend_cache is not None:
        accelerated = backend_cache.fit(
            support,
            targets,
            encoded_contributions,
            max_iterations=max_iterations,
            tolerance=tolerance,
        )
        if accelerated is not None:
            return accelerated
    return _fit_ipu_numpy(support, targets, max_iterations, tolerance)


def _fit_ipu_numpy(support, targets, max_iterations, tolerance):
    """Reference sequential updates, also used when optional compilation fails."""
    weights = support.weights
    max_abs_error = float("inf")
    for iteration in range(1, max_iterations + 1):
        for row, target, (codes, exponents) in zip(
            support.matrix, targets, support.encoding, strict=True
        ):
            if target == 0:
                continue
            current = float(row @ weights)
            if current <= 0:
                continue
            log_ratio = min(max(np.log(target / current), -50.0), 50.0)
            weights *= np.exp(log_ratio * exponents)[codes]
        max_abs_error = support.max_error(targets)
        if max_abs_error <= tolerance:
            return support.full_weights, True, iteration, max_abs_error
    return support.full_weights, False, max_iterations, max_abs_error


def _linked_constraint_report(
    specs: Sequence[_ConstraintSpec],
    targets: np.ndarray,
    fitted: np.ndarray,
    *,
    converged: bool,
    iterations: int,
    max_abs_error: float,
    seed_records: int,
    include_issues: bool = True,
) -> dict[str, Any]:
    grouped: dict[
        tuple[str, str, tuple[str, ...]], list[tuple[_ConstraintSpec, float, float]]
    ] = defaultdict(list)
    for spec, target, actual in zip(specs, targets, fitted, strict=True):
        grouped[(spec.unit, spec.margin, spec.dimensions)].append(
            (spec, float(target), float(actual))
        )

    margins: list[dict[str, Any]] = []
    margin_summaries: list[dict[str, Any]] = []
    issues: list[dict[str, Any]] = []
    for (unit, margin_name, dimensions), cells in grouped.items():
        cell_rows: list[dict[str, Any]] = []
        margin_max_abs_error = 0.0
        margin_max_relative_error = 0.0
        for spec, target, actual in cells:
            residual = actual - target
            abs_error = abs(residual)
            categories = dict(zip(dimensions, spec.categories, strict=True))
            margin_max_abs_error = max(margin_max_abs_error, abs_error)
            margin_max_relative_error = max(
                margin_max_relative_error,
                relative_error(abs_error, target),
            )
            cell_rows.append(
                {
                    "categories": categories,
                    "target": target,
                    "fitted": actual,
                    "residual": residual,
                }
            )
            if include_issues and not converged and abs_error > 0:
                issues.append(
                    {
                        "severity": "warning",
                        "kind": "cell_residual",
                        "unit": unit,
                        "margin": margin_name,
                        "categories": categories,
                        "message": f"Residual is {abs_error:.12g} for {categories}.",
                        "tip": (
                            "Review conflicting controls, sparse linked household "
                            "support, and category mappings."
                        ),
                        "abs_error": abs_error,
                    }
                )
        margins.append(
            {
                "unit": unit,
                "name": margin_name,
                "dimensions": list(dimensions),
                "cells": cell_rows,
            }
        )
        margin_summaries.append(
            {
                "unit": unit,
                "name": margin_name,
                "dimensions": list(dimensions),
                "cells": len(cell_rows),
                "target_total": sum(cell[1] for cell in cells),
                "fitted_total": sum(cell[2] for cell in cells),
                "max_abs_error": margin_max_abs_error,
                "max_relative_error": margin_max_relative_error,
            }
        )
    return {
        "calibration_mode": "household_and_person",
        "converged": converged,
        "iterations": iterations,
        "max_abs_error": max_abs_error,
        "seed_records": seed_records,
        "issues": sorted(issues, key=lambda issue: issue["abs_error"], reverse=True),
        "suggested_next_steps": (
            [
                "Inspect the largest household and person residuals; linked "
                "controls may conflict or have too little household support."
            ]
            if issues
            else []
        ),
        "margin_summaries": margin_summaries,
        "margins": margins,
    }


def realize_linked_geography_population(
    households: Sequence[HouseholdRow],
    persons: Sequence[PersonRow],
    *,
    weights_by_geography: dict[str, list[float]],
    geography_column: str,
    household_id_column: str = "synthetic_household_id",
    person_id_column: str = "synthetic_person_id",
) -> tuple[list[HouseholdRow], list[PersonRow]]:
    """Integerize geography weights and copy linked persons into households.

    This is the in-memory form of the realization step. It shares its expansion
    logic with :func:`_write_realized_population_to_csv`; use that function when
    streaming to disk for large runs.
    """

    _require_candidate_linkage(
        households, persons, household_id_column, person_id_column
    )
    realized = _expand_realized_population(
        households,
        persons,
        weights_by_geography=weights_by_geography,
        geography_column=geography_column,
        household_id_column=household_id_column,
        person_id_column=person_id_column,
    )
    household_rows = _frame_to_string_rows(realized.household_frame)
    person_rows = (
        _frame_to_string_rows(realized.person_frame)
        if realized.person_frame is not None
        else []
    )
    return household_rows, person_rows


def calibrate_linked_household_csvs(
    *,
    households_path: Path,
    persons_path: Path,
    controls_path: Path,
    person_controls_path: Path | None = None,
    control_pack: (
        str | Path | synthpopcan.control_packs.ControlPackManifest | None
    ) = None,
    control_pack_evidence: (
        str
        | Path
        | Mapping[str, object]
        | synthpopcan.control_packs.ControlPackEvidence
        | None
    ) = None,
    geography_dimension: str,
    geography_column: str,
    geography_universe: GeographyUniverse | None = None,
    households_out: Path,
    persons_out: Path,
    weights_out: Path | None = None,
    report_out: Path | None = None,
    household_id_column: str = "synthetic_household_id",
    person_id_column: str = "synthetic_person_id",
    weight_field: str | None = None,
    max_iterations: int = 100,
    tolerance: float = 1e-6,
    pool_size: int | None = None,
    subsample_seed: int = 42,
    n_workers: int | None = None,
    record_timing: bool = False,
    joint_solver: str = "ipu",
    zero_target_policy: str = "structural",
    marital_status_controls_path: Path | None = None,
    marital_status_pack: str | None = None,
    integerization: str = "midpoint",
    education_pack: str | None = None,
    education_profile_path: Path | None = None,
    labour_force_pack: str | None = None,
    labour_force_profile_path: Path | None = None,
    work_activity_pack: str | None = None,
    work_activity_profile_path: Path | None = None,
) -> dict[str, Any]:
    """Calibrate linked household/person CSVs to geography controls.

    Parameters
    ----------
    pool_size:
        Maximum number of candidate households to use.  When ``None`` the full
        pool is used.  Values of 5 000–10 000 reproduce aggregate statistics
        (ownership rates, household-size distributions) with near-identical
        accuracy to the full pool while cutting synthesis time by 10× or more.
        Use the full pool only when individual-household uniqueness matters.
    subsample_seed:
        Seed for the candidate subsample drawn when ``pool_size`` is smaller
        than the pool.  Defaults to ``42`` so runs are reproducible by default;
        vary it to assess how sensitive aggregate results are to which
        candidates are drawn.  Ignored when no subsampling happens.  The
        effective seed is recorded in the report's ``subsample`` block.
    n_workers:
        Number of threads for parallel geography fitting.  Defaults to
        ``min(os.cpu_count(), 8)`` when ``None``.
    record_timing:
        Include non-deterministic wall-clock phase timings in the report.
        Disabled by default so otherwise identical reports remain byte stable.
    """

    _validate_integerization(integerization, linked=person_controls_path is not None)
    _validate_zero_target_policy(
        zero_target_policy, has_person_controls=person_controls_path is not None
    )
    if control_pack is None and control_pack_evidence is not None:
        raise ValueError("control_pack_evidence requires control_pack")

    started = time.perf_counter()
    timing_seconds: dict[str, float] = {}

    if (
        geography_universe is not None
        and geography_universe.identifier_column != geography_column
    ):
        raise ValueError(
            "geography universe identifier column must match geography_column"
        )

    # Read independent inputs concurrently; CSV parsing and control loading are
    # I/O-bound at this stage.
    phase_started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=4) as _io_ex:
        _hh_f = _io_ex.submit(_read_csv_rows, households_path)
        _p_f = _io_ex.submit(_read_csv_rows, persons_path)
        _ctrl_f = _io_ex.submit(read_control_table, controls_path)
        _person_ctrl_f = (
            _io_ex.submit(read_control_table, person_controls_path)
            if person_controls_path is not None
            else None
        )
        households = _hh_f.result()
        persons = _p_f.result()
        controls = _ctrl_f.result()
        person_controls = (
            _person_ctrl_f.result() if _person_ctrl_f is not None else None
        )
    timing_seconds["input_loading"] = time.perf_counter() - phase_started

    if not households:
        raise ValueError(f"candidate household CSV has no data rows: {households_path}")

    input_household_count = len(households)
    input_person_count = len(persons)
    subsampled = pool_size is not None and pool_size < len(households)
    households, persons = _select_calibration_candidates(
        households,
        persons,
        pool_size if subsampled else None,
        has_person_controls=person_controls is not None,
        household_id_column=household_id_column,
        person_id_column=person_id_column,
        seed=subsample_seed,
    )

    control_pack, marital_pack = _split_marital_status_pack(
        control_pack, control_pack_evidence, marital_status_pack
    )
    conditional_selections = (
        ("marital_status", marital_pack),
        ("education", education_pack),
        ("labour_force_status", labour_force_pack),
        ("work_activity", work_activity_pack),
    )
    (
        households,
        persons,
        geography_universe,
        control_pack_manifest,
        control_pack_evidence_record,
        control_pack_plan,
    ) = _prepare_calibration_control_pack(
        control_pack,
        control_pack_evidence,
        conditional_selections,
        households,
        persons,
        controls,
        person_controls,
        geography_universe,
        geography_dimension,
        geography_column,
    )
    persons, person_controls, marital_status_provenance = _with_marital_status_controls(
        marital_status_controls_path,
        persons,
        person_controls,
        geography_universe,
        geography_dimension,
        control_pack,
        marital_pack,
    )
    persons, person_controls, profile_provenance = _with_profile_controls(
        persons,
        person_controls,
        geography_universe,
        geography_dimension,
        (
            ("education", education_pack, education_profile_path),
            ("labour_force_status", labour_force_pack, labour_force_profile_path),
            ("work_activity", work_activity_pack, work_activity_profile_path),
        ),
    )
    phase_started = time.perf_counter()
    household_input_report = check_small_area_calibration_inputs(
        households,
        controls,
        geography_dimension=geography_dimension,
    )
    if not household_input_report["passed"]:
        raise ValueError(_format_preflight_error(household_input_report))
    person_input_report: dict[str, Any] | None = None
    if person_controls is not None:
        person_input_report = check_linked_person_calibration_inputs(
            households,
            persons,
            person_controls,
            geography_dimension=geography_dimension,
            household_id_column=household_id_column,
            person_id_column=person_id_column,
        )
        if not person_input_report["passed"]:
            raise ValueError(_format_preflight_error(person_input_report))
        timing_seconds["input_validation"] = time.perf_counter() - phase_started
        phase_started = time.perf_counter()
        fit = fit_linked_by_geography(
            households,
            persons,
            controls,
            person_controls,
            geography_dimension=geography_dimension,
            household_id_column=household_id_column,
            weight_field=weight_field,
            max_iterations=max_iterations,
            tolerance=tolerance,
            n_workers=n_workers,
            joint_solver=joint_solver,
            zero_target_policy=zero_target_policy,
            integerization=integerization,
        )
    else:
        timing_seconds["input_validation"] = time.perf_counter() - phase_started
        phase_started = time.perf_counter()
        fit = fit_households_by_geography(
            households,
            controls,
            geography_dimension=geography_dimension,
            household_id_column=household_id_column,
            weight_field=weight_field,
            max_iterations=max_iterations,
            tolerance=tolerance,
            n_workers=n_workers,
        )
    timing_seconds["calibration"] = time.perf_counter() - phase_started
    phase_started = time.perf_counter()
    realization = _write_realized_population_to_csv(
        households_out,
        persons_out,
        households,
        persons,
        weights_by_geography=fit.weights_by_geography,
        integer_weights_by_geography=_take_integer_weights(fit, integerization),
        geography_column=geography_column,
        household_id_column=household_id_column,
        person_id_column=person_id_column,
    )
    timing_seconds["realization_and_output"] = time.perf_counter() - phase_started
    phase_started = time.perf_counter()
    if person_controls is None:
        _attach_household_realization_reports(
            fit,
            households=households,
            controls=controls,
            geography_dimension=geography_dimension,
            integer_weights_by_geography=realization["integer_weights"],
            tolerance=tolerance,
        )
    timing_seconds["realized_residuals"] = time.perf_counter() - phase_started

    if weights_out:
        phase_started = time.perf_counter()
        _write_weights_csv(
            weights_out,
            households,
            fit.weights_by_geography,
            household_id_column=household_id_column,
            integer_weights_by_geography=realization["integer_weights"],
        )
        timing_seconds["weights_output"] = time.perf_counter() - phase_started

    phase_started = time.perf_counter()
    summary = _small_area_report(
        households=households,
        persons=persons,
        assigned_household_count=realization["assigned_households"],
        assigned_person_count=realization["assigned_persons"],
        assigned_households_by_geography=realization["geographies"],
        assigned_persons_by_geography=realization["persons_by_geography"],
        fit=fit,
        geography_dimension=geography_dimension,
        geography_column=geography_column,
        household_input_report=household_input_report,
        person_input_report=person_input_report,
    )
    _attach_zero_target_policy_summary(summary, zero_target_policy, fit.reports)
    _attach_household_stage_summary(summary, fit.reports)
    summary["subsample"] = {
        "applied": subsampled,
        "pool_size": pool_size,
        "subsample_seed": subsample_seed if subsampled else None,
        "input_households": input_household_count,
        "input_persons": input_person_count,
        "selected_households": len(households),
        "selected_persons": len(persons),
    }
    summary["linked_population"] = _realization_contract(
        realization, households_out, persons_out, geography_column
    )
    if integerization == "swap":
        summary["integerization"] = "swap"
    summary["geography_universe"] = (
        geography_universe.as_dict() if geography_universe is not None else None
    )
    summary["output_integrity"] = realization["output_integrity"]
    summary["methodological_diagnostics"] = build_linked_calibration_validation_profile(
        households,
        persons,
        controls,
        person_controls,
        fit.weights_by_geography,
        realization["integer_weights"],
        geography_dimension=geography_dimension,
        geography_column=geography_column,
        household_id_column=household_id_column,
        fractional_tolerance=tolerance,
    )
    summary["control_pack"] = (
        control_pack_manifest.as_dict() if control_pack_manifest is not None else None
    )
    summary["control_pack_evidence"] = (
        control_pack_evidence_record.as_dict()
        if control_pack_evidence_record is not None
        else None
    )
    summary["control_pack_plan"] = control_pack_plan
    summary.update(marital_status_provenance)
    summary.update(profile_provenance)
    timing_seconds["report_construction"] = time.perf_counter() - phase_started
    timing_seconds["total_before_report_write"] = time.perf_counter() - started
    if record_timing:
        summary["timing_seconds"] = timing_seconds
    if report_out:
        report_out.parent.mkdir(parents=True, exist_ok=True)
        report_out.write_text(json.dumps(summary, indent=2, sort_keys=True))
    return summary


def _realize_control_weights(method, contributions, weights, targets):
    counts = np.asarray(integerize_weights(weights.tolist()), dtype=np.int64)
    if method == "swap":
        counts = improve_integer_weights(contributions, weights, counts, targets)
        return counts, {"integer_weights": counts.tolist()}
    return counts, {}


def _validate_integerization(method: str, *, linked: bool) -> None:
    if method not in {"midpoint", "swap"}:
        raise ValueError("integerization must be midpoint or swap")
    if method == "swap" and not linked:
        raise ValueError("Swap integerization requires linked person controls")


def _take_integer_weights(fit: GeographyHouseholdFit, method: str):
    if method == "midpoint":
        return None
    return {geo: report.pop("integer_weights") for geo, report in fit.reports.items()}


def _prepare_calibration_control_pack(
    control_pack,
    control_pack_evidence,
    conditional_selections,
    households,
    persons,
    controls,
    person_controls,
    geography_universe,
    geography_dimension,
    geography_column,
):
    if control_pack is None:
        _validate_conditional_pack_selection(
            None, geography_universe, conditional_selections
        )
        return households, persons, geography_universe, None, None, None

    if person_controls is None:
        raise ValueError("control_pack requires person_controls_path")
    from synthpopcan.control_packs import (
        apply_control_pack_derivations,
        load_control_pack,
        load_control_pack_evidence,
        plan_control_pack,
    )

    control_pack_manifest = load_control_pack(control_pack)
    if control_pack_manifest.geography_column != geography_dimension:
        raise ValueError(
            "control pack geography column "
            f"{control_pack_manifest.geography_column!r} does not match "
            f"geography_dimension {geography_dimension!r}"
        )
    pack_geography_universe = GeographyUniverse(
        census_vintage=control_pack_manifest.census_vintage,
        geography_level=control_pack_manifest.geography_level,
        identifier_namespace=control_pack_manifest.identifier_namespace,
        identifier_column=geography_column,
    )
    if geography_universe is not None:
        if geography_universe.canonical_key != pack_geography_universe.canonical_key:
            raise ValueError(
                "geography universe is incompatible with the selected control pack"
            )
    else:
        geography_universe = pack_geography_universe
    _validate_conditional_pack_selection(
        control_pack_manifest, geography_universe, conditional_selections
    )
    has_conditional_pack = any(pack is not None for _, pack in conditional_selections)
    control_pack_evidence_record = (
        load_control_pack_evidence(control_pack_evidence)
        if control_pack_evidence is not None
        else None
    )
    pack_persons = _broad_pack_persons(persons) if has_conditional_pack else persons
    control_pack_plan = plan_control_pack(
        control_pack_manifest,
        households,
        pack_persons,
        controls,
        person_controls,
        evidence=control_pack_evidence_record,
    )
    if not control_pack_plan["passed"]:
        raise ValueError(_format_control_pack_plan_error(control_pack_plan))
    households, derived_persons = apply_control_pack_derivations(
        control_pack_manifest, households, pack_persons
    )
    if has_conditional_pack:
        for original, derived in zip(persons, derived_persons, strict=True):
            if "AGEGRP" in original:
                derived["AGEGRP"] = original["AGEGRP"]
    persons = derived_persons

    return (
        households,
        persons,
        geography_universe,
        control_pack_manifest,
        control_pack_evidence_record,
        control_pack_plan,
    )


def _broad_pack_persons(persons):
    # Map hierarchical PUMF ages to equivalent groups in the frozen broad
    # pack crosswalk. The caller restores the original codes after derivation.
    broad_age_codes = {"3": "4", "12": "14", "13": "14"}
    return [
        {**person, "AGEGRP": broad_age_codes[age]}
        if (age := person.get("AGEGRP")) in broad_age_codes
        else person
        for person in persons
    ]


def _validate_conditional_pack_selection(
    broad_pack: synthpopcan.control_packs.ControlPackManifest | None,
    geography: GeographyUniverse | None,
    selections: Sequence[tuple[str, str | None]],
) -> None:
    from synthpopcan._conditional_pack_catalogue import describe_conditional_pack

    for family, identifier in selections:
        if identifier is None:
            continue
        definition = describe_conditional_pack(identifier)
        label = family.replace("_", "-")
        if definition is None or definition["family"] != family:
            raise ValueError(f"Unknown {label} pack {identifier!r}")
        identity = (
            definition["census_vintage"],
            definition["geography_level"],
            definition["identifier_namespace"],
        )
        if geography is None or geography.canonical_key != identity:
            raise ValueError(
                f"{identifier} requires its matching Statistics Canada CT geography"
            )
        if (
            broad_pack is not None
            and broad_pack.definition_sha256
            != definition["compatible_broad_definition_sha256"]
        ):
            expected = definition["compatible_broad_pack"]
            raise ValueError(
                f"{identifier} requires broad pack {expected} with its built-in "
                f"definition when combined with a control pack; "
                f"got {broad_pack.identifier}"
            )


def _with_profile_controls(
    persons: list[dict[str, str]],
    controls: ControlTable | None,
    geography: GeographyUniverse | None,
    dimension: str,
    selections: Sequence[tuple[str, str | None, Path | None]],
) -> tuple[list[dict[str, str]], ControlTable | None, dict[str, object]]:
    from synthpopcan._conditional_controls import apply_builtin_profile_pack

    provenance: dict[str, object] = {}
    for family, pack, path in selections:
        if path is None and pack is None:
            continue
        if path is None or pack is None or controls is None or geography is None:
            raise ValueError(
                f"{family.replace('_', '-').capitalize()} calibration requires a pack, "
                "a Profile, normalized person controls and a Census geography identity"
            )
        persons, controls, evidence = apply_builtin_profile_pack(
            path, persons, controls, geography, dimension, pack, family
        )
        provenance.update(evidence)
    return persons, controls, provenance


def _split_marital_status_pack(pack, evidence, marital_pack):
    from synthpopcan._marital_status_packs import PACKS

    if not isinstance(pack, str) or pack not in PACKS:
        return pack, marital_pack
    if marital_pack is not None:
        raise ValueError("Select the marital-status pack once")
    if evidence is not None:
        raise ValueError(
            "Built-in marital-status packs use --marital-status-controls evidence"
        )
    return None, pack


def _with_marital_status_controls(
    path: Path | None,
    persons: list[dict[str, str]],
    controls: ControlTable | None,
    geography: GeographyUniverse | None,
    dimension: str,
    pack: object,
    marital_pack: str | None,
) -> tuple[list[dict[str, str]], ControlTable | None, dict[str, object]]:
    if path is None and marital_pack is None:
        return persons, controls, {}
    if (
        path is None
        or controls is None
        or geography is None
        or (pack is not None and marital_pack is None)
    ):
        raise ValueError(
            "Marital-status calibration requires --marital-status-controls, "
            "normalized person controls and an explicit Census geography identity. "
            "Choose a marital-status pack for a source CSV or omit the pack for JSON."
        )
    from synthpopcan._conditional_controls import (
        apply_builtin_marital_status_pack,
        load_marital_status_controls,
    )

    if marital_pack is not None:
        from synthpopcan._marital_status_packs import PACKS

        if marital_pack not in PACKS:
            raise ValueError(f"Unknown marital-status pack {marital_pack!r}")
        return apply_builtin_marital_status_pack(
            path, persons, controls, geography, dimension, marital_pack
        )
    return load_marital_status_controls(path, persons, controls, geography, dimension)


def _realization_contract(realization, households_path, persons_path, geography_column):
    shapes = realization.get("table_shapes")
    if shapes is None:
        return build_linked_population_contract(
            households_path, persons_path, geography_column=geography_column
        )
    return build_linked_population_contract_from_shapes(
        households_path,
        persons_path,
        household_columns=shapes["households"][0],
        household_rows=shapes["households"][1],
        person_columns=shapes["persons"][0],
        person_rows=shapes["persons"][1],
        geography_column=geography_column,
    )


def _attach_household_realization_reports(
    fit: GeographyHouseholdFit,
    *,
    households: Sequence[HouseholdRow],
    controls: ControlTable,
    geography_dimension: str,
    integer_weights_by_geography: dict[str, list[int]],
    tolerance: float,
) -> None:
    """Add independently recalculated integer-output residuals to fit reports."""

    controls_for_geographies = controls_by_geography(
        controls, geography_dimension=geography_dimension
    )
    for geography, integer_weights in integer_weights_by_geography.items():
        geo_controls = controls_for_geographies[geography]
        margins = geo_controls.to_ipf_margins()
        realized_weights = [float(weight) for weight in integer_weights]
        max_abs_error = calculate_max_abs_error(households, realized_weights, margins)
        realized_result = IPFResult(
            households,
            realized_weights,
            max_abs_error <= tolerance,
            0,
            max_abs_error,
        )
        fit.reports[geography]["realized"] = build_ipf_fit_report(
            geo_controls, realized_result
        )


def _format_preflight_error(report: dict[str, Any]) -> str:
    issues = report.get("issues", [])
    if not isinstance(issues, list) or not issues:
        return "small-area calibration inputs did not pass preflight checks"
    first = issues[0]
    if not isinstance(first, dict):
        return "small-area calibration inputs did not pass preflight checks"
    message = str(first.get("message", "small-area calibration input mismatch"))
    tip = str(first.get("tip", "")).strip()
    if tip:
        return f"{message} {tip}"
    return message


def _format_control_pack_plan_error(plan: Mapping[str, object]) -> str:
    issues = plan.get("issues", [])
    if not isinstance(issues, list) or not issues:
        return "control-pack feasibility plan did not pass"
    messages = [
        str(issue.get("message", "control-pack feasibility issue"))
        for issue in issues
        if isinstance(issue, Mapping) and issue.get("severity") == "error"
    ]
    if not messages:
        return "control-pack feasibility plan did not pass"
    return "control-pack feasibility plan did not pass: " + "; ".join(messages[:3])


def _control_dimensions(margins: Sequence[ControlMargin]) -> tuple[str, ...]:
    seen: list[str] = []
    for margin in margins:
        for dimension in margin.dimensions:
            if dimension not in seen:
                seen.append(dimension)
    return tuple(seen)


def _read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _require_candidate_linkage(
    households, persons, household_id_column, person_id_column
):
    issues, _ = _candidate_linkage_issues(
        households, persons, household_id_column, person_id_column
    )
    if issues:
        raise ValueError(_format_preflight_error({"issues": issues}))


def _select_calibration_candidates(
    households: list[HouseholdRow],
    persons: list[PersonRow],
    pool_size: int | None,
    *,
    has_person_controls: bool,
    household_id_column: str,
    person_id_column: str,
    seed: int,
) -> tuple[list[HouseholdRow], list[PersonRow]]:
    # Validate before selection can hide invalid links. The person preflight
    # checks linkage for the unsampled joint fit.
    if pool_size is not None or not has_person_controls:
        _require_candidate_linkage(
            households, persons, household_id_column, person_id_column
        )
    if pool_size is None:
        return households, persons
    return _subsample_candidates(
        households,
        persons,
        pool_size,
        household_id_column=household_id_column,
        seed=seed,
    )


def _subsample_candidates(
    households: list[HouseholdRow],
    persons: list[PersonRow],
    pool_size: int,
    *,
    household_id_column: str,
    seed: int = 42,
) -> tuple[list[HouseholdRow], list[PersonRow]]:
    """Return a random subsample of the candidate pool with consistent persons."""
    rng = np.random.default_rng(seed)
    indices = rng.choice(len(households), size=pool_size, replace=False)
    selected_hh = [households[int(i)] for i in indices]
    selected_ids = {hh[household_id_column] for hh in selected_hh}
    selected_persons = [
        p for p in persons if p.get(household_id_column, "") in selected_ids
    ]
    return selected_hh, selected_persons


@dataclass(frozen=True)
class _RealizedPopulation:
    """Expanded household/person frames plus realization metadata."""

    household_frame: pd.DataFrame
    person_frame: pd.DataFrame | None
    integer_weights: dict[str, list[int]]
    assigned_by_geography: dict[str, int]
    assigned_persons_by_geography: dict[str, int]
    assigned_households: int
    assigned_persons: int


def _build_replication_index(
    df_hh: pd.DataFrame,
    df_p: pd.DataFrame | None,
    weights_by_geography: dict[str, list[float]],
    household_id_column: str,
    integer_weights_by_geography: dict[str, list[int]] | None = None,
):
    linked_sizes = None
    if df_p is not None:
        persons_per_household = df_p[household_id_column].value_counts().to_dict()
        linked_sizes = (
            df_hh[household_id_column]
            .map(persons_per_household.get)
            .fillna(0)
            .to_numpy(dtype=np.int64)
        )

    # --- Build expand index across all geographies ---
    # Integerize once per geography; the caller reuses the result for the
    # weights CSV without re-calling integerize_weights.
    integer_weights: dict[str, list[int]] = {}
    expected_counts: dict[str, tuple[int, int]] = {}
    idx_parts: list[np.ndarray] = []
    geo_parts: list[np.ndarray] = []
    for geography in sorted(weights_by_geography):
        weights = weights_by_geography[geography]
        if len(weights) != len(df_hh):
            raise ValueError(
                f"weights for geography {geography!r} do not match household rows"
            )
        int_w = (
            integerize_weights(weights)
            if integer_weights_by_geography is None
            else integer_weights_by_geography[geography]
        )
        integer_weights[geography] = int_w
        counts = np.asarray(int_w, dtype=np.intp)
        expected_counts[geography] = (
            int(counts.sum()),
            int(counts @ linked_sizes) if linked_sizes is not None else 0,
        )
        nonzero = np.where(counts > 0)[0]
        repeated = np.repeat(nonzero, counts[nonzero])
        idx_parts.append(repeated)
        geo_parts.append(np.full(len(repeated), geography, dtype=object))

    all_idxs = np.concatenate(idx_parts)  # (total_households,)
    all_geos = np.concatenate(geo_parts)  # (total_households,)
    return all_idxs, all_geos, integer_weights, expected_counts


def _expand_realized_population(
    households: Sequence[HouseholdRow],
    persons: Sequence[PersonRow],
    *,
    weights_by_geography: dict[str, list[float]],
    geography_column: str,
    household_id_column: str,
    person_id_column: str,
    integer_weights_by_geography: dict[str, list[int]] | None = None,
) -> _RealizedPopulation:
    """Integerize geography weights and expand candidates into assigned frames.

    This is the single realization implementation shared by the in-memory
    :func:`realize_linked_geography_population` and the streaming
    :func:`_write_realized_population_to_csv`. It assigns each integerized
    household copy a ``{geography}-{n}`` identifier and fans linked persons out
    into every household copy, inheriting the assigned geography.
    """

    if not households:
        raise ValueError("at least one candidate household row is required")
    if not weights_by_geography:
        raise ValueError("at least one target geography is required")

    import pandas as pd

    df_hh = pd.DataFrame(households)
    df_p = pd.DataFrame(persons) if persons else None
    all_idxs, all_geos, integer_weights, expected_counts = _build_replication_index(
        df_hh,
        df_p,
        weights_by_geography,
        household_id_column,
        integer_weights_by_geography,
    )
    n_hh = len(all_idxs)

    # --- Expand households ---
    df_hh_exp = df_hh.iloc[all_idxs].reset_index(drop=True)
    df_hh_exp["source_candidate_household_id"] = df_hh_exp[household_id_column].values
    df_hh_exp[geography_column] = all_geos

    # Build sequential IDs with numpy string ops — 2× faster than a Python
    # f-string loop over millions of rows.
    seq = np.arange(1, n_hh + 1, dtype=np.int64)
    sep = np.full(n_hh, "-", dtype="U1")
    new_hh_ids = np.char.add(np.char.add(all_geos.astype("U"), sep), seq.astype("U"))
    df_hh_exp[household_id_column] = new_hh_ids
    df_hh_exp["_new_hh_id"] = new_hh_ids
    df_hh_exp["_cand_idx"] = all_idxs

    hh_extra = [
        c
        for c in [geography_column, "source_candidate_household_id"]
        if c not in df_hh.columns
    ]
    hh_cols = list(df_hh.columns) + hh_extra
    household_frame = df_hh_exp[hh_cols]

    # --- Expand persons ---
    person_frame: pd.DataFrame | None = None
    n_p = 0
    if df_p is not None:
        df_hh_idx = df_hh[[household_id_column]].copy()
        df_hh_idx["_cand_idx"] = np.arange(len(df_hh), dtype=np.int32)
        df_p_idx = df_p.merge(df_hh_idx, on=household_id_column, how="left")

        df_p_exp = df_p_idx.merge(
            df_hh_exp[["_cand_idx", "_new_hh_id", geography_column]],
            on="_cand_idx",
            how="inner",
        )
        df_p_exp["source_candidate_person_id"] = df_p_exp[person_id_column]
        df_p_exp[household_id_column] = df_p_exp["_new_hh_id"]
        geo_col = (
            f"{geography_column}_y"
            if f"{geography_column}_x" in df_p_exp.columns
            else geography_column
        )
        df_p_exp[geography_column] = df_p_exp[geo_col]
        n_p = len(df_p_exp)
        seq_p = np.arange(1, n_p + 1, dtype=np.int64)
        sep_p = np.full(n_p, "-", dtype="U1")
        df_p_exp[person_id_column] = np.char.add(
            np.char.add(df_p_exp[geography_column].values.astype("U"), sep_p),
            seq_p.astype("U"),
        )

        p_extra = [
            c
            for c in [geography_column, "source_candidate_person_id"]
            if c not in df_p.columns
        ]
        p_cols = [c for c in list(df_p.columns) + p_extra if c in df_p_exp.columns]
        person_frame = pd.DataFrame(df_p_exp[p_cols])

    assigned_by_geography = df_hh_exp[geography_column].value_counts().to_dict()
    assigned_persons_by_geography = (
        person_frame[geography_column].value_counts().to_dict()
        if person_frame is not None
        else {}
    )

    _check_replication_counts(
        expected_counts, assigned_by_geography, assigned_persons_by_geography
    )

    return _RealizedPopulation(
        household_frame=household_frame,
        person_frame=person_frame,
        integer_weights=integer_weights,
        assigned_by_geography=assigned_by_geography,
        assigned_persons_by_geography=assigned_persons_by_geography,
        assigned_households=n_hh,
        assigned_persons=n_p,
    )


def _check_replication_counts(expected_counts, assigned_households, assigned_persons):
    for geography, (expected_households, expected_persons) in expected_counts.items():
        if (
            assigned_households.get(geography, 0) != expected_households
            or assigned_persons.get(geography, 0) != expected_persons
        ):
            raise ValueError(
                f"Realized household/person counts for {geography!r} "
                "do not match the replication weights and candidate links."
            )


def _frame_to_string_rows(frame: pd.DataFrame) -> list[dict[str, str]]:
    """Convert a realized frame to list-of-dict rows with string values."""

    return [
        {str(column): str(value) for column, value in record.items()}
        for record in frame.fillna("").to_dict("records")
    ]


def _write_realized_population_to_csv(
    households_path: Path,
    persons_path: Path,
    households: Sequence[HouseholdRow],
    persons: Sequence[PersonRow],
    *,
    weights_by_geography: dict[str, list[float]],
    geography_column: str,
    household_id_column: str,
    person_id_column: str,
    integer_weights_by_geography: dict[str, list[int]] | None = None,
) -> dict[str, Any]:
    realized = _expand_realized_population(
        households,
        persons,
        weights_by_geography=weights_by_geography,
        integer_weights_by_geography=integer_weights_by_geography,
        geography_column=geography_column,
        household_id_column=household_id_column,
        person_id_column=person_id_column,
    )

    households_path.parent.mkdir(parents=True, exist_ok=True)
    household_integrity = _write_frame_with_integrity(
        realized.household_frame,
        households_path,
    )

    persons_path.parent.mkdir(parents=True, exist_ok=True)
    if realized.person_frame is not None:
        person_integrity = _write_frame_with_integrity(
            realized.person_frame,
            persons_path,
        )
    else:
        persons_path.write_text("")
        person_integrity = {
            "sha256": hashlib.sha256(b"").hexdigest(),
            "byte_size": 0,
        }

    return {
        "table_shapes": _realized_table_shapes(realized),
        "assigned_households": realized.assigned_households,
        "assigned_persons": realized.assigned_persons,
        "geographies": realized.assigned_by_geography,
        "persons_by_geography": realized.assigned_persons_by_geography,
        "integer_weights": realized.integer_weights,
        "output_integrity": {
            "households": household_integrity,
            "persons": person_integrity,
        },
    }


def _realized_table_shapes(realized: _RealizedPopulation):
    if realized.person_frame is None:
        return None
    return {
        "households": (
            list(realized.household_frame.columns),
            realized.assigned_households,
        ),
        "persons": (list(realized.person_frame.columns), realized.assigned_persons),
    }


class _HashingTextWriter:
    """Buffer text and hash the exact UTF-8 bytes sent to a binary handle."""

    def __init__(self, handle: Any) -> None:
        self._handle = handle
        self._digest = hashlib.sha256()
        self.byte_size = 0
        self._pending: list[str] = []
        self._characters = 0

    def write(self, value: str) -> int:
        self._pending.append(value)
        self._characters += len(value)
        if self._characters >= 1048576:
            self.flush()
        return len(value)

    def flush(self) -> None:
        if self._pending:
            encoded = "".join(self._pending).encode("utf-8")
            self._handle.write(encoded)
            self._digest.update(encoded)
            self.byte_size += len(encoded)
            self._pending.clear()
            self._characters = 0
        self._handle.flush()

    @property
    def sha256(self) -> str:
        return self._digest.hexdigest()


_NATIVE_WRITE_ROWS = 10_000
_NATIVE_WRITE_CHUNK_ROWS = 65_536


def _try_write_string_frame(frame, path):
    """Bound conversion memory; restart pandas output on unsupported values."""
    if len(frame) < _NATIVE_WRITE_ROWS or len(frame.columns) < 2:
        return None
    import pandas as pd

    if any(
        not isinstance(name, str) or not isinstance(dtype, pd.StringDtype)
        for name, dtype in frame.dtypes.items()
    ):
        return None
    from synthpopcan._columnar_csv import BoundedCSVFallbackError, load_polars

    pl = load_polars()
    if pl is None:
        return None
    try:
        return _write_string_chunks(frame, path, pl)
    except (TypeError, BoundedCSVFallbackError, pl.exceptions.PolarsError):
        return None


def _write_string_chunks(frame, path, pl):
    from synthpopcan._columnar_csv import BoundedCSVFallbackError

    schema = {name: pl.String for name in frame.columns}
    unusual_value = pl.any_horizontal(pl.all().str.contains(r"[\r\x00]")).any()
    empty_as_null = pl.all().replace("", None)
    with path.open("wb") as handle:
        writer = _HashingTextWriter(handle)
        if any("\r" in name or "\x00" in name for name in frame.columns):
            raise BoundedCSVFallbackError("unusual CSV serialization value")
        for start in range(0, len(frame), _NATIVE_WRITE_CHUNK_ROWS):
            block = pl.DataFrame(
                {
                    name: frame[name]
                    .iloc[start : start + _NATIVE_WRITE_CHUNK_ROWS]
                    .to_numpy(copy=False)
                    for name in frame.columns
                },
                schema=schema,
                strict=True,
            )
            if block.select(unusual_value).item():
                raise BoundedCSVFallbackError("unusual CSV serialization value")
            writer.write(
                block.with_columns(empty_as_null).write_csv(
                    include_header=start == 0,
                    line_terminator=os.linesep,
                    quote_style="necessary",
                )
            )
        writer.flush()
    return {"sha256": writer.sha256, "byte_size": writer.byte_size}


def _write_frame_with_integrity(
    frame: pd.DataFrame,
    path: Path,
) -> dict[str, object]:
    native = _try_write_string_frame(frame, path)
    if native is not None:
        return native
    with path.open("wb") as handle:
        hashing_handle = _HashingTextWriter(handle)
        frame.to_csv(cast(Any, hashing_handle), index=False)
        hashing_handle.flush()
    return {
        "sha256": hashing_handle.sha256,
        "byte_size": hashing_handle.byte_size,
    }


def _write_weights_csv(
    path: Path,
    households: Sequence[HouseholdRow],
    weights_by_geography: dict[str, list[float]],
    *,
    household_id_column: str,
    integer_weights_by_geography: dict[str, list[int]] | None = None,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=(
                "target_geography",
                "source_candidate_household_id",
                "weight",
                "integer_weight",
            ),
        )
        writer.writeheader()
        for geography in sorted(weights_by_geography):
            weights = weights_by_geography[geography]
            if integer_weights_by_geography is not None:
                integer_weights = integer_weights_by_geography[geography]
            else:
                integer_weights = integerize_weights(weights)
            for household, weight, integer_weight in zip(
                households,
                weights,
                integer_weights,
                strict=True,
            ):
                writer.writerow(
                    {
                        "target_geography": geography,
                        "source_candidate_household_id": household[household_id_column],
                        "weight": format_csv_number(weight),
                        "integer_weight": integer_weight,
                    }
                )


def _small_area_report(
    *,
    households: Sequence[HouseholdRow],
    persons: Sequence[PersonRow],
    assigned_household_count: int,
    assigned_person_count: int,
    assigned_households_by_geography: dict[str, int],
    assigned_persons_by_geography: dict[str, int],
    fit: GeographyHouseholdFit,
    geography_dimension: str,
    geography_column: str,
    household_input_report: dict[str, Any],
    person_input_report: dict[str, Any] | None,
) -> dict[str, Any]:
    non_converged = sorted(
        geography
        for geography, report in fit.reports.items()
        if not report["converged"]
    )
    all_errors = [report["max_abs_error"] for report in fit.reports.values()]
    realized_errors = [
        float(realized.get("max_abs_error", 0.0))
        for report in fit.reports.values()
        if isinstance((realized := report.get("realized")), dict)
    ]
    largest_residuals = _largest_small_area_residuals(fit.reports)
    realized_max_abs_error = max(realized_errors) if realized_errors else None
    calibration_mode = (
        "household_and_person" if person_input_report is not None else "household_only"
    )
    return {
        "schema_version": (
            "synthpopcan-small-area-linked-calibration-v2"
            if person_input_report is not None
            else "synthpopcan-small-area-linked-calibration-v1"
        ),
        "calibration_mode": calibration_mode,
        "geography_dimension": geography_dimension,
        "geography_column": geography_column,
        "candidate_households": len(households),
        "candidate_persons": len(persons),
        "assigned_households": assigned_household_count,
        "assigned_persons": assigned_person_count,
        "summary": {
            "total_geographies": len(fit.reports),
            "converged_count": len(fit.reports) - len(non_converged),
            "non_converged_count": len(non_converged),
            "max_abs_error": max(all_errors) if all_errors else 0.0,
            "non_converged_geographies": non_converged,
            "largest_residuals": largest_residuals,
            "realized_max_abs_error": realized_max_abs_error,
        },
        "suggested_next_steps": _suggest_small_area_next_steps(
            non_converged=non_converged,
            largest_residuals=largest_residuals,
            realized_max_abs_error=realized_max_abs_error,
        ),
        "input_checks": {
            "household": household_input_report,
            "person": person_input_report,
        },
        "geographies": {
            geography: {
                "converged": report["converged"],
                "iterations": report["iterations"],
                "joint_solver": report.get("joint_solver"),
                "max_abs_error": report["max_abs_error"],
                "assigned_households": assigned_households_by_geography.get(
                    geography,
                    0,
                ),
                "assigned_persons": assigned_persons_by_geography.get(
                    geography,
                    0,
                ),
                "margin_summaries": report["margin_summaries"],
                "realized_margin_summaries": (
                    report.get("realized", {}).get("margin_summaries", [])
                    if isinstance(report.get("realized"), dict)
                    else []
                ),
            }
            for geography, report in sorted(fit.reports.items())
        },
    }


def _largest_small_area_residuals(
    reports: dict[str, dict[str, Any]],
    *,
    limit: int = 10,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for geography, report in reports.items():
        for margin in report.get("margins", []):
            margin_name = str(margin.get("name", ""))
            dimensions = list(margin.get("dimensions", []))
            for cell in margin.get("cells", []):
                residual = float(cell.get("residual", 0.0))
                abs_error = abs(residual)
                if abs_error <= 1e-9:
                    continue
                target = float(cell.get("target", 0.0))
                row = {
                    "geography": geography,
                    "margin": margin_name,
                    "dimensions": dimensions,
                    "categories": dict(cell.get("categories", {})),
                    "target": target,
                    "fitted": float(cell.get("fitted", 0.0)),
                    "residual": residual,
                    "abs_error": abs_error,
                    "relative_error": relative_error(abs_error, target),
                }
                if margin.get("unit"):
                    row["unit"] = str(margin["unit"])
                rows.append(row)
    return sorted(
        rows,
        key=lambda row: (
            -float(row["abs_error"]),
            str(row["geography"]),
            str(row["margin"]),
            tuple(row["categories"].items()),
        ),
    )[:limit]


def _suggest_small_area_next_steps(
    *,
    non_converged: Sequence[str],
    largest_residuals: Sequence[dict[str, Any]],
    realized_max_abs_error: float | None = None,
) -> list[str]:
    steps: list[str] = []
    if largest_residuals:
        steps.append(
            "Review the largest residual rows first; they identify the geography, "
            "margin, and category that the calibration could not satisfy."
        )
    if non_converged:
        steps.append(
            "For non-converged geographies, check whether controls conflict, "
            "categories were mapped consistently, or the candidate pool lacks "
            "enough matching households. Test joint feasibility under the "
            "selected zero policy before increasing iterations. Review or "
            "reconcile conflicting targets, expand candidate support, or "
            "exclude the tract from exact-fit results."
        )
    if realized_max_abs_error is not None and realized_max_abs_error > 1e-9:
        steps.append(
            "Review the realized margin summaries: integer household selection "
            "introduced residuals after the fractional household/person fit."
        )
    return steps

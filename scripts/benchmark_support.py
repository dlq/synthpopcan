"""Measure one structural-zero support arm on prepared 2021 Census tracts.

Run each arm in a fresh process on macOS or Linux with the performance extra.
See docs/records/scipy-support-2026-12-29.md for paired invocations.
"""

from __future__ import annotations

import argparse
import json
import resource
import sys
from dataclasses import replace
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter
from typing import Any

from synthpopcan._candidate_preparation import (
    prepare_candidates,
    read_records,
    select_support,
    write_records,
)
from synthpopcan._population_preparation import audit_population
from synthpopcan.geography import statcan_geography_universe
from synthpopcan.linked_schema import read_linked_population_contract
from synthpopcan.tree import validate_linked_population_files
from synthpopcan.workflows.prepared_calibration import _read_plan
from synthpopcan.workflows.small_area import (
    SmallAreaCalibrationRequest,
    calibrate_small_area_files,
)


def _subset_controls(source: Path, output: Path, tracts: set[str]) -> Path:
    fields, rows = read_records(source)
    selected = [row for row in rows if row["ct"] in tracts]
    if {row["ct"] for row in selected} != tracts:
        raise ValueError(f"Missing requested zero-collective tracts in {source}")
    path = output / source.name
    write_records(path, fields, selected)
    return path


def _measure(args: argparse.Namespace, work: Path) -> dict[str, Any]:
    selected = work / "selected"
    population = work / "population"
    request = SmallAreaCalibrationRequest(
        candidate_households_path=selected / "households.csv",
        candidate_persons_path=selected / "persons.csv",
        controls_path=args.controls,
        output_dir=population,
        geography_dimension="ct",
        geography_column="ct",
        geography_universe=statcan_geography_universe(2021, "ct", "ct"),
        joint_solver="hybrid",
        n_workers=2,
        max_iterations=16,
        tolerance=0.01,
    )
    plan = _read_plan(request)  # Validate plan and receipts before subsetting.
    if not any(batch["name"] == "zero-collective" for batch in plan["batches"]):
        raise ValueError("The prepared plan has no zero-collective batch")
    batch = args.controls / "zero-collective"
    tracts = set(args.tracts)
    hh = _subset_controls(batch / "household-controls.csv", work, tracts)
    pp = _subset_controls(batch / "person-controls.csv", work, tracts)

    start = perf_counter()
    preparation = prepare_candidates(
        args.candidates,
        selected,
        require_gender=True,
        pool_size=args.pool_size,
        seed=args.subsample_seed,
        augment_support=args.augment_support,
        controls_path=hh,
        person_controls_path=pp,
    )
    contract = read_linked_population_contract(selected / "manifest.json")
    fit = replace(
        request,
        controls_path=hh,
        person_controls_path=pp,
        licensing=contract.get("licensing"),
    )
    prepared = perf_counter()
    result = calibrate_small_area_files(fit)
    finished = perf_counter()
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss

    # Stop the clock and sample memory before the independent checks. Re-solve
    # on each retained pool, including the arm without feasibility augmentation.
    _, checks = select_support(
        read_records(fit.candidate_households_path)[1],
        read_records(fit.candidate_persons_path)[1],
        hh,
        pp,
        preparation["selected_households"],
        args.subsample_seed,
    )
    if not validate_linked_population_files(
        result.households_path, result.persons_path
    )["passed"]:
        raise ValueError("Invalid assigned household/person links")
    audit = audit_population(population, (hh,), (pp,), work)
    summary = result.details["summary"]
    if (
        audit["unexpected_categories"]
        or audit["max_abs_error"] != summary["realized_max_abs_error"]
    ):
        raise ValueError("Realized control audit failed")
    return {
        "seed": args.subsample_seed,
        "pool_size": args.pool_size,
        "augmented": args.augment_support,
        "households": preparation["selected_households"],
        "persons": preparation["selected_persons"],
        "lp_status": {item["ct"]: item["solver_status"] for item in checks},
        "feasible": sum(item["feasible"] for item in checks),
        "non_converged": summary["non_converged_geographies"],
        "converged": summary["converged_count"],
        "fractional_max": summary["max_abs_error"],
        "median_tract_max": median(
            g["max_abs_error"] for g in result.details["geographies"].values()
        ),
        "integer_max": audit["max_abs_error"],
        "integer_p95": audit["p95_abs_error"],
        "integer_exact": audit["matched_exactly"],
        "cells": audit["control_cells"],
        "preparation_s": prepared - start,
        "fit_and_output_s": finished - prepared,
        "total_s": finished - start,
        "peak_mib": peak / (2**20 if sys.platform == "darwin" else 2**10),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidates", type=Path)
    parser.add_argument("controls", type=Path)
    parser.add_argument("--tracts", nargs="+", required=True)
    parser.add_argument("--pool-size", type=int, default=20_000)
    parser.add_argument("--subsample-seed", type=int, default=42)
    parser.add_argument("--augment-support", action="store_true")
    args = parser.parse_args()
    if args.pool_size < 1 or len(set(args.tracts)) != len(args.tracts):
        parser.error("Supply a positive pool size and distinct tract IDs.")
    with TemporaryDirectory() as directory:
        print(json.dumps(_measure(args, Path(directory))))


if __name__ == "__main__":
    main()

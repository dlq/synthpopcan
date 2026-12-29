"""Fit prepared municipal controls against one shared candidate pool."""

from __future__ import annotations

import csv
import math
import zlib
from dataclasses import fields
from pathlib import Path
from typing import TYPE_CHECKING, TypeGuard, cast
from zipfile import BadZipFile

import click
import numpy as np

from synthpopcan.cli_errors import FriendlyCommand
from synthpopcan.cli_output import write_json_object, write_output
from synthpopcan.workflows.preparation import publish_preparation

if TYPE_CHECKING:
    from synthpopcan.regional import RegionalInput, RegionalReport


def _identifiers(values: np.ndarray, name: str) -> list[str]:
    if values.dtype.kind == "U" and values.ndim == 1 and values.size:
        labels = values.tolist()
        if len(set(labels)) == len(labels) and all(
            label.strip() and label == label.strip() and label.isprintable()
            for label in labels
        ):
            return labels
    raise ValueError(
        f"Supply {name} as a non-empty Unicode vector of unique, trimmed IDs."
    )


def _array_member(value: object) -> TypeGuard[np.ndarray]:
    # NumPy can return raw bytes for an archive entry without an NPY header.
    return isinstance(value, np.ndarray)


def _compact_member(value: object) -> np.ndarray:
    """Keep a single read-only row when all municipalities share a field."""
    if not _array_member(value):
        raise ValueError("Store each field as a NumPy array.")
    if value.ndim < 2 or len(value) < 2 or value.dtype.kind not in "biuf":
        return value
    first = value[0]
    if all(np.array_equal(first, row) for row in value[1:]):
        # A slice alone would retain the entire uncompressed archive member.
        return np.broadcast_to(first.copy(), value.shape)
    return value


def _load_arrays(path: Path, names: set[str]) -> dict[str, np.ndarray]:
    """Reject incomplete, duplicate or pickled NPZ members before fitting."""
    try:
        source = np.load(path, allow_pickle=False)
        if not isinstance(source, np.lib.npyio.NpzFile):
            raise ValueError("Expected a collection of arrays.")
        with source:
            if "child_language_match" in source.files:
                names = names | {"child_language_match"}
            if set(source.files) != names or len(source.files) != len(names):
                raise ValueError(
                    "Check for missing, extra or repeated arrays. Expected "
                    + ", ".join(sorted(names))
                    + "."
                )
            return {
                key: _compact_member(cast(object, source[key])) for key in sorted(names)
            }
    except (BadZipFile, EOFError, zlib.error) as exc:
        raise ValueError(
            "The regional .npz is incomplete or damaged. "
            "Restore or recreate the full archive before fitting."
        ) from exc
    except ValueError as exc:
        raise ValueError(
            f"Supply a prepared regional .npz with no pickled objects. {exc}"
        ) from exc


def _check_stack(name: str, values: np.ndarray, rows: int) -> None:
    if not values.ndim or values.shape[0] != rows or values.dtype.kind not in "biuf":
        raise ValueError(
            f"Supply a numeric {name} array with one row per municipality."
        )
    if name == "veto" and values.dtype.kind != "b":
        raise ValueError("Supply veto as a Boolean array.")
    if (
        name
        in {
            "baseline",
            "adult_reference",
            "protected",
            "seven_owners",
            "seven_renters",
            "two_person_tenure",
        }
        and values.dtype.kind not in "iu"
    ):
        raise ValueError(f"Supply {name} as an integer array.")
    if name in {"seven_owners", "seven_renters"} and values.ndim != 1:
        raise ValueError(f"Supply one {name} count per municipality.")
    if name == "two_person_tenure" and values.shape != (rows, 2):
        raise ValueError("Supply two_person_tenure as one owner/renter pair per row.")


def _read_region(
    path: Path,
) -> tuple[list[str], dict[str, RegionalInput], np.ndarray | None]:
    from synthpopcan.regional import Municipality, RegionalInput

    names = {field.name for field in fields(Municipality)}
    arrays = _load_arrays(
        path, names | {"municipalities", "candidate_ids", "veto", "protected"}
    )
    municipalities = _identifiers(arrays.pop("municipalities"), "municipalities")
    candidates = _identifiers(arrays.pop("candidate_ids"), "candidate_ids")
    matched = arrays.pop("child_language_match", None)
    for name, values in arrays.items():
        _check_stack(name, values, len(municipalities))
    if arrays["baseline"].shape != (len(municipalities), len(candidates)):
        raise ValueError("Align each baseline row with candidate_ids.")
    inputs: dict[str, RegionalInput] = {}
    for i, area in enumerate(municipalities):
        owners, renters = arrays["two_person_tenure"][i]
        inputs[area] = RegionalInput(
            site=Municipality(
                cells=arrays["cells"][i],
                targets=arrays["targets"][i],
                weights=arrays["weights"][i],
                baseline=arrays["baseline"][i],
                adult_reference=arrays["adult_reference"][i],
                adults=arrays["adults"][i],
                shelter=arrays["shelter"][i],
                seven_owners=int(arrays["seven_owners"][i]),
                seven_renters=int(arrays["seven_renters"][i]),
                moments=arrays["moments"][i],
                degree=arrays["degree"][i],
                degree_targets=arrays["degree_targets"][i],
                child_shares=arrays["child_shares"][i],
                penalty=arrays["penalty"][i],
                two_person_tenure=(int(owners), int(renters)),
            ),
            veto=arrays["veto"][i],
            protected=arrays["protected"][i],
        )
    return candidates, inputs, matched


def _fit_and_write(
    prepared: Path, stage: Path, repair: bool, seconds: float
) -> RegionalReport:
    from synthpopcan.regional import fit_region

    candidates, inputs, matched = _read_region(prepared)
    try:
        result = fit_region(
            inputs, repair=repair, seconds=seconds, child_language_match=matched
        )
    except ImportError as exc:
        raise click.ClickException(
            "Regional fitting requires SciPy. Install it with "
            "python -m pip install 'synthpopcan[performance]'."
        ) from exc
    except ArithmeticError as exc:
        raise click.ClickException(
            f"Regional fit failed a numerical check. {exc} "
            "Review the prepared controls and protected starting households."
        ) from exc
    with (stage / "placements.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("municipality", "candidate_id", "copies"))
        for area in inputs:
            counts = result.counts[area]
            writer.writerows(
                (area, candidates[i], int(counts[i])) for i in np.flatnonzero(counts)
            )
    write_json_object(stage / "report.json", result.report)
    return result.report


@click.command("fit-region", cls=FriendlyCommand)
@click.argument(
    "prepared", type=click.Path(exists=True, dir_okay=False, path_type=Path)
)
@click.option(
    "--out",
    required=True,
    type=click.Path(path_type=Path),
    help="New output directory for placements.csv and report.json.",
)
@click.option(
    "--municipal-only",
    is_flag=True,
    help="Stop after municipal fitting and skip coordinated regional repair.",
)
@click.option(
    "--seconds",
    type=click.FloatRange(min=0, min_open=True),
    default=25.0,
    show_default=True,
    help="Time limit for each integer solver call.",
)
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["summary", "json"]),
    default="summary",
    show_default=True,
)
def fit_region_command(
    prepared: Path, out: Path, municipal_only: bool, seconds: float, output_format: str
) -> None:
    """Fit a prepared regional NPZ with coordinated repair of retained starts.

    Use the 54-cell municipal inputs and a shared candidate order. Include
    child_language_match in the NPZ to enable matched duplicate removal.
    Install synthpopcan[performance] to enable the integer solver.
    """
    if not math.isfinite(seconds):
        raise click.BadParameter(
            "Use a finite positive time limit.", param_hint="--seconds"
        )
    arguments = [
        str(prepared),
        "--out",
        str(out),
        "--seconds",
        str(seconds),
        "--format",
        output_format,
    ]
    if municipal_only:
        arguments.append("--municipal-only")
    report = publish_preparation(
        out,
        (prepared,),
        lambda stage: _fit_and_write(prepared, stage, not municipal_only, seconds),
        {"operation": "fit-region", "arguments": arguments},
    )
    if output_format == "json":
        write_output(report, "json")
        return
    initial = report["initial_usage"]
    usage = report["usage"]
    click.echo(
        f"Municipal fits repaired: {report['repaired']:,}. "
        f"Protected starts retained: {report['retained']:,}."
    )
    click.echo(
        f"Cross-area repeats: {initial['cross_area_repeats']:,} to "
        f"{usage['cross_area_repeats']:,}. Local copies: {usage['local_copies']:,}. "
        f"Peak uses of one candidate: {usage['peak']:,}."
    )
    removal = report["duplicate_removal"]
    if removal["status"] == "applied":
        click.echo(
            "Matched duplicate removal reduced local copies from "
            f"{removal['before_usage']['local_copies']:,} "
            f"to {usage['local_copies']:,}. "
            f"Households replaced: {removal['replacements']:,}. "
            f"Municipalities affected: {removal['changed_municipalities']:,}."
        )
    elif removal["status"] == "missing_child_language_match":
        click.echo(
            "Skipped matched duplicate removal. Include child_language_match "
            "from the linked rosters in the prepared NPZ to enable it."
        )
    elif removal["status"] in {"rejected", "no_improvement"}:
        click.echo(
            "Kept the verified placements. No matched replacement passed "
            "all local and regional checks within the search limits."
        )
    errors = report["renter_error_pp"]
    if errors and errors["n"]:
        click.echo(
            "Two-person renter-share absolute error in percentage points "
            f"(n={errors['n']}): mean {errors['mean']:.3f}, "
            f"median {errors['median']:.3f}, p95 {errors['p95']:.3f}, "
            f"maximum {errors['maximum']:.3f}."
        )
    else:
        click.echo("Two-person renter-share error unavailable (no comparable fits).")
    click.echo(f"Wrote placements and diagnostics to {out}.")

"""Prepared regional fits preserve candidate labels and publish only checked counts."""

import csv
import hashlib
import json
from types import SimpleNamespace
from zipfile import ZipFile

import numpy as np
import pytest
from click.testing import CliRunner

from synthpopcan.cli import cli


@pytest.fixture
def arrays():
    cells = np.zeros((54, 4))
    cells[[1, 7, 11, 14, 17, 22, 24, 32]] = 1
    cells[5, :2] = cells[6, 2:] = 1
    cells[[36, 40, 42, 47, 49, 50]] = 2
    start = np.array([1, 0, 1, 0])
    row = dict(
        cells=cells,
        targets=cells @ start,
        baseline=start,
        adult_reference=start,
        weights=np.full(4, 0.5),
        adults=cells[36:40],
        shelter=[800, 800, 900, 900],
        seven_owners=0,
        seven_renters=0,
        moments=np.zeros((4, 4)),
        degree=np.zeros((3, 4)),
        degree_targets=np.zeros(3),
        child_shares=np.eye(7)[:, [0] * 7].T,
        penalty=10 * start,
        two_person_tenure=(1, 1),
        veto=np.zeros(4, dtype=bool),
        protected=start,
    )
    return dict(
        municipalities=np.array(["Québec", "A"]),
        candidate_ids=np.array(["01", "B,2", "03", "D"]),
        **{key: np.stack([value, value]) for key, value in row.items()},
    )


def invoke(path, *options):
    return CliRunner().invoke(
        cli,
        ["geo", "fit-region", str(path), "--out", str(path.parent / "out"), *options],
    )


def test_archive_shares_only_identical_rows_and_releases_the_stack(tmp_path, arrays):
    from synthpopcan.cli_regional import _read_region

    arrays["shelter"] = arrays["shelter"].astype(float)
    arrays["shelter"][1, -1] = np.nextafter(900.0, np.inf)
    path = tmp_path / "prepared.npz"
    np.savez_compressed(path, **arrays)
    _, inputs, matched = _read_region(path)
    assert matched is None
    first, second = inputs.values()
    for a, b in (
        (first.site.cells, second.site.cells),
        (first.site.adults, second.site.adults),
        (first.veto, second.veto),
    ):
        assert np.shares_memory(a, b)
        assert not a.flags.writeable and a.base.nbytes == a.nbytes
    assert first.site.shelter[-1] == 900
    assert second.site.shelter[-1] == np.nextafter(900.0, np.inf)


def test_archive_keeps_conflicting_shared_cells_visible(tmp_path, arrays):
    path = tmp_path / "conflict.npz"
    arrays["cells"][1, [50, 51], 1] = [0, 2]
    np.savez(path, **arrays)
    result = invoke(path)
    assert result.exit_code != 0 and "align the shared candidate" in result.output
    assert not (tmp_path / "out").exists()


def test_default_publishes_in_input_order_and_reports_error(
    tmp_path, arrays, monkeypatch
):
    pytest.importorskip("scipy.optimize")
    from synthpopcan import regional

    original = regional.fit_region
    calls = []

    def fit(inputs, **kwargs):
        calls.append(kwargs)
        return original(inputs, **kwargs)

    monkeypatch.setattr(regional, "fit_region", fit)
    path = tmp_path / "prepared.npz"
    np.savez_compressed(path, **arrays)
    result = invoke(path)
    assert result.exit_code == 0, result.output
    assert calls == [{"repair": True, "seconds": 25, "child_language_match": None}]
    assert "Cross-area repeats: 0 to 0" in result.output
    assert "mean 0.000" in result.output
    assert "maximum 0.000" in result.output
    out = tmp_path / "out"
    report = json.loads((out / "report.json").read_text())
    assert report["renter_error_pp"]["n"] == 2
    assert report["duplicate_removal"]["status"] == "already_unique"
    receipt = json.loads((out / "preparation.json").read_text())
    assert (
        receipt["inputs"][0]["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    )
    with (out / "placements.csv").open(encoding="utf-8", newline="") as stream:
        assert list(csv.reader(stream)) == [
            ["municipality", "candidate_id", "copies"],
            ["Québec", "B,2", "1"],
            ["Québec", "D", "1"],
            ["A", "01", "1"],
            ["A", "03", "1"],
        ]
    again = invoke(path)
    assert again.exit_code != 0 and "already exists" in again.output
    assert len(calls) == 1
    assert json.loads((out / "report.json").read_text()) == report


@pytest.mark.parametrize("output_format", ["json", "summary"])
def test_municipal_only_and_missing_comparisons(
    tmp_path, arrays, monkeypatch, output_format
):
    def fit(inputs, *, repair, seconds, child_language_match):
        assert list(inputs) == ["Québec", "A"]
        assert not repair and seconds == 2.5
        np.testing.assert_array_equal(child_language_match, np.ones(4, dtype=bool))
        assert inputs["A"].site.two_person_tenure == (1, 1)
        assert isinstance(inputs["A"].site.seven_renters, int)
        return SimpleNamespace(
            counts={key: row.site.baseline for key, row in inputs.items()},
            report={
                "repaired": 0,
                "retained": 2,
                "duplicate_removal": {"status": "municipal_only"},
                "renter_error_pp": {"n": 0},
                "initial_usage": {"cross_area_repeats": 2},
                "usage": {"cross_area_repeats": 2, "local_copies": 0, "peak": 2},
            },
        )

    monkeypatch.setattr("synthpopcan.regional.fit_region", fit)
    path = tmp_path / "prepared.npz"
    arrays["child_language_match"] = np.ones(4, dtype=bool)
    np.savez(path, **arrays)
    result = invoke(
        path, "--municipal-only", "--seconds", "2.5", "--format", output_format
    )
    assert result.exit_code == 0, result.output
    if output_format == "json":
        report = json.loads((tmp_path / "out" / "report.json").read_text())
        assert json.loads(result.output) == report
    else:
        assert "no comparable fits" in result.output


@pytest.mark.parametrize(
    ("name", "value", "message"),
    [
        ("candidate_ids", ["a", "b", "c", "c"], "unique"),
        ("candidate_ids", ["a", "b"], "baseline"),
        ("municipalities", ["A", " "], "unique"),
        ("municipalities", [1, 2], "Unicode"),
        ("municipalities", np.array(["a", "b"], dtype=object), "no pickled objects"),
        ("child_language_match", np.array([True], dtype=object), "no pickled objects"),
        ("weights", None, "missing"),
        ("unexpected", [0, 0], "extra"),
        ("weights", [0.1], "one row"),
        ("veto", np.zeros((2, 4)), "Boolean"),
        ("baseline", np.zeros((2, 4)), "integer"),
        ("seven_owners", [[0], [0]], "one seven_owners"),
        ("two_person_tenure", [1, 2], "owner/renter"),
    ],
)
def test_bad_archives_fail_before_solving(
    tmp_path, arrays, monkeypatch, name, value, message
):
    monkeypatch.setattr(
        "synthpopcan.regional.fit_region", lambda *a, **kw: pytest.fail()
    )
    path = tmp_path / "bad.npz"
    if value is None:
        arrays.pop(name)
    else:
        arrays[name] = value
    np.savez(path, **arrays)
    result = invoke(path)
    assert result.exit_code != 0 and message in result.output, result.output
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize(
    "flags", [np.ones((2, 4), dtype=bool), np.ones(4), np.zeros(4, dtype=bool)]
)
def test_bad_roster_matches_fail_before_first_fit(tmp_path, arrays, monkeypatch, flags):
    monkeypatch.setattr("synthpopcan.regional._initial", lambda *a: pytest.fail())
    path = tmp_path / "bad.npz"
    np.savez(path, child_language_match=flags, **arrays)
    result = invoke(path, "--municipal-only")
    assert result.exit_code != 0 and "Boolean per candidate" in result.output
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("with_matches", [False, True])
def test_archive_removes_duplicates_only_with_roster_matches(
    tmp_path, arrays, monkeypatch, with_matches
):
    pytest.importorskip("scipy.optimize")
    from synthpopcan import _household_solver

    # Let the first search expire with two copies of one owner. The matched
    # search uses its own real solver call and has one replacement available.
    real = _household_solver.run_milp

    def timeout(*args, **kwargs):
        if "integrality" in kwargs:
            return SimpleNamespace(status=1, x=None, fun=None)
        return real(*args, **kwargs)

    monkeypatch.setattr(_household_solver, "run_milp", timeout)
    archive = {k: v[:1].copy() for k, v in arrays.items() if k != "candidate_ids"}
    for key in ("baseline", "protected", "adult_reference"):
        archive[key][0] = [2, 0, 0, 0]
    archive["targets"][0] = archive["cells"][0] @ archive["baseline"][0]
    archive["weights"][0] = [1, 1, 0, 0]
    if with_matches:
        archive["child_language_match"] = np.ones(4, dtype=bool)
    path = tmp_path / "repeated.npz"
    np.savez(path, candidate_ids=arrays["candidate_ids"], **archive)
    result = invoke(path)
    assert result.exit_code == 0, result.output
    out = tmp_path / "out"
    report = json.loads((out / "report.json").read_text())
    summary = report["duplicate_removal"]
    assert summary["before_usage"]["local_copies"] == 1
    assert report["usage"]["local_copies"] == int(not with_matches)
    with (out / "placements.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.reader(stream))[1:]
    if with_matches:
        assert rows == [["Québec", "01", "1"], ["Québec", "B,2", "1"]]
        assert summary["status"] == "applied"
        assert summary["removed"] == summary["replacements"] == 1
        assert summary["changed_municipalities"] == 1 and report["retained"] == 0
        assert "reduced local copies from 1 to 0" in result.output
    else:
        assert rows == [["Québec", "01", "2"]]
        assert summary["status"] == "missing_child_language_match"
        assert "Include child_language_match" in result.output


def test_wrong_format_and_malformed_members(tmp_path, arrays):
    path = tmp_path / "bad.npy"
    np.save(path, np.zeros(3))
    result = invoke(path)
    assert result.exit_code != 0 and ".npz" in result.output
    with ZipFile(path, "w") as archive:
        for name in arrays:
            archive.writestr(name + ".npy", b"bad data")
    result = invoke(path)
    assert result.exit_code != 0 and "NumPy array" in result.output
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("retained", [0, 100])
def test_truncated_npz_reports_an_actionable_error(tmp_path, arrays, retained):
    path = tmp_path / "partial.npz"
    np.savez(path, **arrays)
    path.write_bytes(path.read_bytes()[:retained])
    result = invoke(path)
    assert result.exit_code != 0 and "recreate the full archive" in result.output
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize(
    ("exception", "message"),
    [
        (ImportError("scipy"), "synthpopcan[performance]"),
        (ArithmeticError("inconsistent"), "numerical check"),
        (ValueError("Invalid targets"), "Invalid targets"),
    ],
)
def test_failed_fit_is_not_published(tmp_path, arrays, monkeypatch, exception, message):
    def fail(*args, **kwargs):
        raise exception

    path = tmp_path / "prepared.npz"
    np.savez(path, **arrays)
    monkeypatch.setattr("synthpopcan.regional.fit_region", fail)
    result = invoke(path)
    assert result.exit_code != 0 and message in result.output, result.output
    assert list(tmp_path.iterdir()) == [path]


@pytest.mark.parametrize("seconds", ["0", "inf", "nan"])
def test_invalid_time_limit(tmp_path, seconds):
    path = tmp_path / "prepared.npz"
    path.touch()
    result = invoke(path, "--seconds", seconds)
    assert result.exit_code != 0 and "--seconds" in result.output
    assert not (tmp_path / "out").exists()

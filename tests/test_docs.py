from __future__ import annotations

import ast
import importlib
import inspect
import json
import re
import shlex
import tomllib
from pathlib import Path
from urllib.parse import unquote

import click

import synthpopcan
from synthpopcan._interface import load_public_interface_contract
from synthpopcan.cli import cli
from synthpopcan.enrichment import SourceProfile


def test_citation_metadata_matches_release() -> None:
    """Keep CITATION.cff in step with the package version and changelog date.

    GitHub's citation widget reads this file, so drift here misstates how to
    cite the release. Note that Zenodo ignores CITATION.cff whenever
    .zenodo.json is present, which is the case here.
    """

    project = tomllib.loads(Path("pyproject.toml").read_text())
    assert project["project"]["version"] == synthpopcan.__version__, (
        "pyproject.toml and synthpopcan.__version__ must identify the same release"
    )

    citation = Path("CITATION.cff").read_text()
    readme = Path("README.md").read_text()
    prior_version_doi = "10.5281/zenodo.21961301"
    current_version_doi = "10.5281/zenodo.22017599"
    concept_doi = "10.5281/zenodo.21461463"
    current_snapshot = "swh:1:snp:a08674a118babe38135d20805b1bf4add98692fc"
    versions = re.findall(r'^\s*version:\s*"([^"]+)"', citation, re.MULTILINE)
    dates = re.findall(r"^\s*date-released:\s*(\S+)", citation, re.MULTILINE)

    assert len(versions) == 2, "both CITATION.cff blocks should declare a version"
    for version in versions:
        assert version == synthpopcan.__version__, (
            f"CITATION.cff version {version} does not match package version "
            f"{synthpopcan.__version__}"
        )

    assert len(dates) == 2, "both CITATION.cff blocks should declare a release date"
    assert len(set(dates)) == 1, f"CITATION.cff release dates disagree: {dates}"

    changelog = Path("CHANGELOG.md").read_text()
    entry = re.search(
        rf"^## {re.escape(synthpopcan.__version__)} - (\S+)",
        changelog,
        re.MULTILINE,
    )
    assert entry, f"CHANGELOG.md has no entry for {synthpopcan.__version__}"
    assert dates[0] == entry.group(1), (
        f"CITATION.cff date-released {dates[0]} does not match the CHANGELOG "
        f"date {entry.group(1)} for {synthpopcan.__version__}"
    )

    version_identifier = re.search(
        rf"value:\s*(\S+)\n\s+description: Version DOI for the archived "
        rf"{re.escape(synthpopcan.__version__)} release\.",
        citation,
    )
    primary_dois = re.findall(r"^\s*doi:\s*(\S+)", citation, re.MULTILINE)
    if version_identifier is None:
        assert not primary_dois, (
            "a release awaiting its Zenodo archive must not retain an older version DOI"
        )
    else:
        assert primary_dois == [version_identifier.group(1)] * 2, (
            "the versioned software and preferred citation should use the version DOI"
        )
    assert f"value: {concept_doi}" in citation
    if synthpopcan.__version__ == "1.1.0":
        assert version_identifier is not None
        assert version_identifier.group(1) == current_version_doi
        assert f"value: {current_version_doi}" in citation
        assert f"value: {current_snapshot}" in citation
    else:
        assert current_version_doi not in citation
        assert current_snapshot not in citation
    assert prior_version_doi in readme


def test_zenodo_release_archive_record_matches_citation() -> None:
    """Bind the verified archive identity to the maintained citation and guide."""

    record = Path("docs/records/zenodo-2026-10-07.md").read_text()
    evidence = dict(re.findall(r"^\| ([^|]+) \| `([^`]+)` \|$", record, re.MULTILINE))
    landing = Path("docs/stewardship.md").read_text()
    citation = Path("CITATION.cff").read_text()

    assert evidence["Version"] == "1.1.1"
    assert evidence["Archive version"] == f"v{evidence['Version']}"
    assert evidence["Publication date"] == "2026-10-07"
    assert evidence["Version DOI"] == "10.5281/zenodo.23218591"
    assert evidence["Concept DOI"] == "10.5281/zenodo.21461463"
    assert evidence["Source commit"] == "3b695b7a3423aaaa3ce56f0ee39cc9d8863847f4"
    assert (
        evidence["Archive file"] == f"dlq/synthpopcan-{evidence['Archive version']}.zip"
    )
    assert int(evidence["Archive bytes"]) == 7948605
    assert evidence["Archive MD5"] == "faceda54d5a8ea2f6ac54bd012d5b75c"
    assert evidence["Archive SHA-256"] == (
        "6276ffebf562c623fb927fe81efe5e16f6161fd5eb951dd7a62c236ff1808abe"
    )
    assert (
        f"https://github.com/dlq/synthpopcan/commit/{evidence['Source commit']}"
        in record
    )
    assert (
        f"https://github.com/dlq/synthpopcan/releases/tag/{evidence['Archive version']}"
        in record
    )
    assert "records/zenodo-2026-10-07" in landing
    assert f"https://doi.org/{evidence['Version DOI']}" in landing
    if synthpopcan.__version__ == evidence["Version"]:
        assert (
            re.findall(r"^\s*doi:\s*(\S+)", citation, re.MULTILINE)
            == [evidence["Version DOI"]] * 2
        )
        assert (
            re.findall(r"^\s*date-released:\s*(\S+)", citation, re.MULTILINE)
            == [evidence["Publication date"]] * 2
        )
        assert f"value: {evidence['Version DOI']}" in citation


def test_citation_schema_validation_is_a_local_and_ci_gate() -> None:
    """Keep full CFF validation separate from the lightweight drift test."""

    project = tomllib.loads(Path("pyproject.toml").read_text())
    dev_dependencies = project["dependency-groups"]["dev"]
    runtime_dependencies = project["project"]["dependencies"]
    local_gate = Path("scripts/check.sh").read_text()
    ci_gate = Path(".github/workflows/ci.yml").read_text()

    assert any(
        isinstance(item, str) and item.startswith("cffconvert>=")
        for item in dev_dependencies
    )
    assert not any(item.startswith("cffconvert") for item in runtime_dependencies)
    assert "uv run --locked cffconvert --validate" in local_gate
    assert "uv run --locked cffconvert --validate" in ci_gate


def test_dated_stewardship_records_are_public_and_preservation_is_consistent() -> None:
    landing = Path("docs/stewardship.md").read_text()
    docs_index = Path("docs/index.rst").read_text()
    citation = Path("CITATION.cff").read_text()
    prior_preservation = Path(
        "docs/records/software-heritage-2026-08-15.md"
    ).read_text()
    preservation = Path("docs/records/software-heritage-2026-08-16.md").read_text()
    current_preservation = Path(
        "docs/records/software-heritage-2026-08-19.md"
    ).read_text()
    historical_snapshot = "swh:1:snp:98f7bee54900f50bc99ac5c9f000a728e80016b9"
    prior_snapshot = "swh:1:snp:1d4d40f874206f2abb70d434402bc9034a127845"
    prior_release = "swh:1:rel:7152cfd62259d319a86fdcee497d76fa87667f7b"
    prior_revision = "swh:1:rev:a9203d8a477608d78296faf69adcf30fba2b64d7"
    snapshot = "swh:1:snp:a08674a118babe38135d20805b1bf4add98692fc"
    release = "swh:1:rel:27e0a7690094a400a2851cfd1956a22e92c0a1e1"
    revision = "swh:1:rev:662c044466d1aa98c6a4bdb19f9438077acdda24"

    assert re.search(r"^\s+stewardship$", docs_index, re.MULTILINE)
    for record in (
        "records/fair4rs-2026-08-15",
        "records/software-management-plan-2026-08-15",
        "records/software-heritage-2026-08-15",
        "records/software-heritage-2026-08-16",
        "records/software-heritage-2026-08-19",
    ):
        assert record in landing
    assert snapshot in landing
    if synthpopcan.__version__ == "1.1.0":
        assert snapshot in citation
    else:
        assert snapshot not in citation
    assert snapshot in current_preservation
    assert release in landing
    assert release in current_preservation
    assert revision in landing
    assert revision in current_preservation
    assert "2026-08-19T19:33:20.505914+00:00" in current_preservation
    assert "2026-08-19T19:33:27.230000+00:00" in current_preservation
    assert "https://archive.softwareheritage.org/api/1/origin/save/2440101/" in (
        current_preservation
    )
    assert (
        "https://archive.softwareheritage.org/api/1/origin/"
        "https://github.com/dlq/synthpopcan/visit/3/"
    ) in current_preservation
    assert prior_snapshot in landing
    assert prior_snapshot not in citation
    assert prior_snapshot in preservation
    assert prior_release in landing
    assert prior_release in preservation
    assert prior_revision in landing
    assert prior_revision in preservation
    assert "2026-08-16T04:13:44.106960+00:00" in preservation
    assert "2026-08-16T04:13:53.897000+00:00" in preservation
    assert "https://archive.softwareheritage.org/api/1/origin/save/2428948/" in (
        preservation
    )
    assert (
        "https://archive.softwareheritage.org/api/1/origin/"
        "https://github.com/dlq/synthpopcan/visit/2/"
    ) in preservation
    assert historical_snapshot in landing
    assert historical_snapshot not in citation
    assert historical_snapshot in prior_preservation
    assert "swh:1:rel:9b1b92b09a42a293907a733a1638c269b0819516" in (prior_preservation)
    assert "swh:1:rel:6637b3aa961bbd21888da5aa847a128ac9975d3b" in (prior_preservation)


def test_zenodo_metadata_is_valid_and_drift_free() -> None:
    """Guard the archive record metadata Zenodo actually uses.

    Because .zenodo.json is present, Zenodo ignores CITATION.cff entirely and
    builds the archived record from this file. It deliberately omits a version
    field so the GitHub release tag remains the single source of the version;
    if one is ever added it must track the package.
    """

    zenodo = json.loads(Path(".zenodo.json").read_text())

    assert zenodo["upload_type"] == "software"
    assert zenodo["title"]
    assert zenodo["license"]
    assert zenodo["creators"], ".zenodo.json must credit at least one creator"
    for creator in zenodo["creators"]:
        assert creator.get("name"), "each creator needs a name"
        # Never infer an ORCID; only record one supplied by its owner.
        assert set(creator) <= {"name", "affiliation", "orcid"}

    assert "version" not in zenodo or zenodo["version"] == synthpopcan.__version__

    description = zenodo["description"]
    assert "not affiliated with or endorsed by Statistics Canada" in description
    assert "synthetic artifacts" in description


def test_helper_modules_declare_public_exports() -> None:
    for module_name in (
        "synthpopcan.cli_ipf",
        "synthpopcan.cli_output",
        "synthpopcan.console",
        "synthpopcan.controls",
        "synthpopcan.localdata",
        "synthpopcan.sources",
    ):
        module = importlib.import_module(module_name)
        exports = getattr(module, "__all__", None)

        assert exports, f"{module_name} should declare public exports"
        for name in exports:
            assert not name.startswith("_"), f"{module_name} exports private {name}"
            assert hasattr(module, name), f"{module_name}.{name} is missing"


def test_api_reference_members_exist_and_have_docstrings() -> None:
    members_by_module = parse_api_reference_members(Path("docs/api.rst"))

    assert members_by_module
    for module_name, member_names in members_by_module.items():
        module = importlib.import_module(module_name)
        for member_name in member_names:
            assert hasattr(module, member_name), (
                f"{module_name}.{member_name} is missing"
            )
            docstring = inspect.getdoc(getattr(module, member_name))
            assert docstring, f"{module_name}.{member_name} has no docstring"
            assert len(docstring.split()) >= 8, (
                f"{module_name}.{member_name} docstring is too thin"
            )


def test_every_supported_export_retains_documentation() -> None:
    """Ratchet the full supported surface, including new or changed exports."""
    contract = load_public_interface_contract()["python"]
    reference = Path("docs/api.rst").read_text()
    api = importlib.import_module("synthpopcan.api")
    assert set(synthpopcan.__all__) == set(api.__all__) | {"__version__"}
    assert ".. automodule:: synthpopcan.api\n   :members:" in reference
    for special in ("__version__", "PopulationRows"):
        assert f"``{special}``" in reference
    for item in contract["top_level"]:
        if item["name"] not in {"__version__", "PopulationRows"}:
            assert inspect.getdoc(getattr(synthpopcan, item["name"])), item["name"]
    for item in contract["advanced"]:
        member = getattr(importlib.import_module(item["module"]), item["name"])
        assert inspect.getdoc(member), item["import_path"]


def parse_api_reference_members(path: Path) -> dict[str, list[str]]:
    """Return explicit autodoc members declared in ``docs/api.rst``."""

    members_by_module: dict[str, list[str]] = {}
    current_module: str | None = None
    collecting_members = False
    for line in path.read_text().splitlines():
        module_match = re.match(r"^\.\. automodule::\s+(\S+)", line)
        if module_match:
            current_module = module_match.group(1)
            collecting_members = False
            continue
        if current_module is None:
            continue
        stripped = line.strip()
        if stripped.startswith(":members:"):
            collecting_members = True
            members_by_module.setdefault(current_module, []).extend(
                split_members(stripped.removeprefix(":members:"))
            )
            continue
        if collecting_members and line.startswith("             "):
            members_by_module.setdefault(current_module, []).extend(
                split_members(stripped)
            )
            continue
        if stripped.startswith(":") or not stripped:
            continue
        collecting_members = False
    return {
        module_name: member_names
        for module_name, member_names in members_by_module.items()
        if member_names
    }


def split_members(raw_members: str) -> list[str]:
    return [member.strip() for member in raw_members.split(",") if member.strip()]


def test_scenario_inventory_matches_automated_test_references() -> None:
    scenario_text = Path("tests/SCENARIOS.md").read_text()
    scenario_ids = re.findall(r"^## (SCN-[A-Z]+-\d{3})$", scenario_text, re.MULTILINE)
    test_text = "\n".join(
        [
            *(path.read_text() for path in sorted(Path("tests").glob("test_*.py"))),
            Path("tests/web/scenarios.spec.mjs").read_text(),
        ]
    )
    referenced_ids = set(re.findall(r"SCN-[A-Z]+-\d{3}", test_text))

    assert len(scenario_ids) == len(set(scenario_ids))
    assert set(scenario_ids) == referenced_ids


def test_correctness_assurance_is_public_and_names_each_evidence_family() -> None:
    correctness_text = Path("CORRECTNESS.md").read_text()
    readme_text = Path("README.md").read_text()
    docs_index_text = Path("docs/index.rst").read_text()

    assert "CORRECTNESS.md" in readme_text
    assert "correctness.yml/badge.svg" in readme_text
    assert re.search(r"^\s+correctness$", docs_index_text, re.MULTILINE)
    for evidence_path in (
        "tests/test_ipf_correctness.py",
        "tests/test_model_correctness.py",
        "tests/test_small_area_correctness.py",
        "tests/test_reference_correctness.py",
        "tests/test_geodata.py",
        "tests/test_webapi.py",
        "scripts/check-wheel.sh",
    ):
        assert evidence_path in correctness_text


def test_documentation_navigation_follows_workflow_dependencies() -> None:
    docs_index_text = Path("docs/index.rst").read_text()
    workflow_section = docs_index_text.split(":caption: Core Workflows", 1)[1]
    workflow_section = workflow_section.split(":caption: Advanced Data and Models", 1)[
        0
    ]
    expected_pages = (
        "data",
        "statcan",
        "controls",
        "ipf",
        "tree-generate",
        "small-area",
        "validate",
    )

    positions = [workflow_section.index(f"   {page}\n") for page in expected_pages]
    assert positions == sorted(positions)


def test_documented_commands_use_the_current_cli_surface() -> None:
    documented_paths = (
        Path("README.md"),
        Path("CORRECTNESS.md"),
        Path("CONTRIBUTING.md"),
        Path("NOTES.md"),
        Path("RELEASING.md"),
        *Path("docs").glob("*.md"),
    )
    checked_commands = 0
    errors: list[str] = []

    for path in documented_paths:
        bash_blocks = re.findall(
            r"^[ \t]*```bash[ \t]*\n(.*?)^[ \t]*```[ \t]*$",
            path.read_text(),
            re.MULTILINE | re.DOTALL,
        )
        for block_number, block in enumerate(bash_blocks, start=1):
            for line in block.replace("\\\n", " ").splitlines():
                tokens = shlex.split(line.strip())
                args = documented_synthpopcan_args(tokens)
                if args is None:
                    continue
                checked_commands += 1
                errors.extend(documented_command_errors(path, block_number, args))

    assert checked_commands >= 150
    assert not errors, "\n".join(errors)


def documented_synthpopcan_args(tokens: list[str]) -> list[str] | None:
    """Return CLI arguments from a documented invocation, when present."""

    for prefix in (
        ["synthpopcan"],
        ["uvx", "synthpopcan"],
        ["uv", "run", "synthpopcan"],
    ):
        if tokens[: len(prefix)] == prefix:
            return tokens[len(prefix) :]
    return None


def documented_command_errors(
    path: Path,
    block_number: int,
    args: list[str],
) -> list[str]:
    """Check one documented command path and its displayed option names."""

    command: click.Command = cli
    command_path: list[str] = []
    index = 0
    while isinstance(command, click.Group) and index < len(args):
        token = args[index]
        if token.startswith("-") or token in {"COMMAND", "SUBCOMMAND"}:
            break
        child = command.commands.get(token)
        if child is None:
            return [
                f"{path}: bash block {block_number}: unknown command "
                f"{' '.join([*command_path, token])}"
            ]
        command = child
        command_path.append(token)
        index += 1

    if not command_path:
        return []
    valid_options = {"-h", "--help"}
    for parameter in command.params:
        valid_options.update(getattr(parameter, "opts", ()))
        valid_options.update(getattr(parameter, "secondary_opts", ()))
    shown_options = {
        token.split("=", 1)[0] for token in args[index:] if token.startswith("-")
    }
    unknown_options = sorted(shown_options - valid_options)
    if not unknown_options:
        return []
    return [
        f"{path}: bash block {block_number}: "
        f"{' '.join(command_path)} uses unknown options "
        f"{', '.join(unknown_options)}"
    ]


def test_library_examples_and_companion_notebook_are_parseable() -> None:
    for path in (
        Path("docs/library-getting-started.md"),
        Path("docs/library-recipes.md"),
    ):
        python_blocks = re.findall(
            r"^```python\n(.*?)^```$",
            path.read_text(),
            re.MULTILINE | re.DOTALL,
        )
        assert python_blocks, f"{path} should contain Python examples"
        for index, block in enumerate(python_blocks, start=1):
            ast.parse(block, filename=f"{path}:python-block-{index}")

    notebook_path = Path("docs/_static/library-getting-started.ipynb")
    notebook = json.loads(notebook_path.read_text())
    notebook_text = "\n".join("".join(cell["source"]) for cell in notebook["cells"])
    for workflow_name in (
        "fit_ipf",
        "generate_from_model",
        "calibrate_small_area",
        "render_small_area_map",
        "enrich_can_fed",
        "enrich_odef",
        "enrich_population",
    ):
        assert workflow_name in notebook_text

    for cell in notebook["cells"]:
        if cell["cell_type"] == "code":
            ast.parse("".join(cell["source"]), filename=f"{notebook_path}:{cell['id']}")


def test_enrichment_source_profile_example_uses_the_current_schema() -> None:
    """Keep the complete enrichment walkthrough aligned with its parser."""

    text = Path("docs/enrichment.md").read_text()
    json_blocks = re.findall(
        r"^```json\n(.*?)^```$",
        text,
        re.MULTILINE | re.DOTALL,
    )

    assert json_blocks, "docs/enrichment.md should include a source-profile example"
    profile = SourceProfile.from_dict(json.loads(json_blocks[0]))
    assert profile.geography is not None
    assert profile.geography.census_vintage == 2021
    assert profile.geography.geography_level == "da"


def test_geodata_and_optional_cart_dependencies_are_documented() -> None:
    """Keep new distribution boundaries visible in user-facing guidance."""

    pyproject = tomllib.loads(Path("pyproject.toml").read_text())
    dependencies = pyproject["project"]["dependencies"]
    extras = pyproject["project"]["optional-dependencies"]
    assert not any(value.startswith("scikit-learn") for value in dependencies)
    assert any(value.startswith("scikit-learn") for value in extras["model-build"])

    installation = Path("docs/installation.md").read_text()
    tree = Path("docs/tree-model-development.md").read_text()
    geodata = Path("docs/geodata.md").read_text()
    docs_index = Path("docs/index.rst").read_text()
    for text in (installation, tree):
        assert "synthpopcan[model-build]" in text
    for required in (
        "SYNTHPOPCAN_GEODATA_CATALOGUE",
        "synthpopcan geodata fetch 2021 da --pruid 24",
        "synthpopcan geodata cache-dir",
        "display-only",
    ):
        assert required in geodata
    assert re.search(r"^\s+geodata$", docs_index, re.MULTILINE)


def test_large_guides_have_stable_landing_pages_and_focused_references() -> None:
    """Keep public entry points short without hiding the complete guidance."""

    pairs = {
        "docs/small-area.md": "docs/small-area-reference.md",
        "docs/tree.md": "docs/tree-model-development.md",
        "docs/library.md": "docs/library-recipes.md",
    }
    docs_index = Path("docs/index.rst").read_text()

    for landing_name, reference_name in pairs.items():
        landing = Path(landing_name).read_text()
        reference = Path(reference_name).read_text()
        assert len(landing.splitlines()) < 100
        assert len(reference.splitlines()) > len(landing.splitlines())
        assert Path(reference_name).name in landing
        assert Path(reference_name).stem in docs_index


def test_historical_notes_and_completed_plan_baselines_are_routed() -> None:
    notes_index = Path("NOTES.md").read_text()
    assert "notes/2026-07-31-research-synthesis.md" in notes_index
    assert Path("notes/2026-07-31-research-synthesis.md").exists()

    for active_name, baseline_name in (
        (
            "plans/2026-07-12-correctness-assurance.md",
            "plans/archive/2026-07-12-correctness-assurance-baseline.md",
        ),
        (
            "plans/2026-07-19-research-software-stewardship.md",
            "plans/archive/2026-07-19-research-software-stewardship-baseline.md",
        ),
    ):
        active = Path(active_name).read_text()
        assert len(active.splitlines()) < 120
        assert Path(baseline_name).name in active
        assert Path(baseline_name).exists()

    assert Path("scripts/README.md").exists()


def test_active_release_plans_use_the_pr_slice_contract() -> None:
    """Keep committed work independently reviewable and status-bearing."""

    required_header = "| ID | Status | Depends on | Deliverable | Acceptance |"
    allowed_statuses = {"ready", "in progress", "blocked", "done", "deferred"}
    execution_plans = (
        Path("plans/2026-08-01-expanded-small-area-controls.md"),
        Path("plans/2026-08-01-strict-typing.md"),
        Path("plans/2026-08-19-bilingual-localization.md"),
        Path("plans/2026-08-19-post-1-0-release-train.md"),
        Path("plans/2026-08-26-responsibility-boundaries.md"),
    )
    seen_ids: set[str] = set()

    for path in execution_plans:
        text = path.read_text()
        assert "## PR-Sized Work\n" in text, f"{path} has no PR-sized work section"
        section = text.split("## PR-Sized Work\n", maxsplit=1)[1].split(
            "\n## ", maxsplit=1
        )[0]
        assert required_header in section, f"{path} uses a different slice schema"
        rows = [
            line
            for line in section.splitlines()
            if line.startswith("| `") and not line.startswith("| `AREA-")
        ]
        assert rows, f"{path} has no executable slices"
        for row in rows:
            cells = [cell.strip() for cell in row.strip("|").split("|")]
            assert len(cells) == 5, f"{path} has a malformed slice row: {row}"
            identifier = cells[0].strip("`")
            status = cells[1].strip("`")
            assert identifier not in seen_ids, f"duplicate plan slice ID {identifier}"
            assert status in allowed_statuses, f"unsupported status {status} in {path}"
            assert all(cells), f"{path} has an empty slice field: {row}"
            seen_ids.add(identifier)


def test_conditional_research_plans_require_activation_plans() -> None:
    """Do not let research umbrellas silently become implementation queues."""

    conditional_plans = (
        Path("plans/2026-07-15-simulation-interoperability.md"),
        Path("plans/2026-08-01-expanded-hierarchical-tree-models.md"),
        Path("plans/2026-08-02-methodological-validation-and-uncertainty.md"),
        Path("plans/2026-08-20-cart-methodology-review.md"),
        Path("plans/2026-08-20-family-relationships-and-residential-placement.md"),
    )

    for path in conditional_plans:
        text = path.read_text()
        assert "Status: conditional research" in text
        assert "## Activation Rule\n" in text
        activation = text.split("## Activation Rule\n", maxsplit=1)[1].split(
            "\n## ", maxsplit=1
        )[0]
        assert "## PR-Sized Work" in activation
        assert re.search(r"execution\s+plan", activation)


def test_archived_plan_headers_delegate_current_maintenance() -> None:
    for path in (
        Path("plans/archive/2026-07-12-correctness-assurance-baseline.md"),
        Path("plans/archive/2026-07-19-research-software-stewardship-baseline.md"),
    ):
        header = path.read_text().split("\n## ", maxsplit=1)[0]
        assert "Status: archived baseline" in header
        assert "Maintenance:" in header
        assert "Next action:" not in header


def test_local_markdown_link_targets_exist() -> None:
    """Check links in maintained, historical, and fixture Markdown files."""

    excluded_parts = {".git", ".venv", "_build", "node_modules"}
    errors: list[str] = []
    for path in sorted(Path(".").rglob("*.md")):
        if excluded_parts.intersection(path.parts):
            continue
        text = path.read_text()
        for match in re.finditer(r"!?\[[^\]]*\]\(([^)]+)\)", text):
            raw_target = match.group(1).strip()
            if raw_target.startswith("<") and ">" in raw_target:
                target = raw_target[1:].split(">", maxsplit=1)[0]
            else:
                target = raw_target.split(maxsplit=1)[0]
            if target.startswith("#") or re.match(
                r"^[a-z][a-z0-9+.-]*:", target, re.IGNORECASE
            ):
                continue
            local_target = (
                unquote(target).split("#", maxsplit=1)[0].split("?", maxsplit=1)[0]
            )
            if not local_target:
                continue
            resolved = (
                Path(local_target)
                if Path(local_target).is_absolute()
                else path.parent / local_target
            )
            if not resolved.exists():
                line = text.count("\n", 0, match.start()) + 1
                errors.append(f"{path}:{line}: missing {target}")

    assert not errors, "\n".join(errors)


def test_beginner_notebook_code_cells_execute(tmp_path: Path, monkeypatch) -> None:
    notebook_path = Path("docs/_static/library-getting-started.ipynb").resolve()
    notebook = json.loads(notebook_path.read_text())
    monkeypatch.chdir(tmp_path)
    namespace: dict[str, object] = {}

    for cell in notebook["cells"]:
        if cell["cell_type"] != "code":
            continue
        source = "".join(cell["source"])
        code = compile(source, f"{notebook_path}:{cell['id']}", "exec")
        exec(code, namespace)

    assert Path("synthetic-weights.csv").is_file()
    assert Path("expanded-population.csv").is_file()
    assert Path("synthetic-linked-population/households.csv").is_file()
    assert Path("synthetic-linked-population/persons.csv").is_file()


def test_rst_source_style() -> None:
    """Sphinx checks syntax with warnings as errors. Check source layout here."""
    errors = []
    for path in Path("docs").rglob("*.rst"):
        if "_build" in path.parts:
            continue
        source = path.read_bytes().decode("utf-8")
        if "\r" in source or not source.endswith("\n"):
            errors.append(f"{path}: use LF and end with a newline")
        for number, line in enumerate(source.splitlines(), 1):
            if line != line.rstrip() or "\t" in line:
                errors.append(f"{path}:{number}: trailing whitespace or tab")
            if len(line) > 88 and "://" not in line:
                errors.append(f"{path}:{number}: exceeds 88 columns")
    assert not errors, "\n".join(errors)

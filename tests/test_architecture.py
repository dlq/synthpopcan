from __future__ import annotations

import ast
import json
import tomllib
from collections.abc import Iterator
from importlib.util import resolve_name
from pathlib import Path

import pytest

PACKAGE_ROOT = Path("src/synthpopcan")

MODULE_LAYERS = {
    "facade": frozenset({"__init__", "api"}),
    "adapter": frozenset(
        {
            "cli",
            "cli_enrichment",
            "cli_errors",
            "cli_exchange",
            "cli_geo",
            "cli_geo_prepare",
            "cli_ipf",
            "cli_microdata",
            "cli_output",
            "cli_regional",
            "cli_tree",
            "console",
            "_web_error_messages",
            "web.__init__",
            "web_wds",
            "webapi",
            "webapp",
        }
    ),
    "workflow": frozenset(
        {
            "workflows.__init__",
            "workflows.enrichment",
            "workflows.ipf",
            "workflows.models",
            "workflows.small_area",
            "workflows.preflight",
            "workflows.preparation",
            "workflows.prepared_calibration",
            "workflows.profiling",
            "workflows.national",
            "workflows.types",
        }
    ),
    "infrastructure": frozenset({"_http"}),
    "runtime": frozenset({"assurance", "jobs", "runs"}),
    "contract": frozenset(
        {
            "_runtime_schemas",
            "_archive_correction",
            "_conditional_universe",
            "_geojson_contract",
            "_census_profile",
            "_interface",
            "_national_batch_contract",
            "_version",
            "contracts.__init__",
            "linked_schema",
            "model_licensing",
            "models.__init__",
        }
    ),
    "domain": frozenset(
        {
            "_conditional_controls",
            "_conditional_pack_catalogue",
            "_marital_status_packs",
            "_education_packs",
            "_labour_force_packs",
            "_work_activity_packs",
            "_conditional_profile",
            "benchmarks",
            "calibration",
            "control_suggestions",
            "canfed",
            "control_packs",
            "controls",
            "da_proof",
            "diagnostics",
            "enrichment",
            "exchange",
            "external_comparison",
            "geodata",
            "geography",
            "ipf",
            "localdata",
            "map_render",
            "_map_statistics",
            "_map_boundaries",
            "_national_map_statistics",
            "_linked_validation",
            "_control_pack_catalogue",
            "_person_map_statistics",
            "_profile_preparation",
            "_candidate_preparation",
            "_population_preparation",
            "_joint_calibration",
            "_household_solver",
            "_municipal_fit",
            "_regional_constraints",
            "_regional_repair",
            "_regional_repeats",
            "_regional_scipy",
            "regional",
            "_columnar_csv",
            "_polars_audit",
            "_polars_map_statistics",
            "_numba_ipu",
            "_observed_calibration",
            "methodological_validation",
            "methodology",
            "microdata",
            "national_da",
            "national_execution",
            "national_small_area",
            "odef",
            "small_area_controls",
            "small_area_synthesis",
            "sources",
            "statcan",
            "tabular",
            "tree",
            "tree_benchmark",
            "validation",
        }
    ),
}


def test_package_declares_inline_typing_support() -> None:
    assert (PACKAGE_ROOT / "py.typed").is_file()


def test_every_package_module_has_exactly_one_responsibility_layer() -> None:
    actual = {
        module_name(path)
        for path in PACKAGE_ROOT.rglob("*.py")
        if "__pycache__" not in path.parts
    }
    assignments = {
        module: sorted(
            layer
            for layer, layer_modules in MODULE_LAYERS.items()
            if module in layer_modules
        )
        for module in actual | set().union(*MODULE_LAYERS.values())
    }

    invalid = {
        module: layers for module, layers in assignments.items() if len(layers) != 1
    }
    assert invalid == {}
    assert set(assignments) == actual


def test_ci_exposes_a_stable_required_check_for_the_python_matrix() -> None:
    workflow = Path(".github/workflows/ci.yml").read_text()

    assert "  python-summary:\n    name: Python\n" in workflow
    assert "    if: ${{ always() }}\n    needs: [quality, python]\n" in workflow
    assert "run: uv run --locked pyright src scripts" in workflow
    pyright_config = json.loads(Path("pyrightconfig.json").read_text())
    assert "scripts" not in pyright_config["exclude"]
    assert 'test "$QUALITY_RESULT" = "success"' in workflow
    assert 'test "$PYTHON_MATRIX_RESULT" = "success"' in workflow
    assert "python scripts/test_runner.py full --" in workflow
    assert "python scripts/test_runner.py affected" in workflow
    assert "github.event_name == 'pull_request'" in workflow
    assert "github.event_name != 'pull_request'" in workflow


def test_supported_python_classifiers_match_ci_matrix() -> None:
    workflow = Path(".github/workflows/ci.yml").read_text()
    matrix_line = next(
        line
        for line in workflow.splitlines()
        if line.strip().startswith("python-version: [")
    )
    versions = set(json.loads(matrix_line.split(":", maxsplit=1)[1]))
    metadata = tomllib.loads(Path("pyproject.toml").read_text())
    prefix = "Programming Language :: Python :: 3."
    classifiers = {
        "3." + classifier.removeprefix(prefix)
        for classifier in metadata["project"]["classifiers"]
        if classifier.startswith(prefix)
    }
    assert versions == classifiers


def test_ci_browser_install_is_bounded_and_headless_only() -> None:
    workflow = Path(".github/workflows/ci.yml").read_text()

    web_job = workflow.split("  web:\n", maxsplit=1)[1]
    assert "    timeout-minutes: 15\n" in web_job
    assert "      - name: Install Chromium\n        timeout-minutes: 6\n" in web_job
    assert "run: npx playwright install --with-deps --only-shell chromium" in web_job


# Allowed direct imports. The public interface snapshot inspects Click and the
# package root. No production module may depend on that introspection tool.
ALLOWED = {
    "adapter": set(MODULE_LAYERS),
    "facade": {"facade", "workflow", "domain", "contract"},
    "runtime": {"runtime", "workflow", "domain", "contract"},
    "workflow": {"workflow", "domain", "contract"},
    "domain": {"domain", "contract", "infrastructure"},
    "contract": {"contract"},
    "infrastructure": {"infrastructure"},
}
LAYERS = {name: layer for layer, names in MODULE_LAYERS.items() for name in names}
EXCEPTIONS = {
    ("_interface", "__init__"),
    ("_interface", "cli"),
    ("linked_schema", "tree"),  # Validate files against the linked schema.
    ("_conditional_universe", "geography"),  # GeographyIdentity
}
UI = {"click", "rich", "fastapi", "uvicorn", "starlette"}
Graph = dict[str, set[str]]


def module_name(path: Path) -> str:
    return ".".join(path.relative_to(PACKAGE_ROOT).with_suffix("").parts)


def eager_nodes(node: ast.AST) -> Iterator[ast.AST]:
    """Exclude function bodies and type-only branches from import-time checks."""
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return
    if isinstance(node, ast.If) and ast.unparse(node.test) in {
        "TYPE_CHECKING",
        "typing.TYPE_CHECKING",
    }:
        for statement in node.orelse:
            yield from eager_nodes(statement)
        return
    yield node
    for child in ast.iter_child_nodes(node):
        yield from eager_nodes(child)


def import_targets(source: str, code: str, *, eager: bool = False) -> set[str]:
    """Normalize package imports, including from . import child and aliases."""
    package = ("synthpopcan." + source).rpartition(".")[0]
    modules = {"synthpopcan." + name.removesuffix(".__init__"): name for name in LAYERS}
    modules["synthpopcan"] = "__init__"
    imports = set()
    tree = ast.parse(code, filename=source)
    for node in eager_nodes(tree) if eager else ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = resolve_name("." * node.level + (node.module or ""), package)
            for alias in node.names:
                child = f"{base}.{alias.name}"
                imports.add(child if child in modules else base)
    targets = set()
    for name in imports:
        if name in modules:
            targets.add(modules[name])
        elif name.startswith("synthpopcan."):
            raise AssertionError(f"{source}: unknown internal import {name}")
        elif name.split(".")[0] in UI:
            targets.add(name.split(".")[0])
    return targets


def allowed(source: str, target: str) -> bool:
    if (source, target) in EXCEPTIONS:
        return True
    if source == "__init__":
        return target in {"_version", "api"}
    if target in {"__init__", "_interface"}:
        return False
    if target in UI:
        return (LAYERS[source] == "adapter" and source != "web_wds") or (
            source == "_interface" and target == "click"
        )
    if LAYERS[target] not in ALLOWED[LAYERS[source]]:
        return False
    if source == "web_wds":
        return LAYERS[target] in {"domain", "contract", "infrastructure"}
    if LAYERS[source] == LAYERS[target] == "adapter":
        if source == "cli":
            return target.startswith("cli_") or target in {"console", "webapp"}
        if source.startswith("cli_"):
            return target in {"cli_output", "console", "cli_errors"}
        return target in {
            "webapp": {"webapi"},
            "webapi": {"web_wds", "_web_error_messages"},
        }.get(source, set())
    return True


def reachable(graph: Graph, start: str) -> set[str]:
    seen = set()
    todo = list(graph[start])
    while todo:
        name = todo.pop()
        if name not in seen:
            seen.add(name)
            todo.extend(graph.get(name, ()))
    return seen


def cyclic_edges(graph: Graph) -> set[tuple[str, str]]:
    closure = {name: reachable(graph, name) for name in graph}
    return {
        (name, target)
        for name, targets in graph.items()
        for target in targets
        if name in closure.get(target, set())
    }


@pytest.fixture(scope="module")
def graph() -> Graph:
    return {
        module_name(path): import_targets(module_name(path), path.read_text())
        for path in PACKAGE_ROOT.rglob("*.py")
    }


def test_dependency_direction(graph: Graph) -> None:
    edges = {(name, target) for name, targets in graph.items() for target in targets}
    assert EXCEPTIONS <= edges
    assert sorted(edge for edge in edges if not allowed(*edge)) == []


def test_inner_layers_cannot_reach_adapters_indirectly(graph: Graph) -> None:
    protected = MODULE_LAYERS["adapter"] | UI
    for name in graph:
        if LAYERS[name] != "adapter" and name != "_interface":
            assert not reachable(graph, name) & protected, name


# Reviewed static cycles. The optional backends, conditional packs and
# prepared calibration use deferred or typing imports. Freeze individual
# edges so a new shortcut inside an existing cycle also fails.
REVIEWED_CYCLES = {
    ("_conditional_controls", "_conditional_pack_catalogue"),
    ("_conditional_controls", "_marital_status_packs"),
    ("_conditional_controls", "small_area_synthesis"),
    ("_conditional_pack_catalogue", "_conditional_controls"),
    ("_conditional_pack_catalogue", "_education_packs"),
    ("_conditional_pack_catalogue", "_labour_force_packs"),
    ("_conditional_pack_catalogue", "_marital_status_packs"),
    ("_conditional_pack_catalogue", "_work_activity_packs"),
    ("_conditional_profile", "_conditional_controls"),
    ("_conditional_profile", "_profile_preparation"),
    ("_education_packs", "_conditional_profile"),
    ("_joint_calibration", "_numba_ipu"),
    ("_labour_force_packs", "_conditional_profile"),
    ("_map_statistics", "_polars_map_statistics"),
    ("_marital_status_packs", "_conditional_controls"),
    ("_marital_status_packs", "_profile_preparation"),
    ("_numba_ipu", "_joint_calibration"),
    ("_polars_map_statistics", "_map_statistics"),
    ("_profile_preparation", "control_packs"),
    ("_work_activity_packs", "_conditional_profile"),
    ("control_packs", "_conditional_pack_catalogue"),
    ("control_packs", "small_area_synthesis"),
    ("small_area_synthesis", "_conditional_controls"),
    ("small_area_synthesis", "_conditional_pack_catalogue"),
    ("small_area_synthesis", "_marital_status_packs"),
    ("small_area_synthesis", "control_packs"),
    ("workflows.prepared_calibration", "workflows.small_area"),
    ("workflows.small_area", "workflows.prepared_calibration"),
}


def test_no_new_circular_imports(graph: Graph) -> None:
    assert cyclic_edges(graph) == REVIEWED_CYCLES


def test_no_import_time_cycles() -> None:
    graph = {
        module_name(path): import_targets(
            module_name(path), path.read_text(), eager=True
        )
        for path in PACKAGE_ROOT.rglob("*.py")
    }
    assert not cyclic_edges(graph)


@pytest.mark.parametrize(
    ("source", "code", "target"),
    [
        ("ipf", "from . import cli as frontend", "cli"),
        ("workflows.ipf", "from ..webapi import create_app", "webapi"),
        ("workflows.__init__", "from .. import jobs", "jobs"),
        ("cli_geo", "from synthpopcan import cli_ipf", "cli_ipf"),
        ("_education_packs", "import fastapi.responses", "fastapi"),
        ("api", "from .cli_geo_prepare import command", "cli_geo_prepare"),
        ("jobs", "import synthpopcan.webapp as app", "webapp"),
        ("_http", "from . import statcan", "statcan"),
        ("controls", "import synthpopcan", "__init__"),
        ("_version", "from .tree import fit", "tree"),
    ],
)
def test_prohibited_imports(source: str, code: str, target: str) -> None:
    assert import_targets(source, code) == {target}
    assert not allowed(source, target)


def test_cycle_detection_distinguishes_deferred_and_eager_edges() -> None:
    code = """if TYPE_CHECKING:
    from . import ipf
def delayed():
    from . import tree
from . import controls
"""
    assert import_targets("validation", code, eager=True) == {"controls"}
    assert import_targets("validation", code) == {"controls", "tree", "ipf"}
    graph = {"a": {"b"}, "b": {"c"}, "c": {"a", "leaf"}, "leaf": set(), "x": {"x"}}
    assert cyclic_edges(graph) == {("a", "b"), ("b", "c"), ("c", "a"), ("x", "x")}

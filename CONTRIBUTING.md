# Contributing

SynthPopCan is early-stage research software. Keep changes small, reviewable,
and grounded in the existing code and documentation structure.

Contributions do not have to be code. Reports about unclear terminology,
documentation gaps, inaccessible workflows, research-method concerns, and
small public teaching examples are especially useful. Open a question or
feature issue if you want to discuss an idea before preparing a change. Use the
[question form](https://github.com/dlq/synthpopcan/issues/new?template=question.yml)
for help choosing or running a workflow. Never
post private data, raw Census microdata rows, credentials, or controlled files.

If you are new to the project, browse the
[good first issues](https://github.com/dlq/synthpopcan/contribute). Each has a
starting point and a way to check your work. The
[open issues](https://github.com/dlq/synthpopcan/issues) include larger tasks,
and the [plan index](plans/README.md) explains how those tasks fit the roadmap.

## First Contribution

Fork and clone the repository, then open a terminal in your checkout. For a
Python starter issue, install [uv](https://docs.astral.sh/uv/getting-started/installation/)
and run this focused CLI smoke test. The setup uses Python 3.12 and the locked
development dependencies.

```bash
uv sync --locked --python 3.12 --group dev
uv run --locked pytest tests/test_cli.py::test_cli_smoke -q
```

For a Markdown-only contribution, use this check instead. Replace `README.md`
with the file you edited.

```bash
uv run --locked --python 3.13 --no-default-groups --group docs mdformat --check README.md
```

These checks use public repository files. Use the full setup below for web
changes or to run the complete local check suite.

## Development Setup

Use a supported Python version (3.11–3.15), `uv`, and Node.js 24. The docs group requires Python 3.13 or later for Sphinx and patched Docutils.
Quality uses Python 3.13 and coverage uses Python 3.12. Then install the Python
and documentation dependencies:

```bash
uv sync --python 3.13 --group dev --group docs --extra performance
```

Install web tooling:

```bash
npm ci
```

The optional `performance` extra exercises the compiled fitting and bounded
columnar readers. Ordinary installations keep the reference paths; the clean
wheel smoke checks that these dependencies remain optional. CI exercises the
extra in the Python 3.11–3.15 jobs.

For a test-only environment, use the same group as the Python matrix.
The default `dev` group includes `test` and adds the quality and build tools.

```bash
uv run --locked --no-dev --group test --extra performance python scripts/test_runner.py full
```

The coverage tooling uses scoped npm `overrides` for patched `glob`,
`minimatch`, and `cross-spawn` versions. These address recent advisories for
[glob ignore patterns](https://github.com/advisories/GHSA-qxr8-q827-836c),
[minimatch pattern handling](https://github.com/advisories/GHSA-cf2h-pxjq-68xw),
[minimatch escaping](https://github.com/advisories/GHSA-c859-jr93-m5j4), and
[cross-spawn on Windows](https://github.com/advisories/GHSA-ghv9-86vm-4v8m).
Remove the overrides once upstream dependency ranges and lockfile updates
provide patched versions; verify coverage file selection and metrics remain
unchanged.

Run the full local check suite with:

```bash
./scripts/check.sh
```

This checks the lock and release-facing version metadata, then runs Python
linting, formatting, type checks, tests and coverage, CFF validation, Markdown
and documentation checks, web formatting/linting, JavaScript unit tests, and
the Playwright browser scenarios. Install the Playwright browser once with
`npx playwright install chromium` if it is not already available.

For a small documentation or Python-only change, use the relevant faster checks
while iterating:

```bash
uv run ruff check src tests scripts
uv run pyright src scripts
uv run pytest path/to/relevant_test.py
git ls-files -z -- '*.md' | \
  xargs -0 uv run --group docs mdformat --check
```

The shared test runner offers named selections and a conservative affected-file
mode for local work and pull requests:

```bash
uv run --locked --extra performance python scripts/test_runner.py localization
uv run --locked --extra performance python scripts/test_runner.py affected --base origin/main --dry-run
uv run --locked --extra performance python scripts/test_runner.py affected --base origin/main
```

The affected selection includes committed, staged, unstaged, and untracked
changes. It selects individual changed test files and explicitly reviewed
source-to-test mappings; shared, deleted, unmapped, or empty changes run the
full suite. The initial source mapping covers the isolated tree benchmark. The dry run
explains the choice. Pull requests use this selection for non-coverage Python
jobs; main and the coverage job still run the full suite. Pass pytest arguments
after `--`, for example `-- -q`. Partial runs do not enforce coverage.

Run `./scripts/check.sh` before requesting final review when practical. If a
local check cannot run on your machine, say which check and why in the pull
request instead of leaving reviewers to infer it.

Test organization, fixture ownership, assertion quality, and integration
boundaries are described in the [test guide](tests/README.md).

## Pull Requests

Before opening a pull request, search existing issues and pull requests, keep
the change focused, and add or update tests and user documentation where the
observable behavior changes. Draft pull requests are welcome for early
feedback.

In the pull request description, explain the user or research problem, the
chosen change, the checks you ran, and any data, correctness, compatibility, or
privacy implications. A maintainer may ask for revisions; keep follow-up
commits reviewable. Once checks and review are complete, a maintainer will merge
the change. Contributors do not need release permissions or access to private
research data.

Changes to numerical kernels, model generation, linked records, small-area
artifacts, or validation must update the relevant claim and evidence in
[`CORRECTNESS.md`](CORRECTNESS.md). A regression test should demonstrate the
failure before or alongside its fix and should use an independent oracle or
invariant where practical.

## Naming

Name modules for their responsibility: `control_suggestions` offers advice,
while `ipf` and `small_area_synthesis` perform fitting. Python modules,
functions, parameters, and local variables use `snake_case`; classes use
`CapWords`; constants use `UPPER_SNAKE_CASE`. Ruff's `N` rules enforce the
basic Python conventions. Match a focused test filename to its implementation
module, or name a broader integration suite for the behaviour it exercises.

Use lowercase hyphenated browser filenames, `camelCase` JavaScript functions
and variables, and `CapWords` JavaScript classes. Maintainer scripts retain
their existing underscore-separated filenames; shell check scripts retain
their hyphenated names.

Prefer domain names such as `characteristic_id`, `count`, and
`controls_by_geography` over `mid`, `val`, and `data` in substantial scopes.
Use `_path` for a filesystem path, `_id` for an identifier, `_count` for a
count, and `_by_geography` for a geography-indexed mapping when that distinction
helps. Short loop indices and conventional mathematical notation are fine in
small scopes. Equation notation that conflicts with lint rules needs a narrow,
explained suppression rather than a file-wide exemption.

Keep established acronyms uppercase in Python class names, for example
`IPFResult`, `WDSSelection`, `CARTTreeModel`, and `ODEFAdapter`. Retain established
brand forms such as `CanFedAdapter`; JavaScript uses forms such as `buildIpfRequest`
and `fetchJson`. Preserve source-controlled field names such as `AGEGRP`,
`Gender`, `DAUID`, and `DGUID` exactly. Do not unify distinct concepts such as
sex and gender, exact household size and grouped household size, or population
universe and geography merely to make their names alike.

Click callbacks use `<operation>_command` and groups use `<name>_group`;
the established root `cli` and process entry point `main` are exceptions.
Specify the CLI name explicitly when renaming a callback so recorded command
paths remain stable. Exception classes end in `Error`, including internal
control-flow exceptions.

For dictionary serialization, prefer `as_dict()` paired with `from_dict()`.
Use `as_summary()` for a deliberately incomplete summary. Existing `to_dict()`
methods remain supported, including subclass overrides; the preferred
`as_dict()` entry point delegates to them where necessary. Pydantic's
`model_dump()` and third-party APIs retain their library-defined names.

Use `read_*` for a specific persisted input, `load_*` when also resolving a
registered identifier or existing object, `fetch_*` for remote acquisition,
`build_*` for constructing an object, and `write_*` for persisting it.
Established API meanings take precedence over retrofitting these guidelines.

Follow the [1.x compatibility policy](docs/compatibility.md) for renames.
Retain supported import paths, keyword parameters, CLI spellings, schema keys,
and historical aliases. New internal calls should use preferred names;
existing signature annotations may retain old alias spellings to preserve the
interface manifest. Do not rewrite frozen interface baselines or dated source
inventories. If a complexity-baseline function identity moves, record the exact
old/new identity mapping and carry its original limit forward unchanged.

## Module Boundaries

Keep dependency direction easy to reason about. Every package module belongs to
one responsibility layer:

- the public façades, `synthpopcan.__init__` and `synthpopcan.api`, expose the
  versioned beginner surface and delegate inward;
- `cli.py`, `cli_*.py`, `cli_output.py`, `console.py`, `webapi.py`, `webapp.py`,
  `web_wds.py`, and `src/synthpopcan/web/*.mjs` are command-line, HTTP, local-web,
  and browser adapters;
- `synthpopcan.workflows` coordinates file-backed use cases without depending on
  Click, Rich, FastAPI, browser state, or run-service adapters;
- runtime modules such as `assurance`, `jobs`, and `runs` own durable execution
  and evidence effects behind the adapters;
- infrastructure provides the shared HTTP transport (`_http`);
- contract modules own version, interface, licensing, Census Profile, and
  persisted-schema interpretation; and
- domain modules such as `ipf`, `controls`, `tree`, `microdata`, `validation`,
  `small_area_synthesis`, `control_suggestions`, `statcan`, `geodata`, and `map_render`
  own research rules and algorithms without importing UI or workflow adapters.

Register every new Python module in `MODULE_LAYERS` in
[`tests/test_architecture.py`](tests/test_architecture.py). Its `ALLOWED` matrix
defines direct dependencies. The checks also follow indirect paths to UI
adapters and resolve relative imports, including imports inside functions.
CLI features can use shared helpers but cannot import sibling features.

The dependency review classified `_runtime_schemas` as a shared contract.
Two contract modules use domain code for linked-file validation and geography
identity. Only `_interface` may inspect the package root and CLI for compatibility
checks. These exceptions are limited to named imports.

The import-time graph must remain acyclic. The full static graph also includes
function-local and type-only imports. Four groups have existing cycles involving
conditional packs, Numba fitting, Polars map statistics and prepared calibration.
The tests record each participating edge. Remove obsolete entries as cycles
are broken. Review any proposed addition before changing the baseline.
Computed Python imports still require manual review.

Register browser modules in [the web architecture test](tests/web/architecture.test.mjs).
The entry point composes features. Features may use views, transport and shared
helpers, while views and transport stay independent. Acorn parses imports,
re-exports and literal dynamic imports without running browser code. Computed
imports, unknown modules and cycles fail the check.

Run the focused checks with `uv run pytest tests/test_architecture.py` and
`node --test tests/web/architecture.test.mjs`. Both run in the normal suites.

## Architecture Decisions

Repository-wide decisions and their rationale live in
[`adr/`](adr/README.md). Read the relevant records before changing a public
schema, dependency direction, execution model, data boundary, or publication
authority.

Add an ADR when a proposed choice will constrain several interfaces or future
implementations, would be costly to reverse, or establishes an important
compatibility, data, privacy, or distribution boundary. Use
[`adr/template.md`](adr/template.md), and supersede an accepted decision with a
new record rather than rewriting its original rationale.

## Data And Model Safety

Do not commit raw Census microdata, downloaded bulk data caches, generated CSV
outputs, private research datasets, or local reference corpora. Keep those files
under ignored paths such as `data/raw`, `data/private`, `references`, `runs`, or
`outputs`.

Reviewed model packages may be published only when they are explicitly intended
for distribution and carry provenance, disclosure-risk metadata, and the
validated embedded prepared-model licensing contract. Publication remains
fail-closed unless the accepted policy, completed implementation, completed
execution, tracked evidence, and installed registry gates in
[`ADR-0014`](adr/0014-separate-prepared-model-and-source-licensing.md) agree.
Large packages should be uploaded as GitHub Release assets and listed in the
model registry, not bundled into the normal Python package.

Before contributing a model artifact:

- verify it contains no raw source rows or source identifiers;
- inspect its provenance and redistribution notes;
- validate its embedded licensing object and preserve that object in every
  derived manifest;
- confirm the accepted ADR-0014 policy and its archive-correction gates are
  complete before any archive write;
- preserve the Statistics Canada conditions, exact source attribution,
  provenance, no-endorsement statement, and anti-identification boundary; an
  open licence never relaxes those obligations;
- run the relevant SynthPopCan audit/release workflow;
- confirm large files are distributed as release assets with checksums and
  fetched on demand by `synthpopcan models fetch`.
- follow `RELEASING.md` before updating the public model registry.

## Building Model Release Assets

Training, reviewing, and bundling model packages from restricted microdata is a
maintainer workflow. It requires a source checkout and appropriately controlled
access to the source data; ordinary installs do not run it.

The repository includes `scripts/build_all_model_packages.py`, which builds the
province and PUMF-coded CMA targets currently declared in that script:

```bash
uv run python scripts/build_all_model_packages.py
uv run python scripts/build_all_model_packages.py --year 2021
```

Pass `--only` to build a subset:

```bash
uv run python scripts/build_all_model_packages.py --only ontario-2016 toronto-cma-2016
```

The script uses library modules directly to:

- read the selected 2016 or 2021 hierarchical PUMF once, then filter by
  geography;
- resolve all currently supported household and person column blocks;
- prefer linked conditional-frequency models and fall back to CART leaves with
  at least 50 contributing records when sparse condition cells would block
  release;
- audit private working models and stop on release-blocking issues;
- write publishable-candidate model copies and release manifests;
- write linked package JSON under `data/derived/models/release-assets/`, ready
  for review before upload as GitHub Release assets.

The script's target declarations are authoritative. The 2021 build creates the
complete parallel catalogue, including Canada, Quebec, and Montreal. The 2016
default retains its historical batch scope because its Canada, Quebec, and
Montreal assets were prepared separately.

Review every generated package under the **Data And Model Safety** policy above,
then complete the **Model Package Release** checklist in `RELEASING.md`.

## Building Prepared Geodata

Prepared geodata is display-only derived geometry published separately from the
Python wheel. Building it requires the canonical local Statistics Canada
boundary inputs documented by the scripts; those large inputs and generated
release files remain ignored.

Install the Node dependencies, then create topology-preserving display copies:

```bash
npm ci
npm run simplify:all-boundaries
```

For a bounded rebuild, use the level-specific scripts declared in
`package.json`. After reviewing the outputs, build compressed assets and the
versioned catalogue with an immutable release base URL:

```bash
SYNTHPOPCAN_GEODATA_RELEASE_BASE_URL="https://github.com/dlq/synthpopcan/releases/download/geodata-v1" \
  npm run build:geodata-release
```

The builder writes `data/derived/geodata/release-assets/v1/`. It records Census
year, geography level, optional PRUID, representation, byte sizes, and separate
compressed and unpacked SHA-256 values. Review the complete catalogue rather
than trusting filenames, then follow the **Prepared Geodata Release** checklist
in `RELEASING.md`.

Never use a prepared display file to replace the canonical analytical boundary.
See [ADR-0009](adr/0009-separate-display-and-analytical-geodata.md) for the
architectural boundary.

## Documentation

Put information in the record that owns it:

| Record | Content it owns |
| --- | --- |
| `README.md` | Concise project orientation, installation smoke test, and links into maintained documentation |
| `docs/` | Current user workflows, methods, interfaces, interpretation guidance, and public policy |
| `PLANS.md` | Current priorities, conditional research tracks, deferred scope, and open decisions |
| `plans/` | Detailed active implementation/research scopes; completed plans move to `plans/archive/` |
| `CHANGELOG.md` | User-visible changes grouped by released version |
| `adr/` | Durable repository-wide decisions, alternatives, and consequences—not task lists |
| `CORRECTNESS.md` | Current public correctness claims, their automated evidence, and limitations |
| `RELEASING.md` | Operator procedure for software, model, and geodata publication |
| `NOTES.md` | Index of dated historical research syntheses; do not use it as current status |
| `scripts/README.md` | Classification, ownership, and safety boundary for repository scripts |
| `docs/records/` | Dated evidence and self-assessments that remain true to their recorded context |
| Fixture `README.md` files | Provenance, purpose, expected values, and regeneration boundary for that fixture only |

Avoid copying the same narrative between records. Link to the owning document
and summarize only what the local reader needs. In particular:

- keep walkthroughs in Sphinx rather than the README;
- keep release history in the changelog rather than the roadmap;
- keep active next actions in plans rather than ADRs or dated records; and
- preserve accepted ADRs, archived plans, and dated records. Add a new record
  or explicit amendment instead of silently rewriting historical evidence.

Build the documentation with warnings treated as errors:

```bash
uv run --group docs sphinx-build -W -b html docs docs/_build/html
```

Check external links and source formatting separately:

```bash
uv run --group docs sphinx-build -b linkcheck docs docs/_build/linkcheck
uv run python -m pytest -q tests/test_docs.py
git ls-files -z -- '*.md' | \
  xargs -0 uv run --group docs mdformat --check
```

Apply Markdown formatting with:

```bash
git ls-files -z -- '*.md' | \
  xargs -0 uv run --group docs mdformat
```

When changing examples, run the examples that are presented as runnable. Good
examples are part of the interface: check command names, fixture paths, column
names, output files, and whether the example still makes sense in its
surrounding explanation.

## Performance Benchmarks

Benchmarks are contributor tools, not normal user workflows. Exercise the
tracked small-area calibration profiles with:

```bash
uv run python scripts/benchmarks.py small-area
uv run python scripts/benchmarks.py small-area --province-scale
```

The province-scale profile records 10,000 retained candidates, 1,200 target
geographies, 4.5 million target households, a 180-second fit budget, and a
512 MiB retained-weight budget. Timing is opt-in because it depends on the
machine; fixture shape and memory estimates are checked by the default tests.

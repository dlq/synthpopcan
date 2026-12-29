# Development and build dependencies, 2026-12-29

**Keep the contributor tools and use the smaller `test` group in the Python
matrix.** The matrix needs the same test runner, coverage plugin, HTTP client,
complexity checks and independent CART checks as before. It can skip 26
installed distributions and about 37 MiB per environment on this machine.
The default `dev` group still includes `test`. Contributors retain the hooks,
type checks, packaging tools and citation validator. None of the groups below
adds a requirement to the published wheel.

## What the counts measure

This part of DEP-01 uses the locks at `00c4e28` and the new `test` grouping,
which changes no resolved versions. The host was macOS 27.3.1 arm64 with
CPython 3.13.18 and uv 0.14.0. Counts exclude SynthPopCan. Installed sizes
sum regular file lengths from distribution records, excluding bytecode.
They measure payloads on this platform, before filesystem compression or
cache sharing. A combined row takes the union by normalized package name
and version, counting shared dependencies once.

| Selection | Distributions | MiB |
| --- | ---: | ---: |
| Core with `dev` and `performance` | 68 | 522.82 |
| Core with `test` and `performance` | 42 | 485.91 |
| Core with `dev` | 64 | 238.65 |
| Core alone | 23 | 77.56 |
| `test` alone | 20 | 149.18 |
| `dev` alone | 50 | 187.16 |
| `docs` alone | 35 | 59.27 |
| Core with `docs` | 53 | 131.75 |
| `profiling` alone | 16 | 37.80 |
| Locked Hatchling tree alone | 6 | 1.24 |

For each Python tool, **transitive** counts distinct reachable dependencies,
excluding the named tool. **Unique** counts all packages that would disappear
from core plus that group if the tool were removed, including the tool itself
where applicable. For test tools the comparison uses the full `dev` group.
Zero means another dependency
retains the entire tree. Direct use still merits a declaration. Counts and
licenses come from `uv.lock`, wheel metadata and included license files.
Recheck markers and shared paths with the following commands, then compare
the visible distributions with the installed files.

```bash
uv tree --locked --python-version 3.13 --only-group dev
uv tree --locked --python-version 3.13 --only-group test
uv tree --locked --python-version 3.13 --only-group docs
uv tree --locked --python-version 3.13 --only-group profiling
uv export --locked --no-dev --group test --extra performance --no-emit-project --no-hashes
```

## Tests, development and packaging

| Package and locked version | License | Transitive | Unique | Use and decision |
| --- | --- | ---: | ---: | --- |
| httpx 0.29.0 | BSD-3-Clause | 5 | 2 | Keep in `test`. `tests/test_webapi.py` uses `ASGITransport` and `AsyncClient` for in-process HTTP requests. A socket client would require server lifecycle management. Check transport API changes against the async upload and polling fixtures. |
| pytest 9.2.0 | MIT | 4 | 0 | Keep in `test`. `scripts/test_runner.py` invokes `python -m pytest` for full and affected selections. Moving to unittest would require replacing fixtures, markers and parametrization. Check plugin compatibility across Python 3.11–3.15. |
| pytest-cov 7.1.0 | MIT | 6 | 2 | Keep in `test`. The 3.12 CI job uses coverage 7.14.3 through this plugin. `tests/test_coverage_gate.py` runs the real plugin on both sides of 95.00% and 95.25%. Calling coverage directly would require equivalent branch, rounding, failure and XML evidence. |
| scikit-learn 1.9.1 | BSD-3-Clause | 5 | 5 | Keep in `test` and the `model-build` extra. `tests/test_model_correctness.py` imports `DecisionTreeClassifier` at collection and compares fitted leaves and probabilities against serialized trees. Frozen examples alone lose that check. Track solver and wheel changes together with NumPy and SciPy. |
| cffconvert 2.0.0 | Apache-2.0 | 15 | 11 | Keep in `dev`. `scripts/check.sh` and the quality job run `cffconvert --validate` against `CITATION.cff`. Metadata drift tests cover fewer constraints. Evaluate a different schema validator only with valid and invalid citation fixtures. |
| hatchling 1.33.0 | MIT | 5 | 4 | Keep the exact pin in both `build-system.requires` and `dev`. `hatchling.build` supplies wheel and sdist hooks for `uv build`. `tests/test_packaging_metadata.py` requires the matching locked version. A backend switch must preserve file selection, metadata and entry points. |
| pre-commit 4.7.0 | MIT | 10 | 9 | Keep in `dev`. `.pre-commit-config.yaml` dispatches Ruff and Pyright locally and the full pytest hook manually. A shell script would change file filtering and stages. Recheck the virtualenv and PyYAML branches on new Python versions. |
| pyright 1.1.414 | MIT | 2 | 1 | Keep in `dev`. `scripts/check.sh` checks `src scripts` under `pyrightconfig.json`. The wheel bundles the checker and uses Node, with nodeenv as a fallback. A switch to npm or a different checker must preserve the strict paths and diagnostics tracked in the [typing review](typing-ratchet-2026-11-14.md). |
| ruff 0.17.8 | MIT | 0 | 1 | Keep in `test`. `scripts/check.sh` runs lint and format checks, and `scripts/audit_release_readiness.py` uses its C901 diagnostics. Separate format and lint tools would need equivalent complexity scoring and hook behaviour. Review formatting changes on upgrades. |

The matrix in `.github/workflows/ci.yml` selects
`--no-dev --group test --extra performance` at both sync and execution.
This avoids reinstalling the default group on the next command. The local
release checks and the CI quality job still exercise the broader toolset.
The test group brings in SciPy through scikit-learn even without
`performance`. Only a clean core install can establish that ordinary users
can run without it.

For scale, a fresh `python -c 'from sklearn.tree import DecisionTreeClassifier'`
took 1,177 ms here, compared with 104 ms for `import httpx` and 15 ms for
`pass`. Running `cffconvert --validate` took 153 ms. These are wall time
medians of five runs after one warm-up with the development environment
and bytecode writes disabled. Removing quality tools saves installation
work. It leaves CART import time in the suite.

The first reduced environment omitted Ruff (21.67 MiB). All five cases in
`tests/test_complexity_guard.py` failed because the complexity audit
launches `ruff` as a subprocess. Keep that executable in the test environment.
Most of the savings come from Pyright (19.29 MiB) and the pre-commit tree.
Removing cffconvert from the matrix also avoids
`pykwalify → docopt 0.6.2`, which has only a source archive in the lock,
and the `jsonschema<4` constraint. The [3.15 lock review](python-3.15-lock-review-2026-11-21.md)
describes the build implications. Keep the full citation gate in quality CI.

The web CI job can run the localization checker and serve the browser tests
with core alone. Using `--no-dev` there and in `playwright.config.mjs`
avoids 41 distributions and about 161 MiB of Python tools. The npm and
browser requirements remain separate.

Hatchling pulls in packaging, pathspec, pluggy, tomlkit and trove-classifiers.
The six-package figure uses their versions in the project lock. An isolated
PEP 517 installer may resolve backend dependencies separately. Keep checking
both archives with `scripts/check-wheel.sh` on backend updates. The
development graph includes distinct terms such as MPL-2.0 for pathspec
and certifi and Apache-2.0 for coverage. Check their notices separately if
redistributing a tool environment.

## Documentation

| Package and locked version | License | Transitive | Unique | Use and decision |
| --- | --- | ---: | ---: | --- |
| docutils 0.23.2 | Public domain with exceptions | 0 | 0 | Keep the explicit minimum in both dependency lists. Sphinx and MyST use Docutils for parsing and document trees. Relying on their looser constraints permits older versions and saves no packages. |
| furo 2025.12.19 | MIT | 27 | 5 | Keep the configured HTML theme. `docs/conf.py` sets colours and the repository footer. Switching to the bundled Alabaster theme would save about 2.38 MiB and require rechecking custom CSS, dark mode and navigation. Watch compatibility with sphinx-basic-ng 1.0.0b2. |
| mdformat 1.0.0 | MIT | 2 | 1 | Keep in `docs`. `scripts/check.sh` checks tracked Markdown with the same formatter used for local fixes. A layout-only check misses source normalization. Review formatter changes separately from prose edits. |
| myst-parser 5.2.1 | MIT | 26 | 3 | Keep `myst_parser` in `docs/conf.py`. Markdown pages such as `docs/stewardship.md` contain Sphinx directives. A plain parser would lose those or require rewriting pages. Check anchors and directives with markdown-it-py and mdit-py-plugins upgrades. |
| sphinx 9.2.0 | BSD-2-Clause | 21 | 0 | Keep the direct builder. `docs/api.rst` uses autodoc, and CI treats build warnings as errors. A static Markdown site would need to reproduce API imports, references and link checks. Keep docs on Python 3.13+ for this version. |
| sphinx-copybutton 0.5.2 | MIT | 22 | 1 | Keep the extension in `docs/conf.py`. It strips shell and Python prompts when copying commands. Removing it saves about 0.03 MiB. Test the prompt pattern and the bundled clipboard.js asset on theme changes. |

Commit `61d3fac` removed doc8, whose ceiling was Docutils 0.21.2, and
introduced `docutils>=0.23.1` for patched documentation builds. This is a
floor. The lock selects 0.23.2. Sphinx allows 0.21 and MyST allows 0.20.
Both currently require versions below 0.24. Keep the five builder requirements
in `docs/requirements.txt` aligned with `pyproject.toml` because
`.readthedocs.yaml` installs them separately via pip. The formatter is
local to contributors and CI. `tests/test_docs.py::test_rst_source_style`
and the strict Sphinx build cover source layout and syntax.

Docutils' `COPYING.rst` lists BSD exceptions and the GPL-3.0-or-later
Emacs mode `tools/editors/emacs/rst.el`. The mode is absent from the
inspected wheel's file record. Review the actual assets copied into public
HTML, including theme files and the MIT-licensed clipboard.js.

For a Markdown-only check, `--only-group docs` already selects the formatter
without core. Use a separate environment if the project's current environment
must stay intact. The HTML build still needs the project imports for autodoc.

```bash
uv run --locked --isolated --python 3.13 --only-group docs mdformat --check README.md
```

If formatting alone is frequent, a dedicated group included by `docs`
could reduce this to mdformat, markdown-it-py and mdurl (0.49 MiB).
Defer another group until those savings justify maintaining a separate
command. Check identical formatting on all tracked Markdown before adoption.

## Profiling

**Keep Scalene 2.4.0 (Apache-2.0) in `profiling` only.** It has 15
transitive dependencies on macOS. Six distributions add 5.43 MiB to core,
including Scalene, cloudpickle, Jinja2, MarkupSafe, psutil and PyYAML.
Other platforms also select nvidia-ml-py. The lock has no CPython 3.15
Scalene wheel. Verify a source build before relying on profiling there.

`scripts/profile_cli_workflow.sh` samples four CLI stages. When
`SYNTHPOPCAN_PROFILE_WORKERS` is set, `_fit_batch` in
`workflows/prepared_calibration.py` calls `workflows/profiling.py` to
record each worker's command, log and CPU profile. Timing the supervisor
alone misses worker activity. Standard-library cProfile can report call
times but would need a new report format and separate native CPU attribution.

A historical Montréal pair on macOS arm64, Python 3.12.15, two workers and
the hybrid solver took 510.72 s unprofiled and 642.09 s profiled (+25.7%).
The local `runs/montreal-cma-2021-optimization-2026-11-02/repeat-verification.json`
recorded equal hashes for eight artifacts and equal tract diagnostics.
This single pair illustrates sampling overhead on that workflow. Use
`SYNTHPOPCAN_PROFILE=0` for elapsed-time comparisons on the current code.

## Web tests and geodata authoring

All seven npm roots are private `devDependencies`. Installed versions matched
`package-lock.json`. Of 73 locked package paths, 64 were present on arm64
macOS. The other nine are Biome builds for different platforms. Total
`node_modules` size was 100.98 MiB. The table counts installed descendants
and sums each root and its tree, excluding symlinks and counting a nested
package once per installed path. Trees overlap.

| Package and locked version | License | Transitive | Tree MiB | Use and decision |
| --- | --- | ---: | ---: | --- |
| @biomejs/biome 2.6.12 | MIT OR Apache-2.0 | 1 | 73.12 | Keep for `check:web` and `format:web`. One platform binary supplies linting and formatting. Check the schema and rules in `biome.json` before upgrading. ESLint plus Prettier would require two configurations and a formatting comparison. |
| @playwright/test 1.66.1 | Apache-2.0 | 2 | 18.40 | Keep for `playwright.config.mjs` and `tests/web/scenarios.spec.mjs`. The runner starts the local server and drives Chromium. DOM mocks would miss real browser interactions. Update the runner, playwright, playwright-core and browser revision together. |
| acorn 8.19.2 | MIT | 0 | 0.55 | Keep for `tests/web/architecture.test.mjs`. Its syntax tree exposes imports, re-exports and literal dynamic imports for layer and cycle checks. Regexes also match comments and miss syntax variants. Retest new module syntax on updates. |
| c8 12.0.0 | ISC | 53 | 8.65 | Keep for `test:web:coverage`. Istanbul reporting, process handling and file selection dominate its package count. Native coverage differed in the comparison below. Retest the included files and output on upgrades. |
| topojson-client 3.1.0 | ISC | 1 | 0.12 | Keep the direct import of `feature` to decode simplified GeoJSON. Depending on hoisting through topojson-simplify would save no installed package. Check IDs and properties after decoding. |
| topojson-server 3.0.1 | ISC | 1 | 0.13 | Keep `topology` for shared arcs. Independent polygon simplification risks gaps at shared edges. Recheck quantization against adjacent polygons. |
| topojson-simplify 3.0.3 | ISC | 2 | 0.17 | Keep `presimplify`, `quantile` and `simplify` for display boundaries. A custom reducer must preserve protected coasts and shared edges. Check retention thresholds on updates. |

The three TopoJSON imports in `scripts/simplify_boundaries.mjs` share
commander 2.20.3 (MIT). `tests/web/simplify-boundaries.test.mjs` checks
adjacent polygons and coastlines. Their four-package union occupies
about 0.24 MiB. They belong to geodata preparation, outside browser startup.

Playwright's browser downloads sit outside npm. The cached macOS headless
Chromium shell for revision 1260 occupied 210.29 MiB and FFmpeg revision
1013 occupied 2.90 MiB. These figures exclude older cached builds and OS
dependencies. Preserve the CI web job's `--only-shell chromium` selection
while it runs only that browser. Check browser and codec notices separately
before redistributing binaries.

### Coverage comparison

The comparison used the committed web tests from an isolated `git archive`
of `00c4e28` with local modules and Node 22.23.2. CI uses Node 24. These are local
comparisons of the same 52 tests, excluding subsequent worktree edits.
The timings are median wall times across five fresh processes after a
warm-up, invoking the package scripts' executables without npm startup.

| Runner | Time (ms) | Files counted | Lines | Branches | Functions |
| --- | ---: | ---: | ---: | ---: | ---: |
| `node --test` | 220 | — | — | — | — |
| `test:web:coverage` with c8 | 401 | 15 | 85.74% | 84.18% | 88.17% |
| Node experimental coverage | 280 | 12 | 94.41% | 84.88% | 91.04% |

All selections passed. For native coverage add
`--experimental-test-coverage` to the test command and translate c8's
include, exclude, lines, branches and functions options to the corresponding
`--test-coverage-*` flags. Native coverage omitted `ipf-messages.mjs`,
`model-messages.mjs` and `small-area-messages.mjs`. The c8 `--all`
setting includes these unexecuted modules at zero coverage. A replacement
must preserve that denominator, the 40/60/75 percent gates and JSON summary.
Biome checked the same snapshot in 66 ms with 11 warnings and no errors.

### Scoped npm overrides

These are version constraints inside c8. They introduce no new direct
packages. `CONTRIBUTING.md` records the advisory rationale for each.

| Parent and dependency | Parent range | Override and installed version | License | Transitive | Decision |
| --- | --- | --- | --- | ---: | --- |
| test-exclude 8.0.0 → glob | `^13.0.6` | `^14.0.7` → 14.0.7 | BlueOak-1.0.0 | 7 | Keep until upstream permits the required major. Check discovery of unexecuted files. |
| test-exclude 8.0.0 → minimatch | `^10.2.2` | `^11.0.10` → 11.0.10 | BlueOak-1.0.0 | 3 | Keep until upstream accepts the newer matching and escaping rules. Verify excludes on both path styles. |
| foreground-child 3.3.1 → cross-spawn | `^7.0.6` | `^7.1.2` → 7.1.2 | MIT | 5 | Review first for removal. The upstream range allows 7.1.2 but also earlier versions. Check the resolved floor and Windows child exit handling. |

Review overrides individually when upstream ranges and the lock supply
the required versions. Compare a clean `npm ci`, `npm ls --all`, covered
paths, counts and failures on the supported Node version. Retain the
current constraints until those comparisons pass.

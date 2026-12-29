# Dependency decisions, 2026-12-29

**Keep the eight runtime dependencies and the two published extras.**
The largest core cost is pandas. Deferring it and the server until their
features are used roughly halved CLI help time. The Python matrix can omit
26 distributions and the web job can omit 41 without removing any checks.
No package version, public requirement, numerical default or supported
Python version changed.

The local Python 3.13 test environment passed 3,574 tests with 95.53%
coverage and seven skips. All 35 browser scenarios passed with core alone.
Fresh installations passed the wheel, source distribution, model authoring
and performance smoke checks. Linux x86-64 wheel-only dry runs resolved the
locked test group with `performance` on CPython 3.11 through 3.15. Python 3.11
selected NumPy 2.4.6, SciPy 1.17.1 and tomli. The other four selected NumPy
2.5.5 and SciPy 1.18.1. Hosted execution on those interpreters remains open.

## What changed for users and contributors

- `synthpopcan --help` and basic imports no longer load pandas, FastAPI or
  Uvicorn. Data frame operations import pandas locally. The web server
  imports its application and transport when creating a server. A fresh
  interpreter test checks the import boundary without a timing threshold.
- The Python matrix uses `--no-dev --group test --extra performance` for
  both sync and run. The default development group includes the test group.
  Ruff belongs in both because five tests invoke its complexity checker.
  The web job and its browser server use the core installation. The quality,
  build and release jobs retain their tools.
- Keep the existing reference readers, optional acceleration and explicit
  support augmentation. Reassess when workloads or wheel availability
  change. The [tooling review](dependency-tooling-2026-12-29.md) covers
  Python development, tests, documentation, profiling, build dependencies,
  JavaScript dependencies and the three npm overrides.

## Measured costs

Measurements used the lock at `00c4e28` on macOS arm64, CPython 3.13.18
and uv 0.14.0. Adding a test group changed only the project's group metadata
in the lock. These are local measurements. Package sizes vary by platform
and Python version.

| Selection | Distributions | Installed MiB | Extra MiB over core | Cached install (s) |
| --- | ---: | ---: | ---: | ---: |
| Core | 23 | 77.56 | 0 | 0.69 |
| Core and `model-build` | 28 | 176.54 | 98.98 | 0.91 |
| Core and `performance` | 28 | 428.91 | 351.35 | 0.90 |
| Both extras | 32 | 460.71 | 383.15 | 0.99 |

These are dependency payloads, excluding SynthPopCan, the interpreter and
bytecode. Sum regular files in each distribution's installed file list
before importing the libraries. Each installation used a fresh environment
with full file copies. The timings are the median of three offline installs
after warming the cache. They exclude resolution, downloads and environment
creation. For example, from the repository root, use the following commands
with a fresh directory for each trial. Add `--extra performance`,
`--extra model-build` or `--all-extras` to the export for other selections.

```bash
work=$(mktemp -d)
uv export --locked --no-dev --no-emit-project --no-annotate --no-header -o "$work/req.txt"
uv venv --python 3.13 "$work/env"
time uv pip install --offline --link-mode copy --require-hashes \
  --python "$work/env/bin/python" -r "$work/req.txt"
```

| Fresh process | Before (ms) | After (ms) | Peak before (MiB) | Peak after (MiB) |
| --- | ---: | ---: | ---: | ---: |
| Import `synthpopcan` | 296 | 168 | 84.7 | 50.0 |
| Import CLI and display help | 411 | 200 | 100.9 | 56.1 |

Use the same environment with both extras for both revisions. For each
case start eight fresh Python processes, discard the first and report the
median of seven. Start `time.perf_counter()` just before importing
`synthpopcan` or importing `cli` from `synthpopcan.cli` and calling
`cli.main(args=["--help"], prog_name="synthpopcan", standalone_mode=False)`.
Read `resource.getrusage(resource.RUSAGE_SELF).ru_maxrss` after the call
(bytes on this host). Interpreter launch is outside the timer. A workflow
that needs a deferred module still pays its import cost on first use.

## Runtime inventory

Versions and licences below describe the installed distributions.
**Tree** counts distinct transitive packages on this host, excluding the
root. **Unique MiB** measures the payload that no other direct core
dependency requires. A zero means another package also needs the library.
For optional roots the comparison is against core alone. SciPy is shared
when both extras are installed.

| Direct dependency and licence | Tree | Unique MiB | Decision, call site and alternative |
| --- | ---: | ---: | --- |
| Click 8.5.1, BSD-3-Clause | 0 | 0 | Keep core. `cli.py` and `cli_errors.py` define commands, completion and error handling. Uvicorn also requires it. Replacing it with argparse would require command and help compatibility work. |
| FastAPI 0.168.4, MIT | 10 | 2.17 | Keep core. `webapi.py` handles local routes, validation, static assets and event streaming. A separate web extra would change the default `serve` workflow. Starlette alone would leave more request handling to the application. |
| NumPy 2.5.5, BSD-3-Clause and bundled notices | 0 | 0 | Keep core. `ipf.py` and `small_area_synthesis.py` use array operations and seeded sampling. Pandas requires NumPy. Python loops would duplicate the numerical kernels. Verify native wheels and dtype behaviour on upgrades. |
| pandas 3.1.2, BSD-3-Clause | 3 | 41.91 | Keep core and defer import. `small_area_synthesis.py` expands linked households and writes outputs. `_person_map_statistics.py` and `_map_statistics.py` implement the general readers. The optional Polars paths still need the reference readers for ambiguous CSV. |
| Pydantic 2.14.4, MIT | 4 | 0 | Keep core. `_runtime_schemas.py`, `exchange.py` and `control_packs.py` validate versioned data. Relying on FastAPI to install a direct import would hide this contract. Check its paired native core on upgrades. |
| pyshp 3.2.0, MIT | 0 | 0.29 | Keep core. `_map_boundaries.py` reads shapefiles for maps. A bespoke reader would take on format validation. A larger geospatial stack would increase deployment cost. |
| Rich 15.0.0, MIT | 3 | 5.78 | Keep core. `console.py` and `cli.py` handle tables and progress. Plain Click output would need equivalent terminal formatting and redirected-output tests. |
| Uvicorn 0.58.0, BSD-3-Clause | 2 | 0.39 | Keep core and defer import. `webapp.py` owns the loopback server lifecycle. Replacing the ASGI server would require retesting streaming, shutdown and socket ownership. |
| Numba 0.68.1, BSD | 2 | 136.21 | Keep in `performance`. `_numba_ipu.py` compiles repeated fits. NumPy remains the fallback. Keep llvmlite transitive and check compiler, NumPy and Python wheel compatibility together. |
| Polars 2.2.0, MIT | 1 | 147.96 | Keep in `performance`. `_columnar_csv.py`, `_polars_audit.py` and `_polars_map_statistics.py` accelerate bounded reads. Keep the matching native runtime transitive. |
| SciPy 1.18.1, BSD-3-Clause and bundled notices | 1 | 67.18 | Keep in `performance`. `_candidate_preparation.py` uses sparse linear programming and Numba uses SciPy's linear algebra interfaces. Plain sampling remains supported. A separate solver adds another native dependency. |
| scikit-learn 1.9.1, BSD-3-Clause | 5 | 98.98 | Keep in `model-build` and tests. `tree.py` trains decision trees. Portable model reading and generation use the project's JSON interface. A new trainer would need fresh statistical validation. |

### Transitive paths and maintenance

- FastAPI reaches Starlette, AnyIO, idna, annotated-doc, opentelemetry-api
  and Pydantic. Pydantic uses annotated-types, pydantic-core,
  typing-extensions and typing-inspection. Uvicorn shares Click and adds
  h11. Keep the framework and HTTP stack covered by the local-server
  scenarios. The OpenTelemetry API dependency alone adds no exporter here.
- pandas reaches NumPy, python-dateutil and six. Rich uses markdown-it-py,
  mdurl and Pygments. pandas alone accounts for 41.46 MiB and NumPy for
  19.79 MiB. Reconsider the data frame dependency only with evidence of
  parity for household order, linked IDs, missing values, quoting,
  hashes and bounded memory.
- Numba uses NumPy and llvmlite (124.41 MiB). The Polars runtime on this
  platform is `polars-runtime-32` (143.28 MiB). Scikit-learn adds joblib,
  narwhals and threadpoolctl alongside NumPy and SciPy. The second extra
  adds only 31.80 MiB to an existing performance installation.
- Preserve upstream licence texts and third-party notices when bundling.
  The installed NumPy metadata also lists 0BSD, MIT, Zlib and CC0-1.0.
  llvmlite lists BSD-2-Clause and Apache-2.0 with the LLVM exception.
  Check the SciPy wheel's bundled library notices, dateutil's dual
  licensing and the Apache-2.0 notice for opentelemetry-api. Recheck
  wheel contents and platform markers at each lock refresh.

## Why the performance extra stays optional

In the [matched performance experiments](optional-performance-2026-12-29.md),
warm Numba fits were 1.43–1.85 times as fast as NumPy, with 0.52–0.93 s
first calls. Warm Polars audits and maps were 16.2 and 8.8 times as fast
respectively. Smaller buffers reduced memory and cost time. Retain current
defaults and the conservative restart for ambiguous CSV.

The [SciPy comparison](scipy-support-2026-12-29.md) used 18 eligible
Montréal tracts. Augmentation increased convergence from 8 to 17 tracts
for each of two comparable seeds. The worst realized error increased from
74 to 81 for one seed and fell from 106 to 64 for the other. For seed 43,
support added about six seconds and 462 MiB of peak memory. These results
justify keeping the option and reporting integer residuals separately.

The next review should follow evidence from supported CI platforms and
future upstream changes. No additional extra, replacement library or
migration of user workflows is proposed.

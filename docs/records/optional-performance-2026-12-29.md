# Optional fitting and CSV performance, 2026-12-29

**Keep Numba and Polars in the optional `performance` extra.** Both
Numba kernels saved time on repeat fits, but compilation dominated a
single fit. Polars accelerated both plain CSV workloads even on first
use. Its extra memory and the cost of restarting on ambiguous input
justify retaining the reference readers. Keep llvmlite and
`polars-runtime-32` transitive. The application uses them through Numba
and Polars respectively.

## Fitting the same controls

| Fit and backend | First call (ms) | Repeat (ms) | Peak RSS (MiB) |
| --- | ---: | ---: | ---: |
| Household IPF, NumPy | 3.96 | 3.95 | 119 |
| Household IPF, Numba | 516 | 2.13 | 214 |
| Linked IPU, NumPy | 7.97 | 7.87 | 91 |
| Linked IPU, Numba | 934 | 5.49 | 206 |

The first compilation held Numba's compiler lock for 413 ms for IPF
and 724 ms for IPU, including 119 and 315 ms respectively under the
LLVM lock. The kernels in `_numba_ipu.py` use `cache=False`. A fresh
process pays again. The linked kernel also needs SciPy's BLAS and
LAPACK interfaces. These trials kept the candidate set fixed and
performed no SciPy support augmentation.

Repeat speedups were **1.85× for IPF and 1.43× for IPU**. At those
rates it would take roughly 280 and 390 identical fits per process
respectively to offset the first call's extra time. These are estimates
from the median first-call difference divided by the median repeat
saving. Actual savings depend on how many iterations run. The IPU gate
counts requested updates, so this fit qualified at 104,857,600 cells
but converged after only 13 of 400 sweeps. IPF met its separate
100,000-code gate and took three of 16 sweeps.

Both engines converged at the same iterations with the same maximum
absolute errors (IPF 0.00706076, IPU 0.00840829, tolerance 0.01).
The maximum paired weight difference was zero, and
`ipf.integerize_weights` returned identical counts for every candidate.
These tests isolate the fits. They do not assess the full calibration
workflow or establish bitwise agreement across BLAS implementations.

## Reading the same linked population

| Operation and reader | First call (ms) | Repeat (ms) | Peak RSS (MiB) |
| --- | ---: | ---: | ---: |
| Audit, streaming CSV | 353 | 358 | 85 |
| Audit, Polars 8 MiB | 80 | 22.1 | 212 |
| Audit, Polars 1 MiB | 87 | 31.3 | 155 |
| Linked map statistics, reference | 1,054 | 1,085 | 277 |
| Linked map statistics, Polars 8 MiB | 186 | 123 | 348 |
| Linked map statistics, Polars 1 MiB | 226 | 161 | 232 |
| Late quote, streaming audit | 355 | 349 | 86 |
| Late quote, Polars 8 MiB then streaming audit | 421 | 367 | 202 |

For 150,000 households and 300,000 people, the default 8 MiB reader
was **16.2× faster for repeat audits and 8.8× faster for repeat map
statistics**. Changing only the input buffer to 1 MiB saved 57 and
117 MiB of peak RSS respectively, at the cost of more parsing and
aggregation passes. The buffer limits input per read. Decoded columns,
grouped results, household keys and exact median samples also consume
memory. These two synthetic files cannot establish a universal buffer
size or a fixed limit for total memory.

Quoting just the last person's final field forced the audit to discard
partial counts and reread the entire file. That cost 66 ms on first use
and 17 ms on repeat. All 1,258 ordered audit counts and both sets of
37 map summaries matched the reference JSON exactly, including key
order and numeric types. Population combination, file linkage
validation and string-table writing also use Polars in
`_population_preparation.py`, `_linked_validation.py` and
`small_area_synthesis.py`. Their throughput was outside this comparison.

## Reproducing the comparison

The measurements used source `00c4e28ba234` on macOS 27.3.1 arm64,
CPython 3.13.18, NumPy 2.5.5 with Accelerate, pandas 3.1.2, Numba
0.68.1, llvmlite 0.50.0, SciPy 1.18.1 and Polars 2.2.0 with
`polars-runtime-32` 2.2.0. Use `PYTHONHASHSEED=0`, set
`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS` and
`VECLIB_MAXIMUM_THREADS` to 1, and set `POLARS_MAX_THREADS` to 4
for audits or 2 for maps.

Run each row in three fresh Python processes, sequentially, reversing
the reference and default native order on the second round. Import the
package modules below and prepare fixtures before timing. Check that
`numba`, `llvmlite`, `scipy` and `polars` are absent from `sys.modules`.
Time four calls with `time.perf_counter()` per process. Take the median
of three first calls and the median of nine subsequent calls. Keep the
first result for comparison and discard later results between calls.
Peak RSS is the median process high-water mark through the fourth call,
including setup and prior checks, from
`resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20` on macOS.
The filesystem cache was left intact.

In separate processes after the same package imports, the median
first `importlib.import_module` took 100 ms for `numba`, 13 ms for
`llvmlite.binding` and 53 ms for `polars`. Numba already loads
llvmlite. These import times overlap with first-call costs.

### Fit fixtures

Reset `rng = np.random.default_rng(20261229)` before each fixture.
Use unit starting weights. For IPF build `ipf.NumpyIPFIndex` from
50,000 rows of `rng.integers(0, 4, (50000, 4)).astype(str).tolist()`
with columns `a`, `b`, `c`, `d`. Give each column a separate
`IPFMargin` targeting 5,000, 10,000, 15,000 and 20,000 records for
codes 0 through 3 respectively. Time `index.fit` with the settings
above. In the reference process replace
`_numba_ipu.fit_household_compiled` with a function returning `None`.

For IPU prepare eight groups of eight controls in this order.

```python
a = np.eye(8)[rng.integers(0, 8, (10, 4096))]
a[6:8] += a[8:10]
x = np.ascontiguousarray(a[:8].transpose(0, 2, 1).reshape(64, 4096))
y = x @ rng.integers(1, 5, 4096)
```

Time `small_area_synthesis._fit_joint_constraints(x, y, ...)` with
precomputed `_joint_calibration.encode_ipu_contributions(x)`, passing
`backend_cache=None` for NumPy or reusing one
`_numba_ipu.IPUBackendCache()` for Numba. For both native fits require
a non-null compiled result and a populated dispatcher signature. Read
`metadata["timers"]` from the first overload of `_HOUSEHOLD_KERNEL`
or `_KERNEL` for the compiler and LLVM lock times.

### CSV fixtures

Write plain UTF-8 with LF endings using this loop on two fresh text
files. It produces 3,560,915 and 10,339,149 bytes. The person file
exceeds both the 4 MiB dispatch threshold and the default read buffer.

```python
hh.write("ct,synthetic_household_id,household_size,TENUR,DTYPE,REPAIR,SHELCO\n")
pp.write("synthetic_person_id,synthetic_household_id,ct,AGEGRP,GENDER,TOTINC,EMPIN\n")
for i in range(150000):
    geo = f"G{i % 37}"
    hh.write(f"{geo},h{i},2,{1+i%2},1,3,{500+i%2000}\n")
    for j in (2*i, 2*i+1):
        pp.write(f"p{j},h{i},{geo},{1+j%16},{1+j%2},{j%50000},{j%30000}\n")
```

For each geography G0 through G36 insert `age`, `gender` and `both`
in that order in the audit specification, mapping each
`(geography, margin)` to the tuple of `AGEGRP`, `GENDER` or both
column names. Pass the person path, `"person"`, `"ct"` and this
mapping to `_population_preparation._audit_counts_streaming` or
`_polars_audit.try_audit_counts`. For maps pass both paths and
`"ct"` to `_map_statistics._compute_linked_statistics_reference`
or `_polars_map_statistics.try_compute_linked_statistics`. Require
non-null native outputs. For the smaller buffer set
`_columnar_csv.CSV_CHUNK_BYTES = 2**20` in the probe process only.
For the late quote change the final `29999` to `"29999"`, require
the native audit to return `None`, then time the complete attempt
including the streaming restart. Compare `json.dumps` on ordered
audit item lists and on the map result tuples outside the timer.

The companion checks passed 211 tests with the extra present.

```bash
python -m pytest -q tests/test_numba_ipu.py tests/test_columnar_audit.py \
  tests/test_polars_map_statistics.py tests/test_population_performance.py \
  tests/test_linked_csv_validation.py
```

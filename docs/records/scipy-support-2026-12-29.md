# SciPy and linked household support, 2026-12-29

**Keep SciPy in the optional `performance` extra.** On two matched
Montréal samples, adding fewer than 400 whole households to each pool
of 20,000 increased the number of tracts with simultaneous fractional
support from 8 to 17 of 18. The worst integer error increased for one
seed and decreased for the other. Keep augmentation opt-in and audit
the assigned households and people separately.

## What changed in each pair

For each seed, `_candidate_preparation.prepare_candidates` drew the same
20,000 households without replacement from the same screened source.
Both runs kept source order. Only the augmented run used
`select_support` to solve a nonnegative linear program (LP) per tract
on the full source. It added the union of households with positive
solution weights above 1e-8, including their linked people. Calibration
used the entire resulting pool in each case. There was no second draw.

Both runs used the same 900 control cells, structural zeros, hybrid
solver, a limit of 16 iterations per stage, absolute tolerance 0.01,
two fitting threads and midpoint integerization. We retested LP
feasibility on each **selected** pool after timing for completed runs.
The only solver statuses were success (0) and infeasible (2).
All errors are absolute cell counts. Fractional errors come from the
calibration reports. The median is over the 18 tract maxima. Integer errors come
from rereading the assigned CSVs with `audit_population`. All completed
runs passed linkage checks, had no unexpected categories and matched
the reported integer maximum.

| Seed | Pool | Households | LP feasible | Converged | Fractional median | Fractional max | Integer p95 | Integer max | Exact integer cells |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 43 | Random | 20,000 | 8 | 8 | 9.376 | 58.859 | 29 | 74 | 82 |
| 43 | Augmented | 20,399 | 17 | 17 | 0.000459 | 37.618 | 32 | 81 | 87 |
| 44 | Random | 20,000 | 8 | 8 | 9.600 | 31.796 | 29.05 | 106 | 82 |
| 44 | Augmented | 20,385 | 17 | 17 | 0.000363 | 30.840 | 26.05 | 64 | 104 |
| 42 | Augmented | 20,387 | 17 | 17 | 0.000673 | 32.451 | 28 | 88 | 95 |

With seed 42, the unaugmented run stopped at the household-size check.
The sample could supply at most 2,125 people in CT `4620017.00` against
2,130 required. No fitted or assigned residuals exist for that run.
CT `4620060.00` remained infeasible after augmentation in all three
samples. Feasibility and convergence happened to agree in completed
runs. The LP neither fits final weights nor guarantees integer accuracy.

## Cost on this machine

| Seed | Pool | Prepare (s) | Fit and write (s) | Total (s) | Peak RSS (MiB) |
| --- | --- | ---: | ---: | ---: | ---: |
| 43 | Random | 2.36 | 3.02 | 5.35 | 714.5 |
| 43 | Augmented | 8.35 | 3.01 | 11.36 | 1,176.6 |
| 44 | Random | 2.34 | 3.02 | 5.36 | 719.3 |
| 44 | Augmented | 8.31 | 2.85 | 11.16 | 1,167.9 |
| 42 | Augmented | 8.13 | 2.90 | 11.03 | 1,175.4 |

For seed 43, support selection added about six seconds and 462 MiB at
peak. The fit and output phase still took about three seconds.
Each measurement used a fresh process. Seed 43 shows the median of
three trials per column. The augmented arm ran first in the first
pair and second in the next two. Numerical results repeated exactly.
Other seeds had one trial per arm. Timings start after checking the
control plan and extracting the same tracts. They include candidate
screening, any support solves, calibration and writing the linked
outputs. The process RSS high-water mark includes imports and setup.
Both measurements stop before the independent checks. Both arms had the
extra installed, so the difference includes the larger selected pool
and the cost of calling the solver. It does not isolate package import
time or predict costs at national scale.

## Reproduction

Use a checkout with the performance extra and the
[2021 CMA workflow](../small-area-reference.md#worked-workflow)
through candidate generation. We measured the working tree based on
`00c4e28ba234` with deferred pandas import. The machine ran macOS 27.3.1
arm64, CPython 3.13.18, SciPy 1.18.1, NumPy 2.5.5, pandas 3.1.2,
Numba 0.68.1 and Polars 2.2.0. Use the local Census tract Profile
ZIP `98-401-X2021007` for CMA 462, observed-proportional normalization
and explicit exclusion of incomplete tracts. The model was
`montreal-cma-2021-all-fields` v1.0.0-rights.1, generation seed
20211102, 100,000 households and 227,732 people. Regenerating from
the cached model reproduced both candidate CSV hashes. Whole-household
screening with known gender retained 86,525 households and 167,819
people, including just 13 six-person households and no larger ones.

Take the first 24 sorted tracts from the `zero-collective` batch.
The initial pilot stopped at the size check. With every five-plus
household counted as five or six, three person targets fell below the
minimum (`4620046.00`, `4620080.00`, `4620105.00`) and three exceeded
the maximum (`4620026.00`, `4620044.00`, `4620069.02`). Compare the same
remaining 18 tracts in every run, retaining their original prepared
targets of 22,375 households and 43,935 people. This sample deliberately
excludes those six conflicts and cannot estimate CMA-wide gains.

```bash
R=runs/montreal-cma-2021-cli-only-2026-11-02
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
measure_support() {
    .venv/bin/python -B scripts/benchmark_support.py "$R/candidates" "$R/controls" \
      --tracts 4620017.00 4620021.00 4620032.00 4620033.00 4620038.00 \
      4620047.00 4620048.00 4620055.02 4620060.00 4620070.01 4620087.00 \
      4620099.00 4620100.02 4620103.00 4620109.00 4620110.00 4620114.00 \
      4620115.01 --pool-size 20000 --subsample-seed "$@"
}
measure_support 43 --augment-support
measure_support 43
measure_support 43
measure_support 43 --augment-support
measure_support 43
measure_support 43 --augment-support
measure_support 44 --augment-support
measure_support 44
measure_support 42 --augment-support
measure_support 42  # Expected rejection
```

The local run is outside version control. Set `R` to the equivalent
directory when rebuilding. Check these SHA-256 values before comparing
results. Equivalent LP solutions can select different households on
other solver versions.

| Input | SHA-256 |
| --- | --- |
| Profile ZIP | `5d29811e5c3171cb16c9564bfbce0a08da45d1584810be2bd74764cbd2329ffc` |
| Model JSON | `317627e0a1f1ce657075644d6e121e1515bf310fbff03456b25f7336d29dc3e0` |
| Candidate households | `2627675a293e77bcf91b41df11d91dbe55b260fed49ba46888831e99898b3e3a` |
| Candidate people | `8895a99e983d1f392e4eb7b6894767b55fdfb7b2dc1d470920a9bc06ebbfdd03` |
| Household controls before tract selection | `30befc0c2f099ed8698ae3e07bb1e445a555780384fa2d1ebc1c92427abe6d24` |
| Person controls before tract selection | `321e1016017bfae86571066089cccdb64ca093c856d90586c9f54b96833b759b` |

## Limits on substitution

`workflows.prepared_calibration._batch_candidates` uses the sparse
`scipy.optimize.linprog` route for structural-zero age and gender
augmentation. Its observed-zero path uses category witnesses. Witnesses
can cover individual positive cells without satisfying them jointly.
Neither path changes the source targets. Preserve the explicit choice,
the LP retry with presolve for unresolved statuses, and the diagnostic
distinction between solver difficulty and infeasibility.

Regional fitting separately uses `_regional_scipy` for sparse constraints
and `_household_solver.run_milp` for integer search. Compiled IPU also
uses SciPy's BLAS and LAPACK interfaces in `_numba_ipu`. Any replacement
would need separate evidence for these paths.

Adapted from Statistics Canada, Hierarchical File, Census of Population:
Public Use Microdata Files, Census Year 2021 (98M0001X2021002), 2021.
This does not constitute an endorsement by Statistics Canada of this product.

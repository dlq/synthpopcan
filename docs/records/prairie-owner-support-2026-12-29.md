# Children in large owner households on the Prairie panel

**Keep the wider template check in the offline pilot.** It restored
observed six- and seven-person household compositions that Saskatchewan
had lost before fitting. It also exposed a trade-off in five-person
homes. Keep the public calibration and regional selection defaults
unchanged.

## What the fractional fit can recover

The [Prairie validation](prairie-validation-2026-12-29.md) found a
large gap in the percentage of five-person owner households with at
least one person under 15. We traced two different problems. The Census
controls fix the number of children by gender and the number of
households in the five-plus group. They leave open which homes contain
those children and how many live in each. An exact fit to the controls
can therefore give a poor joint distribution.

**Five-person owners.** Among age-complete Saskatchewan households,
100 of 114 training homes had children (87.72%). In the regional
holdout, 27 of 35 did (77.14%). The original candidate pools averaged
89.00% after screening and the original fractional result was 87.90%.
Joint language assignment preserved every household's child count.
The regional holdout has no geographic detail at the municipal level.

The split itself matters. Conditional on the 127 homes with children
among these 149 and the 35 homes reserved for comparison, 17.0% of
uniform random partitions would give an absolute training-to-holdout
gap at least this large. This exact calculation describes split
sensitivity within the released sample. It gives no population
confidence interval. Keep the held-out counts out of generation and
calibration. Both provinces have already been examined.

**Six- and seven-person owners.** The template screen asked whether the
exact-size CART bank could fill every age and partnership slot. At size
six the Saskatchewan bank lacked older adult slots. At size seven some
patterns also needed more distinct adults than the bank could supply.
All surviving owner candidates at both sizes had exactly four children.
Changing their weights could only change the number of such homes.

## One change to generation

The adult model already draws eligible profiles from owner households
of sizes five through seven. Apply that same availability check before
dropping a training template. Use the same rule in both provinces.
Keep the exact-size training layout, exact-size child records and every
adult age band and partnership category. For each adult slot, sample a
whole positive-weight CART profile from the closest size with an unused
eligible profile. Preserve the requested household size and tenure.
Require known gender and education for these adult draws. Keep the
subsequent joint adult, bedroom, distinct-profile and language checks.

The offline helper `recover_owner_templates` takes the templates lost
at the exact-size screen. With S originally supported and R recovered,
replace each original draw with probability R / (S + R) and sample
uniformly from the R entries, counting repeats. This restores the
training frequencies in expectation among supported templates before
later generation and screening. Template counts below include repeats.

| Province | Five, supported before and after | Six | Seven |
| --- | ---: | ---: | ---: |
| Saskatchewan | 112 → 112 of 113 | 13 → 17 of 17 | 1 → 5 of 5 |
| Alberta | 415 → 423 of 423 | 114 → 126 of 126 | 54 → 69 of 70 |

One Saskatchewan size-five and one Alberta size-seven template still
lacked an eligible adult slot. Keep both excluded. The existing
single-adult step superseded three recovered Alberta draws before
screening. The later draws and filters can change other records, so
candidate IDs are comparable only within one generation, province and
seed.

## Paired fractional results

Repeat the original local child preference trial with the revised
pools. Use the same 2021 panel, generation seeds 4401 and 4402,
proportional and even language reconciliations, original zero-preserving
pricing method, and 54 controls. Keep the proxy language source and
the [four original exclusions](prairie-validation-2026-12-29.md#study-design).
Each comparison averages four draws. Rebuild weights, swaps, costs and
protected starts for each new pool. Process municipalities by descending
household count, then by CSD code, with the same time budgets. Use the
local fractional child-count distribution by exact size as a soft
preference during regional selection. Apply no extra child exchanges.

The 96 fractional fits across 24 sites converged. The maximum absolute
cell residual was 0.00971 or less against a tolerance of 0.01. All
eight linked validations passed. The table covers the 15 Saskatchewan
and seven Alberta sites eligible for the regional stage.

| Fractional measure | Saskatchewan before | After | Alberta before | After |
| --- | ---: | ---: | ---: | ---: |
| Children in households of five or more | 989.61 | 936.91 | 1,656.74 | 1,643.82 |
| Difference from provincial training rates at fitted sizes | +49.56 | −7.03 | +225.65 | +211.82 |
| Difference at the original size and tenure mix, using training rates by size and tenure | +68.53 | +14.34 | +213.77 | +197.53 |
| Children per six-person owner household | 4.00 | 3.55 | 3.21 | 3.11 |
| Children per seven-person owner household | 4.00 | 2.91 | 3.08 | 2.79 |
| Five-person owners with children | 87.90% | 89.68% | 90.24% | 90.10% |

The training rates are diagnostic comparisons. The local age targets
require 1,918 children in Saskatchewan and 3,994 in Alberta. Applying
provincial rates across all original fitted household sizes would imply
about 2,062 and 3,423, respectively. Neither region can reproduce those
rates throughout. The absolute difference in the five-plus group
decreased in every draw. At fixed original size and tenure counts in
Saskatchewan, the difference for sizes six and seven together fell
from +69.50 to −1.28 children. For size five it moved from −0.97 to
+15.62. Sizes two through four absorbed about 53 more children overall.

To isolate the weighting step, start each municipality with equal
weights over positive support. Move the log weights linearly from zero
to their fitted values, integrating the covariance of child presence
with each block of log weights along the way. Combine municipalities by
their fitted number of five-person owner homes. These contributions
describe the fitted solution and do not predict a refit with a margin
removed.

- Saskatchewan five-person owner candidates stayed at 89.00% with
  children. Among candidates with positive weight the corresponding
  shares were 88.34% and 88.37%. The age and gender contribution to the
  final share moved from −1.57 to +0.35 percentage points. Housing and
  background characteristics together added about one point in each
  case. Within either seed, switching the language reconciliation changed
  the new share by less than 0.03 points.
- Alberta's regional holdout had 38 of 44 five-person owner homes with
  children (86.36%). The age and gender contribution moved from +6.27
  to +6.72 points. The large municipal child total still pulls the fit
  away from the original pool rate of 85.14%.

## Whole-household results

All 88 regional selections reproduced all 4,752 adjusted cells,
including 856 zeros. The linked recount covered 42,300 household and
107,740 person placements across four draws. Absolute differences
summed over the original grouped Census counts remained 6,160,
including 560 for language. Overlapping margins count some people
more than once. The ordinary swap stage alone left 1,466 counts of
absolute discrepancy against adjusted cells, up from 1,436. The
protected starts and final regional fits closed those gaps.

Every draw passed the original checks on support, bedrooms, seven-person
counts by tenure, two-person housing and children, adult composition,
costs and reserved copies. Adult shares stayed within one percentage
point of the swap reference. Monthly costs stayed within $10 of the
fractional mean for each tenure and within $10 of protected starts in
each occupied size and tenure group. Some limits were reached. Nine of
616 preference rows used the provincial distribution because the size
had no positive weight. The earlier trial used 12.

Use the [original holdout and matching rules](prairie-validation-2026-12-29.md#household-composition).
The national CART and economic donors still use the underlying survey.
For large homes, the ten-observation minimum permits comparisons of
five-person owners in both provinces and six-person owners in Alberta.
Those groups cover 62% and 77% of the revised large-home placements,
respectively. Neither province has enough reference homes for a separate
seven-person or large renter assessment.

The table gives absolute differences in percentage points between the
pooled share of large homes with children and the matched holdout share.
Compare the previous local preferences with the same method after
template recovery.

| Seed | Reconciliation | Saskatchewan before → after | Alberta before → after |
| --- | --- | ---: | ---: |
| 4401 | Proportional | 6.93 → 11.60 | 3.85 → 3.15 |
| 4401 | Even | 11.70 → 10.64 | 3.17 → 3.35 |
| 4402 | Proportional | 10.58 → 11.70 | 2.71 → 2.84 |
| 4402 | Even | 11.09 → 12.09 | 3.76 → 2.70 |
| Mean | Both | 10.07 → 11.51 | 3.37 → 3.01 |

Giving each supported municipality equal weight reverses the direction
of both comparisons. In Saskatchewan the mean absolute gap fell from
15.56 to 14.33 points over 56 supported municipality-draw pairs.
In Alberta it rose from 5.62 to 6.08 points over 28 pairs.
The regional reference cannot identify the true share in a specific
municipality.

Saskatchewan's selected six- and seven-person owners averaged 3.53 and
2.92 children, down from four in both groups. The selected child count
in all large households averaged 927.50 against 973.75 previously.
Alberta went from 1,657.00 to 1,642.50. Across municipalities the mean
absolute difference between selected and fractional large-home child
counts fell from 1.78 to 1.33 children in Saskatchewan and rose from
1.94 to 1.97 in Alberta. Closer tracking alone cannot validate the model.

## Other outcomes and reuse

The following are mean absolute gaps in percentage points. Pool
households within a draw for the first five measures. Use the
municipal comparisons for two-person renters. Common language flags
measure agreement on the English and French indicators only.

| Outcome | Saskatchewan before → after | Alberta before → after |
| --- | ---: | ---: |
| Child presence in two- to four-person homes | 3.39 → 2.59 | 4.33 → 4.54 |
| Child presence in four-person homes | 9.42 → 7.07 | 8.98 → 9.48 |
| Common language flags in large homes | 6.13 → 7.59 | 8.69 → 11.84 |
| Every child shares flags with someone aged 15+ | 2.42 → 2.95 | 1.13 → 1.17 |
| No degree holder in large owner homes | 1.31 → 1.13 | 12.54 → 11.67 |
| Two-person renter share | 4.67 → 4.98 | 2.90 → 3.40 |
| Two-person renter bedroom distance | 49.11 → 41.27 | 24.69 → 25.42 |

Count each additional municipality using a candidate ID once per draw.
Local copies count additional placements within one municipality.
Sum each measure over four draws. No ID exceeded two placements
in a draw against the cap of eight.

| Outcome | Saskatchewan before → after | Alberta before → after |
| --- | ---: | ---: |
| Additional municipal uses | 5 → 5 | 16 → 9 |
| Local copies | 6 → 9 | 1 → 9 |
| Protected starts retained | 4 → 4 | 2 → 2 |
| Municipalities repaired | 4 → 7 | 5 → 5 |
| Regional CLI seconds, summed | 1,049 → 1,430 | 883 → 973 |

Regional calls overlapped and each integer attempt retained its original
time limit. The 513-second Saskatchewan run at seed 4401 with even
reconciliation entered repair with five protected starts. Ten attempts
replaced three. Blackfalds at seed 4402 with proportional reconciliation
needed the existing fourth attempt to construct its protected start.
These results establish feasible selections. They do not establish
optimality or a stable timing difference.

**Decision.** Retain the support correction for further comparisons.
Seek independent child counts by exact household size and tenure,
especially for five-person owners. Check the deterioration in common
language flags and local repetition on new sites before proposing a
default change. Do not force a match to this small regional holdout.
The [reuse and language study](prairie-reuse-and-language-2026-12-29.md)
traces both changes on these same inputs.

## Reproduction

The local study at `runs/mt-review/expanded/prairie_child/` includes
the selection and audit scripts, 24 CLI invocations, placement counts,
per-cell and paired comparisons, and input and output checksums.
Follow its README with the frozen original Prairie study. Generation
reproduced all 24 files per province and seed byte for byte, and each
of the eight reconstructed regional inputs matched its recorded hash.
Keep the source microdata and candidate-level results local.

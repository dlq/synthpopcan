# Municipal validation on eleven new 2021 sites

**Keep the language control experimental.** The regional fitter reproduced
all 3,888 adjusted counts in the western comparison. Household language
agreement moved closer to regional evidence in 30 of 36 paired comparisons.
The [follow-up study](western-housing-and-composition-2026-12-29.md)
traces the remaining housing and composition errors and compares
processing orders on the same inputs.
This study changes no control pack, fitting default or safeguard.

The eleven census subdivisions (CSDs) had no earlier fit in the municipal
experiments. The same CSDs recur across seeds and methods. Treat these as
sensitivity checks on eleven places. The earlier
[source review](mother-tongue-source-review-2026-11-22.md) explains why
equal published population counts cannot establish an exact private-household
language distribution.

## Selecting the sites

Use the English [2021 Census Profile](https://www150.statcan.gc.ca/n1/en/catalogue/98-401-X2021006),
archive SHA-256 `f133d818d5078f3d4a6c68e3568653f4a1aab5e5e98b316723bd4b1ce0055c6d`.
Verify every CSD against the geographic index. Match the released regional
strata in the 2021 hierarchical public use microdata file (PUMF). Exclude the
separately coded Toronto, Calgary, Edmonton and Vancouver metropolitan areas
using the [geographic hierarchy](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810003101).
Manitoba and Saskatchewan each have one released stratum.

| Province | Indexed CSDs | Broad source eligible | Language proxy eligible | Distinct adjustments and compatible size totals | New language sites fitted |
| --- | ---: | ---: | ---: | ---: | ---: |
| Manitoba | 239 | 8 | 6 | 4 | 4 |
| Saskatchewan | 951 | 77 | 48 | 19 | 0 |
| Alberta | 423 | 24 | 13 | 7 | 0 |
| British Columbia | 751 | 23 | 10 | 5 | 5 |

Apply the prior suppression, valid-cell and broad rounding checks. Require
the age base (row 8) to match the private-household count (56), with the
25% sample base (1522) within five. For the sensitivity test require the
mother-tongue base (393) to equal 56 and the enumerated population and
occupied dwelling counts to be within four of the corresponding rounded
bases. Preserve the published zeros. A zero does not prove impossibility.
Retain source counts separately from every reconciliation.

The four groups are English without French, French without English, both
and neither. Combine rows 396 + 720, 397 + 721, 719 + 722 and 398 + 723
respectively. Reconcile to 1522 either proportionally or by dividing the
signed difference evenly across positive groups, using stable largest
remainders. Require unchanged positive support. Check that people can fit
the adjusted size counts with five to seven members in the largest category.

Freeze all qualifying sites where the two adjustments differ in Manitoba
and B.C. before measuring fit. The two other Manitoba sites gave identical
adjustments. Three B.C. sites failed the size check and two others gave
identical adjustments. The [Prairie validation](prairie-validation-2026-12-29.md)
uses the 26 reserved Saskatchewan and Alberta sites and reports candidate
support and feasibility separately.

| CSD | Site | Household target | Person target | Person target minus raw language sum |
| --- | --- | ---: | ---: | ---: |
| 4605056 | Two Borders | 480 | 1,120 | −10 |
| 4613032 | East St. Paul | 3,465 | 9,725 | −5 |
| 4613049 | Dunnottar | 495 | 990 | +10 |
| 4617075 | Lakeshore | 535 | 1,190 | +5 |
| 5903043 | Central Kootenay F | 1,760 | 4,115 | +5 |
| 5903056 | Central Kootenay I | 1,130 | 2,610 | +10 |
| 5933035 | Logan Lake | 1,065 | 2,250 | −5 |
| 5951028 | Bulkley-Nechako B | 710 | 1,705 | +5 |
| 5955042 | Peace River C | 2,275 | 5,945 | +5 |

## Western fit and reuse

Use the same provincial model outcomes, linked training partition and
bedroom checks in both candidate pools. The baseline replenishes screened
households. The joint variant then reassigns whole person records among
compatible households to model language agreement. Generate both at seeds
4401 and 4402. Use the 14 broad margins and one language margin with each
reconciliation. Both pools passed nonnegative fractional support checks
for all nine sites at both seeds with both adjustments.

Run `geo calibrate` with the hybrid solver, tolerance 0.01, up to 1,000
iterations and whole-household swaps. Check linked output and retain the
weights. Use the earlier bounded selection procedure to construct feasible
integer starts. Then run [`geo fit-region`](../small-area-reference.md#regional-municipal-fitting)
in descending household-count order with the default 25-second limit per
solve. The command uses one prepared input per province, seed, pool and
adjustment. Local research scripts prepared the inputs. No subsequent
exchanges entered the comparison.

**All 72 fractional fits converged.** The largest absolute fractional
residual was 0.00838. Across all repeats the nine sites represented 95,320
household placements and 237,200 person placements after regional fitting.
Recounting all 54 cells from the linked rosters matched every adjusted
target, including 280 zeros. The sum of absolute cell differences from
adjusted targets fell from 1,510 after swaps to zero after bounded selection
and regional fitting. The protected starts already matched the controls.

The sum of absolute differences from the original grouped source counts
was 6,680 across the 72 fits, including 480 in language. These differences
count overlapping margins. Lakeshore alone contributed 335 per fit. Its
sample tenure counts total 490 against the common household target of 535.
Such differences between sample and full-count bases can exceed rounding.
Review them explicitly before interpreting local fits.

Count an extra municipal use each time a candidate ID appears in another
municipality within one draw. Count copies beyond the first in the same
municipality separately. Never count overlaps between draws.

| Stage across 16 draws | Extra municipal uses | Local copies | Peak uses of one ID in a draw |
| --- | ---: | ---: | ---: |
| Ordinary swaps | 3,971 | 909 | 9 |
| Protected starts | 11 | 56 | 2 |
| Final regional fits | 33 | 7 | 2 |

The final selection traded 22 additional cross-area uses for 49 fewer
local copies relative to the protected starts. Three initial searches
returned no feasible selection within budget. Regional repair replaced
all three retained starts, in East St. Paul, Lakeshore and Logan Lake.
The other 69 initial searches selected a solution. Rechecked safeguards
include the eight-use ceiling, adult shares within one percentage point
of their reference, seven-person counts by tenure and the monthly shelter
cost bounds. There were no capacity or sharing failures in homes marked
suitable under the pilot rules.

| Province and pool | Draws | Proportional cross-area / local | Even cross-area / local | Mean two-person renter-share error (points) |
| --- | ---: | ---: | ---: | ---: |
| Manitoba baseline | 4 | 0 / 0 | 1 / 0 | 0.351 |
| Manitoba joint | 4 | 1 / 3 | 3 / 2 | 0.410 |
| B.C. baseline | 4 | 7 / 1 | 7 / 0 | 0.150 |
| B.C. joint | 4 | 7 / 1 | 7 / 0 | 0.162 |

Elapsed regional CLI times totalled 627 seconds, with a median of 31.8
seconds and a maximum of 98.1. Two jobs could run concurrently. This sum
excludes candidate generation, calibration, start preparation and checks.
Time-limited choices can differ even when repeating the
[same processing order](western-housing-and-composition-2026-12-29.md#processing-order).

## Household agreement and independent checks

Within each multiperson household, compare the two English and French
mother-tongue flags across members. Matching flags can represent different
languages, especially for people with neither flag. Hold out a quarter of
known-age PUMF households within each size and province (seed 20211221).
Use regional stratum 999, giving 1,181 Manitoba and 2,401 B.C. reference
households. Match by size and tenure where at least ten observations
qualify. Exclude unsupported groups and disclose the resulting gaps.
This partition was held out of additional composition training. The
underlying national model used the wider survey.

| Mean absolute agreement gap in percentage points | Baseline | Joint |
| --- | ---: | ---: |
| Manitoba, matched multiperson households | 8.09 | 1.67 |
| B.C., matched multiperson households | 6.10 | 1.95 |
| Manitoba, matched households of five or more | 4.64 | 8.84 |
| B.C., matched households of five or more | 13.76 | 11.43 |

The table averages four regional comparisons per province. Giving each
municipality, seed and adjustment equal weight instead, the mean absolute
gap fell from 8.01 to 5.02 points. All 20 B.C. pairs and 10 of 16 Manitoba
pairs improved. All four Dunnottar pairs and two Two Borders pairs
worsened. Manitoba's large-household comparison represents only 41
five-person owner households in the reference. No large renter group
qualified there. In B.C. the large-renter gap grew from 3.94 to 6.82
points with just 15 reference households. Treat these as regional
diagnostics. Neither the PUMF nor the Profile proxy establishes municipal
household language accuracy.

Use [table 98-10-0240-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810024001)
for the two-person tenure preference and withheld housing observations.
Only Dunnottar and Logan Lake could match both published tenure counts
alongside the adjusted two-person totals. All nine reported zero provided
dwellings. Keep the renter share as a soft preference. The bedroom and
dwelling-type distributions and local Profile cost estimates were withheld.
Peer estimates excluded all broad-qualified sites.

| Absolute error or distribution distance | Cases | Mean | 95th percentile | Maximum | Worst site |
| --- | ---: | ---: | ---: | ---: | --- |
| Two-person renter share, points | 72 | 0.26 | 0.88 | 1.81 | Lakeshore |
| Bedrooms of two-person renters, total variation points | 64 | 34.33 | 80.65 | 87.10 | East St. Paul |
| Detached share of two-person renters, points | 64 | 15.09 | 36.49 | 45.45 | Two Borders |
| Monthly owner shelter costs, dollars | 72 | 172 | 465 | 473 | Peace River C |
| Monthly renter shelter costs, dollars | 72 | 138 | 292 | 298 | East St. Paul |

The two-person renter preference entered fitting. The other rows measure
external agreement. Normalize each housing distribution by its own
published component sum. Omit the zero-sum bedroom breakdown in Two
Borders and dwelling-type breakdown in Lakeshore. The worst bedroom
difference compared just 31 selected households with 20 published across
the bedroom categories. Tenure-specific cost protections limit drift
from model references. Local cost estimates can still be far off.

## Separate broad-only checks in New Brunswick and Ontario

The prior municipal experiments exhausted the source-compatible,
feasible language sites in these regions. Two previously unfitted
municipalities above the old 2,215-household limit passed the broad
checks. In both, row 393 exceeded the private-household base by five.
Do not manufacture four language targets to enter the regional fitter.

Run ordinary `geo calibrate` with swaps, the 14 broad margins and both
candidate pools at both seeds. All eight fits converged and passed
linkage checks. Fractional weights and whole-household counts matched
between candidate variants within each seed. Both sites matched their
household targets. Each region had one study site, so cross-area reuse
cannot be measured.

| Site | Seed | Households | People / target | Absolute cell differences, adjusted / raw | Local copies / peak | Two-person renter share / reference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shippagan parish | 4401 | 2,250 | 4,780 / 4,780 | 24 / 84 | 7 / 3 | 6.95% / 8.00% |
| Shippagan parish | 4402 | 2,250 | 4,779 / 4,780 | 27 / 83 | 12 / 6 | 7.06% / 8.00% |
| Southgate township | 4401 | 3,020 | 8,714 / 8,715 | 13 / 49 | 49 / 9 | 15.13% / 7.92% |
| Southgate township | 4402 | 3,020 | 8,714 / 8,715 | 13 / 47 | 50 / 10 | 14.55% / 7.92% |

Ordinary swaps have no eight-use ceiling. Seven-person owners accounted
for 33 and 28 of Southgate's extra placements. The
[stage comparison](western-housing-and-composition-2026-12-29.md#separate-eastern-check)
found concentration in the fractional weights.

## Evidence and next decisions

Keep the 2021 Profile language comparison experimental. The private-household
source and small-count questions remain open. Validate changes to
large-household support and shelter pricing outside this panel.
Preserve untested sites for confirmation. Repeat the study independently for
2016 when inputs permit.

The local study at commit `5ce670c` retains source checks, preparation
scripts, commands and results under `runs/mt-review/expanded/` in
`west/` and `new_broad/`. The western records include per-cell residuals,
per-draw reuse, population links through candidate IDs and a separate
recount from linked household and person rows. Keep microdata and
candidate-level output local.

# Western housing, household composition and processing order

Use descending household count for the next regional study. Keep the
existing fit safeguards. Changing the order can expose hundreds of shared
household IDs when a late search times out. Combining orders cost over
three times as much as the descending run and saved only one local copy.

The strongest composition result came from using the local fractional
fit to guide the number of children per household. The share of large
homes with children came within one percentage point of the matched
regional reference on average in each province. The
[Prairie validation](prairie-validation-2026-12-29.md) tests that
preference and the revised housing estimates independently on new sites.

This follow-up uses the [nine western municipalities](municipal-validation-2026-12-29.md)
from the 2021 study. It separates three questions.

- Where do the discrepancies first appear?
- Can changes to candidate generation or initial selection improve them?
- How sensitive is selection to processing order with **identical** inputs?

The first study exposed these sites. They are useful for diagnosis. The
initial screen reserved Saskatchewan and Alberta for independent confirmation.
The language margin remains a proxy. The changes here are offline research
helpers. They leave the packaged controls, solver and CLI defaults intact.

## Housing

### Monthly shelter cost

The biggest misses already exist in the estimates from other municipalities.
The $10 limits protect modeled costs. They cannot guarantee that an inaccurate
benchmark agrees with local observations. The following dollar amounts
average the eight scenarios per site in the original study.

| Site and tenure | Local Profile | Peer estimate | Priced candidates | Fractional | Swaps | Protected start | Final |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Peace River C owners | 1,674 | 1,215 | 1,284 | 1,218 | 1,211 | 1,208 | 1,208 |
| East St. Paul renters | 1,440 | 1,116 | 1,088 | 1,155 | 1,132 | 1,155 | 1,149 |

The [2021 Profile](https://www150.statcan.gc.ca/n1/en/catalogue/98-401-X2021006)
reports means in rows 1487 and 1495 for non-farm, non-reserve dwellings.
Rows 1482 and 1490 give the corresponding household bases. They cover
1,880 owners and 110 tenants in these examples, compared with broad
tenure counts of 1,950 and 115. Even removing the cheapest 70 and five
placements respectively gives means of only $1,250 and $1,201. That
calculation tests the size of the count difference. It cannot identify the
excluded households.

**Preserve reported zeros.** The previous regional pricing draw could
replace zero costs with positive amounts or vice versa. Among the 95,320
repeated placements, 463 renters and 46 owners changed from positive to
zero. Another 27 renters and four owners changed from zero to positive.
The offline housing draw now keeps the zero category at every matching
level, including when bedrooms or dwelling type drop out. Keep mortgage,
condominium, subsidy and tenure matching, draw the complete economic
bundle and retain the original bundle below ten donors. A zero alone
does not establish subsidy status.

**Estimate local variation using other communities.** The optional
`scripts/regional_shelter_peers.py` adjustment uses only broad housing
characteristics for the evaluation sites. Exclude all municipalities
eligible for the broad study from the peer set. Fit separately by
province and tenure, requiring at least ten reporting peers. Use log
household count and the shares of one-person households, owners,
detached houses, condominiums, four or more bedrooms, eight or more
rooms, construction through 1960, construction after 2000 and major
repairs. Use each Profile margin's own denominator.

Subtract the existing size and census division estimates from predictors
and costs, excluding each training site from its own estimate. Fit ridge
regression to the differences with training standard deviations, mean
squared loss and a fixed penalty of 0.25. Clip predictions to the training
range. In five folds holding out whole census divisions, mean absolute
benchmark error fell in each group.

| Province | Owner observations | Owner error before → after | Renter observations | Renter error before → after |
| --- | ---: | ---: | ---: | ---: |
| Manitoba | 136 | $168 → $126 | 133 | $139 → $109 |
| B.C. | 272 | $222 → $161 | 266 | $182 → $157 |

### Fresh selection after repricing

Replacing the prices on the old placements would break at least one
tenure-wide cost bound in 43 of 72 cases with just the zero split and 45
with the peer adjustment. For each pricing trial, regenerate the housing
bundles and solve for new protected starts. Hold all person records and
income draws, the owner value benchmark, candidate order, controls and
fractional weights fixed. Run regional selection in descending order.
Both trials matched every adjusted cell across both candidate pools,
both seeds and both reconciliations. Each row covers 72 municipal fits.

| Pricing | Owner mean / p95 / worst ($) | Renter mean / p95 / worst ($) | Two-person renter-share mean error (points) | Extra uses / local copies |
| --- | ---: | ---: | ---: | ---: |
| Original, replay | 172 / 465 / 473 | 139 / 292 / 298 | 0.285 | 35 / 6 |
| Keep zeros separate | 173 / 464 / 471 | 144 / 311 / 325 | 0.342 | 37 / 5 |
| Also adjust for housing characteristics | 155 / 419 / 426 | 109 / 172 / 174 | 0.434 | 28 / 5 |

The table reports absolute error. Keeping zeros separate prevents a
change of category even though it raises mean renter error. The peer
adjustment improved both average cost errors in each seed and
reconciliation. Peace River C owners reached $1,255 per month and East
St. Paul renters $1,288. The adjustment increased both errors in Two
Borders, Central Kootenay I and Logan Lake relative to the zero split
alone. It also raised mean two-person renter-share error. Keep it
experimental pending independent confirmation.

### Two-person renters

Recount the published structure and bedroom categories in
[table 98-10-0240-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810024001)
against individual candidate rows. Every positive reported category had
positive-weight support. Omit the empty bedroom breakdown in Two Borders
and the empty dwelling-type breakdown in Lakeshore. Each metric has 64
comparisons. Total variation is half the sum of absolute differences in
category shares, expressed in percentage points.

| Mean distance in points | Candidates | Fractional | Swaps | Protected start | Final |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bedrooms | 35.99 | 30.87 | 32.01 | 35.66 | 34.33 |
| Detached share | 57.78 | 15.49 | 15.02 | 15.97 | 15.09 |

East St. Paul reports 30 two-person renters and only 20 households across
bedroom categories, all in two bedrooms. That category accounts for 59.87%
of the candidate group, 28.90% under fractional weights and 19.43% after
selection. Assigning the ten missing observations in the model's favour
still leaves a 47.24-point average gap. This sensitivity covers the count
shortfall alone. Sampling and disclosure rounding remain material.

A prior from regional training households reduced mean fractional
bedroom distance from 30.87 to 30.42 points when preserving the original
fractional two-person renter count. A separate prior from similar
municipalities reduced it to 26.77 points. The latter used the nearest
10 of 106 Manitoba peers or 15 of 236 B.C. peers on size, tenure,
structure and bedroom distributions. Blend their predictions equally
with the original weighted shares. Preserve positive support and refit
all 54 adjusted cells within 0.01. Four of eight sites got worse. East
St. Paul's detached error rose from 14.37 to 26.79 points. Keep these
as fractional diagnostics only.

## Large households

Compare the joint-language pool to the original regional PUMF partition
by exact size and tenure, requiring at least ten eligible reference
households per group. Rates below are percentages averaged over seeds
4401 and 4402 and the proportional and even adjustments. Agreement means
all members have the same English and French mother-tongue flags. People
with neither flag may speak different languages.

| Group and measure | Candidates | Fractional | Swaps | Protected start | Final | Regional reference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Manitoba five-person owners, agreement | 40.06 | 62.17 | 59.84 | 67.11 | 66.77 | 75.61 |
| B.C. six-person owners, agreement | 12.37 | 73.83 | 75.62 | 60.73 | 60.49 | 85.71 |
| B.C. five-person renters, agreement | 23.16 | 72.18 | 76.02 | 91.80 | 89.12 | 93.33 |
| Manitoba five or more, child under 15 present | 80.01 | 70.35 | 72.14 | 55.96 | 56.34 | 70.73 |
| B.C. five or more, child under 15 present | 76.28 | 85.85 | 85.88 | 90.62 | 94.42 | 85.05 |
| Manitoba large owners, no degree among members aged 15+ | 55.00 | 55.90 | 55.24 | 54.78 | 55.15 | 72.22 |

Manitoba's large-household comparison covers five-person owners only
(41 reference households, 18 with complete education). In B.C. the
comparison covers five-person owners and renters and six-person owners.
The last two cells have only 15 and 14 reference households. The
six-person owners account for about 212 of the 400 matched B.C.
households. Few candidates in this group agree on the flags. Fractional
weighting concentrates on them, then selecting distinct households
spreads the weight. The effective count of candidate IDs rises from
about 90 after swaps to 212 after regional selection.

### Candidate changes and limitations

The original exchanges prioritize less common responses. No nonmodal
cell reached the ten-household training minimum for B.C. sizes six
and seven. Allowing more mixed households to donate adults changed
household incomes and lost child-to-adult matches in 320 large Manitoba
and 154 large B.C. candidates. Discard that variant.

In `scripts/quebec_household_language.py`, specify the province and the
training partition's most frequent response together. The default remains
Québec and French without English. The new study uses Manitoba or B.C.
and English without French. Replaying the original settings for each pool
reproduced the frozen person links and support logs.

With `complete_modal_children=True`, an additional pass exchanges only
under-15s between untouched mixed households in supported cells. Keep the
original demographic slot, income fields, adult links, unique profiles
and distinct donor homes. Both incoming children must have someone
aged 15+ with the same flags. Count a donor as losing a response only
when its last member with that response leaves. Stop at the training
rate or when no compatible moves remain.

Across the two seeds, 3,956 additional Manitoba and 3,938 additional
B.C. multiperson candidates agreed. No earlier unanimous household or
complete child match was lost. Household income totals and bedroom flags
were unchanged. B.C. six-person owner agreement rose from 12.37% to
19.54% in the candidate pool. Gains were overwhelmingly in the most
frequent response. No new source support for rare languages is implied.

### Protecting seven-person support

One new initial search in Lakeshore, Manitoba, failed at widths 4,000,
8,000 and 16,000. Seed 4402 with even reconciliation required one
seven-person owner. All 2,074 eligible candidates were absent from
the shortlists. The highest ranked came 20,259th. Coverage of the
five-plus control had been satisfied with smaller households.

The offline initial shortlist now checks the two required seven-person
counts separately. Where it offers too few distinct candidates, include
the highest-ranked eligible members of that stratum using the existing
rare-control quota or the required count, whichever is larger. Keep all
previous choices, vetoes, weights and copy limits. The same search then
found a feasible start at width 4,000, without a municipal exception.
The packaged regional fitter already includes all IDs from a supplied
feasible start.

### Refitting after child exchanges

Compare only the joint-language arm with zero-preserving housing draws.
Keep the price proposals fixed, rerun feasibility, fractional calibration,
whole-household swaps, linked validation and both stages of bounded
selection. Recompute every reference that depends on the new pool.
The original 50 broad cells and the adult, degree and penalty columns
are identical per candidate. Only the four language cells can change.

Allowing exchanges across all sizes narrowed the large-household agreement gap in all
eight regional comparisons and 27 of 36 municipal comparisons. At the
candidate level no earlier child match was lost. After fitting, however,
96.04% of matched Manitoba households with children had an adult match
for every child's flags, against 89.03% in the reference. Before the
extra exchanges the corresponding estimates were 91.64% and 89.12%.
The B.C. large-renter mean absolute gap rose from 2.11 to 4.40 points.
The worst municipal bedroom distance rose from 80.65 to 90.62 points.
Keep these outcomes separate from agreement on pooled large households.

### Local preferences for the number of children

The provincial training distributions imply a different number of
children from the exact local controls. Multiply the training mean for
each household size by the count selected at that size. The original
East St. Paul selection implies 2,068 children against a target of
1,570. Peace River C implies 978 against 1,229. The exact counts win.
The discrepancy changes where the children are placed. In the original
joint-language runs the average number of under-15s in large households
fell from 1,037 under fractional weights to 910 in Manitoba. In B.C.
it rose from 1,133 to 1,227.

In a separate trial, change **only** the soft child preferences on the
zero-preserving joint-language inputs. For each exact size, sum the local
fractional weights by under-15 count and divide by that size's total
weight. Keep the provincial row for a size without weight. Retain all
original age controls, the same protected starts and every hard bound.
Rebuilding the prepared arrays with `fractional_child_shares` and then
restoring the provincial rows reproduced both sets of input hashes.

| Joint-language trial | Large homes with children, MB / B.C. | Large homes with matching flags, MB / B.C. | Extra municipal uses / local copies | Regional seconds |
| --- | ---: | ---: | ---: | ---: |
| Zero-preserving prices, provincial preferences | 14.29 / 8.80 | 8.89 / 11.82 | 28 / 5 | 486 |
| Additional child exchanges across sizes | 13.38 / 9.51 | 5.01 / 6.55 | 15 / 4 | 563 |
| Same exchanges limited to five or more people | 13.55 / 8.86 | 4.31 / 5.90 | 19 / 13 | 603 |
| Local preferences alone | 0.98 / 0.63 | 6.10 / 8.74 | 14 / 5 | 305 |

The first two numeric columns show **mean absolute gaps in percentage
points** from the regional reference. Each row covers eight draws, 36
municipal fits, 1,944 exact adjusted cells and 140 preserved zeros.
Each has 3,340 absolute differences from the raw grouped counts. No
candidate exceeded two uses. Timings cover regional calls only. They
depend on concurrent work and solver time limits.

The local preferences improved both regional measures in all eight
comparisons. The mean absolute difference from the fractional number
of children in large homes fell from 31.46 to 3.36 children per
municipality in Manitoba and from 21.80 to 1.73 in B.C. Two-person
renter-share error fell from 0.38 to 0.33 points. Detached-share error
increased from 15.50 to 15.85 points, renter cost error rose by $1.80
and Manitoba child-to-adult agreement moved 1.10 points farther from
its regional reference. No new evidence resolves the small education
and large-renter samples. The Prairie study retains the same baseline
and tests the interventions separately.

## Processing order

Freeze the original candidate columns, weights, controls, economic
bundles, references and protected starts. Verify the SHA-256 of each
canonical input against the archived CLI record, then compare every
reordered field by municipality. Only the row order changes. Run
`geo fit-region` with its usual 25-second limit per integer call. Use
descending household count, its reverse and a fixed permutation from
NumPy's default generator seeded with 20261228 plus the province code.
Reuse the same permutation across both generation seeds, both pools and
both adjustments.

Each order has 16 draws and 72 municipal fits. Each reproduced all
3,888 adjusted cells including 280 zeros from the linked rosters.
Absolute differences from the raw source remained 6,680 across
overlapping margins, including 480 for language. No placement exceeded
two uses per draw. All reservations, adult, size, tenure, cost and
bedroom checks passed.

| Order | Extra municipal uses | Local copies | Retained starts | Renter-share mean error (points) | Summed seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Descending, archived | 33 | 7 | 0 | 0.256 | 627 |
| Descending, replay | 35 | 6 | 1 | 0.285 | 760 |
| Ascending | 574 | 7 | 2 | 0.321 | 738 |
| Shuffled | 552 | 12 | 4 | 0.352 | 957 |
| Share alternatives across orders | 35 | 5 | 1 | 0.284 | 2,485 |

The last row starts from the descending replay. Offer entire municipal
selections from the other orders only when local copies and renter-share
error do not increase. Rank combinations using the existing regional
guards. Recheck the objective at every affected prefix with later starts
reserved. Three municipalities changed in one draw. The cost includes
all three CLI runs and 29 seconds for comparison and verification.
The table sums elapsed times for concurrent calls from prepared inputs.
It excludes generation, calibration and initial preparation. Load and
solver time limits affect the results.

All four draws exceeding 100 extra uses had Peace River C last, with
its original start retained after both the initial search and repair
returned no incumbent. Earlier sites had already selected many of those
IDs. Reserving capacity ensures the eight-copy ceiling still holds.
The four runs span three distinct province, seed, pool and adjustment
combinations. Across the other 13 matched draws, the descending, ascending
and shuffled orders recorded 24, 13 and 14 extra uses respectively.
The large totals reflect the risk of a late fallback. Descending order
does not minimize reuse on every draw.

Repeat all four cases with 100 or more extra municipal uses once,
sequentially after the three-order sweep, with the same input hashes and
time limits. The two shuffled results fell from 253 and 285 to one each.
The two ascending results stayed at 276 and 284. All four replays passed
the protection checks and linked recount. This follow-up targeted extreme
outcomes. Keep the first results in the comparison. Neither time limits
nor order alone explain every difference.

Compared with the descending replay, changing the order replaced about
22% of household placements within municipalities. Even replaying the
same order changed 1,507 of 95,320 placements across five municipalities
or scenarios. Bedroom distance moved by up to 9.48 points across orders
and 12.93 points between descending runs. Avoid interpreting small
differences as stable improvements.

## Separate eastern check

In Southgate the published two-person renter share was 7.92%. The
unweighted candidate shares of 26.29% and 26.33% fell to 14.68% and
14.43% during weighting, then reached 15.13% and 14.55% after ordinary
swaps. Seven-person owners had 1,838 and 1,840 positive-weight candidates,
but only 100 and 119 effective IDs after weighting. The final 150
placements used 117 and 122 distinct IDs. Shippagan had six and seven
placements, all distinct. The Southgate discrepancy starts before rounding.
Neither eastern site has the language counts required by the prepared
regional fitter.

## Reproduction

The original study at `5ce670c` retains the 784-file checksum ledger,
candidate pools, controls and per-municipality starts under
`runs/mt-review/expanded/west/`. The separate local `west_next/` directory
contains the stage audits, trial inputs, CLI logs, per-cell counts, order
sequences, repeatability checks and links to reconstruct selected rosters.
Follow its README in an isolated study directory with the same source
archives. Keep person data and candidate-level results local.

# Matched duplicate removal in prepared regional fits

**Accept the matched pass when linked rosters are available.** The
[regional fitter](../small-area-reference.md#regional-municipal-fitting)
removed all 43 extra local copies in the new CLI runs and all 18 in the
separate Prairie replay. Cross-area reuse stayed unchanged. Every adjusted
control matched in both panels. Keep the experimental language exchanges
separate. These comparisons test preservation of the existing language
patterns, including any discrepancies from observed households.

## Paired runs

We used 2021 inputs, seeds 4401 and 4402, proportional and even
reconciliation, and largest municipalities first. We verified the
original prepared files against their recorded digests, then derived one
`child_language_match` Boolean per candidate from the linked people.
The only input change to the prepared fits was this shared vector.
We kept all exclusions and the existing 25-second limit per integer call.

- **New CLI runs.** We repeated all 16 regional draws from the
  [four-province panel](fresh-municipal-exchanges-2026-12-29.md).
  For each prepared archive we ran
  `synthpopcan geo fit-region prepared.npz --format json --out fit`.
  We recorded the placements immediately before and after duplicate
  removal in each invocation. Replaying the final pass on those same
  inputs reproduced every saved placement and removal summary.
- **Prairie replay.** We started at the saved post-repair placements
  from the [recovered owner study](prairie-reuse-and-language-2026-12-29.md)
  for 15 Saskatchewan and seven Alberta municipalities. This isolates
  the final pass in eight additional draws.

Each municipality contributes four fits. A local copy is a use of one
synthetic household ID beyond the first in a municipality. A cross-area
repeat counts each additional municipality using that ID in the same
draw. IDs distinguish candidates, including those with similar profiles.

| Panel and province | Fits | Local copies before → after | Cross-area repeats before → after | Replacements | Fits changed |
| --- | ---: | ---: | ---: | ---: | ---: |
| CLI, Prince Edward Island | 12 | 3 → 0 | 1 → 1 | 3 | 3 |
| CLI, Nova Scotia | 8 | 26 → 0 | 1 → 1 | 26 | 4 |
| CLI, Saskatchewan | 36 | 10 → 0 | 0 → 0 | 10 | 8 |
| CLI, Alberta | 8 | 4 → 0 | 0 → 0 | 6 | 2 |
| Prairie replay, Saskatchewan | 60 | 9 → 0 | 5 → 5 | 11 | 7 |
| Prairie replay, Alberta | 28 | 9 → 0 | 9 → 9 | 15 | 5 |

The new CLI runs changed 45 of 38,740 household placements, or 0.12%.
In Penhold at seed 4402, each method needed three replacements to remove
two copies. The Prairie replay changed 26 of 42,300 placements. Peak use
of any candidate stayed at two in both panels. No new sharing occurred.

## Fit and composition

We recounted the adjusted cells from the linked records, checked every
reservation against the eight-copy cap and recalculated the original
score for every municipality using all earlier choices. No local score
worsened. Every draw with replacements improved overall.

| Measure | New CLI runs | Prairie replay |
| --- | ---: | ---: |
| Person placements per stage | 93,500 | 107,740 |
| Exact adjusted cells per stage | 3,456 of 3,456 | 4,752 of 4,752 |
| Sum of absolute differences from raw counts, both stages | 4,160 | 6,160 |
| Mean absolute two-person renter-share error, both stages (percentage points) | 3.264 | 4.475 |
| Largest change in mean monthly shelter cost by municipality and tenure | $2.61 | $3.29 |
| Largest change when also split by household size | $19.44 | $9.09 |

Raw residuals sum overlapping cells after reconciliation. The language
source remains a [proxy for the private-household population](mother-tongue-source-review-2026-11-22.md).
Only five municipalities in the four-province panel had distinct targets
under the two methods. The other comparisons help assess repeatability.

The joint counts by size, tenure, child count, unanimity of mother-tongue
flags and child matching stayed fixed. The two-person renter bedroom and
detached counts also stayed fixed. In the CLI panel, we gave each
eligible municipal fit equal weight against the original regional
holdout. The mean absolute gaps stayed at 8.04 percentage points for
unanimity in households of two or more (64 fits), 18.67 for unanimity
in households of five or more (52 fits) and 5.86 for every child
matching someone aged 15 or older (52 fits). These reference samples
cannot establish the true local distributions.

**Other characteristics can move.** In the CLI runs, mean shelter cost
changed in 20 of 704 occupied size and tenure groups. For 72 five-person
owner households in Pictou, Subd. A, the mean rose from $1,500.42 to
$1,519.86 at seed 4401 with proportional reconciliation. Both means were
within $10 of the protected start of $1,510.14. The existing limit is
relative to that start, so two accepted means can differ by up to $20.
In the same municipality at seed 4402, the holdout gap for large owner
households without a degree grew by 1.37 percentage points under even
reconciliation and shrank by 1.39 under proportional reconciliation.

## Runtime and repeatability

The CLI batch took 3 minutes 33 seconds with up to six simultaneous
processes. The final pass accounted for 21.29 of 1,213.46 seconds of
summed invocation time (1.75%). One Nova Scotia draw took 13.04 seconds
of that pass time. Four of 16 draws were already locally unique.
The separate Prairie replay took 12.16 seconds for the final passes.
These timings exclude candidate generation and preparation.

Time-limited initial solves returned different placements from the
earlier study in three draws. Both Saskatchewan draws at seed 4401 had
one additional local copy. Starting instead from the earlier saved fits
reproduced the original **41 to zero** result with 43 replacements.
In one Nova Scotia draw, two solutions removed eight extra copies with
eight replacements each and used different IDs. Both passed all checks.
Two Prairie fits also selected different IDs at equal scores. Compare
the verified fit, reuse and local changes as well as the identities.

The pass can retain duplicates if eligible alternatives are scarce or
the search expires. Report the remaining local copies for each new
region. These panels do not establish that every region can reach zero.

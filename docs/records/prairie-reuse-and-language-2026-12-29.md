# Household reuse and language agreement on the Prairie panel

## Where the changes appeared

The [owner study](prairie-owner-support-2026-12-29.md) restored missing
compositions of large households. We traced two side effects across the
same 15 Saskatchewan and seven Alberta municipalities. The panel and
regional reference have both been used before.

### Repeat placements

Count every placement of a candidate ID after the first in one
municipality as a local repeat. An additional municipality using that
ID counts as cross-area reuse. Sum counts over four draws, keeping IDs
separate across draws and pools. The arrows compare the earlier local
child preferences with the same preferences after template recovery.

| Stage | Saskatchewan | Alberta |
| --- | ---: | ---: |
| Whole-household swaps | 65 → 61 | 101 → 110 |
| Protected start | 10 → 9 | 6 → 24 |
| First regional selection | 6 → 10 | 2 → 9 |
| Final regional selection | 6 → 9 | 1 → 9 |

All 18 final repeats after recovery had fractional weights below 0.02.
The shortlist normally limits candidates of weight at most 0.15 to
one copy when swaps chose none. A single swap placement allows the
solver to consider a second copy. Seventeen of the 18 had exactly one
swap placement. Seven duplicates were already in the protected start.
Regional selection introduced the other 11. Repair removed one extra
copy and introduced none. Fourteen of the final 18 were one- or
two-person households.

### Agreement within households

The four Census counts constrain how many people have each combination
of English and French mother-tongue flags. They leave open who lives
together. A household is unanimous when every member has the same flag
pair. For the second measure, every child under 15 must share a pair
with at least one member aged 15 or older. Different children may match
different people. These indicators cannot establish parentage or
distinguish individual languages within the neither-flag category.

The table shows unanimity among households of five or more in
[supported reference groups](prairie-validation-2026-12-29.md#household-composition).
Require at least ten reference homes per size and tenure. Saskatchewan
contributes five-person owners (29 of 35 unanimous). Alberta contributes
five- and six-person owners (40 of 44 and 10 of 11). Pool eligible homes
within each draw, then average the shares. Values are percentages.

| Stage | Saskatchewan | Alberta |
| --- | ---: | ---: |
| Candidates | 82.41 → 82.59 | 39.00 → 37.89 |
| Positive support | 89.20 → 89.23 | 40.24 → 39.22 |
| Fractional fit | 90.31 → 90.34 | 75.78 → 75.16 |
| Whole-household swaps | 90.14 → 92.65 | 78.44 → 75.26 |
| Protected start | 90.04 → 91.07 | 82.38 → 79.24 |
| First regional selection | 89.00 → 90.94 | 81.85 → 79.02 |
| Final regional selection | 88.98 → 90.45 | 82.22 → 79.07 |
| Regional reference | 82.86 | 90.91 |

The fractional fits already overstate unanimity in Saskatchewan and
understate it in Alberta. Most of the additional movement appears when
whole households are selected. In Alberta, Blackfalds accounted for
2.94 of the 3.14 percentage point drop. Giving each municipality equal
weight, Alberta's mean absolute gap actually fell from 13.08 to 11.27
points. In Saskatchewan it rose from 13.78 to 15.12. Solver deadlines
and the change of candidate pools limit causal attribution.

## Testing alternatives

**Isolate repetition.** Starting from the 88 prior regional selections,
try replacing repeated IDs with unused candidates. Search first among
nearby control profiles, retaining the original solution if checks fail.
Preserve the joint municipal counts by exact size, tenure, number of
children, unanimity and child matching. Require a strict improvement in
the original objective and reprice the complete region in order.

Changing 11 placements in Saskatchewan and 15 in Alberta removed all
18 local repeats. All 12 affected municipal scores improved. The set
of shared IDs, every adjusted control and both agreement measures stayed
the same. The exchange minimized new IDs within each search window.
The 4% gap setting applied to that secondary objective. All 12 searches
reported zero gap within the successful window. This demonstrates
feasibility on the saved draws.

**Rerun regional selection.** Compare the recovered study with two
changes applied together. Offer each shortlisted ID once, keeping any
additional copies required by the verified starting allocation. Add
two soft preferences for agreement. Use the age-complete training
households in the corresponding regional stratum (CMA code 999), with
the same rule in both provinces. Keep the reference split out of these
preferences. The national models still draw on the underlying survey.

For each exact size and tenure with at least ten eligible training
households, penalize the absolute difference between observed successes
in the selection and the training rate times the selected eligible count.
Use a weight of four per household, as for the child-count preferences.
Exclude singletons. For child matching count only homes with children
and use sizes three and up. In a two-person home with a child the two
measures coincide.

Use seeds 4401 and 4402 with proportional and even reconciliation.
Keep the original exclusions, candidate pools, costs, weights, swaps,
protected starts and largest-first order. Retain all safeguards and
the 25-second limit per integer attempt.

## Regional reruns

All eight regional inputs matched their earlier SHA-256 hashes. The
eight calls took 653 seconds of elapsed time running concurrently. The
sum of the regional call times rose from 2,404 to 4,006 seconds. The
number of municipalities retaining their start rose from six to 19.
Each call used the regional CLI with a research driver substituting the
shortlist and preference functions. No generation or fractional fitting
was necessary for these paired comparisons.

The arrows compare the recovered owner study with the new regional
fits. Gaps are mean absolute differences from the matched
regional reference in percentage points. Pool households within draws
unless the row specifies equal weight per supported municipality. The
last row measures municipal tracking of the fractional number of children
in large homes, in children.

| Measure | Saskatchewan before → refit | Alberta before → refit |
| --- | ---: | ---: |
| Local repeats | 9 → 3 | 9 → 19 |
| Cross-area uses beyond the first | 5 → 9 | 9 → 8 |
| Large-home unanimity | 7.59 → 5.60 | 11.84 → 9.83 |
| Large-home unanimity, equal municipal weight | 15.12 → 8.78 | 11.27 → 9.06 |
| Unanimity in homes of two or more | 1.33 → 1.54 | 3.85 → 3.57 |
| Every child matches someone aged 15+ | 2.95 → 0.62 | 1.17 → 1.84 |
| Large homes with children | 11.51 → 10.30 | 3.01 → 5.06 |
| Municipal child-count tracking | 1.33 → 1.73 | 1.97 → 5.70 |

Large-home unanimity improved in seven draws out of eight. Child matching
improved in all four Saskatchewan draws and deteriorated in all four
Alberta draws. These results combine two changes and the effects of time
limits. They do not isolate the effect of each preference.

All 22 repeats came from IDs already duplicated in protected starts.
Sixteen were in retained starts, including 15 in one Alberta municipality
at seed 4402 with proportional reconciliation. A separate exchange after
the refit removed the 22 extras by changing 62 placements. One tripled
ID required complementary flag profiles across several household groups.
The exchange held both language measures, child counts and cross-area
reuse fixed. The overall score improved in every changed draw. Four
unchanged municipalities had slightly higher scores when earlier choices
changed, by up to 1.73 points. Keep this experiment separate from the
original repeat-removal result.

## Protecting the earlier composition

Start from the earlier 26 replacements. Search for whole-household
exchanges that reduce discrepancies against the training sample.
Hold these quantities fixed in each municipality.

- The number of households at each combination of size, tenure and
  under-15 count.
- The IDs shared across municipalities and their locations.
- The bedroom counts and detached count for two-person renters.

Allow no new repeats and no increase in any supported training deviation.
Charge one unit per replacement and four per household of absolute
deviation. Require the original score to hold or improve, with a strict
improvement to displace a protected start. Check the entire sequence
again after selection.

Two short experiments tried six-second attempts on the full shortlist
and three-second attempts in smaller groups. In each experiment one
draw failed regional repricing and reverted to the verified repeat-free
selection. Neither experiment materially improved pooled large-home
agreement. Seven-person homes contribute to prices in later municipalities.
The final comparison therefore keeps those placements fixed during
language exchanges, allows ten seconds per attempt and checks the
original score locally before repricing the full region. The early check
keeps ties from displacing protected starts. Three draws needed a rerun
after the original regional check rejected proposals with ties.

## Final exchange results

All eight draws passed a fresh score calculation from the saved
placements. The two exchange steps together changed 649 household
placements in Saskatchewan and 254 in Alberta relative to the recovered
study. Each region had **zero local repeats**. The original five and
nine cross-area uses remained, with the same shared IDs and locations.
No ID appeared more than twice in any draw, against the limit of eight.

The table compares mean absolute gaps against the same reference sample
in percentage points. It covers only supported groups, including 62%
of Saskatchewan's large homes and 77% of Alberta's. All five-person
and six-person comparisons use the same denominators before and after
the exchanges.

| Measure | Saskatchewan before → final | Alberta before → final |
| --- | ---: | ---: |
| Large-home unanimity | 7.59 → 6.13 | 11.84 → 9.98 |
| Large-home unanimity, equal municipal weight | 15.12 → 12.60 | 11.27 → 10.89 |
| Unanimity in homes of two or more | 1.33 → 0.55 | 3.85 → 3.46 |
| Every child matches someone aged 15+ | 2.95 → 1.62 | 1.17 → 1.20 |
| Child matching, equal municipal weight | 5.57 → 4.71 | 2.13 → 1.99 |
| Large homes with children | 11.51 → 11.51 | 3.01 → 3.01 |
| No degree holder in large owner homes | 1.13 → 0.67 | 11.67 → 11.54 |

Each row below is one paired comparison. Entries are the absolute
gaps in percentage points, pooled over supported households.

| Seed | Reconciliation | Saskatchewan large homes | Alberta large homes | Saskatchewan child matching | Alberta child matching |
| --- | --- | ---: | ---: | ---: | ---: |
| 4401 | Proportional | 4.98 → 4.98 | 12.53 → 10.51 | 2.75 → 1.92 | 1.78 → 1.99 |
| 4401 | Even | 8.09 → 7.19 | 10.51 → 10.51 | 3.14 → 1.36 | 0.68 → 0.63 |
| 4402 | Proportional | 9.55 → 9.55 | 12.73 → 10.71 | 2.16 → 1.68 | 1.20 → 1.09 |
| 4402 | Even | 7.73 → 2.79 | 11.59 → 8.21 | 3.74 → 1.50 | 1.01 → 1.11 |

Large-home agreement improved in five draws and held steady in three.
Across 84 supported municipality comparisons, 14 improved and 70
were unchanged. Saskatchewan's child matching improved in all four
draws. Alberta had two gains and two losses. It lost four and two
matching households in the two weaker draws and gained one and two
in the other draws, for a net loss of three among 7,664 matched
household placements. The mean pooled gap rose by 0.039 percentage
points. Giving each municipality equal weight reverses the direction.

**Checks.** Both the regional refit and the exchange study reproduced
4,752 adjusted counts including 856 zeros across 88 municipal fits.
The linked recount covered 42,300 household and 107,740 person
placements. The sum of absolute differences from the original grouped
counts remained 6,160 including 560 for language. Overlapping margins
count some people multiple times. Every one of the 9,856 municipal
size, tenure and child-count cells stayed unchanged in the final
exchange comparison. Two-person rental shares, bedroom counts and
detached counts held. Checks passed for positive support, bedroom
suitability, seven-person counts by tenure, adult shares within one
percentage point of the swap reference and capacity at every prefix.

Monthly shelter costs remained within $10 of the fractional mean by
tenure and within $10 of the protected start by occupied size and
tenure. Some limits were reached. Two feasible allocations can lie on
opposite sides of the same start. The largest change between their
group means was $16.67. The mean absolute difference from the external
monthly cost estimates changed by less than $0.30 for each tenure in
each province.

**Limits.** Of 1,260 eligible training deviations, 201 improved and
none grew. Separate holdout results can move the other way. The final
language search changed 45 of 88 selections. Among the remaining 43,
26 attempts returned no incumbent, ten gave no improvement, four
failed a feasibility check and three tied the protected start's original
score. The previous verified placements remained in all 43. The
accepted draws took 897 seconds summed across overlapping calls,
excluding rejected runs and the initial duplicate exchanges. Time
limits can change the returned solutions. These are feasible results
on a previously examined panel.

**Decision.** Carry matched duplicate removal forward to
[fresh municipalities](fresh-municipal-exchanges-2026-12-29.md).
Keep the guarded language exchanges experimental. The stronger regional
preferences alone increased reliance on protected starts, and the
final exchanges still leave substantial large-household errors. Seek
independent data on large renters and seven-person homes. Keep the
public CLI and package defaults unchanged.

## Reproduction

The repository helpers `scripts/regional_repeat_exchange.py` and
`scripts/regional_language_fit.py` implement the matched proposal and
the regional trial's copy filter and agreement rows. Replaying the
matched proposal reproduced all 88 municipal allocations exactly.
The private study in `runs/mt-review/expanded/prairie_follow/` includes
the drivers, commands, exchange decisions, placement counts, independent
recounts, paired results and checksums. Follow its README with the
original Prairie and recovered owner studies. Keep microdata and
candidate-level results local.

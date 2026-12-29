# Prairie validation of shelter pricing and child preferences

**Advance revised pricing to broader validation.** It reduced average
monthly shelter-cost error in both provinces, for both tenures and in
all four draws. Local errors remain substantial in small rental markets.

**Keep the local child preference experimental.** The effect on agreement
with observed households changes direction between provinces. Neither
province warrants a special fitting rule. Keep the same safeguards and
see the [follow-up on owner households](prairie-owner-support-2026-12-29.md)
for the effect of missing household compositions on fractional weights.

## Study design

The [western screen](municipal-validation-2026-12-29.md#selecting-the-sites)
reserved every Saskatchewan and Alberta census subdivision (CSD) where
the two language reconciliation methods gave different targets and
the population could fit the household sizes. Use those 26 sites to test
the [earlier findings](western-housing-and-composition-2026-12-29.md)
without tuning either method. Results describe this selected panel.
The largest municipality is Blackfalds, with 3,780 households. Calgary
and Edmonton are separate metropolitan strata in the microdata and
outside this comparison.

| 2021 panel | Reserved | Fractionally feasible | Regional fit | Households | People |
| --- | ---: | ---: | ---: | ---: | ---: |
| Saskatchewan | 19 | 17 | 15 | 4,010 | 9,935 |
| Alberta | 7 | 7 | 7 | 6,565 | 17,000 |

The last two columns give the adjusted targets for one regional draw.
All four exclusions are in Saskatchewan, accounting for 240 households
and 570 people. The same checks apply in both provinces.

- **Meeting Lake No. 466** requires ten immigrants and ten non-Canadians
  with zero first-generation residents. In both full pools the zero removes
  every candidate contributing to either positive count.
- **Rush Lake** requires 14 immigrants and 11 first-generation residents.
  Every candidate contributes at least as many first-generation residents
  as immigrants. A fractional combination cannot close that three-person
  gap. Rush Lake also lacks a usable two-person tenure reference.
- **Timber Bay and Weyakwin** pass fractional calibration. Both report zero
  owners and zero renters among two-person households in
  [table 98-10-0240-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810024001).
  A zero denominator leaves the required renter share undefined. Keep
  zero shares wherever the denominator is positive.

Use the same 14 broad margins plus the English and French mother-tongue
flags in each trial. The [language source](mother-tongue-source-review-2026-11-22.md)
remains a proxy for the private-household distribution. Reconcile the
four groups to the private-household sample total proportionally or
evenly across positive groups. Preserve published zeros. Generate
independent joint-language candidate pools at seeds 4401 and 4402.
Each site contributes four repeated comparisons.

1. **Baseline.** Use peer prices by household count and census division,
   preserve zero-cost status and use provincial training shares for
   children under 15 at each household size.
1. **Revised pricing alone.** Add the fixed housing adjustment by province
   and tenure. Redraw complete housing bundles, keep person income draws
   identical and solve for new protected starts. Keep the provincial child
   preferences.
1. **Local child preferences alone.** Use the local fractional distribution
   of under-15 counts within each exact household size. Retain the training
   row where that size has no positive weight. Keep the baseline prices,
   starts and all other prepared fields identical.

No additional child exchanges or combinations of the two interventions
enter these comparisons. All arms use the same support checks, screened
bedroom-compatible pools, whole-household swaps and seven-person shortlist
coverage. The [regional command](../small-area-reference.md#regional-municipal-fitting)
visits municipalities by descending household count, breaking ties by CSD
code. Its 25-second limit applies to each integer attempt. Repair may
retain the original protected households.

## Calibration

All 96 fractional fits for the 24 supported sites converged with a
maximum absolute residual of 0.00995 against tolerance 0.01. Each of the
eight calibration calls passed linked validation. On the 22 sites with
tenure references, ordinary swaps left a total absolute discrepancy of
1,436 across the adjusted cells. All 176 protected starts across the two
price sets recovered the exact counts. The local preference trial reuses
the 88 baseline starts.

The initial search for Blackfalds at seed 4402 with even reconciliation
and baseline pricing found no solution within the first three time
budgets. The existing fourth attempt on the original shortlist succeeded.
The regional pass retained the same limits for every municipality.

Recounting each selected household and every linked member reproduced
all **14,256 adjusted cells** across 264 municipal fits. Each trial
matched 4,752 cells including 856 zeros, spanning 42,300 household and
107,740 person placements over four draws. The sum of absolute differences
from the original grouped Census counts was 6,160 per trial, including
560 for language. These differences reflect reconciliation across
overlapping margins. They do not count distinct people.

All selections passed positive support, bedroom, adult composition,
seven-person tenure, two-person housing and reservation checks. No
candidate exceeded two copies in a regional draw, against a ceiling of
eight. Adult composition stayed within one percentage point of the swap
reference. Tenure means stayed within $10 per month of fractional means,
and occupied size-by-tenure groups stayed within $10 of their protected
starts. Some limits were reached.

## Shelter costs

Exclude all 77 Saskatchewan and 24 Alberta CSDs qualifying for the broad
study from the training peers. Keep the same ten housing predictors and
ridge penalty of 0.25 used in the earlier study. Three Saskatchewan peers
have more reported detached dwellings than the corresponding total.
Excluding those rows from the adjustment leaves 628 owner observations.
Using those same peers for the original estimator changes its mean error
on the 15 sites from $192.97 to $192.37. The revised estimate gives
$126.58. The remaining training sets contain 307 Saskatchewan renter,
264 Alberta owner and 217 Alberta renter observations.

The [2021 Profile](https://www150.statcan.gc.ca/n1/en/catalogue/98-401-X2021006)
provides independent monthly means for non-farm, non-reserve dwellings
in rows 1487 and 1495. Their household bases can differ from the fitted
tenure counts. Nine of the 22 sites lack a renter comparison because
row 1490 is zero. Leave their observed costs blank. The reporting renter
bases range from 15 to 85 in Saskatchewan and 35 to 835 in Alberta.

Average the absolute dollar error across reporting sites and draws,
giving each site equal weight. Compare baseline → revised pricing in
each column. The first column of errors measures the peer estimate
before generating housing bundles. The next two use actual candidates.

| Province and tenure | Sites | Peer estimate | Fractional | Final | Final p95 | Sites improved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Saskatchewan owners | 15 | 193 → 127 | 144 → 133 | 142 → 132 | 467 → 327 | 8 |
| Saskatchewan renters | 7 | 333 → 316 | 354 → 322 | 353 → 322 | 939 → 910 | 4 |
| Alberta owners | 7 | 204 → 124 | 118 → 106 | 120 → 106 | 279 → 239 | 6 |
| Alberta renters | 6 | 203 → 134 | 174 → 129 | 174 → 127 | 362 → 290 | 4 |

The mean final errors fell in all 16 province, tenure, seed and
reconciliation comparisons. Weighting by reporting households or
omitting any one site from the four-draw average also favoured the
revision in each group. The Saskatchewan owner improvement falls to
just $1.14 when omitting Grand Coulee. Across the four draws, owner
error increased by $42 in Duck Lake No. 463 and renter error by $31
in Meota No. 468.

The shelter-cost limits refer to model estimates. For example, Battle
River No. 438 reports $1,700 per month on a base of 20 renters. Revised
pricing estimates $916. The mean over its renter candidates is $960,
falling to $791 under fractional weights. The $10 bound leaves an
average gap of at least $899 before considering the other constraints.
Grand Coulee reports $1,800 on 15 renters against a fractional estimate
of $1,033. These small bases limit the interpretation of both gaps.

## Household composition

Hold back a quarter of households with known ages within each province
and size before training the regional composition models. Restrict
evaluation to the same regional microdata stratum as generation (CMA 999).
The reference includes 1,029 Saskatchewan and 1,199 Alberta households.
These are regional comparisons. The original national CART models and
economic donor pools also used the underlying survey.

Of the 616 local preference rows, 12 had no weight and used the provincial
row. These were size seven in Rouleau, size three in Sutton No. 103 and
size four in Limerick, each in all four draws. The exact household size
and age controls still apply.

A large household contains at least five members. Require ten eligible
reference households in an exact size and tenure group, then weight
supported rates by that group's share of eligible synthetic placements
in each draw. For child presence and common language flags this admits
35 five-person owner households in Saskatchewan, 44 in Alberta and
11 six-person owner households in Alberta. Neither province supports a
large renter or seven-person comparison. A shared pair of language flags
cannot establish a shared language.

Pool the placements within a province for each seed and adjustment.
Compute the absolute difference between the synthetic and matched
regional percentages of large households with a child under 15.
The following gaps are in percentage points.

| Seed | Adjustment | Saskatchewan baseline → local | Alberta baseline → local |
| --- | --- | ---: | ---: |
| 4401 | Proportional | 2.48 → 6.93 | 7.60 → 3.85 |
| 4401 | Even | 0.25 → 11.70 | 7.93 → 3.17 |
| 4402 | Proportional | 2.03 → 10.58 | 7.85 → 2.71 |
| 4402 | Even | 3.51 → 11.09 | 7.34 → 3.76 |
| Mean | Both | 2.07 → 10.07 | 7.68 → 3.37 |

Recomputing the four-draw mean after removing one observed household
at a time leaves the direction of the result unchanged in each province.
All supported groups still have at least ten observations. This check
measures sensitivity to one observation. The sites and reference
households recur across draws, so the draws cannot establish sampling
precision.

Another measure compares the final **number of children** in all large
households with its local fractional estimate. Mean absolute differences
per municipality fell from 7.16 to 1.78 children in Saskatchewan and
from 13.57 to 1.94 in Alberta. The local preferences use those same
weights, so this improvement measures consistency with the model.

The same provincial preference can push allocations in opposite
directions. Apply the mean under-15 count for each training size to
the numbers of households selected at those sizes. That implies about
2,063 children in Saskatchewan against an exact target of 1,918. In
Alberta it implies 3,424 against 3,994. Every trial still has to meet
the municipal age targets. The preference changes which households
contain the children.

In Saskatchewan, 27 of 35 observed five-person owner households have
children (77.1%). The fractional fit puts that share at 87.9% and
ordinary swaps at 87.5%. The protected baseline starts bring it down
to 75.3%. A preference for the local weights can therefore restore
a discrepancy that the provincial preference had reduced. In Alberta,
38 of 44 observed five-person owner households have children (86.4%).
The fractional share of 90.2% is closer than the protected starts at
94.8%.

**Check the influence of the largest site.** Removing Blackfalds from
scoring leaves a pooled gap of 0.76 points at baseline and 1.08 with
local preferences. Opposite signed errors can cancel when pooling.
Computing absolute gaps for the same six municipalities separately and
weighting each equally gives 8.14 and 5.81 points respectively. For
example, Fairview No. 136 starts below the regional reference and Swan
Hills above it. Their gaps shrink from 15.00 to 7.18 and from 10.48 to
5.42 points. These comparisons use the same observed regional rates
weighted by the mix of supported households in each municipality.

In Saskatchewan, omitting any single municipality leaves the larger
pooled gap under local preferences. Giving the 14 municipalities with
supported placements equal weight reduces the mean absolute gap from
17.33 to 15.56 points. Six improve, six worsen and two are unchanged.
Limerick contributes no supported placements. The observed reference
cannot identify the true distribution in any one municipality.

## Other outcomes and reuse

The following are mean absolute gaps in percentage points. Compare
the three trials separately within each province. Language and education
use the pooled regional comparisons above. The renter share uses a
municipal preference, and the bedroom distribution uses withheld table
categories. Bedroom distance is half the sum of absolute differences
between category percentages.

| Outcome | Saskatchewan baseline / pricing / local | Alberta baseline / pricing / local |
| --- | ---: | ---: |
| Large homes with common language flags | 7.46 / 7.29 / 6.13 | 8.91 / 8.63 / 8.69 |
| Every child shares flags with someone aged 15+ | 2.44 / 2.12 / 2.42 | 1.57 / 1.55 / 1.13 |
| Large owner homes with no degree holder | 1.62 / 2.38 / 1.31 | 11.08 / 11.83 / 12.54 |
| Two-person renter share | 4.71 / 4.85 / 4.67 | 2.55 / 2.68 / 2.90 |
| Two-person renter bedroom distance | 48.17 / 45.82 / 49.11 | 24.80 / 24.65 / 24.69 |

The education comparison relies on just 27 and 33 five-person owner
households with complete education responses in Saskatchewan and
Alberta respectively. Only three and five municipalities supplied
nonempty bedroom counts for two-person renters. Revised shelter pricing
left large errors in average dwelling values. Mean absolute error rose
from $68,359 to $69,537 in Saskatchewan and fell from $120,260 to
$119,371 in Alberta. Retain these checks when evaluating any combination
of interventions.

Count one additional municipal use for each distinct municipality
after the first using a candidate ID in a draw. Local copies count
additional placements within a municipality. Sum each across four draws.
Durations sum the elapsed seconds of regional CLI calls from prepared
inputs. Calls overlapped and wall-clock limits can change the selections.

| Province and trial | Extra municipal uses | Local copies | Retained starts | Repaired | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Saskatchewan baseline | 5 | 3 | 13 | 13 | 1,796 |
| Saskatchewan pricing | 3 | 2 | 12 | 7 | 1,638 |
| Saskatchewan local | 5 | 6 | 4 | 4 | 1,049 |
| Alberta baseline | 5 | 2 | 2 | 6 | 799 |
| Alberta pricing | 11 | 2 | 7 | 2 | 1,088 |
| Alberta local | 16 | 1 | 2 | 5 | 883 |

Under local preferences, Alberta seed 4402 with proportional reconciliation
had ten extra uses against two at baseline. Fairview No. 136 retained its
start after the initial search and repair returned no incumbent. That
start shared five IDs with Blackfalds and four with Millet. Across all
four Alberta local runs, later sites retaining their starts accounted
for 12 of the 16 extra uses. The largest-first order reduces exposure
to this problem but cannot eliminate it.

The Saskatchewan baseline at seed 4401 with proportional reconciliation
took 674 seconds. Nine municipalities retained their starts on the first
pass. As the regional selection changed, 23 repair attempts replaced
five of those starts. Verify actual reuse and retained starts alongside
the exact counts when evaluating search performance.

## Reproduction

The local archive at `runs/mt-review/expanded/prairie/` contains the
registered sites, exclusions, scripts, 40 CLI invocations, input and
output hashes, timing, per-cell results and paired scores. Follow its
README with the original western sources and project environment. The
24 prepared regional inputs reproduce their recorded SHA-256 hashes.
The local preference trial changes only the child shares. The pricing
trial changes only the shelter costs and corresponding protected starts
in the prepared model. Local research scripts prepare these inputs.
Keep microdata and candidate-level files outside version control.

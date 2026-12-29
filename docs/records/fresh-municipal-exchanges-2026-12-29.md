# Household exchanges in previously untested municipalities

**Advance matched removal to integration testing.** It removed all 41
extra local copies without changing the fitted counts, measured language
agreement or household size and child composition. Keep language exchanges
experimental. Overall agreement improved where exchanges succeeded, but
one language subgroup moved further from its reference. No packaged
control, solver setting or default changed.

## Which places qualified?

We checked the ten provincial Profile extracts against 224 previously
examined census subdivision (CSD) codes. Before fitting, we set aside all
15 remaining places where the two adjustments differed and the population
could fit the household sizes. We also included all 12 remaining
Saskatchewan and Alberta sites with identical targets. Some places had
appeared in earlier source screens. None had entered a prior municipal
trial or candidate support test in the study records.

| 2021 panel | Screened | Fitted | Households per draw | People per draw | Language targets |
| --- | ---: | ---: | ---: | ---: | --- |
| Newfoundland and Labrador | 10 | 0 | — | — | Different |
| Prince Edward Island | 3 | 3 | 2,340 | 6,050 | Different |
| Nova Scotia | 2 | 2 | 3,590 | 7,760 | Different |
| Saskatchewan | 10 | 9 | 2,365 | 5,945 | Identical |
| Alberta | 2 | 2 | 1,390 | 3,620 | Identical |

The five comparisons with distinct targets cover Kensington (Part 1),
Crossroads and Kingston on Prince Edward Island, plus Pictou, Subd. A
and Richmond, Subd. B in Nova Scotia. The other eleven sites test
repeatability under solver time limits. Differences between those runs
cannot establish an effect of reconciliation.

Two kinds of support failure appeared before fitting, in both seeds.

- **Household size support.** All ten Newfoundland and Labrador CSDs
  need households larger than five. The generated pools stop at five,
  allowing at most 20,724 of the required 20,935 people. Each CSD falls
  short by 5–70 people. Hopedale and Division No. 4, Subd. D also have
  immigration or generation counts that the available candidates cannot
  match. The generator skips size and tenure groups with no drawable
  exact-size template before it tries the wider owner pool. That wider
  pool can supply adult profiles for one six-person owner layout.
  Check this ordering separately. All seven observed seven-person homes
  lack usable age data.
- **Zero cells and missing reference.** Minton needs ten non-permanent
  residents. Every candidate supplying one also requires a three-person
  home, a renter or a visible minority count. All three targets are zero.
  The two-person owner and renter counts in
  [table 98-10-0240-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810024001)
  are both zero, leaving no denominator for the renter share.

These are limits of the available inputs. We retained every zero and
excluded these 11 places before comparing the interventions.

## Paired comparison

Use generation seeds 4401 and 4402, each with proportional and even
reconciliation. The [Profile language counts](mother-tongue-source-review-2026-11-22.md)
exclude institutional residents and remain a proxy for people in private
households. Adjust positive categories to the private-household sample
total and preserve zeros. Use the 14 broad margins and four combinations
of English and French mother-tongue flags. Keep the same rules in each
province and process larger municipalities first, breaking ties by CSD code.

1. **Regional fit.** Use the [owner recovery study](prairie-owner-support-2026-12-29.md)
   generation policy, peer housing prices, local fractional child
   preferences and verified whole-household starts. Allow 25 seconds
   per regional integer attempt.
1. **Matched removal.** Start with those placements. Replace local
   repeats only when the original score improves. Preserve the joint
   counts by size, tenure, number of children, unanimity and child
   matching. Allow the [existing search](prairie-reuse-and-language-2026-12-29.md)
   up to 3, 10 and 25 seconds in successively wider searches.
1. **Guarded language exchanges.** Start with the matched result. Keep
   seven-person IDs fixed, preserve shared placements, two-person rental
   bedroom and detached counts, and every size by tenure by child-count
   cell. Allow ten seconds per search. Charge four units per household
   of absolute training discrepancy and one per replacement. No supported
   training discrepancy may grow.

Reprice the complete sequence against the original objective after
each pass. No municipality may pay more or use a reserved copy. Keep
the verified placements when the search fails. These comparisons use
the same candidates and initial fits within each draw.

## Fit and reuse

All 64 municipal fits converged fractionally. The largest absolute cell
residual was 0.00962 or less at a tolerance of 0.01. The preliminary
whole-household swaps still left 1,130 counts of absolute residual
across the margins. None of the 64 swap results was exact. The subsequent
regional fits matched all 3,456 adjusted cells. The paired comparisons
cover 38,740 household and 93,500 person placements per stage. These
include four draws per place.

Count a local repeat for each placement of the same synthetic ID beyond
its first use within a CSD. Count cross-area reuse once per additional CSD
using that ID. Keep IDs separate across draws. Two different IDs can
still have the same characteristics.

| Province | Local repeats before → matched | Replaced placements | Cross-area repeats before → matched |
| --- | ---: | ---: | ---: |
| Prince Edward Island | 3 → 0 | 3 | 1 → 1 |
| Nova Scotia | 26 → 0 | 26 | 1 → 1 |
| Saskatchewan | 8 → 0 | 8 | 0 → 0 |
| Alberta | 4 → 0 | 6 | 0 → 0 |
| Total | 41 → 0 | 43 | 2 → 2 |

The matched pass changed 0.11% of placements in 15 of the 64 municipal
fits. In both Alberta draws at seed 4402, removing two repeats in Penhold
required a third replacement. The other 49 fits were already locally
unique. There were no new shared IDs. The subsequent language pass kept
all reuse counts unchanged.

## Household composition

Unanimity means that all members have the same pair of flags. Child
matching means every child under 15 shares a pair with at least one
member aged 15 or older. Flags cannot establish parentage or distinguish
languages within the neither-flag category.

We held back a quarter of households with complete ages within each
province and size before training the regional composition models.
The comparison uses the same microdata stratum as generation (CMA 999).
It contains 142 PEI, 1,016 Nova Scotia, 1,029 Saskatchewan and 1,199
Alberta households. These regional references do not tell us the true
municipal distributions. The Prairie references have been used before,
and the national CART models and pricing pools share the underlying
survey.

Require at least ten eligible reference households at each size and
tenure. Large-home unanimity covers five-person owners in Nova Scotia
(18), Saskatchewan (35) and Alberta (44), plus six-person owners in
Alberta (11). No group of large renters or seven-person households
qualifies. PEI has insufficient evidence for either large households
or child matching. Missing comparisons remain unscored.

The table gives mean absolute gaps from the held-out reference in
percentage points. Pool supported households within each draw, matching
the reference by size and tenure, then average the four gaps. The arrows
compare matched removal with the subsequent language exchanges.

| Province | Unanimity, 2+ | Unanimity, 5+ | Every child matches | Large homes with children |
| --- | ---: | ---: | ---: | ---: |
| Prince Edward Island | 10.75 → 9.43 | — | — | — |
| Nova Scotia | 3.01 → 3.01 | 4.56 → 4.56 | 3.24 → 3.24 | 17.27 → 17.27 |
| Saskatchewan | 2.32 → 1.92 | 9.65 → 6.07 | 1.91 → 1.06 | 8.58 → 8.58 |
| Alberta | 2.69 → 2.69 | 13.67 → 13.67 | 0.54 → 0.54 | 6.28 → 6.28 |

Unanimity in multi-person households improved in every draw in PEI
and Saskatchewan. Nova Scotia and Alberta accepted no language exchanges.
Here are the pooled gaps for each pair of runs.

| Seed | Adjustment | Prince Edward Island | Nova Scotia | Saskatchewan | Alberta |
| --- | --- | ---: | ---: | ---: | ---: |
| 4401 | Proportional | 10.99 → 9.09 | 2.86 → 2.86 | 2.54 → 2.03 | 2.61 → 2.61 |
| 4401 | Even | 10.58 → 9.72 | 3.31 → 3.31 | 2.54 → 2.03 | 2.46 → 2.46 |
| 4402 | Proportional | 10.97 → 9.74 | 3.10 → 3.10 | 2.10 → 1.82 | 2.83 → 2.83 |
| 4402 | Even | 10.46 → 9.17 | 2.77 → 2.77 | 2.10 → 1.82 | 2.83 → 2.83 |

Giving each supported municipal fit equal weight reveals a trade-off.
The first three measures below held exactly during matched removal.
The other two measures compare the original regional fit with the
final households.

| Measure | Supported fits | Original gap | Final gap |
| --- | ---: | ---: | ---: |
| Unanimity in homes of two or more | 64 | 8.00 | 6.75 |
| Unanimity in homes of five or more | 52 | 18.47 | 16.50 |
| Every child matches someone aged 15+ | 52 | 5.98 | 5.11 |
| All members have neither flag, given at least one such member | 50 | 27.90 | 30.85 |
| No degree holder in large owner households | 48 | 8.68 | 8.86 |

Child matching improved in 18 comparisons and worsened in two. Both
losses are the same Longlaketon No. 219 result at seed 4401, where the
gap rose from 2.86 to 3.72 points. Saskatchewan's pooled gap for the
neither-flag group rose from 25.61 to 27.98 points. Exact marginal counts
leave considerable uncertainty about who lives together.

## Individual plausibility

We checked the 93,500 person placements in the final households. Of these,
16,052 were under 15. All had the expected inapplicable codes for education,
labour force status and annual work activity. None had nonzero reported
employment or total income. No non-permanent resident was coded as a
Canadian citizen. These checks cover selected relationships in this panel.

To isolate the effect of income conditioning, hold the final household
selection fixed. Compare each person's original employment income with
the value after the regional model redrew employment and total income
together. Both columns use the same people. This comparison does not
measure how changing income would affect household selection.

| 2021 screen | Eligible placements | Before | After | After (%) | Source (%) |
| --- | ---: | ---: | ---: | ---: | ---: |
| No work in 2020 and employment income of at least $100,000 | 26,294 | 119 | 144 | 0.55 | 0.64 |
| Age 15–19 and employment income of at least $50,000 | 5,756 | 16 | 18 | 0.31 | 0.50 |
| Full-year, full-time work with employment income coded `99999999` | 27,246 | 865 | 865 | 3.17 | 3.59 |

Each denominator includes everyone in the named work or age group.
Use annual work activity (`WRKACT` 1–2 or 11) and age group (`AGEGRP` 3).
Exclude special codes `88888888` and `99999999` from dollar amounts.
The last row tracks a special code separately. The source column uses
unweighted 2021 hierarchical public use microdata with known ages in
the same four provinces and geographic stratum (CMA 999). The respective
source denominators are 9,083, 1,586 and 8,534. The source covers a
broader population than these municipalities and shares data with the
model. Its rates provide context only.

Among people reporting no work in 2020, 65 placements crossed the
$100,000 threshold upwards and 40 crossed downwards, a net increase
of 25. The income draw uses labour force status in the Census reference
week where support allows. That status and work during 2020 describe
different periods. Check the income definitions, coding and donor
matches before treating these unusual combinations as errors. All
three also occur in the source data. The screening thresholds are
exploratory and do not exclude anyone from generation.

## Safeguards and search outcomes

The linked recount recovered every adjusted count at all three stages,
including 464 zeros. The sum of absolute differences from the original
grouped counts remained 4,160, including 140 for language. These are
reconciliation differences across overlapping margins. They count some
people more than once.

- All 7,168 size, tenure and child-count bins stayed fixed. The two-person
  rental share, bedroom counts and detached counts held. Positive support,
  bedroom screening, seven-person counts by tenure and all reservation
  checks passed. Adult shares remained within one percentage point of
  their swap references.
- Monthly shelter costs stayed within $10 of the fractional tenure
  means and $10 of the protected start for each occupied size and
  tenure. Two selections can lie on opposite sides of that start.
  In 40 of 704 occupied cells the change between selections exceeded
  $10, reaching $19.44 for five-person owners in Pictou, Subd. A. Mean absolute gaps
  against local estimates changed by less than $1 in every province and
  tenure.
- Language exchanges changed 585 placements in 29 fits. Of 845 supported
  training discrepancies, 143 decreased and none increased. In 25 fits
  the search returned no candidate solution, six yielded no improvement,
  two failed post-solve feasibility checks and two retained the protected
  start on its original score. All 35 kept the verified matched result.
  The failed proposals in Waverley No. 44 did not invalidate either fit.
  Summed elapsed time across overlapping municipal calls was 27 seconds
  for matched removal and 709 seconds for language exchanges.
- The two methods gave byte-identical regional inputs within each
  Prairie province and seed. At seed 4401 in Alberta, regional selection
  still differed by 329 placements. Timed searches can return different
  valid solutions. The five distinct-target sites give mixed results
  across seeds. Neither adjustment has a consistent advantage.

## Implications for the workflow

Screen sources and candidate support first. Enforce all hard conditions
together and retain a verified regional solution. The swaps had 119
extra local copies and the protected starts still had 52. Requiring
unique IDs from the outset would discard 14 verified starts. Prefer a
separate matched pass once shared use and reservations are known.
Test guarded language improvement last and check subgroup errors against
independent data. The study tested this sequence with two incremental
comparisons. It did not rank all possible orderings or objective weights.

The local study at `runs/mt-review/expanded/fresh_validation/` contains
the exposure and exclusion ledgers, drivers, 48 CLI invocations, paired
results and independent recount. All 16 reconstructed regional inputs
matched their recorded hashes. Follow its README to replay the offline
experiments with the archived inputs. Keep microdata and placements local.

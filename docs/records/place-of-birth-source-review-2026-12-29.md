# Immigrant place of birth in the 2016 and 2021 tract Profiles

**Decision on 2026-12-29.** Keep this as a validation-only candidate for
1.3.0. Both vintages provide a direct private-household denominator and three
usable birth categories. The remaining category depends on reconciliation
with the broad immigration margin. Subtraction produced negative counts in
39 tracts in 2016 and 15 in 2021. An experimental fit succeeded in 21 of 23
selected tracts. No built-in pack or public default changes in this review.

## Source and universe

The [2016](https://www150.statcan.gc.ca/n1/en/catalogue/98-401-X2016043)
and [2021](https://www150.statcan.gc.ca/n1/en/catalogue/98-401-X2021007)
Census tract Profiles report **immigrants of all ages in private households**
by selected places of birth from the 25% sample. The universe includes
naturalized citizens who have ever been landed immigrants or permanent
residents, through May 10, 2016 and May 11, 2021 respectively. Use the
all-immigrant panel (notes 69 and 85). Exclude the recent-immigrant panels
starting at 1217 and 1604, age at immigration, parents' birthplace and
citizenship as substitutes.

The [2016 reference guide](https://www12.statcan.gc.ca/census-recensement/2016/ref/guides/007/98-500-x2016007-eng.pdf#page=6)
and [2021 Census Dictionary](https://www12.statcan.gc.ca/census-recensement/2021/ref/dict/98-301-x2021001-eng.pdf#page=176)
describe birthplace using boundaries at collection and the Standard
Classification of Countries and Areas of Interest, 2016 and 2019 editions
respectively. Use each vintage's own published regions. Selected countries
change, including Ireland, Kenya and Japan in 2016 and the Democratic
Republic of the Congo, Eritrea and Turkey in 2021. The U.S. label also
changes. Never align by position or sum parents with their children.

The [bilingual archive record](bilingual-profile-source-review-2026-11-21.md)
identifies the four ZIPs, checksums and 2016 provenance limitations. Key
the dotted tract code as text within a vintage. Take the total count column
directly. In 2021 check the adjacent symbol as well.

| Count or check | 2016 Member ID | 2021 characteristic ID |
| --- | ---: | ---: |
| All private-household persons, citizenship panel (check only) | 1135 | 1522 |
| All private-household persons, immigration status | 1140 | 1527 |
| Non-immigrants | 1141 | 1528 |
| Immigrants | 1142 | 1529 |
| Non-permanent residents | 1150 | 1537 |
| Immigrants, birthplace panel | 1157 | 1544 |
| Americas | 1158 | 1545 |
| United States, inside Americas | 1168 | 1555 |
| Europe | 1170 | 1557 |
| Africa | 1188 | 1574 |
| Asia | 1198 | 1585 |
| Oceania and other | 1216 | 1603 |

## Person crosswalk and missing data

Checked the [2016](https://www150.statcan.gc.ca/n1/en/catalogue/98M0002X2016001)
and [2021](https://www150.statcan.gc.ca/n1/en/catalogue/98M0001X2021002)
hierarchical PUMF files against the
[field inventory](../_static/hierarchical-pumf-field-eligibility-v1.json),
2016 dictionary and 2021 SPSS labels. Apply `IMMSTAT` first. Code 1 goes
directly to non-immigrant and 3 to non-permanent resident, irrespective of
birthplace. Only code 2 uses `POB`.

| Immigrant's `POB` | Candidate cell |
| --- | --- |
| 2 | United States |
| 3 | Europe |
| 4 | Asia |
| 1 (Canada) or 5 (other) | Remaining known places of birth |
| 8 | Unavailable, ineligible for this margin |

The files contain both Canada-born immigrants and foreign-born
non-immigrants. Inferring status from birthplace would misclassify both.
Reject malformed codes. Flag unknown status (`IMMSTAT=8`) or unknown
immigrant birthplace before fitting. Keep the entire household together
when screening candidates and report lost support. A non-immigrant or
non-permanent resident with `POB=8` still has a known cell.

| Unweighted raw file check | 2016 | 2021 |
| --- | ---: | ---: |
| People | 343,330 | 361,915 |
| Unknown immigration status | 8,161 | 10,939 |
| Immigrant with unavailable birthplace | 2,639 | 3,606 |
| Households affected by either test | 2,672 | 3,577 |
| All members of those households | 12,882 | 17,458 |

These are isolated screening counts before other filters. Every immigrant
with unavailable birthplace also had unavailable generation status, so
broad screening can already remove those households.

## Disclosure and reconciliation

English and French matched on all twelve counts or their unavailable
state for every tract. Each incomplete tract lacked all twelve counts.
All available counts were multiples of five. No reviewed 2021 count was
exactly five. Neither observation identifies the underlying unrounded cells.

| Tract audit | 2016 | 2021 |
| --- | ---: | ---: |
| Complete / scanned | 5,641 / 5,721 | 6,158 / 6,247 |
| Unavailable `x` / `..` / `F` | 73 / 5 / 2 | 89 / 0 / 0 |
| Birthplace total equals status immigrant count | 3,766 | 4,532 |
| Birthplace total minus status immigrant count | −10 to +10 | −10 to +10 |
| Sum of five geographic parents minus birthplace total | −20 to +20 | −50 to +20 |
| United States exceeds Americas | 22 | 1 |
| Status immigrant count minus U.S., Europe and Asia is negative | 39 | 15 |
| Same subtraction using birthplace total is negative | 33 | 13 |
| Exact agreement of both immigrant totals, five parents, nesting and nonnegative remainder | 1,490 | 1,681 |

Reject duplicate, missing, suppressed (`x`), unavailable (`..`), unreliable
(`F`) or invalid inputs. Check the long-form flag (fourth digit 9 means
suppressed) and retain caution flags. The fifth digit concerns income
only. There were 52 and 59 complete tracts with a fifth digit of 9.
The two 2016 `F` cases had fourth digit 5, so flag checks alone miss them.
See the archived metadata, [2021 quality flags](https://publications.gc.ca/collections/collection_2023/statcan/982600062021001-eng.pdf#page=11)
and [random rounding guidance](https://publications.gc.ca/collections/collection_2024/statcan/98-307-x2021001-eng.pdf#page=11).
Observed differences are diagnostics, never an official tolerance. In
2021 tract `5800193.03` the birthplace total is 75 and the five parents
sum to 25. Do not assume routine base-five rounding explains every gap.

For the pilot, retain the broad pack's reconciled non-immigrant and
non-permanent resident counts and its integer immigrant target `I`.
Preserve the three direct published counts `U`, `E` and `A`. Compute the
fourth immigrant cell as `I − U − E − A`. The resulting six cells cover
every private-household person and add three independent constraints.
Retain both published immigrant totals and compare the remainder with
`Americas − U + Africa + Oceania and other`. For example, in 2016 tract
`5350484.04` the raw totals are 95 and 90. The broad target is 94 and
the three direct counts are 10, 55 and 20. The fitted target for remaining
origins is 9 versus 15 by the geographic sum.

All selected tracts had a nonnegative remainder, U.S. within Americas,
published immigrant totals within five and `I` within ten of the birthplace
total. Keep inconsistent cases out pending explicit rules. Never silently
clip a negative remainder, infer suppressed counts or recode an unknown
as other. A zero immigrant target requires consistent zero origin counts.

## Bounded joint pilot

Reused the previously selected 23 tracts, their normalized broad controls
and their original or augmented linked pools from the November 13
multi-region study. The 2016 sample covers Montréal and Toronto. The 2021
sample covers B.C., Saskatchewan, Ontario and Québec. Used the hierarchical
age groups 1–2, 3–11 and 12–13. Each household contributed its full roster.
Compared nonnegative fractional feasibility for the 14 broad margins
alone and with the six-cell margin, excluding candidates that violate
zero targets. Minimized the sum of absolute count discrepancies.

- In 2016 Toronto tract `5350484.04`, the 79,794-household pool solved the
  broad controls exactly but left a minimum discrepancy of 2.5 with
  birthplace. The existing 99,935-household pool solved both with unchanged
  targets.
- In 2021 B.C. tracts `9350156.05` and `9350180.05`, the minimum discrepancies
  were 4 and 3.6 respectively, unchanged by adding birthplace. Both have
  zero immigrant targets. Neither proceeded to fitting.

For feasible cases, supplied normalized household and person controls to
`synthpopcan geo calibrate` with `--geo-dimension ct --joint-solver hybrid --max-iterations 1000 --tolerance 0.01 --integerization swap --workers 2`.
Ran `synthpopcan validate linked` and independently recounted every output
cell. All linked checks passed. No other conditional families were fitted.

| Result | 2016 | 2021 |
| --- | ---: | ---: |
| Fractionally converged / screened | 9 / 9 | 12 / 14 |
| Largest fractional cell error | 0.00615 or less | 0.00449 or less |
| Realized households / people | 16,515 / 47,078 | 28,200 / 74,591 |
| Six-cell total absolute error / number of cells | 17 / 54 | 26 / 72 |
| Six-cell signed error range, people | −1 to +1 | −1 to +4 |
| Tracts exact on all six cells | 2 | 2 |
| Maximum absolute broad cell error after swaps | 8 | 11 |

## What changed relative to the broad controls alone

Repeated the swap fits on the same 21 feasible tracts, candidate pools and
settings with only the six-cell margin removed. Both arms converged
fractionally and passed linkage checks. Each error below sums absolute
differences from the same targets after integerization. The four immigrant
cells exclude the two status categories already covered by the broad pack.
An additional copy means another selection of the same candidate household
within a tract. Reuse across tracts is outside this count.

| Measure | 2016 broad | 2016 with birthplace | 2021 broad | 2021 with birthplace |
| --- | ---: | ---: | ---: | ---: |
| Realized people | 47,077 | 47,078 | 74,595 | 74,591 |
| Four immigrant cells, total absolute error | 3,798 | 12 | 5,130 | 18 |
| All broad cells, total absolute error | 248 | 265 | 316 | 352 |
| Additional household copies | 2,462 | 2,641 | 2,941 | 3,148 |
| Most selections of one candidate in one tract | 142 | 140 | 144 | 156 |

Birthplace agreement improved substantially. Broad absolute error rose
in 11 of 21 tracts, and the two vintages together required 386 more
household copies. This measures agreement with fitted targets. It offers
no independent evidence of better household composition. The selected
cohort includes a feasible zero-immigrant tract (`4080120.05`).

## Release recommendation

Defer the built-in control beyond 1.3.0. Before admission, agree on a
reconciliation and exclusion policy for the remaining category and
conflicting zeros, then test it against fresh small and diverse tracts.
Measure local broad error, composition and within- and cross-area reuse
with the intended release integerizer and other accepted controls. Check
both vintages for missing candidate codes, suppression, insufficient
support and incompatible targets before fitting. Require versioned
definitions and tests that distinguish source discrepancies, fractional
fit and realized errors through the public workflows.

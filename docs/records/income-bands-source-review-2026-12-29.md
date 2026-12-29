# Employment and total income bands in 2016 and 2021

**Keep both person-level band controls validation-only for 1.3.0.**
The tract Profiles publish distributions for the right ages and household
type. Their 100% counts often disagree with the 25% estimates used by the
existing controls. The hierarchical microdata also leave an unresolved
distinction between no income and income coded inapplicable for adults.
Neither field is ready for a built-in pack.

## Definitions and sources

Use annual Canadian dollars for people aged 15 or older in private
households. The [2016 income guide](https://www150.statcan.gc.ca/n1/en/catalogue/98-500-X2016004)
covers calendar 2015. The [2021 income guide](https://www150.statcan.gc.ca/n1/en/catalogue/98-500-X2021004)
covers calendar 2020 for these rows. Exclude the separate 2019 comparisons.
Keep each year's nominal thresholds.

- `EMPIN` combines earnings from paid work and net self-employment income.
  Losses are possible. Use the entire eligible population, including
  people who did no work in the reference year.
- `TOTINC` is personal income before tax from the included sources,
  including transfers. Exclude after-tax income, household income and
  economic-family measures.

We read the English tract downloads for
[2016](https://www150.statcan.gc.ca/n1/en/catalogue/98-401-X2016043)
and [2021](https://www150.statcan.gc.ca/n1/en/catalogue/98-401-X2021007).
Both archive hashes matched the [recorded binaries](bilingual-profile-source-review-2026-11-21.md).
Use 2016 member IDs and 2021 characteristic IDs, with the total column
across sexes or genders. The IDs below refer to counts.

| Field and year | 100% age 15+ | Without | With | Mutually exclusive recipient rows | Overlapping subtotal to omit | 25% age 15+ | 25% recipients |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| EMPIN 2016 | 724 | 725 | 726 | 728–736, 738–740 | 737 | 672 | 681 |
| EMPIN 2021 | 187 | 188 | 189 | 190–200, 202–203 | 201 | 126 | 133 |
| TOTINC 2016 | 691 | 692 | 693 | 695–704, 706–707 | 705 | 672 | 673 |
| TOTINC 2021 | 155 | 156 | 157 | 158–167, 169–170 | 168 | 126 | 127 |

For a comparison, use **without plus the recipient rows**. Retain the
with-income total as a check. Skip 2016 percentage rows 694 and 727.
Use half-open intervals, including the lower bound. Count losses in the
first recipient band. Reserve an actual zero for the without-income group.

- Employment starts below $5,000, then $5,000 to below $10,000, then
  $10,000 steps up to $100,000. The 2016 top band starts at $100,000.
  In 2021 use $100,000 to below $125,000 and $125,000 or more.
- Total income starts below $10,000, then follows $10,000 steps up to
  $100,000. Both years split the upper tail at $150,000.
- For a coarser common comparison, end at $100,000 or more. Use
  employment row 740 or 201 and total row 705 or 168 once, omitting
  their descendants. Keep the original totals and discrepancies.

An alternative pair of 2021 tract tables,
[employment income](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810047601)
and [total income](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810047401)
by place of work status, uses the 25% sample but covers the employed labour
force. These tables cannot supply the full age-15+ distributions.

## Tract checks

For each tract, require one numeric count per listed 100% row, including
the subtotal for audit. Reject symbol-marked cells. The joint comparison
also requires both 25% income recipient counts, their age total, all-age
private-household counts (1135 or 1522), education (1683 or 1998) and
work activity (1873 or 2231).

| Check | 2016 | 2021 |
| --- | ---: | ---: |
| Tracts in extract | 5,721 | 6,247 |
| Complete 100% distribution, each field | 5,590 | 6,100 |
| Employment leaves including without sum exactly to 100% root | 1,456 | 1,559 |
| Total-income leaves including without sum exactly to 100% root | 1,519 | 1,660 |
| Complete joint comparisons | 5,588 | 6,099 |
| Employment root equals 25% age total | 975 | 842 |
| Total-income root equals 25% age total | 970 | 842 |
| Employment root differs from 25% age total by more than five | 3,912 | 4,619 |
| Total-income root differs from 25% age total by more than five | 3,919 | 4,619 |
| Employment and total-income families both pass the strict arithmetic screen below | 3 | 3 |

The strict screen requires the income roots, education, work activity
and sample age totals to agree and to be positive and at most the
all-age count. For each income field the leaves must sum to its root,
and recipient leaves must sum to both published recipient counts.
Employment alone passed in 64 and 70 tracts, total income in 10 and 8.
This diagnostic measures exact agreement before any adjustments. It
does not establish feasibility or a common statistical basis.

In the [paired language fixtures](https://github.com/dlq/synthpopcan/tree/main/tests/fixtures/census)
for tract `4210001.01`, all four distributions and the six comparison
rows per vintage agreed across English and French. Here the leaf sum
includes people without the corresponding income.

| Field and year | 100% root | Leaf sum | 25% age total | 100% recipients | 25% recipients |
| --- | ---: | ---: | ---: | ---: | ---: |
| EMPIN 2016 | 4,000 | 3,990 | 4,005 | 2,105 | 2,070 |
| TOTINC 2016 | 4,005 | 4,005 | 4,005 | 3,965 | 3,955 |
| EMPIN 2021 | 3,985 | 3,990 | 4,025 | 2,310 | 2,285 |
| TOTINC 2021 | 3,985 | 3,990 | 4,025 | 3,900 | 3,940 |

All complete count vectors were multiples of five. The largest absolute
leaf-sum discrepancy within a distribution was 25 in 2016 and 30 in 2021.
Across the two bases, the 2021 employment age total differed by as much
as 535. Preserve [rounding discrepancies](https://publications.gc.ca/collections/collection_2024/statcan/98-307-x2021001-eng.pdf#page=5)
separately from sampling differences. Never use an enlarged rounding
tolerance or silently rescale the 100% rows to the long-form estimate.

Follow the five-digit quality flags in each archive's English metadata.
Check incomplete enumeration, form-level suppression and the income
flags separately. A 9 in digit three concerns short-form income and
a 9 in digit five concerns long-form income. For general form quality,
5 indicates suppression in 2016 and caution in 2021. Retain cell-level
[symbols](https://www.statcan.gc.ca/en/concepts/definitions/guide-symbol)
even when an area flag looks clear. The 131 unavailable 2016 employment
roots included 120 `x`, six `F` and five `..`. All 147 unavailable 2021
roots carried `x` in the adjacent symbol column. One tract in each year
had published bands but a suppressed long-form income recipient count.
Reject missing, duplicate, suppressed, unreliable or malformed required
cells. Keep published zeros as observations subject to rounding. Do not
infer that an unobserved combination is impossible.

## Microdata crosswalk and disclosure treatments

Use the hierarchical files and their English user guides,
[2016](https://www150.statcan.gc.ca/n1/en/catalogue/98M0002X2016001)
fields 44 and 110 and
[2021 v2](https://www150.statcan.gc.ca/n1/en/catalogue/98M0001X2021002)
fields 27 and 99. Both CSV hashes matched the
[field inventory](../_static/hierarchical-pumf-field-eligibility-v1.json).
Both fields agreed row for row with the fixed-width data in the
[2016 archive](https://www150.statcan.gc.ca/n1/pub/98m0001x/2023001/cen16_hier_98m0002x_rec16_hier.zip)
(positions 341–348 and 461–468) and
[2021 archive](https://www150.statcan.gc.ca/n1/pub/98m0001x/2023001/cen21_hier_98M0001X_rec21_hier.zip)
(76–83 and 205–212). We scanned 343,330 and 361,915 records respectively.

The guides describe independent random rounding at $1,000 and at
$10,000 above $100,000. Retain +1 and −1 for nonzero values that
would otherwise round to zero. Top codes vary by region and sex or
gender. The guides' tables 1B and 1D give thresholds and replacement
values. For example, the 2021 total-income threshold for women+ in
Prince Edward Island is $140,000 with a replacement of $214,614.
An amount can cross the $150,000 cut because of disclosure treatment.
Some losses are bottom-coded. Classify the released values only and
report the effect of pooling upper bands. Do not recover original
amounts or interpret a dollar at a cut as exact.

Apply `AGEGRP` first. Groups 1–2 are under 15, groups 3–13 are eligible
and 88 is unresolved. All 51,516 and 51,800 known children respectively
had `99999999` for both fields. Exclude the 26,095 and 30,908 unresolved
ages from these adult diagnostics. The following counts are unweighted.

| Field and year | Known 15+ | Negative | Literal zero | Positive | Unavailable 88888888 | Inapplicable 99999999 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| EMPIN 2016 | 265,719 | 2,000 | 0 | 188,277 | 28 | 75,414 |
| TOTINC 2016 | 265,719 | 604 | 0 | 255,266 | 28 | 9,821 |
| EMPIN 2021 | 279,207 | 2,853 | 0 | 192,270 | 21 | 84,063 |
| TOTINC 2021 | 279,207 | 487 | 0 | 269,427 | 21 | 9,272 |

The guides identify `99999999` as inapplicable for children but do not
explicitly map every adult occurrence to a reported zero. As an independent
check, sum `WEIGHT` across **all** nonzero reported amounts, including
losses and records with unknown age, excluding both special codes. The
rounded recipient counts reproduce table 2 in each guide exactly for
employment (20,447,220 and 21,167,093) and total income (27,507,390 and
29,269,382). The four weighted means agree to the dollar. This supports
excluding both codes from recipient statistics. It cannot establish the
individual reason for every adult code. Keep the codes separate and seek
explicit guidance before assigning the without-income cells. Never place
either code in an upper band or derive an unknown age from income.

## Work activity and release decision

Use annual `WRKACT`, with 1–2 for no work in 2015 or 2020 and 11 for
49–52 weeks full time. The reference-week labour-force field answers a
different question. In the national unweighted known-age microdata,
270 of 85,165 and 678 of 101,715 people in the no-work groups had employment
income of at least $100,000 after excluding special codes from dollars.
Among full-year full-time workers, 2,396 of 90,983 and 2,725 of 95,155
had employment income coded `99999999`. Among adults with both amounts
reported, employment income exceeded total income in 19,278 and 12,056
records. Screen these relationships without forcing inequalities or
replacing earnings based on work status.

The long-form Profile provides another check. In the 2021 example, row
133 reports 2,285 recipients. Subtracting 1,050 full-year full-time
recipients (142) and 975 part-year or part-time recipients (145) leaves
260\. This residual exceeded 15 in 6,088 of 6,099 tracts with complete
income and work-activity comparison rows. Treat it as a diagnostic
across separately rounded counts. In 2016 row 684 covers full-year
full-time recipients alone. The same subtraction is unavailable.

Before admitting either family, verify the adult codes and obtain band
counts on a compatible sample basis or separately review a derived
estimator. Check age, eligibility and support before fitting. Then test
with broad and conditional packs, report raw and adjusted residuals
before and after integerization and repeat the
[linked earnings checks](fresh-municipal-exchanges-2026-12-29.md#individual-plausibility).
Until then, the 25% recipient counts and full-year full-time overlaps
are useful holdouts. This review adds no calibration pack.

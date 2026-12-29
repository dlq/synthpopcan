# Mother tongue in the 1.3.0 control review

**Defer a built-in mother-tongue control.** Keep the four reported-language
groups for validation. They are observable in both hierarchical files, and
the 2021 Québec tract test below required no adjustment to those groups.
Yet even that favourable selection more than doubled household reuse.
Other areas lack a compatible denominator, complete cells or a defensible
way to reconcile the counts.

## Repeatable four-group comparison

Use the [verified person fields and source hashes](mother-tongue-source-review-2026-11-22.md#hierarchical-pumf-verification).
Read the English and French indicators together, `MTNEn` and `MTNFr` in
2016, `MTNEN` and `MTNFR` in 2021. Require 0 or 1 for each. Each person
contributes to exactly one group. Any group may include another language.
Keep people with unavailable non-official write-ins (`MTNNO=88`) in
the denominator. These fields cannot recover all combinations of languages.

Use the following one-based IVT members. Take total first official
language spoken and total sex or gender, plus total age in 2016.

| Source | Population check | Mother tongue | English without French | French without English | Both | Neither |
| --- | ---: | ---: | --- | --- | --- | --- |
| [2016 Canadian CSDs, 98-400-X2016352](https://www150.statcan.gc.ca/n1/en/catalogue/98-400-X2016352) | 1 | 139 | 140 + 146 | 141 + 147 | 145 + 148 | 142 |
| [2021 Québec CSDs, CO-2613](https://desq.quescren.ca/en/dataset/pch-2021-co-2613-table1) | 34 | 224 | 227 + 551 | 228 + 552 | 550 + 553 | 229 + 554 |
| [2021 Québec tracts, CO-2482](https://desq.quescren.ca/en/dataset/pch-2021-co-2482-table1) | 48 | 238 | 241 + 565 | 242 + 566 | 564 + 567 | 243 + 568 |

The 2021 multiple-response subtotals (549 and 563) overlap the groups.
Do not add them. Multiple non-official languages alone appear in 67
municipalities and 346 tracts. Omitting them understates the neither
group. Keep nested language details out of the total. The
[CO-2482 archive](https://desq.quescren.ca/dataset/7edcdc61-a580-4c40-87b9-1b58bb83317e/resource/e0097b68-24bb-406d-af41-2e0aa4fc1764/download/pch-2021-co-2482-table1.zip)
contains `pch-2021-co-2482-table1.ivt` with SHA-256
`366c26356ab6a09b54e210edc10b42d3b0e6329ce599bf4033c03ead8004f614`.

## Suppression and rounding

Join seven-digit CSD codes or full dotted tract codes as text within
one vintage. Check the selected cells individually. The gap below is
the published mother-tongue total **minus** the sum of disjoint groups.
Zero and five counts refer to the seven or eight source cells per
complete area, before combining them into four groups.

| Table | Areas | Complete | Groups sum to total | Gap range | Zero cells | Cells of five |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| 352 | 4,561 | 4,561 | 1,656 | −25 to +20 | 17,541 | 0 |
| CO-2613 | 1,282 | 1,162 | 344 | −15 to +75 | 5,648 | 0 |
| CO-2482 | 1,480 | 1,461 | 364 | −15 to +50 | 2,951 | 0 |

**Correction to the November record.** The largest CSD gap is 75.
In Saint-Narcisse-de-Beaurivage (`2433030`), member 224 is 1,155.
The eight source cells give 10 English, 1,070 French and six zeros.
The private-household check is 1,150. The published official-language
subtotal is itself 1,075. Neither subtraction nor replacing a subgroup
by a subtotal identifies who belongs in the missing 75.

- The 120 incomplete CSDs and 19 incomplete tracts have all selected
  cells missing and a fourth quality digit of 9. This is the long-form
  confidentiality flag in the [2021 data quality guidelines](https://publications.gc.ca/collections/collection_2023/statcan/982600062021001-eng.pdf#page=11).
  Exclude those records. The income flag by itself does not suppress language.
- The smallest positive source cell is ten in each table. In 48 CSDs and
  ten tracts a positive multiple-response subtotal has five zero children.
  The [general rounding guidance](https://publications.gc.ca/collections/collection_2024/statcan/98-307-x2021001-eng.pdf#page=11)
  and table metadata do not establish how the custom tables handled every
  small count. These observed ranges are **not** reconciliation tolerances.
  Preserve nulls and zeros separately. Do not distribute the gap or infer
  that a published zero proves absence.

## Which population is being fitted?

The 2016 table explicitly covers private households. The seven groups,
mother-tongue total and member 1 all agree in 1,179 CSDs. The
[2016 Ontario pilot](mother-tongue-source-review-2026-11-22.md#2016-ontario-pilot-with-whole-household-swaps)
demonstrated a feasible case and a separate broad-control conflict.

The 2021 custom table titles specify private households in the 25%
sample. The mother-tongue labels say population excluding institutional
residents. Compare each root with its table's private-household total
and separately with Profile 1522, a private-household **sample** total.
All available comparisons are within five people. The following exact
counts show why matching those totals alone is insufficient.

| Complete 2021 areas | Root equals table population check | Root equals Profile 1522 | Groups, root and 1522 agree | Groups, root, 1522 and Profile 56 agree |
| --- | ---: | ---: | ---: | ---: |
| 1,162 CSDs | 944 | 614 of 1,130 | 184 | 88 |
| 1,461 tracts | 1,245 | 853 of 1,461 | 226 | 36 |

Profile 1522 was unavailable in 32 of the complete CSDs. The earlier
Québec municipal study used that sample denominator. The 2021 broad
tract workflow allocates to **Profile 56**, the private-household
population from the full enumeration. Only 99 of 1,461 tract group
sums equal 56, even before checking other totals. Profile 393 covers
people outside institutions and differs from the custom root by more
than five in 1,203 tracts. Numerical agreement supports a sample-based
interpretation of the custom tables. It cannot resolve the wording.

For example, tract `4210001.01` has groups 70, 3,910, 35 and 445. Their
sum, the custom root and 1522 all equal 4,460. The fitter needs 4,435,
and 393 is 4,640. In `4080120.05` the root and both private-household
totals are 1,315, but the groups sum to 1,300. Neither qualifies for
the unadjusted test.

## Québec tract test with unadjusted language groups

Of the 36 matching tracts, nine also had equal, positive Profile
8 and 56 counts, allowing the existing broad age-by-gender margin.
Use the archived 2021 Québec cohort of 86,053 candidate households
and 160,214 people also used in the
[municipal pilot](mother-tongue-source-review-2026-11-22.md).
Keep the standard broad normalization. Check nonnegative whole-household
weights against the 50 broad cells, then all 54 cells, excluding
candidates that contribute to zero targets.

Five tracts failed both fractional feasibility checks with this pool
(`4470012.00`, `4620252.00`, `4620421.05`, `4620470.03`, `4620758.04`).
No new failures appeared when adding language. For the remaining
four tracts use the same prepared linked files with and without a
custom `ct,MTNEN,MTNFR` person margin. Run `synthpopcan geo calibrate`
with hybrid fitting, tolerance 0.01, 1,000 iterations, two workers and
whole-household swaps. Both runs passed `synthpopcan validate linked`
and converged fractionally in all four tracts. This compares swaps
before any regional reuse limits or duplicate removal.

Recount the linked placements. Errors sum absolute differences from
the same source targets. Copies count additional uses of the same
candidate within one tract. Each pair is broad alone → with language.

| Tract | Four language cells | 50 broad cells | Extra copies | Peak uses |
| --- | ---: | ---: | ---: | ---: |
| 4080104.00 | 934 → 4 | 28 → 36 | 62 → 79 | 21 → 22 |
| 4620370.00 | 6,933 → 6 | 25 → 10 | 775 → 2,295 | 135 → 217 |
| 4620859.00 | 827 → 0 | 23 → 32 | 204 → 234 | 83 → 89 |
| 5050710.02 | 599 → 1 | 23 → 21 | 176 → 188 | 37 → 40 |
| Total or maximum | 9,293 → 11 | 99 → 99 | 1,217 → 2,796 | 135 → 217 |

Both runs placed 9,600 households. Against a target of 24,525 people
they placed 24,524 and 24,522. Among multi-person households, agreement
of every member on both flags rose from 55.59% to 67.84%. Among children
under 15 living with someone aged 15 or over, the share matching at
least one such person rose from 84.68% to 86.41%. These changes are
uncontrolled. No independent local observation establishes which is closer.

## Decision and reopening conditions

Keep the earlier proportional and even reconciliations as separate
sensitivity tests. The [Atlantic support study](atlantic-owner-support-2026-12-29.md)
shows why neither can fix a missing household composition. Reserve
new sites before tuning. Reopen the control when the source universe
and small-count treatment are documented, a reconciliation rule has
been reviewed, and independent household checks support the resulting
language patterns under the intended reuse safeguards. This evidence
does not establish a national tract, CSD, DA or ADA pack.

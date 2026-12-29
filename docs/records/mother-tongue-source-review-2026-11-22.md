# Mother-tongue source review — 2016 and 2021

The [December decision](mother-tongue-decision-2026-12-29.md) adds
the Québec tract table, corrects the maximum CSD discrepancy and
documents the 1.3.0 deferral.

**Decision: do not build an exact private-household tract pack from the Census
Profile.** Both vintage-specific Profile vectors cover the population excluding
institutional residents, which can include people in non-institutional
collective dwellings. Our linked synthetic people are in private households.
The published tract totals and language categories do not identify the
private-household portion of each language category. Equal-looking rounded
totals alone would not prove the universes are identical. The CSD review
below finds a direct 2016 source and a provisional 2021 Québec comparison.
Neither establishes an exact tract, DA or ADA distribution.

## Sources and universe

| Census | Profile source | Mother-tongue universe and collection | Limitation |
| --- | --- | --- | --- |
| 2016 | [Tract Profile bulk product 98-401-X2016043](https://www150.statcan.gc.ca/n1/en/catalogue/98-401-X2016043) | All ages, population excluding institutional residents; 100% data | Not restricted to private households. |
| 2021 | [Tract Profile bulk product 98-401-X2021007](https://www150.statcan.gc.ca/n1/en/catalogue/98-401-X2021007) | All ages, population excluding institutional residents; 100% data | Not restricted to private households. |

Mother tongue is the first language learned at home in childhood and still
understood. The question was asked on the short form and did not change between
2016 and 2021; see the [2021 Languages Reference Guide](https://www12.statcan.gc.ca/census-recensement/2021/ref/98-500/003/98-500-x2021003-eng.pdf).
These are Census Day characteristics, not knowledge of official languages,
language spoken at home, or a 15-plus variable. Collective-dwelling language
data may also have substantially different imputation rates; the guide reports
this explicitly for 2021. It is not valid to infer the language distribution
of collective residents from the difference in population totals.

The public 2016 table [98-400-X2016194](https://www150.statcan.gc.ca/n1/en/catalogue/98-400-X2016194)
and 2021 table [98-10-0300-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810030001)
do use private-household populations, but their stated geography reaches
CMAs and CAs, not tracts, DAs or ADAs. The 2016 private-household table
[98-400-X2016354](https://www150.statcan.gc.ca/n1/en/catalogue/98-400-X2016354)
includes CSDs, but has a narrower four-member mother-tongue dimension.
The follow-up below compares it with a more detailed table. This source
search does not prove that no other public source exists.

## Reproducible tract example

The checked-in English and French [Profile slices](https://github.com/dlq/synthpopcan/tree/main/tests/fixtures/census)
retain the source headers, full Québec tract `4210001.01` records, encodings,
archive provenance and hashes. We read the original CSV fields and compared
the following total-count cells and their symbols across both languages; all
matched and the 2021 symbols were blank. IDs below are characteristic/member
IDs, not offsets in an arbitrary CSV.

| Vintage | Excluding-institutional mother-tongue total | Private-household 100% comparison total | Difference |
| --- | ---: | ---: | ---: |
| 2016 | ID 112: 4,415 | ID 834: 4,320 | 95 |
| 2021 | ID 393: 4,640 | ID 335: 4,435 | 205 |

The comparison rows are the 2016 economic-family income decile total and 2021
LIM low-income-status total, respectively, each explicitly for the population
in private households. These independently rounded published counts illustrate
the universe mismatch; their differences are not exact counts of collective
residents. One tract does not establish national coverage, source availability
or the absence of mismatches in other areas.

## Classifications and candidate crosswalk

The reviewed Profile roots and broad rows are:

| Meaning | 2016 ID | 2021 ID |
| --- | ---: | ---: |
| Total, excluding institutional residents | 112 | 393 |
| Single responses; English; French; non-official languages | 113; 115; 116; 117 | 394; 396; 397; 398 |
| Multiple responses | 376 | 718 |
| English and French | 377 | 719 |
| English and non-official | 378 | 720 |
| French and non-official | 379 | 721 |
| English, French and non-official | 380 | 722 |
| Multiple non-official languages | not separately published in this vector | 723 |

In the example, the four 2016 multiple-response leaves are 25, 5, 40 and 5,
while their independently rounded parent is 70. In 2021 the five leaves are
40, 5, 50, 10 and 0, while their parent is 105. These are published rounded
values; do not assume children sum exactly to the parent. The 2021 release
added a separate multiple-non-official-languages category; see the
[2021 language release](https://www150.statcan.gc.ca/n1/en/daily-quotidien/220817/dq220817a-eng.pdf).
When comparing vintages, do not invent a 2016 equivalent of that distinct cell.

The [reviewed PUMF field inventory](../_static/hierarchical-pumf-field-eligibility-v1.json)
lists `MTNEn`/`MTNEN` and `MTNFr`/`MTNFR` as separate 0/1 English and French
components in the two vintages. `MTNNO` is the **first write-in** component:
1 means no non-official language, 2–10 are coarsened non-official categories,
and 88 is unavailable. These fields are currently uncontrolled. English,
French and non-official responses can overlap; a respondent may contribute to
more than one language total. They must not be forced into three exclusive
English/French/other totals. Statistics Canada describes the alternative
single/multiple and inclusion presentations in its [language-data guide](https://www150.statcan.gc.ca/n1/pub/89-657-x/89-657-x2020003-eng.pdf).

For a future eligible source, a **proposed**, not implemented, coarsening is
the joint presence of English, French and any non-official language. The
first two flags come from the English and French components; `MTNNO` 1 means
no non-official write-in and 2–10 indicate one. The seven nonempty patterns
would preserve English/French/other combinations. In 2021, both the
non-official-only single row (398) and the multiple-non-official-only row
(723) would have to be combined for that pattern, because the model records
only the first non-official write-in. A value of 88 or an all-zero combination
requires explicit source/model investigation, not silent allocation. Verify
the PUMF coding, source categories and sample coverage independently before
claiming this is a complete implementable crosswalk; detailed language or
multiple-non-official counts cannot be reconstructed from the first write-in.

As an alternative, separate binary English and French component margins may
overlap conceptually, but each binary margin needs its own full, compatible
private-household denominator and an independently sourced numerator. A
single total-response table is not an exclusive partition. Neither method
resolves the Profile/private-household universe mismatch by itself.

## Rounding, suppression and preflight

- Census characteristic totals and cells are independently rounded, commonly
  to base five; never treat parent/child differences as an automatic source
  error or as proof of a population-universe difference. Validate the correct
  product's rounding policy and retain original cells, adjustments and
  residuals. The numerical reconciliation tolerance must be justified for the
  actual cells being combined and cannot cover a different universe.
- An observed `0` can be a true or rounded zero. It is not automatically a
  structural prohibition. Missing, duplicate, suppressed or invalid required
  cells make a geography unavailable; do not impute them as zero.
- Statistics Canada's [symbol legend](https://www.statcan.gc.ca/en/concepts/definitions/guide-symbol)
  distinguishes `x` (confidentiality suppression), `F` (too unreliable),
  `..` (unavailable), `...` (not applicable), and `r` (revised, not
  suppressed). The existing Profile reader conservatively requires review
  for nonempty adjacent symbols, including `r`; retain the original symbol
  and reason. Do not infer a suppression threshold from a zero or apply a
  threshold from a different Census product without verification.
- Reject incompatible vintage, geography, universe, categories, missing model
  fields, unavailable `MTNNO`, and unsupported candidate combinations before
  fitting. Explain the source or model mismatch and suggest a compatible source
  or omitting the margin. Report realized and fractional residuals, exclusions
  and any explicit approximation separately from convergence.

## CSD follow-up — 2026-12-14

**Use four English/French response patterns for a feasibility pilot.** Prefer
directly published combinations from the 2016 table below. The 2021 Québec CSD universe is supported for
research, with small-count handling still to resolve. No new control pack is accepted. All table
counts below are published 25% sample estimates for all ages. The PUMF record
counts are unweighted and must never be used as population targets.

### 2016 — two tables for the same 4,561 CSDs

In the [QUESCREN copy of 98-400-X2016354](https://desq.quescren.ca/en/dataset/chssn-2016-98-400-x2016354),
select total age, total sex and characteristic 1 (private-household population).
The four members are **total, English, French, English and French**. There
is no published fourth response group for neither. The dimension note defines
mother tongue but does not specify the full allocation rule for combinations.

Instead use [Statistics Canada 98-400-X2016352](https://www150.statcan.gc.ca/n1/en/catalogue/98-400-X2016352)
([IVT](https://desq.quescren.ca/en/dataset/pch-2016-98-400-x2016352)).
Select total age, sex and first official language spoken. Characteristic 139
explicitly counts mother tongue for persons in private households. Its seven
distinct groups retain multiple responses. Do not add the nested rows 143
and 144 to their parent 142. All 4,561 seven-digit CSD codes in the two
extracts matched one-to-one, with numeric cells for every selected member.
Characteristic 139 matched private-household row 1 exactly for 3,063 CSDs
and differed by five in the other 1,498.

| English flag | French flag | 2016 rows in 352 | 2021 candidate rows in CO-2613 | Meaning irrespective of other languages |
| --- | --- | --- | --- | --- |
| 1 | 0 | 140 + 146 | 227 + 551 | English without French |
| 0 | 1 | 141 + 147 | 228 + 552 | French without English |
| 1 | 1 | 145 + 148 | 550 + 553 | Both English and French |
| 0 | 0 | 142 | 229 + 554 | Neither English nor French |

For Montréal **city** (2466023), 354 gives 1,663,220 total, 221,520 English,
853,030 French and 27,210 both. The first three response patterns from 352
give 221,515, 853,025 and 27,210. Across the matched CSDs, 4,557 agree to
within ten people on all three comparisons. This is empirical support for the
interpretation, not a documented rounding tolerance. Subtracting the three
members of 354 from its total produces **239 negative remainders**, including
355 minus 360 in 1001155. Use the published neither group from 352 instead.

### 2021 — comparable categories and a Québec CSD candidate

[CO-2386 table 1](https://desq.quescren.ca/en/dataset/qcgn-2021-co-2386-table1)
directly supplies the seven groups for private households. In both parts select
total age and gender, characteristic 34 and language members 1–8. Members
9–13 describe first official language spoken and must be excluded. The 241
geography entries cover selected larger regions, without a comparable
seven-digit CSD series. Never substitute a CMA for its central municipality.

[CO-2613 table 1](https://desq.quescren.ca/en/dataset/pch-2021-co-2613-table1)
has 1,282 Québec CSD codes. Select total first official language spoken and
gender. The title and 2A-L notes describe private households. In both English
and French, however, mother-tongue row 224 names the population excluding
institutional residents. The [long-form collection design](https://www12.statcan.gc.ca/census-recensement/2021/ref/98-500/005/98-500-x2021005-eng.pdf)
supports a private-household interpretation. The independent checks below resolve the denominator for a pilot.
Retain the conflicting label in the source evidence.

- Of 1,162 CSDs with complete numeric cells, row 224 matched private-household
  row 34 exactly in 944 and differed by five in 218. All 11 selected cells
  were null in the other 120 CSDs. Exclude them without assigning a specific
  suppression cause from a null alone.
- For Laval (2465005), rows 229 and 554 give 143,630 + 1,110 = 144,740.
  The corresponding Laval economic region (2445) in CO-2386 reports 144,740
  non-official-only responses. All seven groups and the total agree within
  five for this comparison. Row 554 is positive in 67 CSDs. Omitting it
  would systematically lose people with several non-official languages.
- Row 549 is a subtotal of multiple responses. Never add it to its leaves.
  The difference between row 224 and all eight leaves ranges from −15 to
  +75, versus −25 to +20 for the seven 2016 leaves. In 2417055 the 2021
  multiple-response subtotal is 25 with five zero leaves. Preserve those
  published values. Do not assume ordinary base-five rounding explains
  every discrepancy or infer structural zeros.

### Hierarchical PUMF verification

The [field inventory](../_static/hierarchical-pumf-field-eligibility-v1.json)
records the SPSS and CSV hashes. The two binary components have no recorded
missing values in either vintage. Check the exact names with case preserved.

| Vintage | English and French fields | Records | First write-in unavailable | Verification |
| --- | --- | ---: | ---: | --- |
| [2016](https://www150.statcan.gc.ca/n1/en/catalogue/98M0002X2016001) | `MTNEn`, `MTNFr` | 343,330 | 15,520 | Local hierarchical dictionary and full CSV scan, CSV SHA-256 matched inventory |
| [2021 v2](https://www150.statcan.gc.ca/n1/en/catalogue/98M0001X2021002) | `MTNEN`, `MTNFR` | 361,915 | 25,831 | Recovered CSV and English SPSS syntax matched the inventory hashes and all three value-label sets |

Both inventories code 0 as absent and 1 as reported. For `MTNNO`, 1 denotes
no non-official language, 2–10 a reported first write-in and 88 unavailable.
Both CSVs contain all seven known patterns and all four English/French
patterns among records coded 88. For (1,0), (0,1), (1,1) and (0,0) the
2016 counts were 198,205, 71,529, 1,949 and 71,647. The 2021 counts were
208,355, 72,203, 3,349 and 78,008. Both include unavailable write-ins.
Treating 88 as absence would change the interpretation of those
records. Neither a count of distinct languages nor a second write-in can be
recovered.

The existing all-fields CSD candidate files for 2016 (272,731 people) and
2021 (160,214) both contained the three fields, all seven known patterns and
all four combinations with code 88. These are synthetic support checks only.
They cannot establish raw 2021 frequencies or joint whole-household feasibility.

For the four-group pilot require both binary fields, count each person once
and leave `MTNNO` untouched. A person reporting all three components belongs
to the both group. A separate English inclusion total would include both
English-bearing groups, and likewise for French. Never add those overlapping
totals to count people. A seven-pattern fit additionally needs a defensible
policy for 88 and invalid combinations. Keep it deferred.

### Reproduction and next gate

Read the IVTs with `pyivt` 0.1.0 and PyArrow 27.0.0. All indices above are
one-based IVT members. Use member 1 for each total selector. Extract the
parenthesized seven-digit geography code, check uniqueness and retain the
source quality flags. The following SHA-256 hashes identify uncompressed IVTs.

| Table | SHA-256 |
| --- | --- |
| 2016 354 | `9e70e0b3b80fbe0fe3c7c11212a9054d92557ae15861b9405b93fa52a0f66d58` |
| 2016 352 | `0384feb1b2e94e0f1aaa12ecc28333481f58e7db0af844f49f9d484ee629ebfd` |
| 2021 CO-2613 | `f7aab7fbc2cb8d994a0bbcfc965aafa98ed59f0e24ac4bf5b0b7953b8a43508d` |
| 2021 CO-2386 part 1 | `7e854e86ff278354b59e2bafe3277402a83fe2042d4145acfa04eb528aa8fc00` |
| 2021 CO-2386 part 2 | `aba1d319bece08471ffe96cd0bcdcc487b8e41a179e388dea36d5a6485fea982` |

### 2016 Ontario pilot with whole-household swaps

We screened the two Ontario CSDs from the earlier compatibility review using
the same augmented Toronto-derived pool of 99,935 candidate households and
272,731 people. This is a support experiment, not a representative sample of
Ontario communities. We derived the binary pair on each person, retained
unavailable write-ins and used unadjusted 352 counts. Both sets of four
counts summed exactly to their broad person totals.

We minimized the sum of absolute cell errors over nonnegative fractional
household weights, excluding households contributing to published zeros for
this strict feasibility screen. Cramahe (3514014) had zero minimum error in
all four runs. Melancthon (3522019) had a minimum of 11 with broad controls
alone and again with mother tongue. We excluded it from fitting. The extra
margin did not increase the minimum error or fix the original conflict.

Cramahe targets in English-without-French, French-without-English, both,
neither order were **6,080 / 80 / 0 / 195**. The both cell is a published
zero. The strict screen removed 991 candidates for that cell, leaving 98,944
households. This experiment does not establish a structural zero.

| Cramahe margins | Largest reported fractional error | Largest realized broad error | Realized people | Realized four groups | Sum of absolute group errors |
| --- | ---: | ---: | ---: | --- | ---: |
| Broad (14) | 0.004010 | 7 | 6,354 | 5,416 / 132 / 31 / 775 | 1,327 |
| Broad + mother tongue (15) | 0.0000170 | 6 | 6,355 | 6,080 / 80 / 0 / 195 | 0 |
| Broad + four conditional (18) | 0.000124 | 4 | 6,359 | 5,442 / 111 / 18 / 788 | 1,280 |
| All five families + mother tongue (19) | 0.000888 | 7 | 6,359 | 6,080 / 81 / 0 / 198 | 4 |

The four conditional margins were directly sourced marital status, education,
labour-force status and work activity. All four fits converged fractionally
and passed linked validation with exactly 2,565 households. The table reports
count errors, with mother tongue measured even when withheld from fitting.
The 19-margin fit missed the person target by four and increased the largest
broad error by three. Its largest conditional error was two. A single exact
15-margin result does not guarantee exact integer fits elsewhere.

The local evidence in `runs/mt-review/pilot/` includes the feasibility
screen, normalized CSVs, CLI commands, weights, reports and independent audit.
We used `geo calibrate` with the 2016 CSD namespace, hybrid solver, tolerance
0.01, 1,000 iteration cap, full pool, two workers, swap integerization and
saved weights. The audit recomputed fractional counts from household weights,
checked all fractional maxima against the report to within 0.00001,
verified realized copies against integer weights and recounted the linked
people from their English and French flags.

### 2021 population check and original file recovery

The [2021 Census Dictionary, population and dwellings](https://www12.statcan.gc.ca/census-recensement/2021/ref/dict/98-301-x2021001-eng.pdf#page=338)
limits long-form sample topics to private households. Collective dwellings
received the short form only. CO-2613 identifies a 2A-L target group and
25% sample data. Row 224's exclusion of institutional residents is a broader
description than the actual sampled population. We found no table-specific
erratum and retained both the original label and the following checks.

Join the Québec CSV from [Profile 98-401-X2021006](https://www150.statcan.gc.ca/n1/en/catalogue/98-401-X2021006)
by seven-digit CSD, retaining only numeric total cells with blank symbols.
All 1,282 codes matched. Of the 1,162 complete CO-2613 cases, row 224 was
within five of Profile 1078 (private households, all ages, 25% knowledge of
languages denominator) in **every case**, including 617 exact matches.
Only 411 were within five of Profile 393 (100% mother tongue excluding
institutional residents). For Montréal city those three totals were
1,723,230, 1,723,225 and 1,741,260 respectively. The subject of row 1078
is different. Use only its denominator for this check.

This supports testing the Québec sample as a private-household source. It
does not authorize a production pack. For the three earlier Québec CSDs
2457030, 2467055 and 2471075 the four categories sum to 8,470, 2,380 and
1,865 versus broad person targets of 8,480, 2,390 and 1,890. Resolve
disclosure and rounding rules before changing any targets. Keep the
120 incomplete areas excluded and the ordinary Profile validation-only.

The [canpumf catalogue](https://github.com/mountainMath/canpumf/tree/main/inst/extdata)
identified the [Statistics Canada hierarchical archive](https://www150.statcan.gc.ca/n1/pub/98m0001x/2023001/cen21_hier_98M0001X_rec21_hier.zip).
Its SHA-256 was `b6f464b7e77ca27a58cf57080662f7bee3cdf1b9434da341ef5913abd2887042`.
Use the corrected v2 CSV. The original release had a
[STIR_GRP calculation error](https://www150.statcan.gc.ca/n1/pub/98m0001x/).
The CSV and English SPSS file separately matched the inventory SHA-256 values.
We scanned all 361,915 records, verified 122 header fields and compared the
three SPSS category dictionaries with the recorded codes and labels. No raw
microdata or individual records are included in this review.

### Québec disclosure review and four-group pilot — 2026-12-14

**Decision — research only.** The three Québec CSDs support a four-group
fit after explicit reconciliation. The original published groups do not
sum to the broad person targets. Neither adjustment below identifies the
unrounded population. Keep the source vectors intact and require separate
evidence for any production reconciliation policy.

#### What the source establishes

The [2021 Census Data Quality Guidelines, Table 2](https://publications.gc.ca/collections/collection_2023/statcan/982600062021001-eng.pdf#page=11)
identify a fourth digit of 9 as long-form confidentiality suppression. A
fifth digit of 9 concerns long-form income. In the CO-2613 geography labels
the fourth digit was 9 for exactly the 120 incomplete CSDs, eight of which
also carried the incomplete-enumeration flag. Exclude those areas. Another
79 CSDs had a fifth digit of 9 with complete language cells. Do not exclude
them on the income flag alone. All three pilot codes carried 00000.

Statistics Canada describes [random rounding of Census counts](https://publications.gc.ca/collections/collection_2024/statcan/98-307-x2021001-eng.pdf#page=11).
The [City of Winnipeg's notes on another 2021 custom tabulation](https://legacy.winnipeg.ca/Census/2021/City%20of%20Winnipeg/City%20of%20Winnipeg.pdf#page=3)
describe rounding small counts below ten to zero or ten. CO-2613's own
notes do not confirm the exact small-cell algorithm. The pattern is consistent
with that treatment. Across 1,162 complete CSDs, all 9,296 observations for
rows 227–229 and 550–554 were multiples of five. There were 5,648 zeros,
no fives and a minimum positive value of ten. In 48 CSDs row 549 was positive
with all five children zero. Retain zeros as published observations, never
as proof of impossibility. Do not assign the missing subtotal to particular
languages or replace nulls with zeros.

#### Feasibility and reconciliation

Use the same 86,053 households and 160,214 people as the Québec CSD
marital-status pilot. Retain only its 14 broad margins. Each person contributes
once using the two reported-language flags. Vectors below are in English
without French, French without English, both, neither order.

| CSD | Published four groups | Multiple subtotal minus leaves | Row 224 | Broad people | Proportional additions | Even additions |
| --- | --- | ---: | ---: | ---: | --- | --- |
| Otterburn Park 2457030 | 415 / 7,670 / 115 / 270 | 15 | 8,480 | 8,480 | 1 / 9 / 0 / 0 | 3 / 3 / 2 / 2 |
| Léry 2467055 | 320 / 1,905 / 30 / 125 | 10 | 2,390 | 2,390 | 1 / 8 / 0 / 1 | 3 / 3 / 2 / 2 |
| Terrasse-Vaudreuil 2471075 | 525 / 1,045 / 70 / 225 | 20 | 1,885 | 1,890 | 7 / 14 / 1 / 3 | 7 / 6 / 6 / 6 |

The CLI rejected the original joint controls before fitting. A nonnegative
household-weight feasibility check, excluding candidates touching broad zero
cells, found minimum sums of absolute errors of 10, 10 and 25. Those equal
the respective denominator gaps. All broad-only and adjusted systems had
zero minimum error. The gaps alone explain the failure on this pool.

For the proportional scenario, allocate the broad total by largest remainder
using the four observed counts. For sensitivity, split the gap evenly using
largest remainder with ties in the listed order. All four groups were
positive. The even split tests sensitivity to allocation, without attempting
to infer any small source cell. Neither scenario changes a broad control.

#### Whole-household results

All nine area fits converged fractionally (largest reported error below
0.003), passed linked validation and produced the requested household counts
of 3,335, 985 and 810. Group error is the sum of absolute count differences
across four cells. Broad error is the largest absolute count difference
across the original 14 margins after swaps.

| CSD | Fit | People | Realized four groups | Group error vs published | Group error vs adjusted | Broad error |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| Otterburn Park | Broad | 8,480 | 536 / 7,351 / 133 / 460 | 648 | — | 4 |
| Otterburn Park | Proportional | 8,478 | 415 / 7,678 / 115 / 270 | 8 | 2 | 5 |
| Otterburn Park | Even | 8,480 | 418 / 7,673 / 117 / 272 | 10 | 0 | 7 |
| Léry | Broad | 2,389 | 125 / 2,082 / 26 / 156 | 407 | — | 4 |
| Léry | Proportional | 2,390 | 321 / 1,913 / 30 / 126 | 10 | 0 | 9 |
| Léry | Even | 2,390 | 323 / 1,908 / 32 / 127 | 10 | 0 | 9 |
| Terrasse-Vaudreuil | Broad | 1,887 | 158 / 1,446 / 22 / 261 | 852 | — | 5 |
| Terrasse-Vaudreuil | Proportional | 1,892 | 532 / 1,060 / 71 / 229 | 27 | 2 | 9 |
| Terrasse-Vaudreuil | Even | 1,889 | 531 / 1,051 / 76 / 231 | 24 | 1 | 6 |

The proportional run produced 12,760 people because errors of −2 and +2
cancelled. The even run produced 12,759. Its group error of 44 versus 45
against published counts reflects that one-person difference. Neither result
selects a preferred adjustment. The largest broad errors were all in household
size. Review additional areas and product-specific small-count guidance
before setting a default.

Local evidence is in `runs/mt-review/qc-pilot/`. The CLI used the 2021 CSD
namespace, hybrid solver, tolerance 0.01, 1,000 iterations maximum, two
workers, full pool, saved weights and swap integerization. The audit compared
integer weights to household copies, reconstructed fractional margins to
within 0.00001 of reported maxima, and recounted the four groups from both
flags. The three scenarios have separate control files and output directories.

### Expanded 2021 Québec CSD comparison

Screen all 1,282 Québec CSDs against the same broad pack and CO-2613.
Count each exclusion at its first failed check. These are conservative
pilot criteria. Equality of rounded totals alone cannot establish that
two population definitions match.

| First exclusion | CSDs |
| --- | ---: |
| Incomplete CO-2613 extract | 120 |
| Profile age total (8) differs from private-household population (56) | 786 |
| Broad person total (1522) differs from Profile 56 or CO-2613 row 224 by more than five | 192 |
| Missing or flagged Profile input | 32 |
| Broad margin empty or absolute discrepancy from its root exceeds four times the number of categories plus four | 4 |
| Fewer than two positive language groups | 34 |

For all 114 remaining CSDs, test exact fractional feasibility on the
original candidate pool, first with broad controls, then with each
adjustment. Exclude households touching a zero target for this test.
For the secondary cohort, preserve published group zeros and split the
even adjustment among positive groups only. Subtract the magnitude of a
negative gap by the same allocation rule. Never fill a missing source cell.

| Published groups | Screened | Broad infeasible | Additional joint failures | Paired fits |
| --- | ---: | ---: | ---: | ---: |
| All four positive | 51 | 15 | 1 | 35 |
| Two or three positive | 63 | 47 | 0 | 16 |

In Clarendon (2484015), the minimum sum of absolute cell errors rose
from zero with broad controls to 22 proportional and 20 even. This
establishes infeasibility on this pool under the zero policy. It does
not distinguish inadequate candidate support from a source conflict.

The 51 paired cases include the original three and span 520 to 9,495
target people. Sixteen have fewer than 1,500. Seven have a mix score
of at least 0.50, including Low, Très-Saint-Sacrement, Vaudreuil-sur-le-Lac
and Hudson. The score is one minus the sum of squared published shares
across the four flag groups. It cannot measure the diversity of individual
non-official languages. These descriptive subsets overlap. The feasibility
screen especially limits generalization to places with published zeros.

#### Paired results after whole-household swaps

Repeat the original settings with six workers. All 153 fractional fits
converged below 0.01. Each scenario passed linked validation and matched
all 53,380 requested households by CSD. The person target was 122,990.
The audit reproduced the original three cases, checked integer copies and
language flags, and reconstructed fractional maxima within 0.00001.

Errors below sum absolute cell differences after swaps, except for the
largest broad cell. Broad sums count discrepancies across 14 margins,
so they can count the same person or household more than once.

| Scenario | People | Four groups vs published | Four groups vs adjusted | Broad sum | Largest broad cell | Sum of absolute CSD population errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Broad only | 123,021 | 25,409 | — | 1,367 | 12 | 61 |
| Proportional | 123,016 | 466 | 86 | 1,480 | 19 | 62 |
| Even | 123,012 | 438 | 64 | 1,374 | 11 | 50 |

Both methods improved on broad alone in every CSD. For the 16 smaller
places the published group errors were 4,045, 136 and 128 respectively.
For the seven more mixed places they were 12,172, 94 and 80. In that
subset the broad sums were 171, 193 and 201, so the even split had a
slightly higher broad cost than proportional.

Twelve CSDs needed no adjustment and gave identical results under both
methods. Of the other 39, 36 needed additions and three needed reductions.
Even had lower published group error in 19, proportional in six and 14
tied. Against each method's own adjusted targets, even won 19, proportional
nine and 11 tied.

Both methods moved the published targets by 420 in total absolute counts.
For any realized population, the absolute difference between its size and
the sum of published groups is a lower bound on group error. Summed by
CSD, those bounds were 452 proportional and 438 even. Thus 14 of the
28 counts separating the methods reflect different realized population
totals. Neither score identifies the true distribution of rounded cells.

Even performed better on aggregate fit here, but can change small groups
substantially. In Saint-Théodore-d'Acton (2448045) the published English
without French count of 10 became a target of 18 and a realized count of
19 under even allocation. Proportional targeted 10 and realized 11. Keep
both methods experimental pending product-specific guidance. The follow-up
below keeps all zero constraints.

Local evidence in `runs/mt-review/expanded/` includes `screening.csv`,
`results.csv`, the CLI invocations in `fit.sh` and the independent audit.

### Clarendon follow-up (2484015)

The original candidate pool lacked joint support. With all 14 broad
margins fixed, linear programming over nonnegative household weights
bounded English without French at **at most 1,136** and French without
English at **at least 172**. Both reconciliations require more of the
former and less of the latter. These bounds hold even before integerization.

The size counts of 185, 250, 75, 60 and 45 imply 1,375 people if the last
group all have five members. The target of 1,395 requires another 20.
Of the 66,555 original households compatible with the zero cells, only
four had six members, none had seven and all four six-person households
had zero English-without-French members. With this pool an exact fit
requires 20 copies drawn from those four. The language bounds reflect all
broad constraints together.

Keep the original households and all targets. Generate three more batches
of 150,000 households with the same Canada 2021 all-fields model, PR 24,
seeds 20211201 through 20211203 and the original eligibility checks.

- **Intact** adds complete households of size four or more. The first
  batch alone reduced minimum absolute errors from 22 and 20 to 5.60
  and 5.17. All three batches together added 27,204 candidates and
  restored exact fractional feasibility for both methods.
- **Enriched** also adds 12,555 intact smaller households whose members
  all report English without French. This targeted sensitivity changes the
  candidate mix and may affect uncontrolled attributes.
- **Donor** uses only the first batch as a supplement, including the
  previous experimental resampling of eligible people with replacement
  within province, size and tenure for rejected compositions. Keep size
  four and larger. This can change within-household associations.

The published vector was 1,165 / 150 / 45 / 30. Its five-person gap
remains. Proportional targets were 1,169 / 151 / 45 / 30 and even targets
were 1,167 / 151 / 46 / 31. The control files were identical across pools
for each method. Use the same hybrid solver and whole-household swaps
with one worker for this single CSD.

| Pool | Fit | People | Group error vs published | Group error vs adjusted | Largest broad error | Distinct candidates used | Most copies of one |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Intact | Broad | 1,394 | 2,200 | — | 7 | 608 | 5 |
| Intact | Proportional | 1,394 | 6 | 7 | 3 | 185 | 53 |
| Intact | Even | 1,395 | 5 | 2 | 2 | 204 | 53 |
| Enriched | Broad | 1,398 | 2,152 | — | 3 | 606 | 5 |
| Enriched | Proportional | 1,397 | 7 | 4 | 3 | 396 | 38 |
| Enriched | Even | 1,395 | 5 | 4 | 3 | 404 | 37 |
| Donor | Broad | 1,395 | 2,203 | — | 4 | 614 | 2 |
| Donor | Proportional | 1,395 | 5 | 2 | 3 | 178 | 40 |
| Donor | Even | 1,396 | 6 | 1 | 2 | 186 | 39 |

All nine fits converged fractionally, passed linked validation and produced
615 households each. Integer copies and realized maxima matched the audit.
Reconstructed fractional maxima also passed 0.01. The largest discrepancy
from the report was 0.0000101, just above the earlier audit threshold of
0.00001 and within the calculated CSV rounding bound. Export rounds weights
within 1e-9 of an integer and otherwise uses 12 significant digits.

The intact reruns demonstrate compatibility without donor reconstruction.
Keep this follow-up separate from the fixed-pool comparison. Even the
enriched even fit used one candidate for 37 of 615 households. Review
weight concentration and uncontrolled attributes before adopting targeted
enrichment. No production fallback or default adjustment was introduced.
Local evidence is in `runs/mt-review/expanded/clarendon/results.csv`.

### Clarendon candidate diversity

Repeat both enriched CLI runs with the same hybrid solver and swaps.
Households, persons and weights were byte-identical to the earlier runs.
Peak fractional weights were already 37.55 proportional and 37.49 even.
Integerization changed those peaks to 38 and 37. More swaps aimed only
at reducing residuals leave the underlying concentration unaddressed.

#### Limits and trade-offs

Keep all 54 target cells fixed, including zeros. For the 99,106 eligible
columns of the contribution matrix A, maximize t subject to A x = t b
with each weight between zero and one, where b contains the adjusted
targets. Dividing by t gives the smallest possible peak fractional weight.
The bounds were 5.335 proportional and 5.236 even. Exact integer solutions
with six copies confirm six is the minimum possible peak for both on this
pool.

Test limits of 6, 7, 8, 10, 12 and 16. At six, even the continuous
relaxation permits at most 381 and 385.5 distinct candidates respectively
when each candidate earns credit up to its first copy. These are below
the swap baselines. At seven, prioritizing distinct candidates gave 406
and 408, but the number of different contributions to the controls fell to
285 and 287. Different candidate IDs can represent the same contributions.

For a compromise, use a separate SciPy mixed-integer solve on the 4,000
largest fractional weights per method. Allow a first copy of each and
further copies only above a fractional weight of 0.15. Minimize the sum
of squared copy counts plus ten per additional copy, with a reward of
six per distinct contribution vector. These are experimental choices.
This replaces the integer allocation after the CLI comparison. It leaves
the fitted fractional weights unchanged.

At eight copies, this objective alone moved some age-15+ labour-force
shares by up to 8.18 percentage points. Test additional limits of one
percentage point per category relative to each original swap run for
marital status, education, labour-force status and work activity among
people aged 15 and over. Derive these categories from the original fields
for all candidates, including supplementary rows with blank derived fields.
These limits check stability against the synthetic baseline and do not
establish accuracy against independent Census data.

#### Results with adult share limits

Effective count is 615 squared divided by the sum of squared integer
copy counts. This measures concentration, without assuming independent
observations. Distinct IDs also had distinct full household and member
profiles after removing identifiers and ignoring member order.

| Method | Allocation | Peak | Top ten copies combined | Distinct IDs | Distinct control vectors | Effective count |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Proportional | Original swaps | 38 | 133 | 396 | 331 | 108.5 |
| Proportional | Limit 8 | 8 | 80 | 416 | 376 | 219.5 |
| Proportional | Limit 10 | 10 | 92 | 434 | 400 | 214.3 |
| Proportional | Limit 12 | 12 | 94 | 444 | 406 | 214.3 |
| Even | Original swaps | 37 | 131 | 404 | 347 | 112.5 |
| Even | Limit 8 | 8 | 79 | 417 | 375 | 220.0 |
| Even | Limit 10 | 10 | 90 | 434 | 396 | 217.2 |
| Even | Limit 12 | 12 | 95 | 444 | 408 | 213.1 |

All six bounded outputs passed linked validation. Recounting the output
files confirmed 615 households, 1,395 people and zero residuals across
all 14 broad margins and the adjusted language margin. The swap pass
left the exact allocations unchanged. Group error against published counts
remained five, the unavoidable denominator gap at 1,395 people.

Prefer eight for this pilot because it yielded the highest effective count
among the three limits tested with adult share constraints. Only 330 and
332 of the original 615 household copies were retained, respectively.
Other attributes and associations can change. Test across more pools and
CSDs before considering a general option. No runtime defaults changed.

Local scripts, validation reports and results are under
`runs/mt-review/expanded/clarendon/enriched/diversity/`. The selected
outputs are `prop8guard` and `even8guard`.

### Bounded integerization across the 51 paired Québec CSDs

Return to the original 86,053 candidates and the saved proportional and
even fractional fits. Exclude Clarendon from this comparison. Check the
saved weights against every target and the original swap copies against
the linked files. Hold the adult share changes to one percentage point
per category relative to each corresponding swap run. Use the same
diversity objective as the eight-copy Clarendon comparison.

#### Where a fixed limit fails

Only three CSDs passed both methods with the original 4,000-candidate
shortlist and its repeat restrictions. For each remaining case, include
the swap selections, all six-person households with positive weight and
up to 100 highest-weight candidates supporting each positive cell.
Allow up to the greater of twice the fractional weight rounded up plus
one and the swap count plus one, subject to the area limit. Keep unselected
candidates weighing at most 0.15 at one copy. Allow six-person candidates
up to the area limit regardless of weight.

Start with eight and raise the limit if required by the continuous
relaxation on this wider shortlist, rounding its minimum peak up. Check
each increase independently against the entire eligible pool without the
adult stability constraints. For any vector of cell prices, the target
value divided by the sum of positive household values gives a lower bound
on peak copies when the denominator is positive. This follows by pricing
the exact control equations and bounding each positive term by the peak
times its household value. The saved price vectors certify every increase.

- **24 CSDs** achieved exact fits at or below eight under both methods.
- **27 CSDs** required limits from 9 to 36. In 21, the required number
  of six-person households alone exceeded eight copies of every eligible
  six-person candidate combined. The pool has only four such candidates
  before zero exclusions and no larger households.
- The increased limits equalled the ceiling of the independently verified
  lower bounds. Only CSD 2470005 required different limits by method,
  12 proportional and 11 even. Eight was a trial ceiling in the other
  group, with no attempt to minimize every smaller peak.

#### Fit and repetition after integerization

All 102 allocations passed independent recounts of the 54 cells.
Both linked outputs passed validation with 53,380 households and
122,990 people each. Three extended trials reached the 18-second limit
and succeeded on retry with a 90-second budget. The largest final solver
gap for the diversity objective was 1.03% or less. Control equality was
required in every solution.

| Measure | Proportional swaps | Proportional bounded | Even swaps | Even bounded |
| --- | ---: | ---: | ---: | ---: |
| Broad absolute error | 1,480 | 0 | 1,374 | 0 |
| Group error vs adjusted | 86 | 0 | 64 | 0 |
| Group error vs published | 466 | 420 | 438 | 420 |
| Copies beyond first use within each CSD | 3,007 | 1,974 | 3,030 | 1,969 |
| Median peak copies | 15 | 10 | 14 | 10 |
| Largest peak copies | 86 | 36 | 86 | 36 |
| Median distinct candidate IDs | 892 | 935 | 892 | 935 |
| Median distinct contribution vectors | 782 | 935 | 782 | 935 |
| Median effective count | 588.85 | 702.82 | 610.17 | 702.82 |

Peak use fell in 38, tied in ten and rose in three CSDs per method.
Hudson fell from 86 to 28 for both methods. Sainte-Marie-Madeleine
required 36. Effective counts increased in 49 CSDs per method. They
fell in Gore and Saint-Étienne-de-Beauharnois for proportional and in
Nantes for even. Distinct control vectors increased in every run.

The 420 published-count error is the sum of the absolute denominator
gaps. Some swap populations differed from their person targets and came
closer to the published groups in individual CSDs. Neither adjustment
establishes the true small-cell distribution. The bounded allocations
retained 25,508 proportional and 25,586 even household copies from the
original swaps. Four adult distributions stayed within the specified
limits, but other attributes and relationships can change.

Keep this as an experimental alternative. A fixed eight-copy default
would prevent exact fits in over half the paired cohort. Assess runtime,
candidate expansion and how to report unavoidable repetition before
exposing an option. Local evidence and per-CSD comparisons are under
`runs/mt-review/expanded/bounded/`.

### Runtime and larger-household support

Benchmark the integer steps for the same 102 cases with six processes and
one solver thread per job. Use the wider shortlist directly, a 60-second
solver budget per job and the same adult share limits. Keep the saved
swap selections as the stability reference.

| Step | Wall seconds | Median seconds per fit |
| --- | ---: | ---: |
| Midpoint and whole-household swaps | 3.68 | 0.17 |
| Additional shortlist, limit search and bounded solve | 90.67 | 3.45 |

This is one local timing with prepared matrices. It excludes candidate
generation, fractional calibration, output writing and independent checks.
The longest bounded job took 49.65 seconds. The swap replay used exported
fractional weights and the pilot matrix. It reproduced 62 of 102 integer
vectors exactly. Total absolute errors summed to 2,996 in the timing replay
versus 3,004 originally. Use the saved CLI outputs for quality comparisons.

#### Adding 28 intact candidates

For the 27 CSDs requiring more than eight copies, take all 27 eligible
six-person households and the one eligible seven-person household from
the three previously generated Clarendon batches. This required screening
450,000 synthetic households. Keep all eligible members together and check
the zero controls separately in each area. No donor reconstruction is used.

First introduce these candidates only during integer selection, preserving
the original swap reference shares. Over the 54 paired trials, the median
peak fell from 15 to three and the median effective count rose from 624.39
to 963.48. All 54 met the adjusted targets with at most eight copies.

Then repeat both full CLI calibrations with the 86,081-candidate pool.
Use each new swap result as its corresponding adult share reference and
repeat bounded selection. The two CLI runs with linked validation took
35.72 seconds combined. The additional bounded searches took 38.96 seconds.
These are separate timings from the 102-case benchmark.

| Measure across 27 CSDs | Proportional swaps | Proportional bounded | Even swaps | Even bounded |
| --- | ---: | ---: | ---: | ---: |
| People | 76,759 | 76,745 | 76,750 | 76,745 |
| Broad absolute error | 740 | 0 | 825 | 0 |
| Group error vs adjusted | 42 | 0 | 35 | 0 |
| Group error vs published | 273 | 245 | 252 | 245 |
| Additional copies within CSDs | 2,059 | 1,010 | 2,070 | 1,007 |
| Largest peak within a CSD | 76 | 8 | 75 | 8 |
| Median peak within a CSD | 8 | 3 | 9 | 3 |
| Median effective count | 831.85 | 963.48 | 831.85 | 963.48 |

All four outputs passed linked validation with 32,280 households each.
Independent CSV recounts confirmed that every bounded area matched all
54 adjusted cells. All four adult distributions stayed within one
percentage point of the corresponding fresh swap result. Effective count
and distinct candidates rose in every comparison. Peak copies fell in 53
of 54 fits. In Saint-Théodore-d'Acton the proportional peak rose from
seven to eight.

**The limit applies within one area.** A supplemental candidate appeared
105 times across the proportional output and 104 times across the even
output. The same pool serves all areas. Within-area diversity alone cannot
establish diversity across a region or preservation of uncontrolled
associations.

Keep bounded selection experimental. The cost, need for large-household
support and cross-area reuse warrant a separate evaluation before general
release. The CLI now reports observed within-area reuse when present in
the standard calibration summary. It does not infer necessity from a high
observed peak. Keep a proven lower bound, a shortlist failure and a
solver timeout distinct in any future bounded workflow.

Local timing scripts and paired results are in
`runs/mt-review/expanded/bounded/bench/`. The independent refits and
their CSV recounts are in its `fresh/` directory.

### Large-household attrition and cross-area selection

Trace the original 100,000 Québec household draws from the Canada 2021
model (PR 24, seed 20211117). The pilot discarded an entire candidate if
one member lacked required fields. The broad column below also requires
usable gender for the age-by-gender margin. The final screen requires the
pilot's age and conditional crosswalks. It reproduces all 86,053 original
candidate IDs.

| Members | Generated | Usable dwelling | All members pass broad screen | Retained |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 11,502 | 11,471 | 7,295 | 5,730 |
| 5 | 4,087 | 4,069 | 935 | 455 |
| 6 | 1,311 | 1,274 | 24 | 4 |
| 7 | 597 | 573 | 0 | 0 |

The verified hierarchical PUMF labels age 88 and gender, citizenship,
generation and visible minority code 8 as unavailable. Among 1,274
eligible six-person dwellings, 1,182 had at least one age 88. Among
573 seven-person dwellings, 567 did. These flags overlap with other
unavailable fields.

In the unweighted Québec source sample, age availability was shared by
all members of each household. About 63% of six-person households had
all ages available. The prepared CART person model conditions on province,
household size and tenure, drawing a full person record independently
for each member. Consequently, missing information spreads across
households. Only 35% of generated members in eligible six-person dwellings
passed the full person screen. At a constant independent pass rate of
0.35 the chance of retaining all six would be about 0.18%. Actual rates
also vary by tenure. Removing the extra conditional screens alone still
leaves very few candidates.

#### Experimental redraws

Retain the 86,081-candidate pool including the earlier 28 supplements.
Revisit rejected size-five-or-larger households from the original draw
with usable housing fields. Keep their dwelling and every eligible member.
Redraw a **whole synthetic person** for each failed position from the same
CART model under the original conditions. Use up to 64 attempts per
position. No retry exhausted the limit. Exclude 269 proposed households
with nobody aged 15 or over. This pilot screen is a modelling choice.
It does not establish household relationships or the presence of a legal
adult.

This added 3,489 five-person, 1,189 six-person and 510 seven-person
households, giving 91,269 candidates. The two fresh swap runs converged
fractionally in all 51 CSDs. Keep the preceding adult distribution
references fixed for the exact comparisons, including the supplemented
reference in the 27 difficult areas. Across all 51 areas, the size and
person totals require 1,307 members beyond assigning five people to
each 5+ household. The previous 31 six-person and one seven-person
candidates could supply at most 264 such members under a regional limit
of eight copies each. Coordinating their allocation alone was insufficient.

#### Regional selection

Count each use of a candidate in another CSD once as an additional area
use, separately from repeated copies within that CSD. Treat proportional
and even fits as separate populations. Compare independent selection
with a shared budget of eight copies per source ID across all 51 areas.
Process areas in descending order of peak fractional weight. In batches
of three, divide remaining copies between concurrent solves, rotate the
remainder and favour unused candidates. Retry unsuccessful areas against
the remaining regional budget. This is an order-dependent experiment.
A failed batch does not prove regional infeasibility.

The comparison baseline combines the 27 supplemented fits with the other
24 original bounded fits. With the expanded pool, independent selection
retains the eight-copy local limit. The regional experiment applies that
limit across all 51 CSDs combined. The regional trial initially failed
for Hudson under both methods when the batch divided available copies.
Both retries succeeded with the remaining shared budget.

| Allocation | Peak copies proportional / even | Distinct IDs proportional / even | Additional area uses proportional / even |
| --- | ---: | ---: | ---: |
| Earlier local fits | 126 / 127 | 26,804 / 26,944 | 25,328 / 25,191 |
| Expanded pool, swaps | 115 / 119 | 30,969 / 31,028 | 20,854 / 20,811 |
| Expanded pool, local limits | 15 / 15 | 28,941 / 28,995 | 23,796 / 23,756 |
| Expanded pool, regional limits | 8 / 8 | 39,451 / 39,399 | 13,046 / 13,111 |

The original 27-CSD subset reproduced the earlier peaks of 105 and 104.
Both fell to eight under the regional limit. The benefits extend beyond
large households. With the expanded pool and ordinary swaps, the peak
for size six or seven fell to 22, but the most frequently reused candidate
overall was a four-person household.

#### Composition sensitivity

Redrawing incomplete members can change household composition. In the
unweighted Québec source subset passing the person checks, about 1% of
five-person households had only one member aged 15 or older. The share
was 14.4% among the corresponding redraw candidates. The earlier 51-area
bounded populations also included 174 and 175 households with nobody
aged 15 or older. Exact age margins cannot detect these patterns.

A separate trial processed Hudson first, excluded candidates with nobody
aged 15 or older and added a soft penalty of eight per copy of a household
of five or more with only one person aged 15 or older. It also lowered
their shortlist ranking. The penalty tests sensitivity to a composition
preference. It is not a Census control or a reason to exclude all
single-parent households. Because the processing order also changed,
this trial cannot isolate the penalty's effect.

The screened trial used 39,663 and 39,620 distinct candidate IDs,
respectively. Peak reuse was eight for both IDs and full household
profiles after excluding identifiers. Additional area uses fell to
13,035 and 13,073. No household had only children under 15. Among 3,357
households of five or more, those with just one member aged 15 or older
fell from 373 to 207 proportional and 385 to 210 even compared with the
regional trial. This still exceeds the corresponding proportion in the
complete source subset. That provincial subset is a diagnostic comparison,
not a local population estimate.

Independent CSV recounts and linked validation passed for all three
expanded bounded variants under both methods. Each produced 53,380
households and 122,990 people, exactly matching all 54 adjusted cells
in each area. The four age-15+ distributions stayed within one percentage
point of the previously chosen swap references. Published group error
remained 420. The screened allocations retained only 6,857 and 6,882
of the original copies in the same area. Uncontrolled associations can
change substantially.

Keep these experiments outside the default generator. Review household
composition and within-household missingness during model development.
Test sensitivity to seeds and geography order before proposing a regional
constraint. Local evidence is under `runs/mt-review/expanded/cross/`,
including `attrition.csv`, `results.csv`, `composition.csv` and `areas.csv`.

### Composition and missing values in the 51-CSD pilot

The 2021 person CART draws a joint categorical record for one person at a
time, conditional on province, household size and tenure. It preserves the
association between fields in a draw. It has no memory of earlier members'
ages, marital statuses or unavailable fields. In the Québec source, ages
were available for everyone in a household or for nobody. Independent
draws can split that pattern. Screening the entire household then loses
more large households, while retrying individuals can distort composition.

Source categories survive training and sampling, including explicit empty
strings. For example, the 2021 hierarchical file uses 88 for unavailable
age group and 8 for unavailable gender. Age group 8 means 40–44. A global
missing-code replacement would corrupt valid records. Training now rejects
short or overlong CSV records with the line number and corrective advice.
No published tree was retrained and no unavailable value was imputed.

Use age-known households for the child-count comparison. Among six-person
households, 44.0% had four members under 15, rising to 68.2% if everyone
also had to pass the pilot's other eligibility screens. The reference is
an unweighted provincial sample. It cannot establish the correct mix for
any municipality.

#### Experiments

Keep the same 91,269 candidate household IDs and the same targets. Split
the age-known source by exact household size, reserving a quarter for
comparison (seed 20211221). The reserved counts for sizes one through
seven were 3,294, 3,236, 1,173, 1,002, 320, 77 and 28. This split tests
the composition template only. The underlying CART already saw the source.

- **Screened** is the previous regional eight-copy trial.
- **Redraw** replaces the members of the 5,188 retry households and 222
  other households with nobody aged 15+. Draw the number under 15 from
  the training distribution for that size, then fill the slots with
  eligible whole person draws from the same province, size and tenure.
  The helper in `scripts/household_composition.py` fails if the stream
  runs out. The 28,928 replacement records use seeds starting at 20211222
  by stratum. Keep the previous selection objective.
- **Composition** also charges four units per absolute count discrepancy
  against the training proportions within each realized size from two to
  seven. This leaves the split of the five-plus control free.
- **Penalty** additionally discourages two-person households where only
  one member reports married or common-law status (nine units), and
  households with children under 15 and nobody aged 20+ (ten units).
  Both preferences also affect the shortlist.
- **Regroup** starts with the redraw pool. Within each tenure, regroup
  discordant two-person households, leaving roughly 0.65% of all pairs
  with one report, based on the age- and status-known source. Group like
  reports within broad age bands with carryover, place children with
  someone aged 20+ and shuffle remaining unpartnered records (seed
  20211229). Only household links changed for 20,732 pairs. All candidate
  person attributes and the province, size and tenure links were checked.
  Refit from scratch with the composition and child-age preferences,
  dropping the single-report penalty. These checks describe reported
  statuses and ages. They cannot identify partners or parents.

For each pool, start with hybrid calibration, tolerance 0.01, maximum
1,000 iterations and whole-household swaps. The bounded experiments keep
the previous regional cap, processing order and fixed swap references for
the four age-15+ distributions. Compare the two reconciliations separately.

#### Results

Each row combines 51 CSDs. Cross-area reuse counts additional distinct
areas per candidate ID. Within-area reuse counts additional copies after
the first in each CSD. The three columns sum to 53,380. The last two
columns measure total variation in the distribution of the number under
15 against the reserved age-known sample, calculated within exact size
and weighted by realized household counts. Lower is closer.

| Method | Trial | Distinct IDs | Cross-area reuse | Within-area reuse | All sizes (%) | Five-plus (%) |
|---|---|---:|---:|---:|---:|---:|
| Proportional | Screened | 39,663 | 13,035 | 682 | 7.88 | 30.19 |
| Proportional | Composition | 39,695 | 13,005 | 680 | 4.06 | 7.75 |
| Proportional | Penalty | 39,129 | 13,498 | 753 | 4.43 | 6.84 |
| Proportional | Redraw | 39,805 | 12,942 | 633 | 5.96 | 8.35 |
| Proportional | Regroup | 40,672 | 12,047 | 661 | 4.09 | 6.33 |
| Even | Screened | 39,620 | 13,073 | 687 | 7.97 | 30.33 |
| Even | Composition | 39,764 | 12,943 | 673 | 4.04 | 7.24 |
| Even | Penalty | 38,485 | 14,194 | 701 | 4.50 | 6.13 |
| Even | Redraw | 39,848 | 12,898 | 634 | 5.98 | 7.83 |
| Even | Regroup | 40,491 | 12,227 | 662 | 4.08 | 6.24 |

Both new pools converged fractionally in all 51 areas for each adjustment.
For proportional and even respectively, swaps alone on the redraw pool
left broad absolute errors of 1,514 and 1,553, adjusted language errors
of 102 and 77 and peak copies of 132 and 136. After regrouping, swaps
alone left 1,568 and 1,626 broad, 110 and 90 adjusted, and peaks of
135 and 134. Regrouping alone therefore did not improve integer fit.

Every bounded row passed linked validation and independent CSV recounts.
Each matched all 54 adjusted cells per CSD, with 53,380 households and
122,990 people. Absolute error against the published language groups
remained 420 from denominator reconciliation. Maximum movement in each
monitored age-15+ share stayed within one percentage point. Both ID and
full-profile peaks were eight. The solver targeted a 4% relative objective
gap. Two composition, twelve penalty and four regroup fits returned
feasible solutions at the time limit. Missing solutions were retried with
the remaining copy budget, including three regroup retries with a
60-second limit. Exact controls hold even when the secondary objective
may improve further. Timing and retry order can affect the selected IDs.

Of 3,357 households of five or more, those with only one member aged 15+
fell from 207 and 210 screened to 30 each after redraw, then 16 and 15
after regrouping. The single-report penalty alone still left 10.85% and
10.84% of pairs with one report and increased reuse. Among pairs with two
reports, about 46% still mixed married and common-law status.

Regrouping produced 0.67% and 0.65% single reports and no mixed reports,
consistent with the construction rule. The age- and status-known sample
had 84 single reports among 12,941 pairs and no mixed reports. This is
not independent evidence of relationship quality. Both members reported
a partnership in 81.00% and 80.98% of regrouped pairs versus 75.58% in
the sample. Households with children and nobody aged 20+ fell from 278
and 286 to 88 and 94, still high against four of 7,274 source households
with children. Only 33.43% and 33.08% of four-person households had two
children under 15 versus 55.4% in the age-known source.

Keep regrouping experimental. It gave the best candidate diversity here.
Check age and status jointly, particularly in four-person households,
and repeat across seeds and CSD orders before considering a default.
Neither these preferences nor the provincial comparisons establish local
relationships. Local evidence is under `runs/mt-review/expanded/`. See
`composition/README.md`, `composition/comparison.csv`,
`composition/patterns.csv` and the area results in `composition/` and
`regroup/`.

### Drawing joint compositions before generating members

The next 2021 Québec pilot keeps the same 91,269 candidate dwellings,
including 35,305 unchanged one-person households. For the other 55,964,
draw the composition first. Compare against the previous regrouping trial
using the same 51 CSDs, targets, adult-share references, geographic order
and eight-copy budget per candidate per reconciliation. All member draws
in multi-person households are new, so the comparison includes resampling
variation. This remains an offline experiment.

#### Learning and sampling

Use the previous split of age-known households (seed 20211221). Within
province, exact household size and tenure, count unordered combinations
of the following member descriptions.

- Under 15, with no status requirement.
- Age 15–19, 20–44, 45–64 or 65+, each subdivided into married,
  common-law and other known marital status.

Require every slot to be known and at least one member aged 15+. Of
27,391 training households, 24 lacked an eligible status. Of the 17,485
remaining multi-person households, one had unavailable tenure. The
candidate dwellings use codes 1 and 2 only. Of 17,484 matching source
households, seven had a slot with no eligible positive-weight outcome
in the corresponding person CART leaf. Omit those templates before
sampling and renormalize. This affected one five-person owner household
and two six-person and four seven-person households in tenure group 2
(rented or provided dwellings). The latter four were among only 27
training households in that stratum.

Draw one supported template by empirical frequency, then sample complete
eligible CART outcomes with replacement, conditional on each slot using
the original relative leaf weights. Shuffle members within households
(seed 20211230 for the sequence). No source IDs, income or other personal
fields enter the template. A shared status does not establish a couple.
The helper in `scripts/household_composition.py` reproduces the training
templates. No new CART model, published control or CLI default is required.

#### Comparison design

Compare unordered joint member descriptions with the reserved sample
within each exact size. Report total variation as a percentage, weighted
by the realized number of multi-person households of each size. Also
collapse descriptions to three counts per household (children under 15,
married and common-law) to check sensitivity to sparse age combinations.
Both measures exclude singles. The earlier child-count measure includes
singles. The joint reference has 3,236, 1,171, 1,000, 318, 77 and 28
households for sizes two through seven. Distances for the last two sizes
are especially sensitive to sampling noise. This unweighted provincial
reference tests the composition step only. It cannot establish local
accuracy or serve as an independent test of the underlying person CART.

#### Results with the regional eight-copy limit

| Reconciliation | Pool | Joint distance (%) | Three-count distance (%) | Four-person households with two under 15 (%) | Distinct IDs | Extra area uses | Within-area copies |
|---|---|---:|---:|---:|---:|---:|---:|
| Proportional | Regroup | 43.76 | 34.51 | 33.43 | 40,672 | 12,047 | 661 |
| Proportional | Joint | 14.97 | 8.43 | 54.29 | 40,372 | 12,452 | 556 |
| Even | Regroup | 43.80 | 34.72 | 33.08 | 40,491 | 12,227 | 662 |
| Even | Joint | 14.96 | 8.60 | 54.66 | 39,678 | 13,157 | 545 |

Both distances decreased in all 51 CSDs under both reconciliations.
The reserved sample had 54.5% of four-person households with two under
15\. The overall child-count distance fell from 4.09% and 4.08% to 1.34%
and 1.33% (proportional and even). For households of five or more it
rose from 6.33% and 6.24% to 6.83% and 7.11%. Households with children
but nobody aged 20+ fell from 88 and 94 to two and one. Pairs with two
partnership reports still accounted for 81.38% and 81.54%, compared
with 76.08% in the reserved sample.

The CLI hybrid fit converged fractionally in all 102 cases. Swaps alone
reduced peak copies from 135 and 134 to 47 and 48. Broad absolute error
fell from 1,568 and 1,626 to 1,546 and 1,623. Adjusted language error
fell from 110 and 90 to 90 and 87. The subsequent bounded search matched
all 54 adjusted cells per CSD. Independent CSV recounts and linked checks
passed, with 53,380 households, 122,990 people and published language
error of 420 per method. The monitored age-15+ shares remained within
one percentage point of the original references. Both ID and full-profile
peaks were eight. Eight feasible solutions hit the 25-second limit
before meeting the 4% objective gap. Three proportional fits needed
a second pass using the remaining copy allowance. These solutions
establish feasibility. Further reuse reductions may be possible.

Within-household repetition needs attention. Count additional people
aged 15+ identical on all 22 person attributes from age group through
total income, ignoring IDs. Counts rose from 134 and 139 to 429 and
412 among 102,794 people aged 15+ per reconciliation. Repeated draws
from a small conditional pool can give distinct people identical
profiles. The new method also uses more candidates across multiple
areas, despite fewer repeats within each area.

Keep joint generation experimental. Next compare sampling distinct
adult profiles when supported, measuring any changes to marginal fit,
large-household composition and regional reuse across seeds. Local
evidence in `runs/mt-review/expanded/joint/` includes `README.md`,
`comparison.csv`, `diagnostics.csv`, `areas.csv` and `regional.csv`.

### Distinct profiles within a household

Repeat the joint experiment with the same candidate IDs and composition
draws. Here, “adult” follows the pilot's age-15+ convention. Identify a
profile by all 22 raw person attributes from age group through total income,
excluding IDs, household conditions and derived fields. Within one household,
keep each initial draw unless that profile has already been used. In that
case sample a complete unused outcome from the same eligible CART leaf,
age band and partnership category, renormalizing the positive weights.
Keep the original draw if no alternative remains. A separate random stream
(seed 20211231) preserves subsequent template and person draws. This is an
offline sensitivity test in `scripts/household_composition.py`.

All 91,269 candidate dwelling records, 188,532 member slots and every
under-15 record were unchanged. Redrawing 394 records in 359 households
reduced additional identical 15+ profiles from 487 to 104. A replacement
can use a profile that would have been drawn later, so changes need not
equal the net reduction. A second pass enumerated positive-weight eligible
outcomes and verified that every household used as many distinct profiles
as its slots allowed.

All 104 remaining copies occurred in 85 owner households. The following
counts refer to slots, so a household may appear in more than one row.

| Household size | Slot | Required | Available profiles | Additional copies |
|---|---|---:|---:|---:|
| 6 | Married, 65+ | 2 | 1 | 34 |
| 7 | Common-law, 45–64 | 2 | 1 | 31 |
| 7 | Other known status, 20–44 | 3 or 4 | 2 | 39 |

Holding the earlier bounded household allocations fixed would have reduced
the 429 and 412 additional adult copies to 112 and 109, respectively.
It would also have broken exact fit in 35 proportional and 42 even CSDs.
Broad absolute errors would be 256 and 264, and adjusted language errors
64 and 60. The comparisons below therefore refit both reconciliations.

#### Results after refitting

All 102 fractional fits converged. With swaps alone, additional adult
profiles fell from 500 to 141 proportional and from 547 to 152 even.
Peak candidate reuse went from 47 to 49 and from 48 to 48. Broad absolute
error rose from 1,546 to 1,692 and from 1,623 to 1,643. Adjusted language
error rose from 90 to 110 and from 87 to 103.

The table compares the previous joint pool with the distinct draw under
the same eight-copy regional constraint. Distances are percentages using
the preceding holdout definitions. Additional area uses count each CSD
after a candidate's first. Within-area copies count selections after its
first use in that CSD.

| Method | Pool | Adult copies | Affected households | Joint distance | Five-plus child-count distance | Distinct IDs | Extra area uses | Within-area copies |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Proportional | Joint | 429 | 316 | 14.966 | 6.83 | 40,372 | 12,452 | 556 |
| Proportional | Distinct | 106 | 68 | 14.986 | 7.60 | 39,764 | 13,048 | 568 |
| Even | Joint | 412 | 302 | 14.964 | 7.11 | 39,678 | 13,157 | 545 |
| Even | Distinct | 109 | 72 | 15.045 | 7.00 | 40,168 | 12,655 | 557 |

All bounded outputs passed linked validation and independent recounts
of the 54 adjusted cells per CSD. Each reconciliation produced 53,380
households and 122,990 people, including 102,794 aged 15+. Published
language absolute error remained 420. The four monitored age-15+ shares
stayed within one percentage point of their fixed references. Both ID and
full-profile peaks remained eight. Eight feasible solutions hit the
25-second limit before reaching the 4% objective gap. Both cases for
Très-Saint-Sacrement and the even case for Lorraine succeeded on retry
with the remaining budget. The secondary objective may improve further.

Adult copies decreased in 43 CSDs, increased in two and were unchanged in
six for proportional. The corresponding even counts were 44, one and six.
Four-person households with two under 15 accounted for 54.83% and 54.66%
against 54.5% in the reserved sample. Joint composition changed little,
but the proportional five-plus result and cross-area reuse deteriorated.
The comparison covers one seed and order. Keep this experimental and
investigate broader support for the three sparse slots before changing
defaults. A matching profile can represent different people.

Local evidence is under `runs/mt-review/expanded/distinct/`, including
`README.md`, `comparison.csv`, `support.csv`, `fixed.csv`, `regional.csv`
and `reuse.csv`.

### Using adjacent sizes when exact-size CART support runs out

The three sparse Québec owner categories have few **eligible** outcomes
in the source itself. The counts below compare the 2021 hierarchical
microdata with positive-weight outcomes at the corresponding CART leaves.
The eligibility screens are the same as in the distinct-profile trial.

| Household size | Member category | Source records | Education unavailable | Eligible source profiles | Eligible leaf profiles |
|---|---|---:|---:|---:|---:|
| 6 | Married, 65+ | 17 | 14 | 1 | 1 |
| 7 | Common-law, 45–64 | 14 | 10 | 1 | 1 |
| 7 | Other known status, 20–44 | 61 | 55 | 2 | 2 |

Education code 88 was the most frequent reason for exclusion. Other
screens include immigration status, generation, citizenship, gender and
visible minority status. Failures overlap. Growing deeper trees would
not supply the absent profiles. In a diagnostic count, omitting only the
education check would leave 11, 7 and 47 eligible records respectively.
Keep that check for this comparison to preserve the education categories
and the same age-15+ denominator.

#### Targeted experiment

Start from the previous distinct-profile pool. Preserve every unique
profile in each household. Only for additional identical adult records,
consider a positive-weight eligible CART outcome from a household one
member larger or smaller, within the five-to-seven range. Match province,
tenure, exact age group and exact marital status. Give supported adjacent
sizes equal probability and renormalize the original CART weights among
unused profiles within the selected size. Retain a repeat if no alternative
exists. The offline helper `borrow_adjacent_profiles` uses a separate
random stream (seed 20220101 in this trial).

The six-person group gained five alternatives aged 65–74, three from
size five and two from size seven. The seven-person groups gained eight
common-law profiles aged 45–49 and six never-married profiles aged 20–24
from size six. These are narrower age and status matches than the template
requires. Only the 22 raw person attributes can transfer. Recompute the
derived controls, retaining the destination household size, identifiers
and links. No missing value was imputed and the model was not retrained.

The trial replaced 104 repeats in 85 households, using all 19 additional
profiles. The candidate pool retained its original age and status
composition. Keeping the previous household allocations would have broken
exact fit in 17 CSDs per method, with broad absolute error 98 in each and
adjusted language error four proportional and zero even. Both methods
were therefore calibrated again from the revised pool.

#### Refit and household reuse

Fractional calibration converged in all 102 cases. Swaps alone removed
all within-household adult repeats but retained peaks of 49 and 48
household copies. Broad absolute error changed from 1,692 to 1,753
proportional and 1,643 to 1,562 even. Adjusted language error rose from
110 to 117 and 103 to 108 respectively.

The bounded comparison uses the preceding distinct trial as baseline.
Distances are percentages against the reserved provincial sample, with
lower values closer. The five-plus measure compares child counts by size.

| Method | Pool | Adult copies within households | Joint distance | Five-plus distance | Distinct IDs | Extra area uses | Within-area copies |
|---|---|---:|---:|---:|---:|---:|---:|
| Proportional | Exact size | 106 | 14.986 | 7.60 | 39,764 | 13,048 | 568 |
| Proportional | Adjacent fallback | 0 | 14.909 | 7.31 | 39,853 | 12,955 | 572 |
| Even | Exact size | 109 | 15.045 | 7.00 | 40,168 | 12,655 | 557 |
| Even | Adjacent fallback | 0 | 14.761 | 7.31 | 39,647 | 13,174 | 559 |

Linked validation and CSV recounts passed for all 54 adjusted cells per
CSD, with 53,380 households and 122,990 people under each method.
Published language absolute error remained 420. The four age-15+ shares
stayed within one percentage point of the fixed references. Peak reuse
of both candidate IDs and complete household profiles remained eight.
Six feasible selections reached the 25-second limit before attaining
the 4% objective gap. Proportional Vaudreuil-sur-le-Lac succeeded on
retry. Secondary objectives can still improve.

The 68 and 72 previously affected households fell to zero across all
51 municipalities. Among selected copies of the changed candidate positions,
distinct profiles rose from four to 15 proportional and three to 16 even.
Peak occurrences in those positions fell from 38 to 20 and 21. Across
all 102,794 members aged 15+ the peak changed from 373 to 379 proportional
and 369 to 368 even. This approach addresses within-household duplication.
It does not guarantee greater regional diversity.

Joint distance decreased in 26 CSDs proportional and 25 even. The share
of four-person households with two under 15 was 54.65% and 54.94%.
Keep this fallback experimental. Borrowing assumes some profiles transfer
between sizes and can shift uncontrolled attributes. Review independent
seeds, ordering and those associations before wider use. The evidence
covers one Québec cohort and cannot establish local composition accuracy.

Local evidence under `runs/mt-review/expanded/backoff/` includes
`README.md`, `reasons.log`, `coverage.log`, `fixed.csv`, `comparison.csv`,
`concentration.csv`, `regional.csv` and `reuse.csv`.

### Sensitivity of adjacent-size borrowing to seed and CSD order

#### Design

Use the same 2021 Québec dwellings, joint templates, source split, person
CART and exact-size draws throughout. Change **only** the fallback stream
(20220101, 20220102 and 20220103). Process the 51 municipalities in the
previous order, ranked by decreasing peak reference weight, and in its
exact reverse. Use proportional and even reconciliation separately.
For each method and order compare each fallback draw with the same
exact-size-only baseline. Reuse the validated original-order baseline
and first seed. This is a paired sensitivity check, with 12 comparisons
sharing four baselines. It is not a sample of 12 independent populations.

Order affects how the integer solver spends the regional eight-copy
budget. The fractional fit and swaps depend only on the pool and method.
Reuse them across orders. Keep the prior references, the one percentage point
limits on the four monitored adult distributions, and the batch
policy (one CSD, then groups of three). Reversing also changes which
areas share a batch. Keep the retry rule for unsuccessful selections.

For characteristics outside the exact controls, compare three quantities.

1. Compare the same 85 affected candidate households before and after
   replacing 104 additional identical adult profiles.
1. Hold the baseline's selected household counts fixed and substitute
   the revised members. This isolates the direct effect and is only a
   diagnostic. These frozen selections need not meet the controls.
1. Refit and compare actual selected households with the matched baseline.
   The difference from step two includes reselection and changes in
   which observations enter a metric's denominator.

Use age 15+ throughout for member-based household indicators. A degree
means at least one member has a bachelor's degree or above. Employment
counts reference-week workers including those absent from work. Mixed
birthplace means more than one published place-of-birth category. Mixed
French reporting means some, but not all, report French among their
most frequent home languages. Neither measure identifies relationships.
Sum 2020 personal total income only for households where every member
aged 15+ has an observed value, excluding sentinel codes. This is a
diagnostic sum of synthetic records. It is not an official household
income series. Calculate mortgage and subsidy rates for owners and
renters/provided dwellings with known status, respectively. Exclude
sentinel codes from dwelling values and condominium fees. Report monetary amounts in
Canadian dollars and differences in shares in percentage points.

#### Direct changes in the same 85 candidate households

All three draws preserved the dwelling fields, household links, exact age
groups, marital statuses, children and every person outside the repeated
positions. They used 19, 18 and 19 distinct replacement profiles.

| Characteristic | Exact size | Seed 20220101 | Seed 20220102 | Seed 20220103 |
|---|---:|---:|---:|---:|
| Household with a degree (%) | 14.12 | 30.59 | 36.47 | 25.88 |
| Mean income sum (64 complete households) | $226,494 | $231,276 | $229,151 | $228,807 |
| At least two employed members (%) | 88.24 | 89.41 | 88.24 | 88.24 |

Ten to 19 households acquired a degree holder. None lost one. The
income changes run in opposite directions across slots. Among 34 replaced
married people aged 65–74, mean income rose from $15,000 to
$37,676–$44,912. Among 31 replaced common-law records aged 45–49 it
fell from $100,000 to $61,161–$73,065. The 39 records aged 20–24
changed from $28,949 to $28,744–$32,974. These figures describe the
repeated and replacement records, not estimates for those age groups.

Holding baseline allocations fixed reverses the direction of the
household income effect. Three of the four baselines selected no copies
of the changed 65–74 positions. Original-order proportional selected two,
only one in a household with complete income. Each baseline included
21–25 copies of the changed 45–49 positions among income-complete
households. A direct average over the candidate pool misses this
selection effect.

#### Matched results after selection

All 12 fallback populations removed every within-household repeat of a
22-field adult profile. The four exact-size baselines had 106–116 extra
copies each. All eight pool-by-method fractional runs converged in all
51 CSDs. Across both orders the 16 populations each contained 53,380
households and 122,990 people. All 816 area selections met the 54
adjusted cells, the monitored adult-share limits and the regional cap of
eight for both IDs and full profiles. Published language absolute error
remained 420 per population. Published language absolute error remained 420 per population.

| Fallback result | Original order, six runs | Reverse order, six runs |
|---|---:|---:|
| Distinct candidate IDs | 39,603–40,091 | 39,843–40,245 |
| Copies within the same CSD | 559–574 | 823–874 |
| Extra CSD uses versus matched baseline | −93 to +560 | −368 to +11 |
| Joint distance change (percentage points) | −0.283 to −0.029 | −0.177 to +0.067 |

Cross-area reuse increased in six comparisons and decreased in six.
Original order consistently produced fewer within-area copies. In every
reversed run Hudson failed its initial share of the batch budget, then
succeeded using the remaining regional allowance. Across the 816
selections, 20 needed a second attempt and 33 accepted feasible solutions
at the time limit. The secondary reuse objective can still improve.
The reserved-sample joint distance fell in ten comparisons. Five-plus
child-count distance changes ranged from −0.48 to +0.65 points.

#### Uncontrolled characteristics

The ranges below are paired changes after refitting. Each comparison
subtracts the no-borrowing result with the same order and reconciliation.
Percentage changes in shares are expressed in percentage points.

| Characteristic | All households | Six- and seven-person owners | Selected copies of affected candidates |
|---|---:|---:|---:|
| Household with a degree | −0.20 to +0.24 | +1.22 to +3.84 | +16.18 to +29.49 |
| Mean income sum | −$363 to +$328 | −$3,895 to +$3,831 | −$20,870 to −$1,764 |
| At least two employed | −0.14 to +0.12 | −0.71 to +1.10 | −1.56 to 0 |
| Mean monthly shelter cost | −$1.61 to +$1.79 | −$16.91 to +$15.76 | −$18.35 to +$153.60 |
| Mortgage among owners | −0.20 to +0.24 | −1.07 to +0.72 | 0 to +6.71 |

The affected group is small. Each fallback population selected 64–82
copies from these 85 candidates, with 57–68 complete income observations.
Holding the original selection fixed, their degree share rose by
10.96–27.78 points and mean income fell by $4,593–$14,206.
The rise in degree share persisted among all six- and seven-person owners
in every comparison, even with the selection fixed (+0.85 to +2.18
points). This measures a systematic change relative to the original
synthetic pool. Neither pool establishes the true local distribution.

Housing fields never changed directly. Reselection alone moved mean owner
dwelling value by −$1,818 to +$1,329 overall. All monitored cohort-wide
rates, including home-language, birthplace, gender and immigration
indicators, moved by less than 0.25 points. Local effects could be larger.
Across the 612 matched CSD comparisons, the 95th percentiles of absolute
changes were 2.61 points for degree share, $6,058 for mean income and
$53 for monthly shelter cost. Repeated comparisons of the same CSD
are not independent observations.

Keep the fallback confined to offline experiments. Prefer the original
order for now. Before considering promotion, compare degree and income
distributions with independent evidence for large owner households.
Test whether matching or reweighting donors on these characteristics
can reduce drift while maintaining diversity. Vary the whole generation
stream separately. This trial varies the borrowing seed alone.

Local aggregate evidence is under `runs/mt-review/expanded/sensitivity/`.
See `comparison.html`, `validated-summary.csv`, `paired.csv`,
`characteristics.csv`, `local-deltas.csv` and the replay notes in `README.md`.

### Conditioning adjacent-size borrowing on education and income

#### Design and comparison

For the next 2021 Québec experiment, independently regenerate dwellings
and people with root seeds 4101, 4102 and 4103. Each seed spawns separate
streams for dwelling generation, joint templates and people, exact-size
duplicate handling, and adjacent borrowing. Keep the same 91,269 candidate
counts by exact size and tenure, using fresh conditional-frequency dwelling
draws within these strata. Generate new members for singles as well as
larger households. Use the earlier training split, member CART leaves,
eligibility checks and original CSD order. These trials measure population
generation variability conditional on that design. They do not vary the
trained models, source split or mix of sizes and tenures.

Within each population, start both borrowing methods from identical
records after exact-size support is exhausted. Replay the same random
stream in each arm. Compare the existing adjacent fallback with an
experimental switch in `scripts/household_composition.py`. Both require
the same age group, marital status, province and tenure and an unused,
complete eligible profile. Both give equal probability to each supported
adjacent size. Within that size the experimental draw multiplies each
remaining CART weight by the exponential of the negative sum of:

- One for differing known education codes, plus two more when only one
  of the pair has a bachelor's degree or above.
- Absolute difference in personal total income divided by $15,000,
  capped at ten. A single missing income incurs two instead and two
  missing incomes add no penalty.

These are trial preferences selected before the reruns. They are not
Census constraints or estimates of the correct association. Missing
education does not count as a known education mismatch. The actual pilot
requires eligible education codes and the replaced positions have
observed incomes. No field is spliced or imputed. Keep the comparison
with the older profile descriptive since a repeated synthetic record
is not a ground-truth observation.

#### Before calibration

| Seed | Affected households | Replacements | Education match (%) | Mean absolute income difference | Distinct donors |
|---|---:|---:|---:|---:|---:|
| 4101 | 76 | 99 | 18.2 → 39.4 | $22,606 → $6,758 | 19 → 14 |
| 4102 | 59 | 75 | 24.0 → 38.7 | $15,867 → $9,187 | 16 → 14 |
| 4103 | 58 | 71 | 23.9 → 46.5 | $18,592 → $7,014 | 17 → 12 |

Arrows compare standard and conditioned borrowing. Education match means
the same detailed education code as the replaced member. Among the same
affected candidates, borrowing increased the share of households with at
least one degree by 6.9–19.7 percentage points under the standard draw
and 1.7–3.9 points with conditioning.

Inspecting donor probabilities explains a trade-off. For common-law
members aged 45–49 in seven-person owner households, one of eight eligible
donors receives 86.8% probability on the first conditioned draw, up from
12.5%. With gender unconditioned, the probability of drawing the Woman+
category in this slot rises from 25.0% to 90.1%. This is a property of
the weights, independent of seed. At the other extreme no eligible donor
for the married senior slot has the original education code. Weighting
cannot recover absent support.

#### Paired results across 51 CSDs

All 12 fractional fits converged in every CSD. Recounting linked records
for both integerization strategies covered 1,224 CSD outputs. All 612
bounded selections met all 54 adjusted cells per area, including the 11
that needed a retry. Each bounded population has 53,380 households and
122,990 people. The absolute gap of 420 against the original published
language cells reflects reconciliation. The peak was eight copies in both
arms. In 28 solves the 25-second limit left the secondary objective
unresolved. Treat reuse as an observed result, without assuming optimality.

The table compares standard → conditioned borrowing after bounded
selection. Joint composition is total variation distance from the
unweighted provincial holdout for multi-person households, using age and
partnership composition. Smaller values indicate closer agreement.

| Generation seed | Reconciliation | Distinct household IDs | Joint composition distance (%) |
|---|---|---:|---:|
| 4101 | Proportional | 39,532 → 39,503 | 14.50 → 14.53 |
| 4101 | Even | 40,103 → 39,983 | 14.60 → 14.52 |
| 4102 | Proportional | 39,950 → 39,891 | 14.26 → 14.37 |
| 4102 | Even | 40,046 → 40,434 | 14.38 → 14.43 |
| 4103 | Proportional | 39,760 → 39,731 | 14.66 → 14.84 |
| 4103 | Even | 40,721 → 40,262 | 14.84 → 14.54 |

Giving each pair equal weight, joint distance averaged 14.54% in both
arms. Child-count distance in households of five or more fell from
7.86% to 7.65%. Additional uses across areas rose from 12,791 to 12,844
and extra copies within areas fell from 571 to 569. Neither strategy
repeated an adult profile within a household across the 22 fields checked.

With swaps alone, mean distinct IDs rose from 31,139 to 31,160 and joint
distance moved from 14.97% to 14.99%. Peak copies ranged from 67 to 80.
Summed absolute residuals ranged from 909 to 1,034 for broad controls
and 57 to 76 for adjusted language cells. Conditioning did little to
resolve the limitations of swaps alone.

#### Effects on characteristics outside the controls

Among selected bounded replacements, detailed education agreement rose
from 35.36% to 60.85% and mean absolute personal income difference fell
from $20,628 to $8,405. Both improved in every pair. Holding the standard
selection fixed and substituting conditioned profiles gave 60.51% and
$8,330. Among affected households, the increase in the share with a
degree holder relative to their pre-borrowing records fell from 16.56
to 3.42 percentage points. Mean absolute change in summed personal
income fell from $28,375 to $11,505 for complete affected households.

Across all households the paired change in degree share stayed within
0.10 percentage points and mean income within $141. Among six- and
seven-person owner households, degree share changed by −1.52 to +0.26
points. Small aggregate changes can conceal substantial shifts among
the replacements. Their Woman+ share rose in all six comparisons,
averaging 44.44% → 66.19%. Average distinct donor profiles fell from
14.33 to 11.17 and average maximum donor occurrences rose from 15.00
to 25.67.

Keep conditioning experimental. Closer agreement with a synthetic
record alone cannot establish greater realism. Test weaker weights or
a cap on donor probabilities and recheck gender mix and donor diversity
before considering adoption.

### Tempering and capping adjacent-size draws

Reuse the three independent generation seeds 4101–4103 and the original
municipality order. Check the pre-borrowing household and member files
byte for byte against the previous experiment. Compare five rules on the
same repeated positions and random streams, holding the adjacent-size
choice and all eligibility conditions fixed.

| Rule | Fraction of education and income penalties | Maximum conditional probability requested |
|---|---:|---:|
| Standard | 0% | Unrestricted |
| Full | 100% | Unrestricted |
| Weak | 35% | Unrestricted |
| Capped | 100% | 25% |
| Both | 35% | 25% |

The offline helper scales the penalty before exponentiation. For the
capped rules it pools duplicate outcomes by raw person profile within
the chosen size, then redistributes excess probability proportionally
among the remaining profiles until none exceeds the ceiling. Recompute
after each draw without replacement within the household. A probability
ceiling does not bound the number of times the same donor can appear
across households or after integerization.

Replaying the five rules reproduced all replacement profiles across
245 positions in 193 candidate households per rule. In 76 positions the
chosen size offered only two or three profiles, all in the senior age
group. Draw uniformly in those cases, giving each donor 50% or one third
probability. The remaining 169 positions had at least five profiles.
For the previously concentrated common-law age 45–49 slot, the maximum
probability fell from 86.8% with full penalties to 37.9% with weaker
penalties and 25% with either capped rule. Across all positions, mean
effective support within the chosen size (inverse sum of squared draw
probabilities) was 5.22 standard, 2.72 full, 4.14 weak, 4.06 capped and
4.66 with both changes. These are draw probabilities before fitting.

#### Results after recalibration

The three new rules each ran with three generation seeds, proportional
and even reconciliation, and all 51 CSDs. All 918 fractional fits
converged. All 918 bounded selections matched the 54 adjusted cells
in their municipality, including 18 successful retries. Each bounded
population contained 53,380 households and 122,990 people, with a peak
of eight copies and an absolute language gap of 420 against the original
published cells. Thirty feasible selections reached the 25-second limit
on the secondary objective. Small reuse differences may reflect solver
timing. Rechecking linked records for both selection methods and all five
rules covered 3,060 area outputs, including the previously fitted
standard and full comparisons. No adult profiles repeated within households.

The tables give equal weight to the six bounded populations per rule.
Composition distances use the previous holdout. Large refers to child
counts in households of five or more. Extra uses count each additional
municipality per household ID separately from additional copies in the
same municipality.

| Rule | Joint distance (%) | Large distance (%) | Distinct IDs | Across areas | Within areas |
|---|---:|---:|---:|---:|---:|
| Standard | 14.54 | 7.86 | 40,019 | 12,791 | 571 |
| Full | 14.54 | 7.65 | 39,967 | 12,844 | 569 |
| Weak | 14.61 | 7.63 | 40,105 | 12,702 | 573 |
| Capped | 14.58 | 7.60 | 40,077 | 12,730 | 573 |
| Both | 14.66 | 7.68 | 40,010 | 12,801 | 569 |

For weak versus standard borrowing, mean distinct IDs rose from 39,747
to 40,133 with proportional reconciliation and fell from 40,290 to
40,077 with even reconciliation. There is no consistent reuse gain.
With swaps alone, weak, capped and combined rules respectively averaged
944, 952 and 944 absolute broad residuals and 59.5, 61.7 and 61.7 adjusted
language residuals. Mean joint distances were 15.01%, 14.99% and 14.96%.
Mean distinct household counts were 31,133, 31,136 and 31,169.

The following statistics cover selected replacement positions only.
Effective donors use inverse concentration of observed donor shares.
Peak measures the largest number of appearances by any one donor in each
population. The last column measures the shift in the share of affected
households with a degree holder relative to their own pre-borrowing records.

| Rule | Distinct donors | Effective donors | Peak | Woman+ (%) | Education match (%) | Mean absolute income gap | Degree shift (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Standard | 14.33 | 9.79 | 15.00 | 44.44 | 35.36 | $20,628 | +16.56 |
| Full | 11.17 | 6.11 | 25.67 | 66.19 | 60.85 | $8,405 | +3.42 |
| Weak | 13.33 | 8.96 | 16.83 | 56.17 | 42.91 | $13,698 | +18.31 |
| Capped | 13.50 | 8.34 | 18.00 | 56.30 | 35.54 | $11,270 | +27.43 |
| Both | 14.67 | 9.47 | 16.67 | 51.46 | 37.76 | $14,789 | +24.51 |

Weak penalties improved education agreement and income proximity over
standard borrowing in every pair. They also increased the Woman+ share
and slightly worsened joint distance in every pair. Both weaker variants
improved effective diversity and reduced peak donor use relative to full
conditioning in every pair. The cap can redirect probability to donors
across the degree boundary. In the common-law age 45–49 slot the chance
of drawing a degree holder was 7.7% under full conditioning, 28.8% under
weak conditioning, 43.9% under capped full conditioning and 34.8% under
both changes.

Keep these rules experimental. Use weak penalties without a cap as a
comparison for testing separate education and income strengths. Check
degree and gender distributions against independent evidence before
adoption. Three generation draws with two reconciliations each provide
limited evidence about generalization.

### Separating degree, credential and income penalties

The offline adjacent-size helper now accepts independent scales for a
detailed education mismatch, the additional bachelor's degree threshold
penalty and the income gap. An omitted component inherits the common
scale. All scales are between zero and one. Missing-value treatment,
eligibility, within-household exclusion and equal mass across supported
adjacent sizes remain unchanged. No donor probability ceiling applies in
this comparison.

| Rule | Detailed mismatch | Extra for crossing degree boundary | Income multiplier |
|---|---:|---:|---:|
| Standard | 0 | 0 | 0 |
| Full | 1 | 2 | 1 |
| Weak | 0.35 | 0.70 | 0.35 |
| Boundary | 0.35 | 2 | 0.35 |
| Education | 1 | 2 | 0.35 |

These are additive penalties in the negative log weight. With a known
credential on each side, crossing the threshold costs 2.35 under Boundary
and 3 under Education before considering income. The two new rules share
the same income multiplier. Compare Boundary with Weak to isolate the
threshold effect, Education with Boundary for detailed credentials and
Education with Full for income.

Regenerate the three original populations (seeds 4101–4103), verify the
pre-borrowing files byte for byte and replay all five draws on the same
245 positions. Reuse the previous fitted outputs for Standard, Full and
Weak. Refit Boundary and Education using the same CSD order, controls,
selection budgets and holdout. The two reconciliations share the same
generated candidates within each seed.

For the common-law age 45–49 slot, the probability of drawing a degree
holder fell from 28.8% under Weak to 9.9% under Boundary and 6.9% under
Education. The leading donor's probability rose from 37.9% to 48.0% and
63.9% respectively, compared with 86.8% under Full. Across all 245
positions, the mean effective number of available donors within the
chosen size was 4.14 under Weak, 3.82 under Boundary, 3.18 under Education
and 2.72 under Full.

#### Paired outcomes for the separate penalties

All 612 new fractional fits converged. All 612 bounded selections met
every adjusted cell after nine cases needed retries, two of them a
second retry. Each bounded population contained 53,380 households and
122,990 people. Absolute language differences from unreconciled counts
still summed to 420. The maximum household multiplicity was eight.
Thirty-one feasible results reached the 25-second limit on the secondary
objective. Treat small differences in household reuse with caution.
Recounting both selection methods for all five rules verified 3,060 CSD
outputs and found no repeated adult profiles within households.

Means below weight each of the six bounded populations equally. Joint
and large distances use the same holdout and definitions as above.

| Rule | Joint distance (%) | Large distance (%) | Distinct household IDs | Across areas | Within areas |
|---|---:|---:|---:|---:|---:|
| Standard | 14.54 | 7.86 | 40,019 | 12,791 | 571 |
| Full | 14.54 | 7.65 | 39,967 | 12,844 | 569 |
| Weak | 14.61 | 7.63 | 40,105 | 12,702 | 573 |
| Boundary | 14.56 | 7.86 | 39,897 | 12,911 | 572 |
| Education | 14.58 | 7.65 | 39,965 | 12,846 | 570 |

The donor measures apply to selected replacement positions. Degree shift
measures the change in the share of affected households with a degree
holder relative to those same households before borrowing.

| Rule | Distinct donors | Effective donors | Peak uses | Woman+ (%) | Education match (%) | Mean absolute income gap | Degree shift (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Standard | 14.33 | 9.79 | 15.00 | 44.44 | 35.36 | $20,628 | +16.56 |
| Full | 11.17 | 6.11 | 25.67 | 66.19 | 60.85 | $8,405 | +3.42 |
| Weak | 13.33 | 8.96 | 16.83 | 56.17 | 42.91 | $13,698 | +18.31 |
| Boundary | 12.67 | 8.04 | 17.17 | 55.56 | 48.05 | $13,647 | +6.14 |
| Education | 11.33 | 6.87 | 23.00 | 61.83 | 59.65 | $13,110 | +2.80 |

Boundary reduced degree shift and improved detailed credential agreement
relative to Weak in all six pairs. Effective donor diversity fell in all
six. Holding the Standard bounded allocations fixed, the degree-holder
share among replacement adults was 11.73% for Weak, 3.89% for Boundary
and 1.69% for Education. This effect persists without refitting.

| Reconciliation | Rule | Degree shift (pp) | Effective donors | Distinct household IDs |
|---|---|---:|---:|---:|
| Proportional | Weak | +18.46 | 9.13 | 40,133 |
| Proportional | Boundary | +6.37 | 8.22 | 39,702 |
| Proportional | Education | +2.82 | 6.90 | 39,803 |
| Even | Weak | +18.15 | 8.79 | 40,077 |
| Even | Boundary | +5.91 | 7.86 | 40,092 |
| Even | Education | +2.79 | 6.84 | 40,126 |

Swaps alone showed a similar trade-off. Boundary and Education averaged
5.47 and 3.58 percentage points of degree shift, 8.04 and 6.78 effective
donors, 31,157 and 31,172 distinct households and joint distances of
14.99% and 15.00%. Absolute broad residuals averaged 929.8 and 975.5,
with 60.8 adjusted language residuals for each.

Use Boundary as the next experimental reference for balancing credential
drift with donor diversity. Neither new rule consistently reduced
household reuse. Compare education, income and gender composition with
independent observations for large owner households before adopting any
rule. Proximity to the repeated synthetic record alone cannot establish
accuracy.

### Household-level validation of degree protection

**Decision.** Keep Boundary experimental. It improves prediction of a
hidden person's degree category over Weak in this diagnostic. It does
not resolve household composition. Prioritize joint gender and education
composition and sparse donor support before tuning income weights again.

#### Independence and definitions

Use the local version 2 hierarchical file from the
[Statistics Canada 2021 Census PUMF](https://www150.statcan.gc.ca/n1/pub/98m0001x/).
The earlier template holdout shared source records with the CART package.
For this check, assign whole Québec owner households to five folds within
exact size and age availability (seed 20261226). Each household serves
as a test case once. Exclude every member of its fold from templates,
exact-size donors and adjacent donors. Rebuild empirical profile frequencies
by Québec owner status and size, applying the pilot's person eligibility
rules. Use the pilot's joint template, distinct-adult and borrowing helpers.
No packaged CART outcomes or calibrated allocations enter these draws.
This tests the borrowing rules with independent held-out households in
the same file. It is neither an external survey nor a validation of a
retrained production CART or local municipal estimates.

Simulate 100 households per age-known test household within each size
and fold. Reuse the same initial draws across the five rules. The 132,700
simulations per rule reduce Monte Carlo noise. The observational sample
is 1,327 households. The source weights agree across these observations.
Of 1,717 owner households of sizes five to seven, 390 have at least one
unavailable age and are excluded from the reference. This restriction
and disclosure treatment can affect the apparent household mix.

Measure members aged 15 or older. Require complete responses for each
household statistic separately. Use known responses for individual
shares. Degree means HDGREE 7 or 8. Gender uses the file's Woman+ and
Man+ categories. Both categories in one household do not imply a couple.
Income sums 2020 personal total income, retaining losses and excluding
sentinels 88888888 and 99999999. This is a sum of released person values.
A second pass with the CSV reader reproduced the observed household
denominators, degree and gender counts and mean incomes.

#### Observed and simulated household composition

| Size | Known ages | Complete education | Complete income | Complete gender |
|---|---:|---:|---:|---:|
| 5 | 1,001 | 825 | 865 | 997 |
| 6 | 250 | 152 | 199 | 246 |
| 7 | 76 | 25 | 56 | 68 |

Cells show observed → Boundary, pooled across folds within size.

| Size | At least one degree (%) | At least two degrees (%) | Mean summed income | Woman+ among individuals (%) | Both gender categories (%) |
|---|---:|---:|---:|---:|---:|
| 5 | 50.3 → 61.4 | 25.8 → 16.2 | $179,544 → $183,489 | 49.9 → 49.1 | 99.3 → 66.5 |
| 6 | 36.8 → 48.7 | 19.7 → 8.6 | $181,396 → $181,293 | 50.2 → 46.2 | 99.6 → 70.5 |
| 7 | 8.0 → 0.6 | 4.0 → 0.0 | $171,665 → $165,367 | 50.7 → 48.0 | 98.5 → 82.6 |

Degree holders are too dispersed across five- and six-person households
relative to complete responses. Among age-known households, assigning
unknown education either way gives bounds of 41.5–59.0%, 22.4–61.6%
and 2.6–69.7% for at least one degree. These are missing-data bounds,
not sampling intervals. No eligible exact-size degree holder survived
the seven-person owner eligibility screen in either the raw donor data
or the original prepared leaf. Strong protection can preserve that gap.
Only 25 seven-person households have complete education. Avoid drawing
a precise population conclusion from this size.

Even if every household with unknown gender lacked one category, the
observed proportions with both would be at least 98.9%, 98.0% and 88.2%.
All five variants fall below these lower bounds. In five-person households
only 137 of 100,100 simulations needed adjacent borrowing. The discrepancy
extends well beyond that fallback. Examine joint member draws and the
selection effects of unavailable ages before proposing new constraints.

All 390 excluded households have unavailable ages for every member.
As a sensitivity check, use all 1,207, 373 and 137 owner households by
size as denominators. The confirmed minimum shares containing both
gender categories among members aged 15+ fall to 82.0%, 65.7% and
48.9%. The five-person gap persists even under this extreme assumption.
The six- and seven-person conclusions depend on age availability.

Observed median summed incomes were $155,000, $149,000 and $164,000,
versus $157,000, $150,000 and $157,000. Complete-income coverage differed,
especially at size seven (56 of 76 observed versus 7,225 of 7,600
simulated). The earlier 51-CSD bounded Boundary fits instead averaged
$192,159, $194,769 and $190,126 in mean summed income and 67.8%, 69.3%
and 87.0% with both gender categories. These are descriptive comparisons
only. The geography mix differs and the packaged model saw the source.

With reduced training support, Boundary resolved 137 of 137 repeated
positions at size five, 602 of 602 at six and 2,099 of 2,239 at seven.
Keep the 140 unresolved positions in the evaluation. All five rules had
the same unresolved counts. The previous elimination of repeats does
not generalize to every donor pool.

#### Hidden-member check

Hide a member aged 15+ and use another member with the same age group
and marital status and known education and income as the repeated
profile. Exclude retained profiles from the adjacent pools. Integrate
the error over eligible donor probabilities, averaging over possible
copies and hidden positions within each household before averaging
households. This deliberately forces borrowing even when exact-size
support exists. Of 1,235 potential positions, 20 lacked adjacent support.
Income error conditions on usable donor and observed income.

| Size | Households for degree | Degree mismatch Weak → Boundary | Households for income | Mean absolute income error Weak → Boundary |
|---|---:|---:|---:|---:|
| 5 | 454 | 30.1% → 24.9% | 443 | $43,296 → $43,034 |
| 6 | 76 | 24.2% → 21.2% | 71 | $33,258 → $33,181 |
| 7 | 12 | 12.2% → 3.9% | 12 | $34,270 → $33,262 |

Full credential protection yielded slightly lower degree errors (24.2%,
20.8% and 3.3%) with the earlier donor diversity cost. Boundary gender
mismatch stayed near 50% across sizes. In 5,000 paired household bootstrap
resamples, the middle 95% of Boundary minus Weak degree errors spanned
−6.5 to −3.8 percentage points at size five and −4.5 to −1.5 at six.
For income the corresponding ranges included zero. These describe
sensitivity to resampling the available cases with fixed folds and donor
pools. They exclude model training and survey design uncertainty. Twelve
households cannot settle the seven-person trade-off.

Local replay scripts, aggregate tables and the interactive comparison
are in `runs/mt-review/expanded/independent/`. Keep the underlying
microdata local.

### Joint gender and degree patterns in large owner households

#### Missing fields and donor support

The 2021 Québec hierarchical file contains 1,717 owner households of
sizes five through seven. All members have unavailable age in each of
the 390 households excluded from the age-based comparison. In the other
1,327 households, education is either known for every member aged 15+
or unavailable for all of them. No household has partial education
coverage among these members. The unavailable records are concentrated
in households with more members aged 15+.

| Size | Education known / missing (households) | Mean count aged 15+ known / missing | Mean summed income known / missing |
|---|---:|---:|---:|
| 5 | 825 / 176 | 2.69 / 4.24 | $175,696 / $199,637 |
| 6 | 152 / 98 | 2.56 / 4.22 | $163,923 / $212,897 |
| 7 | 25 / 51 | 3.04 / 4.88 | $146,095 / $187,006 |

Income uses only households with usable income for every member aged
15+. The comparison by education availability does not identify a cause
of suppression. As a sensitivity check, group by one or two, three, or
four or more members aged 15+. Reweight the complete education rates
within each size to the group frequencies of all age-known households.
The estimated share with at least one degree changes from 50.3% to 49.2%,
36.8% to 30.5% and 8.0% to 4.2%. This assumes that within a group the
complete records represent the missing ones. It is a sensitivity check
only. No missing person field was filled or published control changed.

Of 325 members aged 15+ in age-known seven-person households, 249 lack
education and only 43 pass all person eligibility checks. All three
known degree holders fail other checks. Two have unavailable citizenship,
generation and immigration information and one has unavailable gender.
The exact-size donor pool therefore cannot generate a degree holder.
Dropping the degree preference would leave that support gap in place.

#### Experimental sampler

The offline `OwnerComposition` helper in `scripts/household_composition.py`
takes owner households of sizes five to seven in Québec. Start after
the original joint age and partnership draw and exact-size repeat repair.
Keep children and each member's age band and partnership category.
The exact age group or detailed status within that category may change.

- Learn anonymous patterns of Woman+ or Man+ and degree attainment
  (bachelor's or above) by sorted age and partnership slots. Randomize
  the correspondence between exchangeable slots. Compare with a
  gender-only variant using the same starting households.
- Require the same number aged 15+ and a size difference of at most
  one. Prefer complete education patterns. If none are available, use
  gender without imposing an unavailable degree category. Rank patterns
  by twice the size difference plus the sum of age-band distances and
  partnership-category mismatches. Sample tied observations uniformly.
- Keep each unused profile already matching its target. Otherwise draw
  a whole eligible profile for that slot. Prefer the same or adjacent
  sizes as a group, then matching gender, degree category, exact size,
  detailed status and exact age group, in that order. Use the original
  relative donor weights among ties. Allow borrowing between five and
  seven only when no unused nearer profile remains. Record any unmet
  preferences or missing support. No household identifiers or attributes
  transfer with the person.

#### Repeat household holdout

Repeat the five original whole-household folds with the same initial
members and 100 draws per age-known test household. All templates and
empirical donor pools exclude the entire test fold. The first joint run
left 315 repeated adult positions at size seven. In the revised run,
164 simulated households used patterns without education targets and
27 donor draws required the two-size fallback. No adult profiles repeated
in the 132,700 simulations per rule. Of the seven-person joint draws,
4,123 member replacements came from size six. The joint run missed
191 gender and 39 degree preferences at size seven. These are counts
of positions, not households.

Values in the next table are percentages among complete households for
that measure. The three columns of results show both gender categories,
at least one degree and at least two degrees among members aged 15+.

| Size | Rule | Both gender categories | One or more degrees | Two or more degrees |
|---|---|---:|---:|---:|
| 5 | Observed | 99.30 | 50.30 | 25.82 |
| 5 | Boundary | 66.55 | 61.44 | 16.24 |
| 5 | Gender only | 99.27 | 61.83 | 16.03 |
| 5 | Joint | 99.28 | 49.32 | 25.26 |
| 6 | Observed | 99.59 | 36.84 | 19.74 |
| 6 | Boundary | 70.47 | 48.70 | 8.58 |
| 6 | Gender only | 99.57 | 49.18 | 9.33 |
| 6 | Joint | 99.57 | 32.95 | 17.80 |
| 7 | Observed | 98.53 | 8.00 | 4.00 |
| 7 | Boundary | 82.62 | 0.55 | 0.00 |
| 7 | Gender only | 98.36 | 2.50 | 0.00 |
| 7 | Joint | 98.36 | 4.22 | 3.63 |

Joint mean summed incomes were $181,568, $181,236 and $176,655 against
$179,544, $181,396 and $171,665. At size seven the share at or above
$200,000 rose from 27.6% under Boundary to 31.5% against 23.2% observed.
Only 56 seven-person households had complete income. Individual degree
shares at sizes five and six fell to 25.7% and 16.0% against observed
known-response shares of 28.5% and 22.1%. Better clustering does not
guarantee better individual margins.

For a separate stress test, hide a member using the prior same-age and
status copy design. Require usable retained slots, gender and education.
Apply each household sampler 32 times per copy, scoring the hidden
position even if its copy remains. The rule can redraw other members.
This differs from the earlier forced single-position replacement test.
Among 454 five-person and 76 six-person households with eligible education
comparisons, the degree-category error increased from 29.1% to 38.7% and
23.6% to 31.8% from gender-only to joint. The joint rule retained the
copied profile less often. There were only 11 comparable seven-person
households. Do not use these results to infer relationships or to
recommend individual imputation. The same folds informed the support
revision, so a fresh sample would be valuable for confirmation.

#### Joint candidate pools for the 51 municipalities

After the holdout check, apply the joint sampler to the three previous
pre-borrowing populations (4101–4103). Use the earlier template training
split and eligible CART leaf weights with a separate joint sampling
stream per seed. Verify member slots, eligibility, identifiers, unchanged
records outside the target group and no repeated adult profiles. The
holdout and all three member files reproduced byte for byte on replay.
The gender-only comparison stops at validation.

Each pool contains 3,062, 926 and 305 owner households at sizes five,
six and seven. At seven, joint sampling raised the mean number of
distinct adult profiles from 54.0 to 77.7 and effective profiles from
25.3 to 27.2 relative to Boundary. The most used profile still appeared
100 times on average. No full-pool draw needed the two-size fallback.
At six and seven, every joint candidate household contained both gender
categories among members aged 15+. There was one observed exception in
each size among complete gender responses. This is a support limitation
even though the overall percentages are close. Do not enforce a
two-category requirement or infer relationships from the published
gender field.

#### Calibration and linked-record verification

All 306 new fractional fits converged. All 306 bounded selections met
all adjusted cells, including three successful retries for CSD 2473025.
Twelve feasible selections reached the 25-second limit on the secondary
objective. Each bounded population contained 53,380 households and
122,990 people. The absolute language gap against unreconciled cells
remained 420. Recounting the two rules and both integerization strategies
verified 1,224 CSD outputs. There were no repeated adult profiles within
households. Swaps alone averaged 998.2 absolute broad and 63.5 adjusted
language residuals under Joint versus 929.8 and 60.8 under Boundary.

Mean bounded results over three generation seeds and two reconciliations
follow. Arrows show Boundary → Joint. The income column uses the sum of
reported personal incomes in complete households.

| Size | Both gender categories (%) | At least one degree (%) | Two or more degrees (%) | Mean income | Effective adult profiles |
|---|---:|---:|---:|---:|---:|
| 5 | 67.83 → 99.55 | 60.03 → 47.40 | 15.25 → 24.58 | $192,159 → $189,626 | 1,002 → 985 |
| 6 | 69.30 → 100 | 49.58 → 29.12 | 7.75 → 14.55 | $194,769 → $190,664 | 137 → 125 |
| 7 | 87.01 → 100 | 1.42 → 2.61 | 0 → 1.78 | $190,126 → $202,531 | 20.1 → 21.8 |

The mean number of distinct household IDs changed from 39,897 to 39,876,
with a peak of eight uses in both cases. Proportional reconciliation gained
101 IDs on average and even reconciliation lost 144. Additional uses across
areas averaged 12,911 → 12,942 and extra copies within areas 572 → 563.
Age and partnership distance changed from 14.56% to 14.52% and child-count
distance for large households from 7.86% to 7.93%. There is no clear gain
in household reuse.

The average seven-person income among joint candidates was $182,256.
After fitting it was $200,847 under proportional and $204,215 under even
reconciliation. The provincial observed mean of $171,665 is a descriptive
comparator for the 51 municipalities. The earlier independent-fold result
of $176,655 does not guarantee the calibrated populations preserve that
distribution. Check candidate selection and the small number of available
high-income profiles before considering another change to donor weights.

**Decision.** Keep joint sampling experimental. Check rare household
patterns, individual education distributions and income selection at size
seven. Retain the previous approach as a comparator. Aggregate results and
replay instructions are in `runs/mt-review/expanded/jointowners/`.

### Revisiting rare patterns, hidden members and seven-person income

#### Locating the income shift

Trace the previous joint run through all three seeds and both reconciliations.
Use seven-person Québec owner households with known personal total income
for every member aged 15+. Fractional estimates weight each candidate by
the sum of its weights over all 51 municipalities. For each seed, first
reweight the original means by exact number of members aged 15+ to match
the selected composition. The remaining change measures selection within
those groups. Average the six paired results equally.

| Previous joint stage | Mean summed income | Complete income (%) | Mean members aged 15+ among complete households |
|---|---:|---:|---:|
| Candidate pool | $182,256 | 94.1 | 4.19 |
| Fractional fit | $199,989 | 98.7 | 4.50 |
| Swaps | $204,207 | 98.3 | 4.49 |
| Bounded | $202,531 | 97.9 | 4.61 |

The bounded increase of $20,275 includes $11,912 from the change in
adult counts and $8,363 from higher incomes within adult-count groups.
The fractional stage already accounts for $17,733 of the total change.
Summing reported values even for incomplete households still gave an
increase of $19,840 after bounded selection. The shift does not establish
a municipal bias. These are changes relative to the input pool, and
the provincial reference has different geography and disclosure coverage.

#### Two sampling changes

The six- and seven-person observed exceptions to the two-gender pattern
each contained only one member aged 15+. Both fell outside the original
training split. No evidence here supports prescribing genders for pairs.
For a size lacking a single-adult training pattern, the offline sampler
now offers an optional fallback. Estimate the pooled frequency of a single
member aged 20+ with all other members under 15 from size-five through
size-seven owner templates. Stochastically round the expected candidate
count, sample positions without replacement and use supported adult slots
with the required number of child slots. Draw every member from the
target size's eligible outcomes. The fallback never reads held-out
patterns or requires that any particular candidate be selected.

The previous household sampler could discard the educational information
in two identical adult records when drawing an unrelated joint pattern.
For repeated full profiles only, the revised option downweights tied
patterns by the exponential of minus twice the fraction of repeated
positions crossing the degree boundary. With multiple equally ranked
donors it also applies the earlier Boundary education and income
preferences. It preserves the original pattern and donor priorities,
distinctness check and whole profiles. This is a soft preference.
No person's education or income is copied field by field.

#### Repeat five-fold validation

The initial members and training folds match the earlier joint experiment.
Exclude all test households from both template learning and empirical donor
pools. Run the revised sampler before the municipal rerun. Reusing the
folds makes this a paired development check. Confirmation on fresh data
remains outstanding.

| Size | Simulated households | Both gender categories (%) | At least one degree (%) | At least two degrees (%) | Mean income |
|---|---:|---:|---:|---:|---:|
| 5 | 100,100 | 99.28 | 49.32 | 25.26 | $181,568 |
| 6 | 25,000 | 99.51 | 33.06 | 17.78 | $180,345 |
| 7 | 7,600 | 98.30 | 4.16 | 3.63 | $175,870 |

No repeated adult profiles remained. The fallback supplied 15 six-person
and four seven-person households. The latter four had no nearer joint
pattern for their single adult, so the locally drawn adult remained.
Only 25 seven-person observed households had complete education. Across
folds the revised share with a degree holder ranged from 0% to 6.3%.
The individual degree share among known responses at size six remained
low at 16.0% compared with 22.1% observed.

Repeat the same hidden-member stress test with 32 draws per eligible copy.
Values show previous joint → revised. Income error requires usable
observed and predicted values, leaving 443, 71 and 11 households by size.

| Size | Households for degree | Degree error (%) | Detailed education error (%) | Gender error (%) | Mean absolute income error |
|---|---:|---:|---:|---:|---:|
| 5 | 454 | 38.73 → 27.29 | 76.41 → 71.12 | 50.12 → 49.90 | $52,121 → $45,172 |
| 6 | 76 | 31.83 → 22.47 | 68.37 → 65.22 | 51.00 → 52.61 | $40,456 → $35,255 |
| 7 | 11 | 0.43 → 0.21 | 84.87 → 84.66 | 43.96 → 45.88 | $39,376 → $38,552 |

Retention of the copied profile rose from 28.1% to 39.0% at five and
29.6% to 39.6% at six. The test uses a peer with matching age group and
status. It cannot establish individual imputation accuracy. In particular,
gender prediction remains unreliable.

As a sensitivity check, restrict the comparison to paired draws in
which both samplers replaced the copied profile. Degree mismatch fell
from 45.0% to 32.0% at five and 36.8% to 26.0% at six. Mean absolute
income error fell from $53,301 to $42,433 and $41,136 to $32,965
respectively. This selected subset helps check the effect of retention.
It cannot establish a causal difference.

#### Selection comparison

Use the same 51 municipalities, adjusted language cells, broad controls,
seeds 4101–4103, proportional and even reconciliations, order and
eight-copy limit. Within each seed and reconciliation, compare two
bounded selections with identical candidates and fractional weights.
Both remove the earlier blanket single-adult penalty for owner households
of sizes six and seven. Keep the penalty for children without anyone aged
20+. The revised selections use three new inputs only in the soft variant.

For seven-person owner candidates, the offline `owner_income_terms`
helper returns three rows. For complete sums, subtract the complete
candidate mean and divide by $100,000. For coverage, subtract the
candidate completion fraction from the complete-income indicator.
Incomplete records contribute zero to the first row but remain in the
second. The third row is a count indicator. Other household groups have
zero coefficients. The count and coverage rows discourage improving the
mean by excluding seven-person owners or choosing missing incomes.

For each area, `owner_income_targets` offsets one third of the prior
regional imbalance in the first two rows, clipped to one unit in either
direction. This matches the usual batch width of three. The third
reference is the area's fractional count. Add absolute deviations with
trial weights 5, 3 and 2 respectively to the existing objective. All
three are preferences. They do not add Census targets. Neither bounded
variant changes fractional fitting or the swaps comparison. Recheck the
input rows on all three candidate pools and the target formula against
both sets of fractional weights. Evaluate selection on linked output,
including income coverage and seven-person counts.

#### Rerun results

All 306 new fractional fits converged. Both bounded variants met every
adjusted cell across 612 selections. All 21 initially timed-out cases
succeeded on retry. Another 21 feasible selections reached the secondary
objective time limit. Treat small differences in reuse as descriptive.
Each bounded population had 53,380 households, 122,990 people and an
absolute language gap of 420 against unreconciled published cells.
Rechecking the previous and revised linked files covered 1,530 area
outputs. There were no repeated adult profiles within households.
Revised CLI swaps alone still had mean absolute residual sums of 987
for broad controls and 67.7 for adjusted language cells.

| Seven-person owners | Mean summed income | Complete (%) | Mean households | Share at least $200,000 among complete (%) |
|---|---:|---:|---:|---:|
| Earlier joint bounded | $202,531 | 97.89 | 261.3 | 45.36 |
| Revised candidates | $182,168 | 94.3 | 305.0 | 31.4 |
| Revised fractional | $197,292 | 98.8 | 261.8 | 40.4 |
| Revised swaps | $195,607 | 98.5 | 267.3 | 39.7 |
| Revised bounded without preferences | $200,088 | 97.64 | 261.5 | 40.19 |
| Revised bounded with preferences | $189,412 | 97.70 | 255.7 | 35.07 |

The soft objectives reduced the mean income gap from the revised pool
from $17,920 to $7,244. The absolute gap decreased in all six paired
cases. Proportional reconciliation averaged $200,099 → $189,171 and
even averaged $200,076 → $189,653. The remaining increase comprised
$8,313 from adult-count composition and −$1,069 within adult-count
groups. Income coverage held steady, but the new selection averaged
5.8 fewer seven-person owner households. Size five and above is one
controlled cell, so exact fit does not guarantee the detailed split.
Do not present the candidate mean as a known local income target.

The three revised pools contained 11 six-person and three seven-person
one-adult owner households in total. Every candidate received positive
regional fractional weight in both reconciliations. The soft bounded
variant retained the pattern in all six size-six comparisons (nine
copies) and three of six size-seven comparisons (four copies). The
neutral comparison retained it in two of six at seven. A missing
pattern in one realized population remains possible.

Across soft bounded runs the mean number of distinct household IDs
was 40,325 versus 39,876 previously and 40,366 under neutral selection.
Additional uses across areas averaged 12,492 versus 12,942 previously.
Maximum use remained eight. For seven-person owner households mean
distinct adult profiles rose from 58.2 to 59.7 while effective profiles
fell from 21.8 to 21.1. Mean peak uses of one adult profile fell from
110.7 to 104.8. Age and partnership distance was 14.54% versus 14.52%
previously. Large-household child-count distance was 7.30% versus 7.93%.

**Decision.** Retain the revised sampler and soft objectives for research
only. The six-person individual degree share after soft selection was
13.3%, still below the 22.1% provincial known-response comparator.
Investigate sparse educational support, seven-person count sensitivity
and local income evidence before adoption. Keep the provincial benchmark
descriptive. Local checks, scripts, aggregate tables and the interactive
report are in `runs/mt-review/expanded/balancedowners/`.

### Individual education and seven-person owner count sensitivity

#### Repeated independent checks

Repeat the five whole-household folds with 100 draws per age-complete
household (132,700 simulated households). Fit templates and donor pools
outside the held-out fold. The 32-draw masked-peer check and original fold
summaries reproduced exactly. This tests the sampler against withheld
provincial households. It provides no independent municipal ground truth
and does not retrain the packaged CART models.

In this slice, education is either available for every member aged 15+
in a household or unavailable for all of them. The person denominator
therefore changes with the composition of responding households. Among
six-person owners with one or two members aged 15+, 195 of 205 such
members had known education. In households with at least four, only 92 of
433 did. Their respective known degree shares were 32.82% and 5.43%.

Group households by one or two, three, and four or more members aged 15+.
Use **people** as weights. The respondent mix uses the number with reported
education in each group. The full mix uses all eligible members in the
age-complete sample, assuming respondents represent nonrespondents within
each group. HDGREE 7 and 8 count as degrees.

| Owner size | Known / eligible people | Observed, respondent mix | Held-out simulation, respondent mix | Observed, full mix scenario | Held-out simulation, full mix |
|---|---:|---:|---:|---:|---:|
| 5 | 2,222 / 2,969 | 28.53% | 28.32% | 25.70% | 25.59% |
| 6 | 389 / 803 | 22.11% | 22.99% | 14.73% | 15.95% |
| 7 | 76 / 325 | 3.95% | 3.96% | 1.50% | 1.64% |

The comparison explains much of the apparent gap but cannot identify
unreported education. Moving the upper grouping threshold between three,
four and five gives 25.70–26.22%, 14.24–16.82% and 1.50–3.88% respectively.
Only three known degree holders support the seven-person comparison.
No education responses were available in seven-person households with
exactly six members aged 15+. Reject a standardization with an unsupported
group. Never interpret missing education as no credential.

Across all eight education levels the respondent-mix total variation
distances were 1.06%, 4.46% and 8.64%. At six, the simulation understated
no credential by 3.17 percentage points and overstated college by 3.09.
At seven it overstated secondary by 6.50 points. The masked-peer errors
for exact attainment remain 71.12%, 65.22% and 84.66%. Matching a broad
share cannot establish accurate individual prediction. Retain the sampler
and keep these scenarios out of municipal targets.

#### Selection experiment

Regenerate the three candidate populations and repeat proportional and
even reconciliation in the same 51 CSDs. Candidate household and person
files matched byte for byte. All 306 fractional fits converged. Weights,
target vectors and swap multiplicities matched the prior runs. Each pool
contained 305 seven-person owners. Fractional counts ranged from 237.32
to 276.05 because the size control pools five or more. Variation across
generation seeds therefore precedes integerization.

Compare the prior income and coverage selector with two variants. For
each seed and method, round the sum of fractional seven-person owner counts
to the nearest integer (ties up). Allocate the remaining units after
flooring by descending remainder, breaking ties by CSD code. Increase the
absolute count penalty from 2 to 12. The combined variant also balances
degree-holder counts separately for owner sizes five, six and seven with
weight 5 per absolute deviation. These are soft preferences. Independently
rounded references may conflict. Counts and shares can move differently
because the number of members aged 15+ also changes.

#### Regional selection and trade-offs

All 612 new bounded fits completed. Six needed a retry and 18 returned
feasible solutions at the time limit. The prior selector and these two
variants each supplied one solution per municipality. Each seed had just
two seven-person owner candidates with one degree holder and twelve with
two. Of 98 apportioned degree holders at size seven across six runs,
four area references requested one where only zero or two were supported
per positive-weight household. In the combined results no single
seven-person owner replacement could increase degrees while retaining
the control vector, positive weight and remaining copy allowance.

As an additional experiment choose one intact bounded solution per CSD,
enforcing a regional cap of eight per candidate. Minimize the sum of
absolute degree-holder deviations from the fractional rate times the
selected eligible population for each size, scaled by 100 divided by
that size's fractional eligible population. Add the absolute regional
seven-person owner count gap divided by three and the sum of absolute
local gaps divided by twenty. Two of six solves reached the five-second
limit with a feasible assignment. These are exploratory choices evaluated
on the same runs. The held-out provincial households did not set targets.

Means across three seeds and two methods follow. Gaps are absolute
differences from fractional counts, computed separately for each run.
Local gaps sum across the 51 municipalities.

| Selection | Degree share at 5 | At 6 | At 7 | Seven-person owners | Regional count gap | Local count gap | Distinct household IDs |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fractional | 24.21% | 14.41% | 1.42% | 261.78 | 0 | 0 | — |
| Swaps | 24.22% | 14.03% | 1.49% | 267.33 | 7.22 | 24.58 | 31,128 |
| Prior income preferences | 23.73% | 13.26% | 1.11% | 255.67 | 6.62 | 49.76 | 40,325 |
| Balanced size-seven counts | 23.76% | 12.86% | 0.97% | 259.67 | 2.43 | 13.37 | 39,806 |
| Combined with degree counts | 23.14% | 12.88% | 0.88% | 258.83 | 2.94 | 13.14 | 39,859 |
| Regional selection | 24.21% | 14.41% | 1.42% | 261.67 | 0.28 | 14.11 | 36,529 |

The largest regional share gap after regional selection was 0.024
percentage points. Mean regional count gaps were 0.18 under proportional
and 0.38 under even reconciliation. Local gaps averaged 15.92 and 12.30
respectively. The regional result still had 6,887 eligible members at
size five versus 6,547 fractionally. Its local absolute degree count gaps
at five, six and seven averaged 144, 82 and 20.5 versus 244, 136 and 19.0
previously. Regional share agreement can hide local error.

Regional selection increased cross-area extra uses from 12,492 to 16,284.
Large-household child-count distance rose from 7.30% to 7.72%. At size
seven mean income among complete households moved from $189,412 to
$188,650 with coverage rising from 97.70% to 98.38%. At six it rose from
$188,140 to $192,187. Local income accuracy remains unknown.

All bounded outputs passed linkage and duplicate checks with 53,380
households, 122,990 people, zero absolute residual across the 54 adjusted
cells, 420 absolute residual against published language counts, no more
than eight copies and adult-share drift within one percentage point.
Swaps retained mean absolute broad and adjusted language errors of
987 and 67.7 respectively.

**Decision.** Keep the regional selection and count rules experimental.
Test whether regional share preservation can retain household diversity
and local degree counts on fresh pools. Seek independent local evidence
before adoption. The scripts, aggregate tables and interactive report
are in the local directory `runs/mt-review/expanded/ownercheck/`.

### Reducing cross-area reuse after regional selection

The regional selector combined municipal solutions that had separately
budgeted candidate reuse. A household used once in each alternative could
therefore occur in several selected municipalities. Before exchanges, one-
and two-person households accounted for 10,194 of 16,284 mean extra
cross-area uses. Count one extra use for every additional municipality
using a candidate ID. Count local repeats separately.

Reuse the three candidate populations (4101–4103), rerun the CLI fractional
and swap steps with both reconciliations and verify all 306 sets of
weights, swap multiplicities and targets against the earlier runs. All
converged and matched exactly. Start from the saved regional selections
to isolate the effect of the exchanges. This is a paired comparison on
existing pools.

Process municipalities in descending household count, breaking ties by
CSD code. Update regional use after each municipality. Freeze every
household of size five or more and every locally repeated candidate.
Use supported small households with positive fractional weight and the
existing adult and child eligibility checks. Consider up to 2,000 unused
IDs in descending weight order. In the first pass replace groups of
shared IDs. In the second also allow unique IDs to move to enable an
exchange. Minimize retained shared IDs with a secondary penalty for changes
in the second pass. Recheck the integer solution before accepting a gain.
Each solve has two seconds and a 3% relative gap tolerance. A timeout
without a usable improvement leaves the selection unchanged. Results can
vary with solver timing and processing order.

| Mean per population | Regional | Shared only | After both passes |
|---|---:|---:|---:|
| Extra cross-area uses | 16,284 | 12,897 | 12,055 |
| Extra within-area uses | 567 | 567 | 567 |
| Distinct candidate IDs | 36,529 | 39,916 | 40,758 |
| Distinct full household profiles | 36,526 | 39,911 | 40,752 |
| Effective household count | 28,295 | 30,933 | 31,634 |
| Maximum copies | 8 | 8 | 8 |

| Reconciliation | Seed 4101 | Seed 4102 | Seed 4103 |
|---|---:|---:|---:|
| Proportional, extra cross-area uses | 16,541 → 12,460 | 16,424 → 11,679 | 16,149 → 12,048 |
| Even, extra cross-area uses | 16,246 → 12,228 | 15,975 → 11,920 | 16,369 → 11,997 |

The two passes reduced cross-area reuse by 26.0% overall. The final mean
was also below the 12,492 extra uses of the earlier income selector.
Each pass passed linked-file validation and a recount of 53,380 households
and 122,990 people per population. All 54 adjusted cells remained exact
in every municipality. The absolute published language residual remained
420 per population. Adult marital status, education, labour force and work
activity counts and child counts by size stayed identical in every CSD.
The same large households remained in the same areas with identical
multiplicities. This preserved the regional degree shares (24.21%, 14.41%,
1.42% at sizes five through seven), mean absolute regional seven-person
owner count gap (0.28) and summed local absolute gap (14.11).

Mean reported personal income at ages 15+ moved from $56,610 to $56,606.
Regional total variation distances averaged 0.55% for dwelling value and
0.45% for shelter cost. Among the 222 changed municipality-runs the
median absolute shift in mean reported income was $214 and the maximum
was $2,006. Local dwelling value and shelter cost distances reached 8.52%
and 5.31%. These measure change from the simulation, not error against
observed distributions.

**Decision.** Keep both passes as an offline experiment. Check local
housing and income stability on new pools and different processing orders
before adoption. The aggregate comparison, per-area audit, scripts and
interactive report are in `runs/mt-review/expanded/reuse/`.

### Local income and housing stability under household exchange

#### Diagnosis and limits

The two-pass exchange matched demographic controls, size and child counts
but did not constrain the incomes and housing costs of the incoming group.
In the original six runs, Terrasse-Vaudreuil (2471075) had both the largest
absolute change in mean reported personal income ($2,006, proportional,
4102\) and the largest change in the dwelling value distribution (8.52%,
even, 4103). Larger exchanges tended to produce larger changes. Regional
averages concealed these differences.

Use the same regional selection as the reference for **every** comparison
in a municipality. Sequentially comparing each small change only to the
previous step would permit cumulative drift. The following pilot limits
are analyst choices, independent of Statistics Canada rounding rules.

| Absolute local change | Maximum | Denominator |
|---|---:|---|
| Mean reported personal income | $500 | Members aged 15+ with valid income, including losses |
| Mean reported dwelling value | $5,000 | Dwellings with a reported value |
| Mean monthly shelter cost | $10 | All households |
| Value and shelter cost distributions | 4% each | All household codes, including unavailable and inapplicable |
| Share with a mortgage | 1 percentage point | All households |
| Reported income coverage | 0.2 percentage points | All members aged 15+ |
| Reported dwelling value coverage | 0.2 percentage points | All households |

Distribution distance is half the sum of absolute differences in category
shares. A reported mean cannot appear or disappear. A mean unavailable on
both sides contributes zero change. The limits bound changes to the synthetic
population. They supply no evidence about actual municipal income levels.

#### Paired design

Use the original seeds 4101–4103 and generate two additional independent
candidate pools with seeds 4104 and 4105. Keep the household size and tenure
allocation and training data fixed. Repeat fractional fitting, swaps and
regional selection for the new pools. Compare proportional and even
reconciliation across the same 51 municipalities. Reuse saved regional and
unrestricted selections for the earlier pools.

Consider the first and second exchange passes separately. Where the
unrestricted result replaces at least 25 households, also try a constrained
exchange of shared IDs using up to 1,250 unused candidates. Hold reported
counts and mortgage count fixed for that proposal. Bound the income, value
and shelter cost sums and impose absolute distribution distance limits.
Allow eight seconds for a feasible improvement. Recheck every proposal
against all local limits. Among acceptable alternatives choose the greatest
net increase in distinct regional IDs under the eight-copy limit. Try
additional one-for-one replacements with identical control contributions
and positive fractional support. Recheck accumulated changes after each
replacement. Otherwise retain the original selection.

For each fixed set of proposals process the **final exchange** in descending
household count, reverse order and a fixed shuffle (7301). Earlier
generation, fitting and proposal order stay fixed. This tests sensitivity
to competing claims on available households at selection time. Solver time
limits can also affect which proposals are available in future runs.

#### Results and decision

All 204 new fractional fits converged. All 612 new integer selections
across the three starting strategies completed, including 13 retries.
One new regional solve (4105, even) returned a feasible solution at the
time limit. Of 308 additional constrained proposals attempted across the
five seeds, 260 reached the time limit and 49 produced a changed selection
overall. Timing and candidate support limit the alternatives. Failure
to find a replacement does not establish infeasibility.

Across ten seed-method pairs and three final orders, all 30 guarded
populations passed linked-file validation and a recount against the control
files. Each contained 53,380 households and 122,990 people. All 54 adjusted
cells remained exact, with the same absolute residual of 420 against
published language counts. The eight-copy limit held. All local adult
distributions and households of five or more people were unchanged.
The largest regional degree-share gap from the fractional fit was 0.024
percentage points. The seven-person owner count gap averaged 0.289
households and never exceeded 0.465.

Use all municipalities, including unchanged ones. The unrestricted column
summarizes 510 CSD fits and the guarded column summarizes 1,530 paired
CSD-order outcomes. The orders reuse the same fits and do not constitute
independent observations.

| Absolute shift | Unrestricted 90th percentile | Guarded 90th percentile | Unrestricted maximum | Guarded maximum |
|---|---:|---:|---:|---:|
| Mean personal income | $694.92 | $344.96 | $2,638.51 | $499.85 |
| Mean reported dwelling value | $5,650.69 | $2,919.63 | $15,671.29 | $4,991.30 |
| Mean monthly shelter cost | $13.55 | $6.97 | $41.08 | $9.97 |
| Value distribution | 5.19% | 3.13% | 8.95% | 4.00% |
| Shelter cost distribution | 3.61% | 2.44% | 6.04% | 3.89% |

Terrasse-Vaudreuil's worst income shift across the expanded comparison fell
from $2,638.51 to $190.63. The guarded selection left 303 of 1,530 cases
unchanged. Smaller changes overall do not imply improvement everywhere.
For example, 529 cases had a larger absolute income shift than their
unrestricted counterpart while remaining within the limits.

| Mean extra cross-area uses | Regional | Unrestricted | Largest first | Smallest first | Shuffled |
|---|---:|---:|---:|---:|---:|
| Proportional | 16,295.8 | 11,912.4 | 14,344.8 | 14,345.6 | 14,344.6 |
| Even | 16,393.8 | 12,074.0 | 14,374.0 | 14,375.6 | 14,373.2 |

The guarded runs eliminated 12.1% of regional cross-area uses and kept
45.6% of the reduction achieved without limits. Order changed the total
by at most five uses within a seed-method pair, at most three on the new
seeds. Local effects were larger. The largest range across orders in
absolute income shift was $457.31 and in absolute dwelling value shift
was $4,403.53.

**Decision.** Prefer guarded exchanges for further experiments. Retain
largest-first as a reproducible comparison order. No order consistently
dominates. Keep production defaults unchanged. Independent local evidence
is still needed to judge accuracy. Improve constrained search throughput
before broadening the pilot. The local scripts, aggregate tables, validation
results and interactive comparison are in `runs/mt-review/expanded/stability/`.

### Constrained replacement search

#### Timeout diagnosis

Of the previous 260 time-limited attempts, 259 returned an unchanged
selection and one found an exchange. Replaying Otterburn Park and
Terrasse-Vaudreuil under proportional reconciliation with seed 4101
showed 5,032 of 5,545 and 10,231 of 10,731 linear-programming iterations
respectively spent in solver heuristics. Only zero and one branch-and-bound
nodes completed. The solver was struggling to find whole-household
solutions early in the search. These two traces illustrate one failure
mode. They do not establish that every timeout has the same cause.

#### Revised search

Use the same 308 attempts, same positive-weight candidate lists (up to
1,250 unused candidates), same rules for shared IDs and same eight-second
solver budget. Represent the decision as removals and additions relative
to the valid regional selection. A zero change is feasible. Because total
households are fixed, the sum of positive category changes equals half the
sum of absolute changes. One inequality per category plus a limit on the
sum of increases therefore enforces the same distribution bound. Recount
both sides of the distributions using integer counts before acceptance.

Spend up to 36% of the budget maximizing replacements with solver
presolve, 34% without presolve, then 30% with a secondary cost on housing
changes. Stop on a valid improvement or a solved problem. The first two
attempts prioritize the number of replacements within the same hard
limits. This differs from the earlier objective that also charged for
housing changes throughout. Log each solver return and distinguish a
final time limit from a changed selection. A time limit can still return
a usable solution.

Reuse the same candidate pools, fractional fits, regional starting
selections and two unrestricted proposal sets. Repeat the final selection
for both reconciliations, five seeds and all three processing orders.
Compare a fresh constrained search with a separate replay that also
offers the previous verified proposals. Recheck all proposals against the
original local reference and current regional usage. The replay measures
the benefit of retaining prior work and would require both proposal sets
on a new population.

#### Search and selection results

The fresh search returned 80 changed proposals versus 49 previously.
It recovered 51 previously unchanged cases, retained success in 29 and
missed 20 earlier successes. Of 308 searches, 236 ended on a time limit
versus 260 previously. Eight of the 236 still yielded a checked change.
All three stages timed out in 230 searches, leaving 228 unchanged.
Mean elapsed time for the fresh solver sequence was 6.99 seconds per
attempt, including setup and small time-limit overruns. The earlier logs
do not provide a paired elapsed-time comparison.

The fresh search alone reduced cross-area uses in 17 of 30 runs and
increased them in 13. Keeping both proposal sets improved 27 runs and
worsened three. An additional review started from each prior guarded
population. In the same geographic order, consider the corresponding
municipal selections from the fresh and retained runs. Accept a change
only if it reduces cross-area uses, keeps the copy cap and does not
increase the regional sum of squared candidate uses. With fixed population
size that last condition prevents a drop in effective household count.
Review reduced cross-area reuse in 28 runs and left two unchanged.

| Mean per population | Prior | Fresh | Retained | Reviewed |
|---|---:|---:|---:|---:|
| Cross-area extra uses | 14,359.6 | 14,253.9 | 14,112.5 | 14,126.6 |
| Distinct household IDs | 38,455.8 | 38,561.5 | 38,702.9 | 38,688.8 |
| Distinct profiles | 38,449.9 | 38,555.5 | 38,697.0 | 38,682.8 |
| Effective household count | 29,862.7 | 29,742.8 | 29,796.6 | 30,052.3 |

Reviewed cross-area uses averaged 14,071.9 versus 14,345.0 under
proportional reconciliation and 14,181.4 versus 14,374.3 under even
reconciliation. Within a seed-method pair the largest range across
orders increased from five uses previously to 105 after review.

| Local absolute change | Prior mean | Reviewed mean | Reviewed maximum | Limit |
|---|---:|---:|---:|---:|
| Reported personal income | $112.78 | $119.82 | $497.91 | $500 |
| Reported dwelling value | $978.22 | $1,035.38 | $4,968.65 | $5,000 |
| Monthly shelter cost | $2.31 | $2.44 | $9.97 | $10 |
| Value distribution | 1.14% | 1.20% | 4.00% | 4% |
| Shelter cost distribution | 0.98% | 1.03% | 4.00% | 4% |

Each of the three new comparisons passed linked-file validation and
control recounts for all 30 populations. All 1,530 CSD-order outcomes
per comparison satisfied the original local limits. Each population
retained 53,380 households, 122,990 people, the same 54 adjusted cells,
420 absolute published language residual, an eight-copy cap, all local
adult distributions and every household of size five or more. The
regional degree shares and seven-person counts therefore stayed unchanged.

**Decision.** Prefer the reviewed result when the earlier paired proposals
are available. Keep this experimental. Search still frequently exhausts
its budget. Greater processing-order sensitivity and slightly higher
mean drift deserve further testing on independent areas. These comparisons
use the same evidence as tuning. Local scripts, solver traces, comparison
tables and the interactive report are in `runs/mt-review/expanded/search/`,
with additional selections in `retained/` and `reviewpass/` alongside it.

### Geographic processing order and joint selection

#### Why review order mattered

Earlier exchanges changed the options available for later review. During
sequential review the benefit and concentration cost of each option also
depended on replacements already accepted elsewhere. A municipality could
lose access to a previously unused ID or find that reusing it now increased
concentration. More competing proposals increased the scope for these
interactions.

Replay each of the three option sets under all three review orders for each
seed and reconciliation (90 replays). The 30 matching-order replays
reproduced the earlier cross-area counts. Holding the options fixed and
changing only review order moved the counts by up to 124. Holding review
order fixed and changing the option set moved them by up to 115. These
effects interact.

For example, the following are extra cross-area uses for seed 4103 with
even reconciliation.

| Earlier option set | Largest first review | Smallest first review | Shuffled review |
|---|---:|---:|---:|
| Largest first | 14,294 | 14,211 | 14,301 |
| Smallest first | 14,277 | 14,325 | 14,401 |
| Shuffled | 14,299 | 14,326 | 14,399 |

With the smallest-first options, a Saint-Christophe-d'Arthabaska proposal
added 187 distinct IDs and reduced the sum of squared usage by 352 under
largest-first review. Under shuffled review it would have added 108 IDs
but increased that sum by 92, causing rejection.

#### Joint decision and paired rerun

Keep the existing regional fits, five seeds, 51 municipalities, both
reconciliation methods and all local limits. Pool each area's complete,
guarded selections from prior, fresh and retained searches under the three
orders. Deduplicate and sort them by candidate counts in stable ID order.
Choose one intact selection per municipality in a single regional decision.
Maximize distinct IDs, breaking ties by minimizing the sum of squared
candidate uses. Cap squared usage at the lowest previously reviewed total
for the same seed and method. Keep the eight-copy cap and local repeats.

For each candidate, count fixed uses and group varying uses that have the
same option pattern. Successive uses have marginal squared costs 1, 3, 5
and so on. Only the first use adds a distinct ID. This lets the optimizer
account for competing claims before committing a regional population.

Repeat the decision with municipalities presented largest first, smallest
first and in the 7301 shuffle, varying proposal enumeration too. The
selector normalizes those input orders. Each seed-method pair produced
identical candidate multiplicities in every CSD across orders. This tests
a fixed pool of previously generated options. Changing the upstream
search, solver environment or available options can still change results.

| Mean per population | Sequential review | Joint |
|---|---:|---:|
| Extra cross-area uses, proportional | 14,071.9 | 14,026.2 |
| Extra cross-area uses, even | 14,181.4 | 14,113.4 |
| Extra cross-area uses, all | 14,126.6 | 14,069.8 |
| Distinct IDs | 38,688.8 | 38,745.6 |
| Distinct profiles | 38,682.8 | 38,739.6 |
| Effective household count | 30,052.3 | 30,101.4 |
| Largest within-pair range across orders | 105 | 0 |

Reuse fell in 29 of 30 comparisons. For seed 4102, even reconciliation,
smallest first, it rose from 13,739 to 13,741 under the strongest
concentration bound. Effective household count held or improved throughout.

| Local absolute shift | Prior mean | Joint mean | Joint maximum | Limit |
|---|---:|---:|---:|---:|
| Reported personal income | $119.82 | $116.23 | $498.57 | $500 |
| Reported dwelling value | $1,035.38 | $1,015.71 | $4,989.77 | $5,000 |
| Monthly shelter cost | $2.44 | $2.37 | $9.97 | $10 |
| Value distribution | 1.20% | 1.18% | 4.00% | 4% |
| Shelter cost distribution | 1.03% | 1.02% | 4.00% | 4% |

All 1,530 municipal comparisons passed the original drift checks after
recomputing changes from candidate records. Some tails increased. The
90th percentile of dwelling value distribution distance rose from 3.31%
to 3.36%. All 30 populations passed linked-file validation and control
recounts with 53,380 households, 122,990 people, zero adjusted residual,
420 published language residual and unchanged adult distributions and
large households. These are repeated decisions on ten populations.

**Decision.** Prefer joint selection when these options are available.
Keep the pilot offline pending independent validation and a test of the
cost of assembling options on new regions. The fixed-option replay,
selection scripts, aggregate comparison and validation logs are in
`runs/mt-review/expanded/jointorder/`.

### Generating replacement options for additional municipalities

Use generation seed 4101 and the same 91,269 candidate households for
two separate regions. Rebuild replacement options for the original 51
Québec CSDs. Screen 63 additional CSDs against this pool. Keep the 43
that passed fractional feasibility for both reconciliations. The other
20 failed at least one screen with this pool. These are selected samples,
not a provincial estimate or a comparison of independent generation seeds.
The regional copy cap applies separately to each population.

All 86 additional fractional fits converged. Start from whole-household
swaps and bounded regional integerization. For even reconciliation in
2417060, two integer alternatives remained unavailable after retrying.
Use its feasible bounded selection as the only option at that stage.
Both new regional mixtures reached the five-second limit with feasible
incumbents. No claim of optimality applies to that step.

For each region and reconciliation, hold the regional selection fixed.
Generate two preliminary passes in descending household count order,
first moving shared households and then allowing unique households to
enable group replacements. Share those exact proposals across comparisons
to avoid differences caused by solver timeouts. Request a guarded search
where at least 50 candidate multiplicities changed from the initial fit.
Keep up to 1,250 positive-weight unused candidates before removing
unsupported cells. Use eight workers with one solver thread each.

- **Separate searches** allow eight seconds each for signed exchanges
  and direct selection. Review each branch and their combined options.
- **Shared budget** keeps the first two signed attempts (2.88 and 2.72
  seconds). If both time out without a change, spend up to 2.4 seconds
  on direct selection instead of the third signed attempt. Skip the
  independent eight-second direct search. A direct decision keeps or
  removes each existing household, so complement those bits before
  rechecking the original exchange constraints. Bound absolute housing
  count differences at twice the allowed one-sided changes and halve
  their penalty. Equal household totals make those measures equivalent.

In both cases check changes against the initial regional fit. Build
municipal options in descending, ascending and shuffled (7301) order,
including exact-control substitutions. Solve once jointly over all orders
per comparison. Keep the best squared-usage ceiling from the three
sequential reviews for each menu, the eight-copy cap, local repeats,
positive weight support and all local drift checks.

Across 132 guarded area-method pairs, the separate approach spent
810 worker-seconds in signed search and 907 in the direct path. The
latter includes rebuilding its inputs and checking its result. Loading
and preparing the signed inputs inside workers took 0.64 seconds in
total, excluding worker initialization. The direct path returned a
change in 37 cases, including five where signed search did not. Neither
returned a change in 69 cases. A timeout without a proposal does not
establish infeasibility. In the two preliminary passes, 482 of 486
summed method-seconds were spent inside the 376 solver calls.

Times in seconds add each method's two preliminary passes, guarded search
wall time including pool startup, menu preparation and joint solve.
They exclude population generation, initial calibration and file validation.
The preliminary passes ran concurrently across methods and are charged
equally to both strategies. Timings are single observations on a shared
machine. The original preliminary passes overlapped the additional fits.

| CSDs | Method | Search | Preliminary | Guarded | Menus | Joint | Total | Changed searches | Initial reuse | Final reuse | Effective count |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 51 | Proportional | Separate | 134.6 | 57.4 | 2.9 | 12.9 | 207.8 | 11/27 | 16,541 | 14,021 | 29,918 |
| 51 | Proportional | Shared | 134.6 | 26.0 | 2.1 | 9.1 | 171.9 | 10/27 | 16,541 | 14,092 | 29,964 |
| 51 | Even | Separate | 143.6 | 62.7 | 2.9 | 6.3 | 215.4 | 14/31 | 16,246 | 14,109 | 29,879 |
| 51 | Even | Shared | 143.6 | 30.6 | 2.0 | 3.2 | 179.3 | 12/31 | 16,246 | 14,270 | 29,873 |
| 43 | Proportional | Separate | 109.9 | 65.1 | 2.3 | 3.6 | 181.0 | 19/36 | 5,890 | 4,198 | 19,209 |
| 43 | Proportional | Shared | 109.9 | 32.4 | 1.5 | 2.5 | 146.3 | 14/36 | 5,890 | 4,395 | 19,219 |
| 43 | Even | Separate | 97.9 | 67.8 | 2.3 | 0.6 | 168.6 | 19/38 | 5,972 | 4,212 | 18,944 |
| 43 | Even | Shared | 97.9 | 30.7 | 1.6 | 3.0 | 133.1 | 16/38 | 5,972 | 4,409 | 18,987 |

Reuse counts additional municipalities using the same candidate ID.
Changed searches count area-method pairs returning at least one changed
guarded proposal, before regional selection. Drift below gives each of
the 188 municipality-method pairs equal weight and measures absolute
change from its own starting selection.

| Local measure | Separate mean | Shared mean | Separate maximum | Shared maximum | Limit |
|---|---:|---:|---:|---:|---:|
| Reported income ($) | 131.116 | 108.039 | 489.316 | 498.990 | 500 |
| Reported dwelling value ($) | 1,033.452 | 970.121 | 4,895.161 | 4,971.691 | 5000 |
| Shelter cost ($) | 2.725 | 2.704 | 9.998 | 9.958 | 10 |
| Value distance (%) | 1.339 | 1.184 | 4.000 | 4.000 | 4 |
| Shelter distance (%) | 1.115 | 1.046 | 3.939 | 3.939 | 4 |
| Mortgage share (pp) | 0.110 | 0.113 | 0.938 | 0.938 | 1 |
| Income coverage (pp) | 0.009 | 0.008 | 0.169 | 0.169 | 0.2 |
| Value coverage (pp) | 0.000 | 0.000 | 0.000 | 0.000 | 0.2 |

All eight linked populations passed validation and matched every
adjusted cell. The original populations each contain 53,380 households
and 122,990 people with a published absolute language residual of 420.
Each additional population contains 26,690 households and 62,205 people
with a residual of 180. Adult distributions and all households of five
or more remained unchanged from regional integerization. For the new
areas, check the one-point adult share limit against each swap fit using
each population's own adult denominator. All 376 local checks passed.
Every shared-budget result also met its separate-search concentration
ceiling. Mean income and value changes fell but their maxima increased.

**Decision.** Keep the eight-second alternative experimental. Summed
guarded search time fell from 253.0 to 119.7 seconds and the full
replacement stage from 772.8 to 630.7 seconds. Cross-area uses rose by
626 across the four comparisons. In 2490017 the proportional joint fit
used all 149 additions from a direct-only success. A shorter search can
discard useful choices. Keep separate searches for quality comparisons.
Next test reducing preliminary solve cost and selectively retrying missed
opportunities across independent seeds. These changes measure stability,
not accuracy against observed household records.

The local experiment in `runs/mt-review/expanded/cold/` includes
`common.py`, `run.py`, `joint.py`, `verify.py`, solver timings, linked
validation reports, `summary.csv`, `drift.csv` and `comparison.html`.

### Adaptive preliminary household exchanges

Compare the original two preliminary passes against a selective second
pass. Use generation seeds 4101 and 4102 for each of the same two
separate regions (51 original and 43 additional Québec CSDs), with both
proportional and even reconciliation. Reuse the 4101 starting populations
and first-pass outputs. For 4102, reuse the original region's starting
population and fit the additional municipalities from that seed's
candidate pool. All 86 additional 4102 fractional fits converged.
All three bounded integer alternatives completed after retries. Both
4102 regional mixtures reached the time limit with feasible selections.

A first experiment solved a continuous relaxation, kept its active fresh
candidates plus up to 256 high-weight alternatives, then required an exact
integer selection within a combined 0.7-second budget. On the original
51 CSDs with seed 4101, only one proportional and three even first-pass
proposals changed, versus 24 and 22 previously. Drop that combination.
This test cannot isolate shortlisting from the shorter time limit.

For the paired comparison, keep the same two-second limit for every
preliminary solve. Start both branches with identical first-pass
multiplicities. Skip the second solve in the adaptive branch when 25 or
more distinct local households have already been replaced. Local repeats
are frozen, so this is exactly the existing 50 changed entries threshold
for guarded search. Recheck support, size and controls. A skipped pass
does not imply that the proposal passes the drift limits. The different
regional usage totals can change subsequent municipalities' choices.

Run the separate signed and direct guarded searches, each with the original
eight-second budget. Share identical guarded results using the original
population, seed, municipality and method as the key. Admit them only in
branches meeting the trigger. Rebuild the three processing orders, check
against the starting CSD distribution and select jointly. Keep the
eight-copy limit and the best concentration ceiling from each branch's
sequential reviews. Also enforce the original branch's ceiling on the
adaptive result. If needed, solve the adaptive menu again under the tighter
limit. Retain the original selection if that fails.

Times are sums of measured preliminary pass durations in seconds. The
adaptive column charges the original first pass once, then the adaptive
second pass. The retry column also charges the original second pass
where fallback was needed. This estimates replay cost with a known
ceiling. It excludes calibration, guarded searches, menu construction,
joint solves and validation. Concurrent runs, cached inputs and solver
timeouts limit precision.

| Seed | CSDs | Method | Skipped | Original s | Adaptive s | With retry s | Original reuse | Accepted reuse | Change | Decision |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 4101 | 51 | Proportional | 15 | 134.6 | 116.6 | 116.6 | 14,021 | 14,085 | +64 | Tighter solve |
| 4101 | 51 | Even | 16 | 143.6 | 126.4 | 126.4 | 14,109 | 14,244 | +135 | Passed |
| 4102 | 51 | Proportional | 16 | 141.9 | 113.2 | 113.2 | 13,828 | 13,839 | +11 | Passed |
| 4102 | 51 | Even | 18 | 130.9 | 100.2 | 100.2 | 13,870 | 13,763 | -107 | Tighter solve |
| 4101 | 43 | Proportional | 24 | 109.9 | 85.0 | 85.0 | 4,198 | 4,291 | +93 | Passed |
| 4101 | 43 | Even | 30 | 97.9 | 67.7 | 120.1 | 4,212 | 4,212 | +0 | Original |
| 4102 | 43 | Proportional | 27 | 105.6 | 76.3 | 76.3 | 4,400 | 4,459 | +59 | Passed |
| 4102 | 43 | Even | 28 | 111.4 | 76.7 | 76.7 | 4,336 | 4,420 | +84 | Passed |

Across the eight comparisons, the adaptive pass skipped 174 of 376
second solves. Preliminary time fell from 975.8 to 762.2 seconds
before retries and 814.6 seconds with retries (16.5% saved).
The accepted outputs had 73,313 additional uses of candidate IDs
across municipalities versus 72,974 originally (+339 across repeated
comparisons).

Guarded searches changed from 260 to 261 area-method cases, plus
3 more on fallback after sharing overlapping results. Summed worker
time for the triggered searches changed from 3,515.5 to
3,592.5 seconds including fallback. These times include
both solver formulations and exclude worker startup. The last region
precomputed options for every municipality. Count only those triggered
by each branch. Worker time and elapsed time are different measures.

Absolute shifts from the starting regional integer selections give each
of the 376 municipality-method-seed observations equal weight.

| Measure | Original mean | Accepted mean | Original maximum | Accepted maximum | Limit |
|---|---:|---:|---:|---:|---:|
| Income ($) | 131.963 | 122.312 | 494.653 | 494.402 | 500 |
| Dwelling value ($) | 981.210 | 993.918 | 4,978.292 | 4,978.292 | 5000 |
| Monthly shelter cost ($) | 2.513 | 2.319 | 9.998 | 9.958 | 10 |
| Value distance (%) | 1.327 | 1.290 | 4.000 | 4.000 | 4 |
| Shelter distance (%) | 1.116 | 1.070 | 4.000 | 4.000 | 4 |
| Mortgage share (pp) | 0.109 | 0.103 | 0.938 | 0.984 | 1 |
| Income coverage (pp) | 0.011 | 0.009 | 0.191 | 0.191 | 0.2 |
| Value coverage (pp) | 0.000 | 0.000 | 0.000 | 0.000 | 0.2 |

All eight accepted populations passed linked validation, the original
and adaptive concentration limits where applicable, and all 376 local
checks. Both regions retained their earlier totals and published language
residuals (420 and 180 respectively). Every adjusted control cell matched.
Large households, local repeats and adult distributions stayed fixed.

**Decision.** Keep the adaptive pass opt-in for the offline pilot.
The time saving is specific to the preliminary stage. Guarded work rose,
six comparisons used more households across municipalities, and one
needed the original menu. A fresh region without a reference ceiling
cannot assume the same concentration guarantee. Test on more seeds with
independently specified ceilings before changing defaults.

The local comparison scripts, solver logs, validation results,
`comparison.csv`, `local.csv` and interactive `comparison.html` are in
`runs/mt-review/expanded/prelim/`.

### End-to-end timing of the adaptive preliminary pass

Run the eight combinations of two candidate seeds (4101 and 4102), two
separate Québec regions (51 and 43 CSDs) and two reconciliation methods
(proportional and even) as a batch. Start with draws from existing model
distributions. Finish by writing temporary linked household and person
files, recounting the controls and running `synthpopcan validate linked`.
Exclude source acquisition, model training, maps and benchmark reporting.

Use a paired design. Generate both candidate populations again and verify
byte equality with the earlier inputs. Refit the controls, generate the
three bounded alternatives, select regional mixtures and run the first
preliminary pass once. Charge that measured wall time to both paths.
Run the original continuation first and then the adaptive continuation
without overlapping them. The original time is measured continuously.
The adaptive total combines the measured common prefix with its own timed
continuation. Neither adds up parallel worker times. This is a single
paired observation, not an estimate of timing variance.

Run up to three CLI fits concurrently with three workers each. Use ten
single-threaded workers for integer alternatives and guarded searches,
eight concurrent preliminary fits and four regional workers for joint
selection. Time each stage with a monotonic clock. Capture Python profiles
and per-solver timings for preliminary passes, per-case durations for the
guarded searches and separate menu and joint solve timings. Give the
exact joint solver up to 150 seconds per decision in this benchmark.
Keep the concentration, copy and local limits unchanged.

All 376 fractional fits converged. Of 1,128 requested integer alternatives,
two remained unavailable in 2417060 (4101, even). Use the valid bounded
option there, retaining all 305 households. Four of eight upstream
regional mixtures used feasible time-limit incumbents. Rerun the guarded
searches independently on each path, so changes in solver incumbents near
time limits can also affect reuse and drift. Require the adaptive solution
to meet the original reviewed concentration ceiling as well as its own.
For an infeasible adaptive menu, rerun the full second pass for that
case, reuse overlapping guarded results from the adaptive attempt,
search newly triggered areas and repeat the joint solve. If the rerun
also fails, retain the original validated selection.

| Batch stage | Original seconds | Adaptive seconds |
|---|---:|---:|
| Candidate generation | 12.2 | 12.2 |
| Control matrices and features | 5.3 | 5.3 |
| Calibration, swaps and initial validation | 100.2 | 100.2 |
| Integer targets | 2.6 | 2.6 |
| Bounded integer alternatives | 877.8 | 877.8 |
| Regional mixtures | 21.7 | 21.7 |
| First preliminary pass | 75.1 | 75.1 |
| Second preliminary pass | 76.1 | 51.7 |
| Guarded searches | 390.5 | 395.6 |
| Menus and joint selection | 27.9 | 23.6 |
| Recovery | 0.0 | 93.4 |
| Output, recount and final validation | 11.4 | 13.2 |
| Other overhead | 0.5 | 0.5 |
| Total | 1,601.2 | 1,672.9 |

Each extra use counts an additional municipality using a candidate ID.
The table compares final accepted populations, including any fallback.

| Seed | CSDs | Method | Skipped solves | Original uses | Adaptive uses | Difference | Adaptive outcome |
|---|---:|---|---:|---:|---:|---:|---|
| 4101 | 51 | Proportional | 21 | 14,268 | 14,252 | -16 | Passed |
| 4101 | 51 | Even | 18 | 13,455 | 13,455 | +0 | Recovered |
| 4102 | 51 | Proportional | 18 | 14,209 | 14,139 | -70 | Passed |
| 4102 | 51 | Even | 16 | 14,294 | 14,249 | -45 | Passed |
| 4101 | 43 | Proportional | 28 | 4,070 | 4,087 | +17 | Passed |
| 4101 | 43 | Even | 30 | 4,120 | 4,118 | -2 | Passed |
| 4102 | 43 | Proportional | 27 | 4,184 | 4,221 | +37 | Passed |
| 4102 | 43 | Even | 24 | 4,219 | 4,254 | +35 | Passed |

Absolute shifts from the initial regional selection weight each of
the 376 area, seed and method combinations equally.

| Local measure | Original mean | Adaptive mean | Original maximum | Adaptive maximum | Limit |
|---|---:|---:|---:|---:|---:|
| Income ($) | 125.579 | 130.048 | 497.198 | 496.556 | 500 |
| Dwelling value ($) | 1,106.273 | 1,095.476 | 4,993.932 | 4,993.932 | 5000 |
| Monthly shelter cost ($) | 2.294 | 2.438 | 9.945 | 9.945 | 10 |
| Value distance (%) | 1.353 | 1.378 | 4.000 | 4.000 | 4 |
| Shelter distance (%) | 1.076 | 1.087 | 4.000 | 4.000 | 4 |
| Mortgage share (pp) | 0.116 | 0.118 | 0.973 | 0.992 | 1 |
| Income coverage (pp) | 0.008 | 0.010 | 0.165 | 0.200 | 0.2 |
| Value coverage (pp) | 0.000 | 0.000 | 0.029 | 0.029 | 0.2 |

All 16 linked outputs passed validation. All adjusted controls matched
and all 752 local comparisons passed the drift checks. Local repeats,
adult counts and large households were preserved. Absolute published
language residuals remained 420 for the original region and 180 for the
additional region. Total cross-area uses fell from 72,819 to 72,775,
including 32 fewer with proportional and 12 fewer with even reconciliation.
In five of 270 overlapping guarded searches, at least one solver returned
a different replacement count across paths. The small aggregate change
does not establish a consistent diversity improvement.

The adaptive pass skipped 182 solves and saved 24.4 seconds of wall time
on the second pass. Guarded searches increased from 280 to 281 before
recovery. Seed 4101, original region, even reconciliation required a
full second pass and three additional guarded searches to meet the
original ceiling. Recovery succeeded in 93.4 seconds. No original output
was substituted. The batch took 26 minutes 41 seconds on the original
path and 27 minutes 53 seconds on the adaptive path (4.5% longer).

**Decision.** Keep both full preliminary passes by default. Investigate
the bounded integer alternatives first. They account for 55% of the
original workflow. The guarded searches account for another 24%. A
faster preliminary pass alone offers limited end-to-end benefit.

The local benchmark in `runs/mt-review/expanded/wall/` contains stage
timings, preliminary profiles, per-case solver logs, linked validation
reports, `timings.csv`, `results.csv`, `drift.csv` and `comparison.html`.

### Selective bounded integer fits

The three alternatives use the same published controls. They differ in
their soft preferences for seven-person owner households and degree
holders in owner households of sizes five, six and seven.

- The income and reporting coverage alternative uses a small penalty
  against the fractional count of seven-person owners.
- The count alternative increases the count penalty and uses an apportioned
  integer reference.
- The combined alternative also balances degree counts by size.

In the previous three-fit batch, the selected solution uniquely matched
the income alternative in 76 cases, count in 164 and combined in 135.
One municipality had a single valid solution in all three slots. Removing
the income option from the saved menus put the nearest regional
seven-person count outside the achievable range in six of eight runs.
Using only income and combined fits raised the mean summed local count
gap from 13.17 to 17.18. Income and count together gave 19.25. These
pairwise screens used a one-second regional search and measure feasible
results found within that budget. They are separate from the timed rerun.

#### Rerun design

Reuse the earlier generated candidates and CLI calibration results from
both seeds. Repeat integer fitting from the saved fractional weights and
swap results. Keep both full preliminary passes, separate signed and
direct searches, all three orders and joint selection. Keep positive
weight support, the same adult-share references and one-point bound,
exact adjusted counts and the eight-copy ceiling. Apply the tighter of
the earlier and current reviewed concentration ceilings to each joint
decision. Preserve local repeats, adult distributions, households of
five or more people and all eight local exchange limits relative to
each run's own starting regional selection.

Start with the count and combined alternatives for every municipality.
For each region, sum the lowest available counts and the highest available
counts separately. If the rounded regional count falls outside that
range, try extra whole-household fits in the required direction. Rank
them by the increase in local absolute count error and include spare
units for failed proposals. Limit each additional fit to the remaining
copies outside its municipality in the count selection. These fits use
the income preferences with an additional count constraint. Existing
fits and published controls are unchanged. Require the nearest regional
seven-person owner total when choosing the mixture. An interval alone
does not establish feasibility because whole solutions and copy limits
can rule out intermediate totals.

Use the count range to request extra options, then try alternative
compositions in areas with substantial seven-person support if any
scaled degree discrepancy exceeds 0.15 in the regional objective.
This trial threshold triggers a search. It does not guarantee accuracy. Of 54 extra
attempts, 51 returned feasible options. Under seed 4101, proportional
reconciliation in the original region still selected only 11 degree
holders among seven-person owner households against 14.2 fractionally.

Rank municipalities with positive degree deficits and try a higher
degree count at the same local seven-person count in six of them.
All six attempts failed on the usual shortlist. Include all eligible
positive-weight seven-person owner candidates with a degree holder,
still subject to the remaining copy allowance. All six then returned
feasible options. The regional mixture used four of them. This reduced
the size-seven degree share gap for that population from about 0.25
percentage points to less than 0.001. The regional solver returned a
feasible incumbent at its time limit. No claim of optimality applies.

The final menus used 176 count solutions, 172 combined solutions, 27
extra solutions and one shared solution. As before, 2417060 in seed 4101
under even reconciliation used its feasible combined fit after the
count fit failed. No municipality or household was dropped.

#### Timing and stability

The previous full batch supplied the three-fit reference. Both totals
include the same measured common work through initial calibration and
objective preparation. The selective time sums separately measured
stages. It includes the additional count and degree searches, failed
attempts and a full rerun of replacements and file validation after
the education repair. It excludes the exploratory downstream trial
before the repair. The two benchmarks used the same worker limits at
different times. This comparison uses paired inputs and one timing per
stage. Solver time limits and changes in available copies influence
which feasible households are returned.

Before routine solver retries, the selective batch requested 752
initial fits and 66 additional attempts across 59 municipality cases.
That reduced requests from 1,128 to 818 (27.5%). The other 317 cases
needed only the two routine alternatives. The 66 attempts include both
shortlists for the same six degree repairs.

| Batch stage | Three fits (s) | Selective (s) |
|---|---:|---:|
| Shared generation through objective preparation | 120.3 | 120.3 |
| Initial integer fits | 877.8 | 587.4 |
| Regional selection including extra fits | 21.7 | 76.7 |
| Both preliminary passes | 151.2 | 138.2 |
| Guarded searches | 390.5 | 365.0 |
| Joint selection | 27.9 | 102.0 |
| Writing and validation | 11.4 | 11.6 |
| Total including overhead | 1601.2 | 1401.6 |

Integer fitting plus regional selection fell from 899.5 to 664.0 seconds
(26.2%). The batch saved 199.7 seconds (12.5%). Guarded
searches fell from 280 to 265. The observed timing also reflects
differences in search difficulty and system load. In particular,
the additional 43 CSDs with seed 4102 under proportional reconciliation
took 86.3 seconds for joint selection alone. The resulting selection
used the full squared-usage allowance of 35,872.

#### Household reuse and composition

Each entry compares three routine fits with selective fitting. Reuse
counts each additional municipality using a candidate ID once. Within
counts additional copies in the same municipality. Degree gaps compare
adults in seven-person owner households to the fractional reference in
percentage points.

| CSDs | Seed | Reconciliation | Cross-area uses | Within | Degree gap |
|---|---|---|---:|---:|---:|
| 51 | 4101 | Proportional | 14,268 → 13,016 | 568 → 573 | 0.151 → 0.001 |
| 51 | 4101 | Even | 13,455 → 13,334 | 558 → 557 | 0.019 → 0.032 |
| 51 | 4102 | Proportional | 14,209 → 12,814 | 585 → 565 | 0.026 → 0.022 |
| 51 | 4102 | Even | 14,294 → 12,900 | 573 → 575 | 0.001 → 0.107 |
| 43 | 4101 | Proportional | 4,070 → 3,839 | 5 → 7 | 0.010 → 0.005 |
| 43 | 4101 | Even | 4,120 → 4,022 | 4 → 8 | 0.001 → 0.004 |
| 43 | 4102 | Proportional | 4,184 → 3,609 | 6 → 11 | 0.004 → 0.009 |
| 43 | 4102 | Even | 4,219 → 3,738 | 10 → 7 | 0.001 → 0.012 |

Across the eight separate populations, cross-area uses went from
72,819 to 67,272 (7.6% fewer). Reuse fell in all eight runs.
Much of that difference was present before exchanges, when the counts
were 89,871 and 83,124. Within-municipality repeats fell from 2,309 to
2,303 in aggregate. All adjusted cells matched
exactly. Summed absolute differences against published mother-tongue
counts stayed at 420 for the original 51 and 180 for the additional
43 in each run. Both paths reached the nearest regional seven-person
owner count. The following gaps are unweighted means across the eight
populations.

| Absolute gap | Three fits | Selective |
|---|---:|---:|
| Sum of municipal seven-person owner count gaps | 13.168 | 11.684 |
| Size-five degree share (pp) | 0.000 | 0.001 |
| Size-six degree share (pp) | 0.001 | 0.015 |
| Size-seven degree share (pp) | 0.027 | 0.024 |

#### Local stability

Mean absolute changes give each municipality case equal weight. The
first two columns compare the final households to that run’s regional
selection before exchanges. All 376 cases in each path passed all eight
limits. The last column compares the two final populations directly.

| Measure | Three fits | Selective | Between outputs |
|---|---:|---:|---:|
| Reported income ($) | 125.579 | 132.159 | 812.145 |
| Reported dwelling value ($) | 1,106.273 | 982.430 | 4,826.387 |
| Monthly shelter cost ($) | 2.294 | 2.404 | 12.623 |
| Value distribution (TV %) | 1.353 | 1.266 | 7.051 |
| Shelter distribution (TV %) | 1.076 | 1.078 | 4.789 |
| Mortgage share (pp) | 0.116 | 0.132 | 0.859 |
| Income coverage (pp) | 0.008 | 0.016 | 0.164 |
| Value coverage (pp) | 0.000 | 0.000 | 0.004 |

Only 173 of 376 cases began exchanges with identical households.
In 238 cases the direct difference between outputs exceeded at least
one exchange tolerance, including 42 cases with the
same starting households. Those tolerances govern exchanges within a
run. They do not constrain which initial fit wins. Even the two routine
alternatives reproduced the earlier households exactly in only
315 count fits and 313 combined fits. These comparisons
cannot isolate the effect of removing a routine fit from solver variability
or changing copy availability.

**Decision.** Keep selective fitting experimental. Retain three fits
as the reference and both full preliminary passes. Before changing
defaults, repeat the comparison with fixed municipal alternatives and
check income and housing against independent local data. If a feasible
regional selection cannot be verified, expand the alternatives or retain
the verified reference result. Never loosen a limit to recover speed.

Local files under `runs/mt-review/expanded/` include the pairwise
screens and routine fits in `dual/`, the original batch in `wall/` and
the final `repair/` comparison with `timings.csv`, `results.csv`,
`overlap.csv`, `drift.csv` and `comparison.html`.

### Joint selection with fewer possible uses

The additional 43 municipalities under seed 4102 and proportional
reconciliation took 86.25 seconds for joint selection. Replaying
the same options with solver logging took 88.04 seconds. The solver
visited 2,490 branch-and-bound nodes. The selected households used
the entire concentration allowance of 35,872. The solver had to find
a feasible combination and prove that none scored better.

The original model counted options containing a household ID when
allocating successive usage levels. If three options in one municipality
and two in another contain the same ID, they can contribute at most
two variable uses. The model selects exactly one option per municipality
and repeated local copies are fixed in advance. Count distinct
municipalities per pattern and stop at the remaining copy allowance.
All feasible household selections keep their original cost. The removed
levels could only replace cheaper levels for the same number of uses.

This reduced the slow model from 8,902 to 4,059 variables, with the
same 226 binary decisions. Its initial LP bound was unchanged, but
the solver visited only 37 nodes. Smaller models alone did not predict
performance. Charging the first use directly took 84 seconds, shifting
those costs took 40 and grouping two-area overlaps took 95 in exploratory
runs that overlapped other work. Retain the simpler distinct-area bound.

#### Paired replay

Use the selective integer fits and both full preliminary passes. Hold
the inputs through guarded search fixed. Rebuild the nine options per
area from the same three processing orders. Check the selected rows
against the saved menus. Keep the original concentration ceilings,
eight-copy limit, zero relative solver gap and 150-second pilot time
limit. Run four regional workers with one solver thread each. Repeat
linked output, recounts and validation. The table shows solver wall
time per case, excluding menu preparation. Cross-area uses and squared
usage are identical in both columns.

| CSDs | Seed | Reconciliation | Original (s) | Optimized (s) | Cross-area uses | Squared usage | Ceiling |
|---|---|---|---:|---:|---:|---:|---:|
| 51 | 4101 | Proportional | 6.40 | 3.55 | 13,016 | 92,700 | 92,708 |
| 51 | 4101 | Even | 22.27 | 6.06 | 13,334 | 93,284 | 93,286 |
| 51 | 4102 | Proportional | 34.43 | 9.24 | 12,814 | 91,568 | 91,722 |
| 51 | 4102 | Even | 0.24 | 0.11 | 12,900 | 90,600 | 90,622 |
| 43 | 4101 | Proportional | 6.44 | 2.10 | 3,839 | 36,286 | 36,396 |
| 43 | 4101 | Even | 5.68 | 3.18 | 4,022 | 36,604 | 36,680 |
| 43 | 4102 | Proportional | 86.25 | 20.17 | 3,609 | 35,872 | 35,872 |
| 43 | 4102 | Even | 9.70 | 3.60 | 3,738 | 35,804 | 35,808 |

With parallel execution, menu preparation and selection went from
102.0 to 30.0 seconds (70.6% less time).
The first optimized replay took 30.4 seconds for this stage. Both
optimized replays agreed on all reported fit and reuse measures.
Replacing the joint and validation stages in the previous batch
gives an estimated 1,329.6 seconds compared
with 1,401.6 seconds. Earlier stages use their previous measured times.

All eight runs reached proven optima. Across the eight populations
there were still 67,272 cross-area uses and 2,303 within-area repeats.
Adjusted counts matched exactly and published residuals stayed at
420 and 180 per population in the respective cohorts. Both paths
preserved the large households and every local exchange limit.

Equal scores allowed different households in 76 of 376 municipal
cases. Even direct comparisons between final outputs stayed within all
eight exchange tolerances. The first two columns measure mean absolute
change from the shared starting selection. The last column measures
mean absolute differences between outputs, including unchanged areas.

| Measure | Original | Optimized | Between outputs |
|---|---:|---:|---:|
| Reported income ($) | 132.159 | 131.030 | 8.874 |
| Reported dwelling value ($) | 982.430 | 996.436 | 70.478 |
| Monthly shelter cost ($) | 2.404 | 2.442 | 0.219 |
| Value distribution (TV %) | 1.266 | 1.283 | 0.050 |
| Shelter distribution (TV %) | 1.078 | 1.087 | 0.051 |
| Mortgage share (pp) | 0.132 | 0.134 | 0.019 |
| Income coverage (pp) | 0.016 | 0.016 | 0.001 |
| Value coverage (pp) | 0.000 | 0.000 | 0.000 |

Keep this change in the offline pilot. The earlier question about
local accuracy when changing integer fits remains open. Local solver
logs, timings, case results, drift and the interactive comparison are
under `runs/mt-review/expanded/jointbench/`.

### Faster bounded fitting and paired replacement searches

#### Changes and safeguards

The earlier integer fits spent about 5,604 aggregate worker seconds
in 761 calls. The pilot minimizes a cost that can be negative, including
a reward for distinct control profiles. The new preliminary solve uses
the same complete candidate shortlist, constraints and objective for
the linear relaxation. It can fix most binary copy decisions near
zero or one while keeping all fractional choices, continuous auxiliaries
and up to 180 choices from each endpoint free. Use a deterministic
sample with seed 4307.

Allow four seconds for the relaxation and three for the smaller integer
problem. Check the incumbent before and after rounding binary columns.
For minimization with candidate cost C and full relaxation lower bound
L, require `0 <= C - L <= 0.04 * abs(C)`. Recheck the bounds, all
original constraints, realized controls, remaining copies and adult
shares. A failed screen calls the original integer solver with its full
budget. The four percent test applies to accepting the shortcut.
The original solver can still return a feasible incumbent at its time
limit. Such a result carries no guarantee of a four percent gap.

The final batch requested 752 routine fits and two retries. Of 754
attempts, 614 passed the shortcut and 140 ran the original solver.
The relaxation, smaller integer problem and fallback stages used about
430, 810 and 1,244 aggregate worker seconds respectively. Fifteen
returned fits had time-limit status. The combined alternative for
2417060 in the additional cohort under seed 4101 and even reconciliation
was infeasible in three attempts given the remaining copies. Its verified
count alternative fit within the copy limit and filled both slots.
No area was omitted. Regional selection requested 47 additional
alternatives. Of those, 45 succeeded. No seven-person degree gap
exceeded the 0.15 percentage point repair trigger after selection.

For guarded exchanges, the same restriction trial returned no incumbent
in 63 short searches on a 21-case screen with a 1.3-second restricted solve. Keep both signed and direct
formulations instead. Retain the two initial signed attempts with and
without presolve (2.88 and 2.72 seconds). Omit the final penalized signed
retry. Run a separate direct search for up to 5.6 seconds. Equal household
totals imply that increases across housing categories sum to half the
absolute change. Counting only increases halves the direct distribution
constraints. Double the penalty per unit and halve the allowance, then
verify both full distributions explicitly.

This trades search time for potentially fewer feasible alternatives.
The solver gap setting remains five percent for proposals. Screen even
time-limited incumbents against all original limits. The two full
preliminary passes, the 25-ID trigger, three processing orders and exact
regional selection remain in use. Enforce the tightest of the previous
three-fit ceiling, the previous selective ceiling and the new order
ceiling. A failed concentration check permits additional screened
proposals only. It never increases the ceiling.

If the regional menu cannot meet the ceiling, first select a
lower-concentration starting combination and swap eligible IDs with the
same controls into less-used slots. If needed, optimize subsets of
shared households in increasing size order, beginning with one-person
households. The subset solve replaces only once-used local IDs with
positive-weight unused candidates. Measure all cumulative changes
from the pre-exchange selection. Recheck all limits, then select
jointly under the original ceiling. After validation, try one more
one-person pass in all eight populations. Keep the previous selection
available and use its realized squared usage as the new maximum.
Validate the linked outputs again.

#### Timing sensitivity

An initial continuous run took 17:42. A benchmark wrapper applied the
150-second joint budget to a local recovery intended for 1.75 seconds.
Fixing that scope and replaying the joint stage and validation gave a
sum of 15:23 with 68,040 cross-area uses. The extra one-person pass and
second validation brought the sum to 15:54 with 66,149 uses. Those
replays overlapped other work. They motivated the following fresh
continuous run. They do not contribute to its timings.

#### Timed batch

Start with fresh candidate draws from the existing models. Use the
same two seeds, two Québec cohorts and two reconciliation methods.
Include model inputs, CLI calibration with swaps, target preparation,
integer and regional decisions, replacements, joint selection, writing,
recounting and validating linked files. Keep the earlier parallelism
and time the new batch continuously. The reference combines the
previously timed stages including the smaller joint model. A separate
interrupted calibration attempt during low disk space and exploratory
solver trials are excluded. Record elapsed time by stage, solver timings for integer fits and
guarded searches, and CPU profiles for the preliminary passes.
The joint timing includes recovery and final refinement. The output row
includes both validation passes. Times are in seconds.

| Stage | Reference (s) | With final pass (s) |
|---|---:|---:|
| Draw | 12.20 | 11.80 |
| Features | 5.34 | 5.39 |
| Calibration and swaps | 100.15 | 92.28 |
| Regional targets | 2.57 | 2.60 |
| Routine integer fits | 587.37 | 275.16 |
| Regional selection and extra fits | 76.67 | 40.70 |
| First preliminary pass | 66.30 | 69.08 |
| Second preliminary pass | 71.90 | 75.78 |
| Guarded searches | 364.95 | 257.67 |
| Menus, joint selection and final pass | 29.96 | 116.11 |
| Output and validation | 11.65 | 24.45 |
| Total including overhead | 1329.62 | 972.28 |

Total elapsed time fell by 357.3 seconds (26.9%).
Both preliminary passes together took 144.9 seconds.
The regenerated candidates matched byte for byte. All 376 sets of
adjusted targets, fractional weights and swap results matched exactly.

The following search times are sums across workers. Both attempts
can contribute a proposal for one municipality. Counts of nonzero
proposals precede the final local screen and joint choice.

| Guarded searches | Cases | Signed (s) | Direct (s) | Seconds per case | Signed changes | Direct changes | Neither changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Reference | 265 | 1706.7 | 1847.1 | 13.41 | 94 | 79 | 135 |
| With final pass | 258 | 1240.6 | 1284.3 | 9.79 | 87 | 67 | 148 |

The new batch had 184 final signed attempts and
203 direct attempts reach a time limit. A timeout
without a usable proposal does not establish infeasibility.

Seven of eight menus initially missed the concentration limit.
Recovery needed one-person exchanges in five cases and extended to
two-person households in three of those. Joint selection with recovery
took 90.0 seconds. The additional 43 municipalities and the original
51 behaved differently. In the original cohort, even reconciliation
under seed 4102 took 67.4 seconds for selection including recovery.
Routine fitting and the guarded searches still accounted for 55% of
the final elapsed time.

The first validated output at 15:34 had 68,216 cross-area uses. The
final one-person pass and revalidation took another 38.8 seconds and
removed 1,227 of those uses. Mean local income drift went from $131
to $139 during this step. Mean dwelling value drift rose from $1,143
to $1,234 and shelter cost drift went from $2.65 to $2.76.

#### Household selection and drift

All eight outputs passed the linked-file checks and matched every
adjusted cell. Published mother-tongue residuals remained 420 and 180
for the original and additional regions respectively. The regional
seven-person owner totals matched the nearest fractional counts.
The table compares additional uses of the same ID across municipalities
and repeats within a municipality. The last two columns show the new
squared usage and the enforced ceiling.

| CSDs | Seed | Reconciliation | Cross-area uses | Within-area repeats | Squared usage | Ceiling |
|---|---|---|---:|---:|---:|---:|
| 51 | 4101 | Proportional | 13,016 → 13,282 | 573 → 569 | 92,384 | 92,708 |
| 51 | 4101 | Even | 13,334 → 13,374 | 557 → 561 | 92,880 | 93,286 |
| 51 | 4102 | Proportional | 12,814 → 13,028 | 565 → 582 | 91,646 | 91,722 |
| 51 | 4102 | Even | 12,900 → 12,892 | 575 → 582 | 90,592 | 90,622 |
| 43 | 4101 | Proportional | 3,839 → 3,653 | 7 → 11 | 35,546 | 36,396 |
| 43 | 4101 | Even | 4,022 → 3,518 | 8 → 9 | 35,164 | 36,112 |
| 43 | 4102 | Proportional | 3,609 → 3,553 | 11 → 5 | 35,488 | 35,872 |
| 43 | 4102 | Even | 3,738 → 3,689 | 7 → 9 | 35,628 | 35,808 |

Totals sum separate populations. Profile and effective counts are
computed separately for each population and then summed. Degree
gaps use percentage points and are averaged across the eight runs.

| Measure | Reference | With final pass |
|---|---:|---:|
| Cross-area uses before exchanges | 83,124 | 84,132 |
| Cross-area uses after exchanges | 67,272 | 66,989 |
| Within-area repeats | 2,303 | 2,328 |
| Distinct household profiles | 250,685 | 250,942 |
| Effective count | 202,700 | 204,433 |
| Size-five degree gap | 0.001 | 0.003 |
| Size-six degree gap | 0.015 | 0.014 |
| Size-seven degree gap | 0.024 | 0.023 |
| Sum of local seven-person count gaps, mean | 11.684 | 11.844 |

Local changes are mean absolute differences over 376 municipality
cases. The first two columns compare exchanges against each run’s
own regional selection. The final column compares outputs directly.

| Measure | Reference | With final pass | Between outputs |
|---|---:|---:|---:|
| Reported income ($) | 131.030 | 138.990 | 1,246.518 |
| Reported dwelling value ($) | 996.436 | 1,233.519 | 8,315.783 |
| Monthly shelter cost ($) | 2.442 | 2.763 | 20.726 |
| Value distribution (TV %) | 1.283 | 1.468 | 11.368 |
| Shelter distribution (TV %) | 1.087 | 1.184 | 7.514 |
| Mortgage share (pp) | 0.134 | 0.135 | 1.392 |
| Income coverage (pp) | 0.016 | 0.008 | 0.259 |
| Value coverage (pp) | 0.000 | 0.000 | 0.011 |

Every exchange passed all eight local limits. Applying those same
thresholds descriptively to the two final outputs shows 365
cases above at least one threshold. Changing the initial integer fit
changes the local reference. These comparisons measure stability.
Independent observations are still needed to assess local accuracy.

**Decision.** Keep these changes in the pilot. Cross-area uses
increased by 512 in the original cohort and fell by 795 in the
additional cohort. The net reduction of 283 is smaller than the
variation between the replay and the continuous run. The timings
support a speed improvement. They do not establish a general diversity
improvement. Before adoption, compare the two replacement budgets on
identical integer fits and test drift against independent local data.

The local benchmark directory `runs/mt-review/expanded/sprint/` contains
stage and solver logs, preliminary CPU profiles and validation reports. The `compare-finish/` directory contains
`timings.csv`, `results.csv`, `drift.csv`, `changes.csv` and
`comparison.html`.

### Paired guarded searches on identical starting households

Freeze the 376 regional selections from the 16:12 run. Reuse the exact
candidate order, positive weights, both preliminary passes and their
258 triggered searches. Use the 51 original and 43 additional Québec
municipalities separately, seeds 4101 and 4102, and both proportional
and even reconciliation. This isolates replacement behaviour from the
large effects of refitting the initial integer households.

- **Original.** Allow eight seconds each for the signed and direct
  searches. Use the three signed attempts and two-sided housing penalty.
- **Shorter.** Use the saved 5.6-second signed and 5.6-second direct
  searches from the continuous run. The shorter path also uses a
  one-sided housing penalty and omits the third signed retry. This
  compares the two strategies as implemented. It cannot attribute
  every difference to the time budget alone.

Both paths use ten search workers, the same trigger, controls and
candidate ranking. Rebuild the menus for all three processing orders,
then impose the lower of the two paths’ concentration ceilings in each
region. Keep all earlier ceilings too. This tightened two of the shorter
path’s ceilings. Recheck the adjusted counts, published residuals, adult
composition, positive weights, large households, unchanged in-area
repeat counts, eight-copy limits for IDs and profiles, and linked-file
validation. Preserve all eight local limits from the original selection
through every exchange. Require a proven joint optimum over the
available choices.

#### Guarded proposals

| Search | Seconds elapsed | Mean worker seconds per case | Signed changes | Direct changes | Neither |
|---|---:|---:|---:|---:|---:|
| Original | 356.26 | 13.44 | 106 | 65 | 138 |
| Shorter | 257.67 | 9.79 | 87 | 67 | 148 |

Counts refer to changed proposals before joint selection. Both paths
found changes in 96 cases, only the original in 24, only the shorter
in 14 and neither in 124. A failed attempt to find a change within
budget does not establish infeasibility.

#### Recovery and housing experiments

Reuse each set of guarded proposals for two recovery schedules.
Standard recovery tries eligible households of up to one, two and
four persons with up to 1.75 seconds per municipality per step.
Screened recovery first tries one-person households for 0.35 seconds
and up to two persons for 0.55 seconds. If necessary, run the complete
standard schedule from the improved selection. Stop once the ceiling
is met. Each approved move reduces squared usage without reducing
distinct IDs. The final one-person refinement and validation remain
in both paths.

Separately, after refinement, consider replacing a globally unique
small household with an unused positive-weight household with identical
contributions to every control, adult and child composition, reporting
and mortgage indicators. Among eligible pairs, prefer the greatest
combined reduction in mean value, shelter cost and distribution changes,
each scaled by its limit. Require at least one housing improvement
and no increase in any of the eight local drift measures. Update the
regional usage after each municipality in stable CSD order. Check
the exact histogram of regional copy counts and validate linked output
again. This greedy step makes no claim of a global optimum for drift.

The fifth path uses the shorter guarded proposals. When squared
usage after the initial repair exceeds the ceiling by more than 1%,
try households of up to two people in the five highest-priority
municipalities first, allowing 1.75 seconds each. Rank by excess
copies of eligible shared IDs. Run the full standard schedule if
still needed. The threshold and shortlist are exploratory choices
based on this cohort.

#### Timings and diversity

The measured interval starts with guarded searches and ends with the
one-person pass and both linked checks. Totals sum stage times. Guarded
searches ran once per strategy. Replays reuse their saved proposals.
Earlier generation, calibration, integer fitting and preliminary
exchanges are common and excluded. Joint wall time includes menu
construction, any recovery and the final joint choice. Recovery seconds
are summed across concurrent regional workers from initial infeasibility
through the successful re-solve. They overlap in wall time.

| Path | Recoveries | Recovery worker s | Joint wall s | Total s | Cross-area uses | Distinct profiles |
|---|---:|---:|---:|---:|---:|---:|
| Original | 6 | 110.7 | 73.4 | 478.8 | 66,944 | 250,986 |
| Shorter | 8 | 151.2 | 88.7 | 394.6 | 66,981 | 250,949 |
| Original + screen | 6 | 268.6 | 165.1 | 569.9 | 66,811 | 251,119 |
| Shorter + screen | 8 | 300.3 | 147.2 | 452.1 | 66,841 | 251,089 |
| Shorter + two first | 8 | 141.1 | 72.3 | 377.2 | 66,975 | 250,955 |

With standard recovery, the shorter search saved 84.1 seconds after
including recovery and validation. It added 37 cross-area uses. These
are sums across eight separate populations. The original search needed
less recovery time, particularly in the original 51 municipalities with
seed 4102 and even reconciliation.

| CSDs | Seed | Reconciliation | Ceiling | Original | Shorter | Original + screen | Shorter + screen | Shorter + two first |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 51 | 4101 | Proportional | 92,708 | 13,316 | 13,282 | 13,265 | 13,357 | 13,316 |
| 51 | 4101 | Even | 93,286 | 13,379 | 13,374 | 13,379 | 13,374 | 13,374 |
| 51 | 4102 | Proportional | 91,722 | 13,219 | 13,028 | 13,209 | 13,022 | 13,028 |
| 51 | 4102 | Even | 90,622 | 12,947 | 12,892 | 12,903 | 12,875 | 12,907 |
| 43 | 4101 | Proportional | 36,308 | 3,591 | 3,625 | 3,591 | 3,640 | 3,630 |
| 43 | 4101 | Even | 36,040 | 3,503 | 3,544 | 3,503 | 3,544 | 3,544 |
| 43 | 4102 | Proportional | 35,872 | 3,553 | 3,547 | 3,528 | 3,467 | 3,553 |
| 43 | 4102 | Even | 35,808 | 3,436 | 3,689 | 3,433 | 3,562 | 3,623 |

The last five columns count cross-area uses. All paths kept 2,328
within-area repeats in total. Adjusted cells matched exactly. The
published mother-tongue residuals remained 420 in each original
population and 180 in each additional population.

#### Local drift

Report mean absolute change from the same initial selection. Weight
each municipality case equally. Arrows show the effect of the final
control-equivalent housing matches. TV denotes total variation.

| Path | Income ($) | Value ($) | Shelter ($/month) | Value TV (%) | Shelter TV (%) |
|---|---:|---:|---:|---:|---:|
| Original | 137.09 → 114.00 | 1,284.55 → 1,181.59 | 2.88 → 1.25 | 1.488 → 1.477 | 1.201 → 1.110 |
| Shorter | 144.76 → 119.53 | 1,238.49 → 1,144.64 | 2.80 → 1.18 | 1.481 → 1.473 | 1.180 → 1.088 |
| Original + screen | 142.42 → 116.74 | 1,305.00 → 1,201.53 | 2.88 → 1.26 | 1.540 → 1.531 | 1.245 → 1.149 |
| Shorter + screen | 153.63 → 127.66 | 1,318.95 → 1,211.84 | 2.89 → 1.23 | 1.545 → 1.538 | 1.227 → 1.134 |
| Shorter + two first | 141.21 → 114.33 | 1,223.07 → 1,114.02 | 2.79 → 1.19 | 1.448 → 1.440 | 1.172 → 1.078 |

| Path | Households exchanged | Municipal cases improved | Match wall s | Recheck s | Total including matches (s) |
|---|---:|---:|---:|---:|---:|
| Original | 984 | 258 | 1.6 | 10.8 | 491.2 |
| Shorter | 976 | 257 | 1.6 | 10.8 | 407.1 |
| Original + screen | 1,013 | 258 | 1.6 | 10.8 | 582.2 |
| Shorter + screen | 992 | 256 | 1.6 | 10.8 | 464.5 |
| Shorter + two first | 982 | 256 | 1.6 | 10.8 | 389.6 |

**Decision.** Keep standard recovery as the default. The brief screen
increased joint time under both search strategies. With the shorter
search it required 645 local solves instead of 215. Trying up to two
people first for large gaps reduced recovery from 151.2 to 141.1
worker seconds and joint wall time from 88.7 to 72.3 seconds.
For the original 51 municipalities with seed 4102 and even
reconciliation, recovery fell from 67.3 to 49.8 seconds. For the
additional 43 with the same seed and proportional reconciliation,
it rose from 9.2 to 21.5 seconds. One timing per strategy, concurrent
work and time-limited searches make the size of the gain uncertain.
The fifth run overlapped with analysis of the first four.

Carry the shorter search, targeted two-person recovery and final
housing pass forward for independent testing. Compared with original
standard recovery without housing matches, this combination took
about 390 instead of 479 seconds and added 31 cross-area uses.
With housing matches on both shorter paths, trying two people first
gave lower dwelling-value drift and slightly higher shelter-cost
drift. The housing pass preserved ID frequencies as a histogram.
Individual IDs changed and counts of distinct household profiles
could change slightly. Reduced drift measures stability against the
initial integer households. Independent observed data are still
needed to assess local accuracy.

The local directory `runs/mt-review/expanded/paired/` contains
`comparison.html`, `cases.csv`, `timing.csv`, `drift.csv` and
`guards.csv`. The replay directories are `same`, `quick`,
`extended` and `early`.

The net increase of 31 hides 236 fewer uses across the original
51 and 267 more across the additional 43. The final housing pass
in this path increased the summed distinct profile count by two,
from 250,955 to 250,957. No municipal drift measure increased during
that pass.

### Held-out housing and income benchmarks in 94 Québec CSDs

Use municipal estimates from the [2021 Census Profile, product
98-401-X2021006](https://www150.statcan.gc.ca/n1/en/catalogue/98-401-X2021006).
Read the Québec file in the previously verified complete archive.
Match on seven-digit CSD code, 2021, Census subdivision, total column
and characteristic ID. Use the 25% sample rows. None of these five
estimates entered calibration, integer fitting, recovery or housing
matching. The Profile and hierarchical PUMF both derive from the 2021
Census. This checks held-out municipal outcomes, with no claim of
independent sampling or new geography.

| Measure | Base row | Estimate row | Synthetic comparison |
|---|---:|---:|---|
| Personal income | 127 | 128 | Mean total 2020 income among private-household recipients aged 15+, including negative amounts, excluding zero and special codes |
| Dwelling value | 1482 | 1489 | Mean owner-estimated value among reporting owners |
| Monthly owner cost | 1482 | 1487 | Mean shelter cost among owners |
| Monthly renter cost | 1490 | 1495 | Mean shelter cost for tenure code 2 |
| Mortgage | 1482 | 1483 | Percentage of reporting owners with a mortgage |

Follow the 2021 hierarchical PUMF user guide, fields 94, 99 and
101, the nonzero income example and disclosure tables 1A and 1B.
Count a household once for housing and an eligible person once for
income. Exclude 88888888 and 99999999 from income and value, and
retain valid zero shelter costs. The income denominator differs from
the local stability check, which uses all known amounts including
zeros. Rounding and top coding affect the comparisons. The Profile
restricts housing to non-farm, non-reserve dwellings. The synthetic
fields cannot reconstruct all exclusions. Tenure code 2 also includes
government or band-provided dwellings. Profile row 1496 is zero in
all 94 CSDs, subject to rounding. Treat housing as an approximate
comparison. Only 91 CSDs have a published tenant mean. Exclude
2431105 (suppressed), 2471125 and 2490017 (not applicable) from
that measure alone. Do not substitute zero.

#### Design and safeguards

Score the earlier runs for seeds 4101 and 4102 first. Use seeds 4201
and 4202 for replication with the same trained models and municipal
controls. Each seed supplies a new 91,269-household pool. As before,
process the 51 original and 43 additional CSDs as separate regions
with both proportional and even reconciliation. Each seed and method
covers 80,070 households and 185,195 people. Reuse statistics count
within each regional population separately. They do not measure reuse
across the boundary between cohorts.

All 376 new fractional fits converged. For seed 4201, Low succeeded
on retry. Hudson required widening the integer shortlist from 4,000
to 8,000 ranked candidates and the per-control supplement from 100
to 400. Both objective variants then succeeded under both methods
with unchanged constraints. Include the failed batch and 18.3 seconds
of recovery in both totals. Regional selection matched all eight
rounded seven-person owner-household targets.

Compare the original strategy with standard recovery against shorter
searches, targeted two-person recovery and the final housing pass.
Freeze the regional fits and both preliminary passes. The same 279
cases triggered both searches. Use the lower squared-usage ceiling
across both strategies and all three processing orders for each
new population. These seeds have no earlier reviewed ceilings.
Keep the original local limits, exact adjusted control counts, adult
composition constraints, positive weights, large households, local
repeat counts and eight-copy limits for IDs and profiles. Recount
the linked files and compare their five estimates with an independent
calculation on the selected candidate counts.

Report mean absolute error (MAE) against observed CSD estimates.
Compute absolute errors before averaging over seeds and methods.
Each municipality receives equal weight. Bias is synthetic minus
observed. Currency is nominal dollars and mortgage errors are
percentage points. Multiple runs of one municipality share one
observed benchmark.

#### Observed errors

On the earlier seeds the optimized path had an income MAE of
$10,587 and a dwelling-value MAE of $94,903. The original path
had errors of $10,570 and $94,744 respectively. The next table
reports the new seeds only. Pool assigns every CSD the same mean
from the unweighted candidate pool for that seed. Start is the
regional integer selection before exchange. Targeted includes
shorter searches and targeted recovery before housing matches.

| MAE | Pool | Fractional | Start | Original | Targeted | Optimized |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Income | 8,175.55 | 10,650.44 | 10,551.49 | 10,544.14 | 10,545.19 | 10,547.35 |
| Dwelling value | 114,838.93 | 93,312.02 | 92,346.45 | 92,169.65 | 92,100.97 | 92,150.85 |
| Owner cost | 240.70 | 186.76 | 186.60 | 186.27 | 186.00 | 186.06 |
| Renter cost | 214.13 | 175.71 | 195.49 | 195.50 | 195.75 | 196.94 |
| Mortgage | 6.78 | 5.44 | 6.07 | 6.07 | 6.08 | 6.08 |

The next table compares optimized estimates with observed values.
Weighted MAE uses the published recipient, owner or tenant count.
For the last two columns, first average the four synthetic estimates
in each CSD, then compare the between-CSD standard deviations (SD).

| Measure | Observed mean | Optimized mean | Bias | Weighted MAE | Observed SD | Synthetic SD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Income | 48,732.55 | 56,443.23 | 7,710.68 | 10,151.93 | 9,353.94 | 2,092.55 |
| Dwelling value | 296,679.79 | 351,978.20 | 55,298.41 | 93,592.33 | 107,720.87 | 25,715.34 |
| Owner cost | 968.53 | 1,094.87 | 126.34 | 184.61 | 215.30 | 83.22 |
| Renter cost | 721.41 | 860.58 | 139.18 | 171.33 | 208.78 | 69.93 |
| Mortgage | 58.75 | 58.98 | 0.23 | 5.48 | 8.48 | 3.84 |

Change in MAE from original to optimized by seed and reconciliation.
Negative values indicate improved agreement. The final column isolates
the effect of adding the housing pass to the targeted strategy across
both seeds and methods.

| Measure | 4201 proportional | 4201 even | 4202 proportional | 4202 even | Housing pass alone |
| --- | ---: | ---: | ---: | ---: | ---: |
| Income | 11.30 | 18.10 | -2.05 | -14.51 | 2.16 |
| Dwelling value | 31.29 | -28.16 | 79.16 | -157.51 | 49.88 |
| Owner cost | -0.27 | -0.18 | -0.04 | -0.37 | 0.06 |
| Renter cost | 1.58 | 0.20 | 2.01 | 1.95 | 1.18 |
| Mortgage | 0.004 | 0.015 | 0.005 | -0.002 | 0.000 |

#### Runtime and reuse

Sum measured wall times for each path, counting common stages once per
path. Each column covers eight regional populations. Include linked
checks, including recomputation of synthetic benchmark measures.
Exclude the separate comparison-only ceiling measurement, Profile
extraction, reporting and time between launches. These are single
measurements with time-limited solvers.

| Stage (seconds) | Original | Optimized |
| --- | ---: | ---: |
| Generation and features | 16.88 | 16.88 |
| Calibration and objectives | 92.68 | 92.68 |
| Integer fitting and retry | 313.95 | 313.95 |
| Regional selection | 85.29 | 85.29 |
| Preliminary passes | 146.51 | 146.51 |
| Guarded searches | 396.58 | 289.90 |
| Joint selection and recovery | 22.59 | 14.76 |
| One-person refinement | 21.01 | 21.97 |
| Housing matches | 0.00 | 1.67 |
| Output and validation | 22.36 | 33.99 |
| Guarded search through validation | 462.53 | 362.29 |
| Full path | 1,117.85 | 1,017.60 |

Cross-area uses count distinct CSD and candidate ID pairs minus
distinct IDs in the corresponding regional population.

| CSDs | Seed | Method | Ceiling | Original | Optimized | Change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 51 | 4201 | Proportional | 97058 | 13081 | 12992 | -89 |
| 51 | 4201 | Even | 93112 | 12245 | 12354 | 109 |
| 51 | 4202 | Proportional | 93222 | 13388 | 13447 | 59 |
| 51 | 4202 | Even | 93446 | 13443 | 13528 | 85 |
| 43 | 4201 | Proportional | 36278 | 3432 | 3521 | 89 |
| 43 | 4201 | Even | 35960 | 3497 | 3594 | 97 |
| 43 | 4202 | Proportional | 36478 | 3399 | 3520 | 121 |
| 43 | 4202 | Even | 36318 | 3547 | 3498 | -49 |

#### Local stability

Mean absolute changes relative to the frozen integer selections.
TV is total variation in percent and pp denotes percentage points.
These differences measure drift, separately from the errors above.

| Measure | Original | Targeted | Optimized |
| --- | ---: | ---: | ---: |
| Income ($) | 144.398 | 149.197 | 125.612 |
| Dwelling value ($) | 1,130.730 | 1,203.597 | 1,093.633 |
| Shelter cost ($/month) | 2.819 | 2.934 | 1.317 |
| Value TV (%) | 1.426 | 1.489 | 1.479 |
| Cost TV (%) | 1.156 | 1.203 | 1.109 |
| Mortgage (pp) | 0.121 | 0.133 | 0.133 |
| Income coverage (pp) | 0.012 | 0.013 | 0.013 |
| Value coverage (pp) | 0.000 | 0.000 | 0.000 |

| Seed | Reconciliation | Income drift ($) | Value drift ($) | Cost drift ($/month) |
|---|---|---:|---:|---:|
| 4201 | Proportional | 136.96 → 118.83 | 1,181.55 → 1,029.31 | 3.00 → 1.63 |
| 4201 | Even | 153.83 → 134.75 | 1,088.31 → 1,059.02 | 3.03 → 1.31 |
| 4202 | Proportional | 144.61 → 113.45 | 1,057.77 → 1,205.27 | 2.73 → 1.04 |
| 4202 | Even | 142.20 → 135.41 | 1,195.30 → 1,080.94 | 2.52 → 1.30 |

Arrows compare original and optimized across both cohorts. The
housing pass alone made 999 exchanges, improving 253 of 376 cases
without increasing any of the eight local drift measures or changing
the regional ID usage histograms. Compared with the original strategy,
value distribution drift and mortgage-share drift increased slightly.
For 4202 proportional, even the mean value drift increased.

#### Interpretation and next steps

- The shorter searches produced changes in 102 guarded cases against
  117 originally. The optimized path saved 100.2 seconds (9.0% of
  total stage time, 21.7% from guarded search onward). Three regional
  populations needed recovery, compared with none originally. Their
  gaps after initial repair were below 1%. The early two-person step
  never fired, so these seeds do not replicate its previous timing gain.
- Cross-area uses rose from 66,032 to 66,454 (+0.64%). The original
  cohort accounted for 164 extra uses and the additional cohort for
  258\. Summed distinct IDs fell from 251,441 to 251,019 and distinct
  profiles from 251,409 to 250,987. Within-area repeats stayed at
  2,807. All regional and local checks passed. All adjusted cells
  matched. Absolute published mother-tongue residuals remained 420
  per original population and 180 per additional population.
- The income and dwelling-value estimates varied too little between
  municipalities. Average income rose from $51,782 in the candidate
  pool to $56,572 during fractional fitting. Most of the final bias
  was present before exchanges. The comparison excluded 12,029 adult
  records with unavailable or inapplicable income codes in the optimized
  populations out of 615,300 adult records across the four runs.
- Monthly renter error increased under both methods and seeds.
  Restricting to the 48 CSDs with at least 100 published tenant
  households still gave a $2.02 increase in MAE. The housing pass
  alone increased renter MAE by $1.18 across all 91 comparable CSDs.
  Minimizing combined shelter drift can mask changes within tenure.

**Decision.** Keep the method experimental and retain the existing
defaults. Investigate geographic mixing in the candidate pool,
income shifts during fractional fitting and renter shifts during
integerization. Test separate owner and tenant drift checks before
adoption. If these Profile estimates inform new fitting targets,
reserve different observations for the next accuracy evaluation.

The local benchmark under `runs/mt-review/expanded/observed/` contains
`comparison.html`, `prior-paired.csv`, `new-paired.csv`, `baseline.csv`,
`timing.csv`, `reuse.csv` and `drift.csv`. The `fresh/` and `classic/`
directories contain the runs and linked validation reports.

### Donor geography, income weights and tenure-specific costs

Use the frozen 4201 and 4202 populations above, both reconciliations
and both cohorts. Each CSD counts equally. These are diagnostic
experiments on previously examined Profile outcomes. All comparisons
use the preceding denominators and suppression rules. No Profile
estimate enters the donor matching, calibration or replacement objective.

#### Geography of donors

The 2021 hierarchical PUMF distinguishes Montréal CMA (462) and
other Québec (999 within province 24). Use the geographic hierarchy
in [Statistics Canada table 98-10-0031-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810003101)
to match CSD codes under Montréal. Seven of the 94 match. The other
87 include urban and rural communities. The file cannot identify
individual municipalities as donor sources.

Hold household selections and reporting status fixed. Compare the
same matching procedure with donors from all Québec and with donors
from the corresponding region. Use the original Québec hierarchical
records. Their main weights are constant. Match recipients on age
(15–24, 25–34, 35–44, 45–54, 55+), gender, degree status,
employment and tenure. Match housing on tenure, mortgage status,
dwelling type and bedrooms capped at four. Count dwellings once.
Require at least ten donors in each region for the same cell.
For sparse cells remove employment, degree and then age and gender
in that order, or bedrooms, dwelling type and then mortgage status
for housing. Retain tenure throughout. Each measure averaged over
99% full matches. This threshold is a support check only.

Use 20 paired draws with replacement per generation seed, using the
same random quantiles in each donor comparison. Reuse each candidate's
draw across CSDs and reconciliations. Average absolute CSD errors
after scoring each replicate. The first column below is the existing
optimized output. Only the last two columns isolate donor geography.

| Mean absolute error ($) | Existing | Pooled draws | Regional draws | CSDs improving |
|---|---:|---:|---:|---:|
| Recipient income | 10,547 | 9,594 | 8,131 | 79/94 |
| Dwelling value | 92,151 | 101,318 | 64,731 | 71/94 |
| Monthly owner cost | 186.06 | 199.06 | 132.25 | 75/94 |
| Monthly renter cost | 196.94 | 198.25 | 140.19 | 76/91 |

Regional matching reduced aggregate error in all 20 repetitions
for each measure, and on average in both regions and all four
seed-method combinations. For dwelling value, MAE fell from $155,899
to $115,334 in the Montréal group and from $96,926 to $60,660 outside
it. Regional rounding and top coding also differ. The results include
those differences. Each outcome was drawn separately for diagnosis.
No replacement population was published. Joint household and person
relationships, donor repetition and disclosure need separate tests
before using these draws in generation.

#### Why fractional fitting raises income

Mean nonzero recipient income rose from $51,782 to $56,572.
The candidate pool averages were $57,931 among people in owner
households and $39,852 in tenant households. The share of recipients
in owner households rose from 66.0% to 86.9% on average. Holding
pool means fixed and applying the new shares accounts for $3,788
of the $4,790 rise (79%). Within-tenure changes at fitted shares
contributed another $849 for owners and $154 for tenants. Compute
this identity before averaging. A group with zero fitted recipients
contributes zero within-group change.

For sensitivity, refit partial sets of margins from uniform household
weights with the household total retained. Use the saved full weights
for the endpoint. Add the blocks in table order and in reverse.
Separately omit each block from the complete fit. All partial fits
met the 0.01 cell tolerance. The last two columns show full minus
omitted, so positive values mean higher income or higher error in
the full fit. Only the sequential columns add to the total shift.

| Block | Forward ($) | Reverse ($) | Mean effect ($) | MAE effect ($) |
|---|---:|---:|---:|---:|
| Household size | 791 | 9 | 9 | 6 |
| Tenure | 3,167 | -484 | -459 | -410 |
| Structure and condominium | -37 | 1,654 | 166 | 121 |
| Bedrooms, rooms and suitability | 84 | 1,409 | 27 | 12 |
| Construction period and repairs | -32 | -37 | -7 | -13 |
| Age and gender | 110 | 79 | 359 | 396 |
| Citizenship, immigration, generation and visible minority | 448 | 166 | 194 | 14 |
| Mother tongue | 258 | 1,994 | 258 | 43 |

Several margins shift weights toward owner households. The mix
decomposition does not identify a single causal control. Omitting
tenure raised income error in the full comparison. Keep the controls
and investigate the economic characteristics of the available donors.

#### Where renter costs shift

| Monthly MAE ($) | Fractional | CLI swap | Neutral integer fit | Bounded integer fit | Regional integer choice |
|---|---:|---:|---:|---:|---:|
| Owners | 186.76 | 188.77 | 188.07 | 187.68 | 186.60 |
| Renters | 175.71 | 176.52 | 191.92 | 194.01 | 195.49 |

These are alternative fits. The CLI swap alone shows little of the
rise. The two constrained fits already show most of it. From fractional
to regional integer selection, renter error rose by $25.49 in the
43 CSDs with fewer than 100 published tenant households and $14.66
in the remaining 48. Mean renter cost rose by $21.14 across the
91 CSDs. The average fraction below $600 fell from 24.2% to 22.9%.
These observations do not isolate the effect of any single integer
constraint.

Replay only the last housing pass from the same selected households.
The optional tenure guard preserves tenure and rejects each match
that increases either group's absolute mean cost drift or total
variation from the initial integer selection. Retain the original
pooled objective, all eight local checks and regional safeguards.
Compare drift wherever a synthetic group exists (376 owner and
372 tenant cases). Compare observed errors only where published
(376 owner and 364 tenant cases).

| Monthly measure ($) | Before pass | Pooled guard | With tenure guard |
|---|---:|---:|---:|
| Owner drift | 3.40 | 3.34 | 3.28 |
| Renter drift | 9.06 | 11.33 | 6.28 |
| Owner MAE | 186.00 | 186.06 | 186.04 |
| Renter MAE | 195.75 | 196.94 | 196.03 |

The pooled pass increased renter mean drift in 160 cases and
renter distribution drift in 161. Neither increased anywhere with
the additional guard. Renter MAE improved against pooled matching
in all four seed-method combinations but remained above the pre-pass
level. The guarded pass accepted 445 exchanges versus 999, preserved
the regional ID copy histograms and passed the linked and exact
control checks. It took 2.9 seconds plus 11.4 seconds for revalidation
during concurrent diagnostics. It prevents additional drift during
this pass. It does not impose a new absolute limit on earlier stages.

**Decision.** Keep defaults unchanged. Prioritize a joint regional
donor pilot with independent evaluation and a renter-cost diagnostic
during bounded integerization. Check the owner and tenant groups
separately at every stage. Keep the existing copy, composition and
control limits. The local working directory
`runs/mt-review/expanded/mixing/` includes `comparison.html`,
`paired.csv`, `income_effects.csv`, `decomposition.csv`, `integer.csv`,
`rent.csv` and `stages.csv`.

### Regional generation and bounded shelter costs on fresh municipalities

This offline 2021 Québec pilot used fresh seeds 4301 and 4302, each with
91,269 linked CART household candidates. For each destination, generate
economic attributes from the same PUMF region for households and members
(462 for Montréal CMA, 999 for the rest of Québec). This identifies neither
a particular municipality nor a common donor for all members.

- Draw shelter cost, dwelling value and condominium fees together. Match
  tenure, mortgage, condominium and subsidy status, dwelling type and
  bedrooms, dropping bedrooms then type if necessary. Preserve unavailable
  values for owner dwellings.
- Draw total and employment income together for recipients aged 15+.
  Match tenure, earnings availability, age band, gender, degree and
  employment, dropping employment then degree. Retain synthetic ranks
  within cells with randomized ties. Require ten donors for either draw.
  Insufficient support retained 50 and 42 original Montréal housing
  bundles respectively, none elsewhere and no eligible income bundles.
  Restore original household income pairs on adult profile collisions
  (2 and 3 households in Montréal, 6 and 5 elsewhere).
- Reuse fractional fits because the changed fields are outside the
  calibration margins. For each tenure separately, constrain the sum of
  selected monthly costs to the fractional mean times the exact tenure
  count, allowing $10 per household either way. We chose this tolerance
  before comparison. Empty groups contribute zero. Keep the eight-copy
  cap, positive support, seven-person owner allocation, adjusted margins
  and existing composition safeguards. Stop before replacement passes.

**Eligibility.** Screen 34 new municipalities with one positive language
category and revisit 20 earlier exclusions. Of these 54, 20 passed
fractional feasibility for both seeds. Clarendon still failed bounded
feasibility with all positive-weight candidates even without the cost
limits under both methods. Keep it excluded. The 19 new municipalities
outside Montréal have only the French category positive, so proportional
and even reconciliation give identical targets there. The seven Montréal
comparisons use previously studied locations with new draws.

All 108 fractional fits met the 0.01 tolerance. Each seed and method
retained 6,990 households and 15,405 people in new locations plus
12,465 households and 31,310 people in Montréal. All 104 protected
selections passed the bounds. Two Lorraine solves needed a retry with
unchanged safeguards. Linked validation, adult uniqueness, copy caps,
seven-person owner totals and adjusted control recounts passed.
Absolute residuals against published counts remained 130 in new
municipalities and 105 in Montréal per run after reconciliation.

**Held-out accuracy.** Use the preceding 2021 Profile benchmarks,
withheld from generation and fitting but drawn from the same Census.
Housing universes and top coding limit comparability. Average absolute
errors equally over available municipalities and the four seed-method
runs. Score original CART fields and pooled Québec rematching on the
same household IDs as regional generation. Only the protected column
reselects households under the extra constraints. Income is annual per
recipient, shelter costs monthly, and mortgage shares in percentage points.

| New municipalities (available) | Original | Pooled | Regional | Protected regional |
| --- | ---: | ---: | ---: | ---: |
| Income (16) | $12,968 | $12,933 | $10,929 | $11,003 |
| Dwelling value (19) | $164,945 | $189,725 | $103,740 | $105,742 |
| Owner cost (19) | $312.87 | $324.31 | $210.24 | $199.90 |
| Renter cost (16) | $255.44 | $261.58 | $190.96 | $202.38 |
| Mortgage (19) | 8.43 | 8.43 | 8.43 | 8.24 |

Three income observations were suppressed. Two renter observations
were suppressed and one was inapplicable. Protected estimates averaged
$11,003, $105,742, $196 and $202 too high respectively across the four
dollar measures. Observed means were $42,168, $170,789, $732 and $519.

| Montréal comparisons (7) | Original | Pooled | Regional | Protected regional |
| --- | ---: | ---: | ---: | ---: |
| Income | $9,812 | $9,796 | $9,048 | $9,296 |
| Dwelling value | $152,279 | $149,546 | $113,384 | $114,146 |
| Owner cost | $274.43 | $263.67 | $151.50 | $139.60 |
| Renter cost | $290.21 | $283.49 | $203.89 | $202.99 |
| Mortgage | 5.94 | 5.94 | 5.94 | 5.57 |

Montréal signed errors averaged −$3,675, −$17,742, −$14 and −$117.

**Stability.** Across 204 nonempty tenure groups, 171 exceeded $10
absolute movement from fractional means before protection and none
afterwards. The maximum protected movement was $9.99. New municipal
mean absolute movement fell from $22.42 to $5.27 for owners and $46.92
to $5.33 for tenants (18 municipalities with tenants). Montréal fell
from $20.09 to $7.72 and $54.41 to $5.97 respectively. Summed across
runs, cross-area reuse changed from 26 to 23 and within-area repeats
from 8 to 13 in new locations. Montréal changed from 214 to 217 and
2,245 to 2,244 respectively.

**Decision.** Keep this experimental. Regional matching reduced all four
monetary errors compared with pooled matching. Protecting fractional
costs improved stability but increased new-site renter error by $11.42.
Investigate differences within the rest of Québec and test fresh
mixed-language municipalities before generalizing. Local outputs in
`runs/mt-review/expanded/regional/` include `comparison.html`,
`errors.csv`, `usage.csv` and `summary.log`.

### Finer geography outside Montréal and non-financial checks

**Design.** The Québec hierarchical file supplies 41,978 person records
in Montréal CMA and 41,014 in the rest of Québec. The second code pools
many different places. It cannot identify a separate CART training
sample for each census division. Keep the provincial candidate pool and
test finer conditioning of the linked economic bundles before bounded
selection.

Use new seeds 4401 and 4402 and both proportional and even reconciliation.
Repeat the 19 single-positive-category municipalities alongside the 20
previously studied municipalities outside Montréal with four-category
diversity of at least 0.20 (one minus the sum of squared shares).
These include Potton, Low, Bury and Escuminac. Sixteen have different
targets under the two methods. These are fresh draws on known places.
Withhold their outcomes and exclude all earlier pilot municipalities
from the peer data. All comparisons use the same Census and are subject
to the earlier universe, sampling, rounding and disclosure caveats.

Compare three ways of drawing economic bundles for the same candidate IDs.

1. Use the rest-of-Québec donors as in the previous pilot.
1. Guide donor probabilities with municipal means from other places in
   the same household-count band (breaks at 250, 500, 1,000 and 2,500).
1. Combine those means with other municipalities in the same census
   division. Give the size estimate the weight of five municipalities
   for each measure, omitting unavailable observations separately.

The peer file contains 971 other CSDs, with 890 usable income estimates,
923 dwelling values, 924 owner costs and 829 renter costs. For each
donor pool, standardize the fields and solve for a regularized linear
adjustment toward the peer means (ridge 0.25). Exponentiate scores
clipped to ±1.5 and use the resulting probabilities within existing
matching cells. Retain complete economic bundles and the original
support rules. These are soft preferences. Do not constrain the fit
to an evaluation municipality's observed economic outcomes.

**Additional checks.** Compare the 15+ shares with Profile education
rows 1998–2008, labour force 2223–2226 and work activity 2231–2235.
Use the labour force as the unemployment denominator. Compare marital
status with rows 58–67 only in this cohort screened for equality
of the published all-person and private-household totals. Rounding
can mask small differences. Use rows 1433–1436 for rooms and crowding
and 1491 for subsidized tenancy where comparable. Treat these as
diagnostics. Room bands already enter the fit, the exact room count
is top-coded, and the household records lack explicit family links
for validating parent-child and couple relationships.

**Where the education gap appears.** The generated candidate pools
had 22.95% and 22.84% bachelor’s or higher among people aged 15+.
Fractional calibration averaged 21.30% across municipalities, against
10.75% observed. For a diagnostic, hold each fractional fit’s mix of
age group, gender and tenure fixed. Apply observed degree rates from
PUMF records with known education and gender in each cell. Provincial
rates predict 23.75% and the rest-of-Québec rates predict 18.57%.
The latter calculation used at least 185 observations per cell.
It still overpredicts in both groups. Weighting the candidate economic
fields by geography cannot by itself repair that composition gap.
The corresponding estimates for no credential were 16.41% and 18.31%,
against 25.94% observed. This comparison is descriptive and does not
estimate the performance of a retrained CART model.

**Results.** All 156 fractional fits converged. The three variants
passed 468 bounded selections, each run covering 24,410 households
and 53,545 people. Saint-Clet and Noyan needed a second search after
the initial widths timed out. Retain the same constraints throughout.
All adjusted controls matched, with absolute mother-tongue residuals
of 255 against published cells per run. Linked validation, the
eight-copy ceiling, adult uniqueness and seven-person owner counts
passed. All 924 nonempty tenure checks stayed within $10 of fractional
means. Summed across four runs, excess cross-area candidate uses were
5,445, 5,407 and 5,430 respectively. Within-area repeats were 115, 100
and 95. Candidate IDs can carry different economic bundles by destination.

Mean absolute errors give each available municipality equal weight.

| Measure (available) | Outside Montréal | Size peers | Division and size |
| --- | ---: | ---: | ---: |
| Recipient income (36) | $10,750 | $8,660 | $8,239 |
| Dwelling value (39) | $92,206 | $75,716 | $52,187 |
| Monthly owner costs (39) | $158.32 | $117.80 | $102.94 |
| Monthly renter costs (34) | $139.82 | $109.85 | $91.55 |
| Mortgage share in points (39) | 8.12 | 8.07 | 7.90 |

Division and size improved all four monetary measures overall for each
seed and method. In the mixed group, renter error **increased** under
every combination, averaging $80.51 before and $106.49 after. The
estimates averaged $84.47 low. In the single-positive group renter
error fell from $206.55 to $74.74. The split does not establish
language as a cause.

Percentage comparisons after division and size conditioning follow.
Differences and mean absolute errors are in percentage points.

| Measure | Observed | Synthetic | Difference | Mean absolute error |
| --- | ---: | ---: | ---: | ---: |
| Bachelor’s or higher | 10.75 | 21.25 | +10.50 | 11.33 |
| No credential | 25.94 | 16.65 | −9.30 | 10.21 |
| Trades | 22.47 | 17.91 | −4.56 | 5.85 |
| College | 15.30 | 18.66 | +3.36 | 4.19 |
| Full-year full-time work | 30.49 | 35.05 | +4.56 | 5.51 |
| Employed | 54.81 | 58.20 | +3.39 | 5.88 |
| Labour force participation | 58.78 | 62.01 | +3.23 | 5.45 |
| Unemployment | 6.74 | 6.17 | −0.57 | 3.10 |
| Married or common-law | 63.67 | 62.90 | −0.77 | 2.78 |
| More than one person per room | 0.06 | 0.38 | +0.33 | 0.38 |
| Subsidized tenants (34 CSDs) | 2.03 | 4.56 | +2.53 | 4.49 |

Degree shares were high in 36 of 39 municipalities. The average excess
was 8.76 points in the mixed group and 12.34 in the single-positive
group. The four 15+ conditional packs were absent from these broad
plus mother-tongue fits. The one-point composition safeguards measure
movement from the swap result, which can itself differ from the Census.

**Decision.** Keep the pilot offline. Test regional predictors in a
shared model with provincial fallback and assess compatible education,
labour and work-activity controls before splitting training samples.
Revisit rental peers separately. Local files under
`runs/mt-review/expanded/finer/` include `comparison.csv`,
`by-municipality.csv`, `nonmoney.csv`, `economic.csv`, `standard.csv`
and `usage.csv`. In the tables, `frac` is fractional, `guard` is the
outside-Montréal baseline, `size` uses size peers and `local` blends
division and size.

### Regional trees, conditional fits, pairs and rental markets

This follow-up reuses the 39 places and seeds 4401 and 4402 above.
It separates predictive tests, calibration to known counts and
comparisons with withheld outcomes. These municipalities have already
informed earlier decisions. None of the experiments changes defaults.

#### Geography as a predictor

Compare three diagnostic classification trees per family on the
Québec hierarchical PUMF. Use five folds grouped by household, a minimum
of 100 training records per leaf and known outcomes for people aged 15+
with known age, gender and marital status. Predict from categorical age
group, gender, marital status, household size and tenure. Compare pooling
the province, adding the Montréal indicator and training separate trees.
There are 31,777 usable education records outside Montréal and 30,793
inside, with 32,840 and 32,635 respectively for the work outcomes.

| Outside Montréal | Pooled Brier score | Shared with region | Split by region |
| --- | ---: | ---: | ---: |
| Education | 0.80491 | 0.80327 | 0.80353 |
| Labour force | 0.31689 | 0.31637 | 0.31653 |
| Work activity | 0.48137 | 0.48049 | 0.48135 |

Lower is better within each row. Individual predictive gains are small.
The education distribution improved substantially. Half the sum of
absolute differences between predicted and observed category shares
fell from 5.13 to 0.05 percentage points outside Montréal and from
5.28 to 0.09 inside with the shared model. Separate trees gave 0.05
and 0.03 points respectively. These scores concern regional averages
and do not predict municipality-level accuracy. Prefer testing geography
in shared generation models before maintaining separate model files.
The diagnostic trees do not generate linked microdata.

#### Education, labour force and work activity

Use the existing 2021 Profile row definitions, source crosswalks,
companion checks, rounding envelopes and largest-remainder allocation
on local CSD inputs. The built-in tract packs remain tract-only.
Keep the broad age counts fixed. Of 117 area-family pairs, 108 differ
on the adult denominator. The remaining nine include two where the
all-age source check fails. Do not silently scale any of these counts.

| Municipality | Additional controls tested | Status |
| --- | --- | --- |
| Saint-Charles-Garnier | All three | Compatible |
| Hébertville-Station | All three | Compatible |
| Notre-Dame-du-Bon-Conseil, parish | Work activity | Compatible |
| Mont-Saint-Pierre | Education and labour force | Sensitivity only. Profile row 56 gives 185 versus 180 in the broad fit |

The other 35 places have no compatible additions. All four tested
places have identical proportional and even targets. Run one fit per
seed and place. All eight CLI fractional fits converged within 0.01
and the linked outputs passed validation. The stock swap result still
had residuals. In the three compatible places, it averaged 14.3 absolute
count errors summed across broad and language cells per fit.

In a separate offline selection, a high penalty left four units of
education error in Hébertville-Station for seed 4402. Requiring exact
added rows cleared this error. One search needed the wider shortlist.
All eight bounded solutions met the adjusted counts, eight-copy limit,
positive support, separate $10 cost limits and seven-person owner
allocations. The one-point checks used each new CLI swap as reference.
The three compatible replacements also respect the regional copy cap
with the original Mont-Saint-Pierre selection retained.

Across compatible fits the mean sum of absolute errors per applicable
family fell from 209.5 for education, 81.5 for labour force and 56 for
work activity to zero. These are in-sample counts. Among the two places
with comparable recipient income, mean absolute error fell from $4,618
to $3,133. Dwelling-value error rose from $54,687 to $56,008 across
three places. Tenant error rose from $86 to $91 across two. Evidence
is too limited to infer general economic improvements. All compatible
cases come from the single-positive language group.

#### Household relationships

Recreate the original 25% template holdout by household size with seed
20211221 and known ages. Use the 4,816 held-out households outside Montréal.
Compare only size and tenure strata with at least ten eligible references,
weighted by the synthetic stratum counts. This holdout is independent
of template learning. Other model steps used the same underlying PUMF.

Among households with exactly two people aged 15+ who both report being
partnered, the share with the same recorded gender category was 50.3%
after geographic selection versus 1.2% in the matched reference.
Both adults worked in about 41% versus 47%, and both had degrees in
7.4% versus 11.6%. The two reconciliation methods gave similar results.
The earlier special handling of large owner households does not extend
to most of these pairs. Matching the number of partnered adults leaves
their joint characteristics largely unconstrained.

The synthetic table has no explicit partner pointer. Restrict the
prototype to two adults with the same partnered marital status. Both
members were classified as spouses or partners by CFSTAT in all 2,044
corresponding observed households. These fields cannot establish sexual
orientation or identify individual relationships. Do not impose a
hard rule on gender combinations.

For each candidate pair, sample joint gender, degree and employment
patterns from training households outside Montréal, conditional on tenure,
marital status, both broad age bands and size. Require ten supported
examples, dropping size then the age bands if needed. Require support
for distinct generated adult profiles. All 70,146 pairs across the two
pools had support. Of those, 67,700 matched at full detail, 2,264
dropped size and 182 also dropped age bands. The matched evaluation
retained 68,618 synthetic pairs and used a reference pool of 2,034
complete observed pairs.

| Share among eligible candidate pairs | Original | Joint draw | Matched reference |
| --- | ---: | ---: | ---: |
| Same recorded gender category | 47.78% | 1.44% | 1.54% |
| Both employed | 42.49% | 46.13% | 46.59% |
| Both have degrees | 8.80% | 12.56% | 11.04% |
| Individual degree share | 26.40% | 21.80% | 20.18% |

These are pattern draws before calibration. They do not demonstrate
that full linked profiles preserve these improvements after selection.
Next draw whole compatible adult profiles jointly, then recheck the
pair distributions, household reuse and economic drift after calibration.

The one-adult share among households with children under 15 was close
at 16.5% synthetic versus 16.7% observed. However, in 882 known-status
reference households with children, the one-adult test found only 150
of 200 households containing a one-parent family and included one
false positive. Do not label this proxy as one-parent family status.

#### Rental regression

Among 18 mixed-language municipalities with published comparable costs,
the peer estimate averaged $77 below observed monthly rent-related
shelter costs. Keeping the baseline selected IDs and substituting only
the peer-conditioned shelter fields reproduced the error increase.

| Monthly renter mean absolute error | Mixed (18) | Single-positive (16) |
| --- | ---: | ---: |
| Outside-Montréal baseline | $80.51 | $206.55 |
| Division and size, same IDs | $107.40 | $80.40 |
| Division and size, reselected | $106.49 | $74.74 |
| Halfway cost diagnostic, same IDs | $86.50 | $131.30 |
| Housing predictor draws, same IDs | $110.70 | $95.40 |

The fractional mixed-group error also rose from $79.0 to $105.8.
Weighting by renter counts gives $78.35 before and $92.05 after
selection. Low, Escuminac and Denholm had particularly large increases.
The main shift occurs when choosing donor costs, before integerization.

The alternative standardized ridge model used 829 other CSDs, penalty
10, log density and household count, median age, detached share, renter
share, condo share and two construction-period shares. Five random folds
gave $92.70 mean absolute prediction error on these peers. Applied to
the mixed group it underpredicted by $110 on average. The alternative
draw used the same donor rule on tenant rows with its own random stream.
Reject this replacement. Seek rental-market evidence on new places
before changing defaults. Language diversity is an evaluation breakdown,
not a causal explanation or a rule for choosing rent.

Local diagnostic outputs under `runs/mt-review/expanded/avenues/`
include `cart.csv`, `eligibility.csv`, `exact.csv`, `relationships.csv`,
`distinct.csv` and `market-results.csv`. The eligibility file records
family-level checks before the separate all-age exclusion above.

### Joint adult profiles and regional CART in the 39 municipalities

**Scope.** The offline pilot now draws complete generated adult rows.
The packaged models, release defaults and CLI are unchanged. Compare
the existing division-and-size economic workflow with two new draws,
first using broad age bands and then matching finer age groups. Use
the same 91,269 candidate households for each generation seed (4401
and 4402). Retain the broad controls and four-category mother tongue,
with proportional and even reconciliation. This isolates the generation
change from the earlier tests that added conditional control margins.
The fit never sees the evaluation municipalities’ observed economic
estimates. These are repeat measurements in previously reviewed places.

**Shared models.** Reproduce the size-stratified household split with
seed 20211221. Reserve 19,551 people for evaluation and use the remaining
63,441 people as the training partition. Each of three shared Québec
classification trees uses eligible adult rows with known outcomes.
Predict education, labour-force status and work activity from categorical
age group, gender, marital status, tenure, household size and CMA code.
Use at least 100 records per leaf. Score each generated adult profile
under both regions and compare the requested probability to the provincial
mix, adding 0.01 to both. Clip the product of the three ratios to
0.25–4. This is a sampling preference, not an estimate of a joint
probability. A separate tree per municipality remains unsupported.

**Whole profiles.** For non-paired adults, redraw only excess mass within
the same demographic cell. For households with exactly two members
aged 15+ reporting the same partnered status, draw the two gender,
degree and employment combinations together from training patterns in
the requested region. Retain the prior ten-example rule. Condition
on tenure, marital status, both broad age bands and size. Drop size,
then age bands when support is sparse. Select distinct complete generated
profiles with the regional scores within their original size, tenure,
status and broad age slots. In the fine variant prefer the nearest
available age group to each observed slot. Preserve identifiers and
children. Restore the household if resampling creates duplicate adults.
Apply the same economic donor procedure afterwards.

Across both seeds, all 70,146 eligible pairs had support. Of these,
67,700 used the full match, 2,264 dropped size and 182 also dropped
age bands. Before economic conditioning, the fine variant redrew
78,946 and 78,402 adult rows and restored 22 and 24 households after
duplicate checks. It reproduced both person tables on replay.

**Additional diagnostics.** Compare to the same size- and tenure-matched
household holdout as above. Count a wide age gap only when even the
closest endpoints of the two PUMF age groups are at least 15 years
apart. These are lower bounds. No relationship is inferred from
co-residence alone. For bedroom checks follow the
[Statistics Canada housing suitability note](https://www23.statcan.gc.ca/imdb/pUtil.pl?Function=getNote&Id=141809&NT=01).
Canada Mortgage and Housing Corporation developed housing suitability
and the underlying National Occupancy Standard in consultation with
provincial housing agencies. Allow every unpartnered person known to be
20+ a separate room and allow everyone else to share two per room.
Skip single-person dwellings and unavailable or top-coded bedrooms.
This conservative screen detects some contradictions but cannot certify
suitability with grouped ages and incomplete family relationships.

**Post-fit composition.** Percentages below average both seeds and
both methods equally. The observed column uses the fine draw's
size and tenure mix. Reference denominators vary by measure. The
paired comparisons retained at least 98% of eligible synthetic pairs.

| Measure | Previous | Broad joint | Fine joint | Observed |
| --- | ---: | ---: | ---: | ---: |
| Pair with same recorded gender category | 50.30 | 2.17 | 2.11 | 1.24 |
| Both employed | 40.92 | 44.29 | 44.42 | 47.14 |
| Both have degrees | 7.43 | 11.32 | 11.72 | 11.60 |
| Minimum age gap 15+ years | 4.07 | 4.26 | 0.70 | 0.50 |
| Minimum age gap 25+ years | 0.96 | 0.78 | 0.11 | 0.06 |
| One person aged 15+ among households with children under 15 | 16.52 | 16.59 | 16.39 | 16.72 |
| No degree among households of five or more | 57.19 | 59.17 | 58.79 | 66.18 |

Fine matching brings the candidate share for same-category pairs to
1.41%, then selection raises it to 2.11%. The broad and fine experiments
combine regional scoring and paired draws, so their comparison with
the previous pilot does not isolate the effect of regional scoring.
The fine draw reduced municipal mean absolute degree error from 11.33
to 8.52 percentage points, though degrees remain 7.07 points high.
Recipient income error fell from $8,239 to $7,090. Tenant cost error
in the mixed group remains high at $105.30 per month.

**Fit and reuse.** Each new variant completed 156 fractional fits
within 0.01 and 156 bounded selections with exact adjusted counts.
All linked validations, duplicate-adult checks, copy limits, seven-person
owner allocations, one-point composition checks relative to the swap
reference and separate $10 cost limits passed. Saint-Clet (4401,
proportional, fine) needed a retry after assigning the other places.
The same constraints applied. Published mother-tongue cells still differ
by 255 absolute counts per run owing to reconciliation. Each run covers
24,410 households and 53,545 people.

| Fine draw | Distinct IDs | Cross-area uses beyond first | Within-area repeats | Seven-person owners | Bedroom flags |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4401 proportional | 23,073 | 1,309 | 28 | 157 | 269 |
| 4401 even | 23,047 | 1,341 | 22 | 157 | 264 |
| 4402 proportional | 22,965 | 1,419 | 26 | 153 | 266 |
| 4402 even | 22,951 | 1,435 | 24 | 153 | 269 |

Summed across the four draws, extra cross-area uses rose from 5,430
to 5,504 (1.4%). Within-area repeats rose from 95 to 100. Each fine
run used at most eight copies of a candidate ID and six copies of any
realized full profile. The broad variant had 5,752 extra cross-area uses.

**Household audit.** No selected household lacked someone aged 15+.
Zero to two households per fine run contained children under 15 with
nobody aged 20+. Grouped ages do not establish whether a legal adult
was present. No bedroom count exceeded room count. An average of 267
households per run were marked suitable despite failing the conservative
bedroom test, compared with 267.5 before this change. Excluding the
flagged candidates retained fractional feasibility in all 156 cases
under a nonnegative linear feasibility check of the adjusted margins.
This check omits integer requirements, reuse limits and cost protections.
The reported simulations retain the flags. Test exclusion or constrained
reassignment during bounded fitting before adoption.

**Decision.** Prefer the fine draw for further offline work. Local files
in `runs/mt-review/expanded/jointage/` include `comparison.html`,
`structure.csv`, `municipalities.csv`, `validation.csv` and `reuse.csv`.
The previous, broad and fine variants use the labels `regional`,
`jointadult` and `jointage` respectively in the combined CSVs.

### Bedroom suitability in the 39 municipalities

**Question.** Can we avoid assigning households labelled suitable to
dwellings with too few bedrooms for their synthetic members? Keep
households with genuine housing need eligible. Do not change `NOS`, add
bedrooms, split a household or infer family relationships from a pair.

**Screen before fitting.** Start with the same 91,269 linked candidates
per seed as the fine joint draw. Apply three nested checks based on the
[Statistics Canada suitability rules](https://www23.statcan.gc.ca/imdb/pUtil.pl?Function=getNote&Id=141809&NT=01)
described above. These checks use the 2021 hierarchical PUMF codes.

1. **Capacity** uses the earlier lower bound. Give each known unpartnered
   person aged 20+ a separate bedroom. Allow everyone else to share in
   pairs. Exempt people living alone and skip missing and 5+ bedroom counts.
1. **Capacity and sharing** also separate adults aged 20+ from potential
   minors. Allow partnered adults to pair. For a conservative minimum,
   allow unpartnered 15–19 year olds to be minors. Pair minors within
   recorded gender groups. Save one more room if both groups have an
   odd count and each has someone aged 0–9 who could be under five.
   With ambiguous records, including partnered 15–19 year olds, use
   capacity alone.
1. **Reverse review** additionally flags homes labelled unsuitable that
   appear large enough even with separate rooms for everyone except
   children under 15 sharing in same-gender pairs. Allow a studio for
   someone living alone. Skip rosters of seven or more because the
   released size is capped. Keep this check optional given the missing
   family links.

The three checks together flagged zero of 149,789 households in the
observed Canadian file, including 37,512 in Québec. This is a consistency
check on the released data. Grouped ages, top coding and missing links
prevent a full determination of suitability.

| Seed | Capacity exclusions | Additional sharing exclusions | Retained after both | Additional reverse flags |
| --- | ---: | ---: | ---: | ---: |
| 4401 | 1,443 | 293 | 89,533 | 109 |
| 4402 | 1,505 | 308 | 89,456 | 87 |

**Comparison.** Keep the local economic draws fixed by original candidate
ID. For each screen, seed and reconciliation method, recompute fractional
weights and whole-household swap references with `geo calibrate`. Recompute
seven-person owner allocations from the new fractional fits. Run the same
offline bounded selection in descending municipal household count order.
Widen the candidate list when necessary, keeping all constraints in force.
Compare at the bounded stage, before further regional replacement.

**Results.** All 468 fractional fits across the three screens converged
within 0.01 count. All 468 bounded selections met every adjusted cell.
Every run covered 24,410 households and 53,545 people, including 416
households labelled unsuitable. The absolute discrepancy against the
published mother-tongue cells remained 255 per run from reconciliation.
The linked files passed validation. No selected household had a duplicate
adult profile. Every selected candidate had positive fractional weight.

The following counts sum four runs per row. Count one extra use for each
municipality beyond the first for a candidate ID. Count additional copies
of an ID within a municipality separately. Shortfalls include both capacity
and sharing failures among homes marked suitable.

| Screen | Shortfalls | Reverse flags | Extra cross-area uses | Within-area repeats |
| --- | ---: | ---: | ---: | ---: |
| Previous fine draw | 1,380 | 79 | 5,504 | 100 |
| Capacity | 334 | 76 | 5,790 | 107 |
| Capacity and sharing | 0 | 79 | 5,905 | 108 |
| Including reverse review | 0 | 0 | 5,857 | 103 |

The original capacity test detected 1,068 of the baseline shortfalls.
The additional 312 explain the change from 267 to 345 per run. Refitting
with capacity alone left 334 sharing failures across the four runs.

| Capacity and sharing | Distinct IDs | Distinct profiles | Extra cross-area uses | Within-area repeats | Seven-person owners | Reverse flags |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4401 proportional | 22,965 | 24,250 | 1,421 | 24 | 159 | 20 |
| 4401 even | 22,949 | 24,252 | 1,433 | 28 | 158 | 21 |
| 4402 proportional | 22,867 | 24,227 | 1,518 | 25 | 160 | 19 |
| 4402 even | 22,846 | 24,230 | 1,533 | 31 | 159 | 19 |

The combined screen increased extra cross-area uses by 7.3%. A candidate
can receive different economic fields in different municipalities. The
mean number of distinct realized profiles decreased by 8.5 per run.
Peak use was eight copies per ID and seven per profile, within both
eight-copy limits. Local seven-person owner counts matched their
allocations. The regional totals rose from 153–157 to 158–160 because
they follow the rounded fractional counts.

**Household composition.** Average post-fit percentages across both
methods and seeds. Use the same 4,816-household holdout outside Montréal
CMA and match by size and tenure, requiring ten eligible observations
per stratum. The reference column uses the combined screen's mix. Coverage
was at least 98% for the paired comparisons and about 85% for the degree
measure in larger households. The paired measures describe households
with exactly two people aged 15+ who both report partnered status.

| Measure | Previous fine draw | Capacity and sharing | Reference |
| --- | ---: | ---: | ---: |
| Pair with same recorded gender category | 2.11 | 2.10 | 1.24 |
| Both employed | 44.42 | 44.36 | 47.12 |
| Both have degrees | 11.72 | 11.69 | 11.59 |
| Minimum age gap 15+ years | 0.70 | 0.74 | 0.49 |
| One person aged 15+ among homes with children under 15 | 16.39 | 16.04 | 16.50 |
| No degree among households of five or more | 58.79 | 59.14 | 66.09 |

**Local checks.** With capacity and sharing, the largest change in
marital-status, education, labour-force or work-activity shares from the
corresponding swap reference was 0.99995 percentage points. All 308
nonempty owner and tenant groups stayed within $10 of their respective
monthly fractional cost means. The largest difference was $9.982.
These limits compare each selection with references from its own pool.
In Très-Saint-Sacrement the largest changes from the previous fine draw
were $29.44 for owners and $22.51 for renters, in different runs.

Against withheld municipal measures, mean absolute monthly owner cost
error moved from $102.14 to $100.76 and renter cost error from $91.40
to $91.58. Annual income error per recipient rose from $7,090 to $7,202.
Degree share error moved from 8.52 to 8.53 percentage points. The
screen does not resolve the underlying education or rental discrepancies.

**Decision.** Prefer capacity and sharing for further offline experiments.
Keep the 19–21 reverse flags per run visible for review. Test replenishing
the candidate pool with compatible rosters to reduce reuse before changing
production defaults. The local comparison in
`runs/mt-review/expanded/bedroom-review/` includes `comparison.html`,
`runs.csv`, `by-area.csv`, `structure.csv`, `municipalities.csv` and
`validation.csv`. The four variants are `jointage`, `bedroom`, `sharing`
and `rooms` in table order.

### Replenishing bedroom-compatible households

**Design.** Keep the screened candidates, municipal controls, processing
order and economic draws from the capacity and sharing experiment.
Generate one independent batch of 91,269 households per seed using the
same size and tenure counts, composition training split, owner backoff
and fine-age regional adult draws. Use sub-seeds 440101 and 440201
respectively. Use the same peer procedure for the new candidates and
exclude all 39 evaluation municipalities from the peer table. Apply
the same bedroom tests. Retain reverse flags for review.

Reject any incoming candidate whose dwelling and unordered roster
already occur in the original pool or earlier in the incoming batch.
Ignore identifiers, member order, shelter cost, dwelling value,
condominium fees and the two person income fields. Those five economic
fields can change by municipality. Preserve the multiplicity of members
and the identity of all original candidates. Of the 10,420 duplicate
draws, 10,003 were one-person households. The added batch therefore
changes the distribution of available candidates as well as its size.

| Seed | Original | Bedroom exclusions | Duplicate exclusions | Added | Expanded |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4401 | 89,533 | 1,769 | 5,195 | 84,305 | 173,838 |
| 4402 | 89,456 | 1,800 | 5,225 | 84,244 | 173,700 |

**Fit.** Recompute weights and swap references for proportional and even
reconciliation from the same expanded pool per seed. Repeat bounded
selection before regional replacement. All 156 fractional fits converged
within 0.01 count (maximum 0.00958). The bounded selections met all
54 adjusted cells per municipality. Two searches needed wider candidate
lists, reaching 8,000 and 16,000 candidates respectively before adding
control and swap support. No limit changed. Each validated linked run
contains 24,410 households and 53,545 people. The absolute difference
from published mother-tongue counts remained 255 per run.

All 416 households required by the unsuitable count remained in each
run. No home labelled suitable failed the capacity or sharing check.
Reverse review flagged 20–23 homes per run, compared with 19–21
previously. No selected household contained duplicate adult profiles.
All selections had positive fractional support. The largest departure
from the four families of swap shares for people aged 15+ was 0.99981
percentage points. All 308 nonempty tenure groups stayed within $10
of the corresponding monthly fractional shelter cost means, with a
maximum of $9.994. Seven-person owner counts met their local allocations
and rounded regional fractional totals.

**Reuse.** Each arrow compares the screened pool to the expanded one.
The final two columns describe the expanded runs.

| Run | Extra cross-area uses | Within-area repeats | Distinct IDs | Seven-person owners |
| --- | ---: | ---: | ---: | ---: |
| 4401 proportional | 1,421 → 95 | 24 → 5 | 24,310 | 154 |
| 4401 even | 1,433 → 100 | 28 → 8 | 24,302 | 154 |
| 4402 proportional | 1,518 → 93 | 25 → 8 | 24,309 | 159 |
| 4402 even | 1,533 → 94 | 31 → 9 | 24,307 | 158 |

Across all four runs, 48,569 of 97,640 selections came from the new
batches. Extra cross-area uses fell from 5,905 to 382 (93.5%) and
within-area repeats from 108 to 30 (72.2%). Peak use fell from eight
to four copies per ID and from seven to two per realized profile.
Even after grouping identical dwelling and roster profiles across IDs
and ignoring economic fields, extra cross-area uses fell from 6,198
to 463 (92.5%). Distinct member rosters excluding economic fields
averaged 18,053 per run, up from 16,895. Fewer IDs were shared with
other municipalities in 153 of 156 comparisons. The other three
increased by one or two IDs.

**Composition.** Average percentages across the four runs. Apply the
same size and tenure matching to the 4,816 households held out from
composition training. Reference values use the expanded selections'
mix. The paired measures cover at least 98% of eligible pairs, the
large-household degree measure about 86%.

| Measure | Screened | Expanded | Reference |
| --- | ---: | ---: | ---: |
| Pair with same recorded gender category | 2.10 | 2.37 | 1.24 |
| Both employed | 44.36 | 44.90 | 47.18 |
| Both have degrees | 11.69 | 11.74 | 11.62 |
| Minimum age gap 15+ years | 0.74 | 0.77 | 0.49 |
| One person aged 15+ among homes with children under 15 | 16.04 | 16.90 | 16.81 |
| No degree among households of five or more | 59.14 | 59.38 | 65.97 |

**Language composition.** Detached households with at least one
English-without-French mother-tongue response (`10`, possibly alongside
another language) accounted for 4,991 of the original 5,905 extra
cross-area uses. They accounted for 301 of 382 after expansion.
Among multi-person detached homes with at least one such response,
all members shared it in 51 of 134 eligible regional holdout homes
(38.1%). In the four synthetic runs the corresponding mean fell from
5.98% to 4.09%. Restricting the comparison to size and tenure groups
with at least ten eligible observations gave 6.45% before and 4.30%
after, against 39.71% for the expanded mix. The holdout covers a larger
region than the 39 municipalities. This is a diagnostic of within-home
association, with considerable geographic and sampling uncertainty.
The fitted person counts do not constrain who lives together.

**Municipal measures.** Mean absolute monthly owner and tenant cost
errors moved from $100.76 and $91.58 to $101.68 and $91.60. The
corresponding annual income error per recipient rose from $7,202 to
$7,292 and degree share error from 8.53 to 8.69 percentage points.
Employment share error fell from 5.98 to 5.71 points. The safeguards
use references computed separately for each pool. The largest change
from the earlier selected tenant mean was $61.25 in Très-Saint-Sacrement
(4402 even), despite both runs meeting their own cost limits.

**Decision.** Use the expanded pool for the next offline comparison.
Investigate drawing whole member profiles jointly by household language
pattern. Check both household and person distributions before adoption.
Do not impose a regional reference as a local target. Local results
under `runs/mt-review/expanded/replenish-review/` include
`comparison.html`, `linked-populations.zip`, `runs.csv`, `by-area.csv`,
`concentration.csv`, `structure.csv`, `language.csv`, `municipalities.csv`
and `validation.csv`. The CSV labels are `sharing` and `replenish`.

### Joint household language generation in the expanded pools

**Design.** Start with the same 173,838 and 173,700 bedroom-screened
households for seeds 4401 and 4402. Keep the previous composition split
(20211221). Use only Québec training households outside Montréal CMA to
estimate associations. Exclude incomplete households and those with
unavailable ages, dwelling type or English or French flags. Hold back
the same 4,816 regional comparison households from this step.

For each size from two to seven, split detached homes from other dwellings.
For each of the four response categories, count a home once if anyone
reports the category and once in the numerator if everyone reports it.
Require ten eligible training households per estimate. The two bits
record English and French respectively. A shared `00` gives no evidence
that everyone speaks the same other language. Additional languages can
also accompany positive responses.

**Whole-person exchanges.** Use `assign_joint_language` with a random
stream initialized from the generation seed and 850. Process groups with
fewer eligible observations first. Seek more agreement for `10`, `11`
and `00` until the training rate is reached or support runs out.
Agreement for the most frequent category, `01`, changes indirectly.
For a mixed home, find one other household per missing slot with exactly
one member reporting the requested combination. Exchange complete people.
Only the household link changes. Keep age group, gender, marital status,
size, tenure, detached status, citizenship, immigration, generation,
visible minority group, degree and employment indicators matched in
each slot. Keep repeated adult demographic slots fixed.

Accept an exchange only when all required slots can be filled at once.
Reject duplicate dwelling and roster combinations, including collisions
after excluding identifiers and local economic fields. Use each home in
at most one accepted exchange. Leave unsupported homes intact. The
result preserves the entire person table apart from the links and all
50 non-language broad control cells for every candidate. Local income
draws stay with original person IDs and housing costs with dwelling IDs.
Recompute fractional weights and swap references for both reconciliations.

| Seed | Changed homes | Reassigned people | Completed exchanges | Duplicate attempts rejected |
| --- | ---: | ---: | ---: | ---: |
| 4401 | 11,363 | 13,336 | 4,695 | 37 |
| 4402 | 11,428 | 13,436 | 4,710 | 47 |

Both pools replayed exactly. The exchanges affected homes of two to
five people. No six- or seven-person home had an exchange. Training
support and compatible member supply limit what can be achieved.

**Fit.** All 156 fractional fits converged within 0.01 count (maximum
0.00981 or less). Final bounded selection met all 54 adjusted cells in
each municipality. Très-Saint-Sacrement needed another search after
the other municipalities were assigned for 4401 even and 4402
proportional. Both retries used unchanged constraints. The sum of
absolute differences from published mother-tongue cells was still
255 per run from reconciliation. Each of the four linked populations
passed validation with 24,410 households and 53,545 people.

Every selected candidate had positive fractional weight. No duplicate
adult profiles appeared within households. The largest difference from
the corresponding swap shares for people aged 15+ was 0.99929 percentage
points. All 308 nonempty tenure groups stayed within $10 of their own
monthly fractional cost means (maximum $9.994). Each run retained the
416 households classified as unsuitable. No home marked suitable failed
the capacity or sharing tests. Reverse review flagged 16–23 homes per run.

**Language composition.** The percentages average the four runs equally.
Match the regional holdout by size and tenure as above. References use
the joint draw's mix. Restrict to multi-person homes. A response-specific
row measures how often everyone reports that combination among homes
where at least one member reports it. The child comparison includes
only homes with members in both age groups. Co-residence alone cannot
identify parents.

| Measure | Expanded baseline | Joint draw | Regional reference |
| --- | ---: | ---: | ---: |
| Everyone in the same response category | 63.34 | 81.74 | 93.14 |
| Each child under 15 matches someone aged 15+ | 72.29 | 86.74 | 96.51 |
| Both `10` and `01` members present | 29.53 | 11.39 | 3.42 |
| Everyone reports `10` in detached homes with any `10` | 4.30 | 48.04 | 40.15 |
| Everyone reports `10` given any `10` | 5.26 | 49.11 | 37.78 |
| Everyone reports `01` given any `01` | 63.47 | 79.81 | 93.26 |
| Everyone reports `11` given any `11` | 0.64 | 14.99 | 11.66 |
| Everyone reports `00` given any `00` | 0.81 | 2.76 | 36.45 |

The detached `10` comparison covers about 87% of eligible synthetic
households. Only 134 regional observations qualify before matching.
The combined pool share averaged 31.92% after the exchanges and before
selection, then reached 47.32–48.95% in the fitted populations. Municipal
selection therefore amplified the association. The regional sample
cannot establish the right share in these 39 places. Matched coverage
was 99% for overall agreement, 96% for the child comparison and 59%
for `11`. Only seven of 21 supported non-modal groups reached their
estimated rate in each candidate pool. Agreement remains particularly
low for `00`.

**Reuse.** Each arrow compares the expanded baseline with the joint
language draw. Counts are uses beyond the first municipality and extra
copies within the same municipality, respectively.

| Run | Cross-area uses | Within-area repeats | Seven-person owners | Detached `10` agreement (%) |
| --- | ---: | ---: | ---: | ---: |
| 4401 proportional | 95 → 34 | 5 → 16 | 154 → 174 | 47.32 |
| 4401 even | 100 → 32 | 8 → 12 | 154 → 173 | 47.77 |
| 4402 proportional | 93 → 34 | 8 → 25 | 159 → 186 | 48.95 |
| 4402 even | 94 → 34 | 9 → 12 | 158 → 185 | 48.11 |

Cross-area uses fell from 382 to 134 (64.9%), or from 463 to 244
when grouping identical dwelling and roster profiles across IDs and
excluding local economic fields. Within-area repeats rose from 30 to 65.
Of the latter, 40 involved people living alone and 54 involved households
where everyone reported `01`. Grenville rose from two to 14 and
Notre-Dame-du-Bon-Conseil from zero to nine. Peak copies reached three
per candidate and three per realized profile, below the limits of eight.
The sum of distinct realized profile counts remained 97,572 over the
four runs. Distinct member rosters excluding economic fields fell from
18,053 to 17,969 per run on average.

**Other composition and local changes.** Among the paired households,
the share with both employed went from 44.90% to 44.74% (47.19% observed)
and both with degrees from 11.74% to 11.99% (11.62% observed). Among
homes with children, the share with just one person aged 15+ changed
from 16.90% to 16.59% (16.62% observed). The share without a degree in
homes of five or more declined from 59.38% to 58.51% (65.72% observed).

Seven-person owner allocations matched the new fractional references.
The candidate rosters of that size were unchanged. The controls group
sizes five and above together. With the household and population totals
fixed, the new fractional weights shifted mass from size six into equal
increases at sizes five and seven. The 20 mixed municipalities accounted
for 93.7% of the increase in seven-person owner weights.

Against withheld municipal measures, mean absolute monthly owner cost
error changed from $101.68 to $103.18 and renter cost error from $91.60
to $89.34. Annual income error per recipient rose from $7,292 to $7,335.
The cost limits compare each selection with its own fractional fit.
The largest change in tenant means between selections was $64.33 in
Potton (4402 even).

**Decision.** Retain the joint draw as an offline experiment. Test
weaker association before selection for `10`, check independent local
evidence and investigate compatible support for `00` and large homes.
Track within-area reuse and the distribution within the five-plus group.
Local results in `runs/mt-review/expanded/language-review/` include
`comparison.html`, `linked-populations.zip`, `runs.csv`, `by-area.csv`,
`diversity.csv`, `structure.csv`, `concentration.csv`, `local.csv`,
`weight-shifts.csv` and `validation.csv`. The CSV labels are `replenish`
and `language`.

### New Brunswick, Ontario and Québec comparison — 2026-12-27

**Scope.** This provincial transfer test uses 2021 CSDs outside the Toronto
and Montréal CMAs. The primary test fits the 14 broad margins. CO-2613
covers Québec. We found no equivalent private-household CSD source in
New Brunswick or Ontario. [Table 98-10-0170-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810017001)
has CSDs but excludes institutional residents, and
[98-10-0617-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810061701)
has the private-household universe at coarser geographies. We therefore
used the [2021 Profile](https://www150.statcan.gc.ca/n1/en/catalogue/98-401-X2021006)
for a separate sensitivity test. Its mother-tongue population includes
residents of some collective dwellings. This experiment cannot qualify a
production control.

**Source screen.** Check the symbols, geography, quality flags, denominators
and rounding before fitting. For the sensitivity test require published
Profile rows 8, 56 and 393 to agree. Allow at most five people between
rows 56 and 1522. Require the unrounded population and occupied private
dwellings to be within four of rows 56 and 50 respectively. Check all eight
leaves and their subtotals. Use 396 + 720, 397 + 721, 719 + 722, and
398 + 723 for the four English and French flag combinations in order
`10`, `01`, `11`, `00`. Preserve zeros in both proportional and even
allocation to row 1522. Equal rounded totals alone cannot establish the
same population. In the 21 Québec sites meeting these checks, all 21
Profile vectors differed from CO-2613, with different zero patterns in
13\. Median total variation distance between the two sets of shares was
1.67 percentage points.

| Screening stage | New Brunswick | Ontario |
| --- | ---: | ---: |
| CSDs enumerated | 266 | 577 |
| Broad source checks passed, outside Toronto CMA | 36 | 25 |
| Also within the original 85–2,215 household range | 34 | 23 |
| Person total possible with household sizes 1–7 | 30 | 21 |
| Feasible broad controls across both pools and seeds | 28 | 21 |
| Also eligible for both Profile sensitivity fits | 19 | 18 |
| Different targets under proportional and even allocation | 12 | 12 |

Six sites had population targets 5–20 people below the minimum implied
by the household sizes. Hillsborough Parish and Denmark Parish had
35 versus 30 and 60 versus 55 immigrants versus first-generation people.
No available New Brunswick household contained more immigrants than
first-generation residents. This support restriction is specific to the
pools. Both sites failed before adding language. Preserve the counts.

**Paired design.** Use seeds 4401 and 4402 and two draws of 91,269
candidate households per seed. Compare the replenished bedroom-screened
baseline with joint language generation. Fit the broad controls separately
and add the Profile groups under each adjustment. Use the same comparison
on the 21 Québec sites with the retained Québec pools. Learn association
rates separately by region. The modal category is `10` in New Brunswick
and Ontario and `01` in Québec. Preserve the Québec support, duplication,
composition and cost limits. New Brunswick had no eligible seven-person
renters. Seven-person owners needed age- and partnership-matched adults
from size six or five. Recompute Ontario income terms for seven-person
owners affected by reassignment.

The regional holdouts include 791 New Brunswick, 7,743 Ontario and 4,816
Québec households. They were withheld from the new composition models.
The national model used the same survey. Restrict matched household rates
to size and tenure strata with at least ten eligible observations. These
are regional descriptive benchmarks. A shared response code, especially
`00`, cannot establish a common language. Exclude evaluation municipalities
from local economic peers.

**Assignment order.** For Ontario seed 4401 with joint generation and even
allocation, Limerick needed five seven-person households. Previous
assignments and the local copy bounds left only four copies across two
eligible profiles. Setting aside Alberton, fitting Limerick, then refitting
Alberton restored feasibility. The other 16 municipalities retained their
assignments. The peak reached eight copies. The paired repair preserved
all 54 adjusted cells, positive support, adult shares within one percentage
point of the swaps and separate monthly costs within $10 of the fractional
means. Reserve scarce large households across areas before increasing
search time.

**Fit and safeguards.** Run each of three regions with two seeds, both
generation methods and three sets of controls. All 36 linked populations
passed validation. The 280 broad and 464 sensitivity fits count repeated
municipalities across scenarios. Every fractional fit converged, with a
maximum absolute cell error of 0.009924 or less. After CLI swaps, the
offline bounded integer solver matched all 50 broad cells and, where
applicable, the four adjusted language cells exactly. This includes
retries and the paired repair above. A feasible solution at the solver
time limit establishes feasibility only.

| Region | Broad CSDs | Households / people | Language CSDs | Households / people | Absolute difference from published language groups per run |
| --- | ---: | ---: | ---: | ---: | ---: |
| New Brunswick | 28 | 20,355 / 48,520 | 19 | 14,305 / 33,870 | 70 |
| Ontario | 21 | 14,495 / 36,110 | 18 | 11,635 / 29,240 | 65 |
| Québec | 21 | 12,640 / 27,615 | 21 | 12,640 / 27,615 | 100 |

Sum absolute differences over municipalities and groups before averaging.
Each difference comes from reconciling the source totals. The largest
municipal sums were 10, 10 and 15 respectively. Every run met the support,
age 15+ share, seven-person owner and separate owner and renter cost
safeguards. No home marked suitable failed the bedroom capacity or sharing
screen. Retain the 4–43 reverse flags per run for review. A copy is one
selection of a synthetic household and all its members. Each use gets
fresh output IDs. Count each additional municipality using the same
candidate once under cross-area reuse. Count additional uses in a given
municipality under within-area repeats. The eight-use cap resets each run.

**Results.** Each arrow compares the replenished baseline with joint
language generation. Agreement is the percentage of supported multi-person
homes in which everyone has the same English and French response flags.
Average rates equally over runs. The reference uses the joint sample's
size and tenure mix. Reuse counts sum across the two seeds for broad
controls and across both seeds and both adjustments for the language test.

| Controls and region | Agreement | Regional reference | Cross-area uses | Within-area repeats |
| --- | ---: | ---: | ---: | ---: |
| Broad, New Brunswick | 41.6% → 73.0% | 84.4% | 298 → 289 | 348 → 347 |
| Broad, Ontario | 67.6% → 79.4% | 83.0% | 57 → 59 | 22 → 14 |
| Broad, Québec | 75.8% → 84.7% | 93.2% | 11 → 12 | 12 → 16 |
| Profile test, New Brunswick | 76.0% → 85.6% | 84.5% | 62 → 86 | 41 → 48 |
| Profile test, Ontario | 76.8% → 82.9% | 83.0% | 112 → 92 | 55 → 64 |
| Profile test, Québec | 65.1% → 82.2% | 93.1% | 6 → 10 | 16 → 17 |

With the Profile, 96.6%, 100% and 98.8% of eligible joint homes had
matched support respectively. For the joint arm, proportional versus even
agreement averaged 85.59% versus 85.57% in New Brunswick, 82.99% versus
82.82% in Ontario and 82.16% versus 82.18% in Québec. The corresponding
cross-area counts were 37 versus 49, 46 versus 46 and 5 versus 5.
New Brunswick seed 4402 accounts for 35 of the 49 even uses. The original
39-site Québec CO-2613 result (382 → 134) remains a separate comparison.
Different cohorts, targets and competition for candidates can change
reuse even for municipalities with identical adjusted counts.

**Limits and decision.** Joint generation brought overall agreement closer
to the regional benchmarks in every comparison. The reduction in reuse
did not transfer consistently. Neither adjustment won consistently.
Among multi-person homes with at least one person in group `00`, all
members were in that group in 5.0% of Ontario and 3.4% of Québec joint
Profile homes, against regional comparisons of 39.6% and 38.2%.
New Brunswick lacked supported strata for this measure. For pairs of
adults both reporting married or common-law status, both had degrees in
14.0% versus a regional 16.0% in New Brunswick and 13.6% versus 16.2%
in Ontario. The New Brunswick baseline was closer at 15.6%. Seven-person
homes remained overrepresented, particularly in Ontario (1.73% versus
0.74% after tenure matching).

The cost limits measure integerization drift within a fit. Changing
generation methods still shifted mean annual income per recipient by up
to $8,289 in Limerick and mean monthly tenant costs by $55 in
Très-Saint-Sacrement.
Investigate these sites, scarce seven-person support and the `00`
association before expanding to larger or more diverse sites. Keep both
language reconciliations experimental. Seek private-household sources
before considering new municipal controls. The local evidence in
`runs/mt-review/expanded/transfer/` includes the screening ledger,
protocol, per-site residuals, per-seed comparisons, repair and 36 linked
populations. Keep source records and generated populations out of Git.

### Regional follow-up on household size and reuse

**Correction to the preceding comparison.** The evidence does not
establish a general excess of seven-person households. The original
age-complete holdout is appropriate for the joint age checks. It omits
12 of 16 New Brunswick, 105 of 342 Ontario and 54 of 96 Québec regional
households in the largest category before subsampling. The roster length
is available even with missing ages. Use all regional household IDs for
the descriptive size comparison and match by tenure. This includes
training households and is not an independent benchmark.

The [2021 hierarchical PUMF](https://www150.statcan.gc.ca/n1/pub/98m0001x/)
user guide, chapter 5B, p. 118, describes its seven-record limit. A
released seven-member household stands for **seven or more** residents.
The generated household has exactly seven people. The Profile combines
sizes five and up. Neither source gives exact seven-person counts for
the selected municipalities.

For each area, subtract the residents of homes of sizes one through four
and five people per larger home from the person target. With L larger
homes, E remaining people and z seven-person households, the simulation
requires E − 2z six-person and L − E + z five-person households. Thus
max(0, E − L) ≤ z ≤ floor(E / 2). The language cohorts require at least
11, 22 and 10 seven-person homes respectively under the published and
reconciled targets. In Saint-Adrien-d'Irlande all ten larger households
must have seven people. Its sample-based person target of 400 exceeds
the 100% private-household total of 395. Retain these inputs and report
the distinction. These bounds depend on the top code and rounding.

**Where the discrepancy entered.** The table gives mean counts per joint
language population over seeds 4401 and 4402 and both reconciliation
methods. The regional 7+ reference matches tenure alone. The conditional
estimate uses regional training frequencies of five, six and seven or
more, counting incomplete-age rosters and adjusting for the quarter of
age-complete homes withheld. Weight each allowable split by its
multinomial probability given L and E. This diagnostic omits the other
margins and does not set targets.

| Region | Old reference | Regional 7+ | Conditional estimate | Fractional | Previous → revised seven-person count |
| --- | ---: | ---: | ---: | ---: | ---: |
| New Brunswick | 5.8 | 57.2 | 108.0 | 32.01 | 32 → 32 |
| Ontario | 85.7 | 124.8 | 247.7 | 177.45 | 200.75 → 177.5 |
| Québec | 27.0 | 60.2 | 93.7 | 98.72 | 98.5 → 98.5 |

- Ontario's original integer fit protected owner counts only. Amaranth
  and East Garafraxa accounted for 95% of the net excess above the
  fractional estimate. In Amaranth, joint proportional seed 4402,
  3.92 fractional seven-person renters became 31. The revision selected
  four. The remaining regional gap needs municipal evidence about the
  sizes within the five-plus group.
- Québec's retained fractional weights already explain the result. Its
  municipal size and person totals put the conditional estimate near
  the realized count.
- New Brunswick has the opposite problem in the language tests. On the
  same 19 sites, the joint fractional count dropped from 111.82 without
  language controls to 32.01 with them. The three eligible direct
  seven-person owner outcomes are all children reporting French without
  English. Every seven-person candidate has at least three such members,
  even after borrowing adult profiles. No seven-person renter is available.
  Investigate child-profile support separately before revising generation.

**Selection changes.** The previous shortlist reintroduced CLI swap
households irrespective of their reuse penalty. It omitted unused
candidates with the same active controls. Two-person homes accounted for
23 of the 24 additional New Brunswick cross-area uses. Seven-person homes
contributed none of the net increase in either New Brunswick or Québec.
An isolated substitution check found omitted alternatives for 40 of 86
and four of ten uses respectively. The revised offline search includes
unused equivalents and tests simultaneous exchanges of whole households.
It reserves each new non-economic profile only once across the region.
Keep the original incumbent when a proposed change fails a check.

Keep each municipal seven-person owner count. Balance the renter
references separately using the rounded sum of fractional renter counts,
subject to the local size bounds and support. Select compatible proposals
across municipalities and recheck against the original assignment after
the last exchange. The solver may return a time-limited feasible solution.
No claim of optimality follows.

**Paired reruns.** Repeat the 36 CLI calibrations on the frozen candidate
pools. All 744 fractional weight and swap vectors reproduced exactly.
Restart the offline selection from the earlier verified integer solutions
to isolate the effect of the new exchanges. Each arrow below compares
the previous and revised selection for the same joint language runs.
Reuse counts sum across both seeds and methods. Agreement rates are
averages of supported multi-person households' response-flag agreement.

| Region | Cross-area IDs | Repeats within areas | Cross-area profiles excluding money | Agreement |
| --- | ---: | ---: | ---: | ---: |
| New Brunswick | 86 → 0 | 48 → 3 | 204 → 134 | 85.58% → 85.53% |
| Ontario | 92 → 47 | 64 → 34 | 112 → 67 | 82.90% → 82.87% |
| Québec | 10 → 0 | 17 → 4 | 29 → 19 | 82.17% → 82.22% |

Ontario's 47 remaining uses comprise 21 six-person and 26 seven-person
households. Proportional reconciliation left 20 and even allocation
left 27. Some areas had no fresh supported seven-person candidates.
Across all 36 populations, including both generation methods and broad
runs, cross-area uses fell from 1,094 to 116 and within-area repeats
from 1,000 to 121. The revised replenished baseline had 29 Ontario
cross-area uses in the language tests. Generation methods can still
differ in reuse. Distinct candidate IDs can share all non-economic fields.

**Validation.** Both regional seven-person tenure totals matched their
rounded fractional sums in every run. Municipal renter allocations are
search preferences. Deviations fell from 142 to 38 of 744 fits and from
a maximum of 32 to three households. All adjusted counts, original
language-test residuals, conditional adult share limits, protected owner
counts by area and degree-holder counts in large owner households held.
No fit exceeded the eight-copy limit. Monthly costs by tenure stayed
within $10 of the fractional means and of the previous selection.
Maximum local shifts from that selection were $495 in mean income per
recipient and $4,799 in mean dwelling value. Income and value reporting
coverage stayed fixed. Bedroom safeguards passed, with 4–43 reverse
flags per run for review. Matched language agreement moved by less than
0.12 percentage points in every run.

Keep the experiments outside production. Preserve the distinction between
the Profile sensitivity test and verified private-household controls.
Local evidence, commands and linked outputs are under
`runs/mt-review/expanded/transfer/revision/`.

### New Brunswick large-household donor study

**Decision.** Keep the fallback in the offline experiment. It removes a
systematic distortion in seven-person owner households and supplies a
previously absent renter category. It gives too little variety in renter
composition to use as a default.

**Source support.** The 2021 hierarchical file has nine New Brunswick
seven-row owner households and seven seven-row renters. Seven rows mean
seven or more residents. The simulator generates exactly seven. Renter
here includes dwellings provided by a local government, First Nation or
band under tenure code 2. The two mother-tongue flags record English and
French responses. Agreement on both flags does not establish a common
language.

Only three child profiles survived the original seven-person owner
screen. All came from one household and reported French without English.
The eight known-age children reporting English without French lacked
released gender. On the renter side, all 42 people in the six training
households lacked age. The one household with known ages was held out,
and all seven of its people lacked gender. No direct renter roster or
person donor survived. A valid dwelling alone cannot resolve that gap.

**Offline alternative.** Keep sizes one through six fixed in generation.
Keep the original seven-person owner dwellings and adults. Sample whole,
distinct children from 18 eligible New Brunswick owner profiles from
sizes five through seven. Estimate flag agreement only in same-tenure
training groups with at least ten usable households and a common adult
flag pair. Use the pooled eligible profiles otherwise. Check new donor
profiles against the local training rows even if a CART leaf spans
several provinces.

For renter composition only, check the under-15 applicability codes for
education, labour force and work activity together. The three indicators
agreed with each other and with every available age in the 361,915
released records. No missing age or gender was filled. Five training
households had usable adult status patterns. Only three shared a pattern
supported by complete five- or six-person renter templates with enough
distinct eligible adults. All generated seven-person renters therefore
have two adults aged 20–44 reporting married status and five children
under 15. The adults' relationship to each other is unknown.

A first trial required five distinct children from six eligible profiles
in larger renter homes. Only four reported English without French, which
forced at least one French response. The rerun kept four draws from the
larger homes and drew one additional, distinct child from the same
province and tenure at size four. Both seeds used four eligible dwelling
profiles and six eligible adult profiles. Screening and replenishment
retained 163 and 159 seven-person renter candidates.

**Separate the effects.** Average fractional seven-person counts across
seeds 4401 and 4402 and both reconciliations in the joint language arm,
on the same 19 municipalities, were as follows. The two intermediate
cases are diagnostic fits only.

| Change to seven-person pool | Owners | Renters | Total |
| --- | ---: | ---: | ---: |
| Previous pool | 32.01 | 0 | 32.01 |
| Add renters only | 16.54 | 52.40 | 68.95 |
| Redraw owner children only | 114.32 | 0 | 114.32 |
| Both changes | 98.45 | 19.80 | 118.25 |

The owner child pool explains most of the change before integerization.
The two interventions interact. With both in place the result is closer
to the earlier 107.98 conditional size diagnostic, but exceeds the
tenure-matched regional comparison of 57.19. Neither is a municipal count
of exactly seven residents. At fixed population and 5+ household totals,
each additional seven-person household also implies one more five-person
and two fewer six-person households.

**Three-region verification.** Repeat both generation arms, both seeds
and broad, proportional and even controls. All 744 municipal fits across
36 populations converged within 0.01. All 50 or 54 adjusted cells matched
exactly after bounded selection. Absolute residuals against the original
Profile language rows remained 70 in New Brunswick, 65 in Ontario and
100 in Québec per sensitivity run. The previous source and feasibility
exclusions still apply. The language proxy remains experimental.

For New Brunswick, recompute the initial bounded solution and the guarded
exchanges. Keep local owner counts at the new apportioned fractional
references. All regional renter counts reached their rounded references.
Seven of 264 local renter suggestions differed by one or two households.
All original safeguards held, including positive support, the eight-use
ceilings, protected adult and owner composition, bedroom capacity and
sharing, local economic limits and separate monthly cost checks by tenure.
The unchanged Ontario and Québec pools were recalibrated. Every weight
and initial swap matched, so replay the saved bounded decisions and
verify the safeguards and all four files in each fresh archive. All 96
files matched their earlier contents.

The following figures describe the four joint language runs per region.
Reuses are totals across runs, counted independently inside each run.

| Region | Seven-person owners per run | Seven-person renters per run | Extra cross-area ID uses | Within-area ID repeats |
| --- | ---: | ---: | ---: | ---: |
| New Brunswick | 98–99 | 20 | 4 | 15 |
| Ontario outside Toronto CMA | 159–179 | 7–10 | 47 | 34 |
| Québec outside Montréal CMA | 89–97 | 3–8 | 0 | 4 |

In New Brunswick the previous ID totals were zero and three. All four
new cross-area uses involved two- or three-person homes. Cross-area uses
of matching profiles after removing monetary fields fell from 134 to
104\. Among multi-person households matched on size and tenure, flag
agreement averaged 84.57% against 84.43% in the age-complete comparison.
The national CART package used the full source, so this check cannot
independently validate the entire model.

**Remaining problems.** All 20 seven-person renters had different IDs in
each run, with only 13–18 distinct person rosters after excluding income.
Only 2–5 of 140 people reported neither flag, compared with 16 of 49 in
the seven provincial source homes. Conversely, among six-person renters,
186 of the 192 occurrences of neither flag across the four runs matched
just two New Brunswick adult profiles from one source home. The remaining
six were child profiles found in the Newfoundland and Labrador portion
of the pooled CART leaf. These are repeated simulations and small,
geographically unmatched source counts.

Across 72 matched renter comparisons, mean absolute monthly shelter-cost
error rose from $132.53 to $136.67. Excluding Elgin it fell from $123.42
to $121.40. Elgin's mean fell from $470–475 to $360–365 against a withheld
$760. Regional conditioning placed high weight on zero-cost outcomes in
a small donor group. The $10 limits protect each selection against its
own fractional and bounded references. A change to the underlying pool
can shift both references. Review support for zero-cost housing and
unknown subsidies separately before adoption.

The [offline helpers](../../scripts/regional_donors.py) and their
[tests](../../tests/test_regional_donors.py) use no embedded microdata.
Local protocols, run comparisons and linked populations are under
`runs/mt-review/expanded/donors/`.

### Large renter households, language support and monthly costs

**Decision.** Keep the revised generation and selection offline. Both
improve specific problems. The six-person owner supply and its effect on
renters remain unresolved. The most encouraging cost result depends on
one municipality.

#### What changed

The 2021 New Brunswick experiment held dwellings, draw counts and all
profiles outside six- and seven-person renters fixed before fitting. It
used the same two seeds, training partition and municipal screens as the
[donor study](#new-brunswick-large-household-donor-study). The original
national CART package used the full source. Matching new keys to training
records and checking the age-complete holdout cannot independently
validate that entire package.

- **Composition.** Draw a supported seven-person adult status pattern
  first, then a complete template with that pattern, trying six, five
  and finally four-person renter households. This keeps a pattern with
  many candidate templates from acquiring extra weight. Four-person
  homes unlock two more patterns. The five usable training patterns
  now support households with three, four or five children under 15.
  Six-person renters retain the two observed age-complete templates.
  No detailed age, gender, relationship or flag was imputed.
- **Language.** Require whole eligible New Brunswick renter profiles,
  with distinct members, matching age bands and marital status groups.
  Retain the regional adult draw. When adults share a flag pair, estimate
  agreement with the children only with at least ten qualifying training
  households. Among four- through seven-person renters, agreement was
  30/31 for English without French, 8/10 for French without English and
  12/16 for neither. Use larger child donors first. A shared neither
  response needs the four-person pool for all child slots because there
  are no eligible children with that response in the larger renter
  strata. This is a model assumption. The four flags do not identify
  specific non-official languages.
- **Shelter costs.** Match zero and positive costs separately at every
  regional housing draw level. Keep the tenure, mortgage, condominium
  and subsidy restrictions and at least ten distinct donors. Retain
  the whole incoming bundle when support runs out. Zero cost alone
  does not identify a subsidy or tenancy arrangement.
- **Selection.** Two six-person candidates in seed 4402 matched complete
  training person rosters even after removing income. Exclude them
  throughout bounded selection and subsequent exchanges. Across both
  seeds, both generation arms and all control sets, the 562 six-person
  and 233 seven-person renter selections in the final trial had no
  complete regional training or holdout roster matches.

#### Why a second selection was necessary

The first revised trial produced more varied candidates, but the bounded
fit gave no weight in its child-count reference to seven-person households
with five children. All three age-complete training homes were owners.
The fit lost every seven-person renter household where everyone reported
neither flag. It also selected 209 six-person renter households across the
four joint language runs, 201 with no children under 15.

The second selection kept the same candidate pools, CLI fractional weights
and initial swaps. It used the three concordant age-universe fields for
child-count frequencies in 33 six-person and 15 seven-person training
households. It added soft penalties for departing from each area's fitted
six- and seven-person renter counts, all-adult, zero-cost and two-adult
counts. In the language scenarios it also tracked agreement, households
reporting neither flag throughout and people reporting neither flag in
household units. Identical reference rows count once. No additional
municipal targets were imposed.

#### Paired results

The New Brunswick joint language arm covers the same 19 municipalities,
14,305 households and 33,870 residents per run. Counts below sum the four
replicates. The diversity measure counts distinct unordered person rosters
within each run after removing income, IDs and destination geography.

| Measure | Previous | Revised donors and costs | Revised selection |
| --- | ---: | ---: | ---: |
| Six-person renter rosters / selections | 8/97 | 199/209 | 131/140 |
| Six-person renters with no children under 15 | 93/97 | 201/209 | 113/140 |
| Six-person renters with zero monthly cost | 78/97 | 186/209 | 122/140 |
| Seven-person renter rosters / selections | 64/80 | 67/67 | 64/67 |
| Seven-person renters with one flag pair throughout | 60/80 | 33/67 | 51/67 |
| Seven-person renters with neither flag throughout | 0/80 | 0/67 | 7/67 |
| People with neither flag in seven-person renter homes | 11/560 | 11/469 | 68/469 |
| Extra candidate ID uses across municipalities | 4 | 0 | 0 |
| Extra ID uses within municipalities | 15 | 18 | 13 |
| Extra cross-area uses of profiles excluding amounts | 104 | 96 | 77 |

Seven-person renter households now have two or three adult configurations
per run, up from one. Reporting neither flag rose from 2.0% to 14.5% of
their residents. The unmatched provincial comparison is 16/49 (32.7%).
The source is top-coded at seven and the municipal cohort is selective.
This comparison is descriptive. Overall multi-person agreement matched
by size and tenure was 84.80% against 84.44% in the comparison sample.

**Trade-offs.** No six- or seven-person renter ID repeated within any
New Brunswick run. In the broad-only joint generation runs, within-area
ID reuse across all sizes increased from 24 to 35. In the replenished
broad runs it rose from 26 to 39. Every six-person owner candidate had
four children under 15. The only six-person renter templates had zero
or four. Nineteen of the 33 training profiles by child count were thus
unreachable. All available six-person detached rental dwellings had
zero shelter cost. These limitations precede whole-household selection.

In the joint language runs, mean absolute monthly tenant-cost error fell
from $136.67 to $132.75 over 72 observed site comparisons. Elgin rose
from $360–365 to $460–470 against $760. Excluding Elgin, error increased
from $121.40 to $123.21. With the new fractional weights held fixed, the
zero-cost rule alone reduced error from $132.02 to $131.71. The entire
gain cannot be attributed to that rule. Mean error in recipient income
increased from $6,167 to $6,427. Owner cost and dwelling value errors
fell slightly.

**Verification.** The 36 recalibrations covered 744 municipal fits.
All converged within 0.01. Both New Brunswick selections and both
comparison regions matched all 50 or 54 adjusted cells and preserved
the original Profile residuals. All linked exports, positive support,
copy limits, age-share, degree, bedroom capacity and sharing, local
economic and tenure-specific cost checks passed. Ten of 264 final
New Brunswick municipal renter suggestions missed by one. All rounded
regional tenure references held. The two comparison regions reproduced
every weight and swap. Replaying their checked bounded selections
reproduced all 96 archive members byte for byte.

Ontario outside Toronto and Québec outside Montréal also need a
generation review. Among seven-person renter candidates only 1.8% and
5.2% respectively shared a flag pair throughout. This reached 2.9% and
18.2% after fitting, compared with 70.5% and 79.5% among seven-row
regional source households. Neither the small selected samples nor
these regional figures establish municipal targets.

Local evidence, commands, both selection variants and linked populations
are in `runs/mt-review/expanded/support/`. The final comparison and
population index are in its `balanced/` subdirectory.

### Six-person owner composition and detached rental costs

**Decision.** Keep the revised New Brunswick generator as a research
comparison. Both deterministic outcomes disappeared. The new pools
still lack some compositions, and the joint fits select substantially
fewer six-person renters. The tenure-specific selection trial also
reduces renter representation. Neither variant changes CLI defaults,
the shipped models or the status of the mother-tongue control.

**Owner support.** Seven age-complete New Brunswick training homes
supplied six layouts. Only the four-child layouts could be filled
from eligible size-six owner person records. In particular, the direct
bank lacked the necessary unpartnered 15–19 and 20–44 profiles. A child
here is any person under 15. The measure does not establish parentage.

For 27 training homes the education, labour-force and work-activity
universes agreed on who was under 15. The totals for zero through five
children were 6, 2, 7, 5, 6 and 1. These are weak provincial references.
An unknown age stays unknown. An incomplete adult status pattern
contributes only to the child-count distribution if the universes agree.
The [layout sampler](../../scripts/regional_donors.py) retains complete
adult status patterns, preferring direct layouts and then matching
complete age-band layouts at sizes five and seven. Child counts with no
supported layout drop out of the draw. The surviving counts keep their
relative frequencies. Each supported pattern is sampled before choosing
among its layouts, so more layout options do not give a pattern extra
weight.

Nine layouts support zero, two, three or four children. One and five
remain unsupported. All person profiles must have positive CART support
and local training matches at sizes five through seven, with the right
tenure and slot. After the joint adult draw, condition distinct children
on shared adult flags only with at least ten eligible training homes
and enough distinct keys. Screen complete local training roster matches
with monetary fields omitted for six-person owners and six- and
seven-person renters. Keep the whole-household bedroom and duplicate
checks. The original owner dwellings were retained. Some match only a
held-out dwelling within this split, so this is not a fully independent
test of dwelling generation.

**Detached rentals.** Both direct six-person detached rental dwelling
keys had a reported shelter cost of zero. SHELCO has no documented
missing or inapplicable code in the field inventory. The data do not
establish what rent the occupants paid. The
[dwelling sampler](../../scripts/regional_tenant_costs.py) draws a
whole, equally weighted training-supported profile from ten distinct
eligible outcomes. Seven come from size five, two from six and one from
seven. All match province, detached type, tenure, condominium, mortgage
and known unsubsidized status. Three report zero. Later economic
matching preserves zero versus positive status at every level and still
requires at least ten donors. After screening, 61 of 155 detached
six-person rentals across the two seeds had a zero, previously 185 of
185\. No source zeros were overwritten.

**New Brunswick outcomes.** Compare the previous balanced selection,
revised generation under that same selection objective and a second
selection on exactly the revised inputs. The second selection adds soft
under-15 frequencies within each tenure at size six, normalized over
supported counts. It retains the shared composition objective and all
hard safeguards. Counts below sum four separate joint-language runs
using seeds 4401 and 4402 with proportional and even reconciliation.
Each run covers 19 municipalities, 14,305 households and 33,870 people.
Roster uniqueness is counted within each run before summing.

| Measure | Previous | Revised generation | Separate tenure preferences |
| --- | ---: | ---: | ---: |
| Six-person owners by child count (0, 2, 3, 4) | 0, 0, 0, 466 | 238, 206, 131, 79 | 196, 199, 147, 130 |
| Owner child-count distance from training | 77.8 pp | 21.3 pp | 14.0 pp |
| Distinct owner person rosters excluding income | 343/466 | 472/654 | 512/672 |
| Owner households with the same flag pair throughout | 326/466 | 336/654 | 385/672 |
| Six-person renters | 140 | 46 | 28 |
| Detached six-person renters reporting zero | 122/122 | 15/41 | 12/25 |
| Extra candidate ID uses across municipalities | 0 | 0 | 1 |
| Extra ID uses within municipalities | 13 | 14 | 5 |
| Extra cross-area uses of profiles excluding amounts | 77 | 114 | 101 |
| Mean absolute monthly renter cost error | $132.75 | $125.41 | $124.72 |
| Mean absolute monthly owner cost error | $114.34 | $114.87 | $114.10 |
| Mean absolute recipient income error | $6,427 | $6,052 | $6,141 |
| Mean absolute dwelling value error | $20,481 | $21,289 | $21,031 |

Distance is half the sum of absolute differences between the child-count
shares in percentage points. The reference includes all 27 owner homes.
The revised generation eliminated repeated full child profiles within
six-person owner homes (previously 409 of 466 placements) and complete
local training roster matches (previously ten). A single layout with
only 24 possible person combinations supplies homes with no under-15s.
Their share rises from 14.8% in the fractional fit to 36.4% after
selection. The training reference is 22.2%. The new homes also have
less agreement on the two mother-tongue flags. A common flag pair does
not identify a common language.

The six-person renter count falls to 57.25 on fractional weights, 72
after swaps, 54 in bounded selection and 46 after regional exchanges.
Exact controls combine sizes five and above. No exact size-six by
tenure count is supplied. Renter layouts still have zero or four
children, leaving their child-count distance at 66.7 points in all
three experiments. Seven-person renter distance rose from 19.9 to
26.9 points after the generation change. Across 72 municipal renter
cost comparisons, 49 improved and 23 worsened. Error excluding Elgin
fell from $123.21 to $116.76. Elgin improved from $460–470 to $475–495
against $760. The household mix and weights also changed.

Of the 37 additional cross-area uses of combined profiles excluding
amounts, 31 came from single-person owners and six from six-person
owners. In the two broad-only joint-language runs, cross-area ID
repetition fell from three to one, within-area repetition rose from
35 to 36 and cross-area profile repetition rose from 73 to 79.

**Regional checks.** All 36 CLI fits across the two generation arms,
two seeds, broad comparison and two reconciliations converged for all
744 municipal cases with the same eligibility screens. The largest
fractional cell error was 0.009967. Final linked households matched all
50 or 54 adjusted cells. The original language residual sums per joint
run remain 70 in New Brunswick, 65 in Ontario and 100 in Québec. Six of
264 New Brunswick local seven-person renter suggestions missed by one.
All regional references held. The four extra tenure selections reuse
76 of those fractional fits. Positive support, linkage, copy ceilings,
age shares, degree, capacity, sharing, local exchanges and separate
$10 owner and renter cost bounds passed throughout.

Ontario outside Toronto CMA and Québec outside Montréal CMA retained
their existing generation inputs. All 24 recalibrations reproduced the
weights and swaps. Rechecking the frozen bounded selections reproduced
all 96 archived files. Final joint runs had one zero among 93 Ontario
detached six-person renters and none among five in Québec. In a separate
Ontario replenished comparison a positive incoming cost became zero
during legacy matching. The comparison files remain unchanged.

Both comparison regions already generate owner homes with zero through
five under-15s. In Québec the share with none rose from 4.5% in the pool
to 25% after selection, versus two of 31 withheld homes. The 21
municipalities require 4,002 children per run. The regional composition
template at the selected sizes implies 4,339–4,342. In-memory exchanges
that also protected the existing soft score reduced the zero-child
count from 130 to 119 of 520. These exploratory exchanges were not
incorporated into the comparison populations.

The local run index, commands, evidence, supplementary selections and
linked populations are in `runs/mt-review/expanded/six/`. See
[the owner checks](../../tests/test_regional_donors.py) and
[the rental checks](../../tests/test_regional_tenant_costs.py) for
synthetic regression cases.

### Allocating children across sizes and tenures

**Decision.** Keep both exchange methods experimental. The paired
replacements reduce drift from the local fractional allocation. Their
agreement with withheld households improves in Québec, changes little
in Ontario and deteriorates in New Brunswick. An extra training check
limits the last regression but also limits the local gains. No production
defaults or source controls changed.

**What changed during integerization.** Here a child means a resident
under 15. The Census controls fix that total within each municipality
but do not specify how many children live in each size and tenure.
The original bounded objective uses a child-count distribution by
household size pooled across both tenures. At the realized sizes it
would require about 5,688–5,690 children in New Brunswick against a
target of 4,925. Its implied total also exceeds the local target in
16 of 21 Québec and 8 of 18 Ontario municipalities. Transfers away from
large families can occur even with little aggregate conflict, as in
Ontario. Candidate composition and the number of renter households
selected at each size also affect the result.

These are four-run averages for joint language generation with the
additional language margin. Each pair compares fractional allocation
with the previous six-person experiment's final selection. Regions are
the participating municipalities, with Québec outside Montréal CMA
and Ontario outside Toronto CMA. The rental column overlaps the size
columns.

| Region | Exact under-15 total | In size 2–3 | In size 5+ | In rentals |
| --- | ---: | ---: | ---: | ---: |
| New Brunswick | 4,925 | 997 → 1,277 | 2,046 → 1,595 | 442 → 424 |
| Québec | 4,002 | 887 → 1,075 | 1,557 → 1,368 | 237 → 210 |
| Ontario | 4,468 | 716 → 878 | 2,134 → 2,001 | 364 → 294 |

To isolate allocation, multiply the fractional mean number of children
in each municipality, size and tenure by the number of households actually
selected in that cell. Sum the absolute child-count differences. This
conditional measure can count a shift in both its source and destination.
From CLI swaps to the local bounded fit it rose from 406 to 993 in
New Brunswick, 462 to 584 in Québec and 448 to 866 in Ontario. The
subsequent regional exchanges changed these values only slightly. Swaps
alone still left residuals, so their composition is a diagnostic only.

**Correction.** Start with the previously checked whole households and
find pairs of replacements whose signed person-control changes cancel
exactly. Within each replacement keep household size, tenure and housing
controls fixed. Match protected degree counts, common flag-pair totals
and reporting coverage across the pair. Use only positively weighted
households with previously unused profiles, excluding the original roster
vetoes. Keep single-person households and six- and seven-person renters
unchanged. The [allocation helpers](../../scripts/regional_child_allocation.py)
bound the search to movements supported by both raw fractional child
totals and the conditional measure. A sampled shortlist limits the
number of candidate pairs. Failure to find an exchange does not prove
infeasibility.

Accept only improvements that preserve or improve the local renter
child total error, conditional child-count distribution error and
previous pooled template score. Retain all earlier checks, including
the exact adjusted counts, age shares, seven-person references, degree
counts, household linkage, bedroom checks, copy limits, income, dwelling
value, coverage, distributions and separate owner and renter shelter-cost
bounds. Check economic changes against both the original bounded and
previous final selections. The second variant additionally protects
the regional mean and distribution of child counts separately at each
size and tenure with at least ten training homes. It uses the full
training sample where age-dependent fields agree. This exploratory
check was devised after seeing the first comparison. No holdout records
or estimates enter selection.

**Results.** Both seeds (4401 and 4402), proportional and even
reconciliation, the replenished comparison arm and broad-only controls
were rerun in all regions. The 36 fresh CLI calibrations reproduced all
129,586,326 weight and swap rows. All 744 municipal fits converged within
0.01. The initial swaps left 13,980 total absolute residuals. Both final
variants matched all 39,056 adjusted cells exactly and kept the original
language residuals of 70, 100 and 65 per language run in New Brunswick,
Québec and Ontario respectively. The variants reuse the same fractional
fits. Counts across runs are repeated selections, not unique residents.

| Across 744 municipal fits | Paired exchanges | With training check |
| --- | ---: | ---: |
| Fits with lower conditional error | 396 | 198 |
| Fits with higher conditional error | 0 | 0 |
| Household substitutions in 498,600 placements | 2,310 | 794 |
| Reduction in absolute child-count error | 9.5% | 3.1% |
| Reduction after conditioning on realized household counts | 11.5% | 3.8% |
| Cross-area profile repetitions excluding amounts, previously 622 | 616 | 617 |

Candidate ID repetitions remained 117 across municipalities and 169
within them. All previously selected six-person renters were retained.
The largest owner and renter cost deviations across either variant were
$9.99966 and $9.98736. The extended search allowing offsetting construction
period changes found improvements in 414 fits but added little overall.

**Comparison with withheld homes.** Measure half the sum of absolute
child-count share differences within each size and tenure. Average over
multi-person cells with at least ten held-out households using the same
fractional household counts as weights. Lower is closer, in percentage
points. The four-run averages below use joint language generation with
language controls. Coverage is 97.2%, 98.8% and 100.0% of selected
multi-person homes, respectively.

| Region | Previous | Paired exchanges | With training check |
| --- | ---: | ---: | ---: |
| New Brunswick | 4.105 | 4.391 | 4.153 |
| Québec | 2.385 | 2.200 | 2.204 |
| Ontario | 2.580 | 2.563 | 2.569 |

Five-person New Brunswick owners illustrate the trade-off. Their mean
rose from 1.69 children to 1.75 with paired exchanges, moving toward
the fractional mean of 2.22 and away from 1.50 in 16 withheld homes.
Six-person owners had only three withheld observations. These unweighted
regional checks use the same survey as the national CART models. They
cannot establish true municipal distributions. The next test should
address the size-by-tenure mix during bounded selection itself, with
separate validation on new areas or a fresh split.

Local commands, paired diagnostics and both sets of linked populations
are in `runs/mt-review/expanded/allocation/`. See the
[synthetic regression tests](../../tests/test_regional_child_allocation.py)
for the movement, exact matching and training checks.

### Joint household composition during integerization

**Decision.** Keep the restricted integer fit experimental. The average
under-15 share moved closer to a fresh 2021 sample in all three regions.
Only Québec improved consistently across seeds and reconciliation methods.
Agreement with observed municipal household size by tenure hardly moved.
The released generator, CLI, web app and defaults are unchanged.

**Study design.** Compare the six-person study's original bounded
selections and final populations with revised versions of both stages.
Keep candidates, draws, controls, municipal cohorts and previously
certified regional reuse corrections fixed. Rerun the CLI calibration
and first swaps, then reoptimize the bounded selection within a restricted
set of decisions. This isolates composition from regeneration, a new
cross-area search and changes in the fractional fit. The earlier paired
child-allocation variants are separate experiments.

Use 4401 and 4402 with proportional and even reconciliation of the
exploratory mother-tongue controls. The primary comparison uses joint
language generation in 19 New Brunswick, 21 Québec outside Montréal CMA
and 18 Ontario outside Toronto CMA municipalities. A comparison pool and
broad-only controls expand the study to 36 regional runs and 744 municipal
fits in 70 distinct municipalities. Repeated fits share inputs and are
not independent samples.

**Candidate support.** With at least one person aged 15 or older there
are 56 combinations of size, tenure and under-15 count for sizes one to
seven. Seven represents a top-coded category. The four candidate pools
in each region agreed on the combinations present.

| Region | In training | In candidates | Training combinations missing | Affected training households |
| --- | ---: | ---: | ---: | ---: |
| New Brunswick | 47 | 37 | 10 | 20 of 2,588 |
| Québec | 54 | 53 | 2 | 7 of 14,340 |
| Ontario | 55 | 56 | 0 | 0 of 24,541 |

New Brunswick five-person renters had three or four children. Six-person
renters had zero or four. Four of six training homes in the latter group
had two or three. Québec seven-person rentals lacked zero- and six-child
arrangements. The gaps preceded bedroom and roster checks. None of those
checks removed the last candidate for a combination.

For each municipality consider cells with at least half a fractional
household. With other assignments held fixed, the full pool lacked
capacity for the nearest integer count in eight of 20,081 cells, all
in Limerick or Hudson, Ontario, seed 4401. In Limerick, 491 of 492
seven-person owners with two children conflicted with zero controls.
The remaining household had only three copies available against about
4.7 fractional households. A diagnostic shortlist using the original
4,000-wide ranking fell short in 144 cells. Another 2,590 had enough
shortlist capacity but no selected homes. Individual cell capacity
cannot establish simultaneous feasibility. This diagnostic fixes other
sites and does not reproduce the historical order or retries.

**Joint selection.** The [restricted solver](../../scripts/regional_composition_fit.py)
selects balanced pairs of whole households across municipalities in a
single regional integer problem. A pair can redistribute children or
exchange household sizes between tenures at sizes two through five.
Household counts at each size and tenure totals remain fixed separately.
Minimize absolute errors in joint household counts, child totals and
child totals conditional on the new numbers of homes. The last reference
uses each group's fractional child rate multiplied by its decision count.
Use equal weights for these three errors, counting local bounded scores
at half the weight of final scores, with a small cost per pair. The
original pooled template remains an error ceiling. Protect all three
scores, conditional histograms and renter child totals at both stages.
For groups with at least ten training homes protect regional mean and
distribution agreement in both counts and rates.

Require positive candidate weights, distinct unused profiles, no roster
vetoes, the existing copy ceilings, linkage, bedroom tests, age limits,
degree and language agreement, reporting coverage, seven-person
references, separate $10 tenure cost limits and prior income, value,
mortgage and distribution checks. Freeze singletons and six- and
seven-person renters. Allow up to 60 additional substitutions from the
remaining 4% municipal budget. The 24 fits already above 4% received no
additional changes. Reapply the same reserved regional changes to the
revised bounded selection and check the combined result.

Sample up to 500 pairs per complementary change. Stratify by composition
transition, retaining at most 320 options per municipality. Two pilot
solves on wider unscreened problems timed out. Restrict the integer
search to columns active in the continuous relaxation. All 36 final
restricted solves completed within the solver tolerance and reproduced
exactly. There is no optimality claim for choices outside this search.
The [regression cases](../../tests/test_regional_composition_fit.py)
exercise denominator changes, thresholds, competing choices, timeouts
and invalid incumbents.

**Fit and side effects.** The 36 fresh CLI calibrations reproduced
129,586,326 weight and swap rows in 669 seconds with two concurrent
jobs. This excludes the subsequent restricted searches, exports and
audits. Median preparation plus restricted solve time was 8.28 seconds
per regional case. All 744 fractional fits converged within 0.01. Initial
swaps left an absolute residual of 13,980. Both revised stages matched
all 39,056 adjusted cells exactly. Absolute residuals against the original
language source stayed at 70, 100 and 65 per language run in New Brunswick,
Québec and Ontario respectively.

| Error relative to local fractional weights | Reduction at bounded stage | Reduction in final output | Final fits improved |
| --- | ---: | ---: | ---: |
| Homes by size and tenure | 1.35% | 1.41% | 32 |
| Children by size and tenure | 3.70% | 3.86% | 180 |
| Children conditional on realized homes | 4.41% | 4.48% | 181 |

No municipal fit worsened on those scores. The separate count of homes
with at least one child moved further from fractional expectations in
one broad-only run in Saint-Charles, New Brunswick. Of 498,600 repeated
household placements, 1,418 changed in 182 fits. ID repetitions remained
117 across and 169 within municipalities. Cross-area profile repetitions
excluding amounts fell from 622 to 619. Mean absolute municipal error
increased by $0.03 for monthly owner costs, $0.08 for renter costs and
$3.26 for annual income, and decreased by $6.78 for dwelling value.
Zero-cost rental placements rose from 5,310 to 5,313. All 52 zero-cost
six-person detached rental placements stayed unchanged.

**Fresh validation.** Freeze the sources and scoring rules separately
from fitting. [Statistics Canada table 98-10-0240-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810024001)
provides municipal size by tenure from the same census as the controls.
Use owners and renters including government or band dwellings, combining
sizes five and above. Preserve published rounding. In 57 of 70 municipalities
the component sum differed from the published total by between −30 and +10.
Normalize the ten published cells and the fitted cells separately.

The [2021 Individuals PUMF](https://www150.statcan.gc.ca/n1/pub/98m0001x/2023001/cen21_ind_98m0001x_part_rec21.zip)
provides a separate person sample. Section A.2 of its guide and the
[2021 Hierarchical PUMF](https://www150.statcan.gc.ca/n1/pub/98m0001x/2023001/cen21_hier_98M0001X_rec21_hier.zip)
guide describe the distinct first-phase frames. Compare weighted
under-15 shares by size and tenure. Use the
[2016 Hierarchical PUMF](https://www150.statcan.gc.ca/n1/pub/98m0001x/2023001/cen16_hier_98m0002x_rec16_hier.zip)
to check the linked child-count distribution across years. Both
microdata checks use broader regions than the municipalities. Include
multi-person cells with at least ten reference records and use fixed
fractional people or households as weights.

Four-run means compare previous and revised final populations. Lower
is better in percentage points. The municipal and 2016 metrics use
total variation distance, the 2021 child metric mean absolute error.

| Region | Municipal size by tenure | 2021 child share | 2016 children per home distribution |
| --- | ---: | ---: | ---: |
| New Brunswick | 6.6727 → 6.6735 | 1.8410 → 1.8210 | 4.2503 → 4.2425 |
| Québec | 10.2806 → 10.2569 | 2.0387 → 1.9354 | 3.8763 → 3.7214 |
| Ontario | 10.0130 → 10.0172 | 1.2421 → 1.2364 | 2.6179 → 2.5988 |

Each child metric improved in eight primary regional runs, worsened in
three and tied in one. Omitting size seven retained the mean direction.
New Brunswick's gains came from proportional 4401. Both 4402 runs
worsened. Its fractional child-share error was 3.1942 points, higher
than either integer selection. Moving toward fractional weights alone
can therefore be misleading.

Only nine of 232 primary municipal fits changed joint counts. Three
municipal distances improved, four worsened and 225 tied. Two-person
households contributed the largest share of the remaining distance
in every region. The next experiment should examine size-by-tenure
support at shortlisting and in the original unrestricted household
selection. Review denominator, rounding and suppression compatibility
before using the joint table as a reference during fitting. Reserve
different municipalities for validation if that table is used to tune
the method.

Local inputs, per-case evidence, reproducible commands, stage checks
and 36 linked exports are indexed in `runs/mt-review/expanded/mixfit/`.

### Two-person tenure shortlists and integerization

**Decision.** Keep the existing defaults. The candidate mix improved,
but the two shortlists gave the same primary validation scores after
whole-household selection. Keep the published joint counts for
evaluation. They conflict with the current margins in most municipalities.

**Comparison.** Reuse the frozen 2021 candidates, economic draws and
regional corrections from the previous study. Cross seeds 4401 and
4402 with proportional and even mother-tongue reconciliation. The
primary comparison uses joint language generation with broad controls
and the language proxy in 19 New Brunswick, 21 Québec outside Montréal
CMA and 18 Ontario outside Toronto CMA municipalities. The replenished
pool and broad-only comparisons bring the study to 70 distinct sites,
36 regional runs and 744 repeated municipal fits.

The original shortlist overrepresented two-person renters. In 448 fits
the reserved rental candidates alone exceeded their fractional share of
the two-person slots. The [revised shortlist](../../scripts/regional_tenure_shortlist.py)
retained the eligible swap IDs and top 200 IDs per positive control at
width 4,000. It allocated discretionary two-person slots by eligible
fractional weight, first by tenure and then by presence of children
under 15. It preserved the other sizes, total length and existing
two-person groups. Renter-share error fell in 632 fits and tied in 112.
Detached rental representation worsened in all three regions.

Compare each municipal shortlist with its fractional renter share,
weighting by fractional two-person homes. Compare each final selection
with the published renter share among two-person households, weighting
municipalities equally. All entries are mean absolute percentage-point
errors in the primary runs. The two columns measure different outcomes.

| Region | Ranked → revised shortlist | Previous → either new final selection |
| --- | ---: | ---: |
| New Brunswick | 3.67 → 2.27 | 4.1039 → 4.1039 |
| Québec | 9.20 → 6.34 | 5.0560 → 5.0560 |
| Ontario | 5.90 → 4.00 | 5.2905 → 5.2798 |

**Integerization.** Start both searches from the same certified local
and final selections. Restrict new two-person households to the tested
shortlist. Allow compensating households from the larger eligible pool.
Exchange whole households to move both tenure counts toward their
fractional values while keeping the separate size and tenure totals
exact. Include compensating child placements in other municipalities.
The [regional solver](../../scripts/regional_two_person.py) selects at
most one plan per municipality, prioritizing tenure corrections,
then child allocation with a penalty for edits. It protects regional
training distributions at both stages and prevents collisions among
new profiles. Keep the previous solution available.

All regional choices were optimal among the plans offered. Local
searches were restricted to two seconds per solve. The revised
shortlist used 34 timed feasible solutions in 307 attempts. The
original used 27 in 296 attempts and one timeout yielded no plan.
A separate calculation ignoring donor availability and many local
constraints put the primary ceiling at 241 exchanges before regional
composition checks and 177 after them. These are upper bounds for
the tested exchanges. The gap cannot be attributed to missing donors
alone. The initial full bounded objective remains untested with this
preference.

**Results.** The CLI reproduced all 129,586,326 ordered candidate
weights and swap counts. All 744 fractional fits converged within
0.01. Initial swaps left a summed absolute residual of 13,980. Both
integer searches matched all 39,056 adjusted cells at both stages.
Absolute residuals against the raw language source stayed at 70, 100
and 65 per language run in New Brunswick, Québec and Ontario.

Only Alberton, Ontario, seed 4402 with even reconciliation, changed its
two-person tenure counts among the 232 primary fits. Both searches
moved from 111 owners and 19 renters to 112 and 18. The published counts
are 125 and zero, with a separately printed total of 130. A numeric zero
cannot establish that a rental is impossible.

Across all 744 fits the revised shortlist led to 186 substitutions in
63 fits and the original to 120 in 38. Both shifted 27 two-person
households from rental to ownership overall. Against the previous
selection, the revised approach reduced absolute size-by-tenure error
by 0.454% and conditional child-count error by 0.461% relative to
fractional weights. Published renter-share agreement improved in nine
fits and worsened in two. Compared directly with the original shortlist
under the new solver, two improved, five worsened and 737 tied.

All roster, bedroom, cost, composition, edit and reuse safeguards passed.
ID repetitions stayed at 117 across and 169 within municipalities.
Cross-area repetitions of profiles excluding amounts stayed at 619.
The separate $10 limits on municipal mean shelter costs by tenure
cover all sizes. Among two-person groups with at least ten homes in
each selection, the largest shifts were $14.69 for owners and $25.85
for renters. The 36 revised linked archives matched their arrays,
including all 174,112 children under 15 across repeated placements.

**Control assessment.** [Table 98-10-0240-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810024001)
uses the 25% long form. The Profile uses 100% household sizes and
25% tenure counts, each reconciled to the household total. All 70 sites
passed the availability and suppression checks. Combine renters with
government or band dwellings for this crosswalk. The latter have
published zeros here. Keep sampling uncertainty and independent
rounding visible. In Morin-Heights, 830 owners plus 85 renters give
915 two-person homes against a target of 990.

For N two-person households and overall tenure totals O and R, feasible
two-person owner counts run from max(0, N − R) to min(N, O), with the
remainder renting. Only 5 of 70 municipalities (3 of 58 primary) could
take both published counts exactly. None could take all ten raw
size-by-tenure counts. The renter count alone passes this elementary
test in all 70. That does not establish feasibility with linked donors.

No joint table value entered the fit. Even a hypothetical one-household
step toward fractional tenure counts would move away from the published
renter share in 60 of the 209 primary fits with a clear direction.
Reserve new validation municipalities before testing a soft renter-share
preference at the initial selection stage. Keep the published counts
unchanged and report the unavoidable disagreement separately.

Local evidence, scripts, checksums and linked populations are indexed
in `runs/mt-review/expanded/twofit/README.md`.

### Soft two-person renter share during initial integerization

**Decision.** Leave the preference off. Choosing whole households with
the renter share in the objective substantially improved agreement with
that share. The additional municipalities showed worse agreement on
two-person rental housing characteristics withheld from selection.

**Design.** Freeze the validation sites and scoring rules before
looking at their outcomes. Use the same 2021 broad controls, four
mother-tongue categories, seeds 4401 and 4402, and proportional and
even reconciliation. Reuse the ordered candidates, economic draws and
verified CLI calibrations at the 58 previous sites. Calibrate the seven
additional sites with the CLI. Treat each seed and reconciliation as a
separate population. The repeats use the same municipal observations.

The [preference row](../../scripts/regional_renter_preference.py) counts
two-person renters, including provided dwellings. Multiply the exact
two-person Profile margin by renters divided by the sum of the two
published tenure cells in
[Statistics Canada table 98-10-0240-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810024001).
Keep this goal fractional. Charge four objective units per household of
absolute deviation, the existing child-composition weight. A zero
estimate carries a penalty for choosing renters but allows them. Reject
flagged or unavailable cells and an empty denominator.

Solve the initial bounded household assignment twice with the original
ranked shortlist, copy penalties, signature incentives, adult and
economic limits, and age and composition terms. Only the new row and
its cost differ in the objective. Protect the same seven-person counts
by tenure in both assignments. For existing sites reserve capacity for
the previous feasible solution in later municipalities and retain those
IDs on the shortlist. For additional sites apportion the seven-person
references from fractional weights subject to the size totals. These
common protections make this a matched comparison with a newly solved
baseline. Do not compare its effects directly with the earlier studies'
final populations after replacements.

**Validation coverage.** Cramahe, Ontario (2,605 homes), was the only
entirely new eligible municipality. Its two reconciliation methods give
identical targets. The six Québec municipalities had earlier language
fits and were absent from the previous 70-site tenure study. All six
have distinct proportional and even targets. In New Brunswick, the
remaining three inconsistent size totals and two unsupported immigrant
and generation-status combinations left no new eligible site. Keep
those exclusions. There is no fresh New Brunswick validation claim.

Mean absolute renter-share error in percentage points, weighting
municipal fits equally. A win means a smaller absolute error.

| Sample | Sites | Fits | Baseline | Preference | Wins / ties / losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Previous New Brunswick | 19 | 76 | 4.1292 | 0.8358 | 71 / 5 / 0 |
| Previous Québec outside Montréal CMA | 21 | 84 | 5.1296 | 0.8870 | 76 / 6 / 2 |
| Previous Ontario outside Toronto CMA | 18 | 72 | 5.3233 | 0.1808 | 69 / 2 / 1 |
| Additional Québec | 6 | 24 | 3.7381 | 0.9184 | 23 / 1 / 0 |
| Additional Ontario | 1 | 4 | 8.7793 | 2.2535 | 4 / 0 / 0 |

Across the 28 additional fits the error fell from 4.4583 to 1.1092
points. Excluding the municipality with a published zero it fell from
3.9452 to 0.5281. Across the previous 232 fits it fell from 4.8620 to
0.6511. Twenty-nine previous fits lost all two-person rentals. All
had a published zero for that cell. Every municipality with a positive
estimate retained some two-person renters.

**What else changed.** Holding total tenure counts fixed moves rentals
to other sizes. Across the previous fits their joint household-size and
tenure distribution error rose from 10.20 to 10.75 points, and across
the additional fits from 9.67 to 9.73. The following checks use housing
cells withheld from fitting but drawn from the same long-form sample.
Require at least ten published homes and a positive model denominator
in both assignments. Compare the bedroom distribution by total variation
distance and the detached share by mean absolute error.

| Two-person renter housing, percentage points | Previous | Additional |
| --- | ---: | ---: |
| Detached share | 22.23 → 22.70 | 16.15 → 20.15 (24 fits) |
| Bedroom distribution | 41.73 → 42.25 | 46.93 → 49.12 (16 fits) |

Across the eight additional regional comparisons, under-15 share error
against the 2021 individual sample improved from 1.86 to 1.62 points
for sizes two and above. For two-person homes alone it worsened from
0.72 to 0.91. The 2016 linked child-count distribution also worsened
for two-person homes alone, from 1.50 to 1.87 points. These regional
samples cover broader areas than the selected municipalities.

**Safeguards and search.** All 260 fractional fits converged within
0.01. Both assignments matched all 14,040 adjusted cells, with the
same summed raw language residual of 1,060. Each assignment covered
174,520 repeated household placements and 410,960 people. Independent
recounts matched all 40 linked ZIPs. Both bedroom vetoes passed, the
adult-share shifts stayed within one percentage point and candidate
use peaked at eight. The existing acceleration accepted 210 baseline
and 203 preference solutions. The remaining initial fits used the
full shortlisted integer problem. Nine attempts timed out without
a solution, one baseline and eight preference. All recovered under
the existing retry schedule. No case required a prior assignment as
fallback. These time-limited fits do not establish global optimality.

Cross-area ID repetitions fell from 154 to 149, within-area repetitions
rose from 112 to 131, and cross-area profile repetitions excluding
amounts stayed at 289. Separate municipal mean shelter-cost differences
from fractional estimates for owners and renters stayed below $10.
This limit covers all sizes. In Hudson, Ontario, seed 4402 with even
reconciliation, mean shelter cost for two-person renters rose from
$791.75 (12 homes) to $1,250.64 (11). All renters moved from $894.74
to $902.11 against a fractional $899.51.

These are alternative initial populations. No replacements were applied
to the certified populations. Only 11 of 260 comparisons passed the
subsequent economic limits for replacements relative to the baseline,
and none met the 4% edit budget. Keep those safeguards. Before adoption,
test weaker penalties, sensitivity to small and zero estimates, and
protection for housing and child composition on further reserved sites.

The local protocol, source exclusions, archives, paired results and
reproduction commands are in `runs/mt-review/expanded/softfit/README.md`.

### Protected two-person renter preferences

Repeat the initial integer fit for all 65 municipalities with the same
2021 candidates, fractional solutions, economic draws, seeds 4401 and
4402 and both proportional and even reconciliation. Keep the 58 original
municipalities separate from the six additional Québec municipalities
and Cramahe, Ontario. Both cohorts had already been examined. These
comparisons measure sensitivity on the same sites.

Apply three penalty schedules to the absolute difference in households
from the unrounded two-person renter goal. Use the published renter
count to select the weight. The cut at 25 is experimental. It has no
role in interpreting suppression. Keep the original constraints and add
the following protections to all three initial fits.

- Retain each previously represented two-person tenure group, even
  when the published estimate is zero.
- For each two-person tenure, keep the share of homes with a child
  under 15 at least as close to the fractional fit as the baseline.
- For two-person renters, do the same for the detached share and
  the five-bin bedroom distribution, measured by total variation.
  Keep their mean monthly shelter cost within $10 of baseline.

Use the highest prior use of each candidate across schedules and
reserve enough copies for later baselines. Rescore the same feasible
alternatives, including the baseline, under each objective. Break
ties by smaller absolute error then solution label. The earlier
unprotected fit used a different search. Only comparisons among the
three protected schedules isolate the change in penalty.

**Renter shares.** The columns below give mean absolute error in
percentage points. Each municipality contributes four fits. The
penalties apply to published counts of zero, 1–24 and 25 or more,
respectively. These are errors on the share supplied to the objective.

| Initial selection | Zero (52 fits) | 1–24 (96) | 25+ (112) | All 260 |
| --- | ---: | ---: | ---: | ---: |
| Earlier baseline | 7.531 | 4.093 | 4.181 | 4.819 |
| Earlier preference without subgroup protection | 0.787 | 0.687 | 0.672 | 0.700 |
| Protected 4 / 4 / 4 | 4.730 | 1.565 | 0.954 | 1.935 |
| Protected 1 / 2 / 4 | 5.401 | 2.120 | 0.954 | 2.274 |
| Protected 0 / 1 / 4 | 7.070 | 2.187 | 0.954 | 2.633 |

The protected uniform penalty improved 191 fits and tied the baseline
in 69. It gave the lowest error of the three protected schedules in
each region and each seed and reconciliation combination. Reducing
the weights changed 18 and 31 selections, respectively. The zero
penalty still favoured a closer count as a tie-breaker in three
Ontario fits. Taking the other tied choices would add 32 placements
at zeros if later options stayed fixed.

All three protected schedules kept all 256 previously represented
two-person rental groups. At published zeros the baseline had 511
rental placements, the earlier preference 89, and the protected
schedules 335, 375 and 470. Independent enumeration of possible
whole-household counts under the size, tenure, representation, child
and housing limits requires at least 236 placements at zeros. In 43
of the 260 fits even that subset of the constraints precludes any
improvement over baseline.

**Separate outcomes.** The protection limits compare with fractional
estimates. Check actual changes against the earlier withheld housing
cells and regional child references using the same coverage rules.
The table compares the baseline with the protected uniform penalty.
All values are errors in percentage points.

| Measure | Original 58 sites | Additional 7 sites |
| --- | ---: | ---: |
| Detached share, two-person renters | 22.23 → 21.49 | 16.15 → 17.17 |
| Bedrooms, two-person renters | 41.73 → 40.78 | 46.93 → 44.61 |
| Under-15 share, two-person homes, 2021 | 0.57 → 0.49 | 0.72 → 0.68 |
| Child counts, two-person homes, 2016 | 1.32 → 1.15 | 1.50 → 1.46 |
| Other household sizes by tenure | 10.20 → 10.49 | 9.67 → 9.68 |

The two renter housing comparisons cover 168 original fits each
and 24 and 16 additional fits respectively. The child scores average
12 original and eight additional regional runs. Regional and
cross-year references have limited geographic comparability.
The weaker schedules sometimes improved the other sizes and the
additional two-person renter child results. Neither consistently
improved housing or child composition.

**Costs and reuse.** All municipal tenure means stayed within $10
of fractional estimates. Two-person renter means stayed within $10
of baseline. In Hudson, Ontario, seed 4402 with even reconciliation,
all three protected schedules retained 12 rentals averaging $783.33.
In the proportional run, mean shelter cost for Hudson's 72 two-person
owners rose from $831.94 to $1,014.28. The municipal owner limit
applies across all sizes and leaves this subgroup exposed.

Cross-area candidate ID repetitions rose from 154 to 203, 199 and
199\. Within-area repeats fell from 112 to 95, 92 and 92. The Ontario
4401 proportional run alone went from 27 cross-area repeats to 78
under all three schedules. Removing Bonfield from that calculation
leaves 25 and 23 respectively. Candidate use peaked at eight, with
both bedroom vetoes intact and adult shares within one point.

**Fit and failures.** All 260 underlying fractional fits converged
within 0.01. Each protected schedule retained 174,520 household
placements and 410,960 people across repeated fits, matched all
14,040 adjusted cells and left the summed raw language discrepancy
at 1,060. Independent recounts passed on 60 new and 40 earlier
linked archives. None of the changed initial fits met both the
later economic and edit limits. No certified population was edited.

The three schedules shared 574 solver attempts. Of 33 timeouts, three
returned usable selections. Bonfield was the only fit where no new
solution was found. All three schedules kept the baseline there
after twelve attempts. The 15 min 23 s fitting stage included about
nine minutes for that one municipality and excluded generation,
calibration and final audits. The searches do not establish global
optimality.

For Bonfield the published share gives a goal of 20.85 two-person
rentals. The child-share guard already requires at least 43. Giving
the solver the implied count bounds explicitly in a separate test
gave three feasible results in 1.64–2.77 seconds each, all with
43 rentals and three children. Keep the original child constraint
as some counts within those bounds are infeasible.

In a separate replay of Ontario 4401 proportional, keep the first
five municipalities fixed, add the implied range for Bonfield only
and refit all later municipalities. Bonfield took 5.8 seconds across
the three weights. Cross-area repeats fell from 78 to 22 for all
three schedules. All three linked exports passed, but the mean
share error over those 18 municipalities rose from 1.36 to 1.57
points for the protected uniform penalty. The replay changes later
choices and is excluded from the main estimates.

Retain the protected uniform penalty as an offline benchmark.
Before considering adoption, test the implied bounds across regions,
protect two-person owner costs and check other sizes and rental
housing on reserved sites. See `runs/mt-review/expanded/weakfit/README.md`
for the protocol, comparisons, linked populations and replay.

### Integer count bounds and two-person owner costs

Retain the uniform weight of four and all the earlier protections.
Add a $10 limit on changes in mean monthly shelter cost for previously
represented two-person owner households in each municipality. The
existing two-person renter limit also uses the initial baseline.
The separate all-size owner and renter limits use the fractional fit.

For each shortlist, enumerate the number of rentals from zero to the
fixed two-person total. Each count determines the number of owners.
Check both against the exact tenure totals and available copies. Test
whether integer child counts in each tenure and a detached count among
renters can meet the rate bounds. For the five bedroom bins, round
down each expected count and allocate remaining households in order
of largest fractional remainder. This gives the minimum possible
total variation for that denominator.

Send the smallest and largest surviving rental counts to the initial
relaxation, restricted integer search and full solver, including retries.
Keep every original constraint. Intermediate counts may still fail
and separate feasible counts need not coexist in a household pool.
Independent checks enumerate the count intervals and use dynamic
programming for the bedroom calculation.

**Scope.** Rerun all 65 comparison sites in New Brunswick, Québec
outside the Montréal CMA and Ontario outside the Toronto CMA. Use
both candidate seeds (4401 and 4402) with proportional and even
reconciliation. Reuse the 2021 broad targets and four-category
Profile language proxy. Run one objective with its own prior usage
and reserve enough copies for later baselines. The preceding study
shared candidates and solutions across three schedules, so historical
comparisons measure the combined workflow.

Of the 23 source-eligible municipalities without earlier fits, 16
have incompatible population and household-size targets. Seven lack
support in both candidate pools. Keep these exclusions. Reserve ten
Québec municipalities outside all earlier tenure comparisons with
200–950 households and different reconciliation vectors. These were
in the earlier 43-site Québec extension. They test transfer to other
sites for this intervention. There is no wholly unseen sample and
no new New Brunswick or Ontario site. Five of the ten published
10–20 two-person rentals, five published at least 25 and none
published zero.

**Renter share agreement.** Mean absolute errors in percentage
points against the supplied shares give each municipal fit equal
weight. The previous protected column is the uniform preference with
the renter cost safeguard alone at size two.

| Cohort | Municipalities | Baseline | Previous protected | New fit |
| --- | ---: | ---: | ---: | ---: |
| New Brunswick | 19 | 4.129 | 2.007 | 1.796 |
| Québec, earlier | 27 | 4.820 | 2.272 | 2.157 |
| Ontario | 19 | 5.505 | 1.384 | 1.718 |
| All earlier sites | 65 | 4.819 | 1.935 | 1.923 |
| Québec, reserved | 10 | 6.176 | — | 1.012 |

Against baseline, 236 fits improved and 64 tied, including 39
improvements and one tie on reserved sites. Against the previous
protected fit, 58 improved, 160 tied and 42 worsened. In Ontario,
excluding Amaranth for diagnosis only gives 1.451 points previously
and 1.443 now. Keep all sites in the main results.

**Independent comparisons.** For the reserved sites, average error
in the regional under-15 share among two-person households fell from
1.133 to 1.046 points. Two-person household child-count distribution
error against the 2016 linked reference fell from 2.401 to 2.227.
Among two-person renters these errors rose from 1.982 to 2.082 and
4.248 to 4.447 respectively. The references cover wider regions.

For the reserved sites, two-person rental detached-share error rose
from 28.685 to 30.042 points in 40 comparisons. Rental bedroom
distribution error rose from 49.135 to 50.126 points in 36. Among
the five smaller rental groups, detached error rose from 42.076
to 46.583 points. The protections measure differences from the
fractional estimates. Withheld housing cells from the same sample
can favour different selections.

**Costs and reuse.** All 300 previously represented two-person
owner groups and 296 renter groups survived. Maximum absolute mean
monthly shelter-cost shifts from baseline were $9.9934 and $10.00
respectively. On the 65 earlier sites, average absolute owner change
fell from $26.21 to $5.64. In Hudson, Ontario, seed 4402 proportional,
the two-person owner mean was $831.94 at baseline, $1,014.28
previously and $827.78 now. An exploratory check found large changes
at other sizes. Bonfield's five-person owner mean fell by $493.86
in the 4401 proportional run. These are changes between simulated
groups. Observed costs for those subgroups were unavailable.

Across the earlier sites, cross-area candidate repetitions fell
from 203 to 150 and within-area repeats rose from 95 to 103. For
the reserved sites cross-area repeats fell from two to zero and
within-area repeats rose from six to eight relative to baseline.
No changed fit passed both subsequent replacement screens. Leave
the original assignments intact.

**Checks.** All 300 underlying fractional fits converged within
0.01. All 16,200 adjusted cells matched exactly. Summed raw language
residuals remained 1,060 on earlier sites and 260 on reserved sites.
Recounts covered 68 linked archives including the comparators. The
24 new selections represent 197,320 repeated household placements
and 465,660 people. Both bedroom vetoes, copy limits, adult-share
limits and municipal costs passed.

Of 338 search attempts, 48 timed out and seven of those supplied
usable candidates. Five fits chose baseline over an alternative.
Three Amaranth fits exhausted all retries and kept baseline, both
proportional fits and 4402 even. The time limits preclude a claim of
optimality. All four Bonfield fits returned a new solution on the
first attempt. The 65-site fitting stage took 440 seconds with nine
workers. The separate ten-site stage took 227 seconds with four
workers. The stages overlapped and exclude upstream calibration and
final validation.

**Paired solver diagnostic.** Repeat just the first search in
Bonfield and Amaranth under both seeds and both reconciliations.
Keep the same prior usage, candidate options, owner and renter
protections and time limits. Compare the explicit count range with
letting the solver infer it. Check each solution against the explicit
range. Bonfield 4401 proportional produced a valid fit in 1.8 seconds
with the row and timed out without it. In Amaranth, both 4401
searches timed out with the row and found valid alternatives without
it in 17.3 and 23.5 seconds. Neither formulation solved Amaranth
4402 on the first attempt. The integer requirements are identical,
but solver paths differ. Keep these diagnostic selections outside
the primary populations.

Keep the changes experimental. The local protocol, linked populations,
independent checks and diagnostic results are in
`runs/mt-review/expanded/boundfit/README.md`.

### Amaranth timeouts and shelter costs at every size

**Question.** Did the three previous Amaranth timeouts reflect a
lack of suitable households? Could the same initial selection preserve
monthly shelter costs separately for owners and renters at sizes one
through seven? Repeat the 75 municipal fits at seeds 4401 and 4402
with proportional and even reconciliation. Use the original 2021
candidate pools, fractional weights, 14 broad margins and four-category
Profile language proxy. Retain the three prior cohorts, including
the ten Québec sites already used for tenure validation. No new
municipalities enter this comparison.

**Amaranth.** The preference for 430 two-person households is
430 × 35 / (370 + 35), or 37.16 rentals. With the previous two-person
protections, all four continuous relaxations reached that target.
Only 66–69 household copy decisions were fractional, but the usual
restricted search fixed 929–1,168 copies differently from baseline.
It could exclude a known feasible allocation. The unrestricted
solver also returned no incumbent in four 25-second diagnostic
runs. A separate bounded rental-count variable linked by an equality
helped in three cases. Across the alternative searches, all four
admitted 37 with the original safeguards. A timeout alone cannot
establish a conflict between the controls.

**Changes.** For each size and tenure occupied in the initial
allocation before the rental preference, require a positive count
and a mean monthly shelter cost within $10 of that original mean.
Apply the bounds to the realized number of homes. Keep zero-cost
records. An empty baseline group can gain households but has no
reference mean. Preserve the separate municipal owner and renter
cost bounds against fractional estimates, implied integer ranges,
two-person child and rental housing protections, adult shares,
seven-person tenure counts, bedroom vetoes and copy limits.
Reserve later municipalities' original allocations. Retain the
uniform penalty of four per household of absolute preference error.

If the original restricted search fails, keep households larger
than four or three at baseline and vary smaller households. Try the
nearest integer to the unrestricted relaxation's rental count, then
its neighbour towards baseline where distinct, then free counts.
These temporary restrictions apply only inside individual searches.
Check feasibility after rounding and retain the 4% objective gap
test against the unrestricted relaxation for early acceptance.
Keep the previous full integer fallback, retry schedule and final
comparison with baseline. Full solves can return feasible incumbents
at the time limit. The study cannot establish optimality.

| Amaranth | Original renters | Two-person protection | All sizes | First attempt, seconds |
| --- | ---: | ---: | ---: | ---: |
| 4401 proportional | 74 | 74 | 38 | 8.8 |
| 4401 even | 77 | 35 | 37 | 5.2 |
| 4402 proportional | 71 | 71 | 37 | 39.8 |
| 4402 even | 79 | 79 | 37 | 7.5 |

All four used the first shortlist. Three succeeded in preliminary
searches. The 4402 proportional full search took 23.4 of its 25
seconds after the preliminary searches. A replay missed the time
limit and another reproduced the assignment. All four selections
were reproduced through the shared research helper.

In a separate 4401 proportional check, directly requiring 37 timed
out after 60 seconds. Starting from the 38-rental result, fixing
households larger than two made the local problem infeasible.
Allowing three-person households to change as well found 37 in
9.7 seconds with 266 substitutions. The original objective improved
and the gap to the unrestricted relaxation was 0.68%. Independent
checks verified all the original rows and cost limits. This shows
support at 37 for all four first-site problems under the stronger
rules. Keep the 38-rental result in the comparison since changing it
afterwards could affect later municipalities' available copies.

**All-size cost stability.** All 3,275 previously occupied size
and tenure groups survived within $10, including 1,096 with fewer
than ten homes and 311 with just one. The preceding study lost 54
rental groups at sizes three through six and shifted 1,971 further
means by more than $10. Across 3,221 groups common to all three
selections, the mean absolute change fell from $95.03 to $3.29,
the 95th percentile from $440 to $9.52 and the maximum from
$2,128.50 to $10. For example, 42 five-person owner homes in
Bonfield at 4401 proportional averaged $1,882.29 originally,
$1,388.43 with two-person protection and $1,881.98 with all sizes.

Counts changed in 1,409 occupied groups. Another 107 previously
empty groups gained 216 homes in 87 fits. No baseline cost limit
can apply to an undefined mean. There are no observed costs by
size here. Against municipal Census Profile estimates, absolute
owner cost error moved from $111.43 to $110.83 across 300 fits
and renter error from $118.26 to $118.78 across 284. The main
gain is stability relative to the initial synthetic selection.

**Two-person renter shares.** Errors below are mean absolute
percentage-point differences from the share used for fitting.
Every comparison retains timeouts and unchanged fits. All 37
Québec sites are outside the Montréal CMA and the 19 Ontario
sites are outside the Toronto CMA.

| Region or pairing | Fits | Original | Two-person costs | All sizes |
| --- | ---: | ---: | ---: | ---: |
| New Brunswick | 76 | 4.129 | 1.796 | 2.262 |
| Québec | 148 | 5.187 | 1.848 | 2.033 |
| Ontario | 76 | 5.505 | 1.718 | 2.133 |
| 4401 proportional | 75 | 4.986 | 1.762 | 1.961 |
| 4401 even | 75 | 4.863 | 1.722 | 2.229 |
| 4402 proportional | 75 | 5.150 | 1.896 | 2.238 |
| 4402 even | 75 | 4.998 | 1.827 | 2.037 |
| All | 300 | 5.000 | 1.802 | 2.116 |

Relative to baseline, 208 fits improved, 91 tied and one worsened.
Saint-René at 4402 proportional moved from 14 to 12 of 118 against
a goal of 13.11. Its overall objective improved, even though
renter-share error rose by 0.19 points. Against the preceding study,
45 improved, 163 tied and 92 worsened. The 27 baseline retentions
accounted for 81% of the net increase in share error.

On the same final shortlists, an optimistic calculation using
available copies, possible cost totals and integer rates put the
average minimum error at 1.047 points with the previous rules and
1.100 with all sizes. The lower bound rose in 11 fits. This
projection omits joint constraints. It cannot certify feasible
assignments or isolate all causes of the observed differences.

**Other outcomes.** Across 24 regional cohort runs the 2021
under-15 share error for sizes two through seven rose from 1.556
to 1.631 points, against 1.704 originally. Child-count distribution
error against the 2016 linked reference rose from 3.515 to 3.613,
against 3.740 originally. Among two-person renters the respective
errors rose from 1.277 to 1.444 and from 2.400 to 2.639. These
regional references cover wider populations. The rental bedroom
distribution error for two-person households improved slightly
from 42.618 to 42.498 points across 220 comparable fits. In a
separate check on 141 comparable three-person rental groups,
detached-share error rose from 26.99 to 30.80 points. Protection
against movement from a synthetic reference does not guarantee
agreement with published housing outcomes.

**Reuse.** Count each additional municipality using a candidate
within a cohort, region, seed and method. These repeats rose from
150 to 739, including 92 to 556 in Ontario. The seven fits that
exhausted retries accounted for 447 repeats in processing order,
compared with ten for those same fits previously. In 439 of the
447, an earlier municipality selected the candidate without any
earlier municipality having it at baseline. Reserving enough copies
for the later baseline allows this overlap. Excluding the seven
fits, repeats still rose from 140 to 292. Within-municipality
repetition rose from 111 to 146 across all fits.

**Checks and timing.** All 300 underlying fractional fits met the
0.01 tolerance. Recounting the 24 new linked populations gave
197,320 household placements and 465,660 people across repeats.
All 16,200 adjusted cells matched exactly. Absolute residuals
against raw language counts still summed to 1,320. All 72 linked
archives including comparators passed validation. The maximum
candidate use was eight. Neither bedroom veto was violated.

Fitting took 826.6 seconds with ten workers. Exports overlapped.
This excludes upstream synthesis, fractional calibration and final
audits. Median municipal time rose from 3.35 to 8.58 seconds.
Of 300 fits, 267 ended on the first shortlist. Preliminary searches
supplied 196 feasible candidates and full searches another 97.
Of 366 attempts, 83 hit a time limit and ten of those returned a
usable candidate. The baseline won against a feasible alternative
20 times. Seven other fits exhausted the four attempts and kept
baseline, two in Québec and five in Ontario.

Keep the results experimental. No changed fit passed the separate
economic and edit screens for replacing the original allocations.
Test recovery from a feasible incumbent and account for likely
reuse of candidates in later fallback allocations. Keep all limits
and test child and housing composition with independent evidence.
The protocol, diagnostics, site-level comparisons and linked
populations are indexed in `runs/mt-review/expanded/sizefit/README.md`.

### Regional reuse and recovery from feasible households

**Question.** Could earlier municipalities avoid selecting households
needed later? Could a search that starts from a verified feasible
allocation find better alternatives when the usual restrictions fail?
Keep all 75 municipalities, seeds 4401 and 4402, both language
reconciliations, the same candidate pools and original regional order.
Repeat initial integerization on the saved 2021 fractional fits. Retain
all 14 broad margins and the four-category Profile language proxy.
No municipality is new to this investigation.

**Reservations.** In the previous all-size run, 8,772 distinct candidate
IDs, counted separately by job, were used for the first time while
reserved in a later baseline. Of those, 678 reappeared in a later
selection. Reservations flagged 93% of the 728 reused IDs, but only
7.7% of flags predicted actual reuse. The fraction was 6.2% for sizes
one through four, 21.5% for five, 33.0% for six and 51.9% for seven.
The denominator for seven was only 81. There were 739 additional
municipal appearances since some IDs recurred more than once.

For the experiment, charge 12 objective units per selected copy when
a candidate has a future baseline reservation and has not already
appeared. This equals the prior charge for a single earlier use.
Apply the usual cost for actual prior use without a second surcharge.
Subtract every future reserved copy from the available capacity in
either case. Keep the existing ranking, supportive candidates, fixed
totals, municipal and all-size tenure costs and both bedroom vetoes.

**Recovery.** After the previous preliminary searches, start with
the cheaper of the feasible household solution and the baseline.
Keep every household larger than three in place and allow every
smaller candidate copy to change. If the two-person rental count
differs from the nearest whole count in the unrestricted relaxation,
try that count temporarily. When starting from baseline, also try
free counts through size three, four and five. This fixes decisions
around a feasible allocation using ordinary solver bounds. A temporary
target can still make a restricted problem infeasible.

Keep all original constraints and compare with the unrestricted
relaxation. Each early solution must pass the 4% objective test
before and after rounding and improve the starting score. Recheck
the realized households. Retain the previous unrestricted integer
search, time limits, retries and baseline comparison. Keep all fits,
including timeouts, and compare composition separately. A feasible
full incumbent returned at a time limit need not be optimal.

**Separate diagnostic.** On the original first shortlists for the
seven previous timeouts, hold the original prefix of assigned
households fixed. No trial fixing the nearest rental count while
varying up to three or four people per household qualified in 14
attempts. Three free-count alternatives qualified in two Québec
municipalities. None of the five Ontario cases qualified even when
the search could change households of five or six members. Several
local relaxations were already too expensive to meet the full gap
test. These time-limited trials do not prove infeasibility.

In Grenville-sur-la-Rouge, a free-count alternative removed all ten
overlaps with earlier municipalities but would share 172 candidate
IDs with all other fixed allocations, up from 12. A separate
25-second search with the new charge found 81 two-person renters
as well, eliminating overlap with future reservations but still
sharing 73 candidates with all other fixed allocations. Future
baselines are imperfect predictions of final selections. Do not
substitute either diagnostic result into the primary comparisons.

**Paired results.** Compare the previous all-size experiment with
the combined reservation charge and recovery. Count each additional
municipality using a candidate once within a regional job. Count
additional local copies separately. Error is the mean absolute
two-person renter-share difference in percentage points, weighting
each fit equally. The regional rows and the seed rows summarize
the same 300 fits.

| Subset | Fits | Cross-area repeats | Local repeats | Renter-share error |
| --- | ---: | ---: | ---: | ---: |
| New Brunswick | 76 | 70 → 23 | 39 → 32 | 2.262 → 2.252 |
| Québec | 148 | 113 → 5 | 43 → 23 | 2.033 → 2.449 |
| Ontario | 76 | 556 → 66 | 64 → 47 | 2.133 → 2.877 |
| 4401 even | 75 | 209 → 21 | 38 → 20 | 2.229 → 2.589 |
| 4401 proportional | 75 | 246 → 26 | 32 → 28 | 1.961 → 2.409 |
| 4402 even | 75 | 162 → 21 | 44 → 24 | 2.037 → 2.613 |
| 4402 proportional | 75 | 122 → 26 | 32 → 30 | 2.238 → 2.419 |
| All | 300 | 739 → 94 | 146 → 102 | 2.116 → 2.507 |

**Shared pools.** The 24 jobs preserve the separate cohorts of 58,
seven and ten municipalities. Repeated IDs within jobs fell from
728 to 86. Additional municipal appearances of non-financial
profiles fell from 885 to 238 and of full profiles from 37 to five.
However, the cohorts reuse candidate pools. Combining cohorts
within each region, seed and method gave 13,580 → 12,887 additional
municipal uses of the same candidate, a 5.1% reduction. Of these,
12,841 → 12,793 arose between independently fitted cohorts. The
pooled peak remained eight. The 87.3% reduction within jobs does
not describe a combined population.

**Recovery and accuracy.** Of 608 recovery solves in 219 fits, 470
hit a time limit. Recovery improved 47 baseline and 11 preliminary
starts. Against those 58 starts, renter-share error fell from
3.929 to 2.133 points, with 38 improvements and 20 ties. Across
all fits, 282 succeeded on the first shortlist. Of 334 attempts,
64 ended at a time limit and 25 of those supplied a usable incumbent.
The final comparison chose 225 alternatives, kept baseline over
70 alternatives and found no alternative five times. The previous
experiment kept baseline over 20 alternatives and exhausted seven
searches. In those seven cases, four rental shares improved and
additional municipal uses fell from 447 to seven.

Amaranth illustrates the risk. The goal was 37.16 two-person renters
out of 430. Both proportional searches exhausted their retries and
kept 74 and 71. Even reconciliation selected 37 for seed 4401. For
4402 it found 37 but preferred the original 79 on the revised score.
The earlier selections had 37 or 38 in all four fits.

Relative to the previous experiment 60 fits improved, 161 tied and
79 worsened. Relative to the original pre-preference baseline 175
improved and 125 tied. Holding the earlier alternatives and prior
uses fixed, charging future reservations would reverse 102 choices.
Those sites accounted for 89.6% of the net increase in error in
the actual rerun. This association cannot separate the effect of
the charge from recovery and changes in earlier assignments.

**Safeguards and validation.** Independently rechecked 72 linked
archives. Each selection covered 197,320 household placements and
465,660 people across the repeated fits. All fractional fits met
the 0.01 tolerance. All 16,200 adjusted cells matched exactly,
including 1,652 zeros. Absolute differences against the original
language cells still summed to 1,320. Positive support, implied
bounds, intact households, seven-person counts by tenure, adult
shares, bedroom checks, copy limits and future reservations held.

All 3,275 previously occupied size and tenure groups stayed within
$10 of their original monthly mean. Mean absolute movement across
these groups fell from $3.23 to $2.32. The reference precedes the
rental preference, so the two experiments could differ by as much
as $20. The 57 newly occupied groups contained 106 households and
had no original cost mean. Municipal owner and renter cost errors
against the Profile moved from $110.83 and $118.78 to $111.27 and
$118.72 respectively.

Across sizes two to seven the 2021 child-share error rose from
1.631 to 1.668 points and 2016 child-count total variation from
3.613 to 3.646. Both measures improved for two-person renters,
from 1.444 to 1.370 and 2.639 to 2.442. The child references cover
wider populations. Two-person renter detached-share error rose from
22.679 to 22.903 points on 232 comparisons and bedroom distribution
error from 42.498 to 42.860 on 220.

**Timing.** Parallel fitting took 952.7 seconds, previously 826.6.
Median municipal time rose from 8.58 to 11.99 seconds. Recovery
used 2,980 of 7,349 summed municipal seconds. Timing includes
resuming 13 jobs stopped by continuous auxiliary roundoff. Restore
only auxiliary values already within the existing tolerance to
their exact bounds, then recheck every constraint. The largest
correction was below 6.1 × 10⁻¹². No integer copy was clipped.
Exports overlapped. Generation, fractional fitting and the final
audits are excluded.

**Separate substitution test.** Target actual repeats after fitting.
Require identical contributions to all 54 cells and retain the
economic, edit, housing and composition screens. Recount temporary
linked exports. In the earlier fits 93 substitutions in 55 fits
reduced repeats from 739 to 646. In the new experiment eight in
five New Brunswick fits reduced 94 to 86. Pooled counts would
fall from 13,580 to 13,493 and 12,887 to 12,879 respectively.
Neither rental counts nor within-area repetitions changed. Leave
these proposals outside the primary comparisons.

**Decision.** Retain the original populations and defaults. No
changed full fit passed both separate screens for replacing the
original allocation. Test recovery independently, coordinate all
municipalities sharing a draw and prioritize actual overlaps over
a blanket charge for reservations. The protocol, linked outputs and
audits are indexed in `runs/mt-review/expanded/recoverfit/README.md`.

### Recovery and actual reuse across shared candidate pools

**Design.** Repeat the 75 municipal fits for seeds 4401 and 4402 with
both proportional and even reconciliation. Keep the 2021 candidate
pools, fractional fits, 14 broad margins, four-category language
proxy, economic draws and pre-preference cost references fixed.
Compare the archived all-size and reservation experiments with
three stages of the new run. No new holdout enters this test.

1. Run feasible-start recovery with the original charge for actual
   earlier copies only. Keep the same 24 independent jobs, controls,
   shortlists, hard copy reservations, unrestricted relaxation tests
   and full solver retries.
1. Carry actual usage, cost and composition information across
   cohorts sharing a region, seed and method. Apply the eight-copy
   limit to previous placements plus every remaining baseline
   reservation in that draw. Process the original cohort first,
   then additions, then the previously reserved sites. Reuse a
   first-cohort fit only while the preceding choices, reserved
   shortlist membership and effective copy bounds coincide. Solve
   again from the first difference. New Brunswick has one cohort.
1. Once all placements are known, target confirmed overlaps across
   each complete draw. Test the same matching separately on the
   independently fitted selections. Use whole positively supported
   households with a new non-financial profile and identical
   contributions to all 54 controlled cells. Check economic,
   composition, edit, capacity and cost limits after each edit.
   Keep the two-person rental counts and local repeat counts fixed.

Measure extra municipal appearances of a candidate across the
12 shared pools. Count extra copies inside the same municipality
separately. A candidate used twice in each of three municipalities
adds two cross-area uses and three local copies. Never count across
alternative reconciliations or generation seeds.

**Results.** The recovery-only rerun closely matched the earlier
all-size fit on the aggregate rental preference. Coordination was
the largest contributor to reducing reuse. The comparison below
uses the same 300 municipal fits. Error is mean absolute two-person
renter-share error in percentage points.

| Selection | Extra municipal uses | Local repeats | Error |
| --- | ---: | ---: | ---: |
| Original all-size study | 13,580 | 146 | 2.116 |
| Earlier recovery plus reservation charge | 12,887 | 102 | 2.507 |
| Recovery alone | 13,614 | 138 | 2.098 |
| Recovery and targeted substitutions | 10,496 | 138 | 2.098 |
| Coordinated recovery | 2,651 | 134 | 2.091 |
| Coordinated recovery and targeted substitutions | 2,221 | 134 | 2.091 |

Break down the same pooled counts by region and by draw. The last
column measures actual reuse after the cumulative substitution checks.

| Subset | Fits | Recovery | Recovery and substitutions | Coordinated | Coordinated and substitutions |
| --- | ---: | ---: | ---: | ---: | ---: |
| New Brunswick | 76 | 97 | 58 | 97 | 58 |
| Québec | 148 | 9,264 | 6,860 | 162 | 126 |
| Ontario | 76 | 4,253 | 3,578 | 2,392 | 2,037 |
| 4401 even | 75 | 3,433 | 2,650 | 1,234 | 1,013 |
| 4401 proportional | 75 | 3,436 | 2,633 | 177 | 140 |
| 4402 even | 75 | 3,355 | 2,584 | 1,079 | 923 |
| 4402 proportional | 75 | 3,390 | 2,629 | 161 | 145 |

**Recovery in isolation.** A recovery improved the starting score in
37 of 193 fits attempting it. Rental error improved in 24, tied in
11 and worsened in two relative to those starts. To check the decision
it displaced, hold the earlier municipal assignments and shortlist
fixed for each of the 37. Compare with the previous preliminary choice
in 16 cases and run the unrestricted fallback in 21, of which seven
found no incumbent within the attempt. Compare those seven to the
original allocation. This stops at the matched attempt. Rental error
was 3.977 points for these comparison choices and 2.418 for recovery.
The overall score favoured recovery in 26 and the comparison in 11.
These selected cases overstate the gain across all 300 fits.

**Actual reuse.** The 24 earlier job boundaries counted only 814 of
13,614 repeat uses under recovery alone. Coordination reduced overlaps
between cohorts from 12,800 to 1,907. Direct substitutions removed
another 430 pooled uses in 100 fits. A relaxed matching problem gave
an upper bound of 469 such substitutions before all cumulative checks.
Among 2,112 eligible repeats, 1,004 had no second candidate in the draw
with the same controlled contributions. The upper bound applies only
to the direct matching rules.

**Checks.** Independent recounts of 144 archives verified 197,320
placements and 465,660 people per selection across repeated fits.
All 16,200 adjusted cells matched, including 1,652 zeros. The sum of
absolute differences against raw language counts remained 1,320.
The 600 fit decisions and all 749 attempts passed the applicable
checks. Both paths exhausted retries eight times and retained feasible
allocations. No relaxation of copy limits, reservations, positive
support, adult composition, seven-person counts, bedroom vetoes,
integer bounds or cost protections was required.

The 3,275 original size and tenure groups remained occupied within
$10 of their initial mean monthly shelter cost. Mean absolute changes
were $3.07 under recovery alone, $3.40 after coordination and $3.42
after substitutions. Final owner and renter cost errors against the
Profile were $111.43 and $118.69. The 430 incremental substitutions
passed the local economic and edit checks. Against the original
preference-free allocation, only 13 changed final selections passed
both separate replacement screens. All 13 arose from substitutions
on retained baselines. Keep the research files separate.

Compared with the earlier all-size study, 55 rental shares improved,
202 tied and 43 worsened. The 12-pool child-share error moved from
1.506 to 1.483 points and child-count total variation from 3.425 to
3.376. Two-person rental detached-share error moved from 22.679 to
22.673 and bedroom distribution error from 42.498 to 42.146.
These checks use the same broader child references and observed
housing comparisons as the preceding studies. Better average scores
do not imply local agreement.

**Cramahe sensitivity.** This municipality accounted for 1,532 of
2,221 remaining shared uses. The two even fits exhausted retries and
accounted for 1,512 of those. Cramahe had the same adjusted targets,
weights, integer reference and baseline across reconciliations within
each seed. The earlier municipalities used different candidates.
Both proportional fits selected 117 two-person renters against a
preference of 90. Even retained 182 and 185.

Freeze each coordinated Ontario prefix and retry the first Cramahe
shortlist separately. Keep a copy fixed only when its binary decision
agrees with a relaxation endpoint in the verified feasible start.
Allow every disagreement to change across all sizes. Try zero and
then 180 additional free copies per endpoint for 25 seconds each.
Require improvement and the same 4% unrestricted bound before and
after rounding and on rescoring. Both even trials qualified, as did
4402 proportional. Reject the 4401 proportional trial outside the gap.
Keep both successful original proportional fits in this comparison.

In the two even trials the alternatives selected 122 and 121 renters
and shared 44 and 12 candidates with previous municipalities, compared
with 920 and 880 originally. Repeat the substitution and linked checks.
Across the two 19-site Ontario samples the resulting 246 and 131
repeat uses compare with 958 and 877 previously. Replacing only these
two pools in the primary comparison would give 763 extra municipal
uses, 128 local repeats and 2.052 points of rental error. This
follow-up was selected after observing the timeouts. Its results
remain separate from the primary experiment.

**Timing and decision.** Recovery alone finished after 23m 16s,
coordinated fitting after 28m 29s and all new cohort exports after
28m 40s from the first dispatch. These runs overlapped and shared
168 equivalent first-cohort calculations. This includes a disk-space
interruption and verified restarts. Generation, fractional calibration,
supplementary work and final audits are excluded. The 430 substitutions
took 28.2 summed seconds. Keep the methods experimental. Next test
the endpoint agreement rule across difficult fits and previously
unseen municipalities, varying processing order. Keep both the original
and targeted comparisons. The reproducible study and linked files are
indexed in `runs/mt-review/expanded/poolfit/README.md`.

### Endpoint recovery and geographic processing order

Repeat integer allocation on the same 75 municipalities in 2021.
Hold the fractional weights, candidate draws, adjusted targets,
support restrictions, cost references and copy limits fixed. Use
both generation seeds (4401 and 4402) and both four-category language
reconciliations (proportional and even). The 19 New Brunswick, 37
Québec outside Montréal CMA and 19 Ontario outside Toronto CMA
municipalities are the same samples used above. Each combination
represents 49,330 households and 116,415 people.

Use the previous coordinated sequence, its full reverse and one
shuffle per region. Apply each sequence across cohorts in the shared
pool, with the same shuffle for every seed and reconciliation.
Recompute actual earlier use and reserve every later fallback.
Replay earlier solver decisions only on the identical forward prefix.
Repeat the guarded substitutions after fitting in each order.

When the first search yields no usable alternative or the original
allocation wins on score, retry the first shortlist using the Cramahe
rule above. Limit each of its two searches to 25 seconds. Keep all
ordinary retries available on failure. Require strict improvement
and check the 4% bound against the unrestricted relaxation before
and after rounding and on rescoring whole households. This is a
gate on early acceptance. A full search may still return a feasible
incumbent at its original time limit. Exhaustion retains the original
feasible selection.

**Holding earlier assignments fixed.** Retry the eight previously
exhausted cases across seven municipalities. Both even Cramahe fits,
Grenville-sur-la-Rouge, St. Joseph and East Garafraxa recovered.
All five moved closer to the two-person rental preference. The
matched cases averaged 2.535 points of absolute renter-share error,
down from 6.325. Extra municipal uses against their unchanged earlier
assignments fell from 2,201 to 257. Local copies fell from 12 to four.
These totals describe eight individual decisions. They exclude the
impact on subsequent municipalities. Even with a fixed prefix, time
limits can change the solution. For example, Cramahe 4401 even
selected 107 two-person renters here and 122 in the first follow-up.

Dawn-Euphemia and Hudson timed out. Tudor and Cashel missed the 4%
limit with a 4.137% gap in the narrower search. In a separate
diagnostic, constrain the objective to the same acceptance limit and
ask for any feasible solution. Tudor and Cashel then shared no
candidates with earlier municipalities, down from 86. Its two-person
rental count remained 16 against a preference of 28.3. Hudson could
not reach that ceiling under either set of fixed choices.
Dawn-Euphemia again timed out. These findings concern restricted
searches only. Keep this extra test separate from the regional runs.

**Regional reruns.** Count distinct additional municipalities using
each candidate within the same regional draw and reconciliation.
Count extra placements inside one municipality separately. The
comparison uses the earlier 300 coordinated decisions after guarded
substitutions as the reference. The order rows below each repeat
those same 300 decisions. Rental error is the equally weighted
absolute two-person renter-share error in percentage points.

| Order | Before edits | After edits | Local copies | Full-profile overlaps | Rental error | Exhausted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier study | 2,651 | 2,221 | 134 | 51 | 2.091 | 8 |
| Original | 1,865 | 1,522 | 120 | 71 | 2.017 | 5 |
| Reverse | 1,441 | 1,158 | 212 | 41 | 1.991 | 6 |
| Shuffled | 2,380 | 1,915 | 147 | 65 | 1.976 | 11 |

Of 191 recovery attempts, 99 succeeded with only fractional and
disagreeing binary decisions open. A further 26 succeeded on the
second search. All 191 relaxation bounds and agreement masks were
independently reproduced. The largest accepted gap was 3.9963%.
Twenty-two decisions exhausted their retries. Another eight kept
the original selection on score. These were valid starting allocations.
The 22 exhausted decisions accounted for 4,018 of 5,686 additional
municipal uses before editing. An overlap is attributed to the later
municipality, even when it could only keep its original households.

| Extra municipal uses after edits | Earlier | Original | Reverse | Shuffled |
| --- | ---: | ---: | ---: | ---: |
| New Brunswick | 58 | 62 | 66 | 78 |
| Québec | 126 | 285 | 354 | 634 |
| Ontario | 2,037 | 1,175 | 738 | 1,203 |
| Even across both seeds | 1,936 | 283 | 466 | 1,185 |
| Proportional across both seeds | 285 | 1,239 | 692 | 730 |

The first three rows break down the same totals by region as the
last two by reconciliation. Ontario accounted for the aggregate
improvement. Both other regions worsened. Even improved across
both seeds in every sequence. Proportional worsened across both
seeds in every sequence. For Cramahe 4401 in the original order,
shared candidates after editing fell from 753 to 14 under even
reconciliation and increased from 11 to 767 under proportional.

**Order sensitivity.** At seed 4402 proportional, Morin-Heights
kept its original 2,215 placements. It went from first in the earlier
study to 34th in the shuffled fit. Earlier municipalities had
already used 515 of its candidates. After editing it still shared 382.
An eight-copy limit can protect feasibility while allowing substantial
reuse.

Repeat just the substitution visits in the original sequence on
the reverse and shuffled integer fits. Final repeats changed to
1,155 and 1,931. Most variation was already present after integer
allocation. Recounting only the 275 cases that selected an
alternative in every order gave 321, 392 and 340 repeats. The
excluded cases influenced the fits and these lower counts do not
measure achievable savings. Solver time limits also introduce
variation. No single order dominated.

**Fit and composition.** Each order had 16,200 exact adjusted cells,
including 1,652 zeros. The absolute discrepancy against the raw
language counts was still 1,320. All 3,275 originally occupied
size and tenure groups retained their monthly mean shelter cost
within $10. The checks also passed for separate owner and renter
means, supported candidates, bedroom suitability, protected adult
shares, seven-person owner and renter totals, cumulative edit
limits, linkage and all earlier placements plus future reservations.

Mean absolute under-15 share error against the 2021 individual PUMF
fell from 1.483 points to 1.456, 1.420 and 1.439 in original,
reverse and shuffled order. Child-count total variation against
the 2016 hierarchical PUMF fell from 3.376 to 3.357, 3.308 and
3.324 points. These are means across the 12 shared pools. Weight
size 2–7 and tenure cells by fractional people for the first measure
and fractional households for the second. Two-person renter housing
remains weak. Bedroom distribution error was 42.146 points before
and 42.144, 42.875 and 42.632 after, across 220 comparable cases.
The housing checks share the source of the rental preference.

Across pairs of orders, 43.00% to 47.48% of final placements
differed. Median municipal ranges across the three orders were
$1,161 for mean reported income among recipients, $6,930 for mean
reported dwelling value and 1.94 points for mortgage share.
These differences span independent allocations. Each guarded edit
was checked against the starting allocation within its own run.

**Timing and decision.** Ten concurrent workers completed fitting
in about 52m 28s. All 144 cohort archives and 36 combined linked
archives were ready by 52m 48s. This includes 96 ordinary first
attempts replayed on identical original prefixes. It excludes
generation, fractional fitting and later independent checks. The
local results, diagnostics and commands are indexed in
`runs/mt-review/expanded/orderfit/README.md`. Keep the method
experimental. Test repairs around a complete incumbent allocation,
accounting for actual regional overlap and local copies. Reserve
new municipalities for validation before changing defaults.

### One municipal search policy

**Scope.** This offline comparison uses the 2021 municipal data.
The public CLI, library and web defaults are unchanged. Each
policy starts with the same eligible households, fractional solutions,
verified starting allocations, regional references and 36 processing
orders from the [previous experiment](#endpoint-recovery-and-geographic-processing-order).
The 900 decisions cover the same 75 municipalities, two generation
seeds, two language adjustments and three orders. Repeated draws
measure sensitivity. The adjusted language margins remain approximate.

**Why simplify.** The previous policy selected 709 initial results,
125 endpoint recoveries, 16 results at the 8,000 setting, one at
16,000 and 19 on a longer return to 4,000. Thirty decisions retained
the starting households. All 43 calls to the widest unrestricted
integer search reached a limit. Its one winning incumbent was Tarbutt
and Tarbutt Additional, original order, seed 4401, proportional
adjustment. The audit counts selected results. Omitting a search
can also change every later decision in a shared draw.

**Common model.** Use the same positive fractional support rule for
six- and seven-person renter preferences everywhere. A province
indicator previously enabled those rows in New Brunswick. Median
available seven-person renter counts were 47 there, 10 in Québec
and 185 in Ontario. Among 3,464 potential soft rows for the 300
cases before varying order, 832 were empty on local support and 137
duplicated another row. Retain 2,495 distinct rows in 292 cases.
Their goals are fractional weighted counts. Preserve the protected
seven-person totals separately.

Keep the 54 adjusted control cells, adult shares, bedroom rules,
two-person composition and housing protections, owner and renter
shelter costs and occupied size-by-tenure limits. Retain the eight-copy
capacity across cohorts, charging prior uses and reserving all later
starting allocations. The two-person rental preference still has weight
four. Its observed count and the soft composition goals cannot override
a hard limit.

**Search.** Rank 4,000 candidates before protected additions, cell
coverage and expansion to copies. Solve the continuous relaxation.
Fix only copy decisions where the protected start and a relaxation
endpoint agree. Keep all sizes eligible. Require the solver, rounded
and reconstructed scores to meet the original 4% relaxation test
for an early improvement. If needed, free all copy decisions on the
same shortlist for one unrestricted attempt. Each integer call has a
25-second time limit. As before, the full solve can supply a feasible
improving incumbent at the limit. Require strict improvement over
the verified starting score, retaining the start on ties or failure.
Apply the same guarded exchanges and recheck both stages.

The [municipal model](../../scripts/municipal_fit.py) and
[solver](../../scripts/household_solver.py) separate these decisions.
The earlier retry schedules remain available for historical replay.
The comparison changes soft-row support, search and tie handling
together. It cannot identify the effect of each change in isolation.

**Results.** The table counts extra municipalities using an already
placed candidate after guarded exchanges. A candidate used twice in one
municipality and once in another contributes one extra municipal use
and one local copy. Rental error is the mean absolute two-person
renter-share error in percentage points. Each row compares the same
seed, reconciliation and order combinations in that region.

| Region | Decisions | Prior repeats | Common search | Prior error | Common error |
| --- | ---: | ---: | ---: | ---: | ---: |
| New Brunswick | 228 | 206 | 132 | 1.949 | 2.296 |
| Québec | 444 | 1,273 | 3,381 | 2.006 | 2.493 |
| Ontario | 228 | 3,116 | 4,643 | 2.018 | 2.670 |
| All | 900 | 4,595 | 8,156 | 1.995 | 2.488 |

Local copies fell from 479 to 276. Identical full-profile overlaps
across municipalities rose from 177 to 346. Repeats rose across
all four generation-seed and language-adjustment combinations in
aggregate. The mean range of two-person renter shares across orders
rose from 0.870 to 1.306 points.

The reduced attempt supplied 651 choices and the unrestricted attempt
supplied 135. The remaining 114 kept the starting allocation, up from
30\. Of those, 111 full calls reached their time limit without an
incumbent and three returned no improvement. The earlier restricted
call had also returned no incumbent in 44 cases. Tarbutt and Tarbutt
Additional retained its starting households on the previously winning
16,000 case. Rental error rose from 0.321 to 6.878 points there.

**Where opportunities were lost.** Charging overlap to the later
municipality, retained starts accounted for 7,103 of 8,156 final repeats.
Earlier choices also influence that count. At each retained start,
test the old selection using the new earlier placements and later
reservations. In 86 cases the shortlist lacked candidates needed to
represent the former choice. Restoring just the missing candidates
made all 114 old selections feasible. Only 62 scored better, including
56 needing those additions. Changing one selection could invalidate
the comparison for later municipalities. These are individual checks.

The unchanged exchanges removed 1,897 of 10,053 extra municipal uses.
Even the optimistic bound of 2,235 replacements under the existing
matching rules leaves at least 7,818. Revisiting matching in original
order changed the final count by only five.

**Validation.** Independent checks reproduced the relaxation and
selection scores. Both stages matched all 48,600 adjusted cells across
the three orders. The absolute discrepancy from raw language counts
remained 1,320 per order. All 3,275 occupied size and tenure groups
per order survived. Their mean absolute monthly shelter-cost shift
from the protected allocation fell from $3.66 to $3.54. All original
cost, composition, bedroom, usage, reservation and linkage checks
passed. Mean under-15 share error against the 2021 individual PUMF
rose from 1.439 to 1.469 points. Child-count total variation against
the 2016 hierarchical PUMF rose from 3.330 to 3.356 points.

Among the 2,125 local subdivisions, 23 source-qualified municipalities
had no earlier fits. Sixteen had incompatible size arithmetic. Seven
lacked joint candidate support. All 92 negative checks reproduced
those failures. Daveluyville, Saint-Paul-de-l’Île-aux-Noix and
Saint-Thomas were new to tenure fitting but appeared in earlier Québec
work. In 12 paired initial fits they retained all adjusted targets,
with cross-area repeats falling from 16 to four and renter-share
error rising from 1.67 to 1.78 points. These are supplementary results.

**Decision.** Keep the common model interface and explicit outcomes.
Retain the earlier method as the quality comparison. The shorter
search remains experimental. The last fit finished at 24m 20s and
the last of 36 combined linked archives at 24m 34s, compared with
52m 28s and 52m 48s previously. Both timings exclude generation,
fractional fitting and later independent checks. Worker schedules
differed and the previous run replayed 96 first attempts. Next test
guarded changes to a complete regional allocation. Require an unseen
eligible panel before changing defaults. The local study index is
`runs/mt-review/expanded/simplefit/README.md`.

### Coordinated regional repair of retained starts

**Decision.** Use the common search plus regional repair by default for
[prepared municipal pools](../small-area-reference.md#regional-municipal-fitting). It reduced household reuse in all three
regions in aggregate. The earlier search still produced lower average
two-person rental error and fewer repeats in 14 of 36 draws. These
are repeated measurements on the same panel. The installed fitter
processes one supplied traversal through integer selection. The
multi-order comparison and subsequent linked matching below require
additional inputs. Ordinary CSV calibration keeps its original default.

**Experiment.** Start with the [common municipal fits](#one-municipal-search-policy).
Hold their candidates, fractional weights, adjusted targets, protected
starts and 786 successful initial selections fixed. Revisit the 114
retained starts across 19 New Brunswick, 37 Québec outside Montréal
and 19 Ontario outside Toronto municipalities. For each region use
generation seeds 4401 and 4402, proportional and even adjustments to
the four language categories, and forward, reverse and shuffled
orders. Repeat the guarded substitutions and linked exports for every
draw. The 591,960 household and 1,396,980 person placements include
the same municipalities under all 12 conditions.

**Method.** Simply selecting among six archived final allocations per
municipality could only bring 8,156 repeats down to 7,652 in a separate
menu comparison. Instead, generate fresh whole-household options
using the actual placements in every other municipality. Reserve
additional copies for any intervening step at which later municipalities
still need their starting households. Use the same shortlist and
25-second integer calls. Also cap local copies and absolute two-person
renter-share error at their respective municipal starting values.

Enumerate combinations including the unchanged draw. Test both
options from the current order alone and options shared across the
three orders for the same municipality, seed and adjustment. Check
every intermediate reservation. Recompute each municipality's cost
against its own earlier placements. Require a strict improvement over
its protected start for any different allocation, and a lower total
score for the changed draw. Preview the unchanged substitution
procedure. Neither before nor after substitution may the draw increase
extra municipal uses, local copies, maximum usage or the sum of squared
uses. Prefer fewer final extra municipal uses, then lower concentration.
This searches a limited menu. It gives no global optimality guarantee.

Lock accepted changes. Revisit a retained start only after another
municipality in the draw changed. Three passes considered 114, 41
and 11 starts and replaced 71, 16 and one. Three accepted options
came from another order. Independent reconstruction of all 166
proposals reproduced the relaxation bounds. The largest gap on
the 71 restricted successes was 3.9601% against the 4% limit.
The trace preserves raw and rounded objective values. Only the final
whole counts were available for independent reconstruction. The
bound applies to the original proposal. Each selected combination
was checked again under its actual processing order.

**Results after substitutions.** Count one extra use for each
additional municipality sharing a candidate. Count any further use
within one municipality as a local copy. Mean errors below give
equal weight to each municipal fit. Units are percentage points.

| Region | Repaired / retained initially | Earlier repeats | Common repeats | Regional repeats | Earlier rental error | Common rental error | Regional rental error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| New Brunswick | 8 / 11 | 206 | 132 | 113 | 1.949 | 2.296 | 2.254 |
| Québec | 45 / 53 | 1,273 | 3,381 | 1,055 | 2.006 | 2.493 | 2.173 |
| Ontario | 35 / 50 | 3,116 | 4,643 | 1,681 | 2.018 | 2.670 | 2.037 |
| All | 88 / 114 | 4,595 | 8,156 | 2,849 | 1.995 | 2.488 | 2.159 |

| Comparison across regions | Earlier repeats | Common repeats | Regional repeats | Regional rental error |
| --- | ---: | ---: | ---: | ---: |
| 4401 even | 1,201 | 1,757 | 577 | 2.196 |
| 4401 proportional | 1,603 | 2,540 | 968 | 2.058 |
| 4402 even | 733 | 1,866 | 726 | 2.126 |
| 4402 proportional | 1,058 | 1,993 | 578 | 2.257 |
| Forward | 1,522 | 2,187 | 866 | 2.253 |
| Reverse | 1,158 | 3,049 | 1,262 | 2.114 |
| Shuffled | 1,915 | 2,920 | 721 | 2.111 |

The first four rows and the last three partition the same 900
decisions in different ways. Against the common search, 29 draws
improved on reuse and seven tied. Local copies dropped from 276 to
250 and repeated complete profiles from 346 to 123. The earlier
search had 479 and 177 respectively. The regional maximum stayed at
eight copies. Average renter-share range across orders fell from
1.306 to 0.921 points. The earlier result was 0.870.

**Hard checks.** Recounting the linked records matched all 48,600
adjusted control cells at each stage, including 4,956 exact zeros.
The absolute difference from raw language counts remained 1,320
per order at each stage. The language proxy still requires
reconciliation. Candidate support, protected adult shares, bedroom
suitability, seven-person tenure totals, child and housing protections,
owner and renter costs, prefix reservations, edit limits and linkage
all passed. Of the 26 remaining starts, 19 last unrestricted calls
timed out without an incumbent, six failed to improve and one fresh
option failed the processing-order score check. These outcomes do
not establish infeasibility.

**Expected discrepancies.** The two-person rental preference compares
the fitted renter fraction with the published renter fraction from
table 98-10-0240-01. Include government and band housing with rentals.
Apply the fraction to the exact two-person total. This can give a
fractional goal. Whole households, the jointly required margins and
candidate availability can prevent exact agreement. A published
zero in this optional comparison remains a preference. Keep a zero
in any of the 54 adjusted control cells exact.

Across the 900 fits, renter-share error improved in 66 and tied in
834 relative to the common search. The mean for the 88 repaired
cases fell from 5.500 to 2.138 points. Across all cases the median
was 0.918, the 95th percentile 8.182 and the maximum 16.923 points.
Twenty-two fits exceeded ten points. The maximum occurred in
Saint-Joseph-de-Kamouraska with 11 of 65 two-person households renting
against a published zero. One household changes that share by 1.54
points. Rounding alone cannot explain the gap.

**Other checks.** Mean absolute monthly cost drift from the protected
allocation across 9,825 occupied size and tenure groups was $3.91
versus $3.54 under the common search and $3.66 earlier. The maximum
was $10. External errors measure different quantities. Mean absolute
under-15 share error against the 2021 individual PUMF was 1.461 points
and child-count total variation against the 2016 hierarchical PUMF
was 3.346 points, compared with 1.469 and 3.356 under the common
search and 1.439 and 3.330 earlier. Two-person rental housing
remains weak. Detached-share error averaged 22.683 points over 696
comparable fits and bedroom distribution error 42.506 points over
660\. These comparisons share the tenure source. The panel has already
informed method development.

**Timing and records.** Regional repair took 10m 50s through the last
rechecked allocation and 11m 13s through the last combined archive.
This is additional elapsed time starting from saved common fits.
The previous common and earlier workflows took 24m 34s and 52m 48s
through export respectively. Worker schedules, overlapping checks
and reuse of prior results differ. These figures exclude generation,
fractional fitting and subsequent independent validation. The local
commands, error distributions, per-fit decisions, independent checks
and 36 synthetic population archives are indexed in
`runs/mt-review/expanded/regionfit/README.md`.

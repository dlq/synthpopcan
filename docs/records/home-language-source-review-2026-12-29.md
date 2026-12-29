# Home language in the 2016 and 2021 censuses

**Keep home language in validation for 1.3.0.** The two all-fields models
generate different answers. The 2016 model records **other languages
spoken regularly** at home. The 2021 model records the **language or
languages spoken most often** at home. Both concepts have public sources,
but applying a single margin to these two sets of fields would measure
different things. A 2016 pilot also shows that fitting person counts
can increase household reuse.

## What each question measures

Both questions cover all ages. For children who cannot yet speak, the
question about the main language concerns what people speak to them.
Languages used equally often can share the top position. Mother tongue,
knowledge of official languages and first official language spoken each
measure something different.

- In [2016, questions 8a and 8b](https://www.statcan.gc.ca/en/statistical-programs/document/3901_D18_T1_V1-eng.pdf#page=12)
  asked first about the main language or languages, then about additional
  regular use.
- In [2021, questions 9a and 9b](https://www12.statcan.gc.ca/census-recensement/2021/ref/98-500/003/98-500-x2021003-eng.pdf#page=7)
  asked first for all languages used regularly. Respondents reporting
  only English or only French skipped the follow-up about most frequent
  use. The published other-regular variable excludes the main languages.
  [Statistics Canada cautions against comparing other regular use over time](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810020001).
  Compare main-language results cautiously and retain the distinction
  between single and multiple responses.

### Hierarchical public use microdata files (PUMFs)

| Concept | 2016 fields | 2021 fields | Generated in the current all-fields profile |
| --- | --- | --- | --- |
| Most often | `HLAEN`, `HLAFR`, `HLANO` | `HLMOSTEN`, `HLMOSTFR`, `HLMOSTNO` | 2021 only |
| Other regular use | `HLBEN`, `HLBFR`, `HLBNO` | `HLREGEN`, `HLREGFR`, `HLREGNO` | 2016 only |

We checked the [2016](https://www150.statcan.gc.ca/n1/en/catalogue/98M0002X2016001)
and [2021 v2](https://www150.statcan.gc.ca/n1/en/catalogue/98M0001X2021002)
hierarchical CSVs and English SPSS dictionaries against all four SHA-256
digests in the [field inventory](../_static/hierarchical-pumf-field-eligibility-v1.json).
The six code lists per vintage matched. The archived candidate files
also confirmed which fields the current profiles generate.

Count every person once per concept. For most frequent use, take the
two binary English and French indicators together. The four groups are
English without French, French without English, both and neither.
Each may contain a non-official language. The first write-in field uses
1 for none, 2–10 for grouped languages and 88 for unavailable. Keep 88
in the two-flag denominator. It cannot establish the presence or absence
of a non-official language.

| Unweighted source records | Total | English without French | French without English | Both | Neither | Write-in unavailable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2016 | 343,330 | 232,225 | 69,942 | 2,184 | 38,979 | 15,520 |
| 2021 | 361,915 | 242,252 | 70,798 | 2,782 | 46,083 | 25,831 |

No person with both indicators off had write-in code 1. Among those with
neither flag, 3,177 in 2016 and 5,344 in 2021 had code 88.

For other regular use, all three fields are binary. The eight patterns
start with 000 for no additional language. The corresponding source
counts were 293,072 and 307,893. Across both vintages no person reported
English in both concepts or French in both. A non-official language was
present in both for 1,351 and 4,817 people respectively. Distinct
languages can share this category. Do not prohibit that combination.
These unweighted diagnostics describe the files and are unsuitable as
municipal targets.

## Geography and denominator

The [2016](https://www150.statcan.gc.ca/n1/en/catalogue/98-401-X2016043)
and [2021](https://www150.statcan.gc.ca/n1/en/catalogue/98-401-X2021007)
tract Profiles use 100% data excluding institutional residents. They
include some people outside private households. The same limitation
applies to the 2021 census subdivision (CSD) table
[98-10-0191-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810019101).
Table [98-10-0321-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810032101)
covers private households but stops at metropolitan areas and parts.

The [paired English and French tract fixtures](https://github.com/dlq/synthpopcan/tree/main/tests/fixtures/census)
agreed on the selected counts and symbols for tract `4210001.01`.
Compare published members by ID. Their independent rounding means that
even two totals with the same intended universe can differ.

| Profile | Most often | Other regular | Private-household 100% comparison |
| --- | ---: | ---: | ---: |
| 2016 | 381 = 4,415 | 650 = 4,410 | 834 = 4,320 |
| 2021 | 735 = 4,640 | 1066 = 4,640 | 335 = 4,435 |

The 25% sample sources below provide better candidates.

- **2016 CSD.** [98-400-X2016352](https://www150.statcan.gc.ca/n1/en/catalogue/98-400-X2016352)
  explicitly limits both roots to private households. Select total
  age, sex and first official language spoken. All 4,561 seven-digit
  CSDs had numeric cells. Roots 118 and 128 matched member 1 exactly in
  3,098 and 3,059 cases respectively. All other differences were five.
  On the same CSD codes in [98-400-X2016354](https://www150.statcan.gc.ca/n1/en/catalogue/98-400-X2016354),
  use total mother tongue instead of first official language spoken.
  Corresponding roots agreed within five and leaves within ten.
- **2021 Québec.** Select total gender and first official language spoken
  in Statistics Canada custom tables
  [CO-2482](https://desq.quescren.ca/en/dataset/pch-2021-co-2482-table1) and
  [CO-2613](https://desq.quescren.ca/en/dataset/pch-2021-co-2613-table1).
  The titles specify private households. The home-language members in
  both languages say that institutional residents are excluded. Check
  the counts against the published private-household sample totals and
  retain the wording conflict in any pilot.

| 2021 source | Areas | Complete | Both roots equal the table's private-household total | Both roots within five of Profile 1078 | Most-often root within five of Profile 735 |
| --- | ---: | ---: | ---: | ---: | ---: |
| CO-2482, tracts, member 48 | 1,480 | 1,461 | 1,245 | 1,461 | 258 |
| CO-2613, CSDs, member 34 | 1,282 | 1,162 | 944 | 1,162 | 411 |

Both home-language roots had identical counts in every complete case.
All differences from the table's private-household total were zero or
five. Profile 1078 counts people in private households in the 25% sample.
Match the Québec CSDs to the [provincial extract of 98-401-X2021006](https://www150.statcan.gc.ca/n1/en/catalogue/98-401-X2021006)
and tracts to 98-401-X2021007.
In tract `4210001.01`, both CO-2482 roots and Profile 1078 were 4,460.
This supports a private-household interpretation for research. It does
not establish national coverage, a DA or ADA series, or authority to
scale a short-form Profile into private-household counts.

## One-based source members

For main-language combinations use the following disjoint groups.
In 2021, include the separate multiple-non-official category in neither.
Never add a subtotal or detailed language branch to these leaves.

| Source | Root | English without French | French without English | Both | Neither |
| --- | ---: | --- | --- | --- | --- |
| 2016 Profile | 381 | 384 + 647 | 385 + 648 | 646 + 649 | 386 |
| 2016 352 and 354 | 118 | 119 + 125 | 120 + 126 | 124 + 127 | 121 |
| 2021 Profile | 735 | 738 + 1062 | 739 + 1063 | 1061 + 1064 | 740 + 1065 |
| 2021 CO-2482 | 580 | 583 + 907 | 584 + 908 | 906 + 909 | 585 + 910 |
| 2021 CO-2613 | 566 | 569 + 893 | 570 + 894 | 892 + 895 | 571 + 896 |

For other regular use take the three bits in English, French,
non-official order. Multiple non-official languages alone count once
in 001. Keep the separate 2021 all-languages root (Profile 724,
CO-2482 member 569, CO-2613 member 555) outside both margins.

| Source | Root | 000 | 100 | 010 | 001 | 110 | 101 | 011 | 111 |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 2016 Profile | 650 | 651 | 652 | 653 | 654 | 657 | 658 | 659 | 660 |
| 2016 352 and 354 | 128 | 129 | 130 | 131 | 132 | 135 | 136 | 137 | 138 |
| 2021 Profile | 1066 | 1067 | 1068 | 1069 | 1070 + 1077 | 1073 | 1074 | 1075 | 1076 |
| 2021 CO-2482 | 911 | 912 | 913 | 914 | 915 + 922 | 918 | 919 | 920 | 921 |
| 2021 CO-2613 | 897 | 898 | 899 | 900 | 901 + 908 | 904 | 905 | 906 | 907 |

### Disclosure and reconciliation

Retain quality indicators, missing values and published zeros separately.
Exclude a geography if a required cell is missing, suppressed, ambiguous
or duplicated. In both 2021 tables all incomplete cases had 9 in the
fourth quality digit and no complete case did. The fifth digit concerns
income. Applying it to language would lose three additional tracts and
79 CSDs with complete counts. See the [2021 data quality guidelines, table 2](https://publications.gc.ca/collections/collection_2023/statcan/982600062021001-eng.pdf#page=11).

[Random rounding](https://www23.statcan.gc.ca/imdb/p2SV.pl?Function=getSurvey&Id=152274)
allows parent and child counts to disagree. The selected leaves in all
four sample products were multiples of five. None was five and the
smallest positive value was ten. In 23 complete tracts and 39 complete
CSDs the main-language multiple subtotal was positive with five zero
children. A published zero alone does not establish impossibility.

| Root minus sum of disjoint leaves | Most often | Other regular |
| --- | ---: | ---: |
| 2016 352 | −25 to +20 | −25 to +20 |
| 2016 354 | −20 to +20 | −25 to +20 |
| 2021 CO-2482 | −15 to +55 | −20 to +55 |
| 2021 CO-2613 | −15 to +90 | −15 to +50 |

These are observed differences. They cannot justify a universal rounding
tolerance. Keep raw and adjusted vectors separate. Require documentation
of small-count treatment before accepting a reconciliation policy. Never
allocate a positive parent to suppressed children, create unsupported
language combinations or silently rescale a conflicting denominator.

## Bounded tests with linked households

We reused the [mother-tongue pilot](mother-tongue-source-review-2026-11-22.md)
candidate pools. The comparisons below describe those earlier models.
They do not measure the later regional duplicate-removal pass.

### 2016 Cramahe (3514014)

Table 352 gave 6,355 people and the other-regular vector
`[6220, 25, 40, 70, 0, 0, 0, 0]` in the column order above. We supplied
those eight counts unchanged with the 14 broad margins, then repeated
with the four mother-tongue groups. Both new runs passed linked validation.
Independent recounts from fractional weights and whole placements matched
the reported residuals. All four comparisons selected 2,565 households.

| Fitted margins | People | Other-regular absolute errors summed | Extra local copies | Peak uses of one candidate |
| --- | ---: | ---: | ---: | ---: |
| Broad | 6,354 | 735 | 483 | 55 |
| Broad and mother tongue | 6,355 | 232 | 584 | 35 |
| Broad and other regular | 6,358 | 3 | 509 | 69 |
| Broad, mother tongue and other regular | 6,355 | 2 | 591 | 52 |

The last two rows converged fractionally with maximum errors of 0.00631
and 0.000028. Their largest realized broad errors were six and five.
Both reduced the language error substantially, with more repeated IDs
than the corresponding fit without other regular use.

### 2021 Québec CSDs

The archived pool contains the two most-often indicators. Direct source
groups from CO-2613 failed the CLI's common-total check on the first area.
Each area has a discrepancy. No new adjustment was imposed.

| CSD | English without French, French without English, both, neither | Sum | Root | Broad target |
| --- | --- | ---: | ---: | ---: |
| Otterburn Park | 510, 7,720, 125, 130 | 8,485 | 8,480 | 8,480 |
| Léry | 375, 1,950, 30, 40 | 2,395 | 2,390 | 2,390 |
| Terrasse-Vaudreuil | 735, 980, 75, 90 | 1,880 | 1,885 | 1,890 |

### Do the selected people make plausible households?

Count a household of at least two as unanimous if all members have the
same English/French flag pair. For households with children and complete
ages, check whether every child under 15 shares a pair with someone 15+.
This is a coarse diagnostic. Two people with neither flag can speak
different languages. We used unweighted PUMF reference rates from
Toronto (CMA 535) for Ontario and Montréal (CMA 462) for Québec by exact
size and tenure, requiring ten reference households per eligible group.
Average the rates over
the fitted households. These are regional benchmarks with potential
training overlap, not municipal observations or independent holdouts.

- In Cramahe, other-regular unanimity moved from 88.84% with broad
  controls to 97.01% after adding the margin. The corresponding Toronto
  references were 91.35% and 91.30%. Child agreement moved from 93.41%
  to 97.78% against references of 93.82% and 93.76%.
- In the earlier 2021 broad fits, most-often unanimity was 67.30% in
  Otterburn Park, 67.13% in Léry and 52.88% in Terrasse-Vaudreuil.
  The Montréal references were 90.56%, 90.96% and 91.07%. In
  Terrasse-Vaudreuil the proportional and even **mother-tongue**
  adjustments produced 35.58% and 36.76% most-often unanimity. Neither
  fit constrained home language. Correct mother-tongue totals alone
  cannot guarantee agreement on home language.

## Reproduction and next decision

The source table review used `pyivt` and one-based member 1 for all
total selectors. Match CSDs by seven-digit code and tracts by the full
tract identifier, including two decimals. Use the uncompressed IVT
[hashes for 352, 354 and CO-2613](mother-tongue-source-review-2026-11-22.md#reproduction-and-next-gate).
CO-2482 table 1, `pch-2021-co-2482-table1.ivt`, has SHA-256
`366c26356ab6a09b54e210edc10b42d3b0e6329ce599bf4033c03ead8004f614`.

For Cramahe, append a person margin with dimensions
`csd,HLBEN,HLBFR,HLBNO` to each corresponding person control file.
For the Québec preflight use `csd,HLMOSTEN,HLMOSTFR` and the three raw
vectors. Use the archived 272,731-person Ontario and 160,214-person
Québec pools with all household links intact. For example, set
`year=2016` or `year=2021` and use a fresh output path per case.

```sh
synthpopcan geo calibrate households.csv --persons persons.csv \
  --controls household.csv --person-controls person.csv \
  --geo-dimension csd --geo-column csd --census-vintage "$year" \
  --geo-level csd --geo-namespace "statcan:census:$year:csd" \
  --joint-solver hybrid --tolerance 0.01 --max-iterations 1000 \
  --integerization swap --workers 2 --include-weights --out fit
```

For completed fits run `synthpopcan validate linked fit --format json`.
The rejected Québec preflight produces no fit to validate.

For a comparable future pilot, use a separately identified 2016 profile
with `HLAEN` and `HLAFR` and retain existing `HLB*` semantics. Check
within-person exclusions, linked household agreement, reuse and
realized residuals on fresh areas and draws. Seek direct source
clarification before accepting either 2021 table as an exact control.

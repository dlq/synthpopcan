# Mother-tongue source review — 2016 and 2021

**Decision: do not build an exact private-household tract pack from the Census
Profile.** Both vintage-specific Profile vectors cover the population excluding
institutional residents, which can include people in non-institutional
collective dwellings. Our linked synthetic people are in private households.
The published tract totals and language categories do not identify the
private-household portion of each language category. Equal-looking rounded
totals alone would not prove the universes are identical. The review identifies
other private-household products worth investigating, but does not establish
an exact tract, DA or ADA distribution from them.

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
includes CSDs, but has a narrower four-member mother-tongue dimension. Its
category semantics, availability, suppression and compatibility require a
separate review before any CSD pack is claimed. This source search does not
prove that no other public source exists.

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

## Next evidence gate

Search for and pin a directly sourced private-household distribution at the
desired geography for both vintages, starting with the 2016 CSD candidate and
its actual four-member definitions. Independently verify the 2016 and 2021
PUMF response coding and availability of all three fields in each selected
model. Then compare source and private-household denominators, flags and
rounded components across representative regions, run joint feasibility
checks with broad packs, and record source hashes and exclusions. If only an
excluding-institutional Profile is available, retain it as clearly labelled
validation or investigate a separately specified opt-in approximation; do not
claim an exact private-household pack or silently scale the source targets.

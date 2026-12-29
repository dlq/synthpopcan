# Large owner households in the Atlantic pilot

**Check adult support before allocating generation draws.** That change
restored enough six-person households to fit eight of ten Newfoundland
and Labrador municipalities on the 14 broad margins. **None of the ten
supports the joint language fit.** The recovered households all have the
same unusual language pattern. Keep this change in the offline study.
It provides evidence of numerical feasibility, with no basis for claiming
that the synthetic families represent the local population.

## Why the earlier run stopped at five

The [original panel](fresh-municipal-exchanges-2026-12-29.md) needed
20,935 people. With at most five people per household the published
size distribution allowed just 20,724. Of 18 six-person source homes,
15 had incomplete ages and one was held out. Training retained one
layout for each tenure. The six-person owner bank had no eligible
adult profile. All seven source households of size seven had incomplete
ages. Neither more fitting iterations nor repeating the smaller homes
can close a gap of 211 people at the prescribed household counts.

Previously the generator dropped every size and tenure with no drawable
exact-size layout. The [wider owner search](prairie-owner-support-2026-12-29.md)
only ran **after** that step, so it could never recover the first layout.

## What changed in the pilot

1. Use the same two generation seeds (4401 and 4402), training split,
   CART banks and positive household weights as the earlier panel.
   Check exact-size support for each size and tenure. Count distinct
   eligible adult profiles within each age and partnership category.
   We verified that no adult profile appeared twice within any of
   the 42 size-by-tenure banks across the three provinces.
1. Before dropping an unsupported owner group of size five to seven,
   check its observed layouts against owner profiles of those sizes
   from the same province. Require distinct eligible adults and
   exact-size child support. Keep the nearest eligible adults at draw
   time. Never substitute tenure, borrow children from a different
   size, fill an unknown age or invent a layout.
1. Retain the original weight once if any layout qualifies. Apportion
   91,269 households per batch with stable largest remainders. When
   no exact layout survives, use the supported layouts for all draws
   in that group. Use the same two batches, composition and bedroom
   checks, replenishment and joint language assignment as before.
1. Screen nonnegative fractional support, preserving every zero.
   Compare the broad controls alone and with four mother-tongue
   categories. As in the earlier panel, proportional and even
   adjustments use **Profile proxies**. They are sensitivity tests.

The same rule ran in all three provinces. With one recovered owner
layout, Newfoundland and Labrador received 621 six-person owner draws
per batch. The final pools contained 1,134 of 165,723 and 1,125 of
165,590 households in that category respectively. Six-person renters
and all seven-person layouts remained unsupported.

## Where the targets become impossible

Two municipalities fail before adding language in both seeds.

- Hopedale (`1011030`) requires ten non-permanent residents with zero
  non-Canadians and zero first-generation residents. The non-Canadian
  zero alone removes every matching candidate.
- Division No. 4, Subd. D (`1004016`) requires 26 people beyond the
  five-person baseline in 15 five-plus homes. Even at seven people per
  home that requires at least eleven sevens. It also asks for 25
  immigrants and only 20 first-generation residents. Every immigrant
  in these pools is first generation.

For the eight remaining places, subtract the population obtained by
counting each five-plus household as five from the person target.
The result is the exact number of six-person homes needed when the
pool stops at six. Every recovered six-person home has two adults
reporting English without French and four children under 15 reporting
French without English. Either flag pattern can include other languages.
Recounting the linked people confirmed this for both seeds.

| CSD | Six-person homes needed | Minimum French without English | Proportional target | Even target |
| --- | ---: | ---: | ---: | ---: |
| 1001504 | 70 | 280 | 40 | 41 |
| 1009021 | 13 | 52 | 5 | 3 |
| 1007001 | 5 | 20 | 5 | 7 |
| 1001339 | 10 | 40 | 0 | 0 |
| 1010034 | 37 | 148 | 50 | 51 |
| 1003019 | 5 | 20 | 5 | 7 |
| 1001469 | 5 | 20 | 0 | 0 |
| 1005010 | 10 | 40 | 0 | 0 |
| Total | 155 | 620 | 105 | 109 |

The six-person households alone exceed **each** municipality's target
with either adjustment, even before counting a single smaller household.
Only three eligible child profiles supported the six-person owner
layout. All had the same two language flags. Additional draws from
these profiles cannot resolve this.

## What the broad fit established

Run the eight feasible municipalities largest first with the same
linked candidates. Both seeds converged fractionally in every place
at absolute cell tolerance 0.01. The preliminary CLI whole-household
swaps gave 8,000 households per seed and respectively 19,124 and
19,130 people. Their summed absolute errors across the 50 broad
cells per municipality were 173 and 139. Both linked validations passed.

Then run the offline bounded whole-household fit on those 50 cells.
Keep the weight limits, eight-copy regional cap, adult reference
distributions, and owner and renter shelter costs separate. Rebuild
the count matrix from the linked files and recount the selected
households. **All 800 broad cell comparisons matched**, including
zeros. Each seed placed exactly 8,000 households and 19,125 people.
These are bounded starting allocations. No missing language targets
were supplied to the 54-cell regional workflow.

| Seed | Extra local copies | Cross-area repeats | Peak uses | Maximum adult shift (pp) | Maximum monthly shelter cost shift | Mean absolute two-person renter share error (pp) | French without English |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4401 | 15 | 11 | 2 | 0.9973 | $9.95 | 2.42 | 661 |
| 4402 | 34 | 14 | 2 | 0.9994 | $9.92 | 2.85 | 674 |

The adult limit is one percentage point per category against swaps
for marital status, education, labour force and work activity. The
cost limit is $10 per tenure and municipality against fractional
means. Two-person renter shares and language counts are diagnostics.
The language discrepancy is a reason to withhold these populations
from substantive use despite the exact broad counts.

## Checks in the other Atlantic provinces

In Nova Scotia the same change recovered all three seven-person
owner layouts and allocated 300 draws per batch. After screening,
569 and 557 seven-person owner households remained. Repeat the two
municipalities, both seeds and both adjustments, including local child
preferences and [matched duplicate removal](matched-duplicate-removal-2026-12-29.md).
All eight fractional fits converged, and the final regional placements
matched all 432 adjusted cells including zeros. Each pair of municipalities
contained 3,590 households and 7,760 people. The four runs selected
12, 12, 12 and 13 seven-person owners in seed order, proportional first.

The first proportional run removed one local copy with three
replacements. The other three runs already had unique households.
No local or cross-area repeats remained. The previous panel had one
cross-area repeat. Regeneration changed other candidates too, so the
difference cannot be attributed to the new layouts alone.

On Prince Edward Island, both final household files and both person
files matched the earlier files byte for byte. No refit was needed.

## Next check

Seek independent support for child language patterns and large rental
households, keeping the held-out observations separate. Screen implied
minimum counts before fitting. If the pool cannot supply the joint
distribution, report the unsupported combination and retain the
exclusion. Do not alter children's flags or weaken the housing limits.

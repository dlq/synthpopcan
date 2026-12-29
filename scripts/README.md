# Script Inventory

The `scripts/` directory contains repository tooling, not a second public API.
Run a script only from a source checkout and follow its owning document. A
filename being present here does not make the operation safe for production or
promise command-line compatibility across releases.

## Routine Repository Gates

| Script | Role |
| --- | --- |
| `check.sh` | Main local source, test, typing, formatting, documentation, and web gate |
| `check-correctness.sh` | Extended correctness and methodological evidence gate |
| `check-wheel.sh` | Smoke-test a fresh wheel and sdist. Run again with `--web-only` for packaged browser acceptance. Both modes use `SYNTHPOPCAN_DIST_DIR` or default to `dist/`. |
| `check_web_distribution.py` | Internal helper for `check-wheel.sh --web-only`. Compare checkout, archive and installed web assets, then launch Playwright against the isolated wheel. |
| `test_runner.py` | Offline named and conservatively affected pytest selections shared by local and CI checks; does not write external state |
| `check_web_localization.py` | Check declared core paths, catalogues, review evidence and adapter literals. `--require-reviewed` enforces complete approval before the version bump. `--write-report` refreshes the report without approving messages. |
| `wheel_smoke.py` | Installed-package interface and bundled-resource checks |
| `performance_smoke.py` | Installed optional Numba/Polars backend execution and parity checks |
| `model_build_smoke.py` | Installed model-building smoke check |
| `case_study_wheel_smoke.py` | Installed fictional case-study interface smoke check |

Use [CONTRIBUTING.md](../CONTRIBUTING.md) for the normal development sequence.

## Evidence and Contract Builders

These regenerate reviewed, deterministic repository evidence or compatibility
contracts. Their corresponding tests normally provide a `--check`-style drift
gate.

- `audit_release_readiness.py` reproduces offline typing, localization and
  complexity inventories and checks the reviewed complexity baseline. It writes
  only a requested local output path; see the
  [preparation record](../docs/records/readiness-2026-10-22.md).
- `audit_small_area_control_coverage.py`
- `build_external_canadian_comparison.py`
- `build_field_eligibility_inventory.py`
- `build_methodology_evidence.py`
- `build_multiscale_validation_evidence.py`
- `build_public_interface.py`
- `build_release_evidence.py`
- `prepare_pumf_metadata.py`

Do not hand-edit generated artifacts to make a check pass. Review the source,
generator, artifact diff, and methodological implications together.

## Model and Archive Publication

- `build_all_model_packages.py` builds the reviewed model catalogue locally.
- `build_corrected_model_assets.py` creates non-overwriting rights-metadata
  correction candidates.
- `build_zenodo_depositions.py` constructs bound Zenodo metadata and execution
  manifests.
- `deposit_zenodo_records.py` is the fail-closed archive executor.

These scripts can prepare or perform externally visible publication work.
Follow [RELEASING.md](../RELEASING.md) and the applicable ADR exactly. A dry run,
reviewed manifest, authenticated preflight, and required production gates do
not imply authorization to publish.

## Geography and Bounded Operations

- `build_geodata_release.mjs`, `simplify_boundaries.mjs`,
  `simplify_all_boundaries.mjs`, and `simplify_csd_partitions.mjs` prepare
  display-boundary artifacts. Resumed simplification validates source, output,
  and policy fingerprints before reusing work. Release builds use immutable
  content-addressed assets, admit one writer, and publish the catalogue only
  after the complete batch succeeds.
- `prove_quebec_da_2021.py` and `finalize_quebec_da_2021.py` support the bounded
  Québec DA evidence workflow.
- `reset_nonconverged_national_batches.py` is a narrow recovery tool for
  restartable national execution state, not a general reset command.

Use the [small-area execution reference](../docs/small-area-reference.md) and
the prepared-geodata section of [RELEASING.md](../RELEASING.md).

## Offline household experiments

The [common municipal fit](../docs/records/mother-tongue-source-review-2026-11-22.md#one-municipal-search-policy)
compares integer selection policies on frozen 2021 inputs. For prepared
pools use [regional fitting](../docs/small-area-reference.md#regional-municipal-fitting)
in the installed CLI or Python package with the performance extra.
The shared search plus regional repair is the default. The three
checkout modules below re-export the installed implementation for
historical studies.

- `scripts.municipal_fit` exposes the pilot's 54-cell problem.
  Pass `Municipality` and `Pool` in the same candidate order to
  `build_model` to inspect the copies, bounds and objective without
  solving. Call `fit` for whole counts and the decision trace.
  Keep the original adult reference and the verified feasible starting
  allocation separate. Subtract all earlier uses and later reservations
  from capacity. Recompute these for each municipal decision.
- `household_solver.py` exposes one general search. A continuous
  relaxation guides one restricted attempt. If necessary, one attempt
  frees all copies on the same shortlist. Check the resulting stage
  and each trial's outcome. A retained baseline can mean a time limit
  or a score that failed to improve. It proves neither optimality nor
  infeasibility.
- [Regional repair](../docs/records/mother-tongue-source-review-2026-11-22.md#coordinated-regional-repair-of-retained-starts)
  uses `scripts.regional_repair` to revisit retained starts. Stack
  allocations in processing order. With `total = current.sum(axis=0)`
  and `room = reservation_headroom(current, starts)`, pass
  `total - current[i]` as earlier uses and `8 - total - room[i]` as
  additional reservations to `regional_alternative` for row `i`.
  Give `ranked_plans` each row's unchanged counts first, followed by
  locally feasible alternatives with their absolute rental errors.
  Before adopting any combination, reprice every municipality in the
  actual order, check guarded exchanges and retain the previous draw
  if the checks fail. Report the mean, upper tail and individual
  rental errors separately from mandatory control residuals.
- `household_exchange.py` groups the substitution and drift checks.
  Guard exchanges against the original allocation and update regional
  usage after each change. Recount the linked households, people,
  controls, costs, composition and copy limits after export.
- `household_search_history.py` preserves the old size-specific retries,
  random endpoint samples and recovery schedules for reproducing prior
  studies. Archived drivers can still import their original names from
  `household_composition.py`. The common fit uses none of those schedules.

Run the focused checks with
`python -m pytest tests/test_regional.py tests/test_geo_regional_cli.py tests/test_household_solver.py tests/test_municipal_fit.py tests/test_regional_repair.py tests/test_regional_donors.py`.

### Generation, references and earlier comparisons

- `regional_donors.py` supports the offline New Brunswick donor study.
  Pass string-coded 2021 hierarchical training rows to `adult_pattern`.
  It checks three age-dependent fields and returns an aggregate status
  pattern only when the household evidence agrees. Never use these
  indicators to fill in an unavailable age or qualify a person as a donor.
  For unsupported seven-person renters, pass same-province, same-tenure
  five- and six-person templates and distinct eligible profile counts to
  `supported_renter_templates`. The expanded experiment tries size four
  last with `include_four=True`. Draw the supported training pattern first,
  then one matching template. Keep every adult slot. After the joint adult
  draw use `child_agreement_rates` and `renter_child_indices` with distinct,
  eligible whole child profiles. Check training provenance before sampling.
  A pooled CART leaf can include other provinces. Multiply
  `renter_reference_rows` by the fractional weights for the area's soft
  integerization references. The common fit passes `support=weights > 0`
  before dropping empty and duplicate rows across every region.
  Omit response counts for broad-only fits.
  For the [six-person comparison](../docs/records/mother-tongue-source-review-2026-11-22.md#six-person-owner-composition-and-detached-rental-costs),
  use `owner_layout_distribution` on complete six-member owner groups,
  with same-province training layouts and distinct slot support at sizes
  five through seven. Draw a pattern with the returned probabilities,
  then one of its layouts. Use `tenure="1"` for owner child agreement.
  See the [study and limitations](../docs/records/mother-tongue-source-review-2026-11-22.md#new-brunswick-large-household-donor-study).
- `regional_tenant_costs.py` supplies matching cells for the six- and
  seven-person renter experiment. Pass one province's eligible, complete
  rental dwelling and donor rows to `tenant_cost_cells`. Use a minimum of
  ten distinct donor households at every level. Preserve zero versus
  positive monthly shelter cost, condominium status, mortgage and subsidy
  codes throughout. Keep the incoming bundle when no cell qualifies.
  At generation only, `detached_rental_profiles` selects the eligible
  dwelling fields for the six-person trial. Supply distinct, equally
  weighted training-supported CART outcomes with original sizes and no
  identifiers. Screen the resulting whole homes before matching costs.
- For the [Prairie owner study](../docs/records/prairie-owner-support-2026-12-29.md),
  `household_composition.recover_owner_templates` checks the exact-size
  training layouts omitted by the initial draw. Pass their repetitions,
  the number of retained templates, the draw size, and eligible whole
  CART profiles for one province's five- to seven-person owner homes.
  Keep the original size on each incoming donor. Apply the returned
  groups by position before the joint adult and bedroom checks. Count
  the remaining unsupported templates separately.
- In the [Atlantic pilot](../docs/records/atlantic-owner-support-2026-12-29.md),
  call `household_composition.apportion_template_draws` **before** dropping
  groups with no drawable exact-size layout. Key weights, supported
  layouts and all training layouts by `(size, tenure)` strings. Check
  distinct adult support in the exact-size bank first. Use the same
  province's owner profiles and raw fields for planning and drawing.
  If a group receives draws without exact support, pass all of its
  original layouts and `supported_count=0` to `recover_owner_templates`.
  Recheck the joint support of the screened households before fitting.
- `regional_language_fit.py` supports the offline
  [reuse and language study](../docs/records/prairie-reuse-and-language-2026-12-29.md).
  Apply `first_or_protected` to the existing, capacity-checked copy
  columns. Supply zero-based ranks and the verified starting counts.
  Pass the four mother-tongue flag counts, renter indicator, child count
  and child-to-adult match indicator to `agreement_rows`. Use training
  counts by household size and tenure. Add the returned rows as soft
  deviations from zero. Keep the original counts and all hard constraints.
- For matched duplicate removal use [regional fitting](../docs/small-area-reference.md#matched-duplicate-removal)
  with the shared `child_language_match` vector. The compatibility import
  `regional_repeat_exchange.replace_repeats` still returns a proposal
  for one municipality in the offline study. Supply the
  prepared site and pool, verified local placements, actual counts in
  all other municipalities, and the child matching indicator. Keep all
  members linked. Before accepting any proposal check the region's
  reservations, reuse, two-person rental shares and full score, including
  all subsequent municipalities.
- `regional_child_allocation.py` supports the offline
  [child allocation study](../docs/records/mother-tongue-source-review-2026-11-22.md#allocating-children-across-sizes-and-tenures).
  Use `child_allocation` to separate a change in the size and tenure mix
  from a change in the number of children in each group. Supply aligned
  integer counts and the local fractional weights. The
  [western comparison](../docs/records/western-housing-and-composition-2026-12-29.md#local-preferences-for-the-number-of-children)
  uses `fractional_child_shares(size, children, weights, template)` to
  prepare local preferences by size. Preserve the original age controls
  and use the training row only for sizes without weight. After matching housing
  cells, use `complementary_pairs` with signed changes to under-15 counts,
  all person controls and protected totals. Check full proposed exchanges
  against the original limits. The optional `training_screen` uses separate
  owner and renter distributions from training homes only.
- `regional_composition_fit.py` provides the restricted integer problem
  for the [regional composition study](../docs/records/mother-tongue-source-review-2026-11-22.md#joint-household-composition-during-integerization).
  Use the performance extra for SciPy. Supply balanced whole-household
  decisions, local fractional counts and regional training counts.
  Recheck the realized control, roster, copy and monetary limits from
  the linked records. The continuous screening option limits the search
  and can miss feasible improvements.
- `regional_tenure_shortlist.py` rebalances discretionary two-person
  candidate slots by tenure and presence of children under 15. Retain
  the previous feasible selection as a fallback. The
  [two-person study](../docs/records/mother-tongue-source-review-2026-11-22.md#two-person-tenure-shortlists-and-integerization)
  compares both shortlists at the same width.
- `regional_two_person.py` uses the composition solver and the performance
  extra to choose at most one prechecked municipal plan per site.
  Supply signed changes in child-count distributions, unused profile
  IDs and both earlier selections. Validate the resulting linked records
  against the full set of municipal and regional limits.
- `regional_renter_preference.py` supplies one optional absolute-deviation
  row for the [initial renter-share study](../docs/records/mother-tongue-source-review-2026-11-22.md#soft-two-person-renter-share-during-initial-integerization).
  Supply screened long-form counts and the exact two-person margin.
  The goal is fractional. Keep the hard size and tenure constraints
  and evaluate agreement on separate housing and composition measures.
  For the [protected fits](../docs/records/mother-tongue-source-review-2026-11-22.md#protected-two-person-renter-preferences),
  select `renter_weight` from the published renter count and pass
  `two_person_bounds` the fractional weights, baseline multiplicities
  and candidate indices for each binary copy. Append zero columns for
  auxiliary variables. `renter_count_bounds` gives an optional implied
  range for faster searches. Keep the child-share constraints since
  some counts inside that range are impossible.
  In the [dual cost study](../docs/records/mother-tongue-source-review-2026-11-22.md#integer-count-bounds-and-two-person-owner-costs)
  use `protect_owner_cost=True` and `tighten_counts=True` together.
  The latter requires exact size-two and tenure margins matching
  the baseline. Rebuild the rows for each shortlist before solving
  the relaxation and keep them through restricted and full integer
  searches. Leave both options off to replay the original study.
  For the [all-size study](../docs/records/mother-tongue-source-review-2026-11-22.md#amaranth-timeouts-and-shelter-costs-at-every-size),
  use `household_size_bounds` in place of `two_person_bounds`. It includes
  both options and keeps each occupied size from one to seven within
  $10 of its original mean monthly cost, separately for owners and renters.
  Counts can change but occupied groups must remain represented. A group
  absent from the baseline has no mean to protect. Retain the separate
  municipal cost constraints against the fractional fit.
- `regional_household_selection.py` supports the offline 2021 regional
  studies. Use `renter_size_references` after fixing seven-person owner counts.
  For each municipality, subtract the residents in sizes 1–4 and five per
  remaining household from the person target to get the excess. Supply
  counts in geographic order. A reference can still conflict with other
  controls. Before the initial integer fit, pass the eligible ranked
  candidate indices and current shortlist to `include_seven_person_support`.
  Use the same quota as for a rare control. The five-plus row can be
  covered without offering any seven-person owners or renters. Check
  the original copy limits on the expanded shortlist.
  Use `unused_alternatives` to include positively weighted,
  unused households matching the active control cells of repeated candidates.
  Check any proposed exchanges against the original linked households,
  tenure costs, composition, local shifts and regional copy limits.
  For the [shared-pool comparison](../docs/records/mother-tongue-source-review-2026-11-22.md#recovery-and-actual-reuse-across-shared-candidate-pools),
  pass all prior selections and every later fallback in the same candidate
  order to `remaining_copies`. The current fallback must fit after these
  reservations. Count each region, seed and reconciliation separately.
  Pass the full municipality-by-candidate matrix to `household_reuse` to
  distinguish extra municipal uses from additional copies in one area.
  For the [processing order comparison](../docs/records/mother-tongue-source-review-2026-11-22.md#endpoint-recovery-and-geographic-processing-order),
  pass the complete historical sequence for a regional draw to
  `municipal_orders`. Use shuffle seed 20261228 plus the numeric province
  code across both generation seeds and both reconciliations. Rebuild
  earlier use and later reservations in each sequence.
  The hierarchical file caps rosters at seven rows. Compare size using
  all available rosters, including those with missing ages. Keep the
  age-complete holdout for comparisons that require ages.
- `quebec_joint_adults.py` trains shared regional CART predictors and draws
  whole generated profiles for the offline Québec 2021 pilot. Use the
  model-build extra. Pass numeric hierarchical rows with string `HH_ID`
  to `split_households`. Train `RegionalAdultCART` on the training partition
  only. Call `draw(persons, region=999, rng=rng)` for destinations outside
  Montréal or use 462 for Montréal CMA. Supply the complete unassigned
  linked person pool with numeric PUMF fields, unique synthetic person IDs
  and string mother-tongue flags. The result contains a replacement person
  table and draw diagnostics. Run this before applying economic bundles.
  With the matching household table, use `bedroom_suitability_flags` to
  inspect capacity, sharing and reverse flags. Use
  `screen_bedroom_candidates(households, persons)` before calibration to
  remove whole linked candidates that fail the capacity or sharing check.
  It returns both retained tables and an audit keyed by original household
  ID. Keep reverse flags for review unless running the sensitivity test
  with `include_reverse=True`. Preserve economic bundles by original ID.
  Recompute fractional weights, swap references and local allocations for
  the retained pool. The screens cannot establish full suitability from
  grouped ages and inferred relationships.
  To expand that pool, call
  `replenish_bedroom_candidates(households, persons, fresh_households, fresh_persons)`
  with the screened original and an independent unassigned draw from the
  same model. Supply matching columns and types, numeric PUMF fields, string
  language flags and positive integer IDs. The helper screens the fresh
  draw and removes duplicate dwelling and roster combinations, ignoring
  member order, IDs and the five fields replaced by regional economic draws.
  It returns both expanded tables and an audit mapping accepted incoming
  household IDs to their new IDs. Original rows remain first. Use one
  expanded pool per seed for both reconciliation methods, and recompute
  calibration and all local references.
- `quebec_household_language.py` tests joint mother-tongue responses in
  those expanded pools outside Montréal CMA. Run `language_rates(training)`
  on the training partition from `split_households`. Pass the resulting
  rates to `assign_joint_language(households, persons, rates, rng=rng)`.
  Supply numeric Profile inputs with the broad and age-15+ derivations
  and preserve `mt_flags` as a two-character string. The function returns
  a person table and a support audit. Only the household link can change.
  Keep household bundles with dwellings and person bundles with person
  IDs. Recheck bedroom flags, recalibrate both methods, recompute references
  for the revised pool and validate the final linked records. These rates
  describe the training region and are separate from municipal controls.
  For another province, pass the same `region=LanguageRegion(59, "10")`
  to both functions, substituting the observed province and most frequent
  training response for the B.C. example. Use regional stratum 999.
  The opt-in `complete_modal_children=True` step moves only compatible
  under-15s between untouched mixed households. Verify child agreement
  and the distribution by size and tenure separately.
- `regional_shelter_peers.py` tests a
  [housing adjustment](../docs/records/western-housing-and-composition-2026-12-29.md#monthly-shelter-cost)
  for peer-based shelter estimates. Supply `csd`, `hh` and the nine
  `SHARES` columns on both tables. Only peers may have `owners` and
  `renters` cost columns. Exclude the evaluation cohort before calling
  `shelter_benchmarks`. Set `hold_out_divisions=True` when checking that
  entire census divisions were withheld. Regenerate the economic bundles
  and initial starts before using revised estimates.
- `quebec_regional_generation.py` supports the offline 2021 Québec pilot.
  Preserve zero shelter costs separately in owner and renter donor cells,
  including the broadest fallback. Use at least ten donors for the pilot.
  Use `condition_quebec_generation` on linked candidates with region 462,
  999 or None for pooled donors. For 999, optionally pass the result of
  `peer_means` as `peers` to guide selection within matched donor groups.
  Exclude the complete evaluation cohort from the peer table first.
  The table uses string `csd`, household count `hh` and the Profile
  estimates `income`, `owners`, `renters` and `value`. Set `local=True`
  to blend census division and size estimates.
  Add `bounded_tenure_constraint` to the
  integer model alongside exact owner and renter counts. Supply the full
  fractional weights and the candidate index for each copy variable.
- `quebec_csd_holdouts.py` compares 2021 Québec housing and income measures
  for the offline pilot. Pass the Profile total and symbol by row ID to
  `profile_measures` and validated numeric linked tables to
  `synthetic_measures`. Join by CSD and omit unavailable comparisons.
  See the [benchmark definitions](../docs/records/mother-tongue-source-review-2026-11-22.md#held-out-housing-and-income-benchmarks-in-94-qu%C3%A9bec-csds).
- `household_composition.py` learns household templates and samples 2021 CART members for the
  [Québec composition pilot](../docs/records/mother-tongue-source-review-2026-11-22.md).
  Its experimental owner sampler pairs gender and degree patterns for sizes five through seven.
  The pilot also tests pooled single-adult templates, repeat conditioning and soft income objectives.
  It compares degree shares by response mix and apportions fractional owner and degree counts across areas.
  The historical selective fitting study used `seven_owner_proposals` and
  `degree_repair_candidates` to expand a repair shortlist. Recheck the
  full regional selection and local safeguards after either change.
  See the [earlier search comparison](../docs/records/mother-tongue-source-review-2026-11-22.md#endpoint-recovery-and-geographic-processing-order)
  for the restricted solver, progressively wider searches and recovery
  from known feasible allocations.

## Benchmarks

- `benchmarks.py` contains the maintained local IPF and small-area probes.
- `benchmark_support.py` compares seeded and LP-augmented candidate pools on
  [prepared 2021 Census tracts](../docs/records/scipy-support-2026-12-29.md).
- `benchmark_national_candidate_pools.py` measures the bounded national
  candidate-pool path.

Benchmarks are machine-dependent developer evidence, not runtime guarantees.
The contributor guide records the supported commands and interpretation.

## Maintenance Rule

When adding a script, classify it here, link its owning procedure, state
whether it can write external state, and add a test appropriate to its risk.
Prefer a package module or maintained CLI command when users are expected to
depend on the behavior.

## Local workflow profiling

`profile_cli_workflow.sh FRESH_RUN_DIR SOURCE_RUN_DIR` reproduces the full
Montréal four-stage CLI workflow against cached official inputs. Install the
optional `profiling` dependency group and `performance` extra first (the latter
also supplies SciPy for support augmentation):

```bash
uv sync --group profiling --extra performance
```

It records stage timings, CLI logs and CPU sampling profiles, including both
fitting workers. It does not optimize or relax the calibration settings.
Profiles stay local; numerical code has no profiler dependency. The maintained
harness uses the current CLI default of 16 strict iterations per fitting stage;
older saved benchmark harnesses may explicitly request larger historical budgets.
Use the same iteration budget, zero-target policy and candidate pool when
comparing timings. Canada/province command sequences use their corresponding
inputs; see the [CLI-only workflow reference](../docs/small-area-reference.md#a-complete-workflow-using-cli-commands-only).

Set `SYNTHPOPCAN_PROFILE=0` for an unprofiled timed run of the same four stages.
The harness defaults to the hybrid joint solver and two fitting threads per
batch; override `SYNTHPOPCAN_JOINT_SOLVER` and `SYNTHPOPCAN_FIT_WORKERS` to
compare configurations. Unless `POLARS_MAX_THREADS` is already set, the harness
uses four Polars threads for audits and two for maps. It bounds native thread
counts for repeatable measurements; library calls honor the process's Polars
configuration. Use fresh output directories and run configurations
sequentially to avoid competing benchmark processes.

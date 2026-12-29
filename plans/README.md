# Implementation Plan Index

Read the [project roadmap](../PLANS.md) first. This directory contains detailed
implementation and research scopes; it is not a second roadmap.

## GitHub Issues

Use this index and the owning plans for release commitments, dependencies,
acceptance checks, and slice status. Use [GitHub Issues](https://github.com/dlq/synthpopcan/issues)
for incoming bug reports, requests, and individual tasks that need discussion,
assignment, or coordination. A plan slice can proceed directly to a pull request.

If an issue tracks a plan slice, include its stable ID and a link to the owning
plan in the issue. Link the issue from that slice's deliverable cell. Keep the
acceptance checks and release scope in the plan. When work lands, update the
slice status and close the issue with a link to the implementing change. If an
issue is deferred or superseded, record the decision and link to any successor.

## Plan Lifecycle

| State | Meaning |
| --- | --- |
| **Active maintenance** | Owns a recurring project obligation. It may have no feature release attached. |
| **Active feature implementation** | Owns accepted work for the committed next release. Its executable work is divided into PR-sized slices. |
| **Conditional research** | Preserves a reviewed scope, but implementation waits for the trigger named in the plan. |
| **Archived** | Completion criteria were met and the observable outcome was recorded in the changelog. The file remains historical evidence and owns no new work. |

Every non-archived plan must state its status, target, and current next action
near the top. A completed milestone may remain as context inside an active
plan, but new release narrative belongs in [CHANGELOG.md](../CHANGELOG.md).

## Required PR-Slice Format

Every plan that owns work for the committed next release must contain a
`## PR-Sized Work` section with this exact table shape:

| ID | Status | Depends on | Deliverable | Acceptance |
| --- | --- | --- | --- | --- |
| `AREA-01` | `ready` | — | One independently reviewable behavior, contract, evidence artifact, or refactor | Objective checks that can be completed in the same pull request |

Use these statuses consistently:

- `ready`: prerequisites are satisfied and implementation may begin;
- `in progress`: one pull request is actively implementing the slice;
- `blocked`: a named dependency or evidence gate is not satisfied;
- `done`: the deliverable and its stated acceptance checks exist in the current
  repository state; and
- `deferred`: the slice was deliberately moved out of the plan's current
  release scope.

Each row must have one stable ID, name explicit predecessor IDs or an external
trigger, and be small enough to review and revert independently. Do not combine
a statistical-method change, schema migration, interface change, and internal
refactor merely because they share a release. A release-coordination plan may
link to slice IDs in an owning plan instead of duplicating their details.

A conditional-research plan may remain an umbrella rather than predicting
implementation prematurely. It must then contain an explicit `## Activation Rule` requiring a dated execution plan with the same `## PR-Sized Work` table
before production implementation begins. Discovery may precede activation only
when its bounded artifact and decision gate are stated explicitly.

## Active Maintenance

| Plan | Ongoing responsibility | Current next action |
| --- | --- | --- |
| [Correctness assurance](2026-07-12-correctness-assurance.md) | Compatibility, exact-commit CI, coverage, correctness, release evidence, assurance, and reproduction gates | Maintain the release gates and monitor the supported Python 3.11–3.15 matrix. |
| [Research-software stewardship](2026-07-19-research-software-stewardship.md) | Citation, preservation, licensing, support boundaries, publication evidence, and future scholarly-readiness gates | Preserve the verified `1.2.1` DOI, `1.1.0` Software Heritage identifiers, earlier records, and exact-commit publication process. |
| [Strict typing](2026-08-01-strict-typing.md) | Package-wide Pyright `standard` and an incremental strict-clean ratchet | Maintain the expanded strict-clean path list and continue package-wide typing incrementally. |
| [Post-1.0 release train](2026-08-19-post-1-0-release-train.md) | Bounded minor-release scope, confidence, sequencing, acceptance gates, and the cross-cutting maintainability ratchet | Maintain `1.3.0` and assess the provisional `1.4.0` web scope. Keep the five reviewed controls in validation. `1.5.0` and `1.6.0` are tentative scenarios. |
| [Responsibility boundaries](2026-08-26-responsibility-boundaries.md) | Dependency direction, orchestration extraction, supported-surface documentation, and complexity ownership | Maintain the [verified test environments](2026-08-26-responsibility-boundaries.md#dependency-rationalization-follow-up) and revisit the dependency decisions when workflows or wheel availability change. Archive extraction remains deferred. |
| [Expanded small-area controls](2026-08-01-expanded-small-area-controls.md) | Released broad and conditional controls; research on later families | Review immigrant birthplace reconciliation and seek independent household composition evidence. |
| [English/French internationalization and localization](2026-08-19-bilingual-localization.md) | Released web foundation and reviewed core web workflows | Human review and local distribution checks are complete for `core-review-1`. Inventory the remaining supported web workflows. CLI and documentation localization remain deferred. |

## Active Feature Implementation

The `1.3.0` core web workflows are in maintenance. No further feature release
is committed. The remaining web scope for `1.4.0` is provisional.

## Conditional Research

These plans are maintained scopes, not scheduled releases.

| Plan | Completed foundation | Trigger for the next tranche |
| --- | --- | --- |
| [Expanded hierarchical tree models](2026-08-01-expanded-hierarchical-tree-models.md) | Field-eligibility inventory and `1.x` extension boundary | A concrete use justifies one coherent additive field family and separately versioned profile. |
| [CART methodology review](2026-08-20-cart-methodology-review.md) | Interpretable CART and conditional-frequency production methods | Build one reproducible held-out scorecard before changing the retained tree method; follow with one bounded multiple-realization study. |
| [Methodological validation and uncertainty](2026-08-02-methodological-validation-and-uncertainty.md) | Bounded oracle, integerization comparison, multi-scale validation, and Canadian comparison | Investigate [individual plausibility](2026-08-02-methodological-validation-and-uncertainty.md#individual-plausibility) and [household plausibility](2026-08-02-methodological-validation-and-uncertainty.md#household-plausibility) as evidence warrants. Other studies may require an uncertainty ensemble, utility evaluation or disclosure-risk assessment. |
| [Simulation interoperability](2026-07-15-simulation-interoperability.md) | Released simulator-neutral exchange bundle | A real consumer supplies a pinned target contract, authorized fixture, and maintainable import smoke test. |
| [Family relationships and residential placement](2026-08-20-family-relationships-and-residential-placement.md) | Hierarchical PUMF family fields plus public NAR/ODB source assessment | A concrete use justifies either a versioned family-structure proof or a bounded urban/rural address-placement pilot. |

## Archived Plans

Archived plans preserve completed decisions and acceptance evidence. They do
not own new work.

| Plan | Completed | Outcome |
| --- | --- | --- |
| [Local web application runtime](archive/2026-07-10-local-web-application-runtime.md) | `0.6.0`, with `0.6.1` follow-up | Durable FastAPI/Uvicorn local runs, shared backend workflows, bounded artifacts, and browser sequencing. |
| [Linked population schema](archive/2026-07-18-linked-population-schema.md) | `0.6.1` | Stable v1 household/person/geography artifact contract and compatibility checks. |
| [Small-area geography](archive/2026-07-22-small-area-geography.md) | `0.7.0` | Explicit geography identity, reviewed Québec DA evidence, restartable national DA/ADA orchestration, and bounded national execution. |
| [External-data enrichment framework](archive/2026-07-15-ecosystem-enrichment.md) | `0.7.2` | Reusable enrichment contracts plus maintained Can-FED and corrected ODEF reference adapters. |
| [Correctness assurance baseline](archive/2026-07-12-correctness-assurance-baseline.md) | `1.0.0` | Detailed numerical, artifact, reproduction, coverage, and release-evidence implementation record. |
| [Research-software stewardship baseline](archive/2026-07-19-research-software-stewardship-baseline.md) | `1.0.0` | Detailed citation, preservation, licensing, FAIR, support, case-study, and scholarly-readiness record. |

Move a plan to `plans/archive/` only after its completion criteria are met and
its observable outcome is recorded in [CHANGELOG.md](../CHANGELOG.md). If new
work later revisits the same area, create a new dated plan or explicitly
reactivate and update the existing scope; do not silently turn an archived
record back into a live task list.

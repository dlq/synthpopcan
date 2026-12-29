# English/French Internationalization And Localization Plan

Status: active maintenance; `1.3.0` core-web scope is forecast\
Created: 2026-08-19\
Last updated: 2026-12-29\
Target: web-client infrastructure in `1.2.0`, core web localization in
`1.3.0`, and complete supported web-client coverage in `1.4.0`\
Next action: arrange human French review of the draft core web messages and
complete the remaining distribution acceptance gates\
Roadmap: [PLANS.md](../PLANS.md) | [Plan index](README.md) |
[Release train](2026-08-19-post-1-0-release-train.md)

## Outcome

Make the SynthPopCan web client usable in Canadian English and French without
translating or destabilizing machine contracts. English remains the default
for compatibility, while a user can explicitly select French in the web client.
CLI and public-documentation localization are deferred without a release date;
their existing English text and machine interfaces remain supported.

This work distinguishes:

- **internationalization (i18n):** extracting user-facing messages, defining
  locale selection and fallback, and preventing new interface text from being
  hard-coded outside the catalogue boundary; and
- **localization (l10n):** reviewed Canadian English and French wording,
  formatting, navigation, help, errors, guides, and documentation.

The bilingual Quebec case study and bilingual descriptive metadata are useful
content, but they do not by themselves constitute product localization.
Likewise, the planned mother-tongue and home-language control families are
statistical features, not translated interfaces.

## Stable Boundaries

Localization must not alter:

- CLI command and option names;
- JSON keys, schema identifiers, field identifiers, control-family IDs, model
  IDs, geography namespaces, or exit codes;
- CSV headers, artifact filenames, checksums, DOI/SWHID values, URLs, or
  provenance identities;
- numerical formatting inside machine-readable outputs; or
- authoritative third-party notices, classifications, and labels unless an
  official translated form is available and its provenance is recorded.

Human-readable prose may be localized. Machine-readable output remains
language-neutral and byte-stable except where an explicitly versioned schema
adds localized descriptive fields. Any sourced label must distinguish an
official French or English value from a reviewed project translation.

Canonical supported locales will use BCP 47 identifiers `en-CA` and `fr-CA`.
Short `en` and `fr` inputs are accepted as documented aliases; the browser-local
preference records the canonical locale without changing run evidence.
Unsupported or incomplete locales fall
back predictably to `en-CA`; missing translations fail the catalogue gate in
CI rather than leaking message IDs to users.

## PR-Sized Work

The `1.2.0` foundation is complete. The `1.3.0` slices below scope the
forecast web-client work; they do not by themselves commit the release or
require a statistical control family. `1.4.0` remains provisional and will
need its own implementation slices when promoted.

| ID | Status | Depends on | Deliverable | Acceptance |
| --- | --- | --- | --- | --- |
| `I18N12-01` | `done` | Frozen `1.x` interface and supported-surface inventory | Classified inventory of web-client, shared machine-stable, historical, and verbatim-source strings | Every supported web route is covered; shared CLI/machine keys, identifiers, logs, and source labels are separately protected |
| `I18N12-02` | `done` | `I18N12-01` | Message-catalogue contract and implementation decision | A reviewed contract defines message IDs, `en-CA`/`fr-CA`, aliases, fallback, provenance, placeholders, plurals, and the boundary between domain results and presentation text |
| `I18N12-03` | `done` | `I18N12-02` | Web-client locale resolution, interpolation, pluralization, and human-formatting runtime | Unit and browser tests exercise the draft preview, canonicalization, deterministic fallback, and unchanged machine data |
| `I18N12-04` | `done` | `I18N12-03` | Packaged English/French catalogue skeleton and compatibility tests | Wheel and sdist include the catalogues; duplicate keys, placeholder parity, plural forms, provenance, fallback and pseudo-localization are checked |
| `I18N12-05` | `done` | `I18N12-01`, `I18N12-02`, `I18N12-04` | Static guard and machine-readable coverage report for covered modules | The pilot adapter rejects unreviewed literal changes; the initial report recorded six draft messages, zero reviewed messages and the uncovered surface groups |

### Scoped `1.3.0` core web-client slices

These slices cover the supported local browser workbench, not the CLI, public
manual, generated standalone maps, or exported reports. Preserve JSON responses,
SSE event records, status codes, filenames, reproduction commands, source data,
and existing persisted run/evidence bytes. Treat user-supplied and third-party
labels as data; translate only independently attributed presentation.

| ID | Status | Depends on | Deliverable | Acceptance |
| --- | --- | --- | --- | --- |
| `I18N13-01` | `done` | `I18N12-05` | Baseline core surfaces, messages and terminology | Enumerate the visible and accessible text, dynamic states and message IDs for the three workflows below; classify source notices and opaque data, record fallback and the current revision, and create a reviewable terminology list using authoritative bilingual sources where available. No draft is marked reviewed. |
| `I18N13-02` | `done` | `I18N13-01` | Shared navigation, run list, language selector and accessibility labels | Catalogue static shell and common states in both locales; switching language rerenders existing presentation; keyboard-only selection is covered by [#58](https://github.com/dlq/synthpopcan/issues/58), including focus, persistence and long French labels. |
| `I18N13-03` | `done` | `I18N13-01`, `I18N13-02` | Core IPF workbench | Localize demo and upload, configuration, preflight, start/cancel, progress, results and downloads; installed-wheel scenarios complete the demo in each locale, compare equivalent requests and seeded results while accounting for run-specific IDs/timestamps, and verify locale changes do not mutate a run’s events, artifacts or reproduction command. French human review remains `I18N13-07`. |
| `I18N13-04` | `done` | `I18N13-01`, `I18N13-02` | Model discovery and generation | Localize catalogue navigation, provenance and limitation framing, installation/failure, configuration, progress and results; preserve model IDs, supplied titles, notices and package metadata. Test a fictional bundled model in both locales. Human French review remains `I18N13-07`. |
| `I18N13-05` | `done` | `I18N13-01`, `I18N13-02` | Small-area configuration and durable runs | Localize uploads, broad/conditional-pack selection, evidence and compatibility guidance, estimates, preflight, run, cancellation, interruption/restart and result summaries. Cover a bounded fictional workflow and failures in both locales without a live Census dependency. Human French review remains `I18N13-07`. |
| `I18N13-06` | `done` | `I18N13-01` | Dynamic error and progress presentation | Map reviewed stable messages or explicitly versioned presentation metadata to catalogue IDs at the client boundary; define safe fallback for unknown, parameterized and historical events. Verify that API responses, event replay, diagnostic data and artifact bytes remain unchanged across locale switches. |
| `I18N13-07` | `blocked` | `I18N13-01` and each covered slice | Human terminology and translation review | Record a real reviewer and date for every claimed French message; review limitations, errors, privacy, source attribution and accessibility wording. Draft or machine-translated text is not accepted as reviewed. |
| `I18N13-08` | `blocked` | `I18N13-02`–`I18N13-07` | Core-coverage and distribution acceptance | Bind the declared core paths and covered IDs to the catalogue revision; fail on missing/unreviewed core translations or placeholder/plural mismatch. Test wheel and sdist packaging, keyboard and representative long-string layouts, locale changes/fallback, and machine-data parity; publish coverage and remaining untranslated surfaces. |

The [core-web baseline](../docs/records/core-web-localization-baseline-2026-11-21.md)
connects the source-hashed inventories, dynamic-state boundaries and draft
terminology to the `1.3.0` slices. The current report records the draft IDs and zero reviewed covered IDs.
The IPF demo, configuration, preflight, run and result presentation now have
draft French messages, with installed-wheel scenarios comparing both locales
and checking saved run evidence across a language switch. Known IPF input
diagnostics are presented from structured fields and known fixed HTTP errors
are mapped by complete context; unrecognized details retain the documented
safe fallback. The [dynamic-message review](../docs/records/web-dynamic-message-review-2026-11-22.md)
records the mapping boundaries and outstanding human review.
The model workflow similarly has draft presentation for selection, installation,
preflight, known errors and events, generation and results. Source-provided
model names and metadata remain unchanged; unknown and parameterized progress
retains the safe fallback.
The small-area form, accessible help, estimates, known control errors, durable
run summaries and restart guidance have draft translations. Tests cover a
fictional linked run, non-convergence and failure paths in both locales while
preserving requests, saved events, artifacts and source-provided labels.
Shared navigation, run-list labels, status and the selector now use the draft
catalogue; keyboard, focus, persistence and narrow-layout checks cover the
shared shell. Human translation review remains a separate gate. A
covered core path must not silently fall back for its declared messages;
unknown historical or external text retains the documented safe fallback and
must be reported as outside that claim. Translation review is an explicit human
gate, not something inferred from passing automated tests. Add or split slices
as evidence requires, without weakening these boundaries.

The [inventory and role review](../docs/records/localization-role-review-2026-11-14.md)
cover the web client and its dynamic data boundaries. CLI localization and
translations of generated reports or standalone maps are deferred.

The review identified web invalidation logic that matched English display-text
prefixes. Those checks now use language-neutral state; browser scenarios cover
the affected paths. The [web message-catalogue contract](../docs/web-localization-contract.md)
defines exact-match presentation for reviewed static server messages and safe
fallback for unknown, parameterized, and historical messages.
The [coverage report](../docs/records/web-localization-coverage.json) makes the
current preview explicit: no French message has yet been approved as covered.

## `1.2.0` — Internationalization Foundation

Add infrastructure without claiming that the product is already fully
localized:

- inventory and classify web-client strings and shared machine-contract boundaries;
- establish a web-client message-catalogue boundary;
- define explicit locale selection, canonicalization, fallback, interpolation,
  pluralization, date/number formatting, and translation-provenance rules;
- add extraction or static checks that reject newly hard-coded user-facing
  strings in covered modules;
- keep structured JSON, persisted schemas, logs intended for automation, and
  identifiers locale-neutral; and
- add catalogue completeness, placeholder-parity, fallback, packaging, and
  pseudo-localization tests.

Acceptance gate:

- the string inventory covers every supported web route and the shared
  machine-output boundaries it encounters;
- canonical locale and fallback behavior are documented and deterministic;
- catalogues are packaged in wheel and sdist artifacts;
- placeholder names and plural forms agree across English and French entries;
- machine-output compatibility fixtures are unchanged across locales; and
- `1.2.0` may ship with incomplete French prose only when the untranslated
  surfaces are explicitly reported and safely fall back to English.

## `1.3.0` — Core Web-Client Localization

Localize the workflows most users encounter:

- local-web navigation, forms, status messages, validation feedback, progress,
  result summaries, and accessibility labels;
- web workflow text for model discovery and generation, small-area planning,
  calibration and run management; and
- human-readable web tables and explanatory text while preserving exact JSON
  and artifact contracts.

Acceptance gate:

- every core workflow completes in both `en-CA` and `fr-CA` from an installed
  wheel;
- browser scenarios cover locale selection, fallback, errors, and mixed
  human/machine output;
- reviewed French terminology is consistent across the web client;
- no localized message changes a schema key, identifier, exit code, or
  numerical result; and
- release documentation states the remaining untranslated advanced surfaces
  rather than claiming full localization.

## `1.4.0` — Complete Supported Web-Client Localization

Complete the English/French web-client promise:

- localize every supported local-web client route and accessibility surface;
- cover advanced workflows that remained outside the `1.3.0` core tranche;
  and
- publish a machine-readable web-client localization coverage report binding
  catalogue revision, locale, missing-message count, and test evidence.

Acceptance gate:

- supported web-client message coverage is 100% for both locales, with zero
  fallback on tested supported paths;
- generated commands, schema names, identifiers, and links remain stable across
  the supported locales;
- accessibility and layout checks cover representative long French strings;
- installed wheel/sdist web-client smokes pass in both locales;
  and
- the compatibility contract and support policy describe the exact bilingual
  surface and its maintenance expectations.

## Translation Quality And Governance

### Canadian French review worksheet (`I18N13-07`)

After `npm ci`, generate a fresh worksheet from the repository root. The
catalogue, literal and coverage checks must pass before export.

```sh
uv run --locked --no-dev python scripts/check_web_localization.py --review-csv runs/1.3-fr-review/web-fr-CA-core-review-1.csv
```

Use a new filename for each export to preserve work in progress. Open the
UTF-8 CSV with text wrapping enabled. Each row pairs a draft ID and catalogue
revision with both languages. A blank French cell needs a translation.

1. Compare each message in context using the
   [draft audit and terminology decisions](../docs/records/web-french-audit-2026-12-29.md)
   and the web client. Source references are hints relative to
   `src/synthpopcan/web/`. Check dynamic prefixes against the triggering
   condition. Investigate missing references before claiming coverage.
1. Check accessible labels, help, error recovery, privacy, limitations and
   source attribution. Preserve named placeholders and opaque values.
   Review each plural form, including French `many`, before approving a row.
1. Record `approve`, `revise` or `defer` in `decision`, add proposed wording
   in `suggested_fr-CA` and explain concerns in `notes`. Supply the human
   `reviewer` and `reviewed_on` date (`YYYY-MM-DD`). Recheck revised wording.

The CSV does not update translations, review metadata or coverage. Verify
the revision and exact wording before recording an approval in the catalogue.
Keep the distribution and coverage checks in `I18N13-08` separate.

### Draft audit on 2026-12-29

The `core-review-1` export contains 317 French drafts with source references
and blank review fields. Four duplicate entries were consolidated and four
previously hard-coded diagnostics are now included. The worksheet is ready
for a named reviewer. Both human approval and verification of the approved
build remain open.

### Earlier distribution rehearsal on 2026-12-29

The first worksheet exported all 317 draft messages at revision
`small-area-preview-1`. There were 309 IDs with literal references, seven
with dynamic references and the unbound duplicate `web.smallarea.dynamic013`.
No message has been approved through this export.

For the pre-review check, build the wheel from the source distribution
and install it into a clean Python 3.13 environment. The 25 HTML, CSS,
JavaScript module and JSON assets matched the source checkout byte for
byte in both archives. The installed-wheel smoke check and all 34 browser
scenarios passed, including keyboard operation, missing catalogues, locale
changes and run-data parity. These local builds used the existing version
number. Repeat acceptance on the reviewed revision, including long French
labels at narrow widths and an explicit list of uncovered surfaces.

### Review policy

- Prefer official Statistics Canada bilingual terminology where available.
- Mark project-authored translations and retain their reviewer, review date,
  source message ID, and catalogue revision.
- Require human review for release-blocking French text; automated translation
  may assist drafting but is not authoritative release evidence.
- Treat privacy, provenance, licensing, suppression, limitation, and warning
  text as high-risk terminology requiring focused review and parity tests.
- Preserve historical dated records in their original language unless a new,
  clearly identified translation is added; do not silently rewrite evidence.
- Accept community corrections through the normal reviewed contribution path,
  with the same compatibility and documentation gates as source changes.

## Out Of Scope

- CLI localization, deferred for a later decision without an assigned release;
- public-documentation translation, deferred outside the web-client scope;
- translating command names, option names, schema keys, identifiers, or source
  data values merely for presentation;
- claiming that all third-party metadata has an official bilingual source;
- silently localizing machine JSON, CSV contracts, or reproducibility evidence;
- adding languages beyond English and French before the two-locale maintenance
  process is demonstrably sustainable; and
- coupling localization completion to whether the `1.3.0` language-control
  families pass their independent statistical evidence gates.

## Release Movement Rules

- The `1.2.0` i18n foundation may not displace its conditional-person-control
  evidence gate; split unfinished localization infrastructure rather than
  weakening either tranche.
- Core localization may move independently of individual `1.3.0` statistical
  control families because interface translation and control evidence have
  separate acceptance criteria.
- `1.4.0` is a provisional follow-on until `1.2.0` proves the catalogue and
  packaging boundary. Revisit its target window after each minor release.
- A missing translation may fall back during `1.2.0` and declared `1.3.0`
  partial coverage, but it becomes release-blocking for the supported `1.4.0`
  surface.

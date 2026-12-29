# Canadian French web review worksheet, 2026-12-29

Darcy Quesnel approved all 317 Canadian French messages in `core-review-1`
on 2026-12-29. This review covers the core web workflows. The CLI, public
documentation, machine files and source labels retain their existing languages.

## What changed

All 317 IDs in `small-area-preview-1` were compared with their English
source and use in the application. We revised 170 French messages, retained
143 and consolidated four duplicate IDs. Four newly localized diagnostics
bring the new catalogue to 317 entries. They cover 91 IPF messages, 51
model messages, 147 small-area messages and 28 shared messages.

| Previous ID | Shared ID | Reason |
| --- | --- | --- |
| `web.smallarea.dynamic013` | `web.smallarea.extra002` | Unused duplicate of the model chooser prompt. |
| `web.modelui.m032` | `web.smallarea.dynamic014` | Both model choosers display the same unavailable state. |
| `web.modelui.m038` | `web.ipfui.m029` | The instructions refer to IPF records and margins. |
| `web.smallarea.extra001` | `web.ipfui.m060` | The disk capacity label is shared across workflows. |

The new IDs are `web.modelui.safedemo`, `web.modelui.recorded`,
`web.modelui.noconditions` and `web.smallarea.residual`. Only values
created by the application get a translation key. A package name or
privacy status supplied as “Recorded” stays exactly as supplied. A
residual of 0.0000123 now renders as 0,0000123 in French. Its geography,
margin, categories and saved numeric value are unchanged. English and French
now identify insufficient disk space and give recovery steps. An unavailable
model has its own guidance.

All 317 entries have nonempty French text and a location to inspect.
310 IDs have literal references and seven small-area errors use the dynamic
prefix in `small-area-workflow.mjs`. Four strings are intentionally identical
in both languages (“Conditions”, “Dimensions”, “Local” and “IPF”).
The [JavaScript inventory](localization-web-js-2026-11-21.json) binds the
review of literal roles to the current source hashes, including the six
modified modules. Source classification and language approval are separate.

## Questions used for review

Check the [original terminology proposals](core-web-localization-baseline-2026-11-21.md#terminology-for-human-review)
against these choices in the running web client.

| Context | Draft choice and question |
| --- | --- |
| Statistical inputs | Does *contrôle* or *marge de contrôle* distinguish the input from its numeric *cible* and an actual constraint on a fit? The baseline proposed *contrainte*. |
| IPF and generation | Are *enregistrements initiaux* and *graine aléatoire* clearly distinct? Check *ajustement* for a fit and *calage* for calibration. |
| Population | Do controls for *personnes vivant dans des ménages privés* identify the denominator, including any age cutoff? Compare *situation d’activité* with *travail pendant l’année de référence*. |
| Recorded runs | Check *vérification préalable*, *exécution enregistrée* and *redémarrer*. A completed run can still report regions that failed to converge. Check *écart résiduel* against the actual result and recovery action. |
| Access and consent | Read the visible and accessible names together. Verify that the demo and privacy review wording imply no permission to publish. Check source attribution, local storage and restrictions on use. |

## How to record decisions

From a checkout with the npm dependencies installed, use a new output path
for each export. The exporter refuses to replace a worksheet. It includes
only pending messages, so the approved revision produces a header-only CSV.

```bash
uv run --locked --no-dev python scripts/check_web_localization.py \
  --review-csv runs/1.3-fr-review/pending.csv
```

1. Review the wording at each source reference in both language settings.
   Check the 12 parameterized messages with real values. Preserve named
   placeholders, filenames, identifiers and field values. Check the English
   and French forms of `web.smallarea.warning`, including French `many`.
1. Choose `approve`, `revise` or `defer` for each row. Record a proposed change
   in `suggested_fr-CA`, the reason in `notes`, your name in `reviewer` and the
   date in `reviewed_on` as `YYYY-MM-DD`. Revisit changed text before approval.
1. Match the returned revision, ID, wording and forms against the checkout
   before transferring a decision. Enter human provenance only for approved
   text. Update the covered set and regenerate the
   [coverage report](web-localization-coverage.json) together. Verify the
   reviewed wheel and source distribution before declaring core coverage.

The [dynamic-message review](web-dynamic-message-review-2026-11-22.md)
describes why some source text, unrecognized server detail and older events
can appear in English. Treat those separately when reviewing the preview.

## Verification before human review

The first rehearsal of `core-review-1` used the existing development version
and published nothing. The wheel built from the source distribution and the archive
itself both matched all 28 web assets byte for byte, including 25 text
files. All 53 web unit tests and 35 browser scenarios passed. The browser
suite passed both with a core-only checkout and against the installed
wheel outside the checkout. A second CSV export matched the first one
byte for byte.

The expanded checks caught overflowing French controls at 320 pixels
and overlapping labels at 768 pixels. After the layout fixes, all 54 web
unit tests passed. All 37 browser scenarios passed against both the checkout
and the isolated wheel. The 28 web assets matched across the checkout, source
archive, wheel and installed package. The review worksheet was unchanged.

The strict release check correctly blocked all 317 pending messages.

## Approval and acceptance

The reviewer approved the complete set without requesting edits. A fresh
export matched the original bilingual worksheet byte for byte before the
approval was recorded. Its SHA-256 was
`e7970080ab43dfdaab6b0bac2779d38f3906d8bf6476bdfd5af1079229986d5f`.
Only review metadata changed in the two catalogues. The source text,
translations, placeholders, plural forms and revision stayed the same.

The [coverage report](web-localization-coverage.json) records 28 shared
messages, 91 IPF messages, 51 model messages and 147 small-area messages.
The strict check passed with zero pending decisions. Any later wording
changes require a fresh review of the affected pairs.

On the approved development build, all 28 web assets matched byte for byte
across the checkout, source archive, wheel and isolated installation.
All 37 browser scenarios passed against the installed wheel, including
keyboard navigation, narrow layouts, language changes, error handling and
preservation of run data. The build retained the `1.2.1` version metadata.
Repeat the [release checks](https://github.com/dlq/synthpopcan/blob/main/RELEASING.md#python-package-release)
on the versioned `1.3.0` candidate before tagging.

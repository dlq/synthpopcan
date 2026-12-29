"""Validate the draft web catalogues and guard the pilot presentation module."""

from __future__ import annotations

import argparse
import collections
import csv
import datetime
import json
import re
from pathlib import Path

from audit_web_literals import ROOT, inventory_file

WEB = ROOT / "src/synthpopcan/web"
POLICY = ROOT / "scripts/web_localization_policy.json"
REPORT = ROOT / "docs/records/web-localization-coverage.json"
ID = re.compile(r"^[a-z][a-z0-9]*(?:\.[a-z][a-z0-9]*)+$")
NAME = re.compile(r"^[a-z][a-z0-9_]*$")


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Reject duplicate JSON keys at every level instead of silently overwriting."""
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def placeholders(value: str) -> set[str]:
    """Read the contract's named placeholders and doubled literal braces."""
    names: set[str] = set()
    index = 0
    while index < len(value):
        if value[index : index + 2] in ("{{", "}}"):
            index += 2
        elif value[index] == "{":
            end = value.find("}", index + 1)
            name = value[index + 1 : end]
            if end < 0 or not NAME.fullmatch(name):
                raise ValueError("invalid placeholder")
            names.add(name)
            index = end + 1
        elif value[index] == "}":
            raise ValueError("unbalanced brace")
        else:
            index += 1
    return names


def _validate_provenance(msgid: str, entry: dict, covered: list[str]) -> None:
    provenance = entry.get("provenance")
    if (
        not isinstance(provenance, dict)
        or provenance.get("kind") != "project"
        or provenance.get("source_id") != msgid
        or provenance.get("review") not in ("draft", "reviewed")
    ):
        raise ValueError(f"invalid provenance: {msgid}")
    if msgid not in covered:
        return
    reviewer = provenance.get("reviewer")
    if (
        provenance.get("review") != "reviewed"
        or not isinstance(reviewer, str)
        or not reviewer.strip()
    ):
        raise ValueError(f"unreviewed covered message: {msgid}")
    try:
        datetime.date.fromisoformat(provenance["reviewed_on"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"invalid review date: {msgid}") from exc


def _validate_entry(
    msgid: str, entry: dict, source: dict, locale: str, covered: list[str]
) -> None:
    if not ID.fullmatch(msgid) or not isinstance(entry, dict):
        raise ValueError(f"invalid message: {msgid}")
    params = entry.get("parameters")
    if not isinstance(params, dict) or any(
        not NAME.fullmatch(name) or kind not in ("text", "number", "date")
        for name, kind in params.items()
    ):
        raise ValueError(f"invalid parameters: {msgid}")
    kind = entry.get("kind")
    if kind == "text":
        forms = {"text": entry.get("value")}
    elif kind == "plural" and params.get(entry.get("count_parameter")) == "number":
        forms = entry.get("forms")
        required = {"one", "other"} | ({"many"} if locale == "fr-CA" else set())
        if not isinstance(forms, dict) or not required <= forms.keys():
            raise ValueError(f"missing plural form: {msgid}")
    else:
        raise ValueError(f"invalid message kind: {msgid}")
    if any(
        not isinstance(value, str)
        or not value.strip()
        or placeholders(value) != set(params)
        for value in forms.values()
    ):
        raise ValueError(f"invalid template: {msgid}")
    if not source or any(
        entry.get(key) != source.get(key)
        for key in ("kind", "parameters", "count_parameter")
    ):
        raise ValueError(f"catalogue parity mismatch: {msgid}")
    _validate_provenance(msgid, entry, covered)


def validate_catalogues(catalogues: dict, covered: list[str]) -> None:
    """Fail on malformed or inconsistent entries, including declared coverage."""
    if len(covered) != len(set(covered)):
        raise ValueError("duplicate covered ID")
    english = catalogues["en-CA"]
    for locale in ("en-CA", "fr-CA"):
        cat = catalogues[locale]
        if (
            (cat.get("schema_version"), cat.get("locale"))
            != ("synthpopcan-web-messages-v1", locale)
            or not isinstance(cat.get("revision"), str)
            or not cat["revision"]
        ):
            raise ValueError(f"invalid catalogue header: {locale}")
        if cat["revision"] != english["revision"] or not isinstance(
            cat.get("messages"), dict
        ):
            raise ValueError(f"revision or messages mismatch: {locale}")
        for msgid, entry in cat["messages"].items():
            _validate_entry(
                msgid, entry, english["messages"].get(msgid), locale, covered
            )
        for msgid in covered:
            if msgid not in cat["messages"]:
                raise ValueError(f"missing covered message: {msgid}")


def guard_literals(entries: list[dict], approved: dict[str, int]) -> None:
    """Require review of every changed string expression in the covered adapter."""
    current = collections.Counter(entry["source"] for entry in entries)
    if current != collections.Counter(approved):
        raise ValueError(
            f"presentation adapter literals changed: {dict(current - collections.Counter(approved))}; update the catalogue or review the allowlist"
        )


def _message_references(draft_ids: list[str]) -> dict[str, list[str]]:
    """Give reviewers source hints, without inferring coverage from literal IDs."""
    references: dict[str, list[str]] = collections.defaultdict(list)
    for path in [WEB / "index.html", *sorted(WEB.glob("*.mjs"))]:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for msgid in re.findall(r"\bweb(?:\.[a-z][a-z0-9]*)+", line):
                hint = f"{path.name}:{number}"
                if msgid + ".${" in line:
                    for candidate in draft_ids:
                        if candidate.startswith(msgid + "."):
                            references[candidate].append(hint + " (dynamic prefix)")
                    continue
                if f'data-i18n-aria-label="{msgid}"' in line:
                    hint += " (accessible label)"
                if f'data-i18n-help="{msgid}"' in line:
                    hint += " (help)"
                references[msgid].append(hint)
    return references


def _review_text(entry: dict) -> str:
    """Keep each locale's own plural categories together for one decision."""
    if entry.get("kind") == "plural":
        return "\n".join(f"{name}: {text}" for name, text in entry["forms"].items())
    return entry.get("value", "")


def _spreadsheet_text(value: str) -> str:
    """Prevent formula evaluation when reviewers open the CSV in a spreadsheet."""
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def write_review_csv(path: Path, catalogues: dict, draft_ids: list[str]) -> None:
    """Export validated drafts without overwriting an existing reviewer's work."""
    english, french = catalogues["en-CA"], catalogues["fr-CA"]
    references = _message_references(draft_ids)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "message_id",
                "en-CA",
                "fr-CA",
                "decision",
                "suggested_fr-CA",
                "notes",
                "reviewer",
                "reviewed_on",
                "parameters",
                "count_parameter",
                "source_references",
                "revision",
            ],
        )
        writer.writeheader()
        for msgid in draft_ids:
            source = english["messages"][msgid]
            writer.writerow(
                {
                    "message_id": msgid,
                    "en-CA": _spreadsheet_text(_review_text(source)),
                    "fr-CA": _spreadsheet_text(
                        _review_text(french["messages"].get(msgid, {}))
                    ),
                    "parameters": ", ".join(
                        f"{{{name}}} ({kind})"
                        for name, kind in source["parameters"].items()
                    ),
                    "count_parameter": source.get("count_parameter", ""),
                    "source_references": ", ".join(references.get(msgid, []))
                    or "No literal reference",
                    "revision": _spreadsheet_text(english["revision"]),
                }
            )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-report", action="store_true")
    parser.add_argument(
        "--review-csv",
        type=Path,
        metavar="PATH",
        help="Export a new bilingual CSV for human review after the checks pass.",
    )
    args = parser.parse_args()

    def load(path: Path) -> dict:
        return json.loads(path.read_text(), object_pairs_hook=unique_object)

    policy = load(POLICY)
    catalogues = {loc: load(WEB / f"messages.{loc}.json") for loc in ("en-CA", "fr-CA")}
    validate_catalogues(catalogues, policy["covered_ids"])
    path = WEB / "localization-ui.mjs"
    guard_literals(
        inventory_file(path, ROOT / "node_modules/.bin/biome")["entries"],
        policy["approved_adapter_literals"],
    )
    ids = sorted(catalogues["en-CA"]["messages"])
    report = {
        "revision": catalogues["en-CA"]["revision"],
        "guarded_literal_module": "src/synthpopcan/web/localization-ui.mjs",
        "covered_ids": sorted(policy["covered_ids"]),
        "draft_ids": sorted(set(ids) - set(policy["covered_ids"])),
        "counts": {
            "covered_messages": len(policy["covered_ids"]),
            "draft_messages": len(set(ids) - set(policy["covered_ids"])),
            "untranslated_surface_groups": 4,
        },
        "untranslated_surfaces": [
            "unrecognized server details, worker exceptions and legacy events",
            "source data, model metadata and third-party attribution",
            "reproduction commands, raw diagnostics and machine identifiers",
            "generated reports and standalone maps",
        ],
        "note": "Draft translations are a preview and are not reviewed coverage.",
    }
    text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.write_report:
        REPORT.write_text(text)
    elif not REPORT.is_file() or REPORT.read_text() != text:
        raise SystemExit(
            "Web localization coverage report is stale; rerun with --write-report."
        )
    print("Web localization catalogue and scoped literal guard passed.")
    if args.review_csv:
        try:
            write_review_csv(args.review_csv, catalogues, report["draft_ids"])
        except FileExistsError:
            parser.error(
                f"{args.review_csv} already exists. Choose a new worksheet path."
            )
        except OSError as exc:
            parser.error(f"Cannot write review worksheet: {exc}")
        print(f"Wrote {len(report['draft_ids'])} draft IDs to {args.review_csv}.")


if __name__ == "__main__":
    main()

"""Catalogue gate rejects changed coverage and unsafe presentation literals."""

from __future__ import annotations

import copy
import csv
import importlib.util
import json
import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest

from synthpopcan._web_error_messages import (
    _RESTART_MESSAGES,
    conditional_message,
    restart_message,
)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location(
    "check_web_localization", ROOT / "scripts/check_web_localization.py"
)
assert spec and spec.loader
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


@pytest.fixture
def catalogues():
    web = ROOT / "src/synthpopcan/web"
    return {
        locale: json.loads((web / f"messages.{locale}.json").read_text())
        for locale in ("en-CA", "fr-CA")
    }


def test_small_area_fixed_server_errors_have_exact_presentation_mappings():
    adapter = (ROOT / "src/synthpopcan/web/localization-ui.mjs").read_text()
    markers = (
        "matching Statistics Canada CT geography",
        "requires broad pack",
        "requires its matching source upload",
        "require person controls and an explicit Census geography",
        "Census Profile tract CSV or ZIP",
        "private-household denominators",
        "rounding envelope",
        "suppressed",
        "duplicate",
        "missing",
        "unavailable or invalid",
        "not base-five",
        "Unknown ",
        "conditional and person geographies differ",
        "under-15",
        "eligible category targets must sum",
        "unsupported eligible",
        "unknown age eligibility",
        "unrecognized internal problem",
    )
    conditional = {conditional_message(ValueError(marker)) for marker in markers}
    for message in conditional:
        # Preflight, durable-run creation and restart use distinct endpoint keys.
        assert adapter.count(json.dumps(message, ensure_ascii=False)) == 3
    for message in (*_RESTART_MESSAGES, restart_message(ValueError("unknown"))):
        assert json.dumps(message, ensure_ascii=False) in adapter


def test_preview_is_valid_but_cannot_claim_unreviewed_coverage(catalogues):
    catalogues["fr-CA"]["messages"]["web.language.label"]["provenance"]["review"] = (
        "draft"
    )
    check.validate_catalogues(catalogues, [])
    with pytest.raises(ValueError, match="unreviewed covered"):
        check.validate_catalogues(catalogues, ["web.language.label"])


def test_review_csv_exports_only_pending_ids_without_changing_coverage(
    tmp_path, monkeypatch
):
    worksheet = tmp_path / "review" / "drafts.csv"
    monkeypatch.setattr(sys, "argv", ["check", "--review-csv", str(worksheet)])
    # The literal guard is tested separately. This CLI check needs no Node install.
    monkeypatch.setattr(check, "inventory_file", lambda *_: {"entries": []})
    monkeypatch.setattr(check, "guard_literals", lambda *_: None)
    report = check.REPORT.read_bytes()
    check.main()
    assert check.REPORT.read_bytes() == report
    with worksheet.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert [row["message_id"] for row in rows] == json.loads(report)["draft_ids"]
    worksheet.write_text("Review in progress")
    with pytest.raises(SystemExit, match="2"):
        check.main()
    assert worksheet.read_text() == "Review in progress"


def test_every_pair_can_be_exported_for_fresh_review(catalogues, tmp_path):
    # Exercise all rows even when the current revision has no pending decisions.
    worksheet = tmp_path / "review.csv"
    ids = sorted(catalogues["en-CA"]["messages"])
    check.write_review_csv(worksheet, catalogues, ids)
    with worksheet.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert rows and [row["message_id"] for row in rows] == ids
    assert all(row["fr-CA"].strip() for row in rows)
    assert all(
        row["source_references"]
        and "No literal reference" not in row["source_references"]
        for row in rows
    )
    assert all(row["revision"] == catalogues["en-CA"]["revision"] for row in rows)
    fields = ("decision", "suggested_fr-CA", "notes", "reviewer", "reviewed_on")
    assert all(row[field] == "" for row in rows for field in fields)


def test_review_csv_gives_context_and_keeps_locale_specific_forms(catalogues, tmp_path):
    worksheet = tmp_path / "review.csv"
    check.write_review_csv(
        worksheet,
        catalogues,
        [
            "web.shell.workbench",
            "web.smallarea.ui041",
            "web.smallarea.error.family",
            "web.smallarea.warning",
        ],
    )
    with worksheet.open(encoding="utf-8-sig", newline="") as stream:
        label, help_text, error, warning = csv.DictReader(stream)
    assert "accessible label" in label["source_references"]
    assert "help" in help_text["source_references"]
    assert "dynamic prefix" in error["source_references"]
    assert warning["parameters"] == "{count} (number)"
    assert warning["count_parameter"] == "count"
    for locale in ("en-CA", "fr-CA"):
        forms = catalogues[locale]["messages"]["web.smallarea.warning"]["forms"]
        assert warning[locale].splitlines() == [
            f"{key}: {value}" for key, value in forms.items()
        ]


def test_review_csv_handles_untranslated_and_formula_like_text(catalogues, tmp_path):
    msgid = "web.language.label"
    catalogues["en-CA"]["messages"][msgid]["value"] = "  =1+1"
    del catalogues["fr-CA"]["messages"][msgid]
    check.validate_catalogues(catalogues, [])
    worksheet = tmp_path / "review.csv"
    check.write_review_csv(worksheet, catalogues, [msgid])
    with worksheet.open(encoding="utf-8-sig", newline="") as stream:
        [row] = csv.DictReader(stream)
    assert row["en-CA"] == "'  =1+1"
    assert row["fr-CA"] == ""


def test_shared_shell_bindings_have_matching_catalogue_entries(catalogues):
    class Bindings(HTMLParser):
        def __init__(self):
            super().__init__()
            self.ids = []

        def handle_starttag(self, tag, attrs):
            del tag
            self.ids.extend(
                value
                for key, value in attrs
                if key in {"data-i18n", "data-i18n-aria-label", "data-i18n-help"}
            )

    parser = Bindings()
    parser.feed((ROOT / "src/synthpopcan/web/index.html").read_text())
    assert parser.ids
    for catalogue in catalogues.values():
        assert set(parser.ids) <= catalogue["messages"].keys()


def test_duplicate_json_keys_are_rejected():
    with pytest.raises(ValueError, match="duplicate JSON key"):
        json.loads('{"messages":{"x":1,"x":2}}', object_pairs_hook=check.unique_object)


def test_placeholder_parity_and_braces_are_enforced(catalogues):
    changed = copy.deepcopy(catalogues)
    changed["fr-CA"]["messages"]["web.language.label"]["value"] = "Bonjour {name}"
    with pytest.raises(ValueError, match="invalid template"):
        check.validate_catalogues(changed, [])
    assert check.placeholders("{{{name}}}") == {"name"}
    with pytest.raises(ValueError, match="unbalanced"):
        check.placeholders("value }")


def test_plural_categories_and_review_provenance_are_required(catalogues):
    msg = {
        "kind": "plural",
        "count_parameter": "count",
        "parameters": {"count": "number"},
        "provenance": {"kind": "project", "source_id": "web.count", "review": "draft"},
    }
    catalogues["en-CA"]["messages"]["web.count"] = {
        **msg,
        "forms": {"one": "{count} item", "other": "{count} items"},
    }
    catalogues["fr-CA"]["messages"]["web.count"] = {
        **msg,
        "forms": {"one": "{count} article", "other": "{count} articles"},
    }
    with pytest.raises(ValueError, match="missing plural"):
        check.validate_catalogues(catalogues, [])
    catalogues["fr-CA"]["messages"]["web.count"]["forms"]["many"] = "{count} articles"
    check.validate_catalogues(catalogues, [])


def test_literal_guard_rejects_additions_and_omissions():
    approved = {'"#selector"': 1}
    check.guard_literals([{"source": '"#selector"'}], approved)
    with pytest.raises(ValueError, match="literals changed"):
        check.guard_literals(
            [{"source": '"#selector"'}, {"source": '"New hard-coded message"'}],
            approved,
        )
    with pytest.raises(ValueError, match="literals changed"):
        check.guard_literals([], approved)


@pytest.fixture
def reviewed_core():
    """Exercise approval and rejection independently of the shipped catalogues."""
    paths = {
        name: [f"web.fixture.{name.replace('_', '')}"]
        for name in ("shared", "ipf", "model", "small_area")
    }
    ids = [key for group in paths.values() for key in group]
    policy = {"core_revision": "fixture", "core_paths": paths, "covered_ids": ids}
    catalogues = {
        locale: {
            "locale": locale,
            "schema_version": "synthpopcan-web-messages-v1",
            "revision": "fixture",
            "messages": {
                key: {
                    "kind": "text",
                    "value": label,
                    "parameters": {},
                    "provenance": {
                        "kind": "project",
                        "source_id": key,
                        "review": "reviewed",
                        "reviewer": "Fixture",
                        "reviewed_on": "2026-12-29",
                    },
                }
                for key in ids
            },
        }
        for locale, label in (("en-CA", "Example"), ("fr-CA", "Exemple"))
    }
    return catalogues, policy


def test_strict_mode_requires_every_declared_pair(reviewed_core):
    catalogues, policy = reviewed_core
    counts = check.check_core(catalogues, policy, require_reviewed=True)
    assert counts == {
        path: {"required": 1, "covered": 1} for path in policy["core_paths"]
    }
    policy["covered_ids"].pop()
    partial = check.check_core(catalogues, policy, require_reviewed=False)
    assert partial["small_area"] == {"required": 1, "covered": 0}
    with pytest.raises(ValueError, match="1 of 4 core messages"):
        check.check_core(catalogues, policy, require_reviewed=True)


@pytest.mark.parametrize("locale", ["en-CA", "fr-CA"])
@pytest.mark.parametrize(
    "change, expected",
    [
        ({"review": "draft"}, "unreviewed"),
        ({"reviewer": "   "}, "unreviewed"),
        ({"reviewed_on": "2026-02-30"}, "invalid review date"),
        ({"reviewed_on": "20261229"}, "invalid review date"),
        ({"source_id": "web.fixture.model"}, "invalid provenance"),
    ],
)
def test_invalid_approvals_are_rejected(reviewed_core, locale, change, expected):
    catalogues, policy = reviewed_core
    catalogues[locale]["messages"]["web.fixture.ipf"]["provenance"].update(change)
    with pytest.raises(ValueError, match=expected):
        check.check_core(catalogues, policy, require_reviewed=True)


def test_core_scope_cannot_shrink_with_catalogues(reviewed_core):
    catalogues, policy = reviewed_core
    policy["covered_ids"] = []
    for locale in ("fr-CA", "en-CA"):
        del catalogues[locale]["messages"]["web.fixture.ipf"]
        with pytest.raises(ValueError, match="missing: web.fixture.ipf"):
            check.check_core(catalogues, policy, require_reviewed=False)


def test_core_scope_requires_all_four_paths_and_current_revision(reviewed_core):
    catalogues, policy = reviewed_core
    paths = policy["core_paths"]
    paths["shared"].append("web.fixture.ipf")
    with pytest.raises(ValueError, match="duplicate core ID"):
        check.check_core(catalogues, policy, require_reviewed=True)
    paths["shared"].pop()
    policy["core_revision"] = "stale"
    with pytest.raises(ValueError, match="policy revision"):
        check.check_core(catalogues, policy, require_reviewed=True)
    del paths["model"]
    with pytest.raises(ValueError, match="expected core paths"):
        check.check_core(catalogues, policy, require_reviewed=True)


@pytest.mark.parametrize(
    "version, flags",
    [("1.2.1", ["--require-reviewed"]), ("1.3.0", []), ("1.3.1", []), ("1.10.0", [])],
)
def test_draft_release_fails_before_writing_any_evidence(
    tmp_path, reviewed_core, monkeypatch, capsys, version, flags
):
    catalogues, policy = reviewed_core
    policy["covered_ids"] = []
    for catalogue in catalogues.values():
        for msg in catalogue["messages"].values():
            msg["provenance"]["review"] = "draft"
        (tmp_path / f"messages.{catalogue['locale']}.json").write_text(
            json.dumps(catalogue)
        )
    policy_path = tmp_path / "policy.json"
    policy_path.write_text(json.dumps(policy))
    (tmp_path / "pyproject.toml").write_text(f'[project]\nversion="{version}"')
    report = tmp_path / "report.json"
    monkeypatch.setattr(check, "WEB", tmp_path)
    monkeypatch.setattr(check, "ROOT", tmp_path)
    monkeypatch.setattr(check, "POLICY", policy_path)
    monkeypatch.setattr(check, "REPORT", report)
    monkeypatch.setattr(sys, "argv", ["check", "--write-report", *flags])
    with pytest.raises(SystemExit, match="2"):
        check.main()
    assert "4 of 4 core messages still need human review" in capsys.readouterr().err
    assert not report.exists()


def test_dynamic_references_follow_real_validation_codes(tmp_path, monkeypatch):
    monkeypatch.setattr(check, "WEB", tmp_path)
    (tmp_path / "index.html").write_text('<span data-i18n="web.example"></span>')
    (tmp_path / "small-area-request.mjs").write_text(
        'throw new SmallAreaValidationError("newcode", "New error");'
    )
    (tmp_path / "render.mjs").write_text(
        "const id = `web.smallarea.error.${error.code}`;"
    )
    assert set(check._message_references()) == {
        "web.example",
        "web.smallarea.error.newcode",
    }

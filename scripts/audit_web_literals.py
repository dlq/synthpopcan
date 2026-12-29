"""Inventory JavaScript string and template expressions using the locked Biome parser.

Run after ``npm ci``. Entries are candidates for human review, not translations
or an automatic determination that a value is safe to localize.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
NODE = re.compile(
    r"\b(JS_STRING_LITERAL_EXPRESSION|JS_TEMPLATE_EXPRESSION)@(\d+)\.\.(\d+)"
)
_PRESENTATION_ASSIGNMENT = re.compile(
    r"(?:^|[;{}])\s*[\w.$\[\]]+\.(?:textContent|innerText)\s*=\s*$"
)
_MACHINE_ASSIGNMENT = re.compile(
    r"(?:^|[;{}])\s*[\w.$\[\]]+\.(?:className|id|type|href|download)\s*=\s*$"
)
_DOM_MACHINE_CALL = re.compile(
    r"\b(?:createElement|getElementById|querySelector|querySelectorAll)\(\s*$"
)

# Each module review is bound to its exact source hash. Changed files fall back
# to syntax-based classification and cannot inherit a stale human review.
_REVIEWED_MODULES = {
    "model-messages.mjs": (
        "ca63d9eea153f8be895cd6483cc23ba9c2ae9ea9e69143f7c66d2ed25b1dda68",
        "web-presentation-and-control-mixed-preserve",
        frozenset(),
    ),
    "ipf-messages.mjs": (
        "64936974a7ea963d92c573619434e7442559c6d3440116fc729b30293876f2fa",
        "web-presentation-and-control-mixed-preserve",
        frozenset(),
    ),
    "cli-commands.mjs": (
        "cf34a05e4df4f7cf237cb9b139ef7d696fe21445e294b7ec108f92b7a062780a",
        "generated-shell-mixed-preserve",
        frozenset(),
    ),
    "csv.mjs": (
        "8e88d5bd7222c3823da398cc11a666b32d5775bb2cb02c93be32d8068c07802e",
        "machine-data-or-protocol-preserve",
        frozenset({82}),
    ),
    "preview.mjs": (
        "b9d9579e016ff44cedba75175a5ebaca6c51e2b9d1cc007a753c179247eb4913",
        "machine-data-or-protocol-preserve",
        frozenset(),
    ),
    "run-api.mjs": (
        "e4e54f6efe37ca421f5facef296c8ae58231d736c65407c185f1d76cb0f9d7f4",
        "machine-data-or-protocol-preserve",
        frozenset({16}),
    ),
    "run-events.mjs": (
        "a5d3f7d0e893951cb37416c5c1e791d1a196a70fa94724e56984daf32b7d1d01",
        "machine-data-or-protocol-preserve",
        frozenset(),
    ),
    "small-area-request.mjs": (
        "e5e79a64d3a4acc1fc4a58858b5ddc0e09eb83908d9af6ca98b48daa2a352aaa",
        "machine-data-or-protocol-preserve",
        frozenset({49, 35, 21, 42, 29, 14}),
    ),
    "starter-files.mjs": (
        "44262810ba6e9e604245825dbf62a2c228bb4bc4650fb0c708958e1c57698520",
        "machine-data-or-protocol-preserve",
        frozenset(),
    ),
    "http.mjs": (
        "89ae5fe7877e1d2e00f11fa56a39d18ecef4a42b306d58a0d1b1d21efd1b6bef",
        "machine-data-or-protocol-preserve",
        frozenset({11}),
    ),
    "form-utils.mjs": (
        "be827e2bf3974227adb336e65b042a8f028abac41116096db8bda3c2628be6c4",
        "machine-data-or-protocol-preserve",
        frozenset({49, 35}),
    ),
    "run-list.mjs": (
        "c92ce591394bfac3f4812d3ede866158312a6319ee33ad984edccd6644074a18",
        "machine-data-or-protocol-preserve",
        frozenset(),
    ),
    "run-workbench-model.mjs": (
        "081608c5aeba4753a16b4c26e77fcbd71f8fdcfb733fc399b79d58bcbe37ad61",
        "machine-data-or-protocol-preserve",
        frozenset(),
    ),
    "runs-workbench.mjs": (
        "ae75f131a16b8830737d5351351152ec6ba5c7328ecf20b16920a1c8fa4dab2d",
        "machine-data-or-protocol-preserve",
        frozenset(),
    ),
    "small-area-workflow.mjs": (
        "83cb845632a7d43cd1cc4f84aba98f86e8a517cccf01c56fcc2e46dddcd98109",
        "machine-data-or-protocol-preserve",
        frozenset(),
    ),
    "app.mjs": (
        "e2ec3725167ad2b7205131488b0ab62310e2b9a33b90bd33ed22c34175a7a03d",
        "machine-data-or-protocol-preserve",
        frozenset(),
    ),
    "result-ui.mjs": (
        "60e80c2aac42d28e1db2ecdac51197ee35f15c1e082ae7cb17fb491bbcfbbc06",
        "machine-data-or-protocol-preserve",
        frozenset(),
    ),
    "localization.mjs": (
        "089af5b7b64d1b9f057102cbd5fc301048f85079585805a4849236cf561cb7a2",
        "machine-data-or-protocol-preserve",
        frozenset(),
    ),
    "localization-ui.mjs": (
        "49f2095863c15a663bf9c19f3efc4c1bcec73eaa2d6130fdb076d3c423c466a0",
        "machine-data-or-protocol-preserve",
        frozenset(),
    ),
    "small-area-messages.mjs": (
        "2bfed82e444a5b09311e6513b86072c2148efc1f572dbb5b0e96aec4e19066cc",
        "web-presentation-and-control-mixed-preserve",
        frozenset(),
    ),
}

_REVIEWED_PRESENTATION = {
    "run-list.mjs": {
        (6, '"IPF"'),
        (7, '"Model"'),
        (8, '"Small area"'),
        (11, '"Draft"'),
        (12, '"Queued"'),
        (13, '"Running"'),
        (14, '"Cancelling"'),
        (15, '"Succeeded"'),
        (16, '"Failed"'),
        (17, '"Cancelled"'),
        (18, '"Interrupted"'),
        (75, '"No runs yet. Start with the demo or your own CSV files."'),
    },
    "small-area-workflow.mjs": {
        (
            82,
            '"Reviewed control packs are unavailable; raw normalized '
            'controls remain available."',
        ),
        (106, '"Uploading and checking the planned small-area run..."'),
        (154, '"Inputs changed. Estimate the run again before starting."'),
        (179, '"marital status"'),
        (180, '"education"'),
        (181, '"labour-force"'),
        (182, '"work activity"'),
        (
            237,
            '"Preflight complete. Review the scale before starting the durable run."',
        ),
        (238, '"Preflight found insufficient workspace capacity."'),
        (253, '"Target geographies"'),
        (254, '"Target households"'),
        (255, '"Estimated persons"'),
        (256, '"Candidate pool"'),
        (266, '"Workspace capacity"'),
        (270, '"Too little disk space"'),
        (276, '"Control pack"'),
        (282, '"Start durable small-area run"'),
        (288, '"Starting the durable small-area run..."'),
    },
}

_REVIEWED_PRESENTATION_LINES = {
    "run-workbench-model.mjs": frozenset(
        {
            44,
            54,
            55,
            59,
            67,
            68,
            69,
            71,
            73,
            74,
            75,
            83,
            160,
            172,
            173,
            175,
            177,
            178,
            180,
            181,
            182,
            183,
            184,
            192,
            194,
            195,
            198,
            199,
            201,
            202,
            204,
            205,
            216,
            217,
            218,
            221,
            222,
            223,
            224,
            225,
            228,
            229,
            230,
            238,
            244,
            248,
            249,
            250,
            251,
            260,
            265,
            266,
            274,
            275,
            276,
            280,
            284,
            285,
        }
    ),
    "runs-workbench.mjs": frozenset(
        {
            90,
            105,
            106,
            156,
            242,
            278,
            292,
            304,
            314,
            339,
            354,
            364,
            366,
            375,
            402,
            403,
            431,
            445,
            456,
            483,
            499,
            562,
            624,
            644,
            657,
            672,
            707,
            769,
            785,
            787,
            788,
            793,
            798,
            803,
            852,
            857,
            859,
            860,
            872,
            894,
            899,
            906,
            907,
            939,
            950,
            967,
            969,
            970,
            984,
            990,
            992,
        }
    ),
    "small-area-workflow.mjs": frozenset(),
    "result-ui.mjs": frozenset({160, 157, 159}),
    "localization.mjs": frozenset({293, 3}),
}

_REVIEWED_MACHINE_EXCEPTIONS = {
    "run-workbench-model.mjs": {
        (54, '"web.ipfui.m061"'),
        (55, '"web.ipfui.m062"'),
        (59, '"web.ipfui.m064"'),
        (59, '"web.ipfui.m065"'),
        (177, '"web.modelui.safedemo"'),
        (178, '"web.modelui.recorded"'),
        (181, '"web.modelui.noconditions"'),
        (201, '"web.modelui.m029"'),
        (202, '"web.modelui.m030"'),
        (205, '"web.modelui.m031"'),
        (228, '"web.smallarea.dynamic027"'),
        (260, '"web.smallarea.dynamic028"'),
        (274, '"model"'),
        (275, '"small_area"'),
    },
    "runs-workbench.mjs": {
        (90, '"web.ipfui.download"'),
        (156, '"draft"'),
        (278, '"success"'),
        (292, '"warning"'),
        (304, '""'),
        (304, '"uploading"'),
        (314, '"success"'),
        (339, '"warning"'),
        (354, '""'),
        (354, '"preflight"'),
        (364, '"success"'),
        (366, '"error"'),
        (445, '"#preflight-intro"'),
        (456, '"#preflight-intro"'),
        (483, '""'),
        (499, '"success"'),
        (562, '"warning"'),
        (624, '"success"'),
        (657, '"success"'),
        (769, '"web.run.identifier"'),
        (793, '"#run-subtitle"'),
        (798, '"#run-subtitle"'),
        (803, '"#run-subtitle"'),
        (857, '""'),
        (859, '""'),
        (894, '""'),
    },
    "result-ui.mjs": {(159, '""')},
}

_REVIEWED_MIXED_LINES = {
    "runs-workbench.mjs": frozenset(),
    "small-area-workflow.mjs": frozenset({179, 180, 181, 182}),
    "app.mjs": frozenset({39}),
    "small-area-request.mjs": frozenset({25}),
}


def reviewed_module_role(
    name: str, digest: str, line: int, text: str = ""
) -> str | None:
    """Apply a source-bound review; a modified file requires fresh review."""
    policy = _REVIEWED_MODULES.get(name)
    if policy is None or digest != policy[0]:
        return None
    if line in _REVIEWED_MIXED_LINES.get(name, frozenset()):
        return "web-presentation-and-control-mixed-preserve"
    if (line, text) in _REVIEWED_PRESENTATION.get(name, set()):
        return "web-presentation-candidate"
    if line in _REVIEWED_PRESENTATION_LINES.get(name, frozenset()) and (
        line,
        text,
    ) not in _REVIEWED_MACHINE_EXCEPTIONS.get(name, set()):
        return "web-presentation-candidate"
    return "web-error-message-candidate" if line in policy[2] else policy[1]


def expression_role(source: bytes, start: int) -> str:
    """Classify only direct, unambiguous sinks; keep other uses under review."""
    line_start = source.rfind(b"\n", 0, start) + 1
    prefix = source[line_start:start].decode("utf-8")
    if _PRESENTATION_ASSIGNMENT.search(prefix):
        return "direct-presentation-candidate"
    if _MACHINE_ASSIGNMENT.search(prefix) or _DOM_MACHINE_CALL.search(prefix):
        return "dom-identifier-or-structure-preserve"
    return "review-required"


def inventory_file(path: Path, parser: Path) -> dict[str, Any]:
    """Read parser byte ranges and preserve each expression's exact source text."""
    source = path.read_bytes()
    digest = hashlib.sha256(source).hexdigest()
    result = subprocess.run(
        [str(parser), "inspect", "file", str(path), "--colors=off"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    entries = []
    for match in NODE.finditer(result.stdout):
        start, end = int(match[2]), int(match[3])
        if start >= end or end > len(source):
            raise ValueError(f"invalid parser range {start}..{end} for {path}")
        text = source[start:end].decode("utf-8").strip()
        if not text.startswith(('"', "'", "`")):
            raise ValueError(f"unexpected expression at {path}:{start}")
        line = source[:start].count(b"\n") + 1
        reviewed = reviewed_module_role(path.name, digest, line, text)
        syntax_role = expression_role(source, start)
        entries.append(
            {
                "line": line,
                "start_byte": start,
                "end_byte": end,
                "kind": "template"
                if match[1] == "JS_TEMPLATE_EXPRESSION"
                else "string",
                "source": text,
                "role": syntax_role
                if syntax_role == "direct-presentation-candidate"
                else reviewed or syntax_role,
            }
        )
    return {"source_sha256": digest, "entries": entries}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    biome = ROOT / "node_modules/.bin/biome"
    if not biome.is_file():
        parser.error(
            "Biome is unavailable; run npm ci before generating this inventory"
        )
    report = {
        "scope": "JavaScript string and template expressions; roles require review",
        "files": {
            path.relative_to(ROOT).as_posix(): inventory_file(path, biome)
            for path in sorted((ROOT / "src/synthpopcan/web").rglob("*.mjs"))
        },
    }
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Check web assets and run Playwright from an isolated wheel installation."""

from __future__ import annotations

import os
import subprocess
import sys
import tarfile
import zipfile
from collections.abc import Iterable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _assets(folder: Path) -> dict[str, bytes]:
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in folder.rglob("*")
        if path.is_file()
        and "__pycache__" not in path.parts
        and path.name != ".DS_Store"
    }


def _check_names(
    archive: Path, names: Iterable[str], prefix: str, expected: dict[str, bytes]
) -> None:
    missing = set(expected)
    for name in names:
        if not name.startswith(prefix) or name.endswith("/"):
            continue
        relative = name.removeprefix(prefix)
        if relative not in missing:
            raise ValueError(
                f"{archive.name}: unexpected or duplicate web asset {name}"
            )
        missing.remove(relative)
    if missing:
        raise ValueError(f"{archive.name}: missing web assets {sorted(missing)}")


def check_web_assets(wheel: Path, sdist: Path, expected: dict[str, bytes]) -> None:
    """Require exactly the checkout's web files in both distributions."""
    with zipfile.ZipFile(wheel) as package:
        prefix = "synthpopcan/web/"
        _check_names(wheel, package.namelist(), prefix, expected)
        for name, data in expected.items():
            if package.read(prefix + name) != data:
                raise ValueError(f"{wheel.name}: web asset differs from source: {name}")

    with tarfile.open(sdist, "r:gz") as source:
        prefix = sdist.name.removesuffix(".tar.gz") + "/src/synthpopcan/web/"
        _check_names(sdist, (m.name for m in source if not m.isdir()), prefix, expected)
        for name, data in expected.items():
            entry = source.getmember(prefix + name)
            stream = source.extractfile(entry) if entry.isfile() else None
            if stream is None or stream.read() != data:
                raise ValueError(f"{sdist.name}: web asset differs from source: {name}")


def main(wheel: Path, sdist: Path) -> None:
    import synthpopcan

    installed = Path(synthpopcan.__file__).resolve().parent
    if installed.is_relative_to(ROOT) or "site-packages" not in installed.parts:
        raise RuntimeError(f"Expected an isolated SynthPopCan wheel, got {installed}")
    expected = _assets(ROOT / "src/synthpopcan/web")
    check_web_assets(wheel, sdist, expected)
    if not expected or _assets(installed / "web") != expected:
        raise ValueError(f"Installed web assets differ from the checkout: {installed}")
    print(
        f"Verified {len(expected)} web assets in wheel, sdist and {installed}.",
        flush=True,
    )

    # Pin the server to this installation. Node uses the checkout's test code.
    playwright = ROOT / "node_modules/.bin/playwright"
    if not playwright.is_file():
        raise SystemExit("Run npm ci and npx playwright install chromium first.")
    subprocess.run(
        [playwright, "test", "--config", ROOT / "playwright.config.mjs"],
        env={
            **os.environ,
            "PYTHONPATH": "",
            "SYNTHPOPCAN_E2E_WHEEL_CLI": str(
                Path(sys.executable).with_name("synthpopcan")
            ),
        },
        check=True,
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))

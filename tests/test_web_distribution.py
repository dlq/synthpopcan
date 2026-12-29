"""Release checks for the exact bytes shipped to browser users."""

from __future__ import annotations

import io
import tarfile
import zipfile
from pathlib import Path

import pytest

from scripts.check_web_distribution import check_web_assets

ASSETS = {
    "messages.en-CA.json": b'{"value":"Draft"}',
    "messages.fr-CA.json": '{"value":"Ébauche"}'.encode(),
    "images/icon.png": b"\x89PNG",
}


def _archives(
    folder: Path, wheel_assets: dict[str, bytes], sdist_assets: dict[str, bytes]
) -> tuple[Path, Path]:
    wheel = folder / "synthpopcan-1.3.0-py3-none-any.whl"
    sdist = folder / "synthpopcan-1.3.0.tar.gz"
    with zipfile.ZipFile(wheel, "w") as package:
        package.writestr("synthpopcan/__init__.py", "")
        for name, content in wheel_assets.items():
            package.writestr(f"synthpopcan/web/{name}", content)
    with tarfile.open(sdist, "w:gz") as source:
        for name, content in sdist_assets.items():
            item = tarfile.TarInfo(f"synthpopcan-1.3.0/src/synthpopcan/web/{name}")
            item.size = len(content)
            source.addfile(item, io.BytesIO(content))
    return wheel, sdist


def test_web_assets_match_both_distributions(tmp_path):
    wheel, sdist = _archives(tmp_path, ASSETS, ASSETS)
    check_web_assets(wheel, sdist, ASSETS)


@pytest.mark.parametrize("archive", ["wheel", "sdist"])
@pytest.mark.parametrize(
    "problem, message",
    [
        ("changed", "differs from source"),
        ("missing", "missing web assets"),
        ("extra", "unexpected or duplicate"),
    ],
)
def test_web_assets_reject_drift_in_either_distribution(
    tmp_path, archive, problem, message
):
    changed = ASSETS.copy()
    if problem == "missing":
        del changed["messages.fr-CA.json"]
    elif problem == "extra":
        changed["obsolete.mjs"] = b""
    else:
        changed["messages.fr-CA.json"] += b"\n"
    wheel, sdist = _archives(
        tmp_path,
        changed if archive == "wheel" else ASSETS,
        changed if archive == "sdist" else ASSETS,
    )
    with pytest.raises(ValueError, match=message):
        check_web_assets(wheel, sdist, ASSETS)

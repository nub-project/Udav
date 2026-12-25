"""Build dist/udav.pyz and the release archive of each platform."""

import shutil
import sys
import tarfile
import tempfile
import zipapp
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"

# Without this, "udav" would be tools/udav.py, which lies next to this script.
sys.path.insert(0, str(ROOT / "src"))

from udav import __version__


def build_zipapp():
    target = DIST / "udav.pyz"
    with tempfile.TemporaryDirectory() as staging:
        shutil.copytree(
            ROOT / "src" / "udav",
            Path(staging, "udav"),
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        # Not the main= of create_archive: its stub drops the exit code.
        shutil.copy(ROOT / "src" / "udav" / "__main__.py", staging)
        zipapp.create_archive(staging, target, interpreter="/usr/bin/env python3", compressed=True)
    target.chmod(0o755)
    return target


def build_archives(pyz):
    documents = [ROOT / "README.md", ROOT / "LICENSE"]
    for target in ("linux", "macos"):
        name = f"udav-v{__version__}-{target}"
        with tarfile.open(DIST / f"{name}.tar.gz", "w:gz") as archive:
            for path in (pyz, *documents):
                archive.add(path, f"{name}/{path.name}", filter=_unix_member)
    name = f"udav-v{__version__}-windows"
    with zipfile.ZipFile(DIST / f"{name}.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for path in (pyz, ROOT / "tools" / "udav.cmd", *documents):
            archive.write(path, f"{name}/{path.name}")


def _unix_member(member):
    # A build on Windows has no executable bit to copy.
    member.mode = 0o755 if member.name.endswith(".pyz") else 0o644
    member.uid = member.gid = 0
    member.uname = member.gname = ""
    return member


if __name__ == "__main__":
    DIST.mkdir(exist_ok=True)
    build_archives(build_zipapp())

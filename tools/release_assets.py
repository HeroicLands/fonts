"""Assemble the files a release attaches, from a finished build.

The release job builds the fonts, charts and specimens on the runner and then
runs this script. Nothing here compiles anything; it only packs what the build
wrote, so the zip is the same bytes wherever it is run from the same tree.

    python tools/release_assets.py --version 2.1.8 --out release-assets

Writes to the output directory:

- ``fonts-<version>.zip`` and ``fonts-<version>.zip.sha256``: the fonts, their
  manifest and stylesheet, the license and the README, laid out as the old npm
  package was (``fonts.json``, ``fonts.css``, ``fonts/``), so an extracted copy
  can stand in for an installed package. It is the file consumers pin, so it
  holds nothing a build does not read.
- ``charts.zip``: the charts, which are large and which consumers do not fetch.
- every README sample (``specimens/readme/*.png``) and specimen page
  (``specimens/pages/*``) as a flat file, so the README can link to them.

The zips are deterministic: members are sorted, timestamps are fixed to
``SOURCE_DATE_EPOCH`` (default 2026-01-01) and permissions are normalised, so
the checksum of a given tree does not depend on the machine.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# The zip's top-level members. fonts.json is the manifest package-build reads.
FILES = ["fonts.json", "fonts.css", "LICENSE", "README.md"]
TREES = ["fonts"]
FLAT = ["specimens/readme", "specimens/pages"]
FONT_SUFFIXES = {".ttf", ".woff2"}


def _stamp() -> tuple[int, int, int, int, int, int]:
    epoch = int(os.environ.get("SOURCE_DATE_EPOCH", "1767225600"))
    t = time.gmtime(max(epoch, 315532800))  # a zip cannot hold dates before 1980
    return (t.tm_year, t.tm_mon, t.tm_mday, t.tm_hour, t.tm_min, t.tm_sec)


def _members(root: Path, trees: list[str], files: list[str]) -> list[tuple[str, Path]]:
    found: dict[str, Path] = {}
    for name in files:
        path = root / name
        if not path.is_file():
            raise SystemExit(f"release_assets.py: error: {name} is missing; build first")
        found[name] = path
    for tree in trees:
        base = root / tree
        if not base.is_dir():
            raise SystemExit(f"release_assets.py: error: {tree}/ is missing; build first")
        for path in sorted(p for p in base.rglob("*") if p.is_file()):
            found[path.relative_to(root).as_posix()] = path
    return sorted(found.items())


def write_zip(dest: Path, members: list[tuple[str, Path]]) -> str:
    """Write a deterministic zip and return its sha256."""
    stamp = _stamp()
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, path in members:
            info = zipfile.ZipInfo(name, date_time=stamp)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            info.create_system = 3  # Unix, so the permissions above read the same everywhere
            z.writestr(info, path.read_bytes(), compresslevel=9)
    return hashlib.sha256(dest.read_bytes()).hexdigest()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--version", required=True, help="the release version, without the leading v")
    ap.add_argument("--out", required=True, type=Path, help="the directory to write into")
    ap.add_argument("--root", type=Path, default=ROOT, help="the built tree (default: the repository)")
    args = ap.parse_args(argv)

    root, out = args.root.resolve(), args.out
    out.mkdir(parents=True, exist_ok=True)

    name = f"fonts-{args.version}.zip"
    digest = write_zip(out / name, _members(root, TREES, FILES))
    (out / f"{name}.sha256").write_text(f"{digest}  {name}\n", encoding="utf-8")
    write_zip(out / "charts.zip", _members(root, ["charts"], []))

    flat = 0
    for tree in FLAT:
        for path in sorted((root / tree).glob("*")):
            if path.is_file() and path.suffix not in FONT_SUFFIXES:
                shutil.copy2(path, out / path.name)
                flat += 1

    print(f"{name}: {digest}")
    print(f"charts.zip and {flat} specimen images written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

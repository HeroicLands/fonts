# Copyright (c) 2026 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1
"""Confirm that the committed Teng Chou UFO is what ``build_ufo.py`` generates.

    .venv/bin/python tools/teng-chou/ufo_guard.py

The UFO is generated from the character and syllabary data, so its glyph files, font
info, features and lib hold nothing the data does not. The guard builds the UFO into a
temporary directory and compares every file with ``sources/TengChou.ufo``, and the names
``build_ufo.py`` writes with ``tools/names/tengchou.json``. A difference is a data edit
whose ``build_ufo.py`` run was left out, or a hand edit of a generated file. Each
difference is reported as an error on the committed file, naming the glyph where it is a
glyph file.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_ufo  # noqa: E402

ROOT = build_ufo.ROOT
UFO = ROOT / "sources" / "TengChou.ufo"
NAMES = ROOT / "tools" / "names" / "tengchou.json"


def files(base: Path) -> dict[str, bytes]:
    """Every file under ``base`` by its path relative to ``base``."""
    return {p.relative_to(base).as_posix(): p.read_bytes() for p in sorted(base.rglob("*")) if p.is_file()}


def differences(generated: Path, names: Path) -> list[str]:
    """The diagnostics for every committed file that differs from the generated one."""
    found = []
    committed, fresh = files(UFO), files(generated)
    for rel in sorted(committed.keys() | fresh.keys()):
        path = (UFO / rel).relative_to(ROOT).as_posix()
        if rel not in fresh:
            found.append(f"{path}:1:1: error: the generator writes no such file; run tools/teng-chou/build_ufo.py")
        elif rel not in committed:
            found.append(f"{path}:1:1: error: the generator writes this file and it is not committed; run tools/teng-chou/build_ufo.py")
        elif committed[rel] != fresh[rel]:
            found.append(f"{path}:1:1: error: the committed file differs from the generated one; run tools/teng-chou/build_ufo.py")
    if NAMES.read_bytes() != names.read_bytes():
        found.append(f"{NAMES.relative_to(ROOT).as_posix()}:1:1: error: the committed names differ from the generated ones; run tools/teng-chou/build_ufo.py")
    return found


def main():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "TengChou.ufo"
        names = Path(tmp) / "tengchou.json"
        build_ufo.build(out)
        build_ufo.write_names(names)
        found = differences(out, names)
        total = len(files(out))
    for line in found:
        print(line)
    print(f"{total} generated files: " + ("ok" if not found else f"{len(found)} differ"))
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()

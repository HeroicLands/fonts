# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Compare the generated Zethu UFO with its committed files without changing inputs."""

import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_ufo  # noqa: E402

ROOT = build_ufo.ROOT
UFO = ROOT / "sources/KhelathiZethuGlyphs.ufo"


def files(base):
    return {p.relative_to(base).as_posix(): p.read_bytes() for p in sorted(base.rglob("*")) if p.is_file()}


def differences(generated):
    committed, fresh = files(UFO), files(generated)
    found = []
    if not fresh:
        found.append("sources/KhelathiZethuGlyphs.ufo: error: the generator wrote no UFO files")
    for rel in sorted(committed.keys() | fresh.keys()):
        path = f"sources/KhelathiZethuGlyphs.ufo/{rel}"
        if rel not in fresh:
            found.append(f"{path}: error: the generator writes no such file")
        elif rel not in committed:
            found.append(f"{path}: error: the generated file is not committed")
        elif committed[rel] != fresh[rel]:
            found.append(f"{path}: error: committed bytes differ from CI regeneration; review the retained UFO artifact")
    return found


def keep(generated, dest):
    dest = dest.resolve()
    if ROOT.is_relative_to(dest) or (dest.is_relative_to(ROOT) and not dest.is_relative_to(ROOT / "build")):
        raise ValueError("the retained artifact must be under build/ or outside the checkout")
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / generated.name
    if target.is_symlink():
        raise ValueError("the retained UFO must not be a symlink")
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(generated, target)


def main():
    ap = argparse.ArgumentParser(description=__doc__, epilog=(
        "Inputs: committed drawing modules, encoding, and sources/KhelathiZethuGlyphs.ufo. "
        "Generation uses a temporary directory under build/. KHELATHI_ZETHU_UFO_KEEP optionally "
        "names an artifact directory, under build/ or outside the checkout; on a difference "
        "the generated UFO is retained there. Exit 0: identical; 1: different or failed; 2: invalid arguments."))
    ap.parse_args()
    build_dir = ROOT / "build"
    build_dir.mkdir(exist_ok=True)
    try:
        with tempfile.TemporaryDirectory(prefix="zethu-ufo-", dir=build_dir) as tmp:
            generated = build_ufo.build(Path(tmp) / "KhelathiZethuGlyphs.ufo")
            found = differences(generated)
            kept = os.environ.get("KHELATHI_ZETHU_UFO_KEEP")
            for problem in found:
                print(problem, file=sys.stderr)
            if found and kept:
                keep(generated, Path(kept))
        print("Zethu UFO: " + (f"{len(found)} differing files" if found else "identical"))
    except (ValueError, RuntimeError, OSError) as exc:
        print(f"tools/khelathi-zethu-glyphs/ufo_guard.py: error: {exc}", file=sys.stderr)
        return 1
    return int(bool(found))


if __name__ == "__main__":
    sys.exit(main())

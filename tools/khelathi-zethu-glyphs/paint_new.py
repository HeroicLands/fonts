# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Generate paint-map entries from the frontmost drawing part over each font region."""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE / "signs")]
import lib  # noqa: E402
import paint  # noqa: E402
from build import make, registry  # noqa: E402

BASE = {"01": "skin-male", "02": "skin-female", "03": "skin-female", "04": "skin-male"}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("ids", nargs="*", help="sign IDs to regenerate (default: drawn signs without paint entries)")
    ap.add_argument("--font", type=Path, default=ROOT / "fonts/KhelathiZethuGlyphs-Regular.ttf",
                    help="built font (default: fonts/KhelathiZethuGlyphs-Regular.ttf)")
    ap.add_argument("--out", type=Path, default=ROOT / "build/khelathi-zethu-glyphs/paint.json",
                    help="complete output paint map under build/ (default: build/khelathi-zethu-glyphs/paint.json)")
    args = ap.parse_args()
    out_path = args.out.resolve()
    if not out_path.is_relative_to(ROOT / "build"):
        ap.error("--out must be under build/")
    entries = json.loads((HERE / "encoding.json").read_text())["signs"]
    data = json.loads((HERE / "paint.json").read_text())
    drawn = {e["id"] for e in entries if e["drawn"]}
    ids = set(args.ids) if args.ids else drawn - data["signs"].keys()
    if ids - drawn:
        ap.error(f"unknown drawn sign IDs: {sorted(ids - drawn)}")
    glyphs = paint.Glyphs(args.font)
    reg = registry()
    ident = lambda x, y: (x, y)
    for sid in sorted(ids):
        g = sid[:2]
        sgn = make(f"{sid}.a", reg)
        dx0, dy0, dx1, dy1 = lib.sign_ink(sgn, ident, lib.HAIR).bounds
        gname = paint.gname(sid)
        fx0, fy0, fx1, fy1 = glyphs.bounds(gname)
        k = (fx1 - fx0) / (dx1 - dx0)
        to_d = lambda x, y: (dx0 + (x - fx0) / k, dy0 + (fy1 - y) / k)  # noqa: E731
        sils = [(lib.filled(p["sil"], ident), p.get("paint")) for p in sgn["parts"] if p["sil"] is not None]
        regions = paint.Regions(glyphs, gname)
        base = BASE.get(g, data["defaults"][g])
        out = []
        for i, (x, y) in sorted(regions.centres().items()):
            px, py = to_d(x, y)
            cat = "ground"
            for path, c in reversed(sils):
                if path.contains((px, py)):
                    cat = c or base
                    break
            if g in paint.SEEDED_GROUPS or cat != data["defaults"][g]:
                out.append({"seed": [x, y], "paint": cat})
        entry = {"regions": out}
        if g in ("03",):
            entry = {"default": "skin-female", "regions": out}
        data["signs"][sid] = entry
        print(sid, len(out), "regions", "unpainted", regions.unpainted(), file=sys.stderr)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()

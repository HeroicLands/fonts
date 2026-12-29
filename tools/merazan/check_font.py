# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Check Merazan's left-to-right pointed and catch-before forms."""

import json
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from render import Renderer  # noqa: E402
import shared_invisibles  # noqa: E402


def check(path):
    renderer = Renderer(path)
    enc = json.loads((ROOT / "tools/merazan/encoding.json").read_text())
    chars = {row["glyph"]: chr(int(row["codepoint"][2:], 16)) for row in enc["glyphs"]}
    signs = [row["glyph"] for row in enc["glyphs"] if row["kind"] in ("letter", "doubled")]
    points = [row["glyph"] for row in enc["glyphs"] if row["kind"] == "mark"]
    errors = []
    for sign in signs:
        for point in points:
            text = chars[sign] + chars[point]
            shaped = renderer.shape(text, direction="ltr")
            names = [renderer.order[g[0]] for g in shaped.glyphs]
            expected = [sign + "." + point]
            if names != expected:
                errors.append(f"{sign} + {point}: shaped {names}, expected {expected}")
    for sign in ("t", "v", "v.dbl"):
        shaped = renderer.shape(chars["catch"] + chars[sign] + chars["point.oi"], direction="ltr")
        names = [renderer.order[g[0]] for g in shaped.glyphs]
        expected = [sign + ".catch.point.oi"]
        if names != expected:
            errors.append(f"catch + {sign} + point.oi: shaped {names}, expected {expected}")
    control = chr(min(shared_invisibles.codepoints()))
    shaped = renderer.shape(chars["n"] + control + chars["point.i"], direction="ltr")
    names = [renderer.order[g[0]] for g in shaped.glyphs]
    if names != ["n.point.i", "shared.invisible.sub"]:
        errors.append(f"shared sound control interrupted pointing: {names}")
    errors.extend(check_metrics(path))
    for size in (24, 32):
        sample = Image.new("RGB", (100, 100), "white")
        renderer.text(sample, 50, 60, chars["point.i"], size, "black", direction="ltr")
        if 255 - sample.convert("L").getextrema()[0] < 128:
            errors.append(f"acute point at {size} px has insufficient contrast")
    return errors


def check_metrics(path):
    built = TTFont(path)
    hhea, os2 = built["hhea"], built["OS/2"]
    line_step = hhea.ascent - hhea.descent + hhea.lineGap
    ink_height = os2.usWinAscent + os2.usWinDescent
    errors = []
    if line_step < ink_height + 40:
        errors.append(f"{path.suffix}: line step {line_step} leaves less than 40 units beyond ink height {ink_height}")
    if (os2.sTypoAscender - os2.sTypoDescender + os2.sTypoLineGap) != line_step:
        errors.append(f"{path.suffix}: typographic and hhea line steps differ")
    return errors


def main():
    path = ROOT / "fonts/Merazan-Regular.ttf"
    errors = check(path) + check_metrics(path.with_suffix(".woff2"))
    for error in errors:
        print(f"{path}: error: {error}")
    if errors:
        raise SystemExit(1)
    print(f"{path}: pointed and catch-before forms shape left to right")


if __name__ == "__main__":
    main()

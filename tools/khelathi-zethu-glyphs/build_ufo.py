# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Generate the Khelathi Zethu Glyphs UFO from committed drawing modules and encoding.

The drawing fits curves on a ten-unit grid per drawing unit, then quantizes at
0.77 to the shared font size with halves rounded upward. The shared notdef box
and spacing are applied to the generated UFO. The encoding and sample data are
inputs and are never rewritten. CI generates the authoritative UFO bytes;
ufo_guard.py compares every generated file and retains a differing UFO artifact.
"""

import argparse
from fractions import Fraction
import statistics
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "signs"))

import outline  # noqa: E402
from build import forms_of, make, registry  # noqa: E402
import lib  # noqa: E402

import ufoLib2  # noqa: E402

ROOT = HERE.parents[1]
DEFAULT_OUT = ROOT / "build" / "khelathi-zethu-glyphs" / "KhelathiZethuGlyphs.ufo"
FONT_SCALE = Fraction(77, 100)
SCALE = 10.0
HAIR = 15.0
IGNORABLES = (
    list(range(0x200B, 0x2010)) + list(range(0x202A, 0x202F)) + list(range(0x2066, 0x206A)) + [0xFEFF]
)
SPACE_ADVANCE = 250
VARIANT_NAMES = {"b": "Second form", "c": "Third form"}


def gname(sid, v):
    return "z" + sid.replace("-", "_") + "." + v


def advance_of(bw):
    return min(1000, round(SCALE * bw) + 80)


def form_contours(sgn):
    """The glyph's contours in font coordinates (y up, outer contours counter-clockwise)."""
    bw, bh = sgn["box"]
    adv = advance_of(bw)
    ox = (adv - SCALE * bw) / 2
    ink = lib.sign_ink(sgn, lambda x, y: (x * SCALE, y * SCALE), HAIR)
    top = SCALE * bh
    tx = lambda x, y: (ox + x, top - y)  # noqa: E731
    cs = []
    for c in outline.contours(ink, tx):
        c = outline.simplify(c)
        if c is None:
            continue
        c = outline.refit(c)
        if abs(outline.area(c)) < 1.0:
            continue
        cs.append(c)
    if not cs:
        raise RuntimeError("no outline")
    biggest = max(cs, key=lambda c: abs(outline.area(c)))
    if outline.area(biggest) < 0:
        cs = [outline.reverse(c) for c in cs]
    out = []
    for c in cs:
        f = outline.finish(c)
        if f is not None:
            out.append(f)
    return adv, out


def draw(glyph, cs):
    pen = glyph.getPen()
    for start, segs in cs:
        pen.moveTo(start)
        for s in segs:
            if s[0] == "L":
                pen.lineTo(s[1])
            else:
                pen.qCurveTo(*s[1], s[2])
        pen.closePath()


def bounds(cs):
    xs, ys = [], []
    for start, segs in cs:
        xs.append(start[0])
        ys.append(start[1])
        for s in segs:
            for p in ([s[1]] if s[0] == "L" else list(s[1]) + [s[2]]):
                xs.append(p[0])
                ys.append(p[1])
    return min(xs), min(ys), max(xs), max(ys)


def notdef(glyph):
    pen = glyph.getPen()
    for pts in ([(80, 0), (520, 0), (520, 760), (80, 760)], [(140, 60), (140, 700), (460, 700), (460, 60)]):
        pen.moveTo(pts[0])
        for p in pts[1:]:
            pen.lineTo(p)
        pen.closePath()
    glyph.width = 600


def features(forms):
    lines = ["languagesystem DFLT dflt;", ""]
    lines += [
        "# HarfBuzz replaces a default-ignorable character the font maps directly with",
        "# the space glyph. A glyph that a lookup substitutes is left alone, so each",
        "# ignorable is substituted once, to a second empty glyph.",
        "feature ccmp {",
        "  sub ignorable by ignorable.sub;",
        "} ccmp;",
        "",
        "# The other forms of a sign are context-free substitutions: salt offers the",
        "# second form, then the third; ss01 is every second form and ss02 every third.",
        "feature salt {",
    ]
    for sid, vs in forms:
        if "b" in vs and "c" in vs:
            lines.append(f"  sub {gname(sid, 'a')} from [{gname(sid, 'b')} {gname(sid, 'c')}];")
        elif "b" in vs:
            lines.append(f"  sub {gname(sid, 'a')} from [{gname(sid, 'b')}];")
    lines += ["} salt;", ""]
    for tag, v in (("ss01", "b"), ("ss02", "c")):
        lines.append(f"feature {tag} {{")
        lines.append(f'  featureNames {{ name "{VARIANT_NAMES[v]}"; }};')
        for sid, vs in forms:
            if v in vs:
                lines.append(f"  sub {gname(sid, 'a')} by {gname(sid, v)};")
        lines += [f"}} {tag};", ""]
    return "\n".join(lines)


def font_units(value):
    """Map the integer fitting grid to font units, rounding halves upward."""
    return math.floor(Fraction(str(value)) * FONT_SCALE + Fraction(1, 2))


def build(ufo):
    """Generate a spaced UFO under build/ without changing the drawing or encoding."""
    ufo = Path(ufo).resolve()
    if not ufo.is_relative_to(ROOT / "build"):
        raise ValueError("the generated UFO must be under build/")
    reg = registry()
    encoding = json.loads((HERE / "encoding.json").read_text())
    rows = encoding["signs"]
    expected = {f"{r['id']}.{v}" for r in rows for v in r["variants"] if r["drawn"]}
    if set(reg) != expected:
        raise ValueError(f"drawing forms differ from encoding: missing {sorted(expected - set(reg))}; extra {sorted(set(reg) - expected)}")

    font = ufoLib2.Font()
    order = [".notdef", "space", "ignorable", "ignorable.sub"]
    font.newGlyph(".notdef")
    notdef(font[".notdef"])
    sp = font.newGlyph("space")
    sp.width = SPACE_ADVANCE
    sp.unicodes = [0x20]
    ig = font.newGlyph("ignorable")
    ig.width = 0
    ig.unicodes = IGNORABLES
    font.newGlyph("ignorable.sub").width = 0

    forms = []
    ymin, ymax = 0, 0
    npoints = 0
    for n, row in enumerate(rows):
        sid = row["id"]
        cp = int(row["codepoint"][2:], 16)
        vs = [k.split(".")[1] for k in forms_of(sid, reg)]
        if vs:
            forms.append((sid, vs))
            for v in vs:
                sgn = make(f"{sid}.{v}", reg)
                adv, cs = form_contours(sgn)
                g = font.newGlyph(gname(sid, v))
                g.width = adv
                if v == "a":
                    g.unicodes = [cp]
                draw(g, cs)
                order.append(g.name)
                x0, y0, x1, y1 = bounds(cs)
                ymin, ymax = min(ymin, y0), max(ymax, y1)
                npoints += outline.point_count(cs)
        if n % 50 == 0:
            print(n, sid, file=sys.stderr)

    # Fit on the drawing grid before quantizing to the shared font size. Scaling
    # before curve fitting changes which joins the outline simplifier keeps.
    for glyph in font:
        glyph.width = font_units(glyph.width)
        for contour in glyph:
            for point in contour:
                point.x, point.y = font_units(point.x), font_units(point.y)
    ink = {g.name: b for g in font if (b := g.getBounds(font))}
    standing = [r["glyph"] for r in rows if r["drawn"] and r["box"]["a"][1] >= 99]
    height = round(statistics.median(ink[n][3] - ink[n][1] for n in standing))
    controls = [g.getControlBounds(font) for g in font if g.getControlBounds(font)]
    asc, desc = 945, -200
    info = font.info
    info.familyName = "Khelathi Zethu Glyphs"
    info.styleName = "Regular"
    info.styleMapFamilyName = "Khelathi Zethu Glyphs"
    info.styleMapStyleName = "regular"
    info.postscriptFontName = "KhelathiZethuGlyphs-Regular"
    info.versionMajor = 0
    info.versionMinor = 100
    info.unitsPerEm = 1000
    info.ascender = asc
    info.descender = desc
    info.capHeight = height
    info.xHeight = height
    info.copyright = 'Copyright (c) 2026 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>'
    info.openTypeHeadCreated = "2026/01/01 00:00:00"
    info.openTypeHeadFlags = [0, 3]
    info.openTypeHeadLowestRecPPEM = 3
    info.openTypeHheaAscender = asc
    info.openTypeHheaDescender = desc
    info.openTypeHheaLineGap = 100
    info.openTypeNameDescription = (
        "Khelathi Zethu Glyphs, the temple hieroglyphs of the Khelathi of thalorna, drawn as hairline silhouettes."
    )
    info.openTypeNameLicense = "SIL Open Font License 1.1"
    info.openTypeNameLicenseURL = "https://openfontlicense.org"
    info.openTypeNameUniqueID = "KhelathiZethuGlyphs-Regular;0.1"
    info.openTypeNameVersion = "Version 0.1"
    info.openTypeOS2Selection = [7]
    info.openTypeOS2Type = []
    info.openTypeOS2TypoAscender = asc
    info.openTypeOS2TypoDescender = desc
    info.openTypeOS2TypoLineGap = 100
    info.openTypeOS2VendorID = "HRLD"
    info.openTypeOS2WinAscent = max(945, math.ceil(max(b[3] for b in controls)))
    info.openTypeOS2WinDescent = max(250, math.ceil(-min(b[1] for b in controls)))
    info.openTypeOS2UnicodeRanges = []
    info.openTypeOS2CodePageRanges = []
    info.postscriptUnderlinePosition = font_units(-100)
    info.postscriptUnderlineThickness = font_units(50)
    font.lib["public.glyphOrder"] = order
    font.features.text = features(forms)

    ufo.parent.mkdir(parents=True, exist_ok=True)
    font.save(ufo, overwrite=True)
    sys.path.insert(0, str(ROOT / "tools"))
    import apply_notdef_box
    import respace

    apply_notdef_box.apply(ufo)
    respace.apply(ufo, **respace.SPACING["KhelathiZethuGlyphs"])
    print(f"{len(forms)} signs, {len(order) - 4} glyphs, {npoints} points")
    return ufo


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT,
                    help="output UFO under build/ (default: build/khelathi-zethu-glyphs/KhelathiZethuGlyphs.ufo)")
    args = ap.parse_args()
    try:
        build(args.out)
    except (ValueError, RuntimeError) as exc:
        raise SystemExit(f"tools/khelathi-zethu-glyphs/build_ufo.py: error: {exc}") from exc


if __name__ == "__main__":
    main()

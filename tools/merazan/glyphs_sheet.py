# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Render the Merazan glyph inventory and pointing study.

The inherited signs are the Qalezu font's own glyphs. The distinct v adds the
same reed dab used for voiced Qalezu signs. Pointing shapes use the approved
reed stroke. The sound assignments follow the pointing system.
"""

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(HERE))
from render import Renderer, Shaped, text_font  # noqa: E402
from strokes_sheet import reed  # noqa: E402

PAPER = (248, 244, 236)
INK = (28, 24, 20)
GREY = (97, 91, 83)
RULE = (210, 201, 187)

MARKS = {
    "circumflex": [(0.0, 0.18), (0.25, 0.0), (0.5, 0.18)],
    "macron": [(0.0, 0.12), (0.5, 0.12)],
    "acute": [(0.12, 0.18), (0.4, 0.0)],
}
# A language's encoding determines its sounds.
POINTING = {
    "a": ("above", ("circumflex",)),
    "e": ("above", ("macron",)),
    "i": ("above", ("acute",)),
    "o": ("below", ("acute",)),
    "u": ("below", ("circumflex",)),
    "ai": ("below", ("circumflex", "circumflex")),
    "au": ("above", ("circumflex", "macron")),
    "oi": ("above", ("macron", "acute")),
}
WORDS = [
    ("telmum", "notary", [("t", "e"), ("l", None), ("m", "u"), ("m", None)]),
    ("mardum", "merchant", [("m", "a"), ("r", None), ("d", "u"), ("m", None)]),
    ("vezakum", "guild-warden", [("v", "e"), ("z", "a"), ("k", "u"), ("m", None)]),
    ("qatush", "bargain", [("q", "a"), ("t", "u"), ("sh", None)]),
]


def qalezu_codes():
    rows = json.loads((ROOT / "tools/qalezu-hand/encoding.json").read_text(encoding="utf-8"))["glyphs"]
    return {row["glyph"]: chr(int(row["codepoint"][2:], 16)) for row in rows}


def ink_bounds(img):
    return ImageChops.difference(img, Image.new("RGB", img.size, PAPER)).getbbox()


def sign(renderer, codes, name, em, pointing=None):
    """Render one inherited outline and optional mark to a tile."""
    size = max(1, int(em))
    tile = Image.new("RGB", (size * 2, size * 3), PAPER)
    if name == "carrier":
        reed(ImageDraw.Draw(tile), [(0.46 * size, 1.30 * size), (0.46 * size, 1.55 * size)], nib=0.06 * size)
        shaped = Shaped([], renderer.upem * 0.3)
    base = "f" if name == "v" else name
    if name == "carrier":
        pass
    elif base.endswith(".catch"):
        original = base.removesuffix(".catch")
        advance = renderer.shape(codes[original], direction="ltr").advance
        shaped = Shaped([(renderer.order.index(base), 0, 0, advance)], advance)
    else:
        shaped = renderer.shape(codes[base], direction="ltr")
    x = 0.3 * size
    baseline = 1.55 * size
    renderer.draw(tile, x, baseline, shaped, size, INK)
    bounds = ink_bounds(tile)
    if not bounds:
        raise ValueError(f"sign {base} has no ink")
    left, top, right, bottom = bounds
    if name == "v":
        # Qalezu's existing voicing component at the width of the inherited f.
        gid = renderer.order.index("dab")
        dab = Shaped([(gid, 0, 0, 0)], 0)
        renderer.draw(tile, (left + right) / 2, top - 0.10 * size, dab, size, INK)
        left, top, right, bottom = ink_bounds(tile)
    if pointing:
        position, names = POINTING[pointing]
        draw = ImageDraw.Draw(tile)
        mark_size = (0.72 if pointing == "u" else 0.48) * size
        x_mark = (left + right) / 2 - 0.25 * mark_size
        for index, mark_name in enumerate(names):
            # Multiple marks are separated for inspection, never superimposed.
            distance = (0.13 + index * 0.14) * size
            y_mark = top - distance if position == "above" else bottom + distance - 0.1 * size
            points = [(x_mark + px * mark_size, y_mark + py * mark_size)
                      for px, py in MARKS[mark_name]]
            reed(draw, points, nib=0.1 * mark_size)
    advance = shaped.advance * size / renderer.upem
    if name == "carrier":
        # Clear the widest pointing at the next sign’s inherited left edge.
        advance = max(advance, ink_bounds(tile)[2] - 0.3 * size + 0.056 * size)
    return tile, advance


def paste_sign(page, renderer, codes, name, x, y, em, pointing=None):
    tile, advance = sign(renderer, codes, name, em, pointing)
    diff = ImageChops.difference(tile, Image.new("RGB", tile.size, PAPER)).convert("L")
    mask = diff.point(lambda value: min(255, round(value * 255 / 220)))
    top = int(y - 0.37 * em)
    page.paste(INK, (int(x), top, int(x) + tile.width, top + tile.height), mask)
    return max(advance, 0.3 * em)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=ROOT / "specimens/merazan/glyphs.png",
                        help="output PNG (default: specimens/merazan/glyphs.png)")
    out = parser.parse_args().out
    out.parent.mkdir(parents=True, exist_ok=True)
    codes = qalezu_codes()
    renderer = Renderer(ROOT / "fonts/QalezuHand-Regular.ttf")
    page = Image.new("RGB", (1900, 3450), PAPER)
    d = ImageDraw.Draw(page)
    title, label, small = text_font(34), text_font(22), text_font(19)
    d.text((50, 24), "Merazan glyphs: inherited signs and reed pointing", fill=INK, font=title)
    d.text((50, 70), "Left to right, with vowel points.", fill=GREY, font=label)
    signs = ["l", "r", "t", "d", "z", "s", "g", "k", "n", "th", "m", "q", "kh", "gh", "h", "sh", "p", "b", "f", "v", "w", "y", "catch", "tj"]
    d.text((50, 120), "Consonant signs: existing Qalezu outlines, with v beside f", fill=GREY, font=label)
    for i, name in enumerate(signs):
        x = 50 + (i % 8) * 225
        y = 165 + (i // 8) * 185
        d.line((x, y + 130, x + 190, y + 130), fill=RULE, width=1)
        paste_sign(page, renderer, codes, name, x, y, 105)
        d.text((x + 15, y + 145), name, fill=GREY, font=small)
    d.text((50, 760), "Pointing: three shapes in two positions; paired marks distinguish three diphthongs", fill=GREY, font=label)
    for i, (sound, (place, mark_names)) in enumerate(POINTING.items()):
        x = 50 + (i % 4) * 450
        y = 800 + (i // 4) * 210
        paste_sign(page, renderer, codes, "t", x, y, 120, sound)
        d.text((x + 5, y + 180), f"{sound}: {' + '.join(mark_names)}, {place}", fill=GREY, font=small)
    d.text((50, 1250), "Existing words: pointing follows the assignments", fill=GREY, font=label)
    for i, (word, gloss, signs_for_word) in enumerate(WORDS):
        x = 60
        y = 1290 + i * 180
        d.text((50, y + 160), f"{word} — {gloss}", fill=GREY, font=label)
        for name, vowel in signs_for_word:
            advance = paste_sign(page, renderer, codes, name, x, y, 100, vowel)
            x += advance
    d.text((50, 2035), "Reading sizes: the same word beside Latin; pointing is included", fill=GREY, font=label)
    for i, em in enumerate((48, 32, 24)):
        y = 2100 + i * 120
        d.text((50, y + 25), f"{em} px   notary", fill=INK, font=text_font(em))
        x = 950
        for name, vowel in WORDS[0][2]:
            advance = paste_sign(page, renderer, codes, name, x, y, em, vowel)
            x += advance
        paste_sign(page, renderer, codes, "t", 1300, y, em, "i")
        d.text((1370, y + 25), "acute i", fill=GREY, font=small)
    d.text((50, 2500), "Extended forms: pointing beside doubling bars and catch marks", fill=GREY, font=label)
    for i, (name, vowel) in enumerate((("t", None), ("t.dbl", "u"), ("t.catch", "e"),
                                       ("n", None), ("n.dbl", "u"), ("n.catch", "e"), ("d.catch", "oi"))):
        x = 80 + i * 240
        paste_sign(page, renderer, codes, name, x, 2535, 95, vowel)
        d.text((x + 10, 2680), name + (f" + {vowel}" if vowel else ""), fill=GREY, font=small)
    d.text((50, 2780), "Initial vowels: silent carrier, shown with existing words", fill=GREY, font=label)
    initial_words = [
        ("ilammu (Taruzeli)", [("carrier", "i"), ("l", "a"), ("m.dbl", "u")]),
        ("olimu (Valtari)", [("carrier", "o"), ("l", "i"), ("m", "u")]),
    ]
    for i, (label_text, sequence) in enumerate(initial_words):
        x, y = 80 + i * 700, 2815
        for name, vowel in sequence:
            x += paste_sign(page, renderer, codes, name, x, y, 100, vowel)
        d.text((80 + i * 700, 2980), label_text, fill=GREY, font=small)
    d.text((50, 3030), "Natural spacing: u, doubling, and both together", fill=GREY, font=label)
    for row, em in enumerate((48, 32, 24)):
        y = 3070 + row * 100
        d.text((50, y + 15), f"{em} px", fill=GREY, font=label)
        for col, (name, vowel, description) in enumerate((("t", "u", "tu"), ("t.dbl", None, "tt"), ("t.dbl", "u", "ttu"))):
            x = 250 + col * 350
            paste_sign(page, renderer, codes, name, x, y, em, vowel)
            d.text((x + 100, y + 15), description, fill=GREY, font=small)
    page.save(out)


if __name__ == "__main__":
    main()

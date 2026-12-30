# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Draw a reed stroke and pointing study for the Merazan hand.

Run with the repository's Python environment:
    python tools/merazan/strokes_sheet.py

The skeletons and pointing are visual tests, not assigned script characters.
"""

import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from render import Renderer, text_font  # noqa: E402

PAPER = (248, 244, 236)
INK = (28, 24, 20)
GREY = (97, 91, 83)
RULE = (210, 201, 187)
SCALE = 3


def reed(draw, points, nib=18):
    """Sweep a 30-degree flat reed over a series of straight segments."""
    angle = math.radians(30)
    vx = nib * math.cos(angle) / 2
    vy = -nib * math.sin(angle) / 2
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        outline = [(x1 + vx, y1 + vy), (x2 + vx, y2 + vy),
                   (x2 - vx, y2 - vy), (x1 - vx, y1 - vy)]
        draw.polygon(outline, fill=INK)
        draw.line(outline + [outline[0]], fill=INK, width=max(1, round(nib * 14 / 99)), joint="curve")


def draw_scaled(draw, points, x, y, size):
    reed(draw, [(x + px * size, y + py * size) for px, py in points], 0.1 * size)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=ROOT / "specimens/merazan/strokes.png",
                        help="output PNG (default: specimens/merazan/strokes.png)")
    out = parser.parse_args().out
    out.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1800 * SCALE, 1420 * SCALE), PAPER)
    d = ImageDraw.Draw(img)
    label = text_font(21 * SCALE)
    title = text_font(31 * SCALE)
    d.text((55 * SCALE, 20 * SCALE), "Merazan: reed strokes and pointing study", font=title, fill=INK)
    d.text((55 * SCALE, 65 * SCALE), "Straight-stroke studies, not letters or sound assignments. Reading order: left to right.", font=label, fill=GREY)
    strokes = [
        ("upright", [(0.2, 0.05), (0.2, 0.95)]),
        ("across", [(0.05, 0.5), (0.9, 0.5)]),
        ("fall", [(0.08, 0.08), (0.85, 0.9)]),
        ("rise", [(0.08, 0.9), (0.85, 0.08)]),
        ("angle", [(0.05, 0.78), (0.5, 0.18), (0.92, 0.78)]),
        ("turn", [(0.05, 0.2), (0.05, 0.65), (0.28, 0.85), (0.8, 0.85)]),
    ]
    for i, (name, points) in enumerate(strokes):
        x = (55 + i * 285) * SCALE
        y = 160 * SCALE
        d.line((x, y + 150 * SCALE, x + 220 * SCALE, y + 150 * SCALE), fill=RULE, width=SCALE)
        draw_scaled(d, points, x + 30 * SCALE, y, 145 * SCALE)
        d.text((x, y + 175 * SCALE), name, font=label, fill=GREY)
    d.text((55 * SCALE, 390 * SCALE), "Pointing forms: placement and spacing tests; no vowel values assigned", font=label, fill=GREY)
    marks = [
        ("circumflex", [(0.0, 0.18), (0.25, 0.0), (0.5, 0.18)]),
        ("macron", [(0.0, 0.12), (0.5, 0.12)]),
        ("acute", [(0.12, 0.18), (0.4, 0.0)]),
    ]
    for i, (name, mark) in enumerate(marks):
        x = (80 + i * 560) * SCALE
        y = 490 * SCALE
        d.line((x, y + 155 * SCALE, x + 430 * SCALE, y + 155 * SCALE), fill=RULE, width=SCALE)
        draw_scaled(d, [(0.1, 0.8), (0.25, 0.12), (0.65, 0.65), (0.8, 0.28)], x, y, 170 * SCALE)
        draw_scaled(d, mark, x + 50 * SCALE, y - 48 * SCALE, 130 * SCALE)
        draw_scaled(d, mark, x + 50 * SCALE, y + 168 * SCALE, 130 * SCALE)
        d.text((x, y + 210 * SCALE), name + " above and below a test skeleton", font=label, fill=GREY)
    d.text((55 * SCALE, 725 * SCALE), "Existing Qalezu shapes, shown in a left-to-right test sequence", font=label, fill=GREY)
    glyphs = Image.new("RGB", (740, 150), PAPER)
    renderer = Renderer(ROOT / "fonts/QalezuHand-Regular.ttf")
    renderer.text(glyphs, 10, 120, "\U0001ea00\U0001ea02\U0001ea05\U0001ea08", 150, INK, direction="ltr")
    img.paste(glyphs.resize((740 * SCALE, 150 * SCALE)), (70 * SCALE, 765 * SCALE))
    d.text((55 * SCALE, 955 * SCALE), "Reading size: circumflex, macron, acute above and below; test skeletons beside Latin", font=label, fill=GREY)
    for row, size in enumerate((48, 32, 24)):
        y = (1030 + row * 90) * SCALE
        d.text((60 * SCALE, y), f"{size} px  The ledger and the road", font=text_font(size * SCALE), fill=INK)
        em = size * SCALE
        body = 0.495 * em
        skeleton = [(0.1, 0.95), (0.28, 0.05), (0.65, 0.82), (0.82, 0.22)]
        for i, (_, mark) in enumerate(marks * 2):
            x = 1100 * SCALE + i * 1.35 * em
            top = y + 0.38 * em
            draw_scaled(d, skeleton, x, top, body)
            mark_y = top - 0.2 * em if i < len(marks) else top + body + 0.04 * em
            draw_scaled(d, mark, x + 0.05 * em, mark_y, 0.48 * em)
    img.resize((1800, 1420), Image.Resampling.LANCZOS).save(out)


if __name__ == "__main__":
    main()

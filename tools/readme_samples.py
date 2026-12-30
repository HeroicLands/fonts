# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Write the README's sample card of each font: its own text, large, on a dark ground.

    .venv/bin/python tools/readme_samples.py --out docs/images

Each script family of fonts.json, and Andika, gets one card, written to
``<out>/<class>.png``; Andika's is ``hl-andika.png``. A card is about 1,200 pixels wide,
so it reads at the README's column width. It sets a line or two of the family's own
text in the family's color, with the roman spelling small and grey under each line,
and the family name in Andika small capitals in the top left corner. Chalish Pilam
Common and Chalish Pilam Ceremonial record meaning rather than spelling, so their
cards give the English under each line instead; Andika's card gives the English of
its roman lines.

The cards share the header's machinery in ``tools/readme_header.py``: its texts, its
colors and their contrast check, its dark ground and panel, and its drawing. Each
line is text the family already has, from ``specimens/texts.json`` or, for Khelathi
Zethu Glyphs, from the readings of ``tools/khelathi-zethu-glyphs/samples.json``.
Every line is shaped by HarfBuzz from the built font, in the font's direction, and
drawn with the font's own outlines. Right-to-left lines are set right to left and
centred like the others. Teng Chou is set in columns, top to bottom, read from the
right, each with its roman spelling under it.

Every line of a card is set at one size. The size gives the card's ink a set height,
and it shrinks where a line would not fit the card. Every card is the same height.
The tool fails where a color repeats or has a contrast below 4.5:1 against the
ground, and, naming the file, where a font or a text is missing. The output depends
only on the fonts and the texts, so the same tree gives the same bytes.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from readme_header import (  # noqa: E402
    ANDIKA,
    ANDIKA_BOLD,
    EDGE,
    GROUND,
    PANEL,
    RADIUS,
    ROOT,
    SAMPLES,
    Sample,
    caption_label,
    check_colors,
    check_contrast,
    face_of,
    families,
    font,
    ink_box,
    read_json,
    rgb,
    sample_english,
    sample_roman,
    sample_text,
    shape_column,
    shape_sample,
)
from render import Renderer, Shaped  # noqa: E402

WIDTH = 1200
FRAME = 12  # the ground around the panel
PAD_X, PAD_Y = 56, 44  # inside the panel
NAME_SIZE = 30
BODY_TOP = FRAME + PAD_Y + NAME_SIZE + 40  # below the name
BODY_PAD = 52  # below the last line
INK_H = 104  # the ink height of a card's lines, in pixels, where they fit
GLOSS_SIZE = 28
GLOSS_GAP = 22  # between a line's ink and its gloss's capital height
LINE_GAP = 34  # between one line's gloss and the next line's ink
COLUMN_GAP = 120  # between Teng Chou's columns
GREY = "#8b949e"


@dataclass(frozen=True)
class Card:
    """One card: the family's header sample, which gives its name and color, and its lines."""

    sample: Sample
    lines: tuple[Sample, ...]
    vertical: bool = False


def card(klass: str, *lines: dict, vertical: bool = False) -> Card:
    """A card whose lines are the family's header sample with other picks of its text."""
    sample = next(s for s in SAMPLES if s.klass == klass)
    return Card(sample, tuple(replace(sample, words=0, **line) for line in lines), vertical)


# The cards in the header's order.
CARDS = (
    card("hl-helonika-book", {"picks": (0,)}, {"picks": (3,)}),
    card("hl-semaron-kuriale", {"picks": (0,)}, {"picks": (2,)}),
    card("hl-vedyakshara-classical", {"picks": (0,)}, {"picks": (1,)}),
    card("hl-veldikko", {"picks": (0,), "scale": 1.8}, {"picks": (4,), "scale": 1.8}),
    card("hl-pirzath-carved", {"picks": (4,)}, {"picks": (3,)}),
    card("hl-pirzath-hand", {"picks": (0,)}, {"picks": (2,)}),
    card("hl-thuravark-carved", {"picks": (0,)}, {"picks": (3,)}),
    card("hl-merazan", {"picks": (0,)}),
    card("hl-qalezu-hand", {"picks": (1,)}, {"picks": (3,)}),
    card("hl-khelathi-zethu-glyphs", {"reading": "Gar-Au ez Au'Khelathu"}, {"reading": "Weth'ur ez Zulaten"}),
    card("hl-teng-chou", {"picks": (0,)}, {"picks": (1,)}, {"picks": (3,)}, vertical=True),
    card("hl-chalish-pilam-common", {"picks": (4, 5)}, {"picks": (6, 7)}),
    card("hl-chalish-pilam-ceremonial", {"picks": (0, 1)}, {"picks": (5, 6)}),
    card("andika", {"source": "hl-helonika-book", "picks": (0,)}, {"source": "hl-thuravark-carved", "picks": (4,)}),
)


def gloss_of(line: Sample, texts: dict) -> str:
    """The grey line under a sample line: its roman spelling, or its English where it has none."""
    return sample_roman(line, texts) or sample_english(line, texts)


def panel(color: tuple[int, int, int], name: str, caption: Renderer, height: int) -> Image.Image:
    """The dark card with the family name in small capitals in its top left corner."""
    img = Image.new("RGB", (WIDTH, height), GROUND)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((FRAME, FRAME, WIDTH - FRAME - 1, height - FRAME - 1), RADIUS, fill=PANEL,
                        outline=EDGE, width=2)
    label = caption_label(caption, name)
    cap_h = caption.tt["OS/2"].sCapHeight * NAME_SIZE / caption.upem
    caption.draw(img, FRAME + PAD_X, FRAME + PAD_Y + cap_h, label, NAME_SIZE, color)
    return img


def gloss_shape(gloss: Renderer, text: str) -> Shaped:
    return gloss.shape(text, {"kern": True}, "ltr", "Latn")


def draw_gloss(img: Image.Image, gloss: Renderer, text: str, cx: float, top: float) -> None:
    """Draw a grey gloss centred on `cx`, its capitals starting at `top`."""
    if not text:
        return
    shaped = gloss_shape(gloss, text)
    k = GLOSS_SIZE / gloss.upem
    cap_h = gloss.tt["OS/2"].sCapHeight * k
    gloss.draw(img, cx - shaped.advance * k / 2, top + cap_h, shaped, GLOSS_SIZE, rgb(GREY))


def gloss_height(gloss: Renderer) -> float:
    """The room a gloss takes under its line: the gap, its capitals and its descenders."""
    k = GLOSS_SIZE / gloss.upem
    return GLOSS_GAP + (gloss.tt["OS/2"].sCapHeight - gloss.tt["hhea"].descent) * k


def rows_layout(c: Card, face: Renderer, shaped: list[Shaped], glosses: list[str],
                gloss: Renderer) -> tuple[float, Callable[[Image.Image, float], None]]:
    """The lines one under another, each centred, with its gloss under it: their height and drawing."""
    boxes = [ink_box(face, s) for s in shaped]
    top = max(b[3] for b in boxes)
    bottom = min(b[1] for b in boxes)
    g_h = gloss_height(gloss) if any(glosses) else 0
    n = len(shaped)
    room_w = WIDTH - 2 * (FRAME + PAD_X)
    size = min(INK_H * c.lines[0].scale * face.upem / (top - bottom),
               min(room_w * face.upem / (b[2] - b[0]) for b in boxes))
    k = size / face.upem
    line_h = (top - bottom) * k
    color = rgb(c.sample.color)

    def draw(img: Image.Image, y: float) -> None:
        for s, b, text in zip(shaped, boxes, glosses):
            face.draw(img, WIDTH / 2 - (b[0] + b[2]) / 2 * k, y + top * k, s, size, color)
            draw_gloss(img, gloss, text, WIDTH / 2, y + line_h + GLOSS_GAP)
            y += line_h + g_h + LINE_GAP

    return n * (line_h + g_h) + (n - 1) * LINE_GAP, draw


def columns_layout(c: Card, face: Renderer, shaped: list[Shaped], glosses: list[str],
                   gloss: Renderer) -> tuple[float, Callable[[Image.Image, float], None]]:
    """The lines as columns, top to bottom, read from the right, each with its gloss under it."""
    boxes = [ink_box(face, s) for s in shaped]
    top = max(b[3] for b in boxes)
    bottom = min(b[1] for b in boxes)
    # Each character is as tall as a line of the other cards.
    glyph_h = max(b[3] - b[1] for s in shaped for b in (ink_box(face, Shaped([g], 0)) for g in s.glyphs))
    size = INK_H * c.lines[0].scale * face.upem / glyph_h
    k = size / face.upem
    g_k = GLOSS_SIZE / gloss.upem
    widths = [max((b[2] - b[0]) * k, gloss_shape(gloss, t).advance * g_k) for b, t in zip(boxes, glosses)]
    span = sum(widths) + COLUMN_GAP * (len(widths) - 1)
    if span > WIDTH - 2 * (FRAME + PAD_X):
        raise ValueError(f"{c.sample.name}: the columns are wider than the card")
    color = rgb(c.sample.color)

    def draw(img: Image.Image, y: float) -> None:
        right = (WIDTH + span) / 2
        for s, b, w, text in zip(shaped, boxes, widths, glosses):
            axis = right - w / 2
            face.draw(img, axis - (b[0] + b[2]) / 2 * k, y + top * k, s, size, color)
            draw_gloss(img, gloss, text, axis, y + (top - bottom) * k + GLOSS_GAP)
            right -= w + COLUMN_GAP

    return (top - bottom) * k + gloss_height(gloss), draw


def card_image(root: Path, c: Card, manifest: dict[str, dict], texts: dict, caption: Renderer,
               gloss: Renderer) -> Image.Image:
    """A card as tall as its lines need."""
    family, face = face_of(root, manifest, c.sample.klass)
    lines = [sample_text(root, line, family, texts) for line in c.lines]
    glosses = [gloss_of(line, texts) for line in c.lines]
    if c.vertical:
        block, draw = columns_layout(c, face, [shape_column(face, t) for t in lines], glosses, gloss)
    else:
        block, draw = rows_layout(c, face, [shape_sample(face, family, t) for t in lines], glosses, gloss)
    img = panel(rgb(c.sample.color), c.sample.name, caption, round(BODY_TOP + block + BODY_PAD + FRAME))
    draw(img, BODY_TOP)
    return img


def card_name(klass: str) -> str:
    """A card's file name without its extension: the family's class, and hl-andika for Andika."""
    return klass if klass.startswith("hl-") else f"hl-{klass}"


def cards(root: Path, out: Path) -> list[Path]:
    """Write every card into `out`; the paths written, in order."""
    check_colors()
    check_contrast("the gloss", GREY)
    if [c.sample for c in CARDS] != list(SAMPLES):
        raise ValueError("the cards do not follow the header's samples")
    manifest = families(root)
    texts = read_json(root / "specimens" / "texts.json")
    caption, gloss = font(root, ANDIKA_BOLD), font(root, ANDIKA)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for c in CARDS:
        target = out / f"{card_name(c.sample.klass)}.png"
        card_image(root, c, manifest, texts, caption, gloss).save(target, optimize=True)
        written.append(target)
    return written


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Write the README's sample card of each font: its own text, large, in its own color, on a dark ground.",
    )
    ap.add_argument("--root", type=Path, default=ROOT, help="the built tree (default: the repository)")
    ap.add_argument("--out", type=Path, default=Path("docs/images"),
                    help="the directory to write, relative to --root unless absolute (default: docs/images)")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    out = args.out if args.out.is_absolute() else root / args.out
    for path in cards(root, out):
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())

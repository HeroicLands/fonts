# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Write the README's header image: every face in its own color on a dark ground.

    .venv/bin/python tools/readme_header.py --out docs/images/header.png

The image is one wide PNG. It sets a few words of each script family, and of Andika,
in a grid of cells, each face in its own color, with the family name in Andika small
capitals under its words. The rows hold four, three, four and three cells, centred.

Each sample is text the family already has:

- a line of ``specimens/texts.json``, or its first words, written from its glyph codes
  with ``tools/codes.py``, as the PDF's specimens write it;
- for Chalish Pilam, a few of the phrases of ``specimens/texts.json``, set one after
  another;
- for Khelathi Zethu Glyphs, one reading of ``tools/khelathi-zethu-glyphs/samples.json``,
  its sign ids turned into code points by the setting's ``encoding.json``;
- for Andika, the roman spelling of a line of ``specimens/texts.json``.

Every sample is shaped by HarfBuzz from the built font and drawn with the font's own
outlines by ``tools/render.py``, as the README cards are. Each is
scaled so that its ink is the same height as the others, and smaller where it would
not fit its cell. Veldikko's tall strokes stand far above its letters, so its ink is
set taller. Every color has a contrast of at least 4.5:1 against the ground, and
the tool fails where one does not.

The output depends only on the fonts and the texts, so the same tree gives the same
bytes. The tool fails, naming the file, where a font or a text is missing.

``tools/readme_samples.py`` draws the README's sample cards with this file's texts,
colors, contrast check and drawing, which it imports.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import uharfbuzz as hb
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import codes  # noqa: E402
from render import Renderer, Shaped  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ANDIKA = Path("fonts/andika/Andika-Regular.ttf")
ANDIKA_BOLD = Path("fonts/andika/Andika-Bold.ttf")

WIDTH = 2560
MARGIN_X, MARGIN_Y = 104, 96
GAP_X, GAP_Y = 32, 32
ROWS = (4, 3, 4, 3)
CELL_H = 264
CELL_PAD = 36
INK_H = 92  # the ink height of every sample, in pixels, where it fits its cell
CAPTION_SIZE = 38
CAPTION_GAP = 22  # between the sample area and the caption's capital height
SAMPLE_H = CELL_H - 2 * CELL_PAD - CAPTION_GAP - CAPTION_SIZE
RADIUS = 20

GROUND = (13, 17, 23)  # #0d1117
PANEL = (22, 27, 34)  # #161b22
EDGE = (33, 38, 45)  # #21262d
MIN_CONTRAST = 4.5


def fail(message: str) -> None:
    """Stop with an error that names the running tool."""
    raise SystemExit(f"{Path(sys.argv[0]).name}: error: {message}")


@dataclass(frozen=True)
class Sample:
    """One cell: the face, the text's source and how much of it to set."""

    klass: str  # the family's class in fonts.json, or "andika"
    name: str
    color: str
    kind: str  # "line", "phrases", "reading" or "roman"
    source: str = ""  # the texts.json family a line or roman spelling comes from
    picks: tuple[int, ...] = ()  # the line (one index) or the phrases (several)
    words: int = 0  # how many words of the line to keep; 0 keeps the whole line
    reading: str = ""
    scale: float = 1.0  # the ink height against INK_H, for a script whose tall strokes stand far above its body


# The cells in reading order, row by row. Neighbours differ in hue.
SAMPLES = (
    Sample("hl-helonika-book", "Helonika Book", "#79c0ff", "line", picks=(2,)),
    Sample("hl-semaron-kuriale", "Semaron Kuriale", "#ffa657", "line", picks=(1,), words=3),
    Sample("hl-vedyakshara-classical", "Vedyakshara Classical", "#7ee787", "line", picks=(3,)),
    Sample("hl-veldikko", "Veldikko", "#d2a8ff", "line", picks=(0,), words=2, scale=1.4),
    Sample("hl-pirzath-carved", "Pirzath Carved", "#f2cc60", "line", picks=(4,), words=2),
    Sample("hl-pirzath-hand", "Pirzath Hand", "#ff7b72", "line", picks=(1,), words=2),
    Sample("hl-thuravark-carved", "Thuravark Carved", "#56d4dd", "line", picks=(3,), words=2),
    Sample("hl-merazan", "Merazan", "#f778ba", "line", picks=(0,)),
    Sample("hl-qalezu-hand", "Qalezu Hand", "#a5d6ff", "line", picks=(4,)),
    Sample("hl-khelathi-zethu-glyphs", "Khelathi Zethu Glyphs", "#e3b341", "reading", reading="Gar-Au ezu Gar"),
    Sample("hl-teng-chou", "Teng Chou", "#56d364", "line", picks=(4,)),
    Sample("hl-chalish-pilam-common", "Chalish Pilam Common", "#ffb77c", "phrases", picks=(1,)),
    Sample("hl-chalish-pilam-ceremonial", "Chalish Pilam Ceremonial", "#bc8cff", "phrases", picks=(1, 5, 6)),
    Sample("andika", "Andika", "#c9d1d9", "roman", source="hl-thuravark-carved", picks=(1,)),
)


# -- color ------------------------------------------------------------------------


def rgb(color: str) -> tuple[int, int, int]:
    return tuple(int(color[i : i + 2], 16) for i in (1, 3, 5))


def luminance(color: tuple[int, int, int]) -> float:
    """The relative luminance of an sRGB color, as WCAG 2 defines it."""
    def channel(v: int) -> float:
        c = v / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(v) for v in color)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def check_contrast(name: str, color: str) -> None:
    """Fail where `color` has less than MIN_CONTRAST against the ground or a panel."""
    for ground in (GROUND, PANEL):
        ratio = contrast(rgb(color), ground)
        if ratio < MIN_CONTRAST:
            fail(f"{name}: {color} has a contrast of {ratio:.2f}:1, below {MIN_CONTRAST}:1")


def check_colors(samples: tuple[Sample, ...] = SAMPLES) -> None:
    """Fail where two samples share a color or a color is too faint against the ground."""
    seen = set()
    for s in samples:
        if s.color in seen:
            fail(f"{s.name}: the color {s.color} is used twice")
        seen.add(s.color)
        check_contrast(s.name, s.color)


# -- inputs -----------------------------------------------------------------------


def read_json(path: Path) -> dict:
    if not path.is_file():
        fail(f"{path} is missing")
    return json.loads(path.read_text(encoding="utf-8"))


def font(root: Path, rel: Path | str) -> Renderer:
    path = root / rel
    if not path.is_file():
        fail(f"{path} is missing; build the fonts first")
    return Renderer(path)


def families(root: Path) -> dict[str, dict]:
    """The families of fonts.json by class."""
    return {f["class"]: f for f in read_json(root / "fonts.json")["families"]}


def face_of(root: Path, manifest: dict[str, dict], klass: str) -> tuple[dict | None, Renderer]:
    """A sample's family in fonts.json, None for Andika, and its font."""
    if klass == "andika":
        return None, font(root, ANDIKA)
    if klass not in manifest:
        fail(f"fonts.json has no family {klass}")
    family = manifest[klass]
    return family, font(root, family["files"]["ttf"])


def first_words(sequence: str, count: int) -> str:
    """The first `count` words of a code sequence, where U+0020 separates words."""
    if not count:
        return sequence
    words = sequence.split(" U+0020 ")
    return " U+0020 ".join(words[:count])


def text_lines(texts: dict, klass: str) -> list[dict]:
    data = texts["families"].get(klass)
    if not data or not data.get("lines"):
        fail(f"specimens/texts.json: {klass} has no lines")
    return data["lines"]


def sample_text(root: Path, s: Sample, family: dict | None, texts: dict) -> str:
    """The characters of a cell, in logical order."""
    if s.kind == "roman":
        return text_lines(texts, s.source)[s.picks[0]]["roman"]
    script = codes.SCRIPTS[Path(family["files"]["ttf"]).stem]
    if s.kind == "line":
        line = text_lines(texts, s.klass)[s.picks[0]]
        return codes.text(script, first_words(line["codes"], s.words))
    if s.kind == "phrases":
        lines = text_lines(texts, s.klass)
        return codes.text(script, " ".join(lines[i]["codes"] for i in s.picks))
    if s.kind == "reading":
        setting = root / "tools" / "khelathi-zethu-glyphs"
        points = {sign["id"]: sign["codepoint"] for sign in read_json(setting / "encoding.json")["signs"]}
        for scene in read_json(setting / "samples.json")["scenes"]:
            for sample in scene["samples"]:
                if sample["reading"] == s.reading:
                    return "".join(chr(int(points[i][2:], 16)) for i in sample["ids"])
        fail(f"{setting / 'samples.json'}: no reading {s.reading!r}")
    raise ValueError(s.kind)


def sample_roman(s: Sample, texts: dict) -> str:
    """The roman spelling of a sample, or "" where its script has none or the sample is roman."""
    if s.kind == "line":
        roman = text_lines(texts, s.klass)[s.picks[0]].get("roman", "")
        return " ".join(roman.split()[: s.words]) if s.words else roman
    if s.kind == "reading":
        return s.reading
    return ""


def sample_english(s: Sample, texts: dict) -> str:
    """The English of a sample's lines or phrases, joined by spaces."""
    lines = text_lines(texts, s.source if s.kind == "roman" else s.klass)
    return " ".join(lines[i]["english"] for i in s.picks)


# -- drawing ----------------------------------------------------------------------


def ink_box(r: Renderer, shaped: Shaped) -> tuple[float, float, float, float]:
    """The ink box of shaped text in font units, (x0, y0, x1, y1) with y up."""
    xs, ys = [], []
    for gid, gx, gy, _ in shaped.glyphs:
        for _, pts in r.contours(gid):
            xs += [gx + px for px, _ in pts]
            ys += [gy + py for _, py in pts]
    if not xs:
        fail("a sample has no ink")
    return min(xs), min(ys), max(xs), max(ys)


def shape_sample(face: Renderer, family: dict | None, text: str) -> Shaped:
    """Text shaped in its family's direction and with its family's features."""
    direction = "rtl" if family and family["direction"] == "rtl" else "ltr"
    features = {f: True for f in family["features"]} if family else {}
    return face.shape(text, features, direction)


def shape_column(face: Renderer, text: str) -> Shaped:
    """Text shaped top to bottom, as Teng Chou is written; y falls down the column."""
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction = "ttb"
    buf.script = "Zyyy"
    buf.guess_segment_properties()
    hb.shape(face.hb_font, buf, {})
    glyphs, pen_y = [], 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        glyphs.append((info.codepoint, pos.x_offset, pen_y + pos.y_offset, pos.y_advance))
        pen_y += pos.y_advance
    return Shaped(glyphs, -pen_y)


def caption_label(caption: Renderer, name: str) -> Shaped:
    """A family name in Andika small capitals."""
    return caption.shape(name, {"smcp": True, "kern": True}, "ltr", "Latn")


def draw_centred(img: Image.Image, r: Renderer, shaped: Shaped, size: float, cx: float, cy: float,
                 color: tuple[int, int, int]) -> None:
    """Draw shaped text at `size` px per em with its ink box centred on (cx, cy)."""
    x0, y0, x1, y1 = ink_box(r, shaped)
    k = size / r.upem
    x = cx - (x0 + x1) / 2 * k
    baseline = cy + (y0 + y1) / 2 * k
    r.draw(img, x, baseline, shaped, size, color)


def cell_image(s: Sample, face: Renderer, family: dict | None, text: str, caption: Renderer,
               width: int) -> Image.Image:
    color = rgb(s.color)
    img = Image.new("RGB", (width, CELL_H), GROUND)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, width - 1, CELL_H - 1), RADIUS, fill=PANEL, outline=EDGE, width=2)

    shaped = shape_sample(face, family, text)
    x0, y0, x1, y1 = ink_box(face, shaped)
    room_w = width - 2 * CELL_PAD
    size = min(INK_H * s.scale * face.upem / (y1 - y0), room_w * face.upem / (x1 - x0),
               SAMPLE_H * face.upem / (y1 - y0))
    draw_centred(img, face, shaped, size, width / 2, CELL_PAD + SAMPLE_H / 2, color)

    label = caption_label(caption, s.name)
    cap_k = CAPTION_SIZE / caption.upem
    cap_h = caption.tt["OS/2"].sCapHeight * cap_k
    baseline = CELL_H - CELL_PAD
    caption.draw(img, width / 2 - label.advance * cap_k / 2, baseline - (CAPTION_SIZE - cap_h) / 2 + 2,
                 label, CAPTION_SIZE, color)
    return img


def header(root: Path) -> Image.Image:
    check_colors()
    if sum(ROWS) != len(SAMPLES):
        raise ValueError("the rows do not hold every sample")
    manifest = families(root)
    texts = read_json(root / "specimens" / "texts.json")
    caption = font(root, ANDIKA_BOLD)
    cols = max(ROWS)
    cell_w = (WIDTH - 2 * MARGIN_X - (cols - 1) * GAP_X) // cols
    height = 2 * MARGIN_Y + len(ROWS) * CELL_H + (len(ROWS) - 1) * GAP_Y
    img = Image.new("RGB", (WIDTH, height), GROUND)

    it = iter(SAMPLES)
    for row, count in enumerate(ROWS):
        span = count * cell_w + (count - 1) * GAP_X
        x = (WIDTH - span) // 2
        y = MARGIN_Y + row * (CELL_H + GAP_Y)
        for _ in range(count):
            s = next(it)
            family, face = face_of(root, manifest, s.klass)
            text = sample_text(root, s, family, texts)
            img.paste(cell_image(s, face, family, text, caption, cell_w), (x, y))
            x += cell_w + GAP_X
    return img


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Write the README's header image: a few words of every face, each in its own color, on a dark ground.",
    )
    ap.add_argument("--root", type=Path, default=ROOT, help="the built tree (default: the repository)")
    ap.add_argument("--out", type=Path, default=Path("docs/images/header.png"),
                    help="the PNG to write, relative to --root unless absolute (default: docs/images/header.png)")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    out = args.out if args.out.is_absolute() else root / args.out
    img = header(root)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, optimize=True)
    print(f"{out}: {img.width}x{img.height}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

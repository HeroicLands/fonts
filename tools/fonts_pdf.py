# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Write the fonts' PDF: a title page, the text specimens, then the code charts.

    .venv/bin/python tools/fonts_pdf.py --version 2.1.8 --out release-assets

Writes ``fonts-<version>.pdf`` into the output directory. Every page is US Letter,
portrait or landscape. The PDF holds, in order:

1. a title page with the version and the contents;
2. the text specimens, one family after another in ``fonts.json`` order, then Andika.
   A family's passage comes from ``specimens/texts.json``: each line in the script,
   numbered, with its roman spelling and its English under it. A right-to-left
   passage is set against the right margin. Chalish Pilam has no roman spelling, so
   each phrase has its glyph codes and English beside it. Teng Chou is set in columns,
   read from the right, as it is written. Khelathi Zethu Glyphs is shown by the painted
   Khelathu banner on a landscape page, embedded as JPEG at quality 90. Andika's page
   sets roman spellings of the passages in its four styles;
3. the code charts, one family after another in ``fonts.json`` order, laid out as
   Unicode's are: columns headed by the code point without its last hex digit, rows by
   that digit. A cell holds the glyph and its code point; a code point the font does
   not draw is hatched. A column with no character is left out, and a double rule
   marks where the code points skip one, with the next column's first code point in
   its head. Each page holds 12 columns before the next page begins. Shared sound
   controls, which draw nothing, are left out, as the chart sheets leave them out.

The PDF's outline lists each section and each family in it.

Every glyph is drawn as a vector path. HarfBuzz shapes the text with the built font
and the family's OpenType features, and fontTools gives each glyph's outline, so no
script font is embedded and none has to be installed to read the PDF. A specimen line
that is wider than the page is broken between words. Every label is text in the PDF's
built-in Helvetica and Courier. Each chart cell also carries the character's glyph
code and name as invisible text, so a search for a code point, code or name finds
it. The banner is the one image; the tool reads it from ``--banner``.

A specimen page is landscape when the passage's widest line fits a landscape page but
not a portrait one, so that no line of it is broken; otherwise it is portrait.

The output is deterministic: the order is fixed, the PDF is written in reportlab's
invariant mode, and its date is ``SOURCE_DATE_EPOCH`` (default 2026-01-01). The tool
fails, naming the missing input, where a font, ``fonts.json``, the texts or the banner
is missing.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from PIL import Image
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import FILL_NON_ZERO, Canvas

sys.path.insert(0, str(Path(__file__).resolve().parent))
import codes  # noqa: E402
from render import Renderer, Shaped  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEXTS = Path("specimens/texts.json")
BANNER = Path("sources/khelathi-zethu-glyphs/banner.webp")
ANDIKA = {
    "Regular": Path("fonts/andika/Andika-Regular.ttf"),
    "Italic": Path("fonts/andika/Andika-Italic.ttf"),
    "Bold": Path("fonts/andika/Andika-Bold.ttf"),
    "Bold Italic": Path("fonts/andika/Andika-BoldItalic.ttf"),
}
DEFAULT_EPOCH = "1767225600"  # 2026-01-01

PORTRAIT = letter
LANDSCAPE = landscape(letter)
MARGIN = 54
INK = (0.086, 0.078, 0.071)  # #161412
GREY = (0.42, 0.40, 0.37)  # #6b665f
RULE = (0.48, 0.46, 0.43)  # #7a756d
HATCH = (0.55, 0.53, 0.49)  # #8d877e
SANS, SANS_BOLD, SANS_ITALIC, MONO = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Courier"

# The specimens: the script's size in points per em, by family; 28 where none is given.
SCRIPT_SIZE = 28
SCRIPT_SIZES = {"hl-veldikko": 36, "hl-qalezu-hand": 36, "hl-teng-chou": 44, "hl-chalish-pilam-common": 30,
                "hl-chalish-pilam-ceremonial": 32}
GUTTER = 28  # the line numbers' column
BANNER_MARGIN = 36
BANNER_QUALITY = 90
NOTE = 11  # the roman spelling and the English
ANDIKA_SIZE = 20
# Roman spellings set in Andika, as (texts.json family, line), one list per style.
ANDIKA_LINES = {
    "Regular": [("hl-helonika-book", 0), ("hl-thuravark-carved", 4)],
    "Italic": [("hl-semaron-kuriale", 2), ("hl-veldikko", 1)],
    "Bold": [("hl-pirzath-carved", 0), ("hl-vedyakshara-classical", 1)],
    "Bold Italic": [("hl-qalezu-hand", 1), ("hl-teng-chou", 4)],
}

# The code charts: a grid of at most CHART_COLUMNS columns and 16 rows per page.
CHART_COLUMNS = 12
ROW_W, HEAD_H = 20, 18
CELL_W = (PORTRAIT[0] - 2 * 40 - ROW_W) / CHART_COLUMNS
CELL_H = 41
GLYPH_H = 31  # the part of a cell above the code point
CHART_EM = 24
CHART_MARGIN = 40


def fail(message: str) -> None:
    raise SystemExit(f"fonts_pdf.py: error: {message}")


def need(path: Path, what: str) -> Path:
    if not path.is_file():
        fail(f"{path} is missing; {what}")
    return path


# -- glyphs as paths --------------------------------------------------------------


class CanvasPen(BasePen):
    """Draws a glyph's outline into a reportlab path."""

    def __init__(self, glyph_set, path):
        super().__init__(glyph_set)
        self.path = path

    def _moveTo(self, pt):
        self.path.moveTo(*pt)

    def _lineTo(self, pt):
        self.path.lineTo(*pt)

    def _curveToOne(self, p1, p2, p3):
        self.path.curveTo(*p1, *p2, *p3)

    def _closePath(self):
        self.path.close()


class Face:
    """A font file, shaped by HarfBuzz with a family's features and drawn as paths."""

    def __init__(self, path: Path, features=(), direction: str = "ltr"):
        self.r = Renderer(path)
        self.glyph_set = self.r.tt.getGlyphSet()
        self.features = {f: True for f in features}
        self.direction = direction
        self._bounds: dict[int, tuple | None] = {}

    @property
    def upem(self) -> int:
        return self.r.upem

    def shape(self, text: str) -> Shaped:
        script = "Latn" if self.direction == "ltr-latin" else "Zyyy"
        direction = "ltr" if self.direction == "ltr-latin" else self.direction
        return self.r.shape(text, self.features, direction, script)

    def column(self, text: str) -> Shaped:
        """The text shaped top to bottom; y offsets run down from the top, in font units."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.direction = "ttb"
        buf.script = "Zyyy"
        buf.guess_segment_properties()
        hb.shape(self.r.hb_font, buf, self.features)
        glyphs, pen_y = [], 0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            glyphs.append((info.codepoint, pos.x_offset, pen_y + pos.y_offset, pos.y_advance))
            pen_y += pos.y_advance
        return Shaped(glyphs, -pen_y)

    def name(self, gid: int) -> str:
        return self.r.order[gid]

    def glyph_bounds(self, gid: int):
        if gid not in self._bounds:
            pen = BoundsPen(self.glyph_set)
            self.glyph_set[self.name(gid)].draw(pen)
            self._bounds[gid] = pen.bounds
        return self._bounds[gid]

    def bounds(self, shaped: Shaped):
        """The ink box of shaped text in font units, (x0, y0, x1, y1) y up; None without ink."""
        boxes = []
        for gid, gx, gy, _ in shaped.glyphs:
            b = self.glyph_bounds(gid)
            if b:
                boxes.append((gx + b[0], gy + b[1], gx + b[2], gy + b[3]))
        if not boxes:
            return None
        return (min(b[0] for b in boxes), min(b[1] for b in boxes),
                max(b[2] for b in boxes), max(b[3] for b in boxes))

    def draw_glyph(self, c: Canvas, gid: int, x: float, y: float, scale: float) -> None:
        """Fill one glyph with its origin at (x, y) points, `scale` points per font unit."""
        if not self.glyph_bounds(gid):
            return
        path = c.beginPath()
        self.glyph_set[self.name(gid)].draw(CanvasPen(self.glyph_set, path))
        c.saveState()
        c.transform(scale, 0, 0, scale, x, y)
        c.drawPath(path, stroke=0, fill=1, fillMode=FILL_NON_ZERO)
        c.restoreState()

    def draw(self, c: Canvas, shaped: Shaped, x: float, baseline: float, size: float) -> None:
        c.setFillColorRGB(*INK)
        k = size / self.upem
        for gid, gx, gy, _ in shaped.glyphs:
            self.draw_glyph(c, gid, x + gx * k, baseline + gy * k, k)

    def width(self, shaped: Shaped, size: float) -> float:
        return shaped.advance * size / self.upem


# -- pages ------------------------------------------------------------------------


Op = Callable[[Canvas], None]


@dataclass
class Page:
    size: tuple[float, float]
    ops: list[Op] = field(default_factory=list)
    marks: list[tuple[str, str, int]] = field(default_factory=list)  # (key, title, level)


@dataclass
class Entry:
    """A line of the contents: its title, level and first page index."""

    title: str
    level: int
    page: int


def text_op(x: float, y: float, text: str, font: str, size: float, color=INK, anchor: str = "start") -> Op:
    def op(c: Canvas):
        c.setFillColorRGB(*color)
        c.setFont(font, size)
        if anchor == "end":
            c.drawRightString(x, y, text)
        elif anchor == "middle":
            c.drawCentredString(x, y, text)
        else:
            c.drawString(x, y, text)
    return op


def wrap_words(text: str, font: str, size: float, width: float) -> list[str]:
    """Break Latin text into lines no wider than `width`."""
    lines, current = [], ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if current and stringWidth(candidate, font, size) > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def heading(page: Page, title: str, note: str) -> float:
    """Draw a page heading and return the y below it."""
    w, h = page.size
    y = h - MARGIN - 20
    page.ops.append(text_op(MARGIN, y, title, SANS_BOLD, 20))
    y -= 8
    for line in wrap_words(note, SANS, NOTE, w - 2 * MARGIN):
        y -= NOTE * 1.35
        page.ops.append(text_op(MARGIN, y, line, SANS, NOTE, GREY))
    return y - 26


# -- the specimens ----------------------------------------------------------------


def source_note(family: dict, data: dict) -> str:
    tongue = data.get("tongue", "")
    src = data.get("source")
    if not src:
        return f"{tongue}, phrase by phrase, with each phrase's glyph codes and English."
    if src["section"].startswith("lines"):
        where = f"{src['title']}, {src['section']}"
    else:
        where = f"the {src['section']} of {src['title']}"
    return f"{tongue}, from {where}, in thalorna."


def script_lines(face: Face, text: str, size: float, width: float) -> list[Shaped]:
    """The text shaped and broken between words into lines no wider than `width`."""
    words = text.split(" ")
    lines, current = [], []
    for word in words:
        candidate = current + [word]
        if current and face.width(face.shape(" ".join(candidate)), size) > width:
            lines.append(face.shape(" ".join(current)))
            current = [word]
        else:
            current = candidate
    if current:
        lines.append(face.shape(" ".join(current)))
    return lines


def row_extent(face: Face, row: Shaped, size: float) -> tuple[float, float]:
    """How far a shaped row reaches above and below its baseline, in points.

    Every row keeps at least the body of the script, so a short row does not crowd
    its neighbours.
    """
    k = size / face.upem
    box = face.bounds(row) or (0, 0, 0, 0)
    return max(box[3], face.upem * 0.7) * k, max(-box[1], face.upem * 0.15) * k


def passage_pages(family: dict, face: Face, data: dict, texts_lines: list[str]) -> list[Page]:
    """A family's passage, line by line, over as many pages as it needs.

    A line with a roman spelling is set across the page with its notes under it. A
    phrase without one, as in Chalish Pilam, is set at the left with its glyph codes
    and English beside it.
    """
    size = SCRIPT_SIZES.get(family["class"], SCRIPT_SIZE)
    beside = not any(line.get("roman") for line in data["lines"])
    shaped = [face.shape(t) for t in texts_lines]
    widest = max(face.width(s, size) for s in shaped)
    portrait_room = PORTRAIT[0] - 2 * MARGIN - GUTTER
    landscape_room = LANDSCAPE[0] - 2 * MARGIN - GUTTER
    page_size = LANDSCAPE if not beside and portrait_room < widest <= landscape_room else PORTRAIT
    room = page_size[0] - 2 * MARGIN - GUTTER
    script_room = min(room * 0.42, widest + 12) if beside else room
    notes_x = MARGIN + GUTTER + (script_room + 24 if beside else 0)
    notes_room = page_size[0] - MARGIN - notes_x
    rtl = face.direction == "rtl"
    # A right-to-left passage is set against the right margin, its numbers in a gutter
    # on the right and its notes aligned under the script's right edge.
    left, right = MARGIN + GUTTER, MARGIN + GUTTER + script_room
    number_x, number_anchor, notes_anchor = MARGIN, "start", "start"
    if rtl:
        left, right = MARGIN, MARGIN + script_room
        number_x, number_anchor, notes_x, notes_anchor = page_size[0] - MARGIN, "end", right, "end"

    pages: list[Page] = []
    y = 0.0

    def new_page() -> Page:
        nonlocal y
        page = Page(page_size)
        title = family["name"] if not pages else f"{family['name']}, continued"
        y = heading(page, title, source_note(family, data))
        pages.append(page)
        return page

    page = new_page()
    for i, (line, text) in enumerate(zip(data["lines"], texts_lines), 1):
        rows = script_lines(face, text, size, script_room)
        extents = [row_extent(face, row, size) for row in rows]
        notes: list[tuple[str, str, float]] = []
        if line.get("roman"):
            notes += [(t, SANS_ITALIC, NOTE) for t in wrap_words(line["roman"], SANS_ITALIC, NOTE, notes_room)]
        else:
            notes += [(t, MONO, NOTE - 1) for t in wrap_words(line["codes"], MONO, NOTE - 1, notes_room)]
        notes += [(t, SANS, NOTE) for t in wrap_words(line["english"], SANS, NOTE, notes_room)]
        script_h = sum(a + b + 4 for a, b in extents)
        notes_h = len(notes) * NOTE * 1.35
        entry_h = max(script_h, notes_h) if beside else script_h + 2 + notes_h
        if y - entry_h < MARGIN + 20:
            page = new_page()
        page.ops.append(text_op(number_x, y - extents[0][0], str(i), SANS, 10, GREY, number_anchor))
        top = y
        for row, (above, below) in zip(rows, extents):
            baseline = y - above
            x = right - face.width(row, size) if rtl else left
            page.ops.append(lambda c, row=row, x=x, b=baseline: face.draw(c, row, x, b, size))
            y = baseline - below - 4
        # Beside the script, the notes are centred on the entry's height.
        note_y = top - (entry_h - notes_h) / 2 - 2 if beside else y - 2
        for t, font, fsize in notes:
            note_y -= fsize * 1.35
            page.ops.append(text_op(notes_x, note_y, t, font, fsize, GREY if font != SANS else INK, notes_anchor))
        y = min(y, note_y) - (12 if beside else 18)
    return pages


def columns_pages(family: dict, face: Face, data: dict, texts_lines: list[str]) -> list[Page]:
    """Teng Chou: each line a column, top to bottom, read from the right, then the notes."""
    size = SCRIPT_SIZES.get(family["class"], SCRIPT_SIZE)
    k = size / face.upem
    page = Page(PORTRAIT)
    y = heading(page, family["name"], source_note(family, data)
                + " Each line is a column, read top to bottom; the columns run from the right.")
    columns = [face.column(t) for t in texts_lines]
    pitch = size * 1.7
    width = pitch * len(columns)
    x_right = (PORTRAIT[0] + width) / 2
    y_top = y - 18
    for i, col in enumerate(columns):
        axis = x_right - pitch * i - pitch / 2
        page.ops.append(text_op(axis, y_top, str(i + 1), SANS, 10, GREY, "middle"))

        def op(c, col=col, axis=axis, top=y_top - 10):
            c.setFillColorRGB(*INK)
            for gid, gx, gy, _ in col.glyphs:
                face.draw_glyph(c, gid, axis + gx * k, top + gy * k, k)
        page.ops.append(op)
    y = y_top - 10 - max(c.advance for c in columns) * k - 28
    left = MARGIN + GUTTER
    room = PORTRAIT[0] - left - MARGIN
    for i, line in enumerate(data["lines"], 1):
        page.ops.append(text_op(MARGIN, y, str(i), SANS, 10, GREY))
        page.ops.append(text_op(left, y, line["roman"], SANS_ITALIC, NOTE, GREY))
        y -= NOTE * 1.35
        for t in wrap_words(line["english"], SANS, NOTE, room):
            page.ops.append(text_op(left, y, t, SANS, NOTE))
            y -= NOTE * 1.35
        y -= 10
    return [page]


def banner_page(root: Path, family: dict, data: dict, banner: Path) -> Page:
    """Khelathi Zethu Glyphs: the painted banner, landscape."""
    path = need(banner, "it is the painted Khelathu banner this font's page shows")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != data["banner"]["sha256"]:
        fail(f"{path} is not the banner specimens/texts.json names (sha256 {data['banner']['sha256']})")
    with Image.open(path) as im:
        image = im.convert("RGB")
    page = Page(LANDSCAPE)
    src = data["source"]
    y = heading(page, family["name"],
                "The Khelathu banner, the memorial of Meqes VI in ten registers, drawn from this font's "
                f"signs and painted. It is thalorna's {src['image']}.")
    w, h = LANDSCAPE
    room_w, room_h = w - 2 * BANNER_MARGIN, y - MARGIN
    scale = min(room_w / image.width, room_h / image.height)
    iw, ih = image.width * scale, image.height * scale
    # The banner is a painting kept as WebP, so it is embedded as JPEG: stored without
    # loss it would be most of the file.
    jpeg = io.BytesIO()
    image.save(jpeg, "JPEG", quality=BANNER_QUALITY, subsampling=0, optimize=True)
    jpeg.seek(0)
    reader = ImageReader(jpeg)
    page.ops.append(lambda c: c.drawImage(reader, (w - iw) / 2, y - ih, iw, ih))
    return page


def andika_page(root: Path, texts: dict) -> Page:
    """Andika, the Latin face: roman spellings of the passages in its four styles."""
    page = Page(PORTRAIT)
    y = heading(page, "Andika",
                "The Latin face of the set, for roman spellings and labels. These are roman spellings "
                "of the passages in this PDF, in Andika's four styles.")
    room = PORTRAIT[0] - 2 * MARGIN
    for style, picks in ANDIKA_LINES.items():
        face = Face(need(root / ANDIKA[style], "it is the committed Latin face"), ("kern",), "ltr-latin")
        page.ops.append(text_op(MARGIN, y, f"Andika {style}", SANS, 10, GREY))
        y -= 8
        for klass, index in picks:
            text = texts["families"][klass]["lines"][index]["roman"]
            for row in script_lines(face, text, ANDIKA_SIZE, room):
                y -= ANDIKA_SIZE * 1.3
                page.ops.append(lambda c, row=row, b=y: face.draw(c, row, MARGIN, b, ANDIKA_SIZE))
        y -= 30
    return page


def specimen_section(root: Path, families: list[dict], texts: dict, banner: Path) -> tuple[list[Page], list[tuple[str, int]]]:
    pages: list[Page] = []
    starts: list[tuple[str, int]] = []
    seen = set()
    for family in families:
        ttf = family["files"]["ttf"]
        if ttf in seen:
            continue
        seen.add(ttf)
        data = texts["families"].get(family["class"])
        if data is None:
            fail(f"{root / TEXTS}: {family['class']} has no texts")
        starts.append((family["name"], len(pages)))
        if data.get("banner"):
            pages.append(banner_page(root, family, data, root / banner if not banner.is_absolute() else banner))
            continue
        direction = "rtl" if family["direction"] == "rtl" else "ltr"
        face = Face(need(root / ttf, "build the fonts first"), family["features"], direction)
        script = codes.SCRIPTS[Path(ttf).stem]
        lines = [codes.text(script, line["codes"]) for line in data["lines"]]
        if family["class"] == "hl-teng-chou":
            pages += columns_pages(family, face, data, lines)
        else:
            pages += passage_pages(family, face, data, lines)
    starts.append(("Andika", len(pages)))
    pages.append(andika_page(root, texts))
    return pages, starts


# -- the code charts --------------------------------------------------------------


def is_sound_row(row: dict) -> bool:
    """Whether a row is a shared sound control, which the charts leave out.

    Every shared sound control is drawn by the one invisible glyph ``shared.invisible``,
    so the manifest row says which rows they are without the encoding registry.
    """
    return row["kind"] == "control" and row["glyph"] == "shared.invisible"


def chart_columns(points: list[int]) -> list[list[int]]:
    """The chart pages, each a list of at most CHART_COLUMNS columns.

    A column is the 16 code points that share all but the last hex digit, named by
    the code point >> 4. Only columns that hold a character are charted, in code
    point order, and each page is filled before the next begins.
    """
    cols = sorted({p >> 4 for p in points})
    return [cols[i : i + CHART_COLUMNS] for i in range(0, len(cols), CHART_COLUMNS)]


def runs_of(columns: list[int]) -> list[list[int]]:
    """The columns split where the code points skip a gap."""
    runs: list[list[int]] = []
    for col in columns:
        if runs and runs[-1][-1] == col - 1:
            runs[-1].append(col)
        else:
            runs.append([col])
    return runs


def place(face: Face, gid: int, box_w: float, box_h: float, em: float, centred: bool):
    """Where a glyph sits in a box whose origin is its top left: (x, y down, scale)."""
    bounds = face.glyph_bounds(gid)
    if bounds is None:
        return None
    x0, y0, x1, y1 = bounds
    advance = face.r.tt["hmtx"][face.name(gid)][0]
    scale = em / face.upem
    for _ in range(2):
        w, h = (x1 - x0) * scale, (y1 - y0) * scale
        if centred or advance <= 0 or w > box_w * 0.94 or h > box_h * 0.94:
            # Centre on the ink, shrunk to fit when it overflows.
            scale *= min(1, box_w * 0.94 / w if w else 1, box_h * 0.94 / h if h else 1)
            return box_w / 2 - (x0 + x1) / 2 * scale, box_h / 2 + (y0 + y1) / 2 * scale, scale
        tx, ty = box_w / 2 - advance * scale / 2, box_h * 0.78
        if ty + (-y0) * scale > box_h or ty - y1 * scale < 0:
            centred = True
            continue
        return tx, ty, scale
    return None


def chart_glyph(face: Face, family: dict, cp: int) -> int:
    shaped = face.shape(chr(cp))
    if len(shaped.glyphs) != 1:
        fail(f"{family['name']}: U+{cp:04X} shapes to {len(shaped.glyphs)} glyphs, not one")
    return shaped.glyphs[0][0]


def chart_page(face: Face, family: dict, rows: dict[int, dict], columns: list[int], n: int, count: int) -> Page:
    page = Page(PORTRAIT)
    w, h = PORTRAIT
    ranges = ", ".join(f"U+{g[0] << 4:04X} to U+{(g[-1] << 4) + 15:04X}" for g in runs_of(columns))
    sub = ranges + (f", page {n} of {count}" if count > 1 else "")
    y = h - CHART_MARGIN - 16
    page.ops.append(text_op(CHART_MARGIN, y, family["name"], SANS_BOLD, 16))
    page.ops.append(text_op(CHART_MARGIN, y - 15, sub, SANS, 9, GREY))
    grid(page, face, family, rows, columns, CHART_MARGIN + ROW_W, y - 28 - HEAD_H)
    return page


def grid(page: Page, face: Face, family: dict, rows: dict[int, dict], columns: list[int],
         grid_x: float, grid_top: float) -> None:
    """The grid of a chart page: its column and row heads, its cells and its rules.

    Where the code points skip a gap between two columns, a double rule separates
    them, and the later column's head gives its whole first code point.
    """
    gw, gh = len(columns) * CELL_W, 16 * CELL_H
    centred = family["codepoints"][0]["kind"] in ("sign", "character")
    breaks = [i for i in range(1, len(columns)) if columns[i] != columns[i - 1] + 1]

    for i, col in enumerate(columns):
        label, font, size = (f"U+{col << 4:04X}", SANS_BOLD, 6.5) if i in breaks else (f"{col:04X}", SANS_BOLD, 8)
        page.ops.append(text_op(grid_x + (i + 0.5) * CELL_W, grid_top + 5, label, font, size, INK, "middle"))
    for r in range(16):
        page.ops.append(text_op(grid_x - 6, grid_top - (r + 0.5) * CELL_H - 3, f"{r:X}", SANS_BOLD, 9, INK, "end"))

    def cells(c: Canvas):
        for i, col in enumerate(columns):
            for r in range(16):
                cp = (col << 4) | r
                x, top = grid_x + i * CELL_W, grid_top - r * CELL_H
                row = rows.get(cp)
                if row is None:
                    c.saveState()
                    clip = c.beginPath()
                    clip.rect(x, top - CELL_H, CELL_W, CELL_H)
                    c.clipPath(clip, stroke=0, fill=0)
                    c.setStrokeColorRGB(*HATCH)
                    c.setLineWidth(0.5)
                    for d in range(-int(CELL_H), int(CELL_W) + 1, 5):
                        c.line(x + d, top - CELL_H, x + d + CELL_H, top)
                    c.restoreState()
                    continue
                gid = chart_glyph(face, family, cp)
                spot = place(face, gid, CELL_W, GLYPH_H, CHART_EM, centred)
                c.setFillColorRGB(*INK)
                if spot:
                    tx, ty, scale = spot
                    face.draw_glyph(c, gid, x + tx, top - ty, scale)
                c.setFillColorRGB(*GREY)
                c.setFont(MONO, 6.5)
                c.drawCentredString(x + CELL_W / 2, top - CELL_H + 4, f"{cp:04X}")
                # The character's name and glyph code, invisible, so a search finds the cell.
                t = c.beginText(x + 1, top - CELL_H + 1)
                t.setTextRenderMode(3)
                t.setFont(SANS, 1)
                t.textOut(f"U+{cp:04X} {row.get('code', '')} {row.get('name', '')}")
                t.setTextRenderMode(0)  # the mode outlasts the text object, so restore it
                c.drawText(t)
        c.setStrokeColorRGB(*RULE)
        c.setLineWidth(0.5)
        for i in range(len(columns) + 1):
            c.line(grid_x + i * CELL_W, grid_top, grid_x + i * CELL_W, grid_top - gh)
        for r in range(17):
            c.line(grid_x, grid_top - r * CELL_H, grid_x + gw, grid_top - r * CELL_H)
        c.setStrokeColorRGB(*INK)
        c.setLineWidth(1.5)
        c.line(grid_x - 0.75, grid_top, grid_x + gw + 0.75, grid_top)
        c.line(grid_x, grid_top + HEAD_H, grid_x, grid_top - gh)
        c.line(grid_x + gw, grid_top + HEAD_H, grid_x + gw, grid_top - gh)
        # A gap in the code points: a white band edged by two rules, head to foot.
        for i in breaks:
            x = grid_x + i * CELL_W
            c.setFillColorRGB(1, 1, 1)
            c.rect(x - 1.5, grid_top - gh, 3, gh + HEAD_H, stroke=0, fill=1)
            c.setStrokeColorRGB(*INK)
            c.setLineWidth(0.75)
            for dx in (-1.5, 1.5):
                c.line(x + dx, grid_top + HEAD_H, x + dx, grid_top - gh)

    page.ops.append(cells)


def chart_section(root: Path, families: list[dict]) -> tuple[list[Page], list[tuple[str, int]]]:
    pages: list[Page] = []
    starts: list[tuple[str, int]] = []
    for family in families:
        direction = "rtl" if family["direction"] == "rtl" else "ltr"
        face = Face(need(root / family["files"]["ttf"], "build the fonts first"), family["features"], direction)
        rows = {int(r["codepoint"][2:], 16): r for r in family["codepoints"] if not is_sound_row(r)}
        layout = chart_columns(list(rows))
        starts.append((family["name"], len(pages)))
        for n, columns in enumerate(layout, 1):
            pages.append(chart_page(face, family, rows, columns, n, len(layout)))
    return pages, starts


# -- the document -----------------------------------------------------------------


def title_page(version: str, contents: list[Entry]) -> Page:
    page = Page(PORTRAIT)
    w, h = PORTRAIT
    y = h - 2 * MARGIN - 30
    page.ops.append(text_op(MARGIN, y, "HeroicLands Fonts", SANS_BOLD, 32))
    y -= 26
    page.ops.append(text_op(MARGIN, y, f"Fantasy script fonts, version {version}", SANS, 14, GREY))
    y -= 50
    right = w - MARGIN
    for entry in contents:
        number = str(entry.page + 1)
        if entry.level == 0:
            y -= 10
            page.ops.append(text_op(MARGIN, y, entry.title, SANS_BOLD, 13))
            page.ops.append(text_op(right, y, number, SANS_BOLD, 13, INK, "end"))
            y -= 20
        else:
            page.ops.append(text_op(MARGIN + 18, y, entry.title, SANS, 11))
            page.ops.append(text_op(right, y, number, SANS, 11, GREY, "end"))
            y -= 16
    return page


def build(root: Path, version: str, banner: Path) -> tuple[bytes, list[int]]:
    families = json.loads(need(root / "fonts.json", "build the fonts first").read_text(encoding="utf-8"))["families"]
    texts = json.loads(need(root / TEXTS, "it holds the specimen texts").read_text(encoding="utf-8"))
    specimens, specimen_starts = specimen_section(root, families, texts, banner)
    charts, chart_starts = chart_section(root, families)

    pages = [Page(PORTRAIT)] + specimens + charts
    contents = [Entry("Specimens", 0, 1)]
    contents += [Entry(name, 1, 1 + i) for name, i in specimen_starts]
    contents.append(Entry("Code charts", 0, 1 + len(specimens)))
    contents += [Entry(name, 1, 1 + len(specimens) + i) for name, i in chart_starts]
    pages[0] = title_page(version, contents)
    for n, entry in enumerate(contents):
        pages[entry.page].marks.append((f"m{n}", entry.title, entry.level))

    buf = io.BytesIO()
    c = Canvas(buf, pagesize=PORTRAIT, invariant=1, pageCompression=1)
    c.setTitle(f"HeroicLands Fonts {version}")
    c.setSubject("Specimens and code charts of the HeroicLands fonts")
    c.setCreator("tools/fonts_pdf.py")
    c.setProducer("reportlab")
    for n, page in enumerate(pages, 1):
        c.setPageSize(page.size)
        for key, title, level in page.marks:
            c.bookmarkPage(key, fit="Fit")
            c.addOutlineEntry(title, key, level)
        for op in page.ops:
            op(c)
        if n > 1:
            c.setFillColorRGB(*GREY)
            c.setFont(SANS, 8)
            c.drawCentredString(page.size[0] / 2, 24, str(n))
        c.showPage()
    c.showOutline()
    c.save()
    return buf.getvalue(), [1, len(specimens), len(charts)]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Write fonts-<version>.pdf: a title page, the text specimens, then the code charts, "
                    "every glyph drawn as a vector path from the built fonts.",
    )
    ap.add_argument("--version", required=True, help="the release version, without the leading v")
    ap.add_argument("--out", required=True, type=Path, help="the directory to write into")
    ap.add_argument("--root", type=Path, default=ROOT,
                    help="the built tree, which holds fonts.json, the fonts and the texts (default: the repository)")
    ap.add_argument("--banner", type=Path, default=BANNER,
                    help=f"the painted Khelathu banner, relative to --root unless absolute (default: {BANNER})")
    args = ap.parse_args(argv)

    os.environ.setdefault("SOURCE_DATE_EPOCH", DEFAULT_EPOCH)
    start = time.monotonic()
    pdf, counts = build(args.root.resolve(), args.version, args.banner)
    args.out.mkdir(parents=True, exist_ok=True)
    target = args.out / f"fonts-{args.version}.pdf"
    target.write_bytes(pdf)
    print(f"{target}: {sum(counts)} pages (title {counts[0]}, specimens {counts[1]}, charts {counts[2]}), "
          f"{len(pdf) / 1e6:.2f} MB, {time.monotonic() - start:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())

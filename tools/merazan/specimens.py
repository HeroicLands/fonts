# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Render an existing Taruzeli sentence in the Merazan font."""

import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from render import Renderer, text_font  # noqa: E402

# Taruzeli language note, Clauses, participants and descriptions: “I drink water.”
# The vowel codes follow the sign they point; spaces separate words.
TEXT = (
    "\U000f0508\U000f0542\U000f0504\U000f0544\U000f050a "
    "\U000f0505\U000f0540\U000f0500\U000f0544\U000f0501\U000f0540\U000f050a "
    "\U000f0505\U000f0540\U000f0500\U000f0542\U000f0501\U000f0544"
)


def main():
    paper, ink, grey = (248, 244, 236), (28, 24, 20), (97, 91, 83)
    image = Image.new("RGB", (1800, 1450), paper)
    draw = ImageDraw.Draw(image)
    draw.text((60, 35), "Merazan: a Taruzeli sentence", font=text_font(36), fill=ink)
    draw.text((60, 94), "Nizum saluram saliru — I drink water.", font=text_font(27), fill=grey)
    font = Renderer(ROOT / "fonts/Merazan-Regular.ttf")
    for i, size in enumerate((120, 72, 48, 32)):
        y = 200 + i * 170
        draw.text((60, y), f"{size} px", font=text_font(22), fill=grey)
        font.text(image, 200, y + size, TEXT, size, ink, direction="ltr")
    draw.text((60, 870), "Line clearance: doubled sign with below point above catch with stacked points", font=text_font(24), fill=grey)
    upper = "\U000f0519\U000f0544"
    lower = "\U000f0515\U000f0503\U000f0547"
    font.text(image, 200, 1030, upper, 100, ink, direction="ltr")
    font.text(image, 200, 1202.5, lower, 100, ink, direction="ltr")
    draw.text((500, 980), "Acute at reading size", font=text_font(24), fill=grey)
    for index, size in enumerate((24, 32, 48)):
        draw.text((500, 1020 + 100 * index), f"{size} px", font=text_font(20), fill=grey)
        font.text(image, 650, 1060 + 100 * index, "\U000f0502\U000f0542", size, ink, direction="ltr")
    out = ROOT / "specimens/merazan/passage.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out)


if __name__ == "__main__":
    main()

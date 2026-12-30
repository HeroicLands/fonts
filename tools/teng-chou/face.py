# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""The Teng Chou face a built font carries, named by its PostScript name.

The tools choose a face's code point table by this name, never by the font's file
name, so a font checked or set under any file name finds its own table.
"""

import sys
from pathlib import Path

from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import codepoint_order  # noqa: E402


class NotTengChou(ValueError):
    """The font's PostScript name names no Teng Chou face of ``codepoint_order.LTR``."""


def name(path: Path) -> str:
    """The PostScript name of the font at ``path``; ``NotTengChou`` when it is not a Teng Chou face."""
    postscript = TTFont(str(path))["name"].getDebugName(6)
    if codepoint_order.LTR.get(postscript) is not codepoint_order.TENGCHOU:
        raise NotTengChou(f"{postscript} is not a Teng Chou face")
    return postscript

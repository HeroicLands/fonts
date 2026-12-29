# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Teng Chou's tools name a font by its PostScript name, and a base tool keeps every field but its weight."""

import shutil
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "teng-chou"))
import check_font  # noqa: E402
import components  # noqa: E402
import face  # noqa: E402
import guard  # noqa: E402
import strokes as S  # noqa: E402
import syllabary  # noqa: E402

FONT = HERE.parent / "fonts" / "TengChou-Regular.ttf"


class FaceNameTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def test_a_font_under_another_file_name_finds_its_table(self):
        path = self.dir / "candidate.ttf"
        shutil.copy(FONT, path)
        shutil.copy(FONT.with_suffix(".woff2"), path.with_suffix(".woff2"))
        self.assertEqual(face.name(path), "TengChou-Regular")
        self.assertEqual(check_font.check(path), [])
        self.assertEqual(guard.table(face.name(path)), guard.table())
        self.assertEqual(guard.run(path), [])

    def test_a_font_with_a_foreign_name_gets_a_diagnostic(self):
        path = self.dir / "TengChou-Regular.ttf"
        font = TTFont(str(FONT))
        font["name"].setName("Foreign-Regular", 6, 3, 1, 0x409)
        font.save(str(path))
        shutil.copy(FONT.with_suffix(".woff2"), path.with_suffix(".woff2"))
        with self.assertRaises(face.NotTengChou):
            face.name(path)
        self.assertEqual(check_font.check(path), [f"{path}: error: Foreign-Regular is not a Teng Chou face"])
        self.assertEqual(guard.run(path), ["Foreign-Regular is not a Teng Chou face"])


class StyleThreadingTest(unittest.TestCase):
    BASE = replace(S.REGULAR, aspect=0.7, nib_angle=10.0, floor=0.1)

    def assertKeepsAllButWeight(self, style):
        self.assertEqual(replace(style, weight=self.BASE.weight), self.BASE)
        self.assertNotEqual(style.weight, self.BASE.weight)

    def test_weight_for_keeps_the_base_tool(self):
        self.assertKeepsAllButWeight(components.weight_for(9, self.BASE))

    def test_a_sign_keeps_the_base_tool(self):
        self.assertKeepsAllButWeight(syllabary.style(self.BASE))


if __name__ == "__main__":
    unittest.main()

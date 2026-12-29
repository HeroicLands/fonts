# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Exercise UFO comparison and artifact rejection without regenerating outlines."""

import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("zethu_ufo_guard", ROOT / "tools/khelathi-zethu-glyphs/ufo_guard.py")
GUARD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GUARD)


class UfoGuardTests(unittest.TestCase):
    def test_missing_extra_and_changed_files_are_all_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            committed = Path(tmp) / "committed"
            fresh = Path(tmp) / "fresh"
            committed.mkdir()
            fresh.mkdir()
            for name, text in {"same": "same", "changed": "old", "missing": "present"}.items():
                (committed / name).write_text(text)
            for name, text in {"same": "same", "changed": "new", "extra": "present"}.items():
                (fresh / name).write_text(text)
            with patch.object(GUARD, "UFO", committed):
                found = GUARD.differences(fresh)
            self.assertEqual(len(found), 3)
            for name in ("changed", "missing", "extra"):
                self.assertTrue(any(f"/{name}: error:" in line for line in found))
            self.assertEqual((committed / "changed").read_text(), "old")

    def test_empty_generation_cannot_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp)
            with patch.object(GUARD, "UFO", empty):
                self.assertTrue(GUARD.differences(empty))

    def test_artifact_cannot_replace_committed_source(self):
        with self.assertRaises(ValueError):
            GUARD.keep(Path("KhelathiZethuGlyphs.ufo"), ROOT / "sources")
        with self.assertRaises(ValueError):
            GUARD.keep(Path("KhelathiZethuGlyphs.ufo"), ROOT.parent)

    def test_artifact_replaces_generated_files_without_stale_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source/KhelathiZethuGlyphs.ufo"
            source.mkdir(parents=True)
            (source / "current").write_text("fresh")
            dest = Path(tmp) / "artifact"
            stale = dest / source.name
            stale.mkdir(parents=True)
            (stale / "old").write_text("stale")
            GUARD.keep(source, dest)
            self.assertEqual(GUARD.files(stale), {"current": b"fresh"})
            self.assertEqual(GUARD.files(source), {"current": b"fresh"})


if __name__ == "__main__":
    unittest.main()

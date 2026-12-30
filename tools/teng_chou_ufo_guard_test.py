# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""The UFO guard prints help without generating and locates a missing names table in its diagnostics."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "teng-chou"))
import ufo_guard  # noqa: E402


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            ufo_guard.main(argv)
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue(), err.getvalue()


class CommandLineTest(unittest.TestCase):
    def test_help_prints_usage_before_any_generation(self):
        with patch.object(ufo_guard.build_ufo, "build") as build:
            code, out, _ = run(["--help"])
        self.assertEqual(code, 0)
        self.assertIn("usage: ufo_guard.py", out)
        self.assertIn("sources/TengChou.ufo", out)
        self.assertIn("temporary directory", out)
        self.assertIn("Exit status", out)
        build.assert_not_called()

    def test_an_unknown_argument_is_refused_before_any_generation(self):
        with patch.object(ufo_guard.build_ufo, "build") as build:
            code, _, err = run(["--bogus"])
        self.assertEqual(code, 2)
        self.assertIn("unrecognized arguments", err)
        build.assert_not_called()


class MissingTableTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "committed.ufo").mkdir()
        (self.root / "generated.ufo").mkdir()
        for name in ("committed.ufo", "generated.ufo"):
            (self.root / name / "metainfo.plist").write_bytes(b"same")

    def differences(self, committed_names, generated_names):
        with patch.object(ufo_guard, "ROOT", self.root), patch.object(ufo_guard, "UFO", self.root / "committed.ufo"), patch.object(
            ufo_guard, "NAMES", committed_names
        ):
            return ufo_guard.differences(self.root / "generated.ufo", generated_names)

    def test_a_missing_committed_table_is_a_located_error(self):
        generated = self.root / "generated.json"
        generated.write_text("{}")
        found = self.differences(self.root / "committed.json", generated)
        self.assertEqual(len(found), 1)
        self.assertTrue(found[0].startswith("committed.json:1:1: error: "), found[0])
        self.assertIn("missing", found[0])

    def test_a_missing_generated_table_is_a_located_error(self):
        committed = self.root / "committed.json"
        committed.write_text("{}")
        found = self.differences(committed, self.root / "generated.json")
        self.assertEqual(len(found), 1)
        self.assertTrue(found[0].startswith("committed.json:1:1: error: "), found[0])

    def test_matching_tables_report_nothing(self):
        committed, generated = self.root / "committed.json", self.root / "generated.json"
        committed.write_text("{}")
        generated.write_text("{}")
        self.assertEqual(self.differences(committed, generated), [])

    def test_a_missing_table_is_a_nonzero_result(self):
        absent = self.root / "absent.json"
        with patch.object(ufo_guard, "ROOT", self.root), patch.object(ufo_guard, "UFO", self.root / "committed.ufo"), patch.object(
            ufo_guard, "NAMES", absent
        ), patch.object(ufo_guard.build_ufo, "build", side_effect=lambda out, face=None: (Path(out).mkdir(), (Path(out) / "metainfo.plist").write_bytes(b"same"))), patch.object(
            ufo_guard.build_ufo, "write_names", side_effect=lambda path, face=None: Path(path).write_text("{}")
        ):
            code, out, _ = run([])
        self.assertEqual(code, 1)
        self.assertIn("absent.json:1:1: error: ", out)


class KeepTest(unittest.TestCase):
    def test_a_generation_without_names_leaves_no_older_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            generated = root / "TengChou.ufo"
            generated.mkdir()
            (generated / "metainfo.plist").write_bytes(b"new")
            dest = root / "kept"
            dest.mkdir()
            (dest / "tengchou.json").write_text("old")
            ufo_guard.keep(generated, root / "tengchou.json", dest)
            self.assertFalse((dest / "tengchou.json").exists())
            self.assertTrue((dest / "TengChou.ufo" / "metainfo.plist").is_file())


if __name__ == "__main__":
    unittest.main()

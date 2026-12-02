# Copyright (c) 2026 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1
"""Checks for the isolated renderer diagnostic."""

import builtins
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import python315_diagnostic as diagnostic


class ImportTraceTest(unittest.TestCase):
    def test_failed_import_is_recorded_without_recursive_formatting(self):
        original_import = builtins.__import__

        def missing_import(_out):
            __import__("veldikko_missing_trace_test")

        def formatting_imports():
            __import__("veldikko_missing_format_test")

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            with patch.object(diagnostic, "render", missing_import), patch.object(
                diagnostic.traceback, "format_exc", formatting_imports
            ):
                with self.assertRaisesRegex(ModuleNotFoundError, "veldikko_missing_trace_test"):
                    diagnostic.trace_render(out)
            events = json.loads((out / "import-trace.json").read_text())

        self.assertIs(builtins.__import__, original_import)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["name"], "veldikko_missing_trace_test")
        self.assertEqual(events[0]["error_type"], "ModuleNotFoundError")
        self.assertTrue(events[0]["traceback"])


if __name__ == "__main__":
    unittest.main()

# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Checks for the isolated renderer diagnostic."""

import builtins
import json
import sys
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
        self.assertEqual([event["event"] for event in events],
                         ["before-render-state", "first-import-error-state", "finder-comparison", "import-error"])
        for event in events[:2]:
            state = event["state"]
            self.assertIn("pil_path", state)
            self.assertIn("pil_spec", state)
            self.assertIn("meta_path", state)
            self.assertIn("path_hooks", state)
            self.assertIn("path_importer_cache", state)
            self.assertIn("pil_filesystem", state)
        self.assertIn("finders", events[-2])
        self.assertEqual(events[-1]["name"], "veldikko_missing_trace_test")
        self.assertEqual(events[-1]["error_type"], "ModuleNotFoundError")
        self.assertTrue(events[-1]["traceback"])

    def test_traced_render_records_drawing_boundaries_and_restores_hooks(self):
        original_snapshot, original_sheet = diagnostic.snapshot, diagnostic.specimens.sheet

        def fake_render(out):
            diagnostic.snapshot()
            diagnostic.specimens.sheet(out / "sheet.png")

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            with patch.object(diagnostic, "render", fake_render), patch.object(
                diagnostic, "snapshot", return_value=[]
            ) as snapshot, patch.object(diagnostic.specimens, "sheet") as sheet:
                diagnostic.trace_render(out)
                self.assertIs(diagnostic.snapshot, snapshot)
                self.assertIs(diagnostic.specimens.sheet, sheet)
            events = json.loads((out / "import-trace.json").read_text())

        self.assertIs(diagnostic.snapshot, original_snapshot)
        self.assertIs(diagnostic.specimens.sheet, original_sheet)
        self.assertEqual([event["event"] for event in events],
                         ["before-render-state", "after-snapshot-state", "after-sheet-state"])

    def test_boundary_trace_records_transition_and_restores_functions(self):
        available = [True]
        original_outline = diagnostic.strokes.outline
        original_contours = diagnostic.strokes.contours
        original_draw = diagnostic.specimens.draw_path

        class Finder:
            def __init__(self, *_args):
                pass

            def find_spec(self, _name):
                return type("Spec", (), {"origin": "plugin.py"})() if available[0] else None

        def outline(*_args):
            available[0] = False
            return "path"

        def sheet(_path):
            diagnostic.strokes.outline(["stroke"])

        with tempfile.TemporaryDirectory() as directory, patch.object(
            diagnostic.importlib.machinery, "FileFinder", Finder
        ), patch.object(diagnostic, "snapshot", return_value=[]), patch.object(
            diagnostic.strokes, "outline", outline
        ), patch.object(diagnostic.specimens, "sheet", sheet):
            diagnostic.trace_boundaries(Path(directory))
            evidence = json.loads((Path(directory) / "boundary-trace.json").read_text())
            self.assertIs(diagnostic.strokes.outline, outline)
        self.assertIs(diagnostic.strokes.outline, original_outline)
        self.assertIs(diagnostic.strokes.contours, original_contours)
        self.assertIs(diagnostic.specimens.draw_path, original_draw)
        self.assertTrue(evidence["events"][0]["available"])
        failure = evidence["events"][1]
        self.assertEqual((failure["where"], failure["function"], failure["call"]),
                         ("after", "outline", 1))

    def test_drawing_probe_stops_before_save_and_restores_method(self):
        original_save = diagnostic.Image.Image.save

        def fake_sheet(path):
            diagnostic.Image.Image.save(None, path)

        with tempfile.TemporaryDirectory() as directory, patch.object(
            diagnostic, "snapshot", return_value=[]
        ), patch.object(diagnostic.specimens, "sheet", fake_sheet), patch.object(
            diagnostic.importlib, "import_module"
        ) as import_module:
            diagnostic.probe_stage("drawing", Path(directory))
            import_module.assert_called_once_with("PIL.PngImagePlugin")
        self.assertIs(diagnostic.Image.Image.save, original_save)

    def test_target_outline_captures_tracks_and_identifies_polys_transition(self):
        available = [True]
        original_polys = diagnostic.strokes._polys
        track = diagnostic.strokes.Track(1, 2, 3)

        class Finder:
            def __init__(self, *_args):
                pass

            def find_spec(self, _name):
                return type("Spec", (), {"origin": "plugin.py"})() if available[0] else None

        def polys(_hulls):
            available[0] = False

        def outline(_tracks, _style):
            diagnostic.strokes._polys([])

        def sheet(_path):
            diagnostic.strokes.outline([track], diagnostic.strokes.HAND)

        with tempfile.TemporaryDirectory() as directory, patch.object(
            diagnostic.importlib.machinery, "FileFinder", Finder
        ), patch.object(diagnostic, "snapshot", return_value=[]), patch.object(
            diagnostic.strokes, "outline", outline
        ), patch.object(diagnostic.strokes, "_polys", polys), patch.object(
            diagnostic.specimens, "sheet", sheet
        ):
            diagnostic.trace_boundaries(Path(directory), target_outline=1)
            evidence = json.loads((Path(directory) / "boundary-trace.json").read_text())
            self.assertIs(diagnostic.strokes._polys, polys)
        self.assertIs(diagnostic.strokes._polys, original_polys)
        target = next(event for event in evidence["events"] if event["event"] == "target-outline")
        self.assertEqual(target["tracks"], [[[1, 2, 3]]])
        self.assertEqual(target["style"]["name"], diagnostic.strokes.HAND.name)
        failure = next(event for event in evidence["events"] if event["event"] == "first-unavailable")
        self.assertEqual((failure["where"], failure["function"]), ("after", "_polys"))

    def test_target_outline_records_simplify_exception_and_restores_tracing(self):
        available = [True]
        previous_trace = sys.gettrace()
        track = diagnostic.strokes.Track(1, 2, 3)

        class Finder:
            def __init__(self, *_args):
                pass

            def find_spec(self, _name):
                return type("Spec", (), {"origin": "plugin.py"})() if available[0] else None

        class FakePath:
            def simplify(self, **_kwargs):
                available[0] = False
                raise ValueError("probe")

        def outline(_tracks, _style):
            path = diagnostic.strokes._polys([])
            try:
                path.simplify(fix_winding=True)
            except ValueError:
                return path

        def sheet(_path):
            diagnostic.strokes.outline([track], diagnostic.strokes.HAND)

        with tempfile.TemporaryDirectory() as directory, patch.object(
            diagnostic.importlib.machinery, "FileFinder", Finder
        ), patch.object(diagnostic, "snapshot", return_value=[]), patch.object(
            diagnostic.strokes, "outline", outline
        ), patch.object(diagnostic.strokes, "_polys", return_value=FakePath()), patch.object(
            diagnostic.specimens, "sheet", sheet
        ):
            diagnostic.trace_boundaries(Path(directory), target_outline=1)
            evidence = json.loads((Path(directory) / "boundary-trace.json").read_text())
        self.assertIs(sys.gettrace(), previous_trace)
        failure = next(event for event in evidence["events"] if event["event"] == "first-unavailable")
        self.assertEqual((failure["where"], failure["function"]), ("exception", "outline-step"))
        self.assertTrue(any(event.get("exception_type") == "ValueError" for event in evidence["events"]))

    def test_simplify_probe_records_the_finder_transition(self):
        available = [True]

        class Finder:
            def __init__(self, *_args):
                pass

            def find_spec(self, _name):
                return type("Spec", (), {"origin": "plugin.py"})() if available[0] else None

        class FakePath:
            def simplify(self, **kwargs):
                self.kwargs = kwargs
                available[0] = False

        path = FakePath()
        with tempfile.TemporaryDirectory() as directory, patch.object(
            diagnostic.importlib.machinery, "FileFinder", Finder
        ), patch.object(diagnostic.strokes, "_polys", return_value=path) as polys:
            out = Path(directory)
            source = out / "hulls.json"
            source.write_text("[[[0, 0], [1, 0], [0, 1]]]\n")
            diagnostic.probe_simplify(out, source)
            evidence = json.loads((out / "simplify-probe.json").read_text())
        self.assertEqual(evidence["hull_count"], 1)
        self.assertEqual(evidence["simplify_result"]["status"], "returned")
        self.assertEqual(evidence["before_simplify"][0]["origin"], "plugin.py")
        self.assertIsNone(evidence["after_simplify"][0]["origin"])
        self.assertEqual(path.kwargs, {"fix_winding": True})
        polys.assert_called_once()

    def test_reduced_probe_records_prefix_and_finder_details(self):
        available = [True]

        class Finder:
            def __init__(self, *_args):
                pass

            def find_spec(self, _name):
                return type("Spec", (), {"origin": "plugin.py"})() if available[0] else None

        class FakePath:
            def simplify(self, **_kwargs):
                available[0] = False

        with tempfile.TemporaryDirectory() as directory, patch.object(
            diagnostic.importlib.machinery, "FileFinder", Finder
        ), patch.object(diagnostic.strokes, "_polys", return_value=FakePath()) as polys, patch.object(
            diagnostic, "finder_details", side_effect=lambda: [{"available": available[0]}]
        ):
            out = Path(directory)
            source = out / "hulls.json"
            hulls = [[[0, 0], [1, 0], [0, 1]], [[2, 2], [3, 2], [2, 3]]]
            source.write_text(json.dumps(hulls))
            diagnostic.probe_simplify(out, source, repetitions=2, hull_limit=1)
            evidence = json.loads((out / "simplify-probe.json").read_text())
        polys.assert_called_once_with(hulls[:1])
        self.assertEqual(evidence["input_hull_count"], 2)
        self.assertEqual(evidence["hull_count"], 1)
        self.assertEqual(evidence["first_missing"], {"iteration": 1, "operation": "simplification"})
        self.assertEqual(evidence["initial_finder_details"], [{"available": True}])
        self.assertEqual(evidence["missing_finder_details"], [{"available": False}])


if __name__ == "__main__":
    unittest.main()

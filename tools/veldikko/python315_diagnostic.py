# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Render repeated stroke sheets and compare their pixels across Python versions."""

import argparse
import builtins
import dataclasses
import hashlib
import json
import importlib
import importlib.machinery
from importlib._bootstrap_external import _get_supported_file_loaders
import os
import sys
import traceback
from pathlib import Path

from PIL import Image, ImageChops

import specimens
import strokes
import tests


def snapshot():
    """Capture each unit and its assembled tracks, including its length-bar choice."""
    state = []
    for name, units in tests.TESTS:
        for unit in units:
            if type(unit.bar) is not bool or bool(unit.bar) is not unit.bar:
                raise AssertionError(f"{name}: invalid length-bar value {unit.bar!r}")
            observed = []
            original = strokes.shape

            def record(sid, *args, **kwargs):
                if sid == "bar":
                    observed.append(sid)
                return original(sid, *args, **kwargs)

            try:
                strokes.shape = record
                tests._unit(unit, 0, strokes.HAND)
            finally:
                strokes.shape = original
            if len(observed) != int(unit.bar):
                raise AssertionError(f"{name}: length-bar choice disagrees with rendered shapes")
        state.append((name, [dataclasses.asdict(unit) for unit in units], repr(tests.assemble(units, strokes.HAND))))
    return state


def record_registry(out, filename, failure=False):
    try:
        evidence = {
            "initialized": getattr(Image, "_initialized", None),
            "sys_path": sys.path,
            "loaded_pil_modules": sorted(name for name in sys.modules if name == "PIL" or name.startswith("PIL.")),
            "extension": dict(Image.EXTENSION),
            "save": sorted(Image.SAVE),
            "open": sorted(Image.OPEN),
            "id": list(Image.ID),
        }
        if failure:
            evidence["traceback"] = traceback.format_exc()
        (out / filename).write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    except Exception as evidence_error:
        print(f"Could not record renderer state: {evidence_error}", file=sys.stderr)


def render(out):
    out.mkdir(parents=True, exist_ok=True)
    before = snapshot()
    (out / "state-before.json").write_text(json.dumps(before, indent=2) + "\n", encoding="utf-8")
    record_registry(out, "render-before-state.json")
    for index in range(3):
        try:
            specimens.sheet(out / f"sheet-{index + 1}.png")
        except Exception:
            record_registry(out, "render-failure-state.json", failure=True)
            raise
        after = snapshot()
        (out / f"state-after-{index + 1}.json").write_text(json.dumps(after, indent=2) + "\n", encoding="utf-8")
        if after != before:
            raise AssertionError(f"unit or assembly state changed after sheet {index + 1}")
    record_registry(out, "render-after-state.json")


def trace_render(out):
    """Trace a separate renderer without initializing Pillow plugins early."""
    events = []
    original_import = builtins.__import__
    original_init, original_preinit = Image.init, Image.preinit
    original_snapshot, original_sheet = snapshot, specimens.sheet
    captured_failure = False
    capturing = False

    def object_name(value):
        kind = value if isinstance(value, type) or hasattr(value, "__qualname__") else type(value)
        return f"{getattr(kind, '__module__', '?')}.{getattr(kind, '__qualname__', '?')}"

    def import_state():
        """Read import state without importing or resolving any modules."""
        pil = sys.modules.get("PIL")
        spec = getattr(pil, "__spec__", None)
        paths = list(getattr(pil, "__path__", ()))
        locations = []
        for path in paths:
            entry = {"path": path}
            try:
                entry["directory_exists"] = os.path.isdir(path)
                entry["png_plugin_exists"] = os.path.isfile(os.path.join(path, "PngImagePlugin.py"))
            except Exception as error:
                entry["error"] = f"{type(error).__name__}: {error}"
            locations.append(entry)
        return {
            "pil_path": paths,
            "pil_spec": {
                "name": getattr(spec, "name", None),
                "origin": getattr(spec, "origin", None),
                "loader": object_name(getattr(spec, "loader", None)),
                "submodule_search_locations": list(getattr(spec, "submodule_search_locations", ()) or ()),
            },
            "sys_path": list(sys.path),
            "meta_path": [object_name(item) for item in sys.meta_path],
            "path_hooks": [object_name(item) for item in sys.path_hooks],
            "path_importer_cache": {str(key): object_name(value) for key, value in sys.path_importer_cache.copy().items()},
            "pil_filesystem": locations,
        }

    def capture_state(event):
        nonlocal capturing
        if capturing:
            return
        capturing = True
        try:
            record(event, state=import_state())
        except Exception:
            record(event, state_error="Could not capture import state")
        finally:
            capturing = False

    def record(event, **details):
        try:
            events.append({"event": event, "initialized": getattr(Image, "_initialized", None),
                           "extensions": len(Image.EXTENSION), "save": len(Image.SAVE), **details})
        except Exception:
            pass

    def finder_evidence():
        """Compare cached and fresh finders after a failed Pillow import."""
        pil = sys.modules.get("PIL")
        results = []
        for path in getattr(pil, "__path__", ()):
            entry = {"path": path}
            try:
                cached = sys.path_importer_cache.get(path)
                entry["cached_type"] = object_name(cached)
                entry["cached_spec"] = repr(cached.find_spec("PIL.PngImagePlugin")) if cached else None
                # Construct a new finder using the same standard loader definitions.
                fresh = importlib.machinery.FileFinder(path, *_get_supported_file_loaders())
                entry["fresh_spec"] = repr(fresh.find_spec("PIL.PngImagePlugin"))
            except Exception as error:
                entry["error"] = f"{type(error).__name__}: {error}"
            results.append(entry)
        return results

    def traced_import(name, globals=None, locals=None, fromlist=(), level=0):
        nonlocal captured_failure
        try:
            return original_import(name, globals, locals, fromlist, level)
        except ImportError as error:
            if not captured_failure and not capturing:
                captured_failure = True
                capture_state("first-import-error-state")
                record("finder-comparison", finders=finder_evidence())
            # Formatting a traceback may itself import modules; capture frames
            # directly while the import hook is active.
            try:
                frames = []
                frame = error.__traceback__
                while frame is not None:
                    code = frame.tb_frame.f_code
                    frames.append({"file": code.co_filename, "line": frame.tb_lineno, "function": code.co_name})
                    frame = frame.tb_next
                record("import-error", name=name, fromlist=list(fromlist or ()), level=level,
                       error_type=type(error).__name__, error=str(error), traceback=frames)
            except Exception:
                pass
            raise

    def trace_initialization(name, function):
        def wrapped(*args, **kwargs):
            record(name + "-enter")
            try:
                result = function(*args, **kwargs)
            except BaseException:
                record(name + "-error", traceback=traceback.format_exc())
                raise
            record(name + "-return", result=repr(result))
            return result
        return wrapped

    def traced_snapshot():
        result = original_snapshot()
        capture_state("after-snapshot-state")
        return result

    def traced_sheet(*args, **kwargs):
        result = original_sheet(*args, **kwargs)
        capture_state("after-sheet-state")
        return result

    try:
        builtins.__import__ = traced_import
        Image.init = trace_initialization("init", original_init)
        Image.preinit = trace_initialization("preinit", original_preinit)
        globals()["snapshot"] = traced_snapshot
        specimens.sheet = traced_sheet
        capture_state("before-render-state")
        render(out)
    finally:
        builtins.__import__ = original_import
        Image.init, Image.preinit = original_init, original_preinit
        globals()["snapshot"] = original_snapshot
        specimens.sheet = original_sheet
        try:
            out.mkdir(parents=True, exist_ok=True)
            (out / "import-trace.json").write_text(json.dumps(events, indent=2) + "\n", encoding="utf-8")
        except Exception as error:
            print(f"Could not record import trace: {error}", file=sys.stderr)




def trace_boundaries(out, target_outline=308):
    """Locate the first PNG finder transition in a separate instrumented render."""
    out.mkdir(parents=True, exist_ok=True)
    original = {"outline": strokes.outline, "contours": strokes.contours, "_polys": strokes._polys,
                "draw_path": specimens.draw_path}
    counts = {name: 0 for name in original}
    stack = []
    events = []
    lost = False
    checks = 0
    polygon_complete = False
    captured_hulls = False

    def value_summary(value):
        if value is None or isinstance(value, (bool, int, float, str)):
            return value if not isinstance(value, str) else value[:120]
        result = {"type": f"{type(value).__module__}.{type(value).__qualname__}"}
        if isinstance(value, (list, tuple, dict)):
            result["length"] = len(value)
        return result

    def check(where, name=None, args=(), kwargs=None):
        nonlocal lost, checks
        if lost:
            return
        checks += 1
        if checks > 10000:
            lost = True
            events.append({"event": "check-limit", "limit": 10000})
            return
        try:
            pil = sys.modules["PIL"]
            paths = list(pil.__path__)
            specs = []
            for path in paths:
                finder = importlib.machinery.FileFinder(path, *_get_supported_file_loaders())
                spec = finder.find_spec("PIL.PngImagePlugin")
                specs.append({"path": path, "origin": getattr(spec, "origin", None)})
            available = any(item["origin"] for item in specs)
            if checks == 1:
                events.append({"event": "initial", "available": available, "finders": specs,
                               "loaded_pil_modules": sorted(n for n in sys.modules if n.startswith("PIL.")),
                               "image_initialized": getattr(Image, "_initialized", None)})
            if not available:
                lost = True
                frames = []
                frame = sys._getframe(1)
                while frame is not None and len(frames) < 12:
                    frames.append({"file": frame.f_code.co_filename, "line": frame.f_lineno,
                                   "function": frame.f_code.co_name})
                    frame = frame.f_back
                events.append({"event": "first-unavailable", "frames": frames, "where": where,
                               "function": name, "call": counts.get(name),
                               "stack": list(stack), "args": [value_summary(v) for v in args],
                               "kwargs": {str(k): value_summary(v) for k, v in (kwargs or {}).items()},
                               "finders": specs,
                               "loaded_pil_modules": sorted(n for n in sys.modules if n.startswith("PIL.")),
                               "image_initialized": getattr(Image, "_initialized", None)})
        except Exception as error:
            lost = True
            events.append({"event": "probe-error", "where": where,
                           "error": f"{type(error).__name__}: {error}"})

    def trace_outline(frame, event, arg):
        if frame.f_code is not original["outline"].__code__:
            return None
        if polygon_complete and not lost and event in ("line", "exception", "return"):
            detail = {"event": "target-outline-step", "phase": event, "line": frame.f_lineno}
            if event == "exception":
                detail["exception_type"] = arg[0].__name__
            events.append(detail)
            check(event, "outline-step")
        return trace_outline

    def wrap(name):
        def traced(*args, **kwargs):
            nonlocal polygon_complete, captured_hulls
            counts[name] += 1
            stack.append({"function": name, "call": counts[name]})
            previous_trace = None
            tracing_target = name == "outline" and counts[name] == target_outline
            try:
                target = any(frame["function"] == "outline" and frame["call"] == target_outline for frame in stack)
                if tracing_target:
                    polygon_complete = False
                    try:
                        style = args[1] if len(args) > 1 else kwargs.get("style", strokes.HAND)
                        events.append({"event": "target-outline", "call": target_outline,
                                       "tracks": [track.samples for track in args[0]],
                                       "style": dataclasses.asdict(style)})
                    except Exception as error:
                        events.append({"event": "target-capture-error", "error": f"{type(error).__name__}: {error}"})
                if name != "_polys" or target:
                    check("before", name, args, kwargs)
                if name == "_polys" and target and not captured_hulls:
                    captured_hulls = True
                    try:
                        (out / "target-hulls.json").write_text(json.dumps(args[0]) + "\n", encoding="utf-8")
                        events.append({"event": "target-hulls-captured", "count": len(args[0])})
                    except Exception as error:
                        events.append({"event": "target-hulls-error", "error": f"{type(error).__name__}: {error}"})
                if tracing_target:
                    previous_trace = sys.gettrace()
                    sys.settrace(trace_outline)
                result = original[name](*args, **kwargs)
                if name != "_polys" or target:
                    check("after", name, args, kwargs)
                if name == "_polys" and target:
                    polygon_complete = True
                return result
            finally:
                if tracing_target:
                    sys.settrace(previous_trace)
                stack.pop()
        return traced

    try:
        strokes.outline = wrap("outline")
        strokes.contours = wrap("contours")
        strokes._polys = wrap("_polys")
        specimens.draw_path = wrap("draw_path")
        snapshot()
        check("before-drawing")
        specimens.sheet(out / "boundary-sheet.png")
    finally:
        strokes.outline = original["outline"]
        strokes.contours = original["contours"]
        strokes._polys = original["_polys"]
        specimens.draw_path = original["draw_path"]
        try:
            (out / "boundary-trace.json").write_text(json.dumps({"events": events, "counts": counts}, indent=2) + "\n", encoding="utf-8")
        except Exception as error:
            print(f"Could not record boundary trace: {error}", file=sys.stderr)


def finder_details():
    """Record the inputs and cache of a fresh finder without loading a plugin."""
    entries = []
    for path in sys.modules["PIL"].__path__:
        finder = importlib.machinery.FileFinder(path, *_get_supported_file_loaders())
        spec = finder.find_spec("PIL.PngImagePlugin")
        candidate = os.path.join(path, "PngImagePlugin.py")
        listing = os.listdir(path)
        try:
            stat = os.stat(candidate)
            candidate_stat = {"mode": stat.st_mode, "size": stat.st_size, "inode": stat.st_ino}
        except OSError as error:
            candidate_stat = {"error": f"{type(error).__name__}: {error}"}
        entries.append({
            "path": path,
            "origin": getattr(spec, "origin", None),
            "candidate_is_file": os.path.isfile(candidate),
            "candidate_stat": candidate_stat,
            "candidate_in_listing": "PngImagePlugin.py" in listing,
            "listing_count": len(listing),
            "png_entries": sorted(name for name in listing if "png" in name.lower()),
            "finder_path_cache_contains_candidate": "PngImagePlugin.py" in getattr(finder, "_path_cache", ()),
            "finder_loaders": [(suffix, getattr(loader, "__name__", repr(loader)))
                               for suffix, loader in getattr(finder, "_loaders", ())],
            "source_suffixes": list(importlib.machinery.SOURCE_SUFFIXES),
        })
    return entries


def probe_drawing_boundary(out, target_outline=308, details=False):
    """Run the drawing sequence through the selected outline in a fresh process."""
    out.mkdir(parents=True, exist_ok=True)
    original = strokes.outline
    evidence = {"target_outline": target_outline, "outlines": 0}

    class BoundaryReached(Exception):
        pass

    def finder_state():
        return [getattr(importlib.machinery.FileFinder(path, *_get_supported_file_loaders())
                        .find_spec("PIL.PngImagePlugin"), "origin", None)
                for path in sys.modules["PIL"].__path__]

    def bounded_outline(*args, **kwargs):
        evidence["outlines"] += 1
        if evidence["outlines"] == target_outline:
            evidence["before_outline"] = finder_state()
            if details:
                evidence["before_details"] = finder_details()
        result = original(*args, **kwargs)
        if evidence["outlines"] == target_outline:
            evidence["after_outline"] = finder_state()
            if details:
                evidence["after_details"] = finder_details()
            raise BoundaryReached
        return result

    try:
        strokes.outline = bounded_outline
        snapshot()
        try:
            specimens.sheet(out / "boundary-sheet.png")
        except BoundaryReached:
            evidence["boundary_reached"] = True
        else:
            raise RuntimeError("drawing finished before the target outline")
    finally:
        strokes.outline = original
        filename = "finder-details-probe.json" if details else "drawing-boundary-probe.json"
        (out / filename).write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(evidence, indent=2))


def probe_simplify(out, input_file, repetitions=1, hull_limit=None):
    """Check finder availability around one captured path in a fresh process."""
    out.mkdir(parents=True, exist_ok=True)
    raw = input_file.read_bytes()
    hulls = json.loads(raw)
    if not isinstance(hulls, list) or not 0 < len(hulls) <= 100000:
        raise ValueError("captured hulls must be a nonempty list of at most 100000 polygons")
    original_hull_count = len(hulls)
    if hull_limit is not None:
        hulls = hulls[:hull_limit]

    def finder_state():
        result = []
        paths = list(sys.modules["PIL"].__path__)
        if not paths:
            raise RuntimeError("Pillow has no package path to inspect")
        for path in paths:
            finder = importlib.machinery.FileFinder(path, *_get_supported_file_loaders())
            spec = finder.find_spec("PIL.PngImagePlugin")
            result.append({"path": path, "origin": getattr(spec, "origin", None)})
        return result

    evidence = {"input_sha256": hashlib.sha256(raw).hexdigest(), "input_hull_count": original_hull_count,
                "hull_count": len(hulls)}
    completed = 0
    try:
        evidence["before_path"] = finder_state()
        if hull_limit is not None:
            evidence["initial_finder_details"] = finder_details()
        for iteration in range(1, repetitions + 1):
            path = strokes._polys(hulls)
            evidence["before_simplify"] = finder_state()
            if any(item["origin"] is None for item in evidence["before_simplify"]):
                evidence["first_missing"] = {"iteration": iteration, "operation": "path construction"}
                if hull_limit is not None:
                    evidence["missing_finder_details"] = finder_details()
                break
            try:
                path.simplify(fix_winding=True)
            except Exception as error:
                evidence["simplify_result"] = {"status": "exception", "iteration": iteration, "type": type(error).__name__, "message": str(error)}
                evidence["after_simplify"] = finder_state()
                raise
            completed += 1
            evidence["after_simplify"] = finder_state()
            if any(item["origin"] is None for item in evidence["after_simplify"]):
                evidence["first_missing"] = {"iteration": iteration, "operation": "simplification"}
                if hull_limit is not None:
                    evidence["missing_finder_details"] = finder_details()
                break
        evidence["simplify_result"] = {"status": "returned", "iterations": completed}
        evidence["after_simplify"] = finder_state()
    finally:
        (out / "simplify-probe.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(evidence, indent=2))


def probe_stage(stage, out):
    """Attempt the PNG import in an isolated process after the selected stage."""
    out.mkdir(parents=True, exist_ok=True)
    if stage in ("snapshot", "drawing"):
        snapshot()
    if stage == "drawing":
        class BeforeSave(Exception):
            pass

        original_save = Image.Image.save

        def stop_before_save(*args, **kwargs):
            raise BeforeSave()

        try:
            Image.Image.save = stop_before_save
            try:
                specimens.sheet(out / "stage-probe.png")
            except BeforeSave:
                pass
            else:
                raise RuntimeError("drawing completed without reaching image save")
        finally:
            Image.Image.save = original_save
    importlib.import_module("PIL.PngImagePlugin")
    print(f"PNG plugin import succeeded after {stage}")


def compare(root):
    paths = [(label, root / label / f"sheet-{index}.png") for label in ("python313", "python3150", "python3152") for index in range(1, 4)]
    missing = [str(path) for _, path in paths if not path.is_file()]
    if missing:
        print("missing rendered sheets: " + ", ".join(missing))
    failed = bool(missing)
    if not paths[0][1].is_file():
        raise SystemExit("the Python 3.13 control is missing")
    with Image.open(paths[0][1]) as baseline:
        baseline.load()
        for label, path in paths[1:]:
            if not path.is_file():
                continue
            with Image.open(path) as image:
                image.load()
                if image.size != baseline.size or image.mode != baseline.mode:
                    print(f"{path}: image dimensions or mode differ")
                    failed = True
                    continue
                diff = ImageChops.difference(baseline.convert("RGBA"), image.convert("RGBA"))
                bands = diff.split()
                if any(band.getbbox() is not None for band in bands):
                    target = root / f"diff-{label}-{path.stem}.png"
                    visible = bands[0]
                    for band in bands[1:]:
                        visible = ImageChops.lighter(visible, band)
                    visible.save(target)
                    print(f"{path}: pixels differ; saved {target}")
                    failed = True
    if failed:
        raise SystemExit(1)
    print("Every stroke sheet matches the Python 3.13 control pixel for pixel")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("render", "trace-render", "trace-boundaries", "compare", "probe-import", "probe-snapshot", "probe-drawing", "probe-simplify", "probe-drawing-boundary", "probe-finder-details"), help="render sheets, probe the renderer, or compare recorded sheets")
    parser.add_argument("output", type=Path, help="evidence directory for the selected operation")
    parser.add_argument("--input", type=Path, help="captured hulls for the simplify probe")
    parser.add_argument("--repetitions", type=int, default=1, help="number of fresh path simplifications to probe (1–512)")
    parser.add_argument("--hull-limit", type=int, help="probe only the first N captured hulls (1–100000)")
    args = parser.parse_args()
    if args.operation == "render":
        render(args.output)
    elif args.operation == "trace-render":
        trace_render(args.output)
    elif args.operation == "trace-boundaries":
        trace_boundaries(args.output)
    elif args.operation == "probe-drawing-boundary":
        probe_drawing_boundary(args.output)
    elif args.operation == "probe-finder-details":
        probe_drawing_boundary(args.output, details=True)
    elif args.operation == "probe-simplify":
        if args.input is None:
            parser.error("probe-simplify requires --input")
        if not 1 <= args.repetitions <= 512:
            parser.error("--repetitions must be between 1 and 512")
        if args.hull_limit is not None and not 1 <= args.hull_limit <= 100000:
            parser.error("--hull-limit must be between 1 and 100000")
        probe_simplify(args.output, args.input, args.repetitions, args.hull_limit)
    elif args.operation.startswith("probe-"):
        probe_stage(args.operation.removeprefix("probe-"), args.output)
    else:
        compare(args.output)


if __name__ == "__main__":
    main()

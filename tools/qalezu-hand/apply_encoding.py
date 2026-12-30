# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Write what sources/QalezuHand.ufo derives from tools/qalezu-hand/encoding.json.

    .venv/bin/python tools/qalezu-hand/apply_encoding.py [--check]

These follow from the encoding, and nothing else in the UFO is touched, so no drawn
outline changes: each glyph's <unicode> lines; one composite ``<sign>.dbl`` per
doubled consonant, the sign with the ``doubling`` component set at the sign's
``doubling`` anchor; one composite ``<sign>.catch`` and ``<sign>.dbl.catch`` per
consonant, the sign or doubled sign with the ``catchdots`` component set at the
sign's ``catch`` anchor, each a form of the encoding's ``forms`` with no code point
of its own; the ``rlig`` substitution that draws the catch and the sign after it as
that form, read in visual order; the two empty glyphs that default-ignorable characters map to with their
``ccmp`` substitution; and the code points of ``notdef.box``, which are every code
point of the ranges in tools/notdef_box.py that the encoding leaves free. The box
glyph itself comes from tools/apply_notdef_box.py.

--check reports a disagreement and writes nothing.
"""

import json
import plistlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import notdef_box  # noqa: E402

UFO = ROOT / "sources" / "QalezuHand.ufo"
GLYPHS = UFO / "glyphs"
ENCODING = Path(__file__).resolve().parent / "encoding.json"

HEADER = """<?xml version='1.0' encoding='UTF-8'?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
"""

FEATURES = """languagesystem DFLT dflt;

# HarfBuzz replaces a default-ignorable character the font maps directly with
# the space glyph. A glyph that a lookup substitutes is left alone, so each
# ignorable is substituted once, to a second empty glyph.
feature ccmp {{
  sub {ignorable} by {substitute};
}} ccmp;

# A catch before a sign, or before a doubled sign, is drawn as one form: three
# reed dabs over the sign. HarfBuzz shapes these code points in visual order,
# because they belong to no script, so the catch stands after its sign in the run.
feature rlig {{
{fusion}}} rlig;
"""


def load():
    enc = json.loads(ENCODING.read_text(encoding="utf-8"))
    unicodes = {g["glyph"]: [int(g["codepoint"][2:], 16)] for g in enc["glyphs"]}
    unicodes[enc["space"]["glyph"]] = [int(enc["space"]["codepoint"][2:], 16)]
    ign = enc["ignorables"]
    unicodes[ign["glyph"]] = [int(c[2:], 16) for c in ign["codepoints"]]
    unicodes[ign["substitute"]] = []
    taken = {cp for cps in unicodes.values() for cp in cps}
    unicodes[notdef_box.BOX] = [cp for cp in notdef_box.codepoints() if cp not in taken]
    doubled = {g["glyph"]: g["base"] for g in enc["glyphs"] if g["kind"] == "doubled"}
    before = {f["glyph"]: f["base"] for f in enc["forms"]}
    return enc, unicodes, doubled, before


def with_unicodes(text: str, cps: list[int]) -> str:
    stripped = re.sub(r"[ \t]*<unicode hex=\"[0-9A-Fa-f]+\"/>\n", "", text)
    lines = "".join(f'  <unicode hex="{cp:04X}"/>\n' for cp in cps)
    if not lines:
        return stripped
    m = re.search(r"  <advance [^>]*/>\n", stripped) or re.search(r"<glyph [^>]*>\n", stripped)
    return stripped[: m.end()] + lines + stripped[m.end():]


def plist_text(value) -> str:
    body = plistlib.dumps(value, sort_keys=False).decode("utf-8")
    body = body.split("<plist", 1)[1]
    body = re.sub(r"^(\t*)(?=<)", lambda m: "  " * (len(m.group(1)) + 1), "<plist" + body, flags=re.M)
    body = body.replace('  <plist version="1.0">', '<plist version="1.0">').replace("  </plist>", "</plist>")
    return HEADER + body


def anchor_and_width(name: str, anchor: str) -> tuple[tuple[str, str], str]:
    text = (GLYPHS / f"{name}.glif").read_text(encoding="utf-8")
    a = re.search(rf'<anchor x="([^"]+)" y="([^"]+)" name="{anchor}"/>', text)
    w = re.search(r'<advance width="([^"]+)"/>', text)
    return (a.group(1), a.group(2)), w.group(1)


def composite(name: str, sign: str, marks: list[str], cps: list[int]) -> str:
    """The sign with each mark component set at the anchor the sign carries for it.

    The anchor of a mark component ``doubling`` is ``doubling``; of ``catchdots``,
    ``catch``. The glyph has the sign's own advance.
    """
    anchor_of = {"doubling": "doubling", "catchdots": "catch"}
    source = (GLYPHS / f"{sign}.glif").read_text(encoding="utf-8")
    parts = re.findall(r"    <component [^>]*/>\n", source) or [f'    <component base="{sign}"/>\n']
    for mark in marks:
        (ax, ay), _ = anchor_and_width(sign, anchor_of[mark])
        parts.append(f'    <component base="{mark}" xOffset="{ax}" yOffset="{ay}"/>\n')
    _, width = anchor_and_width(sign, "doubling")
    return with_unicodes(f"""<?xml version='1.0' encoding='UTF-8'?>
<glyph name="{name}" format="2">
  <advance width="{width}"/>
  <outline>
{"".join(parts)}  </outline>
</glyph>
""", cps)


def empty(name: str) -> str:
    return f"""<?xml version='1.0' encoding='UTF-8'?>
<glyph name="{name}" format="2">
  <advance width="0"/>
  <outline>
  </outline>
</glyph>
"""


def main():
    check = "--check" in sys.argv
    enc, unicodes, doubled, before = load()
    ign = enc["ignorables"]
    outputs: dict[Path, str] = {}

    empties = [ign["glyph"], ign["substitute"]]
    dbl = list(doubled) + list(before)
    for name, base in doubled.items():
        outputs[GLYPHS / f"{name}.glif"] = composite(name, base, ["doubling"], unicodes[name])
    for name, base in before.items():
        marks = ["doubling", "catchdots"] if base in doubled else ["catchdots"]
        outputs[GLYPHS / f"{name}.glif"] = composite(name, doubled.get(base, base), marks, [])
    for name in empties:
        outputs[GLYPHS / f"{name}.glif"] = with_unicodes(empty(name), unicodes[name])

    contents = plistlib.loads((GLYPHS / "contents.plist").read_bytes())
    for name in empties + dbl:
        contents[name] = f"{name}.glif"
    contents = dict(sorted(contents.items()))
    outputs[GLYPHS / "contents.plist"] = plist_text(contents)

    for name in set(contents) - set(empties) - set(dbl):
        path = GLYPHS / contents[name]
        outputs[path] = with_unicodes(path.read_text(encoding="utf-8"), unicodes.get(name, []))
    missing = set(unicodes) - set(contents)
    for name in sorted(missing):
        print(f"{UFO}: error: encoding.json names {name}, which is not a glyph")
        sys.exit(1)

    lib = plistlib.loads((UFO / "lib.plist").read_bytes())
    order = [n for n in lib["public.glyphOrder"] if n not in empties and n not in dbl] + empties + dbl
    lib["public.glyphOrder"] = order
    cats = dict(lib["public.openTypeCategories"])
    cats.update({n: "base" for n in empties + dbl})
    lib["public.openTypeCategories"] = dict(sorted(cats.items()))
    outputs[UFO / "lib.plist"] = plist_text(lib)

    catch = next(g["glyph"] for g in enc["glyphs"] if "'" in g.get("typing", []))
    fusion = "".join(f"  sub {base} {catch} by {name};\n" for name, base in before.items())
    outputs[UFO / "features.fea"] = FEATURES.format(
        ignorable=ign["glyph"], substitute=ign["substitute"], fusion=fusion
    )

    status = 0
    for path, new in outputs.items():
        old = path.read_text(encoding="utf-8") if path.exists() else None
        if new != old:
            if check:
                print(f"{path}: error: differs from what encoding.json derives")
                status = 1
            else:
                path.write_text(new, encoding="utf-8")
    sys.exit(status)


if __name__ == "__main__":
    main()

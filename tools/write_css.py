# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Write fonts.css and fonts.json for the npm package.

    .venv/bin/python tools/write_css.py

fonts.css holds one @font-face rule per built font, named from the font's own
name table (ID 16 when present, else ID 1), with relative URLs so a stylesheet
imported from node_modules or a CDN finds the files beside it. After the rules,
each family has a class, ``hl-<font>``, that sets its ``font-family``,
``font-feature-settings``, ``font-synthesis: none`` (a script face is Regular only, so
bold or italic text in it stays Regular rather than being smeared or slanted) and, for a
right-to-left family, ``direction``. A family with a required line height sets it in the class.
fonts.json states the same facts for a consumer that reads data: per family the
name, the class, the files, the direction, the OpenType features, any required line height and ``codepoints``, the table of
drawn characters and shared invisible sound codes. fonts.json is
written in the layout Prettier gives it, so formatting it changes nothing. Both files come from the one table below, so a class and its
features cannot disagree.

Each text face, a Latin face this package carries unmodified from its foundry for
setting text beside the scripts, sits in a directory of its own under ``fonts/``
with that foundry's licence. Its styles get one @font-face rule each, after the
script faces' rules, with the weight and style the font file states, and
fonts.json lists it under ``textFaces``: its name, its family, its licence file
and its styles, each with its weight, style and files. A text face has no class,
since it draws ordinary text and needs no feature or direction of its own.
"""

import json
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import codepoint_order  # noqa: E402
import shared_invisibles  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
WIDTH = 80

# The facts about each font that its file does not state, by file stem. ``features``
# are the OpenType features a run turns on. ``scriptKind`` is private coverage metadata.
# Each entry can have multiple variants (with different names, features, etc.) that share the same TTF file.
FAMILIES = {
    "KhelathiZethuGlyphs-Regular": {
        "scriptKind": "logographic",
        "slug": "khelathi-zethu-glyphs",
        "direction": "rtl",
        "features": [],
    },
    "PirzathCarved-Regular": {
        "scriptKind": "sound",
        "slug": "pirzath-carved",
        "direction": "ltr",
        "features": [],
    },
    "PirzathHand-Regular": {
        "scriptKind": "sound",
        "slug": "pirzath-hand",
        "direction": "ltr",
        "features": [],
    },
    "Merazan-Regular": {
        "scriptKind": "sound",
        "slug": "merazan",
        "lineHeight": 1.725,
        "direction": "ltr",
        "features": [],
    },
    "QalezuHand-Regular": {
        "scriptKind": "sound",
        "slug": "qalezu-hand",
        "direction": "rtl",
        "features": [],
    },
    "SemaronKuriale-Regular": {
        "scriptKind": "sound",
        "slug": "semaron-kuriale",
        "direction": "ltr",
        "features": [],
    },
    "TengChou-Regular": {
        "scriptKind": "logographic",
        "slug": "teng-chou",
        "direction": "ltr",
        "features": [],
    },
    "ChalishPilamCommon-Regular": {
        "scriptKind": "logographic",
        "slug": "chalish-pilam-common",
        "direction": "ltr",
        "features": [],
    },
    "ChalishPilamCeremonial-Regular": {
        "scriptKind": "logographic",
        "slug": "chalish-pilam-ceremonial",
        "direction": "ltr",
        "features": [],
    },
    "VedyaksharaClassical-Regular": {
        "scriptKind": "sound",
        "slug": "vedyakshara-classical",
        "direction": "ltr",
        "features": [],
    },
    "HelonikaBook-Regular": {
        "scriptKind": "sound",
        "slug": "helonika-book",
        "direction": "ltr",
        "features": [],
    },
    "Veldikko-Regular": {
        "scriptKind": "sound",
        "slug": "veldikko",
        "direction": "rtl",
        "features": [],
    },
    "ThuravarkCarved-Regular": {
        "scriptKind": "sound",
        "slug": "thuravark-carved",
        "direction": "ltr",
        "features": [],
        "variants": [
            {
                "name": "Thuravark Carved Bound",
                "slug": "thuravark-carved-bound",
                "features": ["ss01"],
            },
        ],
    },
}


# The text faces, by directory under fonts/. ``licence`` is the foundry's licence file
# in that directory; ``styles`` are the file stems it ships, each as a WOFF2 and a
# TrueType file.
TEXT_FACES = {
    "andika": {
        "licence": "OFL.txt",
        "styles": ["Andika-Regular", "Andika-Italic", "Andika-Bold", "Andika-BoldItalic"],
    },
}


def family_name(path: Path) -> str:
    names = TTFont(path)["name"]
    for name_id in (16, 1):
        record = names.getName(name_id, 3, 1, 0x409)
        if record is not None:
            return record.toUnicode()
    raise SystemExit(f"{path}: no Windows family name (ID 16 or 1)")


def font_face(ttf: Path) -> str:
    stem = ttf.stem
    return (
        "@font-face {\n"
        f'    font-family: "{family_name(ttf)}";\n'
        f'    src: url("fonts/{stem}.woff2") format("woff2"),\n'
        f'        url("fonts/{stem}.ttf") format("truetype");\n'
        "    font-display: swap;\n"
        "}\n"
    )


def text_style(ttf: Path) -> dict:
    """A text face's style as its file states it: the OS/2 weight class, and italic
    from the OS/2 selection flags."""
    os2 = TTFont(ttf)["OS/2"]
    return {
        "weight": os2.usWeightClass,
        "style": "italic" if os2.fsSelection & 1 else "normal",
    }


def text_font_faces() -> list[str]:
    rules = []
    for directory, face in TEXT_FACES.items():
        for stem in face["styles"]:
            ttf = ROOT / "fonts" / directory / f"{stem}.ttf"
            style = text_style(ttf)
            rules.append(
                "@font-face {\n"
                f'    font-family: "{family_name(ttf)}";\n'
                f'    src: url("fonts/{directory}/{stem}.woff2") format("woff2"),\n'
                f'        url("fonts/{directory}/{stem}.ttf") format("truetype");\n'
                f"    font-weight: {style['weight']};\n"
                f"    font-style: {style['style']};\n"
                "    font-display: swap;\n"
                "}\n"
            )
    return rules


def text_manifest_entries() -> list[dict]:
    entries = []
    for directory, face in TEXT_FACES.items():
        styles = []
        family = None
        for stem in face["styles"]:
            ttf = ROOT / "fonts" / directory / f"{stem}.ttf"
            name = family_name(ttf)
            if family is not None and name != family:
                raise SystemExit(f"{ttf}: family {name!r}, but {directory} is {family!r}")
            family = name
            styles.append(
                {
                    **text_style(ttf),
                    "files": {
                        "woff2": f"fonts/{directory}/{stem}.woff2",
                        "ttf": f"fonts/{directory}/{stem}.ttf",
                    },
                }
            )
        entries.append(
            {
                "name": family,
                "family": family,
                "licence": f"fonts/{directory}/{face['licence']}",
                "styles": styles,
            }
        )
    return entries


def facts(ttf: Path) -> dict:
    try:
        return FAMILIES[ttf.stem]
    except KeyError:
        raise SystemExit(f"{ttf}: no entry in FAMILIES in tools/write_css.py") from None


def class_rule(ttf: Path) -> str:
    fact = facts(ttf)
    features = ", ".join(f'"{tag}"' for tag in fact["features"]) or "normal"
    lines = [
        f".hl-{fact['slug']} {{",
        f'    font-family: "{family_name(ttf)}";',
        f"    font-feature-settings: {features};",
        "    font-synthesis: none;",
    ]
    if "lineHeight" in fact:
        lines.append(f"    line-height: {fact['lineHeight']};")
    if fact["direction"] == "rtl":
        lines.append("    direction: rtl;")
    lines.append("}")
    return "\n".join(lines) + "\n"


def manifest_entry(ttf: Path, variant: dict | None = None) -> dict:
    fact = facts(ttf)

    # For variants, use variant-specific values where provided
    if variant is not None:
        name = variant.get("name", fact.get("name", family_name(ttf)))
        slug = variant.get("slug", fact["slug"])
        features = variant.get("features", fact["features"])
    else:
        name = fact.get("name", family_name(ttf))
        slug = fact["slug"]
        features = fact["features"]

    entry = {
        "name": name,
        "family": family_name(ttf),
        "class": f"hl-{slug}",
        "files": {
            "woff2": f"fonts/{ttf.stem}.woff2",
            "ttf": f"fonts/{ttf.stem}.ttf",
        },
        "direction": fact["direction"],
        "features": features,
    }
    if "lineHeight" in fact:
        entry["lineHeight"] = fact["lineHeight"]
    entry["codepoints"] = codepoint_order.table(ttf.stem)
    if fact["scriptKind"] == "sound":
        entry["codepoints"] += shared_invisibles.sound_rows()
    return entry


def dump(value, level: int = 0, trailing: int = 0) -> str:
    """Serialize as Prettier lays JSON out: four-space indents, and an object or array
    on one line when it fits in 80 columns with its trailing comma."""
    pad = " " * (4 * level)
    inner = " " * (4 * (level + 1))
    if isinstance(value, dict):
        flat = "{ " + ", ".join(f"{json.dumps(k)}: {dump(v)}" for k, v in value.items()) + " }"
        if level > 0 and all(not isinstance(v, (dict, list)) for v in value.values()) and len(pad) + len(flat) + trailing <= WIDTH:
            return flat
        items = [f"{inner}{json.dumps(k)}: {dump(v, level + 1, 1)}" for k, v in value.items()]
        return "{\n" + ",\n".join(items) + f"\n{pad}}}"
    if isinstance(value, list):
        if all(not isinstance(v, (dict, list)) for v in value):
            return "[" + ", ".join(json.dumps(v, ensure_ascii=False) for v in value) + "]"
        items = [f"{inner}{dump(v, level + 1, 1)}" for v in value]
        return "[\n" + ",\n".join(items) + f"\n{pad}]"
    return json.dumps(value, ensure_ascii=False)


def variant_class_rule(ttf: Path, variant: dict) -> str:
    fact = facts(ttf)
    slug = variant.get("slug", fact["slug"])
    features = variant.get("features", fact["features"])
    name = family_name(ttf)
    lines = [
        f".hl-{slug} {{",
        f'    font-family: "{name}";',
    ]
    feature_str = ", ".join(f'"{tag}"' for tag in features) or "normal"
    lines.append(f"    font-feature-settings: {feature_str};")
    lines.append("    font-synthesis: none;")
    if fact["direction"] == "rtl":
        lines.append("    direction: rtl;")
    lines.append("}")
    return "\n".join(lines) + "\n"


def main() -> None:
    fonts = sorted((ROOT / "fonts").glob("*.ttf"))
    rules = "\n".join([*(font_face(ttf) for ttf in fonts), *text_font_faces()])

    # Generate class rules for main entries and variants
    class_rules = []
    for ttf in fonts:
        class_rules.append(class_rule(ttf))
        fact = facts(ttf)
        if "variants" in fact:
            for variant in fact["variants"]:
                class_rules.append(variant_class_rule(ttf, variant))
    classes = "\n".join(class_rules)

    (ROOT / "fonts.css").write_text(rules + "\n" + classes, encoding="utf-8")

    # Generate manifest entries for main entries and variants
    manifest_entries = []
    for ttf in fonts:
        manifest_entries.append(manifest_entry(ttf))
        fact = facts(ttf)
        if "variants" in fact:
            for variant in fact["variants"]:
                manifest_entries.append(manifest_entry(ttf, variant))

    manifest = {"version": 1, "families": manifest_entries, "textFaces": text_manifest_entries()}
    (ROOT / "fonts.json").write_text(dump(manifest) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

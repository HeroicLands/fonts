# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Every Tantsou root with a native writing names the character that writes it.

    python tools/teng-chou/lexicon_check.py
    python tools/teng-chou/lexicon_check.py --thalorna ~/dev/HeroicLands/thalorna

``lexicon_forms.json`` maps a code point to the form of the Tantsou root written
there, one pair per root with a native writing. The check asserts that every pair
names the character at that code point in ``characters.py``, and that the table
holds each code point and each form once. With ``--thalorna <checkout>`` it also
reads the lexicon at that checkout's ``origin/main`` and asserts the table equals
the forms the lexicon gives; with ``--thalorna <checkout> --write`` it rewrites
the table from the lexicon.

The one character with no lexicon root is ``wuo`` (U+F1024), the Jurthati warrior
character; it is the only character below the tally absent from the table.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import characters  # noqa: E402

TABLE = HERE / "lexicon_forms.json"
LEXICON = "assets/content/Skills/Languages/Tantsou_Language.md"
ENCODING = "tanttengchouenc"
FIRST, LAST = 0xF1000, 0xF1FFF
UNROOTED = {"U+F1024": "wuo"}
TALLY, AFTER_TALLY = 0xF10D5, 0xF10DA


def codepoint(index: int) -> int:
    """The code point of the character at ``index`` in ``characters.py``: the tally's five stages stand between."""
    return FIRST + index if FIRST + index < TALLY else AFTER_TALLY + index - (TALLY - FIRST)


def lexicon_forms(checkout: Path) -> dict[str, str]:
    """The ``{code point: form}`` pairs of every Tantsou root written in Teng Chou characters."""
    text = subprocess.run(["git", "-C", str(checkout), "show", f"origin/main:{LEXICON}"],
                          check=True, capture_output=True, text=True).stdout
    front = yaml.safe_load(text.split("---\n")[1])
    pairs: dict[str, str] = {}
    for word in front["data"]["words"]:
        for writing in word.get("native") or []:
            if writing.get("enc") != ENCODING:
                continue
            for ch in writing["text"]:
                if FIRST <= ord(ch) <= LAST:
                    pairs[f"U+{ord(ch):X}"] = word["form"]
    return dict(sorted(pairs.items()))


def check_table(pairs: dict[str, str]) -> list[str]:
    problems = []
    names = {f"U+{codepoint(i):X}": c.morpheme for i, c in enumerate(characters.CHARACTERS)}
    for cp, form in pairs.items():
        if names.get(cp) != form:
            problems.append(f"{TABLE.name}: error: {cp} is the lexicon root {form}, the character there is {names.get(cp)}")
    if len(set(pairs.values())) != len(pairs):
        problems.append(f"{TABLE.name}: error: a form stands at two code points")
    unrooted = {cp: n for cp, n in names.items() if cp not in pairs and cp < f"U+{0xF10D5:X}"}
    if unrooted != UNROOTED:
        problems.append(f"{TABLE.name}: error: characters without a lexicon root are {unrooted}, not {UNROOTED}")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--thalorna", type=Path, help="a thalorna checkout whose origin/main holds the lexicon")
    ap.add_argument("--write", action="store_true", help="rewrite the table from the lexicon")
    a = ap.parse_args()
    if a.thalorna and a.write:
        TABLE.write_text(json.dumps(lexicon_forms(a.thalorna), indent=4, ensure_ascii=False) + "\n", encoding="utf-8")
    pairs = json.loads(TABLE.read_text(encoding="utf-8"))
    problems = check_table(pairs)
    if a.thalorna:
        live = lexicon_forms(a.thalorna)
        if live != pairs:
            problems.append(f"{TABLE.name}: error: the table differs from the lexicon at {a.thalorna}")
    for p in problems:
        print(p, file=sys.stderr)
    if problems:
        return 1
    print(f"lexicon: {len(pairs)} roots name the characters that write them")
    return 0


if __name__ == "__main__":
    sys.exit(main())

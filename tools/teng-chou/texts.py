# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Sample passages for the Teng Chou specimens and the spacing guard, written in the
lexicons' words.

A Tantsou line is its morphemes, each one character, subject, object and verb in
that order. A Jurthati line takes the character for each content word, by its
meaning, and writes its particles and verb endings in the syllabary: a token
``=ku`` is a sign, any other a character. ``text(line)`` gives the code points.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import codepoint_order  # noqa: E402

# The emperor sees the record of heaven. The people go along the road. Snow on the
# mountain; the water freezes. The master scholar speaks of lore. The warrior has a
# blade in hand. The mother loves the child. The bright moon of the first year.
# The bird of heaven rises. I see the sun. You love good work. The mother and the
# child have a thought inside the house. The emperor sees that long name. I have a
# thought of long time. I decide toward the house (jyau ra, intention-set). Modifiers
# precede their nouns and a relation word follows what it relates. Each of the six
# lines before the last sets new content roots and grammar characters. I seek the stone.
TANTSOU = [
    "chen teng chou hing".split(),
    "tan tsou dou rou".split(),
    "chai zhen shou chyau".split(),
    "gen chei chou tswen".split(),
    "wuo hwo ja kai".split(),
    "na zhei hin".split(),
    "tsi nye leng you".split(),
    "teng zhai cheng".split(),
    "dau zhwo wou zhong ka".split(),
    "rong tsou wen sing fen".split(),
    "tseng sha hing".split(),
    "shye lai zhye hin".split(),
    "na wi zhei zhong men san yeng kai".split(),
    "chen shei kau ryau hing".split(),
    "tseng kau long yeng kai".split(),
    "tseng zhong tswo jyau ra".split(),
    "tseng gau gei".split(),
]

# The tokens of the passages above that name characters of the first round.
ROUND_ONE_TOKENS = {
    "sha", "lai", "zhye", "men", "yeng", "ryau", "kau", "long", "jyau",
    "tseng", "shye", "wi", "san", "shei", "tswo",
}

# This unworthy one humbly answers. The emperor sees the record of heaven. The
# warrior has a blade. The mother loves the child, politely said. The bird rises
# from the mountain. I see the sun, politely said.
JURTHATI = [
    "=ko =be =i =ku wa =nu =re".split(),
    "chen =ku teng =ri chou =u =n hing =da =n".split(),
    "wuo =ku ja =u =n kai =re".split(),
    "na =ku zhei =u =n hin =re".split(),
    "zhai =ku chai =da =ri cheng =wu".split(),
    "tseng =ku sha =u =n hing =re".split(),
]


def _points():
    rows = codepoint_order.ltr_table("TengChou-Regular")
    return {r["glyph"]: chr(int(r["codepoint"][2:], 16)) for r in rows}


def text(line) -> str:
    cp = _points()
    return "".join(cp[f"js.{t[1:]}"] if t.startswith("=") else cp[f"tc.{t}"] for t in line)


def lines() -> list[str]:
    return [text(line) for line in TANTSOU + JURTHATI]

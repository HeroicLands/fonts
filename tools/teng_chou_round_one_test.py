# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""The round-one proposal validates: code points, formulas, sound components and names."""

import json
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "teng-chou"))
import characters  # noqa: E402
import components  # noqa: E402
import inventory  # noqa: E402,F401
import layout  # noqa: E402

PROPOSAL = json.loads((HERE / "teng-chou" / "proposals" / "round-one.json").read_text(encoding="utf-8"))
ROWS = PROPOSAL["rows"]
RENAMES = PROPOSAL["renames"]
FIRST = 0xF10DA
MEANING = re.compile(r"\{([a-z]+)\}")
SOUND = re.compile(r"‹([a-z]+)›")


REVERSE = {new: old for old, new in RENAMES.items()}


def old_names_in_use(sound_ids) -> bool:
    """True while the inventory still carries the names the renames replace."""
    return any(name in RENAMES for name in sound_ids)


def to_proposal(name: str, old: bool) -> str:
    """An inventory or character name in the proposal's (lexicon) spelling."""
    return RENAMES.get(name, name) if old else name


def to_inventory(name: str, old: bool) -> str:
    """A proposal name in the spelling the inventory in use carries."""
    return REVERSE.get(name, name) if old else name


def proposal_formula(formula: str, old: bool) -> str:
    return SOUND.sub(lambda m: f"‹{to_proposal(m.group(1), old)}›", formula)


def inventory_formula(formula: str, old: bool) -> str:
    return SOUND.sub(lambda m: f"‹{to_inventory(m.group(1), old)}›", formula)


ROUND_NAMES = {r["form"] for r in ROWS}


def earlier_characters():
    """The characters that stand before the round's own rows."""
    return [c for c in characters.CHARACTERS if c.morpheme not in ROUND_NAMES]


INVENTORY_SOUNDS = {c.sound for c in components.COMPONENTS.values() if c.sound}
OLD = old_names_in_use(INVENTORY_SOUNDS)


def pair(formula: str):
    return tuple(sorted(MEANING.findall(formula))), tuple(SOUND.findall(formula))


class ProposalTest(unittest.TestCase):
    def test_code_points_run_from_f10da_in_sheet_order(self):
        points = [int(r["codepoint"].removeprefix("U+"), 16) for r in ROWS]
        self.assertEqual(points, list(range(FIRST, FIRST + len(ROWS))))
        self.assertEqual(PROPOSAL["firstCodePoint"], f"U+{FIRST:X}")
        self.assertEqual(PROPOSAL["lastCodePoint"], f"U+{FIRST + len(ROWS) - 1:X}")

    def test_round_one_has_the_content_roots_then_the_grammar_words(self):
        grammar = [r["grammar"] for r in ROWS]
        self.assertEqual(len(ROWS), 67)
        self.assertEqual(grammar, [False] * 48 + [True] * 19)

    def test_no_formula_repeats_among_proposed_or_existing_rows(self):
        formulas = [r["formula"] for r in ROWS]
        self.assertEqual(len(formulas), len(set(formulas)))
        existing = {proposal_formula(c.formula, OLD) for c in earlier_characters()}
        self.assertEqual(set(formulas) & existing, set())
        by_name = {c.morpheme: c.formula for c in characters.CHARACTERS}
        for r in ROWS:
            self.assertEqual(proposal_formula(by_name[r["form"]], OLD), r["formula"], r["form"])

    def test_every_formula_parses_and_uses_known_components(self):
        for r in ROWS:
            formula = r["formula"]
            for cid in MEANING.findall(formula):
                self.assertIn(cid, components.COMPONENTS, f"{r['form']}: {cid}")
            layout.parse(inventory_formula(formula, OLD))
            self.assertEqual(sorted(MEANING.findall(formula)), sorted(r["meaning"]), r["form"])
            self.assertEqual(SOUND.findall(formula), [r["sound"]] if r["sound"] else [], r["form"])

    def test_every_sound_component_is_in_the_inventory(self):
        for r in ROWS:
            if r["sound"]:
                self.assertIn(to_inventory(r["sound"], OLD), INVENTORY_SOUNDS, r["form"])

    def test_names_are_unique_and_do_not_meet_an_existing_character(self):
        names = [r["form"] for r in ROWS]
        self.assertEqual(len(names), len(set(names)))
        existing = {to_proposal(c.morpheme, OLD) for c in earlier_characters()}
        self.assertEqual(set(names) & existing, set())

    def test_the_renames_are_distinct_and_free_of_chains(self):
        olds, news = set(RENAMES), set(RENAMES.values())
        self.assertEqual(len(news), len(RENAMES))
        self.assertEqual(olds & news, set())

    def test_a_reused_meaning_and_sound_pair_is_listed(self):
        listed = {entry["form"] for entry in PROPOSAL["sameMeaningSoundPairs"]}
        existing = {}
        for c in earlier_characters():
            existing.setdefault(pair(proposal_formula(c.formula, OLD)), []).append(to_proposal(c.morpheme, OLD))
        seen: dict = {}
        found = set()
        for r in ROWS:
            key = pair(r["formula"])
            if not key[1]:
                continue
            if key in existing or key in seen:
                found.add(r["form"])
            seen.setdefault(key, r["form"])
        self.assertEqual(found, listed)

    def test_each_new_component_root_offers_two_candidates_and_a_recommendation(self):
        marked = {r["form"] for r in ROWS if r["mark"] == "needs a new component"}
        offered = {o["root"] for o in PROPOSAL["newComponentRoots"]}
        self.assertEqual(marked, offered)
        for o in PROPOSAL["newComponentRoots"]:
            self.assertEqual([x["id"] for x in o["options"]], ["A", "B"])
            self.assertIn(o["recommended"], ("A", "B"))

    def test_a_new_component_stands_in_a_position_it_is_drawn_for(self):
        for o in PROPOSAL["newComponentRoots"]:
            option = o["options"][1]
            component = option["component"]
            formula = option["formula"]
            match = re.match(r"(⿰|⿱)(.*)", formula)
            slots = {"⿰": ("L", "R"), "⿱": ("T", "B")}[match.group(1)]
            tokens = re.findall(r"\{[a-z]+\}|‹[a-z]+›", match.group(2))
            slot = slots[tokens.index("{" + component["id"] + "}")]
            self.assertIn(slot, component["positions"], f"{o['root']}: {formula}")
            self.assertEqual(set(component["forms"]), set(component["positions"]))

    def test_later_roots_are_not_in_the_round(self):
        names = {r["form"] for r in ROWS}
        self.assertEqual(len(PROPOSAL["laterRoots"]), 47)
        self.assertEqual(names & set(PROPOSAL["laterRoots"]), set())


class RenameStateTest(unittest.TestCase):
    """The name translation holds for an inventory before and after the renames."""

    def test_the_old_inventory_is_recognized_and_translated(self):
        sounds = {"chiao", "dao", "zhuen", "ho"}
        self.assertTrue(old_names_in_use(sounds))
        self.assertEqual(to_inventory("chyau", True), "chiao")
        self.assertEqual(to_proposal("chiao", True), "chyau")
        self.assertEqual(inventory_formula("⿰{sun}‹chyau›", True), "⿰{sun}‹chiao›")
        self.assertEqual(to_inventory("ho", True), "ho")

    def test_the_renamed_inventory_is_taken_as_it_stands(self):
        sounds = {"chyau", "dau", "zhwen", "ho"}
        self.assertFalse(old_names_in_use(sounds))
        self.assertEqual(to_inventory("chyau", False), "chyau")
        self.assertEqual(to_proposal("chyau", False), "chyau")
        self.assertEqual(inventory_formula("⿰{sun}‹chyau›", False), "⿰{sun}‹chyau›")
        self.assertEqual(proposal_formula("⿰{sun}‹chyau›", False), "⿰{sun}‹chyau›")

    def test_a_character_named_like_an_old_name_is_not_renamed_after_the_renames(self):
        self.assertEqual(to_proposal("gwen", False), "gwen")
        self.assertEqual(to_proposal("gwen", True), "gwin")

    def test_every_proposed_sound_translates_into_either_state(self):
        for r in ROWS:
            if r["sound"]:
                self.assertEqual(to_proposal(to_inventory(r["sound"], True), True), r["sound"])
                self.assertEqual(to_inventory(r["sound"], False), r["sound"])


class PassageTests(unittest.TestCase):
    def test_the_passages_set_new_content_roots_and_grammar_characters(self):
        import texts

        used = {t for line in texts.TANTSOU + texts.JURTHATI for t in line}
        self.assertTrue(texts.ROUND_ONE_TOKENS <= used)
        round_names = {r["form"] for r in ROWS}
        self.assertTrue(texts.ROUND_ONE_TOKENS <= round_names)


if __name__ == "__main__":
    unittest.main()

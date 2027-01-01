# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""The Teng Chou characters: one per Tantsou morpheme, each as an IDC formula.

    import characters as C

    C.CHARACTERS[0]              # Character("ho", "fire", "{fire}", ...)
    C.BY_MORPHEME["wong"].formula

A row is ``(morpheme, gloss, formula)``, with ``translit=True`` for a root that
exists to write foreign names, and ``overrides`` where the formula alone does not
fit the character well (see ``layout.py``: ``split``, ``first``, ``second``,
``inner``, ``scale``). The order is the order of the code points, so a new
character is added at the end and no character is renumbered: the first
characters take U+F1000 upward, the five tally stages stand at U+F10D5 through
U+F10D9 (``codepoint_order``), and every later character takes a code point from
U+F10DA. Two characters never share a formula. The glosses are the
Tantsou lexicon's.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import layout


@dataclass
class Character:
    morpheme: str
    gloss: str
    formula: str
    translit: bool = False
    overrides: dict = field(default_factory=dict)

    @property
    def kind(self) -> str:
        tree = layout.parse(self.formula)
        if isinstance(tree, layout.Leaf):
            return "meaning compound" if layout.K.COMPONENTS[tree.cid].idc else "pictograph"
        if any(isinstance(k, layout.Leaf) and k.sound for k in tree.kids):
            return "meaning and sound"
        return "meaning compound"

    @property
    def glyph(self) -> str:
        return f"tc.{self.morpheme}"


ROWS = [
    ('ho', 'fire', '{fire}'),
    ('jing', 'metal, gold', '{metal}'),
    ('mou', 'wood', '{wood}'),
    ('shou', 'water, river', '{water}'),
    ('tou', 'earth, soil', '{earth}'),
    ('weng', 'wind', '⿵{wind}‹teng›'),
    ('chai', 'mountain, peak, place', '{mountain}'),
    ('yan', 'cloud', '{cloud}'),
    ('zhi', 'star', '⿰{sun}‹zhei›'),
    ('you', 'moon, month', '{moon}'),
    ('lwo', 'flower, lotus', '⿱{plant}‹hwo›'),
    ('nou', 'field, garden', '{field}'),
    ('wong', 'sea, ocean', '⿰{water}‹mong›'),
    ('zhen', 'snow', '⿱{rain}{ice}'),
    ('chwen', 'frost', '⿰{ice}‹zhwen›'),
    ('rau', 'thunder', '⿱{rain}{field}'),
    ('la', 'lightning', '⿱{rain}‹ha›'),
    ('tui', 'iron', '⿰{metal}‹shwi›'),
    ('wei', 'jade', '⿰{jade}‹mei›'),
    ('teng', 'heaven, the sky; celestial', '{sky}'),
    ('tan', 'celestial, of heaven', '⿱{sky}{sun}'),
    ('mwo', 'green', '⿱{plant}‹mou›'),
    ('zhou', 'blue, azure; flowing', '⿰{water}‹you›'),
    ('rin', 'red, vermilion', '⿱{sun}{fire}'),
    ('bwi', 'white, silver', '⿰{sun}‹shwi›'),
    ('ha', 'dark, black, hidden; shadow', '⿱{cover}{sun}'),
    ('leng', 'bright, radiant; dawn', '⿰{sun}{moon}'),
    ('jen', 'nine', '⿰{count}‹zhen›'),
    ('chi', 'five', '⿰{count}‹wen›'),
    ('wai', 'ten', '⿻{one}{one}'),
    ('rong', 'ten thousand, a myriad', '⿳{person}{person}{person}'),
    ('chen', 'emperor, king', '⿱{sky}‹zhen›'),
    ('zhwo', 'lord, sovereign', '⿰{person}‹zho›'),
    ('nei', 'sovereign, ruler', '⿰{person}‹zhei›'),
    ('gwi', 'official, minister', '⿱{brush}‹shwi›'),
    ('gen', 'master, teacher', '⿰{person}‹tsen›'),
    ('wuo', 'warrior, soldier', '⿰‹hwo›{blade}'),
    ('chei', 'scholar, sage', '⿱{brush}‹zhei›'),
    ('yai', 'healer, physician', '⿸{sickness}‹chai›'),
    ('zhei', 'son, child', '{child}'),
    ('nong', 'person, folk', '{person}'),
    ('nwi', 'bound, enslaved', '⿰{thread}‹shwi›'),
    ('tsou', 'tribe, group, people', '⿰{person}‹shou›'),
    ('zhau', 'house, clan, family', '⿱{roof}‹rau›'),
    ('ken', 'hearth, household', '⿱‹sen›{fire}'),
    ('shwo', 'trade', '⿰{wealth}‹shou›'),
    ('ja', 'blade', '{blade}'),
    ('hwo', 'hand', '{hand}'),
    ('wen', 'centre, middle', '⿴{enclosure}{one}'),
    ('wou', 'court, palace, hall', '⿱{roof}‹mou›'),
    ('wo', 'divine, sacred', '⿰{sacred}‹ho›'),
    ('lei', 'breath, spirit', '⿱{spirit}‹len›'),
    ('sei', 'bureau, office, ministry', '⿸{shelter}‹mei›'),
    ('lou', 'law, rule', '⿰{step}‹nou›'),
    ('dou', 'path, road, journey', '⿺{motion}{foot}'),
    ('hou', 'balance, harmony, calm', '⿰{person}{person}'),
    ('tsai', 'creation, craft', '⿰{hand}‹wai›'),
    ('hwen', 'chaos, disorder', '⿰{water}‹zhwen›'),
    ('sing', 'death', '⿰{death}{person}'),
    ('zha', 'life, birth', '⿱{plant}{earth}'),
    ('nwo', 'decay, rot', '⿰{death}‹nou›'),
    ('fa', 'wealth, fortune', '⿰{wealth}‹ja›'),
    ('chou', 'knowledge, lore, record', '⿰{speech}‹you›'),
    ('dwo', 'sorcery, magic', '⿱{spirit}‹dou›'),
    ('rwi', 'ritual, ceremony, dance', '⿰{sacred}‹shwi›'),
    ('jwi', 'festival', '⿰{food}‹shwi›'),
    ('tsei', 'self, own', '⿱‹tsi›{heart}'),
    ('wan', 'account, reckoning, tally', '⿰{count}‹yan›'),
    ('nye', 'year', '⿱{grain}{person}'),
    ('mei', 'dream', '⿱{moon}{eye}'),
    ('zho', 'dragon', '{dragon}'),
    ('hen', 'tiger', '⿰{beast}‹hin›'),
    ('zhai', 'bird, phoenix, crane', '{bird}'),
    ('gwo', 'tortoise', '⿰{crawler}‹ho›'),
    ('sou', 'serpent', '⿰{crawler}‹tou›'),
    ('mai', 'horse', '{horse}'),
    ('bei', 'ape', '⿰{beast}‹mei›'),
    ('zhin', 'boar', '⿰{beast}‹rin›'),
    ('yo', 'demon, fiend', '⿱{spirit}‹zho›'),
    ('jei', 'a horned beast of good omen', '⿰{beast}‹zhei›'),
    ('cheng', 'to rise, to ascend', '⿺{motion}‹leng›'),
    ('jong', 'to fall, to descend', '⿰{foot}‹rong›'),
    ('chyau', 'to freeze; winter', '⿰{ice}{water}'),
    ('wa', 'to answer, to echo', '⿰{mouth}‹zha›'),
    ('dau', 'great, supreme', '⿱{one}{person}'),
    ('kwo', 'old, ancient, eternal', '⿱{old}‹hwo›'),
    ('shwi', 'new, lesser, small', '⿱{small}{mark}'),
    ('hing', 'to see, to look', '⿰{eye}‹jing›'),
    ('jye', 'sight, view; what is seen', '⿱{light}‹nye›'),
    ('ten', 'to hear, to listen', '⿰{ear}‹tan›'),
    ('yong', 'sound, voice', '⿰{mouth}‹nong›'),
    ('sin', 'to smell', '⿰{nose}‹sing›'),
    ('fai', 'smell, scent, odour', '⿱{plant}‹mai›'),
    ('tsye', 'to taste', '⿰{mouth}‹ha›'),
    ('rwo', 'taste, flavour', '⿰{food}‹hwo›'),
    ('gai', 'to touch, to feel with the hand', '⿰{hand}‹zhai›'),
    ('tsen', 'heart; seat of feeling', '{heart}'),
    ('hin', 'love, to cherish', '⿰{heart}{hand}'),
    ('yei', 'to want, to desire', '⿱‹zhei›{heart}'),
    ('hau', 'head', '⿰‹hou›{head}'),
    ('sau', 'hair of the head', '⿰‹dau›{hair}'),
    ('lan', 'face', '⿰‹yan›{head}'),
    ('ching', 'eye', '{eye}'),
    ('lwi', 'ear', '⿰{ear}‹leng›'),
    ('fong', 'nose', '⿰{nose}‹mong›'),
    ('tsong', 'mouth', '{mouth}'),
    ('ga', 'tooth', '⿱‹ha›{tooth}'),
    ('lye', 'tongue', '⿰{mouth}‹nye›'),
    ('beng', 'neck, throat', '⿰{flesh}‹teng›'),
    ('kong', 'shoulder', '⿰{flesh}‹tsong›'),
    ('bin', 'arm', '⿰{flesh}‹rin›'),
    ('jeng', 'joint, knot; where a limb bends', '⿰{bone}‹jing›'),
    ('ting', 'finger', '⿰{hand}‹ching›'),
    ('hong', 'chest, breast-bone', '⿰{flesh}‹rong›'),
    ('nen', 'breast', '⿰{woman}‹len›'),
    ('twi', 'belly', '⿰{flesh}‹tou›'),
    ('shai', 'back', '⿰{flesh}‹chai›'),
    ('kwen', 'hip', '⿰{flesh}‹zhwen›'),
    ('jo', 'leg', '⿰{foot}‹zho›'),
    ('dai', 'foot', '{foot}'),
    ('lo', 'skin, hide', '⿰‹ho›{skin}'),
    ('ko', 'bone', '⿰{bone}‹ho›'),
    ('chwi', 'blood', '⿱‹shwi›{vessel}'),
    ('mwen', 'flesh, meat', '⿰{flesh}‹wen›'),
    ('mi', 'woman; female', '{woman}'),
    ('chan', 'man; male', '⿰‹yan›{strength}'),
    ('sho', 'to eat', '⿰{food}‹zho›'),
    ('ta', 'food, meal', '⿰{food}‹tau›'),
    ('hwi', 'to drink', '⿰{water}‹hou›'),
    ('sa', 'drink', '⿱‹ja›{water}'),
    ('fou', 'to breathe', '⿰{nose}‹mou›'),
    ('min', 'to sleep', '⿰{eye}‹mi›'),
    ('lyau', 'urine', '⿰{water}‹chyau›'),
    ('bou', 'dung, excrement', '⿰{earth}‹mou›'),
    ('jin', 'warmth; warm', '⿱‹hin›{fire}'),
    ('gan', 'table', '⿰{wood}‹tan›'),
    ('tong', 'floor', '⿰{stone}‹nong›'),
    ('zheng', 'wall', '⿰{earth}‹zhen›'),
    ('zhwen', 'roof', '{roof}'),
    ('zhong', 'house, home, abode', '⿱{roof}‹tsong›'),
    ('sen', 'door, gate', '{door}'),
    ('kin', 'lock; to lock', '⿰{metal}‹hin›'),
    ('ling', 'cup', '⿱‹sing›{vessel}'),
    ('gwou', 'bowl', '⿱‹hou›{vessel}'),
    ('rai', 'spoon', '⿰{metal}‹dai›'),
    ('ban', 'pot', '⿱‹tan›{earth}'),
    ('shen', 'cloth', '⿰{thread}‹zhen›'),
    ('tsi', 'one', '{one}'),
    ('len', 'two', '⿱{one}{one}'),
    ('tau', 'three', '⿳{one}{one}{one}'),
    ('fei', 'four', '⿰{count}‹mei›'),
    ('jou', 'six', '⿰{count}‹shou›'),
    ('tai', 'seven', '⿰{count}‹dai›'),
    ('mo', 'eight', '⿰{count}‹mong›'),
    ('gou', 'hundred', '⿰{count}‹hou›'),
    ('keng', 'thousand', '⿰{count}‹teng›'),
    ('chwo', 'rank, place in order', '⿰{step}‹hwo›'),
    ('tsan', 'half', '⿰‹tsen›{blade}'),
    ('chong', 'many, much', '⿰{person}‹rong›'),
    ('bo', 'few, little', '⿱{small}‹ho›'),
    ('mong', 'none, nothing; not', '⿱{cover}{person}'),
    ('jau', 'yellow', '⿰{field}‹rau›'),
    ('kwi', 'grey, ash-coloured', '⿱‹shwi›{fire}'),
    ('jan', 'brown', '⿰{earth}‹yan›'),
    ('na', 'mother', '⿰{woman}‹zha›'),
    ('to', 'father', '⿰{hand}‹tou›'),
    ('dong', 'brother', '⿰{person}‹dou›'),
    ('nin', 'sister', '⿰{woman}‹rin›'),
    ('dei', 'to be', '⿰{mouth}‹dai›'),
    ('kai', 'to have', '⿰{hand}‹chai›'),
    ('rou', 'to go', '⿺{motion}‹nou›'),
    ('nau', 'to come', '⿺{motion}‹rau›'),
    ('zhan', 'to give', '⿰{hand}‹yan›'),
    ('dwi', 'to take', '⿰{hand}‹dau›'),
    ('shau', 'to make', '⿰‹tau›{strike}'),
    ('tsyau', 'to do', '⿰‹hwo›{strike}'),
    ('ya', 'to say', '⿰{mouth}‹ja›'),
    ('tswen', 'to speak, to talk', '⿰{speech}‹tsen›'),
    ('tsing', 'to know', '⿱‹sing›{heart}'),
    ('sai', 'to think', '⿱‹zhai›{heart}'),
    ('shan', 'to live', '⿰{person}‹yan›'),
    ('fen', 'to die', '⿰{death}‹wen›'),
    ('twen', 'to walk', '⿰{step}‹zhwen›'),
    ('rwen', 'to run', '⿰{foot}‹zhwen›'),
    ('den', 'to sit', '⿰{earth}‹sen›'),
    ('gye', 'to stand', '⿰{person}‹mi›'),
    ('tye', 'to lie down', '⿱{roof}‹you›'),
    ('gwin', 'to hold', '⿰{hand}‹wen›'),
    ('hai', 'to bring, to carry', '⿺{motion}‹mai›'),
    ('ra', 'to put, to set down', '⿰{hand}‹zha›'),
    ('zhing', 'to find', '⿰{eye}‹ching›'),
    ('shin', 'to lose', '⿰{step}‹rin›'),
    ('ka', 'to open', '⿵{door}‹ha›'),
    ('seng', 'to close, to shut', '⿵{door}‹leng›'),
    ('chau', 'to begin', '⿰{sun}‹chyau›'),
    ('lwen', 'to end, to finish', '⿰{thread}‹len›'),
    ('si', 'pearl', '⿰{jade}‹tsi›', True),
    ('do', 'pine', '⿰{wood}‹dou›', True),
    ('ri', 'sail', '⿰{thread}‹mi›', True),
    ('ma', 'song', '⿰{mouth}‹mai›', True),
    ('da', 'feather', '⿰‹dau›{bird}', True),
    ('rei', 'dew', '⿱{rain}‹mei›', True),
    ('di', 'drum', '⿰‹tsi›{strike}', True),
    ('tei', 'ink', '⿰{water}‹zhei›', True),
    ('go', 'gourd', '⿱{plant}‹ho›', True),
    ('ti', 'bell', '⿰{metal}‹mi›', True),
    ('ro', 'reed', '⿱{plant}‹rong›', True),
    ('ni', 'willow', '⿰{wood}‹nye›', True),
    ('ba', 'plum', '⿰{wood}‹ja›', True),
    ('li', 'silk', '⿰{thread}‹tsi›', True),
    ('no', 'honey', '⿰{food}‹nong›', True),
    ('ran', 'lacquer', '⿰{wood}‹yan›', True),
    ('shi', 'comb', '⿰{wood}‹mi›', True),
    ('yen', 'occasion', '⿰{sun}‹wen›'),
    ('jwo', 'thing', '⿰{wealth}‹zho›'),
    ('yau', 'shape', '⿰‹you›{hair}'),
    ('long', 'time', '⿰{sun}‹rong›'),
    ('men', 'inside', '⿴{enclosure}‹len›'),
    ('ren', 'part', '⿰‹len›{blade}'),
    ('ning', 'rear', '⿰{step}‹jing›'),
    ('lai', 'good', '⿰{heart}‹dai›'),
    ('zhye', 'work', '⿰‹zhei›{strength}'),
    ('nai', 'upper part', '⿱{sky}‹dai›'),
    ('heng', 'true', '⿰{speech}‹teng›'),
    ('lin', 'association', '⿰{person}‹rin›'),
    ('so', 'whole', '⿱{one}{earth}'),
    ('gi', 'to keep', '⿰{hand}‹tsi›'),
    ('yui', 'ability', '⿱‹you›{strength}'),
    ('han', 'pain', '⿸{sickness}‹ha›'),
    ('lau', 'bad', '⿰{death}‹rau›'),
    ('neng', 'front', '⿰{eye}‹leng›'),
    ('reng', 'limit', '⿰{field}‹teng›'),
    ('ring', 'side', '⿺{motion}{one}'),
    ('yeng', 'thought', '⿱‹leng›{heart}'),
    ('sheng', 'other', '⿰{person}‹zhen›'),
    ('bwen', 'to remain', '⿰{earth}‹len›'),
    ('jwen', 'cause', '⿰{speech}‹zhwen›'),
    ('jyau', 'intention', '⿱‹chyau›{heart}'),
    ('sha', 'sun', '{sun}'),
    ('swi', 'more', '⿰{count}‹shwi›'),
    ('hi', 'sensation', '⿰‹hin›{skin}'),
    ('hye', 'possibility', '⿱{spirit}{one}'),
    ('ben', 'to need', '⿰{food}‹len›'),
    ('ging', 'value', '⿰{jade}‹jing›'),
    ('kau', 'long', '⿰{thread}‹dau›'),
    ('kou', 'short', '⿱{small}‹mou›'),
    ('kye', 'to separate', '⿰‹nye›{blade}'),
    ('ming', 'extent', '⿰{count}{foot}'),
    ('nan', 'lower part', '⿱‹tan›{foot}'),
    ('ryau', 'name', '⿰{speech}‹rau›'),
    ('shyau', 'same', '⿱{one}‹chyau›'),
    ('bing', 'to stop', '⿰{foot}‹ching›'),
    ('bwo', 'false', '⿰{speech}‹hwo›'),
    ('dwen', 'concern', '⿰{heart}‹zhwen›'),
    ('gwen', 'soft', '⿰{thread}‹wen›'),
    ('meng', 'outside', '⿵{door}‹mong›'),
    ('shwen', 'plant', '⿱{plant}‹zhwen›'),
    ('sye', 'fiber', '⿰{thread}‹nye›'),
    ('tin', 'to strike', '⿰‹rin›{strike}'),
    ('zhyau', 'permission', '⿰{speech}‹chyau›'),
    ('chin', 'fear', '⿰{heart}‹ching›'),
    ('san', 'at', '⿰{mouth}‹tan›'),
    ('shei', 'that', '⿰{mouth}‹zhei›'),
    ('tsin', 'what', '⿰{mouth}‹rin›'),
    ('wye', 'this', '⿰{mouth}‹wen›'),
    ('tswo', 'to', '⿰{mouth}‹hwo›'),
    ('tswi', 'than', '⿰{mouth}‹tsi›'),
    ('tseng', 'I', '⿰{mouth}‹tsen›'),
    ('wau', 'some', '⿰{mouth}‹rau›'),
    ('swen', 'from', '⿰{mouth}‹sen›'),
    ('tsa', 'or', '⿱‹ja›{mouth}'),
    ('wi', 'and', '⿰{mouth}‹mi›'),
    ('shye', 'you', '⿰{mouth}‹zhen›'),
    ('tsau', 'but', '⿰{mouth}‹chyau›'),
    ('wing', 'for', '⿰{mouth}‹ching›'),
    ('wui', 'whether', '⿰{mouth}‹wai›'),
    ('syau', 'if', '⿰{mouth}‹dau›'),
    ('win', 'with', '⿰{mouth}‹hin›'),
    ('bau', 'yes', '⿰{mouth}‹tau›'),
    ('tso', 'because', '⿰{mouth}‹zho›'),
    ('gau', 'stone', '{stone}'),
    ('gei', 'to seek', '⿰{eye}‹zhei›'),
    ('hei', 'joy', '⿰{heart}‹mei›'),
    ('chye', 'to feel', '⿰‹nye›{skin}'),
    ('dan', 'anger', '⿱‹tan›{heart}'),
    ('din', 'hatred', '⿰{death}‹rin›'),
    ('deng', 'shame', '⿰‹teng›{head}'),
    ('fo', 'conviction', '⿰{heart}‹ho›'),
    ('mau', 'body', '⿰{flesh}‹dau›'),
    ('mwi', 'empty', '⿱‹mi›{vessel}'),
    ('myau', 'weight', '⿰{stone}‹chyau›'),
    ('nwen', 'point', '⿱{mark}‹wen›'),
    ('bong', 'to wait', '⿰{step}‹mong›'),
    ('byau', 'to help', '⿰{person}‹chyau›'),
    ('geng', 'command', '⿱‹teng›{mouth}'),
    ('gong', 'hard', '⿰{stone}‹tsong›'),
    ('gyau', 'quick', '⿺{motion}‹chyau›'),
    ('kei', 'slow', '⿰{step}‹zhei›'),
    ('kan', 'wide', '⿰{field}‹yan›'),
    ('king', 'narrow', '⿰{thread}‹ching›'),
    ('kyau', 'strength', '⿰‹chyau›{strength}'),
    ('fau', 'hot', '⿰{fire}‹dau›'),
    ('fwi', 'healthy', '⿰{flesh}‹shwi›'),
    ('fye', 'to injure', '⿸{sickness}‹nye›'),
    ('fan', 'to grow', '⿱{plant}‹yan›'),
    ('fing', 'to leave', '⿰{foot}‹sing›'),
    ('fwen', 'to happen', '⿰{sun}‹zhwen›'),
    ('fyau', 'to trade', '⿰{wealth}‹rau›'),
    ('bai', 'salt', '⿰{stone}‹zhai›'),
    ('swo', 'fatigue', '⿱‹hwo›{strength}'),
    ('fin', 'grain, speck', '⿰{grain}‹rin›'),
    ('song', 'animal, beast', '⿰{beast}‹tsong›'),
    ('shing', 'fish', '⿰{water}‹jing›'),
    ('bye', 'seed', '⿱{plant}‹nye›'),
    ('tyau', 'to change', '⿱{hair}‹chyau›'),
    ('cho', 'to join', '⿰{thread}‹zho›'),
    ('cha', 'to send', '⿺{motion}‹zha›'),
    ('shong', 'different', '⿰‹rong›{blade}'),
    ('rye', 'less', '⿰{count}‹nye›'),
    ('hyau', 'evidence', '⿰{speech}‹dau›'),
    ('jai', 'duty', '⿰{step}‹chai›'),
    ('gwan', 'a human', '⿰{person}‹tan›'),
    ('gin', 'natural', '⿱{plant}‹hin›'),
    ('dye', 'sadness, sorrow', '⿰{death}‹nye›'),
    ('fi', 'cold', '⿰{ice}‹mei›'),
    ('fwo', 'sick, ill', '⿸{sickness}‹hwo›'),
    ('mye', 'full', '⿱‹nye›{vessel}'),
    ('dyau', 'to break, to shatter', '⿰‹dau›{strike}'),
    ('nyau', 'to betray', '⿰{heart}‹nye›'),
    ('gwing', 'omen, portent', '⿱{spirit}‹ching›'),
    ('man', 'to serve, to obey', '⿰{step}‹yan›'),
    ('ding', 'seal, stamp; to seal', '⿰{jade}‹sing›'),
    ('two', 'to petition', '⿱{brush}‹hwo›'),
    ('zhwi', 'standard form, pattern', '⿰{wood}‹shwi›'),
    ('gwei', 'herb, medicinal plant', '⿱{plant}‹mei›'),
    ('gwau', 'yew', '⿰{wood}‹gau›'),
    ('gwai', 'ridge, cliff face', '⿰{mountain}‹wai›'),
    ('gwa', 'the Khazari', '⿰{person}⿱{stone}{hand}'),
    ('feng', 'the Senali', '⿰{person}⿱{wood}{wood}'),
    ('gwong', 'bridge', '⿱⿺{motion}{foot}{water}'),
]

# Hand-tuned overrides, by morpheme: where the formula's default fit is not good enough.
OVERRIDES: dict[str, dict] = {
    # ice's three short strokes take a narrow column, so water has the room
    "chyau": {"split": 0.3},
    # fire's two tallies drawn under a narrow top would stand apart from it
    "ken": {"split": 0.64, "second": {"slot": (170, 70, 830, 330), "grow": 1.8}},
    "kwi": {"split": 0.62, "second": {"slot": (150, 70, 850, 340), "grow": 1.8}},
    # chyau, itself two columns, takes the room it needs as a sound component
    "chau": {"split": 0.28},
    "jin": {"split": 0.64, "second": {"slot": (150, 70, 850, 330), "grow": 1.8}},
}


def row_line(morpheme: str) -> int:
    """The line in this file where the morpheme's row stands, for a diagnostic."""
    marker = f"    ({morpheme!r},"
    for number, text in enumerate(Path(__file__).read_text(encoding="utf-8").splitlines(), 1):
        if text.startswith(marker):
            return number
    return 1


def _build():
    out = []
    seen: dict[str, str] = {}
    for row in ROWS:
        morpheme, gloss, formula, *rest = row
        if formula in seen:
            raise ValueError(
                f"tools/teng-chou/characters.py:{row_line(morpheme)}:1: error: the morphemes {seen[formula]} and {morpheme} share the formula {formula}"
            )
        seen[formula] = morpheme
        out.append(Character(morpheme, gloss, formula, bool(rest and rest[0]), OVERRIDES.get(morpheme, {})))
    return out


CHARACTERS = _build()
BY_MORPHEME = {c.morpheme: c for c in CHARACTERS}

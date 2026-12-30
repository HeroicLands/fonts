# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 14: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _local, _unit  # noqa: F401


def sign_bowl():
    stems = [part(band("32,52 28,36 22,22", 2.4, 2.4)), part(band("44,52 48,34 56,18", 2.4, 2.4)), part(band("38,52 38,40", 2.4, 2.4))]
    def flower(x, y, ang):
        pts = T("0,0c -5,-3 -7,-9 -6,-14c -3,-11 -1.5,-12 0,-16c 1.5,-12 3,-11 6,-14c 7,-9 5,-3", x, y, ang)
        return part(pts, detail=[(T("0,-1 0,-12", x, y, ang), False)])
    blossoms = [flower(22, 23, -28), flower(56, 19, 26), part("38,41c 34.5,37 35,32 38,28c 41,32 41.5,37")]
    legs = [part(band("22,64 14,96", 4.0, 3.2)), part(band("58,64 66,96", 4.0, 3.2)), part(band("40,70 40,96", 4.0, 3.2))]
    bowl = part("8,50c 72,50c 70,58 62,66 50,70 30,70 18,66 10,58", detail=[op("9,54.5 71,54.5")])
    return sign("bowl", "the offering bowl", 14, (80, 100), stems + blossoms + legs + [bowl], note="tripod bowl with flowers")


def S(key, name, box, parts, value=None, note=""):
    return sign(key, name, 14, box, parts, value=value, note=note)


def dots(pts, r=1.6):
    """Small solid flecks: crumbs, seeds, drops."""
    return [part(circle(x, y, r, 8), solid=[circle(x, y, r, 8)], knock=False) for x, y in pts]


# 14-001 .b offering bowl: the quick cut, the flowers' midribs and the bowl's rim line dropped.
def s001(v, q):
    return dict(quick_cut(sign_bowl()), key="bowl_b")


# 14-003 amphora: amphora, wine. The tall wine amphora standing upright: narrow neck and rolled
# rim, two loop handles from neck to shoulder, the body tapering to a knob foot that is set in
# the sand of the store. Upright and slender, so it does not read as a sack.
def s003(v, q):
    hl = part(band("27,15 18,15 14,21 15,31", 3.4, 3.4))
    hr = part(band("33,15 42,15 46,21 45,31", 3.4, 3.4))
    neck = part("25,9c 35,9c 35,27c 25,27c")
    body = part("25,26c 35,26c 44,29 50,38 50,50 46,64 39,80 32,93c 28,93c 21,80 14,64 10,50 10,38 16,29",
                detail=[] if q else [op("12,40 30,43 48,40"), op("11.2,46 30,49 48.8,46")])
    rim = part("22,5c 38,5c 38,10c 22,10c")
    toe = part("27.5,92c 32.5,92c 32.5,97c 27.5,97c")
    return S("amphora", "amphora, wine", (60, 100), [hl, hr, neck, body, rim, toe])


# 14-004 beer jar with a straw: beer. A squat round-bellied jar with a wide mouth and a cord at
# the shoulder, a long reed straw standing in it, leaning forward.
def s004(v, q):
    straw = part(band("47,46 62,24 80,4", 2.8, 2.4, "butt", "round"))
    body = part("24,42c 58,42c 60,46 68,54 72,66 68,80 56,92 42,95 28,92 16,80 12,66 16,54 22,46",
                detail=[] if q else [op("15,58 42,62 69,58"), op("13.4,63 42,67.4 70.6,63")])
    rim = part("20,37c 62,37c 62,43c 20,43c")
    froth = [] if q else [part("24,37c 26,33 31,31 36,33 41,31 46,33 50,31c 55,32 58,35 58,37c")]
    return S("beer jar with a straw", "beer", (86, 100), [straw] + froth + [body, rim])


# 14-005 cup: cup, drink. The footed drinking cup of the cup-bearer's signs at full size: a
# flaring bowl on a stem and a broad foot. Footed and open, where the grain scoop of 13-005 is
# deep, round-bellied and handled.
def s005(v, q):
    parts = cup_kit(0, 0, 1.0, q)
    if not q:
        parts[1]["detail"] = [(CP("-0.98,1.62c 0.98,1.62c"), False)]
    box, parts = fit_box(parts, 70, 90)
    return S("cup", "cup, drink", box, parts)


# 14-006 censer with rising smoke: incense, burn. The long-handled censer the priests' signs
# carry, at full size: the knob, the straight handle, the lidded cup on its foot, the smoke.
def s006(v, q):
    box, parts = fit_box(censer_kit(0, 0, 0, 1.0, q), 100, 100)
    return S("censer with rising smoke", "incense, burn", box, parts)


def loaf_parts(cx, cy, w, h, q, scores=3, ang=0.0):
    """A long loaf lying: tapered ends, a domed back and a flatter foot, the crust scored
    across with slits."""
    a, b = w / 2, h / 2
    sil = T(f"{-a},{b * 0.35}c {-a * 0.7},{-b * 0.55} {-a * 0.3},{-b} {a * 0.3},{-b} {a * 0.7},{-b * 0.55} {a},{b * 0.35}c "
            f"{a * 0.55},{b} {-a * 0.55},{b}", cx, cy, ang)
    det = []
    if not q:
        for k in range(scores):
            u = -a * 0.5 + a * k / max(1, scores - 1)
            det.append((T(f"{u - 0.08 * w},{b * 0.15} {u},{-b * 0.42} {u + 0.08 * w},{-b * 0.72}", cx, cy, ang), False))
    return [part(sil, detail=det)]


# 14-007 loaf: bread, loaf. The long loaf of the Khelathi oven, lying: tapered ends, a domed
# back and the slashes scored across its crust. Not the round loaf cut in four (03-026).
def s007(v, q):
    return S("loaf", "bread, loaf", (100, 52), loaf_parts(50, 26, 90, 36, q, 3 if not q else 0) +
             ([] if not q else [part(None, detail=[op("36,25 44,18"), op("56,25 64,18")])]))


# 14-008 cake: cake, festival bread. The round festival cake seen from the side: a low drum, its
# side banded with a lattice, a dome of honey on top set with three dates.
def s008(v, q):
    side = part("10,30c 90,30c 90,62c 88,68 70,72 50,72 30,72 12,68 10,62c",
                detail=[] if q else ([op("10,40 50,44 90,40"), op("10,56 50,60 90,56")] +
                                     [op(f"{x},40.7 {x + 8},56.6") for x in (16, 32, 48, 64)] +
                                     [op(f"{x + 8},41.8 {x},57.6") for x in (18, 34, 50, 66)]))
    top = part(ellipse(50, 30, 40, 7, 28))
    dome = part("18,30c 26,20 38,15 50,14 62,15 74,20 82,30c 70,33 30,33")
    dates = [part(ellipse(x, y, 4.6, 3.0, 10, a), solid=[ellipse(x, y, 4.6, 3.0, 10, a)]) for x, y, a in ((38, 21, -15), (50, 17, 0), (62, 21, 15))]
    return S("cake", "festival bread", (100, 76), [side, top, dome] + (dates if not q else dates[1:2]))


# 14-009 offering table with loaves: offering, the funerary table. A low table of the tomb chapel
# on two legs with a stretcher, three long loaves stacked on its board and a cup set beside them.
def s009(v, q):
    board = part("6,62c 94,62c 94,68c 6,68c")
    legs = [part("14,68c 21,68c 20,96c 15,96c"), part("79,68c 86,68c 85,96c 80,96c")]
    feet = [part("11,94c 24,94c 24,97c 11,97c"), part("76,94c 89,94c 89,97c 76,97c")]
    stretch = [] if q else [part("21,82c 79,82c 79,85c 21,85c")]
    loaves = loaf_parts(30, 51, 40, 18, q, 2) + loaf_parts(62, 51, 40, 18, q, 2) + loaf_parts(46, 34, 40, 18, q, 2)
    cupp = moved(cup_kit(0, 0, 1.0, q), lambda x, y: (82 + x * 1.55, 61 + y * 1.55))
    return S("offering table with loaves", "offering", (100, 100), stretch + legs + feet + [board] + loaves + cupp)


# 14-011 joint of meat: meat, the offered beast. The haunch of an ox: the broad meaty joint, the
# fat marked along its back, and the bone running out to the knuckle.
def s011(v, q):
    bone = part("62,38c 88,38c 88,52c 62,52c")
    end = part(ellipse(89, 45, 6.5, 10, 16), detail=[] if q else [(ellipse(89.5, 45, 3.0, 5.0, 12), True)])
    meat = part("4,46 9,28 24,16 42,16 56,24 66,34 72,44 66,54 52,62 34,68 16,66 6,58",
                detail=[] if q else [op("10,30 22,21 36,19 48,22"), op("24,46 36,52 50,50")])
    return S("joint of meat", "meat", (100, 80), [bone, end, meat])


# 14-012 flask of oil: sweet oil, unguent (qinlat). A small round-bodied flask with a long narrow
# neck, a conical stopper bound down with cord, and two small lugs at the shoulder.
def s012(v, q):
    lugs = []
    neck = part("26,18c 34,18c 34,46c 26,46c")
    tie_s = "24.5,36c 35.5,36c 35.5,40c 24.5,40c"
    tie = [part(tie_s, solid=[tie_s])]
    body = part("26,44c 34,44c 44,48 52,58 54,70 50,84 42,92 30,95 18,92 10,84 6,70 8,58 16,48")
    stop = part("25,19c 35,19c 33,9 30,4c 27,9")
    sheen = [] if q else [part(None, detail=[op("16,62 15,72 19,82")])]
    return S("flask of oil", "sweet oil", (60, 100), [neck, body, stop] + tie + sheen)


# 14-015 sack of grain tied at the neck: sack, tribute grain. The tribute sack of the barge and
# the granary signs at full size, tied at the neck with the tuft above the cord.
def s015(v, q):
    box, parts = fit_box(sack_kit(0, 0, 16.0, 12.0, q), 80, 100)
    return S("sack of grain tied at the neck", "sack, tribute grain", box, parts)


# 14-016 heap of grain: heap, store. Threshed grain heaped on the floor of the store, rounded to a
# blunt peak, the grains showing on it; its rounded crown and seeds part it from the steep salt
# heap of 13-039.
def s016(v, q):
    floor = part("2,84c 98,84c 98,89c 2,89c")
    heap = part("8,84c 16,64 30,46 50,38 70,46 84,64 92,84c")
    seeds = [(50, 46, 0), (38, 54, -20), (62, 54, 20), (28, 66, -30), (50, 62, 0), (72, 66, 30), (40, 74, -10), (60, 74, 10), (20, 78, -35), (80, 78, 35)]
    if q:
        seeds = seeds[:6]
    gr = [part(ellipse(x, y, 3.0, 1.7, 10, a + 70), knock=False) for x, y, a in seeds]
    return S("heap of grain", "heap, store", (100, 92), [floor, heap] + gr)


# 14-017 coffin: coffin, bier. The Khelathi coffin is a chest, not a body-shaped case: a long box
# on four short legs, its lid vaulted, with a post at each end standing above the lid.
def s017(v, q):
    box_ = part("6,46c 94,46c 94,80c 6,80c",
                detail=[] if q else [op("6,54c 94,54c"), op("6,72c 94,72c"), op("30,54c 30,72c"), op("50,54c 50,72c"), op("70,54c 70,72c")])
    lid = part("4,46c 4,38c 12,30 30,25 50,24 70,25 88,30 96,38c 96,46c", detail=[] if q else [op("8,38 30,31 50,30 70,31 92,38")])
    horns = [part("2,40c 4,26c 12,32c"), part("98,40c 96,26c 88,32c")]
    legs = [part("8,80c 16,80c 16,88c 8,88c"), part("84,80c 92,80c 92,88c 84,88c")]
    return S("coffin", "coffin, bier", (100, 92), horns + [lid, box_] + legs)


# 14-018 clay tablet: tablet, the account buried with the dead. A pillowed clay tablet standing,
# rounded at every corner, ruled in rows with the signs pressed between the rules. No hanging
# hole: that is the scribe's wooden board.
def s018(v, q):
    sil = "16,8c 54,8c 60,10 62,16c 62,84c 60,90 54,92c 16,92c 10,90 8,84c 8,16c 10,10"
    rows = [24, 40, 56, 72]
    det = [op(f"14,{y}c 56,{y}c") for y in rows]
    if not q:
        for y in (16, 32, 48, 64, 80):
            for x in (18, 28, 38, 48):
                det.append(op(f"{x},{y + 2.4} {x + 2},{y - 2.4} {x + 4},{y + 2.4}"))
    return S("clay tablet", "tablet", (70, 100), [part(sil, detail=det)])


# 14-019 sealed roll tied with a cord: roll, instruction (rethet), r-th-t. The roll lying, its end
# showing, tied about the middle by a cord whose knot carries a clay sealing; the cord's two ends
# hang below.
def s019(v, q):
    roll = part("8,28c 86,28c 92,32 94,38 92,44 86,48c 8,48c 5,44 4,38 5,32",
                detail=[] if q else [(ellipse(87, 38, 4.0, 9.0, 14), True), op("10,32c 80,32c")])
    tie = part("43,26c 49,26c 49,50c 43,50c")
    ends = [part(band("44,52 40,62 36,72", 2.4, 2.0)), part(band("48,52 52,62 54,72", 2.4, 2.0))]
    seal = part(circle(46, 50, 5.4, 14), detail=[] if q else [(circle(46, 50, 2.6, 10), True)])
    return S("sealed roll tied with a cord", "roll, instruction", (100, 78), [roll] + ends + [tie, seal], value="r-th-t")


# 14-020 ink cake and reed: ink. The scribe's dish with its black ink cake, a reed pen laid across
# it with the nib forward.
def s020(v, q):
    parts = inkpot_kit(0, 0, 1.6, q)
    parts.append(reed_kit((-2.6, 3.6), (3.6, 1.0), 0.32))
    box, parts = fit_box(parts, 100, 64)
    return S("ink cake and reed", "ink", box, parts)


# 14-021 oil lamp: lamp, night watch. The open clay lamp on its low stand: a round saucer pinched
# into a spout at the front, a ring handle at the back, the flame rising from the wick.
def s021(v, q):
    stand = part("38,74c 62,74c 58,62c 42,62c")
    foot = part("30,74c 70,74c 70,79c 30,79c")
    handle = part(band("26,50 16,44 12,52 18,58", 3.2, 3.2))
    bowl = part("20,48c 70,48c 82,46 92,40c 90,50 76,56 62,62 50,63 36,62 24,58 18,52",
                detail=[] if q else [op("24,52 48,54 72,51")])
    flame_s = "88,40c 85,32 86,24 92,12c 95,22 98,30 95,40"
    flame = part(flame_s, detail=[] if q else [op("91,36 90.5,28 92,21")])
    return S("oil lamp", "lamp, night watch", (100, 84), [handle, stand, foot, bowl, flame])


# 14-022 small figure holding a tool: the figure that answers for its owner (zaglu), z-g-l. A
# small clay figure on its plinth: a man standing with his feet together in the long garment,
# a hoe held upright against his shoulder, ready to do the owner's work.
def s022(v, q):
    from g01 import STAND, ROBE, pose, arm_to
    hoe = hoe_kit((2.7, 14.2), (3.1, 1.7), q)
    p = pose(STAND, garment="robe", kilt_spec=ROBE,
             kilt_detail=[] if q else ["-1.2,12.0c 1.25,12.0c"],
             near_leg=[(0.4, 10.4), (0.5, 6.0), (0.7, 0.95)], far_leg=[(-0.4, 10.4), (-0.5, 6.0), (-0.7, 0.95)],
             near_arm=arm_to((1.6, 12.4), (2.75, 12.6)), near_hand=("fist", None),
             far_arm=arm_to((1.4, 13.0), (2.7, 11.0)), far_hand=("fist", None), mid=hoe)
    parts = figure(p, q)
    plinth = part(CP("-3.2,0c 4.4,0c 4.4,-1.6c -3.2,-1.6c"), detail=[] if q else [(CP("-3.2,-0.5c 4.4,-0.5c"), False)])
    box, parts = fit_box([plinth] + parts, 100, 100)
    return S("small figure holding a tool", "the answerer", box, parts, value="z-g-l")


def open_mouth(x, y, s=1.0, q=False):
    """The open mouth of the genre signs: the parted lips of 04-006, the opening solid."""
    f = lambda spec: [(x + (px - 50) * s, y + (py - 52) * s, c) for px, py, c in parse(spec)]
    upper = part(f("4,50c 20,38 38,34 50,38 62,34 80,38 96,50c 80,47 62,46 50,47 38,46 20,47"))
    lower = part(f("4,50c 20,56 38,58 50,58 62,58 80,56 96,50c 80,66 62,72 50,72 38,72 20,66"))
    gap = f("6,50c 20,47 38,46 50,47 62,46 80,47 94,50c 80,56 62,58 50,58 38,58 20,56")
    return [part(gap, solid=[gap], show=[]), upper, lower]


# 14-024 open mouth with three rising strokes: a hymn (zamlet). The open mouth with three strokes
# rising and fanning from it: the voice going up.
def s024(v, q):
    m = open_mouth(50, 78, 0.8, q)
    rays = [part(band(f"{x0},{56} {x1},{30} {x2},{6}", 4.0, 3.0, "butt", "round")) for x0, x1, x2 in ((36, 30, 22), (50, 50, 50), (64, 70, 78))]
    if q:
        rays = [part(band(f"{x0},56 {x2},8", 4.0, 3.0, "butt", "round")) for x0, x2 in ((36, 24), (50, 50), (64, 76))]
    return S("open mouth with three rising strokes", "a hymn", (100, 100), rays + m)


# 14-025 open mouth with a hand of power: a spoken spell (lekhunet). The open mouth with the
# raised open hand of the witness's sign (04-017) standing over it: a word given force.
def s025(v, q):
    from g04 import PALM_SIL
    hand = part([(28 + (px - 32) * 0.62, 2 + py * 0.62, c) for px, py, c in parse(PALM_SIL)],
                detail=[] if q else [([(28 + (px - 32) * 0.62, 2 + py * 0.62, c) for px, py, c in parse("24,70 33,74 44,72")], False)])
    m = open_mouth(60, 80, 0.72, q)
    return S("open mouth with a hand of power", "a spoken spell", (100, 100), [hand] + m)


# 14-029 chisel beside a cut stone: an inscription cut in stone (qedlet). The mason's chisel of
# the shaper's sign set to the face of a squared block on which two signs are already cut.
def s029(v, q):
    stone = part("40,30c 96,30c 96,94c 40,94c",
                 detail=[] if q else [op("48,42c 88,42c"), op("48,82c 88,82c")])
    marks = [part(circle(58, 62, 6.5, 14)), part(band("72,62 75,56 78,62 81,68 84,62 87,56", 3.0, 3.0))]
    ang = 45
    blade = part(T("0,-2.6c 16,-3.0c 22,-4.4c 22,4.4c 16,3.0c 0,2.6c", 24, 24, ang, 1.0))
    handle = part(T("-24,-4.2c 0,-4.0c 0,4.0c -24,4.2c", 24, 24, ang, 1.0),
                  detail=[] if q else [(T("-18,-4.1c -18,4.1c", 24, 24, ang, 1.0), False)])
    chips = [] if q else dots([(34, 50), (30, 55), (36, 57)], 1.3)
    return S("chisel beside a cut stone", "an inscription", (100, 100), [stone] + marks + [blade, handle] + chips)


# 14-030 mat laid smooth with a cup on it: fair, good (leg), l-g. A reed mat laid flat and smooth,
# its weave showing and its ends bound, with the footed cup standing on it.
def s030(v, q):
    mat = part("4,74c 96,74c 96,86c 4,86c",
               detail=[] if q else [op(f"{x},74c {x + 6},86c") for x in range(12, 90, 8)])
    ends = [part("2,72c 10,72c 10,88c 2,88c"), part("90,72c 98,72c 98,88c 90,88c")]
    cupp = moved(cup_kit(0, 0, 1.0, q), lambda x, y: (50 + x * 3.6, 74 + y * 3.6))
    if not q:
        cupp[1]["detail"] = [([(50 - 0.98 * U * 3.6, 74 - 1.62 * U * 3.6, True), (50 + 0.98 * U * 3.6, 74 - 1.62 * U * 3.6, True)], False)]
    return S("mat laid smooth with a cup on it", "fair, good", (100, 92), [mat] + ends + cupp, value="l-g")


SIGNS = {
    "14-001.a": sign_bowl,
    "14-001.b": lambda: s001("b", True),
}
for _id, _fn in (("003", s003), ("004", s004), ("005", s005), ("006", s006), ("007", s007), ("008", s008),
                 ("009", s009), ("011", s011), ("012", s012), ("015", s015), ("016", s016), ("017", s017),
                 ("018", s018), ("019", s019), ("020", s020), ("021", s021), ("022", s022), ("024", s024),
                 ("025", s025), ("029", s029), ("030", s030)):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"14-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 2 ========================================================================================


def roll_parts(cx, top, s, q, seal=True, tie=True):
    """The sealed roll of 14-019 lying level, its centre at x = cx and its top at y = top, scaled
    by s: the roll, the tie about its middle and the clay sealing on the knot. The entry family
    draws it at one size and place."""
    f = lambda x, y: (cx + (x - 49) * s, top + (y - 28) * s)
    roll = part("8,28c 86,28c 92,32 94,38 92,44 86,48c 8,48c 5,44 4,38 5,32",
                detail=[] if q else [(ellipse(87, 38, 4.0, 9.0, 14), True), op("10,32c 80,32c")])
    out = [roll]
    if tie:
        out.append(part("43,26c 49,26c 49,50c 43,50c"))
    if seal:
        out.append(part(circle(46, 50, 5.4, 14), detail=[] if q else [(circle(46, 50, 2.6, 10), True)]))
    return moved(out, f)


FAMILY = dict(cx=50, top=8, s=0.8)
KNOT_X = 50 + (46 - 49) * 0.8


def family_roll(q, **kw):
    return roll_parts(FAMILY["cx"], FAMILY["top"], FAMILY["s"], q, **kw)


# 14-026 open mouth beside a roll: read aloud, the Reading. The open mouth of the genre signs low
# and right, the sealed roll above it to the left at half size.
def s026(v, q):
    r = roll_parts(34, 14, 0.5, q)
    m = open_mouth(60, 78, 0.72, q)
    return S("open mouth beside a roll", "read aloud", (100, 100), r + m)


# 14-027 mourner's mouth with falling strokes: a lament (tazlet). The open mouth with three
# strokes falling below it, slanting down and away.
def s027(v, q):
    m = open_mouth(50, 30, 0.8, q)
    strokes = [part(band(f"{x0},50 {x1},72 {x2},94", 4.0, 3.0, "butt", "round")) for x0, x1, x2 in ((36, 30, 22), (50, 50, 50), (64, 70, 78))]
    if q:
        strokes = [part(band(f"{x0},50 {x2},92", 4.0, 3.0, "butt", "round")) for x0, x2 in ((36, 24), (50, 50), (64, 76))]
    return S("mourner's mouth with falling strokes", "a lament", (100, 100), strokes + m)


# 14-028 two hands on either side of a scale: a suit at law (genzat). The level balance of
# 13-033 with its pans empty, and on each side a hand rising from below the pan, palm up and
# open toward the beam, short of touching it: the two parties at the Scale.
def s028(v, q):
    bal = balance_kit(0, 0, 7.0, 6.4, q)
    hl = [part(limb([C(-5.8, 0.4), C(-5.7, 2.4)], [0.9 * U, 0.75 * U], "butt", "butt")),
          hand_kit(*C(-5.7, 2.4), -88, 0.75 * U, "raised", True, q)]
    hr = mirror_x(hl, 0.0)
    box, parts = fit_box(bal + hl + hr, 100, 100)
    return S("two hands on either side of a scale", "a suit at law", box, parts)


# 14-031 two hands clasped under a sealed roll: the entry opened, entered. The roll level, its
# cord tied; two forearms meet from the two sides below it and clasp, hand in hand, under the
# knot.
def s031(v, q):
    r = family_roll(q)
    left = [part(band("2,50 22,50 40,48", 9.0, 8.0, "butt", "butt")), hand_kit(40, 48, -4, 8.0, "fist", False, q)]
    right = [part(band("98,50 78,50 58,48", 9.0, 8.0, "butt", "butt")), hand_kit(58, 48, 184, 8.0, "raised", True, q)]
    return S("two hands clasped under a sealed roll", "the entry opened", (100, 60), r + left + right)


# 14-032 sealed roll resting in the closing bar: the entry closed. The closing bar of 16-014 drawn
# as a tray, its two ends turned up, the roll lying in it.
def s032(v, q):
    r = family_roll(q)
    tray = part("4,14c 11,14c 11,32c 89,32c 89,14c 96,14c 96,40c 4,40c")
    return S("sealed roll resting in the closing bar", "the entry closed", (100, 44), [tray] + r)


# 14-033 sealed roll, its cord cut: the entry short, failed. The roll level; the cord knotted on
# the roll runs to the middle and ends there in a frayed cut, the other cut end hanging loose
# below the roll at the left, frayed the same way. No seal.
def s033(v, q):
    r = family_roll(q, seal=False, tie=False)
    knot_ = ellipse(70, 25, 3.2, 2.6, 10)
    cord1 = part(band("70,25 62,28 54,29", 2.6, 2.4, "butt", "butt"))
    cord2 = part(band("30,24.5 29,33 25,41", 2.6, 2.4, "butt", "butt"))
    fray = [part(None, detail=[op("54,29 50,26.6"), op("54,29 49.6,29.6"), op("54,29 50.4,32.4"),
                               op("25,41 22.6,45"), op("25,41 25.4,45.6"), op("25,41 28,44.6")])]
    return S("sealed roll, its cord cut", "the entry short", (100, 50), r + [cord1, cord2, part(knot_, solid=[knot_])] + fray)


# 14-034 sealed roll over a gap in a bar: the entry open, one side written and the other blank.
# The roll level, its cord tied; beneath it the two bars of 16-015, the gap under the knot.
def s034(v, q):
    r = family_roll(q)
    a = part(f"6,36c {KNOT_X - 6},36c {KNOT_X - 10},46c 6,46c")
    b = part(f"{KNOT_X + 10},36c 94,36c 94,46c {KNOT_X + 6},46c")
    return S("sealed roll over a gap in a bar", "the entry open", (100, 50), r + [a, b])


# 14-035 sealed roll before a seated judge with a balance: the entry heard at the Genzet. A small
# seated man in a linen kilt on a block seat, facing right, holding up a hand-balance by its
# post, beam level; the roll lies before him on a low line at the height of his knees.
def s035(v, q):
    from g01 import STOOL_KILT, arm_to
    seat = block_kit(-2.2, 0.0, 1.2, 3.9, q)
    bx, by = 7.0, 8.9
    bal = balance_kit(bx, by, 3.6, 3.4, True)
    p = dict(neck=(0.5, 11.6), waist=(0.0, 7.6), kilt_spec=STOOL_KILT, kilt_detail=["-1.25,7.1 1.35,7.1"],
             near_leg=[(0.5, 4.6), (3.6, 4.8), (3.7, 0.95)], far_leg=[(0.0, 4.5), (3.0, 4.9), (2.9, 0.95)],
             near_arm=arm_to((3.8, 8.4), (bx, by + 0.6)), near_hand=("fist", None),
             far_arm=[(0.6, 7.6), (3.0, 7.2)], far_hand=("hang", 25), back=[seat], mid=bal)
    fig_parts = figure(p, q)
    line_y = 4.8 * U
    shelf = part(CP("8.0,4.8c 16.4,4.8c 16.4,4.35c 8.0,4.35c"))
    k = 7.0 * U / 90.0
    rp = roll_parts(12.3 * U, -line_y - 27.4 * k, k, q)
    box, parts = fit_box(fig_parts + [shelf] + rp, 100, 100)
    return S("sealed roll before a seated judge with a balance", "the entry heard at the Genzet", box, parts)


# 14-036 sealed roll at the foot of the level tablets: the entry at the Weighing. Qe'aret's two
# tablets level on the beam over the post at the left, the roll lying level at the post's foot at
# the right.
def s036(v, q):
    from g03 import account_tablet
    base = part("30,92c 70,92c 70,96c 30,96c")
    post = part("47.6,92c 52.4,92c 52.4,60c 47.6,60c")
    cap = part("42,60c 58,60c 50,52.5c", solid=[] if q else ["42,60c 58,60c 50,52.5c"])
    beam = part("8,48c 92,48c 92,52.5c 8,52.5c")
    em = [base, post, cap, beam] + account_tablet(12, 34, 16, 48, True, q) + account_tablet(66, 88, 16, 48, False, q)
    em = moved(em, lambda x, y: (x * 0.75, 25 + y * 0.75))
    r = roll_parts(78, 97 - 27.4 * 0.42, 0.42, q)
    return S("sealed roll at the foot of the level tablets", "the entry at the Weighing", (100, 100), em + r)


for _id, _fn in (("026", s026), ("027", s027), ("028", s028), ("031", s031), ("032", s032), ("033", s033),
                 ("034", s034), ("035", s035), ("036", s036)):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"14-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 3 ========================================================================================

from g01 import register  # noqa: E402


def done(out, w, h, subject, gloss):
    box, out = fit_box(out, w, h)
    return S(subject, gloss, box, out)


# 14-002 storage jar (Khelathi): jar. The tall store jar of the granary court, broad at the
# shoulder and narrowing to a rounded foot, the short neck with its rolled rim, a cord band at the
# shoulder; no handles. Not the amphora of 14-003.
def s1402(v, q):
    body = part("36,16c 64,16c 66,22 80,30 86,44 84,62 74,80 60,92 40,92 26,80 16,62 14,44 20,30 34,22",
                detail=[] if q else [op("18,36 50,40 82,36"), op("17,41 50,45 83,41")])
    rim = part("32,8c 68,8c 68,16c 32,16c")
    return done([body, rim], 80, 100, "storage jar", "jar")


# 14-010 basket of fruit (Khelathi): fruit, harvest. A round woven basket heaped with round fruit,
# a fig and a cluster of dates on top.
def s1410(v, q):
    fruit = [tint(part(circle(x, y, r, 14)), c) for x, y, r, c in
             ((26, 44, 10, "plant"), (46, 38, 11, "red"), (68, 42, 10, "plant"), (36, 26, 8, "red"), (58, 24, 8, "gold"))]
    basket = part("6,48c 94,48c 90,68 76,84 50,88 24,84 10,68",
                  detail=[] if q else [op("10,58 50,62 90,58"), op("16,70 50,74 84,70")] +
                                      [op(f"{x},48 {x - 2},{86 - abs(x - 50) * 0.3}") for x in (30, 50, 70)])
    return done(fruit + [tint(basket, "cord")], 100, 92, "basket of fruit", "fruit, harvest")


# 14-013 milk jar (Khelathi): milk. A round-bellied jug in a carrying net of cord, the netting
# drawn as a lattice over the belly, the loop of the net above, and a leaf stopping its mouth.
def s1413(v, q):
    body = part("40,30c 60,30c 62,36 76,44 80,60 74,78 60,88 40,88 26,78 20,60 24,44 38,36")
    net = part(None, detail=[op("26,50 50,46 74,50"), op("22,64 50,62 78,64")] +
                            ([] if q else [op("38,36 32,60 36,84"), op("50,34 50,88"), op("62,36 68,60 64,84")]))
    leaf = tint(part("42,30c 46,18 50,12 54,18 58,30c"), "plant")
    loop = tint(part(None, detail=[op("34,40 32,22 40,8 50,5 60,8 68,22 66,40")]), "cord")
    return done([loop, body, tint(net, "cord"), leaf], 80, 100, "milk jar", "milk")


# 14-014 honey pot (Khelathi): honey. A squat lidded pot, a drop of honey running from under its
# lid down the side, the knob on the lid.
def s1414(v, q):
    body = part("16,44c 84,44c 92,58 88,76 74,88 50,92 26,88 12,76 8,58")
    lid = part("12,36c 88,36c 88,44c 12,44c")
    knob = part("44,36c 44,28 50,24 56,28 56,36c")
    drip = tint(part("70,44c 76,44c 76,58 73,62 70,58c", solid=["70,44c 76,44c 76,58 73,62 70,58c"]), "gold")
    return done([body, lid, knob, drip], 90, 80, "honey pot", "honey")


# 14-023 incense cone (Khelathi): incense. A cone of resin set on a little dish, its sides ringed
# where it was moulded.
def s1423(v, q):
    cone = tint(part("50,6c 70,74c 30,74c", detail=[] if q else [op("44,30 56,30"), op("40,48 60,48"), op("36,62 64,62")]), "gold")
    dish = part("16,74c 84,74c 78,86 50,90 22,86")
    return done([cone, dish], 70, 100, "incense cone", "incense")


register(SIGNS, "14", [("002", s1402, 2), ("010", s1410, 2), ("013", s1413, 2), ("014", s1414, 2), ("023", s1423, 2)])

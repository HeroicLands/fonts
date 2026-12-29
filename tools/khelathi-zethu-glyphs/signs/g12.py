# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 12: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _local, _unit  # noqa: F401


def barge(full):
    parts = []
    if full:
        parts.append(part(band("20,6 12,30 6,46", 2.6, 2.6)))
        parts.append(part("2,48c 5,40 8,37 11,41 8,50 4,52c"))
    hull = part("4,16c 11,16c 12,28c 88,28c 89,16c 96,16c 94,40c 6,40c",
                detail=[op("8.5,32 91.5,32"), op("7.5,36 92.5,36")] if full else [])
    parts.append(hull)
    if full:
        parts.append(part("38,15c 66,15c 66,28c 38,28c", detail=[op("48,28c 48,20c 56,20c 56,28c")]))
        parts.append(part("35,11c 69,11c 69,15c 35,15c"))
        parts.append(part("17,10c 20,10c 20,28c 17,28c"))
    else:
        parts.append(part("49,18c 52,18c 52,28c 49,28c"))
    return parts


def sign_barge():
    return sign("barge", "the barge", 12, (100, 52), barge(True), note="flat hull, square ends, cabin and steering oar")


def sign_barge_b():
    return sign("barge_b", "the barge (second variant)", 12, (100, 52), barge(False), note="hull and mast stump only: the quick cut")



def S(key, name, box, parts, value=None, note=""):
    return sign(key, name, 12, box, parts, value=value, note=note)


def dark(x0, y0, x1, y1):
    return f"{x0},{y0}c {x1},{y0}c {x1},{y1}c {x0},{y1}c"


# 12-002 reed boat, upturned ends: reed boat. The bound reed boat of the hunters' signs at full
# size: both ends swept up, lashed at intervals, the bundle line along it.
def s002(v, q):
    hull = moved([reedboat_kit(0.0, 20.0, 2.5, q, 6)], lambda x, y: (x + 3, y + 30))
    return S("reed boat, upturned ends", "reed boat", (100, 33), hull)


# 12-003 papyrus raft, upturned ends: raft; the sound p. The thin flat raft of bound papyrus,
# its stern curled up high and its bow lifted low, lashed across.
def s003(v, q):
    return S("papyrus raft, upturned ends", "raft", (100, 40), [raft_kit(0, -1, q)], value="p")


# 12-004 raft with a load: laden raft; the sound b. The papyrus raft with a corded bale on its
# deck, knotted at the top.
def s004(v, q):
    raft = raft_kit(0, 18, q)
    bale = part("34,50c 32,41 35,31 42,26 50,24.5 58,26 65,31 68,41 66,50c",
                detail=[] if q else [op("43,26.2 40,38 41,50"), op("57,26.2 60,38 59,50"), op("33.3,38 50,40 66.7,38")])
    knot = part(ellipse(50, 23.5, 3.4, 2.6, 10), solid=[ellipse(50, 23.5, 3.4, 2.6, 10)])
    return S("raft with a load", "the laden raft", (100, 60), [raft, bale, knot], value="b")


# 12-005 sail on its spar: sail; the sound s. A rig standing alone: the mast, the long yard
# slung slantwise down to the right, and the seamed sail set between it and the boom.
def s005(v, q):
    return S("sail on its spar", "sail", (100, 100), rig_kit(False, q), value="s")


# 12-006 furled sail with its tuck: furl, take in; the sound z. The rig of 12-005 with the sail
# taken in: the cloth rolled tight along the underside of the yard and lashed to it by four
# ties, each tie a turn round yard and roll together. a: the roll's folds drawn between the
# ties. b: the quick cut, the folds dropped and three ties.
def s006(v, q):
    mast = part("24,10c 29,10c 29,92c 24,92c")
    foot = part("16,92c 38,92c 38,97c 16,97c")
    boom = part("26.5,80c 92,80c 92,84.5c 26.5,84.5c")
    yard_spec = "8,10 52,38 90,62"
    roll_spec = "12.6,19.4 50.4,43.2 84.6,64.6"
    yard = part(band(yard_spec, 3.6, 3.0, "round", "round"))
    roll = part(band(roll_spec, 8.4, 8.4, "round", "round", step=1.0))
    out = [mast, foot, boom, roll, yard]
    ties = (0.12, 0.37, 0.63, 0.88) if not q else (0.18, 0.5, 0.82)
    sm = centre(roll_spec, 0.5)
    folds = []
    for t in ties:
        p, d, _ = min(sm, key=lambda e: abs(e[2] - t))
        ux, uy = _unit(*d)
        nx, ny = uy, -ux  # toward the yard
        a = (p[0] - nx * 5.4, p[1] - ny * 5.4)
        b = (p[0] + nx * 8.6, p[1] + ny * 8.6)
        pb = polyband([(a[0], a[1], True), (b[0], b[1], True)], 2.6)
        out.append(part(pb, solid=[pb]))
    if not q:
        for t0, t1 in zip(ties, ties[1:]):
            t = (t0 + t1) / 2
            p, d, _ = min(sm, key=lambda e: abs(e[2] - t))
            ux, uy = _unit(*d)
            nx, ny = uy, -ux
            folds.append(op([(p[0] - nx * 4.2 - ux * 3.0, p[1] - ny * 4.2 - uy * 3.0, False),
                             (p[0] - ux * 0.6, p[1] - uy * 0.6, False),
                             (p[0] + nx * 4.2 - ux * 3.0, p[1] + ny * 4.2 - uy * 3.0, False)]))
        roll["detail"] = folds
    return S("furled sail with its tuck", "furl, take in", (100, 100), out, value="z")

# 12-007 punting pole with a forked foot: pole, push; the sound r. The long pole held slant,
# its butt knobbed, its foot split into the fork that grips the river bed, bound above the fork.
def s007(v, q):
    pole = part(band("13,7 27,46 39.5,81", 4.4, 4.6, "round", "butt"))
    tines = [part(band("39.5,80 37.5,89 33,97", 3.4, 2.4, "butt", "round")),
             part(band("39.5,80 45,88 50,94", 3.4, 2.4, "butt", "round"))]
    out = tines + [pole]
    if v == "a":
        b = polyband("35.6,77.6c 42,75.4c", 3.2)
        out.append(part(b, solid=[b]))
    out.append(part(circle(12.4, 6, 3.6, 12)))
    return S("punting pole with a forked foot", "pole, push", (60, 100), out, value="r")


# 12-009 mooring post with a rope turn: moor, tie up; the sound th. The mooring post sunk in
# the bank, a rope taken twice round it and led off to the boat.
def s009(v, q):
    behind = [part(band("38,49 29,47 20,46", 4.0, 4.0)), part(band("38,59 29,57 20,56", 4.0, 4.0))]
    post = part("22,15c 36,15c 36,88c 22,88c", detail=[] if q else [op("26,22 26.6,80")])
    cap = part("19.5,15c 20.5,8 25,4.5 29,4 33,4.5 37.5,8 38.5,15c")
    front = [part(band("18.6,39 29,43 39.4,49", 4.0, 4.0, "round", "butt")),
             part(band("18.6,49 29,53 39.4,59", 4.0, 4.0, "round", "butt"))]
    lead = part(band("39,59 46,62.5 51.5,70 54,82", 4.0, 3.6, "butt", "round"))
    gnd = part("4,88c 56,88c 56,93c 4,93c")
    return S("mooring post with a rope turn", "moor, tie up", (60, 96), behind + [post, cap] + front + [lead, gnd], value="th")


# 12-011 coiled tow-rope: tow, haul. The heavy rope laid down in a flat coil, seen from above
# and in front, its lay shown along it, the end led out to the right.
def s011(v, q):
    cx, cy = 46, 30
    pts = []
    turns, r0, r1, k = 2.75, 6.0, 40.0, 0.56
    n = 160
    for i in range(n + 1):
        t = i / n
        a = math.pi + 2 * math.pi * turns * t
        r = r0 + (r1 - r0) * t
        pts.append((cx + r * math.cos(a), cy + k * r * math.sin(a)))
    ex, ey = pts[-1]
    tail = [(ex + 4, ey - 0.3), (ex + 10, ey - 1.5), (98, ey - 4)]
    spec = [(x, y, False) for x, y in pts + tail]
    w = 4.4
    rope = part(band(spec, w, w, "round", "butt", step=1.2))
    if not q:
        lay = []
        sm = centre(spec, 1.0)
        for j in range(0, len(sm), 4):
            (px, py), d, _ = sm[j]
            ux, uy = _unit(*d)
            nx, ny = -uy, ux
            a = (px + nx * w * 0.38 - ux * 1.1, py + ny * w * 0.38 - uy * 1.1)
            b = (px - nx * w * 0.38 + ux * 1.1, py - ny * w * 0.38 + uy * 1.1)
            lay.append(op([(a[0], a[1], True), (b[0], b[1], True)]))
        rope["detail"] = lay
    return S("coiled tow-rope", "tow, haul", (100, 56), [rope])


# 12-012 procession barge with a shrine: the god's barge. The flat barge of the river carrying
# the god's closed house on its stand, the god's disk standing over it and the god's standard
# flying at the stern. No carrying poles and no beast-headed ends: it is the river's own barge.
def s012(v, q):
    hull = barge_hull_kit(4, 96, 58, 70, 12, q)
    stand = part("34,52c 66,52c 66,58c 34,58c")
    box = part("39,32c 61,32c 61,52c 39,52c")
    roof = part("35,27c 65,27c 65,32c 35,32c")
    door = part("45,39c 55,39c 55,52c 45,52c", solid=[circle(50, 45.5, 2.8, 10)])
    rod = part("48.6,20c 51.4,20c 51.4,27c 48.6,27c")
    disk = part(circle(50, 15, 5.6, 16), detail=[] if q else [(circle(50, 15, 3.0, 12), True)])
    out = [hull, stand, box, roof, door, rod, disk]
    if v == "a":
        out = banner_kit(17, 6, 58, 0.42, q) + out
    return S("procession barge with a shrine", "the god's barge", (100, 72), out)


# 12-014 barge laden with sacks: cargo, trade. The flat barge with its steering oar, sacks of
# grain stacked amidships, tied at the neck.
def s014(v, q):
    hull = barge_hull_kit(4, 96, 42, 54, 12, q)
    sacks = []
    for x in (42, 56):
        sacks += sack_kit(x, 30, 16, 12, q)
    for x in (35, 49, 63):
        sacks += sack_kit(x, 42, 16, 12, q)
    oar = steer_oar_kit(0, 14) if v == "a" else []
    return S("barge laden with sacks", "cargo, trade", (100, 68), oar + [hull] + sacks)


# 12-015 sledge with a block, rope in front: sledge, move a block. A cut block lashed down on a
# wooden sledge whose runner curls up in front, the hauling rope running forward from its nose.
def s015(v, q):
    runner = part("4,52c 66,52c 73,50.5 78,45 80,38c 76,38c 74,43 70,46 64,47c 4,47c")
    deck = part("6,42c 66,42c 66,47c 6,47c", detail=[] if q else [op(f"{x},42c {x},47c") for x in (16, 26, 36, 46, 56)])
    block = part("12,12c 60,12c 60,42c 12,42c",
                 detail=[] if q else [op("26,36 34,24"), op("38,38 46,26")])
    lash = [part(polyband("19,10c 19,47c", 1.8)), part(polyband("53,10c 53,47c", 1.8))]
    rope = part(band("79,40 86,43 93,42.5", 2.6, 2.6, "butt", "butt"))
    loop = part(ellipse(95.5, 42, 3.2, 3.8, 12))
    return S("sledge with a block, rope in front", "sledge, move a block", (100, 56), [block, deck] + lash + [runner, rope, loop])


# 12-016 two oars shipped across a boat: at peace (legez). A light boat with two oars laid
# crosswise over it, blades up and out, nobody rowing.
def s016(v, q):
    inv = lambda x, y: (x / U, -y / U)
    oars = oar_kit(inv(16, 44), inv(95, 6), 3.4, 0.6, q) + oar_kit(inv(84, 44), inv(5, 6), 3.4, 0.6, q)
    hull = part("5,30c 14,34 32,36 50,36 68,36 86,34 95,30c 92,40 80,47 50,49 20,47 8,40",
                detail=[] if q else [op("12,38 50,41.5 88,38")])
    return S("two oars shipped across a boat", "legez, at peace", (100, 52), oars + [hull], value="l-g-z")


SIGNS = {
    "12-001.a": sign_barge,
    "12-001.b": sign_barge_b,
}
for _id, _fn in (("002", s002), ("003", s003), ("004", s004), ("005", s005), ("006", s006), ("007", s007), ("009", s009),
                 ("011", s011), ("012", s012), ("014", s014), ("015", s015), ("016", s016)):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"12-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 3 ========================================================================================

from g01 import register  # noqa: E402


# 12-008 steering oar (Khelathi): steer, lead. The great steering oar alone, slanting down to the
# right: the tiller bar standing up from the top of the loom, the long shaft, and the broad blade
# at its foot with a rib along it.
def s1208(v, q):
    shaft = part(band("14,10 50,54 70,78", 4.0, 3.4, "butt", "butt"))
    tiller = part(band("16,12 10,26", 3.0, 3.0, "butt", "round"))
    blade = part("66,72c 80,78 94,90 96,98 88,98 72,90 64,80c", detail=[] if q else [op("68,78 90,96")])
    grip = part(None, detail=[] if q else [op("24,18 28,22"), op("28,22 32,26")])
    box, out = fit_box([shaft, tiller, grip, blade], 100, 100)
    return S("steering oar", "steer, lead", box, out)


# 12-010 anchor stone with a rope (Khelathi): anchor, hold. A heavy stone shaped like a short
# tapering slab, pierced near its top, the rope through the hole and rising in a slack curve.
def s1210(v, q):
    stone = part("28,40c 72,40c 80,94c 20,94c", detail=[] if q else [op("30,58 36,62"), op("62,74 68,78")])
    hole = part(circle(50, 52, 6, 14))
    rope = part(band("50,46 52,30 62,16 74,10 84,4", 3.0, 3.0, "butt", "butt", step=1.0),
                detail=[] if q else [op("54,28 57,30"), op("62,18 64,20"), op("72,10 74,13")])
    knot = part(circle(50, 58, 4, 10), solid=[circle(50, 58, 4, 10)])
    box, out = fit_box([tint(stone, "stone"), hole, tint(rope, "cord"), tint(knot, "cord")], 70, 100)
    return S("anchor stone with a rope", "anchor, hold", box, out)


# 12-013 ferry with a ramp (Khelathi): ferry, crossing. A broad flat ferry on the water, a post at
# either end, and the boarding ramp let down from its bow on to the bank at the right.
def s1213(v, q):
    hull = part("6,48c 64,48c 60,62c 12,62c", detail=[] if q else [op("8,54 62,54")])
    posts = [part("12,30c 16,30c 16,48c 12,48c"), part("54,30c 58,30c 58,48c 54,48c")]
    rail = part(None, detail=[op("14,32 56,32")])
    ramp = part("62,46c 66,44c 92,58c 88,62c")
    bank = tint(part("80,60c 98,56c 98,74c 76,74c"), "pottery")
    water = tint(part(None, detail=[ripple(2, 78, 68, 1.6, 7)]), "water")
    box, out = fit_box([bank, water] + posts + [rail, hull, ramp], 100, 60)
    return S("ferry with a ramp", "ferry, crossing", box, out)


register(SIGNS, "12", [("008", s1208, 2), ("010", s1210, 2), ("013", s1213, 2)])

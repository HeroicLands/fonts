# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 5: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _local, _unit  # noqa: F401


def sign_hippo():
    # The river-horse half under the waterline: back, head, ear, eye and nostril above it.
    body = part("4,40c 9,30 20,18 36,13 52,13 62,17 68,15 70,9 73,8.5 75,13 80,14 86,19 92,22 96,27 98,33 97,40c",
                show=[(parse("4,40c 9,30 20,18 36,13 52,13 62,17 68,15 70,9 73,8.5 75,13 80,14 86,19 92,22 96,27 98,33 97,40c"), False)],
                detail=[op("80,20.5c 83,18.5 86,20.5c 83,22", True), op("62,18 64,24 63,30"), op("71,12 72,15")],
                solid=[circle(83, 20.4, 0.9, 8), ellipse(93.5, 25.5, 1.5, 0.9, 8, -30)])
    water = part(None, detail=[op("0,40 100,40"), op("8,47 22,45 36,47 50,45 64,47 78,45 92,47"),
                               op("20,53 34,51 48,53 62,51 76,53")])
    return sign("hippo", "the river-horse", 5, (100, 55), [body, water], note="half under, as the river shows it")


def S(key, name, box, parts, value=None, note=""):
    return sign(key, name, 5, box, parts, value=value, note=note)


def three(fn):
    return {"a": lambda: fn("a", False), "b": lambda: fn("b", True), "c": lambda: fn("c", False)}


def hippo_quick():
    return quick_cut(sign_hippo(), keep=(1,))


def hippo_one_ripple():
    sgn = sign_hippo()
    parts = list(sgn["parts"])
    parts[1] = part(None, detail=[op("0,40 100,40"), op("12,48 26,46 40,48 54,46 68,48 82,46 94,48")])
    return dict(sgn, parts=parts)


# 05-004 two oxen under a yoke (E167): yoke, plough. The far ox a step ahead and above the near
# one; the yoke-bar across both necks. Variant c adds the plough-beam running back from the yoke.
def s004(v, q):
    far = ox_kit(9, -2, 0.86, True)
    near = ox_kit(0, 8, 0.86, q)
    yoke = part("58,31c 86,24c 87,27.6c 59,34.6c")
    pegs = [] if q else [part("64.5,33.4c 67,32.8c 67.5,38c 65,38.6c"), part("75,30.8c 77.5,30.2c 78,35.6c 75.5,36.2c")]
    extra = []
    if v == "c":
        extra = [part(band("60,33 40,30 20,28 4,28", 2.6, 2.2, "butt", "butt"))]
    return S("two oxen under a yoke", "yoke, plough", (100, 100), extra + far + near + pegs + [yoke])


# 05-005 horse, standing (E006A): horse. c: bridled, the reins hanging.
def s005(v, q):
    legs = beast_leg("62,54 61,72 59,89", 5.4, 2.8) + beast_leg("33,56 35,66 30,78 31,89", 6.4, 2.8)
    near = beast_leg("69,54 71,72 72,89", 5.4, 2.8) + beast_leg("24,54 29,66 22,78 24,89", 7.0, 2.8)
    tail = part(band("15,39 9,50 7,64 9,77", 5.0, 2.2, "butt", "round", step=2.0),
                detail=[] if q else [op("10,50 8,62"), op("13,46 11,60")])
    body = part("14,42c 19,36 33,35 48,36 60,33 66,26 71,17 76,10 78.5,5.5c 80.5,9.5 84,12 90,19.5 95,27 96.5,31.5 "
                "93,34 87,31 81,27 76,31 72,41 70,51 66,57 50,59 32,59 20,57 15,50",
                detail=[] if q else [op("83.5,17.8c 85.6,16.4 87.6,18c 85.6,19", True), op("76,31 79,40")],
                solid=[circle(85.6, 17.8, 0.9, 8), ellipse(94.2, 30.4, 0.9, 0.6, 8, 40)])
    mane = part("61,34c 64,26 69,17 74,10 77.5,6c 76,12 72,20 68,28 65,35c",
                detail=[] if q else [op("64,30 67.5,31"), op("67,24 70.5,25"), op("70,18 73.5,19")])
    ear = part("78,8c 80,1c 82,8.5c")
    out = legs + [tail] + near + [body, mane, ear]
    if v == "c":
        out.append(part(None, detail=[op("80,25 86,22 93,29"), op("82,26 88,32 94,31"), op("84,28 78,40 72,46 66,48")]))
    return S("horse, standing", "the horse", (100, 100), out)


# 05-006 donkey, standing (E007): donkey, carrier. c: the panniers slung across its back.
def s006(v, q):
    legs = beast_leg("60,60 59,76 58,90", 4.6, 2.4) + beast_leg("32,60 33,70 29,80 30,90", 5.6, 2.4)
    near = beast_leg("66,60 67,76 68,90", 4.6, 2.4) + beast_leg("24,58 28,70 22,80 24,90", 6.0, 2.4)
    tail = part(band("16,45 12,56 11,68", 1.8, 1.4, "butt", "butt"))
    tuft = part("11,67 13.5,70 13,75 11,77 9,75 8.6,70")
    ears = [part("74,24c 66,8 67,5 70,5 78,22c"), part("79,23c 75,6 77,3.5 80,4.5 82.5,23c",
                                                         detail=[] if q else [op("78.6,9 80.2,20")])]
    body = part("16,46c 22,40 38,40 54,40 63,37 70,30 76,24 81,22 86,24 93,33 96,39 95,43 90,44 84,40 79,38 "
                "75,44 72,53 67,61 52,63 34,63 22,61 16,55",
                detail=[] if q else [op("83.5,28.6c 85.4,27.4 87.2,28.8c 85.4,29.7", True), op("64,38 66,48"),
                                     op("40,52c 64,52c")][:2],
                solid=[circle(85.4, 28.6, 0.85, 8), ellipse(93.8, 40, 0.9, 0.6, 8, 40)])
    mane = part("63,37c 67,30 72,25 77,22c 77,25 73,29 68,35 65,39c")
    if not q:
        body["detail"].append(op("30,58c 40,52 54,52 62,57c")) if False else None
    out = legs + [tail, tuft] + near + [ears[0], body, mane, ears[1]]
    if v == "c":
        out += [part("30,40c 40,37 52,38c 54,48 52,58 42,60 32,58 28,48",
                     detail=[] if q else [op("31,49 53,49")]), part("38,36c 46,36c 46,40.5c 38,40.5c")]
    return S("donkey, standing", "the donkey", (100, 100), out)


# 05-014 jackal, lying, tail down (E015): the jackal of the drying beds; Hezmu'iri. Lying on a
# low plain block, forelegs out before it, the tail hanging over the block's edge. c: on the
# bare ground, the tail laid along it.
def s014(v, q):
    out = []
    if v != "c":
        out.append(part("14,80c 96,80c 96,94c 14,94c", detail=[] if q else [op("14,84c 96,84c")]))
        tail = part(band("20,70 13,74 10,82 10,96", 3.8, 2.4, "butt", "round", step=2.0))
    else:
        out.append(part("4,80c 98,80c 98,84c 4,84c"))
        tail = part(band("20,70 12,74 6,78 2,79", 3.8, 2.4, "butt", "round", step=2.0))
    far_ear = part("66,36c 66,18c 72,33c")
    far_leg = part(band("62,74 76,77 90,77", 4.0, 3.2, "butt", "butt"))
    body = part("18,80c 16,72 22,64 34,61 48,62 58,60 63,52 65,42 68,32 71,14c 75,28 78,32 86,37 95,41.5c "
                "92,45 86,45.5 80,47 75,50 73,58 72,68 70,74 70,80c",
                detail=[] if q else [op("80,41 93,43"), op("70.5,20 72,28"), op("56,66 62,72 64,80")],
                solid=[ellipse(76.6, 37.2, 1.4, 0.9, 8, 15)])
    near_leg = part(band("64,76 78,79.2 94,79.2", 4.0, 3.2, "butt", "butt"))
    out += [tail, far_ear, far_leg, body, near_leg]
    return S("jackal, lying, tail down", "the jackal", (100, 100), out)


# 05-024 baboon (E032): baboon. Squatting on its haunches, the forearm on the knee, the heavy
# mane on the shoulders, the tail behind. c: the near hand raised to the mouth.
def s024(v, q):
    tail = part(band("24,88 14,92 8,88 6,80", 3.2, 2.2, "butt", "round", step=2.0))
    torso = part("22,94c 18,80 19,64 24,50 32,40 44,34 56,33 64,38 66,50 64,62 62,74 60,94c")
    shin = part("62,72c 70,72c 72,91c 82,91.5 84,96c 62,96c")
    thigh = part("30,94c 30,82 36,72 48,67.5 60,67 68,69 71,74 69,82c 62,82 60,90 58,94c",
                 detail=[] if q else [op("42,82 54,78")])
    mane = part("34,42c 44,33 54,30 62,31 67,38 67,47 63,55c 59,51c 56,57c 52,52c 48,58c 44,52c 40,57c 37,51c 32,56c 31,48",
                detail=[] if q else [op("44,38 42,48"), op("52,36 51,46"), op("60,38 60,48")])
    head = part("57,31c 58,22 64,16.5 72,15.5 80,18 88,20.5 94,23c 96,30 95.5,36c 88,38.5 79,38.5 70,38 63,36",
                detail=[] if q else [op("67.4,22.6c 70,20.6 72.6,22.4c"), op("88,34 94,33.6")],
                solid=[circle(70, 23.6, 1.2, 8), ellipse(93.4, 27.4, 1.0, 0.7, 8)])
    if v != "c":
        arm = part(band("60,47 62,58 65,69", 6.4, 4.6, "butt", "butt"))
        hand = part("62.6,67c 71,66.5 75.5,68.5 75.5,71.5 71.5,73 63.4,72c")
    else:
        arm = part(band("60,47 70,54 80,47 86,40", 6.4, 4.6, "butt", "butt"))
        hand = part("83.8,42c 86,36 89,35.6 90,38.5 88.4,43c")
    return S("baboon", "the baboon", (100, 100), [tail, torso, shin, thigh, mane, arm, head, hand])


# 05-035 bull's head (F001): head of an ox, offering. In profile, cut at the neck. c: the horns
# garlanded with a cord for the offering.
def s035(v, q):
    far_horn = part(band("50,26 45,15 48,6", 4.0, 1.4, "butt", "point"))
    ear = part("44,32c 30,26 24,30 30,35 42,38c", detail=[] if q else [op("30,31 40,34")])
    head = part("28,36c 40,28 54,25 64,28 74,34 84,44 92,54 95,62 93,68 86,70 78,66 70,64 60,68 48,74 32,78c",
                detail=[] if q else [op("62.5,38.4c 65.5,36.6 68.4,38.8c 65.6,40", True), op("86,64 92,64"), op("54,46 60,58")],
                solid=[circle(65.6, 38.5, 1.2, 8), ellipse(90.6, 60.4, 1.3, 0.9, 8, -30)])
    horn = part(band("56,27 52,15 58,6 66,4", 4.6, 1.4, "butt", "point"))
    out = [far_horn, ear, head, horn]
    if v == "c":
        out.append(part(None, detail=[op("52,22 57,20 62,22"), op("46,24 50,26.6"), op("57,21 56,28 58,32")]))
        out.append(part(circle(58, 33, 1.8, 10), solid=[circle(58, 33, 1.8, 10)]))
    return S("bull's head", "the ox's head", (100, 100), out)


# 05-040 long-bodied river cat, swimming (Khelathi): river cat. The great river cat the
# Zeghet'Nelgu hunt, swimming with the waterline across its flank: a cat's round head held up,
# two pointed ears, the short muzzle with its whiskers, the long body, the legs paddling below,
# and the long tail raised behind with its dark rings. b: the quick cut, one whisker less and
# the lower ripple dropped. c: a fish held crosswise in its jaws.
CAT_TAIL = "26,43 16,40 9,33 7,23 10,14 15,9"


def s040(v, q):
    legs = [part(band("61,48 66,55 73,58", 3.8, 3.0, "butt", "round")),
            part(band("38,50 32,57 23,60", 3.8, 3.0, "butt", "round")),
            part(band("31,48 22,53 11,54", 4.4, 3.2, "butt", "round")),
            part(band("67,45 76,50 87,50", 4.4, 3.2, "butt", "round"))]
    tail = part(band(CAT_TAIL, 4.8, 4.8, "butt", "round", step=1.0))
    rings = []
    for t0, t1 in ((0.30, 0.38), (0.50, 0.58), (0.70, 0.78), (0.89, 0.97)):
        pc = band_piece(CAT_TAIL, 4.8, t0, t1)
        rings.append(dict(pc, solid=[pc["sil"]], knock=False))
    body = part("23,46 28,40 40,38 52,39.5 62,36.5 70,32 74,40 71,48 61,52 47,50.5 34,52 26,51")
    far_ear = part("72.5,26c 73.5,15c 79,23.5c")
    head = part("68,30 72,24.5 79,22.5 86,24 89.5,28.5 92,32c 91.4,35.4 88.6,37.6 83,39.6 76,40 70,38",
                detail=[] if q else [op("92,32.4 89,34.2")],
                solid=[ellipse(83.4, 28.6, 1.5, 1.1, 10, -10)])
    near_ear = part("77,23.5c 80,12c 85,23.5c", detail=[] if q else [op("79.2,21 80.2,16.5")])
    wh = [op("88,33.2 99,30.6"), op("88,34.6 99.4,35.2")] + ([] if q else [op("87.6,36 97.6,39.4")])
    whiskers = part(None, detail=wh)
    out = legs + [tail] + rings + [body, far_ear, head, near_ear, whiskers]
    if v == "c":
        fish = part("84,30c 87,34 89,40 88,48 86,52c 83,48 82,40 83,34",
                    detail=[op("85.4,36 85.6,46")])
        ftail = part("86,52c 82,58c 90,58c")
        out += [fish, ftail]
    water = [ripple(0, 100, 44, 1.4, 12)]
    if not q:
        water.append(ripple(8, 92, 70, 1.6, 8))
    out.append(part(None, detail=water))
    box, out = fit_box(out, 100, 100)
    return S("long-bodied river cat, swimming", "the river cat", box, out)

SIGNS = {
    "05-018.a": sign_hippo,
    "05-018.b": hippo_quick,
    "05-018.c": hippo_one_ripple,
}
for _id, _fn in (("004", s004), ("005", s005), ("006", s006), ("014", s014), ("024", s024), ("035", s035),
                 ("040", s040)):
    for _v, _f in three(_fn).items():
        SIGNS[f"05-{_id}.{_v}"] = _f


# == signs 2 ========================================================================================


# 05-001 bull, standing: the herd beast; with the strokes, the herds. The ox of the yoke at full
# size: deep chest, lyre horns, short tufted tail. b: the quick cut. c: a cord garland about the
# horns, the beast dressed for the temple.
def s001(v, q):
    out = ox_kit(0, 0, 1.0, q)
    if v == "c":
        out.append(part(None, detail=[op("80,24 84,22 88,21.5"), op("79,27 81,31 80,35")]))
        out.append(part(circle(80, 36, 1.8, 10), solid=[circle(80, 36, 1.8, 10)]))
    box, out = fit_box(out, 100, 100)
    return S("bull, standing", "the herd beast", box, out)


# 05-015 lion, standing: lion; with the strokes, the wild beasts. Walking right, the heavy mane
# from the crown over the shoulder and chest, the long tail carried low and ending in a tuft.
# b: the quick cut. c: the jaws open, roaring.
def s015(v, q):
    far = beast_leg("64,56 65,70 63,86", 6.4, 4.0, "paw") + beast_leg("27,54 30,66 25,76 27,86", 7.4, 4.0, "paw")
    near = beast_leg("71,56 74,70 76,86", 6.4, 4.0, "paw") + beast_leg("19,52 24,66 17,76 19,86", 8.0, 4.0, "paw")
    tail = part(band("12,40 6,52 7,64 12,72", 2.6, 2.0, "butt", "butt", step=1.5))
    tuft = part("10,70c 15,71 16,76 13,80 9,79 8,74")
    body = part("12,42c 17,35 30,33 46,34 60,33 70,32 76,42 76,54 70,60 56,60 40,60 26,60 16,56 12,49",
                detail=[] if q else [op("26,58 34,52 46,52"), op("56,58 60,52")])
    mane = part("57,30 60,20 67,12 76,8 84,9 88,16 89,26 88,36 85,46 80,56 73,60 70,52 64,44 59,38",
                detail=[] if q else [op("66,20 64,30"), op("72,24 70,36"), op("78,30 76,44"), op("82,40 80,50")])
    jaw = "93,25 88,27 82,27c" if v != "c" else "96,27 90,30 82,28c"
    head = part(f"78,12 84,8 91,9 96,13 98,18 97,22 {jaw} 78,22",
                detail=[] if q else [op("94,22 97,21")],
                solid=[ellipse(88.5, 14.5, 1.6, 1.1, 10, 10), ellipse(96.8, 16.4, 1.1, 0.8, 8)])
    if v == "c":
        gap = "97,22.4 92,24 84,25.6c 91,27.6 96.4,26.4"
        head["solid"].append(gap)
    ear = part("80,10c 80,5 84,5 85,9c")
    return S("lion, standing", "the lion", (100, 92), far + [tail, tuft] + near + [body, mane, ear, head])


# 05-017 leopard, standing: leopard. Low and long in the body, no mane, a small round head, the
# long tail curving up at its tip, the coat dotted with small solid rosettes. b: the quick cut,
# fewer rosettes. c: the tail hanging, its tip curled.
def s017(v, q):
    far = beast_leg("66,60 67,72 66,84", 5.0, 3.4, "paw") + beast_leg("26,58 29,68 25,76 27,84", 6.0, 3.4, "paw")
    near = beast_leg("72,60 74,72 76,84", 5.0, 3.4, "paw") + beast_leg("19,58 23,68 17,76 19,84", 6.4, 3.4, "paw")
    tspec = "14,48 9,58 7,70 6,77 4,80 2.5,76" if v != "c" else "12,48 7,60 6,74 8,82 13,82"
    tail = part(band(tspec, 3.2, 2.4, "butt", "round", step=1.5))
    body = part("12,50c 18,44 32,42 50,43 64,42 74,40 80,42 82,52 78,60 64,63 44,63 28,63 17,61 12,56")
    head = part("78,42 79,34 84,30 90,30 95,33 98,38 97,43 92,46 85,46 80,45",
                detail=[] if q else [op("94,43 97,42")],
                solid=[ellipse(89, 35.5, 1.4, 1.0, 10, 10), ellipse(97.2, 37.6, 0.9, 0.7, 8)])
    ear = part("81,32c 81,27 85,27 86,30.5c")
    spots = [(24, 50), (34, 48), (44, 49), (54, 48), (64, 47), (72, 50), (30, 56), (40, 56), (50, 55), (60, 55), (70, 56)]
    if q:
        spots = spots[::2]
    dots_ = [part(circle(x, y, 1.6, 8), solid=[circle(x, y, 1.6, 8)], knock=False) for x, y in spots]
    return S("leopard, standing", "the leopard", (100, 90), far + [tail] + near + [body, ear, head] + dots_)


# 05-029 hyena: hyena, the scavenger of the desert margin. High at the shoulder, the back falling
# steeply to low hips, round ears, a short bristling mane along the neck, a short tail and a
# spotted coat; not the jackal, whose ears are pointed, back level and tail long. b: the quick
# cut. c: a bone held in the jaws.
def s029(v, q):
    far = beast_leg("66,50 67,68 66,86", 5.4, 3.4, "paw") + beast_leg("28,62 30,72 27,79 29,86", 5.6, 3.4, "paw")
    near = beast_leg("72,50 74,68 76,86", 5.4, 3.4, "paw") + beast_leg("21,60 25,70 20,79 22,86", 6.0, 3.4, "paw")
    tail = part(band("16,52 11,58 9,66", 3.0, 2.2, "butt", "round", step=1.5))
    body = part("16,52c 26,46 42,40 58,34 68,30 76,32 80,42 78,54 70,60 54,62 36,66 24,66 17,61")
    mane = part("56,32c 60,25 66,20 72,19c 72,23 68,28 63,34c",
                detail=[] if q else [op("60,28 58,25"), op("64,24 62,21"), op("68,21 67,18")])
    head = part("72,22 76,17 83,16 90,19 96,24 97,29 92,32 84,32 78,32 74,30",
                detail=[] if q else [op("92,30 96,28.4")],
                solid=[ellipse(83, 21.5, 1.4, 1.0, 10, 10), ellipse(96, 25.6, 1.0, 0.8, 8)])
    ear = part("75,18 74,12 77,9.5 80,11 79.5,16.5")
    spots = [(28, 56), (38, 52), (48, 48), (58, 44), (66, 42), (34, 60), (44, 57), (54, 54), (64, 51)]
    if q:
        spots = spots[::2]
    dots_ = [part(circle(x, y, 1.5, 8), solid=[circle(x, y, 1.5, 8)], knock=False) for x, y in spots]
    out = far + [tail] + near + [body, mane, ear, head] + dots_
    if v == "c":
        out.append(part("88,33c 96,36c 98.5,35 99,37 97.5,38.5 95,38c 87,35c 85,36.5 84,35 85.5,33"))
    return S("hyena", "the hyena", (100, 90), out)


for _id, _fn in (("001", s001), ("015", s015), ("017", s017), ("029", s029)):
    for _v, _f in three(_fn).items():
        SIGNS[f"05-{_id}.{_v}"] = _f


# == signs 3 ========================================================================================

from g01 import register  # noqa: E402


def eye(x, y, r=1.4):
    return ellipse(x, y, r, r * 0.8, 10, 10)


def legs(specs, w0, w1, foot="hoof"):
    out = []
    for spec in specs:
        out += beast_leg(spec, w0, w1, foot)
    return out


def tuft_at(x, y, s=1.0):
    return part(f"{x - 2 * s},{y - 1 * s}c {x + 2 * s},{y - 1 * s}c {x + 3 * s},{y + 4 * s} {x + 0.5 * s},{y + 8 * s} {x - 2.5 * s},{y + 4 * s}")


def spots(pts, r=1.6, q=False):
    if q:
        pts = pts[::2]
    return [part(circle(x, y, r, 8), solid=[circle(x, y, r, 8)], knock=False) for x, y in pts]


def calf_parts(q, buds=False):
    far = legs(["60,62 60,76 59,88", "32,62 30,72 28,80 29,88"], 4.6, 2.6)
    near = legs(["67,62 68,76 69,88", "25,60 28,72 22,80 24,88"], 4.8, 2.6)
    tail = part(band("20,46 16,56 15,64", 2.0, 1.4, "butt", "butt"))
    tuft = tuft_at(15, 64, 0.8)
    body = part("20,46c 30,41 46,41 58,39 64,34 69,27 74,21 80,19 87,21 93,28 96,35 94,40 88,42 82,40 76,41 "
                "73,47 71,56 66,63 50,64 34,64 24,60 19,53",
                detail=[] if q else [op("56,44 62,52 66,58"), op("90,37 94,36")],
                solid=[eye(84, 27), ellipse(93.4, 35, 1.0, 0.7, 8, 30)])
    ear = part("74,24c 66,19 62,21 67,25 75,27c")
    out = far + [tail, tuft] + near + [body, ear]
    if buds:
        out.append(part("77,20c 78,15 81,15 81,20c"))
    return out


# 05-002 calf (E003): calf. The young of the herd beast: short in the body, long in the leg for
# its size, the big head held up, no horns, the tail short. c: the first buds of its horns.
def s502(v, q):
    out = tint(calf_parts(q, v == "c"), "skin-male")
    box, out = fit_box(out, 100, 92)
    return S("calf", "calf", box, out)


# 05-003 cow, head turned (E005): cow, milk. Standing, the head turned back over the shoulder, as
# a cow turns to lick her calf; a dappled hide, the udder under the belly, lyre horns. c: the calf
# beneath her, suckling.
def s503(v, q):
    far = legs(["64,60 63,76 62,90", "32,62 30,72 27,80 29,90"], 5.6, 3.0)
    near = legs(["71,60 72,76 73,90", "25,60 28,72 21,80 23,90"], 6.0, 3.0)
    tail = part(band("15,42 12,56 11,70 11,79", 2.4, 1.8, "butt", "butt"))
    tuft = tuft_at(11, 79, 0.9)
    udder = part("40,64c 52,64c 51,70 48,72 46,74 44,72 41,70")
    body = part("15,40c 30,35 46,36 60,34 68,31 74,28 80,30 82,38 80,50 76,60 70,66 56,68 40,68 28,67 20,64 15,57 13,48",
                detail=[] if q else [op("62,40 66,52 70,60")])
    head = part("72,32c 70,24 64,18 56,14 48,13 42,16 40,22 44,26 52,28 60,32 66,36",
                solid=[eye(54, 19), ellipse(42.4, 21, 1.1, 0.8, 8)])
    horns = [part(band("60,15 63,8 60,2 56,1", 3.4, 1.2, "butt", "point")),
             part(band("63,17 69,11 70,5", 3.4, 1.2, "butt", "point"))]
    ear = part("66,22c 74,18 77,22 72,26 66,26c")
    dapples = [] if q else [dict(part(p_), solid=[p_], knock=False) for p_ in
                            ("30,44 38,42 42,48 36,54 28,52", "50,50 58,48 60,56 52,60 46,56")]
    out = far + [tail, tuft, udder] + near + [body] + dapples + horns[:1] + [head, ear] + horns[1:]
    out = tint(out, "linen")
    if v == "c":
        k = 0.42
        kid = moved(tint(calf_parts(q), "skin-male"), lambda x, y: (x * k + 22, y * k + 52))
        out = out[:-len(horns[1:]) - 2] + kid + out[-len(horns[1:]) - 2:]
    box, out = fit_box(out, 100, 92)
    return S("cow, head turned", "cow, milk", box, out)


def goat_parts(q, x0=0.0, y0=0.0, horns="back"):
    far = legs(["62,60 62,74 61,88", "32,60 31,70 28,78 30,88"], 4.4, 2.4)
    near = legs(["68,60 69,74 70,88", "26,58 28,70 23,78 25,88"], 4.6, 2.4)
    tail = part("22,44c 18,36c 16,38 17,42 20,46c")
    body = part("22,44c 34,40 48,41 60,39 66,34 70,26 73,20 78,17 84,18 90,24 94,30 93,34 89,35 83,33 78,34 "
                "74,40 72,52 68,60 52,62 36,62 26,59 21,52",
                detail=[] if q else [op("60,44 64,52 66,58")],
                solid=[eye(83, 23)])
    beard = part("86,34c 88,40 86,46c 83,40 82,35c")
    ear = part("76,22c 68,24 66,28 72,27 77,25c")
    if horns == "back":
        horn = part(band("78,18 74,9 66,4 58,5", 3.6, 1.4, "butt", "point", step=1.5),
                    detail=[] if q else [op("73,7 75,10"), op("69,4.6 70,8")])
    else:
        horn = part(band("78,18 80,10 86,6", 3.2, 1.2, "butt", "point"))
    out = far + [tail] + near + [body, beard, ear, horn]
    return moved(out, lambda x, y: (x + x0, y + y0))


# 05-007 goat (E008B): goat, flock. Standing, the beard under the chin, the horns sweeping back
# in an arc, the short tail cocked. c: a goat of the hill breed, its short horns rising forward.
def s507(v, q):
    out = goat_parts(q, horns="back" if v != "c" else "up")
    box, out = fit_box(tint(out, "wood"), 100, 92)
    return S("goat", "goat, flock", box, out)


# 05-008 kid, rearing (E008): kid. A young goat up on its hind legs, the forelegs drawn up, the
# head high, the horns only buds. c: leaping, all four feet off the ground.
def s508(v, q):
    hind = legs(["40,62 44,74 40,82 42,92", "34,64 36,74 32,84 34,92"], 5.0, 2.4)
    tail = part("30,52c 24,48c 23,51 26,55 30,57c")
    body = part("30,54c 32,44 40,34 50,28 56,22 60,16 64,12 70,12 76,16 80,22 79,26 74,27 70,25 66,28 "
                "60,36 54,46 48,58 42,64 34,64",
                detail=[] if q else [op("44,44 46,52")], solid=[eye(70, 17, 1.2)])
    fore = [part(band("56,34 64,38 70,34 72,28", 3.6, 2.4, "butt", "butt")),
            part(band("52,38 60,44 66,42 68,36", 3.6, 2.4, "butt", "butt"))]
    ear = part("64,14c 58,14 55,18 60,18 65,17c")
    bud = part("67,12c 68,7 71,7 71,12c")
    out = hind + [tail, fore[1], body, fore[0], ear, bud]
    if v == "c":
        out = [xpart(p_, rot_about(50, 50, 30)) for p_ in out]
    box, out = fit_box(tint(out, "skin-female"), 80, 100)
    return S("kid, rearing", "kid", box, out)


# 05-009 ram (E010): ram, sheep. Standing, the woolly fleece in rows of curls, the heavy horn
# coiled flat against the head, the thick tail hanging. c: the ram's horns set level, spreading
# sideways in waves.
def s509(v, q):
    far = legs(["62,62 62,76 61,88", "32,62 31,72 28,80 30,88"], 4.6, 2.6)
    near = legs(["68,62 69,76 70,88", "26,60 28,72 23,80 25,88"], 4.8, 2.6)
    tail = part(band("18,46 14,58 15,68", 5.0, 3.6, "butt", "round"))
    body = part("18,46c 26,38 40,36 54,36 64,32 72,26 78,22 84,22 92,28 96,36 94,42 88,44 82,42 76,44 "
                "72,52 68,62 52,64 36,64 24,62 18,56",
                detail=[] if q else [op(f"{x},{y} {x + 3},{y - 3} {x + 6},{y}") for x, y in
                                     ((26, 46), (34, 44), (42, 44), (50, 44), (58, 42), (30, 54), (38, 54), (46, 54), (54, 52))],
                solid=[eye(86, 30, 1.2)])
    if v != "c":
        coil = "76,26 72,20 74,13 81,11 86,15 85,21 80,22 78,18"
        horn = part(band(coil, 5.2, 2.4, "butt", "point", step=1.0))
    else:
        horn = part(band("76,24 70,22 66,18 60,18 54,14", 4.4, 1.4, "butt", "point", step=1.0))
    out = far + [tail] + near + [body, horn]
    box, out = fit_box(tint(out, "linen"), 100, 92)
    return S("ram", "ram, sheep", box, out)


# 05-010 pig (E012): pig. Low and round in the body on short legs, the long snout with its flat
# disk, the small pricked ear, the tail in a curl. c: the bristles along its back.
def s510(v, q):
    far = legs(["66,64 66,76 65,86", "30,64 30,76 29,86"], 5.0, 3.2)
    near = legs(["72,64 73,76 74,86", "24,62 24,76 23,86"], 5.4, 3.2)
    tail = part(band("14,44 8,42 7,36 11,34 13,38", 2.0, 1.4, "butt", "round", step=1.0))
    body = part("14,46c 20,36 34,32 50,32 64,34 74,38 82,42 90,46 96,48 97,54 92,56 84,58 76,64 60,68 40,68 "
                "24,66 16,60 13,52",
                detail=[] if q else [op("96,48.5 96,55.5"), op("40,46 44,58")],
                solid=[eye(80, 46, 1.2), ellipse(95.6, 51, 0.8, 1.2, 8)])
    ear = part("74,40c 76,32 82,30 80,38 78,42c")
    out = far + [tail] + near + [body, ear]
    if v == "c":
        out.append(part(None, detail=[op(f"{x},{33 + abs(x - 48) * 0.05} {x + 2},{28 + abs(x - 48) * 0.05}") for x in range(26, 74, 6)]))
    box, out = fit_box(tint(out, "pottery"), 100, 80)
    return S("pig", "pig", box, out)


# 05-011 cat, seated, tail curled (E013): cat, mouser. Sitting up on its haunches, the forelegs
# straight, the ears pricked, the tail curled round before its feet. c: a mouse under one paw.
def s511(v, q):
    tail = part(band("30,90 46,94 62,93 70,88", 4.2, 3.2, "butt", "round", step=1.5))
    body = part("30,92c 24,82 22,68 26,56 34,46 44,40 52,36c 56,30 54,20 56,12 60,6c 64,12 68,13 72,12 76,6c "
                "78,14 79,22 77,28 72,32 66,34 64,44 64,60 64,76 66,90 68,92c",
                detail=[] if q else [op("34,62 40,76 44,88"), op("72,24 77,22")],
                solid=[eye(70, 20, 1.3)])
    fore = part(band("60,44 60,68 60,90", 5.2, 4.2, "butt", "butt"))
    paw = part("57,88c 64,88c 67,90 67,92c 57,92c")
    out = [body, fore, paw, tail]
    if v == "c":
        out.append(part("66,88c 74,84 80,85 84,88 86,92c 66,92c", solid=[circle(80, 87.6, 0.8, 8)]))
    box, out = fit_box(tint(out, "skin-female"), 70, 100)
    return S("cat, seated, tail curled", "cat, mouser", box, out)


# 05-012 hunting hound, tail curled (E014): hound, hunt-dog. The shared lean hound of the hunting
# signs at full size: deep chest, tucked belly, pricked ears, the tail curled over the back, a
# collar. c: a leash trailing from the collar.
def s512(v, q):
    out = hound_kit(7.6, 0.0, 1.5, q)
    if v == "c":
        out.append(cord_line([(9.6, 9.7), (12.0, 10.6), (14.4, 9.4)]))
    box, out = fit_figure(tint(out, "skin-female"), 13.0)
    return S("hunting hound, tail curled", "hound, hunt-dog", box, out)


# 05-013 jackal, standing (E017): jackal. Walking, the long pointed ears up, the narrow muzzle, the
# long bushy tail hanging to the hocks. Not the hound, whose tail curls over its back. c: the head
# turned back.
def s513(v, q):
    far = legs(["64,58 64,74 63,88", "30,58 30,70 27,78 29,88"], 4.4, 2.6, "paw")
    near = legs(["70,58 71,74 72,88", "24,56 26,68 21,78 23,88"], 4.6, 2.6, "paw")
    tail = part(band("18,42 12,54 11,66 13,76", 6.0, 3.0, "butt", "point", step=1.5),
                detail=[] if q else [op("12,56 12,68")])
    body = part("18,42c 28,38 44,39 58,37 66,32 70,24 74,20 80,18 88,22 96,27 97,30 92,32 84,33 78,34 "
                "74,40 72,50 68,58 52,60 36,60 24,58 18,50",
                detail=[] if q else [op("88,30 96,29")], solid=[eye(82, 24, 1.2)])
    ears = [part("74,22c 72,8c 79,19c"), part("78,20c 79,6c 84,20c")]
    out = far + [tail] + near + [ears[0], body, ears[1]]
    if v == "c":
        flip = lambda x, y: (148 - x, y)
        n = len(out)
        head_ids = {n - 3, n - 1}
        body2 = part("18,42c 28,38 44,39 58,37 66,32 68,24 70,20 64,18 56,22 50,27 49,30 54,32 60,33 64,34 "
                     "66,40 68,50 66,58 52,60 36,60 24,58 18,50", solid=[eye(64, 24, 1.2)])
        out = far + [tail] + near + [part("68,22c 70,8c 63,19c"), body2, part("64,20c 63,6c 58,20c")]
    box, out = fit_box(tint(out, "skin-female"), 100, 92)
    return S("jackal, standing", "jackal", box, out)


# 05-016 lion lying, tail over the back (E023): lion, couchant. Lying with the forelegs stretched
# before it, the mane on the shoulders, the head up, the tail laid in a curve over the back. c:
# the head turned to face the reader.
def s516(v, q):
    tail = part(band("18,64 12,52 16,40 28,34 40,36", 2.6, 2.0, "butt", "butt", step=1.5))
    tuft = part("39,32c 46,34 47,38 42,40 38,39c")
    body = part("14,78c 14,66 24,58 40,56 56,56 64,52 68,46c 76,60 78,72 80,76c 96,76 96,80c 14,80c",
                detail=[] if q else [op("24,70 30,64 40,62"), op("34,76 36,70")])
    hind = part("18,80c 18,72 26,68 34,70 36,76 44,76 46,80c")
    mane = part("60,52 62,40 68,30 76,26 84,28 88,36 88,46 84,58 78,70 72,74 68,64 64,58",
                detail=[] if q else [op("70,38 68,50"), op("76,40 74,54"), op("82,46 78,60")])
    if v != "c":
        head = part("78,30 84,26 91,27 96,31 98,36 97,40 92,42 84,42 80,40",
                    detail=[] if q else [op("94,40 97,39")],
                    solid=[ellipse(88.5, 32.5, 1.6, 1.1, 10, 10), ellipse(96.8, 34.4, 1.1, 0.8, 8)])
        ear = part("80,28c 80,23 84,23 85,27c")
    else:
        head = part(circle(80, 36, 9, 18), detail=[] if q else [op("76,42 80,44 84,42")],
                    solid=[circle(76.4, 33.6, 1.3, 8), circle(83.6, 33.6, 1.3, 8), ellipse(80, 39, 1.6, 1.0, 8)])
        ear = part("72,29c 72,24 77,24 77,28c")
    out = [tail, tuft, body, hind, mane, ear, head]
    box, out = fit_box(tint(out, "skin-female"), 100, 64)
    return S("lion lying, tail over the back", "lion, couchant", box, out)


# 05-019 elephant (E026): elephant. The great body on pillar legs, the fan of the ear, the trunk
# hanging and curling at its tip, the tusk forward. c: the trunk raised.
def s519(v, q):
    far = legs(["62,62 62,88", "32,62 32,88"], 9.0, 8.0, None)
    near = legs(["70,62 70,90", "24,62 24,90"], 9.6, 8.6, None)
    tail = part(band("12,40 8,54 8,62", 2.0, 1.4, "butt", "butt"))
    body = part("12,40c 18,24 36,16 54,16 68,18 78,22 86,28 90,36 92,46 92,58 91,72 92,84 96,86 98,82 98,90 92,92 "
                "86,88 84,74 82,62 76,64 64,66 40,66 22,64 14,56",
                detail=[] if q else [op("30,60 34,52"), op("48,62 48,56")],
                solid=[eye(80, 32, 1.4)])
    if v == "c":
        body = part("12,40c 18,24 36,16 54,16 68,18 78,22 86,28 90,36 92,44 94,34 96,22 94,14 98,12 99,22 98,36 96,48 "
                    "90,56 84,62 76,64 64,66 40,66 22,64 14,56",
                    detail=[] if q else [op("30,60 34,52")], solid=[eye(80, 32, 1.4)])
    ear = part("58,22c 72,22 76,30 74,44 68,52 60,50 56,40",
               detail=[] if q else [op("62,28 66,38 62,46")])
    tusk = part("80,50c 90,58 96,60 98,58 92,52 84,46c")
    out = far + [tail] + near + [body, ear, tusk]
    box, out = fit_box(tint(out, "stone"), 100, 92)
    return S("elephant", "elephant", box, out)


# 05-020 giraffe (E027): giraffe. The long neck up, the small head with its two knobbed horns, the
# back falling from the high shoulder, the long legs and the patched coat. c: the neck bent down
# to drink.
def s520(v, q):
    far = legs(["58,60 58,78 57,94", "34,60 33,78 32,94"], 3.6, 2.2)
    near = legs(["63,60 64,78 65,94", "29,60 29,78 28,94"], 3.8, 2.2)
    tail = part(band("26,50 22,62 21,72", 1.8, 1.2, "butt", "butt"))
    if v != "c":
        body = part("26,50c 34,44 48,40 58,36 62,26 64,14 66,6 70,3 75,4 78,8 76,10 70,10 68,18 66,30 66,44 "
                    "64,58 50,62 36,62 28,60 25,55",
                    solid=[eye(71, 6, 0.9)])
        horns = part(None, detail=[op("70,3 69,0"), op("72,3 72,0")])
        sp = [(36, 52), (44, 50), (52, 48), (58, 54), (62, 40), (63, 28), (66, 18), (40, 57), (50, 56)]
    else:
        body = part("26,50c 34,44 48,40 58,40 66,46 74,56 80,68 84,80 86,86 82,88 80,84 76,74 70,64 66,58 "
                    "64,60 50,62 36,62 28,60 25,55", solid=[eye(83, 82, 0.9)])
        horns = part(None, detail=[op("80,86 77,88"), op("80,84 77,85")])
        sp = [(36, 52), (44, 50), (52, 48), (60, 50), (68, 54), (74, 64), (40, 57), (50, 56)]
    out = far + [tail] + near + [body, horns] + spots(sp, 1.8, q)
    box, out = fit_box(tint(out, "skin-female"), 70, 100)
    return S("giraffe", "giraffe", box, out)


def antelope(q, horn, neck_hi=True, horn_detail=(), slope=0):
    far = legs(["64,58 64,74 63,88", "32,58 31,70 28,78 30,88"], 3.8, 2.2)
    near = legs(["70,58 71,74 72,88", "26,56 28,68 23,78 25,88"], 4.0, 2.2)
    tail = part(band("20,42 16,50 15,58", 2.2, 1.4, "butt", "butt"))
    body = part(f"20,42c 30,{38 - slope} 46,{39 - slope} 58,{36 - slope} 66,{32 - slope} 72,24 76,20 82,19 88,22 95,30 96,33 92,35 "
                "84,33 78,32 74,40 72,50 68,58 52,60 36,60 24,58 19,50",
                detail=[] if q else [op("88,32 95,31.5")], solid=[eye(83, 25, 1.2)])
    ear = part("76,23c 68,21 66,25 72,26 77,26c")
    return far + [tail] + near + [body, ear, part(band(horn, 3.0, 1.0, "butt", "point", step=1.0), detail=[] if q else list(horn_detail))]


# 05-021 oryx (E028): oryx. The long straight horns swept back in a line from the brow, the dark
# face mask. c: the two horns drawn apart, both showing.
def s521(v, q):
    out = antelope(q, "80,20 66,8 50,0")
    out.append(part("84,22c 90,27 94,33c 88,32 84,28c", solid=["84,22c 90,27 94,33c 88,32 84,28c"], knock=False))
    if v == "c":
        out.append(part(band("82,20 70,6 58,-4", 3.0, 1.0, "butt", "point")))
    box, out = fit_box(tint(out, "linen"), 100, 92)
    return S("oryx", "oryx", box, out)


# 05-022 gazelle (E029): gazelle. Small and slender, the short horns ringed and curved like a lyre,
# the pale flank stripe. c: bounding, the forelegs folded.
def s522(v, q):
    out = antelope(q, "80,20 78,12 80,4 84,0", [op("78.5,14 81.5,13"), op("78.5,9 81.5,8.5")])
    out.append(part(None, detail=[] if q else [op("30,52 46,50 62,50")]))
    if v == "c":
        out = out[:5] + [part(band("70,58 78,64 84,60", 4.0, 2.2, "butt", "round"))] + out[7:]
        out = out[:2] + [part(band("64,58 72,66 78,62", 3.8, 2.2, "butt", "round"))] + out[2:]
        del out[:2]
    box, out = fit_box(tint(out, "skin-female"), 100, 92)
    return S("gazelle", "gazelle", box, out)


# 05-023 ibex (E030): ibex. Stocky, the beard under the chin, the great ridged horns curving back
# over the body in a half circle. c: standing on a rock.
def s523(v, q):
    out = antelope(q, "80,20 74,6 62,0 50,2 42,8")
    out[-1] = part(band("80,20 74,6 62,0 50,2 42,8", 5.4, 1.6, "butt", "point", step=1.0),
                   detail=[] if q else [op(f"{x},{y} {x + dx},{y + dy}") for x, y, dx, dy in
                                        ((74, 10, 4, -2), (68, 4, 2, -4), (60, 2, 0, -4), (52, 4, -1, -4))])
    out.append(part("86,34c 88,42 85,46c 83,40 83,35c"))
    if v == "c":
        out.insert(0, part("16,88c 84,88c 86,94 80,98 20,98 14,94", detail=[] if q else [op("30,92 40,95")]))
    box, out = fit_box(tint(out, "wood"), 100, 100 if v == "c" else 92)
    return S("ibex", "ibex", box, out)


# 05-025 monkey (E033): monkey. A small monkey walking on all fours, the round head with its
# short muzzle, the long tail raised in a hook. Not the baboon, which squats with its mane. c:
# sitting up, a fruit in its hands.
def s525(v, q):
    if v != "c":
        far = legs(["62,62 64,74 62,86", "34,60 32,72 30,86"], 4.2, 3.0, "paw")
        near = legs(["70,60 72,72 72,86", "26,58 26,72 22,86"], 4.4, 3.0, "paw")
        tail = part(band("22,48 12,40 10,26 16,16 24,18", 3.0, 2.4, "butt", "round", step=1.0))
        body = part("22,48c 30,42 46,44 60,42 70,38 76,32 84,30 92,34 95,40 94,46 88,50 80,50 76,52 72,60 60,64 "
                    "40,64 28,62 22,56", solid=[eye(86, 37, 1.2)], detail=[] if q else [op("90,46 94,45")])
        out = far + [tail] + near + [body, part(circle(80, 34, 2.6, 10))]
        box, out = fit_box(tint(out, "stone"), 100, 80)
    else:
        tail = part(band("40,90 26,92 18,84 18,72", 3.0, 2.4, "butt", "round", step=1.0))
        body = part("40,92c 34,80 34,66 40,54 48,46 50,40 48,32 52,24 60,20 68,22 72,30 70,38 64,42 58,46 "
                    "60,60 62,76 64,90 66,92c", solid=[eye(64, 28, 1.2)])
        arm = part(band("52,52 60,62 68,58", 4.2, 3.4, "butt", "round"))
        fruit = part(circle(71, 55, 4, 12))
        leg_ = part("46,92c 50,80 60,76 66,80 64,88 72,90 72,92c")
        out = [tail, body, leg_, arm, fruit]
        box, out = fit_box(tint(out, "stone"), 70, 100)
    return S("monkey", "monkey", box, out)


# 05-026 hare, lying (E034): hare. Crouched low, the long ears laid back along the neck, the
# hind leg drawn under, the short white tail. c: the ears upright, listening.
def s526(v, q):
    tail = part(circle(12, 64, 4.4, 12))
    body = part("12,76c 10,64 18,54 32,50 50,50 62,52 70,48 76,44 84,44 92,48 96,54 94,58 88,60 82,62 78,68 "
                "76,74 86,76 86,80c 12,80c",
                detail=[] if q else [op("24,78 26,68 36,62 44,66 44,78")], solid=[eye(84, 50, 1.4)])
    if v != "c":
        ear = part("80,46c 66,40 50,40 46,43 52,46 66,48 78,50c")
    else:
        ear = part("78,46c 74,30 74,18 78,16 82,22 82,36 82,46c")
    out = [tail, body, ear]
    box, out = fit_box(tint(out, "skin-female"), 100, 64 if v != "c" else 92)
    return S("hare, lying", "hare", box, out)


# 05-027 mouse (E130): mouse, rat. Small and low, the pointed nose with its whiskers, the round
# ear, the long thin tail trailing in a curve. c: up on its haunches, nibbling.
def s527(v, q):
    if v != "c":
        tail = part(band("26,64 14,62 6,56 4,48 8,42", 1.8, 1.0, "butt", "round", step=1.0))
        body = part("26,66c 26,56 36,48 50,46 64,48 76,52 86,58 94,62 92,66 84,68 76,70c 26,70c",
                    solid=[eye(80, 57, 1.1)], detail=[] if q else [op("90,62 98,58"), op("90,64 98,66")])
        ear = part(circle(70, 50, 5, 14))
        feet = [part("36,70c 42,70c 44,74c 34,74c"), part("62,70c 68,70c 70,74c 60,74c")]
        out = [tail] + feet + [body, ear]
        box, out = fit_box(tint(out, "stone"), 100, 44)
    else:
        tail = part(band("40,92 24,90 14,84", 1.8, 1.0, "butt", "round", step=1.0))
        body = part("40,94c 34,82 34,66 42,54 50,46 56,38 66,34 76,40 74,46 64,48 60,56 62,70 64,84 66,94c",
                    solid=[eye(68, 39, 1.1)])
        ear = part(circle(58, 36, 5, 14))
        paw = part(band("58,56 66,58 70,54", 3.0, 2.4, "butt", "round"))
        out = [tail, body, ear, paw]
        box, out = fit_box(tint(out, "stone"), 60, 80)
    return S("mouse", "mouse, rat", box, out)


# 05-028 rhinoceros (E131): rhinoceros. The heavy body on short thick legs, the two horns on the
# snout, the long one first, the small ear, the folds of the hide. c: the head lowered to charge.
def s528(v, q):
    far = legs(["64,62 64,88", "32,62 32,88"], 8.0, 7.0, None)
    near = legs(["72,62 72,90", "24,62 24,90"], 8.6, 7.6, None)
    tail = part(band("12,42 8,54 9,60", 1.8, 1.4, "butt", "butt"))
    hy = 0 if v != "c" else 8
    body = part(f"12,42c 20,30 38,26 56,26 70,28 78,32 84,{38 + hy} 90,{42 + hy} 96,{48 + hy} 96,{54 + hy} 90,{58 + hy} 82,{58 + hy} "
                "78,60 72,66 54,68 36,68 20,64 13,54",
                detail=[] if q else [op("56,28 58,44 56,62"), op("36,30 34,46 36,64")],
                solid=[eye(82, 42 + hy, 1.2)])
    horns = [part(f"88,{43 + hy}c 92,{30 + hy}c 94,{46 + hy}c"), part(f"82,{38 + hy}c 84,{31 + hy}c 86,{40 + hy}c")]
    ear = part("74,32c 72,24 76,22 78,30c")
    out = far + [tail] + near + [body, ear] + horns
    box, out = fit_box(tint(out, "stone"), 100, 92)
    return S("rhinoceros", "rhinoceros", box, out)


# 05-030 camel, standing (Khelathi): camel, desert carrier; Pelgun's and Gewa'atis's. Tall on its
# long legs, one hump on the back, the long neck bowed forward and up to the small head. c: laden,
# a pack-saddle over the hump.
def s530(v, q):
    far = legs(["64,56 64,74 63,92", "30,56 31,70 28,80 30,92"], 4.0, 2.4)
    near = legs(["70,56 71,74 72,92", "24,54 26,68 22,80 24,92"], 4.2, 2.4)
    tail = part(band("18,40 14,52 14,60", 1.8, 1.2, "butt", "butt"))
    body = part("18,40c 24,32 30,22 40,16 50,18 58,28 64,34 72,38 78,44 84,40 86,30 88,22 92,18 98,20 99,24 96,26 "
                "93,26 92,34 88,46 80,54 70,58 52,60 34,60 22,56 17,48",
                solid=[eye(93.5, 21, 1.0)], detail=[] if q else [op("50,22 46,34")])
    ear = part("90,19c 89,15 91,15 92,18c")
    out = far + [tail] + near + [body, ear]
    if v == "c":
        out.append(tint(part("28,30c 36,14 44,10 52,14 58,28c 54,34 44,36 34,34",
                             detail=[] if q else [op("32,26 54,24")]), "red"))
    box, out = fit_box(tint(out, "skin-female"), 100, 96)
    return S("camel, standing", "camel, desert carrier", box, out)


# 05-031 bubalis antelope (E009): antelope, newborn. The hartebeest: the high shoulder and the back
# falling to the hips, the long narrow face, the horns rising from one pedicle on the crown and
# bending back like a bracket. c: lying, a newborn calf folded under it.
def s531(v, q):
    far = legs(["64,56 64,74 63,90", "34,62 33,74 30,82 32,90"], 3.8, 2.2)
    near = legs(["70,56 71,74 72,90", "28,60 30,72 25,82 27,90"], 4.0, 2.2)
    tail = part(band("22,46 18,56 18,64", 2.0, 1.4, "butt", "butt"))
    tuft = tuft_at(18, 64, 0.7)
    body = part("22,46c 34,42 48,38 60,32 68,28 72,22 76,18 80,20 82,26 88,34 94,44 95,48 91,49 86,46 80,42 76,40 "
                "74,46 72,52 68,58 52,62 36,64 26,62 21,54",
                solid=[eye(80, 28, 1.1)])
    horn = part(band("77,18 76,10 72,6 74,2 80,2 84,6 82,10", 3.0, 1.2, "butt", "point", step=1.0))
    ear = part("78,22c 70,18 68,22 74,24c")
    out = far + [tail, tuft] + near + [body, ear, horn]
    if v == "c":
        out = [tail, tuft, part("20,88c 20,72 30,62 50,58 62,52 68,46 72,40c 72,28 76,18 80,20 82,26 88,34 94,44 95,48 91,49 86,46 80,42 "
                               "76,40 76,50 74,62 72,84 84,86 84,90c 20,90c", solid=[eye(80, 28, 1.1)]),
               part("40,90c 40,80 48,74 56,76 58,84 66,86 66,90c"), ear, horn]
    box, out = fit_box(tint(out, "skin-male"), 100, 92)
    return S("bubalis antelope", "antelope, newborn", box, out)


# 05-032 bee (L002): bee, honey. Seen from above, head up: the head with its feelers, the thorax,
# the banded abdomen, two pairs of wings spread.
def s532(v, q):
    wings = [part("46,40c 30,24 14,22 10,30 18,40 36,46c"), part("54,40c 70,24 86,22 90,30 82,40 64,46c"),
             part("46,48c 30,48 20,58 26,64 38,60c"), part("54,48c 70,48 80,58 74,64 62,60c")]
    abd = part(ellipse(50, 70, 9, 20, 20), detail=[] if q else [op("42,64 58,64"), op("41,72 59,72"), op("43,80 57,80")])
    if q:
        abd["solid"] = []
    thorax = part(ellipse(50, 44, 8, 8, 14))
    head = part(ellipse(50, 30, 6, 5, 12), solid=[circle(46, 29, 1.4, 8), circle(54, 29, 1.4, 8)])
    feel = part(None, detail=[op("47,26 42,16 36,12"), op("53,26 58,16 64,12")])
    box, out = fit_box(tint(wings, "linen") + tint([abd, thorax, head, feel], "gold"), 90, 96)
    return S("bee", "bee, honey", box, out)


# 05-033 locust (L004): locust, plague. In profile: the long body, the folded wings along the back,
# the great jumping hind leg bent high, the short forelegs, the feelers swept back.
def s533(v, q):
    hind = [part(band("38,52 50,40 60,30", 7.0, 3.6, "butt", "butt", step=1.5)),
            part(band("60,30 52,48 44,60 40,62", 2.6, 1.8, "butt", "butt", step=1.5))]
    legs_ = part(None, detail=[op("72,52 74,62 78,64"), op("64,54 64,64 60,66")])
    body = part("10,50c 30,44 60,42 78,40 88,40 94,44 94,50 88,54 70,56 40,56 16,54",
                detail=[] if q else [op("30,46 30,55"), op("40,45 40,56"), op("50,44 50,56")],
                solid=[eye(86, 45, 1.6)])
    wing = part("18,46c 40,36 66,36 76,40c 60,44 38,48 22,50c", detail=[] if q else [op("26,46 70,40")])
    feel = part(None, detail=[op("90,41 84,28 76,20")])
    out = [legs_, hind[1], body, wing, hind[0], feel]
    box, out = fit_box(tint(out, "plant"), 100, 60)
    return S("locust", "locust, plague", box, out)


# 05-034 scorpion (L007): scorpion, sting. Seen from above, head up: the two pincers forward, the
# legs at the sides, the jointed tail curled up and over the back to the sting.
def s534(v, q):
    body = part(ellipse(50, 56, 11, 16, 20), detail=[] if q else [op("40,52 60,52"), op("40,60 60,60")])
    claws = []
    for sx in (-1, 1):
        claws.append(part(band(f"{50 + sx * 8},44 {50 + sx * 18},36 {50 + sx * 20},24", 3.6, 3.0, "butt", "butt")))
        claws.append(part(f"{50 + sx * 20},26c {50 + sx * 14},14 {50 + sx * 20},6 {50 + sx * 28},12 {50 + sx * 26},24c "
                          f"{50 + sx * 22},16 {50 + sx * 21},22c"))
    legs_ = part(None, detail=[op(f"{50 + sx * 10},{y} {50 + sx * 22},{y - 2} {50 + sx * 28},{y + 4}")
                               for sx in (-1, 1) for y in (52, 58, 64, 70)])
    tail = part(band("50,70 50,80 54,88 62,90 68,84 66,76", 6.0, 3.6, "butt", "butt", step=1.0),
                detail=[] if q else [op("47,78 53,78"), op("50,85 55,82"), op("58,86 61,91")])
    sting = part("64,76c 70,76c 66,68c")
    out = [legs_, tail, sting, body] + claws + [part(ellipse(50, 40, 6, 5, 12), solid=[circle(48, 39, 0.9, 6), circle(52, 39, 0.9, 6)])]
    box, out = fit_box(tint(out, "skin-female"), 90, 100)
    return S("scorpion", "scorpion, sting", box, out)


# 05-036 horn (F016): horn. A single horn of the herd beast, cut at its root, ringed near the base
# and curving up to its point. c: hollowed and stopped for a flask, a cord at its mouth.
def s536(v, q):
    h = part(band("12,80 34,74 56,62 72,44 78,22 74,8", 22.0, 1.0, "butt", "point", step=1.0, wfun=None),
             detail=[] if q else [op("26,70 30,86"), op("34,66 38,82"), op("42,62 47,77")])
    out = [h]
    if v == "c":
        out.append(tint(part(band("10,72 6,82 10,90", 2.0, 2.0, "butt", "butt")), "cord"))
    box, out = fit_box(tint(out, "cord") if v != "c" else [tint(out[0], "cord"), out[1]], 100, 100)
    return S("horn", "horn", box, out)


# 05-037 cow's hide (F027): hide, skin. The flayed hide of the herd beast hung up, the four leg
# flaps spread, the tail hanging, a dappled pattern. c: the hide stretched on a frame of two poles.
def s537(v, q):
    hide = part("30,8c 50,12 70,8c 72,14 80,18 86,16 84,26 76,30 74,46 74,64 78,74 86,78 84,86 74,84 68,90 60,92 "
                "40,92 32,90 26,84 16,86 14,78 22,74 26,64 26,46 24,30 16,26 14,16 20,18 28,14")
    tail = part(band("50,92 50,98", 2.0, 1.6, "butt", "butt"))
    dap = [] if q else [dict(part(p_), solid=[p_], knock=False) for p_ in
                        ("36,30 46,28 48,38 40,42 34,38", "54,50 64,46 66,58 58,62 52,58", "36,64 44,62 46,70 38,74 34,70")]
    out = [tail, hide] + dap
    if v == "c":
        out = [tint(part("8,4c 12,4c 12,100c 8,100c"), "wood"), tint(part("88,4c 92,4c 92,100c 88,100c"), "wood")] + out
    box, out = fit_box(tint(out[:-len(dap) or None] if False else out, "linen") if v != "c" else out[:2] + tint(out[2:], "linen"), 100, 100)
    return S("cow's hide", "hide, skin", box, out)


# 05-038 tusk (F018): tusk, ivory. The elephant's tusk laid level, the hollow root cut square at the
# left, curving gently up to the point. c: two tusks crossed.
def s538(v, q):
    t = part(band("6,60 40,62 70,56 88,44 96,34", 12.0, 0.6, "butt", "point", step=1.0),
             detail=[] if q else [op("12,55 12,66")])
    out = [t]
    if v == "c":
        out = [t, xpart(t, lambda x, y: (x, 100 - y))]
    box, out = fit_box(tint(out, "linen"), 100, 64)
    return S("tusk", "tusk, ivory", box, out)


# 05-039 tail (F033): tail. A beast's tail hanging, the root cut at the top, the long tufted switch
# at the end.
def s539(v, q):
    t = part(band("50,4 52,30 50,56 48,70", 6.0, 3.0, "butt", "butt"))
    tuft = part("44,68c 54,68c 58,78 58,88 52,98 50,92 46,98 42,88 42,78",
                detail=[] if q else [op("48,74 47,90"), op("52,74 53,90")])
    box, out = fit_box(tint([t, tuft], "skin-female"), 30, 100)
    return S("tail", "tail", box, out)


register(SIGNS, "05", [("002", s502, 3), ("003", s503, 3), ("007", s507, 3), ("008", s508, 3), ("009", s509, 3),
                       ("010", s510, 3), ("011", s511, 3), ("012", s512, 3), ("013", s513, 3), ("016", s516, 3),
                       ("019", s519, 3), ("020", s520, 3), ("021", s521, 3), ("022", s522, 3), ("023", s523, 3),
                       ("025", s525, 3), ("026", s526, 3), ("027", s527, 3), ("028", s528, 3), ("030", s530, 3),
                       ("031", s531, 3), ("032", s532, 2), ("033", s533, 2), ("034", s534, 2), ("036", s536, 3),
                       ("037", s537, 3), ("038", s538, 3), ("039", s539, 2)])

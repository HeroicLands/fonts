# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 6: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _local, _unit  # noqa: F401


def sign_bird():
    # The fisher-bird diving: head down, a long dagger beak, wings swept back above the body
    # with feather rows, a short notched tail.
    far_wing = part("30,51 20,37 11,22 4,8c 13,14 21,24 27,33 32,42")
    tail = part("20.5,30c 19,14c 24.6,17.5c 30.5,12.5c 29.8,28.5c", detail=[op("24.6,19 25.2,29")])
    body = part("19.5,29c 29.5,27c 34,37 39,50 43,61 44,68 32,70 28,60 24,48 20,38",
                detail=[op("26,40 32,52 36,62")])
    head = part(ellipse(37.5, 67.5, 7.6, 8.2, 16, -20), detail=[(ellipse(38.8, 66.6, 2.4, 2.0, 10, -20), True)],
                solid=[circle(38.8, 66.6, 0.9, 8)])
    beak = part("33,73.5c 41,99c 43.5,72c", show=[(parse("33.3,74.4c 41,99c 43.2,73.2c"), False)],
                detail=[op("36.5,79 41,97")])
    near_wing = part("40,58 44,44 48,24 52,4c 45,16 39,30 35,44",
                     detail=[op("40,52 42.8,40 45.6,28"), op("37.4,47 40,37 43,27")])
    return sign("bird", "the fisher-bird", 6, (60, 100), [far_wing, tail, body, head, beak, near_wing],
                note="diving, wings swept back")


def S(key, name, box, parts, value=None, note=""):
    return sign(key, name, 6, box, parts, value=value, note=note)


def three(fn):
    return {"a": lambda: fn("a", False), "b": lambda: fn("b", True), "c": lambda: fn("c", False)}


def eye_at(x, y, r=1.3, ring=True, quick=False):
    """A bird's eye: a solid pupil, ringed unless quick."""
    det = [] if (quick or not ring) else [(circle(x, y, r * 2.0, 10), True)]
    return det, [circle(x, y, r, 8)]


# 06-003 falcon, perched (G005): falcon, hawk; Gewa'atis, Weth'ur. Upright, the hooked beak,
# the folded wing with its covert rows, the long tail behind. No cheek mark. c: Weth'ur's
# black hawk, the folded wing solid.
def s003(v, q):
    legs = bird_leg("56,74 55,84 54,93", 2.6, 8, q) + bird_leg("62,72 63,82 64,93", 2.8, 8, q)
    tail = part("40,80c 50,76c 38,96c 30,96c", detail=[] if q else [op("44,80 34,96")])
    det, sol = eye_at(69, 16.5, 1.4, quick=q)
    body = part("57,11c 64,5.5 73,6.5 78,11 80.4,14.4c 82.8,15.6 83.4,19.4 81.8,22.8c 80.6,20.8 78.6,20.6 77,22c "
                "79,30 81,38 80,48 76,60 69,70 60,77 52,81 44,86c 45,70 47,52 50,36 52,22",
                detail=det + ([] if q else [op("76.4,23 77.4,29")]), solid=sol)
    wing_sil = "53,26c 63,30 70,40 71,54 66,68 56,78 44,88c 45,72 47,56 50,40"
    wdet = [] if q else feather_rows(53, 38, 66, 44, 3, -1.0, 8.0) + [op("62,64 54,76"), op("66,58 58,72")]
    wing = part(wing_sil, detail=wdet if v != "c" else [], solid=[wing_sil] if v == "c" else [])
    return S("falcon, perched", "the falcon", (100, 100), [tail] + legs + [body, wing])


# 06-005 owl (G017): owl, night. The body in profile, the face turned full to the viewer: two
# round eyes, the small hooked beak, the ear tufts. c: round-headed, no tufts.
def s005(v, q):
    legs = bird_leg("46,86 46,94", 2.8, 7, q) + bird_leg("56,86 57,94", 2.8, 7, q)
    tail = part("34,78c 42,84c 30,95c 24,94c")
    body = part("36,40c 30,52 30,68 36,82 46,90c 64,90c 72,80 75,64 72,50 64,42",
                detail=[] if q else [op("44,62 52,64 60,62"), op("44,70 52,72 60,70"), op("46,78 53,80 60,78")])
    wing = part("40,46c 52,50 58,62 56,76 48,90c 40,86 36,74 36,58",
                detail=[] if q else feather_rows(40, 58, 52, 60, 3, 0.0, 8.0))
    if v == "c":
        head = part("34,26c 36,14 46,10 54,10 64,10 72,14 74,26 72,36 64,43 52,45 42,43 34,36")
    else:
        head = part("34,24c 34,14 36,6c 44,12 52,13 60,12 68,6c 72,14 72,24 70,34 64,42 52,45 42,42 36,34")
    eyes = [circle(44, 26, 6.4, 14), circle(62, 26, 6.4, 14)]
    head["detail"] = [(e, True) for e in eyes]
    head["solid"] = [circle(44.6, 26, 2.8, 10), circle(62.6, 26, 2.8, 10)]
    beak = part("51,29c 55,29c 53,37c")
    return S("owl", "the owl", (100, 100), [tail] + legs + [body, wing, head, beak])


# 06-010 sacred ibis (G026, without the standard): ibis, the learned; Reth'Sa'ar. Standing,
# the long down-curved bill, the drooping plumes over the tail. c: the head lowered, the bill
# probing the mud.
def s010(v, q):
    legs = bird_leg("46,62 44,78 43,94", 2.4, 8, q) + bird_leg("54,62 55,78 57,94", 2.4, 8, q)
    body = part("24,52c 30,42 42,38 56,38 66,40 70,46 68,56 58,64 44,66 32,64",
                detail=[] if q else feather_rows(36, 46, 52, 46, 2, 0.0, 7.0))
    plumes = part("34,50c 26,56 18,66 14,72c 24,70 32,66 40,60",
                  detail=[] if q else [op("30,56 20,68"), op("34,58 26,68")])
    if v != "c":
        neck = part(band("64,44 68,34 70,24 74,17", 5.4, 4.0, "butt", "butt", step=2.0))
        head = part(ellipse(77, 16, 5.2, 4.6, 14))
        bill = part("80,13c 90,18 96,30 98,46c 96,45c 92,30 86,22 80,19c")
        det, sol = eye_at(78.6, 15, 1.1, quick=q)
    else:
        neck = part(band("64,44 74,42 82,50 86,60", 5.4, 4.0, "butt", "butt", step=2.0))
        head = part(ellipse(87, 64, 4.6, 5.2, 14, 20))
        bill = part("84,67c 82,78 82,88 85,96c 86.6,95.6c 85.6,86 86,76 89,68c")
        det, sol = eye_at(88.2, 62.6, 1.1, quick=q)
    head["detail"], head["solid"] = det, sol
    return S("sacred ibis", "the ibis", (100, 100), legs + [plumes, body, neck, bill, head])


# 06-014 heron (G031): heron, the one that waits. Tall on its legs, the long neck, the straight
# dagger bill, the plume at the nape. c: the neck drawn in, the head on the shoulders.
def s014(v, q):
    legs = bird_leg("42,66 41,82 40,95", 2.2, 8, q) + bird_leg("50,66 52,82 54,95", 2.2, 8, q)
    tail = part("24,56c 30,62c 16,70c")
    body = part("24,54c 30,44 42,40 54,40 62,44 62,54 54,64 42,68 30,64",
                detail=[] if q else feather_rows(34, 48, 50, 48, 2, 0.0, 7.0))
    if v != "c":
        neck = part(band("58,44 66,36 60,26 62,18 66,12", 4.6, 3.6, "butt", "butt", step=2.0))
        head = part(ellipse(68, 11, 4.8, 3.8, 14))
        bill = part("71,8.6c 97,12c 71,13.6c")
        plume = part(band("65,9 56,10 46,15", 2.8, 1.0, "butt", "point"))
        det, sol = eye_at(68.6, 10.4, 1.0, quick=q)
    else:
        neck = part(band("58,44 63,40 64,34", 6.0, 5.0, "butt", "butt", step=2.0))
        head = part(ellipse(66, 31, 4.8, 3.8, 14))
        bill = part("69,28.6c 94,32c 69,33.6c")
        plume = part(band("63,29 54,30 46,35", 2.8, 1.0, "butt", "point"))
        det, sol = eye_at(66.6, 30.4, 1.0, quick=q)
    head["detail"], head["solid"] = det, sol
    return S("heron", "the heron", (100, 100), legs + [tail, body, plume, neck, bill, head])


# 06-020 goose (G038): goose. Standing, the full body, the neck up, the short bill. c: grazing,
# the neck down and the bill to the ground.
def s020(v, q):
    legs = bird_leg("44,76 44,93", 2.8, 8, q) + bird_leg("52,76 54,93", 2.8, 8, q)
    body = part("8,46c 18,48 30,48 44,46 58,44 70,46 76,54 74,66 64,76 48,80 30,78 18,70 12,58",
                detail=[] if q else feather_rows(26, 56, 50, 54, 3, 0.0, 6.0) + [op("12,50 18,56")])
    if v != "c":
        neck = part(band("70,50 74,38 76,28 80,20", 7.0, 5.4, "butt", "butt", step=2.0))
        head = part("76,22c 76,15 81,12 86,13 90,16 96,20 97,23 92,25 86,25 80,26")
        det, sol = eye_at(84.4, 17, 1.2, quick=q)
        bill = [] if q else [part(None, detail=[op("89,15.4 90,24.6")])]
    else:
        neck = part(band("70,50 80,52 86,62 88,74", 7.0, 5.4, "butt", "butt", step=2.0))
        head = part("84,73c 86,72 92,74 94,78 95,86 96,94c 92,94 88,90 86,84 84,78")
        det, sol = eye_at(90, 77.6, 1.2, quick=q)
        bill = [] if q else [part(None, detail=[op("86.4,84 95,82.6")])]
    head["detail"], head["solid"] = det, sol
    return S("goose", "the goose", (100, 100), legs + [body, neck, head] + bill)


# 06-022 goose in flight (G040): fly. The neck stretched forward, both wings raised, the feet
# trailing. c: the wings on the downstroke.
def s022(v, q):
    if v != "c":
        far = part("38,52c 34,38 38,22 48,8c 50,24 52,38 52,50c")
        near = part("44,54c 50,36 60,18 74,4c 72,22 66,40 60,56c",
                    detail=[] if q else [op("50,46 58,30 66,16"), op("54,50 62,36 70,22")])
    else:
        far = part("40,60c 44,74 40,86 34,96c 50,88 56,76 54,62c")
        near = part("46,60c 56,74 62,86 64,98c 72,84 70,72 62,60c",
                    detail=[] if q else [op("54,66 60,80 64,92"), op("58,64 64,76 67,86")])
    feet = part("22,62c 8,64c 6,67c 10,67.4c 22,66c")
    body = part("16,58c 26,50 44,48 60,48 72,48 80,46 86,44 90,42 95,42 99,45 96,47 91,48 86,50 78,54 "
                "70,60 54,66 36,66 22,63",
                detail=[] if q else [op("40,58 54,58 64,56")], solid=[circle(92.2, 43.6, 1.1, 8)])
    tail = part("17,58c 6,54c 12,60c 6,64c 18,62c")
    return S("goose in flight", "fly", (100, 100), [far, feet, tail, body, near])


# 06-027 trussed goose (G054): the bird offered. Plucked and laid on its side for the offering
# table, the goose's own body: the folded wing bound tight to it by two cords, the legs drawn up
# over the back and crossed, the webbed feet tied together at the shanks, and the neck hanging
# limp from the breast with the head at its end. b: the quick cut. c: the head taken off.
def s027(v, q):
    legs = [part(band("44,48 47,36 51,25", 3.0, 2.4, "butt", "butt")),
            part(band("55,47 51,36 46,25", 3.0, 2.4, "butt", "butt"))]
    feet = [part("51,25c 54,9c 57.5,11 60,10.4 63.5,13 66,12.6 67.5,15.6c",
                 detail=[] if q else [op("51.6,23.6 59.4,11.6"), op("52.2,24 64.2,14")]),
            part("46,25c 43,9c 39.5,11 37,10.4 33.5,13 31,12.6 29.5,15.6c",
                 detail=[] if q else [op("45.4,23.6 37.6,11.6"), op("44.8,24 32.8,14")])]
    wraps = "43.4,29.6c 53.6,29.6c 53.6,33.4c 43.4,33.4c"
    tie = part(wraps, solid=[wraps])
    tail = part("16,53c 4,47c 9,58.6c")
    body = part("12,55 20,49 32,47.6 46,47.4 60,46 71,48 78,55 79,65 72,73 56,78 38,77.6 24,73 15,65",
                detail=[] if q else [(circle(24, 66, 0.8, 6), True), (circle(32, 71, 0.8, 6), True),
                                     (circle(44, 73, 0.8, 6), True), (circle(70, 64, 0.8, 6), True)])
    wing = part("70,56 61,53 46,53 31,54.6 17,53c 26,61 40,65.6 55,66.6 66,63",
                detail=[] if q else [op("34,60 48,62.4 61,61"), op("24,56.6 34,59.4"), op("29,56.6 40,60")])
    cords = []
    for x in (38, 58):
        c = band(f"{x},46.6 {x - 1.4},62.6 {x},78.6", 2.4, 2.4, "butt", "butt", step=1.0)
        cords.append(part(c, solid=[c]))
    out = legs + feet + [tie, tail, body, wing] + cords
    if v != "c":
        out.append(part(band("73,68 79,71 83,75 84.6,79", 6.0, 5.6, "butt", "butt", step=2.0)))
        hd = part("80,78c 82.4,76.6 89.4,78.6 91.6,83.4 92.8,91 94,98.6c 89.2,98.6 84.6,94 82.4,88 80,83.4",
                  detail=[] if q else [op("82.8,88.4 92.6,86.6")])
        hd["detail"] += [] if q else [(circle(86.8, 82.6, 2.6, 10), True)]
        hd["solid"] = [circle(86.8, 82.6, 1.2, 8)]
        out.append(hd)
    else:
        out.append(part(band("73,68 79,71 83,75 84.6,79", 6.0, 5.6, "butt", "butt", step=2.0)))
    return S("trussed goose", "the bird offered", (100, 100), out)

# 06-031 feather (H006): feather, light. The upright plume, its tip curled forward. c: the vane
# split by a gap.
def s031(v, q):
    vane = part("46,94c 38,76 34,54 36,34 42,18 52,8 62,6 68,10 64,14 58,18 56,30 58,50 58,72 54,90c",
                detail=[] if q else ([op("49,92 48,70 48,46 50,24 56,13")]
                                     + [op(f"{49 - k * 0.2},{80 - k * 14} {40 - k * 0.6},{72 - k * 15}") for k in range(4)]))
    out = [vane]
    if v == "c":
        out.append(part("33,48c 49,52c 49,55.4c 33,51.4c", show=[(parse("49,52c 33,48c"), False), (parse("49,55.4c 33,51.4c"), False)]))
    quill = part("47.6,94c 51.6,94c 51,99c 48.2,99c")
    return S("feather", "the feather", (100, 100), [quill] + out)


SIGNS = {
    "06-029.a": sign_bird,
}
for _id, _fn in (("003", s003), ("005", s005), ("010", s010), ("014", s014), ("020", s020), ("022", s022),
                 ("027", s027), ("031", s031)):
    for _v, _f in three(_fn).items():
        SIGNS[f"06-{_id}.{_v}"] = _f


# == signs 3 ========================================================================================

from g01 import register  # noqa: E402


def finish(out, cat, w=100, h=100, subject="", gloss=""):
    box, out = fit_box(tint(out, cat), w, h)
    return S(subject, gloss, box, out)


def headed(sil, ex, ey, q, r=1.3, det=()):
    d, s_ = eye_at(ex, ey, r, quick=q)
    return part(sil, detail=d + list(det), solid=s_)


# 06-001 vulture (G001): vulture. Hunched and heavy, the bare head low on the shoulders, the deep
# hooked beak, the ruff at the neck, the long wing folded to the short square tail. c: the wings
# half spread.
def s601(v, q):
    lg = bird_leg("50,76 50,93", 3.4, 9, q) + bird_leg("58,76 59,93", 3.4, 9, q)
    tail = part("24,74c 36,72c 26,90c 16,88c")
    body = part("40,30c 52,26 62,30 66,42 66,58 60,72 48,80 34,80 24,76 28,62 32,46",
                detail=[] if q else [op("50,60 58,72")])
    ruff = part("54,26c 62,22 70,26 72,34 66,38 58,36 52,34", detail=[] if q else [op("58,30 62,33"), op("64,28 67,32")])
    head = headed("62,24c 64,14 72,10 80,12 86,18 88,26 84,30 80,26 76,26 74,30 68,30", 76, 17, q)
    wing_sil = "38,34c 50,40 56,54 54,68 46,80 30,86 22,84c 28,70 32,52"
    wing = part(wing_sil, detail=[] if q else feather_rows(36, 52, 50, 56, 3, -1.0, 8.0))
    out = lg + [tail, body, wing, ruff, head]
    if v == "c":
        out.insert(0, part("40,32c 30,18 18,10 4,10c 12,20 20,34 30,44c",
                           detail=[] if q else [op("30,22 22,24"), op("24,16 14,18")]))
    return finish(out, "linen", subject="vulture", gloss="vulture")


# 06-002 buzzard (G004): buzzard. Perched level, broad in the wing, the round head with a small
# hooked beak, the short fanned tail, the breast barred. Not the falcon, which stands upright. c:
# turned to look back over its shoulder.
def s602(v, q):
    lg = bird_leg("52,70 52,90", 2.8, 8, q) + bird_leg("60,70 61,90", 2.8, 8, q)
    tail = part("12,60c 26,58c 28,66c 10,72c 8,66c")
    body = part("24,56c 34,44 50,38 64,38 74,42 78,52 72,64 60,72 44,72 30,68",
                detail=[] if q else [op("64,58 68,56"), op("62,64 66,62"), op("58,68 62,66")])
    wing = part("28,54c 40,44 56,44 62,52 56,62 40,66 26,64",
                detail=[] if q else feather_rows(32, 54, 48, 54, 2, 0.0, 6.0))
    if v != "c":
        head = headed("66,40c 66,30 72,26 80,26 86,30 88,36 84,40 80,38 78,42 72,44", 78, 32, q)
        beak = part("85,31c 90,33 90,38 87,39c")
    else:
        head = headed("70,42c 70,32 64,26 56,26 50,30 48,36 52,40 56,38 58,42 64,44", 58, 32, q)
        beak = part("51,31c 46,33 46,38 49,39c")
    return finish(lg + [tail, body, wing, head, beak], "wood", 100, 92, "buzzard", "buzzard")


# 06-004 griffon vulture (G014): griffon vulture. Standing tall, the long bare neck curved up out
# of the white ruff, the small head with its hooked beak, the wings lifted from the body. Not the
# vulture of 06-001, which hunches with its head on its shoulders. c: the wings folded.
def s604(v, q):
    lg = bird_leg("44,78 44,94", 3.0, 8, q) + bird_leg("52,78 53,94", 3.0, 8, q)
    tail = part("20,76c 30,74c 22,90c 14,88c")
    body = part("30,44c 42,40 54,44 58,56 56,70 48,80 36,82 24,78 26,62",
                detail=[] if q else [op("44,60 50,70")])
    neck = part(band("50,44 58,34 58,22 64,14", 4.2, 3.2, "butt", "butt", step=1.5))
    ruff = part("40,42c 48,36 58,38 60,46 54,50 46,50", detail=[] if q else [op("46,42 48,46"), op("52,40 54,45")])
    head = headed("60,16c 62,8 70,6 76,8 80,14 78,18 74,16 72,20 66,20", 70, 11, q, 1.1)
    if v != "c":
        wing = part("32,48c 22,32 14,20 4,14c 6,28 12,44 22,58c 30,66 40,60",
                    detail=[] if q else [op("12,24 18,40"), op("8,18 14,34")])
    else:
        wing = part("34,46c 46,52 50,64 46,76 34,86 20,88c 26,72 30,56",
                    detail=[] if q else feather_rows(32, 62, 44, 64, 2, -1.0, 8.0))
    return finish(lg + [tail, body, wing, neck, ruff, head], "wood", subject="griffon vulture", gloss="griffon vulture")


# 06-006 guinea fowl (G021): guinea fowl. The round dark body speckled all over with white, the
# small head with its horny casque and wattle, short legs. c: the head lowered, pecking.
def s606(v, q):
    lg = bird_leg("46,74 46,90", 2.6, 7, q) + bird_leg("54,74 55,90", 2.6, 7, q)
    body = part("14,60c 18,44 34,34 52,34 66,38 70,48 68,62 58,74 40,78 24,74")
    sp = [(x, y) for x, y in ((24, 52), (32, 46), (40, 42), (50, 40), (58, 44), (30, 58), (40, 54), (50, 50), (60, 54),
                              (36, 66), (46, 62), (56, 64), (24, 64))]
    speck = [part(circle(x, y, 1.6, 8), knock=False) for x, y in (sp[::2] if q else sp)]
    hy = 0 if v != "c" else 26
    neck = part(band(f"64,40 70,{32 + hy * 0.6} 74,{26 + hy}", 5.4, 4.2, "butt", "butt"))
    head = headed(f"70,{26 + hy}c 72,{18 + hy} 78,{16 + hy} 84,{20 + hy} 86,{25 + hy} 82,{27 + hy} 78,{30 + hy} 72,{30 + hy}", 77, 21 + hy, q, 1.1)
    casque = part(f"74,{18 + hy}c 75,{11 + hy}c 79,{17 + hy}c")
    wattle = part(f"78,{29 + hy}c 80,{34 + hy}c 82,{29 + hy}c")
    return finish(lg + [body] + speck + [neck, casque, head, wattle], "hair", 100, 92, "guinea fowl", "guinea fowl")


# 06-007 hoopoe (G022): hoopoe. Small and upright, the fan crest raised on the head, the long thin
# down-curved bill, the wings barred across. c: the crest laid flat along the nape.
def s607(v, q):
    lg = bird_leg("46,76 45,92", 2.4, 7, q) + bird_leg("52,76 53,92", 2.4, 7, q)
    tail = part("24,70c 32,68c 20,88c 14,86c")
    body = part("30,52c 38,42 52,38 62,42 64,54 58,68 46,78 32,76 26,66",
                detail=[] if q else [op("36,58 52,56"), op("34,64 50,62"), op("34,70 48,68")])
    head = headed("56,40c 56,32 62,28 68,28 72,32 72,38 66,42 60,44", 66, 33, q, 1.1)
    bill = part("71,34c 82,36 90,42 94,48c 92,49c 86,44 78,40 71,38c")
    if v != "c":
        crest = part("58,32c 52,18 56,10 62,16 64,8 70,14 74,12 72,24 70,30c",
                     detail=[] if q else [op("60,26 58,18"), op("64,24 66,14")],
                     solid=["56,14 58,10 60,16", "62,10 64,8 66,12", "70,13 74,12 72,16"])
    else:
        crest = part("58,32c 48,30 40,28 48,26 58,26 66,28c")
    return finish(lg + [tail, body, crest, head, bill], "skin-female", subject="hoopoe", gloss="hoopoe")


# 06-008 lapwing (G023): lapwing, the common folk. Standing, the thin crest swept back from the
# crown, the wings pinioned and crossed behind its back as the common folk are drawn. c: the wings
# free and folded.
def s608(v, q):
    lg = bird_leg("48,74 47,92", 2.4, 7, q) + bird_leg("54,74 55,92", 2.4, 7, q)
    tail = part("22,66c 30,64c 20,80c 14,78c")
    body = part("26,58c 34,46 48,40 60,42 66,52 62,66 50,76 36,76 26,70",
                detail=[] if q else [op("44,62 52,64 58,62")])
    head = headed("60,44c 60,34 66,30 72,30 76,34 76,40 70,44 64,46", 70, 36, q, 1.1)
    bill = part("75,36c 84,38c 75,40c")
    crest = part(band("64,32 56,26 48,26 44,30", 1.6, 0.8, "butt", "point", step=1.0))
    if v != "c":
        wings = [part(band("44,52 32,40 24,32", 4.0, 2.0, "butt", "point", step=1.5)),
                 part(band("40,54 30,48 20,46", 4.0, 2.0, "butt", "point", step=1.5))]
    else:
        wings = [part("30,56c 40,48 52,50 56,58 48,68 34,72 24,70",
                      detail=[] if q else feather_rows(32, 58, 46, 58, 2, 0.0, 6.0))]
    return finish(lg + [tail, body] + wings + [crest, head, bill], "faience", subject="lapwing", gloss="lapwing")


def ibis(q, crest=False, solid_body=False, head_down=False):
    legs_ = bird_leg("46,62 44,78 43,94", 2.4, 8, q) + bird_leg("54,62 55,78 57,94", 2.4, 8, q)
    bsil = "24,52c 30,42 42,38 56,38 66,40 70,46 68,56 58,64 44,66 32,64"
    body = part(bsil, detail=[] if (q or solid_body) else feather_rows(36, 46, 52, 46, 2, 0.0, 7.0),
                solid=[bsil] if solid_body else [])
    tail = part("26,52c 18,60c 14,58 20,50c")
    if not head_down:
        neck = part(band("64,44 68,34 70,24 74,17", 5.0, 3.8, "butt", "butt", step=2.0))
        head = part(ellipse(77, 16, 5.0, 4.4, 14))
        bill = part("80,13c 90,18 96,30 98,46c 96,45c 92,30 86,22 80,19c")
        det, sol = eye_at(78.6, 15, 1.1, quick=q)
        cr = part("74,12c 64,8 54,10 58,14 50,18 60,18 54,24 66,20 73,19c")
    else:
        neck = part(band("64,44 74,42 82,50 86,60", 5.0, 3.8, "butt", "butt", step=2.0))
        head = part(ellipse(87, 64, 4.4, 5.0, 14, 20))
        bill = part("84,67c 82,78 82,88 85,96c 86.6,95.6c 85.6,86 86,76 89,68c")
        det, sol = eye_at(88.2, 62.6, 1.1, quick=q)
        cr = part("84,61c 80,52 78,44 82,48 82,40 86,48 88,44 88,52 87,60c")
    head["detail"], head["solid"] = det, sol
    return legs_ + [tail, body, neck] + ([cr] if crest else []) + [bill, head]


# 06-009 crested ibis (G025): crested ibis. The ibis without the sacred one's tail plumes, a shaggy
# crest hanging from the nape. c: the head lowered, probing.
def s609(v, q):
    return finish(ibis(q, crest=True, head_down=v == "c"), "wood", subject="crested ibis", gloss="crested ibis")


# 06-011 flamingo (G027): flamingo, red. Tall on very long legs, the neck in an S, the thick bill
# bent sharply down at its middle. c: one leg drawn up.
def s611(v, q):
    if v != "c":
        legs_ = bird_leg("44,60 44,78 43,96", 2.0, 7, q) + bird_leg("50,60 52,78 53,96", 2.0, 7, q)
    else:
        legs_ = bird_leg("47,60 47,78 47,96", 2.0, 7, q) + [part(band("51,60 58,70 52,74", 2.4, 2.0, "butt", "round"))]
    body = part("26,48c 34,40 46,38 56,40 60,48 56,58 44,62 32,60", detail=[] if q else [op("34,50 48,50")])
    tail = part("28,48c 18,52c 26,56c")
    neck = part(band("56,42 62,30 56,20 56,10 62,4 70,4", 3.6, 3.0, "butt", "butt", step=1.0))
    head = part(ellipse(72, 6, 4.0, 3.4, 12))
    bill = part("74,3c 80,4 82,8 80,14 78,12 78,8 74,9c", solid=["79,9 81,10 80,14 78,12"])
    det, sol = eye_at(71.6, 5.4, 0.9, quick=q)
    head["detail"], head["solid"] = det, sol
    return finish(legs_ + [tail, body, neck, bill, head], "red", 70, 100, "flamingo", "flamingo, red")


# 06-012 black ibis (G028): black ibis. The ibis of 06-010 shape, its body painted solid black;
# no plumes over the tail. c: probing, the head down.
def s612(v, q):
    return finish(ibis(q, solid_body=True, head_down=v == "c"), "hair", subject="black ibis", gloss="black ibis")


# 06-013 stork (G029): stork. Tall, the long straight heavy bill held forward and down, the
# black flight feathers at the wing's end, the long legs. c: the bill pointing up, clattering.
def s613(v, q):
    legs_ = bird_leg("44,64 43,80 42,96", 2.4, 8, q) + bird_leg("52,64 54,80 55,96", 2.4, 8, q)
    body = part("18,52c 26,42 40,38 54,40 62,46 60,58 50,66 36,66 24,62")
    prim = "18,52c 30,48 40,50 30,58 20,58"
    flight = part(prim, solid=[prim])
    neck = part(band("58,44 62,34 64,24 66,16", 5.0, 4.0, "butt", "butt", step=2.0))
    head = part(ellipse(68, 14, 4.6, 4.0, 14))
    if v != "c":
        bill = part("71,12c 94,22c 92,24c 70,17c")
    else:
        bill = part("70,11c 76,-6c 78,-5c 72,12c")
    det, sol = eye_at(68.6, 13, 1.0, quick=q)
    head["detail"], head["solid"] = det, sol
    return finish(legs_ + [body, flight, neck, bill, head], "linen", subject="stork", gloss="stork")


# 06-015 egret (G033): egret. Slender, the neck in a deep S, the straight fine bill, and the long
# lace plumes of the breeding season trailing from the back over the tail. c: the neck drawn in.
def s615(v, q):
    legs_ = bird_leg("44,64 43,80 42,96", 2.0, 7, q) + bird_leg("50,64 52,80 53,96", 2.0, 7, q)
    plumes = part(None, detail=[op("40,46 26,54 12,60"), op("42,48 28,58 14,66"), op("44,50 32,62 20,70")][: 2 if q else 3])
    body = part("26,54c 32,46 44,42 54,44 58,52 54,62 42,66 30,64")
    if v != "c":
        neck = part(band("54,46 62,40 58,30 56,20 62,12", 3.0, 2.6, "butt", "butt", step=1.0))
        head = part(ellipse(64, 11, 3.4, 2.8, 12))
        bill = part("66,9c 84,12c 66,13c")
        det, sol = eye_at(64.4, 10.4, 0.8, quick=q)
    else:
        neck = part(band("54,46 60,42 62,36", 4.6, 3.6, "butt", "butt", step=1.0))
        head = part(ellipse(64, 34, 3.4, 2.8, 12))
        bill = part("66,32c 84,35c 66,36c")
        det, sol = eye_at(64.4, 33.4, 0.8, quick=q)
    head["detail"], head["solid"] = det, sol
    return finish(legs_ + [plumes, body, neck, bill, head], "linen", subject="egret", gloss="egret")


# 06-016 ostrich (G034): ostrich. The heavy round body with its cloud of tail plumes, the long
# bare neck, the small flat head, the two long thick legs. c: running, the wings lifted.
def s616(v, q):
    if v != "c":
        legs_ = bird_leg("50,62 52,78 50,94", 4.0, 8, q) + bird_leg("58,62 60,78 62,94", 4.0, 8, q)
    else:
        legs_ = bird_leg("50,62 42,76 34,90", 4.0, 8, q) + bird_leg("58,62 66,76 74,90", 4.0, 8, q)
    plumes = part("28,40c 14,34 8,40 12,46 6,50 12,56 22,56c", detail=[] if q else [op("12,42 22,46"), op("10,52 22,52")])
    body = part("22,46c 30,34 46,30 60,32 68,40 68,52 60,62 44,66 30,62")
    neck = part(band("62,36 68,26 70,14 72,6", 3.4, 2.6, "butt", "butt", step=1.5))
    head = part("70,4c 74,1 80,2 84,5 80,7 72,8c", solid=[circle(75, 4, 0.9, 8)])
    wing = part("34,40c 44,36 56,38 58,46 50,54 36,54" if v != "c" else "40,38c 46,24 58,18 62,22 58,34 48,42c",
                detail=[] if q else [op("40,46 52,46")])
    return finish(legs_ + [plumes, body, wing, neck, head], "hair", 70, 100, "ostrich", "ostrich")


# 06-017 cormorant (G035): cormorant, diver. Standing upright on a post, the wings held out from
# the body to dry, the long hooked bill. c: swimming low, only the head and back above the water.
def s617(v, q):
    if v != "c":
        post = tint(part("38,80c 56,80c 56,98c 38,98c"), "wood")
        body = part("38,30c 48,26 56,34 58,50 56,66 52,80 42,80 36,66 34,48")
        tail = part("40,78c 46,96c 38,94c")
        wings = [part("38,40c 26,30 12,30 6,36 14,44 26,50 36,54c",
                      detail=[] if q else [op("12,36 26,42"), op("14,40 28,46")]),
                 part("56,40c 68,30 82,30 88,36 80,44 68,50 58,54c",
                      detail=[] if q else [op("82,36 68,42"), op("80,40 66,46")])]
        neck = part(band("50,30 56,20 60,14", 4.4, 3.4, "butt", "butt"))
        head = headed("58,16c 60,10 66,8 70,10 72,14 68,16 64,18", 65, 12, q, 0.9)
        bill = part("70,11c 82,13 84,16 82,18c 80,16 72,15c")
        out = [post, tail, body] + wings + [neck, head, bill]
        return finish(out, "hair", subject="cormorant", gloss="cormorant, diver")
    water = tint(part(None, detail=[ripple(0, 100, 62, 1.6, 8)]), "water")
    body = part("10,62c 30,54 60,52 74,56 76,62c")
    neck = part(band("70,58 74,46 76,38", 5.0, 4.0, "butt", "butt"))
    head = headed("74,40c 76,32 82,30 88,32 90,36 86,38 80,40", 82, 34, q, 1.0)
    bill = part("88,33c 98,34 99,38 97,40c 95,37 88,37c")
    return finish([body, neck, head, bill, water], "hair", 100, 50, "cormorant", "cormorant, diver")


# 06-018 swallow (G036): swallow. Perched, small and sleek, the long pointed wings crossed past
# the deeply forked tail, the short wide bill. c: in flight, the wings swept.
def s618(v, q):
    if v != "c":
        lg = bird_leg("52,66 52,80", 2.0, 6, q)
        tail = [part("20,72c 32,62c 34,66c 12,88c"), part("26,74c 34,64c 36,68c 20,92c")]
        body = part("30,64c 36,54 48,48 60,46 70,50 72,58 66,66 52,70 38,70")
        head = headed("62,48c 64,40 70,36 76,38 80,44 76,48 70,50", 72, 42, q, 1.1)
        bill = part("79,43c 84,45c 78,47c")
        wing = part("40,56c 54,52 64,56 58,62 40,68 18,80c 28,66", detail=[] if q else [op("44,60 56,58")])
        return finish(lg + tail + [body, wing, head, bill], "faience", subject="swallow", gloss="swallow")
    body = part("20,52c 34,46 58,44 72,46 80,50 76,54 60,56 36,56")
    tail = part("22,52c 6,40c 14,52c 4,60c 22,56c")
    wings = [part("44,48c 40,30 32,16 24,8c 40,16 52,30 56,46c"), part("50,54c 46,70 40,84 30,92c 48,84 58,70 60,54c")]
    head = part("70,44c 80,42 86,46 88,50 80,52c", solid=[circle(80, 47, 1.0, 8)])
    return finish([wings[0], tail, body, head, wings[1]], "faience", subject="swallow", gloss="swallow")


# 06-019 sparrow (G037): sparrow, small. A small round bird perched on its two short legs, the
# short stout bill, the tail cocked up. c: hopping, the tail flicked down.
def s619(v, q):
    lg = bird_leg("46,74 46,88", 2.2, 6, q) + bird_leg("52,74 53,88", 2.2, 6, q)
    tail = part("24,54c 12,40c 18,38 30,50c") if v != "c" else part("24,62c 10,72c 14,76 28,68c")
    body = part("22,58c 26,46 40,38 54,38 64,42 68,52 64,64 54,74 40,76 28,72",
                detail=[] if q else feather_rows(32, 54, 50, 52, 2, 0.0, 7.0))
    head = headed("56,40c 56,30 62,26 70,26 76,30 76,38 70,42 62,44", 68, 32, q, 1.2)
    bill = part("75,32c 82,34c 75,37c")
    return finish(lg + [tail, body, head, bill], "wood", 90, 90, "sparrow", "sparrow, small")


def duck(q, tail="pin", swim=False):
    lg = [] if swim else (bird_leg("46,72 46,88", 2.6, 7, q) + bird_leg("54,72 55,88", 2.6, 7, q))
    if tail == "pin":
        t = part("16,56c 0,48c 4,46 20,52c")
    else:
        t = part("16,56c 8,50c 10,48 20,52c")
    body = part("14,58c 18,50 32,48 48,48 62,46 70,50 72,60 66,70 50,74 30,74 18,68",
                detail=[] if q else feather_rows(28, 56, 50, 56, 2, 0.0, 6.0))
    neck = part(band("64,50 68,40 70,32", 6.0, 5.0, "butt", "butt"))
    head = headed("64,32c 66,24 72,22 78,24 80,28 78,32 72,34", 73, 27, q, 1.1)
    bill = part("79,27c 88,28 90,31 86,33 79,32c")
    out = lg + [t, body, neck, head, bill]
    if swim:
        out.append(tint(part(None, detail=[ripple(0, 100, 70, 1.6, 8)]), "water"))
    return out


# 06-021 pintail duck (G039): duck, offspring. Standing, the long pointed tail feathers raised
# behind, the slender neck. c: swimming.
def s621(v, q):
    return finish(duck(q, "pin", swim=v == "c"), "wood", 100, 92, "pintail duck", "duck, offspring")


# 06-023 widgeon (G042): widgeon. A round-headed duck sitting on the water, the short tail, the
# blunt bill, a pale crown. c: diving, the tail up and the head under.
def s623(v, q):
    if v != "c":
        out = duck(q, "short", swim=True)
        out.insert(-2, part("68,25c 74,21 78,23 74,26c", solid=["68,25c 74,21 78,23 74,26c"], knock=False))
        return finish(out, "wood", 100, 80, "widgeon", "widgeon")
    water = tint(part(None, detail=[ripple(0, 100, 62, 1.6, 8)]), "water")
    body = part("30,62c 30,44 40,30 52,24 56,26 54,40 66,56 72,62c")
    tail = part("50,26c 52,12c 58,14 56,26c")
    return finish([tail, body, water], "wood", 100, 60, "widgeon", "widgeon")


# 06-024 quail chick (G043): quail, chick. The downy chick on its two legs, round, the stub wing,
# no tail, the small pointed beak. c: running.
def s624(v, q):
    if v != "c":
        lg = bird_leg("42,76 42,92", 2.4, 8, q) + bird_leg("50,76 52,92", 2.4, 8, q)
    else:
        lg = bird_leg("42,76 36,92", 2.4, 8, q) + bird_leg("50,76 58,90", 2.4, 8, q)
    body = part("20,60c 22,44 32,32 44,30 50,22 58,18 66,20 70,28 68,34 62,38 64,50 62,64 52,76 36,78 24,72")
    wing = part("30,52c 40,46 48,50 44,58 34,62c", detail=[] if q else [op("34,54 40,56")])
    det, sol = eye_at(62, 26, 1.2, quick=q)
    body["detail"], body["solid"] = det + ([] if q else [op("26,62 30,70")]), sol
    beak = part("69,27c 75,29c 69,31c")
    return finish(lg + [body, wing, beak], "skin-female", 80, 100, "quail chick", "quail, chick")


# 06-025 duckling (G047): duckling. Sitting low and round, the big head, the flat little bill; no
# legs show. Not the quail chick, which stands. c: on the water.
def s625(v, q):
    body = part("10,78c 12,64 24,56 38,56 46,50 46,38 52,30 62,28 72,32 76,40 74,46 68,50 66,58 72,66 70,78c",
                detail=[] if q else [op("26,68 40,66 50,70")])
    det, sol = eye_at(64, 38, 1.4, quick=q)
    body["detail"] += det
    body["solid"] = sol
    bill = part("75,40c 86,42 88,46 84,48 74,46c")
    out = [body, bill]
    out.append(tint(part(None, detail=[ripple(0, 96, 80, 1.6, 7)]), "water") if v == "c" else part("6,78c 84,78c 84,82c 6,82c"))
    return finish(out, "skin-female", 90, 70, "duckling", "duckling")


def plover(q):
    lg = bird_leg("44,70 44,90", 2.0, 6, q) + bird_leg("50,70 51,90", 2.0, 6, q)
    tail = part("20,58c 10,60c 18,64c")
    body = part("18,58c 24,48 36,42 50,42 58,48 58,58 50,68 36,70 24,66")
    head = headed("50,44c 50,36 56,32 62,32 66,36 66,42 60,46", 59, 37, q, 1.0)
    bill = part("65,37c 74,39c 65,41c")
    return lg + [tail, body, head, bill]


# 06-026 two plovers (G050): plovers. Two small long-legged shore birds, one a step behind and
# above the other, both facing right. c: the two side by side, level.
def s626(v, q):
    back = moved(plover(q), lambda x, y: (x - 24, y - 14) if v != "c" else (x - 36, y))
    out = back + plover(q)
    return finish(out, "wood", 100, 80, "two plovers", "plovers")


# 06-028 ducklings in a nest (G048): nest, brood. A woven nest bowl, three ducklings sitting in it
# with their heads above the rim. c: an egg in the nest beside them.
def s628(v, q):
    out = []
    xs = (24, 46, 68) if v != "c" else (30, 56)
    for x in xs:
        hd = part(f"{x - 8},60c {x - 8},46 {x - 2},40 {x + 6},40 {x + 12},44 {x + 12},52 {x + 8},56 {x + 8},60c")
        det, sol = eye_at(x + 4, 47, 1.1, quick=q)
        hd["detail"], hd["solid"] = det, sol
        out += [tint(hd, "skin-female"), tint(part(f"{x + 11},47c {x + 18},49 {x + 18},52 {x + 11},52c"), "skin-female")]
    if v == "c":
        out.append(tint(part(ellipse(80, 54, 6, 8, 14)), "linen"))
    nest = part("6,58c 94,58c 92,72 80,84 50,88 20,84 8,72",
                detail=[] if q else [op("10,66 50,70 90,66"), op("16,76 50,80 84,76")])
    out.append(tint(nest, "cord"))
    box, out = fit_box(out, 100, 80)
    return S("ducklings in a nest", "nest, brood", box, out)


# 06-030 wing (H005): wing, shelter. One wing spread level, the coverts in rows and the long
# flight feathers fanning to the right. c: the wing raised, pointing up.
def s630(v, q):
    sil = ("4,42c 20,32 44,28 66,28 84,30 98,36c 88,42c 92,48c 78,49c 80,56c 66,55c 66,62c 54,59c 50,65c 40,61c "
           "32,64c 26,59c 16,60c 8,52")
    det = [] if q else (feather_rows(10, 44, 40, 40, 2, 0.0, 8.0) +
                        [op(f"{x},{38 + (x - 50) * 0.04} {x - 4},{58 - (x - 50) * 0.2}") for x in (50, 62, 74, 86)])
    w = part(sil, detail=det)
    out = [w] if v != "c" else [xpart(w, rot_about(50, 50, -70))]
    return finish(out, "faience", 100, 64 if v != "c" else 100, "wing", "wing, shelter")


# 06-032 egg (H008): egg, beginning. The egg on its side, broad end left. c: the egg standing on
# end.
def s632(v, q):
    e = part(ellipse(50, 50, 30, 22, 24) if v != "c" else ellipse(50, 50, 22, 30, 24),
             detail=[] if q else [op("30,40 36,34 44,32" if v != "c" else "36,32 40,26 46,24")])
    return finish([e], "linen", 70, 60 if v != "c" else 80, "egg", "egg, beginning")


# 06-033 claw (H007): claw, seize. A bird's foot from the shank down, the three long toes spread
# forward and the hind toe back, each ending in a hooked talon. c: the talons closed on a fish.
def s633(v, q):
    shank = part(band("40,6 42,30 44,50", 7.0, 6.0, "butt", "butt"), detail=[] if q else [op("39,20 45,20"), op("40,30 46,30"), op("41,40 47,40")])
    toes = [part(band("44,50 60,60 76,62", 5.0, 3.6, "butt", "butt")), part(band("44,50 56,70 62,84", 5.0, 3.6, "butt", "butt")),
            part(band("44,50 40,68 34,82", 5.0, 3.6, "butt", "butt")), part(band("42,48 28,50 18,46", 4.6, 3.4, "butt", "butt"))]
    claws = [part("75,60c 82,60 84,66 80,68c 79,64 76,64c"), part("60,82c 64,88 62,94 58,92c 60,90 58,86c"),
             part("35,80c 34,88 30,92 28,88c 30,86 32,82c"), part("19,44c 12,42 8,46 10,50c 12,47 18,48c")]
    out = [shank] + toes + claws
    if v == "c":
        out.insert(0, tint(part("20,72c 40,64 64,66 80,72 70,78 44,80 24,78c 14,84c 12,66c"), "faience"))
    return finish(out, "skin-female", 90, 100, "claw", "claw, seize")


# 06-034 bird head, beak open (H018): cry, call. A bird's head on its neck, the beak gaping open,
# the tongue showing. c: the neck stretched up, calling to the sky.
def s634(v, q):
    neck = part(band("30,98 34,74 40,56", 14.0, 12.0, "butt", "butt"))
    head = headed("30,60c 26,44 32,30 46,26 58,30 64,38 62,46 54,50 48,58", 48, 38, q, 2.0)
    up = part("62,36c 80,30 96,28c 90,34 76,38 64,42c")
    lo = part("62,46c 78,48 92,54c 80,56 68,54 56,52c")
    tongue = part("64,42c 80,42c 66,46c", solid=["64,42c 80,42c 66,46c"], knock=False)
    out = [neck, head, lo, tongue, up]
    if v == "c":
        out = [xpart(p_, rot_about(34, 90, -35)) for p_ in out]
    return finish(out, "wood", 100, 100, "bird head, beak open", "cry, call")


register(SIGNS, "06", [("001", s601, 3), ("002", s602, 3), ("004", s604, 3), ("006", s606, 3), ("007", s607, 3),
                       ("008", s608, 3), ("009", s609, 3), ("011", s611, 3), ("012", s612, 3), ("013", s613, 3),
                       ("015", s615, 3), ("016", s616, 3), ("017", s617, 3), ("018", s618, 3), ("019", s619, 3),
                       ("021", s621, 3), ("023", s623, 3), ("024", s624, 3), ("025", s625, 3), ("026", s626, 3),
                       ("028", s628, 3), ("030", s630, 3), ("032", s632, 3), ("033", s633, 3), ("034", s634, 3)])

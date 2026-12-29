# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 4: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _local, _unit  # noqa: F401


PALM_SIL = ("23,98c 22,80 20,69 15,62 9,51 7,45 10,43 14,46 20,53 23,55c 22.5,31 23.5,22 27,20 30.5,22 31.5,31 "
           "32,49c 32.5,24 33.5,15 37,13 40.5,15 41.5,24 41.5,49c 42,26 43,19 46.5,17.5 50,19.5 50.5,27 50.5,51c "
           "51.5,34 53,30 55.5,30 58,32 58,40 57,56 55,68 49,80 47,98c")


def sign_palm():
    # A frontal hand, fingers up: the witness's gesture. A cord bracelet at the wrist.
    sil = PALM_SIL
    return sign("palm", "the open palm", 4, (60, 100),
                [part(sil, detail=[op("24,70 33,74 44,72"), op("23,89 35,90 47,89"), op("23,93 35,94 47,93")])],
                note="the hand that witnesses")


def sign_halzi():
    # The heart bound and sealed with a cord and knot.
    heart = part("40,24 56,22 68,30 72,44 66,62 54,78 38,94c 30,80 16,64 10,48 12,32 24,24",
                 detail=[op("26,36 30,52 38,66")])
    c1 = band_piece("40,22 54,36 64,52 66,58", 3.6, 0, 1, ends=True)
    c2 = band_piece("40,22 26,36 16,50 13,56", 3.6, 0, 1, ends=True)
    ends_ = [part(band("40,20 34,12 26,8", 3.2, 2.6, "butt", "butt")), part(band("41,20 47,11 56,7", 3.2, 2.6, "butt", "butt"))]
    knot = part(ellipse(40.5, 21, 4.6, 3.6, 12), solid=[ellipse(40.5, 21, 4.6, 3.6, 12)])
    return sign("halzi", "halzi, the heart", 4, (80, 100), [heart, c1, c2] + ends_ + [knot], value="h-l-z",
                note="the heart bound and sealed as an account")


def S(key, name, box, parts, value=None, note=""):
    return sign(key, name, 4, box, parts, value=value, note=note)


# 04-003 open eye (D004): see, watch. The plain eye: lids, iris and pupil, the outer corner
# drawn back. No cheek markings.
def s003(v, q):
    eye = part("4,50c 20,37 40,31 60,32 78,37 94,48c 78,59 58,65 38,64 20,58",
               detail=[(circle(54, 48, 13.5, 20), True)], solid=[circle(54, 48, 6.4, 14)])
    lid = [] if q else [part(None, detail=[op("10,42 28,30 52,25 74,28 90,38")])]
    if q:
        eye["detail"] = []
        eye["solid"] = [circle(54, 48, 8.0, 14)]
    return S("open eye", "the eye", (100, 100), [eye] + lid)


# 04-006 mouth (D021): mouth, speak.
def s006(v, q):
    m = part("4,50c 20,38 38,34 50,38 62,34 80,38 96,50c 80,62 62,68 50,68 38,68 20,62",
             detail=[] if q else [op("6,50 28,49 50,52 72,49 94,50")])
    return S("mouth", "the mouth", (100, 100), [m])


# 04-011 hand (D046): hand, do. The flat hand, palm down, fingers forward, thumb along the top.
def s011(v, q):
    h = part("6,45c 28,43 40,41.5 48,38 57,34.5 65.5,34.5 68,37 65,40.5 58,42.6c 74,43 88,44 95,47.5 95,53 88,55.5 74,57 "
             "52,58.5 30,58.5 6,57c",
             detail=[] if q else [op("58,50 76,50 90,51"), op("40,46 50,44.4 58,42.8"), op("89,45.4 92,47.8 92,51")])
    return S("hand", "the hand", (100, 100), [h])


# 04-015 legs walking (D054): go, walk. Two legs striding, cut at the hip.
def s015(v, q):
    def leg(pts, fa):
        hip, kn, an = [C(*p) for p in pts]
        d = _unit(an[0] - kn[0], an[1] - kn[1])
        calf = (kn[0] + (an[0] - kn[0]) * 0.32 + d[1] * 0.14 * U, kn[1] + (an[1] - kn[1]) * 0.32 - d[0] * 0.14 * U)
        return [part(limb([hip, kn, calf, an], [LEG_W[0] * U, LEG_W[1] * U, CALF_W * U, LEG_W[2] * U])), foot_kit(an[0], an[1], fa)]
    far = leg([(-0.4, 10.0), (-1.3, 6.0), (-2.6, 0.95)], 0.0)
    near = leg([(0.4, 10.0), (1.6, 6.0), (3.0, 0.95)], 0.0)
    hip = part(CP("-1.5,11.1c 1.5,11.1c 1.5,9.0c -1.5,9.0c"),
               show=[(CP("-1.5,9.0c -1.5,11.1c 1.5,11.1c 1.5,9.0c"), False)])
    from g01 import ankles
    parts = far + near + [hip] + ankles(dict(far_leg=[(-0.4, 10.0), (-1.3, 6.0), (-2.6, 0.95)],
                                             near_leg=[(0.4, 10.0), (1.6, 6.0), (3.0, 0.95)]))
    if not q:
        parts.append(part(None, detail=[(CP("-0.4,9.9 0.0,9.0"), False)]))
    box, ps = fit_figure(parts, 12.0)
    return S("legs walking", "go, walk", box, ps)


def halzi_quick():
    sgn = sign_halzi()
    return quick_cut(sgn)


# 04-020 long bone: bone, remains.
def s020(v, q):
    b = part("8,44 13,37.5 21,38 26,44.5c 74,44.5c 79,38 87,37.5 92,44 90,50 92,56 87,62.5 79,62 74,55.5c "
             "26,55.5c 21,62 13,62.5 8,56 10,50",
             detail=[] if q else [op("14,43 18,50 14,57"), op("86,43 82,50 86,57"), op("34,48 66,48")])
    return S("long bone", "bone, remains", (100, 100), [b])


# 04-021 wrapped bundle on a bier (Khelathi): the embalmed soul-part (qelt); foremost.
def s021(v, q):
    parts = bed_kit(-6.0, 6.0, 3.0, q) + [mummy_kit(-6.2, 6.4, 3.0, q, 6)]
    box, ps = fit_figure(parts, 7.0)
    return S("wrapped bundle on a bier", "qelt", box, ps, value="q-l-t")


# 04-023 pan of a balance with a heart in it: the heart in the scale.
def s023(v, q):
    ring = part(circle(50, 10, 3.4, 12))
    cords = part(None, detail=[op("48,13 18,62"), op("52,13 82,62")] + ([] if q else [op("50,13.4 50,40")]))
    f = lambda x, y: (x * 0.44 + 32.4, y * 0.44 + 24)
    heart = moved([part("40,24 56,22 68,30 72,44 66,62 54,78 38,94c 30,80 16,64 10,48 12,32 24,24",
                        detail=[] if q else [op("26,36 30,52 38,66")])], f)
    pan = part("14,62c 86,62c 79,74 64,81 50,82 36,81 21,74", detail=[] if q else [op("20,67c 80,67c")])
    return S("pan of a balance with a heart in it", "the heart in the scale", (100, 100), [cords, ring] + heart + [pan])


# 04-024 hand holding a graver (Khelathi): craft, artisan (zemnu).
def s024(v, q):
    graver = part(band("46,14 58,46 70,82", 6.0, 3.4, "round", "point", step=2.0),
                  detail=[] if q else [op("52.2,26 56.4,25")])
    arm = part(band("2,44 22,46 38,48", 15.0, 13.0, "butt", "butt"))
    fist = hand_kit(38, 48, 2, 13.0, "fist", False, q)
    return S("hand holding a graver", "zemnu, craft", (100, 100), [graver, arm, fist], value="z-m-n")


SIGNS = {
    "04-017.a": sign_palm,
    "04-018.a": sign_halzi,
    "04-018.b": halzi_quick,
}
for _id, _fn in (("003", s003), ("006", s006), ("011", s011), ("015", s015), ("020", s020), ("021", s021),
                 ("023", s023), ("024", s024)):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"04-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 2 ========================================================================================


# 04-009 forearm, palm up: give, given. The forearm level from the left edge, the hand held flat
# and open, palm up, fingers together and straight, the thumb raised at the near side: the
# sovereign's open palm, with nothing on it.
def s009(v, q):
    arm = part("4,44c 46,44c 50,42 52,36 54,30 57,29 59,31 58.5,37 58,43c 74,43.5 88,44.5 95,46 96,48.5 94,50.5 "
               "86,52 72,54 56,57 44,58.5 4,58c",
               detail=[] if q else [op("60,48 76,48.6 91,48.8"), op("44,45 45,51 44,57.5")])
    box, ps = fit_box([arm], 100, 100)
    return S("forearm, palm up", "give", box, ps)


# 04-026 two hands shaping a lump of clay: make, shape. The hands cupped round the lump from
# either side, thumbs up and fingers curled in, the clay bulging between them on a short ground
# line.
def s026(v, q):
    lump = part("26,74c 24,58 32,42 50,37 68,42 76,58 74,74c", detail=[] if q else [op("38,52 50,47 62,52")])
    ground = part("16,74c 84,74c 84,78c 16,78c")
    left = [part("2,58c 14,58 19,56 18,49 20,45.5 23,47 24,52 27,47 31,42 36,38.5 40.5,38.5 42,41.5 40,44.5 37,46.5 "
                 "34,52 32,58 31,63 30,72c 2,72c", detail=[] if q else [op("26,58 30,49 35,43"), op("2,65 14,65 22,63")][:1])]
    right = mirror_x(left, 50)
    return S("two hands shaping a lump of clay", "make, shape", (100, 82), [lump, ground] + left + right)


# 04-027 forearm, the hand closed on a rope's end: take, seize. The forearm level from the left
# edge, the fist turned down over the end of a short rope that hangs from it and curls once.
def s027(v, q):
    rope = part(band("50,50 51,64 47,74 51,82 58,80 57,73 51,72", 4.4, 3.8, "butt", "round", step=1.5),
                detail=[] if q else [op("49.2,58 52.6,59.4"), op("48.4,66 51.8,67.6")])
    arm = part(band("2,40 22,41 38,42", 15.0, 13.0, "butt", "butt"))
    fist = hand_kit(38, 42, 4, 13.0, "fist", False, q)
    return S("forearm, the hand closed on a rope's end", "take", (100, 88), [rope, arm, fist])


# 04-028 legs striding down a slope: come down, go down. The walking legs of 04-015 on a ground
# line falling to the right, the front foot lower than the rear, the stride long.
def s028(v, q):
    from g01 import ankles
    tilt = 20.0
    p = dict(far_leg=[(-0.4, 10.0), (-1.6, 6.0), (-3.4, 2.0)], near_leg=[(0.4, 10.0), (1.9, 5.6), (3.6, -0.6)],
             far_foot=tilt, near_foot=tilt)

    def leg(pts, fa):
        hip, kn, an = [C(*pt) for pt in pts]
        d = _unit(an[0] - kn[0], an[1] - kn[1])
        calf = (kn[0] + (an[0] - kn[0]) * 0.32 + d[1] * 0.14 * U, kn[1] + (an[1] - kn[1]) * 0.32 - d[0] * 0.14 * U)
        return [part(limb([hip, kn, calf, an], [LEG_W[0] * U, LEG_W[1] * U, CALF_W * U, LEG_W[2] * U])), foot_kit(an[0], an[1], fa)]
    hip = part(CP("-1.5,11.1c 1.5,11.1c 1.5,9.0c -1.5,9.0c"),
               show=[(CP("-1.5,9.0c -1.5,11.1c 1.5,11.1c 1.5,9.0c"), False)])
    k = math.tan(math.radians(tilt))
    y0 = 2.0 - 1.02 - 3.4 * k  # the rear sole's line, run back to x = 0
    slope = part(CP(f"-6.0,{y0 + 6.0 * k}c 8.0,{y0 - 8.0 * k}c 8.0,{y0 - 8.0 * k - 0.7}c -6.0,{y0 + 6.0 * k - 0.7}c"))
    parts = [slope] + leg(p["far_leg"], tilt) + leg(p["near_leg"], tilt) + [hip] + ankles(p)
    if not q:
        parts.append(part(None, detail=[(CP("-0.4,9.9 0.0,9.0"), False)]))
    box, ps = fit_figure(parts, 12.0, ground=False)
    return S("legs striding down a slope", "come down, go down", box, ps)


for _id, _fn in (("009", s009), ("026", s026), ("027", s027), ("028", s028)):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"04-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 3 ========================================================================================

from g01 import register  # noqa: E402


# 04-001 head in profile (D001): head, chief. The shared head of the figures at large: the short
# wig, the ear, the frontal eye, cut at the neck.
def s001(v, q):
    neck = part(limb([C(0.25, -2.6), C(0.25, -3.6)], [1.3 * U, 1.3 * U], "butt", "butt"))
    parts = [neck] + head_kit(0.2, 0.0, "wig", q)
    box, ps = fit_box(parts, 100, 100)
    return S("head in profile", "head, chief", box, ps)


# 04-002 face in profile (D002): face, before. The face alone, as a mask is cut: brow, nose,
# lips and chin, closed by a straight edge behind the eye; no hair, no ear, no neck.
def s002(v, q):
    h = 30.0
    L = _local(0, 0, h)
    sil = L(FACE + " 0.08,1.0c -0.06,0.96c -0.08,0.5 -0.06,0.04c")
    det = [] if q else [(L("0.12,0.37 0.21,0.345 0.30,0.37"), False)]
    eye = L("0.11,0.445c 0.20,0.405 0.29,0.44c 0.20,0.475")
    det.append((eye, True))
    f = part(sil, detail=det, solid=[circle(0.205 * h, 0.441 * h, 0.035 * h, 8)])
    box, ps = fit_box([f], 70, 100)
    return S("face in profile", "face, before", box, ps)


# 04-004 ear (D018): hear, obey. The outer ear, its rim curling in at the top and the lobe below,
# the inner fold and the opening.
def s004(v, q):
    ear_ = part("40,6 58,5 72,14 80,30 79,48 72,60 64,70 61,82 55,93 45,96 37,90 37,80 43,70 46,60 40,52 "
                "30,42 26,28 29,14",
                detail=[] if q else [op("42,20 56,17 66,26 68,40 62,50 54,54"), op("50,62 54,70 52,78")],
                solid=[ellipse(49, 42, 3.4, 4.6, 12, 20)])
    box, ps = fit_box([ear_], 70, 100)
    return S("ear", "hear, obey", box, ps)


# 04-005 nose, eye and cheek (D019): smell, breathe. The middle of a face in profile: the brow, the
# frontal eye under it, the nose running down to the nostril, and the cheek curving back below.
def s005(v, q):
    face_ = part("6,8c 40,8 50,9 56,16 60,30 68,48 80,64 84,72 78,76 68,74 60,78 50,82 38,86 22,90 6,92c",
                 detail=[(parse("20,40c 32,32 44,38c 32,44"), True)] + ([] if q else [op("18,28 30,24 44,28"),
                                                                                       op("60,80 50,72 46,62")]),
                 solid=[circle(32, 38.4, 3.0, 10), ellipse(70, 70, 3.0, 2.0, 10, 30)])
    box, ps = fit_box([face_], 90, 100)
    return S("nose, eye and cheek", "smell, breathe", box, ps)


# 04-007 tongue (F020): tongue, taste. The tongue laid out level, the root cut square at the left,
# the tip rounded, a groove down its middle.
def s007(v, q):
    t = part("6,40c 46,38 70,36 86,38 95,46 95,54 86,62 70,64 46,62 6,60c",
             detail=[] if q else [op("10,50 46,50 78,50")])
    box, ps = fit_box([t], 100, 40)
    return S("tongue", "tongue, taste", box, ps)


# 04-008 breast (D027): breast, nourish. The breast in profile, hanging from the chest line, the
# nipple at its lowest point.
def s008(v, q):
    chest = part("10,4c 34,4c 34,10c 10,10c")
    br = part("12,10c 32,10c 46,18 58,32 66,52 68,70 62,84 52,90 40,88 30,78 22,60 16,36",
              detail=[] if q else [op("42,70 50,80 56,82")],
              solid=[ellipse(60, 84, 3.6, 3.0, 10, -30)])
    box, ps = fit_box([chest, br], 70, 100)
    return S("breast", "breast, nourish", box, ps)


# 04-010 two arms embracing (D032): embrace, enfold. Two arms from the shoulders curving down and
# in to meet, the near hand laid over the far one, the space between them held.
def s010(v, q):
    far = part(band("88,10 92,40 80,64 58,76 40,78", 11.0, 8.0, "butt", "butt", step=2.0))
    far_hand = hand_kit(40, 78, 172, 8.0, "hang", False, q)
    near = part(band("12,10 8,40 20,64 42,76 60,78", 11.0, 8.0, "butt", "butt", step=2.0))
    near_hand = hand_kit(60, 78, 8, 8.0, "hang", False, q)
    box, ps = fit_box([far, far_hand, near, near_hand], 100, 90)
    return S("two arms embracing", "embrace, enfold", box, ps)


# 04-012 fist (D049): grasp, hold. The fist alone on a short wrist, closed on nothing, knuckles
# forward and the thumb laid over the fingers.
def s012(v, q):
    fist = part("30,98c 30,74 28,60 26,46 28,30 36,20 50,15 62,16 70,20 74,27c 77,33 76,40c 75,46 70,51c 64,55 56,57 52,70 52,98c",
                detail=[op("27,44 40,40 52,42 60,48")] +
                       ([] if q else [op("62,18 64,22 66,28 74,27"), op("58,30 66,32 76,33"), op("60,40 68,42 75,46")]))
    box, ps = fit_box([fist], 70, 100)
    return S("fist", "grasp, hold", box, ps)


# 04-013 finger (D050): finger, one. One finger upright, the nail at its tip and the creases of the
# two joints.
def s013(v, q):
    f = part("38,98c 37,70 37,40 38,18 42,6 50,4 58,6 62,18 63,40 63,70 62,98c",
             detail=[op("43,22c 44,10 50,8 56,10 57,22c 50,24")] +
                    ([] if q else [op("40,46 60,46"), op("40,50 60,50"), op("40,74 60,74")]))
    box, ps = fit_box([f], 40, 100)
    return S("finger", "finger, one", box, ps)


def single_leg(hip, kn, an, fa=0.0):
    hip, kn, an = C(*hip), C(*kn), C(*an)
    d = _unit(an[0] - kn[0], an[1] - kn[1])
    calf = (kn[0] + (an[0] - kn[0]) * 0.32 + d[1] * 0.14 * U, kn[1] + (an[1] - kn[1]) * 0.32 - d[0] * 0.14 * U)
    return [part(limb([hip, kn, calf, an], [LEG_W[0] * U, LEG_W[1] * U, CALF_W * U, LEG_W[2] * U], "butt", "butt")),
            foot_kit(an[0], an[1], fa)]


# 04-014 leg with bent knee (D056): leg, kneel. One leg from the hip, the thigh running forward
# to the bent knee and the shin back down to the foot, cut square at the hip.
def s014(v, q):
    from g01 import ankles
    pts = [(-3.6, 6.4), (1.6, 6.0), (0.6, 0.95)]
    parts = single_leg(*pts) + ankles(dict(near_leg=pts))
    box, ps = fit_figure(parts, 8.0)
    return S("leg with bent knee", "leg, kneel", box, ps)


# 04-016 foot and lower leg (D058): foot, stand. The shin from below the knee to the ankle and the
# foot flat on the ground.
def s016(v, q):
    from g01 import ankles
    kn, an = C(0.0, 6.0), C(0.3, 0.95)
    shin = part(limb([kn, an], [1.25 * U, LEG_W[2] * U], "butt", "butt"))
    parts = [shin, foot_kit(an[0], an[1], 0.0)] + ankles(dict(near_leg=[(0, 7), (0.0, 6.0), (0.3, 0.95)]))
    if not q:
        parts.append(part(None, detail=[(CP("0.25,4.6 0.35,3.2"), False)]))
    box, ps = fit_figure(parts, 7.0)
    return S("foot and lower leg", "foot, stand", box, ps)


# 04-019 lock of hair (D003): hair, youth. A single lock, bound at the top, falling and curling
# at its end, the strands drawn along it.
def s019(v, q):
    spine = "40,10 46,28 44,46 38,62 38,76 46,86 56,86 60,78"
    lock = part(band(spine, 16.0, 6.0, "butt", "round", step=1.5),
                detail=[] if q else [op("36,18 41,32 38,48 33,62"), op("44,16 50,32 48,48 42,62"),
                                     op("40,66 42,78 48,82")])
    tie = part("31,8c 49,8c 49,14c 31,14c", solid=["31,8c 49,8c 49,14c 31,14c"])
    box, ps = fit_box(tint([lock, tie], "hair"), 50, 100)
    return S("lock of hair", "hair, youth", box, ps)


# 04-022 footprint (Khelathi): trace, track. The print of a bare foot seen from above, heel at the
# foot, the five toes at the head.
def s022(v, q):
    sole = part("40,96 30,92 26,80 30,64 34,52 30,40 30,28 38,20 52,18 64,22 70,32 68,48 62,62 60,78 56,92")
    toes = [part(ellipse(x, y, r, r * 1.25, 12)) for x, y, r in
            ((60, 10, 5.4), (48, 7.2, 4.2), (38, 9, 3.6), (30, 13, 3.2), (24, 19, 2.8))]
    if q:
        toes = [dict(t, solid=[t["sil"]]) for t in toes]
    box, ps = fit_box(tint([sole] + toes, "pottery"), 50, 100)
    return S("footprint", "trace, track", box, ps)


# 04-025 hand over a closed eye (Khelathi): hidden, withdrawn from sight. The eye of 04-003 shut,
# the lid down and its lashes along the lower edge, and the open palm of 04-017 laid over its
# middle from above, fingers down.
def s025(v, q):
    eye = part("4,56c 20,48 40,44 60,45 78,48 94,56c 78,64 58,70 38,69 20,64",
               detail=[op("8,56 30,57.6 54,58 78,57 92,56")] +
                      ([] if q else [op(f"{x},{58.2 - abs(x - 50) * 0.02} {x - 1.5},{64 - abs(x - 50) * 0.04}") for x in (28, 40, 52, 64, 76)]))
    k = 0.62
    f = lambda x, y: (52 - (x - 32) * k, 28 - (y - 98) * k)
    hand_ = moved([part(PALM_SIL, detail=[] if q else [op("24,70 33,74 44,72")])], f)
    box, ps = fit_box([eye] + hand_, 100, 100)
    return S("hand over a closed eye", "hidden, withdrawn from sight", box, ps)


register(SIGNS, "04", [("001", s001, 2), ("002", s002, 2), ("004", s004, 2), ("005", s005, 2), ("007", s007, 2),
                       ("008", s008, 2), ("010", s010, 2), ("012", s012, 2), ("013", s013, 2), ("014", s014, 2),
                       ("016", s016, 2), ("019", s019, 2), ("022", s022, 2), ("025", s025, 2)])

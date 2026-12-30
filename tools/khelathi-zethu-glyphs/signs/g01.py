# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 1: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _bounds, _local, _unit  # noqa: F401


def sign_lem():
    # Kneeling on both knees, sitting back on the heels, both palms up on the thighs: the open
    # account. Waist wrap with a knotted hip cord; skull-cap with a short tail at the nape. The
    # far arm passes behind the body; its forearm and hand show over the far thigh.
    h = 23
    rear_arm = part(band("41,34 42,46 47,56 61,61 75,62.5", 5.2, 3.8, "round", "butt"))
    body = part(
        "50,18c 49.5,26 43,28.5 38,31 36,36 38,44 42,52 43,58 40,65 36,73 34.5,81 35.5,88c 28,97c 89,97c "
        "92.5,90 91,81 85,74 74,69.5 63,65c 60.5,59 60,53 62,46 66,39 68,34 66,30 61,27.5 59,18c",
        detail=[op("88,90 70,89.5 52,89 37,88.5"), op("43,58.5 52,59.5 61,60"), op("75,69.8 73,79 75,89.6")])
    cord = part("42,61 45,60 46,63 44,65 41,64", detail=[op("43,65 42,71 43,77")],
                solid=["42,61 45,60 46,63 44,65 41,64"])
    near_arm = part(band("65,33 64.5,44 66,54 75,62 84,66.5", 5.4, 3.8, "round", "butt"))
    return sign("lem", "lem, the servant", 1, (100, 100),
                [rear_arm, hand_up(75, 62.5, -2, 3.8), body, cord, near_arm, hand_up(84, 66.5, 14, 3.8),
                 face(55, 4, h), ear(55, 4, h), skullcap(55, 4, h)],
                value="l-m", note="kneeling, palms up: the open account")



def lem_quick():
    """The servant's quick cut: the same figure without the ear, the brow, the eye's contour,
    the cord's tail and the fold lines."""
    sgn = sign_lem()
    keep = []
    for i, p in enumerate(sgn["parts"]):
        if i == 7:  # the ear
            continue
        if i == 2:  # body: keep only the waist line
            p = dict(p, detail=p["detail"][1:2])
        if i == 3:  # cord: the knot without its tail
            p = dict(p, detail=[])
        if i == 6:  # face: the pupil alone, a little larger
            p = dict(p, detail=[], solid=[circle(55 + 0.205 * 23, 4 + 0.441 * 23, 0.045 * 23, 8)])
        keep.append(p)
    return dict(sgn, parts=keep)


def lem_one_hand():
    """The servant with the far arm left out: one palm up on the near thigh."""
    sgn = sign_lem()
    return dict(sgn, parts=sgn["parts"][2:])


# -- figure signs -------------------------------------------------------------------------------
# Poses in canon units (y up, ground 0). SEAT is the Egyptian seated man (A001): sitting back on
# the far heel, the near knee raised, the near foot flat before him. KNEEL sits back on both
# heels. STAND is the canon standing figure; STRIDE puts the near leg forward.

SEAT_KILT = "-1.15,6.6c 1.15,6.6c 3.35,5.85c 3.1,4.7 2.2,3.7 0.6,2.75 -0.8,2.05 -1.75,2.5 -1.9,3.8 -1.55,5.4"
SEAT = dict(neck=(0.2, 10.3), waist=(0, 6.5),
            near_leg=[(0.4, 3.3), (3.5, 6.0), (3.8, 0.85)], near_foot=0.0,
            far_leg=[(-0.3, 3.0), (2.9, 0.95), (-1.1, 1.75)], far_foot=(78, 0.62),
            kilt_spec=SEAT_KILT, kilt_detail=["-1.25,6.05 1.4,6.05"], height=14.3)
KNEEL_KILT = "-1.15,6.6c 1.15,6.6c 1.5,4.7 2.2,3.75 2.9,3.45c 2.6,2.3 1.6,1.85 0.2,1.75 -1.1,1.7 -1.9,2.3 -2.0,3.8 -1.55,5.4"
KNEEL = dict(neck=(0.2, 10.3), waist=(0, 6.5),
             near_leg=[(0.6, 2.9), (4.1, 0.95), (-1.0, 1.1)], near_foot=(95, 0.75),
             far_leg=[(0.0, 2.9), (3.6, 0.95), (-1.4, 1.1)], far_foot=None,
             kilt_spec=KNEEL_KILT, kilt_detail=["-1.3,6.05 1.3,6.05"], height=14.3)
STAND = dict(neck=(0, 16.4), waist=(0, 12.5),
             near_leg=[(0.4, 10.4), (1.0, 6.0), (1.7, 0.95)], far_leg=[(-0.4, 10.4), (-0.9, 6.0), (-1.5, 0.95)])
STRIDE = dict(STAND, near_leg=[(0.4, 10.4), (1.6, 6.0), (3.0, 0.95)], far_leg=[(-0.4, 10.4), (-1.3, 6.0), (-2.6, 0.95)])
HANG_NEAR = dict(near_arm=[(2.35, 12.5), (2.5, 9.6)], near_hand=("hang", None))
HANG_FAR = dict(far_arm=[(-1.85, 12.5), (-1.95, 9.6)], far_hand=("hang", None))


def pose(base, **kw):
    out = dict(base)
    out.update(kw)
    return out


def fig(subject, p, quick=False, value=None, note="", height=None, ground=True):
    box, parts = fit_figure(figure(p, quick), height or p.get("height", 20.0), ground)
    return sign(subject, subject, 1, box, parts, value=value, note=note)


def variants(build):
    """{".a": full, ".b": quick cut, ".c": the attribute change} from build(v, quick)."""
    return {"a": lambda: build("a", False), "b": lambda: build("b", True), "c": lambda: build("c", False)}


# 01-003 seated man, hand to mouth (A002): speak, eat, think.
def s003(v, q):
    p = pose(SEAT, near_arm=[(3.4, 7.2), (2.45, 10.0)], near_hand=("raised", -118),
             far_arm=[(0.6, 6.9), (3.2, 6.9)], far_hand=("hang", 25))
    if v == "c":
        p = pose(p, no_far_arm=True)
    return fig("seated man, hand to mouth", p, q)


# 01-005 seated man, both palms out (A004): entreat, plead.
def s005(v, q):
    lo = 0.0 if v != "c" else -1.6
    p = pose(SEAT, near_arm=[(3.7, 8.4 + lo * 0.5), (4.4, 10.9 + lo)], near_hand=("raised", -78),
             far_arm=[(2.3, 8.2 + lo * 0.5), (3.1, 10.7 + lo)], far_hand=("raised", -78))
    return fig("seated man, both palms out", p, q)


# 01-006 seated man pouring from a jar (A006): pure, libate.
def s006(v, q):
    jar = jar_kit(6.0, 8.9, 62, 0.9, q)
    stream = stream_kit([(7.6, 7.9), (7.9, 6.0), (7.7, 4.0), (8.0, 2.0), (7.8, 0.3)], q)
    p = pose(SEAT, near_arm=[(3.6, 7.6), (5.0, 8.9)], near_hand=("fist", -10),
             far_arm=[(0.6, 6.9), (3.2, 6.9)], far_hand=("hang", 25), mid=[], front=[])
    if v == "c":
        p = pose(p, far_arm=[(1.6, 6.9), (4.6, 7.8)], far_hand=("fist", 20))
    p["mid"] = jar + [stream] if v != "c" else jar + [stream]
    # the jar sits in the near fist: lay it after the far arm, before the near arm
    p["front"] = ankles(p)
    return fig("seated man pouring from a jar", p, q)


# 01-007 seated man, arm raised in praise (A008): joy, praise.
def s007(v, q):
    hk = ("raised", -84) if v != "c" else ("fist", -84)
    p = pose(SEAT, near_arm=[(3.1, 11.0), (3.5, 13.6)], near_hand=hk,
             far_arm=[(0.6, 7.4), (2.2, 8.7)], far_hand=("fist", -40))
    return fig("seated man, arm raised in praise", p, q)


# 01-008 seated man, vessel on his head (A009): carry, bear a load.
def s008(v, q):
    jar = jar_kit(0.5, 16.4, 0, 1.0, q)
    p = pose(SEAT, near_arm=[(3.2, 11.4), (2.2, 14.2)], near_hand=("raised", -95),
             far_arm=[(-2.4, 11.6), (-1.4, 14.3)], far_hand=("raised", -85), front=jar, height=17.5)
    if v == "c":
        p = pose(p, far_arm=[(0.6, 6.9), (3.2, 6.9)], far_hand=("hang", 25))
    p["back"] = []
    return fig("seated man, vessel on his head", p, q, height=17.5)


# 01-009 seated man at an oar (A010): row, go by water.
def s009(v, q):
    if v != "c":
        oar = oar_kit((-1.6, 12.6), (7.4, 0.4), 3.0, quick=q)
        nh, fh = [(3.1, 7.4), (2.7, 8.4)], [(0.2, 8.0), (1.0, 10.0)]
    else:
        oar = oar_kit((-1.0, 11.6), (7.4, 0.4), 3.0, quick=q)
        nh, fh = [(3.6, 7.0), (3.7, 7.0)], [(1.2, 7.8), (2.2, 9.0)]
    p = pose(SEAT, near_arm=[(3.4, 8.2), nh[1]], near_hand=("fist", 50),
             far_arm=[(0.4, 8.0), fh[1]], far_hand=("fist", 50), mid=oar)
    return fig("seated man at an oar", p, q)


# 01-010 seated man, arms bound behind (A013): captive, debtor in default.
def bound(p, q, at="wrist"):
    p = pose(p, near_arm=[(0.2, 7.3), (-1.9, 6.9)], near_hand=("hang", 160),
             far_arm=[(-1.4, 7.4), (-2.2, 6.6)], far_hand=None, head_tilt=8)
    if at == "wrist":
        rope = [cord_line([(-1.9, 7.5), (-2.6, 6.6), (-1.9, 6.2)]), cord_line([(-2.3, 6.4), (-3.1, 4.6), (-2.9, 3.4)])]
    else:
        rope = [cord_line([(-0.4, 7.8), (-1.6, 7.9), (-1.6, 7.0), (-0.3, 6.8)]), cord_line([(-1.6, 7.3), (-2.6, 5.6), (-2.5, 4.2)])]
    p["front"] = rope
    return p


def s010(v, q):
    return fig("seated man, arms bound behind", bound(KNEEL, q, "wrist" if v != "c" else "elbow"), q)


# 01-011 child seated, finger raised (A017A): child, youth. Shaved head with the side-lock,
# the head large for the body.
def s011(v, q):
    p = pose(SEAT, hair="lock", garment=None, kilt_spec=None, head_scale=1.25,
             neck=(0.2, 9.7), waist=(0.0, 6.2),
             near_arm=[(3.3, 7.0), (2.6, 9.5)], near_hand=("point", -112),
             far_arm=[(0.6, 6.6), (3.2, 6.6)], far_hand=("hang", 25),
             legs_extra=[part(CP("-1.0,6.3 -1.7,5.0 -1.85,3.5 -1.2,2.4 0.3,2.15 1.6,2.7 1.5,4.6 1.0,6.3"))])
    p.pop("kilt_spec")
    if v == "c":
        p = pose(p, no_far_arm=True)
    return fig("child seated, finger raised", p, q, height=14.3)


# 01-039 foreigner seated, arms bound (A075A): prisoner. Long hair under a fillet, a pointed
# beard.
def s039(v, q):
    p = bound(KNEEL, q, "wrist" if v != "c" else "elbow")
    p = pose(p, hair="long", beard=True)
    return fig("foreigner seated, arms bound", p, q)



def grip(elbow, g, k=0.68):
    """The wrist that puts a fist's grip on the point g, the forearm coming from the elbow."""
    d = _unit(g[0] - elbow[0], g[1] - elbow[1])
    return (g[0] - d[0] * k, g[1] - d[1] * k)


def arm_to(elbow, g):
    return [elbow, grip(elbow, g)]


# 01-012 old man, bent back, staff (A019): old age, elder. Bald, the back bowed, leaning on the
# staff in his near hand.
def s012(v, q):
    staff = rod((5.2, 14.2), (5.5, 0.0), 0.42, "round", "butt")
    p = dict(neck=(2.2, 15.0), waist=(0.0, 11.6), hair="bald", head=(2.9, 18.1), head_tilt=12,
             kilt_down=(0.12, 1.0), kilt_len=4.0,
             near_leg=[(0.3, 9.7), (1.5, 5.5), (1.3, 0.95)], far_leg=[(-0.3, 9.7), (-0.4, 5.5), (-1.3, 0.95)],
             near_arm=arm_to((3.9, 11.4), (5.25, 11.8)), near_hand=("fist", None),
             far_arm=[(0.6, 11.6), (0.9, 9.2)], far_hand=("hang", None), back=[staff])
    if v == "c":
        p = pose(p, far_arm=arm_to((3.0, 11.9), (5.2, 13.4)), far_hand=("fist", None))
    return fig("old man, bent back, staff", p, q)


ROBE = "-1.15,12.6c 1.15,12.6c 1.55,9.0 1.95,4.5 2.3,1.5c 0.4,1.35 -1.55,1.55c -1.5,5.0 -1.4,9.0"


# 01-013 standing man in a long garment (A366): noble, one of rank. The long wrap to the ankle,
# the near hand at the breast, the far arm hanging.
def s013(v, q):
    p = pose(STAND, garment="robe", kilt_spec=ROBE,
             kilt_detail=["-1.2,12.0c 1.25,12.0c", "0.7,11.3 1.0,7.0 1.3,2.0"],
             near_leg=[(0.4, 10.4), (0.7, 6.0), (1.3, 0.95)], far_leg=[(-0.4, 10.4), (-0.6, 6.0), (-1.0, 0.95)],
             near_arm=[(1.9, 12.7), (0.3, 14.1)], near_hand=("fist", -150), **HANG_FAR)
    if v == "c":
        p = pose(p, **HANG_NEAR)
    return fig("standing man in a long garment", p, q, value="z-b")


# 01-014 standing man, both arms braced on a stave (A024): strong, effort.
def s014(v, q):
    if v != "c":
        top, foot = (4.4, 15.4), (7.8, 0.0)
        lean = dict(neck=(1.8, 15.9), waist=(0.0, 12.2), head=(2.4, 19.3), head_tilt=4,
                    near_leg=[(0.4, 10.2), (1.6, 6.0), (2.6, 0.95)], far_leg=[(-0.4, 10.2), (-2.2, 5.8), (-4.4, 0.95)], far_foot=10)
    else:
        top, foot = (4.0, 17.6), (5.2, 0.0)
        lean = dict(neck=(1.0, 16.2), waist=(0.0, 12.4))
    def on(t):
        return (top[0] + (foot[0] - top[0]) * t, top[1] + (foot[1] - top[1]) * t)
    stave = rod(top, foot, 0.5, "round", "butt")
    p = pose(STRIDE, **lean)
    p = pose(p, near_arm=arm_to((3.5, 13.2), on(0.2)), near_hand=("fist", None),
             far_arm=arm_to((3.0, 14.4), on(0.05)), far_hand=("fist", None), mid=[stave])
    return fig("standing man, both arms braced on a stave", p, q, value="k-z")


# 01-015 running man (A027): messenger, errand.
def s015(v, q):
    p = dict(neck=(1.0, 16.0), waist=(0.0, 12.2),
             near_leg=[(0.5, 10.2), (2.9, 6.5), (4.6, 1.2)], near_foot=8,
             far_leg=[(-0.4, 10.2), (-1.8, 5.8), (-4.2, 2.6)], far_foot=28,
             near_arm=[(3.4, 13.6), (5.4, 14.6)], near_hand=("raised", -10),
             far_arm=[(-1.6, 13.0), (-3.0, 11.0)], far_hand=("hang", None))
    if v == "c":
        p = pose(p, far_arm=[(2.4, 13.2), (4.4, 13.9)], far_hand=("raised", -10))
    return fig("running man", p, q)


# 01-016 standing man, arms raised (A030): hail, adore.
def s016(v, q):
    if v != "c":
        arms = dict(near_arm=[(3.5, 15.2), (4.6, 17.6)], near_hand=("raised", -78),
                    far_arm=[(2.2, 15.4), (3.3, 17.8)], far_hand=("raised", -78))
    else:
        arms = dict(near_arm=[(3.0, 17.8), (3.6, 20.4)], near_hand=("raised", -84),
                    far_arm=[(1.4, 18.0), (1.9, 20.6)], far_hand=("raised", -84))
    return fig("standing man, arms raised", pose(STAND, **arms), q, height=20.0)


# 01-017 dancing man, one knee raised (A032): dance, festival, rejoice.
def s017(v, q):
    p = dict(neck=(-0.3, 16.4), waist=(0.0, 12.5),
             near_leg=[(0.4, 10.6), (3.5, 10.4), (3.0, 5.9)], near_foot=32,
             far_leg=[(-0.3, 10.4), (-0.3, 6.0), (-0.6, 0.95)],
             near_arm=[(2.8, 17.6), (3.6, 20.0)], near_hand=("raised", -72),
             far_arm=[(-3.4, 16.6), (-4.9, 18.6)], far_hand=("raised", -120))
    if v == "c":
        p = pose(p, near_arm=[(3.6, 14.6), (5.6, 15.4)], near_hand=("raised", -20))
    return fig("dancing man, one knee raised", p, q)


# 01-018 man with a rammer (A034): pound, build, ram earth.
def s018(v, q):
    lift = 0.0 if v != "c" else 3.0
    x = 3.7
    rammer = [rod((x, 1.4 + lift), (x, 17.2 + lift), 0.45, "butt", "round"),
              part(CP(f"{x - 0.75},{0.35 + lift}c {x + 0.75},{0.35 + lift}c {x + 0.42},{2.4 + lift}c {x - 0.42},{2.4 + lift}c"))]
    earth = mound_kit(1.4, 6.0, 0.35, q)
    p = pose(STAND, neck=(0.5, 16.3), waist=(0.0, 12.5),
             near_arm=arm_to((2.5, 13.2), (x, 12.6 + lift)), near_hand=("fist", None),
             far_arm=arm_to((1.2, 13.9), (x, 14.6 + lift)), far_hand=("fist", None),
             back=[earth], mid=rammer)
    return fig("man with a rammer", p, q)


# 01-020 man hoeing, back bent (A058): tiller, hoe the field.
def s020(v, q):
    if v != "c":
        hoe = hoe_kit((4.0, 12.6), (7.4, 1.2), q)
        g1, g2 = (5.0, 9.1), (4.4, 11.2)
    else:
        hoe = hoe_kit((4.4, 9.0), (8.6, 14.8), q)
        g1, g2 = (5.0, 9.9), (6.1, 11.4)
    p = dict(neck=(3.3, 13.6), waist=(0.0, 11.2), head=(4.3, 16.6), head_tilt=22, hair="cap",
             kilt_down=(0.25, 1.0), kilt_len=4.0,
             near_leg=[(0.5, 9.6), (2.0, 5.4), (2.0, 0.95)], far_leg=[(-0.3, 9.6), (-1.0, 5.4), (-2.3, 0.95)],
             near_arm=arm_to((3.4, 10.2), g1), near_hand=("fist", None),
             far_arm=arm_to((2.6, 11.2), g2), far_hand=("fist", None), mid=hoe)
    return fig("man hoeing, back bent", p, q, value="z-q-t")


# 01-021 man bent, cutting a bundle of grain (A148): reap, harvest.
def s021(v, q):
    grain = sheaf_kit(6.6, 6.0, 0, 1.5, q)[:-1]
    if v != "c":
        sick = sickle_kit(5.0, 5.0, -10, 1.0, q)
        nh = [(3.6, 7.6), (4.6, 5.2)]
    else:
        sick = sickle_kit(4.6, 9.8, -40, 1.0, q)
        nh = [(3.8, 9.4), (4.3, 9.9)]
    p = dict(neck=(2.8, 14.4), waist=(0.0, 11.6), head=(3.7, 17.5), head_tilt=14, hair="cap",
             kilt_down=(0.18, 1.0), kilt_len=4.2,
             near_leg=[(0.5, 9.9), (1.7, 5.6), (1.8, 0.95)], far_leg=[(-0.3, 9.9), (-0.8, 5.6), (-1.9, 0.95)],
             near_arm=nh, near_hand=("fist", None),
             far_arm=arm_to((4.0, 11.2), (6.4, 9.0)), far_hand=("fist", None),
             back=grain, mid=sick)
    return fig("man bent, cutting a bundle of grain", p, q)


# 01-023 man bracing a harpoon, point down (A200): harpooner; Chelsur's hunters.
def s023(v, q):
    if v != "c":
        top, pt = (-1.6, 18.6), (8.2, 0.4)
        def on(t):
            return (top[0] + (pt[0] - top[0]) * t, top[1] + (pt[1] - top[1]) * t)
        hp = harpoon_kit(top, pt, q)
        arms = dict(near_arm=arm_to((2.8, 12.8), on(0.43)), near_hand=("fist", None),
                    far_arm=arm_to((1.0, 14.0), on(0.28)), far_hand=("fist", None))
    else:
        top, pt = (-4.0, 19.6), (8.6, 15.6)
        def on(t):
            return (top[0] + (pt[0] - top[0]) * t, top[1] + (pt[1] - top[1]) * t)
        hp = harpoon_kit(top, pt, q)
        arms = dict(near_arm=arm_to((2.4, 17.2), on(0.36)), near_hand=("fist", None),
                    far_arm=arm_to((-1.2, 16.6), on(0.2)), far_hand=("fist", None))
    p = pose(STRIDE, neck=(0.9, 16.2), waist=(0.0, 12.4),
             near_leg=[(0.4, 10.4), (2.2, 6.2), (3.6, 0.95)], far_leg=[(-0.4, 10.4), (-1.6, 5.8), (-3.2, 0.95)],
             mid=hp, **arms)
    return fig("man bracing a harpoon, point down", p, q)


# 01-024 standing man, staff and hound on a leash (A248): hunter, the hunt.
def s024(v, q):
    staff = rod((4.0, 19.4), (4.0, 0.0), 0.42, "round", "butt")
    hound = hound_kit(9.6, 0.0, 0.85, q)
    collar = (9.6 + 1.1 * 0.85, 6.3 * 0.85)
    p = pose(STAND, near_arm=[(2.6, 12.7), (3.6, 10.4)], near_hand=("fist", None),
             far_arm=arm_to((1.0, 13.0), (4.0, 13.6)), far_hand=("fist", None),
             back=hound + [cord_line([(4.2, 10.0), (6.6, 6.6), collar])], mid=[staff])
    if v == "c":
        p = pose(p, mid=[], no_far_arm=False, far_arm=[(-1.85, 12.5), (-1.95, 9.6)], far_hand=("hang", None))
    return fig("standing man, staff and hound on a leash", p, q, value="z-gh-t")


# 01-025 man with crook and bundle over the shoulders (A383): herder, tend the herd. The herd-stick
# is straight: a hooked crook is the banned royal one.
def s025(v, q):
    front, back = (3.6, 13.0), (-4.2, 18.0)
    stick = rod(front, back, 0.42, "round", "round")
    bundle = bundle_kit(-3.6, 17.4, 1.0, q)
    p = pose(STRIDE, near_arm=arm_to((2.4, 13.0), (3.0, 13.4)), near_hand=("fist", -30),
             **HANG_FAR, mid=[], front=[stick] + ([bundle] if v != "c" else []))
    p["front"] = [stick] + ([bundle] if v != "c" else [])
    # the stick lies over the shoulder: the near hand closes on it in front
    p["front"].append(hand_kit(*C(2.7, 13.5), -35, ARM_W[2] * U, "fist", False, q))
    return fig("man with crook and bundle over the shoulders", p, q, value="m-g-l")


# 01-026 man at the wheel (A158): potter, shape.
STOOL_KILT = "-1.15,7.7c 1.15,7.7c 2.4,6.2 3.4,5.4c 3.3,4.3 1.6,3.9 -0.6,3.9 -1.6,4.3 -1.75,5.3 -1.5,6.6"


def s026(v, q):
    stool = stool_kit(-2.0, 1.6, 3.9, q)
    wheel = wheel_kit(6.4, 4.0, q)
    if v != "c":
        arms = dict(near_arm=[(3.6, 6.9), (5.0, 6.7)], near_hand=("raised", -40),
                    far_arm=[(2.4, 7.6), (4.6, 7.8)], far_hand=("raised", -20))
    else:
        arms = dict(near_arm=[(3.6, 6.4), (4.0, 4.6)], near_hand=("hang", 20),
                    far_arm=[(2.4, 7.6), (4.6, 7.8)], far_hand=("raised", -20))
    p = dict(neck=(0.5, 11.6), waist=(0.0, 7.6), back=stool, mid=wheel, kilt_spec=STOOL_KILT,
             kilt_detail=["-1.25,7.1 1.35,7.1"],
             near_leg=[(0.5, 4.6), (3.6, 4.8), (3.7, 0.95)], far_leg=[(0.0, 4.5), (3.0, 4.9), (2.9, 0.95)], **arms)
    return fig("man at the wheel", p, q, value="g-th-r", height=15.6)


# 01-028 man standing, poling (A152A): boatman, pole a boat.
def s028(v, q):
    if v != "c":
        top, foot = (3.4, 19.6), (-5.4, 0.0)
        t1, t2 = 0.3, 0.12
    else:
        top, foot = (4.6, 21.0), (-4.8, 0.0)
        t1, t2 = 0.4, 0.1
    def on(t):
        return (top[0] + (foot[0] - top[0]) * t, top[1] + (foot[1] - top[1]) * t)
    pole = rod(top, foot, 0.45, "round", "butt")
    p = pose(STRIDE, neck=(1.0, 16.1), waist=(0.0, 12.3),
             near_arm=arm_to((2.8, 13.6), on(t1)), near_hand=("fist", None),
             far_arm=arm_to((2.0, 15.0), on(t2)), far_hand=("fist", None), mid=[pole])
    return fig("man standing, poling", p, q, value="g-l-r")


# 01-029 man leaning into a haul-rope: haul, tow.
def s029(v, q):
    if v != "c":
        rope = bent_rod([(5.0, 12.1), (4.6, 13.9), (3.4, 15.4), (1.6, 15.9), (-2.4, 13.4), (-7.0, 9.4)], 0.3, "round", "butt")
        arms = dict(near_arm=arm_to((3.0, 12.0), (4.9, 12.4)), near_hand=("fist", None),
                    far_arm=arm_to((2.6, 12.6), (4.6, 13.4)), far_hand=("fist", None))
        mid, front = [], [rope]
    else:
        rope = bent_rod([(3.8, 11.0), (0.0, 10.4), (-7.0, 8.8)], 0.38, "round", "butt")
        arms = dict(near_arm=arm_to((3.2, 12.4), (3.8, 11.0)), near_hand=("fist", None),
                    far_arm=arm_to((2.4, 12.6), (2.9, 11.0)), far_hand=("fist", None))
        mid, front = [rope], []
    p = dict(neck=(2.6, 15.2), waist=(0.0, 11.9), head=(3.4, 18.6), head_tilt=6,
             kilt_down=(0.3, 1.0), kilt_len=4.0,
             near_leg=[(0.5, 10.0), (2.6, 6.0), (3.1, 0.95)], far_leg=[(-0.3, 10.0), (-2.0, 5.8), (-4.0, 0.95)], far_foot=12,
             mid=mid, front=front, **arms)
    return fig("man leaning into a haul-rope", p, q)


# 01-030 man flailing grain on the floor: thresh. A threshing club, not the banned royal flail.
def s030(v, q):
    heap = heap_kit(4.6, 10.6, 2.2, q)
    if v != "c":
        club = [part(limb([C(2.6, 12.8), C(8.3, 3.0)], [0.42 * U, 0.95 * U], "round", "round"))]
        g1, g2 = (3.6, 11.1), (2.9, 12.3)
        el1, el2 = (2.9, 13.2), (1.6, 13.6)
    else:
        club = [part(limb([C(2.0, 18.6), C(-3.6, 21.6)], [0.42 * U, 0.95 * U], "round", "round"))]
        g1, g2 = (1.4, 18.9), (0.6, 19.4)
        el1, el2 = (2.8, 17.2), (1.0, 17.4)
    p = pose(STRIDE, neck=(0.8, 16.2), waist=(0.0, 12.4),
             near_arm=arm_to(el1, g1), near_hand=("fist", None),
             far_arm=arm_to(el2, g2), far_hand=("fist", None), back=[heap], mid=club)
    p["front"] = ankles(p)
    return fig("man flailing grain on the floor", p, q)


# 01-032 man tossing grain with a fan: winnow.
def s032(v, q):
    if v != "c":
        fan = fan_kit((4.6, 18.8), -40, 1.0, q)
        seeds = grains_kit([(8.4, 22.0), (9.4, 21.0), (8.0, 23.3), (10.2, 22.4), (9.6, 19.6), (7.2, 22.9)])
        arms = dict(near_arm=arm_to((3.4, 16.4), (4.7, 18.8)), near_hand=("fist", None),
                    far_arm=arm_to((2.2, 16.6), (3.6, 18.4)), far_hand=("fist", None))
        p = pose(STAND, neck=(0.0, 16.4), mid=fan + seeds, **arms)
    else:
        fan = fan_kit((4.9, 9.8), 20, 1.0, q)
        seeds = grains_kit([(9.4, 6.2), (8.6, 5.0), (9.9, 4.8), (9.1, 3.6)])
        arms = dict(near_arm=arm_to((3.2, 11.6), (5.0, 9.9)), near_hand=("fist", None),
                    far_arm=arm_to((2.6, 12.4), (4.0, 10.5)), far_hand=("fist", None))
        p = pose(STRIDE, neck=(1.6, 15.9), waist=(0.0, 12.3), mid=fan + seeds, **arms)
    return fig("man tossing grain with a fan", p, q)


# 01-033 man cutting reeds, sickle low: reed-cutter.
def s033(v, q):
    reeds = reeds_kit(7.0, 0.0, 4, 12.0, q, 0.4)
    sick = sickle_kit(4.9, 2.6, -8, 1.0, q)
    p = dict(neck=(3.4, 13.3), waist=(0.0, 11.0), head=(4.4, 16.3), head_tilt=24, hair="cap",
             kilt_down=(0.25, 1.0), kilt_len=4.0,
             near_leg=[(0.5, 9.4), (2.1, 5.3), (2.3, 0.95)], far_leg=[(-0.3, 9.4), (-1.0, 5.3), (-2.1, 0.95)],
             near_arm=[(4.0, 8.6), (4.6, 3.0)], near_hand=("fist", None),
             far_arm=arm_to((4.6, 10.4), (6.7, 8.6)), far_hand=("fist", None),
             back=reeds, mid=sick)
    if v == "c":
        p = pose(p, far_arm=[(1.2, 10.6), (1.0, 8.2)], far_hand=("hang", None))
    return fig("man cutting reeds, sickle low", p, q, value="sh-b-r")


# 01-034 man swinging a maul at stone (no Egyptian sign): quarryman, hew stone.
def s034(v, q):
    block = block_kit(5.0, 0.0, 10.0, 4.4, q)
    if v != "c":
        maul = maul_kit((1.4, 18.6), (-2.6, 21.0), q)
        arms = dict(near_arm=arm_to((2.6, 17.6), (1.6, 18.8)), near_hand=("fist", None),
                    far_arm=arm_to((1.0, 17.8), (0.6, 19.1)), far_hand=("fist", None))
    else:
        maul = maul_kit((3.8, 11.4), (6.6, 5.9), q)
        arms = dict(near_arm=arm_to((3.0, 12.6), (4.1, 11.0)), near_hand=("fist", None),
                    far_arm=arm_to((2.0, 13.0), (3.4, 11.9)), far_hand=("fist", None))
    p = pose(STRIDE, neck=(0.6 if v != "c" else 1.4, 16.3), waist=(0.0, 12.4), hair="cap",
             back=[block], mid=maul, **arms)
    return fig("man swinging a maul at stone", p, q, value="q-d-l")


# 01-035 man at the scale, weight in hand (no Egyptian sign): weigher, attest a weight.
def s035(v, q):
    bal = balance_kit(8.0, 0.0, 9.0, 6.0, q, tilt=6)
    if v != "c":
        arms = dict(near_arm=[(3.0, 12.8), (4.6, 12.6)], near_hand=("up", -8),
                    front=[weight_kit(5.7, 12.75, 0.9)])
    else:
        arms = dict(near_arm=[(3.0, 13.2), (4.4, 14.2)], near_hand=("raised", -40), front=[])
    p = pose(STAND, back=bal, **HANG_FAR, **arms)
    return fig("man at the scale, weight in hand", p, q)


# 01-038 man lying dead (A095): corpse, the dead. On his back, the head toward the start of the
# line, on a reed mat.
def s038(v, q):
    if v != "c":
        arms = dict(near_arm=[(2.2, 12.5), (2.2, 9.6)], near_hand=("hang", 90), **HANG_FAR)
    else:
        arms = dict(near_arm=[(2.2, 12.6), (-0.4, 14.0)], near_hand=("hang", -150),
                    far_arm=[(-1.6, 12.6), (-0.9, 14.4)], far_hand=None)
    p = pose(STAND, near_leg=[(0.4, 10.4), (0.6, 6.0), (0.6, 0.95)], far_leg=[(-0.4, 10.4), (-0.5, 6.0), (-0.6, 0.95)],
             near_foot=0.0, far_foot=None, **arms)
    parts = figure(p, q)
    # lay him down: the standing figure turned a quarter, head toward the right, face up
    f = lambda x, y: (-y, -x)
    parts = [xpart(pt, f) for pt in parts]
    x0, y0, x1, y1 = _bounds(parts)
    mat = part(CP(f"{x0 / U - 0.6},{-(y1 / U) - 0.05}c {x1 / U + 0.6},{-(y1 / U) - 0.05}c "
                  f"{x1 / U + 0.6},{-(y1 / U) - 0.6}c {x0 / U - 0.6},{-(y1 / U) - 0.6}c"),
               detail=[] if q else [(CP(f"{x0 / U + k * (x1 - x0) / U / 8},{-(y1 / U) - 0.05}c {x0 / U + k * (x1 - x0) / U / 8},{-(y1 / U) - 0.6}c"), False) for k in range(1, 8)])
    box, parts = fit_figure([mat] + parts, 20.0, ground=False)
    return sign("man lying dead", "man lying dead", 1, box, parts)


SIGNS = {
    "01-002.a": sign_lem,
    "01-002.b": lem_quick,
    "01-002.c": lem_one_hand,
}
for _id, _fn in (("003", s003), ("005", s005), ("006", s006), ("007", s007), ("008", s008), ("009", s009),
                 ("010", s010), ("011", s011), ("012", s012), ("013", s013), ("014", s014),
                 ("015", s015), ("016", s016), ("017", s017), ("018", s018), ("020", s020), ("021", s021), ("023", s023),
                 ("024", s024), ("025", s025), ("026", s026), ("028", s028), ("029", s029), ("030", s030), ("032", s032),
                 ("033", s033), ("034", s034), ("035", s035), ("038", s038), ("039", s039)):
    for _v, _f in variants(_fn).items():
        SIGNS[f"01-{_id}.{_v}"] = _f


# == batch 2: the second half of group 1 ========================================================


# 01-040 bushy-bearded man (A049): foreigner, stranger. Seated, long hair under a fillet and a
# full beard, a short throw-stick in his near hand.
def s040(v, q):
    p = pose(SEAT, hair="long", beard="bushy",
             far_arm=[(0.6, 6.9), (3.2, 6.9)], far_hand=("hang", 25))
    if v != "c":
        stick = bent_rod([(3.4, 7.2), (4.6, 9.6), (5.0, 12.6)], 0.42, "round", "round")
        p = pose(p, near_arm=arm_to((3.6, 7.8), (4.2, 8.6)), near_hand=("fist", None), front=[stick])
        p["front"] = [stick, hand_kit(*C(*grip((3.6, 7.8), (4.2, 8.6))), -60, ARM_W[2] * U, "fist", False, q)]
    else:
        p = pose(p, near_arm=[(3.6, 7.6), (4.9, 7.4)], near_hand=("hang", 40))
    return fig("bushy-bearded man", p, q)


# 01-041 seated scribe with kit (A139E): scribe, writing (zethu). Seated as A001, the writing
# board propped on the raised knee in the far hand, the reed in the near hand, the ink cake in
# its dish before him.
def s041(v, q):
    board = tablet_kit(5.0, 8.6, -28, 2.4, 3.4, q)
    reed = reed_kit((2.6, 10.6), (4.6, 8.6))
    p = pose(SEAT, far_arm=arm_to((2.6, 7.6), (4.2, 7.6)), far_hand=("fist", -60),
             near_arm=[(3.0, 7.6), grip((3.0, 7.6), (3.4, 9.6))], near_hand=("fist", None))
    if v == "c":
        # the reed tucked behind the ear, the near hand open over the board: reading what he wrote
        p = pose(p, near_arm=[(3.4, 7.8), (4.4, 9.2)], near_hand=("raised", -60))
        p["back"] = [reed_kit((-2.7, 13.3), (0.4, 12.4)), board]
        p["front"] = []
        return fig("seated scribe with kit", p, q, value="z-th")
    p["back"] = [board]
    p["front"] = [reed] + inkpot_kit(7.6, 0.0, 0.9, q)
    return fig("seated scribe with kit", p, q, value="z-th")


# 01-042 seated man with a lyre (A243A): musician, music.
def s042(v, q):
    ly = lyre_kit(5.2, 6.2, 18, 0.85, q)
    p = pose(SEAT, far_arm=arm_to((2.0, 8.6), (4.4, 10.2)), far_hand=("raised", -40),
             near_arm=[(3.0, 7.4), (4.6, 8.2)], near_hand=("raised", 10), back=ly)
    if v == "c":
        p = pose(p, near_arm=[(3.6, 7.6), (4.9, 7.4)], near_hand=("hang", 40))  # the near hand at rest on the knee
    return fig("seated man with a lyre", p, q)


# 01-043 man bowing low (A016): bow, greet, obey. Bent forward from the hips, the arms hanging
# straight before the knees.
def s043(v, q):
    p = dict(neck=(3.4, 14.0), waist=(0.0, 11.8), head=(4.7, 16.8), head_tilt=34,
             kilt_pts=[(-1.25, 12.25), (1.05, 11.35), (1.75, 7.5), (-1.35, 7.75)],
             near_leg=[(0.3, 9.9), (0.8, 5.6), (1.2, 0.95)], far_leg=[(-0.3, 9.9), (-0.6, 5.6), (-0.9, 0.95)],
             near_arm=[(4.1, 10.7), (4.3, 7.9)], near_hand=("hang", None),
             far_arm=[(3.0, 10.9), (3.2, 8.1)], far_hand=("hang", None))
    if v == "c":
        p = pose(p, near_arm=[(3.2, 11.0), (2.0, 12.8)], near_hand=("fist", -150))  # hand to the breast
    return fig("man bowing low", p, q)


# 01-044 man prostrate, face to the ground (A092): prostrate, kiss the ground. Laid face down,
# the arms stretched out before the head.
def s044(v, q):
    if v != "c":
        arms = dict(near_arm=[(3.0, 17.8), (3.6, 20.4)], near_hand=("raised", -84),
                    far_arm=[(1.4, 18.0), (1.9, 20.6)], far_hand=("raised", -84))
    else:
        arms = dict(**HANG_NEAR, **HANG_FAR)
    p = pose(STAND, near_leg=[(0.4, 10.4), (0.5, 6.0), (0.4, 0.95)], far_leg=[(-0.4, 10.4), (-0.5, 6.0), (-0.6, 0.95)],
             near_foot=90, far_foot=None, **arms)
    parts = figure(p, q)
    f = lambda x, y: (-y, x)  # a quarter turn: the head to the right, the face to the ground
    parts = [xpart(pt, f) for pt in parts]
    x0, y0, x1, y1 = _bounds(parts)
    ground = part(CP(f"{x0 / U - 0.4},{-(y1 / U)}c {x1 / U + 0.4},{-(y1 / U)}c {x1 / U + 0.4},{-(y1 / U) - 0.45}c {x0 / U - 0.4},{-(y1 / U) - 0.45}c"))
    box, parts = fit_figure([ground] + parts, 20.0, ground=False)
    return sign("man prostrate, face to the ground", "man prostrate", 1, box, parts)


# 01-045 man advancing, spear levelled (A085): soldier, attack; Qeztu's.
def s045(v, q):
    if v != "c":
        butt, pt = (-4.4, 11.4), (11.2, 12.4)
        def on(t):
            return (butt[0] + (pt[0] - butt[0]) * t, butt[1] + (pt[1] - butt[1]) * t)
        arms = dict(near_arm=arm_to((3.0, 12.2), on(0.48)), near_hand=("fist", None),
                    far_arm=arm_to((1.0, 13.0), on(0.33)), far_hand=("fist", None))
    else:
        butt, pt = (-4.6, 18.2), (10.8, 14.6)
        def on(t):
            return (butt[0] + (pt[0] - butt[0]) * t, butt[1] + (pt[1] - butt[1]) * t)
        arms = dict(near_arm=arm_to((2.8, 17.4), on(0.4)), near_hand=("fist", None),
                    far_arm=[(-1.6, 13.0), (-2.4, 10.8)], far_hand=("hang", None))
    p = pose(STRIDE, neck=(0.8, 16.2), waist=(0.0, 12.4),
             near_leg=[(0.4, 10.4), (2.2, 6.2), (3.8, 0.95)], far_leg=[(-0.4, 10.4), (-1.7, 5.8), (-3.4, 0.95)],
             mid=spear_kit(butt, pt, q), **arms)
    return fig("man advancing, spear levelled", p, q)


# 01-047 standing man, arm raised, palm out (A084): witness, swear.
def s047(v, q):
    if v != "c":
        arms = dict(near_arm=[(2.9, 13.6), (3.9, 16.2)], near_hand=("raised", -82), **HANG_FAR)
    else:
        arms = dict(near_arm=[(3.4, 12.4), (5.0, 14.2)], near_hand=("raised", -70), **HANG_FAR)  # the palm held lower, before the breast
    return fig("standing man, arm raised, palm out", pose(STAND, **arms), q)


# 01-049 boy seated with reed and tablet (Khelathi): pupil, learn. The child of 01-011, shaved
# with the side-lock, the board on his knee.
def s049(v, q):
    child = dict(hair="lock", garment=None, head_scale=1.25, neck=(0.2, 9.7), waist=(0.0, 6.2),
                 legs_extra=[part(CP("-1.0,6.3 -1.7,5.0 -1.85,3.5 -1.2,2.4 0.3,2.15 1.6,2.7 1.5,4.6 1.0,6.3"))])
    p = pose(SEAT, **child)
    p.pop("kilt_spec")
    board = tablet_kit(4.9, 8.2, -24, 2.2, 3.0, q)
    reed = reed_kit((2.4, 9.8), (4.3, 8.2))
    p = pose(p, far_arm=arm_to((2.4, 7.0), (4.0, 7.2)), far_hand=("fist", -60),
             near_arm=[(2.8, 7.0), grip((2.8, 7.0), (3.2, 9.0))], near_hand=("fist", None), back=[board], front=[reed])
    if v == "c":
        p = pose(p, near_arm=[(3.3, 7.0), (2.6, 9.5)], near_hand=("point", -112), front=[])  # reed set down, reciting
    return fig("boy seated with reed and tablet", p, q, height=14.3)


for _id, _fn in (("040", s040), ("041", s041), ("042", s042), ("043", s043), ("044", s044), ("045", s045),
                 ("047", s047), ("049", s049)):
    for _v, _f in variants(_fn).items():
        SIGNS[f"01-{_id}.{_v}"] = _f


def mirrored(parts, axis_x):
    """Parts reflected about the vertical line x = axis_x (canon units): a figure facing left."""
    ax = axis_x * U
    return [xpart(p, lambda x, y: (2 * ax - x, y)) for p in parts]


def shifted(parts, dx, dy=0.0):
    return [xpart(p, lambda x, y: (x + dx * U, y - dy * U)) for p in parts]


# 01-046 two men clasping hands (A080): brother, comrade (lin). The one sign in the group whose
# figures face each other: the left man faces right, as every sign does, the right man meets him.
def s046(v, q):
    a = pose(STAND, near_arm=[(2.9, 12.0), (4.6, 12.4)], near_hand=("fist", 0), **HANG_FAR)
    if v == "c":
        a = pose(a, far_arm=[(1.4, 14.6), (2.4, 16.8)], far_hand=("raised", -80))  # the free hand raised in greeting
    b = pose(STAND, near_arm=[(2.9, 12.0), (4.6, 12.4)], near_hand=("fist", 0), **HANG_FAR)
    left = figure(a, q)
    right = mirrored(figure(b, q), 5.6)
    box, parts = fit_figure(right + left, 20.0)
    return sign("two men clasping hands", "two men clasping hands", 1, box, parts, value="l-n")


# 01-050 man stretching a cord between two pegs (Khelathi): surveyor, measure the field.
def s050(v, q):
    if v != "c":
        front_peg = peg_kit(9.0, 0.0, 5.0, q)
        back_peg = peg_kit(-6.6, 0.0, 5.0, q)
        hands = (3.0, 9.0)
        cords = [cord_line([(8.6, 3.6), hands]), cord_line([(-6.2, 3.6), (2.6, 9.1)])]
        p = pose(STAND, neck=(0.9, 16.2), waist=(0.0, 12.4),
                 near_arm=arm_to((2.2, 11.0), hands), near_hand=("fist", None),
                 far_arm=arm_to((1.4, 11.2), (2.6, 9.2)), far_hand=("fist", None),
                 back=back_peg + front_peg, mid=cords)
    else:
        # one peg driven, the other held up in his fist, the cord taut between
        front_peg = peg_kit(9.0, 0.0, 5.0, q)
        held = peg_kit(4.6, 13.0, 4.6, q)
        cords = [cord_line([(8.6, 3.6), (4.2, 16.6)])]
        p = pose(STAND, near_arm=arm_to((2.8, 12.4), (4.6, 16.4)), near_hand=("fist", None), **HANG_FAR,
                 back=front_peg + cords + held)
    return fig("man stretching a cord between two pegs", p, q)


# 01-051 man reading a stair, finger on a cut (Khelathi): keeper of the Measure, read the flood;
# Uqa'a's priests. The stone stair runs down to the water, each riser cut with its cubit mark.
def stair_kit(x0, quick=False, steps=4, rise=1.9, tread=1.7, water=True):
    """The Measure: a stair of cut steps going down to the right into water, the risers marked
    with cubit cuts. x0 is the top step's back edge; the top is at steps * rise."""
    top = steps * rise
    pts = [(x0, 0.0, True), (x0, top, True)]
    for k in range(steps):
        x = x0 + tread * (k + 1)
        pts += [(x, top - rise * k, True), (x, top - rise * (k + 1), True)]
    sil = [(px * U, -py * U, c) for px, py, c in pts]
    det = []
    if not quick:
        for k in range(steps):
            x = x0 + tread * (k + 1)
            yy = top - rise * k - rise * 0.5
            det.append((CP(f"{x - 0.55},{yy}c {x},{yy}c"), False))
    out = [part(sil, detail=det)]
    if water:
        wx0, wx1 = x0 + tread * (steps - 1.6), x0 + tread * steps + 2.2
        n = 6
        pts = [(wx0 + (wx1 - wx0) * i / n, 0.9 + (0.35 if i % 2 else -0.35)) for i in range(n + 1)]
        out.append(part(band([(*C(px, py), False) for px, py in pts], 0.5 * U, 0.5 * U, "butt", "butt", step=1.5)))
    return out


def s051(v, q):
    stair = stair_kit(4.4, q, water=v != "c")
    p = dict(neck=(2.4, 15.1), waist=(0.0, 11.9), head=(3.4, 18.4), head_tilt=16,
             kilt_down=(0.2, 1.0), kilt_len=4.2,
             near_leg=[(0.4, 10.1), (1.4, 5.8), (1.7, 0.95)], far_leg=[(-0.3, 10.1), (-0.9, 5.8), (-1.6, 0.95)],
             near_arm=[(3.6, 11.0), (5.4, 8.6)], near_hand=("point", None),
             far_arm=[(1.4, 11.6), (1.6, 9.2)], far_hand=("hang", None), mid=stair)
    if v == "c":
        p = pose(p, far_arm=arm_to((2.6, 11.4), (4.0, 12.0)), far_hand=("fist", -60))
    p["front"] = ankles(p)
    return fig("man reading a stair, finger on a cut", p, q)


# 01-052 man in a long robe holding a censer (Khelathi): priest, servant of a god.
ROBE_DET = ["-1.2,12.0c 1.25,12.0c", "0.7,11.3 1.0,7.0 1.3,2.0"]


def s052(v, q):
    cen = censer_kit(2.6, 12.0, -6, 1.0, q)
    p = pose(STAND, garment="robe", kilt_spec=ROBE, kilt_detail=ROBE_DET,
             near_leg=[(0.4, 10.4), (0.7, 6.0), (1.3, 0.95)], far_leg=[(-0.4, 10.4), (-0.6, 6.0), (-1.0, 0.95)],
             near_arm=arm_to((2.6, 12.2), (3.3, 12.1)), near_hand=("fist", None),
             far_arm=[(3.0, 14.2), (5.4, 15.4)], far_hand=("raised", -70), mid=cen)
    if v == "c":
        p = pose(p, **HANG_FAR)
    return fig("man in a long robe holding a censer", p, q)


# 01-053 man bent over a body on a bed (Khelathi): embalmer; Hezmu'iri's.
def s053(v, q):
    bed = bed_kit(4.2, 16.4, 6.0, q)
    body = mummy_kit(4.6, 16.2, 6.0, q)
    p = dict(neck=(3.0, 14.0), waist=(0.0, 11.4), head=(4.1, 17.0), head_tilt=26, hair="cap",
             kilt_down=(0.25, 1.0), kilt_len=4.0,
             near_leg=[(0.5, 9.7), (1.8, 5.4), (1.8, 0.95)], far_leg=[(-0.3, 9.7), (-0.9, 5.4), (-2.1, 0.95)],
             near_arm=[(4.4, 10.6), (6.2, 8.4)], near_hand=("raised", 30),
             far_arm=[(4.0, 11.4), (6.8, 10.0)], far_hand=("raised", 40), back=bed + [body])
    if v == "c":
        p = pose(p, near_arm=[(4.4, 10.6), (6.4, 9.6)], near_hand=("up", -10), front=[jar for jar in jar_kit(7.5, 10.0, 0, 0.55, q)])
    p["front"] = p.get("front", []) + ankles(p)
    return fig("man bent over a body on a bed", p, q)


# 01-054 man at a pole-end, load slung from the pole (no Egyptian sign): carry on the pole,
# porter. The pole on his shoulder runs forward to where the other bearer would take it.
def s054(v, q):
    pole = rod((-2.6, 16.0), (13.6, 15.2), 0.5, "round", "butt")
    if v != "c":
        load = [cord_line([(7.2, 15.4), (6.6, 12.2)]), cord_line([(8.4, 15.3), (9.0, 12.2)]),
                part(CP("6.0,12.4c 9.6,12.4c 10.4,10.4 10.2,8.6 9.0,7.6 6.6,7.6 5.4,8.6 5.2,10.4"),
                     detail=[] if q else [(CP("5.7,11.2 7.8,11.0 9.9,11.2"), False)])]
    else:
        load = [cord_line([(7.8, 15.3), (7.8, 12.4)])] + jar_kit(7.8, 9.6, 0, 0.95, q)
    p = pose(STRIDE, neck=(0.4, 16.3),
             near_arm=arm_to((2.8, 13.2), (3.4, 15.7)), near_hand=("fist", None),
             far_arm=[(-1.6, 13.0), (-2.2, 10.6)], far_hand=("hang", None), back=load, front=[pole])
    p["front"].append(hand_kit(*C(*grip((2.8, 13.2), (3.4, 15.7))), -75, ARM_W[2] * U, "fist", False, q))
    return fig("man at a pole-end, load slung from the pole", p, q)


# 01-056 man drawing a bow (no Egyptian sign): archer, border guard.
def s056(v, q):
    if v != "c":
        bow = bow_kit((7.0, 14.6), 11.0, draw=(1.4, 14.8), quick=q)
        arrow = arrow_kit((1.2, 14.8), (10.6, 14.7), q)
        p = pose(STRIDE, near_arm=[(-0.6, 14.4), (1.0, 14.8)], near_hand=("fist", 0),
                 far_arm=[(4.0, 15.4), grip((4.0, 15.4), (7.6, 14.6))], far_hand=("fist", None),
                 back=bow + arrow)
    else:
        bow = bow_kit((-2.6, 10.6), 11.0, quick=q)
        arrow = arrow_kit((3.6, 13.4), (4.4, 2.6), q)
        p = pose(STAND, near_arm=[(2.6, 12.4), grip((2.6, 12.4), (3.7, 10.4))], near_hand=("fist", None),
                 far_arm=[(-1.6, 12.8), grip((-1.6, 12.8), (-1.6, 10.6))], far_hand=("fist", None),
                 back=bow, front=arrow)
    return fig("man drawing a bow", p, q)


# 01-057 man behind a shield (no Egyptian sign): shield-bearer, guard.
def s057(v, q):
    sh = shield_kit(1.6, 6.4, 6.6, 15.4, q)
    p = pose(STAND, **HANG_FAR, front=sh)
    if v != "c":
        # the shield on the near forearm, the spear upright in the near fist beyond it
        g = (7.6, 11.0)
        el = (3.6, 11.4)
        p = pose(p, near_arm=arm_to(el, g), near_hand=None,
                 front=sh + spear_kit((7.6, 0.0), (7.6, 21.0), q, 2.2)
                 + [hand_kit(*C(*grip(el, g)), -5, ARM_W[2] * U, "fist", False, q)])
    else:
        p = pose(p, near_arm=[(2.6, 12.6), (3.4, 12.0)], near_hand=None)
    return fig("man behind a shield", p, q)


for _id, _fn in (("046", s046), ("050", s050), ("051", s051), ("052", s052), ("053", s053), ("054", s054),
                 ("056", s056), ("057", s057)):
    for _v, _f in variants(_fn).items():
        SIGNS[f"01-{_id}.{_v}"] = _f


def lifted(p, dy):
    """A pose raised by dy canon units (to stand on a deck or a dais)."""
    out = dict(p)
    for k in ("neck", "waist", "head"):
        if k in out:
            out[k] = (out[k][0], out[k][1] + dy)
    for k in ("near_arm", "far_arm", "near_leg", "far_leg"):
        if k in out:
            out[k] = [(x, y + dy) for x, y in out[k]]
    if "kilt_pts" in out:
        out["kilt_pts"] = [(x, y + dy) for x, y in out["kilt_pts"]]
    if "kilt_spec" in out:
        out["kilt_spec"] = [(x, y + dy, c) for x, y, c in parse(out["kilt_spec"])]
    if "kilt_detail" in out:
        out["kilt_detail"] = [[(x, y + dy, c) for x, y, c in parse(d)] for d in out["kilt_detail"]]
    return out


# 01-058 man at the steering oar, standing (Khelathi): steersman, lead the boats; the Steersman
# of the Sacred Waters. The great oar runs back and down from his hands to the water astern.
def s058(v, q):
    top, blade = (5.0, 16.0), (-7.4, 0.4)
    def on(t):
        return (top[0] + (blade[0] - top[0]) * t, top[1] + (blade[1] - top[1]) * t)
    oar = oar_kit(top, blade, 4.0, 0.5, q)
    p = pose(STRIDE, neck=(0.4, 16.3),
             near_arm=arm_to((3.0, 12.8), on(0.1)), near_hand=("fist", None),
             far_arm=arm_to((1.4, 12.6), on(0.26)), far_hand=("fist", None), mid=oar)
    if v == "c":
        # one hand on the loom, the other raised, calling the stroke
        p = pose(p, far_arm=[(2.2, 15.0), (2.6, 17.6)], far_hand=("raised", -80))
    return fig("man at the steering oar, standing", p, q)


# 01-059 man seated with a seal on a cord (Khelathi): governor, one who holds a selat.
def s059(v, q):
    if v != "c":
        hand_at = (4.8, 9.6)
        seal = [cord_line([hand_at, (5.2, 7.9)])] + seal_kit(5.2, 7.9, 1.0, q)
        p = pose(SEAT, near_arm=[(3.4, 8.0), hand_at], near_hand=("fist", -20),
                 far_arm=[(0.6, 6.9), (3.2, 6.9)], far_hand=("hang", 25), back=seal)
    else:
        # the seal hung at his breast on a cord about the neck, the near hand on the knee
        seal = [cord_line([(0.4, 11.0), (1.4, 10.0), (2.0, 9.3)])] + seal_kit(2.0, 9.3, 0.8, q)
        p = pose(SEAT, near_arm=[(3.6, 7.6), (4.9, 7.4)], near_hand=("hang", 40),
                 far_arm=[(0.6, 6.9), (3.2, 6.9)], far_hand=("hang", 25), front=seal)
    return fig("man seated with a seal on a cord", p, q)


# 01-060 figure seated on a stepped throne, the crown of the Gar-Au (Khelathi): the sovereign.
# He sits on a block seat raised on a two-step dais, in the long robe, the stepped crown with its
# two-headed serpent on his head. The everyday regalia (.a, .b): the near hand on the knee holds
# the banded miniature thresher, the far hand is held out flat, palm up, the amber orb of the sun
# resting on it. The formal regalia (.c) adds the cape on shoulder straps and, carried on those
# straps behind his head and shoulders, the great thin disk of gold.
THRONE_ROBE = "-1.25,9.1c 1.2,9.1c 1.7,7.7 3.4,7.4 4.85,7.25c 4.95,6.2 4.95,2.4c 3.25,2.4c 3.35,5.6c -1.6,5.7c -1.7,7.3"


def throne_kit(quick=False):
    """The block seat with its low back and side panel, on the two-step dais (canon units, the
    dais foot on y=0, the seat's foot at y=1.2)."""
    dais = [part(CP("-3.8,0c 7.6,0c 7.6,0.6c -3.8,0.6c")), part(CP("-3.2,0.6c 6.6,0.6c 6.6,1.2c -3.2,1.2c"))]
    seat = part(CP("-3.0,1.2c 1.4,1.2c 1.4,6.0c -2.2,6.0c -2.2,9.0c -3.0,9.0c"),
                detail=[] if quick else [(CP("-2.5,1.8c 0.8,1.8c 0.8,5.3c -2.5,5.3c"), True)])
    return dais + [seat]


def s060(v, q):
    p = dict(neck=(0.2, 12.9), waist=(0.0, 9.0), hair="crown", head=(0.4, 16.6),
             near_leg=[(0.4, 6.6), (4.3, 6.4), (4.4, 0.95)], far_leg=[(-0.2, 6.6), (3.7, 6.5), (3.8, 0.95)],
             kilt_spec=THRONE_ROBE, kilt_detail=["-1.3,8.5c 1.3,8.5c"],
             far_arm=[(1.4, 10.4), (3.7, 11.2)], far_hand=("up", -4),
             near_arm=[(2.2, 9.6), (3.6, 8.1)], near_hand=("fist", -8))
    p = lifted(p, 1.2)
    orb = orb_kit(5.3, 12.75, 0.62, q)
    thresher = thresher_kit((3.5, 8.6), (6.9, 11.0), q)
    p["mid"] = thresher
    p["front"] = orb
    back = throne_kit(q)
    if v == "c":
        disk = ellipse(*C(-1.6, 14.6), 4.4 * U, 4.4 * U, 40)
        rim = ellipse(*C(-1.6, 14.6), 4.0 * U, 4.0 * U, 40)
        back = [part(disk, show=[(disk, True), (rim, True)])] + back
        back.append(part(CP("-0.8,14.1c -2.2,13.6 -3.0,12.4 -3.3,10.4 -3.5,8.0c -1.6,7.6c -1.4,10.6 -0.9,12.6"),
                         detail=[] if q else [(CP("-2.3,12.6 -2.6,8.0"), False)]))
        back.append(rod((0.0, 14.1), (-3.2, 12.4), 0.3))   # the strap that carries the disk
        p["mid"] = thresher + [rod((1.7, 13.9), (1.2, 11.4), 0.3), rod((1.1, 11.4), (-0.6, 11.0), 0.3)]
    p["back"] = back
    return fig("figure seated on a stepped throne", p, q, height=19.0)


# 01-061 man setting a block with a plumb-cord (no Egyptian sign): mason, build.
def s061(v, q):
    block = block_kit(5.2, 0.0, 10.6, 5.0, q)
    hold = (4.4, 10.4)
    plumb = [cord_line([(4.6, 10.0), (4.6, 4.6)])] + bob_kit(4.6, 4.6, 1.0, q)
    p = pose(STAND, near_arm=[(2.9, 11.6), hold], near_hand=("fist", -30), back=[block], mid=plumb)
    if v != "c":
        p = pose(p, far_arm=arm_to((2.4, 11.0), (5.6, 5.3)), far_hand=("raised", 30))  # the far hand on the block
    else:
        p = pose(p, **HANG_FAR)
    return fig("man setting a block with a plumb-cord", p, q)


# 01-062 man hewing a log (no Egyptian sign): hew timber (lagun). He works the adze down into a
# log laid on the ground.
def s062(v, q):
    log = log_kit(4.4, 11.4, 1.3, 0.0, q)
    if v != "c":
        adze = adze_kit((3.4, 11.0), (4.6, 6.2), (7.6, 3.0), q)
        g1, g2 = (3.7, 9.8), (3.45, 10.8)
        el1, el2 = (2.8, 11.8), (2.0, 12.4)
        p = dict(neck=(2.6, 14.8), waist=(0.0, 11.7), head=(3.5, 18.1), head_tilt=16,
                 kilt_down=(0.2, 1.0), kilt_len=4.2,
                 near_leg=[(0.4, 9.9), (1.9, 5.7), (2.2, 0.95)], far_leg=[(-0.3, 9.9), (-1.0, 5.7), (-2.0, 0.95)])
    else:
        adze = adze_kit((1.6, 18.6), (-0.6, 21.8), (1.6, 23.8), q)
        g1, g2 = (1.8, 18.6), (1.2, 19.3)
        el1, el2 = (2.8, 17.2), (1.0, 17.4)
        p = pose(STRIDE, neck=(0.8, 16.2), waist=(0.0, 12.4))
    p = pose(p, near_arm=arm_to(el1, g1), near_hand=("fist", None), far_arm=arm_to(el2, g2), far_hand=("fist", None),
             back=log, mid=adze)
    p["front"] = ankles(p)
    return fig("man hewing a log", p, q, value=None)


# 01-063 man cutting up a carcass on the bank (Khelathi): butcher of the offering, who divides
# the take.
def s063(v, q):
    beast = carcass_kit(4.6, q)
    bank = bank_kit(-3.0, 16.0, q)
    if v != "c":
        knife = knife_kit(5.6, 6.4, 40, 0.9, q)
        p = dict(neck=(3.0, 14.0), waist=(0.0, 11.4), head=(4.1, 17.0), head_tilt=24,
                 kilt_down=(0.25, 1.0), kilt_len=4.0,
                 near_leg=[(0.5, 9.7), (1.8, 5.4), (1.8, 0.95)], far_leg=[(-0.3, 9.7), (-0.9, 5.4), (-2.1, 0.95)],
                 near_arm=arm_to((4.0, 9.4), (5.8, 6.4)), near_hand=("fist", None),
                 far_arm=arm_to((4.6, 10.8), (8.6, 7.5)), far_hand=("fist", None),
                 back=beast, mid=knife)
    else:
        # standing back, the knife raised to divide the take
        knife = knife_kit(3.8, 15.4, -60, 0.9, q)
        p = pose(STAND, near_arm=arm_to((3.0, 13.2), (3.8, 15.4)), near_hand=("fist", None), **HANG_FAR,
                 back=beast, mid=knife)
    p["front"] = bank
    return fig("man cutting up a carcass on the bank", p, q)


# 01-064 man shading his eyes in the reeds (Khelathi): scout, reader of the herds; the Scout of the
# Marshes. The flat hand at his brow, the reeds before him to the hip.
def s064(v, q):
    reeds = reeds_kit(5.0, 0.0, 4, 9.0, q, 0.3)
    brow = hand_kit(*C(0.6, 19.0), -8, ARM_W[2] * U, "raised", False, q)
    p = pose(STAND, near_arm=[(3.4, 15.4), (0.9, 18.9)], near_hand=None, front=[brow] + reeds)
    if v != "c":
        p = pose(p, **HANG_FAR)
    else:
        staff = rod((-2.2, 18.0), (-2.2, 0.0), 0.42, "round", "butt")
        p = pose(p, far_arm=arm_to((-1.6, 12.6), (-2.2, 12.0)), far_hand=("fist", None), back=[staff])
    return fig("man shading his eyes in the reeds", p, q)


# 01-065 man casting a net from a boat (Khelathi): net-master, take alive; the ceremonial net
# that captures and does not kill.
def s065(v, q):
    deck = 1.6
    boat = reedboat_kit(-6.0, 9.0, deck, q)
    if v != "c":
        net = net_kit((4.4, 16.2 + deck), [(8.0, 19.0 + deck), (12.6, 18.2 + deck), (12.4, 7.6 + deck), (8.0, 9.0 + deck)], q)
        p = pose(STRIDE, neck=(0.8, 16.2), near_arm=[(2.8, 14.6), (4.2, 16.0)], near_hand=("fist", -20),
                 far_arm=[(2.0, 15.2), (3.6, 16.6)], far_hand=("fist", -20))
        p = lifted(p, deck)
        p["front"] = net
    else:
        # the net gathered over the far forearm, ready
        net = [part(CP(f"3.4,{11.4 + deck} 4.6,{11.0 + deck} 5.0,{9.0 + deck} 4.5,{6.6 + deck} 3.7,{6.8 + deck} 3.5,{9.0 + deck}"),
                    detail=[] if q else [(CP(f"3.8,{10.6 + deck} 4.1,{7.4 + deck}"), False), (CP(f"4.3,{10.6 + deck} 4.4,{7.6 + deck}"), False)])]
        p = pose(STAND, near_arm=[(2.6, 12.6), (3.9, 11.4)], near_hand=("fist", -20), **HANG_FAR)
        p = lifted(p, deck)
        p["front"] = net
    p["back"] = [boat]
    return fig("man casting a net from a boat", p, q, height=20.0 + deck)


for _id, _fn in (("058", s058), ("059", s059), ("060", s060), ("061", s061), ("062", s062), ("063", s063),
                 ("064", s064), ("065", s065)):
    for _v, _f in variants(_fn).items():
        SIGNS[f"01-{_id}.{_v}"] = _f


# 01-066 two lines of men advancing against each other (Khelathi): battle (qezat). Two spearmen a
# side, each line drawn as a man overlapped by the one before him, the spears crossing between.
def spearman(q):
    return pose(STRIDE, neck=(0.8, 16.2), waist=(0.0, 12.4),
                near_leg=[(0.4, 10.4), (2.2, 6.2), (3.8, 0.95)], far_leg=[(-0.4, 10.4), (-1.7, 5.8), (-3.4, 0.95)],
                near_arm=arm_to((3.0, 12.2), (4.2, 12.0)), near_hand=("fist", None),
                far_arm=arm_to((1.0, 13.0), (2.8, 11.9)), far_hand=("fist", None),
                mid=spear_kit((-1.6, 11.6), (9.2, 12.2), q, 2.0))


def s066(v, q):
    line = [0.0, 3.0] if v != "c" else [3.0]
    left, right = [], []
    for dx in line:
        left += shifted(figure(spearman(q), q), dx)
    for dx in line:
        right += mirrored(shifted(figure(spearman(q), q), dx), 12.8)
    box, parts = fit_figure(right + left, 20.0)
    return sign("two lines of men advancing against each other", "battle", 1, box, parts, value="q-z-t")


# 01-067 tall standing figure beside a small one (Khelathi): great, of rank and extent (Thaz). The
# great man in the long garment, a small attendant before him at half his height.
def s067(v, q):
    big = pose(STAND, garment="robe", kilt_spec=ROBE, kilt_detail=ROBE_DET,
               near_leg=[(0.4, 10.4), (0.7, 6.0), (1.3, 0.95)], far_leg=[(-0.4, 10.4), (-0.6, 6.0), (-1.0, 0.95)],
               near_arm=[(2.4, 12.6), (3.0, 10.0)], near_hand=("hang", None), **HANG_FAR)
    small = pose(STAND, near_arm=[(2.6, 13.6), (3.6, 16.0)], near_hand=("raised", -80), **HANG_FAR)
    sx = 5.2 if v != "c" else -6.0
    parts = figure(big, q) + shifted(scaled(figure(small, q), 0.5), sx)
    if v == "c":
        parts = shifted(scaled(figure(small, q), 0.5), sx) + figure(big, q)
    box, parts = fit_figure(parts, 20.0)
    return sign("tall standing figure beside a small one", "great", 1, box, parts, value="th-z")


# 01-068 standing man, empty hands open at his sides (Khelathi): commoner, free of any house
# (Zelar). Nothing in the hands and nothing on the head but his own short wig.
def s068(v, q):
    if v != "c":
        arms = dict(near_arm=[(2.7, 12.5), (3.4, 9.7)], near_hand=("raised", 70),
                    far_arm=[(-2.2, 12.5), (-2.8, 9.7)], far_hand=("raised", 110, True))
    else:
        arms = dict(near_arm=[(2.5, 12.5), (4.9, 12.0)], near_hand=("up", -6),
                    far_arm=[(1.4, 12.6), (3.8, 12.4)], far_hand=("up", -6))
    return fig("standing man, empty hands open at his sides", pose(STAND, **arms), q, value="z-l-r")


# 01-069 kneeling man, yoke-board on his neck (A453): bondsman (lemzu). The board lies across his
# neck, his wrists lashed to its fore end.
def s069(v, q):
    board = part(CP("-3.4,9.7c 5.6,9.7c 5.6,10.55c -3.4,10.55c"),
                 detail=[] if q else [(CP("-0.2,9.7c -0.2,10.55c"), False), (CP("1.0,9.7c 1.0,10.55c"), False)])
    if v != "c":
        arms = dict(near_arm=[(3.2, 7.8), (4.6, 9.4)], near_hand=("fist", -60),
                    far_arm=[(2.2, 8.0), (4.0, 9.4)], far_hand=("fist", -60))
        tie = [cord_line([(4.2, 10.55), (4.9, 9.2), (5.3, 10.55)])]
    else:
        arms = dict(near_arm=[(0.6, 7.4), (3.2, 7.2)], near_hand=("hang", 25),
                    far_arm=[(0.6, 6.9), (3.2, 6.9)], far_hand=None)
        tie = []
    p = pose(KNEEL, head_tilt=6, front=[board] + tie, **arms)
    return fig("kneeling man, yoke-board on his neck", p, q, value="l-m-z")


# 01-070 player holding a mask (Khelathi): performance, player (shelun).
def s070(v, q):
    if v != "c":
        mk = mask_kit(5.6, 16.0, 1.0, q)
        p = pose(STAND, near_arm=[(3.0, 12.8), grip((3.0, 12.8), (5.6, 12.4))], near_hand=("fist", None), **HANG_FAR,
                 mid=mk)
    else:
        # the mask raised before his face: the player in his part
        mk = mask_kit(1.9, 17.9, 1.0, q, handle=False)
        p = pose(STAND, near_arm=[(3.4, 14.4), (2.8, 17.0)], near_hand=("fist", -100), **HANG_FAR)
        p["front"] = mk
    return fig("player holding a mask", p, q, value="sh-l-n")


# 01-072 man standing before a furrowed field (Khelathi): the Khelathi, their tongue (Khelathi).
def s072(v, q):
    field = furrow_field_kit(4.4, 12.8, 3.0, q)
    if v != "c":
        arms = dict(near_arm=[(3.2, 12.0), (5.2, 10.6)], near_hand=("point", None), **HANG_FAR)
    else:
        arms = dict(near_arm=[(3.0, 13.4), (4.6, 14.6)], near_hand=("raised", -40), **HANG_FAR)
    return fig("man standing before a furrowed field", pose(STAND, front=field, **arms), q, value="kh-l-th")


for _id, _fn in (("066", s066), ("067", s067), ("068", s068), ("069", s069), ("070", s070), ("072", s072)):
    for _v, _f in variants(_fn).items():
        SIGNS[f"01-{_id}.{_v}"] = _f


# == the captives: a led captive, a soldier leading one, a roped file, a captive bound above the
# head and one bound to a stake. One form each.


def fit_wide(parts, height=20.0, margin=3.0):
    """fit_figure for a sign wider than a quadrat: the figures keep the canon scale and the box
    takes the width the ink needs."""
    x0, y0, x1, y1 = _bounds(parts)
    s = 94.0 / (height * U)
    if -y0 * s > 97.0 - margin:
        s = (97.0 - margin) / -y0
    f = lambda x, y: ((x - x0) * s + margin, 97.0 + y * s)  # noqa: E731
    return ((x1 - x0) * s + 2 * margin, 100.0), [xpart(p, f) for p in parts]


def rope(pts, w=0.2):
    """A rope: a thin twisted band along a smooth centreline (canon points), heavier than a cord."""
    return part(band([(*C(x, y), False) for x, y in pts], w * U, w * U, "round", "round", step=1.5))


def knot(x, y, r=0.32):
    k = ellipse(*C(x, y), r * U, r * U * 0.8, 10)
    return part(k, solid=[k])


# The standing captive: the bound arms of 01-010 on a standing body, the elbows lashed behind the
# back, the head a little bowed. A noose about the neck; its rope runs forward from the throat.
NECK_KNOT = (1.15, 16.55)
DY = 6.0  # a standing figure's arms sit this much above a kneeling one's


def captive():
    """The standing captive's pose: the arms of 01-010 raised to a standing body."""
    return pose(STAND, head_tilt=6,
                near_arm=[(0.2, 7.3 + DY), (-1.9, 6.9 + DY)], near_hand=("hang", 160),
                far_arm=[(-1.4, 7.4 + DY), (-2.2, 6.6 + DY)], far_hand=None)


def elbow_tie():
    return [cord_line([(-0.4, 7.8 + DY), (-1.6, 7.9 + DY), (-1.6, 7.0 + DY), (-0.3, 6.8 + DY)]),
            cord_line([(-1.6, 7.3 + DY), (-2.6, 5.6 + DY), (-2.5, 4.2 + DY)])]


def noose():
    return [cord_line([(-0.25, 16.95), (0.4, 16.25), (1.15, 16.55)]), knot(*NECK_KNOT)]


def ankles(p):
    """Hairlines joining each leg's sides to its foot. The foot's open ankle edge sits above the
    leg's butt end, and on a slanted leg the gap between them opens wider than a hairline, so the
    leg runs into the ground about it."""
    out = []
    for key in ("near_leg", "far_leg"):
        if key not in p:
            continue
        fa = p.get(key.replace("leg", "foot"), 0.0)
        if fa is None:
            continue
        fa, fs = (fa, 1.0) if not isinstance(fa, tuple) else fa
        kn, an = C(*p[key][1]), C(*p[key][2])
        d = _unit(an[0] - kn[0], an[1] - kn[1])
        w, up = LEG_W[2] * U / 2, 0.5 * U
        sides = [(an[0] - d[1] * w - d[0] * up, an[1] + d[0] * w - d[1] * up),
                 (an[0] + d[1] * w - d[0] * up, an[1] - d[0] * w - d[1] * up)]
        # the instep and the heel, each far enough along the foot to meet its drawn line
        foot = [[pt[:2] for pt in T(spec, an[0], an[1], fa, U * fs)]
                for spec in ("0.62,0.1 1.3,0.4", "-0.42,0.2 -0.62,0.75")]
        for sd in sides:
            f = min(foot, key=lambda q: math.hypot(q[0][0] - sd[0], q[0][1] - sd[1]))
            out.append(part(None, detail=[([(*sd, True)] + [(*q, True) for q in f], False)]))
    return out


def captive_parts(q, lead, closed=False):
    """One standing captive's parts, with the rope `lead` (canon points from the knot on). closed
    joins the legs to the feet (see ankles)."""
    p = captive()
    p["front"] = elbow_tie() + noose() + [rope([NECK_KNOT] + lead)] + (ankles(p) if closed else [])
    return figure(p, q)


# 01-073 a captive standing, arms bound behind at the elbows, a rope from the neck (led).
def s073(v, q):
    lead = [(3.4, 16.0), (5.4, 15.0), (7.0, 14.6)]
    box, parts = fit_wide(captive_parts(q, lead))
    return sign("captive standing, roped by the neck", "captive led", 1, box, parts)


def soldier_leading(q, hold):
    """The soldier walking ahead, a spear upright in his near fist, his far hand back at `hold`
    (canon) gripping the lead."""
    g, el = (5.6, 12.2), (3.2, 12.4)
    sp = spear_kit((5.6, 0.0), (5.6, 21.0), q, 2.2)
    p = pose(STRIDE, near_arm=arm_to(el, g), near_hand=None,
             far_arm=arm_to((-1.6, 12.6), hold), far_hand=("fist", None))
    p["front"] = sp + [hand_kit(*C(*grip(el, g)), -5, ARM_W[2] * U, "fist", False, q)]
    return p


# 01-074 a soldier leading a roped captive by the neck.
def s074(v, q):
    gap = 9.4
    hold = (-3.2, 11.4)
    lead = [(3.6, 15.4), (gap + hold[0] - 1.6, 12.6), (gap + hold[0] + 0.1, 11.6)]
    back = captive_parts(q, lead, closed=True)
    soldier = soldier_leading(q, hold)
    soldier["front"] = soldier["front"] + ankles(soldier)
    front = shifted(figure(soldier, q), gap)
    box, parts = fit_wide(back + front)
    return sign("soldier leading a roped captive", "leading captives", 1, box, parts)


# 01-075 a file of three captives roped together by the neck.
def s075(v, q):
    gap = 7.6
    parts = []
    for k in range(3):
        if k < 2:
            lead = [(3.0, 15.6), (gap * 0.55, 14.6), (gap - 1.6, 15.9), (gap + NECK_KNOT[0] - 0.5, 16.5)]
        else:
            lead = [(3.4, 16.0), (5.4, 15.0), (6.8, 14.6)]
        parts += shifted(captive_parts(q, lead, closed=True), gap * k)
    box, parts = fit_wide(parts)
    return sign("three captives roped by the neck", "captives", 1, box, parts)


# 01-076 a kneeling captive, arms bound above the head.
def s076(v, q):
    p = pose(KNEEL, head_tilt=10,
             near_arm=[(3.9, 12.4), (3.2, 15.6)], near_hand=("fist", -90),
             far_arm=[(3.0, 12.6), (2.6, 15.8)], far_hand=("fist", -90),
             height=18.0)
    p["front"] = [cord_line([(2.1, 15.5), (3.75, 15.3)]), cord_line([(2.1, 14.95), (3.75, 14.75)]),
                  cord_line([(3.75, 15.0), (4.5, 14.2), (4.6, 12.8)])]
    return fig("kneeling captive, arms bound above the head", p, q, height=18.0)


# 01-077 a captive bound to a stake.
def s077(v, q):
    stake = part(CP("-3.9,0c -2.7,0c -2.8,18.6c -3.3,19.3c -3.8,18.6c"))
    p = captive()
    p["back"] = [stake]
    # the lashings about the stake hold the arms; no elbow tie shows beneath them
    p["front"] = [rope([(-4.0, 14.6), (2.3, 13.9)]), rope([(-4.0, 13.9), (2.1, 13.2)]),
                  rope([(-4.0, 2.4), (2.2, 2.0)]), rope([(-4.0, 1.7), (2.2, 1.3)])]
    return fig("captive bound to a stake", p, q)


for _id, _fn in (("073", s073), ("074", s074), ("075", s075), ("076", s076), ("077", s077)):
    SIGNS[f"01-{_id}.a"] = (lambda f: lambda: f("a", False))(_fn)


# == signs 2 ========================================================================================


def canon_of(spec, x, y, ang, s):
    """The canon point of a local kit point (as jar_kit lays it) at (x, y), turned and scaled."""
    px, py = T(spec, x * U, -y * U, ang, U * s)[0][:2]
    return (px / U, -py / U)


# 01-078 standing man in a linen kilt pouring a libation: priest (Lem'Nelgir); with the strokes,
# the priesthood. Shaven, in a knee-length kilt with its front panel, both hands forward at the
# breast tipping a spouted vase; the stream falls to the ground before his feet. b: the quick
# cut. c: the vase held upright, not yet poured.
def s078(v, q):
    jx, jy, ang = 5.4, 13.6, (104 if v != "c" else 8)
    jar = jar_kit(jx, jy, ang, 0.8, q)
    mx, my = canon_of("0,-2.9", jx, jy, ang, 0.8)
    p = pose(STAND, hair="bald", kilt_len=5.0,
             near_arm=arm_to((3.0, 12.4), (jx - 0.6, jy - 0.6)), near_hand=("fist", None),
             far_arm=arm_to((2.2, 13.0), (jx - 0.9, jy + 0.6)), far_hand=("fist", None), mid=jar)
    if v != "c":
        p["mid"] = jar + [stream_kit([(mx, my - 0.2), (mx + 0.2, my * 0.7), (mx - 0.1, my * 0.45), (mx + 0.15, my * 0.2), (mx, 0.3)], q)]
    p["front"] = ankles(p)
    return fig("standing man in a linen kilt pouring a libation", p, q)


def cloak(q):
    """The foreigner's short fringed cloak, thrown over the far shoulder and across the breast."""
    sil = CP("-1.6,16.2c -0.2,16.6 1.6,16.2 2.4,15.0 2.6,13.4c -0.6,12.9c -1.7,13.6 -2.0,15.0")
    det = [] if q else [(CP(f"{x},{13.1 + (x + 0.6) * 0.15} {x + 0.1},{12.6 + (x + 0.6) * 0.15}"), False)
                        for x in (-0.3, 0.3, 0.9, 1.5, 2.1)]
    return part(sil, detail=det)


# 01-079 bearded foreigner standing with a long staff: chief of a foreign people. The bushy hair
# and beard of 01-040 under a fillet, a short fringed cloak over one shoulder; the front hand
# holds a staff upright, taller than he is, the rear arm hangs. c: the rear hand raised, palm
# out.
def s079(v, q):
    staff = rod((4.6, 0.0), (4.6, 22.4), 0.42, "butt", "round")
    p = pose(STAND, hair="long", beard="bushy",
             near_arm=arm_to((3.0, 12.6), (4.6, 13.6)), near_hand=("fist", None), **HANG_FAR)
    if v == "c":
        p = pose(p, far_arm=[(1.6, 14.6), (2.6, 16.8)], far_hand=("raised", -80))
    p["mid"] = [cloak(q)]
    p["back"] = [staff]
    p["front"] = ankles(p)
    return fig("bearded foreigner standing with a long staff", p, q, height=22.4)


ENVOY_ROBE = "-1.15,12.6c 1.15,12.6c 1.75,9.0 2.4,4.5 2.9,1.5c 0.2,1.2 -2.1,1.55c -1.8,5.0 -1.5,9.0"


# 01-080 foreigner walking with a staff, a gift held out: envoy. The beard and hair of 01-040, a
# long fringed garment; the rear hand holds a short staff upright, the front hand holds out a
# covered bowl at the breast. c: the gift carried in both hands.
def s080(v, q):
    fringe = [] if q else [f"{x},{1.45 + (x + 2.1) * 0.0} {x + 0.05},{0.95}" for x in (-1.6, -0.9, -0.2, 0.5, 1.2, 1.9, 2.5)]
    staff = rod((-2.6, 4.2), (-2.6, 15.6), 0.42, "round", "round")
    bowl = bowl_kit(5.7, 13.0, 2.4, q)
    lid = part(CP("4.6,13.9c 5.0,14.7 5.7,15.0 6.4,14.7 6.8,13.9c"), detail=[] if q else [(CP("5.55,15.0 5.7,15.4"), False)])
    p = pose(STRIDE, hair="long", beard="bushy", kilt_spec=ENVOY_ROBE, kilt_detail=["0.7,11.3 1.1,7.0 1.6,2.0"] + fringe,
             near_leg=[(0.4, 10.4), (1.4, 6.0), (2.3, 0.95)], far_leg=[(-0.4, 10.4), (-1.1, 6.0), (-1.7, 0.95)],
             near_arm=[(3.0, 12.8), (4.6, 12.7)], near_hand=("up", -6),
             far_arm=arm_to((-1.8, 12.6), (-2.6, 10.6)), far_hand=("fist", None), back=[staff], front=[bowl, lid])
    if v == "c":
        p = pose(p, far_arm=[(2.2, 13.0), (4.2, 12.9)], far_hand=("up", -6), back=[])
    p["front"] = p["front"] + ankles(p)
    return fig("foreigner walking with a staff, a gift held out", p, q)


# 01-081 the Gar-Au standing upon the mound, crowned: stood upon the mound, the crowning. The
# stepped crown of 15-007, a long kilt; the rear hand holds the banded thresher against the
# breast, the front hand is held out flat, palm up, the amber orb on it. He stands on the mound
# of 10-011. b: the quick cut. c: the thresher held out in the front hand, the orb left off.
def s081(v, q):
    mound = [part(CP("-5.4,-2.6c 7.8,-2.6c 7.8,-3.15c -5.4,-3.15c")),
             part(CP("-4.0,-2.6c -3.0,-0.9 -1.6,0.0c 3.6,0.0c 5.2,-0.9 6.4,-2.6c"),
                  detail=[] if q else [(CP("-1.0,-1.0 3.0,-1.0"), False)])]
    p = pose(STAND, hair="crown", kilt_len=8.0, kilt_flare=0.7,
             far_arm=arm_to((0.4, 12.3), (1.3, 13.9)), far_hand=("fist", None),
             near_arm=[(3.0, 12.6), (4.6, 12.7)], near_hand=("up", -4))
    th = thresher_kit((0.6, 12.4), (2.2, 15.7), q)
    orb = orb_kit(5.5, 12.95, 0.62, q)
    if v == "c":
        p = pose(p, near_arm=arm_to((3.0, 12.6), (4.6, 13.0)), near_hand=("fist", None),
                 far_arm=[(-1.85, 12.5), (-1.95, 9.6)], far_hand=("hang", None))
        th = thresher_kit((4.0, 12.0), (7.0, 15.4), q)
        orb = []
    p["mid"] = th
    p["back"] = mound
    p["front"] = orb + ankles(p)
    box, parts = fit_figure(figure(p, q), 23.0, ground=False)
    return sign("the Gar-Au standing upon the mound", "stood upon the mound", 1, box, parts)


for _id, _fn in (("078", s078), ("079", s079), ("080", s080), ("081", s081)):
    for _v, _f in variants(_fn).items():
        SIGNS[f"01-{_id}.{_v}"] = _f


# == signs 3 ========================================================================================
# Every form a sign's inventory row asks for: .a the careful drawing, .b its quick cut, and .c,
# where a third form is drawn, the attribute change named in the sign's comment.


def register(signs, prefix, table):
    """Entries in a module's `signs` for [(id, build, number of forms)], build(v, quick)."""
    for _id, _fn, _n in table:
        for _v, _q in (("a", False), ("b", True), ("c", False))[:_n]:
            signs[f"{prefix}-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


def fish_kit(x, y, s=1.0, ang=0.0, quick=False):
    """A small river fish hung or carried, (x, y) its centre (canon units), head along ang."""
    f = lambda spec: T(spec, x * U, -y * U, ang, U * s)
    body = part(f("1.3,0 0.9,-0.42 0.2,-0.55 -0.6,-0.42 -1.1,-0.05c -1.7,-0.5c -1.6,0 -1.7,0.5c -1.1,0.05c "
                  "-0.6,0.42 0.2,0.55 0.9,0.42"),
                detail=[] if quick else [(f("0.75,-0.38 0.62,0 0.75,0.38"), False)],
                solid=[ellipse(*f("0.95,-0.12")[0][:2], 0.09 * U * s, 0.09 * U * s, 8)])
    return tint(body, "faience")


# 01-001 seated man, knee raised (A001): man, person. Sitting back on the far heel, the near knee
# raised, the near forearm laid along the knee with the hand hanging over it, the far hand on the
# thigh. c: the near hand closed on the knee.
def s001(v, q):
    nh = ("hang", 35) if v != "c" else ("fist", 10)
    p = pose(SEAT, near_arm=[(1.6, 7.2), (4.0, 6.9)], near_hand=nh,
             far_arm=[(0.6, 6.9), (3.0, 6.4)], far_hand=("hang", 25))
    return fig("seated man, knee raised", p, q)


# 01-004 man seated on his heel (A003): sit, dwell, remain. Kneeling and sitting back on both
# heels, upright, both hands laid flat on the knees, palms down. c: the near hand on the breast.
def s004(v, q):
    p = pose(KNEEL, near_arm=[(1.5, 6.6), (3.6, 4.1)], near_hand=("hang", 30),
             far_arm=[(0.9, 6.8), (3.0, 4.3)], far_hand=("hang", 30))
    if v == "c":
        p = pose(p, near_arm=[(2.3, 6.9), (1.2, 8.6)], near_hand=("hang", -150))
    return fig("man seated on his heel", p, q)


def vat_kit(x0, x1, h, quick=False):
    """A brewer's vat: a tall wide-mouthed pot on the ground, a rolled rim, a cord band."""
    a, m = (x1 - x0) / 2, (x0 + x1) / 2
    body = part(CP(f"{x0 + 0.3},{h - 0.5}c {x1 - 0.3},{h - 0.5}c {x1 + 0.2},{h * 0.6} {x1 - 0.2},{h * 0.25} {m + a * 0.45},0c "
                   f"{m - a * 0.45},0c {x0 + 0.2},{h * 0.25} {x0 - 0.2},{h * 0.6}"),
                detail=[] if quick else [(CP(f"{x0 + 0.05},{h * 0.62} {m},{h * 0.58} {x1 - 0.05},{h * 0.62}"), False)])
    rim = part(CP(f"{x0},{h - 0.55}c {x1},{h - 0.55}c {x1},{h}c {x0},{h}c"))
    return tint([body, rim], "pottery")


# 01-019 man bent over a vat (A036): brewer, brew. Bent forward from the hips over a tall vat,
# both forearms down inside it, working the mash. c: one hand lifting a ladle of mash.
def s019(v, q):
    vat = vat_kit(4.4, 9.6, 8.6, q)
    p = dict(neck=(3.0, 14.4), waist=(0.0, 11.8), head=(4.3, 17.4), head_tilt=30,
             kilt_pts=[(-1.25, 12.25), (1.05, 11.35), (1.75, 7.5), (-1.35, 7.75)],
             near_leg=[(0.3, 9.9), (0.8, 5.6), (1.2, 0.95)], far_leg=[(-0.3, 9.9), (-0.8, 5.6), (-1.6, 0.95)],
             near_arm=[(4.4, 11.0), (6.4, 8.0)], near_hand=None,
             far_arm=[(3.4, 11.4), (5.8, 8.4)], far_hand=None, front=vat)
    if v == "c":
        ladle = tint(bent_rod([(6.0, 9.0), (7.4, 11.2), (8.2, 12.2)], 0.36, "round", "butt")
                     if False else rod((5.6, 10.6), (8.8, 12.4), 0.36, "round", "butt"), "wood")
        cup = tint(part(CP("8.5,12.9c 9.8,12.9c 9.6,12.2 9.15,11.9 8.7,12.2")), "wood")
        p = pose(p, near_arm=arm_to((4.0, 10.8), (5.8, 10.7)), near_hand=("fist", None))
        p["mid"] = [ladle, cup]
    return fig("man bent over a vat", p, q)


# 01-022 man at a line (A430): fish, fisher. Standing on the bank, a short rod held out before
# him, the line hanging from its tip to a fish. c: a hand-line, no rod, the fish hanging from the
# fist.
def s022(v, q):
    if v != "c":
        rod_ = tint(rod((4.2, 12.6), (9.4, 16.4), 0.34, "round", "round"), "wood")
        line = cord_line([(9.4, 16.4), (9.5, 9.0), (9.4, 4.4)])
        fish = fish_kit(9.4, 3.2, 1.0, 90, q)
        p = pose(STAND, near_arm=arm_to((2.8, 12.3), (4.6, 12.9)), near_hand=("fist", None), **HANG_FAR,
                 mid=[rod_], front=[line, fish])
    else:
        line = cord_line([(5.5, 12.0), (5.6, 8.0), (5.5, 5.4)])
        fish = fish_kit(5.5, 4.2, 1.0, 90, q)
        p = pose(STAND, near_arm=[(2.9, 12.2), (4.8, 12.6)], near_hand=("fist", 20), **HANG_FAR,
                 front=[line, fish])
    p["front"] = p["front"] + ankles(p)
    return fig("man at a line", p, q)


def quern_kit(x0, x1, quick=False):
    """A saddle quern on the ground, its slab sloping down toward the grinder, a heap of meal
    at its far end."""
    slab = part(CP(f"{x0},0c {x1},0c {x1},1.6c {x0},2.6c"),
                detail=[] if quick else [(CP(f"{x0 + 0.3},0.5c {x1 - 0.3},0.5c"), False)])
    meal = part(CP(f"{x1 - 0.2},0c {x1 + 1.4},0c {x1 + 1.0},0.7 {x1 + 0.4},1.0"))
    return tint([meal, slab], "stone")


def rubber_kit(x, y, quick=False):
    """The rubbing stone a grinder holds in both hands on the quern."""
    return tint(part(ellipse(*C(x, y), 1.0 * U, 0.42 * U, 14, 12)), "stone")


QUERN_KNEEL = dict(neck=(2.8, 9.6), waist=(0.2, 6.6), head=(3.9, 12.5), head_tilt=26,
                   near_leg=[(0.6, 2.9), (4.1, 0.95), (-1.0, 1.1)], near_foot=(95, 0.75),
                   far_leg=[(0.0, 2.9), (3.6, 0.95), (-1.4, 1.1)], far_foot=None,
                   near_arm=arm_to((4.0, 6.6), (5.9, 3.7)), near_hand=("fist", None),
                   far_arm=arm_to((3.2, 6.8), (5.3, 3.9)), far_hand=("fist", None))


# 01-027 man kneeling at the quern (A143C): grind grain. Kneeling, leaning forward over a saddle
# quern, both hands on the rubbing stone. c: the meal swept into a bowl beside the quern.
def s027(v, q):
    p = pose(QUERN_KNEEL, kilt_pts=[(-1.15, 6.6), (1.35, 6.4), (2.9, 3.45), (-1.9, 2.4)], height=14.3,
             back=quern_kit(4.4, 8.4, q), front=[rubber_kit(5.6, 3.5, q)])
    if v == "c":
        p["back"] = p["back"] + [tint(bowl_kit(9.6, 0.0, 2.4, q), "pottery")]
    return fig("man kneeling at the quern", p, q, height=14.3)


def seed_dots(pts, r=0.2):
    return [tint(part(ellipse(*C(x, y), r * U, r * U, 8), solid=[ellipse(*C(x, y), r * U, r * U, 8)], knock=False), "cord")
            for x, y in pts]


# 01-031 man scattering seed, sack at his hip (no Egyptian sign): sow, plant. Striding, the near
# hand flung forward and open, the seed falling from it; the seed sack hangs at his far hip on a
# strap over the near shoulder, the far hand in its mouth. c: the near hand closed on a fistful,
# drawn back to throw.
def s031(v, q):
    sack = tint(part(CP("-3.4,10.4c -0.8,10.6c -0.4,9.4 -0.6,8.0 -1.3,7.3 -2.4,7.2 -3.3,7.8 -3.7,9.0"),
                     detail=[] if q else [(CP("-3.2,9.6 -1.0,9.8"), False)]), "linen")
    strap = cord_line([(1.6, 15.9), (0.0, 13.4), (-1.2, 11.2), (-2.0, 10.5)])
    if v != "c":
        p = pose(STRIDE, near_arm=[(3.2, 13.2), (5.4, 12.6)], near_hand=("raised", 30),
                 far_arm=[(-1.4, 12.6), (-2.1, 10.6)], far_hand=None)
        seeds = seed_dots([(7.4, 11.4), (8.0, 9.8), (7.4, 8.4), (8.4, 7.0), (7.8, 5.4), (8.6, 3.8)][: 4 if q else 6])
    else:
        p = pose(STRIDE, near_arm=[(3.0, 12.4), (2.6, 14.6)], near_hand=("fist", -60),
                 far_arm=[(-1.4, 12.6), (-2.1, 10.6)], far_hand=None)
        seeds = []
    p["back"] = [sack]
    p["front"] = [strap] + seeds + ankles(p)
    return fig("man scattering seed, sack at his hip", p, q)


def lay_down(parts, face_down=False):
    """A standing figure turned a quarter, the head toward the right: on the back, or face down."""
    f = (lambda x, y: (-y, x)) if face_down else (lambda x, y: (-y, -x))
    return [xpart(pt, f) for pt in parts]


# 01-036 man swimming (A100B): swim, wade, cross. Laid out flat on the water, face down and the
# head lifted, the near arm reaching forward past the head, the far arm drawn back along the
# side, the legs kicking; a ripple runs above him and one below. c: both arms reaching forward.
def s036(v, q):
    if v != "c":
        arms = dict(near_arm=[(2.2, 18.0), (2.4, 21.4)], near_hand=("raised", -90),
                    far_arm=[(-1.6, 13.0), (-1.4, 10.0)], far_hand=("hang", None))
    else:
        arms = dict(near_arm=[(2.2, 18.0), (2.4, 21.4)], near_hand=("raised", -90),
                    far_arm=[(1.4, 18.2), (1.4, 21.8)], far_hand=("raised", -90))
    p = pose(STRIDE, head_tilt=-50, near_foot=-30, far_foot=-10,
             near_leg=[(0.4, 10.4), (1.1, 6.0), (1.6, 0.95)], far_leg=[(-0.4, 10.4), (-1.6, 6.0), (-2.4, 0.95)], **arms)
    parts = lay_down(figure(p, q), face_down=True)
    x0, y0, x1, y1 = _bounds(parts)
    amp = 1.4 * U / 4.7
    water = [tint(part(None, detail=[ripple(x0 + 4, x1 - 4, y1 + 1.0 * U, amp, 8)]), "water")]
    if not q:
        water.append(tint(part(None, detail=[ripple(x0 + 10, x1 - 14, y0 - 1.0 * U, amp, 6)]), "water"))
    box, parts = fit_figure(parts + water, 20.0, ground=False)
    return sign("man swimming", "man swimming", 1, box, parts)


def headrest_kit(x, y, quick=False):
    """A headrest seen from the side, (x, y) the middle of its foot (drawing units): a curved
    cradle on a short pillar and a flat foot."""
    k = U * 0.9
    f = lambda a, b: (x + a * k, y + b * k)
    pts = lambda spec: [(*f(a, b), c) for a, b, c in parse(spec)]
    foot = part(pts("-1.0,0c 1.0,0c 1.0,-0.3c -1.0,-0.3c"))
    pillar = part(pts("-0.3,-0.3c 0.3,-0.3c 0.3,-1.3c -0.3,-1.3c"))
    cradle = part(pts("-1.1,-2.3c -0.6,-1.4 0,-1.25 0.6,-1.4 1.1,-2.3c 0.85,-2.4c 0.4,-1.8 0,-1.7 -0.4,-1.8 -0.85,-2.4c"))
    return tint([foot, pillar, cradle], "wood")


# 01-037 man lying, sleeping (A098): sleep, dream; in Nehle'at's setting, the dream-vigil. On his
# back on a bed, the head raised on a headrest, the near knee drawn up and the hands on the chest.
# Not the dead man of 01-038, who lies straight on a mat. c: asleep on the mat by the hearth, no
# bed.
def s037(v, q):
    p = pose(STAND, near_leg=[(0.4, 10.4), (2.6, 7.4), (0.8, 2.4)], far_leg=[(-0.4, 10.4), (-0.4, 6.0), (-0.4, 0.95)],
             near_foot=-60, far_foot=0.0,
             near_arm=[(2.2, 12.6), (1.4, 14.4)], near_hand=("hang", -150),
             far_arm=[(1.0, 12.6), (0.8, 14.6)], far_hand=None)
    parts = lay_down(figure(p, q))
    x0, y0, x1, y1 = _bounds(parts)
    rise = 2.3 * U
    ang = -math.degrees(math.atan2(rise, x1 - x0))
    parts = [xpart(pt, rot_about(x0, y1, ang)) for pt in parts]
    parts = shifted(parts, 0, -(y1 - _bounds(parts)[3]) / U)
    hx = x1 - 2.6 * U
    rest = headrest_kit(hx, y1, q)
    x0b, _, x1b, _ = _bounds(parts + rest)
    if v != "c":
        bed = [xpart(b, lambda x, y: (x, y + y1 + 4.0 * U)) for b in tint(bed_kit(x0b / U - 0.6, x1b / U + 0.6, 4.0, q), "wood")]
        out = bed + parts + rest
    else:
        mat = tint(part(CP(f"{x0b / U - 0.6},{-(y1 / U)}c {x1b / U + 0.6},{-(y1 / U)}c "
                           f"{x1b / U + 0.6},{-(y1 / U) - 0.55}c {x0b / U - 0.6},{-(y1 / U) - 0.55}c")), "cord")
        out = [mat] + parts + rest
    box, out = fit_figure(out, 20.0, ground=False)
    return sign("man lying, sleeping", "man lying, sleeping", 1, box, out)


# 01-048 man with staff and bundle (A033): traveller, caravan-man; Gewa'atis's and Pelgun's.
# Walking, a long staff planted ahead in the near hand, taller than he is; a pack bound on his
# back by a strap across the breast. Not the herder of 01-025, whose stick lies over his shoulder.
# c: a water-skin hung from the pack.
def s048(v, q):
    staff = tint(rod((5.6, 0.0), (5.0, 22.0), 0.42, "butt", "round"), "wood")
    pack = tint(part(CP("-3.8,16.4c -1.4,16.6c -0.9,15.4 -1.0,12.8 -1.6,11.4c -3.6,11.2c -4.2,12.6 -4.3,14.8"),
                     detail=[] if q else [(CP("-3.9,14.0 -1.0,14.2"), False)]), "linen")
    strap = cord_line([(-1.2, 15.8), (0.6, 15.0), (2.2, 14.0)])
    p = pose(STRIDE, near_arm=arm_to((3.2, 12.6), (5.3, 13.2)), near_hand=("fist", None), **HANG_FAR)
    p["back"] = [pack]
    p["mid"] = [staff]
    p["front"] = [strap] + ankles(p)
    if v == "c":
        skin = tint(part(CP("-4.4,11.6c -3.2,11.4c -3.0,10.2 -3.4,8.8 -4.2,8.6 -4.9,9.4 -4.8,10.8")), "red")
        p["back"] = [skin, pack]
    return fig("man with staff and bundle", p, q, height=22.0)


# 01-055 man driving cattle with a stick (no Egyptian sign): drive cattle, plough. The ox walks
# ahead; the drover strides behind it, the stick raised over its back. c: the stick laid on the
# ox's rump.
def s055(v, q):
    ox = tint(ox_kit(0, 0, 1.0, q), "skin-male")
    # the ox in canon units beside the man: its 100-unit frame scaled to stand 11 units tall
    k = 11.0 * U / 90.0
    ox = [xpart(p_, lambda x, y: (x * k + 3.2 * U, (y - 90.0) * k)) for p_ in ox]
    if v != "c":
        stick = tint(rod((3.4, 15.4), (8.4, 19.0), 0.36, "round", "round"), "wood")
        arm = dict(near_arm=[(2.6, 15.0), (3.2, 16.2)], near_hand=("fist", -40))
    else:
        stick = tint(rod((3.2, 12.6), (6.6, 10.2), 0.36, "round", "round"), "wood")
        arm = dict(near_arm=arm_to((2.6, 12.4), (3.6, 12.4)), near_hand=("fist", None))
    p = pose(STRIDE, **arm, **HANG_FAR)
    p["front"] = [stick] + ankles(p)
    man = figure(p, q)
    box, parts = fit_wide(ox + man, 20.0)
    if box[0] > 100:
        box, parts = fit_figure(ox + man, 20.0)
    return sign("man driving cattle with a stick", "drive cattle", 1, box, parts)


# 01-071 one figure standing behind another (Khelathi): the hereditary standing. Two men of one
# size, one close behind the other, the one behind with his near hand on the shoulder of the one
# before him: the standing passed down. c: the two side by side, hands hanging.
def s071(v, q):
    front = pose(STAND, **HANG_NEAR, **HANG_FAR)
    back = pose(STAND, **HANG_FAR)
    if v != "c":
        back = pose(back, near_arm=[(3.4, 14.0), (5.6, 15.4)], near_hand=("hang", 10))
        dx = 5.0
    else:
        back = pose(back, **HANG_NEAR)
        dx = 4.6
    parts = figure(back, q) + shifted(figure(front, q), dx)
    box, parts = fit_figure(parts, 20.0)
    return sign("one figure standing behind another", "the hereditary standing", 1, box, parts)


register(SIGNS, "01", [("001", s001, 3), ("004", s004, 3), ("019", s019, 3), ("022", s022, 3), ("027", s027, 3),
                ("031", s031, 3), ("036", s036, 3), ("037", s037, 3), ("048", s048, 3), ("055", s055, 3),
                ("071", s071, 3)])

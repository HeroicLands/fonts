# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 2: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _local, _unit  # noqa: F401


def sign_woman():
    # Standing in an ankle-length wrap, a plait over the front shoulder, the open palm raised at
    # the shoulder, the other arm hanging.
    h = 15.7
    x0, y0 = 30, 4
    body = part(
        "27,14c 26.5,20 22,22 20,24 19.5,28 21,34 21.5,41 20.5,49 21.5,58 23,70 23.5,82 24,92c 35.5,92c 35,82 35.5,70 "
        "36.5,58 37.5,48 36.2,42 37,37.5 40.5,33 40,28 38.5,24 34,21 33.5,14c",
        detail=[op("21.3,34 29,35.5 37,37"), op("36.4,42 33,58 28.5,76 25.5,91")])
    rear_foot = part("23,91c 31,91c 31.5,94 35.5,96.6 37.5,97.4 37.8,98c 22.6,98c")
    front_foot = part("26,91c 34,91c 34.5,94 39,96.6 41.5,97.4 41.8,98c 25.6,98c")
    hang = part(band("21.5,24 20.8,35 21.8,46 23,53", 4.4, 3.4, "round", "butt"))
    hang_hand = hand(23, 53, 84, 3.4, HAND_HANG)
    wig = part(_local(x0, y0, h)("0.33,0.24c 0.30,0.10 0.17,-0.03 -0.04,-0.04 -0.30,0.02 -0.48,0.25 -0.50,0.60 "
                                  "-0.51,0.95 -0.49,1.16c -0.24,1.16c -0.22,0.9 -0.20,0.62 -0.12,0.42 0.08,0.30"))
    raised = part(band("38.5,24.5 43,31 46,35 48.5,29 49.5,23", 4.4, 3.4, "round", "butt"))
    raised_hand = hand(49.5, 23, -80, 3.4)
    plait_c = "27.5,19 29.5,24 33,28 35.5,32 36.5,36"
    plait = part(band(plait_c, 3.4, 2.8, "butt", "butt"),
                 detail=[op(f"{a},{b}c {a + 1.4},{b + 1.1}c {a + 2.8},{b + 0.1}c") for a, b in ((28.4, 23.4), (31.0, 26.6), (33.6, 29.8))])
    bead = part(circle(36.8, 38, 1.6, 8))
    return sign("woman", "woman, witness", 2, (60, 100),
                [body, rear_foot, front_foot, hang, hang_hand, raised, raised_hand,
                 face(x0, y0, h), ear(x0, y0, h), wig, plait, bead],
                note="the witness's palm raised at the shoulder")


SIGNS = {
    "02-002.a": sign_woman,
}


# == batch 2: women ================================================================================
# The woman's canon is the man's: the same posable figure, head, hands and feet, shoulders 5 units
# across. She wears the woman's long wig and the sheath dress from below the breast to the ankle,
# its strap rising to the shoulder. Every figure faces right.

from g01 import (HANG_FAR, HANG_NEAR, SEAT, KNEEL, arm_to, grip, fig, pose, variants, mirrored, shifted,
                 scaled, lifted)  # noqa: E402

W_STAND = dict(neck=(0, 16.4), waist=(0, 12.5), hair="woman",
               near_leg=[(0.3, 10.4), (0.6, 6.0), (1.1, 0.95)], far_leg=[(-0.3, 10.4), (-0.6, 6.0), (-0.8, 0.95)],
               kilt_spec="-1.15,14.6c 1.6,14.6c 1.5,12.6 1.3,9.0 1.55,5.0 2.0,1.5c -1.25,1.35c -1.3,5.0 -1.5,9.0 -1.4,12.6",
               kilt_detail=["0.15,14.6c 0.5,16.4c", "0.9,13.6 0.8,9.0 1.1,2.0"])


def wfig(subject, p, q, value=None, height=None):
    p = dict(p)
    p.pop("breast_at", None)  # noqa
    return fig(subject, p, q, value=value, height=height)


# 02-006 woman at the loom (B005A): weaver, weave (walir). Kneeling before the upright loom, both
# hands at the warp, the far one passing the weft.
W_KNEEL_DRESS = "-1.15,9.0c 1.55,9.0c 1.5,7.4 1.6,5.3c 2.8,4.4 4.2,3.0 4.75,1.9 4.6,0.95c 0.8,0.95c -1.0,1.1 -1.9,2.2 -2.0,3.8 -1.6,5.6"
W_KNEEL = pose(KNEEL, hair="woman", kilt_spec=W_KNEEL_DRESS, kilt_detail=["0.15,9.0c 0.5,10.3c"])


def s206(v, q):
    loom = loom_kit(5.4, 10.4, 11.6, q, 5)
    p = pose(W_KNEEL, near_arm=[(2.8, 7.2), (4.8, 7.6)], near_hand=("raised", -20),
             far_arm=[(2.0, 8.4), (4.4, 9.4)], far_hand=("raised", -30), back=loom)
    if v == "c":
        # beating the weft down with the sword-beater
        beater = rod((5.2, 5.6), (10.6, 5.6), 0.45, "round", "round")
        p = pose(p, near_arm=arm_to((3.2, 7.2), (5.6, 5.6)), near_hand=("fist", None),
                 far_arm=arm_to((2.4, 7.8), (6.4, 5.6)), far_hand=("fist", None), mid=[beater])
    return wfig("woman at the loom", p, q, value="w-l-r", height=14.3)


# 02-007 standing woman, hand to ear (B009): singer, sing.
def s207(v, q):
    ear_hand = hand_kit(*C(-0.3, 16.9), -96, ARM_W[2] * U, "raised", False, q)
    p = pose(W_STAND, near_arm=[(2.7, 14.6), (-0.3, 16.9)], near_hand=None, **HANG_FAR, front=[ear_hand])
    if v == "c":
        p = pose(p, far_arm=[(2.0, 13.6), (3.8, 14.8)], far_hand=("raised", -40))  # the far hand keeps the beat
    return wfig("standing woman, hand to ear", p, q)


# 02-008 girl with a plait (B076): girl, daughter of (gith). A child's large head, the single
# plait, a short wrap; the finger to her lips.
def s208(v, q):
    p = pose(W_STAND, hair="girl", head_scale=1.25, garment="kilt", kilt_len=3.6)
    p.pop("kilt_spec")
    p.pop("kilt_detail")
    if v != "c":
        p = pose(p, near_arm=[(2.6, 12.6), (1.6, 15.4)], near_hand=("point", -115), **HANG_FAR)
    else:
        p = pose(p, **HANG_NEAR, **HANG_FAR)
    return fig("girl with a plait", p, q, value="g-th")


# 02-009 standing woman, both hands to her face (B028): mourn, lament.
def s209(v, q):
    if v != "c":
        hands = [hand_kit(*C(2.2, 17.2), -100, ARM_W[2] * U, "raised", False, q),
                 hand_kit(*C(2.7, 17.0), -96, ARM_W[2] * U, "raised", False, q)]
        p = pose(W_STAND, near_arm=[(3.6, 14.0), (2.7, 17.0)], near_hand=None,
                 far_arm=[(3.0, 14.4), (2.2, 17.2)], far_hand=None, front=hands, head_tilt=10)
    else:
        # bowed over her hands, the head sunk in grief
        hands = [hand_kit(*C(3.0, 16.6), -84, ARM_W[2] * U, "raised", False, q),
                 hand_kit(*C(3.5, 16.3), -80, ARM_W[2] * U, "raised", False, q)]
        p = pose(W_STAND, neck=(1.2, 16.1), waist=(0.0, 12.4), head=(2.0, 19.6), head_tilt=24,
                 kilt_spec="-0.55,14.6c 1.6,14.2c 1.55,12.4 1.3,9.0 1.55,5.0 2.0,1.5c -1.25,1.35c -1.3,5.0 -1.5,9.0 -1.3,12.6",
                 kilt_detail=["0.9,13.4 0.8,9.0 1.1,2.0"],
                 near_arm=[(4.0, 13.4), (3.5, 16.3)], near_hand=None,
                 far_arm=[(3.0, 13.8), (3.0, 16.6)], far_hand=None, front=hands)
    return wfig("standing woman, both hands to her face", p, q)


# 02-010 seated woman, arms on knees (B013): grieve, the widow. Sitting on the ground, the knees
# drawn up under the dress, the forearms laid on them, the head bowed.
W_GROUND_DRESS = "-1.25,6.2c 1.45,6.2c 2.0,5.5 3.4,6.1 4.1,5.5 4.35,3.0 4.6,1.2c 0.2,0.4c -1.5,0.4 -2.0,2.2 -1.8,4.4"


def s210(v, q):
    p = dict(neck=(0.3, 10.2), waist=(0.0, 6.4), hair="woman", head_tilt=14, head=(0.9, 13.8),
             near_leg=[(0.4, 2.0), (3.6, 5.8), (4.1, 0.95)], far_leg=[(0.0, 2.0), (3.2, 5.6), (3.6, 0.95)],
             kilt_spec=W_GROUND_DRESS, kilt_detail=["0.15,6.2c 0.5,8.0c"],
             near_arm=[(2.4, 6.6), (4.4, 6.9)], near_hand=("hang", 70),
             far_arm=[(1.6, 6.8), (3.8, 7.1)], far_hand=("hang", 70))
    if v == "c":
        p = pose(p, near_arm=[(3.2, 7.2), (2.2, 10.6)], near_hand=("raised", -110))  # a hand to her face
    return wfig("seated woman, arms on knees", p, q, height=14.3)


# 02-011 seated lady in a long garment (Khelathi): lady, mistress (zab). On a plain chair, the near
# hand at the breast, the far hand on her knee.
W_CHAIR_DRESS = "-1.15,9.4c 1.55,9.4c 1.7,7.8 3.4,7.4 4.85,7.25c 4.95,6.2 5.05,1.6c 3.1,1.6c 3.35,5.6c -1.6,5.7c -1.7,7.3"


def s211(v, q):
    p = dict(neck=(0.2, 12.9), waist=(0.0, 9.0), hair="woman", head=(0.4, 16.6),
             near_leg=[(0.4, 6.6), (4.3, 6.4), (4.4, 0.95)], far_leg=[(-0.2, 6.6), (3.7, 6.5), (3.8, 0.95)],
             kilt_spec=W_CHAIR_DRESS, kilt_detail=["0.15,9.4c 0.5,12.9c"],
             near_arm=[(2.4, 9.4), (1.0, 11.2)], near_hand=("fist", -150),
             far_arm=[(1.0, 9.6), (3.4, 9.2)], far_hand=("hang", 30), back=chair_kit(-2.6, 1.6, 6.0, 4.2, q))
    if v == "c":
        p = pose(p, near_arm=[(2.8, 9.0), grip((2.8, 9.0), (4.6, 10.0))], near_hand=("fist", None),
                 front=cup_kit(4.7, 10.2, 0.9, q))  # a cup held out
    return wfig("seated lady in a long garment", p, q, value="z-b", height=17.0)


# 02-015 woman holding a bowl and a herb (Khelathi): healer, physician; Uzn'era's.
def s215(v, q):
    bowl = bowl_kit(5.2, 12.7, 2.6, q)
    if v != "c":
        herb = herb_kit(4.1, 15.0, 8, 0.9, q)
        p = pose(W_STAND, near_arm=[(3.0, 12.8), (4.6, 12.4)], near_hand=("up", -6),
                 far_arm=arm_to((2.0, 14.2), (3.8, 15.6)), far_hand=("fist", -70), back=herb, front=[bowl])
    else:
        # the herb laid in the bowl, the bowl held out in both hands
        herb = herb_kit(5.0, 13.4, 30, 0.6, q)
        p = pose(W_STAND, near_arm=[(3.0, 12.8), (4.6, 12.4)], near_hand=("up", -6),
                 far_arm=[(2.2, 13.0), (3.8, 12.8)], far_hand=("up", -6), back=herb, front=[bowl])
    return wfig("woman holding a bowl and a herb", p, q)


# 02-017 man and woman, arms about each other (Khelathi): beloved (amqel). Side by side as a pair
# statue, the woman in front; his near arm about her shoulders, hers about his waist.
def s217(v, q):
    from g01 import STAND
    man = pose(STAND, **HANG_FAR)
    woman = pose(W_STAND, far_arm=[(-1.4, 13.0), (-1.6, 10.6)], far_hand=("hang", None),
                 near_arm=[(0.2, 13.2), (-2.0, 12.6)], near_hand=("hang", 175))
    dx = 2.8
    if v == "c":
        woman = pose(woman, near_arm=[(2.2, 12.6), (2.4, 9.8)], near_hand=("hang", None))  # her arm at her side
    parts = figure(man, q) + shifted(figure(woman, q), dx)
    # his near arm laid across her back, the hand on her far shoulder
    sh = (2.0, 15.8)
    parts.append(part(limb([C(*sh), C(3.4, 15.0), C(4.6, 15.4)], [w * U for w in ARM_W])))
    parts.append(hand_kit(*C(4.6, 15.4), 10, ARM_W[2] * U, "hang", False, q))
    box, parts = fit_figure(parts, 20.0)
    return sign("man and woman, arms about each other", "beloved", 2, box, parts, value="m-q-l")


# 02-019 dancing woman, arms raised (no Egyptian sign): dancer, festival; Thuba'i's. Leaning back,
# both arms raised over her head, the near leg kicked high; a short skirt for the dance.
def s219(v, q):
    p = dict(neck=(-0.9, 16.2), waist=(0.0, 12.4), hair="woman", head=(-0.9, 19.9), head_tilt=-10,
             kilt_pts=[(-1.2, 12.6), (1.2, 12.3), (2.6, 8.4), (-1.6, 8.6)],
             far_leg=[(-0.3, 10.4), (-0.6, 6.0), (-0.9, 0.95)],
             near_leg=[(0.4, 10.6), (4.0, 9.0), (7.2, 7.8)], near_foot=-20,
             near_arm=[(0.8, 19.0), (1.6, 21.6)], near_hand=("raised", -60),
             far_arm=[(-1.8, 18.8), (-1.6, 21.6)], far_hand=("raised", -70))
    if v == "c":
        p = pose(p, near_leg=[(0.4, 10.4), (0.9, 6.0), (1.2, 0.95)], near_foot=0.0)  # both feet down
    return wfig("dancing woman, arms raised", p, q, height=22.5)


for _id, _fn in (("006", s206), ("007", s207), ("008", s208), ("009", s209), ("010", s210), ("011", s211),
                 ("015", s215), ("017", s217), ("019", s219)):
    for _v, _f in variants(_fn).items():
        SIGNS[f"02-{_id}.{_v}"] = _f


# == signs 2 ========================================================================================

PREGNANT_DRESS = ("-1.15,8.4c 1.55,8.4c 2.9,8.1 3.8,7.2 3.85,6.2 3.3,5.5 3.8,5.35 4.85,5.2c 4.95,4.2 5.05,1.4c "
                  "3.1,1.4c 3.35,3.6c -1.6,3.7c -1.7,5.3")


def plait_over(q):
    """A plait over the front shoulder, ending in a bead, as the witness of 02-002 wears it."""
    c = [(*C(x, y), False) for x, y in ((-0.1, 12.5), (0.45, 11.4), (0.95, 10.4), (1.25, 9.5))]
    pl = part(band(c, 0.55 * U, 0.45 * U, "butt", "butt"))
    if not q:
        pl["detail"] = [(CP(f"{a - 0.22},{b + 0.1}c {a + 0.22},{b - 0.1}c"), False) for a, b in ((0.3, 11.7), (0.75, 10.8))]
    bx, by = C(1.32, 9.2)
    return [pl, part(ellipse(bx, by, 0.28 * U, 0.28 * U, 10))]


# 02-003 seated pregnant woman: pregnancy, the womb. Seated on a low block in a sheath dress to the
# ankle, the belly rounded forward; the near hand lies flat on it and the far arm along the
# thigh; a plait over the shoulder. c: both hands on the belly.
def s203(v, q):
    seat = block_kit(-2.4, 0.0, 1.0, 4.4, q)
    p = dict(neck=(0.2, 10.9), waist=(0.0, 7.0), hair="woman",
             near_leg=[(0.4, 4.6), (4.3, 4.6), (4.4, 0.95)], far_leg=[(-0.2, 4.6), (3.7, 4.7), (3.8, 0.95)],
             kilt_spec=PREGNANT_DRESS, kilt_detail=["0.15,8.4c 0.5,10.9c"],
             near_arm=[(0.9, 8.5), (2.5, 8.35)], near_hand=("hang", 35),
             far_arm=[(0.9, 7.0), (3.3, 5.9)], far_hand=("hang", 10), back=[seat])
    if v == "c":
        p = pose(p, far_arm=[(1.0, 6.9), (3.3, 6.7)], far_hand=("hang", 70))
    p["front"] = plait_over(q)
    return wfig("seated pregnant woman", p, q, height=14.8)


for _id, _fn in (("003", s203),):
    for _v, _f in variants(_fn).items():
        SIGNS[f"02-{_id}.{_v}"] = _f


# == signs 3 ========================================================================================

from g01 import QUERN_KNEEL, STAND, ankles, quern_kit, register, rubber_kit  # noqa: E402


def wives(p):
    """A woman's pose from a man's: the long wig, the sheath dress where the pose gives none."""
    return pose(p, hair="woman")


# 02-001 seated woman (B001): woman. Kneeling and sitting back on her heels in the sheath dress,
# upright, the near hand on her knee and the far hand in her lap. c: the near hand raised to the
# breast.
def s201(v, q):
    p = pose(W_KNEEL, near_arm=[(1.6, 6.6), (3.6, 4.2)], near_hand=("hang", 30),
             far_arm=[(0.9, 6.7), (2.6, 5.2)], far_hand=("hang", 60))
    if v == "c":
        p = pose(p, near_arm=[(2.3, 6.9), (1.3, 8.4)], near_hand=("hang", -150))
    return wfig("seated woman", p, q, height=14.3)


# 02-004 woman giving birth (B003): bear a child, birth. Crouched on the two birth-bricks, her
# hands on her knees, and the child's head and arms coming down beneath her between the bricks.
# c: she crouches on the birth-stool, its seat open beneath her, instead of the bricks.
def s204(v, q):
    lift = 2.2
    bricks = tint([block_kit(-3.0, 0.0, -0.8, lift, q), block_kit(3.0, 0.0, 5.2, lift, q)], "pottery")
    base = dict(neck=(0.2, 10.3 + lift), waist=(0.0, 6.5 + lift), hair="woman",
                near_leg=[(0.6, 2.9 + lift), (4.1, 0.95 + lift), (-1.0, 1.1 + lift)], near_foot=(95, 0.75),
                far_leg=[(0.0, 2.9 + lift), (3.6, 0.95 + lift), (-1.4, 1.1 + lift)], far_foot=None,
                kilt_spec="-1.15,%s 1.55,%s 1.5,%s 1.6,%s 2.8,%s 3.6,%s 3.0,%s 0.6,%s -1.0,%s -1.9,%s -2.0,%s -1.6,%s" % tuple(
                    f"{y}{'c' if k in (0, 1, 7) else ''}" for k, y in enumerate(
                        [9.0 + lift, 9.0 + lift, 7.4 + lift, 5.3 + lift, 4.2 + lift, 3.0 + lift, 2.2 + lift, 2.0 + lift,
                         2.1 + lift, 2.4 + lift, 3.8 + lift, 5.6 + lift])),
                kilt_detail=["0.15,%s 0.5,%s" % (9.0 + lift, 10.3 + lift)],
                near_arm=[(1.6, 6.8 + lift), (3.7, 4.4 + lift)], near_hand=("hang", 30),
                far_arm=[(0.9, 6.9 + lift), (3.0, 4.6 + lift)], far_hand=("hang", 30), back=bricks)
    kid = dict(neck=(0.0, 3.2), waist=(0.0, 0.3), head=(0.2, 6.9), hair="bald", garment=None,
               near_arm=[(1.6, 2.2), (2.6, 0.9)], near_hand=("hang", None),
               far_arm=[(-1.4, 2.2), (-2.0, 0.9)], far_hand=None)
    child = shifted(scaled(figure(kid, q), 0.58), 1.1, 0.0)
    arms = []
    if v == "c":
        base["back"] = tint([part(CP(f"-3.4,{lift}c 5.6,{lift}c 5.6,{lift - 0.6}c -3.4,{lift - 0.6}c")),
                             part(CP(f"-3.0,{lift - 0.6}c -2.2,{lift - 0.6}c -2.2,0c -3.0,0c")),
                             part(CP(f"4.4,{lift - 0.6}c 5.2,{lift - 0.6}c 5.2,0c 4.4,0c"))], "wood")
    base["front"] = arms + child
    return wfig("woman giving birth", base, q, height=16.0)


# 02-005 woman nursing a child (B005): nurse, rear. Seated on a low block, the child on her lap
# turned to her breast, her near arm round it. c: the child held up at the shoulder.
def s205(v, q):
    seat = tint(block_kit(-2.4, 0.0, 1.0, 4.4, q), "wood")
    p = dict(neck=(0.2, 10.9), waist=(0.0, 7.0), hair="woman",
             near_leg=[(0.4, 4.6), (4.3, 4.6), (4.4, 0.95)], far_leg=[(-0.2, 4.6), (3.7, 4.7), (3.8, 0.95)],
             kilt_spec=PREGNANT_DRESS.replace("2.9,8.1 3.8,7.2 3.85,6.2 3.3,5.5", "1.9,8.1 2.0,7.2 1.9,6.2 2.0,5.5"),
             kilt_detail=["0.15,8.4c 0.5,10.9c"],
             far_arm=[(0.9, 7.6), (2.8, 6.6)], far_hand=("hang", 10), back=[seat])
    kid = pose(KNEEL, hair="lock", near_arm=[(2.6, 7.0), (3.6, 8.6)], near_hand=("hang", -60),
               far_arm=[(1.8, 7.0), (2.6, 8.4)], far_hand=None)
    child = mirrored(figure(kid, q), 0.0)
    if v != "c":
        child = shifted(scaled(child, 0.5), 4.3, 4.8)
        p["near_arm"], p["near_hand"] = [(2.0, 7.6), (4.4, 6.0)], ("hang", 40)
    else:
        child = shifted(scaled(child, 0.5), 3.6, 8.2)
        p["near_arm"], p["near_hand"] = [(2.4, 8.2), (3.2, 9.6)], ("hang", -40)
    p["mid"] = child
    return wfig("woman nursing a child", p, q, height=14.8)


# 02-012 woman kneeling at the quern (no Egyptian sign): grind grain. As the man of 01-027, in
# the woman's wig and dress. c: a second rubbing stone set by the quern.
def s212(v, q):
    p = pose(QUERN_KNEEL, hair="woman", height=14.3, back=quern_kit(4.4, 8.4, q), front=[rubber_kit(5.6, 3.5, q)],
             kilt_spec="-1.15,6.9c 1.55,6.6c 2.0,5.4 2.9,3.6 3.4,2.2 3.0,1.2c 0.8,1.0c -1.0,1.1 -1.9,2.2 -2.0,3.8 -1.6,5.6",
             kilt_detail=["0.15,6.9c 1.2,8.6c"])
    if v == "c":
        p["back"] = p["back"] + [rubber_kit(10.0, 0.42, q)]
    return wfig("woman kneeling at the quern", p, q, height=14.3)


# 02-013 woman with a jar on her shoulder (no Egyptian sign): fetch water. Standing, the water jar
# lying on her near shoulder, her near hand raised to steady it, the far arm hanging. c: the jar
# carried on the head, both hands raised to it.
def s213(v, q):
    if v != "c":
        jar = tint(jar_kit(-3.7, 18.3, -60, 0.95, q), "pottery")
        p = pose(W_STAND, far_arm=[(-3.0, 14.8), (-3.4, 16.5)], far_hand=("raised", -95), **HANG_NEAR)
        p["back"] = jar
        p["front"] = ankles(p)
        return wfig("woman with a jar on her shoulder", p, q, height=21.0)
    jar = tint(jar_kit(0.4, 22.6, 0, 0.9, q), "pottery")
    p = pose(W_STAND, near_arm=[(3.0, 17.4), (1.8, 20.0)], near_hand=("raised", -95),
             far_arm=[(-2.4, 17.6), (-1.2, 20.1)], far_hand=("raised", -85))
    p["front"] = jar + ankles(p)
    return wfig("woman with a jar on her shoulder", p, q, height=25.4)


def trough_kit(x0, x1, h, quick=False):
    """A kneading trough on two legs: a long open box at the height of the hips."""
    box_ = part(CP(f"{x0},{h}c {x1},{h}c {x1 - 0.4},{h - 2.0}c {x0 + 0.4},{h - 2.0}c"),
                detail=[] if quick else [(CP(f"{x0 + 0.3},{h - 0.6}c {x1 - 0.3},{h - 0.6}c"), False)])
    legs = [part(CP(f"{x0 + 0.6},{h - 2.0}c {x0 + 1.2},{h - 2.0}c {x0 + 1.2},0c {x0 + 0.6},0c")),
            part(CP(f"{x1 - 1.2},{h - 2.0}c {x1 - 0.6},{h - 2.0}c {x1 - 0.6},0c {x1 - 1.2},0c"))]
    dough = part(CP(f"{x0 + 1.2},{h - 0.05}c {x0 + 1.8},{h + 0.9} {(x0 + x1) / 2},{h + 1.2} {x1 - 1.8},{h + 0.9} {x1 - 1.2},{h - 0.05}c"))
    return tint(legs, "wood") + [tint(dough, "cord"), tint(box_, "wood")]


# 02-014 woman kneading at a trough (no Egyptian sign): baker, knead. Standing bent over a long
# trough on legs at her hips, both fists pressed into the dough. Not the brewer of 01-019, who
# bends into a round vat. c: the dough lifted in both hands.
def s214(v, q):
    tr = trough_kit(4.2, 11.6, 8.4, q)
    p = dict(neck=(2.8, 14.6), waist=(0.0, 12.0), head=(4.0, 17.6), head_tilt=26, hair="woman",
             kilt_spec="-1.2,12.6c 1.5,12.0c 1.6,9.0 1.6,5.0 2.0,1.5c -1.25,1.35c -1.3,5.0 -1.5,9.0",
             kilt_detail=["0.8,11.4 0.9,7.0 1.1,2.0"],
             near_leg=[(0.3, 10.4), (0.6, 6.0), (1.1, 0.95)], far_leg=[(-0.3, 10.4), (-0.6, 6.0), (-0.8, 0.95)],
             near_arm=arm_to((4.4, 11.0), (6.6, 9.2)), near_hand=("fist", None),
             far_arm=arm_to((3.6, 11.4), (5.8, 9.4)), far_hand=("fist", None), back=tr)
    if v == "c":
        p = pose(p, near_arm=arm_to((4.8, 11.8), (6.8, 11.0)), far_arm=arm_to((4.0, 12.0), (6.0, 11.2)))
    return wfig("woman kneading at a trough", p, q)


# 02-016 woman in a long robe with a censer (Khelathi): priestess. Standing in the ankle-length
# sheath, the censer held out in the near hand, the far hand raised before her, palm out. c: the
# far arm hanging.
def s216(v, q):
    cen = tint(censer_kit(2.6, 12.0, -6, 1.0, q), "gold")
    p = pose(W_STAND, near_arm=arm_to((2.6, 12.2), (3.3, 12.1)), near_hand=("fist", None),
             far_arm=[(3.0, 14.2), (5.4, 15.4)], far_hand=("raised", -70), mid=cen)
    if v == "c":
        p = pose(p, **HANG_FAR)
    p["front"] = ankles(p)
    return wfig("woman in a long robe with a censer", p, q)


def spindle_kit(x, y, quick=False):
    """A drop spindle hanging on its thread: the shaft, the whorl near its foot, (x, y) its top."""
    shaft = part(limb([C(x, y), C(x, y - 4.6)], [0.22 * U, 0.22 * U], "round", "round"))
    whorl = part(ellipse(*C(x, y - 3.6), 0.85 * U, 0.32 * U, 14))
    return tint([shaft, whorl], "wood")


# 02-018 woman at the spindle (B105): spin thread. Standing, the near hand raised drawing out the
# thread, the spindle turning on it below; the far hand holds the hank of fibre at her side. c:
# the spindle drawn at the end of a longer thread, near the ground.
def s218(v, q):
    top = 9.4 if v != "c" else 6.2
    thread = cord_line([(4.6, 15.6), (4.8, 12.0), (4.7, top)])
    hank = tint(part(CP("-2.7,10.2c -1.0,10.2c -0.6,9.2 -0.8,7.6 -1.6,7.0 -2.6,7.4 -3.0,8.8"),
                     detail=[] if q else [(CP("-2.6,9.2 -1.0,8.8"), False), (CP("-2.6,8.2 -1.0,7.8"), False)]), "linen")
    p = pose(W_STAND, near_arm=[(3.4, 13.6), (4.2, 15.6)], near_hand=("fist", -80),
             far_arm=[(-1.85, 12.5), (-1.95, 9.6)], far_hand=("fist", 90))
    p["back"] = [hank]
    p["front"] = [thread] + spindle_kit(4.7, top, q) + ankles(p)
    return wfig("woman at the spindle", p, q)


register(SIGNS, "02", [("001", s201, 3), ("004", s204, 3), ("005", s205, 3), ("012", s212, 3), ("013", s213, 3),
                ("014", s214, 3), ("016", s216, 3), ("018", s218, 3)])

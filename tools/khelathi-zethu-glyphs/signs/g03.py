# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 3: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _local, _unit  # noqa: F401
from g01 import KNEEL, THRONE_ROBE, fig, pose  # noqa: F401
from g04 import PALM_SIL


def sign_chaqur():
    # A serpent coiled round a zigzag lightning bolt with a split foot, its head rising at the
    # bolt's tip, facing right. No hood.
    axis = "35,3 15,27 35,49 15,73"
    bolt = part(union_poly(polyband(axis + " 17,77", 7.5), polyband("17,73 11,97", 6.5), polyband("17,73 30,97", 6.5)))
    snake = "3,90 4,80 10,71 25,61 41,55 44,46 25,38 7,31 5,22 25,15 35,9.5"
    behind, front, _ = weave(snake, 3.8, axis, first_front=True)
    tail_pts = band("3,90 2.4,94 3,97.5", 3.8, 0.4, "butt", "point")
    tail = part(tail_pts, show=[(tail_pts, False)])
    head = part("33.5,7.0c 37,4.6 42,4.2 46.5,6.2 47,9 43,11.6 35.5,11.6c",
                show=[(parse("35.5,11.6c 43,11.6 47,9 46.5,6.2 42,4.2 37,4.6 33.5,7.0c"), False)],
                solid=[circle(41.6, 7.2, 1.0, 8)], detail=[op("46.8,8.6 43,8.8")])
    return sign("chaqur", "Chaq'ur, the storm", 3, (50, 100), behind + [bolt] + front + [tail, head],
                note="serpent coiled round the bolt")


def S(key, name, box, parts, value=None, note=""):
    return sign(key, name, 3, box, parts, value=value, note=note)


def Q(fn, **kw):
    """The quick cut of a sign function."""
    return lambda: quick_cut(fn(), **kw)


def flame(cx, base, h, w, quick=False):
    """A small flame standing on (cx, base), h tall, w wide, with an inner tongue."""
    sil = (f"{cx},{base}c {cx - w * 0.5},{base - h * 0.22} {cx - w * 0.42},{base - h * 0.55} {cx - w * 0.12},{base - h * 0.82} "
           f"{cx},{base - h}c {cx + w * 0.06},{base - h * 0.78} {cx + w * 0.42},{base - h * 0.5} {cx + w * 0.5},{base - h * 0.22}")
    det = [] if quick else [op(f"{cx - w * 0.04},{base - h * 0.12} {cx - w * 0.2},{base - h * 0.32} {cx - w * 0.02},{base - h * 0.58}")]
    return part(sil, detail=det)


# 03-001 seated god, hands on his knees (Khelathi): god (nelgir). On a plain block seat, the
# long robe to the ankles, both hands laid flat on the knees, the straight beard. Not the
# Egyptian seated god (knees drawn up, curled beard, covered arms).
GOD_SEAT_ROBE = THRONE_ROBE


def god_seat(quick=False):
    seat = part(CP("-3.0,0c 1.4,0c 1.4,5.7c -3.0,5.7c"),
                detail=[] if quick else [(CP("-2.5,0.6c 0.8,0.6c 0.8,5.1c -2.5,5.1c"), True)])
    foot = part(CP("-3.4,-0.5c 7.0,-0.5c 7.0,0c -3.4,0c"))
    return [foot, seat]


def s001(v, q):
    if v == "c":
        p = pose(KNEEL, near_arm=[(1.7, 6.2), (2.7, 3.1)], near_hand=("fist", 20),
                 far_arm=[(1.1, 6.3), (2.2, 3.3)], far_hand=("hang", 20), beard=True)
        return fig("seated god, hands on his knees", p, q)
    p = dict(neck=(0.2, 12.9), waist=(0.0, 9.0), head=(0.4, 16.6), beard=True,
             near_leg=[(0.4, 6.6), (4.3, 6.4), (4.4, 0.95)], far_leg=[(-0.2, 6.6), (3.7, 6.5), (3.8, 0.95)],
             kilt_spec=GOD_SEAT_ROBE, kilt_detail=["-1.3,8.5c 1.3,8.5c"],
             near_arm=[(1.7, 9.7), (3.0, 7.95)], near_hand=("fist", 4),
             far_arm=[(1.1, 9.8), (2.5, 8.05)], far_hand=("hang", 4), back=god_seat(q))
    return fig("seated god, hands on his knees", p, q, height=17.5)


# 03-003 open hand with three short rays: sacred power (lekhau).
def s003(v, q):
    f = lambda x, y: (x * 0.8 + 10, y * 0.8 + 19)
    hand = moved([part(PALM_SIL, detail=[] if q else [op("24,70 33,74 44,72")])], f)
    rays = []
    for p0, p1 in (((27, 28), (21, 15)), ((39.6, 21), (39.6, 6)), ((52, 25), (58, 12))):
        rays.append(part(band(f"{p0[0]},{p0[1]} {p1[0]},{p1[1]}", 3.4, 2.2, "butt", "round")))
    return S("open hand with three short rays", "lekhau, sacred power", (64, 100), hand + rays, value="l-kh")


# 03-004 a flame rising from a wick over water: the soul (zin).
def s004(v, q):
    wick = part("47.6,62c 52.4,62c 52.4,73c 47.6,73c")
    fl = flame(50, 62, 46, 24, q)
    float_ = part("36,73c 64,73c 60,78c 40,78c", detail=[])
    water = part(None, detail=[ripple(14, 86, 84, 2.0, 7)] + ([] if q else [ripple(22, 78, 92, 2.0, 5)]))
    return S("a flame rising from a wick over water", "zin, the soul", (100, 100), [wick, float_, fl, water], value="z-n")


# 03-005 a curl of breath leaving a mouth: breath, vital spirit (gul).
def s005(v, q):
    mouth = part("6,72c 16,64 28,61 34,63 40,61 52,64 60,70c 48,79 34,82 20,79",
                 detail=[] if q else [op("8,71.5 22,70 34,71 46,70 58,70.5")])
    curl = part(band("60,68 70,62 78,50 84,36 82,22 72,16 62,20 60,30 68,34 74,30", 4.2, 2.0, "butt", "round", step=2.0))
    return S("a curl of breath leaving a mouth", "gul, breath", (100, 100), [mouth, curl], value="g-l")


# 03-006 Qe'aret's emblem (owner-approved): the two accounts set level. A beam on a post carries two account
# tablets standing at its ends: the temple's account ruled with entries, the gods' own account
# blank. No feather and no hanging pans.
def account_tablet(x0, x1, y0, y1, ruled, quick=False):
    """An account tablet standing on its foot: a slab with rounded head; ruled with entries, or
    left blank."""
    r = 4.0
    sil = f"{x0},{y1}c {x0},{y0 + r}c {x0 + 1.2},{y0 + 1.2} {x0 + r},{y0}c {x1 - r},{y0}c {x1 - 1.2},{y0 + 1.2} {x1},{y0 + r}c {x1},{y1}c"
    det = []
    if ruled:
        n = 4 if not quick else 3
        for k in range(n):
            yy = y0 + 7 + k * (y1 - y0 - 11) / (n - 1)
            det.append(op(f"{x0 + 3.2},{yy}c {x1 - 3.2},{yy}c"))
    return [part(sil, detail=det)]


def s006(v, q):
    base = part("30,92c 70,92c 70,96c 30,96c")
    post = part("47.6,92c 52.4,92c 52.4,60c 47.6,60c")
    cap = part("42,60c 58,60c 50,52.5c", solid=[] if q else ["42,60c 58,60c 50,52.5c"])
    beam = part("8,48c 92,48c 92,52.5c 8,52.5c")
    left = account_tablet(12, 34, 16, 48, True, q)
    right = account_tablet(66, 88, 16, 48, False, q)
    return S("two account tablets level on a beam", "Qe'aret, the two accounts level", (100, 100),
             [base, post, cap, beam] + left + right, note="owner-approved emblem: one tablet ruled, one blank")


# 03-007 a quill laid across a sealed roll: knowledge, the record; Reth'Sa'ar.
def s007(v, q):
    roll = part("12,52c 82,52c 88,56 89,61 88,66 82,70c 12,70c 8,66 7,61 8,56",
                detail=[] if q else [(ellipse(84, 61, 3.6, 8.2, 14), True), op("14,56c 78,56c")])
    tie = [] if q else [part("26,51c 31,51c 31,71c 26,71c")]
    knot = part(ellipse(28.5, 61, 3.4, 3.0, 10), solid=[ellipse(28.5, 61, 3.4, 3.0, 10)])
    ang = -42
    vane = part(T("0,0c 8,-3.4 24,-5.2 46,-3.6 60,0c 46,3.0 24,4.2 8,2.6", 40, 88, ang, 1.0),
                detail=[] if q else [(T("6,0 58,0", 40, 88, ang, 1.0), False)]
                + ([] if q else [(T(f"{x},0 {x + 5},-4", 40, 88, ang, 1.0), False) for x in (18, 28, 38)]))
    shaft = part(T("-14,-0.9c 2,-0.9c 2,0.9c -14,0.4c", 40, 88, ang, 1.0))
    return S("a quill laid across a sealed roll", "the record, Reth'Sa'ar", (100, 100), [roll] + tie + [knot, shaft, vane])


# 03-008 a chisel cutting a star: creation, the shaper; Saq'aru.
def s008(v, q):
    star = part(star_pts(62, 60, 33, 13.5), detail=[] if q else [op("62,60 62,32"), op("62,60 33.5,50"), op("62,60 82,87")])
    ang = 40
    blade = part(T("0,-2.2c 14,-2.6c 20,-3.8c 20,3.8c 14,2.6c 0,2.2c", 14, 30, ang, 1.0))
    handle = part(T("-22,-3.6c 0,-3.4c 0,3.4c -22,3.6c", 14, 30, ang, 1.0),
                  detail=[] if q else [(T("-17,-3.5c -17,3.5c", 14, 30, ang, 1.0), False)])
    chips = [] if q else [part(e, solid=[e], knock=False) for e in
                          (ellipse(26, 54, 1.4, 1.0, 8, 20), ellipse(22, 49, 1.1, 0.8, 8, -20), ellipse(29, 58.5, 0.9, 0.7, 8))]
    return S("a chisel cutting a star", "Saq'aru, the shaper", (100, 100), [star, blade, handle] + chips)


# 03-010 an amphora spilling wheat and coins: prosperity, plenty; Thuba'i. The wine amphora of
# 14-003 tipped over to the right: rim, narrow neck, the two loop handles from neck to shoulder,
# the broad shoulder tapering to the knob foot. From its mouth fall two ears of wheat and a run
# of coins. b: the quick cut, the shoulder lines, the grains' midlines and the coins' holes dropped.
AMPHORA = ("-5,-24c 5,-24c 14,-21 20,-12 20,0 16,14 9,30 2,43c -2,43c -9,30 -16,14 -20,0 -20,-12 -14,-21")


def wheat_ear(x, y, ang, s=1.0, quick=False):
    """An ear of wheat on a short stalk: the stalk's foot at (x, y), the ear pointing along ang
    (0 is up), its grains in pairs climbing to a single tip grain, the awns short."""
    f = lambda spec: T(spec, x, y, ang, s)
    out = [part(band(f("0,0 0,-10"), 2.0 * s, 2.0 * s))]
    for k in range(4 if not quick else 3):
        yy = -12.5 - k * 4.6
        for side in (-1, 1):
            out.append(part(f(ellipse(side * 2.2, yy, 2.3, 3.3, 14, side * 22))))
    tip = -12.5 - (4 if not quick else 3) * 4.6 + 1.0
    out.append(part(f(ellipse(0, tip, 1.9, 3.2, 14))))
    out.append(part(None, detail=[(f(f"0,{tip - 3.4} 0,{tip - 8}"), False)] + ([] if quick else
               [(f(f"-1.6,{tip - 2.6} -3.6,{tip - 7}"), False), (f(f"1.6,{tip - 2.6} 3.6,{tip - 7}"), False)])))
    return out


def s010(v, q):
    cx, cy, ang, s = 36, 33, 116, 0.78
    f = lambda spec: T(spec, cx, cy, ang, s)
    body = part(f(AMPHORA), detail=[] if q else [(f("-19,-10 0,-7.6 19,-10"), False), (f("-19.8,-5 0,-2.6 19.8,-5"), False)])
    neck = part(f("-5,-41c 5,-41c 5,-23c -5,-23c"))
    rim = part(f("-8,-46c 8,-46c 8,-40.5c -8,-40.5c"))
    toe = part(f("-2.6,42c 2.6,42c 2.6,47.5c -2.6,47.5c"))
    hl = part(band(f("-4,-36 -13,-37.5 -19.5,-31 -17.5,-20"), 3.4 * s, 3.4 * s))
    hr = part(band(f("4,-36 13,-37.5 19.5,-31 17.5,-20"), 3.4 * s, 3.4 * s))
    # the handle on the far side (above, as it lies) is behind the body; the near one in front
    out = [hl, toe, body, neck, rim, hr]
    out += wheat_ear(72, 56, 128, 1.0, q) + wheat_ear(67, 59, 166, 1.0, q)
    for x, y in ((56, 74), (52, 88), (64, 95), (92, 88)):
        out.append(part(circle(x, y, 3.6, 14), detail=[] if q else [(circle(x, y, 1.2, 8), True)]))
    return S("an amphora spilling wheat and coins", "Thuba'i, plenty", (100, 100), out)

# 03-013 a jackal's head within a crescent: decay, the passage of the body; Hezmu'iri.
def s013(v, q):
    cres = part("12,40c 15,62 30,82 50,89 70,82 85,62 88,40c 80,58 66,72 50,77 34,72 20,58")
    far_ear = part("35,42c 35,19c 43,37c")
    head = part("38,76c 36,62 37,50 40,40 43,12c 49,31 54,36 60,39 72,44 81,48.5 87,51c 83,55 74,56.5 64,57.5 "
                "57,62 56,70 57,76c",
                detail=[] if q else [op("44,26 46,34"), op("70,52 82,53"), op("47,62 50,70 50,76")],
                solid=[ellipse(57, 44.5, 1.5, 1.1, 8, 20)])
    eye = [] if q else [part(None, detail=[op("53,45.5c 57,42.4 61,44.6c 57,46.6", True)])]
    return S("a jackal's head within a crescent", "Hezmu'iri", (100, 100), [cres, far_ear, head] + eye)


# 03-016 a double-walled bastion over a cataract: war, the fortress; Qeztu.
def merlons(x0, x1, y, n, w=4.4, h=4.4):
    out = []
    step = (x1 - x0 - w) / (n - 1)
    for k in range(n):
        x = x0 + k * step
        out.append(part(f"{x},{y}c {x + w},{y}c {x + w},{y - h}c {x},{y - h}c"))
    return out


def s016(v, q):
    inner = part("28,40c 72,40c 70,14c 30,14c")
    outer = part("10,62c 90,62c 86,34c 14,34c",
                 detail=[op("44,62c 44,52 50,48 56,52 56,62c")] + ([] if q else [op("12,48c 88,48c")]))
    m_in = merlons(30, 70, 14, 5, 5.0, 5.0)
    m_out = merlons(14, 86, 34, 7 if not q else 5, 5.0, 4.6)
    rocks = [part(ellipse(22, 76, 12, 6.4, 14)), part(ellipse(50, 79, 11, 6.0, 14)), part(ellipse(77, 75, 12, 6.6, 14))]
    if not q:
        rocks[0]["detail"] = [op("16,74 22,71 27,74")]
        rocks[2]["detail"] = [op("72,73 78,70 83,73")]
    water = part(None, detail=[ripple(6, 94, 89, 1.8, 8)] + ([] if q else [ripple(14, 86, 96, 1.6, 6),
                                                                          op("36,70 36,80"), op("64,70 64,80")]))
    return S("a double-walled bastion over a cataract", "Qeztu, the fortress", (100, 100),
             m_in + [inner] + m_out + [outer] + rocks + [water])


# 03-020 a river between banks with a jaw above: the river's own god; Igelnaru.
def s020(v, q):
    top = part("6,58c 94,58c 94,62.5c 6,62.5c", detail=[] if q else [op("20,58 18,53"), op("50,58 48,53"), op("80,58 78,53")])
    bot = part("6,89c 94,89c 94,93.5c 6,93.5c", detail=[] if q else [op("20,93.5 18,98"), op("50,93.5 48,98"), op("80,93.5 78,98")])
    cur = part(band("8,75 22,69 36,81 50,69 64,81 78,69 92,75", 4.0, 4.0, "butt", "butt", step=1.5))
    upper = part("14,40c 30,35 52,29 76,24 90,23c 88,27 74,32 52,37 30,42 16,44c",
                 solid=[ellipse(30, 36, 1.4, 1.1, 8)], detail=[] if q else [op("33,33.5c 30,31.6 27,34c", False)])
    lower = part("16,44c 32,46 54,48 78,50 88,53c 76,55 54,54 32,52 14,48c")
    teeth = []
    for k, x in enumerate(range(40, 86, 9 if not q else 12)):
        yt = 37 - (x - 40) * 0.25
        teeth.append(part(f"{x - 2},{yt}c {x + 2},{yt - 1}c {x + 0.6},{yt + 4.2}c"))
        yb = 48.5 + (x - 40) * 0.04
        teeth.append(part(f"{x + 1},{yb}c {x + 5},{yb + 0.2}c {x + 3.4},{yb - 4}c"))
    return S("a river between banks with a jaw above", "Igelnaru", (100, 100), [top, bot, cur] + teeth + [lower, upper])


# 03-021 Algit's emblem (owner-approved): a ring of inward teeth closed round a cut cord. The cord is the
# account's tie; cut, it closes nothing, and what is short is taken.
def s021(v, q):
    n = 10 if not q else 8
    cx, cy = 50, 52
    outer = circle(cx, cy, 42, 32)
    inner = []
    for k in range(2 * n):
        a = math.radians(-90 + 180.0 * k / n)
        r = 34 if k % 2 == 0 else 24
        inner.append((cx + r * math.cos(a), cy + r * math.sin(a), True))
    ring = part(outer, show=[(outer, True), (inner, True)])
    left = part(band("34,70 40,62 46,56", 4.6, 4.6, "butt", "butt"))
    right = part(band("54,48 60,42 66,34", 4.6, 4.6, "butt", "butt"))
    knot = part(ellipse(33, 71.5, 3.8, 3.4, 10, -45), solid=[ellipse(33, 71.5, 3.8, 3.4, 10, -45)])
    fray = [] if q else [part(None, detail=[op("46.5,53.6 49.8,53.2"), op("48,56.6 49,59.4"),
                                            op("53.5,50.4 50.2,50.8"), op("52,47.4 51,44.6")])]
    return S("a ring of teeth round a cut cord", "Algit, the Devourer", (100, 100),
             [ring, left, right, knot] + fray, value="l-g-t", note="owner-approved emblem: the account left open is taken")


# 03-022 a pole with a streamer of cloth: a god's standard, a house of a god.
def s022(v, q):
    pole = part("30,12c 34,12c 34,93c 30,93c")
    foot = part("22,93c 42,93c 42,97c 22,97c")
    knob = part(circle(32, 9, 4.0, 12), solid=[] if q else [circle(32, 9, 1.5, 8)])
    tie = part("29.4,14.5c 35,14.5c 35,18.5c 29.4,18.5c", solid=[] if q else ["29.4,14.5c 35,14.5c 35,18.5c 29.4,18.5c"])
    streamer = part("34,15c 48,12 62,20 76,17 92,22c 84,27.5c 92,34c 76,32 62,36 48,28 34,26c",
                    detail=[] if q else [op("38,21 50,19 62,27 76,25 86,28")])
    return S("a pole with a streamer of cloth", "a god's standard", (100, 100), [streamer, pole, foot, tie, knob])


# 03-023 an open palm held above a bowed head: bless, sanction.
def s023(v, q):
    parts = head_kit(0.0, 3.4, "wig", q, 40.0)
    neck = part(limb([C(-0.1, 0.8), C(-0.8, -1.6)], [1.2 * U, 1.3 * U], "butt", "butt"))
    sh = part(CP("-3.2,-3.0c -3.0,-2.0 -2.2,-1.3 -0.8,-1.1 0.6,-1.3 1.4,-2.0 1.6,-3.0c"),
              show=[(CP("-3.2,-3.0c -3.0,-2.0 -2.2,-1.3 -0.8,-1.1 0.6,-1.3 1.4,-2.0 1.6,-3.0c"), False)])
    arm = part(limb([C(-5.4, 4.0), C(-1.2, 4.3)], [0.85 * U, 0.68 * U], "butt", "butt"))
    hnd = hand_kit(*C(-1.2, 4.3), 6, 0.68 * U, "raised", True, q)
    box, ps = fit_figure([arm, neck, sh] + parts + [hnd], 9.0, ground=False)
    return S("an open palm held above a bowed head", "bless, sanction", box, ps)


# 03-024 a long-necked bird's head turned down within a half-ring: omen, auspice.
def s024(v, q):
    arch = part("8,92c 8,48 26,16 50,12 74,16 92,48 92,92c 84,92c 84,52 70,24 50,20 30,24 16,52 16,92c")
    neck = part(band("34,94 32,74 36,56 46,44 58,42 66,48", 6.2, 4.6, "butt", "butt", step=2.0))
    head = part(ellipse(66, 52, 6.0, 7.4, 16, -20),
                detail=[] if q else [op("62,47 64,44 68,44")], solid=[circle(67.4, 50.6, 1.2, 8)])
    beak = part("63,57c 69,57.6c 66.8,84c")
    return S("a long-necked bird's head turned down within a half-ring", "omen, auspice", (100, 100),
             [arch, neck, beak, head])


# 03-026 a loaf cut in four: divide the take, share.
def s026(v, q):
    out = []
    cx, cy, r, g = 50, 54, 36, 2.6
    for k in range(4):
        a0 = math.radians(90 * k)
        mx, my = math.cos(a0 + math.pi / 4), math.sin(a0 + math.pi / 4)
        ox, oy = cx + mx * g, cy + my * g
        pts = [(ox, oy, True)]
        for j in range(9):
            a = a0 + math.radians(4 + 82 * j / 8)
            pts.append((ox + r * math.cos(a), oy + r * math.sin(a), j in (0, 8)))
        det = []
        if not q:
            for t in (0.45, 0.72):
                a = a0 + math.pi / 4
                det.append(op([(ox + r * t * math.cos(a - 0.35), oy + r * t * math.sin(a - 0.35), False),
                               (ox + r * t * math.cos(a + 0.35), oy + r * t * math.sin(a + 0.35), False)]))
        out.append(part(pts, detail=det))
    return S("a loaf cut in four", "share the take", (100, 100), out)


# 03-027 an open hand giving a small spirit-flame to the river: commend a spirit; Igelnaru.
def s027(v, q):
    arm = part(band("2,46 20,46 36,48", 9.0, 7.0, "butt", "butt"))
    hnd = hand_kit(36, 48, 8, 7.0, "up", False, q)
    fl = flame(56, 43, 22, 13, q)
    water = part(None, detail=[ripple(10, 90, 72, 2.2, 7), ripple(18, 82, 81, 2.2, 6)] + ([] if q else [ripple(26, 74, 90, 2.0, 5)]))
    drops = []
    return S("an open hand giving a small spirit-flame to the river", "commend a spirit", (100, 100),
             [arm, hnd, fl, water] + drops)


# 03-028 bird in flight over a ripple: augury, the reading of birds and water.
def s028(v, q):
    far_wing = part("46,44c 40,30 42,16 50,6c 54,18 58,30 56,42c")
    body = part("16,48c 26,44 40,42 56,42 68,40 76,38 82,40 90,44c 82,46 74,47 66,52 54,56 38,56 26,54",
                detail=[] if q else [op("30,52 46,52 60,50")], solid=[circle(80, 41.6, 1.3, 8)])
    tail = part("17,48c 6,40c 10,49c 5,57c 18,53c")
    near_wing = part("50,44c 54,30 64,16 78,8c 76,22 70,34 62,46c",
                     detail=[] if q else [op("56,40 62,28 70,18"), op("60,44 66,32 73,24")])
    water = part(None, detail=[ripple(8, 92, 80, 2.4, 7)] + ([] if q else [ripple(20, 80, 89, 2.0, 5)]))
    return S("bird in flight over a ripple", "augury", (100, 100), [far_wing, tail, body, near_wing, water])


# 03-029 a hand of power within a ring: the arcane order (Gethunu).
def s029(v, q):
    ring = part(circle(50, 52, 45, 32), show=[(circle(50, 52, 45, 32), True), (circle(50, 52, 39, 32), True)])
    f = lambda x, y: (x * 0.62 + 31.4, y * 0.62 + 18)
    hand = moved([part(PALM_SIL)], f)
    dot = part(circle(50.5, 64, 2.6, 10), solid=[circle(50.5, 64, 2.6, 10)])
    return S("a hand of power within a ring", "Gethunu, the arcane order", (100, 100), [ring] + hand + [dot], value="g-th-n")


# 03-012 a sleeper's headrest whose cradle is the crescent, a vigil-star above: dream, the
# night vision; Nehle'at. The owner-approved emblem.
def s012(v, q):
    foot = part("22,90c 78,90c 74,96c 26,96c")
    col = part("43,90c 57,90c 55,72 56,58c 44,58c 45,72",
               detail=[] if q else [op("44.6,80c 55.4,80c"), op("44.2,66c 55.8,66c")])
    cres = part("10,30c 16,48 32,58 50,60 68,58 84,48 90,30c 80,42 66,48 50,49 34,48 20,42")
    star = [] if q else [part(star_pts(50, 22, 7, 2.8, 4, -90), solid=[star_pts(50, 22, 7, 2.8, 4, -90)])]
    return S("a headrest whose cradle is the crescent", "Nehle'at, the vigil", (100, 100),
             [foot, col, cres] + star, note="owner-approved emblem of Nehle'at")


def _contours_of(path):
    """The straight-edged contours of a pathops path, as point lists."""
    out, cur = [], []
    for verb, seg in path.segments:
        if verb == "moveTo":
            cur = [seg[0]]
        elif verb == "lineTo":
            cur.append(seg[0])
        elif verb == "closePath":
            if len(cur) > 2:
                out.append(cur)
            cur = []
    return out


def snake_head(x, y, ang, s=1.0, eye=True):
    """A serpent's head at the end of its body (x, y), pointing along ang: a blunt wedge with
    its eye."""
    hd = T("-1.0,-2.6c 4,-3.4 8.5,-2.6 10.5,-0.6 9.5,1.6 5,2.6 -1.0,2.6c", x, y, ang, s)
    ex, ey = T("5.6,-1.0", x, y, ang, s)[0][:2]
    return part(hd, solid=[circle(ex, ey, 0.85 * s, 8)] if eye else [])


# 03-009 a lotus with a river-snake wound about the stem: renewal; Uzn'era. Her canon symbol, a
# blooming lotus intertwined with a serpent: the lotus open on its stem, a leaf at the foot,
# the river-snake wound up the stem and its head raised beside the flower.
def s009(v, q):
    axis = "50,97 50,36"
    stem = part(band(axis, 3.6, 3.0))
    leaf = part("48,90c 36,92 22,88 12,80c 26,78 40,82 48,86c", detail=[] if q else [op("46,88 32,85 16,81")])
    snake = "36,95 50,90 64,84 62,74 50,68 38,62 40,52 50,48 62,44 72,36 78,30"
    behind, front, _ = weave(snake, 4.2, axis, first_front=True)
    tail_pts = band("36,95 31,96.5 27,96", 4.2, 0.4, "butt", "point")
    tail = part(tail_pts, show=[(tail_pts, False)])
    head = snake_head(78, 30, -40, 1.25, eye=True)
    sepal = part("40,38c 60,38c 56,44 50,46 44,44")
    mid = part("50,38c 44,28 45,14 50,4c 55,14 56,28", detail=[] if q else [op("50,34 50,12")])
    left = part("48,38c 36,34 28,24 26,12c 36,16 44,26")
    right = part("52,38c 64,34 72,24 74,12c 64,16 56,26")
    return S("a lotus with a river-snake wound about the stem", "Uzn'era, renewal", (100, 100),
             [leaf] + behind + [stem] + front + [tail, head, left, right, mid, sepal])


# 03-011 .b Chaq'ur: the quick cut of the pilot's serpent and bolt.
def s011b():
    return dict(quick_cut(sign_chaqur()), key="chaqur_b")


# 03-014 a falcon in flight above a compass rose: the traveller's sight; Gewa'atis. His canon
# symbol: the falcon soaring, hooked beak and cheek-stripe, wings raised; below it a plain
# eight-pointed rose of straight points, the four quarters long and the four between short.
def s014(v, q):
    far_wing = part("44,32c 38,20 42,10 50,2c 54,14 58,24 57,31c")
    body = part("14,36c 26,32 42,30 58,30 68,28 74,24 80,21 86,22 89,25 91,29c 88,28.6c 87,31 83,32 76,34 66,38 54,42 38,42 24,40",
                detail=[] if q else [op("30,38 46,38 60,36")], solid=[circle(83.4, 26.4, 1.2, 8)])
    cheek = [] if q else [part("82.2,28.4c 84.6,28.4c 83.6,32.6c", solid=["82.2,28.4c 84.6,28.4c 83.6,32.6c"], knock=False)]
    tail = part("16,35c 3,31c 1,38c 3,45c 16,40c", detail=[] if q else [op("4,38 15,37.6")])
    near_wing = part("50,34c 54,22 66,10 86,4c 82,14 74,26 64,36c",
                     detail=[] if q else [op("56,32 63,22 72,13"), op("60,35 67,26 77,16")])
    cx, cy = 50, 74
    long_ = star_pts(cx, cy, 24, 5.2, 4, -90)
    short = star_pts(cx, cy, 14, 4.0, 4, -45)
    rose = [part(short), part(long_, detail=[] if q else [op(f"{cx},{cy - 22} {cx},{cy + 22}"), op(f"{cx - 22},{cy} {cx + 22},{cy}")])]
    hub = part(circle(cx, cy, 2.6, 10), solid=[circle(cx, cy, 2.6, 10)])
    return S("a falcon in flight above a compass rose", "Gewa'atis, the guide", (100, 100),
             rose + [hub, far_wing, tail, body] + cheek + [near_wing])


# 03-015 a serpent coiled about a shattered star: chaos, the devourer of the sun; Azu'athis. His
# canon symbol: the coiled serpent, its body solid dark, round a star split in two along a
# jagged break, the forward half knocked askew and shards flying from it.
def s015(v, q):
    import pathops

    def poly(pts):
        pa = pathops.Path()
        pa.moveTo(*pts[0][:2])
        for p_ in pts[1:]:
            pa.lineTo(*p_[:2])
        pa.close()
        return pa

    crack = [(49, 0), (52, 30), (46, 42), (54, 54), (45, 66), (50, 100)]
    halves = []
    for side, (dx, dy, rot) in ((-1, (0.0, 0.0, 0.0)), (1, (3.4, 1.6, 5.0))):
        edge = [(-10, 0), *crack, (-10, 100)] if side < 0 else [(110, 0), *crack, (110, 100)]
        res = pathops.op(poly(star_pts(50, 54, 30, 12)), poly(edge), pathops.PathOp.INTERSECTION)
        for c in _contours_of(res):
            r = math.radians(rot)
            pts = [(50 + (x - 50) * math.cos(r) - (y - 54) * math.sin(r) + dx, 54 + (x - 50) * math.sin(r) + (y - 54) * math.cos(r) + dy, True) for x, y in c]
            halves.append(part(pts))
    star = halves[0]
    gap = halves[1] if len(halves) > 1 else part(None)
    shards = [part("70,22c 76,18c 74,26c")] + ([] if q else [part("78,30c 84,28c 80,34c")])
    body = band("82,88 62,95 38,93 18,80 8,58 12,34 28,15 50,7 70,10 84,17", 1.2, 6.4, "point", "butt", step=2.0)
    snake = part(body, solid=[body])
    head = snake_head(84, 17, 22, 1.25)
    return S("a serpent coiled about a shattered star", "Azu'athis, the devourer", (100, 100), [star, gap] + shards + [snake, head])


# 03-017 a seed-sheaf on a caravan staff: harvest and the road; Pelgun. The caravan-leader's
# staff, shod and banded, with a sheaf of grain bound at its head: a caravan is a seed carried
# out and a harvest brought home.
def s017(v, q):
    staff = rod((0, 0), (0, 13.0), 0.7, "butt", "butt")
    shoe = part(CP("-0.5,0c 0.5,0c 0,-1.2c"))
    bands = [] if q else [part(CP(f"-0.5,{y}c 0.5,{y}c 0.5,{y + 0.5}c -0.5,{y + 0.5}c"), solid=[CP(f"-0.5,{y}c 0.5,{y}c 0.5,{y + 0.5}c -0.5,{y + 0.5}c")]) for y in (5.0, 6.0)]
    sheaf = sheaf_kit(0, 15.4, 0, 2.4, q, ears=True)
    box, parts = fit_box([staff, shoe] + bands + sheaf, 60, 100)
    return S("a seed-sheaf on a caravan staff", "Pelgun, harvest and road", box, parts)


# 03-018 a throwing-stick above a track: the hunter's conduct; Linhur. The flat bent throwing
# stick of the fowler and the hare-hunter, banded at its grip, over the slotted prints of a
# beast's track on the ground.
def s018(v, q):
    stick = part("6,34c 30,22 48,16 52,16c 56,18 76,26 96,40c 93,45c 74,32 56,24 51,23c 46,23 30,30 9,40c",
                 detail=[] if q else [op("16,31.5 18,36.5"), op("21,29 23,34")])
    ground = part("4,84c 96,84c 96,88c 4,88c")
    prints = []
    for k, x in enumerate((20, 46, 72)):
        y = 70 if k % 2 == 0 else 62
        for dx in (-3.2, 3.2):
            sl = f"{x + dx - 2.2},{y - 6}c {x + dx + 2.2},{y - 6}c {x + dx + 1.8},{y + 6}c {x + dx},{y + 7}c {x + dx - 1.8},{y + 6}c"
            prints.append(part(sl, solid=[sl] if not q else []))
    return S("a throwing-stick above a track", "Linhur, the hunter's conduct", (100, 92), [stick, ground] + prints)


# 03-019 a single arrowhead in a ring: the clean kill; Linkur. A bronze leaf-shaped arrowhead
# with its socket, point to the right, set within a ring.
def s019(v, q):
    ring = part(circle(50, 50, 45, 32), show=[(circle(50, 50, 45, 32), True), (circle(50, 50, 39, 32), True)])
    head = part("26,50c 30,36c 40,43c 86,50c 40,57c 30,64c", detail=[] if q else [op("34,50c 78,50c")])
    socket = part("12,46c 26,46c 26,54c 12,54c", detail=[] if q else [op("17,46c 17,54c")])
    return S("a single arrowhead in a ring", "Linkur, the clean kill", (100, 100), [ring, socket, head])


# 03-030 a black hawk over a tomb door: silent passage, the guide of souls; Weth'ur. His canon
# symbol, the black hawk with gold-tipped wings, shown as his own and not as Gewa'atis's falcon:
# seen from below with the wings spread level, the body, tail and inner wings solid black and
# the long outer flight feathers left open (the gold tips), the head turned in profile to the
# right; beneath it the door of a tomb, which he keeps, its doorway dark. b: the quick cut, three
# flight feathers a wing and the door's inner frame dropped.
def _hawk_wing(q):
    """The right wing, spread: the solid inner wing and its open flight feathers."""
    inner = "53,25c 62,20.6 74,18.6 84,19.4 86,24 84,29.4 78,31 72,35 64,37.4 57,40c"
    out = [part(inner, solid=[inner])]
    tips = ((82, 21.2, 98.4, 19.6), (82.6, 24.6, 98.6, 25.4), (82, 27.8, 97, 31), (79.6, 30.6, 93.6, 36.4))
    if q:
        tips = tips[:1] + tips[2:]
    for x0, y0, x1, y1 in tips:
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        out.append(part(band(f"{x0},{y0} {mx},{my - 0.6} {x1},{y1}", 5.2, 3.0, "butt", "round", step=1.0)))
    return out


def s030(v, q):
    door = part("31,67c 69,67c 69,98c 31,98c",
                show=[(parse("31,98c 31,67c 69,67c 69,98c"), False)] + ([] if q else [(parse("35,98c 35,71c 65,71c 65,98c"), False)]))
    dark = "40,98c 40,76c 60,76c 60,98c"
    opening = part(dark, solid=[dark])
    lintel = part("26,62c 74,62c 74,67c 26,67c")
    gnd = part(None, detail=[op("18,98 82,98")])
    right = _hawk_wing(q)
    left = mirror_x(right, 50)
    tail = "45,45c 55,45c 60,54c 50,55.6 40,54c"
    body = "44,26 50,20 56,26 57,36 54,46 50,48 46,46 43,36"
    head = "45,25c 43.4,15 47.6,8.6 53.4,8 58,9.8 60.6,12.6 64,14.4c 62.8,18 59.4,17.2 57.2,19.4 55.6,25c"
    out = [door, opening, lintel, gnd] + right + left
    out.append(part(tail, solid=[tail]))
    out.append(part(body, solid=[body]))
    out.append(part(head, solid=[head]))
    eye = circle(54.6, 13.2, 2.4, 12)
    out.append(part(eye, show=[]))
    out.append(part(circle(55, 13.2, 1.1, 8), solid=[circle(55, 13.2, 1.1, 8)], knock=False))
    return S("a black hawk over a tomb door", "Weth'ur, the guide of souls", (100, 100), out)


def two(fn):
    return {"a": lambda: fn("a", False), "b": lambda: fn("b", True)}


SIGNS = {
    "03-011.a": sign_chaqur,
    "03-011.b": s011b,
}
for _id, _fn in (("003", s003), ("004", s004), ("005", s005), ("006", s006), ("007", s007), ("008", s008),
                 ("010", s010), ("012", s012), ("013", s013), ("016", s016), ("020", s020), ("021", s021),
                 ("022", s022), ("023", s023), ("024", s024), ("026", s026), ("027", s027), ("028", s028),
                 ("029", s029), ("009", s009), ("014", s014), ("015", s015), ("017", s017), ("018", s018),
                 ("019", s019), ("030", s030)):
    for _v, _f in two(_fn).items():
        SIGNS[f"03-{_id}.{_v}"] = _f
for _v, _q in (("a", False), ("b", True), ("c", False)):
    SIGNS[f"03-001.{_v}"] = (lambda v=_v, q=_q: s001(v, q))


# == signs 2 ========================================================================================


# 03-025 a low stand with a flat top: stand; with the hand over it, set, place. A flat slab on two
# short square legs over a footing line, nothing on it.
def s025(v, q):
    slab = part("6,10c 94,10c 94,17c 6,17c", detail=[] if q else [op("10,13.5c 90,13.5c")])
    legs = [part("15,17c 25,17c 25,32c 15,32c"), part("75,17c 85,17c 85,32c 75,32c")]
    foot = part("2,32c 98,32c 98,36c 2,36c")
    return S("a low stand with a flat top", "stand; set, place", (100, 38), legs + [slab, foot])


for _id, _fn in (("025", s025),):
    for _v, _f in two(_fn).items():
        SIGNS[f"03-{_id}.{_v}"] = _f


# == signs 3 ========================================================================================

from g01 import register  # noqa: E402


# 03-002 seated goddess (Khelathi): goddess. On the plain block seat of 03-001, in the sheath
# dress to the ankle, the god's long wig bound with a fillet; the near hand closed on her knee,
# the far hand flat on it. No beard: the beard is the god's. c: the near hand raised, palm out,
# in blessing.
def s002(v, q):
    from g02 import W_CHAIR_DRESS
    p = dict(neck=(0.2, 12.9), waist=(0.0, 9.0), head=(0.4, 16.6), hair="woman",
             near_leg=[(0.4, 6.6), (4.3, 6.4), (4.4, 0.95)], far_leg=[(-0.2, 6.6), (3.7, 6.5), (3.8, 0.95)],
             kilt_spec=W_CHAIR_DRESS, kilt_detail=["0.15,9.4c 0.5,12.9c"],
             near_arm=[(1.7, 9.7), (3.0, 7.95)], near_hand=("fist", 4),
             far_arm=[(1.1, 9.8), (2.5, 8.05)], far_hand=("hang", 4), back=tint(god_seat(q), "gold"))
    if v == "c":
        p = pose(p, near_arm=[(3.0, 10.4), (3.8, 12.6)], near_hand=("raised", -80))
    band_ = tint(part(CP("-1.25,16.05c 1.25,16.05c 1.2,15.65c -1.3,15.65c")), "gold")
    p["front"] = [band_]
    parts = figure(p, q)
    for pt in parts:
        if pt.get("paint") == "hair":
            pt["paint"] = "faience"
    box, parts = fit_figure(parts, 17.5)
    return sign("seated goddess", "goddess", 3, box, parts)


register(SIGNS, "03", [("002", s002, 3)])

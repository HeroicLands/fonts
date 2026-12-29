# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 8: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _local, _unit  # noqa: F401


def sign_umbel():
    # A drooping umbel under a flat cap: the filaments spring from the stem's head beneath the
    # cap and fall away on both sides; two bracts at the stem's foot.
    stem = part(band("25,26 25,60 25,96", 3.4, 4.2))
    bracts = [part("23.5,96c 18,92 12,90 8,91c 13,86 20,86 23.5,88c"), part("26.5,96c 32,92 38,90 42,91c 37,86 30,86 26.5,88c")]
    strands = []
    for sx, sy, ex, ey in ((12, 25, 3, 52), (17, 25, 10, 57), (22, 25, 18, 60)):
        for flip in (False, True):
            X = (lambda v: 50 - v) if flip else (lambda v: v)
            mx, my = (sx + ex) / 2 - 3, (sy + ey) / 2 - 6
            pts = band(f"{X(sx)},{sy} {X(mx)},{my} {X(ex)},{ey}", 3.4, 0.6, "butt", "point")
            strands.append(part(pts))
    cap = part("8,19c 42,19c 43,25.5c 7,25.5c")
    return sign("umbel", "the papyrus umbel", 8, (50, 100), strands + [stem] + bracts + [cap], value="sh", note="ancestor of Qalezu sh")


def sign_anlagh():
    # A grain sprout rising from the silt: two leaves and a closed ear.
    stem = part(band("25,88 25.5,60 26,36", 3.2, 2.6))
    left = part("25,66 18,58 10,48 6,40c 14,44 21,52 25.5,60", detail=[op("24,63 15,52 8,43")])
    right = part("26,56 33,48 40,38 45,30c 37,34 30,42 25.5,50", detail=[op("26,53 35,42 43,33")])
    ear_ = part("26,8c 30,14 31,22 30,30 26,37c 22,30 21,22 22,14", detail=[op("26,12 26,34"), op("26,18 29,15"), op("26,18 23,15"), op("26,25 29.5,22"), op("26,25 22.5,22")])
    silt = part("3,96c 8,90 16,86 25,85 34,86 42,90 47,96c", detail=[op("12,92 20,90.5"), op("30,90.5 38,92")])
    return sign("anlagh", "anlagh, life", 8, (50, 100), [stem, left, right, ear_, silt], value="n-l-gh",
                note="the sprout from the black silt")


def S(key, name, box, parts, value=None, note=""):
    return sign(key, name, 8, box, parts, value=value, note=note)


# 08-001 .b: the umbel's quick cut, two filaments a side and no bracts.
def umbel_quick():
    stem = part(band("25,26 25,60 25,96", 3.4, 4.2))
    strands = []
    for sx, sy, ex, ey in ((13, 25, 5, 54), (21, 25, 16, 60)):
        for flip in (False, True):
            X = (lambda v: 50 - v) if flip else (lambda v: v)
            mx, my = (sx + ex) / 2 - 3, (sy + ey) / 2 - 6
            strands.append(part(band(f"{X(sx)},{sy} {X(mx)},{my} {X(ex)},{ey}", 3.6, 0.6, "butt", "point")))
    cap = part("8,19c 42,19c 43,25.5c 7,25.5c")
    return sign("umbel", "the papyrus umbel", 8, (50, 100), strands + [stem, cap], value="sh", note="ancestor of Qalezu sh")


def anlagh_quick():
    return quick_cut(sign_anlagh())


def ear_grains(x, y0, y1, w, n, ang=0.0, quick=False):
    """An ear as paired grains climbing a rachis from y0 (foot) to y1 (tip), the ear w wide."""
    out = []
    L = y0 - y1
    for k in range(n):
        t = k / n
        yy = y0 - L * t
        gw = w * (1 - 0.35 * t) / 2
        gh = L / n * 1.7
        for side in (-1, 1):
            cx = x + side * gw * 0.55
            out.append(part(ellipse(cx, yy - gh * 0.45, gw * 0.62, gh * 0.55, 12, side * 22)))
    tip = part(ellipse(x, y1 + L / n * 0.2, w * 0.24, L / n * 0.9, 12))
    return out + [tip]


# 08-006 ear of barley: barley. A straight stem with one leaf; the ear upright, its grains in
# pairs, and from each grain a long awn rising: the beard is the barley.
def s006(v, q):
    stem = part(band("25,98 25,70 25,52", 3.2, 2.6))
    leaf = part("25,82 19,74 12,62 9,54c 16,60 22,68 25.6,74", detail=[] if q else [op("24,79 16,68 11,58")])
    n = 5 if not q else 4
    ear = ear_grains(25, 54, 24, 15, n, quick=q)
    awns = []
    L = 30
    for k in range(n):
        yy = 54 - L * k / n - L / n * 1.2
        gw = 15 * (1 - 0.35 * k / n) / 2
        for side in (-1, 1):
            x0 = 25 + side * gw * 0.9
            ex, ey = 25 + side * (16 - k * 2.6), 2 + k * 1.2
            mx, my = x0 + (ex - x0) * 0.55 + side * 1.2, yy + (ey - yy) * 0.55
            awns.append(op(f"{x0},{yy} {mx},{my} {ex},{ey}"))
    awns.append(op("25,22 25,1"))
    aw = part(None, detail=awns)
    return S("ear of barley", "barley", (50, 100), [aw, stem, leaf] + ear)


# 08-007 ear of emmer wheat: wheat, grain. A thick flattened ear nodding over to the right
# on a curved stem, its spikelets as chevrons, the awns short.
def s007(v, q):
    stem = part(band("20,98 20,72 22,52 26,40", 3.2, 2.6))
    leaf = part("20.4,76 26,68 33,58 38,52c 30,54 24,62 20,70", detail=[] if q else [op("21,73 30,62 36,54")])
    spec = "26,42 27,30 31,19 37,11 42,7"
    ear = part(band(spec, 12.0, 4.6, "round", "round", step=1.5))
    det = []
    sm = centre(spec, 1.0)
    for t in ((0.1, 0.25, 0.4, 0.55, 0.7, 0.85) if not q else ()):
        p, d, f = min(sm, key=lambda e: abs(e[2] - t))
        ux, uy = _unit(*d)
        nx, ny = -uy, ux
        w = (12.0 + (4.6 - 12.0) * t) / 2 * 0.8
        det.append(op([(p[0] + nx * w + ux * 2.4, p[1] + ny * w + uy * 2.4, False), (p[0], p[1], True),
                       (p[0] - nx * w + ux * 2.4, p[1] - ny * w + uy * 2.4, False)]))
    ear["detail"] = det
    awns = part(None, detail=[op("43,6 47,2"), op("41,6.5 42,1.5"), op("44,9 48.5,7")] if not q else [op("43,6 47,2")])
    return S("ear of emmer wheat", "wheat, grain", (50, 100), [stem, leaf, awns, ear])


# 08-008 sheaf of grain: sheaf, bundle. The harvesters' sheaf, stalks tied at the waist.
def s008(v, q):
    box, ps = fit_figure(sheaf_kit(0.0, 4.0, 0.0, 1.0, q), 7.6)
    return S("sheaf of grain", "sheaf, bundle", box, ps)


# 08-014 vine with grapes: vine, wine. A twisted stem rising and arching forward, a lobed
# leaf on its stalk, a hanging cluster of grapes and a curling tendril.
def s014(v, q):
    stem = part(band("16,98 18,80 14,62 18,44 30,32 46,28 56,30", 4.6, 2.8, "butt", "round", step=2.0))
    petiole = part(band("30,32 28,26", 1.8, 1.6))
    leaf = part("28,27c 22,26 15,24 13,18 17,15 14,10 19,7 24,9 26,3 31,4 34,9 39,7 43,11 40,16 43,21 37,24c",
                detail=[] if q else [op("28,26 27,14"), op("28,24 18,15"), op("28.5,24 38,13")])
    grapes = []
    rows = [(3, 44), (3, 51.5), (2, 59), (1, 66)] if not q else [(3, 45), (2, 53), (1, 61)]
    for n, yy in rows:
        for k in range(n):
            gx = 52 + (k - (n - 1) / 2) * 7.4
            grapes.append(part(circle(gx, yy, 4.1, 12)))
    stalk = part(band("52,30 52,35 52,40", 2.0, 1.6))
    tendril = [] if q else [part(None, detail=[op("56,30 61,27 64,22 62,17.5 58.5,18.5 59.5,22")])]
    return S("vine with grapes", "vine, wine", (70, 100), [stem, petiole, leaf, stalk] + grapes + tendril)


# 08-016 herb sprig: herb, remedy (legharu). The healer's sprig.
def s016(v, q):
    parts = herb_kit(0.0, 0.0, 0.0, 1.0, q)
    if q:
        parts = parts[:1] + parts[3:]
    box, ps = fit_figure(parts, 5.0)
    return S("herb sprig", "legharu, herb", box, ps, value="l-gh-r")


SIGNS = {
    "08-001.a": sign_umbel,
    "08-001.b": umbel_quick,
    "08-005.a": sign_anlagh,
    "08-005.b": anlagh_quick,
}
for _id, _fn in (("006", s006), ("007", s007), ("008", s008), ("014", s014), ("016", s016)):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"08-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 3 ========================================================================================

from g01 import register  # noqa: E402


def done(out, w, h, subject, gloss):
    box, out = fit_box(out, w, h)
    return S(subject, gloss, box, out)


def stem(x0, y0, x1, y1, w=2.6):
    return part(band(f"{x0},{y0} {(x0 + x1) / 2 + (x1 - x0) * 0.1},{(y0 + y1) / 2} {x1},{y1}", w, w * 0.8, "butt", "butt", step=2.0))


def fan(x, y, r, ang=-90.0, spread=70.0, q=False):
    """A papyrus head: a fan of filaments opening from the stem's top at (x, y)."""
    a0, a1 = math.radians(ang - spread / 2), math.radians(ang + spread / 2)
    pts = [(x, y, True)]
    for k in range(9):
        a = a0 + (a1 - a0) * k / 8
        pts.append((x + r * math.cos(a), y + r * math.sin(a), k in (0, 8)))
    det = [] if q else [op(f"{x},{y} {x + r * 0.85 * math.cos(a0 + (a1 - a0) * k / 4)},{y + r * 0.85 * math.sin(a0 + (a1 - a0) * k / 4)}") for k in (1, 2, 3)]
    return part(pts, detail=det)


# 08-002 papyrus plant, whole (Khelathi): papyrus, marsh. The clump growing from the marsh: three
# stems from one root, each crowned with its open fan of a head, the middle one tallest, and the
# sheath leaves at the foot. Not the single drooping umbel of 08-001.
def s802(v, q):
    out = [stem(50, 92, 50, 20), stem(46, 92, 24, 34), stem(54, 92, 76, 34)]
    out += [fan(50, 20, 16, -90, 80, q), fan(24, 34, 13, -115, 75, q), fan(76, 34, 13, -65, 75, q)]
    out += [part("38,94c 40,80 46,74 50,82 54,74 60,80 62,94c")]
    return done(tint(out, "plant"), 100, 100, "papyrus plant, whole", "papyrus, marsh")


# 08-003 single reed (Khelathi): reed. One tall reed straight up from the ground, a long leaf
# leaving it halfway and bending down, the feathery plume at the top.
def s803(v, q):
    out = [part(band("50,98 50,60 50,24", 3.0, 2.2, "butt", "butt"), detail=[] if q else [op("48.6,70 51.4,70"), op("48.6,44 51.4,44")]),
           part("51,60c 62,50 72,46 78,52 76,54 70,52 60,56 52,64c"),
           part("50,24c 44,16 44,6 50,2 56,6 58,14 52,24c", detail=[] if q else [op("50,22 50,6"), op("50,14 46,8"), op("50,14 55,8")])]
    return done(tint(out, "plant"), 40, 100, "single reed", "reed")


# 08-004 bundle of reeds tied (Khelathi): reed bundle, raft. Six reeds laid together upright, bound
# by two cords, their heads splaying out above the upper binding and their butts cut level.
def s804(v, q):
    out = []
    n = 6
    for k in range(n):
        x = 36 + k * 5.6
        top = 4 + abs(k - 2.5) * 3
        dx = (k - 2.5) * 3.6
        out.append(part(band(f"{x},96 {x},40 {x + dx},{top}", 4.2, 3.0, "butt", "round", step=2.0)))
    for y in (34, 74):
        cord = f"30,{y}c 70,{y}c 70,{y + 6}c 30,{y + 6}c"
        out.append(tint(part(cord, detail=[] if q else [op(f"{x},{y} {x + 3},{y + 6}") for x in range(34, 68, 6)]), "cord"))
    return done(tint(out[:n], "plant") + out[n:], 60, 100, "bundle of reeds tied", "reed bundle, raft")


# 08-009 flax stalk (Khelathi): flax, linen. A slender stalk with narrow leaves along it, branching
# at the top into short stems, each with a round seed boll.
def s809(v, q):
    out = [part(band("50,98 50,40 50,24", 2.0, 1.6, "butt", "butt"))]
    for y, sx in ((80, -1), (68, 1), (56, -1), (44, 1)):
        out.append(part(f"50,{y}c {50 + sx * 6},{y - 6} {50 + sx * 10},{y - 12}c {50 + sx * 4},{y - 7}"))
    for x, y in ((50, 8), (36, 14), (64, 14), (42, 22), (58, 22)):
        if (x, y) != (50, 8):
            out.append(part(band(f"50,26 {x},{y + 4}", 1.4, 1.2, "butt", "butt")))
        out.append(tint(part(circle(x, y, 4.0, 12), detail=[] if q else [op(f"{x},{y - 3} {x},{y + 3}")]), "cord"))
    return done(tint(out[:5], "plant") + out[5:], 60, 100, "flax stalk", "flax, linen")


# 08-010 date palm (Khelathi): date palm. The tall trunk ringed with the stumps of old fronds, the
# crown of long fronds arching out and down, a cluster of dates hanging under them.
def s810(v, q):
    trunk = tint(part("46,98c 54,98c 53,30c 47,30c",
                      detail=[] if q else [op(f"46.4,{y} 50,{y - 3} 53.6,{y}") for y in range(90, 34, -10)]), "wood")
    fronds = []
    for ang, L in ((-160, 34), (-130, 38), (-100, 30), (-80, 30), (-50, 38), (-20, 34)):
        a = math.radians(ang)
        ex, ey = 50 + L * math.cos(a), 28 + L * math.sin(a) + L * 0.55
        mx, my = 50 + L * 0.6 * math.cos(a), 28 + L * 0.6 * math.sin(a) - 4
        fronds.append(part(band(f"50,28 {mx},{my} {ex},{ey}", 5.0, 0.8, "butt", "point", step=1.0)))
    dates = tint(part("54,32c 62,32 64,40 60,46 54,44c", solid=[] if q else [circle(x, y, 1.4, 6) for x, y in ((57, 36), (60, 40), (56, 41))]), "red")
    return done([trunk, dates] + tint(fronds, "plant"), 100, 100, "date palm", "date palm")


# 08-011 fig tree (Khelathi): sycamore fig, shade. A short thick trunk forking low, under one broad
# rounded crown wider than it is tall, its edge lobed, figs in it.
def s811(v, q):
    trunk = tint(part("44,98c 56,98c 54,80 60,66c 54,64 50,72 46,64c 40,66 46,80"), "wood")
    crown = part("8,46 10,30 20,18 34,10 50,8 66,10 80,18 90,30 92,46 84,58 70,64 50,66 30,64 16,58",
                 detail=[] if q else [op("50,66 50,56 44,48"), op("50,56 58,50")],
                 solid=[] if q else [circle(x, y, 1.8, 8) for x, y in ((22, 40), (36, 24), (64, 22), (80, 38), (70, 52), (30, 54))])
    return done([trunk, tint(crown, "plant")], 100, 100, "fig tree", "sycamore fig, shade")


# 08-012 tamarisk (Khelathi): tamarisk. A crooked trunk dividing into thin branches, each hung with
# a long feathery spray of tiny leaves drooping toward the ground.
def s812(v, q):
    trunk = tint(part(band("50,98 48,80 52,62 50,50", 6.0, 3.6, "butt", "butt")), "wood")
    out = [trunk]
    for bx, by, tx, ty in ((50, 50, 26, 26), (50, 50, 50, 14), (50, 50, 74, 26), (51, 62, 80, 52), (49, 62, 20, 52)):
        out.append(tint(part(band(f"{bx},{by} {(bx + tx) / 2},{(by + ty) / 2 - 4} {tx},{ty}", 2.4, 1.4, "butt", "butt")), "wood"))
        spray = f"{tx},{ty}c {tx + 6},{ty + 8} {tx + 6},{ty + 26} {tx + 2},{ty + 36} {tx - 2},{ty + 36} {tx - 6},{ty + 26} {tx - 6},{ty + 8}"
        out.append(tint(part(spray, detail=[] if q else [op(f"{tx},{ty + 4} {tx},{ty + 32}")]), "plant"))
    return done(out, 100, 100, "tamarisk", "tamarisk")


# 08-013 acacia (Khelathi): acacia, thorn. The trunk leaning and dividing into spreading branches
# that hold up one flat-topped crown, the thorns standing off the branches in pairs.
def s813(v, q):
    out = [tint(part(band("46,98 48,76 50,56", 6.0, 4.2, "butt", "butt")), "wood")]
    for tx in (18, 38, 62, 84):
        out.append(tint(part(band(f"50,56 {(50 + tx) / 2},44 {tx},32", 3.0, 2.0, "butt", "butt")), "wood"))
    crown = part("6,32c 12,22 30,16 50,15 70,16 88,22 96,32c 70,34 30,34",
                 detail=[] if q else [op("16,28 30,24 44,26"), op("56,24 72,24 86,28")])
    thorns = [] if q else [part(None, detail=[op(f"{x},{y} {x + dx},{y - 4}"), op(f"{x},{y} {x - dx},{y + 4}")])
                           for x, y, dx in ((40, 48, 3), (60, 48, -3), (30, 40, 3), (70, 40, -3))]
    return done(out + thorns + [tint(crown, "plant")], 100, 90, "acacia", "acacia, thorn")


# 08-015 lotus flower on its stem (Khelathi): lotus, renewal; Uzn'era's. The blue lotus open on its
# long stem, the outer sepals spread and the pointed petals rising between them, the stem curving
# down to the water line.
def s815(v, q):
    st = part(band("54,98 46,80 48,60 50,44", 3.0, 2.4, "butt", "butt", step=2.0))
    cup = part("50,46c 36,40 28,30 26,18c 34,22 40,24 44,30 46,14 50,4 54,14 56,30 60,24 66,22 74,18c 72,30 64,40",
               detail=[] if q else [op("50,44 47,30 50,10"), op("50,44 54,30 50,10"), op("44,38 38,28"), op("56,38 62,28")])
    sepals = part("50,48c 38,48 30,44 26,38 34,40 42,42 50,44 58,42 66,40 74,38 70,44 62,48c")
    water = tint(part(None, detail=[ripple(30, 70, 96, 1.4, 3)]), "water")
    return done([tint(st, "plant"), tint(cup, "faience"), tint(sepals, "plant"), water], 60, 100, "lotus flower on its stem", "lotus, renewal")


# 08-017 gourd (Khelathi): gourd, melon. A bottle gourd lying on its side, the round belly, the
# narrow neck curving up to the stalk, a leaf on the stalk.
def s817(v, q):
    g = part("8,64 12,48 26,40 40,42 50,46 58,40 66,30 72,26 76,28 74,36 68,46 66,56 60,66 46,76 28,78 14,74",
             detail=[] if q else [op("20,52 26,64 38,70")])
    stalk = part(band("74,28 80,20 82,12", 2.2, 1.6, "butt", "butt"))
    leaf = part("80,18c 90,10 98,12 96,20 86,22c", detail=[] if q else [op("82,18 94,15")])
    return done(tint([stalk, leaf, g], "plant"), 100, 70, "gourd", "gourd, melon")


# 08-018 pod of beans (Khelathi): bean, pulse. One pod hanging in a gentle curve from its stalk,
# the beans swelling its sides in a row, the tip drawn to a point.
def s818(v, q):
    pts = "10,30 18,30 26,34 34,38 42,42 50,46 58,48 66,50 74,50 82,48 90,44 94,40"
    pod = part("10,26c 20,24 30,30 40,32 50,38 60,40 70,42 80,40 90,36 96,36 92,44 82,52 70,56 60,56 50,54 40,52 "
               "30,46 20,40 10,34c",
               detail=[] if q else [(ellipse(x, y, 6.0, 3.6, 12, a), True) for x, y, a in ((28, 38, 28), (44, 44, 16), (60, 48, 6), (76, 47, -8))])
    stalk = part(band("10,30 4,26 2,18", 2.2, 1.6, "butt", "butt"))
    return done(tint([stalk, pod], "plant"), 100, 50, "pod of beans", "bean, pulse")


# 08-019 onion (Khelathi): onion. The round bulb, its skin lines running up to the neck, the
# hollow leaves rising from it and the tuft of roots below.
def s819(v, q):
    bulb = part("50,30c 56,40 70,48 72,62 64,76 50,80 36,76 28,62 30,48 44,40",
                detail=[] if q else [op("50,32 42,48 40,62 46,76"), op("50,32 58,48 60,62 54,76")])
    leaves = [part(band("48,32 44,18 40,4", 3.4, 2.4, "butt", "round")), part(band("52,32 56,18 62,6", 3.4, 2.4, "butt", "round"))]
    roots = part(None, detail=[op("50,80 46,92"), op("50,80 50,94"), op("50,80 54,92")] + ([] if q else [op("48,80 40,88"), op("52,80 60,88")]))
    return done(tint(leaves, "plant") + [tint(roots, "cord"), tint(bulb, "linen")], 60, 100, "onion", "onion")


# 08-020 tuft of grass (Khelathi): grass, pasture. A low clump of grass blades springing from one
# point on the ground, the outer ones bending out.
def s820(v, q):
    out = []
    for ang, L in ((-160, 36), (-140, 44), (-115, 50), (-90, 56), (-65, 50), (-40, 44), (-20, 36)):
        a = math.radians(ang)
        ex, ey = 50 + L * math.cos(a), 84 + L * math.sin(a) + (abs(ang + 90) / 70) ** 2 * 10
        mx, my = 50 + L * 0.5 * math.cos(a) * 0.7, 84 + L * 0.5 * math.sin(a)
        out.append(part(band(f"50,84 {mx},{my} {ex},{ey}", 3.6, 0.6, "butt", "point", step=1.0)))
    if q:
        out = out[1::2] + [out[0], out[-1]]
    out.append(tint(part("10,84c 90,84c 90,88c 10,88c"), "pottery"))
    return done(tint(out[:-1], "plant") + out[-1:], 100, 70, "tuft of grass", "grass, pasture")


register(SIGNS, "08", [("002", s802, 2), ("003", s803, 2), ("004", s804, 2), ("009", s809, 2), ("010", s810, 2),
                       ("011", s811, 2), ("012", s812, 2), ("013", s813, 2), ("015", s815, 2), ("017", s817, 2),
                       ("018", s818, 2), ("019", s819, 2), ("020", s820, 2)])

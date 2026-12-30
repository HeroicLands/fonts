# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 15: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _local, _unit  # noqa: F401


def sign_collar():
    ring = part(band("16,10 15,26 22,42 36,52 50,55 64,52 78,42 85,26 84,10", 4.0, 4.0, wfun=lambda f: 3.4 + 4.4 * math.sin(math.pi * f)))
    knobs = [part(circle(16, 8, 3.0, 10)), part(circle(84, 8, 3.0, 10))]
    loop = part(circle(50, 58, 2.4, 8))
    pend = part("50,60.5c 55,64 50,67.5c 45,64", detail=[op("50,61.5 50,66.5")])
    return sign("collar", "the collar of rank", 15, (100, 68), [ring] + knobs + [loop, pend], note="a thin torque with one pendant")


def S(key, name, box, parts, value=None, note=""):
    return sign(key, name, 15, box, parts, value=value, note=note)


# 15-001 .b collar of rank: the quick cut, the pendant's midline dropped.
def s001(v, q):
    return dict(quick_cut(sign_collar()), key="collar_b")


# 15-004 cloak: cloak (terebu), t-r-b. The travelling cloak hung by its shoulders: a stiff collar,
# a disk brooch at the throat, the cloth falling in a bell to the hem with the front edges
# meeting.
def s004(v, q):
    body = part("38,12c 62,12c 76,18 86,28c 88,58 94,92c 72,96 50,97 28,96 6,92c 12,58 14,28c 24,18",
                detail=[] if q else [op("50,22 51,96"), op("30,34 26,94"), op("70,34 74,94")])
    collar = part("34,8c 66,8c 64,16c 36,16c")
    brooch = part(circle(50, 20, 5.2, 14), solid=[] if q else [circle(50, 20, 2.0, 8)])
    return S("cloak", "cloak", (100, 100), [body, collar, brooch], value="t-r-b")


# 15-007 the Gar-Au's crown: rule. The crown of the Gar-Au standing alone, level and seen from
# the front: the stepped tiers rising from the gold brow band, the band painted with its azure
# uprights (solid), and at the middle of the brow the two-headed
# serpent bent into a U, its gold body solid, a head rising at each tip and turned outward, each
# with its ruby eye. The regalia of lib.crown_gar_au, drawn for a sign of its own; the kit as worn
# is unchanged. b: the quick cut, the serpent's body in outline and two uprights a side.
def s007(v, q):
    t3 = part("33,32c 37,12c 63,12c 67,32c")
    t2 = part("19,53c 25,30c 75,30c 81,53c")
    band_ = part("8,50c 92,50c 92,73c 71,75.4 50,76 29,75.4 8,73c")
    xs = (11, 19.5, 28) if not q else (13, 25)
    az = []
    for x0 in xs:
        for x in (x0, 100 - x0 - 4.6):
            az.append(f"{x},54c {x + 4.6},54c {x + 4.6},70.4c {x},70.4c")
    band_["solid"] = az
    body_spec = "38.6,42 39.4,60 50,69.4 60.6,60 61.4,42"
    body = band(body_spec, 6.8, 6.8, "butt", "butt", step=1.0)
    snake = part(body, solid=[] if q else [body])
    heads = []
    for hx, hy, ang, fl in ((40.6, 42.4, 180.0 + 28, True), (59.4, 42.4, -28.0, False)):
        f = lambda spec: T(spec, hx, hy, ang, 1.25, fl)
        hd = f("-3.4,-3.8c 3,-5.2 9,-5 12.6,-3.2 14.2,-0.6 13,1.6 9,2.6 3,3.2 -3.4,3.8c")
        ex, ey = f("7.2,-1.6")[0][:2]
        heads.append(part(hd, detail=[] if q else [(f("13.4,0.2 7,0.8"), False)],
                          solid=[circle(ex, ey, 1.9, 10)]))
    out = [t3, t2, band_, snake] + heads
    return S("the Gar-Au's crown", "the crown, rule", (100, 80), out,
             note="the owner's regalia ruling: gold band, azure uprights, two-headed serpent at the brow")


# 15-014 fang pendant on a cord: a master hunter's mark; Chelsur. A crocodile's fang hung from a
# bead on a knotted cord, its root bound with a collar.
def s014(v, q):
    cords = [part(band("16,4 22,28 40,50", 2.8, 2.8)), part(band("84,4 78,28 60,50", 2.8, 2.8))]
    knots = [] if q else [part(circle(x, y, 2.6, 8), solid=[circle(x, y, 2.6, 8)]) for x, y in ((21, 24), (79, 24))]
    bead = part(circle(50, 54, 6.0, 14))
    fang = part("43,62c 57,62c 60,74 58,84 52,92 44,98c 47,88 46,78 43,70",
                detail=[] if q else [op("47,70 50,82 47,92")])
    band_ = "42,60c 58,60c 58,66c 42,66c"
    return S("fang pendant on a cord", "a master hunter's mark", (100, 100), cords + knots + [fang, part(band_, solid=[band_]), bead])


# 15-015 bronze armband: armband, rank of a great hunter. A broad cast cuff seen obliquely, its
# opening above, two incised rings round it and a row of bosses between them.
def s015(v, q):
    side = part("10,30c 10,66c 20,73 50,77 80,73 90,66c 90,30c",
                detail=[] if q else [op("10,42 20,49 50,53 80,49 90,42"), op("10,56 20,63 50,67 80,63 90,56")])
    top = part(ellipse(50, 30, 40, 10, 28), show=[(ellipse(50, 30, 40, 10, 28), True), (ellipse(50, 30, 33, 7, 24), True)])
    bosses = [part(circle(x, y, 3.0, 10), solid=[] if q else [circle(x, y, 1.2, 8)]) for x, y in
              ((22, 54 if not q else 54), (36, 58), (50, 60), (64, 58), (78, 54))]
    if q:
        bosses = bosses[1:4]
    return S("bronze armband", "armband, a great hunter", (100, 86), [side, top] + bosses)


# 15-016 upright loom: the loom (githar), g-th-r. The upright loom of the weaver's sign at full
# size: the posts, the warp beam, the warp threads and the cloth woven at the foot.
def s016(v, q):
    box, parts = fit_box(loom_kit(0, 9.0, 13.0, q), 100, 100)
    return S("upright loom", "the loom", box, parts, value="g-th-r")


# 15-017 hooded mantle: mantle, the undead's cloak (dumatu), d-m-t. The hooded mantle standing
# empty, turned to the right: the hood peaked, its opening dark where a face should be, the
# cloth falling to the ground.
def s017(v, q):
    body = part("38,4c 52,8 64,18 68,30 64,42c 72,60 82,78 90,96c 10,96c 16,70 20,44 24,24 30,10",
                detail=[] if q else [op("40,48 34,94"), op("56,52 58,94"), op("30,30 38,44 52,46")])
    hole = "50,18c 60,20 64,28 62,36 54,40 48,30"
    return S("hooded mantle", "the undead's mantle", (100, 100), [body, part(hole, solid=[hole])], value="d-m-t")


SIGNS = {
    "15-001.a": sign_collar,
    "15-001.b": lambda: s001("b", True),
}
for _id, _fn in (("004", s004), ("007", s007), ("014", s014), ("015", s015), ("016", s016), ("017", s017)):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"15-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 2 ========================================================================================


# 15-009 sandal: sandal; with the prostrate man, beneath the sandals. One sandal seen from above,
# toe to the right: the plaited sole narrow at the heel and broad at the rounded toe, the strap
# from the toe-post crossing the instep, the heel strap closing the back.
def s009(v, q):
    sole = part("6,26 9,20 18,18.5 40,19.5 62,16.5 80,15.5 92,18 96,25 93,32 82,36.5 62,35.5 40,32.5 18,33.5 9,32",
                detail=[] if q else [op("26,19.4 26,33"), op("44,19.2 44,32.6"), op("66,16.3 66,35.6")])
    post = part(band("82,25.5 70,26 58,26", 3.2, 3.0, "round", "butt"))
    instep = part(band("50,15 57,20 59,26 57,32 50,37", 3.2, 3.2, "round", "round", step=1.5))
    heel = part(band("17,16 8,17 3,26 8,35 17,36", 3.0, 3.0, "round", "round", step=1.5))
    return S("sandal", "sandal", (100, 50), [heel, sole, post, instep])


# 15-010 signet ring: one's own seal, his seal. A gold ring seen from the side, its band an open
# loop, with an oval bezel set flat on top and a line engraved across it.
def s010(v, q):
    o, i = circle(30, 44, 18, 28), circle(30, 44, 12.5, 24)
    band_ = part(o, show=[(o, True), (i, True)])
    bezel = part(ellipse(30, 22, 16, 6.4, 22), detail=[] if q else [op("19,22 30,20.6 41,22")])
    return S("signet ring", "his seal", (60, 66), [band_, bezel])


for _id, _fn in (("009", s009), ("010", s010)):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"15-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 3 ========================================================================================

from g01 import register  # noqa: E402


def done(out, w, h, subject, gloss):
    box, out = fit_box(out, w, h)
    return S(subject, gloss, box, out)


# 15-002 bolt of cloth (Khelathi): cloth, linen. A bolt of linen rolled on itself, seen from the
# side: the roll with its spiral end, and a length of the cloth unrolled from it, fringed at the
# edge.
def s1502(v, q):
    roll = part("20,30c 70,30c 70,70c 20,70c", detail=[] if q else [op("26,30 26,70"), op("40,30 40,70")])
    end_ = part(ellipse(70, 50, 8, 20, 18), detail=[op("70,50 74,46 72,40 66,44 66,54 72,60 78,52")])
    cloth = part("20,70c 20,92c 90,92c 90,86c 70,70c")
    fringe = part(None, detail=[] if q else [op(f"{x},92 {x},97") for x in range(26, 90, 8)])
    return done([cloth, fringe, roll, end_], 100, 70, "bolt of cloth", "cloth, linen")


# 15-003 ankle-length wrap (Khelathi): garment. The sheath dress laid out alone: the two straps
# over the shoulders, the body narrowing to the knee and falling straight to the hem at the ankle,
# the fold lines down it.
def s1503(v, q):
    dress = part("36,24c 64,24c 66,40 64,60 66,80 70,98c 30,98c 34,80 36,60 34,40",
                 detail=[] if q else [op("44,30 42,60 40,96"), op("56,30 58,60 60,96")])
    straps = [part("36,24c 38,4c 42,4c 42,24c"), part("58,24c 58,4c 62,4c 64,24c")]
    return done(straps + [dress], 50, 100, "ankle-length wrap", "garment")


# 15-005 skull-cap with a short tail at the nape (Khelathi): cap, a servant's headgear. The
# servant's cap of 01-002 alone: the cap hugging the crown, edged over the ear, the short tail
# hanging at the back.
def s1505(v, q):
    h = 60.0
    L = _local(0, 0, h)
    cap = part(L("0.345,0.26c 0.31,0.12 0.21,0.01 0.0,-0.03 -0.24,0.01 -0.42,0.20 -0.45,0.48 -0.40,0.74 "
                 "-0.50,0.90 -0.56,0.99c -0.40,0.94 -0.27,0.82c -0.22,0.70 -0.17,0.50 -0.06,0.38 0.14,0.30"),
               detail=[] if q else [(L("-0.30,0.30 -0.12,0.24 0.10,0.22"), False)])
    return done([tint(cap, "hair")], 70, 90, "skull-cap with a short tail at the nape", "cap")


# 15-006 fillet (Khelathi): fillet, band. A headband seen tilted as a ring, tied at the back, the
# two ends of the tie hanging down.
def s1506(v, q):
    ring = part(ellipse(54, 36, 40, 14, 32), show=[(ellipse(54, 36, 40, 14, 32), True), (ellipse(54, 36, 34, 9, 32), True)])
    knot = part(ellipse(16, 40, 5, 5, 12), solid=[ellipse(16, 40, 5, 5, 12)])
    ends_ = [part(band("16,44 12,64 16,84", 4.0, 3.4, "butt", "butt")), part(band("18,44 22,62 20,78", 4.0, 3.4, "butt", "butt"))]
    return done(tint(ends_ + [ring, knot], "red") + [paint_only(ellipse(54, 36, 34, 9, 32), "ground")], 100, 90, "fillet", "fillet, band")


# 15-008 sash (Khelathi): sash, girdle. A long sash tied in a knot, its two ends hanging down side
# by side, fringed at the tips.
def s1508(v, q):
    loop = part(ellipse(50, 28, 30, 12, 28), show=[(ellipse(50, 28, 30, 12, 28), True), (ellipse(50, 28, 24, 7, 28), True)])
    ends_ = [part("42,40c 50,40c 46,90c 34,90c"), part("52,40c 60,40c 68,86c 56,88c")]
    knot = part(ellipse(50, 40, 7, 6, 14), solid=[] if q else [ellipse(50, 40, 3, 2.4, 10)])
    fringe = part(None, detail=[] if q else [op(f"{x},90 {x},96") for x in (36, 40, 44)] + [op(f"{x},88 {x + 1},94") for x in (58, 62, 66)])
    return done(tint([loop] + ends_ + [fringe, knot], "red") + [paint_only(ellipse(50, 28, 24, 7, 28), "ground")], 70, 100, "sash", "sash, girdle")


# 15-011 bracelet (Khelathi): bracelet. A ring of beads threaded on a cord, seen tilted, the clasp
# at the front. Not the solid bronze armband of 15-015.
def s1511(v, q):
    beads = []
    n = 16 if not q else 12
    for k in range(n):
        a = 2 * math.pi * k / n
        x, y = 50 + 40 * math.cos(a), 50 + 22 * math.sin(a)
        beads.append(part(circle(x, y, 5.0, 12)))
    clasp = part("44,66c 56,66c 56,78c 44,78c")
    return done(tint(beads, "faience") + [tint(clasp, "gold")], 100, 64, "bracelet", "bracelet")


# 15-012 necklace (Khelathi): necklace. A string of beads hanging in a deep curve, larger toward
# the middle, the two cord ends tied above. Not the solid torque of 15-001.
def s1512(v, q):
    out = [tint(part(None, detail=[op("16,10 50,4 84,10")]), "cord")]
    n = 11 if not q else 7
    for k in range(n):
        t = k / (n - 1)
        a = math.pi * (1 - t)
        x, y = 50 + 36 * math.cos(a), 14 + 60 * math.sin(a) * (0.9 + 0.1 * math.sin(a))
        r = 3.6 + 2.6 * math.sin(a)
        out.append(tint(part(circle(x, y, r, 12)), "faience" if k % 2 else "gold"))
    return done(out, 100, 90, "necklace", "necklace")


# 15-013 plait (Khelathi): plait, hair. A braid of three strands hanging straight, the strands
# crossing down its length, a bead tied at the end.
def s1513(v, q):
    pl = part("40,4c 60,4c 58,40 56,78c 44,78c 42,40",
              detail=[] if q else [op(f"41,{y} 50,{y + 6} 59,{y}") for y in range(10, 74, 8)])
    bead = part(ellipse(50, 86, 7, 8, 14))
    return done([tint(pl, "hair"), tint(bead, "gold")], 40, 100, "plait", "plait, hair")


register(SIGNS, "15", [("002", s1502, 2), ("003", s1503, 2), ("005", s1505, 2), ("006", s1506, 2), ("008", s1508, 2),
                       ("011", s1511, 2), ("012", s1512, 2), ("013", s1513, 2)])

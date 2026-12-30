# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 7: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _local, _unit  # noqa: F401


def croc_leg(x, y, far=False):
    """A crocodile's leg: bent back at the elbow, the foot flat and its toes forward."""
    leg = part(band(f"{x},{y - 3} {x - 4},{y + 5} {x - 1},{y + 11}", 4.6, 3.8, "butt", "butt"))
    foot = part(f"{x - 3.4},{y + 10}c {x + 2},{y + 10.2} {x + 5},{y + 11.4} {x + 7},{y + 13.5}c {x - 4.2},{y + 13.5}c")
    return [leg, foot]


def sign_croc():
    # The crocodile in profile, low on its legs, the long snout to the right, a row of scutes.
    far = croc_leg(64, 31) + croc_leg(36, 33)
    body = part("2,33c 12,31.5 24,28.5 36,25 48,22 60,21 70,22 78,21 83,18 88,18.5 91,21.5 99,24.5 99.5,27.5c "
                "92,28.4 84,29.8 77,31.6 68,34.4 56,36.4 44,36.6 32,35.8 20,35 10,34.4",
                detail=[op("96.5,27.4 89,27.7 80,27.4"), op("85.5,20.6c 87.6,19.2 89.8,20.8c 87.8,22", True)],
                solid=[circle(87.7, 20.7, 0.8, 8)])
    scutes = part(None, detail=[op(f"{x},{y} {x + 2},{y - 1.8} {x + 4},{y}") for x, y in
                                ((24, 29.2), (31, 26.9), (38, 24.9), (45, 23.2), (52, 22.1), (59, 21.5), (66, 21.7))])
    near = croc_leg(72, 33) + croc_leg(44, 35)
    return sign("croc", "the crocodile", 7, (100, 50), far + near + [body, scutes],
                note="in profile; Chelsur's sign in his house")


def S(key, name, box, parts, value=None, note=""):
    return sign(key, name, 7, box, parts, value=value, note=note)


def croc_quick():
    return quick_cut(sign_croc())


def splay_foot(x, y, ang, quick=False):
    """A crocodile's foot seen from above: a pad with four splayed toes drawn as short strokes, at
    (x, y), the toes pointing along ang degrees."""
    pad = part(ellipse(x, y, 2.8, 2.2, 10, ang))
    det = []
    for da in (-50, -17, 17, 50):
        a = math.radians(ang + da)
        det.append(op([(x + math.cos(a) * 2.6, y + math.sin(a) * 2.6, False), (x + math.cos(a) * 7.0, y + math.sin(a) * 7.0, False)]))
    return [part(None, detail=det), pad]


# 07-001 crocodile seen from above (Khelathi): crocodile; Chelsur's sign in his house. The
# whole beast laid out as on a temple floor: the snout to the right, the four legs splayed,
# the rows of scutes down the back, the eyes raised on the head. c: the tail swept round.
def s001(v, q):
    if v != "c":
        top = "2,50c 14,47.6 26,44 34,40.4 46,37 56,36.4 64,38 72,42 78,42.6 84,44 92,46.2 98,48.4 99.5,50 "
        bot = "98,51.6 92,53.8 84,56 78,57.4 72,58 64,62 56,63.6 46,63 34,59.6 26,56 14,52.4"
        sil = top + bot
    else:
        sil = ("6,30c 6,40 10,50 18,56 28,58 36,57.6 46,63 56,63.6 64,62 72,58 78,57.4 84,56 92,53.8 98,51.6 "
               "99.5,50 98,48.4 92,46.2 84,44 78,42.6 72,42 64,38 56,36.4 46,37 36,41.6 28,50 20,49 13,44 8,36")
    legs = []
    for spec, fx, fy, fa in (("64,40 68,30 74,24", 74, 24, -60), ("64,60 68,70 74,76", 74, 76, 60),
                             ("38,41 32,31 36,23", 36, 23, -80), ("38,59 32,69 36,77", 36, 77, 80)):
        legs.append(part(band(spec, 6.0, 4.0, "butt", "butt", step=2.0)))
        legs += splay_foot(fx, fy, fa, q)
    det = [(circle(84, 46.2, 1.0, 8), True), (circle(84, 53.8, 1.0, 8), True)] if q else []
    if not q:
        rows = []
        for k in range(8):
            x = 26 + k * 6
            if v == "c" and x < 36:
                continue
            rows += [op(f"{x},{45.4 + abs(x - 50) * 0.06}c {x + 3.6},{45.4 + abs(x - 50) * 0.06}c"),
                     op(f"{x},{54.6 - abs(x - 50) * 0.06}c {x + 3.6},{54.6 - abs(x - 50) * 0.06}c")]
        rows += [op("40,50c 74,50c"), op("92.6,48.4 96.4,49"), op("92.6,51.6 96.4,51")]
        if v != "c":
            rows.append(op("8,50c 30,50c"))
        det = rows
    body = part(sil, detail=det)
    eyes = [part(ellipse(84, 45.6, 3.0, 2.2, 10), solid=[circle(84.6, 45.6, 1.1, 8)]),
            part(ellipse(84, 54.4, 3.0, 2.2, 10), solid=[circle(84.6, 54.4, 1.1, 8)])]
    return S("crocodile seen from above", "the crocodile", (100, 100), legs + [body] + eyes)


# 07-021 crocodile with eyes lit, at night (Khelathi): the night crocodile, eyes like embers;
# Chelsur. The head lying along the water, only the snout and the raised eyes above it, the eyes
# solid and rayed; the crescent above for the night. c: the two lit eyes alone over the water.
def lit_eye(x, y, r=2.2, rays=6, quick=False):
    out = [part(circle(x, y, r, 10), solid=[circle(x, y, r, 10)])]
    det = []
    n = rays if not quick else min(rays, 3)
    for k in range(n):
        a = math.radians(-90 + (k - (n - 1) / 2) * (150 / max(1, n - 1)))
        det.append(op([(x + math.cos(a) * (r + 3.0), y + math.sin(a) * (r + 3.0), False),
                       (x + math.cos(a) * (r + 7.6), y + math.sin(a) * (r + 7.6), False)]))
    out.append(part(None, detail=det))
    return out


def s021(v, q):
    out = []
    if v != "c":
        out.append(part("10,22c 14,30 22,34 30,32 24,30 18,26 16,18c",
                        show=None))
        head = part("14,62c 24,58 38,56 48,54 53,48 58,44 64,44 68,48 70,53 80,54 90,56 96,58 98,62c",
                    show=[(parse("14,62c 24,58 38,56 48,54 53,48 58,44 64,44 68,48 70,53 80,54 90,56 96,58 98,62c"), False)],
                    detail=[] if q else [op("92.4,57.4 93.6,56.6"), op("24,59 26,57.6 28,59"), op("32,58 34,56.6 36,58")])
        far = part("44,55c 46,50 50,48 54,48c", show=[(parse("44,55c 46,50 50,48 54,48c"), False)])
        out += [far, head] + lit_eye(61, 50, 2.6, 5, q) + lit_eye(48.6, 52, 2.0, 3, q)
        water = [op("4,62 100,62"), ripple(10, 92, 71, 2.0, 7)] + ([] if q else [ripple(20, 82, 80, 2.0, 5)])
    else:
        out += [part("28,60c 30,52 36,48 42,48 48,52 50,60c", show=[(parse("28,60c 30,52 36,48 42,48 48,52 50,60c"), False)]),
                part("54,60c 56,52 62,48 68,48 74,52 76,60c", show=[(parse("54,60c 56,52 62,48 68,48 74,52 76,60c"), False)])]
        out += lit_eye(39, 55, 2.6, 6, q) + lit_eye(65, 55, 2.6, 6, q)
        water = [op("10,60 90,60"), ripple(14, 86, 69, 2.0, 6)]
    out.append(part(None, detail=water))
    return S("crocodile with eyes lit, at night", "the night crocodile", (100, 100), out)


# 07-009 cobra at rest, coiled: the cobra, the reed-guard; Shebazet's sign. The cobra at rest on
# the ground, not the rearing uraeus: the body wound in a low coil, the tail tip lying out along
# the ground, and the forepart lifted out of the coil's heart in one curve, in front of the upper
# turn, the hood spread in profile and the head held level, facing right. The throat is banded
# across the hood. c: coiled on a reed mat.
COBRA_W = 6.2


def cobra_spine(lift=0.0):
    """The cobra's centreline from the tail tip on the ground, wound inward round the coil, then
    lifted out of the coil's heart to the head, and the fraction of its length where it leaves the
    coil. lift raises the whole beast (sign units)."""
    cx, cy = 40.0, 46.0 - lift
    rx0, rx1, k = 32.0, 12.0, 0.7
    th0, turns = 90.0, 1.5
    n = 44
    pts = [(cx + 36, cy + rx0 * k + 0.3)]
    for i in range(n + 1):
        t = i / n
        th = math.radians(th0 + 360 * turns * t)
        rx = rx0 + (rx1 - rx0) * t
        pts.append((cx + rx * math.cos(th), cy + rx * k * math.sin(th)))
    ex, ey = pts[-1]
    pts += [(ex + 7, ey - 1.0), (ex + 13, ey - 5.5), (ex + 16.5, ey - 13), (ex + 18, ey - 21), (ex + 21, ey - 27),
            (ex + 26, ey - 30)]
    spec = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
    split = min(centre(spec, 0.4), key=lambda s_: math.hypot(s_[0][0] - ex, s_[0][1] - ey))[2]
    return spec, split


def cobra_half(f, side, split):
    """Half the body's width at fraction f of its length, on the front (side 1, the throat) or the
    back (side -1): a pointed tail, the body, and the hood spread mostly behind the neck, which
    leaves the coil at fraction split."""
    w = 0.35 + (COBRA_W / 2 - 0.35) * min(1.0, f / 0.16) ** 0.75
    u = (f - split) / (1 - split)
    g = math.exp(-((u - 0.68) / 0.16) ** 2)
    w += g * (3.2 if side > 0 else 8.0)
    if f > 0.97:
        w -= 0.5 * (f - 0.97) / 0.03
    return w


def cobra_sides(spine, split, f0, f1, step=1.2):
    """The front and back sides of the body between fractions f0 and f1 of its length."""
    front, back = [], []
    for p, d, f in centre(spine, step):
        if f < f0 - 1e-9 or f > f1 + 1e-9:
            continue
        nx, ny = _unit(-d[1], d[0])
        wf, wb = cobra_half(f, 1, split), cobra_half(f, -1, split)
        front.append((p[0] + nx * wf, p[1] + ny * wf, False))
        back.append((p[0] - nx * wb, p[1] - ny * wb, False))
    return front, back


def cobra_head(x, y, ang, s=1.0):
    """A cobra's head at the end of its neck (x, y), pointing along ang: broad at the jaw, the snout
    rounded, the eye set forward."""
    hd = T("-1.4,-3.2c 3,-3.9 7.8,-3.5 11,-1.7 12.2,0.2 11,2.0 6,3.0 -1.4,3.2c", x, y, ang, s)
    ex, ey = T("5.8,-1.0", x, y, ang, s)[0][:2]
    return part(hd, solid=[circle(ex, ey, 1.0 * s, 8)])


def s009(v, q):
    lift = 4.4 if v == "c" else 0.0
    spine, split = cobra_spine(lift)
    # The coil's and the forepart's sides overlap by a little at the join, and the forepart knocks
    # out only from beyond it, so the two lines run on as one.
    # The join sits on the inner turn, short of where the forepart rises across the outer turn.
    join = split - 0.08
    fr, bk = cobra_sides(spine, split, 0.0, join + 0.03)
    fr[0] = bk[0] = (*fr[0][:2], True)
    coil = part(fr + bk[::-1], show=[(bk[::-1] + fr[1:], False)])
    nf, nb = cobra_sides(spine, split, join - 0.03, 1.0)
    kf, kb = cobra_sides(spine, split, join + 0.04, 1.0)
    det = []
    if not q:
        # the banded throat: short hairlines in from the hood's front edge
        sm = centre(spine, 0.4)
        for u in (0.52, 0.61, 0.70, 0.79):
            p, d, f = min(sm, key=lambda s_: abs(s_[2] - (split + u * (1 - split))))
            nx, ny = _unit(-d[1], d[0])
            w = cobra_half(f, 1, split)
            det.append(op([(p[0] + nx * w, p[1] + ny * w, False), (p[0] - nx * 0.8, p[1] - ny * 0.8, False)]))
    neck = part(kf + kb[::-1], show=[(nf, False), (nb, False)], detail=det)
    p, d, _ = centre(spine, 0.4)[-1]
    head = cobra_head(p[0] - 0.8, p[1] + 0.2, 4.0)
    parts = [coil, neck, head]
    if v == "c":
        mat = part("2,67c 98,67c 98,71.2c 2,71.2c", detail=[op(f"{x},67 {x + 3},71.2") for x in range(5, 95, 5)])
        parts = [mat] + parts
    return S("cobra at rest, coiled", "the cobra, the reed-guard", (100, 72), parts,
             note="Shebazet's sign; coiled, not the rearing uraeus")


SIGNS = {
    "07-002.a": sign_croc,
    "07-002.b": croc_quick,
}
for _id, _fn in (("001", s001), ("009", s009), ("021", s021)):
    for _v, _q in (("a", False), ("b", True), ("c", False)):
        SIGNS[f"07-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 3 ========================================================================================

from g01 import register  # noqa: E402


def done(out, cat, w, h, subject, gloss):
    box, out = fit_box(tint(out, cat), w, h)
    return S(subject, gloss, box, out)


# 07-003 crocodile head, jaws open (I019): the bite, jaws. The long head in profile cut behind the
# eye, the upper jaw lifted, the teeth along both jaws, the eye standing up on the skull. c: the
# jaws shut, the teeth interlocked along the line of the mouth.
def s703(v, q):
    if v != "c":
        upper = part("4,40c 18,30 34,24 48,22 70,20 88,18 96,20 96,24 80,30 60,36 40,42 20,48c",
                     solid=[] if q else [f"{x},{32 - (x - 40) * 0.13}c {x + 3},{32 - (x - 40) * 0.13}c {x + 1.5},{37 - (x - 40) * 0.13}c" for x in (44, 56, 68, 80)])
        lower = part("4,52c 20,54 40,58 60,62 82,66 94,66 94,70 80,72 58,72 36,70 14,68 4,64c",
                     solid=[] if q else [f"{x},62.6c {x + 3},63.2c {x + 1.5},58.6c" for x in (48, 60, 72, 84)])
        bump = part("26,30c 30,20 38,20 40,28c", solid=[circle(33, 25.6, 1.6, 8)])
        out = [lower, upper, bump]
    else:
        head = part("4,40c 18,32 34,28 48,28 70,30 88,32 96,36 96,42 88,46 70,48 48,50 26,52 4,52c",
                    detail=[op("30,44 60,42 92,40")] + ([] if q else [op(f"{x},40 {x + 1.5},45") for x in (46, 58, 70, 82)]))
        bump = part("26,30c 30,20 38,20 40,30c", solid=[circle(33, 25.6, 1.6, 8)])
        out = [head, bump]
    return done(out, "plant", 100, 70, "crocodile head, jaws open", "the bite, jaws")


# 07-004 turtle (I002): turtle. Seen from above, head up the page turned to the right: the domed
# shell with its plates, the head, the four flippers, the short tail. c: the head and limbs drawn
# in.
def s704(v, q):
    shell = part(ellipse(50, 52, 26, 32, 24),
                 detail=[] if q else [(parse("40,36 60,36 64,52 60,68 40,68 36,52"), True),
                                      op("40,36 32,28"), op("60,36 68,28"), op("36,52 24,52"), op("64,52 76,52"),
                                      op("40,68 32,76"), op("60,68 68,76")])
    out = []
    if v != "c":
        out += [part("30,30c 18,18 12,20 16,28 26,38c"), part("70,30c 82,18 88,20 84,28 74,38c"),
                part("30,74c 20,84 22,88 30,84 36,78c"), part("70,74c 80,84 78,88 70,84 64,78c"),
                part("46,82c 50,94c 54,82c"),
                part("42,24c 42,12 46,6 54,6 58,12 58,24c", solid=[circle(46.4, 12, 1.2, 8), circle(53.6, 12, 1.2, 8)])]
    else:
        out += [part("44,22c 50,16 56,22c")]
    return done(out + [shell], "stone", 80, 100, "turtle", "turtle")


# 07-005 frog (I007): frog, plenty. Squatting, seen from above, head up: the broad flat body, the
# two bulging eyes, the forelegs short and the long hind legs folded at its sides. c: leaping, the
# hind legs stretched out behind.
def s705(v, q):
    body = part("50,16 62,20 70,32 72,50 66,66 50,72 34,66 28,50 30,32 38,20",
                detail=[] if q else [op("40,46 50,50 60,46")],
                solid=[circle(42, 26, 2.2, 8), circle(58, 26, 2.2, 8)])
    eyes = [part(circle(42, 26, 5, 12)), part(circle(58, 26, 5, 12))]
    fore = [part(band("34,36 22,40 18,30", 4.0, 3.0, "butt", "round")), part(band("66,36 78,40 82,30", 4.0, 3.0, "butt", "round"))]
    if v != "c":
        hind = [part(band("34,62 16,62 16,82 34,80", 5.6, 3.6, "butt", "round", step=1.5)),
                part(band("66,62 84,62 84,82 66,80", 5.6, 3.6, "butt", "round", step=1.5))]
    else:
        hind = [part(band("36,66 30,82 24,96", 5.6, 3.6, "butt", "round", step=1.5)),
                part(band("64,66 70,82 76,96", 5.6, 3.6, "butt", "round", step=1.5))]
    return done(fore + hind + [body] + eyes, "plant", 90, 100, "frog", "frog, plenty")


# 07-006 tadpole (I008): tadpole, many. The round head and body with its eye, the tail waving out
# behind to the left. c: two tadpoles, one above the other.
def s706(v, q):
    def one(dy=0):
        tail = part(band(f"60,{50 + dy} 44,{44 + dy} 30,{54 + dy} 16,{46 + dy} 6,{52 + dy}", 8.0, 1.0, "butt", "point", step=1.0))
        head = part(ellipse(72, 50 + dy, 16, 13, 18), solid=[circle(80, 46 + dy, 1.8, 8)])
        return [tail, head]
    out = one() if v != "c" else one(-18) + one(18)
    return done(out, "hair", 100, 50 if v != "c" else 90, "tadpole", "tadpole, many")


# 07-007 lizard (I001): lizard, many. Seen from above, head up the page and to the right: the slim
# body, the four splayed legs with their toes, the long thin tail whipping down. Smaller and
# lighter than the crocodile of 07-001, with no ridges on its back. c: the tail curled.
def s707(v, q):
    tail = part(band("50,62 48,76 52,88 44,98" if v != "c" else "50,62 46,76 34,84 30,74 38,70", 4.4, 1.0, "butt", "point", step=1.0))
    body = part("50,10 55,14 56,22 54,30 56,44 55,56 50,66 45,56 44,44 46,30 44,22 45,14",
                solid=[circle(47.4, 16, 1.0, 6), circle(52.6, 16, 1.0, 6)])
    legs_ = []
    for sx, y0, y1 in ((-1, 32, 22), (1, 32, 22), (-1, 54, 62), (1, 54, 62)):
        x0 = 50 + sx * 4
        legs_.append(part(band(f"{x0},{y0} {50 + sx * 14},{(y0 + y1) / 2 + 4} {50 + sx * 20},{y1}", 3.0, 2.2, "butt", "butt")))
        if not q:
            legs_.append(part(None, detail=[op(f"{50 + sx * 20},{y1} {50 + sx * 25},{y1 - 3}"), op(f"{50 + sx * 20},{y1} {50 + sx * 26},{y1 + 1}"),
                                            op(f"{50 + sx * 20},{y1} {50 + sx * 22},{y1 - 5}")]))
    return done(legs_ + [tail, body], "skin-female", 60, 100, "lizard", "lizard, many")


# 07-008 horned viper (I009): horned viper. Gliding level in two low curves, the head raised a
# little, the two small horns over the eyes, the tail fine. c: coiled to strike, the head drawn back.
def s708(v, q):
    if v != "c":
        spine = "4,66 14,62 24,66 36,72 50,70 62,62 72,58 82,58 88,56"
    else:
        spine = "6,72 24,76 44,74 52,62 42,54 30,58 40,48 56,46 68,42"
    body = part(band(spine, 7.0, 1.2, "point", "butt", step=1.0) if False else band(spine, 1.2, 7.0, "point", "butt", step=1.0),
                detail=[] if q else [op(spine.replace(" ", " "))][:0])
    hx, hy = map(float, spine.split()[-1].split(","))
    head = part(f"{hx - 2},{hy - 4}c {hx + 4},{hy - 5} {hx + 10},{hy - 3} {hx + 12},{hy} {hx + 10},{hy + 3} {hx + 4},{hy + 4} {hx - 2},{hy + 4}c",
                solid=[circle(hx + 5, hy - 1.4, 1.1, 8)])
    horns = [part(f"{hx + 3},{hy - 4.4}c {hx + 4},{hy - 10}c {hx + 6},{hy - 4.6}c"), part(f"{hx + 6},{hy - 4.2}c {hx + 8},{hy - 9}c {hx + 9},{hy - 3.8}c")]
    dots_ = [] if q else [part(circle(x, y, 1.0, 6), solid=[circle(x, y, 1.0, 6)], knock=False)
                          for x, y in ([(22, 65.6), (40, 72), (58, 64.6), (72, 58)] if v != "c" else [(26, 76), (46, 70), (44, 56), (56, 46)])]
    return done([body] + dots_ + horns + [head], "skin-female", 100, 60, "horned viper", "horned viper")


# 07-010 coiled snake (I014): snake, coil. A snake lying in a flat spiral seen from above, the head
# lifted at the centre and turned to the right. Not the cobra of 07-009, which rears with its hood
# spread. c: the coil tighter, the tail end loose.
def s710(v, q):
    pts = []
    turns = 2.2 if v != "c" else 2.6
    for i in range(80):
        t = i / 79
        a = math.radians(200 + 360 * turns * t)
        r = 44 - 32 * t
        pts.append((50 + r * math.cos(a), 52 + r * math.sin(a), False))
    body = part(band(pts, 1.6, 8.0, "point", "butt", step=1.0))
    ex, ey = pts[-1][0], pts[-1][1]
    head = part(ellipse(ex + 3, ey, 6.4, 4.4, 14), solid=[circle(ex + 5, ey - 1.2, 1.0, 8)])
    return done([body, head], "plant", 100, 100, "coiled snake", "snake, coil")


def fish(body, fins=(), q=False, eye_=(80, 44), gill=None, tail="20,50"):
    out = [part(f) for f in fins]
    det = [] if (q or gill is None) else [op(gill)]
    out.append(part(body, detail=det, solid=[circle(eye_[0], eye_[1], 1.6, 8)]))
    return out


TAIL_FORK = "18,50c 4,36c 10,50c 4,64c"
TAIL_FAN = "18,50c 6,38 2,44 2,56 6,62c"


# 07-011 tilapia (K001): fish, tilapia. The deep oval body, the long spiny fin along the back, the
# soft fin beneath, the square tail, the gill cover. c: a fry held in its mouth, as the tilapia
# carries its brood.
def s711(v, q):
    dorsal = "30,30c 40,18 56,14 70,20 76,28c"
    spines = [] if q else [op(f"{x},{30 - (x - 30) * 0.1} {x + 2},{20 - (x - 50) * 0.02}") for x in (38, 46, 54, 62)]
    out = [part(dorsal, detail=spines), part("40,68c 50,80 62,78 66,68c"), part("20,50c 6,34c 4,66c")]
    out.append(part("18,50c 30,32 50,26 70,28 84,36 92,46 90,54 82,64 66,70 46,72 28,66",
                    detail=[] if q else [op("74,34 70,48 74,64"), op("90,50 84,51")], solid=[circle(81, 42, 1.8, 8)]))
    if v == "c":
        out.append(part(ellipse(94, 52, 4, 2, 10), solid=[circle(95, 51.4, 0.6, 6)]))
    return done(out, "stone", 100, 70, "tilapia", "fish, tilapia")


# 07-012 barbel (K002): barbel. Long and round in the body, the small fin high on the back, two
# barbels hanging from the lip, the forked tail. c: nosing down to the river floor.
def s712(v, q):
    out = [part("44,38c 52,26 58,26 60,38c"), part(TAIL_FORK)]
    out.append(part("16,50c 30,40 54,36 74,38 88,42 96,48 92,54 80,58 56,62 30,60",
                    detail=[] if q else [op("80,40 76,50 80,58"), op("30,49 50,48 70,48")],
                    solid=[circle(86, 46, 1.6, 8)]))
    out.append(part(None, detail=[op("94,52 96,60 92,64"), op("90,55 88,63 84,66")]))
    if v == "c":
        out = [xpart(p_, rot_about(50, 50, 18)) for p_ in out]
    return done(out, "stone", 100, 50 if v != "c" else 80, "barbel", "barbel")


# 07-013 mullet (K003): mullet, fish. The spindle body, two small fins on the back set well apart,
# the blunt head, the forked tail. c: leaping clear of a ripple.
def s713(v, q):
    out = [part("36,40c 42,30 48,30 48,40c"), part("58,38c 64,30 68,32 68,39c"), part(TAIL_FORK),
           part("38,58c 44,66 50,58c")]
    out.append(part("16,50c 32,40 56,38 76,40 90,44 96,50 90,56 76,60 56,62 32,60",
                    detail=[] if q else [op("80,42 78,50 80,58")], solid=[circle(88, 48, 1.6, 8)]))
    if v == "c":
        out = [xpart(p_, rot_about(50, 50, -20)) for p_ in out] + [tint(part(None, detail=[ripple(10, 90, 84, 1.6, 6)]), "water")]
    return done(out, "stone", 100, 50 if v != "c" else 90, "mullet", "mullet, fish")


# 07-014 elephant fish (K004): elephant fish. The long snout curving down from the head like a
# trunk, the low fin far back on the body, the narrow stem before the forked tail. c: the snout
# turned up.
def s714(v, q):
    snout = "84,46 92,52 96,60 94,66" if v != "c" else "84,44 92,38 96,30 94,24"
    out = [part("30,40c 36,32 46,30 50,40c"), part("30,60c 36,68 46,68 50,60c"), part(TAIL_FORK),
           part(band(snout, 4.0, 2.4, "butt", "round", step=1.0))]
    out.append(part("16,50c 22,46 34,40 56,38 74,40 86,44 88,50 84,56 74,60 56,62 34,60 22,54",
                    detail=[] if q else [op("74,42 72,50 74,58")], solid=[circle(80, 46, 1.6, 8)]))
    return done(out, "stone", 100, 50, "elephant fish", "elephant fish")


# 07-015 puffer fish (K007): puffer, anger. Blown up round, the spines standing out all over, the
# small mouth, the little tail. c: at rest, unblown, the spines laid down.
def s715(v, q):
    if v != "c":
        body = part(circle(54, 50, 28, 28), solid=[circle(70, 42, 2.0, 8)],
                    detail=[] if q else [op("62,62 70,58")])
        sp = []
        for k in range(16):
            a = math.radians(k * 360 / 16 + 11)
            if abs(math.degrees(a) % 360 - 180) < 25:
                continue
            sp.append(op(f"{54 + 28 * math.cos(a)},{50 + 28 * math.sin(a)} {54 + 36 * math.cos(a)},{50 + 36 * math.sin(a)}"))
        out = [part("26,50c 12,40c 14,60c"), body, part(None, detail=sp)]
        return done(out, "gold", 100, 90, "puffer fish", "puffer, anger")
    out = [part("22,50c 8,40c 10,60c"), part("20,50c 34,38 56,36 74,40 86,46 88,52 82,58 66,62 44,62 28,58",
                                              solid=[circle(78, 46, 1.8, 8)],
                                              detail=[] if q else [op(f"{x},44 {x - 4},40") for x in (40, 50, 60)])]
    return done(out, "gold", 100, 50, "puffer fish", "puffer, anger")


# 07-016 catfish (K008): catfish. The broad flat head with its four long whiskers, the long body
# tapering to a rounded tail, the fin standing on the back near the head. c: lying belly-up, as one
# catfish of the river swims.
def s716(v, q):
    out = [part("54,36c 58,22 66,24 64,36c"), part("16,50c 4,40 2,50 4,60c"),
           part("16,50c 26,44 44,40 64,36 80,36 92,40 96,48 92,56 80,60 60,60 40,58 24,56"),
           part(None, detail=[op("94,50 100,56 98,64"), op("92,54 94,64 90,70"), op("94,46 100,40"), op("90,56 84,66")][: 2 if q else 4])]
    out[2]["solid"] = [circle(84, 44, 1.6, 8)]
    if v == "c":
        out = [xpart(p_, lambda x, y: (x, 96 - y)) for p_ in out]
    return done(out, "stone", 100, 60, "catfish", "catfish")


# 07-017 fish scale (K006): scale. One scale, rounded at its free edge and squared at its root,
# with the growth lines running round it. c: three scales overlapping in a row.
def s717(v, q):
    def sc(dx):
        return part(f"{20 + dx},20c {60 + dx},20c {74 + dx},34 {78 + dx},50 {74 + dx},66 {60 + dx},80c {20 + dx},80c",
                    detail=[] if q else [op(f"{30 + dx},30 {58 + dx},30 {66 + dx},50 {58 + dx},70 {30 + dx},70"),
                                         op(f"{40 + dx},40 {52 + dx},40 {56 + dx},50 {52 + dx},60 {40 + dx},60")])
    out = [sc(0)] if v != "c" else [sc(0), sc(22), sc(44)]
    return done(out, "stone", 60 if v != "c" else 100, 60, "fish scale", "scale")


# 07-018 bivalve shell (L006): shell, pearl. The fan of a river mussel's valve, its ribs running out
# from the hinge, the ears either side of it. c: the shell open, a pearl in it.
def s718(v, q):
    sh = part("50,86c 30,82 14,66 10,46 18,26 34,14 50,10 66,14 82,26 90,46 86,66 70,82",
              detail=[] if q else [op(f"50,84 {50 + 40 * math.sin(math.radians(a))},{48 - 36 * math.cos(math.radians(a))}") for a in (-60, -30, 0, 30, 60)])
    ears = part("36,84c 50,96c 64,84c 50,88c")
    out = [ears, sh]
    if v == "c":
        out.append(tint(part(circle(50, 52, 6, 12)), "linen"))
    return done(out, "linen", 100, 100, "bivalve shell", "shell, pearl")


# 07-019 two fish on a string (Khelathi): catch, a day's fishing. A cord loop from which two fish
# hang by the gill, heads up, one a little lower than the other. c: three fish on the string.
def s719(v, q):
    n = 2 if v != "c" else 3
    out = [tint(part(None, detail=[op("50,4 40,10 34,22"), op("50,4 60,10 66,22")] +
                                  ([op("50,4 50,24")] if n == 3 else [])), "cord")]
    xs = [34, 66] if n == 2 else [30, 50, 70]
    for i, x in enumerate(xs):
        y0 = 22 + (8 if i % 2 else 0)
        f = part(f"{x},{y0}c {x + 7},{y0 + 10} {x + 8},{y0 + 30} {x + 4},{y0 + 48} {x},{y0 + 54}c {x - 4},{y0 + 48} {x - 8},{y0 + 30} {x - 7},{y0 + 10}",
                 solid=[circle(x + 3, y0 + 8, 1.4, 8)], detail=[] if q else [op(f"{x - 6},{y0 + 14} {x},{y0 + 18} {x + 6},{y0 + 14}")])
        t = part(f"{x},{y0 + 52}c {x + 8},{y0 + 64}c {x - 8},{y0 + 64}c")
        out += [t, f]
    return done(out, "stone", 100, 100, "two fish on a string", "catch, a day's fishing")


# 07-020 hippopotamus head (F003): river-horse, the cull. The great head in profile cut at the
# neck: the broad square muzzle, the nostril on top, the small eye on its bump, the little ear.
# Not the river-horse of 05-018 in the water. c: the jaws gaping, the tusks showing.
def s720(v, q):
    if v != "c":
        hd = part("6,92c 10,60 20,34 34,22 46,18 56,22 66,28 80,34 92,42 96,54 94,70 84,78 70,80 56,84 40,92c",
                  detail=[] if q else [op("80,70 90,68"), op("50,60 56,74")],
                  solid=[ellipse(90, 46, 1.6, 1.0, 8, -20)])
    else:
        hd = part("6,92c 10,60 20,34 34,22 46,18 56,22 66,28 80,34 92,42 96,54c 70,56 56,62 70,70 92,74 90,84 72,86 50,90 40,92c",
                  solid=[ellipse(90, 46, 1.6, 1.0, 8, -20), "64,56c 68,48c 70,57c", "70,72c 72,66c 74,73c"])
    bump = part("44,22c 46,10 58,10 58,24c", solid=[circle(51, 16, 1.6, 8)])
    ear = part("28,26c 22,14 30,12 34,22c")
    return done([ear, hd, bump], "pottery", 100, 100, "hippopotamus head", "river-horse, the cull")


register(SIGNS, "07", [("003", s703, 3), ("004", s704, 3), ("005", s705, 3), ("006", s706, 3), ("007", s707, 3),
                       ("008", s708, 3), ("010", s710, 3), ("011", s711, 3), ("012", s712, 3), ("013", s713, 3),
                       ("014", s714, 3), ("015", s715, 3), ("016", s716, 3), ("017", s717, 3), ("018", s718, 3),
                       ("019", s719, 3), ("020", s720, 3)])

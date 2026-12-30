# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 16: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _local, _unit  # noqa: F401


def sign_catch():
    reed = part("9,34c 16,34c 31,8c 24,6c", detail=[op("17,21 23,22")])
    return sign("catch", "the reed-cut", 16, (40, 40), [reed], value="'", note="the catch; ancestor of the Qalezu catch")


def sign_ten():
    w = part("6,38c 7,26 14,16 25,14 36,16 43,26 44,38c", detail=[op("15,28 35,28")])
    return sign("ten", "ten, the gezan", 16, (50, 50), [w], note="the weight-piece of ten qelu")


def S(key, name, box, parts, value=None, note=""):
    return sign(key, name, 16, box, parts, value=value, note=note)


# 16-001 .b the catch: the quick cut, one stroke of the reed with no inner line.
def s001(v, q):
    return dict(quick_cut(sign_catch()), key="catch_b")


# 16-003 .b ten, the gezan: the quick cut, the attestation line run edge to edge across the
# weight-piece.
def s003(v, q):
    w = part("6,38c 7,26 14,16 25,14 36,16 43,26 44,38c", detail=[op("9.6,28c 40.4,28c")])
    return S("ten, the gezan", "ten", (50, 50), [w], value="g-z-n")


def stroke(x, y0, y1, w=7.0, q=False):
    """One numeral stroke: a square-cut bar in the careful form, a reed-cut wedge (full at the
    head, pointed at the foot) in the quick one."""
    a = w / 2
    if not q:
        return part(f"{x - a},{y0}c {x + a},{y0}c {x + a},{y1}c {x - a},{y1}c")
    return part(f"{x - a},{y0}c {x + a},{y0}c {x + a * 0.35},{y1}c {x - a * 0.35},{y1}c")


NUM_L, NUM_GAP, NUM_PITCH, NUM_W = 26.0, 8.0, 13.0, 6.5


def numeral(rows, q):
    """The numeral strokes one to nine, grouped as the Egyptian scribes grouped theirs: one row
    up to four, then two rows (five is three over two), nine as three rows of three. Every
    stroke is the same length in every count, so the numbers read alike; each row is centred.
    Returns (box, parts)."""
    width = max(rows) * NUM_PITCH + 8
    height = len(rows) * NUM_L + (len(rows) - 1) * NUM_GAP + 8
    out = []
    for r, n in enumerate(rows):
        y0 = 4 + r * (NUM_L + NUM_GAP)
        x0 = width / 2 - (n - 1) * NUM_PITCH / 2
        out += [stroke(x0 + k * NUM_PITCH, y0, y0 + NUM_L, NUM_W, q) for k in range(n)]
    return (width, height), out


NUMERALS = {1: [1], 2: [2], 3: [3], 4: [4], 5: [3, 2], 6: [3, 3], 7: [4, 3], 8: [4, 4], 9: [3, 3, 3]}


def num_sign(n, subject, gloss):
    def build(v, q):
        box, parts = numeral(NUMERALS[n], q)
        return S(subject, gloss, box, parts)
    return build


# 16-004 one, 16-005 two, 16-006 three (also the plural), 16-021 seven, and 16-025 to 16-029
# four, five, six, eight and nine: the numeral strokes.
s004 = num_sign(1, "single upright stroke", "one")
s005 = num_sign(2, "two strokes", "two")
s006 = num_sign(3, "three strokes", "three; many, the plural")
s021 = num_sign(7, "seven strokes in two rows", "seven")
s025 = num_sign(4, "four strokes in a row", "four")
s026 = num_sign(5, "five strokes, three over two", "five")
s027 = num_sign(6, "six strokes, three over three", "six")
s028 = num_sign(8, "eight strokes, four over four", "eight")
s029 = num_sign(9, "nine strokes, three rows of three", "nine")


# 16-007 a hundred: the grain measure of 13-018 drawn small and plain, a ring stamped on its
# face: the measure is a hundred.
def s007(v, q):
    body = part("14,22c 86,22c 82,56 80,74 78,92c 22,92c 20,74 18,56", detail=[] if q else [op("17,34 50,35.6 83,34")])
    rim = part("8,14c 92,14c 92,23c 8,23c")
    ring = part(circle(50, 60, 14, 20), show=[(circle(50, 60, 14, 20), True), (circle(50, 60, 8, 16), True)],
                solid=[] if q else [circle(50, 60, 3.0, 10)])
    box, parts = fit_box([body, rim, ring], 60, 64)
    return S("grain measure stamped with a ring", "a hundred", box, parts)


# 16-008 a thousand: the beehive granary of 11-004 drawn plain, a bar laid across its foot.
def s008(v, q):
    dome = part("27,84c 26,62 29,42 36,26 43,15 50,12 57,15 64,26 71,42 74,62 73,84c",
                detail=[] if q else [op("29.5,52 50,55 70.5,52")])
    lid = part("43,13c 57,13c 56,9c 44,9c")
    door = part("43,64c 57,64c 57,84c 43,84c")
    bar = part("12,84c 88,84c 88,94c 12,94c")
    box, parts = fit_box([dome, lid, door, bar], 64, 76)
    return S("granary dome with a bar", "a thousand", box, parts)


# 16-009 ten thousand: a field plot ruled with its furrows, one furrow cut across them.
def s009(v, q):
    plot = plot_kit(6, 6, 94, 74, 4, q)
    cross = part("46,2c 54,2c 54,78c 46,78c")
    box, parts = fit_box([plot, cross], 76, 64)
    return S("field with a cross-furrow", "ten thousand", box, parts)


def oval(tie, q):
    """The surveyor's knotted cord tied round an empty name: lib.cord_parts at q = 100, its twist
    lines dropped in the quick cut."""
    if tie == "left":
        parts = cord_parts(20, 10, 96, 50, "left", 100)
        mw, mh = 100, 60
    else:
        parts = cord_parts(10, 4, 50, 80, "bottom", 100)
        mw, mh = 60, 100
    if q:
        parts = parts[:3] + parts[4:]
    return fit_box(parts, mw, mh)


# 16-011 elongated oval of knotted cord, tie at the left: a royal name, the cord oval.
def s011(v, q):
    box, parts = oval("left", q)
    return S("the cord oval", "a royal name", box, parts)


# 16-012 upright oval of cord, tie at the foot: a royal name in a column.
def s012(v, q):
    box, parts = oval("bottom", q)
    return S("the cord oval, upright", "a royal name in a column", box, parts)


# 16-013 a sign with the chisel cut across it: name struck, unmade. The name-peg tag of 13-042
# with the chisel's gash cut across it from corner to corner.
def s013(v, q):
    tag = tag_kit(50, 4, 82, q)
    gash = "14,30c 40,44 60,58 88,76c 58,64 40,52"
    box, parts = fit_box(tag + [part(gash, solid=[gash])], 100, 100)
    return S("a sign with the chisel cut across it", "name struck", box, parts)


# 16-014 closing bar under a row: total, the closed account. A long bar whose ends turn up,
# closing the row it stands under.
def s014(v, q):
    if not q:
        sil = "4,4c 11,4c 11,15c 89,15c 89,4c 96,4c 96,24c 4,24c"
    else:
        sil = "4,6c 9,6c 11,16c 89,16c 91,6c 96,6c 94,24c 6,24c"
    return S("closing bar under a row", "total", (100, 28), [part(sil)])


# 16-015 gap in a bar: open, an entry not closed. The bar broken in the middle, the two ends cut
# on the slant.
def s015(v, q):
    if not q:
        a, b = part("4,9c 44,9c 40,21c 4,21c"), part("60,9c 96,9c 96,21c 56,21c")
    else:
        a, b = part("4,15c 8,9c 42,9c 40,21c 8,21c"), part("58,9c 92,9c 96,15c 92,21c 56,21c")
    return S("gap in a bar", "open", (100, 30), [a, b])


# 16-016 unbroken bar: closed, performed.
def s016(v, q):
    sil = "4,9c 96,9c 96,21c 4,21c" if not q else "4,15c 10,9c 90,9c 96,15c 90,21c 10,21c"
    return S("unbroken bar", "closed, performed", (100, 30), [part(sil)])


# 16-018 stroke with a notch: here ends, the end of a text. An upright stroke with a notch cut
# into its forward edge.
def s018(v, q):
    sil = "9,4c 21,4c 21,30c 13,37c 21,44c 21,66c 9,66c" if not q else "9,4c 21,4c 21,33c 13,33c 13,41c 21,41c 21,66c 9,66c"
    return S("stroke with a notch", "here ends", (30, 70), [part(sil)])


# 16-019 cross-stroke over a rolled line: sealed, warded. A cord rolled once into a loop, a bar
# laid across the loop and pinning it.
def s019(v, q):
    if not q:
        line = band("4,44 26,44 40,42 50,34 50,22 42,16 34,22 36,34 48,42 62,44 96,44", 3.6, 3.6, step=2.0)
    else:
        line = band("4,44 30,44 42,40 46,30 40,20 30,24 32,36 46,44 96,44", 3.6, 3.6, step=2.0)
    bar = "36,6c 46,6c 46,58c 36,58c" if not q else "38,6c 46,6c 46,58c 38,58c"
    return S("cross-stroke over a rolled line", "sealed, warded", (100, 62), [part(line), part(bar)])


# 16-022 row of small reed-cuts: the everyday alphabet (Qalezu), q-l-z. Four catches of the reed
# (16-001) cut in a row: the bureaus' quick hand.
def s022(v, q):
    base = sign_catch()["parts"]
    out = []
    for k in range(4):
        dx = 4 + k * 24
        for p_ in base:
            out.append(xpart(dict(p_, detail=[]), lambda x, y, dx=dx: (dx + x * 0.62, y * 0.62)))
    if not q:
        out.append(part("6,26c 98,26c 98,28.5c 6,28.5c"))
    box, out = fit_box(out, 100, 40)
    return S("row of small reed-cuts", "the everyday alphabet", box, out, value="q-l-z")


# 16-024 the year of the reign: the regnal year. A Khelathi design: the two-headed serpent of
# the Gar-Au's crown (15-007) bent into its U, holding a ring of twelve nicks, the year's twelve
# months, with the first month marked. The serpent makes it the sovereign's year, counted again
# from each crowning; 09-019, the ring of thirty-six nicks with no serpent, is the year of the
# count.
def s024(v, q):
    body_ = band("18,26 16,48 28,72 50,80 72,72 84,48 82,26", 5.4, 5.4, step=1.0)
    out = [part(body_, solid=[body_])]
    for hx, hy, ang in ((19, 24, -150.0), (81, 24, -30.0)):
        hd = T("-3,-4.6c 6,-5.6 14,-4 18,0 14,4 6,5.6 -3,4.6c", hx, hy, ang, 1.0)
        ex, ey = T("9,-0.6", hx, hy, ang, 1.0)[0][:2]
        out.append(part(hd, solid=[] if q else [circle(ex, ey, 1.8, 8)]))
    cx, cy, r0, r1 = 50, 44, 22.0, 14.0
    ring = part(circle(cx, cy, r0, 32), show=[(circle(cx, cy, r0, 32), True), (circle(cx, cy, r1, 28), True)])
    nicks = []
    n = 12
    for k in range(1, n):
        a = math.radians(-90 + 360 * k / n)
        nicks.append(op([(cx + (r1 + 0.8) * math.cos(a), cy + (r1 + 0.8) * math.sin(a), False),
                         (cx + (r0 - 0.8) * math.cos(a), cy + (r0 - 0.8) * math.sin(a), False)]))
    if q:
        nicks = nicks[2::3]
    ring["detail"] = nicks
    first = f"{cx - 1.6},{cy - r0 + 0.4}c {cx + 1.6},{cy - r0 + 0.4}c {cx + 1.6},{cy - r1 - 0.4}c {cx - 1.6},{cy - r1 - 0.4}c"
    ring["solid"] = [first]
    out.append(ring)
    box, out = fit_box(out, 100, 100)
    return S("year of the reign", "the regnal year", box, out,
             note="new in batch 7 (owner ruling): Khelathi, distinct from 09-019")


# 16-030 the empty pan: nothing remains, the account is level, zero. A concept sign, not a
# digit: the numerals are additive and have no zero. A lone balance pan hung empty from its
# three cords and ring, with no beam, so it stands apart from the balances 13-002 and 13-033
# and from the pan with a heart, 04-023. The ancestor of Qalezu's everyday nought, which is
# drawn as the same deep, empty pan.
def s030(v, q):
    ring = part(circle(50, 10, 5.0, 14), show=[(circle(50, 10, 5.0, 14), True)] + ([] if q else [(circle(50, 10, 2.2, 10), True)]))
    cords = part(None, detail=[op("47,14.5 18,58"), op("53,14.5 82,58")] + ([] if q else [op("50,15 50,58")]))
    pan = part("14,58c 86,58c 84,72 74,84 60,90 50,91 40,90 26,84 16,72",
               detail=[] if q else [op("15.4,64 50,66.4 84.6,64")])
    rim = part("10,55c 90,55c 90,60c 10,60c")
    return S("the empty pan", "nothing remains, the account level, zero", (100, 96), [cords, ring, pan, rim])


SIGNS = {
    "16-001.a": sign_catch,
    "16-003.a": sign_ten,
    "16-001.b": lambda: s001("b", True),
    "16-003.b": lambda: s003("b", True),
}
for _id, _fn in (("004", s004), ("005", s005), ("006", s006), ("007", s007), ("008", s008), ("009", s009),
                 ("025", s025), ("026", s026), ("027", s027), ("028", s028), ("029", s029), ("011", s011), ("012", s012), ("013", s013),
                 ("014", s014), ("015", s015), ("016", s016), ("018", s018), ("019", s019), ("021", s021),
                 ("022", s022), ("024", s024), ("030", s030)):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"16-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 2 ========================================================================================


# 16-031 a tally rod with a cord tied at one nick: the ordinal marker, the Nth. An upright rod
# with five nicks cut in its right side, a loop of cord tied round it at the top nick and the two
# ends hanging.
def s031(v, q):
    edge = [(10, 4, True), (19, 4, True)]
    for y in (16, 28, 40, 52, 64):
        edge += [(19, y - 3, True), (15.5, y, True), (19, y + 3, True)]
    edge += [(19, 76, True), (10, 76, True)]
    rod_ = part(edge, detail=[] if q else [op("13,8 13,72")])
    loop = part(band("22,15 14,16.4 6,18", 3.0, 3.0, "round", "round"))
    ends = [part(band("6,18 3,26 4.5,34", 2.6, 2.4, "butt", "round")),
            part(band("7,19 7.5,28 6,36", 2.6, 2.4, "butt", "round"))]
    return S("tally rod with a cord tied at one nick", "the ordinal marker", (30, 80), [rod_] + ends + [loop])


for _id, _fn in (("031", s031),):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"16-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 3 ========================================================================================

from g01 import register  # noqa: E402


# 16-002 short bar under a sign (Khelathi): doubled, repeated; a mark, not a consonant. A short
# level bar, half the width of the closing bar, set low.
def s1602(v, q):
    bar = stroke(0, 0, 0)  # noqa: F841
    sil = "6,4c 34,4c 34,11c 6,11c" if not q else "6,4c 34,4c 31,11c 9,11c"
    return S("short bar under a sign", "doubled, repeated", (40, 15), [part(sil)])


# 16-010 a bar cut across a disk (Khelathi): half. A disk, and a bar laid level across its middle
# reaching past it on both sides.
def s1610(v, q):
    disk = part(circle(30, 30, 22, 28))
    bar = part("2,26c 58,26c 58,34c 2,34c")
    return S("a bar cut across a disk", "half", (60, 60), [disk, bar])


# 16-017 two short hooks (Khelathi): again, repeated. Two small hooks side by side, each a short
# upright stroke turned over at its head toward the right.
def s1617(v, q):
    out = []
    for x in (10, 28):
        out.append(part(band(f"{x},38 {x},16 {x + 2},10 {x + 7},9 {x + 10},13", 5.0, 4.0 if not q else 2.4, "butt", "butt", step=1.0)))
    return S("two short hooks", "again, repeated", (46, 44), out)


# 16-020 single straight line (Khelathi): the word is a picture; the sign stands for itself. One
# thin upright line the full height of the quadrat. Not the numeral stroke of 16-004, which is
# short and thick.
def s1620(v, q):
    sil = "8,4c 12,4c 12,96c 8,96c" if not q else "8,4c 12,4c 11,96c 9,96c"
    return S("single straight line", "the sign stands for itself", (20, 100), [part(sil)])


# 16-023 a row of carved signs (Khelathi): the sacred hand. A small framed panel, as a block of
# inscription is cut, holding three signs in a row: the sun's disk, a ripple of water and a reed.
def s1623(v, q):
    frame = part("4,20c 96,20c 96,80c 4,80c", show=[(parse("4,20c 96,20c 96,80c 4,80c"), True)] +
                 ([] if q else [(parse("8,24c 92,24c 92,76c 8,76c"), True)]))
    sun = part(circle(24, 50, 10, 20), solid=[circle(24, 50, 10, 20)])
    water = part(None, detail=[ripple(40, 62, 46, 2.4, 3), ripple(40, 62, 56, 2.4, 3)])
    reed = part("78,70c 80,70c 80,40c 84,32 80,28 78,34 78,40c")
    return S("a row of carved signs", "the sacred hand", (100, 100), [tint(frame, "stone"), tint(sun, "gold"), water, tint(reed, "plant")])


register(SIGNS, "16", [("002", s1602, 2), ("010", s1610, 2), ("017", s1617, 2), ("020", s1620, 2), ("023", s1623, 2)])

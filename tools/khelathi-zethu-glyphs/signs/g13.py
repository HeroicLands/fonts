# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 13: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _local, _unit  # noqa: F401


def sign_plumb():
    bar = part("10,4c 40,4c 40,10c 10,10c")
    cord = part(None, detail=[op("25,10 25,58")])
    ring = part(circle(25, 60.5, 2.5, 10))
    bob = part("25,63 31,68 34,78 31,88 25,94c 19,88 16,78 19,68", detail=[op("17.2,74 25,75.5 32.8,74")])
    return sign("plumb", "the plumb-line", 13, (50, 100), [bar, cord, ring, bob], value="l", note="ancestor of Qalezu l")


def sign_beam():
    post = part("46,32c 54,32c 55,92c 45,92c")
    fork = part("42,22c 46,32c 54,32c 58,22c 55,22c 51,29c 49,29c 45,22c")
    foot = part("32,92c 68,92c 68,97c 32,97c")
    beam = part(band("6,40 28,30 50,26 72,30 94,40", 3.8, 3.8, "round", "round"))
    cords = part(None, detail=[op("8,41 8,64"), op("92,41 92,64")])
    weights = [part("3,64c 13,64c 15,76c 1,76c", detail=[op("4,70 14,70")]), part("87,64c 97,64c 99,76c 85,76c", detail=[op("86,70 96,70")])]
    return sign("beam", "the weigh-beam", 13, (100, 100), [post, foot, beam, fork, cords] + weights, value="m",
                note="ancestor of Qalezu m")


def sign_peg():
    shaft = part("21,22c 29,22c 29,80c 25,97c 21,80c")
    collar = part("19.5,28c 30.5,28c 30.5,33c 19.5,33c")
    ring = part(circle(25, 14, 8, 16), show=[(circle(25, 14, 8, 16), True), (circle(25, 14, 4.6, 12), True)])
    cordp = part(band("32,18 40,30 42,46 36,60", 2.6, 2.6, "butt", "butt"))
    knot = part(circle(36, 61.5, 2.2, 8), solid=[circle(36, 61.5, 2.2, 8)])
    return sign("peg", "the surveyor's peg", 13, (50, 100), [cordp, shaft, collar, ring, knot], value="q",
                note="ancestor of Qalezu q")


def sign_gauge():
    post = part("20,4c 29,4c 29,92c 20,92c")
    ticks = [part(f"10,{y}c 20,{y}c 20,{y + 4}c 10,{y + 4}c") for y in (18, 38, 58)]
    wave = part(band("5,52 10,49 15,52 20,55 25,52 30,49 35,52 40,55 45,52", 3.0, 3.0))
    foot = part("12,92c 38,92c 38,97c 12,97c")
    return sign("gauge", "the flood-gauge", 13, (50, 100), [post] + ticks + [foot, wave], value="kh",
                note="ancestor of Qalezu kh")



def S(key, name, box, parts, value=None, note=""):
    return sign(key, name, 13, box, parts, value=value, note=note)


def inv(x, y):
    """Sign units to the canon units the figure-scale prop kits take."""
    return (x / U, -y / U)


def dots(pts, r=1.6):
    """Small solid flecks: grains, chips, dust."""
    return [part(circle(x, y, r, 8), solid=[circle(x, y, r, 8)], knock=False) for x, y in pts]


# 13-001 .b plumb-line: the quick cut, the ring and the bob's girth line dropped.
def s001b():
    sg = sign_plumb()
    bar, cord, ring, bob = sg["parts"]
    return dict(sg, parts=[bar, cord, dict(bob, detail=[])], key="plumb_b")


# 13-002 .b weigh-beam: the quick cut, no fork at the post head and the weights left plain.
def s002b():
    sg = sign_beam()
    post, foot, beam, fork, cords, w1, w2 = sg["parts"]
    return dict(sg, parts=[post, foot, beam, cords, dict(w1, detail=[]), dict(w2, detail=[])], key="beam_b")


# 13-003 .b surveyor's peg: the quick cut, the ring left open and the cord's knot dropped.
def s003b():
    shaft = part("21,22c 29,22c 29,80c 25,97c 21,80c")
    collar = part("19.5,28c 30.5,28c 30.5,33c 19.5,33c")
    ring = part(circle(25, 14, 8, 16), show=[(circle(25, 14, 8, 16), True), (circle(25, 14, 4.6, 12), True)])
    cordp = part(band("32,18 40,30 42,46 36,60", 2.6, 2.6, "butt", "round"))
    return S("the surveyor's peg", "survey, boundary", (50, 100), [cordp, shaft, collar, ring], value="q")


# 13-004 .b flood-gauge: the staff driven into the bank without its foot, pointed at the base.
def s004b():
    post = part("20,4c 29,4c 29,88c 24.5,97c 20,88c")
    ticks = [part(f"10,{y}c 20,{y}c 20,{y + 4}c 10,{y + 4}c") for y in (18, 38, 58)]
    wave = part(band("5,52 10,49 15,52 20,55 25,52 30,49 35,52 40,55 45,52", 3.0, 3.0))
    return S("the flood-gauge", "gauge, level", (50, 100), [post] + ticks + [wave], value="kh")


# 13-005 grain scoop: scoop, measure of grain; the sound t. The deep wooden scoop of the
# granary, its handle rising forward from the rim,
def s005(v, q):
    box, parts = fit_box(scoop_kit(40, 40, 56, q), 100, 100)
    return S("grain scoop", "scoop, measure", box, parts, value="t")


# 13-006 grain scoop heaped: heaped measure; the sound d. The same scoop with the grain
# mounded above its rim.
def s006(v, q):
    box, parts = fit_box(scoop_kit(40, 40, 56, q, heap=True), 100, 100)
    return S("grain scoop heaped", "heaped measure", box, parts, value="d")


def sickle_full(f, q):
    """The bronze sickle drawn at sign size through the map f: a bound grip with a pommel, and
    the crescent blade sweeping forward and up, its tip turned back, the edge on the inside and
    toothed in the full form."""
    F = lambda spec: [(*f(x, y), c) for x, y, c in parse(spec)]
    grip = part(F("8,80c 32,77c 33,88c 9,91c"), detail=[] if q else [op(F("17,79c 18,90c")), op(F("23,78.3c 24,89.4c"))])
    pommel = part(F("2,79c 9,78.5c 10,91.5c 3,92c 1,85.5"))
    edge = [] if q else [op(F(f"{x0},{y0}c {x1},{y1}c")) for x0, y0, x1, y1 in
                         ((42, 67.2, 41, 71.6), (52, 63.6, 50, 67.8), (61, 58, 58.4, 61.6), (68.6, 50.6, 65.4, 53.4), (74.4, 41.6, 70.8, 43.6))]
    blade = part(F("31,76c 50,73 68,64 82,50 90,34 91,20 85,10 74,4c 79,14 79,28 73,42 58,57 31,69c"), detail=edge,
                 solid=[ellipse(*f(31.5, 82.5), 1.8, 1.8, 8)] if not q else [])
    return [blade, grip, pommel]


# 13-007 sickle: sickle, cut; the sound k. The bronze sickle of the harvest signs at full size:
# the grip, the crescent blade sweeping forward and up to a tip turned back, the rivet at the
# grip.
def s007(v, q):
    return S("sickle", "sickle, cut", (92, 96), sickle_full(lambda x, y: (x, y), q), value="k")


# 13-008 sickle with its sheaf: sheaf-cut; the sound g. The sickle laid before the sheaf it has
# cut, the sheaf standing behind the blade.
def s008(v, q):
    sheaf = sheaf_kit(30 / U, -52 / U, 0, 2.55, q, ears=True)
    sk = sickle_full(lambda x, y: (26 + x * 0.72, 30 + y * 0.72), q)
    return S("sickle with its sheaf", "sheaf-cut", (96, 100), sheaf + sk, value="g")


# 13-009 net float on its cord: net, float; the sound n. A wooden float, rounded, lashed upright
# on the head-rope of a net.
def s009(v, q):
    cord = part(band("3,72 50,71 97,72", 3.6, 3.6, "round", "round"),
                detail=[] if q else [op(f"{x},70.2 {x + 2.4},73.8") for x in range(8, 94, 7) if not 40 < x < 60])
    flt = part(ellipse(50, 42, 17, 25, 24), detail=[] if q else [op("38,28 50,25 62,28"), op("35,44 50,46 65,44")])
    lash = "45,62c 55,62c 55,74c 45,74c"
    ends = [] if q else [part(circle(x, 72, 3.2, 10), solid=[circle(x, 72, 3.2, 10)]) for x in (6, 94)]
    return S("net float on its cord", "net, float", (100, 80), [cord, flt, part(lash, solid=[] if q else [lash])] + ends, value="n")


# 13-010 gauge with its float: gauge, read the level; the sound gh. The flood-gauge with a
# float riding the water, tied to the staff by a running ring so that it rises with the flood.
def s010(v, q):
    sg = sign_gauge()
    post, t1, t2, t3, foot, wave = sg["parts"]
    flt = part(ellipse(39.5, 45.5, 9.5, 6.0, 18), detail=[] if q else [op("31.5,45.5 47.5,45.5")])
    ring = part("18,41c 31,41c 31,44.5c 18,44.5c")
    tie = part(None, detail=[op("31,43 33.5,44.5")])
    parts = [post, t1, t2, t3] + ([foot] if not q else []) + [wave, tie, flt, ring]
    return S("gauge with its float", "read the level", (50, 100), parts, value="gh")


# 13-011 winnowing fan: winnow, separate; the sound f. The reed winnowing tray of the threshing
# floor, which has no handle: a flat woven scoop seen from above, its back and sides raised in a
# bound rim and its front open in a straight lip. It is gripped by the rim and tipped so the grain
# runs off the lip. a: the floor's weave checked, the rim's bindings, the hand at the rim.
# b: the quick cut, the weave as a few strands and no hand.
def _dense(pts, n=12):
    out = []
    for sg in spline(pts, True):
        out += [bez(sg, k / n) for k in range(n)]
    return out


def s011(v, q):
    cx, cy, ang = 44, 44, -42
    f = lambda spec: T(spec, cx, cy, ang, 1.0)
    floor_spec = "-30,22c -19,-24 -12,-28 12,-28 19,-24 30,22c"
    rim_spec = ("-37,25c -26,-28 -16,-35 16,-35 26,-28 37,25c 30,25c 30,22c 19,-24 12,-28 -12,-28 -19,-24 "
                "-30,22c -30,25c")
    rim = part(f(rim_spec))
    floor = part(f(floor_spec))
    poly = _dense(f(floor_spec))
    det = []
    if not q:
        for u in range(-60, 61, 8):
            for sg in (-1, 1):
                a = T(f"{u - sg * 30},-40", cx, cy, ang)[0][:2]
                b = T(f"{u + sg * 30},30", cx, cy, ang)[0][:2]
                ln = clip_line(poly, a, b)
                if ln is not None:
                    det.append(ln)
        for x, y in ((-31, 0), (31, 0), (-18, -31.5), (18, -31.5), (0, -31.5)):
            nx, ny = (1, 0.2) if abs(y) < 10 else (0, 1)
            det.append((f(f"{x - nx * 3.2},{y - ny * 3.2} {x + nx * 3.2},{y + ny * 3.2}"), False))
        rim["detail"] = det[-5:]
        det = det[:-5]
    else:
        for u in (-12, 0, 12):
            det.append((f(f"{u * 0.6},-26 {u * 1.4},20"), False))
    floor["detail"] = det
    out = [floor, rim]
    out += dots([(65, 67), (73, 63), (67, 76), (76, 72), (71, 85), (79, 82), (75, 94)] if not q
                else [(67, 68), (71, 80), (74, 92)], 2.0)
    if not q:
        gx, gy = T("-33.5,-6", cx, cy, ang)[0][:2]
        arm = part(band(f"{gx - 20},{gy - 2} {gx - 9},{gy - 1} {gx},{gy}", 8.0, 7.4, "butt", "butt"))
        fist = hand_kit(gx, gy, 4, 7.4, "fist", False, q)
        out = [arm] + out + [fist]
    box, out = fit_box(out, 100, 100)
    return S("winnowing fan", "winnow", box, out, value="f")

# 13-012 well bucket on its hook: draw water; the sound w. A leather bucket on a bronze bail,
# hung from the hook at the end of the well rope.
def s012(v, q):
    out = []
    if not q:
        out.append(part(band("54,1 54,11", 2.6, 2.6), detail=[op("52.7,4 55.3,6"), op("52.7,8 55.3,10")]))
    hook = part(band("54,10 54,23 52.5,29.5 49,31.5 45.5,29.5 44.5,23", 3.4, 2.6, "butt", "round"))
    bail = part(band("27,48 31,38 40,32.5 49,30.5 58,32.5 67,38 71,48", 2.4, 2.4, "round", "round"))
    rim = part("24,44c 76,44c 76,51c 24,51c")
    body = part("27,51c 73,51c 71,70 70,84 66,93c 34,93c 30,84 29,70",
                detail=[] if q else [op("28.6,64 50,65.5 71.4,64"), op("29.6,80 50,81.5 70.4,80")])
    out += [bail, hook, body, rim]
    return S("well bucket on its hook", "draw water", (100, 96), out, value="w")


# 13-013 fish leister with one barb: spear a fish; the sound y. The fisherman's light spear held
# upright: a bone point bound to the shaft, one barb turned back from it on the forward side.
def s013(v, q):
    shaft = part(band("25,96 25,60 25,38", 6.0, 6.4, "round", "butt"))
    point = part(band("25,40 25,20 25,3", 7.0, 4.0, "butt", "point"))
    barb = part(band("26.5,8 32,11 36,18 37,28", 4.2, 1.2, "butt", "point"))
    bind = "21,33c 29,33c 29,42c 21,42c"
    parts = [shaft, point, barb, part(bind, detail=[] if q else [op("21,36c 29,36c"), op("21,39c 29,39c")])]
    if not q:
        parts[1]["detail"] = [op("25,30 25,13")]
    return S("fish leister with one barb", "spear a fish", (50, 100), parts, value="y")


# 13-014 scoop with the umbel's stem rising from it: the sound tj. The grain scoop, its handle
# given over to the papyrus umbel: the stem stands from the bowl and droops under its cap.
def s014(v, q):
    import g08
    um = g08.sign_umbel()["parts"] if not q else g08.umbel_quick()["parts"]
    um = [p for p in um if p is not None]
    if not q:
        um = um[:7] + um[9:]
    k = 0.6
    um = moved(um, lambda x, y: (58 + (x - 25) * k, 62 + (y - 96) * k))
    sc = scoop_kit(40, 64, 50, q, handle=False)
    box, parts = fit_box(um + sc, 100, 100)
    return S("scoop with the umbel's stem rising from it", "scoop and stem", box, parts, value="tj")


# 13-015 small weight-piece: a qelu, one; q-l, also the figure one. The dome-backed stone
# weight of the scale signs, set on its flat base; in the full form the single cut that marks it
# as one qelu.
def s015(v, q):
    dome = part("5,36c 6,24 13,14 25,11 37,14 44,24 45,36c", detail=[] if q else [op("25,19c 25,31c")])
    base = part("3,35c 47,35c 47,39c 3,39c")
    return S("small weight-piece", "a qelu, one", (50, 42), [dome, base], value="q-l")


# 13-016 survey cord on its reel: cord, measure. The surveyor's reel seen from the side: the
# cord wound between two cheeks on an axle, its end paid out to the right, knotted at each
# measure.
def s016(v, q):
    stubs = [part("3,46c 10,46c 10,54c 3,54c"), part("50,46c 56,46c 56,54c 50,54c")]
    wind = part("15,30c 45,30c 45,70c 15,70c",
                detail=[] if q else [op(f"{x},30c {x + 6},70c") for x in (16, 22, 28, 34)] + [op("40,30c 44,50c")])
    cheeks = [part("9,18c 16,18c 16,82c 9,82c"), part("44,18c 51,18c 51,82c 44,82c")]
    pay = part(band("44,32 60,34 76,38 96,40", 2.6, 2.6, "butt", "round"))
    knots = [] if q else dots([(62, 34.5), (79, 38.4)], 2.4)
    tag = [part(circle(96, 40, 3.0, 10))] if not q else []
    return S("survey cord on its reel", "cord, measure", (100, 88), stubs + [pay, wind] + cheeks + knots + tag)


# 13-017 cubit rod: rod, measure. The squared rod of the Measure, cut into seven palms, the last
# palm cut again into fingers; pierced at the near end to hang.
def s017(v, q):
    rod_ = part("3,7c 97,7c 97,17c 3,17c")
    det = []
    for k in range(1, 7):
        x = 3 + 94 * k / 7
        det.append(op(f"{x},7c {x},{17 if k % 2 == 0 and not q else 12.5}c"))
    if not q:
        for j in range(1, 4):
            x = 3 + 94 * 6 / 7 + 94 / 7 * j / 4
            det.append(op(f"{x},7c {x},10c"))
    rod_["detail"] = det
    parts = [rod_]
    if not q:
        parts.append(part(None, show=[(circle(8, 12, 2.0, 10), True)]))
    return S("cubit rod", "rod, measure", (100, 24), parts)


# 13-018 grain measure: a measure of grain (mazgar). The standard wooden measure of the
# storehouse, banded and lugged, filled level and the strike laid across its mouth.
def s018(v, q):
    lugs = [part("8,38c 18,38c 18,48c 8,48c"), part("82,38c 92,38c 92,48c 82,48c")]
    body = part("16,32c 84,32c 81,60 80,76 78,92c 22,92c 20,76 19,60",
                detail=[] if q else [op("17.6,52 50,53.6 82.4,52"), op("20,72 50,73.6 80,72")])
    rim = part("13,27c 87,27c 87,34c 13,34c")
    out = lugs + [body, rim]
    if not q:
        out.append(part(band("4,26.5 50,26 96,25.5", 4.2, 4.2, "round", "round")))
    return S("grain measure", "a measure of grain", (100, 96), out)


# 13-021 adze: adze, cut wood. The Khelathi adze at full size: the haft to its knee, the
# narrow blade lashed along the foot.
def s021(v, q):
    box, parts = fit_box(adze_kit((0, 0), (1.3, 7.4), (5.6, 5.6), q), 100, 100)
    return S("adze", "adze, cut wood", box, parts)


# 13-022 stone maul: maul, hew. The quarryman's maul: an egg of hard stone grooved round its
# waist and bound into the fork of a short haft, the haft's end showing above it.
def s022(v, q):
    haft = part(band("38,97 44,60 50,24 53,6", 7.0, 6.0, "round", "round"))
    stone = part("22,30 26,20 38,14 56,13 72,17 80,26 79,36 70,44 54,46 36,44 25,38",
                 detail=[] if q else [op("30,24 33,30 32,38"), op("68,20 72,28 70,38")])
    groove = "47,15c 56,14c 55,45c 46,45c"
    lash = [part(polyband("42,48c 58,50c", 3.0), solid=[polyband("42,48c 58,50c", 3.0)] if not q else [])]
    return S("stone maul", "maul, hew", (100, 100), [haft, stone, part(groove, solid=[groove] if not q else [])] + lash)


# 13-024 axe: axe. The Khelathi axe: a cast blade with its own socket on the haft, the cheeks
# flaring to a broad curved edge.
def s024(v, q):
    box, parts = fit_box(axe_kit((40, 96), (34, 8), 1.0, q), 100, 100)
    return S("axe", "axe", box, parts)


# 13-025 bow and arrow: bow. The self-bow upright, its belly forward, an arrow laid across it
# on the string, pointing ahead.
def s025(v, q):
    parts = bow_kit((0, 0), 11.0, None, q) + arrow_kit((-2.2, 0), (5.2, 0), q)
    box, parts = fit_box(parts, 100, 100)
    return S("bow and arrow", "bow", box, parts)


# 13-026 long spear: spear, the Long Spear. The Khelathi spear at its length, slanting up
# toward the line's start: leaf blade on a bound socket, butt-spike.
def s026(v, q):
    box, parts = fit_box(spear_kit((0, 0), (9.0, 9.0), q, 2.8), 100, 100)
    return S("long spear", "spear, the Long Spear", box, parts)


# 13-027 shield: shield. The tall Khelathi shield with canted corners, boss and studded bands.
def s027(v, q):
    box, parts = fit_box(shield_kit(0, 0, 4.4, 7.2, q), 100, 100)
    return S("shield", "shield", box, parts)


def _inside(poly, x, y):
    c = False
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i - 1][:2], poly[i][:2]
        if (y0 > y) != (y1 > y) and x < x0 + (x1 - x0) * (y - y0) / (y1 - y0):
            c = not c
    return c


def clip_line(poly, a, b, inset=0.0, n=240):
    """The stretch of segment a-b that lies inside the polygon, as an open path, or None."""
    pts = [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n + 1)]
    ins = [i for i, (x, y) in enumerate(pts) if _inside(poly, x, y)]
    if len(ins) < 2:
        return None
    return op([(*pts[ins[0]], True), (*pts[ins[-1]], True)])


# 13-029 net: net, snare. A drag-net hung from its head-rope: floats along the head, the diamond
# mesh sagging to a foot-rope weighted with sinkers.
def s029(v, q):
    ys = lambda x: 82 - 14 * ((x - 50) / 42) ** 2
    bottom = [(x, ys(x), False) for x in range(92, 7, -4)]
    sil = [(5, 18, True), (95, 18, True), (92, 68, True)] + bottom[1:-1] + [(8, 68, True)]
    step = 14 if not q else 28
    det = []
    for k in range(-6, 14):
        x0 = 5 + k * step
        for sgn in (1, -1):
            a = (x0, 18)
            b = (x0 + sgn * 70, 88)
            ln = clip_line(sil, a, b)
            if ln is not None:
                det.append(ln)
    net = part(sil, detail=det)
    head = part(band("2,17 50,16 98,17", 3.2, 3.2, "round", "round"))
    floats = [part(ellipse(x, 16.5, 6.5, 4.2, 14)) for x in (18, 50, 82)]
    sinkers = dots([(x, ys(x) + 1.5) for x in (14, 32, 50, 68, 86)], 2.6)
    return S("net", "net, snare", (100, 90), [net, head] + floats + sinkers)


# 13-030 sacred harpoon with a cord: harpoon (Chelsur). The harpoon of the cull at full size,
# level and pointing ahead: the bone head with two barbs bound to the shaft, the retrieving
# line tied below the head, led back and coiled under the butt.
def s030(v, q):
    shaft = part(band("4,22 40,22 70,22", 5.4, 5.4, "round", "butt"))
    head = part("68,19.5c 76,19.5c 79,13c 81,19.2c 87,19.4c 89,13.5c 91,19.6c 99,22c 68,25c",
                detail=[] if q else [op("71,22 95,22")])
    bind = "66,18.5c 72,18.5c 72,25.5c 66,25.5c"
    out = [shaft, head, part(bind, solid=[bind] if not q else [])]
    if q:
        out.insert(0, part(None, detail=[op("69,25 58,34 40,40 22,40 10,34")]))
    else:
        line = op("69,25 60,33 48,38 36,40.5")
        coil = [(ellipse(cx, 46, 8, 9.5, 20), True) for cx in (32, 24, 16)]
        out.insert(0, part(None, detail=[line] + coil))
    return S("sacred harpoon with a cord", "harpoon", (100, 58), out)


# 13-032 stamp seal: seal, warrant (qathur), q-th-r. The Khelathi stamp seal: pierced knob,
# stepped cone, flat face; in the full form hung on its cord.
def s032(v, q):
    parts = seal_kit(0, 0, 1.0, q)
    if not q:
        u = U
        cord = [op([(-0.12 * u, 0.5 * u, True), (-0.3 * u, -0.1 * u, False), (0, -0.55 * u, True)]),
                op([(0.12 * u, 0.5 * u, True), (0.3 * u, -0.1 * u, False), (0, -0.55 * u, True)]),
                op([(0, -0.55 * u, True), (0.12 * u, -1.0 * u, False), (0.45 * u, -1.35 * u, True)])]
        k = ellipse(0, -0.55 * u, 0.13 * u, 0.1 * u, 8)
        parts.insert(0, part(None, detail=cord))
        parts.append(part(k, solid=[k]))
    box, parts = fit_box(parts, 70, 100)
    return S("stamp seal", "seal, warrant", box, parts, value="q-th-r")


# 13-033 balance with two pans: the weighing (halzat). The standing balance of the market and
# the court, level; in the full form a weight-piece in one pan and grain in the other.
def s033(v, q):
    parts = balance_kit(0, 0, 7.0, 6.4, q)
    if not q:
        parts.append(weight_kit(-3.2, 4.4, 0.75))
        parts.append(part(CP("2.3,4.4c 4.1,4.4c 3.8,4.9 3.2,5.15 2.6,4.9"),
                          solid=[ellipse(*C(x, y), 0.13 * U, 0.09 * U, 8) for x, y in ((2.9, 4.65), (3.4, 4.7), (3.15, 4.92))]))
    box, parts = fit_box(parts, 100, 100)
    return S("balance with two pans", "the weighing", box, parts)


# 13-034 bronze token on a loop: licence, token of a guild. A round bronze token cast with a
# lug, hung on a cord loop; in the full form the guild's stamp struck on its face.
def s034(v, q):
    loop = part(None, detail=[op("25,40 17,26 19,15 25,11 31,15 33,26 25,40")])
    lug = part(circle(25, 42, 4.6, 12), show=[(circle(25, 42, 4.6, 12), True), (circle(25, 42, 2.2, 8), True)])
    disc = part(circle(25, 67, 20, 28), detail=[] if q else [(circle(25, 67, 14, 24), True)])
    out = [loop, lug, disc]
    if not q:
        sq = "21,63c 29,63c 29,71c 21,71c"
        out.append(part(sq, solid=[sq]))
        out += dots([(25, 56.5), (25, 77.5), (14.5, 67), (35.5, 67)], 1.3)
    return S("bronze token on a loop", "licence, guild token", (50, 92), out)


# 13-035 tally rod being cut: tax, the impost (degan), d-g-n. A tally stick notched along its top
# edge, the knife biting a fresh notch at the end.
def s035(v, q):
    top = [(3, 52, True)]
    for x in (14, 24, 34, 44, 54, 64):
        top += [(x - 3, 52, True), (x, 57, True), (x + 3, 52, True)]
    top += [(71, 52, True), (74, 55.5, True), (76, 52, True), (97, 52, True), (97, 62, True), (3, 62, True)]
    rod_ = part(top, detail=[] if q else [op("8,58.5 30,59 52,58.5"), op("60,59.5 92,59")])
    grip = part(band("96,6 91,15 87,23", 6.0, 6.4, "round", "butt"),
                detail=[] if q else [op("91.2,11.6 96.4,14.4"), op("88.8,16.8 94,19.6")])
    blade = part("84,21c 91,25c 89,36 83,46 75,54c")
    knife = [blade, grip]
    chips = [] if q else dots([(80, 47), (84, 44.5)], 1.2)
    return S("tally rod being cut", "the tax", (100, 66), [rod_] + knife + chips, value="d-g-n")


# 13-036 furnace with a bellows: forge (melnu), m-l-n. A domed clay furnace on the ground, fire
# at its mouth and flame from its throat; a skin bellows behind it blowing through a clay pipe.
def s036(v, q):
    ground = part("2,88c 98,88c 98,92c 2,92c")
    bag = part("6,88c 4,82 6,77 14,72 22,71 29,75 33,82 33,88c",
               detail=[] if q else [op("10,76 17,74.5 24,76")])
    tie = "4,66c 10,66c 10,71c 4,71c"
    handle = [part(band("2,75 18,66", 2.6, 2.6, "round", "round")), part(band("6,79 22,70", 2.6, 2.6, "round", "round"))]
    pipe = part(band("30,82 38,82 44,82", 4.0, 4.0))
    dome = part("38,88c 38,64 46,44 58,38c 68,38c 80,44 88,64 88,88c",
                detail=[] if q else [op("39,74 63,72 87,74"), op("41.5,58 63,56 84.5,58")])
    throat = part("56,32c 70,32c 70,39c 56,39c")
    mouth = "56,88c 56,80 59,76 63,76 67,76 70,80 70,88c"
    flames = [part(f"{x - 3.5},32c {x - 4.5},24 {x - 1},18 {x + 1.5},10c {x + 1},18 {x + 4},24 {x + 3.5},32c") for x in (59, 67)]
    out = [ground, bag] + handle + [pipe] + flames + [throat, dome, part(mouth, solid=[mouth])]
    return S("furnace with a bellows", "forge", (100, 94), out, value="m-l-n")


# 13-037 log: timber (lagun), l-g-n. A trimmed log lying, its cut end to the right showing the
# rings; in the full form a lopped branch stub on its back.
def s037(v, q):
    parts = log_kit(0, 16, 1.6, 0, q)
    if not q:
        parts.insert(0, part(CP("5.0,3.0c 6.2,3.0c 6.5,4.0c 5.6,4.15c")))
    box, parts = fit_box(parts, 100, 44)
    return S("log", "timber", box, parts, value="l-g-n")


# 13-038 gold nugget: gold (qenuwa), q-n-w. Drawn in the solid "gold" convention of the crown's
# serpent: a craggy, lobed nugget filled solid, its sheen cut out of it as two light curves and
# a four-pointed glint, with grains of gold dust beside it and its surface pitted. b: the quick
# cut, the glint alone and two grains.
NUGGET = ("20,64 15,52 18,40 27,30 40,25 50,27.4 54,31c 60,25.4 70,24.6 79,30 85,40 86,51 82,58c 84,63 "
          "78,68 68,70 60,68c 52,73 40,73 30,70")


def s038(v, q):
    nug = part(NUGGET, solid=[NUGGET])
    out = [nug]
    sheen = ["21,56 22,46 28,37.4", "62,31 69,29.4 76,32.6"] if not q else []
    for sp in sheen:
        sl = band(sp, 2.6, 1.0, "round", "point", step=1.0)
        out.append(part(sl, show=[]))
    g = star_pts(42, 42, 9.0, 1.6, 4, -90.0) if not q else star_pts(48, 44, 11.0, 2.0, 4, -90.0)
    out.append(part(g, show=[]))
    if not q:
        for e in (ellipse(58, 58, 2.4, 1.6, 10, -15), ellipse(70, 48, 1.6, 1.2, 8, 20), ellipse(36, 62, 1.8, 1.3, 8, 0)):
            out.append(part(e, show=[]))
    out += dots([(84, 76), (92, 72), (76, 80), (90, 82)] if not q else [(86, 76), (78, 80)], 2.4)
    return S("gold nugget", "gold", (100, 86), out, value="q-n-w")

# 13-039 heap of washing-salt: washing-salt (duras), d-r-s. A peaked heap of coarse salt on the
# ground, its crystals cut square, a few fallen beside it.
def s039(v, q):
    heap = part("6,84c 18,66 30,46 42,32 46,31c 58,44 70,64 80,84c")
    gnd = part("2,84c 98,84c 98,88c 2,88c")
    cubes = [(36, 54), (50, 50), (28, 70), (44, 68), (60, 71)] if not q else [(42, 56), (34, 72), (54, 72)]
    xt = [part(f"{x - 3},{y - 3}c {x + 3},{y - 3}c {x + 3},{y + 3}c {x - 3},{y + 3}c", knock=False) for x, y in cubes]
    loose = [part("83,77c 90,77c 90,84c 83,84c"), part("92,80c 96,80c 96,84c 92,84c")] if not q else [part("84,77c 91,77c 91,84c 84,84c")]
    return S("heap of washing-salt", "washing-salt", (100, 92), [gnd, heap] + xt + loose, value="d-r-s")


# 13-040 lyre: lyre, music. The Khelathi lyre of the musician's sign at full size: rounded box,
# unequal arms, slanting yoke, the strings.
def s040(v, q):
    box, parts = fit_box(lyre_kit(0, 0, 0, 1.0, q), 100, 100)
    return S("lyre", "lyre, music", box, parts)


# 13-042 name-peg tag on a cord: name (reth), r-th. A wooden tag shaped like a short peg, ruled
# for a name, hung on its knotted cord.
def s042(v, q):
    box, parts = fit_box(tag_kit(50, 4, 70, q), 50, 100)
    return S("name-peg tag on a cord", "name", box, parts, value="r-th")


SIGNS = {
    "13-001.a": sign_plumb,
    "13-002.a": sign_beam,
    "13-003.a": sign_peg,
    "13-004.a": sign_gauge,
    "13-001.b": s001b,
    "13-002.b": s002b,
    "13-003.b": s003b,
    "13-004.b": s004b,
}
for _id, _fn in (("005", s005), ("006", s006), ("007", s007), ("008", s008), ("009", s009), ("010", s010), ("011", s011),
                 ("012", s012), ("013", s013), ("014", s014), ("015", s015), ("016", s016), ("017", s017), ("018", s018),
                 ("021", s021), ("022", s022), ("024", s024), ("025", s025), ("026", s026), ("027", s027), ("029", s029),
                 ("030", s030), ("032", s032), ("033", s033), ("034", s034), ("035", s035), ("036", s036), ("037", s037),
                 ("038", s038), ("039", s039), ("040", s040), ("042", s042)):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"13-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 2 ========================================================================================


# 13-043 two weight-pieces of one size side by side: like, as, the same as. Two weight-pieces of
# 13-015, each with its cut, side by side a hairline apart on one ground line: one held equal to
# the other.
def s043(v, q):
    domes = [part(f"{x - 20},36c {x - 19},24 {x - 12},14 {x},11 {x + 12},14 {x + 19},24 {x + 20},36c",
                  detail=[] if q else [op(f"{x},19c {x},31c")]) for x in (27, 73)]
    base = part("4,35c 96,35c 96,39c 4,39c")
    return S("two weight-pieces of one size", "like, as", (100, 42), domes + [base])


for _id, _fn in (("043", s043),):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"13-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 3 ========================================================================================

from g01 import register  # noqa: E402


def done(out, w, h, subject, gloss):
    box, out = fit_box(out, w, h)
    return S(subject, gloss, box, out)


# 13-019 hoe (Khelathi): hoe. The field hoe of the tiller alone: the straight haft slanting up to
# the left, the broad bronze blade lashed across its foot.
def s1319(v, q):
    out = hoe_kit((0.0, 14.0), (6.0, 2.0), q)
    return done([out[0], tint(out[1], "stone"), tint(out[2], "cord")], 80, 100, "hoe", "hoe")


# 13-020 plough (Khelathi): plough. The ard: the long beam running forward to the yoke peg, the
# share standing down from its foot with its point forward, the two handles rising behind.
def s1320(v, q):
    beam = part(band("30,62 60,44 96,30", 3.4, 3.0, "butt", "butt"))
    share = part("22,56c 34,60 44,74 46,82 34,78c 24,66c")
    stilt = part(band("28,60 18,36 10,14", 3.4, 3.0, "butt", "round"))
    handle = part(band("24,46 30,28 34,14", 2.6, 2.4, "butt", "round"))
    peg = part("92,24c 96,24c 98,38c 94,38c")
    lash = tint(part("24,56c 32,54c 34,62c 26,64c", solid=[] if q else ["24,56c 32,54c 34,62c 26,64c"]), "cord")
    return done([handle, stilt, beam, peg, tint(share, "stone"), lash], 100, 90, "plough", "plough")


# 13-023 knife (Khelathi): knife. The butcher's knife laid level: the grip with its rivet line and
# the broad bronze blade curving up to the point.
def s1323(v, q):
    k = knife_kit(0, 0, 0, 1.0, q)
    return done([k[0], tint(k[1], "stone")], 100, 36, "knife", "knife")


# 13-028 throwing-stick (Khelathi): throwing-stick, hunt. The flat curved hunting stick, bent at a
# wide angle, one end thickened for the grip, the other end cut square.
def s1328(v, q):
    st = part(band("6,70 26,52 48,40 70,38 94,46", 9.0, 6.0, "round", "butt", step=1.0),
              detail=[] if q else [op("14,60 20,54"), op("18,64 24,58")])
    return done([st], 100, 56, "throwing-stick", "throwing-stick, hunt")


# 13-031 fish hook (Khelathi): hook. A bronze hook: the eye at the top with the line tied in, the
# straight shank, the bend, and the point turned up with its barb.
def s1331(v, q):
    hook = part(band("50,22 50,64 46,80 34,84 24,76 24,62", 4.4, 3.4, "butt", "butt", step=1.0))
    barb = part("21,64c 24,52c 28,62c")
    eye_ = part(circle(50, 16, 6, 14), show=[(circle(50, 16, 6, 14), True), (circle(50, 16, 2.6, 10), True)])
    hole = paint_only(circle(50, 16, 2.6, 10), "ground")
    line = tint(part(None, detail=[op("50,10 54,2")] + ([] if q else [op("44,14 40,10")])), "cord")
    return done([tint(hook, "stone"), tint(barb, "stone"), tint(eye_, "stone"), hole, line], 50, 100, "fish hook", "hook")


# 13-041 sling (Khelathi): sling. The herdsman's sling hanging open: two cords from the finger loop
# at the top, the woven pouch between them holding a stone.
def s1341(v, q):
    loop = part(ellipse(50, 10, 5, 7, 14), show=[(ellipse(50, 10, 5, 7, 14), True)])
    cords = part(None, detail=[op("47,16 34,50 32,64"), op("53,16 66,50 68,64")])
    pouch = part("28,62c 40,60 60,60 72,62c 70,76 60,86 50,88 40,86 30,76",
                 detail=[] if q else [op("34,68 50,72 66,68"), op("38,76 50,80 62,76")])
    stone = part(circle(50, 64, 7, 14))
    return done([tint(cords, "cord"), tint(stone, "stone"), tint(pouch, "red"), tint(loop, "cord")], 50, 100, "sling", "sling")


register(SIGNS, "13", [("019", s1319, 2), ("020", s1320, 2), ("023", s1323, 2), ("028", s1328, 2), ("031", s1331, 2),
                       ("041", s1341, 2)])

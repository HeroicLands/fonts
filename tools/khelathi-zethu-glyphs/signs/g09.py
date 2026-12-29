# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 9: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _local, _unit  # noqa: F401


def sign_disk():
    # The disk on the horizon with three flame tongues.
    flames = []
    for ang in (-36, 0, 36):
        a = math.radians(ang)

        def R(spec):
            out = []
            for px, py, c in parse(spec):
                dx, dy = px - 50, py - 60
                out.append((50 + dx * math.cos(a) - dy * math.sin(a), 60 + dx * math.sin(a) + dy * math.cos(a), c))
            return out
        pts = R("44.5,33c 43,26 45,20 49,15 50,10 48,5c 53,8 56,14 56.5,21 55.5,28 55.5,33c")
        flames.append(part(pts, show=[(pts, False)], detail=[(R("50,31 49.5,25 51.5,18"), False)]))
    disk = part(circle(50, 60, 23, 16), solid=[circle(50, 60, 23, 16)])
    horizon = part("3,83c 97,83c 97,88c 3,88c")
    return sign("disk", "thelqen, the disk", 9, (100, 100), flames + [disk, horizon], note="Uqa'a's sign in his house")


def S(key, name, box, parts, value=None, note=""):
    return sign(key, name, 9, box, parts, value=value, note=note)


# 09-002 .b: the disk's quick cut, the flame tongues plain.
def disk_quick():
    return quick_cut(sign_disk())


ARCH = dict(x0=9, x1=91, yb=53, h=42, w=7.0)


def arch(q, solid=False):
    pts, sil = sky_arch(**ARCH)
    p = part(sil)
    if solid:
        p["solid"] = [sil]
    elif not q:
        p["detail"] = [op(pts)]
    feet = [part(f"{x - 6},{ARCH['yb']}c {x + 6},{ARCH['yb']}c {x + 6},{ARCH['yb'] + 3.4}c {x - 6},{ARCH['yb'] + 3.4}c")
            for x in (ARCH["x0"], ARCH["x1"])]
    return [p] + feet


# 09-001 arch of the sky: sky, above. The vault standing on its two feet at the world's edges,
# a line running along it.
def s001(v, q):
    return S("arch of the sky", "sky, above", (100, 60), arch(q))


# 09-005 disk at the top of the arch: noon, the heart's account (Halzunet). The sun hangs at
# the crown of the vault.
def s005(v, q):
    top = ARCH["yb"] - ARCH["h"] + ARCH["w"] / 2
    r = 8.5
    return S("disk at the top of the arch", "Halzunet, noon", (100, 60), arch(q) + [sun_disk(50, top + r + (2.2 if not q else 0.6), r)])


# 09-006 dark arch with a star: night. The vault gone dark, one star hung beneath its crown.
def s006(v, q):
    return S("dark arch with a star", "night", (100, 60), arch(q, solid=True) + [star_kit(50, 35, 13.5, q)])


# 09-007 crescent moon: moon, month. A standing crescent, its back to the lower right.
def s007(v, q):
    pts = crescent_pts(28, 46, 40, 18, 0.42, 124)
    det = [] if q else [op([(28 + 34 * math.cos(math.radians(18 + t)), 46 + 34 * math.sin(math.radians(18 + t)), False)
                            for t in range(-80, 81, 10)])]
    return S("crescent moon", "moon, month", (70, 92), [part(pts, detail=det)])


# 09-008 full moon: full moon. The open disk, unlike the sun's solid one, a ring inside its
# edge and the shadows on its face.
def s008(v, q):
    det = [(circle(35, 35, 25.5, 24), True)]
    if not q:
        det += [(ellipse(28, 28, 6.0, 4.4, 12, -20), True), (ellipse(43, 40, 5.0, 3.6, 12, 30), True),
                (ellipse(30, 44, 3.2, 2.6, 10), True)]
    return S("full moon", "full moon", (70, 70), [part(circle(35, 35, 31, 28), detail=det)])


# 09-009 single star: star.
def s009(v, q):
    return S("single star", "star", (76, 76), [star_kit(38, 40, 35, q)])


# 09-010 cluster of stars: constellation, the watched stars. Stars joined by the sighting lines
# the watchers rule between them.
def s010(v, q):
    pos = [(14, 62), (40, 44), (68, 52), (86, 20)] if not q else [(16, 60), (48, 44), (84, 22)]
    lines = part(None, detail=[op([(x, y, True) for x, y in pos])])
    stars = [star_kit(x, y, 12.5, q, ridges=False) for x, y in pos]
    return S("cluster of stars", "the watched stars", (100, 80), [lines] + stars)


# 09-015 smoke rising from a hearth: smoke; the ancestor of Qalezu h. Three hearth stones and
# the smoke going up from them in a slow S, thinning.
def s015(v, q):
    spec = "25,78 20,63 27,47 22,31 28,17 33,6"
    smoke = part(band(spec, 11.0, 3.6, "butt", "round", step=1.5),
                 detail=[] if q else [op("22.5,69 21,62.5 24,56"), op("25.6,42 24.4,36 26.6,30")])
    stones = [part(ellipse(11, 87, 10.0, 8.0, 14)), part(ellipse(39, 87, 10.0, 8.0, 14))]
    front = part(ellipse(25, 89, 12.0, 8.5, 14), detail=[] if q else [op("18,87 25,84.6 32,87")])
    return S("smoke rising from a hearth", "smoke", (50, 100), [smoke] + stones + [front], value="h",
             note="ancestor of Qalezu h")


# 09-016 flooded field under a wave: the inundation (Azlet). The field's edge on the ground,
# the water standing over it, and the flood's wave above.
def s016(v, q):
    field = slab_kit(4, 96, 56, 11.0, 4.2, 6.0, 3, q)
    water = part(None, detail=[ripple(12, 88, 33, 1.6, 7)] + ([] if q else [ripple(20, 80, 26.5, 1.4, 5)]))
    wave = wave_band(5, 95, 13, 6.5, 5.5, 2)
    return S("flooded field under a wave", "Azlet, the inundation", (100, 60), field + [water, wave], value="z-l-t")


# 09-017 sprout over silt, sun above: the emergence, planting (Gelet).
def s017(v, q):
    parts = silt_kit(4, 46, 96, 12, q) + sprout_kit(25, 86, 48, q) + [sun_disk(26, 16, 9)]
    return S("sprout over silt, sun above", "Gelet, the emergence", (50, 100), parts, value="g-l-t")


# 09-018 low river between bare banks: the season of low water (Shelu). The river's bed cut
# through the ground, seen end on: steep bare banks cracked at their tops, a thin water in the
# bottom far below the flood line.
def s018(v, q):
    prof = "2,12c 24,12c 36,44c 64,44c 76,12c 98,12c"
    ground = part(prof + " 98,54c 2,54c", show=[])
    edge = part(polyband(prof, 3.6))
    cracks = [] if q else [part(None, detail=[op("8,13 10,19 8.5,23"), op("17,13 15.5,19"), op("84,13 86,19.5"), op("92,13 90.5,18.5 92,22")])]
    water = part(None, detail=[ripple(40, 60, 38.5, 1.1, 3)])
    mark = [] if q else [part(None, detail=[op(f"{x},20c {x + 3},20c") for x in (31.5, 37.5, 43.5, 49.5, 55.5, 61.5, 67.5)])]
    return S("low river between bare banks", "Shelu, low water", (100, 56), [ground, edge] + cracks + [water] + mark, value="sh-l")


# 09-019 ring of thirty-six nicks: the year of the count (selqur). A tally ring cut with its
# thirty-six ten-day nicks, the first of them filled.
def s019(v, q):
    cx = cy = 42
    R, r = 38, 29.5
    det = []
    for k in range(1, 36):
        a = math.radians(-90 + 10 * k)
        det.append(op([(cx + (r + 1.6) * math.cos(a), cy + (r + 1.6) * math.sin(a), True),
                       (cx + (R - 1.6) * math.cos(a), cy + (R - 1.6) * math.sin(a), True)]))
    outer = part(circle(cx, cy, R, 48), detail=det)
    a0, a1 = math.radians(-93), math.radians(-87)
    wedge = [(cx + R * math.cos(a0), cy + R * math.sin(a0), True), (cx + R * math.cos(a1), cy + R * math.sin(a1), True),
             (cx + r * math.cos(a1), cy + r * math.sin(a1), True), (cx + r * math.cos(a0), cy + r * math.sin(a0), True)]
    if not q:
        outer["solid"] = [wedge]
    else:
        det.append(op([(cx, cy - r, True), (cx, cy - R, True)]))
    inner = part(circle(cx, cy, r, 40))
    return S("ring of thirty-six nicks", "selqur, the year of the count", (84, 84), [outer, inner])


# 09-020 small disk over a stroke: day. The sun's disk and one stroke: one day.
def s020(v, q):
    if not q:
        return S("small disk over a stroke", "day", (40, 84), [sun_disk(20, 15, 12), part("17,36c 23,36c 23,80c 17,80c")])
    return S("small disk over a stroke", "day", (40, 84), [part("17,30c 23,30c 23,80c 17,80c"), sun_disk(20, 20, 12.5)])


# 09-021 five dots: the five days that belong to no month.
def s021(v, q):
    pts = [(12, 12), (48, 12), (30, 30), (12, 48), (48, 48)] if not q else [(11, 12), (35, 12), (59, 12), (23, 34), (47, 34)]
    box = (60, 60) if not q else (70, 46)
    return S("five dots", "the five days", box, [sun_disk(x, y, 6.6) for x, y in pts])


# 09-022 star over a mound: the first occasion (Qet Telgu). The star risen over the mound of
# the first land.
def s022(v, q):
    mound = part("6,88c 14,72 30,64 45,63 60,64 76,72 84,88c",
                 detail=[] if q else [op("24,80 30,74"), op("40,80 46,73"), op("56,80 62,74")])
    return S("star over a mound", "Qet Telgu, the first occasion", (90, 92), [mound, star_kit(45, 30, 24, q)])


# 09-024 crescent over thirty ticks: month. The moon lying on its back over a tally of its
# thirty days in three rows of ten.
def s024(v, q):
    moon = part(crescent_pts(45, 16, 20, 90, 0.45, 118))
    ticks = []
    for row in range(3):
        y0 = 46 + row * 13
        for k in range(10):
            x = 9 + k * 8
            ticks.append(op(f"{x},{y0}c {x},{y0 + 8}c"))
    if not q:
        moon["detail"] = [op([(45 + 16.5 * math.cos(math.radians(90 + t)), 16 + 16.5 * math.sin(math.radians(90 + t)), False)
                              for t in range(-60, 61, 10)])]
    return S("crescent over thirty ticks", "month", (90, 86), [moon, part(None, detail=ticks)])


SIGNS = {
    "09-002.a": sign_disk,
    "09-002.b": disk_quick,
}
for _id, _fn in (("001", s001), ("005", s005), ("006", s006), ("007", s007), ("008", s008), ("009", s009), ("010", s010),
                 ("015", s015), ("016", s016), ("017", s017), ("018", s018), ("019", s019), ("020", s020), ("021", s021),
                 ("022", s022), ("024", s024)):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"09-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 2 ========================================================================================

TONGUE = "-5.5,0c -7,-7 -5,-13 -1,-18 0,-23 -2,-28c 3,-25 6,-19 6.5,-12 5.5,-5 5.5,0c"
TONGUE_VEIN = "0,-2 -0.5,-8 1.5,-15"


def tongue(x, y, ang, s, q):
    """A flame tongue of the disk's kind, its foot at (x, y), leaning ang degrees, scaled s."""
    pts = T(TONGUE, x, y, ang, s)
    return part(pts, show=[(pts, False)], detail=[] if q else [(T(TONGUE_VEIN, x, y, ang, s), False)])


# 09-003 disk rising between two hills: the east, sunrise, birth, the new day. The upper half of
# the sun's disk standing in the gap between two rounded hills, three short rays over it; the
# horizon's 10-015 sets the whole disk down on the flat.
def s003(v, q):
    half = [(50 + 15 * math.cos(math.radians(a)), 56 + 15 * math.sin(math.radians(a)), a in (180, 360))
            for a in range(180, 361, 12)]
    disk = part(half, solid=[half])
    rays = [part(band(T("19,0 25.5,0", 50, 56, a), 2.8, 2.8, "butt", "round")) for a in (-122, -90, -58)]
    left = part("2,56c 5,40 9,33 16,31 24,32 30,40 33,56c", detail=[] if q else [op("6,44c 29,42c")])
    right = part("67,56c 70,40 76,32 84,31 91,33 95,40 98,56c", detail=[] if q else [op("71,42c 94,44c")])
    base = part("2,56c 98,56c 98,60c 2,60c")
    return S("disk rising between two hills", "the east, sunrise", (100, 62), [disk, left, right, base] + rays)


# 09-011 storm cloud: storm, rage. A cloud of four billows over a ragged base, the rain driven
# slantwise from it toward the lower left.
def s011(v, q):
    rain = [part(band(f"{x},44 {x - 12},74", 2.8, 2.8, "butt", "round")) for x in (30, 46, 62, 78)]
    cloud = part("6,40c 4,31 11,25 20,26c 22,15 34,10 45,15c 51,7 64,7 70,16c 79,11 91,16 93,27 97,32 96,40c "
                 "88,44 80,41 70,45 60,41 50,45 40,41 30,45 20,41 12,44",
                 detail=[] if q else [op("20,26 24,32"), op("45,15 47,23"), op("70,16 70,24")])
    return S("storm cloud", "storm, rage", (100, 78), rain + [cloud])


# 09-014 flame on a brazier: the fire of Uqa'a. A footed bronze bowl, three flame tongues of the
# disk's kind rising from it, the middle one tallest.
def s014(v, q):
    flames = [tongue(27, 54, -24, 0.95, q), tongue(53, 54, 24, 0.95, q), tongue(40, 54, 0, 1.3, q)]
    bowl = part("8,52c 72,52c 68,62 57,68 40,69.5 23,68 12,62", detail=[] if q else [op("12,56c 68,56c")])
    stem = part("35.5,69c 44.5,69c 43,85c 37,85c")
    foot = part("24,85c 56,85c 56,90c 24,90c")
    return S("flame on a brazier", "the fire of Uqa'a", (80, 94), flames + [stem, foot, bowl])


for _id, _fn in (("003", s003), ("011", s011), ("014", s014)):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"09-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 3 ========================================================================================

from g01 import register  # noqa: E402


# 09-004 disk sinking behind a ridge (Khelathi): dusk, the Going-Down. One long low ridge across
# the sign, and the sun's disk half sunk behind it toward the left, the west, only its upper half
# showing. Not the disk rising between two hills of 09-003.
def s904(v, q):
    disk = sun_disk(36, 50, 20)
    ridge = part("4,72c 14,54 30,44 50,42 70,44 86,52 96,72c",
                 detail=[] if q else [op("24,62 34,56"), op("66,56 76,62")])
    ground = part("2,72c 98,72c 98,76c 2,76c")
    box, out = fit_box([tint(disk, "gold"), tint(ridge, "pottery"), tint(ground, "pottery")], 100, 60)
    return S("disk sinking behind a ridge", "dusk, the Going-Down", box, out)


# 09-012 zigzag lightning (Khelathi): lightning. A bolt falling from the upper right in three
# sharp turns, widening at each turn and ending in a point.
def s912(v, q):
    bolt = part("62,4c 78,4c 60,36c 72,36c 44,66c 56,66c 26,98c 40,62c 28,62c 48,34c 36,34c",
                detail=[] if q else [op("62,10 52,30")])
    box, out = fit_box([bolt], 60, 100)
    return S("zigzag lightning", "lightning", box, out)


# 09-013 reed bent by wind (Khelathi): wind. A reed rooted at the left of the ground line, bowed
# over to the right by the wind, its plume streaming; two curling strokes of wind behind it. Not
# the upright reed of 08-003.
def s913(v, q):
    reed = part(band("24,92 26,70 36,48 56,32 80,26", 3.0, 2.2, "butt", "butt", step=1.0))
    plume = part("80,22c 90,22 98,26 96,30 88,30 80,30c", detail=[] if q else [op("82,26 94,26")])
    leaf = part("34,56c 46,58 56,64 54,68 44,64 34,60c")
    wind = part(None, detail=[op("4,44 14,38 24,40 22,46 16,44"), op("6,24 18,18 30,20 28,26 22,24")][: 1 if q else 2])
    ground = tint(part("10,92c 50,92c 50,96c 10,96c"), "pottery")
    box, out = fit_box(tint([reed, leaf, plume], "plant") + [wind, ground], 100, 90)
    return S("reed bent by wind", "wind", box, out)


# 09-023 dust cloud on the horizon (Khelathi): dust-storm, the desert wind. A low, rolling cloud of
# dust rising off the horizon line, full of grains of sand, its front edge billowing forward.
def s923(v, q):
    cloud = part("8,70c 8,56 16,46 28,44 34,32 48,28 60,32 66,24 80,24 90,32 94,46 92,60 96,70c",
                 detail=[] if q else [op("30,52 40,46"), op("58,40 70,36")])
    grains = [part(circle(x, y, 1.4, 6), solid=[circle(x, y, 1.4, 6)], knock=False)
              for x, y in ((20, 60), (32, 62), (44, 56), (56, 60), (70, 54), (82, 58), (50, 44), (64, 46), (78, 40), (38, 38))[: 6 if q else 10]]
    ground = part("2,70c 98,70c 98,74c 2,74c")
    box, out = fit_box([tint(cloud, "pottery")] + grains + [tint(ground, "pottery")], 100, 64)
    return S("dust cloud on the horizon", "dust-storm, the desert wind", box, out)


register(SIGNS, "09", [("004", s904, 2), ("012", s912, 2), ("013", s913, 2), ("023", s923, 2)])

# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 10: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _local, _unit  # noqa: F401


def sign_igelu():
    # The current between two banks.
    banks = [part("6,4c 13,4c 13,96c 6,96c", detail=[op("6,22 2,18"), op("6,50 2,46"), op("6,78 2,74")]),
             part("37,4c 44,4c 44,96c 37,96c", detail=[op("44,22 48,18"), op("44,50 48,46"), op("44,78 48,74")])]
    current = part(band("25,4c 25.6,8 31,17 25,28 19,40 25,52 31,64 25,76 19.6,87 19,92 19,96c", 4.2, 4.2))
    return sign("igelu", "igelu, the river", 10, (50, 100), banks + [current], value="g-l",
                note="the current between its banks")


def sign_gez():
    # The boundary stone, broad-shouldered and girdled with a knotted cord, on its footing.
    stone = part("9,91c 9,40 10,22 13,15 20,12 30,12 37,15 40,22 41,40 41,91c",
                 detail=[op("9.6,30 25,31.6 40.4,30"), op("9.5,34.2 25,35.8 40.5,34.2")])
    knot = part(ellipse(25, 33, 2.8, 2.6, 10), solid=[ellipse(25, 33, 2.8, 2.6, 10)],
                detail=[op("24,35.4 22,44"), op("26,35.4 28.5,43")])
    foot = part("4,90c 46,90c 46,97c 4,97c")
    return sign("gez", "gez, enduring", 10, (50, 100), [stone, knot, foot], value="g-z",
                note="the boundary stone the plough goes round")


def S(key, name, box, parts, value=None, note=""):
    return sign(key, name, 10, box, parts, value=value, note=note)


def igelu_quick():
    return quick_cut(sign_igelu())


def gez_quick():
    # the stone without its knot: the girdle alone
    sgn = sign_gez()
    return dict(sgn, parts=[sgn["parts"][0], sgn["parts"][2]])


def ripples_in(x0, x1, y0, y1, rows, amp=1.2, n=3):
    """Short ripples filling a basin, `rows` of them."""
    out = []
    for k in range(rows):
        y = y0 + (y1 - y0) * (k + 1) / (rows + 1)
        out.append(ripple(x0, x1, y, amp, n))
    return out


# 10-007 field under water, dyke lines showing: the flood on the land. The fields seen from
# above, water standing in every basin, the dykes between them still showing.
def s007(v, q):
    rect = part("4,4c 96,4c 96,60c 4,60c")
    xs, ys = (4, 35, 65, 96), (4, 32, 60)
    water = []
    for i in range(3):
        for j in range(2):
            water += ripples_in(xs[i] + 6, xs[i + 1] - 6, ys[j] + 1, ys[j + 1] - 1, 1 if q else 2, 1.2, 3)
    wat = part(None, detail=water)
    dykes = [part(polyband("35,4c 35,60c", 4.0)), part(polyband("65,4c 65,60c", 4.0)), part(polyband("4,32c 96,32c", 4.0))]
    return S("field under water, dyke lines showing", "the flood on the land", (100, 64), [rect, wat] + dykes)


# 10-008 plot with furrow lines: field (zegaru).
def s008(v, q):
    return S("plot with furrow lines", "zegaru, field", (100, 66), [plot_kit(6, 8, 94, 58, 5, q)], value="z-g-r")


# 10-009 pool with trees round it: garden (Magu). A walled pool with its water, trees standing
# at its sides and one behind.
def s009(v, q):
    back = [] if q else tree_kit(50, 30, 26, 9.5, q)
    pool = part("26,30c 74,30c 74,68c 26,68c", detail=ripples_in(31, 69, 30, 68, 3 if not q else 2, 1.3, 4))
    sides = tree_kit(12, 68, 52, 11, q) + tree_kit(88, 68, 52, 11, q)
    return S("pool with trees round it", "Magu, garden", (100, 72), back + [pool] + sides, value="m-g")


# 10-010 black silt: black silt, fertile earth. The black land itself: a solid lens of silt.
def s010(v, q):
    return S("black silt", "black silt", (100, 44), silt_kit(6, 94, 40, 30, q))


# 10-011 mound on a flat: mound (Yath).
def s011(v, q):
    flat = part("2,42c 98,42c 98,47c 2,47c")
    dome = part("14,42c 22,24 38,15 50,14 62,15 78,24 86,42c",
                detail=[] if q else [op("26,36 38,28 50,26.5 62,28 74,36"), op("36,40 50,36.5 64,40")])
    return S("mound on a flat", "Yath, mound", (100, 50), [dome, flat], value="y-th")


# 10-012 island in a river: island, shoal. A low island with reeds, the water passing above and
# below it.
def s012(v, q):
    isle = part("10,29c 26,19 50,17 74,19 90,29c 70,37 50,38 30,37",
                detail=[] if q else [op("38,23 37,14"), op("41,22.5 42,13"), op("62,22.5 61.5,15"), op("65,23 66.5,16")])
    water = part(None, detail=[ripple(8, 92, 6, 1.5, 7), ripple(8, 92, 50, 1.5, 7)] +
                 ([] if q else [ripple(22, 78, 12, 1.2, 4)]))
    return S("island in a river", "island, shoal", (100, 56), [water, isle])


# 10-013 three hills over sand: desert land (Khuqet). Three dunes, each with its long windward
# slope and steep slip face, over a bed of sand.
def s013(v, q):
    back = dune_kit(20, 82, 46, 32, 0.58, q)
    left = dune_kit(2, 52, 46, 19, 0.62, q)
    right = dune_kit(52, 98, 46, 23, 0.6, q)
    ground = part(None, detail=[op("2,46c 98,46c")])
    sand = sand_kit(8, 92, 53, 9, 1 if q else 2, 1.25)
    return S("three hills over sand", "Khuqet, desert land", (100, 64), [back, left, right, ground] + sand, value="kh-q-t")


# 10-014 ridge with a notch, the west: the west, the land of the dead (Zulaten). The western
# ridge cleft by its notch, the dark door of the dead at the cleft's foot.
def s014(v, q):
    ridge = part("2,52c 10,36 20,26 30,22 38,24 44,32 50,40c 56,30 64,20 74,16 86,20 94,32 98,52c",
                 detail=[] if q else [op("12,44 24,36 34,34"), op("70,30 80,28 90,36")])
    door = "45,52c 45,48 47,45.5 50,45.5 53,45.5 55,48 55,52c"
    ridge["solid"] = [door]
    base = part("2,52c 98,52c 98,56c 2,56c")
    return S("ridge with a notch, the west", "Zulaten, the west", (100, 58), [ridge, base])


# 10-015 disk between two hills, flat base: the horizon (anleth). The sun set down on the flat
# between the two cliff walls of the valley.
def s015(v, q):
    left = part("4,52c 8,26 13,20 21,18.5 29,19.5 32,26 37,52c", detail=[] if q else [op("8,32c 27,29c"), op("6.5,42c 30,40c")])
    right = part("63,52c 68,26 72,21 80,19.5 88,21 92,28 96,52c", detail=[] if q else [op("69,31c 90,34c"), op("66,42c 93,43c")])
    base = part("2,52c 98,52c 98,57c 2,57c")
    return S("disk between two hills, flat base", "anleth, the horizon", (100, 60),
             [left, right, sun_disk(50, 39.5, 12.5), base], value="n-l-th")


# 10-016 field with furrows, one edge showing: land (zu); also the particle ez, ezu by z.
def s016(v, q):
    return S("field with furrows, one edge showing", "zu, land", (100, 36), slab_kit(4, 96, 32, 16, 5.0, 7.0, 3, q), value="z",
             note="also writes the particle ez and ezu through the sound z")


# 10-017 field with a house at its corner: estate (Lut).
def s017(v, q):
    plot = plot_kit(4, 24, 76, 64, 4, q)
    return S("field with a house at its corner", "Lut, estate", (100, 68), [plot] + house_kit(66, 94, 34, 22, q), value="l-t")


# 10-018 small square on a baseline: place of (Zel).
def s018(v, q):
    sq = part("14,8c 46,8c 46,40c 14,40c", detail=[] if q else [(parse("21,15c 39,15c 39,33c 21,33c"), True)])
    base = part("4,40c 56,40c 56,45c 4,45c")
    return S("small square on a baseline", "Zel, place of", (60, 48), [sq, base], value="z-l")


# 10-019 district bounded by two river lines: province (Selat). A tract of fields between two
# streams, crossed by its dykes.
def s019(v, q):
    rivers = [part(band("10,2 14,18 8,34 14,50 8,66 12,78", 4.2, 4.2, step=1.5)),
              part(band("80,2 84,18 78,34 84,50 78,66 82,78", 4.2, 4.2, step=1.5))]
    land = part("24,12c 68,12c 68,68c 24,68c", detail=[] if q else [op("30,26c 62,26c"), op("30,54c 62,54c")])
    dykes = [part(polyband("46,12c 46,68c", 3.6)), part(polyband("24,40c 68,40c", 3.6))]
    return S("district bounded by two river lines", "Selat, province", (90, 80), rivers + [land] + dykes, value="s-l-t")


# 10-020 path between two stones: road, the way (wal). The road running away from the reader
# between the two stones that mark it: its two edges closing toward the distance, footprints
# going along it, a standing stone on either side. b: the quick cut, two footprints.
def s020(v, q):
    road = "30,62c 70,62c 54,12c 46,12c"
    path = part(road, show=[(parse("30,62c 46,12c"), False), (parse("70,62c 54,12c"), False)])
    steps = [(45.4, 52, 2.4, 3.6), (54.2, 40, 2.0, 3.0), (46.8, 29, 1.6, 2.4), (52.6, 20, 1.3, 1.9)]
    if q:
        steps = steps[:2]
    for x, y, rx, ry in steps:
        e = ellipse(x, y, rx, ry, 12, 8 if x > 50 else -8)
        path["solid"].append(e)
    stones = [stone_kit(14, 54, 36, 16, q), stone_kit(86, 54, 36, 16, q)]
    gnd = part(None, detail=[op("2,54 31.5,54"), op("68.5,54 98,54")])
    return S("path between two stones", "wal, road", (100, 64), [path, gnd] + stones, value="w-l")

# 10-022 water over broken rocks: cataract, border. Angular rocks breaking the river, the water
# running over them and falling between.
def s022(v, q):
    rocks = [part("6,60c 11,44c 21,37c 29,43c 33,60c", detail=[] if q else [op("14,48 20,52 22,58")]),
             part("36,60c 41,38c 52,30c 60,37c 64,60c", detail=[] if q else [op("46,42 52,46 50,54")]),
             part("67,60c 72,46c 82,41c 92,49c 95,60c", detail=[] if q else [op("78,50 84,54 85,58")])]
    falls = [] if q else [op("33.5,44 34.5,52 33.5,60"), op("64.5,44 65.5,52 64.5,60")]
    water = part(None, detail=[ripple(4, 96, 12, 1.6, 8), ripple(4, 96, 24, 1.6, 8), ripple(4, 96, 67, 1.6, 8)] + falls)
    return S("water over broken rocks", "cataract, border", (100, 72), [water] + rocks)


# 10-023 reeds standing in water: marsh, reed land (Shebazet's). Reeds rising out of standing
# water.
def s023(v, q):
    reeds = reeds_kit(0.0, 0.5, 5, 9.5, q, 0.0)
    w = 4.6 * U
    water = part([(-w, 0, True), (w, 0, True), (w, -2.4 * U, True), (-w, -2.4 * U, True)], show=[],
                 detail=[ripple(-w, w, -2.0 * U, 0.3 * U, 6)] + ([] if q else [ripple(-w + 0.8 * U, w - 0.8 * U, -0.7 * U, 0.3 * U, 5)]))
    box, ps = fit_figure(reeds + [water], 13.0)
    return S("reeds standing in water", "marsh, reed land", box, ps)


# 10-024 path across sand between wells: the desert road. Two wells, the track of footfalls
# between them, the sand round it.
def s024(v, q):
    wells = [well_kit(12, 20, 10, q), well_kit(88, 20, 10, q)]
    track = part(None, detail=[op(f"{x},20c {x + 3.4},20c") for x in range(26, 72, 7)])
    sand = sand_kit(10, 90, 38, 9, 1, 1.2) + ([] if q else sand_kit(30, 70, 4, 5, 1, 1.2))
    return S("path across sand between wells", "the desert road", (100, 44), wells + [track] + sand)


# 10-026 dyke: dyke, embankment. The raised bank standing on the ground, its sloped faces
# ruled, the water held against its left face.
def s026(v, q):
    bank = part("22,36c 36,10c 64,10c 78,36c",
                detail=[] if q else [op("30,32 38,16"), op("70,32 62,16"), op("40,15c 60,15c")])
    ground = part("2,36c 98,36c 98,41c 2,41c")
    water = part(None, detail=[ripple(2, 28, 21, 1.4, 4), ripple(2, 31, 29, 1.4, 4)])
    return S("dyke", "dyke, embankment", (100, 44), [water, bank, ground])


# 10-027 cluster of houses on a rise: village. Three flat-roofed houses on a low rise.
def s027(v, q):
    rise = part("4,66c 16,48 34,41 50,40 66,41 84,48 96,66c")
    houses = house_kit(39, 63, 42, 18, q) + house_kit(15, 37, 52, 13, q) + house_kit(63, 85, 52, 13, q)
    return S("cluster of houses on a rise", "village", (100, 70), [rise] + houses)


# 10-028 land and a sprout: cultivated land, the land of Khelathu. The field with a sprout
# standing from it.
def s028(v, q):
    field = slab_kit(4, 96, 66, 13, 5.0, 7.0, 3, q)
    return S("land and a sprout", "Khelathu", (100, 70), field + sprout_kit(50, 56, 50, q, 1.25), value="kh-l-th")


# 10-029 field with a dark stripe: the blood-field, a battle unreleased (zelqezat). The plot
# with a dark stripe across it.
def s029(v, q):
    plot = plot_kit(6, 8, 94, 58, 5, q, skip=(2,) if not q else (1,))
    stripe = "6,29c 94,29c 94,37c 6,37c"
    plot["solid"] = [stripe]
    return S("field with a dark stripe", "zelqezat, the blood-field", (100, 66), [plot])


# 10-030 path worn deep between two stones: the old way (qethar). The road sunk into the ground
# by long use, between its two stones.
def s030(v, q):
    ground = part("2,30c 20,30c 27,42c 73,42c 80,30c 98,30c 98,48c 2,48c",
                  detail=[] if q else [op("32,45c 68,45c")])
    stones = [stone_kit(11, 30, 26, 13, q), stone_kit(89, 30, 26, 13, q)]
    return S("path worn deep between two stones", "qethar, the old way", (100, 50), [ground] + stones, value="q-th-r")


SIGNS = {
    "10-001.a": sign_igelu,
    "10-001.b": igelu_quick,
    "10-002.a": sign_gez,
    "10-002.b": gez_quick,
}
for _id, _fn in (("007", s007), ("008", s008), ("009", s009), ("010", s010), ("011", s011), ("012", s012), ("013", s013),
                 ("014", s014), ("015", s015), ("016", s016), ("017", s017), ("018", s018), ("019", s019), ("020", s020),
                 ("022", s022), ("023", s023), ("024", s024), ("026", s026), ("027", s027), ("028", s028), ("029", s029),
                 ("030", s030)):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"10-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 2 ========================================================================================


def tuft(x, y, s=1.0):
    """A grass tuft standing on y: three blades fanned from one root."""
    return part(None, detail=[op(f"{x - 2 * s},{y} {x - 2.6 * s},{y - 3 * s} {x - 4.2 * s},{y - 6 * s}"),
                              op(f"{x},{y} {x},{y - 8.5 * s}"),
                              op(f"{x + 2 * s},{y} {x + 2.6 * s},{y - 3 * s} {x + 4.2 * s},{y - 6 * s}")])


# 10-025 river bank: bank, shore; with two strokes, the Two Banks. A band of earth cut square at
# the left edge, its right end sloping down to the water, which lies in two ripples at the foot
# of the slope; grass tufts on its flat top.
def s025(v, q):
    earth = part("2,22c 54,22c 76,44c 2,44c", detail=[] if q else [op("6,30c 54,30c"), op("6,37c 61,37c")])
    tufts = [tuft(x, 22.5, 1.1) for x in ((12, 28, 44) if not q else (16, 40))]
    water = part(None, detail=[ripple(74, 98, 36, 1.6, 4), ripple(80, 98, 42.5, 1.6, 3)])
    return S("river bank", "bank, shore", (100, 48), [water, earth] + tufts)


# 10-032 a channel parting into three mouths at a wave line: the north (-Miglet), the delta. One
# channel rises from the foot and fans into three, each running up into the line of wave crests
# across the top, the land lying between them.
def s032(v, q):
    waves = wave_band(4, 96, 15, 3.0, 5.0, 5)
    chans = [part("46,96c 46,74 40,60 29,41 19,21c 28,21c 37,38 46,52c 46,21c 54,21c 54,52c 63,38 72,21c 81,21c "
                  "71,41 60,60 54,74 54,96c")]
    ripples = [] if q else [part(None, detail=[op("50,90 49,84 51,78 49,72 50,66")])]
    return S("channel parting into three mouths", "the north, the delta", (100, 100), chans + ripples + [waves])


# 10-034 rows of wave crests with no bank: the sea. Three rows of heavy waves from edge to edge,
# nothing above, below or at either end.
def s034(v, q):
    rows = [wave_band(2, 98, y, 3.4, 4.6, 5) for y in (8, 25, 42)]
    return S("rows of wave crests", "the sea", (100, 50), rows)


# 10-035 three dune crests over sand: the sand seas, Dunhara. Three long dunes one behind
# another, each with a long gentle back and a short steep face to the right, over sand.
def s035(v, q):
    dunes = [dune_kit(30, 98, 46, 36, 0.74, q), dune_kit(14, 84, 46, 25, 0.74, q), dune_kit(2, 66, 46, 15, 0.74, q)]
    ground = part(None, detail=[op("2,46c 98,46c")])
    sand = sand_kit(8, 92, 53, 9, 1 if q else 2, 1.25)
    return S("three dune crests over sand", "the sand seas", (100, 64), dunes + [ground] + sand)


for _id, _fn in (("025", s025), ("032", s032), ("034", s034), ("035", s035)):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"10-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 3 ========================================================================================

from g01 import register  # noqa: E402


def zigzag(x0, x1, y, amp, n, w):
    """A row of sharp water crests as one outlined band."""
    up = [(x0 + (x1 - x0) * i / (2 * n), y + (-amp if i % 2 else amp) - w / 2, True) for i in range(2 * n + 1)]
    lo = [(x, yy + w, True) for x, yy, _ in up]
    return up + lo[::-1]


# 10-003 water ripple (Khelathi): water. One row of sharp crests, a single zigzag band: the sign
# for water itself. Not the rows of rounded crests of 10-034.
def s1003(v, q):
    z = part(zigzag(4, 96, 50, 6, 7, 3.0))
    box, out = fit_box(tint([z], "water"), 100, 26)
    return S("water ripple", "water", box, out)


# 10-004 pool (Khelathi): pool, lake. An oval pool seen from above, its rim of stone, the water in
# it in three ripples. Not the square tank among trees of 10-009.
def s1004(v, q):
    rim = part(ellipse(50, 50, 46, 28, 32))
    water = part(ellipse(50, 50, 40, 22, 32),
                 detail=[ripple(22, 78, 42, 1.6, 5), ripple(16, 84, 52, 1.6, 6), ripple(26, 74, 62, 1.6, 4)][: 2 if q else 3])
    box, out = fit_box([tint(rim, "stone"), tint(water, "water")], 100, 64)
    return S("pool", "pool, lake", box, out)


# 10-005 canal between dykes (Khelathi): canal, channel. A straight cut running across the sign
# between two raised earth dykes, the water in it as one ripple. Not the river current of 10-001,
# which runs upright between natural banks.
def s1005(v, q):
    top = part("2,10c 98,10c 92,24c 8,24c", detail=[] if q else [op("20,14 30,20"), op("60,14 70,20")])
    bot = part("8,56c 92,56c 98,70c 2,70c", detail=[] if q else [op("30,60 40,66"), op("70,60 80,66")])
    water = part(None, detail=[ripple(10, 90, 40, 2.0, 7)])
    box, out = fit_box([tint(top, "pottery"), tint(bot, "pottery"), tint(water, "water")], 100, 64)
    return S("canal between dykes", "canal, channel", box, out)


# 10-006 branching channels (Khelathi): the delta. In plan, one river entering from the right and
# dividing, and dividing again, into many channels that spread out to the left like the veins of a
# leaf. Not the three mouths at a wave line of 10-032.
def s1006(v, q):
    out = [part(band("98,50 80,50 66,50", 7.0, 6.0, "butt", "butt"))]
    for y1, y2s in ((26, (12, 32)), (74, (68, 88))):
        out.append(part(band(f"66,50 52,{(50 + y1) / 2} 40,{y1}", 5.0, 4.0, "butt", "butt", step=1.5)))
        for y2 in y2s:
            out.append(part(band(f"40,{y1} 24,{(y1 + y2) / 2} 4,{y2}", 3.4, 2.6, "butt", "butt", step=1.5)))
    out.append(part(band("66,50 40,50 4,50", 3.4, 2.6, "butt", "butt", step=1.5)))
    box, out = fit_box(tint(out, "water"), 100, 70)
    return S("branching channels", "the delta", box, out)


# 10-021 well with a rim (Khelathi): well. A well cut through the ground in section: the stone rim
# standing above the ground line, the two walls of the shaft going down, and the water at its foot.
def s1021(v, q):
    ground = [part("2,30c 30,30c 30,96c 2,96c", detail=[] if q else [op("8,46 14,50"), op("18,66 24,70"), op("8,84 14,88")]),
              part("70,30c 98,30c 98,96c 70,96c", detail=[] if q else [op("76,46 82,50"), op("86,66 92,70"), op("76,84 82,88")])]
    rims = [part("22,14c 34,14c 34,30c 22,30c", detail=[] if q else [op("22,22 34,22")]),
            part("66,14c 78,14c 78,30c 66,30c", detail=[] if q else [op("66,22 78,22")])]
    water = part("30,74c 70,74c 70,96c 30,96c", detail=[ripple(34, 66, 80, 1.4, 3)])
    box, out = fit_box(tint(ground, "pottery") + tint(rims, "stone") + [tint(water, "water")], 90, 100)
    return S("well with a rim", "well", box, out)


# 10-031 field with a thin dark stripe (Khelathi): a thin blood-field, the Devourer's place. The
# furrowed field of 10-029, crossed by one thin dark stripe running down across the furrows; the
# wide stripe of 10-029 runs along them.
def s1031(v, q):
    field = part("4,10c 96,10c 96,90c 4,90c",
                 detail=[op(f"4,{y}c 96,{y}c") for y in (30, 50, 70)][: 2 if q else 3])
    stripe = "56,10c 62,10c 62,90c 56,90c"
    box, out = fit_box([tint(field, "pottery"), part(stripe, solid=[stripe], knock=False)], 100, 66)
    return S("field with a thin dark stripe", "a thin blood-field", box, out)


register(SIGNS, "10", [("003", s1003, 2), ("004", s1004, 2), ("005", s1005, 2), ("006", s1006, 2), ("021", s1021, 2),
                       ("031", s1031, 2)])

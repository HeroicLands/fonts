# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Group 11: signs keyed by inventory id. Pilot round-two drawings are kept exactly."""

import math

from lib import *  # noqa: F401,F403
from lib import _local, _unit  # noqa: F401


def sign_gar():
    # The sealed gate: posts, lintel and cornice, two plank leaves, and a cord across the
    # leaves sealed at the meeting with the seal-knot.
    leaves = part("22,23c 78,23c 78,93c 22,93c", detail=[op("50,23 50,93"), op("31,23 31,93"), op("40,23 40,93"),
                                                          op("60,23 60,93"), op("69,23 69,93")])
    posts = [part("13,22c 22,22c 22,94c 13,94c"), part("78,22c 87,22c 87,94c 78,94c")]
    lintel = part("8,13c 92,13c 92,22c 8,22c")
    cornice = part("3,6c 97,6c 94,13c 6,13c")
    sill = part("6,93c 94,93c 94,98c 6,98c")
    cord = [band_piece("22,48 36,55 50,58", 2.8, 0, 1, ends=True), band_piece("50,58 64,55 78,48", 2.8, 0, 1, ends=True)]
    seal = part(circle(50, 66, 5.2, 12), detail=[(circle(50, 66, 2.4, 10), True)])
    knot = part(ellipse(50, 58, 3.6, 3.0, 10), solid=[ellipse(50, 58, 3.6, 3.0, 10)])
    return sign("gar", "Gar, house of", 11, (100, 100), [leaves] + posts + [lintel, cornice, sill] + cord + [seal, knot],
                value="g-r", note="the sealed gate")


def sign_au():
    # The seat on the mound: a high-backed seat on legs, set on a stepped mound.
    mound = part("3,64c 10,56 24,50 40,47 60,47 76,50 90,56 97,64c", detail=[op("16,60 30,56 50,55 70,56 84,60")])
    back = part("30,40c 29,20 31,8 36,5 40,8 40,40c", detail=[op("33,12 33,36")])
    seat = part("30,33c 70,33c 71,40c 30,40c", detail=[op("40,36.5 70.5,36.5")])
    legs = [part("33,40c 37,40c 37,48c 33,48c"), part("62,40c 66,40c 66,48c 62,48c")]
    return sign("au", "Au, the throne", 11, (100, 66), [mound] + legs + [back, seat], value="au", note="the seat on the mound")



def S(key, name, box, parts, value=None, note=""):
    return sign(key, name, 11, box, parts, value=value, note=note)


def gar_quick():
    return quick_cut(sign_gar())


def au_quick():
    return quick_cut(sign_au())


def ground(x0, x1, y, h=4.5):
    return part(f"{x0},{y}c {x1},{y}c {x1},{y + h}c {x0},{y + h}c")


def dark(x0, y0, x1, y1):
    return f"{x0},{y0}c {x1},{y0}c {x1},{y1}c {x0},{y1}c"


# 11-003 house, roof and door: house. A flat-roofed house of mud brick with its coping, a
# dark doorway under a lintel, a high window, and the light shelter of poles on the roof.
def s003(v, q):
    body = part("18,32c 82,32c 82,90c 18,90c", detail=[] if q else [op("51,56c 65,56c")],
                solid=[dark(53, 60, 63, 90), dark(27, 44, 37, 48.5)])
    coping = part("14,26c 86,26c 86,32c 14,32c")
    out = [body, coping, ground(6, 94, 90)]
    if v == "a":
        out = [part("22,10c 25,10c 25,26c 22,26c"), part("45,10c 48,10c 48,26c 45,26c"),
               part("17,6c 53,6c 53,10c 17,10c")] + out
    return S("house, roof and door", "house", (100, 96), out)


# 11-004 domed granary: granary, storehouse (habtun). The beehive dome of mud on its stepped
# footing, the filling hatch at its crown, the emptying hatch at its foot sealed with a knot,
# and a ladder laid against it to reach the top.
def s004(v, q):
    footing = [part("16,88c 84,88c 84,95c 16,95c"), part("23,82c 77,82c 77,88c 23,88c")]
    dome = part("27,82c 26,62 29,42 36,26 43,15 50,12 57,15 64,26 71,42 74,62 73,82c",
                detail=[] if q else [op("29.5,52 50,55 70.5,52"), op("27.4,68 50,71 72.6,68")],
                solid=[dark(45, 21, 55, 27)])
    lid = part("43,13c 57,13c 56,9c 44,9c")
    door = part("43,62c 57,62c 57,82c 43,82c",
                detail=[] if q else [op("50,62c 50,82c")])
    knot = part(ellipse(50, 71, 2.6, 2.2, 10), solid=[ellipse(50, 71, 2.6, 2.2, 10)])
    out = footing + [dome, lid, door, knot]
    if not q:
        rails = [part(polyband("8,88c 30,22c", 2.4)), part(polyband("16,88c 37,24c", 2.4))]
        rungs = part(None, detail=[op(f"{8 + 22 * t + 1},{88 - 66 * t}c {16 + 21 * t - 1},{88 - 64 * t}c") for t in (0.15, 0.35, 0.55, 0.75)])
        out += rails + [rungs]
    return S("domed granary", "habtun, the storehouse", (100, 96), out)


# 11-005 wall with a gate: wall, enclosure. A long brick wall under its coping, broken by a
# gateway whose two piers stand above it, the way under the lintel dark.
def s005(v, q):
    wl = part("4,22c 37,22c 37,58c 4,58c", detail=bricks(4, 22, 37, 58, 5, 3, q))
    wr = part("63,22c 96,22c 96,58c 63,58c", detail=bricks(63, 22, 96, 58, 5, 3, q))
    cl = part("2,17c 37,17c 37,22c 2,22c")
    cr = part("63,17c 98,17c 98,22c 63,22c")
    piers = [part("35,9c 44,9c 44,58c 35,58c"), part("56,9c 65,9c 65,58c 56,58c")]
    caps = [part("33,4c 46,4c 46,9c 33,9c"), part("54,4c 67,4c 67,9c 54,9c")]
    lintel = part("44,24c 56,24c 56,29c 44,29c")
    way = part("44,29c 56,29c 56,58c 44,58c", solid=[dark(44, 29, 56, 58)])
    return S("wall with a gate", "wall, enclosure", (100, 63), [wl, wr, cl, cr] + piers + caps + [lintel, way, ground(2, 98, 58)])


# 11-006 gate: gate, door. A doorway of two posts under a beam whose ends run past them, on its
# sill; one plank leaf stands open on its pivots, the way beyond it dark.
def s006(v, q):
    posts = [part("20,17c 30,17c 30,91c 20,91c"), part("70,17c 80,17c 80,91c 70,91c")]
    beam = part("10,9c 90,9c 90,17c 10,17c")
    way = part("30,17c 70,17c 70,91c 30,91c", solid=[dark(44, 17, 70, 91)])
    leaf = part("30,21c 44,25c 44,87c 30,91c", detail=[] if q else [op("35,22.6c 35,89.6c"), op("39.5,23.8c 39.5,88.3c")])
    pivots = [part("31,19c 35,19c 35,22c 31,22c", solid=[dark(31, 19, 35, 22)]),
              part("31,90c 35,90c 35,93c 31,93c", solid=[dark(31, 90, 35, 93)])]
    sill = part("12,91c 88,91c 88,97c 12,97c")
    return S("gate", "gate, door", (100, 100), [way, leaf] + posts + [beam, sill] + pivots)


# 11-007 bolt and lock plate: lock, bolt (qelzu). The bronze plate nailed to the door, the bolt
# running through its two staples with its lifting handle, shot into the keeper on the post
# (.a) or drawn back out of it (.b).
def s007(v, q):
    dx = 0 if v == "a" else -14
    plate = part("26,6c 66,6c 66,46c 26,46c",
                 solid=[circle(x, y, 1.8, 8) for x in (31, 61) for y in (11, 41)])
    bolt = part(f"{12 + dx},21c {84 + dx},21c {84 + dx},31c {12 + dx},31c",
                detail=[op(f"{16 + dx},26c {80 + dx},26c")])
    handle = part(f"{44 + dx},21c {44 + dx},12c {42 + dx},10 {44 + dx},7 {47 + dx},6 {50 + dx},7 {52 + dx},10 {50 + dx},12c {50 + dx},21c")
    staples = [part("32,16c 38,16c 38,36c 32,36c"), part("56,16c 62,16c 62,36c 56,36c")]
    keeper = part("76,13c 92,13c 92,39c 76,39c", solid=[dark(76, 21, 80, 31)] if v == "b" else [])
    post = part("80,2c 98,2c 98,50c 80,50c")
    return S("bolt and lock plate", "qelzu, the bolt", (100, 52), [post, plate, bolt, handle] + staples + [keeper],
             value="q-l-z")


# 11-008 open court within walls: court. The court seen from above: its wall round an open
# square, the gateway in the near side between two pier-towers, a colonnade along the far side.
def s008(v, q):
    wall = part(wall_ring(6, 6, 94, 80, 6, (42, 58)))
    out = [wall]
    if not q:
        out += [part(circle(x, 22, 2.8, 10)) for x in (22, 36, 50, 64, 78)]
        out.append(part(None, detail=[op("16,30c 84,30c")]))
    out += [part("34,74c 42,74c 42,88c 34,88c"), part("58,74c 66,74c 66,88c 58,88c")]
    return S("open court within walls", "court", (100, 90), out)


# 11-009 hall with a row of pillars: hall, the Genzet. The roof slab with its beam ends,
# carried on a row of plain square pillars with block capitals and footings, on a stepped
# platform.
def s009(v, q):
    xs = (13, 31.5, 50, 68.5, 87) if v == "a" else (16, 50, 84)
    roof = part("4,10c 96,10c 96,20c 4,20c",
                detail=[] if q else [op("4,15c 96,15c")])
    beams = [] if q else [part(f"{x - 2.5},20c {x + 2.5},20c {x + 2.5},23c {x - 2.5},23c", solid=[dark(x - 2.5, 20, x + 2.5, 23)]) for x in xs]
    pil = []
    for x in xs:
        pil.append(part(f"{x - 3.4},26c {x + 3.4},26c {x + 4},66c {x - 4},66c"))
        pil.append(part(f"{x - 5.5},22.5c {x + 5.5},22.5c {x + 5.5},26.5c {x - 5.5},26.5c"))
        pil.append(part(f"{x - 6},66c {x + 6},66c {x + 6},70c {x - 6},70c"))
    plat = [part("6,70c 94,70c 94,75c 6,75c"), part("2,75c 98,75c 98,80c 2,80c")]
    return S("hall with a row of pillars", "the Genzet, the hall", (100, 82), [roof] + pil + beams + plat)


# 11-011 small shrine on a plinth: shrine. A small closed house of the god on a stepped plinth,
# its roof slab overhanging, the god's amber disk on a short stand above it, the door open
# on the disk within.
def s011(v, q):
    plinth = [part("12,88c 88,88c 88,96c 12,96c", detail=[] if q else [op("50,88c 50,96c"), op("31,88c 31,96c"), op("69,88c 69,96c")]),
              part("22,80c 78,80c 78,88c 22,88c")]
    box = part("30,36c 70,36c 70,80c 30,80c")
    roof = part("24,29c 76,29c 76,36c 24,36c")
    door = part("41,48c 59,48c 59,80c 41,80c", detail=[] if q else [op("43.5,50.5c 56.5,50.5c 56.5,80c"), op("43.5,50.5c 43.5,80c")])
    inner = part(circle(50, 62, 4.4, 14), solid=[circle(50, 62, 4.4, 14)])
    stand = part("48.4,15c 51.6,15c 51.6,29c 48.4,29c")
    disk = part(circle(50, 10, 6.5, 18), detail=[] if q else [(circle(50, 10, 3.6, 14), True)])
    return S("small shrine on a plinth", "shrine", (100, 98), [stand, disk, box, roof, door, inner] + plinth)


# 11-012 tower with a sighting slot: observatory. A tall brick tower narrowing as it rises,
# the tall dark slot cut near its top, its parapet, and the forked sighting rod set on the roof.
def s012(v, q):
    tower = part("15,92c 45,92c 42,26c 18,26c", detail=bricks(16.5, 50, 43.5, 92, 6, 2, q))
    slot = part("27.6,32c 32.4,32c 32.4,52c 27.6,52c", solid=[dark(27.6, 32, 32.4, 52)])
    parapet = part("13,20c 47,20c 47,26c 13,26c")
    out = [tower, slot, parapet]
    if v == "a":
        out = [part("28.6,6c 31.4,6c 31.4,20c 28.6,20c"), part(band("24,0 26,5 30,7.2 34,5 36,0", 2.2, 2.2))] + out
    out.append(ground(8, 52, 92))
    return S("tower with a sighting slot", "the observatory", (60, 97), out)


# 11-013 cabinet of rolls: archive. A tall cabinet on short legs under its cornice, three
# shelves, each holding a row of rolls seen end on, tied.
def s013(v, q):
    frame = part("10,10c 70,10c 70,90c 10,90c")
    cornice = part("6,4c 74,4c 74,10c 6,10c")
    legs = [part("12,90c 18,90c 18,97c 12,97c"), part("62,90c 68,90c 68,97c 62,97c")]
    inner = part("15,15c 65,15c 65,85c 15,85c")
    shelves = [part(f"15,{y}c 65,{y}c 65,{y + 3}c 15,{y + 3}c") for y in (37, 60)]
    rolls = []
    for y0, y1 in ((15, 37), (40, 60), (63, 85)):
        for x in (21.5, 32.5, 43.5, 54.5) if not q else (24, 40, 56):
            r = 5.0 if not q else 6.6
            cy2 = y1 - r - 0.4
            rolls.append(part(circle(x + (1 if q else 0), cy2, r, 14), solid=[] if q else [circle(x, cy2, 1.3, 8)]))
    return S("cabinet of rolls", "the archive", (80, 99), [frame, cornice] + legs + [inner] + shelves + rolls)


# 11-014 stair of cut steps down to water: the Measure, the flood stair. The stair of the
# Measure (the kit of the man reading it, at full size): cut steps going down to the right,
# each riser notched with its cubit cut, the water standing over the lowest step.
def s014(v, q):
    from g01 import stair_kit
    parts = stair_kit(0.0, q, steps=5, rise=3.1, tread=3.4)
    parts = moved(parts, lambda x, y: (x + 6, y + 84))
    return S("stair of cut steps down to water", "the Measure, the flood stair", (100, 88), parts)


# 11-015 ramp: ramp, approach. A ramp of laid courses rising from the ground on the left to the
# top of a wall on the right.
def s015(v, q):
    ramp = part("4,56c 66,16c 66,56c",
                detail=[] if q else [op(f"{4 + 62 * (56 - y) / 40 + 1.5},{y}c 66,{y}c") for y in (26, 36, 46)])
    wall = part("66,16c 94,16c 94,56c 66,56c", detail=bricks(66, 16, 94, 56, 5, 2, q))
    coping = part("64,11c 96,11c 96,16c 64,16c")
    return S("ramp", "ramp, approach", (100, 61), [ramp, wall, coping, ground(2, 98, 56)])


# 11-016 rock-cut passage into a cliff: tomb, the royal Way. The cliff with its broken crest
# and bedding, the doorway cut square into its face with a stepped frame, the way into it dark.
def s016(v, q):
    cliff = part("4,90c 5,40c 10,30c 9,22c 18,14c 28,16c 36,8c 48,12c 58,6c 70,10c 80,6c 88,14c 94,24c 93,34c 96,42c 96,90c",
                 detail=[] if q else [op("5.2,50c 16,47c 26,50c 32,48c"), op("68,48c 78,51c 88,47c 95.8,49c"),
                                       op("5.4,70c 14,67c 24,70c 31,68c"), op("69,69c 80,72c 90,68c 95.8,70c"),
                                       op("12,28c 24,25c 36,28c 50,24c 62,27c 76,23c 90,27c")])
    frame = part("36,40c 64,40c 64,90c 36,90c")
    way = part("41,46c 59,46c 59,90c 41,90c", solid=[dark(41, 46, 59, 90)])
    return S("rock-cut passage into a cliff", "the royal Way", (100, 94), [cliff, frame, way, ground(2, 98, 90)])


# 11-017 low tomb with sloping sides: noble tomb. A long low tomb of laid stone, its sides
# battered in, a small dark door in its face, and the round-headed stone of its owner on its top.
def s017(v, q):
    body = part("10,58c 22,26c 78,26c 90,58c",
                detail=[] if q else [op("18.2,37c 81.8,37c"), op("14.1,48c 85.9,48c")],
                solid=[dark(45.5, 44, 54.5, 58)])
    cap = part("20,22c 80,22c 80,26c 20,26c")
    stele = stone_kit(50, 22, 18, 10, q)
    return S("low tomb with sloping sides", "the noble tomb", (100, 63), [stele, body, cap, ground(2, 98, 58)])


# 11-018 niche in a wall: niche, burial place. A brick wall under its coping, a round-headed
# niche cut into it in a stepped frame, dark within.
def s018(v, q):
    wall = part("4,10c 96,10c 96,64c 4,64c", detail=bricks(4, 10, 96, 64, 6, 6, q))
    coping = part("2,4c 98,4c 98,10c 2,10c")
    frame = part("34,58c 34,30 36,24 42,20 50,18.5 58,20 64,24 66,30 66,58c")
    niche = "40,58c 40,34 42,29 46,26 50,25.4 54,26 58,29 60,34 60,58c"
    inner = part(niche, solid=[niche])
    sill = part("31,58c 69,58c 69,62c 31,62c")
    return S("niche in a wall", "niche, burial place", (100, 68), [wall, coping, frame, inner, sill])


# 11-019 lintel over a door: tomb threshold, curse. A heavy lintel stone running past its jambs,
# its face cut with a line of marks (the curse), over a dark doorway on a threshold stone.
def s019(v, q):
    lintel = part("8,8c 92,8c 92,26c 8,26c",
                  detail=[] if q else [op(f"{x},12.5c {x},21.5c") for x in range(16, 86, 6)])
    jambs = [part("24,26c 38,26c 38,86c 24,86c", detail=[] if q else [op("24,46c 38,46c"), op("24,66c 38,66c")]),
             part("62,26c 76,26c 76,86c 62,86c", detail=[] if q else [op("62,46c 76,46c"), op("62,66c 76,66c")])]
    way = part("38,26c 62,26c 62,86c 38,86c", solid=[dark(38, 26, 62, 86)])
    sill = part("16,86c 84,86c 84,93c 16,93c")
    return S("lintel over a door", "the tomb threshold, the curse", (100, 96), [way] + jambs + [lintel, sill])


# 11-020 double-walled fortress: fortress, garrison (Qeztu). Seen from above: two walls one
# within the other, square towers at the corners of each, the gates out of line, the outer
# wall's towers also halfway along each side.
def s020(v, q):
    outer = part(wall_ring(8, 8, 92, 92, 6, (44, 56), "bottom"))
    inner = part(wall_ring(28, 28, 72, 72, 6, (44, 56), "top"))
    tw = []
    for x, y in ((8, 8), (92, 8), (8, 92), (92, 92)):
        tw.append(part(f"{x - 7},{y - 7}c {x + 7},{y - 7}c {x + 7},{y + 7}c {x - 7},{y + 7}c"))
    if v == "a":
        for x, y in ((50, 8), (8, 50), (92, 50)):
            tw.append(part(f"{x - 5},{y - 5}c {x + 5},{y - 5}c {x + 5},{y + 5}c {x - 5},{y + 5}c"))
    for x, y in ((28, 28), (72, 28), (28, 72), (72, 72)):
        tw.append(part(f"{x - 5},{y - 5}c {x + 5},{y - 5}c {x + 5},{y + 5}c {x - 5},{y + 5}c"))
    return S("double-walled fortress", "the fortress", (100, 100), [outer, inner] + tw)


# 11-021 court with a bench: school, house of writing. A court open to the air under a shade
# awning on two posts, a long bench in it with a writing tablet and an inkpot on it.
def s021(v, q):
    posts = [part("6,22c 12,22c 12,64c 6,64c"), part("88,22c 94,22c 94,64c 88,64c")]
    awning = part("2,16c 98,16c 98,22c 2,22c", detail=[] if q else [op(f"{x},16c {x},22c") for x in range(14, 90, 10)])
    seat = part("20,42c 80,42c 80,47c 20,47c")
    legs = [part("24,47c 28,47c 28,64c 24,64c"), part("72,47c 76,47c 76,64c 72,64c")]
    tablet = part("31,42c 34,28c 48,30c 46,42c",
                  detail=[] if q else [op("35.5,32 46,33.4"), op("34.8,36 45.6,37.3")])
    pot = part("58,42c 57,37 58,35c 64,35c 65,37 64,42c")
    reed = part(polyband("61,36c 70,27c", 1.6))
    return S("court with a bench", "the school, the house of writing", (100, 69),
             posts + [awning, reed, seat] + legs + [tablet, pot, ground(2, 98, 64)])


# 11-022 quay with a bollard: quay (telqas). The stone quay in squared courses under its coping,
# its face going down sheer into the water on the right, a bollard standing near its edge.
def s022(v, q):
    quay = part("4,26c 70,26c 70,66c 4,66c", detail=[] if q else bricks(4, 26, 70, 66, 4, 3, False))
    coping = part("2,21c 72,21c 72,26c 2,26c")
    bollard = [part("55,10c 63,10c 63,21c 55,21c"), part("51,5c 52,3 66,3 67,5c 63,10c 55,10c")]
    water = part(None, detail=[ripple(73, 98, y, 1.3, 3) for y in ((38, 48, 58) if not q else (40, 54))])
    return S("quay with a bollard", "telqas, the quay", (100, 68), [quay, coping] + bollard + [water])


# 11-024 temple front with a gate and a banner: temple, house of a god. The broad straight
# face of the house of a god under its coping, a frieze of disks along its head, its gate
# closed in the middle, and the god's standard flying at its side.
def s024(v, q):
    face = part("16,26c 92,26c 92,91c 16,91c",
                detail=[] if q else [(circle(x, 33.5, 2.6, 10), True) for x in (23, 31.6, 40.2, 48.8, 57.4, 66, 74.6, 83.2)]
                + [op("16,40c 92,40c")])
    coping = part("12,20c 96,20c 96,26c 12,26c")
    lintel = part("31,50c 77,50c 77,57c 31,57c")
    gate = part("41,57c 67,57c 67,91c 41,91c", detail=[op("54,57c 54,91c")] + ([] if q else [op("47.5,57c 47.5,91c"), op("60.5,57c 60.5,91c")]))
    jambs = [part("35,57c 41,57c 41,91c 35,91c"), part("67,57c 73,57c 73,91c 67,91c")]
    standard = banner_kit(7, 6, 91, 0.62, q)
    return S("temple front with a gate and a banner", "the temple, the house of a god", (100, 96),
             [face, coping, gate] + jambs + [lintel] + standard + [ground(2, 98, 91)])


# 11-025 scaffold against a wall: build, raise a wall. A wall going up in courses, its top
# still stepped where the work stands, and against it a scaffold of lashed poles with its
# plank decks.
def s025(v, q):
    wall = part("58,94c 58,30c 70,30c 70,22c 82,22c 82,14c 94,14c 94,94c", detail=bricks(58, 30, 94, 94, 8, 3, q))
    poles = [part("12,8c 16,8c 16,94c 12,94c"), part("38,8c 42,8c 42,94c 38,94c")]
    decks = [part("8,34c 58,34c 58,38c 8,38c"), part("8,62c 58,62c 58,66c 8,66c")]
    out = [wall] + poles + decks
    if not q:
        out.append(part(polyband("15,90c 39,40c", 2.2)))
        out += [part(f"{x - 2.6},{y - 1.2}c {x + 2.6},{y - 1.2}c {x + 2.6},{y + 1.2}c {x - 2.6},{y + 1.2}c",
                     solid=[f"{x - 2.6},{y - 1.2}c {x + 2.6},{y - 1.2}c {x + 2.6},{y + 1.2}c {x - 2.6},{y + 1.2}c"])
                for x in (14, 40) for y in (31, 59)]
        out.append(part("22,26c 32,26c 32,34c 22,34c"))
    out.append(ground(2, 98, 94))
    return S("scaffold against a wall", "build, raise a wall", (100, 98), out)


SIGNS = {
    "11-001.a": sign_gar,
    "11-001.b": gar_quick,
    "11-002.a": sign_au,
    "11-002.b": au_quick,
}
for _id, _fn in (("003", s003), ("004", s004), ("005", s005), ("006", s006), ("007", s007), ("008", s008), ("009", s009),
                 ("011", s011), ("012", s012), ("013", s013), ("014", s014), ("015", s015), ("016", s016), ("017", s017),
                 ("018", s018), ("019", s019), ("020", s020), ("021", s021), ("022", s022), ("024", s024), ("025", s025)):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"11-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 2 ========================================================================================


# 11-010 inner room within a temple: the sanctuary (gazlet). Seen from above, as the court and the
# fortress are: the temple's wall a double outline with its gate, and inside it a small closed
# room, its door shut.
def s010(v, q):
    outer = part(wall_ring(4, 8, 96, 92, 7.0, (42, 58)))
    room = part(wall_ring(32, 30, 68, 70, 5.0, (44, 56)))
    door = part("44,66.4c 56,66.4c 56,69c 44,69c", solid=["44,66.4c 56,66.4c 56,69c 44,69c"])
    return S("inner room within a temple", "the sanctuary", (100, 100), [outer, room, door])


for _id, _fn in (("010", s010),):
    for _v, _q in (("a", False), ("b", True)):
        SIGNS[f"11-{_id}.{_v}"] = (lambda fn=_fn, v=_v, q=_q: fn(v, q))


# == signs 3 ========================================================================================

from g01 import register  # noqa: E402


# 11-023 stair descending into a hidden channel (Khelathi): tunnel-well. Cut steps going down from
# the ground line at the left into the earth, and at their foot the arched mouth of a channel
# running on under the ground to the right, water along its floor; the ground lies over it all.
def s1123(v, q):
    earth = part("2,20c 98,20c 98,96c 2,96c",
                 detail=[] if q else [op("70,32 76,36"), op("84,40 90,44"), op("14,74 20,78"), op("80,86 86,90")])
    steps = "4,20c 14,20c 14,32c 24,32c 24,44c 34,44c 34,56c 44,56c 44,68c 54,68c"
    cut = part(steps + " 54,86c 4,86c", show=[(parse(steps + " 54,86c"), False)])
    tunnel = part("50,86c 50,62 58,54 70,54 98,54c 98,86c")
    water = part(None, detail=[ripple(54, 96, 80, 1.4, 5)])
    box, out = fit_box([tint(earth, "pottery"), tint(cut, "stone"), tint(tunnel, "ground"), tint(water, "water")], 100, 90)
    return S("stair descending into a hidden channel", "tunnel-well", box, out)


register(SIGNS, "11", [("023", s1123, 2)])

# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Khelathi-zethu drawing library: the spline and part model, the hairline stroker and the
erase-behind union, the figure canon with its head, hand and body kits, `filled_outline`,
and the quadrat and cord layout used to set inscriptions.

THE SOURCE. Every sign is a list of parts, back to front. A part is a closed silhouette
(`sil`) written as a point list through which a smooth cubic Bezier spline is laid: a
point is "x,y" (a smooth point, the curve passes through with a continuous tangent) or
"x,yc" (a corner). Coordinates are in the sign's own box, in quadrat units (a full
quadrat is 100 x 100), y down, every sign facing right. A part may also carry:

  show    the visible contour, when only part of the silhouette is drawn (an open path);
  detail  interior contours at the same hairline (open or closed paths);
  solid   regions filled solid (a pupil, a knot, the disk).

THE INK. Each part first knocks out the ink of the parts behind it inside its silhouette,
then adds its contour stroked with the hairline (butt caps, miter joins) and its solids;
the union of everything is the sign. Stroking happens after the sign is scaled into place,
so the hairline is the same fraction of the quadrat whatever slot a sign is set in.
`filled_outline` gives the filled variant: the union of the silhouettes and solids.
"""

import math
import subprocess
import sys
from pathlib import Path

import pathops

HERE = Path(__file__).resolve().parent
HAIR = 1.5  # contour weight, in quadrat units (a quadrat is 100)
INK = "#1d1a17"
PAPER = "#f3ecdc"

# -- splines -------------------------------------------------------------------------------


def parse(spec):
    """'x,y x,yc ...' -> [(x, y, corner)]; a list of tuples passes through."""
    if not isinstance(spec, str):
        return [(p[0], p[1], p[2] if len(p) > 2 else False) for p in spec]
    out = []
    for tok in spec.split():
        corner = tok.endswith("c")
        x, y = tok.rstrip("c").split(",")
        out.append((float(x), float(y), corner))
    return out


def _unit(dx, dy):
    L = math.hypot(dx, dy)
    return (dx / L, dy / L) if L > 1e-9 else (0.0, 0.0)


def spline(pts, closed):
    """Cubic segments [(p0, c1, c2, p1)] through the points. A smooth point's tangent bisects
    the directions to its neighbours; a corner's outgoing tangent bends toward the next smooth
    point's (a natural end), or runs straight when the next point is a corner too."""
    n = len(pts)
    P = [(p[0], p[1]) for p in pts]
    C = [p[2] for p in pts]
    if not closed:
        C[0] = C[-1] = True

    def nb(i, d):
        j = i + d
        if closed:
            return j % n
        return j if 0 <= j < n else None

    T = [None] * n
    for i in range(n):
        if C[i]:
            continue
        a, b = nb(i, -1), nb(i, 1)
        u0 = _unit(P[i][0] - P[a][0], P[i][1] - P[a][1])
        u1 = _unit(P[b][0] - P[i][0], P[b][1] - P[i][1])
        T[i] = _unit(u0[0] + u1[0], u0[1] + u1[1])
    segs = []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        p0, p1 = P[i], P[j]
        d = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        u = _unit(p1[0] - p0[0], p1[1] - p0[1])
        if T[i] is not None:
            t0 = T[i]
        elif T[j] is not None:
            t0 = _unit(2 * u[0] - T[j][0], 2 * u[1] - T[j][1])
        else:
            t0 = u
        if T[j] is not None:
            t1 = T[j]
        elif T[i] is not None:
            t1 = _unit(2 * u[0] - T[i][0], 2 * u[1] - T[i][1])
        else:
            t1 = u
        k = d / 3
        segs.append((p0, (p0[0] + t0[0] * k, p0[1] + t0[1] * k), (p1[0] - t1[0] * k, p1[1] - t1[1] * k), p1))
    return segs


def bez(seg, t):
    p0, c1, c2, p1 = seg
    m = 1 - t
    return tuple(m * m * m * p0[k] + 3 * m * m * t * c1[k] + 3 * m * t * t * c2[k] + t * t * t * p1[k] for k in (0, 1))


def bez_d(seg, t):
    p0, c1, c2, p1 = seg
    m = 1 - t
    return tuple(3 * m * m * (c1[k] - p0[k]) + 6 * m * t * (c2[k] - c1[k]) + 3 * t * t * (p1[k] - c2[k]) for k in (0, 1))


# -- shape helpers (all return point lists for parse) --------------------------------------


def ellipse(cx, cy, rx, ry, n=16, rot=0.0):
    r = math.radians(rot)
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r), False))
    return out


def circle(cx, cy, r, n=16):
    return ellipse(cx, cy, r, r, n)


def band(spec, w0, w1=None, start="butt", end="butt", step=4.0, wfun=None):
    """A closed outline round a smooth centreline: width w0 at the start, w1 at the end.
    An end is 'butt' (square across), 'point' (the sides meet) or 'round'."""
    w1 = w0 if w1 is None else w1
    segs = spline(parse(spec), False)
    samples = []
    total = sum(math.hypot(s[3][0] - s[0][0], s[3][1] - s[0][1]) for s in segs)
    acc = 0.0
    for si, s in enumerate(segs):
        L = math.hypot(s[3][0] - s[0][0], s[3][1] - s[0][1])
        k = max(2, int(round(L / step)))
        for q in range(k + (1 if si == len(segs) - 1 else 0)):
            t = q / k
            samples.append((bez(s, t), bez_d(s, t), (acc + L * t) / total))
        acc += L
    left, right = [], []
    for i, (p, d, f) in enumerate(samples):
        nx, ny = _unit(-d[1], d[0])
        w = (wfun(f) if wfun else w0 + (w1 - w0) * f) / 2
        left.append((p[0] + nx * w, p[1] + ny * w, False))
        right.append((p[0] - nx * w, p[1] - ny * w, False))
    if start == "point":
        p = samples[0][0]
        left[0] = right[0] = (p[0], p[1], True)
    if end == "point":
        p = samples[-1][0]
        left[-1] = right[-1] = (p[0], p[1], True)
    if end == "butt":
        left[-1] = (*left[-1][:2], True)
        right[-1] = (*right[-1][:2], True)
    if start == "butt":
        left[0] = (*left[0][:2], True)
        right[0] = (*right[0][:2], True)
    out = list(left)
    if end == "round":
        p, d, _ = samples[-1]
        ux, uy = _unit(*d)
        w = (wfun(1) if wfun else w1) / 2
        out.append((p[0] + ux * w * 0.95, p[1] + uy * w * 0.95, False))
    out += right[::-1] if end != "point" else right[::-1][1:]
    if start == "round":
        p, d, _ = samples[0]
        ux, uy = _unit(*d)
        w = (wfun(0) if wfun else w0) / 2
        out.append((p[0] - ux * w * 0.95, p[1] - uy * w * 0.95, False))
    if start == "point":
        out = out[:-1] if out[-1][:2] == out[0][:2] else out
    return out


def centre(spec, step=3.0):
    """Samples (point, tangent, fraction of length) along a smooth centreline."""
    segs = spline(parse(spec), False)
    total = sum(math.hypot(s[3][0] - s[0][0], s[3][1] - s[0][1]) for s in segs)
    out, acc = [], 0.0
    for si, s in enumerate(segs):
        L = math.hypot(s[3][0] - s[0][0], s[3][1] - s[0][1])
        k = max(2, int(round(L / step)))
        for q in range(k + (1 if si == len(segs) - 1 else 0)):
            t = q / k
            out.append((bez(s, t), bez_d(s, t), (acc + L * t) / total))
        acc += L
    return out


def band_piece(spec, w, t0=0.0, t1=1.0, ends=False, step=1.0):
    """A stretch of a band of constant width w between fractions t0 and t1 of its length, as
    a part whose visible contour is its two sides only (ends=False): pieces of one band laid
    over one another then join without a seam."""
    sm = [s for s in centre(spec, step) if t0 - 1e-9 <= s[2] <= t1 + 1e-9]
    left, right = [], []
    for p, d, _ in sm:
        nx, ny = _unit(-d[1], d[0])
        left.append((p[0] + nx * w / 2, p[1] + ny * w / 2, False))
        right.append((p[0] - nx * w / 2, p[1] - ny * w / 2, False))
    for side in (left, right):
        side[0] = (*side[0][:2], True)
        side[-1] = (*side[-1][:2], True)
    sil = left + right[::-1]
    show = None if ends else [(left, False), (right, False)]
    return part(sil, show=show)


def polyband(pts, w):
    """A mitred strip of width w along a polyline, as corner points of a closed outline."""
    P = [(p[0], p[1]) for p in parse(pts)]
    n = len(P)
    left, right = [], []
    for i in range(n):
        if i == 0:
            d = _unit(P[1][0] - P[0][0], P[1][1] - P[0][1])
            nx, ny, k = -d[1], d[0], 1.0
        elif i == n - 1:
            d = _unit(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])
            nx, ny, k = -d[1], d[0], 1.0
        else:
            d0 = _unit(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])
            d1 = _unit(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1])
            m = _unit(-d0[1] - d1[1], d0[0] + d1[0])
            k = 1 / max(0.3, m[0] * -d0[1] + m[1] * d0[0])
            nx, ny = m
        left.append((P[i][0] + nx * w / 2 * k, P[i][1] + ny * w / 2 * k, True))
        right.append((P[i][0] - nx * w / 2 * k, P[i][1] - ny * w / 2 * k, True))
    return left + right[::-1]


def union_poly(*polys):
    """The outline of the union of straight-sided polygons, as corner points (one contour)."""
    paths = []
    for poly in polys:
        q = pathops.Path()
        pts = parse(poly)
        q.moveTo(pts[0][0], pts[0][1])
        for x, y, _ in pts[1:]:
            q.lineTo(x, y)
        q.close()
        paths.append(q)
    out = pathops.Path()
    pathops.union(paths, out.getPen())
    pts = []
    for verb, seg in out.segments:
        if verb in ("moveTo", "lineTo"):
            pts.append((seg[0][0], seg[0][1], True))
        elif verb == "closePath":
            break
    return pts


def _cross(a, b, c, d):
    """Whether segment ab crosses segment cd."""
    def orient(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return (orient(a, b, c) > 0) != (orient(a, b, d) > 0) and (orient(c, d, a) > 0) != (orient(c, d, b) > 0)


def weave(spec, w, axis, first_front=True):
    """Cut a band of width w where its centreline crosses the polyline `axis`, so that it can pass
    alternately in front of and behind whatever lies along the axis. Returns (behind, front)
    lists of parts; draw behind, then the thing it winds round, then front."""
    sm = centre(spec, 1.0)
    ax = [(p[0], p[1]) for p in parse(axis)]
    hits = []
    for i in range(len(sm) - 1):
        a, b = sm[i][0], sm[i + 1][0]
        if any(_cross(a, b, ax[j], ax[j + 1]) for j in range(len(ax) - 1)):
            hits.append((sm[i][2] + sm[i + 1][2]) / 2)
    cuts = [0.0] + [(hits[k] + hits[k + 1]) / 2 for k in range(len(hits) - 1)] + [1.0]
    behind, front = [], []
    for k in range(len(cuts) - 1):
        is_front = (k % 2 == 0) == first_front
        a, b = cuts[k], cuts[k + 1]
        if is_front:
            front.append(band_piece(spec, w, max(0.0, a - 0.03), min(1.0, b + 0.03)))
        else:
            behind.append(band_piece(spec, w, a, b))
    return behind, front, hits


def part(sil, show=None, detail=(), solid=(), knock=True):
    return dict(sil=parse(sil) if sil is not None else None, show=show, detail=list(detail), solid=list(solid), knock=knock)


def tint(p, cat):
    """A part, or every part of a list, tagged with the paint category its enclosed regions take.
    The tag never changes the ink."""
    if isinstance(p, list):
        return [tint(q, cat) for q in p]
    return dict(p, paint=cat)


def paint_only(sil, cat):
    """A part that draws no ink and knocks nothing out: it only names the paint of the region
    its silhouette covers, such as the hole of a ring."""
    return dict(part(sil, show=[], knock=False), paint=cat)


def op(spec, closed=False):
    """A path for show/detail: open unless closed=True."""
    return (parse(spec), closed)


def xf_pts(pts, f):
    return [(*f(p[0], p[1]), p[2]) for p in pts]


# -- ink -----------------------------------------------------------------------------------


def to_path(pts, closed, f):
    pts = xf_pts(pts, f)
    p = pathops.Path()
    segs = spline(pts, closed)
    p.moveTo(*segs[0][0])
    for s in segs:
        p.cubicTo(s[1][0], s[1][1], s[2][0], s[2][1], s[3][0], s[3][1])
    if closed:
        p.close()
    return p


def stroked(pts, closed, f, hair):
    p = to_path(pts, closed, f)
    p.stroke(hair, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 3.0)
    p.convertConicsToQuads()
    return p


def filled(pts, f):
    p = to_path(pts, True, f)
    q = pathops.Path()
    pathops.union([p], q.getPen())
    return q


def sign_ink(sgn, f, hair):
    ink = pathops.Path()
    for pt in sgn["parts"]:
        if pt["sil"] is not None and pt["knock"]:
            ink = pathops.op(ink, filled(pt["sil"], f), pathops.PathOp.DIFFERENCE)
        adds = [ink]
        if pt["show"] is None:
            if pt["sil"] is not None:
                adds.append(stroked(pt["sil"], True, f, hair))
        else:
            for pts, closed in pt["show"]:
                adds.append(stroked(pts, closed, f, hair))
        for pts, closed in pt["detail"]:
            adds.append(stroked(pts, closed, f, hair))
        for s in pt["solid"]:
            adds.append(filled(parse(s), f))
        out = pathops.Path()
        pathops.union(adds, out.getPen())
        ink = out
    return ink


def filled_outline(sgn, f=lambda x, y: (x, y)):
    """The filled variant: every silhouette and solid as one region."""
    paths = []
    for pt in sgn["parts"]:
        if pt["sil"] is not None:
            paths.append(filled(pt["sil"], f))
        for s in pt["solid"]:
            paths.append(filled(parse(s), f))
    out = pathops.Path()
    pathops.union(paths, out.getPen())
    return out


def path_d(path):
    d = []
    for verb, pts in path.segments:
        P = lambda q: f"{q[0]:.2f} {q[1]:.2f}"
        if verb == "moveTo":
            d.append("M" + P(pts[0]))
        elif verb == "lineTo":
            d.append("L" + P(pts[0]))
        elif verb == "curveTo":
            d.append("C" + " ".join(P(q) for q in pts))
        elif verb == "qCurveTo":
            offs, on = list(pts[:-1]), pts[-1]
            if on is None:
                on = ((offs[-1][0] + offs[0][0]) / 2, (offs[-1][1] + offs[0][1]) / 2)
                d.append("M" + P(on))
            prev = offs[0]
            for nxt in offs[1:]:
                mid = ((prev[0] + nxt[0]) / 2, (prev[1] + nxt[1]) / 2)
                d.append("Q" + P(prev) + " " + P(mid))
                prev = nxt
            d.append("Q" + P(prev) + " " + P(on))
        elif verb == "closePath":
            d.append("Z")
    return "".join(d)


def place(sgn, x, y, w, h, quad, pad=0.0):
    """Scale a sign into the slot (x, y, w, h), centred; the hairline is HAIR% of `quad`, the
    size of the quadrat it is written in. Returns (svg path, ink bounds)."""
    bw, bh = sgn["box"]
    s = min(w * (1 - pad) / bw, h * (1 - pad) / bh)
    tx = x + (w - bw * s) / 2
    ty = y + (h - bh * s) / 2
    ink = sign_ink(sgn, lambda px, py: (tx + px * s, ty + py * s), HAIR * quad / 100)
    return f'<path d="{path_d(ink)}" fill="{INK}"/>', ink


# -- the figure kit ------------------------------------------------------------------------
# THE CANON. A standing figure is 20 units from sole to crown: knee 6, fork 9.5, waist and
# elbow 12.5, armpit 14.5, shoulder 16.5, chin 17, crown 20. The head is 3 units (crown to
# chin); the frontal shoulders are 6 units across for a man and 5 for a woman. A figure
# kneeling back on its heels stands 14 units. Every figure is scaled so its own height fills
# the quadrat's (94 of 100), so the unit is 94/20 standing and 94/14 kneeling. Pose
# vocabulary: profile head facing right, frontal eye, frontal shoulders, profile torso
# below the armpit, profile legs and feet.


FACE = ("0,0 0.20,0.04 0.31,0.15 0.36,0.32 0.37,0.38c 0.49,0.57c 0.40,0.61c 0.42,0.67 0.39,0.715c "
        "0.41,0.765 0.37,0.82c 0.39,0.90 0.35,0.97 0.26,1.0 0.13,0.975c")
FACE_BACK = " -0.28,0.84c -0.42,0.58 -0.39,0.22 -0.21,0.04"


def _local(x, y, h):
    return lambda pts: [(x + a * h, y + b * h, c) for a, b, c in parse(pts)]


def face(x, y, h):
    """A profile face looking right, crown at (x, y), head height h: the contour runs from the
    crown over the brow, nose, lips and chin to the throat; the back of the head is left to the
    hair. A frontal eye with its pupil, and a brow."""
    L = _local(x, y, h)
    eye = L("0.11,0.445c 0.20,0.405 0.29,0.44c 0.20,0.475")
    pupil = circle(x + 0.205 * h, y + 0.441 * h, 0.03 * h, 8)
    brow = L("0.12,0.37 0.21,0.345 0.30,0.37")
    return part(L(FACE + FACE_BACK), show=[(L(FACE), False)], detail=[(eye, True), (brow, False)], solid=[pupil])


def ear(x, y, h):
    L = _local(x, y, h)
    return part(L("-0.07,0.43 0.0,0.47 0.02,0.56 -0.03,0.66 -0.10,0.64 -0.14,0.53 -0.12,0.45"),
                detail=[(L("-0.05,0.50 -0.03,0.56 -0.07,0.61"), False)])


def skullcap(x, y, h):
    """The servant's skull-cap: hugging the skull from brow to nape, edged above the ear, with a
    short tail at the nape."""
    L = _local(x, y, h)
    return tint(part(L("0.345,0.26c 0.31,0.12 0.21,0.01 0.0,-0.03 -0.24,0.01 -0.42,0.20 -0.45,0.48 -0.40,0.74 "
                  "-0.50,0.90 -0.56,0.99c -0.40,0.94 -0.27,0.82c -0.22,0.70 -0.17,0.50 -0.06,0.38 0.14,0.30")), "hair")


def T(spec, x, y, ang=0.0, s=1.0, flip=False):
    """Points of `spec` (local coordinates) rotated by ang degrees, scaled, moved to (x, y)."""
    a = math.radians(ang)
    out = []
    for px, py, c in parse(spec):
        if flip:
            py = -py
        out.append((x + s * (px * math.cos(a) - py * math.sin(a)), y + s * (px * math.sin(a) + py * math.cos(a)), c))
    return out


HAND_UP = "-1.5,-1.9c 2.5,-2.0 4.3,-3.9 5.6,-3.5 5.8,-2.2 9.5,-2.1 12.6,-2.9 13.4,-1.8 12.2,0.3 8,1.8 3,2.0 -1.5,1.9c"


def hand_up(x, y, ang, w):
    """An open hand palm up, the wrist at (x, y), pointing along ang, wrist width w. The wrist
    edge is left open so the hand runs on from the forearm."""
    s = w / 3.2
    return part(T(HAND_UP, x, y, ang, s), show=[(T(HAND_UP, x, y, ang, s), False)])



HAND_RAISED = "-1.5,-1.8c 1.5,-2.0 3.4,-3.6 4.6,-3.4 4.6,-2.2 8,-2.2 11.6,-2.1 12.4,-1.1 11.8,0.5 8,1.9 3,2.0 -1.5,1.8c"
HAND_HANG = "-1.5,-1.8c 2.5,-2.0 5.6,-2.6 7.6,-1.9 8.4,-0.2 7.2,1.8 4.6,2.6 3.6,1.9 -1.5,1.8c"


def hand(x, y, ang, w, shape=HAND_RAISED):
    s = w / 3.6
    pts = T(shape, x, y, ang, s)
    return part(pts, show=[(pts, False)])

GROUPS = {
    1: "Men", 2: "Women", 3: "Gods and their attributes", 4: "The body", 5: "Beasts", 6: "Birds",
    7: "River creatures", 8: "Plants and grain", 9: "Sky, sun and stars", 10: "Land, water and the river",
    11: "Buildings", 12: "Boats", 13: "Tools, weapons and measures", 14: "Vessels and offerings",
    15: "Cloth, crowns and adornment", 16: "Strokes and figures",
}


def sign(key, name, group, box, parts, value=None, note=""):
    return dict(key=key, name=name, group=group, box=box, parts=parts, value=value, note=note)

def render_one(sgn, out_png, px=600):
    q = 100
    bw, bh = sgn["box"]
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="-10 -10 120 120">',
           f'<rect x="-10" y="-10" width="120" height="120" fill="{PAPER}"/>',
           f'<rect x="0" y="0" width="100" height="100" fill="none" stroke="#c9bc9e" stroke-width="0.3" stroke-dasharray="1 1"/>']
    path, _ = place(sgn, (100 - bw) / 2, (100 - bh) / 2, bw, bh, q)
    svg.append(path)
    svg.append("</svg>")
    tmp = out_png.with_suffix(".svg")
    tmp.write_text("\n".join(svg))
    subprocess.run(["rsvg-convert", "-w", str(px), "-o", str(out_png), str(tmp)], check=True)
    tmp.unlink()


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace("'", "&#39;")


def in_quadrat(sgn, x, y, q):
    """A sign at its own size in the quadrat at (x, y): a box of bw x bh units fills that much
    of the quadrat, centred."""
    bw, bh = sgn["box"]
    return place(sgn, x + (100 - bw) / 200 * q, y + (100 - bh) / 200 * q, bw / 100 * q, bh / 100 * q, q)


# -- geometry for clearances ---------------------------------------------------------------


def flatten(path, step=0.6):
    """Points along every contour of a pathops path."""
    pts, cur, start = [], None, None
    for verb, seg in path.segments:
        if verb == "moveTo":
            cur = start = seg[0]
            pts.append(cur)
        elif verb == "lineTo":
            a, b = cur, seg[0]
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
            pts += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
            cur = b
        elif verb == "curveTo":
            c = (cur,) + tuple(seg)
            L = sum(math.hypot(c[i + 1][0] - c[i][0], c[i + 1][1] - c[i][1]) for i in range(3))
            n = max(2, int(L / step))
            pts += [bez(c, k / n) for k in range(1, n + 1)]
            cur = seg[-1]
        elif verb == "qCurveTo":
            offs = [q for q in seg[:-1]]
            on = seg[-1]
            if on is None:
                on = ((offs[-1][0] + offs[0][0]) / 2, (offs[-1][1] + offs[0][1]) / 2)
            prev = cur
            for k, o in enumerate(offs):
                nxt = on if k == len(offs) - 1 else ((o[0] + offs[k + 1][0]) / 2, (o[1] + offs[k + 1][1]) / 2)
                for t in (0.25, 0.5, 0.75, 1.0):
                    m = 1 - t
                    pts.append((m * m * prev[0] + 2 * m * t * o[0] + t * t * nxt[0], m * m * prev[1] + 2 * m * t * o[1] + t * t * nxt[1]))
                prev = nxt
            cur = on
        elif verb == "closePath":
            cur = start
    return pts


def min_distance(a_pts, b_pts, cell=4.0):
    grid = {}
    for p in b_pts:
        grid.setdefault((int(p[0] // cell), int(p[1] // cell)), []).append(p)
    best = 1e9
    for p in a_pts:
        gx, gy = int(p[0] // cell), int(p[1] // cell)
        found = False
        for r in range(0, 40):
            for i in range(gx - r, gx + r + 1):
                for j in range(gy - r, gy + r + 1):
                    if max(abs(i - gx), abs(j - gy)) != r:
                        continue
                    for q in grid.get((i, j), ()):
                        d = math.hypot(p[0] - q[0], p[1] - q[1])
                        if d < best:
                            best = d
                        found = True
            if found and r * cell > best + cell:
                break
    return best


# -- the inscription layout -----------------------------------------------------------------
# A quadrat is dict(rows=[[sign, ...], ...], frame=bool); framed quadrats sit inside the
# royal-name cord.


def quadrat_ink(q, x, y, size):
    """Lay a quadrat's rows into the square at (x, y): rows split the height, a row's signs split
    its width right to left, each sign scaled into its slot by its own box. The hairline stays
    HAIR% of the quadrat. Returns (svg paths, inks)."""
    out, inks = [], []
    rows = q["rows"]
    rh = size / len(rows)
    for r, row in enumerate(rows):
        sw = size / len(row)
        for c, sgn in enumerate(row):
            sx = x + size - (c + 1) * sw
            sy = y + r * rh
            bw, bh = sgn["box"]
            slot_w = min(sw, sw * max(bw / 100, 0.45))
            slot_h = min(rh, rh * max(bh / 100, 0.45))
            path, ink = place(sgn, sx + (sw - slot_w) / 2, sy + (rh - slot_h) / 2, slot_w, slot_h, size, pad=0.12)
            out.append(path)
            inks.append(ink)
    return out, inks


def stadium(x0, y0, x1, y1, n=96):
    """Points round a stadium (a rectangle with round ends) on its long axis."""
    w, h = x1 - x0, y1 - y0
    pts = []
    if w >= h:
        r = h / 2
        L = w - h
        per = 2 * L + 2 * math.pi * r
        for k in range(n):
            t = k / n * per
            if t < L:
                pts.append((x0 + r + t, y0))
            elif t < L + math.pi * r:
                a = (t - L) / r - math.pi / 2
                pts.append((x1 - r + r * math.cos(a), y0 + r + r * math.sin(a)))
            elif t < 2 * L + math.pi * r:
                pts.append((x1 - r - (t - L - math.pi * r), y1))
            else:
                a = (t - 2 * L - math.pi * r) / r + math.pi / 2
                pts.append((x0 + r + r * math.cos(a), y0 + r + r * math.sin(a)))
    else:
        r = w / 2
        L = h - w
        per = 2 * L + 2 * math.pi * r
        for k in range(n):
            t = k / n * per
            if t < L:
                pts.append((x1, y0 + r + t))
            elif t < L + math.pi * r:
                a = (t - L) / r
                pts.append((x0 + r + r * math.cos(a), y1 - r + r * math.sin(a)))
            elif t < 2 * L + math.pi * r:
                pts.append((x0, y1 - r - (t - L - math.pi * r)))
            else:
                a = (t - 2 * L - math.pi * r) / r + math.pi
                pts.append((x0 + r + r * math.cos(a), y0 + r + r * math.sin(a)))
    return pts


def offset_closed(pts, d):
    """Offset a closed, clockwise (in y-down) point loop outward by d."""
    out = []
    n = len(pts)
    for i in range(n):
        a, b = pts[i - 1], pts[(i + 1) % n]
        tx, ty = _unit(b[0] - a[0], b[1] - a[1])
        out.append((pts[i][0] - ty * d, pts[i][1] + tx * d, False))
    return out


def cord(x0, y0, x1, y1, tie, q):
    """The surveyor's knotted cord round a name: a twisted cord (an outlined band with twist
    lines) on a stadium centreline, knotted at intervals, tied at `tie` ('left' or 'bottom') with
    the seal-knot and its two trailing ends. Returns a pathops ink in page coordinates."""
    hair = HAIR * q / 100
    return sign_ink(dict(parts=cord_parts(x0, y0, x1, y1, tie, q)), lambda x, y: (x, y), hair)


def cord_parts(x0, y0, x1, y1, tie, q):
    """The parts of `cord` (page units, q the quadrat it is set in): the two trailing ends, the
    outlined cord, its twist lines, the knots and the seal-knot, in that order. The cord-oval
    signs 16-011 and 16-012 draw from it with q = 100."""
    hair = HAIR * q / 100
    cw = 0.034 * q
    centre_pts = stadium(x0, y0, x1, y1, 160)
    outer = offset_closed(centre_pts, cw / 2)
    inner = offset_closed(centre_pts, -cw / 2)
    parts = [part(None, detail=[(outer, True), (inner, True)])]
    # twist lines across the cord, every 1.6 cord-widths
    n = len(centre_pts)
    per = sum(math.hypot(centre_pts[i][0] - centre_pts[i - 1][0], centre_pts[i][1] - centre_pts[i - 1][1]) for i in range(n))
    twists = []
    acc, nxt = 0.0, 0.0
    for i in range(n):
        a, b = centre_pts[i - 1], centre_pts[i]
        acc += math.hypot(b[0] - a[0], b[1] - a[1])
        if acc >= nxt:
            tx, ty = _unit(centre_pts[(i + 1) % n][0] - a[0], centre_pts[(i + 1) % n][1] - a[1])
            nx, ny = -ty, tx
            h = cw / 2 - hair * 0.5
            p0 = (b[0] + nx * h - tx * h * 0.7, b[1] + ny * h - ty * h * 0.7, True)
            p1 = (b[0] - nx * h + tx * h * 0.7, b[1] - ny * h + ty * h * 0.7, True)
            twists.append(([p0, p1], False))
            nxt += cw * 1.6
    parts.append(part(None, detail=twists))
    # knots along the cord, at the thirds of each long side
    beads = []
    if tie == "left":
        r = (y1 - y0) / 2
        for f in (0.3, 0.5, 0.7):
            bx = x0 + r + (x1 - x0 - 2 * r) * f if x1 - x0 > 2 * r else (x0 + x1) / 2
            beads += [(bx, y0), (bx, y1)]
        kx, ky, dx, dy = x0, (y0 + y1) / 2, -1, 0
    else:
        r = (x1 - x0) / 2
        for f in (0.3, 0.5, 0.7):
            by = y0 + r + (y1 - y0 - 2 * r) * f
            beads += [(x0, by), (x1, by)]
        kx, ky, dx, dy = (x0 + x1) / 2, y1, 0, 1
    for bx, by in beads:
        e = ellipse(bx, by, cw * 0.75, cw * 0.75, 10)
        parts.append(part(e, solid=[e]))
    # the seal-knot and its two trailing ends
    L = cw * 4.2
    ends = []
    for side in (-1, 1):
        px, py = -dy * side, dx * side
        spec = [(kx, ky), (kx + dx * L * 0.45 + px * L * 0.22, ky + dy * L * 0.45 + py * L * 0.22),
                (kx + dx * L + px * L * 0.42, ky + dy * L + py * L * 0.42)]
        b = band([(a, c) for a, c in spec], cw, cw * 0.8, "butt", "butt")
        ends.append(part(b, detail=[(T("0,0", 0, 0), False)][:0]))
    knot = ellipse(kx, ky, cw * 1.25, cw * 1.25, 12)
    return ends + parts + [part(knot, solid=[knot])]


def fit_cord(inks, tie, q):
    """The smallest stadium whose cord clears every ink inside it by at least two hairlines (we
    aim at three)."""
    hair = HAIR * q / 100
    want = 3 * hair
    cw = 0.034 * q
    xs = [b for ink in inks for b in (ink.bounds[0], ink.bounds[2])]
    ys = [b for ink in inks for b in (ink.bounds[1], ink.bounds[3])]
    x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
    pts = [p for ink in inks for p in flatten(ink, 1.2)]
    pad = want + cw * 0.8
    for grow in [k * 0.6 for k in range(60)]:
        if tie == "left":
            box = (x0 - pad - grow * 1.5, y0 - pad - grow * 0.5, x1 + pad + grow * 1.5, y1 + pad + grow * 0.5)
        else:
            box = (x0 - pad - grow * 0.5, y0 - pad - grow * 1.5, x1 + pad + grow * 0.5, y1 + pad + grow * 1.5)
        c = cord(*box, tie, q)
        d = min_distance(pts, flatten(c, 1.2))
        if d >= want:
            return box, c
    raise RuntimeError("no cord fits")



# -- the posable figure kit -----------------------------------------------------------------
# The canon above, made posable. A pose is written in canon units, x forward (right), y up,
# the ground at y=0; a standing figure's crown is at y=20. `figure` lays every body part as
# its own silhouette (limbs as tapered capsule chains, unioned into one outline), stacks
# them back to front (far arm, legs, neck, torso, garment, near arm, head) and fits the
# figure to the quadrat: its canon height fills 94 of 100, the sole on the quadrat's foot.
# The frontal shoulders are drawn 5 units across, as the approved pilot figures measure.
# Widths, in canon units: upper arm 1.05, elbow 0.85, wrist 0.68; hip 1.9, knee 1.2, ankle
# 0.78; neck 1.15; head 3.4 from crown to chin.

U = 4.7
HEAD = 3.4
ARM_W = (1.05, 0.85, 0.68)
LEG_W = (2.0, 1.15, 0.74)
CALF_W = 1.3


def xpart(p, f):
    """A part with every point mapped through f(x, y) -> (x, y)."""
    return dict(p, sil=xf_pts(p["sil"], f) if p["sil"] is not None else None,
                show=None if p["show"] is None else [(xf_pts(pts, f), c) for pts, c in p["show"]],
                detail=[(xf_pts(pts, f), c) for pts, c in p["detail"]],
                solid=[xf_pts(parse(s), f) for s in p["solid"]])


def rot_about(cx, cy, ang):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return lambda x, y: (cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca)


def _poly_path(pts):
    q = pathops.Path()
    q.moveTo(pts[0][0], pts[0][1])
    for p in pts[1:]:
        q.lineTo(p[0], p[1])
    q.close()
    return q


def _contours(path):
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


def _area(c):
    return 0.5 * sum(c[i - 1][0] * c[i][1] - c[i][0] * c[i - 1][1] for i in range(len(c)))


def outline(*polys, step=1.6, sharp=38.0):
    """The outer contour of the union of polygons, resampled every `step` units as smooth
    points, with a corner wherever the outline turns by more than `sharp` degrees (the crotch
    where two limbs meet)."""
    out = pathops.Path()
    ps = []
    for p in polys:
        q = parse(p)
        if _area(q) < 0:
            q = q[::-1]
        ps.append(_poly_path(q))
    pathops.union(ps, out.getPen())
    cs = _contours(out)
    c = max(cs, key=lambda k: abs(_area(k)))
    n = len(c)
    # drop near-duplicate vertices
    clean = [c[0]]
    for p in c[1:]:
        if math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) > 0.05:
            clean.append(p)
    # drop spikes: a vertex where the outline doubles back on itself
    changed = True
    while changed and len(clean) > 3:
        changed = False
        for i in range(len(clean)):
            a, b, d = clean[i - 1], clean[i], clean[(i + 1) % len(clean)]
            u0 = _unit(b[0] - a[0], b[1] - a[1])
            u1 = _unit(d[0] - b[0], d[1] - b[1])
            if u0[0] * u1[0] + u0[1] * u1[1] < -0.95:
                del clean[i]
                changed = True
                break
    c, n = clean, len(clean)
    flags = []
    for i in range(n):
        a, b, d = c[i - 1], c[i], c[(i + 1) % n]
        u0 = _unit(b[0] - a[0], b[1] - a[1])
        u1 = _unit(d[0] - b[0], d[1] - b[1])
        cosang = max(-1.0, min(1.0, u0[0] * u1[0] + u0[1] * u1[1]))
        flags.append(math.degrees(math.acos(cosang)) > sharp)
    pts = []
    for i in range(n):
        a, b = c[i], c[(i + 1) % n]
        pts.append((a[0], a[1], flags[i]))
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        k = int(L // step)
        for j in range(1, k + 1):
            t = j / (k + 1)
            pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, False))
    return pts


def limb(pts, widths, start="round", end="butt", n=20):
    """A tapered capsule chain through `pts` (drawing units), width per joint; 'round' or
    'butt' ends. Returns an outline point list."""
    P = [(p[0], p[1]) for p in parse(pts)]
    polys = []
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        wa, wb = widths[i] / 2, widths[i + 1] / 2
        d = _unit(b[0] - a[0], b[1] - a[1])
        nx, ny = -d[1], d[0]
        polys.append([(a[0] + nx * wa, a[1] + ny * wa, True), (b[0] + nx * wb, b[1] + ny * wb, True),
                      (b[0] - nx * wb, b[1] - ny * wb, True), (a[0] - nx * wa, a[1] - ny * wa, True)])
    for i, (p, w) in enumerate(zip(P, widths)):
        if (i == 0 and start != "round") or (i == len(P) - 1 and end != "round"):
            continue
        r = w / 2 * 1.015
        polys.append([(p[0] + r * math.cos(2 * math.pi * (k + 0.37) / n), p[1] + r * math.sin(2 * math.pi * (k + 0.37) / n), False)
                      for k in range(n)])
    return outline(*polys)


HAND_FIST = "-1.5,-1.8c 1.5,-2.1 3.6,-2.6 5.4,-2.3 6.6,-1.0 6.6,0.9 5.6,2.2 3.4,2.5 1.0,2.2 -1.5,1.8c"
HAND_FIST_THUMB = "1.4,-2.0 3.4,-0.6 5.4,-0.4"
HAND_POINT = ("-1.5,-1.8c 1.5,-2.1 3.6,-2.6 5.2,-2.5 9.6,-2.5 10.4,-1.7 9.6,-0.9 5.9,-0.8 6.3,0.6 "
              "5.4,2.2 3.2,2.5 1.0,2.2 -1.5,1.8c")
HANDS = dict(raised=HAND_RAISED, hang=HAND_HANG, fist=HAND_FIST, point=HAND_POINT)


def hand_kit(x, y, ang, w, kind="raised", flip=False, quick=False):
    """A hand at the wrist (x, y), pointing along ang, wrist width w; the wrist edge is open so
    the hand runs on from the forearm. Kinds: raised (open, fingers together, thumb up),
    hang, up (palm up), fist (closed on a haft; draw the haft before it), point (index out)."""
    if kind == "up":
        s = w / 3.2
        pts = T(HAND_UP, x, y, ang, s, flip)
        return part(pts, show=[(pts, False)])
    s = w / 3.6
    pts = T(HANDS[kind], x, y, ang, s, flip)
    det = []
    if kind in ("fist", "point") and not quick:
        det = [(T(HAND_FIST_THUMB, x, y, ang, s, flip), False)]
    return part(pts, show=[(pts, False)], detail=det)


FOOT = "-0.4,-0.55c -0.42,0.2 -0.62,0.75 -0.55,1.0c 2.85,1.0c 2.8,0.8 2.3,0.62 1.3,0.4 0.62,0.1 0.4,-0.55c"


def foot_kit(ax, ay, ang=0.0, scale=1.0):
    """A profile foot, toes forward, the ankle at (ax, ay) in drawing units; ang turns it about
    the ankle (positive: toe down). The ankle edge is open."""
    pts = T(FOOT, ax, ay, ang, U * scale)
    return part(pts, show=[(pts[:-1], False)])


def wig_short(x, y, h):
    """A man's short round wig, down to the jaw at the nape."""
    L = _local(x, y, h)
    return tint(part(L("0.33,0.24c 0.30,0.10 0.17,-0.03 -0.04,-0.05 -0.30,0.01 -0.47,0.24 -0.49,0.55 "
                  "-0.45,0.86c -0.20,0.86c -0.18,0.62 -0.11,0.43 0.08,0.30")), "hair")


def wig_long(x, y, h):
    """The long straight hair of a foreigner, to the shoulder, bound with a fillet."""
    L = _local(x, y, h)
    hair = part(L("0.31,0.20c 0.26,0.07 0.12,-0.04 -0.08,-0.05 -0.36,0.02 -0.55,0.30 -0.60,0.70 "
                  "-0.62,1.12 -0.56,1.40c -0.30,1.30c -0.22,1.0 -0.16,0.70 -0.10,0.42 0.10,0.28"),
                detail=[(L("-0.40,0.62 -0.44,1.0 -0.42,1.28"), False)])
    fil = part(L("0.31,0.14c 0.30,0.25c -0.20,0.20 -0.56,0.28c -0.56,0.16c -0.20,0.08"))
    tie = part(L("-0.56,0.18c -0.78,0.42 -0.86,0.56c -0.76,0.60c -0.56,0.30c"))
    return [tint(hair, "hair"), tint(tie, "red"), tint(fil, "red")]


def beard_pointed(x, y, h):
    L = _local(x, y, h)
    return tint(part(L("0.30,0.86c 0.34,1.02 0.36,1.20 0.42,1.32c 0.30,1.30 0.16,1.18 0.08,0.96c"),
                detail=[(L("0.22,1.0 0.28,1.2"), False)]), "hair")


def sidelock(x, y, h):
    """A child's side-lock on a shaved head."""
    L = _local(x, y, h)
    return tint(part(L("-0.30,0.30 -0.42,0.50 -0.48,0.80 -0.42,1.08 -0.32,1.28 -0.24,1.30 -0.32,1.04 "
                  "-0.34,0.76 -0.24,0.50"), detail=[(L("-0.38,0.6 -0.39,0.9 -0.32,1.15"), False)]), "hair")


def head_kit(cx, cy, hair="wig", quick=False, tilt=0.0, scale=1.0, beard=False):
    """The shared head at crown (cx, cy) in canon units: profile face, frontal eye, ear, and a
    hairdress: wig (the man's short wig), cap (the servant's skull-cap), bald, long (the
    foreigner's fillet-bound hair), lock (a child's side-lock), woman (the woman's long wig),
    girl (a girl's plait on a shaved head), crown (the stepped crown of the Gar-Au). beard is
    False, True (pointed) or "bushy". quick drops the ear and brow
    and leaves the eye as its pupil. tilt bows the head about the throat (positive: down)."""
    h = HEAD * U * scale
    x, y = cx * U, -cy * U
    f = face(x, y, h)
    if hair in ("bald", "lock", "girl"):
        f = dict(f, show=None)
    if quick:
        f = dict(f, detail=[], solid=[circle(x + 0.205 * h, y + 0.441 * h, 0.045 * h, 8)])
    parts = [f]
    if not quick and hair not in ("long",):
        parts.append(ear(x, y, h))
    if hair == "wig":
        parts.append(wig_short(x, y, h))
    elif hair == "cap":
        parts.append(skullcap(x, y, h))
    elif hair == "long":
        parts += wig_long(x, y, h)
    elif hair == "lock":
        parts.append(sidelock(x, y, h))
    elif hair in ("woman", "plait"):
        parts.append(wig_woman(x, y, h, quick))
    elif hair == "crown":
        parts += crown_gar_au(x, y, h, quick)
    elif hair == "girl":
        parts += girl_plait(x, y, h, quick)
    if beard == "bushy":
        parts.append(beard_bushy(x, y, h, quick))
    elif beard:
        parts.append(beard_pointed(x, y, h))
    if tilt:
        r = rot_about(x + 0.02 * h, y + 0.95 * h, tilt)
        parts = [xpart(p, r) for p in parts]
    return parts


def torso_kit(W, N, quick=False, chest=1.75, back=1.08, open_bottom=False):
    """The torso from the waist centre W to the neck base N (drawing units): frontal shoulders
    6 units across, a profile chest and back. Returns (part, near shoulder, far shoulder)."""
    d = _unit(N[0] - W[0], N[1] - W[1])
    fw = (-d[1], d[0])
    L = math.hypot(N[0] - W[0], N[1] - W[1]) / U

    def P(a, b, c=False):
        return (W[0] + (d[0] * a + fw[0] * b) * U, W[1] + (d[1] * a + fw[1] * b) * U, c)

    tilt = abs(math.degrees(math.atan2(d[0], -d[1])))
    k = max(0.55, 1.0 - max(0.0, tilt - 10) / 40 * 0.45)  # a stooping back rounds the far shoulder in
    pts = [P(0, -1.0, True), P(0.35 * L, -back), P(0.7 * L, -1.45 * (0.5 + k / 2)), P(L - 0.8, -2.2 * k), P(L - 0.3, -2.45 * k),
           P(L + 0.02, -2.0 * k), P(L + 0.12, -1.25 * (0.5 + k / 2)), P(L + 0.15, -0.6, True), P(L + 0.15, 0.5, True),
           P(L + 0.12, 1.2), P(L + 0.02, 2.0), P(L - 0.3, 2.45), P(L - 0.85, 2.3), P(L - 1.5, chest + 0.15),
           P(L - 2.1, chest), P(0.35 * L, 1.2), P(0, 1.05, True)]
    near = P(L - 0.6, 1.9)[:2]
    far = P(L - 0.75, -1.45)[:2]
    if open_bottom:
        return part(pts, show=[(pts, False)]), near, far
    return part(pts), near, far


def kilt_kit(W, N, down=(0.0, 1.0), length=4.6, flare=0.9, quick=False, pts=None):
    """The kilt from the waist, hanging along `down`: belt, wrap edge, and a hem flared forward.
    `pts` (canon units, y up) gives the four corners instead: waist back, waist front, hem
    front, hem back."""
    if pts is not None:
        P = [(x * U, -y * U, True) for x, y in pts]
        wb, wf, hf, hb = P
    else:
        d = _unit(N[0] - W[0], N[1] - W[1])
        fs = (-d[1], d[0])
        fs = _unit(fs[0] * 0.4 + 0.6, fs[1] * 0.4)  # the belt sits level-ish even on a stooping body
        k = _unit(*down)
        fk = (k[1], -k[0])
        wb = (W[0] - fs[0] * 1.15 * U, W[1] - fs[1] * 1.15 * U, True)
        wf = (W[0] + fs[0] * 1.15 * U, W[1] + fs[1] * 1.15 * U, True)
        hf = (wf[0] + (k[0] * length * 0.9 + fk[0] * flare) * U, wf[1] + (k[1] * length * 0.9 + fk[1] * flare) * U, True)
        hb = (wb[0] + (k[0] * length - fk[0] * 0.3) * U, wb[1] + (k[1] * length - fk[1] * 0.3) * U, True)
    mid_hem = ((hf[0] + hb[0]) / 2 + (hf[1] - hb[1]) * 0.04, (hf[1] + hb[1]) / 2 + 0.25 * U, False)
    sil = [wb, wf, hf, mid_hem, hb]
    det = []
    if not quick:
        t = 0.16
        b0 = (wb[0] + (hb[0] - wb[0]) * t, wb[1] + (hb[1] - wb[1]) * t, True)
        b1 = (wf[0] + (hf[0] - wf[0]) * t, wf[1] + (hf[1] - wf[1]) * t, True)
        det.append(([b0, b1], False))
        m = (b0[0] + (b1[0] - b0[0]) * 0.3, b0[1] + (b1[1] - b0[1]) * 0.3, True)
        h1 = (hf[0] + (hb[0] - hf[0]) * 0.12, hf[1] + (hb[1] - hf[1]) * 0.12, True)
        det.append(([m, h1], False))
    return tint(part(sil, detail=det), "linen")


def figure(pose, quick=False):
    """Build a figure from a pose dict (canon units, y up). Keys:

      neck, waist         the neck base and the waist centre (the spine)
      head                crown position (default above the neck); head_tilt; hair; beard
      near_arm, far_arm   [elbow, wrist]; near_hand, far_hand = (kind, angle) or None;
                          angle in degrees, 0 forward, 90 down, -90 up (default: the forearm's)
      near_leg, far_leg   [hip, knee, ankle]; near_foot, far_foot = angle or None (no foot)
      garment             'kilt', 'robe' or None; kilt_down (vector), kilt_len, kilt_pts
      back, mid, front    extra parts (drawing units, see C) laid behind everything, after
                          the torso and garment, and over everything
      height              canon height that fills the quadrat (default 20)
      no_far_arm          leave the far arm out
    """
    C = lambda x, y: (x * U, -y * U)
    N, W = C(*pose["neck"]), C(*pose["waist"])
    torso, sh_near, sh_far = torso_kit(W, N, quick, open_bottom=pose.get("garment", "kilt") is None and "kilt_spec" not in pose)
    parts = list(pose.get("back", []))

    def arm(key, sh):
        el, wr = pose[key]
        el, wr = C(*el), C(*wr)
        out = [part(limb([sh, el, wr], [w * U for w in ARM_W]))]
        hk = pose.get(key.replace("arm", "hand"), ("raised", None))
        if hk is not None:
            kind, ang = hk[0], hk[1]
            flip = hk[2] if len(hk) > 2 else False
            if ang is None:
                ang = math.degrees(math.atan2(wr[1] - el[1], wr[0] - el[0]))
            out.append(hand_kit(wr[0], wr[1], ang, ARM_W[2] * U, kind, flip, quick))
        return out

    def leg(key):
        hip, kn, an = [C(*p) for p in pose[key]]
        d = _unit(an[0] - kn[0], an[1] - kn[1])
        calf = (kn[0] + (an[0] - kn[0]) * 0.32 + d[1] * 0.14 * U, kn[1] + (an[1] - kn[1]) * 0.32 - d[0] * 0.14 * U)
        out = [part(limb([hip, kn, calf, an], [LEG_W[0] * U, LEG_W[1] * U, CALF_W * U, LEG_W[2] * U]))]
        fa = pose.get(key.replace("leg", "foot"), 0.0)
        if fa is not None:
            fa, fs = (fa, 1.0) if not isinstance(fa, tuple) else fa
            out.append(foot_kit(an[0], an[1], fa, fs))
        return out

    if "far_arm" in pose and not pose.get("no_far_arm"):
        parts += arm("far_arm", sh_far)
    if "far_leg" in pose:
        parts += leg("far_leg")
    if "near_leg" in pose:
        parts += leg("near_leg")
    parts += pose.get("legs_extra", [])
    hx, hy = pose.get("head", (pose["neck"][0] + 0.2, pose["neck"][1] + HEAD * pose.get("head_scale", 1.0) + 0.3))
    hscale = pose.get("head_scale", 1.0)
    throat = C(hx - 0.05 * HEAD * hscale, hy - 0.8 * HEAD * hscale)
    parts.append(part(limb([N, throat], [1.15 * U * hscale, 1.15 * U * hscale], "butt", "butt")))
    parts.append(torso)
    g = pose.get("garment", "kilt")
    if "kilt_spec" in pose:
        det = [] if quick and g != "robe" else [(CP(d), False) for d in pose.get("kilt_detail", [])]
        parts.append(tint(part(CP(pose["kilt_spec"]), detail=det), pose.get("garment_paint", "linen")))
    elif g == "kilt":
        parts.append(kilt_kit(W, N, pose.get("kilt_down", (0, 1)), pose.get("kilt_len", 4.6),
                              pose.get("kilt_flare", 0.9), quick, pose.get("kilt_pts")))
    elif g == "robe":
        parts.append(kilt_kit(W, N, pose.get("kilt_down", (0, 1)), pose.get("kilt_len", 10.6),
                              pose.get("kilt_flare", 0.6), True, pose.get("kilt_pts")))
    parts += pose.get("mid", [])
    if "near_arm" in pose:
        parts += arm("near_arm", sh_near)
    parts += head_kit(hx, hy, pose.get("hair", "wig"), quick, pose.get("head_tilt", 0.0), hscale,
                      pose.get("beard", False))
    parts += pose.get("front", [])
    return parts


def _bounds(parts):
    xs, ys = [], []
    for p in parts:
        groups = ([p["sil"]] if p["sil"] is not None else []) + [q for q, _ in p["detail"]] + [parse(s) for s in p["solid"]]
        if p["show"]:
            groups += [q for q, _ in p["show"]]
        for g in groups:
            for pt in g:
                xs.append(pt[0])
                ys.append(pt[1])
    return min(xs), min(ys), max(xs), max(ys)


def fit_figure(parts, height=20.0, ground=True, margin=3.0):
    """Scale parts (drawing units, ground at y=0) so `height` canon units fill 94 of the
    quadrat, the ground on y=97, and size the box to the ink. A figure whose ink would leave
    the quadrat is shrunk to fit. Returns (box, parts)."""
    x0, y0, x1, y1 = _bounds(parts)
    s = 94.0 / (height * U)
    base = 0.0 if ground else y1
    top_room = 97.0 - margin
    if (base - y0) * s > top_room:
        s = top_room / (base - y0)
    if (x1 - x0) * s > 100 - 2 * margin:
        s = (100 - 2 * margin) / (x1 - x0)
    bw = (x1 - x0) * s + 2 * margin
    if ground:
        f = lambda x, y: ((x - x0) * s + margin, 97.0 + y * s)
        bh = 100.0
    else:
        bh = (y1 - y0) * s + 2 * margin
        f = lambda x, y: ((x - x0) * s + margin, (y - y0) * s + margin)
    return (bw, bh), [xpart(p, f) for p in parts]


def C(x, y):
    """Canon units (y up) to drawing units, for props laid beside a figure."""
    return (x * U, -y * U)


def CP(spec):
    """A point list in canon units (y up) to drawing units, corner flags kept."""
    return [(x * U, -y * U, c) for x, y, c in parse(spec)]


# -- props: tools and goods a figure holds -----------------------------------------------------
# Every prop takes canon units (y up) like a pose and returns parts in drawing units, so it
# drops into a pose's back, mid or front list. These are the setting's own objects; group 13
# and 14 signs may draw their fuller forms from the same kits.


def rod(p0, p1, w=0.42, start="butt", end="butt"):
    """A straight haft, staff or pole of width w from p0 to p1."""
    a, b = C(*p0), C(*p1)
    return part(limb([a, b], [w * U, w * U], start, end))


def bent_rod(pts, w=0.42, start="butt", end="butt"):
    """A haft along a smooth centreline (canon points)."""
    return part(band([(*C(x, y), False) for x, y in pts], w * U, w * U, start, end, step=2.0))


def cord_line(pts, closed=False):
    """A cord drawn as a single hairline (rope, leash, string)."""
    return part(None, detail=[([(*C(x, y), False) for x, y in pts], closed)])


def jar_kit(x, y, ang=0.0, s=1.0, quick=False):
    """A Khelathi water jar: ovoid body, short neck, rolled lip, two cord bands. (x, y) is the
    body's centre; ang tilts it (positive: mouth turns forward and down)."""
    body = ("0,-2.55c 0.62,-2.55c 0.56,-2.05 0.95,-1.7 1.3,-0.9 1.25,0.25 0.75,0.95 0,1.15 "
            "-0.75,0.95 -1.25,0.25 -1.3,-0.9 -0.95,-1.7 -0.56,-2.05 -0.62,-2.55c")
    f = lambda spec: T(spec, x * U, -y * U, ang - 0.0, U * s)
    det = [] if quick else [(f("-1.02,-1.25 0,-1.15 1.02,-1.25"), False), (f("-1.3,-0.7 0,-0.58 1.3,-0.7"), False)]
    lip = part(f("-0.78,-2.55c 0.78,-2.55c 0.78,-2.9c -0.78,-2.9c"))
    return [part(f(body), detail=det), lip]


def stream_kit(pts, quick=False):
    """Water poured out: two or three wavering hairlines from a spout."""
    x0, y0 = pts[0]
    lines = []
    offs = (-0.35, 0.0, 0.35) if not quick else (-0.2, 0.2)
    for k, o in enumerate(offs):
        q = [(x + o * (1 + i * 0.4), y) for i, (x, y) in enumerate(pts)]
        q = [(x + (0.18 if (i + k) % 2 else -0.18), y) for i, (x, y) in enumerate(q)]
        lines.append(([(*C(x, y), False) for x, y in q], False))
    return part(None, detail=lines)


def oar_kit(p0, p1, blade=3.2, w=0.42, quick=False):
    """An oar from the loom p0 to the blade at p1: a leaf blade with a midrib."""
    a, b = C(*p0), C(*p1)
    d = _unit(b[0] - a[0], b[1] - a[1])
    ang = math.degrees(math.atan2(d[1], d[0]))
    L = blade
    shaft = part(limb([a, (b[0] - d[0] * L * U * 0.9, b[1] - d[1] * L * U * 0.9)], [w * U, w * U], "round", "butt"))
    bl = T(f"0,-0.3c {L * 0.25},-0.75 {L * 0.7},-0.85 {L},0c {L * 0.7},0.85 {L * 0.25},0.75 0,0.3c", 0, 0, 0, 1)
    pts = [(b[0] - d[0] * L * U + (px * d[0] - py * d[1]) * U, b[1] - d[1] * L * U + (px * d[1] + py * d[0]) * U, c) for px, py, c in bl]
    det = [] if quick else [([(b[0] - d[0] * L * U * 0.95, b[1] - d[1] * L * U * 0.95, True), (b[0] - d[0] * 0.5 * U, b[1] - d[1] * 0.5 * U, True)], False)]
    return [shaft, part(pts, detail=det)]


def hoe_kit(grip, head, quick=False):
    """The Khelathi hoe: a straight haft with a broad bronze blade lashed across its foot at a
    right angle, the lashing showing as three turns."""
    a, b = C(*grip), C(*head)
    d = _unit(b[0] - a[0], b[1] - a[1])
    haft = part(limb([a, b], [0.42 * U, 0.42 * U], "round", "butt"))
    # blade: perpendicular to the haft, turned toward the figure's front (d rotated)
    n = (-d[1], d[0]) if d[0] < 0 else (d[1], -d[0])
    def P(u, v):
        return (b[0] + (d[0] * u + n[0] * v) * U, b[1] + (d[1] * u + n[1] * v) * U)
    blade = part([(*P(-0.55, -0.35), True), (*P(0.45, -0.35), True), (*P(0.75, 2.6), True), (*P(0.0, 2.75), False), (*P(-0.75, 2.6), True)])
    lash = part([(*P(-0.75, -0.8), True), (*P(0.75, -0.8), True), (*P(0.75, 0.55), True), (*P(-0.75, 0.55), True)],
                detail=[] if quick else [([(*P(-0.75, -0.35), True), (*P(0.75, -0.35), True)], False),
                                         ([(*P(-0.75, 0.1), True), (*P(0.75, 0.1), True)], False)])
    return [haft, blade, lash]


def sickle_kit(x, y, ang=0.0, s=1.0, quick=False):
    """The Khelathi sickle: a short wooden grip and a shallow crescent bronze blade, its edge
    on the inside, a rivet at the grip. (x, y) is the grip's end; ang 0 has the blade forward
    and curving up."""
    f = lambda spec: T(spec, x * U, -y * U, ang, U * s)
    grip = part(f("0,-0.32c 1.6,-0.36c 1.6,0.36c 0,0.32c"))
    blade = part(f("1.5,-0.42c 2.9,-0.7 4.1,-1.5 4.8,-2.9 4.95,-3.5c 4.6,-2.55 3.7,-1.75 2.6,-1.25 1.5,0.05c"),
                 solid=[] if quick else [ellipse(*f("1.25,0")[0][:2], 0.12 * U * s, 0.12 * U * s, 8)])
    return [grip, blade]


def maul_kit(grip, head, quick=False):
    """A stone maul: an egg of stone lashed to the end of a short haft."""
    a, b = C(*grip), C(*head)
    d = _unit(b[0] - a[0], b[1] - a[1])
    ang = math.degrees(math.atan2(d[1], d[0]))
    haft = part(limb([a, b], [0.45 * U, 0.45 * U], "round", "butt"))
    stone = part(ellipse(b[0] + d[0] * 0.3 * U, b[1] + d[1] * 0.3 * U, 1.2 * U, 1.5 * U, 16, ang),
                 detail=[] if quick else [(T("-0.9,-0.4 0.9,-0.4", b[0], b[1], ang, U), False),
                                          (T("-0.9,0.4 0.9,0.4", b[0], b[1], ang, U), False)])
    return [haft, stone]


def block_kit(x0, y0, x1, y1, quick=False):
    """A cut stone block, with the dressing lines on its face."""
    pts = CP(f"{x0},{y0}c {x1},{y0}c {x1},{y1}c {x0},{y1}c")
    det = [] if quick else [(CP(f"{x0 + 0.25 * (x1 - x0)},{y1 - 0.2 * (y1 - y0)} {x0 + 0.45 * (x1 - x0)},{y1 - 0.45 * (y1 - y0)}"), False),
                            (CP(f"{x0 + 0.55 * (x1 - x0)},{y1 - 0.25 * (y1 - y0)} {x0 + 0.75 * (x1 - x0)},{y1 - 0.5 * (y1 - y0)}"), False)]
    return part(pts, detail=det)


def fan_kit(grip, ang=0.0, s=1.0, quick=False):
    """A winnowing fan: a shallow reed scoop on a short handle, its weave as two lines."""
    x, y = grip
    f = lambda spec: T(spec, x * U, -y * U, ang, U * s)
    handle = part(f("0,-0.25c 1.4,-0.3c 1.4,0.3c 0,0.25c"))
    scoop = part(f("1.3,-0.5c 2.2,-1.5 3.6,-1.9 4.4,-1.5 4.6,0 4.4,1.5 3.6,1.9 2.2,1.5 1.3,0.5c"),
                 detail=[] if quick else [(f("2.4,-1.2 2.6,0 2.4,1.2"), False), (f("3.4,-1.5 3.6,0 3.4,1.5"), False)])
    return [handle, scoop]


def grains_kit(pts, r=0.22):
    """Grain in the air or on the floor: small solid seeds."""
    out = []
    for x, y in pts:
        e = ellipse(x * U, -y * U, r * U, r * 0.7 * U, 8, 30)
        out.append(part(e, solid=[e], knock=False))
    return out


def sheaf_kit(x, y, ang=0.0, s=1.0, quick=False, ears=True):
    """A bundle of grain stalks tied at the middle, ears at the top (x, y) the tie."""
    f = lambda spec: T(spec, x * U, -y * U, ang, U * s)
    stalks = part(f("-0.7,3.0c 0.7,3.0c 0.35,0.3 0.9,-2.2c -0.9,-2.2c -0.35,0.3"),
                  detail=[] if quick else [(f("0,2.9 0,-2.1"), False)])
    tie = part(f("-0.55,-0.3c 0.55,-0.3c 0.55,0.35c -0.55,0.35c"), solid=[f("-0.55,-0.3c 0.55,-0.3c 0.55,0.35c -0.55,0.35c")])
    out = [stalks]
    if ears:
        for dx, a in ((-0.55, -14), (0.0, 0), (0.55, 14)):
            out.append(part(T("0,0 -0.32,-0.7 -0.28,-1.6 0,-2.2 0.28,-1.6 0.32,-0.7", *f(f"{dx},-2.1")[0][:2], ang + a, U * s * 0.9),
                            detail=[] if quick else [(T("0,-0.3 0,-1.9", *f(f"{dx},-2.1")[0][:2], ang + a, U * s * 0.9), False)]))
    out.append(tie)
    return out


def reeds_kit(x, y, n=4, h=9.0, quick=False, lean=0.0):
    """Reeds standing from a ground point: n stems with plume tips."""
    out = []
    for k in range(n):
        bx = x + (k - (n - 1) / 2) * 0.75
        top = (bx + lean + (k - (n - 1) / 2) * 0.35, y + h - abs(k - (n - 1) / 2) * 0.9)
        out.append(rod((bx, y), top, 0.3))
        tip = T("0,0 -0.45,-0.9 -0.35,-2.0 0,-2.7 0.35,-2.0 0.45,-0.9", *C(*top), math.degrees(math.atan2(top[0] - bx, 1e-9 + top[1] - y)) * 0, U)
        out.append(part(tip, detail=[] if quick else [(T("0,-0.2 0,-2.4", *C(*top), 0, U), False)]))
    return out


def hound_kit(x, y, s=1.0, quick=False):
    """A lean hunting hound standing, facing right: (x, y) is the point between its forefeet.
    Deep chest, tucked belly, pricked ears, the tail curled over its back. The shared hound of
    the hunting signs."""
    f = lambda spec: T(spec, x * U, -y * U, 0, U * s)
    far_legs = [part(f("-5.2,-3.4c -4.6,-3.4c -4.9,-0.4 -4.7,0c -5.3,0c -5.5,-0.4")),
                part(f("-0.6,-3.6c 0.0,-3.6c -0.1,-0.4 0.1,0c -0.6,0c -0.7,-0.4"))]
    body = part(f("-5.9,-4.5 -5.0,-5.2 -2.6,-5.0 -0.6,-5.3 0.6,-6.4 1.2,-7.6c 1.6,-8.7 1.9,-8.0 2.2,-7.7c 3.3,-7.4 3.9,-7.0c 3.6,-6.7 2.2,-6.6 "
                  "1.6,-6.0 1.0,-4.8 0.5,-3.4c 0.4,-0.5 0.8,0c 0.0,0c -0.4,-0.5 -0.6,-3.2c -2.6,-3.9 -4.3,-3.4c "
                  "-4.2,-0.5 -3.9,0c -4.7,0c -5.0,-0.5 -5.0,-3.0c -5.6,-3.6"),
                detail=[] if quick else [(f("1.0,-7.1 1.3,-7.25 1.5,-7.1"), False)])
    tail = part(band([(*f("-5.6,-4.7")[0][:2], False), (*f("-6.6,-6.2")[0][:2], False), (*f("-6.0,-7.4")[0][:2], False), (*f("-5.3,-6.9")[0][:2], False)],
                     0.42 * U * s, 0.25 * U * s, "butt", "round", step=2.0))
    eye = ellipse(*f("2.05,-7.35")[0][:2], 0.13 * U * s, 0.13 * U * s, 8)
    collar = part(f("0.55,-6.15c 1.65,-6.95c 1.8,-6.55c 0.75,-5.75c"))
    body["solid"] = [eye]
    return far_legs + [tail, body] + ([] if quick else [collar])


def balance_kit(x, y, h=7.0, w=6.0, quick=False, tilt=0.0):
    """A standing balance: a post on a foot, a beam on a pin, two pans on cords. (x, y) is the
    foot's centre on the ground."""
    top = (x, y + h)
    a = math.radians(tilt)
    l = (x - w / 2 * math.cos(a), y + h - w / 2 * math.sin(a))
    r = (x + w / 2 * math.cos(a), y + h + w / 2 * math.sin(a))
    out = [rod((x, y + 0.3), (x, y + h), 0.42), part(CP(f"{x - 1.3},{y}c {x + 1.3},{y}c {x + 1.3},{y + 0.4}c {x - 1.3},{y + 0.4}c"))]
    out.append(rod(l, r, 0.36, "round", "round"))
    pin = ellipse(*C(*top), 0.3 * U, 0.3 * U, 8)
    out.append(part(pin, solid=[pin]))
    for e in (l, r):
        pan_y = e[1] - 2.6
        out.append(cord_line([(e[0], e[1]), (e[0] - 0.8, pan_y)]))
        out.append(cord_line([(e[0], e[1]), (e[0] + 0.8, pan_y)]))
        out.append(part(CP(f"{e[0] - 1.05},{pan_y}c {e[0] + 1.05},{pan_y}c {e[0] + 0.6},{pan_y - 0.55} {e[0] - 0.6},{pan_y - 0.55}")))
    return out


def weight_kit(x, y, s=1.0):
    """The small weight-piece: a dome on a flat base, as the gezan sign draws it."""
    return part(CP(f"{x - 0.7 * s},{y}c {x - 0.68 * s},{y + 0.55 * s} {x - 0.35 * s},{y + 0.92 * s} {x},{y + 1.0 * s} "
                   f"{x + 0.35 * s},{y + 0.92 * s} {x + 0.68 * s},{y + 0.55 * s} {x + 0.7 * s},{y}c"))


def harpoon_kit(p0, p1, quick=False, line=True):
    """The river harpoon: a wooden shaft and a barbed bone head at p1, with the retrieving line
    tied below the head and trailing back along the shaft."""
    a, b = C(*p0), C(*p1)
    d = _unit(b[0] - a[0], b[1] - a[1])
    ang = math.degrees(math.atan2(d[1], d[0]))
    hl = 2.6 * U
    base = (b[0] - d[0] * hl, b[1] - d[1] * hl)
    shaft = part(limb([a, base], [0.42 * U, 0.42 * U], "round", "butt"))
    head = part(T("-0.3,-0.3c 0.4,-0.32c 0.75,-0.75c 0.95,-0.3c 1.6,-0.26c 1.85,-0.65c 2.05,-0.22c 2.6,0c 0.0,0.3c -0.3,0.3c",
                  base[0], base[1], ang, U))
    out = [shaft, head]
    if not quick:
        out.append(part(T("-0.15,-0.36c 0.2,-0.36c 0.2,0.36c -0.15,0.36c", base[0], base[1], ang, U),
                        solid=[T("-0.15,-0.36c 0.2,-0.36c 0.2,0.36c -0.15,0.36c", base[0], base[1], ang, U)]))
    if line:
        L = math.hypot(base[0] - a[0], base[1] - a[1])
        n = (-d[1], d[0]) if d[1] * -1 < 0 else (d[1], -d[0])
        pts = []
        for k in range(7):
            t = k / 6
            sag = math.sin(math.pi * t) * 1.1 * U
            pts.append((base[0] - d[0] * L * 0.85 * t + n[0] * sag, base[1] - d[1] * L * 0.85 * t + n[1] * sag, False))
        out.append(part(None, detail=[(pts, False)]))
    return out


def stool_kit(x0, x1, h, quick=False):
    """A low stool: a seat board on two splayed legs with a stretcher."""
    out = [part(CP(f"{x0 + 0.3},{h - 0.5}c {x0 + 0.9},{h - 0.5}c {x0 + 0.5},0c {x0 - 0.1},0c")),
           part(CP(f"{x1 - 0.9},{h - 0.5}c {x1 - 0.3},{h - 0.5}c {x1 + 0.1},0c {x1 - 0.5},0c"))]
    if not quick:
        out.append(rod((x0 + 0.35, 1.6), (x1 - 0.35, 1.6), 0.32))
    out.append(part(CP(f"{x0 - 0.2},{h - 0.55}c {x1 + 0.2},{h - 0.55}c {x1 + 0.2},{h}c {x0 - 0.2},{h}c")))
    return out


def wheel_kit(x, h, quick=False):
    """The potter's turntable: a disc on a socketed post, and the pot rising on it."""
    out = [part(CP(f"{x - 0.45},0c {x + 0.45},0c {x + 0.45},{h - 0.4}c {x - 0.45},{h - 0.4}c")),
           part(CP(f"{x - 1.4},0c {x + 1.4},0c {x + 1.1},0.5c {x - 1.1},0.5c")),
           part(CP(f"{x - 2.4},{h - 0.45}c {x + 2.4},{h - 0.45}c {x + 2.4},{h + 0.15}c {x - 2.4},{h + 0.15}c"))]
    pot = (f"{x - 1.0},{h + 0.15}c {x + 1.0},{h + 0.15}c {x + 1.55},{h + 1.0} {x + 1.6},{h + 1.9} {x + 1.05},{h + 2.7} "
           f"{x + 0.8},{h + 3.25}c {x - 0.8},{h + 3.25}c {x - 1.05},{h + 2.7} {x - 1.6},{h + 1.9} {x - 1.55},{h + 1.0}")
    det = [] if quick else [(CP(f"{x - 1.45},{h + 1.5} {x},{h + 1.62} {x + 1.45},{h + 1.5}"), False)]
    out.append(part(CP(pot), detail=det))
    return out


def heap_kit(x0, x1, h, quick=False, stalks=True):
    """Cut grain on the threshing floor: a low heap, stalk lines, a few loose ears."""
    w = x1 - x0
    sil = CP(f"{x0},0c {x1},0c {x1 - 0.12 * w},{h * 0.55} {x0 + 0.65 * w},{h} {x0 + 0.3 * w},{h * 0.9} {x0 + 0.08 * w},{h * 0.5}")
    det = []
    if stalks and not quick:
        for k in range(4):
            t = 0.2 + 0.2 * k
            det.append((CP(f"{x0 + t * w - 0.6},{0.25 * h} {x0 + t * w + 0.5},{0.7 * h}"), False))
    return part(sil, detail=det)


def mound_kit(x0, x1, h, quick=False):
    """Rammed earth: a flat mound with a tamped top line."""
    w = x1 - x0
    sil = CP(f"{x0},0c {x1},0c {x1 - 0.18 * w},{h} {x0 + 0.18 * w},{h}")
    det = [] if quick else [(CP(f"{x0 + 0.3 * w},{h * 0.45} {x0 + 0.7 * w},{h * 0.45}"), False)]
    return part(sil, detail=det)


def bundle_kit(x, y, s=1.0, quick=False):
    """A cloth bundle tied at the neck, hanging from (x, y)."""
    sil = CP(f"{x - 0.35 * s},{y}c {x + 0.35 * s},{y}c {x + 0.5 * s},{y - 0.6 * s} {x + 1.5 * s},{y - 1.4 * s} "
             f"{x + 1.7 * s},{y - 2.6 * s} {x + 1.0 * s},{y - 3.5 * s} {x},{y - 3.7 * s} {x - 1.0 * s},{y - 3.5 * s} "
             f"{x - 1.7 * s},{y - 2.6 * s} {x - 1.5 * s},{y - 1.4 * s} {x - 0.5 * s},{y - 0.6 * s}")
    det = [] if quick else [(CP(f"{x - 0.6 * s},{y - 0.75 * s} {x},{y - 0.9 * s} {x + 0.6 * s},{y - 0.75 * s}"), False)]
    return part(sil, detail=det)


# -- setting an inscription ---------------------------------------------------------------------


def _edge_gaps(qs):
    """Indices i whose gap to quadrat i+1 borders the framed (name) run: those gaps widen until
    the cord clears its neighbours."""
    out = set()
    for i in range(len(qs) - 1):
        if qs[i]["frame"] != qs[i + 1]["frame"]:
            out.add(i)
    return out


def set_inscription(qs, Q=120, gap=14):
    """Lay quadrats as a right-to-left line and as a top-down column, the framed ones inside one
    cord (tie at the left in the line, at the foot in the column). Returns dict(line=(paths,
    cord_ink, width, height), column=(paths, cord_ink, ys), clear=(in, out) in hairlines)."""
    hair = HAIR * Q / 100
    edges = _edge_gaps(qs)
    framed_any = any(q["frame"] for q in qs)

    def layout(positions, horizontal):
        paths, inks, framed = [], [], []
        for (x, y), q in zip(positions, qs):
            p, k = quadrat_ink(q, x, y, Q)
            paths += p
            inks.append(k)
            if q["frame"]:
                framed += k
        if not framed_any:
            return paths, None, None, None
        box, c = fit_cord(framed, "left" if horizontal else "bottom", Q)
        cpts = flatten(c)
        outside = [ink for q, k in zip(qs, inks) if not q["frame"] for ink in k]
        d_out = min((min_distance(flatten(ink), cpts) for ink in outside), default=99 * hair)
        d_in = min(min_distance(flatten(ink), cpts) for ink in framed)
        return paths, c, d_in, d_out

    res = {}
    n = len(qs)
    width = n * (Q + gap) + 200
    extra = 0.0
    while True:
        xs, x = [], width - 80
        for i in range(n):
            xs.append(x - Q)
            x -= Q + gap + (extra if i in edges else 0)
        paths, c, d_in, d_out = layout([(x, 0) for x in xs], True)
        if c is None or d_out >= 3 * hair:
            break
        extra += 2
    res["line"] = (paths, c, xs)
    res["clear_line"] = None if c is None else (d_in / hair, d_out / hair)
    extra = 0.0
    while True:
        ys, y = [], 0
        for i in range(n):
            ys.append(y)
            y += Q + gap + (extra if i in edges else 0)
        paths, c, d_in, d_out = layout([(0, y) for y in ys], False)
        if c is None or d_out >= 3 * hair:
            break
        extra += 2
    res["column"] = (paths, c, ys)
    res["clear_column"] = None if c is None else (d_in / hair, d_out / hair)
    return res


# -- batch 2: hairdress, beards, women's garments ------------------------------------------------


def wig_woman(x, y, h, quick=False):
    """The woman's long wig, to the shoulder behind the ear, as the pilot witness wears it."""
    L = _local(x, y, h)
    return tint(part(L("0.33,0.24c 0.30,0.10 0.17,-0.03 -0.04,-0.04 -0.30,0.02 -0.48,0.25 -0.50,0.60 "
                  "-0.51,0.95 -0.49,1.16c -0.24,1.16c -0.22,0.9 -0.20,0.62 -0.12,0.42 0.08,0.30"),
                detail=[] if quick else [(L("-0.36,0.50 -0.37,0.80 -0.36,1.08"), False)]), "hair")


def girl_plait(x, y, h, quick=False):
    """A girl's single plait on a shaved head, hanging from the crown-back to the shoulder and
    ending in a bead."""
    L = _local(x, y, h)
    c = [(*L(s)[0][:2], False) for s in ("-0.26,0.12", "-0.46,0.40", "-0.52,0.74", "-0.46,1.10", "-0.36,1.40")]
    pl = part(band(c, 0.17 * h, 0.13 * h, "butt", "butt"))
    if not quick:
        pl["detail"] = [(L(f"{a - 0.07},{b - 0.04}c {a + 0.08},{b + 0.04}c"), False)
                        for a, b in ((-0.42, 0.40), (-0.49, 0.64), (-0.49, 0.88), (-0.43, 1.12))]
    bx, by = L("-0.35,1.47")[0][:2]
    bead = part(ellipse(bx, by, 0.09 * h, 0.09 * h, 10))
    return [tint(pl, "hair"), tint(bead, "faience")]


def crown_gar_au(x, y, h, quick=False):
    """The stepped crown of the Gar-Au: two tiers rising from a gold brow band painted with
    upright bands of azure (the solid uprights), and at the front of the band the two-headed
    serpent bent into a U, its gold body (solid) curving down across the brow and a head rising
    at each tip, turned outward, each with its ruby eye. The hair shows at the nape. Not the
    uraeus, which is a single rearing cobra."""
    L = _local(x, y, h)
    nape = part(L("-0.40,0.30c -0.50,0.62 -0.47,0.86c -0.24,0.86c -0.20,0.58 -0.12,0.40c"))
    azure = [L(f"{u},0.08c {u + 0.09},0.08c {u + 0.09},0.30c {u},0.30c") for u in (-0.42, -0.25, -0.08)]
    base = part(L("-0.50,0.36c 0.35,0.29c 0.35,0.02c -0.50,0.02c"), solid=azure)
    t2 = part(L("-0.41,0.03c 0.02,0.03c -0.02,-0.28c -0.36,-0.28c"))
    t3 = part(L("-0.30,-0.27c -0.08,-0.27c -0.11,-0.50c -0.26,-0.50c"))
    body = [(*L(s_)[0][:2], False) for s_ in ("0.08,-0.08", "0.09,0.12", "0.18,0.24", "0.30,0.24", "0.38,0.12", "0.39,-0.08")]
    snake_ = band(body, 0.085 * h, 0.085 * h, "butt", "butt", step=0.5)
    snake = part(snake_, solid=[snake_])
    heads = []
    for hx, hy, ang in ((0.08, -0.10, -150.0), (0.39, -0.10, -30.0)):
        hd = T("-0.04,-0.06c 0.06,-0.07 0.15,-0.05 0.19,0 0.15,0.05 0.06,0.07 -0.04,0.06c", 0, 0, ang, 1.0)
        pts = [(x + (hx + px) * h, y + (hy + py) * h, c) for px, py, c in hd]
        ex, ey = T("0.09,0", 0, 0, ang, 1.0)[0][:2]
        heads.append(part(pts, solid=[circle(x + (hx + ex) * h, y + (hy + ey) * h, 0.03 * h, 8)]))
    return [tint(nape, "hair")] + tint([base, t2, t3, snake] + heads, "gold")


def beard_bushy(x, y, h, quick=False):
    """A full, bushy beard from the cheek to below the chin: the foreigner's."""
    L = _local(x, y, h)
    det = [] if quick else [(L("0.08,0.95 0.11,1.08 0.08,1.22"), False), (L("0.22,1.0 0.26,1.13 0.22,1.27"), False)]
    return tint(part(L("0.04,0.74c 0.18,0.84 0.31,0.855c 0.40,0.88 0.45,1.0 0.43,1.16 0.35,1.31 0.20,1.38 0.04,1.33 "
                  "-0.05,1.16 -0.04,0.94"), detail=det), "hair")


# -- batch 2: props ------------------------------------------------------------------------------


def tablet_kit(x, y, ang=0.0, w=2.6, h=3.4, quick=False):
    """A scribe's writing board, centred at (x, y) (canon units), turned ang degrees: a slab
    with rounded corners, a hanging hole at the head and two ruled lines."""
    f = lambda spec: T(spec, x * U, -y * U, ang, U)
    a, b = w / 2, h / 2
    r = 0.25
    sil = f(f"{-a + r},{-b}c {a - r},{-b}c {a},{-b + r}c {a},{b - r}c {a - r},{b}c {-a + r},{b}c {-a},{b - r}c {-a},{-b + r}c")
    det = [] if quick else [(f(f"{-a + 0.4},{-b + 1.3}c {a - 0.4},{-b + 1.3}c"), False), (f(f"{-a + 0.4},{-b + 2.1}c {a - 0.6},{-b + 2.1}c"), False),
                            (T("0,0 0,0", 0, 0), False)][:2]
    hole = ellipse(*f(f"0,{-b + 0.55}")[0][:2], 0.18 * U, 0.18 * U, 8)
    return part(sil, show=[(sil, True), (hole, True)], detail=det)


def reed_kit(p0, p1, w=0.24):
    """The scribe's reed pen from p0 to its cut nib at p1."""
    a, b = C(*p0), C(*p1)
    return part(band([(*a, False), (*b, False)], w * U, w * U * 0.5, "butt", "point", step=2.0))


def inkpot_kit(x, y=0.0, s=1.0, quick=False):
    """The ink cake in its shallow dish, set on the ground before a scribe: (x, y) the dish's
    foot centre."""
    dish = part(CP(f"{x - 1.3 * s},{y + 0.85 * s}c {x + 1.3 * s},{y + 0.85 * s}c {x + 0.8 * s},{y}c {x - 0.8 * s},{y}c"))
    cake = ellipse(*C(x, y + 1.05 * s), 0.85 * s * U, 0.32 * s * U, 12)
    return [part(cake, solid=[] if quick else [ellipse(*C(x, y + 1.08 * s), 0.45 * s * U, 0.14 * s * U, 10)]), dish]


def lyre_kit(x, y, ang=0.0, s=1.0, quick=False):
    """The Khelathi lyre: a rounded sound-box, two unequal arms and a slanting yoke, four
    strings. (x, y) is the foot of the box; ang leans it (positive: the top tips forward)."""
    f = lambda spec: T(spec, x * U, -y * U, ang - 90 + 90, U * s)
    box = part(f("-1.5,0c 1.5,0c 1.95,-0.9 1.7,-1.9 1.1,-2.25c -1.1,-2.25c -1.7,-1.9 -1.95,-0.9"),
               detail=[] if quick else [(f("-1.0,-0.75c 1.0,-0.75c"), False)])
    arm_b = part(f("-1.25,-2.1c -0.65,-2.1c -1.05,-6.9c -1.6,-6.9c"))
    arm_f = part(f("0.65,-2.1c 1.25,-2.1c 2.15,-7.7c 1.6,-7.7c"))
    yoke = part(f("-2.0,-6.55c 2.55,-7.95c 2.7,-7.45c -1.85,-6.05c"))
    strings = []
    for k in range(4 if not quick else 3):
        t = (k + 0.5) / (4 if not quick else 3)
        x0 = -0.7 + 1.4 * t
        x1 = -1.1 + 3.0 * t
        y1 = -6.38 - 1.15 * t
        strings.append((f(f"{x0},-0.75c {x1},{y1}c"), False))
    return [arm_b, arm_f, part(None, detail=strings), yoke, box]


def spear_kit(p0, p1, quick=False, blade=2.6):
    """The Khelathi spear: a long shaft with a leaf blade on a bound socket at p1 and a short
    butt-spike at p0."""
    a, b = C(*p0), C(*p1)
    d = _unit(b[0] - a[0], b[1] - a[1])
    ang = math.degrees(math.atan2(d[1], d[0]))
    base = (b[0] - d[0] * blade * U, b[1] - d[1] * blade * U)
    shaft = part(limb([a, base], [0.42 * U, 0.42 * U], "butt", "butt"))
    head = part(T(f"-0.1,-0.24c 0.5,-0.3 {blade * 0.42},-0.62 {blade},0c {blade * 0.42},0.62 0.5,0.3 -0.1,0.24c", base[0], base[1], ang, U),
                detail=[] if quick else [(T(f"0.5,0c {blade * 0.88},0c", base[0], base[1], ang, U), False)])
    sock = T("-0.5,-0.3c 0.15,-0.3c 0.15,0.3c -0.5,0.3c", base[0], base[1], ang, U)
    out = [shaft, head, part(sock, solid=[] if quick else [sock])]
    if not quick:
        out.insert(0, part(T("0,-0.21c 0.6,-0.21c 0.6,0.21c -0.5,0c 0,0.21c", a[0], a[1], ang, U)))
    return out


def peg_kit(x, y=0.0, h=6.0, quick=False, cord=False):
    """The surveyor's peg of 13-003 at figure scale: ring head, collar, pointed shaft, its point
    at (x, y) in canon units, h tall. cord adds the short tied cord of the full sign."""
    k = h * U / 83.0
    f = lambda pts: [(x * U + (px - 25) * k, -y * U + (py - 97) * k, c) for px, py, c in parse(pts)]
    shaft = part(f("21,22c 29,22c 29,80c 25,97c 21,80c"))
    collar = part(f("19.5,28c 30.5,28c 30.5,33c 19.5,33c"))
    rg = circle(25, 14, 8, 16)
    ring = part(f(rg), show=[(f(rg), True)] + ([] if quick else [(f(circle(25, 14, 4.6, 12)), True)]))
    out = [shaft, collar, ring]
    if cord:
        out.insert(0, part(f(band("32,18 40,30 42,46 36,60", 2.6, 2.6, "butt", "butt"))))
    return out


def censer_kit(x, y, ang=0.0, s=1.0, quick=False, smoke=True):
    """The Khelathi censer: a lidded cup on a short foot at the end of a long straight handle
    with a knob, smoke rising from the lid. (x, y) is the knob end of the handle (canon units)."""
    f = lambda spec: T(spec, x * U, -y * U, ang, U * s)
    g = lambda spec: [(x * U + px, -y * U + py, c) for px, py, c in T(spec, 0, 0, ang, U * s)]
    handle = part(f("0,-0.22c 4.6,-0.22c 4.6,0.22c 0,0.22c"))
    knob = part(ellipse(*f("0,0")[0][:2], 0.38 * U * s, 0.38 * U * s, 10))
    cup = part(f("4.1,0.15c 6.3,0.15c 6.15,-0.5 5.85,-1.25c 4.55,-1.25c 4.25,-0.5"),
               detail=[] if quick else [(f("4.4,-0.55 5.2,-0.45 6.0,-0.55"), False)])
    foot = part(f("4.75,0.1c 5.65,0.1c 5.85,0.55c 4.55,0.55c"))
    lid = part(f("4.45,-1.2c 5.95,-1.2c 5.7,-1.65 5.2,-1.85 4.7,-1.65"))
    out = [handle, foot, cup, lid, knob]
    if smoke:
        lines = []
        for k, dx in enumerate((-0.35, 0.35) if not quick else (0.0,)):
            sx, sy = f(f"{5.2 + dx},-1.9")[0][:2]
            pts = [(sx + 0.32 * U * s * math.sin(i * math.pi / 2), sy - i * 0.8 * U * s, False) for i in range(6)]
            lines.append((pts, False))
        out.append(part(None, detail=lines))
    return out


def bow_kit(grip, h=11.0, draw=None, quick=False, bend=1.8):
    """The archer's self-bow, upright, its grip at `grip` (canon units), h tall, bellied forward
    by `bend`. draw is the point the string is pulled to (None: the string straight)."""
    gx, gy = grip
    top, bot = (gx - 0.4, gy + h / 2), (gx - 0.4, gy - h / 2)
    stave = part(band([(*C(*top), False), (*C(gx + bend * 0.7, gy + h * 0.3), False), (*C(gx + bend * 0.3, gy), False),
                       (*C(gx + bend * 0.7, gy - h * 0.3), False), (*C(*bot), False)], 0.38 * U, 0.38 * U, "round", "round", step=2.0))
    grip_p = part(CP(f"{gx + bend * 0.3 - 0.35},{gy + 0.55}c {gx + bend * 0.3 + 0.35},{gy + 0.55}c {gx + bend * 0.3 + 0.35},{gy - 0.55}c {gx + bend * 0.3 - 0.35},{gy - 0.55}c"),
                  solid=[] if quick else [CP(f"{gx + bend * 0.3 - 0.35},{gy + 0.55}c {gx + bend * 0.3 + 0.35},{gy + 0.55}c {gx + bend * 0.3 + 0.35},{gy - 0.55}c {gx + bend * 0.3 - 0.35},{gy - 0.55}c")])
    tips = [C(top[0] - 0.05, top[1] - 0.1), C(bot[0] - 0.05, bot[1] + 0.1)]
    if draw is None:
        string = part(None, detail=[([(*tips[0], True), (*tips[1], True)], False)])
    else:
        dpt = C(*draw)
        string = part(None, detail=[([(*tips[0], True), (*dpt, True), (*tips[1], True)], False)])
    return [string, stave, grip_p]


def arrow_kit(p0, p1, quick=False):
    """An arrow from the nock p0 to the point p1: a reed shaft, a bronze leaf point, two vanes."""
    a, b = C(*p0), C(*p1)
    d = _unit(b[0] - a[0], b[1] - a[1])
    ang = math.degrees(math.atan2(d[1], d[0]))
    L = math.hypot(b[0] - a[0], b[1] - a[1]) / U
    shaft = part(T(f"0,-0.13c {L - 0.9},-0.13c {L - 0.9},0.13c 0,0.13c", a[0], a[1], ang, U))
    head = part(T(f"{L - 1.0},-0.38c {L},0c {L - 1.0},0.38c {L - 0.85},0c", a[0], a[1], ang, U))
    out = [shaft, head]
    if not quick:
        out.append(part(T("0.15,-0.13c 1.35,-0.13c 0.85,-0.55c 0.15,-0.55c", a[0], a[1], ang, U)))
        out.append(part(T("0.15,0.13c 1.35,0.13c 0.85,0.55c 0.15,0.55c", a[0], a[1], ang, U)))
    return out


def shield_kit(x0, y0, x1, y1, quick=False):
    """The Khelathi shield: a tall board with canted corners top and foot, a bronze boss and two
    studded cross-bands. Corners (x0, y0) foot-back to (x1, y1) top-front, canon units."""
    w, h = x1 - x0, y1 - y0
    c = min(w, h) * 0.28
    sil = CP(f"{x0 + c},{y0}c {x1 - c},{y0}c {x1},{y0 + c}c {x1},{y1 - c}c {x1 - c},{y1}c {x0 + c},{y1}c {x0},{y1 - c}c {x0},{y0 + c}c")
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    det = []
    if not quick:
        for yy in (y0 + h * 0.22, y1 - h * 0.22):
            det.append((CP(f"{x0},{yy}c {x1},{yy}c"), False))
    boss = ellipse(*C(cx, cy), 0.75 * U, 0.75 * U, 12)
    sol = [] if quick else [ellipse(*C(cx, cy), 0.3 * U, 0.3 * U, 8)]
    studs = [] if quick else [ellipse(*C(x0 + w * f, yy), 0.16 * U, 0.16 * U, 8)
                              for yy in (y0 + h * 0.22 + 0.4, y1 - h * 0.22 - 0.4) for f in (0.25, 0.75)]
    return [part(sil, detail=det, solid=studs), part(boss, solid=sol)]


def bed_kit(x0, x1, h, quick=False):
    """A bed or bier: a plain frame on two visible legs with a stretcher, its top at h."""
    legs = [part(CP(f"{x0 + 0.3},{h - 0.4}c {x0 + 0.9},{h - 0.4}c {x0 + 0.9},0c {x0 + 0.3},0c")),
            part(CP(f"{x1 - 0.9},{h - 0.4}c {x1 - 0.3},{h - 0.4}c {x1 - 0.3},0c {x1 - 0.9},0c"))]
    out = legs[:]
    if not quick:
        out.append(rod((x0 + 0.9, h * 0.35), (x1 - 0.9, h * 0.35), 0.3))
    out.append(part(CP(f"{x0},{h - 0.55}c {x1},{h - 0.55}c {x1},{h}c {x0},{h}c")))
    return out


def mummy_kit(x0, x1, y, quick=False, bands=5):
    """A body wrapped for burial, lying with the head to the right (the start of the line): a
    long bundle, the head and shoulders rounded, the feet squared, bound at intervals."""
    L = x1 - x0
    sil = CP(f"{x0},{y}c {x1 - 1.3},{y} {x1 - 0.2},{y + 0.35} {x1},{y + 1.2} {x1 - 0.4},{y + 2.0} {x1 - 1.5},{y + 2.1} "
             f"{x1 - 3.2},{y + 1.7} {x1 - 4.6},{y + 1.85} {x0 + L * 0.3},{y + 1.6} {x0 + 0.6},{y + 1.5} {x0},{y + 1.65}c")
    det = []
    if not quick:
        for k in range(bands):
            t = x0 + 1.0 + (L - 4.0) * k / max(1, bands - 1)
            det.append((CP(f"{t},{y}c {t + 0.3},{y + 1.65}c"), False))
    return part(sil, detail=det)


def seal_kit(x, y, s=1.0, quick=False):
    """The Khelathi stamp seal: a pierced knob over a stepped conical body and a flat face,
    hung by its knob; (x, y) is the top of the knob (canon units)."""
    f = lambda spec: [(x * U + px * U * s, -y * U + py * U * s, c) for px, py, c in parse(spec)]
    knob = part(f("0,0 0.45,0.2 0.55,0.6 0.3,0.95c -0.3,0.95c -0.55,0.6 -0.45,0.2"),
                show=[(f("0,0 0.45,0.2 0.55,0.6 0.3,0.95c -0.3,0.95c -0.55,0.6 -0.45,0.2"), True)]
                + ([] if quick else [(f("0,0.3 0.2,0.5 0,0.7 -0.2,0.5"), True)]))
    body = part(f("-0.4,0.9c 0.4,0.9c 0.7,1.5c 0.95,1.5c 1.05,2.2c -1.05,2.2c -0.95,1.5c -0.7,1.5c"),
                detail=[] if quick else [(f("-1.0,1.9c 1.0,1.9c"), False)])
    return [body, knob]


def bob_kit(x, y, s=1.0, quick=False):
    """The plumb-bob of 13-001 at figure scale, its ring at (x, y) (canon units)."""
    k = s * U / 14.0
    f = lambda pts: [(x * U + (px - 25) * k, -y * U + (py - 60.5) * k, c) for px, py, c in parse(pts)]
    ring = part(f(circle(25, 60.5, 2.5, 10)))
    bob = part(f("25,63 31,68 34,78 31,88 25,94c 19,88 16,78 19,68"),
               detail=[] if quick else [(f("17.2,74 25,75.5 32.8,74"), False)])
    return [ring, bob]


def log_kit(x0, x1, r=1.4, y=0.0, quick=False):
    """A trimmed log lying on the ground, its cut end toward the viewer's right: bark lines and
    growth rings."""
    sil = CP(f"{x0},{y}c {x1},{y}c {x1 + 0.55 * r},{y + 0.4 * r} {x1 + 0.7 * r},{y + r} {x1 + 0.55 * r},{y + 1.6 * r} {x1},{y + 2 * r}c {x0},{y + 2 * r}c "
             f"{x0 - 0.4 * r},{y + r}")
    end = ellipse(*C(x1, y + r), 0.62 * r * U, 0.98 * r * U, 14)
    det = [] if quick else [(CP(f"{x0 + 0.2 * (x1 - x0)},{y + 1.4 * r} {x0 + 0.55 * (x1 - x0)},{y + 1.5 * r}"), False),
                            (CP(f"{x0 + 0.35 * (x1 - x0)},{y + 0.55 * r} {x0 + 0.75 * (x1 - x0)},{y + 0.6 * r}"), False)]
    ring = [] if quick else [(ellipse(*C(x1, y + r), 0.3 * r * U, 0.5 * r * U, 10), True)]
    return [part(sil, detail=det), part(end, detail=ring)]


def adze_kit(grip, knee, edge, quick=False):
    """The Khelathi adze: a haft from the grip to its knee, where a short foot bends toward the
    work, and a long narrow bronze blade lashed along the foot with its edge at `edge`. Canon
    units."""
    a, b, e = C(*grip), C(*knee), C(*edge)
    fd = _unit(e[0] - b[0], e[1] - b[1])
    L = math.hypot(e[0] - b[0], e[1] - b[1]) / U
    fdeg = math.degrees(math.atan2(fd[1], fd[0]))
    tip = (b[0] + fd[0] * L * 0.45 * U, b[1] + fd[1] * L * 0.45 * U)
    haft = part(limb([a, b, tip], [0.45 * U, 0.5 * U, 0.42 * U], "round", "butt"))
    o = (b[0] + fd[0] * 0.15 * U, b[1] + fd[1] * 0.15 * U)
    blade = part(T(f"0,-0.2c {L * 0.5},-0.24c {L},-0.4c {L},0.4c {L * 0.5},0.24c 0,0.2c", o[0], o[1], fdeg, U))
    lash = part(T(f"{L * 0.12},-0.42c {L * 0.45},-0.42c {L * 0.45},0.42c {L * 0.12},0.42c", o[0], o[1], fdeg, U),
                detail=[] if quick else [(T(f"{L * 0.285},-0.42c {L * 0.285},0.42c", o[0], o[1], fdeg, U), False)])
    return [haft, blade, lash]


def knife_kit(x, y, ang=0.0, s=1.0, quick=False):
    """The butcher's knife: a grip and a broad curved bronze blade, (x, y) the grip's end."""
    f = lambda spec: T(spec, x * U, -y * U, ang, U * s)
    grip = part(f("0,-0.28c 1.5,-0.32c 1.5,0.32c 0,0.28c"),
                detail=[] if quick else [(f("0.75,-0.3c 0.75,0.3c"), False)])
    blade = part(f("1.4,-0.4c 2.6,-0.5 3.8,-0.3 4.4,0.15c 3.4,0.55 2.4,0.7 1.4,0.45c"))
    return [grip, blade]


def carcass_kit(x, quick=False):
    """An ox thrown for the offering: on its side, the four legs bound together upright, the
    head laid on the ground at the right. x is the rump."""
    body = part(CP(f"{x},1.6 {x + 0.9},0.15 {x + 4.0},0c {x + 6.6},0.1 {x + 7.7},0.9 {x + 8.0},2.0 {x + 7.4},3.1 "
                   f"{x + 5.2},3.5 {x + 2.6},3.6 {x + 0.8},3.2"),
                detail=[] if quick else [(CP(f"{x + 6.8},1.0 {x + 7.2},2.1 {x + 6.8},3.0"), False)])
    legs = [part(limb([C(x + 2.4, 3.2), C(x + 3.4, 5.6), C(x + 4.4, 7.4)], [0.95 * U, 0.6 * U, 0.5 * U], "butt", "butt")),
            part(limb([C(x + 6.2, 3.2), C(x + 5.4, 5.6), C(x + 4.9, 7.4)], [0.95 * U, 0.6 * U, 0.5 * U], "butt", "butt"))]
    hooves = [part(CP(f"{x + 3.9},7.3c {x + 4.6},7.3c {x + 4.9},8.1c {x + 4.0},8.1c")),
              part(CP(f"{x + 4.6},7.3c {x + 5.3},7.3c {x + 5.4},8.1c {x + 4.5},8.1c"))]
    tie = part(CP(f"{x + 3.7},6.4c {x + 5.6},6.4c {x + 5.6},6.9c {x + 3.7},6.9c"), solid=[] if quick else [CP(f"{x + 3.7},6.4c {x + 5.6},6.4c {x + 5.6},6.9c {x + 3.7},6.9c")])
    head = part(CP(f"{x + 7.4},2.8 {x + 8.6},2.5 {x + 9.8},1.6 {x + 10.6},0.9 {x + 10.9},0.35c {x + 9.6},0c {x + 8.2},0.3 {x + 7.6},1.2"),
                solid=[ellipse(*C(x + 8.9, 1.35), 0.17 * U, 0.17 * U, 8)])
    horn = part(band([(*C(x + 8.3, 2.5), False), (*C(x + 8.6, 3.6), False), (*C(x + 9.4, 4.1), False)], 0.5 * U, 0.2 * U, "butt", "point", step=1.5))
    tail = part(band([(*C(x + 0.2, 1.6), False), (*C(x - 0.8, 1.0), False), (*C(x - 1.0, 0.2), False)], 0.25 * U, 0.2 * U, "butt", "round", step=1.5))
    return [tail] + legs + hooves + [tie, body, horn, head]


def bank_kit(x0, x1, quick=False):
    """A river bank: the ground as a band, the water's ripple along its foot at the right."""
    out = [part(CP(f"{x0},-0.55c {x1},-0.55c {x1},0c {x0},0c"))]
    if not quick:
        n = 5
        pts = [(x1 - 4.4 + 4.4 * i / n, -1.25 + (0.3 if i % 2 else -0.3)) for i in range(n + 1)]
        out.append(part(None, detail=[([(*C(px, py), False) for px, py in pts], False)]))
    return out


def reedboat_kit(x0, x1, h=1.8, quick=False, lashings=5):
    """The reed boat: a bound bundle of reeds, the ends swept up, lashed at intervals, its keel
    on the water line y=0 and its deck at h."""
    L = x1 - x0
    sil = CP(f"{x0 + 0.12 * L},{h * 0.15} {x0 + 0.5 * L},0 {x1 - 0.12 * L},{h * 0.15} {x1 - 0.02 * L},{h * 1.2} {x1},{h * 2.2}c "
             f"{x1 - 0.06 * L},{h * 1.6} {x1 - 0.17 * L},{h}c {x0 + 0.17 * L},{h}c {x0 + 0.06 * L},{h * 1.6} {x0},{h * 2.2}c "
             f"{x0 + 0.02 * L},{h * 1.2}")
    det = []
    if not quick:
        for k in range(lashings):
            t = x0 + 0.22 * L + 0.56 * L * k / max(1, lashings - 1)
            det.append((CP(f"{t - 0.15},{h}c {t + 0.15},{h * 0.08}c"), False))
        det.append((CP(f"{x0 + 0.1 * L},{h * 0.55} {x0 + 0.5 * L},{h * 0.45} {x1 - 0.1 * L},{h * 0.55}"), False))
    return part(sil, detail=det)


def net_kit(apex, spread, quick=False, rows=3, cols=4):
    """A casting net in the air: a fan from the hands at `apex` opening to the four corners
    in `spread` (canon points: near-top, far-top, far-bottom, near-bottom), meshed, with sinker
    weights along the lip."""
    a = apex
    t0, t1, b1, b0 = spread
    def lerp(p, q, t):
        return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    out = [part(CP(f"{a[0]},{a[1]}c {t0[0]},{t0[1]} {t1[0]},{t1[1]}c {b1[0]},{b1[1]}c {b0[0]},{b0[1]}"),
                show=[(CP(f"{t1[0]},{t1[1]}c {b1[0]},{b1[1]}c"), False), (CP(f"{a[0]},{a[1]}c {t1[0]},{t1[1]}c"), False),
                      (CP(f"{a[0]},{a[1]}c {b1[0]},{b1[1]}c"), False)])]
    det = []
    if not quick:
        for k in range(1, cols):
            t = k / cols
            det.append(([(*C(*a), True), (*C(*lerp(t1, b1, t)), True)], False))
        for k in range(1, rows + 1):
            t = k / (rows + 1)
            p, q = lerp(a, t1, t), lerp(a, b1, t)
            det.append(([(*C(*p), True), (*C(*q), True)], False))
    out[0]["detail"] = det
    for k in range(cols + 1):
        e = ellipse(*C(*lerp(t1, b1, k / cols)), 0.28 * U, 0.28 * U, 8)
        out.append(part(e, solid=[e]))
    return out


def mask_kit(x, y, s=1.0, quick=False, handle=True):
    """A player's mask, seen full face: a tall oval with brows, open eyes, a cut mouth and two
    cheek marks, on a short handle below. (x, y) is the mask's centre (canon units)."""
    f = lambda spec: [(x * U + px * U * s, -y * U + py * U * s, c) for px, py, c in parse(spec)]
    face_ = ellipse(x * U, -y * U, 1.45 * U * s, 1.95 * U * s, 18)
    eyes = [ellipse(*f(f"{dx},-0.35")[0][:2], 0.42 * U * s, 0.22 * U * s, 10) for dx in (-0.6, 0.6)]
    det = [(e, True) for e in eyes] + [(f("-0.55,0.95 0,1.1 0.55,0.95"), False)]
    if not quick:
        det += [(f("-1.0,-0.8 -0.6,-0.95 -0.2,-0.8"), False), (f("0.2,-0.8 0.6,-0.95 1.0,-0.8"), False),
                (f("-0.95,0.25 -0.85,0.6"), False), (f("0.95,0.25 0.85,0.6"), False)]
    out = []
    if handle:
        out.append(part(f("-0.2,1.7c 0.2,1.7c 0.2,4.4c -0.2,4.4c")))
    out.append(part(face_, detail=det))
    return out


def furrow_field_kit(x0, x1, h=2.6, quick=False, furrows=4):
    """A ploughed plot beside a figure: a low slab whose top is the field seen from above, ruled
    with furrows, its front edge showing as a band."""
    edge = 0.6
    out = [part(CP(f"{x0},0c {x1},0c {x1},{edge}c {x0},{edge}c"))]
    det = []
    n = furrows if not quick else 2
    for k in range(n):
        yy = edge + (h - edge) * (k + 1) / (n + 1)
        det.append((CP(f"{x0 + 0.35},{yy}c {x1 - 0.35},{yy}c"), False))
    out.append(part(CP(f"{x0},{edge}c {x1},{edge}c {x1 - 0.5},{h}c {x0 + 0.5},{h}c"), detail=det))
    return out


def scaled(parts, k, ox=0.0, oy=0.0):
    """Parts (drawing units) scaled by k about the canon point (ox, oy)."""
    cx, cy = ox * U, -oy * U
    return [xpart(p, lambda x, y: (cx + (x - cx) * k, cy + (y - cy) * k)) for p in parts]


def loom_kit(x0, x1, h, quick=False, warps=6):
    """The upright loom, shown face on beside its weaver: two posts, the cloth beam at the foot
    and the warp beam above, the warp threads between, and the woven cloth gathered at the
    foot."""
    posts = [part(CP(f"{x0},0c {x0 + 0.5},0c {x0 + 0.5},{h}c {x0},{h}c")),
             part(CP(f"{x1 - 0.5},0c {x1},0c {x1},{h}c {x1 - 0.5},{h}c"))]
    top = part(CP(f"{x0 - 0.4},{h - 0.9}c {x1 + 0.4},{h - 0.9}c {x1 + 0.4},{h - 0.3}c {x0 - 0.4},{h - 0.3}c"))
    cloth_h = 2.6
    cloth = part(CP(f"{x0 + 0.5},0.9c {x1 - 0.5},0.9c {x1 - 0.5},{cloth_h}c {x0 + 0.5},{cloth_h}c"),
                 detail=[] if quick else [(CP(f"{x0 + 0.5},{0.9 + (cloth_h - 0.9) * k / 3}c {x1 - 0.5},{0.9 + (cloth_h - 0.9) * k / 3}c"), False) for k in (1, 2)])
    foot = part(CP(f"{x0 - 0.4},0.3c {x1 + 0.4},0.3c {x1 + 0.4},0.9c {x0 - 0.4},0.9c"))
    n = warps if not quick else 4
    warp = part(None, detail=[(CP(f"{x0 + 0.5 + (x1 - x0 - 1.0) * (k + 0.5) / n},{cloth_h}c {x0 + 0.5 + (x1 - x0 - 1.0) * (k + 0.5) / n},{h - 0.9}c"), False) for k in range(n)])
    return posts + [warp, cloth, top, foot]


def herb_kit(x, y, ang=0.0, s=1.0, quick=False):
    """A healer's herb: a sprig with three paired leaves and a top bud, (x, y) its foot."""
    f = lambda spec: T(spec, x * U, -y * U, ang, U * s)
    out = [part(f("-0.12,0c 0.12,0c 0.1,-4.0c -0.1,-4.0c"))]
    for k, yy in enumerate((-1.4, -2.4, -3.3)):
        for side in (-1, 1):
            L = 1.1 - 0.2 * k
            out.append(part(f(f"0,{yy}c {side * L * 0.5},{yy - 0.42} {side * L * 1.1},{yy - 0.55}c {side * L * 0.55},{yy - 0.08}")))
    out.append(part(ellipse(*f("0,-4.3")[0][:2], 0.32 * U * s, 0.45 * U * s, 10, ang)))
    return out


def bowl_kit(x, y, w=2.6, quick=False):
    """A shallow bowl seen from the side, (x, y) its foot centre."""
    a = w / 2
    sil = CP(f"{x - a},{y + 0.9}c {x + a},{y + 0.9}c {x + a * 0.8},{y + 0.35} {x + a * 0.45},{y}c {x - a * 0.45},{y}c {x - a * 0.8},{y + 0.35}")
    return part(sil, detail=[] if quick else [(CP(f"{x - a * 0.9},{y + 0.62}c {x + a * 0.9},{y + 0.62}c"), False)])


def chair_kit(x0, x1, h, back=4.0, quick=False):
    """A plain chair: seat board on two legs with a stretcher, a low straight back at x0."""
    out = [part(CP(f"{x0 + 0.2},{h - 0.4}c {x0 + 0.8},{h - 0.4}c {x0 + 0.8},0c {x0 + 0.2},0c")),
           part(CP(f"{x1 - 0.8},{h - 0.4}c {x1 - 0.2},{h - 0.4}c {x1 - 0.2},0c {x1 - 0.8},0c"))]
    if not quick:
        out.append(rod((x0 + 0.8, h * 0.4), (x1 - 0.8, h * 0.4), 0.3))
    out.append(part(CP(f"{x0},{h - 0.55}c {x1},{h - 0.55}c {x1},{h}c {x0},{h}c")))
    out.append(part(CP(f"{x0 - 0.2},{h}c {x0 + 0.5},{h}c {x0 + 0.1},{h + back}c {x0 - 0.6},{h + back}c")))
    return out


def cup_kit(x, y, s=1.0, quick=False):
    """A footed drinking cup, (x, y) its foot centre."""
    return [part(CP(f"{x - 0.5 * s},{y}c {x + 0.5 * s},{y}c {x + 0.15 * s},{y + 0.5 * s}c {x - 0.15 * s},{y + 0.5 * s}c")),
            part(CP(f"{x - 0.15 * s},{y + 0.45 * s}c {x + 0.15 * s},{y + 0.45 * s}c {x + 0.9 * s},{y + 1.0 * s} {x + 1.05 * s},{y + 1.9 * s}c "
                    f"{x - 1.05 * s},{y + 1.9 * s}c {x - 0.9 * s},{y + 1.0 * s}"))]


# -- batch 3: shared helpers and kits --------------------------------------------------------------


def quick_cut(sgn, drop_solid=False, keep=()):
    """The quick cut of a drawn sign: every interior detail dropped, the silhouettes and (unless
    drop_solid) the solids kept. Parts whose index is in `keep` keep their detail."""
    parts = []
    for i, p in enumerate(sgn["parts"]):
        if i in keep:
            parts.append(p)
            continue
        q = dict(p, detail=[])
        if drop_solid:
            q["solid"] = []
        parts.append(q)
    return dict(sgn, parts=parts)


def moved(parts, f):
    """Parts with every point mapped through f(x, y) (sign units)."""
    return [xpart(p, f) for p in parts]


def mirror_x(parts, axis):
    """Parts reflected about x = axis (sign units): a second party turned to face the first."""
    return [xpart(p, lambda x, y: (2 * axis - x, y)) for p in parts]


def ripple(x0, x1, y, amp=1.6, n=6):
    """A ripple of water as one wavy hairline from x0 to x1 at height y (sign units)."""
    pts = []
    for i in range(2 * n + 1):
        t = i / (2 * n)
        pts.append((x0 + (x1 - x0) * t, y + (amp if i % 2 else -amp) * (0 if i in (0, 2 * n) else 1), False))
    return op(pts)


def beast_leg(spec, w0=5.0, w1=2.8, foot="hoof", fw=None):
    """A beast's leg along a smooth centreline (sign units) from the body down to the ground,
    tapering w0 to w1, and its foot: 'hoof' (a small cloven block), 'paw' (a rounded pad
    forward) or None."""
    pts = parse(spec)
    out = [part(band(spec, w0, w1, "butt", "butt", step=2.0))]
    x, y = pts[-1][0], pts[-1][1]
    fw = fw or w1 * 1.25
    if foot == "hoof":
        out.append(part(f"{x - fw / 2},{y}c {x + fw / 2 + 0.4},{y}c {x + fw / 2 + 1.2},{y + 3.6}c {x - fw / 2},{y + 3.6}c"))
    elif foot == "paw":
        out.append(part(f"{x - fw / 2},{y - 0.6}c {x + fw / 2},{y - 0.6} {x + fw / 2 + 2.6},{y + 1.0} {x + fw / 2 + 2.8},{y + 2.6}c "
                        f"{x - fw / 2},{y + 2.6}c"))
    return out


def ox_kit(dx=0.0, dy=0.0, s=1.0, quick=False):
    """The ox standing, facing right, in a 100-unit frame moved by (dx, dy) and scaled by s:
    deep body, dewlap, lyre horns, tufted tail, cloven hooves. The ox of the yoke and the
    herds."""
    f = lambda x, y: (dx + x * s, dy + y * s)
    legs = []
    for spec, w0 in (("64,62 63,78 62,90", 6.0), ("34,60 31,72 28,80 30,90", 7.0)):
        legs += beast_leg(spec, w0, 3.2)
    near = []
    for spec, w0 in (("72,62 73,78 74,90", 6.0), ("24,60 28,70 21,80 23,90", 7.5)):
        near += beast_leg(spec, w0, 3.2)
    tail = part(band("15,42 12,56 11,70 11,79", 2.4, 1.8, "butt", "butt"))
    tuft = part("11,78 14,82 13,88 11,90 9,88 8,82")
    body = part("15,40c 30,35 46,36 60,33 68,30 76,27 81,27 85,30 91,38 96,46 97,50 94,54 89,55 84,53 80,55 "
                "77,61 72,67 56,69 40,69 28,68 20,65 15,57 13,48",
                detail=[] if quick else [op("85,36.6c 87.4,35.0 89.6,36.8c 87.4,37.8", True), op("40,40 52,52 66,58"),
                                         op("80,55 79,61")],
                solid=[circle(87.4, 36.6, 0.9, 8), ellipse(94.6, 49.4, 1.0, 0.7, 8, -30)])
    ear = part("78,33 70,31 68,34 74,36.5")
    far_horn = part(band("80,29 80,21 84,15", 2.8, 1.0, "butt", "point"))
    horn = part(band("83,29 86,22 92,18 96,19", 3.2, 1.0, "butt", "point"))
    parts = legs + [tail, tuft] + near + [far_horn, body, ear, horn]
    return [xpart(p, f) for p in parts]


def bird_leg(spec, w=2.2, toe=7.0, quick=False):
    """A bird's leg along a centreline (sign units) from the body to the ground, with the foot:
    the long toes forward, the hind toe back."""
    pts = parse(spec)
    x, y = pts[-1][0], pts[-1][1]
    out = [part(band(spec, w * 1.25, w, "butt", "butt", step=2.0))]
    foot = (f"{x - toe * 0.35},{y - 0.6}c {x},{y - 1.2} {x + toe * 0.7},{y - 0.6} {x + toe},{y + 0.2}c "
            f"{x + toe},{y + 1.2}c {x - toe * 0.4},{y + 1.2}c")
    out.append(part(foot, detail=[] if quick else [op(f"{x + 0.6},{y - 0.4} {x + toe * 0.6},{y + 0.8}")]))
    return out


def feather_rows(x0, y0, x1, y1, n=3, dx=0.0, dy=6.0):
    """Rows of overlapping wing feathers as short arcs between two points, repeated n times
    stepped by (dx, dy): the folded wing's coverts."""
    out = []
    for k in range(n):
        ox, oy = dx * k, dy * k
        mx, my = (x0 + x1) / 2 + ox, (y0 + y1) / 2 + oy + 2.2
        out.append(op([(x0 + ox, y0 + oy, False), (mx, my, False), (x1 + ox, y1 + oy, False)]))
    return out


def thresher_kit(p0, p1, quick=False, bands=3):
    """The Gar-Au's miniature thresher: the threshing club of the threshers' signs at sceptre
    scale, from the grip end p0 to the head p1 (canon units), the staff banded in alternating
    plain and solid. No hanging strands: it is a club, not a flail."""
    a, b = C(*p0), C(*p1)
    club = part(limb([a, b], [0.36 * U, 0.82 * U], "round", "round"))
    d = _unit(b[0] - a[0], b[1] - a[1])
    n = (-d[1], d[0])
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    sol = []
    for k in range(bands):
        t0, t1 = 0.30 + k * 0.14, 0.37 + k * 0.14
        w0 = (0.36 + (0.82 - 0.36) * t0) * U / 2 * 0.98
        w1 = (0.36 + (0.82 - 0.36) * t1) * U / 2 * 0.98
        p_0 = (a[0] + d[0] * L * t0, a[1] + d[1] * L * t0)
        p_1 = (a[0] + d[0] * L * t1, a[1] + d[1] * L * t1)
        sol.append([(p_0[0] + n[0] * w0, p_0[1] + n[1] * w0, True), (p_1[0] + n[0] * w1, p_1[1] + n[1] * w1, True),
                    (p_1[0] - n[0] * w1, p_1[1] - n[1] * w1, True), (p_0[0] - n[0] * w0, p_0[1] - n[1] * w0, True)])
    club["solid"] = sol
    return [club]


def orb_kit(x, y, r=0.62, quick=False):
    """The amber orb of the sun, resting at its foot (x, y) (canon units): a smooth sphere with
    an inner highlight so it reads as a gem."""
    cx, cy = C(x, y + r)
    o = part(circle(cx, cy, r * U, 20))
    hl = ellipse(cx - 0.3 * r * U, cy - 0.32 * r * U, 0.22 * r * U, 0.14 * r * U, 10, -35)
    o["detail"] = [] if quick else [op([(cx - 0.62 * r * U, cy + 0.05 * r * U, False), (cx - 0.5 * r * U, cy - 0.42 * r * U, False),
                                        (cx - 0.1 * r * U, cy - 0.64 * r * U, False)])]
    o["solid"] = [hl]
    return [o]


# -- batch 4: plants, sky and land kits (sign units, y down) ------------------------------------


def star_pts(cx, cy, r, ri, n=5, rot=-90.0):
    """The corner points of an n-pointed star, outer radius r and inner radius ri."""
    pts = []
    for k in range(2 * n):
        a = math.radians(rot + 180.0 * k / n)
        rr = r if k % 2 == 0 else ri
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a), True))
    return pts


def star_kit(cx, cy, r, quick=False, ridges=True):
    """The Khelathi star: a five-pointed star cut as a faceted stone, a ridge from the centre to
    each point (the star the shaper cuts). Small or quick stars are left plain."""
    pts = star_pts(cx, cy, r, r * 0.41)
    det = []
    if ridges and not quick:
        det = [op([(cx, cy, True), pts[2 * k][:2] + (True,)]) for k in range(5)]
    return part(pts, detail=det)


def sun_disk(cx, cy, r):
    """The sun's disk: solid, as on the disk on the horizon."""
    c = circle(cx, cy, r, 16)
    return part(c, solid=[c])


def crescent_pts(cx, cy, r, ang=0.0, thick=0.42, horn=128.0, n=28):
    """A crescent moon: the arc of a circle of radius r about (cx, cy), its back toward ang
    degrees (0 = right, 90 = down), thick at most `thick` * r, the horns at +-horn degrees
    from the back."""
    b = math.radians(ang)
    ux, uy = math.cos(b), math.sin(b)
    d = r * thick
    c2 = (cx - ux * d, cy - uy * d)
    a = math.radians(horn)
    hp = [(cx + r * math.cos(b + s * a), cy + r * math.sin(b + s * a)) for s in (1, -1)]
    r2 = math.hypot(hp[0][0] - c2[0], hp[0][1] - c2[1])
    out = []
    for k in range(n + 1):
        t = b + a - 2 * a * k / n
        out.append((cx + r * math.cos(t), cy + r * math.sin(t), k in (0, n)))
    t0 = math.atan2(hp[1][1] - c2[1], hp[1][0] - c2[0])
    t1 = math.atan2(hp[0][1] - c2[1], hp[0][0] - c2[0])
    span = (t1 - t0) % (2 * math.pi)
    if math.cos(t0 + span / 2 - b) < 0:  # the inner arc must pass the back, not the opening
        span -= 2 * math.pi
    m = n - 4
    for k in range(1, m):
        t = t0 + span * k / m
        out.append((c2[0] + r2 * math.cos(t), c2[1] + r2 * math.sin(t), False))
    return out


def sky_arch(x0, x1, yb, h, w, n=24):
    """The arch of the sky: a band of width w along a half ellipse standing on yb, from x0 to x1
    (centreline), h high at its crown. Returns the centreline points and the band outline."""
    cx, rx = (x0 + x1) / 2, (x1 - x0) / 2
    pts = [(cx - rx * math.cos(math.pi * k / n), yb - h * math.sin(math.pi * k / n), False) for k in range(n + 1)]
    return pts, band(pts, w, w, "butt", "butt", step=2.0)


def slab_kit(x0, x1, yb, h=14.0, edge=4.4, inset=6.0, furrows=3, quick=False):
    """A field seen from the front and above: its front edge a band on the ground line yb, the
    face behind it narrowing to the back, ruled with furrows along its length."""
    front = part(f"{x0},{yb - edge}c {x1},{yb - edge}c {x1},{yb}c {x0},{yb}c")
    top = yb - edge - h
    det = []
    n = furrows if not quick else max(1, furrows - 2)
    for k in range(n):
        t = (k + 1) / (n + 1)
        yy = yb - edge - h * t
        xi = inset * t
        det.append(op(f"{x0 + xi + 3},{yy}c {x1 - xi - 3},{yy}c"))
    face = part(f"{x0},{yb - edge}c {x1},{yb - edge}c {x1 - inset},{top}c {x0 + inset},{top}c", detail=det)
    return [face, front]


def plot_kit(x0, y0, x1, y1, furrows=4, quick=False, skip=()):
    """A field plot seen from above: a rectangle ruled with furrows across it."""
    n = furrows if not quick else max(2, furrows - 2)
    det = []
    for k in range(n):
        if k in skip:
            continue
        yy = y0 + (y1 - y0) * (k + 1) / (n + 1)
        det.append(op(f"{x0 + 3.5},{yy}c {x1 - 3.5},{yy}c"))
    return part(f"{x0},{y0}c {x1},{y0}c {x1},{y1}c {x0},{y1}c", detail=det)


def silt_kit(x0, x1, yb, h, quick=False):
    """Black silt: a low flat lens of earth, solid, three clods picked out in it."""
    w = x1 - x0
    sil = f"{x0},{yb}c {x0 + 0.1 * w},{yb - 0.7 * h} {x0 + 0.35 * w},{yb - h} {x0 + 0.65 * w},{yb - h} {x0 + 0.9 * w},{yb - 0.7 * h} {x1},{yb}c"
    out = [part(sil, solid=[sil])]
    if not quick:
        for fx, fy in ((0.3, 0.45), (0.52, 0.62), (0.72, 0.4)):
            e = ellipse(x0 + fx * w, yb - fy * h, 1.6, 1.1, 8)
            out.append(part(e, show=[]))
    return out


def sprout_kit(x, yb, h, quick=False, s=1.0):
    """A young sprout standing on yb: a stem and two leaves opening from it, the left lower."""
    stem = part(band(f"{x},{yb} {x + 0.4 * s},{yb - 0.5 * h} {x + 0.8 * s},{yb - h}", 3.0 * s, 2.2 * s, "butt", "round"))
    m1, m2 = yb - 0.42 * h, yb - 0.66 * h
    left = part(f"{x},{m1} {x - 6 * s},{m1 - 4 * s} {x - 13 * s},{m1 - 11 * s}c {x - 5 * s},{m1 - 9 * s} {x + 0.5 * s},{m1 - 4 * s}",
                detail=[] if quick else [op(f"{x - 1 * s},{m1 - 2 * s} {x - 10 * s},{m1 - 9.6 * s}")])
    right = part(f"{x + 0.6 * s},{m2} {x + 6 * s},{m2 - 4 * s} {x + 13 * s},{m2 - 12 * s}c {x + 5 * s},{m2 - 10 * s} {x},{m2 - 4 * s}",
                 detail=[] if quick else [op(f"{x + 1.2 * s},{m2 - 2 * s} {x + 10 * s},{m2 - 10.4 * s}")])
    return [stem, left, right]


def dune_kit(x0, x1, yb, h, crest=0.62, quick=False):
    """A desert dune: a long windward slope up to a crest and a steep slip face down to the
    right, the slip face marked by a line under the crest."""
    w = x1 - x0
    cx = x0 + crest * w
    sil = (f"{x0},{yb}c {x0 + 0.22 * w},{yb - 0.3 * h} {cx - 0.2 * w},{yb - 0.82 * h} {cx - 0.04 * w},{yb - h} {cx + 0.03 * w},{yb - 0.97 * h} "
           f"{cx + 0.12 * w},{yb - 0.55 * h} {x1},{yb}c")
    det = [] if quick else [op(f"{cx - 0.04 * w},{yb - h + 2.6} {cx - 0.01 * w},{yb - 0.55 * h} {cx + 0.02 * w},{yb - 0.18 * h}")]
    return part(sil, detail=det)


def sand_kit(x0, x1, y, n=7, rows=1, r=1.25):
    """Sand: a row (or rows) of small solid grains."""
    out = []
    for j in range(rows):
        m = n - (j % 2)
        off = (x1 - x0) / (n - 1) / 2 if j % 2 else 0.0
        for k in range(m):
            e = circle(x0 + off + (x1 - x0) * k / (n - 1), y + j * 4.2, r, 8)
            out.append(part(e, solid=[e], knock=False))
    return out


def stone_kit(x, yb, h, w, quick=False):
    """A small standing stone with a rounded head, on the ground line yb (x its centre)."""
    a = w / 2
    sil = f"{x - a},{yb}c {x - a},{yb - h * 0.62} {x - a * 0.75},{yb - h * 0.92} {x},{yb - h} {x + a * 0.75},{yb - h * 0.92} {x + a},{yb - h * 0.62} {x + a},{yb}c"
    det = [] if quick else [op(f"{x - a + 0.6},{yb - h * 0.55} {x},{yb - h * 0.6} {x + a - 0.6},{yb - h * 0.55}")]
    return part(sil, detail=det)


def house_kit(x0, x1, yb, h, quick=False, door=True):
    """A Khelathi house: a flat-roofed block of mud brick, the roof's coping a band, a dark
    doorway."""
    w = x1 - x0
    body = part(f"{x0},{yb}c {x1},{yb}c {x1},{yb - h}c {x0},{yb - h}c")
    roof = part(f"{x0 - 1.2},{yb - h}c {x1 + 1.2},{yb - h}c {x1 + 1.2},{yb - h - 2.6}c {x0 - 1.2},{yb - h - 2.6}c")
    out = [body, roof]
    if door:
        dx = x0 + 0.62 * w
        dw = max(2.6, 0.22 * w)
        d = f"{dx},{yb}c {dx + dw},{yb}c {dx + dw},{yb - 0.55 * h}c {dx},{yb - 0.55 * h}c"
        body["solid"] = [d]
    if not quick and w > 12:
        body["detail"] = [op(f"{x0 + 0.15 * w},{yb - 0.7 * h}c {x0 + 0.38 * w},{yb - 0.7 * h}c")]
    return out


def tree_kit(x, yb, h, r, quick=False):
    """A garden tree: a straight trunk and a round crown with two leaf lines in it."""
    trunk = part(f"{x - 1.5},{yb}c {x + 1.5},{yb}c {x + 1.2},{yb - h + r}c {x - 1.2},{yb - h + r}c")
    cy = yb - h + r
    crown = part(ellipse(x, cy, r * 0.86, r, 16),
                 detail=[] if quick else [op(f"{x - r * 0.45},{cy + r * 0.1} {x},{cy - r * 0.15} {x + r * 0.45},{cy + r * 0.1}"),
                                          op(f"{x},{cy + r * 0.55} {x},{cy - r * 0.15}")])
    return [trunk, crown]


def well_kit(cx, cy, r, quick=False):
    """A well seen from above: a stone rim and the dark water inside it."""
    inner = circle(cx, cy, r * 0.5, 14)
    rim = part(circle(cx, cy, r, 18), detail=[(inner, True)], solid=[circle(cx, cy, r * 0.5, 14)])
    return rim


def wave_band(x0, x1, y, amp, w, n=3):
    """A heavy wave: a band of width w along a sine from x0 to x1 about y, n crests."""
    pts = []
    m = 8 * n
    for k in range(m + 1):
        t = k / m
        pts.append((x0 + (x1 - x0) * t, y - amp * math.sin(2 * math.pi * n * t), False))
    return part(band(pts, w, w, "butt", "butt", step=1.5))


# -- batch 5: building and boat kits (sign units, y down) ----------------------------------------


def bricks(x0, y0, x1, y1, rows, per=4, quick=False):
    """Mud-brick courses on a wall face, as detail paths: a hairline between courses and the
    joints staggered course by course. Nothing in the quick cut."""
    if quick:
        return []
    out = []
    h = (y1 - y0) / rows
    bw = (x1 - x0) / per
    for r in range(rows):
        ya, yb = y0 + h * r, y0 + h * (r + 1)
        if r:
            out.append(op(f"{x0},{ya}c {x1},{ya}c"))
        off = bw / 2 if r % 2 else 0.0
        for j in range(per + 1):
            x = x0 + off + bw * j
            if x0 + 1.5 < x < x1 - 1.5:
                out.append(op(f"{x},{ya}c {x},{yb}c"))
    return out


def barge_hull_kit(x0, x1, yd, yb, rise=12.0, quick=False):
    """The flat Khelathi barge hull of the pilot's barge: square ends rising `rise` above the
    deck line yd, the bottom at yb, two strakes along the side."""
    top = yd - rise
    sil = f"{x0},{top}c {x0 + 7},{top}c {x0 + 8},{yd}c {x1 - 8},{yd}c {x1 - 7},{top}c {x1},{top}c {x1 - 2},{yb}c {x0 + 2},{yb}c"
    det = []
    if not quick:
        for t in (1 / 3, 2 / 3):
            y = yd + (yb - yd) * t
            sx = 2 * (y - top) / (yb - top)
            det.append(op(f"{x0 + sx + 3},{y}c {x1 - sx - 3},{y}c"))
    return part(sil, detail=det)


def steer_oar_kit(dx=0.0, dy=0.0):
    """The pilot barge's steering oar at the stern, moved by (dx, dy)."""
    return [part(band(f"{20 + dx},{6 + dy} {12 + dx},{30 + dy} {6 + dx},{46 + dy}", 2.6, 2.6)),
            part(f"{2 + dx},{48 + dy}c {5 + dx},{40 + dy} {8 + dx},{37 + dy} {11 + dx},{41 + dy} {8 + dx},{50 + dy} {4 + dx},{52 + dy}c")]


def banner_kit(x, ytop, ybot, s=1.0, quick=False):
    """A god's standard: a pole with a knob and a tied streamer flying to the right, at scale
    s of the streamer sign (pole centre x, knob at ytop, foot at ybot)."""
    w = 4.0 * s
    pole = part(f"{x - w / 2},{ytop + 3 * s}c {x + w / 2},{ytop + 3 * s}c {x + w / 2},{ybot}c {x - w / 2},{ybot}c")
    knob = part(circle(x, ytop, 4.0 * s, 12), solid=[] if quick else [circle(x, ytop, 1.5 * s, 8)])
    y0 = ytop + 6 * s
    S = lambda dx, dy: f"{x + w / 2 + dx * s},{y0 + dy * s}"
    streamer = part(f"{S(0, 0)}c {S(14, -3)} {S(28, 5)} {S(42, 2)} {S(58, 7)}c {S(50, 12.5)}c {S(58, 19)}c "
                    f"{S(42, 17)} {S(28, 21)} {S(14, 13)} {S(0, 11)}c",
                    detail=[] if quick else [op(f"{S(4, 6)} {S(16, 4)} {S(28, 12)} {S(42, 10)} {S(52, 13)}")])
    tie = part(f"{x - w / 2 - 0.6},{y0 - 0.5}c {x + w / 2 + 0.6},{y0 - 0.5}c {x + w / 2 + 0.6},{y0 + 3.5 * s}c {x - w / 2 - 0.6},{y0 + 3.5 * s}c",
               solid=[] if quick else [f"{x - w / 2 - 0.6},{y0 - 0.5}c {x + w / 2 + 0.6},{y0 - 0.5}c {x + w / 2 + 0.6},{y0 + 3.5 * s}c {x - w / 2 - 0.6},{y0 + 3.5 * s}c"])
    return [streamer, pole, tie, knob]


def raft_kit(dx=0.0, dy=0.0, quick=False):
    """The papyrus raft: a thin flat bundle-raft, its stern curled up high at the left and its
    bow lifted low at the right, lashed across, the bundles as a line along it. Deck at y 32,
    keel at y 40 (before the move)."""
    f = lambda x, y: f"{x + dx},{y + dy}"
    sil = (f"{f(16, 40)}c {f(84, 40)}c {f(92, 37)} {f(97, 30)} {f(99, 22)}c {f(94, 26)} {f(88, 31)} {f(82, 32)}c "
           f"{f(18, 32)}c {f(12, 28)} {f(9, 19)} {f(8, 10)} {f(6, 3)}c {f(2, 11)} {f(2, 23)} {f(7, 33)}")
    det = []
    if not quick:
        det.append(op(f"{f(13, 36)} {f(50, 36.3)} {f(89, 35.6)}"))
        for x in range(24, 80, 10):
            det.append(op(f"{f(x, 32)}c {f(x + 1.2, 40)}c"))
        det.append(op(f"{f(5.2, 20)} {f(4.5, 12)}"))
    return part(sil, detail=det)


def rig_kit(furled=False, quick=False):
    """A boat's rig standing alone: the mast, the long yard slung slantwise down to the right,
    and the boom along the foot. Set, the sail fills the three-cornered space between them and
    is seamed; furled, it is rolled along the yard under three ties with the tuck hanging from
    the middle. Box 100 x 100."""
    mast = part("24,10c 29,10c 29,92c 24,92c")
    foot = part("16,92c 38,92c 38,97c 16,97c")
    yard_spec = "8,10 52,38 90,62"
    boom = part("26.5,80c 92,80c 92,84.5c 26.5,84.5c")
    out = [mast, foot]
    if not furled:
        seams = [] if quick else [op(f"{x},{10 + (x - 8) * 0.64 + 3}c {x},80c") for x in (40, 54, 68)]
        sail = part("29,24c 90,62c 90,80c 29,80c", detail=seams)
        out += [sail, boom, part(band(yard_spec, 3.6, 3.0, "round", "round"))]
    else:
        out += [boom, part(band(yard_spec, 3.6, 3.0, "round", "round"))]
        roll = part(band("16,19 52,42 84,62", 9.0, 6.0, "round", "round"))
        ties = []
        for t, xy in ((0.22, (24, 24)), (0.5, (50, 40.8)), (0.78, (72, 55))):
            x, y = xy
            ties.append(part(polyband(f"{x - 2.6},{y + 4.4}c {x + 2.6},{y - 4.4}c", 2.4),
                             solid=[] if quick else [polyband(f"{x - 2.6},{y + 4.4}c {x + 2.6},{y - 4.4}c", 2.4)]))
        tuck = part("43,42c 42,49 44.5,54.5 49.5,56 54,53.5 56,47c",
                    detail=[] if quick else [op("47,46 48.5,52.5")])
        out += [tuck, roll] + ties
    return out


def sack_kit(x, yb, h=16.0, w=12.0, quick=False):
    """A sack of grain standing on yb, tied at the neck: the body, the cord (solid) and the
    tuft above it."""
    a = w / 2
    body = part(f"{x - a},{yb}c {x - a - 1},{yb - 0.45 * h} {x - a * 0.7},{yb - 0.78 * h} {x - 1.6},{yb - 0.86 * h}c "
                f"{x + 1.6},{yb - 0.86 * h}c {x + a * 0.7},{yb - 0.78 * h} {x + a + 1},{yb - 0.45 * h} {x + a},{yb}c",
                detail=[] if quick else [op(f"{x - a * 0.4},{yb - 0.6 * h} {x - a * 0.2},{yb - 0.25 * h}")])
    tuft = part(f"{x - 1.6},{yb - 0.9 * h}c {x - 3.2},{yb - h}c {x + 3.2},{yb - h}c {x + 1.6},{yb - 0.9 * h}c")
    tie = f"{x - 2.2},{yb - 0.92 * h}c {x + 2.2},{yb - 0.92 * h}c {x + 2.2},{yb - 0.84 * h}c {x - 2.2},{yb - 0.84 * h}c"
    return [body, tuft, part(tie, solid=[tie])]


def wall_ring(x0, y0, x1, y1, w, gap=None, side="bottom"):
    """A walled enclosure in plan: the wall a band of width w round the rectangle, broken by a
    gateway gap (g0, g1) on the bottom or top side, as one closed contour."""
    if gap is None:
        return None
    g0, g1 = gap
    if side == "bottom":
        return (f"{g0},{y1}c {x0},{y1}c {x0},{y0}c {x1},{y0}c {x1},{y1}c {g1},{y1}c {g1},{y1 - w}c "
                f"{x1 - w},{y1 - w}c {x1 - w},{y0 + w}c {x0 + w},{y0 + w}c {x0 + w},{y1 - w}c {g0},{y1 - w}c")
    return (f"{g0},{y0}c {x0},{y0}c {x0},{y1}c {x1},{y1}c {x1},{y0}c {g1},{y0}c {g1},{y0 + w}c "
            f"{x1 - w},{y0 + w}c {x1 - w},{y1 - w}c {x0 + w},{y1 - w}c {x0 + w},{y0 + w}c {g0},{y0 + w}c")


# -- batch 6: tool and measure kits (sign units, y down) -------------------------------------------


def fit_box(parts, maxw=100.0, maxh=100.0, margin=3.0):
    """Scale parts (any units, y down) uniformly so their ink fits maxw x maxh with `margin`
    clear on every side, and size the sign's box to the ink. Returns (box, parts)."""
    x0, y0, x1, y1 = _bounds(parts)
    s = min((maxw - 2 * margin) / max(1e-9, x1 - x0), (maxh - 2 * margin) / max(1e-9, y1 - y0))
    f = lambda x, y: ((x - x0) * s + margin, (y - y0) * s + margin)
    return ((x1 - x0) * s + 2 * margin, (y1 - y0) * s + 2 * margin), [xpart(p, f) for p in parts]


def scoop_kit(x, y, w, quick=False, handle=True, heap=False):
    """The Khelathi grain scoop: a deep round-bellied wooden bowl seen from the side, its mouth
    a shallow oval, a straight handle rising forward and up from the front rim, pegged through
    the wall. (x, y) is the centre of the mouth, w the bowl's width. heap mounds grain above
    the rim (the heaped measure), seeds showing on it."""
    a = w / 2
    out = []
    if handle:
        hw = 0.11 * w
        out.append(part(band(f"{x + 0.30 * w},{y + 0.12 * w} {x + 0.52 * w},{y - 0.28 * w} {x + 0.70 * w},{y - 0.62 * w}",
                             hw, hw * 0.86, "butt", "round")))
    body = part(f"{x - a},{y}c {x - 0.48 * w},{y + 0.36 * w} {x - 0.32 * w},{y + 0.66 * w} {x},{y + 0.76 * w} "
                f"{x + 0.32 * w},{y + 0.66 * w} {x + 0.48 * w},{y + 0.36 * w} {x + a},{y}c",
                detail=[] if quick else [op(f"{x - 0.47 * w},{y + 0.24 * w} {x},{y + 0.32 * w} {x + 0.47 * w},{y + 0.24 * w}")])
    out.append(body)
    if heap:
        mound = (f"{x - 0.47 * w},{y + 0.02 * w}c {x - 0.36 * w},{y - 0.22 * w} {x - 0.12 * w},{y - 0.40 * w} {x + 0.04 * w},{y - 0.42 * w} "
                 f"{x + 0.26 * w},{y - 0.32 * w} {x + 0.44 * w},{y - 0.12 * w} {x + 0.47 * w},{y + 0.02 * w}c")
        seeds = [] if quick else [ellipse(x + dx * w, y + dy * w, 0.035 * w, 0.022 * w, 8, rot)
                                  for dx, dy, rot in ((-0.22, -0.16, -30), (0.0, -0.27, 0), (0.2, -0.14, 30), (-0.04, -0.06, 10))]
        out.append(part(mound, solid=seeds))
    else:
        out.append(part(ellipse(x, y, a, 0.085 * w, 20)))
    return out


def axe_kit(grip, top, s=1.0, quick=False):
    """The Khelathi axe: a bronze blade cast with its own socket, the haft driven up through
    the socket; the blade's cheeks flare to a broad curved edge facing forward (right). grip and
    top are the haft's ends (sign units), s the blade's scale (1: a 52-unit blade)."""
    (gx, gy), (tx, ty) = grip, top
    hw = 6.4 * s
    haft = part(band(f"{gx},{gy} {(gx + tx) / 2 + 1.2 * s},{(gy + ty) / 2} {tx},{ty}", hw, hw * 0.9, "round", "butt"))
    sx, sy = tx, ty + 14 * s
    B = lambda u, v: f"{sx + u * s},{sy + v * s}"
    blade = part(f"{B(4, -9)}c {B(18, -10)} {B(32, -14)} {B(40, -19)}c {B(46, -10)} {B(48, 2)} {B(46, 14)} {B(40, 23)}c "
                 f"{B(32, 17)} {B(18, 11)} {B(4, 10)}c",
                 detail=[] if quick else [op(f"{B(36, -14)} {B(40.5, 2)} {B(36, 18)}")])
    sock = f"{B(-6.5, -12)}c {B(6.5, -12)}c {B(6.5, 13)}c {B(-6.5, 13)}c"
    bands = [] if quick else [op(f"{B(-6.5, -5)}c {B(6.5, -5)}c"), op(f"{B(-6.5, 6)}c {B(6.5, 6)}c")]
    knob = part(ellipse(gx, gy, hw * 0.72, hw * 0.62, 12))
    return [haft, blade, part(sock, detail=bands), knob]


def tag_kit(x, y, h, quick=False, lines=3, cord=True):
    """A name-peg tag: a flat slip of wood cut like a short peg, square-shouldered and pointed at
    the foot, pierced near the head and ruled for a name, hung by a cord whose two ends rise
    from the hole to a knot and run on as one. (x, y) is the cord's free end, h the tag's
    height."""
    w = 0.5 * h
    top = y + 0.36 * h
    a = w / 2
    r = 0.06 * h
    sil = (f"{x - a},{top + r}c {x - a + r * 0.3},{top + r * 0.3} {x - a + r},{top}c {x + a - r},{top}c {x + a - r * 0.3},{top + r * 0.3} "
           f"{x + a},{top + r}c {x + a},{top + 0.72 * h}c {x},{top + h}c {x - a},{top + 0.72 * h}c")
    hole = circle(x, top + 0.11 * h, 0.055 * h, 10)
    det = [] if quick else [op(f"{x - a * 0.6},{top + (0.3 + 0.12 * k) * h}c {x + a * 0.6},{top + (0.3 + 0.12 * k) * h}c") for k in range(lines)]
    out = []
    if cord:
        kx, ky = x, top - 0.16 * h
        out.append(part(None, detail=[op(f"{x - 0.03 * h},{top + 0.11 * h}c {kx - 0.05 * h},{top - 0.02 * h} {kx},{ky}c"),
                                      op(f"{x + 0.03 * h},{top + 0.11 * h}c {kx + 0.05 * h},{top - 0.02 * h} {kx},{ky}c"),
                                      op(f"{kx},{ky} {kx + 0.05 * h},{y + 0.1 * h} {x + 0.12 * h},{y}")]))
    out.append(part(sil, show=[(parse(sil), True), (hole, True)], detail=det))
    if cord and not quick:
        k = ellipse(x, top - 0.16 * h, 0.04 * h, 0.032 * h, 8)
        out.append(part(k, solid=[k]))
    return out

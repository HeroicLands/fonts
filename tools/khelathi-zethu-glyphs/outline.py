# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Turn a pathops ink into font contours: integer points, quadratic curves, few points.

contours(path, tx) -> [Contour], each a start point and a list of segments
('L', p) or ('Q', c, p), in the coordinates tx maps to. simplify() merges the
nearly straight runs of a polyline within TOL font units and the smooth quad pairs
whose join is a midpoint, then everything is rounded to the integer grid.
"""

import math

from fontTools.cu2qu import curve_to_quadratic

TOL = 0.5  # font units a simplified line may move from the stroker's polyline


def _mid(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def contours(path, tx):
    out, cur = [], None
    for verb, pts in path.segments:
        pts = [None if p is None else tx(*p) for p in pts]
        if verb == "moveTo":
            cur = [pts[0], []]
        elif verb == "lineTo":
            cur[1].append(("L", pts[0]))
        elif verb == "qCurveTo":
            offs, on = pts[:-1], pts[-1]
            if on is None:
                on = _mid(offs[-1], offs[0])
                cur = [on, []]
            for i, o in enumerate(offs):
                end = on if i == len(offs) - 1 else _mid(o, offs[i + 1])
                cur[1].append(("Q", o, end))
        elif verb == "curveTo":
            p0 = cur[1][-1][-1] if cur[1] else cur[0]
            spline = curve_to_quadratic([p0, pts[0], pts[1], pts[2]], 0.2)
            offs = list(spline[1:-1])
            for i, o in enumerate(offs):
                end = spline[-1] if i == len(offs) - 1 else _mid(o, offs[i + 1])
                cur[1].append(("Q", o, end))
        elif verb == "closePath":
            out.append(cur)
            cur = None
    return out


def _dp(pts, tol):
    """Douglas-Peucker over an open polyline; keeps the ends."""
    if len(pts) < 3:
        return pts
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    best, at = -1.0, 0
    for i in range(1, len(pts) - 1):
        px, py = pts[i]
        if L < 1e-9:
            d = math.hypot(px - x0, py - y0)
        else:
            t = ((px - x0) * dx + (py - y0) * dy) / (L * L)
            t = min(1.0, max(0.0, t))
            d = math.hypot(px - (x0 + t * dx), py - (y0 + t * dy))
        if d > best:
            best, at = d, i
    if best <= tol:
        return [pts[0], pts[-1]]
    return _dp(pts[: at + 1], tol)[:-1] + _dp(pts[at:], tol)


def _close_up(start, segs):
    """Drop a closing segment that returns to the start exactly; the contour closes itself."""
    if segs and segs[-1][-1] == start and segs[-1][0] == "L":
        return segs[:-1]
    return segs


def simplify(contour, tol=TOL):
    start, segs = contour
    segs = _close_up(start, segs)
    if not segs:
        return None
    # rotate so that the contour starts at a vertex that is not inside a line run
    n = len(segs)
    pivot = next((i for i in range(n) if segs[i][0] == "Q"), None)
    if pivot is None:
        # a polygon: anchor on the vertex farthest from the first
        verts = [start] + [s[-1] for s in segs]
        far = max(range(len(verts)), key=lambda i: math.hypot(verts[i][0] - verts[0][0], verts[i][1] - verts[0][1]))
        pts = verts + [verts[0]]
        keep = _dp(pts[: far + 1], tol)[:-1] + _dp(pts[far:], tol)[:-1]
        return keep[0], [("L", p) for p in keep[1:]]
    # start the walk at the end of the segment before the first quad; an implicit closing
    # edge is made explicit first, or the rotation would drop the start vertex
    if segs[-1][-1] != start:
        segs = segs + [("L", start)]
        n = len(segs)
    first = pivot
    verts_start = start if first == 0 else segs[first - 1][-1]
    segs = segs[first:] + segs[:first]
    out, i, cur = [], 0, verts_start
    n = len(segs)
    while i < n:
        s = segs[i]
        if s[0] == "Q":
            out.append(s)
            cur = s[-1]
            i += 1
            continue
        run = [cur]
        while i < n and segs[i][0] == "L":
            run.append(segs[i][-1])
            i += 1
        run = _dp(run, tol)
        out += [("L", p) for p in run[1:]]
        cur = run[-1]
    return verts_start, out


def _quad_pt(p0, c, p1, t):
    m = 1 - t
    return (m * m * p0[0] + 2 * m * t * c[0] + t * t * p1[0], m * m * p0[1] + 2 * m * t * c[1] + t * t * p1[1])


def _seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 < 1e-12 else min(1.0, max(0.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2))
    return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))


def _fit_quad(samples, tol):
    """One quad from samples[0] to samples[-1] whose tangents are the run's end tangents; the
    control is where the tangents cross. None when they do not cross ahead or it strays > tol."""
    (p0, d0), (p1, d1) = samples[0], samples[-1]
    det = d0[0] * d1[1] - d0[1] * d1[0]
    if abs(det) < 1e-6:
        return None
    wx, wy = p1[0] - p0[0], p1[1] - p0[1]
    t = (wx * d1[1] - wy * d1[0]) / det
    u = (d0[0] * wy - d0[1] * wx) / det
    if t <= 0 or u <= 0:
        return None
    c = (p0[0] + t * d0[0], p0[1] + t * d0[1])
    n = 48
    line = [_quad_pt(p0, c, p1, k / n) for k in range(n + 1)]
    for p, _ in samples:
        if min(_seg_dist(p, line[k], line[k + 1]) for k in range(n)) > tol:
            return None
    return c


def _runaway(c, samples):
    """A fitted control point far outside the samples' box (four times its size, and at least 100
    units): the fit of a tiny run whose tangents meet far away, which would throw a spike."""
    xs = [p[0] for p, _ in samples]
    ys = [p[1] for p, _ in samples]
    m = max(4 * max(max(xs) - min(xs), max(ys) - min(ys)), 100.0)
    return c[0] < min(xs) - m or c[0] > max(xs) + m or c[1] < min(ys) - m or c[1] > max(ys) + m


def refit(contour, tol=TOL):
    """Replace each run of consecutive quads by the fewest single quads that stay within tol."""
    start, segs = contour
    out, i, cur = [], 0, start
    n = len(segs)
    while i < n:
        if segs[i][0] != "Q":
            out.append(segs[i])
            cur = segs[i][-1]
            i += 1
            continue
        j = i
        while j < n and segs[j][0] == "Q":
            j += 1
        run = segs[i:j]
        # samples (point, unit tangent), eight per quad, and the run's last point
        samples, a = [], cur
        for _, c, e in run:
            for k in range(8):
                t = k / 8
                m = 1 - t
                tx = 2 * m * (c[0] - a[0]) + 2 * t * (e[0] - c[0])
                ty = 2 * m * (c[1] - a[1]) + 2 * t * (e[1] - c[1])
                L = math.hypot(tx, ty) or 1.0
                samples.append((_quad_pt(a, c, e, t), (tx / L, ty / L)))
            a = e
        c, e = run[-1][1], run[-1][2]
        tx, ty = e[0] - c[0], e[1] - c[1]
        L = math.hypot(tx, ty) or 1.0
        samples.append((e, (tx / L, ty / L)))
        q0 = 0
        while q0 < len(run):
            best = (q0 + 1, run[q0][1])
            for q1 in range(q0 + 2, len(run) + 1):
                sub = samples[8 * q0 : 8 * q1] + [samples[8 * q1] if q1 < len(run) else samples[-1]]
                c = _fit_quad(sub, tol)
                if c is None or _runaway(c, sub):
                    break
                best = (q1, c)
            q1, c = best
            out.append(("Q", c, run[q1 - 1][2]))
            q0 = q1
        cur = run[-1][2]
        i = j
    return start, out


def _r(p):
    return (math.floor(p[0] + 0.5), math.floor(p[1] + 0.5))


def finish(contour):
    """Round to the grid, merge smooth quad pairs, drop repeated points."""
    start, segs = contour
    start = _r(start)
    segs = [(s[0],) + tuple(_r(p) for p in s[1:]) for s in segs]
    # drop zero-length lines
    clean, cur = [], start
    for s in segs:
        if s[0] == "L" and s[1] == cur:
            continue
        clean.append(s)
        cur = s[-1]
    segs = clean
    while segs and segs[-1][0] == "L" and segs[-1][1] == start:
        segs = segs[:-1]
    if len(segs) < 2:
        return None
    # merge Q,Q where the join is the midpoint of the two controls (within rounding)
    merged, i = [], 0
    while i < len(segs):
        s = segs[i]
        if s[0] == "Q":
            offs, end = [s[1]], s[2]
            while i + 1 < len(segs) and segs[i + 1][0] == "Q":
                nxt = segs[i + 1]
                m = _mid(offs[-1], nxt[1])
                if abs(m[0] - end[0]) <= 0.5 and abs(m[1] - end[1]) <= 0.5:
                    offs.append(nxt[1])
                    end = nxt[2]
                    i += 1
                else:
                    break
            merged.append(("Q", tuple(offs), end))
        else:
            merged.append(s)
        i += 1
    return start, merged


def area(contour):
    """Signed area (y up: positive is counter-clockwise), curves taken at their controls."""
    start, segs = contour
    pts = [start]
    for s in segs:
        if s[0] == "Q":
            pts += list(s[1]) if isinstance(s[1], tuple) and isinstance(s[1][0], tuple) else [s[1]]
        pts.append(s[-1])
    a = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        a += x1 * y2 - x2 * y1
    return a / 2


def point_count(cs):
    n = 0
    for _, segs in cs:
        for s in segs:
            n += 1 if s[0] == "L" else len(s[1]) + 1
    return n


def reverse(contour):
    """The same closed contour traversed the other way, from the same start (quads unmerged)."""
    start, segs = contour
    if segs and segs[-1][-1] != start:
        segs = segs + [("L", start)]
    ends = [start] + [s[-1] for s in segs]
    out = []
    for i in range(len(segs) - 1, -1, -1):
        s = segs[i]
        out.append(("L", ends[i]) if s[0] == "L" else ("Q", s[1], ends[i]))
    return start, out

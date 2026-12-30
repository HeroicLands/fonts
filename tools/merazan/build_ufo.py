# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Build Merazan from Qalezu Hand and the approved pointing strokes.

    .venv/bin/python tools/merazan/build_ufo.py
"""
import argparse
import json
import math
from pathlib import Path
import ufoLib2
ROOT = Path(__file__).resolve().parents[2]
def main():
    argparse.ArgumentParser(description=__doc__.splitlines()[0]).parse_args()
    f = ufoLib2.Font.open(ROOT / 'sources/QalezuHand.ufo')
    enc = json.loads((ROOT / 'tools/qalezu-hand/encoding.json').read_text())
    f.info.openTypeHheaLineGap = 580
    f.info.openTypeOS2TypoLineGap = 580
    f.info.familyName = 'Merazan'
    f.info.styleMapFamilyName = 'Merazan'
    f.info.postscriptFontName = 'Merazan-Regular'
    f.info.openTypeNameUniqueID = 'Merazan-Regular;0.1'
    f.info.openTypeNameDescription = 'Merazan, the left-to-right reed hand of Taruzel.'
    for g in f:
        g.unicodes = [v for v in g.unicodes if not 0x1EA00 <= v <= 0x1EA39]
    for row in enc['glyphs']:
        cp = int(row['codepoint'][2:], 16)
        f[row['glyph']].unicodes = [0xF0500 + cp - 0x1EA00]
    v = f.newGlyph('v')
    v.width = f['f'].width
    p = v.getPen()
    p.addComponent('f', (1, 0, 0, 1, 0, 0))
    b = f['f'].getBounds(f.layers.defaultLayer)
    p.addComponent('dab', (1, 0, 0, 1, (b.xMin + b.xMax) / 2, b.yMax + 155))
    v.unicodes = [0xF053A]
    for suffix in ('.dbl', '.catch', '.dbl.catch'):
        source = f['f' + suffix]
        g = f.newGlyph('v' + suffix)
        g.width = v.width
        p = g.getPen()
        p.addComponent('f' + suffix, (1, 0, 0, 1, 0, 0))
        p.addComponent('dab', (1, 0, 0, 1, (b.xMin + b.xMax) / 2, b.yMax + 155))
        if suffix == '.dbl':
            g.unicodes = [0xF053C]
    carrier = f.newGlyph('carrier')
    carrier.width = 300
    carrier.unicodes = [0xF053B]

    def reed(g, points, nib):
        p = g.getPen()
        vx = nib * math.cos(math.pi / 6) / 2
        vy = nib * math.sin(math.pi / 6) / 2
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            pts = [(x1 + vx, y1 + vy), (x2 + vx, y2 + vy), (x2 - vx, y2 - vy), (x1 - vx, y1 - vy)]
            area = sum((a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])))
            if area < 0:
                pts.reverse()
            p.moveTo(pts[0])
            for point in pts[1:]:
                p.lineTo(point)
            p.closePath()

    def hairline(g, points, width):
        p = g.getPen()
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            length = math.hypot(x2 - x1, y2 - y1)
            nx = -(y2 - y1) / length * width / 2
            ny = (x2 - x1) / length * width / 2
            pts = [(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)]
            area = sum((a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])))
            if area < 0:
                pts.reverse()
            p.moveTo(pts[0])
            for point in pts[1:]:
                p.lineTo(point)
            p.closePath()
    reed(carrier, [(160, 250), (160, 0)], 60)
    marks = {'circumflex': [(0, 0.18), (0.25, 0), (0.5, 0.18)], 'macron': [(0, 0.12), (0.5, 0.12)], 'acute': [(0.12, 0.18), (0.4, 0)]}
    pointing = {'a': ('above', ['circumflex']), 'e': ('above', ['macron']), 'i': ('above', ['acute']), 'o': ('below', ['acute']), 'u': ('below', ['circumflex']), 'ai': ('below', ['circumflex', 'circumflex']), 'au': ('above', ['circumflex', 'macron']), 'oi': ('above', ['macron', 'acute'])}
    for i, sound in enumerate(pointing):
        g = f.newGlyph('point.' + sound)
        g.width = 0
        g.unicodes = [0xF0540 + i]
        side, names = pointing[sound]
        size = 720 if sound == 'u' else 480
        for index, name in enumerate(names):
            origin = (130 + index * 140) * (1 if side == 'above' else -1)
            pts = [(-0.25 * size + px * size, origin - py * size) for px, py in marks[name]]
            reed(g, pts, size * 0.1)
            if name == 'acute':
                hairline(g, pts, 35)
    base = [r['glyph'] for r in enc['glyphs'] if r['kind'] in ('sign', 'doubled')] + ['v', 'v.dbl', 'carrier']
    forms = [r['glyph'] for r in enc['forms']] + ['v.catch', 'v.dbl.catch']
    for name in base + forms:
        source = f[name]
        bounds = source.getBounds(f.layers.defaultLayer)
        if bounds is None:
            continue
        for sound, (side, names) in pointing.items():
            target = f.newGlyph(name + '.point.' + sound)
            target.width = source.width
            target.getPen().addComponent(name, (1, 0, 0, 1, 0, 0))
            size = 720 if sound == 'u' else 480
            center = (bounds.xMin + bounds.xMax) / 2
            x = center - 0.25 * size
            for i, mark in enumerate(names):
                distance = 130 + i * 140
                origin = bounds.yMax + distance if side == 'above' else bounds.yMin - distance + 100
                pts = [(x + px * size, origin - py * size) for px, py in marks[mark]]
                reed(target, pts, size * 0.1)
                if mark == 'acute':
                    hairline(target, pts, 35)
            if name == 'carrier':
                tb = target.getBounds(f.layers.defaultLayer)
                target.width = max(300, tb.xMax + 28)
    feature = 'languagesystem DFLT dflt;\n@SHARED_RETAINED_MARKS = [catchdots dab doubling];\nfeature ccmp { sub ignorable by ignorable.sub; sub shared.invisible by shared.invisible.sub; } ccmp;\nlookup CATCH {\n lookupflag UseMarkFilteringSet @SHARED_RETAINED_MARKS;\n'
    for row in enc['forms']:
        feature += f" sub catch {row['base']} by {row['glyph']};\n"
    feature += ' sub catch v by v.catch;\n sub catch v.dbl by v.dbl.catch;\n} CATCH;\nlookup POINT {\n lookupflag UseMarkFilteringSet @SHARED_RETAINED_MARKS;\n'
    for n in base + forms:
        if f.get(n + '.point.a'):
            for s in pointing:
                feature += f' sub {n} point.{s} by {n}.point.{s};\n'
    feature += '} POINT;\nfeature rlig { lookup CATCH; lookup POINT; } rlig;\n'
    f.features.text = feature
    order = list(f.lib['public.glyphOrder'])
    order += [g.name for g in f if g.name not in order]
    f.lib['public.glyphOrder'] = order
    bs = [g.getBounds(f.layers.defaultLayer) for g in f]
    bs = [b for b in bs if b]
    f.info.openTypeOS2WinAscent = math.ceil(max(945, max((b.yMax for b in bs))))
    f.info.openTypeOS2WinDescent = math.ceil(max(250, -min((b.yMin for b in bs))))
    f.save(ROOT / 'sources/Merazan.ufo', overwrite=True)
    print('glyphs', len(f), 'win bounds', f.info.openTypeOS2WinAscent, f.info.openTypeOS2WinDescent)


if __name__ == '__main__':
    main()

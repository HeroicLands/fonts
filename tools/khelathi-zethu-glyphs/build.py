# This file is part of HeroicLands.
# Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
# SPDX-License-Identifier: OFL-1.1

"""Render Zethu signs, ordered batch sheets and scene inscriptions from committed data."""

import argparse
import json
import importlib
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "signs"))

import lib  # noqa: E402
from lib import GROUPS, INK, PAPER, esc, in_quadrat, render_one  # noqa: E402

ROOT = HERE.parents[1]
OUTPUT = ROOT / "build" / "khelathi-zethu-glyphs"

BATCHES = {
    1: dict(groups=[1], half=0),
    2: dict(groups=[1, 2], half=1),
    3: dict(groups=[3, 4, 5, 6, 7]),
    4: dict(groups=[8, 9, 10]),
    5: dict(groups=[11, 12]),
    6: dict(groups=[13]),
    7: dict(groups=[14, 15, 16]),
}


def inventory():
    """Sheet labels and form counts from the committed encoding."""
    entries = json.loads((HERE / "encoding.json").read_text())["signs"]
    return {e["id"]: dict(e, concept=e["meaning"], variants=len(e["variants"])) for e in entries}


def floor_ids():
    """The approved sign order for batch sheets."""
    return json.loads((HERE / "floor-order.json").read_text())["ids"]


def registry():
    """Every drawn form: {"01-002.a": fn}."""
    out = {}
    for g in range(1, 17):
        mod = importlib.import_module(f"g{g:02d}")
        out.update(mod.SIGNS)
    return out


def make(form_id, reg):
    sgn = reg[form_id]()
    sgn["key"] = form_id
    return sgn


def batch_ids(n):
    """The floor ids a batch draws."""
    spec = BATCHES[n]
    fl = floor_ids()
    ids = []
    for g in spec["groups"]:
        gids = [i for i in fl if int(i[:2]) == g]
        if g == 1 and "half" in spec:
            k = math.ceil(len(gids) / 2)
            gids = gids[:k] if spec["half"] == 0 else gids[k:]
        ids += gids
    return ids


def forms_of(sid, reg):
    return [k for k in sorted(reg) if k.split(".")[0] == sid]


# -- the sheet -----------------------------------------------------------------------------


def sheet(ids, reg, inv, title):
    cols, box, gap = 3, 118, 8
    cw = 3 * box + 2 * gap + 30
    ch = box + 92
    rows = math.ceil(len(ids) / cols)
    width, height = cols * cw + 40, rows * ch + 110
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
           f'<text x="20" y="40" font-family="Georgia, serif" font-size="24" fill="{INK}">{esc(title)}</text>',
           f'<text x="20" y="66" font-family="Georgia, serif" font-size="14" fill="{INK}">Each cell: id, subject, group, consonants, god; variants .a .b .c left to right. Every sign faces right. A square is the quadrat.</text>']
    for i, sid in enumerate(ids):
        cx = 20 + (i % cols) * cw
        cy = 86 + (i // cols) * ch
        row = inv[sid]
        forms = forms_of(sid, reg)
        for k, fid in enumerate(forms):
            bx = cx + 15 + k * (box + gap)
            by = cy + 6
            out.append(f'<rect x="{bx}" y="{by}" width="{box}" height="{box}" fill="none" stroke="#b8a98c" stroke-width="1" stroke-dasharray="4 4"/>')
            path, _ = in_quadrat(make(fid, reg), bx + box * 0.04, by + box * 0.04, box * 0.92)
            out.append(path)
            out.append(f'<text x="{bx + 4}" y="{by + 13}" font-family="Georgia, serif" font-size="10" fill="#8a7d66">.{fid.split(".")[1]}</text>')
        mid = cx + cw / 2 - 8
        ty = cy + box + 26
        g = int(sid[:2])
        cons = row["consonants"] or "concept sign"
        god = row["god"] or "no god"
        want = int(row["variants"] or 0)
        flag = "" if len(forms) == want else f"  [{len(forms)} of {want} forms]"
        subj = row["subject"]
        note = make(forms[0], reg).get("note", "") if forms else ""
        if note.startswith("PROPOSAL"):
            subj = note.split(" (")[0]
        out.append(f'<text x="{mid}" y="{ty}" text-anchor="middle" font-family="Georgia, serif" font-size="13" font-weight="bold" fill="{INK}">{sid}  {esc(subj[:52] if subj == row["subject"] else subj[:62])}</text>')
        out.append(f'<text x="{mid}" y="{ty + 17}" text-anchor="middle" font-family="Georgia, serif" font-size="11" fill="{INK}">{g}. {esc(GROUPS[g])} — {esc(cons)} — {esc(god)}{flag}</text>')
        out.append(f'<text x="{mid}" y="{ty + 33}" text-anchor="middle" font-family="Georgia, serif" font-size="10" font-style="italic" fill="#5a4f40">{esc(row["concept"][:70])}</text>')
    out.append("</svg>")
    return "\n".join(out)


def small_strip(ids, reg, q=32, title=""):
    """Every form at q px tall, a row per variant letter, for the legibility check."""
    pad = 6
    n = len(ids)
    width = 20 + n * (q + pad) + 20
    rows = ["a", "b", "c"]
    height = 40 + len(rows) * (q + 14) + 20
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
           f'<text x="20" y="24" font-family="Georgia, serif" font-size="13" fill="{INK}">{esc(title)}</text>']
    for r, v in enumerate(rows):
        for i, sid in enumerate(ids):
            fid = f"{sid}.{v}"
            if fid not in reg:
                continue
            x = 20 + i * (q + pad)
            y = 40 + r * (q + 14)
            path, _ = in_quadrat(make(fid, reg), x, y, q)
            out.append(path)
    out.append("</svg>")
    return "\n".join(out)


def to_png(svg_path, png_path, w):
    subprocess.run(["rsvg-convert", "-w", str(w), "-o", str(png_path), str(svg_path)], check=True)


def scenes():
    """Scene titles, complete sign membership and sample lines."""
    sheet_scenes = json.loads((HERE / "sheet-scenes.json").read_text())["scenes"]
    samples = {s["scene"]: s for s in json.loads((HERE / "samples.json").read_text())["scenes"]}
    return [(s["scene"] + " " + s["title"], s["ids"],
             [(r["reading"], r["gloss"], r["ids"]) for r in samples[s["scene"]]["samples"]])
            for s in sheet_scenes]


def group_quadrats(sgns):
    """Group a sample's signs into quadrats in reading order: the title Gar-Au stacks as in the
    pilot, two flat signs stack, a low flat sign stacks under a sign no taller than 64, two
    narrow tall ones stand side by side, anything else fills a quadrat alone."""
    qs, i = [], 0
    flat = lambda g: g["box"][1] <= 60
    narrow = lambda g: g["box"][0] <= 50 and g["box"][1] > 60
    while i < len(sgns):
        a = sgns[i]
        b = sgns[i + 1] if i + 1 < len(sgns) else None
        sid = lambda g: g["key"].split(".")[0]
        if b is not None and (sid(a), sid(b)) == ("11-001", "11-002"):
            qs.append(dict(rows=[[a], [b]], frame=False))
            i += 2
        elif b is not None and flat(a) and flat(b) and a["box"][1] + b["box"][1] <= 104:
            qs.append(dict(rows=[[a], [b]], frame=False))
            i += 2
        elif b is not None and b["box"][1] <= 40 and a["box"][1] <= 64:
            qs.append(dict(rows=[[a], [b]], frame=False))
            i += 2
        elif b is not None and narrow(a) and narrow(b):
            qs.append(dict(rows=[[a, b]], frame=False))
            i += 2
        else:
            qs.append(dict(rows=[[a]], frame=False))
            i += 1
    return qs


def inscription_page(title, qs, lines, out_name, Q=120):
    """Render an inscription as a line (right to left) and a column, with its reading lines."""
    res = lib.set_inscription(qs, Q)
    lpaths, lcord, xs = res["line"]
    cpaths, ccord, ys = res["column"]
    x_min = min(xs)
    width = max(1240, int(max(xs) + Q + 120 - min(0, x_min)))
    shift = 40 - x_min
    col_x = 110
    line_y = 140
    col_y0 = line_y + Q + 120 + 26 * len(lines)
    height = int(col_y0 + ys[-1] + Q + 80)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
           f'<text x="30" y="44" font-family="Georgia, serif" font-size="24" fill="{INK}">{esc(title)}</text>',
           f'<text x="30" y="{line_y - 40}" font-family="Georgia, serif" font-size="15" fill="{INK}">A line, read right to left from the arrow; then the same as a column, read top down.</text>',
           f'<g transform="translate({shift},{line_y})">'] + lpaths
    if lcord is not None:
        out.append(f'<path d="{lib.path_d(lcord)}" fill="{INK}"/>')
    out.append(f'<text x="{max(xs) + Q + 14}" y="{Q / 2 + 7}" font-family="Georgia, serif" font-size="22" fill="{INK}">&#8592;</text></g>')
    for k, t in enumerate(lines):
        out.append(f'<text x="30" y="{line_y + Q + 60 + 26 * k}" font-family="Georgia, serif" font-size="15" fill="{INK}">{esc(t)}</text>')
    out.append(f'<g transform="translate({col_x},{col_y0})">')
    out += cpaths
    if ccord is not None:
        out.append(f'<path d="{lib.path_d(ccord)}" fill="{INK}"/>')
    out.append("</g></svg>")
    svg = OUTPUT / "sheets" / f"{out_name}.svg"
    svg.write_text("\n".join(out))
    to_png(svg, OUTPUT / "sheets" / f"{out_name}.png", 1600)
    return res


def extra_samples():
    """The separately composed inscriptions, including their framed quadrats."""
    return [(s["name"], s["title"], s["lines"], [(q["rows"], q["frame"]) for q in s["quadrats"]])
            for s in json.loads((HERE / "samples.json").read_text())["extra"]]


def parser():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=OUTPUT,
                    help="output directory (default: build/khelathi-zethu-glyphs)")
    sub = ap.add_subparsers(dest="command", required=True)
    one = sub.add_parser("one", help="render sign IDs or individual ID.form values at 600 pixels")
    one.add_argument("forms", nargs="+", help="sign IDs or ID.form values")
    batch = sub.add_parser("batch", help="render a batch sheet, 32-pixel strip and individual signs")
    batch.add_argument("number", type=int, choices=sorted(BATCHES), help="approved batch number")
    all_ = sub.add_parser("all", help="render the complete drawn inventory and 32-pixel strip")
    all_.add_argument("--renders", action="store_true", help="also render individual signs (default: off)")
    sub.add_parser("scenes", help="report drawing coverage for every scene and sample")
    sub.add_parser("samples", help="render every scene sample and extra inscription")
    sub.add_parser("pilot", help="render the pilot inscription in a line and column")
    sub.add_parser("proposals", help="render signs marked as proposals")
    return ap


def main():
    global OUTPUT
    args = parser().parse_args()
    OUTPUT = args.out.resolve()
    if not OUTPUT.is_relative_to(ROOT / "build"):
        raise SystemExit("tools/khelathi-zethu-glyphs/build.py: error: --out must be under build/")
    (OUTPUT / "renders").mkdir(parents=True, exist_ok=True)
    (OUTPUT / "sheets").mkdir(parents=True, exist_ok=True)
    reg = registry()
    inv = inventory()
    cmd = args.command
    if cmd == "one":
        for a in args.forms:
            for fid in ([a] if "." in a else forms_of(a, reg)):
                render_one(make(fid, reg), OUTPUT / "renders" / f"{fid}.png")
        return
    if cmd == "scenes":
        drawn = {k.split(".")[0] for k in reg}
        for title, ids, samples in scenes():
            miss = [i for i in ids if i not in drawn]
            smiss = sorted({i for _, _, sids in samples for i in sids if i not in drawn})
            print(f"{title}: {len(ids) - len(miss)} of {len(ids)} signs drawn; samples missing {len(smiss)}")
        return
    if cmd == "samples":
        drawn = {k.split(".")[0] for k in reg}
        for title, ids, samples in scenes():
            if not samples or any(i not in drawn for _, _, sids in samples for i in sids):
                continue
            num = title.split(" ", 1)[0]
            for k, (reading, gloss, sids) in enumerate(samples):
                if "16-011" in sids:
                    # the cord oval named in a sample encloses the signs after it
                    at = sids.index("16-011")
                    qs = group_quadrats([make(f"{i}.a", reg) for i in sids[:at]])
                    qs += [dict(q, frame=True) for q in group_quadrats([make(f"{i}.a", reg) for i in sids[at + 1:]])]
                else:
                    qs = group_quadrats([make(f"{i}.a", reg) for i in sids])
                name = f"scene-{num.replace('.', '-')}-{k + 1}"
                inscription_page(f"{title}: sample {k + 1}", qs, [reading, gloss, " + ".join(sids)], name)
                print(name, reading, len(qs), "quadrats")
        for name, title, lines, rows in extra_samples():
            if any(i not in drawn for qd in rows for row in qd[0] for i in row):
                continue
            qs = [dict(rows=[[make(f"{i}.a", reg) for i in row] for row in qd[0]], frame=qd[1]) for qd in rows]
            ids = " + ".join(i for qd in rows for row in qd[0] for i in row)
            inscription_page(title, qs, lines + [ids], name)
            print(name, len(qs), "quadrats")
        return
    if cmd == "pilot":
        by = {k: make(k, reg) for k in reg}
        qs = [dict(rows=[[by["11-001.a"]], [by["11-002.a"]]], frame=False),
              dict(rows=[[by["13-002.a"]], [by["13-003.a"], by["13-001.a"]]], frame=True),
              dict(rows=[[by["16-001.a"]], [by["09-002.a"]]], frame=True),
              dict(rows=[[by["01-002.a"]]], frame=False),
              dict(rows=[[by["09-002.a"]], [by["08-005.a"]]], frame=False),
              dict(rows=[[by["10-002.a"]]], frame=False)]
        res = inscription_page("The pilot inscription, set with lib.set_inscription", qs,
                               ["Gar-Au Amqel'Uqa, Lem'Uqa'a, anlagh gez",
                                "The Gar-Au Amqel'Uqa, servant of the sun-lord: life enduring."], "pilot-inscription")
        print("cord clearance (in, out) hairlines: line", res["clear_line"], "column", res["clear_column"])
        return
    if cmd == "proposals":
        ids = [k.split(".")[0] for k in sorted(reg) if k.endswith(".a") and make(k, reg).get("note", "").startswith("PROPOSAL")]
        svg = OUTPUT / "sheets" / "proposals.svg"
        svg.write_text(sheet(ids, reg, inv, "Khelathi-zethu: emblem proposals for the owner"))
        to_png(svg, OUTPUT / "sheets" / "proposals.png", 1600)
        print("proposals:", ids)
        return
    if cmd in ("batch", "all"):
        if cmd == "batch":
            n = args.number
            ids = batch_ids(n)
            name = f"batch{n}"
            title = f"Khelathi-zethu floor, batch {n}: {len(ids)} signs"
        else:
            ids = sorted({k.split(".")[0] for k in reg})
            name = "all"
            title = f"Khelathi-zethu: every drawn sign ({len(ids)})"
        missing = [i for i in ids if not forms_of(i, reg)]
        ids_drawn = [i for i in ids if i not in missing]
        nforms = sum(len(forms_of(i, reg)) for i in ids_drawn)
        print(f"{name}: {len(ids_drawn)} of {len(ids)} signs drawn, {nforms} forms; missing {missing}")
        if cmd == "batch" or args.renders:
            for sid in ids_drawn:
                for fid in forms_of(sid, reg):
                    render_one(make(fid, reg), OUTPUT / "renders" / f"{fid}.png")
        svg = OUTPUT / "sheets" / f"{name}.svg"
        svg.write_text(sheet(ids_drawn, reg, inv, title))
        to_png(svg, OUTPUT / "sheets" / f"{name}.png", 1600)
        svg2 = OUTPUT / "sheets" / f"{name}-32px.svg"
        svg2.write_text(small_strip(ids_drawn, reg, 32, f"{name} at 32 px: rows .a .b .c"))
        to_png(svg2, OUTPUT / "sheets" / f"{name}-32px.png", int(svg2.read_text().split('width="')[1].split('"')[0]))
        return
    print(__doc__)


if __name__ == "__main__":
    main()

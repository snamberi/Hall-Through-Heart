#!/usr/bin/env python3
"""Measures a sprite sheet against docs/STYLE_GUIDE.md and says what breaks it.

    python3 tools/style/check_style.py SHEET.png --kind creature
    python3 tools/style/check_style.py assets/icons/items32.png --kind item
    python3 tools/style/check_style.py SHEET.png --frame 64x96 --budget 16

Per frame it reports:
  outline   the share of silhouette-edge pixels that break the outline rule
            (docs/STYLE_GUIDE.md, section 5): for characters, creatures and
            items, not the OUTLINE colour; for world art, not darker than the
            material inside, or near-black round a light material
  colours   opaque colours used, against the kind's budget
  noise     lone pixels unlike all eight neighbours (speckle, the "mess")
  clipped   solid pixels on the frame's sides or top (cut off)
  foot      the lowest solid row (where it stands), against the kind's ground line
and a summary line. Exit code 1 if any frame fails a hard rule (clipping,
outline, budget); noise and foot are warnings.
"""
import argparse
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palette import INK, OUTLINE, rgb  # noqa: E402,F401

# kind: (frame w, frame h, colour budget, outline required, ground row or None)
# Kinds that must be at most one 44 px tile wide (docs/STYLE_GUIDE.md, section 2).
ONE_TILE = {"decor", "critter", "item", "item16", "icon"}
# Kinds edged in the one OUTLINE colour (characters, creatures, items); the
# rest (world art) are edged in a darker tone of their own material.
CHAR_OUTLINE = {"item", "item16", "icon", "creature", "big", "boss", "critter"}
_OUT = rgb(OUTLINE)
KINDS = {
    "item":     (32, 32, 16, True, None),
    "item16":   (16, 16, 10, True, None),
    "icon":     (24, 24, 16, True, None),
    "decor":    (64, 64, 16, True, None),
    "creature": (96, 96, 24, True, 72),
    "big":      (128, 128, 32, True, 88),
    "boss":     (384, 384, 112, True, 356),
    "critter":  (32, 32, 12, True, None),
    "tree":     (64, 96, 16, True, 90),
    "grand":    (96, 128, 20, True, 122),
    "house":    (256, 256, 48, True, 248),
    "tile":     (44, 44, 12, False, None),
    "effect":   (64, 64, 12, False, None),
}


def frames(img, fw, fh):
    for top in range(0, img.height - fh + 1, fh):
        for left in range(0, img.width - fw + 1, fw):
            yield left // fw, top // fh, img.crop((left, top, left + fw, top + fh))


def check(frame, budget, need_outline, ground, one_tile=False, char_outline=False, fills_frame=False):
    px = frame.load()
    w, h = frame.size
    solid = lambda x, y: 0 <= x < w and 0 <= y < h and px[x, y][3] >= 200
    colours, edge, edge_off, noise, clipped, foot = set(), 0, 0, 0, 0, None
    lum = lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            if p[3] == 0:
                continue
            if p[3] < 200:
                continue        # soft shadows and glows: not part of the silhouette
            # Cut off by the frame: solid pixels on its sides or top (the
            # bottom is the ground things stand on).
            if x in (0, w - 1) or y == 0:
                clipped += 1
            colours.add(p[:3])
            if foot is None or y > foot:
                foot = y
            if any(not solid(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                edge += 1
                if char_outline:
                    # Characters and items: the silhouette is the OUTLINE colour.
                    if sum(abs(a - b) for a, b in zip(p[:3], _OUT)) > 24:
                        edge_off += 1
                inner = []
                # World art: the outline should be a darker tone of the material just
                # inside it, never black round a light material (guide 5).
                if not char_outline:
                    inner = [px[x + dx, y + dy][:3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                             if solid(x + dx, y + dy) and solid(x + 2 * dx, y + 2 * dy)]
                if inner:
                    li = max(lum(c) for c in inner)
                    if lum(p) > li * 0.92 + 4:
                        edge_off += 1          # not darker than inside: no outline
                    elif lum(p) < 26 and li > 70:
                        edge_off += 1          # black round a light material
            near = [px[x + dx, y + dy][:3] for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                    if (dx or dy) and solid(x + dx, y + dy)]
            if len(near) == 8 and all(abs(sum(n) - sum(p[:3])) > 60 for n in near):
                noise += 1
    if not colours:
        return None
    off = edge_off / edge if edge else 0.0
    hard = []
    if clipped and not fills_frame:
        hard.append("clipped")
    if need_outline and off > 0.1:
        hard.append("outline")
    if budget and len(colours) > budget:  # budgets only when --budget is given (the user removed the cap)
        hard.append("colours")
    if one_tile:
        a = frame.split()[3].point(lambda v: 255 if v >= 200 else 0).getbbox()
        if a and a[2] - a[0] > 44:
            hard.append("tile")
    warn = []
    if noise > 4:
        warn.append("noise")
    if ground is not None and foot is not None and abs(foot - ground) > 1:
        warn.append("foot")
    return {"colours": len(colours), "outline_off": off, "noise": noise, "clipped": clipped, "foot": foot,
            "hard": hard, "warn": warn}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sheet")
    ap.add_argument("--kind", choices=sorted(KINDS), default=None)
    ap.add_argument("--frame", help="WxH, overrides the kind's frame size")
    ap.add_argument("--budget", type=int)
    ap.add_argument("--first", type=int, default=0, help="only the first N frames")
    args = ap.parse_args()
    fw, fh, budget, need_outline, ground = KINDS.get(args.kind or "decor")
    if args.frame:
        fw, fh = (int(v) for v in args.frame.lower().split("x"))
    budget = args.budget or 0
    img = Image.open(args.sheet).convert("RGBA")
    failed = checked = 0
    for n, (col, row, fr) in enumerate(frames(img, fw, fh)):
        if args.first and n >= args.first:
            break
        r = check(fr, budget, need_outline, ground, (args.kind or "decor") in ONE_TILE,
                  (args.kind or "decor") in CHAR_OUTLINE, args.kind == "tile")
        if r is None:
            continue
        checked += 1
        if r["hard"]:
            failed += 1
        flags = " ".join(["FAIL:" + ",".join(r["hard"])] if r["hard"] else []) + (" warn:" + ",".join(r["warn"]) if r["warn"] else "")
        print("[%d,%d] colours %3d/%d  outline-off %3d%%  noise %3d  clipped %3d  foot %s %s" % (
            col, row, r["colours"], budget, round(r["outline_off"] * 100), r["noise"], r["clipped"], r["foot"], flags))
    print("%s: %d frames checked, %d failing hard rules" % (args.sheet, checked, failed))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""HTH pixel-art QA: objective checks that catch primitive-built, unfinished or
generated-looking sprites. Pillow only. Works on Windows/macOS/Linux.

Usage:
    python hth_qa.py sprite.png [--max-colors 24] [--json] [--silhouette out.png]

Exit code 0 = no blockers, 1 = blockers found, 2 = could not read the file.
Run it on the 1x master (not an upscaled export).
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit("Pillow missing: python -m pip install --user pillow")


def load(path):
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    px = im.load()
    return im, w, h, px


def opaque(px, x, y, w, h):
    return 0 <= x < w and 0 <= y < h and px[x, y][3] >= 128


def detect_upscale(px, w, h):
    """Return k>1 if the image looks like a k-times nearest-neighbour upscale."""
    for k in (8, 6, 5, 4, 3, 2):
        if w % k or h % k:
            continue
        ok = True
        for y in range(0, h, k):
            for x in range(0, w, k):
                c = px[x, y]
                if px[x + k - 1, y] != c or px[x, y + k - 1] != c or px[x + k - 1, y + k - 1] != c:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return k
    return 1


def runs_of_outline(edge_pts):
    """Longest straight horizontal and vertical runs along the silhouette edge."""
    rows, cols = {}, {}
    for x, y in edge_pts:
        rows.setdefault(y, []).append(x)
        cols.setdefault(x, []).append(y)

    def longest(groups):
        best = 0
        for vals in groups.values():
            vals.sort()
            run = 1
            for a, b in zip(vals, vals[1:]):
                run = run + 1 if b == a + 1 else 1
                best = max(best, run)
            best = max(best, run if vals else 0)
        return best

    return longest(rows), longest(cols)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("png")
    ap.add_argument("--max-colors", type=int, default=0)  # 0 = no cap
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--silhouette", help="write a black silhouette PNG (8x) here")
    a = ap.parse_args()

    try:
        im, w, h, px = load(a.png)
    except Exception as e:  # noqa: BLE001
        print(f"cannot read {a.png}: {e}")
        return 2

    blockers, warnings, stats = [], [], {"size": f"{w}x{h}"}

    k = detect_upscale(px, w, h)
    if k > 1:
        blockers.append(f"image is a {k}x upscale - run QA on the 1x master")

    pts = [(x, y) for y in range(h) for x in range(w) if px[x, y][3] >= 128]
    n = len(pts)
    stats["opaque_px"] = n
    if n == 0:
        print("empty image")
        return 1

    # partial alpha
    semi = sum(1 for x, y in pts if px[x, y][3] < 255) + sum(
        1 for y in range(h) for x in range(w) if 0 < px[x, y][3] < 128)
    if semi:
        warnings.append(f"{semi} semi-transparent px (fine only for deliberate SPAA/glow layers)")

    colors = Counter(px[x, y][:3] for x, y in pts)
    stats["colors"] = len(colors)
    if a.max_colors and len(colors) > a.max_colors:
        blockers.append(f"{len(colors)} colours > budget {a.max_colors}")
    # near-duplicate colours
    cl = list(colors)
    near = 0
    for i in range(len(cl)):
        for j in range(i + 1, len(cl)):
            if sum(abs(cl[i][c] - cl[j][c]) for c in range(3)) <= 12:
                near += 1
    if near:
        blockers.append(f"{near} near-duplicate colour pair(s) - merge them")

    # orphans: opaque px whose colour matches none of its 8 neighbours and that touch background on >=1 side
    orphans = 0
    for x, y in pts:
        c = px[x, y]
        same = 0
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (dx or dy) and opaque(px, x + dx, y + dy, w, h) and px[x + dx, y + dy] == c:
                    same += 1
        if same == 0:
            orphans += 1
    stats["isolated_px"] = orphans
    if orphans > max(3, n * 0.02):
        warnings.append(f"{orphans} isolated single pixels ({orphans / n:.1%}) - speckle/noise unless they are eyes, glints or sparks")

    # largest flat region share (flat-fill / unshaded mass)
    seen = set()
    biggest = 0
    for p in pts:
        if p in seen:
            continue
        c = px[p]
        stack, size = [p], 0
        seen.add(p)
        while stack:
            x, y = stack.pop()
            size += 1
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q not in seen and opaque(px, *q, w, h) and px[q] == c:
                    seen.add(q)
                    stack.append(q)
        biggest = max(biggest, size)
    stats["largest_flat_region"] = f"{biggest / n:.0%}"
    if n >= 64 and biggest / n > 0.40:
        blockers.append(f"one flat colour covers {biggest / n:.0%} of the sprite - unshaded mass (add form shading)")
    elif n >= 64 and biggest / n > 0.25:
        warnings.append(f"one flat colour covers {biggest / n:.0%} of the sprite - large unmodelled area; add planes/core shadow (ok for tiles/backgrounds)")

    # silhouette edge
    edge = [(x, y) for x, y in pts if any(not opaque(px, x + dx, y + dy, w, h) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    hr, vr = runs_of_outline(edge)
    bw = max(x for x, _ in pts) - min(x for x, _ in pts) + 1
    bh = max(y for _, y in pts) - min(y for _, y in pts) + 1
    stats["bbox"] = f"{bw}x{bh}"
    stats["longest_edge_runs_h_v"] = [hr, vr]
    if bw >= 12 and hr >= 0.7 * bw:
        warnings.append(f"straight horizontal edge run of {hr}px ({hr / bw:.0%} of width) - boxy silhouette? (ok for floors/blades)")
    if bh >= 12 and vr >= 0.7 * bh:
        warnings.append(f"straight vertical edge run of {vr}px ({vr / bh:.0%} of height) - boxy silhouette?")

    # fill ratio vs bbox: rectangle ~1.0, ellipse ~0.785
    fill = n / (bw * bh)
    stats["bbox_fill"] = round(fill, 3)
    if bw >= 10 and bh >= 10:
        if fill > 0.93:
            blockers.append(f"silhouette fills {fill:.0%} of its bounding box - it is a rectangle")
        elif 0.76 <= fill <= 0.81:
            # check whether it is a clean ellipse
            cx, cy = (min(x for x, _ in pts) + bw / 2), (min(y for _, y in pts) + bh / 2)
            rx, ry = bw / 2, bh / 2
            mism = sum(1 for y in range(h) for x in range(w)
                       if ((((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2) <= 1) != opaque(px, x, y, w, h))
            if mism / n < 0.06:
                blockers.append("silhouette is a near-perfect ellipse - primitive shape, break it with lobes/asymmetry")

    # perfect mirror symmetry (dead, stamped look) - colours included
    xs0 = min(x for x, _ in pts)
    sym = sum(1 for x, y in pts if opaque(px, xs0 + bw - 1 - (x - xs0), y, w, h)
              and px[xs0 + bw - 1 - (x - xs0), y] == px[x, y]) / n
    stats["mirror_symmetry"] = f"{sym:.0%}"
    if n >= 64 and sym > 0.97:
        warnings.append(f"{sym:.0%} mirror-symmetric incl. colours - light can't be symmetric; break symmetry in shading/pose")

    # jaggies: L-shaped doubles on the edge (pixel-perfect line check)
    lcorners = 0
    for x, y in edge:
        for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            if (opaque(px, x + dx, y, w, h) and opaque(px, x, y + dy, w, h) and not opaque(px, x + dx, y + dy, w, h)
                    and not opaque(px, x - dx, y, w, h) and not opaque(px, x, y - dy, w, h)):
                lcorners += 1
    stats["l_corners"] = lcorners
    if lcorners > max(4, len(edge) * 0.08):
        warnings.append(f"{lcorners} L-shaped doubles on the outline - lines are not pixel-perfect")

    # outline coverage (darkest-luma ring)
    def luma(c):
        return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
    dark = sum(1 for p in edge if luma(px[p]) < 80)
    stats["dark_outline_share"] = f"{dark / max(1, len(edge)):.0%}"

    if a.silhouette:
        sil = Image.new("RGBA", (w, h), (255, 255, 255, 255))
        for p in pts:
            sil.putpixel(p, (0, 0, 0, 255))
        sil.resize((w * 8, h * 8), Image.NEAREST).save(a.silhouette)
        stats["silhouette"] = a.silhouette

    verdict = "FAIL" if blockers else ("PASS-WITH-WARNINGS" if warnings else "PASS")
    out = {"file": a.png, "verdict": verdict, "blockers": blockers, "warnings": warnings, "stats": stats}
    if a.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"{verdict}  {a.png}")
        for b in blockers:
            print("  BLOCKER:", b)
        for wv in warnings:
            print("  warn:   ", wv)
        print("  stats:  ", json.dumps(stats))
    return 1 if blockers else 0


if __name__ == "__main__":
    sys.exit(main())

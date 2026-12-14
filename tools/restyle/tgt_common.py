"""Palette and shared painters for the target look (tools/restyle/target.py)."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import Canvas, rnd, rgb, tones, disc, poly, line_mask, shifted  # noqa: E402,F401

OUT = "0b0a0e"
GROUND = ["181d1b", "202620", "282d24", "303328", "393c2c", "444631", "555539", "6c6843", "88804f"]
FIR = ["0a0f12", "111b1c", "182824", "21352c", "2c4532", "3a5738", "4d6a3e", "667e46", "849454"]
BARK = ["0e0b0e", "1a1316", "28191b", "382220", "4a2c26", "5e3a2e", "744a38", "8c5e44"]
GREYBARK = ["0e0d10", "1a1719", "29231f", "3a3029", "4c3f33", "5f5040", "75644c", "8a7858"]
RED = ["1a0a10", "2e0f17", "4a151d", "661e22", "862c28", "a43e30", "c0563a", "d8744a"]
LEAF = ["0c120e", "18221a", "26341f", "384826", "4e5c2c", "687234", "868a3e", "a6a24c"]
SHINGLE = ["0c0a0e", "19121a", "251a20", "322428", "40302e", "4e3c36", "5e4a3e", "6e5a46"]
MOSS = ["26260f", "3a3a16", "51501f", "6a6629", "857c32", "a0923c"]
STONE = ["0c0e12", "18191d", "252528", "353231", "47413c", "5a5249", "70665a", "8a7e6c"]
WALL = ["1a1214", "2c1d1d", "432d29", "5a3b31", "724c3c", "8a5e46", "a47452"]
PATH = ["22241f", "2e2a26", "3e342e", "51443b", "645448", "786656", "8e7a64"]
WOOD = ["110b0c", "1f1517", "2f201d", "412b23", "55392b", "6a4a36", "835f44"]
GLOW = ["6a2a14", "a2521e", "d07c2c", "eaa848", "fcd56e", "fff2a6"]
BANNER = ["1c090f", "360d17", "521420", "6c1c29", "862633"]
IRON = ["0e0e12", "202228", "34363e", "4e505a", "6e7078"]
CAP = ["32090f", "5c141b", "842026", "a43630", "c04e40"]
SMOKE = ["2e2e34", "47464c", "615e64", "7c787c", "989294", "b2acac"]
FLOWER = {"red": ("c43a36", "7a1c20"), "white": ("ddd6c8", "8a8478"), "pink": ("d48a98", "8a4a58"),
          "yellow": ("e2c254", "8a7430"), "orange": ("d8742e", "843c18")}


def put(cv, x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < cv.w and 0 <= y < cv.h:
        cv.a[y, x] = rgb(c) + (255,)


def tube(cv, pts, r0, r1, ramp, seed=0, mat=2, grooves=True, step=0.6):
    """A limb or trunk along a polyline, radius r0 -> r1, shaded as a
    cylinder lit from the upper left, with bark grooves that twist along it.
    ramp: 8 colours deep..light."""
    segs = []
    total = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        segs.append((x0, y0, x1, y1, L, total))
        total += L
    if total == 0:
        return
    a = cv.a
    for x0, y0, x1, y1, L, t0 in segs:
        if L == 0:
            continue
        dx, dy = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = -dy, dx
        if nx * -1 + ny * -0.6 < 0:
            nx, ny = -nx, -ny
        n = max(1, int(L / step))
        for k in range(n + 1):
            f = k / n
            t = t0 + L * f
            x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            r = r0 + (r1 - r0) * t / total
            rr = max(r, 0.5)
            for py in range(int(y - rr - 1), int(y + rr + 2)):
                if not 0 <= py < cv.h:
                    continue
                for px in range(int(x - rr - 1), int(x + rr + 2)):
                    if not 0 <= px < cv.w:
                        continue
                    ex, ey = px + 0.5 - x, py + 0.5 - y
                    if ex * ex + ey * ey > rr * rr + 0.25:
                        continue
                    d = ex * nx + ey * ny
                    s = d / rr
                    if rr < 1.3:
                        i = 4 if s > 0 else 3
                    else:
                        i = 6 if s > 0.55 else 5 if s > 0.15 else 4 if s > -0.3 else 3 if s > -0.7 else 2
                    if grooves and rr >= 2.2:
                        u = d + t * 0.18 + 0.8 * math.sin(t * 0.17 + seed * 3.1)
                        w = u % 3.4
                        if w < 0.85 and abs(s) < 0.85:
                            i -= 2
                        elif 1.8 < w < 2.3 and s > 0.1:
                            i += 1
                    a[py, px] = rgb(ramp[max(0, min(7, i))]) + (255,)
                    cv.mat[py, px] = mat


def cluster(cv, x, y, r, ramp, lit, seed, mat=3, squash=0.8):
    """One clump of leaves: a lobed shape lit on its top-left rim, a dark
    seam where it overlaps an earlier clump, a few leaf strokes inside."""
    w, h = cv.w, cv.h
    m = disc(w, h, x, y, r, r * squash, 0.18, seed, 9)
    for j in range(7):
        a = rnd("lob", seed, j) * 2 * math.pi
        m |= disc(w, h, x + math.cos(a) * r * 0.85, y + math.sin(a) * r * 0.7, r * 0.38, r * 0.32)
    base = 3 + int(round(max(-1.4, min(1.6, lit)) * 1.25))
    t = tones(m, light=2, shade=2)
    for ti, off in ((1, -2), (2, 0), (3, 1)):
        sel = m & (t == ti)
        cv.a[sel] = rgb(ramp[max(0, min(7, base + off))]) + (255,)
    # leaf strokes: short down-right ticks in the light, on the upper half
    ys, xs = np.nonzero(m & (t == 2))
    for q in range(len(xs) // 11):
        i = int(rnd("lk", seed, q) * len(xs))
        X, Y = xs[i], ys[i]
        if Y > y:
            continue
        put(cv, X, Y, ramp[max(0, min(7, base + 1))])
        put(cv, X + 1, Y + 1, ramp[max(0, min(7, base))])
        put(cv, X + 1, Y + 2, ramp[max(0, min(7, base - 1))])
    cv.mat[m] = mat
    cv.edge_line(m, ramp[max(0, base - 3)])
    return m

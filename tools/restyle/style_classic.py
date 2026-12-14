"""Style 2: classic 16-bit RPG. Bright saturated day, one dark outline round
everything (world art included), bold readable shapes: sawtooth pines and
round clumpy broadleaf trees, a regular grass-blade pattern with flowers,
an outlined dirt path, a plaster-and-timber house under a striped red
shingle roof, a hero about 3 heads tall."""
import math

import numpy as np
from PIL import Image

from kit import Canvas, rnd, rgb, tones, disc, poly, line_mask, shifted
import heroes

NAME, TITLE = "classic", "2  Classic 16-bit RPG"
TILE = 44
OUT = "181020"

GRASS = ["1c4a2a", "2a7a3a", "3c9e48", "64c45a", "a2e27a"]
DIRT = ["5a3a1e", "8a5a2e", "b8844a", "d8a868", "f0d090"]
PINE = ["0e2e22", "1a5034", "2a7444", "4a9a52", "7cc068"]
LEAVES = ["14401e", "24682c", "3a923a", "68bc4a", "a8e070"]
TRUNK = ["3a1e10", "5e3418", "844e26", "a86c38", "c89050"]
ROOF = ["5a1418", "9a2422", "cc3a2e", "ee6a48", "ffa070"]
WALL = ["8a7a6a", "b8aa96", "e0d4c0", "f4ecdc", "ffffff"]
WOOD = ["3a2010", "6a3c1c", "945a2e", "b87c44", "d8a062"]
STONE = ["3a3a4a", "5e5e72", "84849a", "aaaabc", "d0d0dc"]
GLASS = ["1a3a7a", "2a5aaa", "3e86d8", "7ab8f0", "d8f0ff"]
SKIN = ["6a3a2a", "b46e4e", "e6a47a", "f8cca0", "fff0d8"]


# ---------------------------------------------------------------- ground
def tile(v):
    cv = Canvas(TILE, TILE)
    cv.fill(np.ones((TILE, TILE), bool), GRASS[2])
    # the classic regular blade pattern: a small tuft on a staggered grid
    for gy in range(4):
        for gx in range(4):
            x = 3 + gx * 11 + (5 if gy % 2 else 0)
            y = 4 + gy * 11
            if x > TILE - 5:
                continue
            cv.rows("""
            a.a
            .a.
            """, x, y, {"a": GRASS[1]})
            cv.px(x + 1, y - 1, GRASS[3])
    if v >= 6:
        cols = [("ff5a5a", "ffe060"), ("ffffff", "ffd040"), ("ffd040", "e06a20")]
        for k in range(2 + v % 3):
            x, y = 5 + int(rnd("fx", v, k) * 32), 5 + int(rnd("fy", v, k) * 32)
            p, c = cols[int(rnd("fc", v, k) * 3)]
            cv.rows("""
            .p.
            pcp
            .p.
            """, x, y, {"p": p, "c": c})
            cv.px(x + 1, y + 3, GRASS[1])
    return cv.image()


def overlay(img):
    """A dirt path with a dark edge and grass tufts leaning over it."""
    W, H = img.size
    a = np.asarray(img).copy()
    path = np.zeros((H, W), bool)
    px = lambda y: 218 + 60 * ((y - 176) / 184) ** 2 + 6 * math.sin((y - 176) / 9)
    for y in range(170, H):
        cx, half = px(y), 12 + 3 * (y - 176) / 184
        path[y, int(cx - half):int(cx + half)] = True
    edge = path & ~(shifted(path, 1, 0) & shifted(path, -1, 0) & shifted(path, 0, 1) & shifted(path, 0, -1))
    a[path] = rgb(DIRT[2]) + (255,)
    inner = path & shifted(path, -3, 0) & shifted(path, 3, 0)
    a[inner & ~shifted(inner, 0, -2)] = rgb(DIRT[3]) + (255,)
    a[edge] = rgb(DIRT[0]) + (255,)
    for k in range(18):
        y = 180 + int(rnd("ps", k) * 175)
        x = int(px(y) + (rnd("pt", k) - 0.5) * 14)
        a[y, x] = rgb(DIRT[1]) + (255,)
        a[y, x + 1] = rgb(DIRT[4]) + (255,)
    # a flower bed by the house
    return Image.fromarray(a, "RGBA")


# ---------------------------------------------------------------- trees
def pine(scale=1.0):
    W, H, G = 56, 96, 92
    cv = Canvas(W, H)
    cx = 28
    trunk = poly(W, H, [(cx - 3, G - 12), (cx + 3, G - 12), (cx + 3, G), (cx - 3, G)])
    cv.paint(trunk, TRUNK, light=1, shade=2)
    for i in range(4):
        bot = G - 8 - i * 15 * scale
        hw = (22 - i * 4.5) * scale
        top = bot - 24 * scale
        pts = [(cx, top)]
        n = int(hw / 3) + 2
        pts.append((cx - hw, bot))
        for k in range(1, 2 * n):                 # sawtooth hem
            x = cx - hw + 2 * hw * k / (2 * n)
            pts.append((x, bot + (3 if k % 2 == 0 else -1)))
        pts.append((cx + hw, bot))
        m = poly(W, H, pts)
        t = tones(m, light=2, shade=0)
        yy, xx = np.mgrid[0:H, 0:W]
        t[m & (xx >= cx + 1) & (t == 2)] = 1         # the right half in shade
        t[m & (xx >= cx + 1) & (t == 3)] = 2
        cv.paint(m, PINE, t=t)
        cv.edge_line(m, PINE[0])
    cv.outline(OUT)
    return cv.image(), G


def round_tree():
    W, H, G = 72, 96, 92
    cv = Canvas(W, H)
    cx = 36
    trunk = poly(W, H, [(cx - 4, G - 30), (cx + 4, G - 30), (cx + 5, G - 3), (cx + 9, G), (cx - 9, G), (cx - 5, G - 3)])
    cv.paint(trunk, TRUNK, light=2, shade=2)
    clumps = [(cx - 14, 50, 10), (cx + 14, 50, 10), (cx, 54, 12), (cx - 10, 36, 11), (cx + 11, 37, 11),
              (cx, 28, 11), (cx - 18, 58, 8), (cx + 18, 58, 8), (cx, 62, 9)]
    for k, (x, y, r) in enumerate(clumps):
        m = disc(W, H, x, y, r, r * 0.92)
        t = tones(m, light=2, shade=3, shine=1)
        if x > cx + 4:
            t[m & (t >= 2)] -= 1
        cv.paint(m, LEAVES, t=t)
        cv.edge_line(m, LEAVES[0])
    cv.outline(OUT)
    return cv.image(), G


def bush():
    W, H, G = 40, 30, 27
    cv = Canvas(W, H)
    for k, (x, y, r) in enumerate([(13, 19, 8), (27, 19, 8), (20, 14, 9)]):
        m = disc(W, H, x, y, r, r * 0.85)
        cv.paint(m, LEAVES, light=2, shade=2, shine=1)
        cv.edge_line(m, LEAVES[0])
    cv.rows("""
    .p.
    pyp
    """, 18, 9, {"p": "ff5a6a", "y": "ffe060"})
    cv.outline(OUT)
    return cv.image(), G


# ---------------------------------------------------------------- house
def house():
    W, H, G = 256, 256, 248
    cv = Canvas(W, H)
    yy, xx = np.mgrid[0:H, 0:W]
    L, R = 86, 170
    wall_top = G - 46
    base = (yy >= G - 8) & (yy < G) & (xx >= L) & (xx < R)
    cv.fill(base, STONE[2], 2)
    for k in range(2):
        row = base & (yy >= G - 8 + k * 4) & (yy < G - 4 + k * 4)
        cv.fill(row & ~shifted(row, 0, -1), STONE[3], 2)
        cv.fill(row & ((xx - L + k * 5) % 10 == 0), STONE[1], 2)
    wall = (yy >= wall_top) & (yy < G - 8) & (xx >= L) & (xx < R)
    cv.fill(wall, WALL[3], 3)
    cv.fill(wall & (xx >= R - 16), WALL[2], 3)
    for x0 in (L, L + 40, R - 4):
        post = wall & (xx >= x0) & (xx < x0 + 4)
        cv.paint(post, WOOD, light=1, shade=1, mat=4)
    beam = (yy >= wall_top) & (yy < wall_top + 4) & (xx >= L) & (xx < R)
    cv.paint(beam, WOOD, light=1, shade=1, mat=4)
    # arched door
    dl, dr, dt = 102, 120, G - 8 - 30
    door = poly(W, H, [(dl, G - 8), (dl, dt + 5), (dl + 4, dt), (dr - 4, dt), (dr, dt + 5), (dr, G - 8)])
    cv.paint(door, WOOD, light=1, shade=2, mat=4)
    cv.fill(door & ((xx - dl) % 6 == 5), WOOD[1], 4)
    cv.px(dr - 4, G - 22, "ffd040")
    # two windows, blue glass with a white glint
    for wl in (132, 150):
        wt, wb, wr = wall_top + 10, wall_top + 24, wl + 12
        g = (yy >= wt) & (yy < wb) & (xx >= wl) & (xx < wr)
        cv.fill(g, GLASS[2], 5)
        cv.fill(g & (yy < wt + 5), GLASS[3], 5)
        cv.fill(g & (xx == wl + 2) & (yy < wt + 7) & (yy > wt + 1), GLASS[4], 5)
        cv.fill(g & ((xx == wl + 6) | (yy == wt + 7)), WOOD[2], 4)
        fr = (yy >= wt - 1) & (yy < wb + 1) & (xx >= wl - 1) & (xx < wr + 1) & ~g
        cv.fill(fr, WOOD[1], 4)
    # the red shingle roof: rows of tiles, a light line at each row's top
    rl, rr, rt, rb = L - 10, R + 10, wall_top - 50, wall_top + 4
    roof = poly(W, H, [(rl + 6, rt), (rr - 6, rt), (rr, rb), (rl, rb)])
    cv.fill(roof, ROOF[2], 6)
    for r_ in range((rb - rt) // 6 + 1):
        y0 = rt + r_ * 6
        cv.fill(roof & (yy == y0), ROOF[1], 6)
        cv.fill(roof & (yy == y0 + 1), ROOF[3], 6)
        cv.fill(roof & (yy > y0) & (yy < y0 + 6) & ((xx - rl + (r_ % 2) * 6) % 12 == 0), ROOF[1], 6)
    cv.fill(roof & (xx > rr - 20) & (cv.a[..., 0] == rgb(ROOF[2])[0]), ROOF[1], 6)
    ridge = poly(W, H, [(rl + 4, rt - 4), (rr - 4, rt - 4), (rr - 6, rt + 1), (rl + 6, rt + 1)])
    cv.paint(ridge, ROOF, light=1, shade=1, mat=6)
    ch = (yy >= rt - 14) & (yy < rt + 10) & (xx >= R - 30) & (xx < R - 18)
    cv.paint(ch, STONE, light=2, shade=2, mat=2)
    cv.fill(ch & ((yy - rt) % 5 == 0), STONE[1], 2)
    cv.fill(wall & (yy < wall_top + 7) & (cv.mat == 3), WALL[1], 3)   # eave shadow
    cv.outline(OUT)
    return cv.image(), G, 141, wall_top + 16


# ---------------------------------------------------------------- props
def barrel():
    cv = Canvas(16, 18)
    m = poly(16, 18, [(3, 2), (12, 2), (14, 6), (14, 12), (12, 16), (3, 16), (1, 12), (1, 6)])
    cv.paint(m, WOOD, light=2, shade=2)
    yy, xx = np.mgrid[0:18, 0:16]
    for y in (5, 12):
        cv.fill(m & (yy == y), STONE[3])
        cv.fill(m & (yy == y + 1), STONE[1])
    cv.fill(disc(16, 18, 7.5, 3, 5, 1.6), WOOD[4])
    cv.outline(OUT)
    return cv.image(), 16


def sign():
    cv = Canvas(20, 24)
    yy, xx = np.mgrid[0:24, 0:20]
    cv.paint((xx >= 9) & (xx <= 10) & (yy >= 8) & (yy < 23), WOOD, light=1, shade=1)
    board = (xx >= 2) & (xx < 18) & (yy >= 2) & (yy < 10)
    cv.paint(board, WOOD, light=2, shade=2)
    cv.fill(board & (yy == 5) & (xx > 4) & (xx < 15) & (xx % 2 == 0), WOOD[0])
    cv.outline(OUT)
    return cv.image(), 22


def pot():
    cv = Canvas(14, 14)
    m = poly(14, 14, [(4, 1), (9, 1), (9, 3), (12, 6), (11, 11), (9, 13), (4, 13), (2, 11), (1, 6), (4, 3)])
    cv.paint(m, ["5a2418", "8a3a22", "c06a3a", "e09058", "f8c088"], light=2, shade=2, shine=1)
    cv.outline(OUT)
    return cv.image(), 13


def flowers():
    cv = Canvas(30, 12)
    for k in range(6):
        x, y = 2 + k * 4 + (2 if k % 2 else 0), 3 + (k % 2) * 3
        cv.rows("""
        .p.
        pyp
        .g.
        """, x, y, {"p": ["ff5a6a", "ffffff", "ffd040"][k % 3], "y": "ffe060", "g": LEAVES[2]})
    cv.outline(OUT)
    return cv.image(), 11


def trees():
    return {"a": pine(1.0), "s": pine(0.8), "b": round_tree()}


def props():
    return [(barrel(), (305, 175)), (barrel(), (318, 180)), (sign(), (262, 190)), (pot(), (196, 172)),
            (pot(), (206, 175)), (flowers(), (150, 198))]


def hero():
    return heroes.draw(heroes.THREE, {
        "h": "c8402a", "H": "f07a48", "d": "8a2418", "s": SKIN[2], "S": SKIN[3], "k": SKIN[1], "o": OUT,
        "w": "ffffff", "c": "2a5ad0", "C": "5a90f0", "x": "1a3a8a", "t": WOOD[1], "T": WOOD[3], "y": "ffd040",
        "p": "4a3a2a", "P": "6a5a44", "f": WOOD[0], "F": WOOD[1], "M": "e0e8f0", "m": "8a98b0"}, OUT)


def goblin_colour(r, g, b, edge, is_outline):
    if is_outline:
        return rgb(OUT) if edge else (r, g, b)
    import colorsys
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    r2, g2, b2 = colorsys.hls_to_rgb(h, l, min(1, s * 1.2))
    return (int(r2 * 255), int(g2 * 255), int(b2 * 255))


SHADOW = (10, 30, 20, 80)
GLOW = ("fff0a0", "ffffff")

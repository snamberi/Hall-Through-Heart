"""The decor sheet's pieces (decor.png), redrawn with tools/props_kit.py in
the same look as the chests and props (tools/props_own.py): solid blocks
with a lit top, front and side plane; bevelled wood, stone in courses or
faceted, metal with rivets, cloth in folds; light from the upper left.

Groups B and C cover decor #0..93 that props_own does not (the small
buildings stay with buildings_own). Each drawing keeps
the frame, foot row and anchors of the one it replaces (decor_own.py); it
hands them to decor_own when imported, so the sheet writers, squeeze and
one-tile fitting are unchanged.

    python3 tools/decor_redraw.py --preview OUT.png [names...] [--zoom N]
"""
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decor_own as D  # noqa: E402
import props_kit as K  # noqa: E402
import props_own as O  # noqa: E402
from decor_own import Mat, CX, rect, ell, polym, tint, px, hline, vline  # noqa: E402

WOOD, DARKWOOD, PALEWOOD = D.WOOD, D.DARKWOOD, D.PALEWOOD
STONE, PALESTONE, DARKSTONE = D.STONE, D.PALESTONE, D.DARKSTONE
IRON, GOLD, COPPER = D.IRON, D.GOLD, D.COPPER
RED, GREEN, BLUE, PURPLE = D.RED, D.GREEN, D.BLUE, D.PURPLE
CLOTH, STRAW, SOIL, LEAF, BONE = D.CLOTH, D.STRAW, D.SOIL, D.LEAF, D.BONE
WATER, GLOW, WAX, CLAY, FUR = D.WATER, D.GLOW, D.WAX, D.CLAY, D.FUR
MOSS = O.MOSS
SACK = Mat("4e3a24", "6e5434", "8e7048", "ae8e5e", "c8aa7a", out="33261a")
ROOF = Mat("4a1a18", "6e2820", "92382a", "b4503a", "d07856", out="34120f")
EMBER = D.C("c84a1e")


# ------------------------------------------------------------------ helpers

def monolith(cv, pts, mat, seed=0, moss=True, strata=2, facet=0.42):
    """A standing stone: a lit left facet, a broad face, a shaded right
    facet, a few strata cracks and chips, moss at its foot."""
    m = polym(cv, pts)
    K.base(cv, m, mat, 2)
    ys, xs = np.nonzero(m)
    y0, y1 = ys.min(), ys.max()
    for y in range(y0, y1 + 1):
        row = xs[ys == y]
        if not len(row):
            continue
        a, b = row.min(), row.max()
        w = b - a + 1
        lit = max(1, int(round(w * (1 - facet) * 0.35)))
        dark = max(1, int(round(w * 0.22)))
        for x in range(a, a + lit):
            px(cv, x, y, mat[3])
        px(cv, a, y, mat[4] if y < y0 + (y1 - y0) * 0.75 else mat[3])
        for x in range(b - dark + 1, b + 1):
            px(cv, x, y, mat[1])
        px(cv, b - dark, y, mat[2])
    tint(cv, m & (cv.YY < y0 + 2), mat[4])
    rnd = random.Random(seed)
    for _ in range(strata if xs.max() - xs.min() >= 12 and y1 - y0 >= 14 else 0):
        y = rnd.randint(y0 + 6, y1 - 6)
        x = rnd.randint(xs.min() + 3, xs.max() - 8)
        for k in range(rnd.randint(4, 7)):
            yy = y + (1 if k > 2 and rnd.random() < 0.5 else 0)
            if m[yy, x + k]:
                px(cv, x + k, yy, mat[0])
                if m[yy + 1, x + k]:
                    px(cv, x + k, yy + 1, mat[3])
    for _ in range(3):
        x, y = rnd.randint(xs.min() + 2, xs.max() - 2), rnd.randint(y0 + 3, y1 - 3)
        if m[y, x]:
            px(cv, x, y, mat[1])
    if moss:
        for _ in range(3):
            x = rnd.randint(xs.min(), xs.max())
            y = y1 - rnd.randint(0, 4)
            if m[y, x]:
                D.bump(cv, x, y, 2.4, 1.4, MOSS, sep=False)
    return m


def wheel(cv, cx, cy, r, mat=DARKWOOD, rim=WOOD, hub=IRON, spokes=6):
    """A spoked wheel: an iron-shod rim, spokes, a hub."""
    outer = ell(cv, cx, cy, r, r)
    K.base(cv, outer, IRON, 2)
    tint(cv, outer & (cv.XX < cx - r * 0.3) & (cv.YY < cy), IRON[4])
    ring = ell(cv, cx, cy, r - 1, r - 1)
    tint(cv, ring, rim[3])
    tint(cv, ring & (cv.XX > cx + r * 0.3), rim[2])
    inner = ell(cv, cx, cy, r - 2.6, r - 2.6)
    tint(cv, inner, mat[0])
    for k in range(spokes):
        a = math.pi * k / spokes * 2 + 0.3
        for t in np.linspace(1.4, r - 2.0, int(r * 2)):
            px(cv, cx + math.cos(a) * t, cy + math.sin(a) * t, rim[3] if math.cos(a) < 0 else rim[2])
    tint(cv, ell(cv, cx, cy, 1.8, 1.8), hub[3])
    px(cv, cx - 1, cy - 1, hub[4])
    return outer


def pot(cv, cx, top, bottom, rx, mat, soil=True):
    """A round pot, lit left, a rim, earth in it."""
    D.cylinder(cv, cx, top, bottom, rx, rx * 0.3, mat, top_mat=SOIL if soil else None, rim=not soil)
    rim = rect(cv, cx - rx - 1, top, cx + rx + 1, top + 3)
    K.base(cv, rim, mat, 3)
    tint(cv, rim & (cv.YY < top + 1), mat[4])
    tint(cv, rim & (cv.XX >= cx + rx - 1), mat[2])
    if soil:
        tint(cv, ell(cv, cx, top, rx, 1.2), SOIL[1])


def leafy(cv, cx, cy, rx, ry, seed=0, n=6):
    """A leafy clump: overlapping lit lumps with a few bright leaf tips."""
    rnd = random.Random(seed)
    for k in range(n):
        a = math.tau * k / n + rnd.random() * 0.4
        x = cx + math.cos(a) * rx * 0.5
        y = cy + math.sin(a) * ry * 0.45
        D.bump(cv, x, y, rx * 0.55, ry * 0.55, LEAF)
    D.bump(cv, cx - 1, cy - 1, rx * 0.6, ry * 0.6, LEAF)
    for _ in range(6):
        x, y = cx + rnd.uniform(-rx * 0.8, rx * 0.6), cy + rnd.uniform(-ry * 0.8, ry * 0.3)
        if cv.rgba[int(y), int(x), 3] >= 200:
            px(cv, x, y, LEAF[4])
            px(cv, x + 1, y + 1, LEAF[2])


# ------------------------------------------------------------------ wood and village

def crate(cv):
    D.shadow(cv, 18)
    O.block(cv, 13, 45, 28, 7, 26, 5, WOOD, kind="wood", seed=6)
    f = K.front(cv, 13, 45, 35, 61)
    # Corner boards and a diagonal brace, nailed.
    for x0 in (13, 41):
        b = rect(cv, x0, 35, x0 + 4, 61)
        tint(cv, b, WOOD[3] if x0 < 30 else WOOD[2])
        tint(cv, b & (cv.XX < x0 + 1), WOOD[4])
        tint(cv, b & (cv.XX >= x0 + 3), WOOD[1])
    for k in range(24):
        x, y = 17 + k, 58 - k * 0.92
        px(cv, x, y - 1, WOOD[4])
        px(cv, x, y, WOOD[3])
        px(cv, x, y + 1, WOOD[3])
        px(cv, x, y + 2, WOOD[1])
    hline(cv, 13, 45, 35, WOOD[4])
    hstrap = rect(cv, 13, 35, 45, 38) & f
    tint(cv, hstrap, WOOD[3])
    hline(cv, 13, 45, 37, WOOD[1])
    for x in (15, 43):
        for y in (36, 59):
            px(cv, x, y, IRON[4])
    # The lid boards on top, a stencilled mark on the side.
    tp = K.top(cv, 13, 45, 35, 5, 7)
    for k in range(3):
        tint(cv, tp & (np.abs(cv.YY - 0.5 - (30 + k * 2)) < 0.5), WOOD[2])


def barrel(cv):
    D.shadow(cv, 15)
    # A bellied body: wider at the middle, staves curving with it.
    body = polym(cv, [(19, 29), (17, 36), (16, 43), (17, 50), (19, 57), (45, 57), (47, 50), (48, 43), (47, 36), (45, 29)])
    body |= ell(cv, CX, 57, 13, 3.6)
    D.separate(cv, body, WOOD[0])
    u = (cv.XX - CX) / 16
    t = np.where(u < -0.7, 3, np.where(u < -0.35, 4, np.where(u < 0.25, 3, np.where(u < 0.65, 2, 1))))
    cv.shaded(body, t.astype(int), WOOD.r, WOOD.out)
    for x in (23, 28, 33, 38, 42):
        k = (x - CX) / 16
        for y in range(30, 59):
            bow = (1 - ((y - 43) / 15) ** 2) * k * 2.2
            if body[y, int(x + bow)]:
                px(cv, x + bow, y, WOOD[1])
    # Two iron hoops, rivets.
    for hy in (33, 52):
        band = body & (np.abs(cv.YY - 0.5 - hy - 1.6 * np.sqrt(np.clip(1 - u * u, 0, 1))) < 1.2)
        tb = np.where(u < -0.3, 3, np.where(u < 0.4, 2, 1))
        cv.rgba[band] = np.array(IRON.r)[tb[band]]
        px(cv, 22, hy + 1, IRON[4])
        px(cv, 41, hy + 1, IRON[4])
    # The lid: boards, a lit rim, the bung.
    lid = ell(cv, CX, 29, 13, 3.6)
    K.base(cv, lid, WOOD, 3, sep=False)
    tint(cv, lid & ~ell(cv, CX, 29, 11.6, 2.6), WOOD[2])
    tint(cv, lid & ~ell(cv, CX, 29, 11.6, 2.6) & (cv.XX < 28) & (cv.YY < 29), WOOD[4])
    for x in (27, 32, 37):
        tint(cv, ell(cv, CX, 29, 11.6, 2.6) & (np.abs(cv.XX - x - 0.5) < 0.5), WOOD[2])
    px(cv, 34, 29, DARKWOOD[1])
    px(cv, 35, 29, DARKWOOD[1])
    px(cv, 34, 28, DARKWOOD[3])


def table(cv):
    D.shadow(cv, 20)
    for x in (13, 47):
        O._leg(cv, x + 2, 36, 56)
    O.rail(cv, 16, 49, 50, 3, WOOD, seed=4)
    for x in (13, 46):
        O._leg(cv, x, 38, 61, w=4)
    O.slab(cv, 10, 51, 28, 8, 4, 3, WOOD, boards=3, seed=6)
    # A clay cup and a loaf on the top.
    D.bump(cv, 22, 32, 4.4, 2.4, D.Mat("6a4220", "8e5a2c", "b07a3a", "cc9a52", "e8bc72", out="44290f"))
    tint(cv, ell(cv, 21, 31, 2, 0.8), D.C("f0d090"))
    D.cylinder(cv, 38, 30, 34, 2.2, 1, CLAY)


def shelf(cv):
    D.shadow(cv, 21)
    O.block(cv, 11, 50, 6, 4, 54, 3, WOOD, kind="wood", seed=14)
    inner = rect(cv, 14, 13, 47, 58)
    tint(cv, inner, DARKWOOD[1])
    tint(cv, inner & (cv.XX < 15), DARKWOOD[0])
    rnd = random.Random(14)
    colours = [RED, BLUE, GREEN, GOLD, PURPLE, CLOTH]
    for y in (13, 28, 43):
        x = 14
        while x < 46:
            w = rnd.choice((2, 3, 3, 4))
            if rnd.random() < 0.12:
                x += 3
                continue
            h = rnd.randrange(9, 13)
            m = rnd.choice(colours)
            lean = rnd.random() < 0.1
            b = rect(cv, x, y + 13 - h, min(x + w, 47), y + 13)
            K.base(cv, b, m, 2, sep=False)
            vline(cv, x, y + 13 - h, y + 13, m[3])
            hline(cv, x, min(x + w, 47), y + 15 - h, m[4])
            hline(cv, x, min(x + w, 47), y + 10, GOLD[2] if m is not GOLD else m[1])
            _ = lean
            x += w
        sh = rect(cv, 13, y + 13, 48, y + 15)
        K.base(cv, sh, WOOD, 3, sep=False)
        hline(cv, 13, 48, y + 13, WOOD[4])
        hline(cv, 13, 48, y + 14, WOOD[1])


def cupboard(cv):
    D.shadow(cv, 20)
    O.block(cv, 12, 49, 8, 5, 48, 3, WOOD, kind="plain")
    for x0 in (15, 31):
        d = rect(cv, x0, 16, x0 + 15, 53)
        tint(cv, d, WOOD[3])
        tint(cv, d & (cv.XX < x0 + 1), WOOD[4])
        tint(cv, d & (cv.XX >= x0 + 14), WOOD[1])
        tint(cv, d & (cv.YY >= 52), WOOD[1])
        panel = rect(cv, x0 + 3, 19, x0 + 12, 50)
        K.planks(cv, panel, WOOD, n=2, vertical=True, tone=2, seed=x0, knots=0)
        tint(cv, panel & (cv.YY < 20), WOOD[1])
    for x in (28, 34):
        px(cv, x, 34, GOLD[4])
        px(cv, x, 35, GOLD[2])
    # Cornice and plinth.
    tint(cv, rect(cv, 12, 13, 49, 14), WOOD[4])
    tint(cv, rect(cv, 12, 55, 49, 57), WOOD[1])


def signpost(cv):
    D.shadow(cv, 8)
    K.round_post(cv, CX, 20, 62, 5, WOOD, seed=3)
    for (y, x0, x1, point) in ((25, 14, 48, 1), (35, 16, 46, -1)):
        if point > 0:
            pts = [(x0, y), (x1 - 4, y), (x1, y + 3.5), (x1 - 4, y + 7), (x0, y + 7)]
        else:
            pts = [(x0 + 4, y), (x1, y), (x1, y + 7), (x0 + 4, y + 7), (x0, y + 3.5)]
        m = polym(cv, pts)
        K.planks(cv, m, PALEWOOD, n=1, tone=3, seed=y, knots=0)
        tint(cv, m & (cv.YY >= y + 6), PALEWOOD[1])
        # Painted letters, and a nail.
        for k in range(4):
            hline(cv, x0 + 7 + k * 6, x0 + 10 + k * 6, y + 3, DARKWOOD[2])
            px(cv, x0 + 8 + k * 6, y + 4, DARKWOOD[2])
        px(cv, 32, y + 3, IRON[4])


def well(cv):
    D.shadow(cv, 21)
    ring = D.cylinder(cv, CX, 41, 56, 19, 6.5, STONE, open_top=True)
    # Stones round the ring, water deep in it.
    tint(cv, ell(cv, CX, 41.6, 15.6, 4.2), WATER[1])
    tint(cv, ell(cv, CX, 42.6, 13, 3), WATER[0])
    tint(cv, ell(cv, 27, 41, 4, 1.0), WATER[3])
    rnd = random.Random(8)
    for y in (46, 51, 56):
        off = (y // 5) % 2 * 4
        for x in range(14 + off, 51, 8):
            u = (x - CX) / 19
            yy = y + 6.5 * math.sqrt(max(0, 1 - u * u)) * 0.4
            vline(cv, x, yy - 4, yy, STONE[1])
            px(cv, x + 1, yy - 4, STONE[4] if x < CX else STONE[3])
        u = np.clip((cv.XX - CX) / 19, -1, 1)
        band = ring & (np.abs(cv.YY - 0.5 - (y + 6.5 * np.sqrt(1 - u * u) * 0.4)) < 0.5) & (cv.YY > 42)
        tint(cv, band, STONE[1])
    _ = rnd
    D.bump(cv, 47, 54, 3, 1.8, MOSS, sep=False)
    # Posts, a windlass with rope and bucket, a little tiled roof.
    for x in (14, 50):
        K.round_post(cv, x, 15, 46, 4, WOOD, cap=False, seed=x)
    O.rail(cv, 16, 48, 21, 3, WOOD, seed=2)
    vline(cv, 32, 24, 33, CLOTH[2])
    D.cylinder(cv, CX, 33, 37, 2.6, 1, WOOD, hoops=(35,), hoop_mat=IRON)
    roof = polym(cv, [(8, 18), (32, 5), (56, 18), (52, 20), (12, 20)])
    K.base(cv, roof, ROOF, 2)
    for k in range(5):
        y = 8 + k * 3
        tint(cv, roof & (cv.YY >= y) & (cv.YY < y + 1), ROOF[1])
        tint(cv, roof & (cv.YY >= y + 1) & (cv.YY < y + 2), ROOF[3])
    tint(cv, roof & (cv.XX < 32) & (cv.YY < 10), ROOF[4])
    tint(cv, roof & (cv.YY >= 19), ROOF[0])


def plant_pot(cv):
    D.shadow(cv, 12)
    leafy(cv, CX, 34, 15, 13, seed=15, n=6)
    pot(cv, CX, 44, 58, 11, CLAY)
    hline(cv, 22, 42, 52, CLAY[1])
    for x in (24, 30, 36):
        px(cv, x, 49, CLAY[4])


def flower_bed(cv):
    D.shadow(cv, 21, ry=2)
    O.block(cv, 10, 51, 42, 8, 9, 3, WOOD, kind="wood", seed=45)
    tp = K.top(cv, 12, 49, 50, 3, 6)
    K.base(cv, tp, SOIL, 2, sep=False)
    rnd = random.Random(45)
    for x in range(14, 52, 5):
        D.bump(cv, x + 1, 44 + rnd.randrange(-1, 2), 3, 2.6, LEAF, sep=False)
    for i, x in enumerate(range(14, 52, 5)):
        m = [RED, GOLD, PURPLE, CLOTH][i % 4]
        y = 41 + rnd.randrange(-2, 2)
        D.bump(cv, x, y, 2.0, 1.8, m, sep=False)
        px(cv, x, y, GOLD[4] if m is not GOLD else m[4])
        px(cv, x - 1, y - 1, m[4])


def hay_bale(cv):
    D.shadow(cv, 20)
    tp = K.top(cv, 12, 47, 39, 5, 9)
    K.base(cv, tp, STRAW, 3)
    f = K.front(cv, 12, 47, 39, 61)
    K.base(cv, f, STRAW, 2)
    sd = K.side(cv, 47, 39, 61, 5, 9)
    K.base(cv, sd, STRAW, 1)
    rnd = random.Random(44)
    # Straw in short strokes along the bale, lit above, shaded below.
    for _ in range(60):
        x, y = rnd.randrange(12, 52), rnd.randrange(30, 61)
        n = rnd.randrange(2, 5)
        for k in range(n):
            xx = x + k
            if cv.rgba[y, xx, 3] < 200:
                continue
            if tp[y, xx]:
                c = STRAW[4] if rnd.random() < 0.6 else STRAW[2]
            elif sd[y, xx]:
                c = STRAW[0]
            else:
                c = STRAW[3] if y < 46 else STRAW[1]
            px(cv, xx, y, c)
    for y in (42, 50, 57):
        px(cv, 11, y, STRAW[3])
        px(cv, 10, y + 1, STRAW[2])
    # Two bands of twine round it.
    for x in (21, 37):
        tint(cv, f & rect(cv, x, 39, x + 2, 61), WOOD[2])
        tint(cv, f & rect(cv, x, 39, x + 1, 61), WOOD[3])
        tint(cv, tp & (cv.XX >= x + (39 - cv.YY) * 5 / 9) & (cv.XX < x + 2 + (39 - cv.YY) * 5 / 9), WOOD[3])


def stall(cv):
    D.shadow(cv, 26)
    for x in (8, 54):
        K.round_post(cv, x + 1, 12, 61, 4, WOOD, cap=False, seed=x)
    O.block(cv, 6, 56, 34, 6, 21, 2, WOOD, kind="wood", seed=11)
    # Goods on the counter: apples, bread, cabbages, a jar.
    rnd = random.Random(11)
    for k, x in enumerate(range(10, 54, 6)):
        m = [RED, GOLD, GREEN, CLAY][k % 4]
        D.bump(cv, x + 2, 36 + rnd.random(), 2.8, 2.4, m, sep=False)
        px(cv, x + 1, 35, m[4])
    awning = polym(cv, [(2, 22), (8, 8), (56, 8), (62, 22)])
    K.base(cv, awning, CLOTH, 4)
    for k in range(8):
        x0 = 2 + k * 7.5
        stripe = awning & (cv.XX >= x0 + (22 - cv.YY) * 0.3) & (cv.XX < x0 + 3.75 + (22 - cv.YY) * 0.3)
        tint(cv, stripe, RED[2])
    tint(cv, awning & (cv.YY < 10), CLOTH[3])
    for k in range(9):
        x = 2 + k * 7.5
        sc = ell(cv, x + 3.7, 22, 3.8, 2.4) & (cv.YY >= 21)
        K.base(cv, sc, RED if k % 2 == 0 else CLOTH, 2 if k % 2 == 0 else 3, sep=False)
    hline(cv, 8, 56, 8, CLOTH[4])


def tent(cv):
    D.shadow(cv, 30)
    body = polym(cv, [(2, 61), (32, 6), (62, 61)])
    K.base(cv, body, CLOTH, 3)
    # Canvas panels sag between seams; the right flank in shade.
    for x in (12, 22, 42, 52):
        tint(cv, body & (np.abs(cv.XX - 0.5 - (32 + (x - 32) * (cv.YY - 6) / 55)) < 0.5), CLOTH[2])
    tint(cv, body & (cv.XX > 32 + (cv.YY - 6) * 0.05), CLOTH[2])
    tint(cv, polym(cv, [(46, 61), (32, 6), (62, 61)]) & body, CLOTH[1])
    tint(cv, body & (cv.XX < 8 + (61 - cv.YY) * 0.5) & (cv.XX < 32), CLOTH[4])
    door = polym(cv, [(22, 61), (32, 30), (42, 61)])
    K.base(cv, door, DARKWOOD, 0, sep=False)
    tint(cv, door & (cv.YY > 56), DARKWOOD[1])
    flap = polym(cv, [(22, 61), (32, 30), (27, 61)])
    K.cloth(cv, flap, CLOTH, folds=1, tone=3)
    tint(cv, rect(cv, 22, 46, 28, 48) & flap, RED[2])
    for k in range(10):
        px(cv, 32, 7 + k * 2.4, CLOTH[1])
    K.round_post(cv, 32, 1, 9, 2, WOOD, cap=False)
    # Guy ropes to pegs.
    for x0, x1 in ((10, 4), (54, 60)):
        for k in range(12):
            px(cv, x0 + (x1 - x0) * k / 11, 44 + k * 1.2, CLOTH[0])
    for x in (4, 60):
        K.round_post(cv, x, 56, 61, 2, WOOD, cap=False)


def cage(cv):
    D.shadow(cv, 16)
    O.block(cv, 14, 47, 51, 3, 7, 3, DARKWOOD, kind="wood", seed=19)
    dome = ell(cv, 30.5, 22, 15, 11) & (cv.YY < 22)
    K.base(cv, dome, IRON, 2)
    tint(cv, dome & (cv.XX < 24), IRON[3])
    tint(cv, dome & ~ell(cv, 30.5, 23, 13, 9.5), IRON[3])
    tint(cv, dome & ~ell(cv, 30.5, 23, 13, 9.5) & (cv.XX < 26), IRON[4])
    inner = ell(cv, 30.5, 23, 13, 9.5) & (cv.YY < 22)
    cv.rgba[inner] = 0
    for x in range(17, 46, 4):
        top = 14 if abs(x - 30) < 9 else 17
        vline(cv, x, top, 54, IRON[3] if x < 30 else IRON[2])
        vline(cv, x + 1, top, 54, IRON[1])
        for y in range(top, 54):
            cv.out[y, x] = IRON.out
            cv.out[y, x + 1] = IRON.out
    for y in (22, 38):
        K.hstrap(cv, 16, 47, y, 2, IRON, rivets=4)
    # The latch, a ring on top.
    D.bump(cv, 30.5, 9, 2.5, 2.5, IRON)
    tint(cv, ell(cv, 30.5, 9, 1.0, 1.0), IRON[0])
    K.base(cv, rect(cv, 38, 29, 42, 33), GOLD, 3, sep=False)


def scarecrow(cv):
    D.shadow(cv, 10)
    K.round_post(cv, CX, 20, 62, 4, WOOD, cap=False, seed=2)
    O.rail(cv, 12, 52, 26, 3, WOOD, seed=3)
    body = polym(cv, [(24, 26), (40, 26), (42, 46), (38, 44), (34, 47), (30, 44), (26, 47), (22, 46)])
    K.cloth(cv, body, GREEN, folds=2, tone=2)
    # A patch, a rope belt, straw at the cuffs and hem.
    p = rect(cv, 34, 31, 38, 35)
    tint(cv, p, RED[2])
    tint(cv, p & (cv.XX < 35), RED[3])
    O.rope(cv, 23, 41, 38)
    for x in (14, 50):
        D.bump(cv, x, 28, 3, 3, STRAW)
        px(cv, x - 3 if x < 30 else x + 3, 29, STRAW[3])
    for x in (24, 28, 33, 37, 40):
        vline(cv, x, 46, 50, STRAW[3])
        px(cv, x, 50, STRAW[1])
    D.bump(cv, CX, 18, 6, 6, SACK)
    for x in (29, 34):
        px(cv, x, 18, DARKWOOD[0])
        px(cv, x, 17, DARKWOOD[1])
    for x in range(29, 36):
        px(cv, x, 21 + (x % 2), DARKWOOD[1])
    hat = polym(cv, [(20, 14), (44, 14), (38, 11), (36, 4), (28, 4), (26, 11)])
    K.base(cv, hat, STRAW, 3)
    tint(cv, hat & (cv.XX < 29), STRAW[4])
    tint(cv, hat & (cv.XX > 37), STRAW[2])
    hline(cv, 20, 44, 14, STRAW[1])
    hline(cv, 27, 37, 10, RED[2])
    hline(cv, 27, 37, 9, RED[3])


def cart(cv):
    D.shadow(cv, 22)
    O.block(cv, 12, 49, 27, 6, 18, 3, WOOD, kind="wood", seed=33)
    # Load: a sack, a cabbage heap, a jar, peeking over the sides.
    for k, (x, m) in enumerate(((18, SACK), (26, GREEN), (34, STRAW), (42, CLAY))):
        D.bump(cv, x, 30, 4.2, 3.4, m, sep=False)
        px(cv, x - 2, 28, m[4])
    tint(cv, rect(cv, 12, 33, 49, 34), WOOD[4])
    for cx in (19, 43):
        wheel(cv, cx, 53, 7.5)
    shaft = rect(cv, 49, 43, 58, 46)
    K.base(cv, shaft, WOOD, 2)
    hline(cv, 49, 58, 43, WOOD[4])


def weapon_rack(cv):
    D.shadow(cv, 20)
    for x in (12, 50):
        K.round_post(cv, x + 1, 14, 62, 4, WOOD, seed=x)
    for y in (20, 50):
        O.rail(cv, 12, 52, y, 3, WOOD, seed=y)
    # A sword, a spear and an axe leaning in it.
    blade = rect(cv, 21, 10, 24, 40)
    K.base(cv, blade, IRON, 3)
    tint(cv, blade & (cv.XX < 22), IRON[4])
    tint(cv, blade & (cv.XX >= 23), IRON[2])
    px(cv, 22, 9, IRON[4])
    g = rect(cv, 18, 40, 27, 42)
    K.base(cv, g, GOLD, 3)
    hline(cv, 18, 27, 40, GOLD[4])
    gr = rect(cv, 21, 42, 24, 50)
    K.base(cv, gr, D.DARKWOOD, 2)
    for y in (43, 45, 47):
        hline(cv, 21, 24, y, CLOTH[2])
    D.bump(cv, 22.5, 51, 1.8, 1.6, GOLD)
    sp = rect(cv, 31, 9, 33, 60)
    K.base(cv, sp, WOOD, 2)
    tint(cv, sp & (cv.XX < 32), WOOD[3])
    head = polym(cv, [(29, 12), (32, 2), (35, 12), (32, 14)])
    K.base(cv, head, IRON, 3)
    tint(cv, head & (cv.XX < 32), IRON[4])
    O.rope(cv, 30, 35, 13)
    ah = rect(cv, 42, 16, 44, 60)
    K.base(cv, ah, WOOD, 2)
    tint(cv, ah & (cv.XX < 43), WOOD[3])
    axe = polym(cv, [(44, 16), (49, 12), (51, 18), (51, 25), (44, 22)])
    K.base(cv, axe, IRON, 2)
    tint(cv, axe & (cv.XX >= 50), IRON[4])
    tint(cv, axe & (cv.XX < 46), IRON[1])


def trophy_stand(cv):
    D.shadow(cv, 12)
    O.block(cv, 21, 41, 52, 3, 6, 2, DARKWOOD, kind="wood", seed=40)
    K.round_post(cv, CX, 22, 54, 4, WOOD, cap=False, seed=40)
    for sd in (-1, 1):
        path = D.bezier([(CX + sd * 6, 14), (CX + sd * 14, 12), (CX + sd * 18, 4)], 20)
        D.tube(cv, path, 4, 1.5, BONE.r, BONE.out)
        for k, (x, y) in enumerate(path[2:14:4]):
            px(cv, x, y + 1, BONE[1])
    D.bump(cv, CX, 15, 7, 6, BONE)
    jaw = rect(cv, 28, 19, 37, 24)
    K.base(cv, jaw, BONE, 2)
    tint(cv, jaw & (cv.XX < 29), BONE[3])
    for x in (28, 34):
        tint(cv, ell(cv, x + 1.5, 15.5, 1.8, 1.6), BONE[0])
    tint(cv, rect(cv, 31, 19, 33, 21), BONE[0])
    for x in (29, 31, 33, 35):
        px(cv, x, 23, BONE[0])
    px(cv, 29, 11, BONE[4])
    # A brass plate on the plinth.
    K.base(cv, rect(cv, 27, 55, 36, 57), GOLD, 3, sep=False)


def furnace(cv):
    D.shadow(cv, 20)
    O.block(cv, 12, 49, 22, 6, 39, 3, STONE, seed=39, course=6, brick=9)
    hole = polym(cv, [(23, 60), (23, 47), (30.5, 42), (38, 47), (38, 60)])
    arch = polym(cv, [(21, 60), (21, 46), (30.5, 40), (40, 46), (40, 60)]) & ~hole
    K.base(cv, arch, PALESTONE, 3, sep=False)
    tint(cv, arch & (cv.XX < 23), PALESTONE[4])
    tint(cv, arch & (cv.XX > 38), PALESTONE[2])
    cv.rgba[hole] = DARKSTONE[0]
    tint(cv, hole & (cv.YY > 54), D.C("6a2410"))
    for x, y in ((27, 57), (31, 56), (35, 58), (29, 59)):
        px(cv, x, y, EMBER)
    tint(cv, ell(cv, 30.5, 22, 8, 2.4) & rect(cv, 12, 18, 52, 26), DARKSTONE[0])
    # Chimney pipe and a pair of bellows.
    D.cylinder(cv, 43, 6, 22, 4, 1.4, STONE, hoops=(10, 16), hoop_mat=IRON)
    tint(cv, ell(cv, 43, 6, 2.6, 0.8), DARKSTONE[0])
    K.base(cv, rect(cv, 6, 50, 12, 54), WOOD, 2)
    bel = polym(cv, [(2, 44), (10, 46), (10, 58), (2, 54)])
    K.base(cv, bel, FUR, 2)
    tint(cv, bel & (cv.XX < 4), FUR[3])
    for y in (48, 51, 54):
        tint(cv, bel & (cv.YY >= y) & (cv.YY < y + 1), FUR[1])


def anvil(cv):
    D.shadow(cv, 16)
    # A stump with rings, the anvil on it, a hammer leaning.
    D.cylinder(cv, CX, 46, 58, 10, 3.4, WOOD, top_mat=PALEWOOD)
    for x in (25, 30, 36, 40):
        vline(cv, x, 49, 58, WOOD[1])
    waist = rect(cv, 26, 37, 38, 46)
    K.base(cv, waist, IRON, 2)
    tint(cv, waist & (cv.XX < 28), IRON[3])
    tint(cv, waist & (cv.XX >= 36), IRON[1])
    foot = rect(cv, 22, 43, 42, 47)
    K.base(cv, foot, IRON, 2)
    hline(cv, 22, 42, 43, IRON[3])
    face = polym(cv, [(11, 31), (21, 29), (49, 29), (49, 37), (24, 37), (16, 34)])
    K.base(cv, face, IRON, 2)
    tint(cv, face & (cv.YY < 31), IRON[4])
    tint(cv, face & (cv.YY >= 31) & (cv.YY < 32), IRON[3])
    tint(cv, face & (cv.YY >= 35), IRON[1])
    px(cv, 44, 30, IRON[0])
    px(cv, 40, 30, IRON[0])
    h = rect(cv, 46, 38, 48, 52)
    K.base(cv, h, WOOD, 3)
    hd = rect(cv, 44, 35, 51, 39)
    K.base(cv, hd, IRON, 2)
    hline(cv, 44, 51, 35, IRON[4])


def statue(cv):
    D.shadow(cv, 16)
    O.block(cv, 15, 46, 48, 4, 9, 3, STONE, seed=2, course=5, brick=10, moss=MOSS)
    # A robed warden resting both hands on a sword held point down.
    robe = polym(cv, [(21, 49), (24, 27), (28, 24), (36, 24), (40, 27), (43, 49)])
    K.cloth(cv, robe, PALESTONE, folds=2, tone=2, phase=0.25, hem=False)
    tint(cv, robe & (cv.YY >= 47), PALESTONE[1])
    blade = rect(cv, 31, 33, 33, 48)
    K.base(cv, blade, PALESTONE, 4, sep=False)
    vline(cv, 32, 33, 48, PALESTONE[2])
    K.base(cv, rect(cv, 27, 31, 37, 33), PALESTONE, 3)
    hline(cv, 27, 37, 31, PALESTONE[4])
    D.bump(cv, CX, 29, 4, 2.4, PALESTONE)
    # Hooded head bowed, the face in the hood's shadow.
    hood = polym(cv, [(24, 26), (25, 15), (28, 9), (32, 7), (36, 9), (39, 15), (40, 26)])
    K.cloth(cv, hood, PALESTONE, folds=1, tone=2, phase=0.3, hem=False)
    tint(cv, hood & (cv.XX < 27), PALESTONE[4])
    face = polym(cv, [(28.5, 23), (28.5, 15), (32, 12), (36, 15), (36, 23)])
    tint(cv, face, PALESTONE[1])
    tint(cv, face & (cv.YY >= 19) & (cv.XX >= 30) & (cv.XX < 35), PALESTONE[2])
    px(cv, 32, 20, PALESTONE[3])
    tint(cv, face & (cv.YY < 15), PALESTONE[0])
    px(cv, 38, 26, PALESTONE[1])
    for x, y in ((24, 48), (39, 47)):
        D.bump(cv, x, y, 2.2, 1.4, MOSS, sep=False)


# ------------------------------------------------------------------ stone

def obelisk(cv):
    D.shadow(cv, 14)
    O.block(cv, 18, 43, 53, 3, 6, 3, STONE, kind="plain")
    monolith(cv, [(23, 54), (26, 12), (31.5, 3), (37, 12), (40, 54)], DARKSTONE, seed=21, moss=False, strata=1)
    for y in range(16, 50, 7):
        r = rect(cv, 30, y, 34, y + 3)
        tint(cv, r, GLOW[3])
        px(cv, 30, y, GLOW[4])
        tint(cv, r & (cv.XX >= 33), GLOW[2])


def gravestone(cv):
    D.shadow(cv, 14)
    mound = ell(cv, CX, 60, 18, 4) & (cv.YY < 62)
    K.base(cv, mound, D.Mat("2e2418", "44362a", "5a4836", "6e5c48", "86745c", out="1e180e"), 2)
    tint(cv, mound & (cv.YY < 58), SOIL[3])
    monolith(cv, [(20, 60), (20, 20), (24, 12), (32, 9), (40, 12), (44, 20), (44, 60)], STONE, seed=31, moss=True, strata=1)
    # An engraved cross and lines.
    cr = rect(cv, 31, 17, 33, 33) | rect(cv, 26, 22, 38, 24)
    tint(cv, cr, STONE[0])
    tint(cv, (rect(cv, 33, 17, 34, 33) | rect(cv, 26, 24, 38, 25)) & ~cr, STONE[3])
    for y in (38, 42):
        hline(cv, 26, 38, y, STONE[1])
    for x in (21, 27, 39, 45):
        px(cv, x, 57, MOSS[3])
        px(cv, x, 56, MOSS[4])


def waystone(cv, lit=False):
    D.shadow(cv, 15)
    O.block(cv, 15, 46, 51, 4, 7, 3, STONE, seed=29, course=4, brick=10)
    monolith(cv, [(20, 52), (21, 14), (26, 6), (38, 6), (43, 14), (44, 52)], STONE, seed=29, moss=True, strata=1)
    rune = [(32, 16), (32, 40), (26, 22), (38, 22), (27, 34), (37, 34)]
    for a, b in ((rune[0], rune[1]), (rune[2], rune[3]), (rune[4], rune[5])):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
        for k in range(n):
            x = a[0] + (b[0] - a[0]) * k / max(n - 1, 1)
            y = a[1] + (b[1] - a[1]) * k / max(n - 1, 1)
            px(cv, x, y, GLOW[4] if lit else STONE[0])
            px(cv, x + 1, y, GLOW[3] if lit else STONE[3])


def waystone_lit(cv):
    waystone(cv, lit=True)


def fountain(cv):
    D.shadow(cv, 21)
    basin = D.cylinder(cv, CX, 44, 56, 21, 6, STONE, open_top=True)
    for x in range(14, 52, 7):
        u = (x - CX) / 21
        yy = 44 + 6 * math.sqrt(max(0, 1 - u * u))
        vline(cv, x, yy + 1, yy + 8, STONE[1])
        px(cv, x + 1, yy + 1, STONE[4] if x < CX else STONE[3])
    _ = basin
    tint(cv, ell(cv, CX, 44.6, 17.6, 3.8), WATER[2])
    tint(cv, ell(cv, CX, 45.4, 15, 2.6), WATER[1])
    tint(cv, ell(cv, 25, 44, 5, 1.0), WATER[4])
    for x in (36, 41):
        px(cv, x, 45, WATER[3])
    D.cylinder(cv, CX, 30, 44, 3, 1.2, STONE)
    D.cylinder(cv, CX, 28, 32, 10, 3, STONE, open_top=True)
    tint(cv, ell(cv, CX, 28.5, 7.6, 1.8), WATER[3])
    D.cylinder(cv, CX, 20, 28, 1.6, 0.8, STONE)
    for dx, dy in ((-1, -3), (0, -4), (1, -3), (-2, -1), (2, -1), (-3, 1), (3, 1)):
        px(cv, CX + dx, 20 + dy, WATER[4])
    for x in (20, 23, 41, 44):
        vline(cv, x, 32 + (x % 3), 38 + (x % 4), WATER[3])
    D.bump(cv, 46, 53, 2.6, 1.6, MOSS, sep=False)


def rubble(cv):
    rnd = random.Random(1)
    for x, y, w, h in ((22, 30, 9, 5), (40, 34, 7, 5), (16, 44, 6, 4), (32, 46, 8, 5), (46, 46, 5, 4)):
        O.block(cv, x - w, x + w - 2, y - h, 3, h * 2 - 3, 2, STONE, kind="plain")
        px(cv, x - w, y - h + 3, (0, 0, 0, 0))
        if rnd.random() < 0.6:
            hline(cv, x - w + 2, x + w - 4, y, STONE[1])
    for x, y in ((28, 40), (12, 36), (50, 28), (38, 52), (24, 54)):
        D.bump(cv, x, y, 2, 1.5, STONE, sep=False)
    D.bump(cv, 18, 34, 2.4, 1.4, MOSS, sep=False)


def floor(cv):
    # Fills its tile (10..53): four slabs, joints on the tile's own edges
    # only on two sides so neighbours share one joint.
    m = rect(cv, 10, 10, 54, 54)
    cv.fill(m, STONE[2], STONE.out)
    rnd = random.Random(4)
    for (x0, y0, x1, y1) in ((10, 10, 31, 31), (32, 10, 54, 31), (10, 32, 23, 54), (24, 32, 54, 54)):
        tone = 2 if rnd.random() < 0.6 else 3
        tint(cv, rect(cv, x0, y0, x1, y1), STONE[tone])
        hline(cv, x0, x1, y0, STONE[min(tone + 1, 4)])
        vline(cv, x0, y0, y1, STONE[min(tone + 1, 4)])
        vline(cv, x1 - 1, y0, y1, STONE[1])
        hline(cv, x0, x1, y1 - 1, STONE[1])
        # Worn patches, a crack, a chip.
        for _ in range(3):
            x, y = rnd.randint(x0 + 2, x1 - 6), rnd.randint(y0 + 2, y1 - 4)
            hline(cv, x, x + rnd.randint(2, 4), y, STONE[tone + (1 if tone < 3 else -1)])
        cx, cy = rnd.randint(x0 + 3, x1 - 6), rnd.randint(y0 + 3, y1 - 6)
        for k in range(4):
            px(cv, cx + k, cy + (k // 2), STONE[0])


def soil(cv):
    # Tilled earth filling its tile: four ridges, lit on top, clods.
    m = rect(cv, 10, 10, 54, 54)
    cv.fill(m, SOIL[1], SOIL.out)
    rnd = random.Random(25)
    for k, y in enumerate(range(10, 54, 11)):
        tint(cv, rect(cv, 10, y + 1, 54, y + 9), SOIL[2])
        tint(cv, rect(cv, 10, y + 1, 54, y + 3), SOIL[3])
        tint(cv, rect(cv, 10, y + 1, 54, y + 2), SOIL[4])
        tint(cv, rect(cv, 10, y + 9, 54, y + 11), SOIL[1])
        tint(cv, rect(cv, 10, y + 10, 54, y + 11), SOIL[0])
        for x in range(12 + k * 3, 52, 7):
            px(cv, x, y + 5 + rnd.randint(-1, 1), SOIL[1])
            px(cv, x + 1, y + 4 + rnd.randint(-1, 1), SOIL[3])
        for _ in range(3):
            x = rnd.randint(12, 51)
            px(cv, x, y + 3, SOIL[4])


def spike_trap(cv):
    O.block(cv, 10, 52, 20, 18, 4, 2, IRON, kind="plain")
    tp = K.top(cv, 10, 52, 38, 2, 18)
    tint(cv, tp, IRON[1])
    tint(cv, tp & (cv.YY >= 37), IRON[3])
    # Holes in rows, spikes rising out of them.
    for y in (25, 32):
        for x in range(15 + (y == 32) * 4, 50, 8):
            tint(cv, ell(cv, x + 0.5, y + 4.5, 2.4, 1.0), IRON[0])
            m = polym(cv, [(x - 2, y + 4.5), (x + 0.5, y - 4), (x + 3, y + 4.5)])
            K.base(cv, m, IRON, 3, sep=False)
            tint(cv, m & (cv.XX < x), IRON[4])
            tint(cv, m & (cv.XX >= x + 1.5), IRON[2])
    for x in (12, 50):
        px(cv, x, 21, IRON[4])
        px(cv, x, 39, IRON[4])


def bone_pile(cv):
    for (a, b) in (((14, 40), (34, 34)), ((28, 44), (50, 40)), ((18, 30), (36, 42))):
        path = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, 20)]
        D.tube(cv, path, 2.6, 2.6, BONE.r, BONE.out)
        for e in (a, b):
            D.bump(cv, e[0] - 1, e[1] - 1, 2.0, 1.8, BONE, sep=False)
            D.bump(cv, e[0] + 1, e[1] + 1, 2.0, 1.8, BONE, sep=False)
    # A rib cage, a skull.
    for k in range(4):
        D.tube(cv, D.bezier([(16 + k * 4, 50), (14 + k * 4, 46), (18 + k * 4, 44)], 8), 1.2, 1.0, BONE.r, BONE.out)
    D.bump(cv, 40, 28, 7, 6, BONE)
    jaw = rect(cv, 36, 32, 44, 36)
    K.base(cv, jaw, BONE, 2)
    tint(cv, jaw & (cv.XX < 37), BONE[3])
    for x in (37, 42):
        tint(cv, ell(cv, x + 1, 28.5, 1.6, 1.6), BONE[0])
    px(cv, 40, 31, BONE[0])
    for x in (38, 40, 42):
        px(cv, x, 34, BONE[0])
    px(cv, 37, 24, BONE[4])
    px(cv, 38, 23, BONE[4])


def rug(cv):
    m = rect(cv, 10, 26, 54, 38)
    cv.fill(m, RED[2], RED.out)
    tint(cv, rect(cv, 12, 28, 52, 36), RED[1])
    tint(cv, rect(cv, 13, 29, 51, 35), GOLD[2])
    tint(cv, rect(cv, 15, 30, 49, 34), RED[2])
    tint(cv, rect(cv, 15, 30, 49, 31), RED[3])
    tint(cv, polym(cv, [(25, 32), (32, 29.5), (39, 32), (32, 34.5)]), GOLD[3])
    tint(cv, polym(cv, [(29, 32), (32, 31), (35, 32), (32, 33)]), BLUE[3])
    for x in (18, 46):
        tint(cv, polym(cv, [(x - 2, 32), (x, 30.5), (x + 2, 32), (x, 33.5)]), GOLD[3])
    for x in range(11, 54, 2):
        px(cv, x, 26, RED[4])
        px(cv, x, 37, RED[1])
    for y in (26, 37):
        for x in range(10, 55, 2):
            px(cv, x, y + (-1 if y == 26 else 1), CLOTH[3])


# ------------------------------------------------------------------ the rootlings

def _rootling(cv, eye, hollow=False):
    r = 18 if hollow else 16
    D.shadow(cv, 21 if hollow else 20)
    for sd in (-1, 1):
        D.tube(cv, D.bezier([(CX + sd * (r - 4), 52), (CX + sd * (r + 1), 58), (CX + sd * (r + 4), 61)], 14), 5, 2, WOOD.r, WOOD.out)
    D.cylinder(cv, CX, 32 if hollow else 30, 58, r, 5, WOOD, top_mat=PALEWOOD)
    top = 32 if hollow else 30
    for k, rr in enumerate((3, 7, 11, 15) if hollow else (3, 7, 11)):
        ring = ell(cv, CX, top, rr, rr * 0.3) & ~ell(cv, CX, top, rr - 0.9, rr * 0.3 - 0.5)
        tint(cv, ring, PALEWOOD[1] if k % 2 else PALEWOOD[2])
    tint(cv, ell(cv, CX - r * 0.4, top - 1, r * 0.3, 0.8), PALEWOOD[4])
    # Furrowed bark down the stump; moss on its shaded side.
    rnd = random.Random(top + r)
    for x in range(CX - r + 4, CX + r - 2, 4):
        y0 = top + 5 + rnd.randint(0, 3)
        for y in range(y0, 58):
            px(cv, x + ((y // 5) % 2), y, WOOD[1])
    D.bump(cv, CX + r - 4, 54, 3.4, 2.4, MOSS, sep=False)
    if eye is not None:
        for x in (26, 38):
            hole = ell(cv, x, 43, 3.0, 3.0)
            tint(cv, hole, DARKWOOD[0])
            cv.rgba[ell(cv, x, 43.4, 1.8, 1.8)] = eye
            px(cv, x - 1, 42, (255, 255, 255, 255))
        hline(cv, 29, 36, 49, DARKWOOD[0])


def root_cutter(cv):
    _rootling(cv, D.C("9aff6a"))
    D.tube(cv, [(36 + k * 0.5, 30 - k) for k in range(15)], 2, 2, WOOD.r, WOOD.out)
    blade = polym(cv, [(40, 14), (48, 11), (49, 20), (42, 20)])
    K.base(cv, blade, IRON, 3)
    tint(cv, blade & (cv.XX >= 47), IRON[4])
    tint(cv, blade & (cv.XX < 42), IRON[2])


def root_delver(cv):
    _rootling(cv, D.C("ffb040"))
    D.tube(cv, [(26 + k * 0.6, 30 - k) for k in range(14)], 2, 2, WOOD.r, WOOD.out)
    D.tube(cv, D.bezier([(26, 16), (33, 14), (40, 18)], 12), 2.4, 1.4, IRON.r, IRON.out)
    D.bump(cv, 40, 28, 4, 3, COPPER)
    px(cv, 39, 27, COPPER[4])


def root_tender(cv):
    _rootling(cv, D.C("ff8ac8"))
    for x, m in ((25, PURPLE), (32, CLOTH), (39, GOLD)):
        vline(cv, x, 20, 30, LEAF[2])
        px(cv, x + 1, 25, LEAF[3])
        D.bump(cv, x, 18, 3, 3, m, sep=False)
        px(cv, x, 18, GOLD[4])
    can = rect(cv, 50, 48, 58, 58)
    K.base(cv, can, BLUE, 2)
    tint(cv, can & (cv.XX < 52), BLUE[3])
    hline(cv, 50, 58, 48, BLUE[4])
    D.tube(cv, [(58 + k * 0.5, 50 - k) for k in range(5)], 1.6, 1.6, BLUE.r, BLUE.out)


def root_hollow(cv):
    _rootling(cv, None, hollow=True)
    door = polym(cv, [(26, 59), (26, 47), (32, 42), (38, 47), (38, 59)])
    frame = polym(cv, [(24, 59), (24, 46), (32, 40), (40, 46), (40, 59)]) & ~door
    K.base(cv, frame, PALEWOOD, 2, sep=False)
    tint(cv, frame & (cv.XX < 26), PALEWOOD[3])
    cv.rgba[door] = DARKWOOD[0]
    tint(cv, door & (cv.YY > 55), DARKWOOD[1])
    tint(cv, door & (cv.YY < 50) & (cv.XX < 31), D.C("5a3418"))
    D.bump(cv, 44, 49, 1.6, 1.6, GOLD, sep=False)
    # A tiny round window.
    w = ell(cv, 22, 40, 2, 2)
    tint(cv, w, GOLD[3])
    px(cv, 21, 39, GOLD[4])


# ------------------------------------------------------------------ big

def ballista(cv):
    D.shadow(cv, 26)
    O.block(cv, 12, 50, 43, 4, 6, 2, WOOD, kind="wood", seed=24)
    for cx in (16, 46):
        wheel(cv, cx, 54, 7)
    K.round_post(cv, CX, 30, 46, 6, WOOD, cap=False, seed=24)
    stock = polym(cv, [(14, 34), (50, 22), (52, 26), (16, 38)])
    K.base(cv, stock, WOOD, 3)
    tint(cv, stock & (cv.YY < 22 + (50 - cv.XX) * 0.33 + 1.2), WOOD[4])
    tint(cv, stock & (cv.YY > 25 + (52 - cv.XX) * 0.33 + 1.5), WOOD[1])
    bow = D.bezier([(36, 6), (44, 22), (48, 42)], 30)
    D.tube(cv, bow, 3, 3, DARKWOOD.r, DARKWOOD.out)
    for k in range(36):
        px(cv, 36 + k * 0.1, 6 + k, CLOTH[4])
    D.tube(cv, [(18 + k, 34 - k * 0.33) for k in range(40)], 2, 2, PALEWOOD.r, PALEWOOD.out)
    head = polym(cv, [(56, 18), (62, 18), (58, 23)])
    K.base(cv, head, IRON, 3)
    px(cv, 57, 19, IRON[4])
    K.hstrap(cv, 26, 32, 29, 2, IRON)


# ------------------------------------------------------------------ group C: stone

def stone_planter(cv):
    D.shadow(cv, 21)
    O.block(cv, 10, 51, 40, 6, 21, 3, STONE, seed=48, course=7, brick=10, moss=MOSS)
    tint(cv, K.top(cv, 12, 49, 46, 3, 5), SOIL[2])
    leafy(cv, 30, 33, 21, 12, seed=48, n=7)
    for x, y in ((18, 40), (44, 41)):
        D.bump(cv, x, y, 3.4, 2.4, LEAF, sep=False)
    for x, y, m in ((22, 30, RED), (37, 27, GOLD), (30, 24, CLOTH)):
        D.bump(cv, x, y, 1.6, 1.4, m, sep=False)
        px(cv, x, y, GOLD[4])


def standing_stone(cv):
    D.shadow(cv, 15)
    monolith(cv, [(19, 61), (20, 24), (24, 10), (33, 6), (41, 11), (45, 26), (45, 61)], STONE, seed=49, strata=3)
    for x, y in ((22, 50), (25, 57), (40, 54)):
        D.bump(cv, x, y, 3, 2, MOSS, sep=False)


def menhir(cv):
    D.shadow(cv, 12)
    monolith(cv, [(22, 61), (23, 18), (27, 7), (35, 5), (40, 14), (42, 61)], PALESTONE, seed=76, strata=2)
    # A lichen patch and a carved spiral, half worn away.
    for k in range(10):
        a = k * 0.7
        r = 1 + k * 0.35
        px(cv, 31 + math.cos(a) * r, 30 + math.sin(a) * r, PALESTONE[0])
    for x, y in ((28, 44), (29, 45), (35, 20)):
        px(cv, x, y, D.C("a8b060"))


def carved_pillar(cv):
    D.shadow(cv, 15)
    O.block(cv, 16, 44, 51, 3, 8, 3, STONE, seed=50, course=4, brick=9)
    column(cv=cv, cx=30, y0=13, y1=54, rx=9, mat=PALESTONE)
    # Carved bands of knotwork round the shaft.
    for y in (22, 40):
        band = rect(cv, 21, y, 39, y + 4)
        tint(cv, band, PALESTONE[1])
        for x in range(21, 39, 3):
            px(cv, x, y + 1 + (x % 2), PALESTONE[3])
            px(cv, x + 1, y + 2 - (x % 2), PALESTONE[3])
    O.block(cv, 17, 43, 5, 3, 5, 3, STONE, kind="plain")


def column(cv, cx, y0, y1, rx, mat):
    return O.column(cv, cx, y0, y1, rx, mat)


def rune_stele(cv):
    D.shadow(cv, 14)
    monolith(cv, [(20, 61), (20, 16), (24, 9), (40, 9), (44, 16), (44, 61)], STONE, seed=51, strata=1)
    for i, y in enumerate(range(18, 54, 9)):
        x = 27 + (i % 2) * 6
        hline(cv, x, x + 6, y, PURPLE[3])
        vline(cv, x + 3, y - 3, y + 4, PURPLE[3])
        px(cv, x + 3, y, PURPLE[4])
        px(cv, x + 4, y + 1, PURPLE[2])


def chime_stone(cv):
    D.shadow(cv, 20)
    for x in (12, 50):
        K.round_post(cv, x + 1, 12, 62, 3, WOOD, cap=False, seed=x)
    O.rail(cv, 10, 54, 9, 4, WOOD, seed=52)
    for x in (24, 40):
        vline(cv, x, 13, 21, CLOTH[3])
    monolith(cv, [(19, 21), (45, 21), (46, 44), (32, 48), (18, 44)], BLUE, seed=52, moss=False, strata=0)
    tint(cv, rect(cv, 31, 26, 33, 40), GLOW[4])
    tint(cv, rect(cv, 27, 32, 37, 34), GLOW[4])
    tint(cv, rect(cv, 33, 26, 34, 40), GLOW[2])
    vline(cv, 49, 13, 44, CLOTH[3])
    D.bump(cv, 49, 47, 3, 3, WOOD)
    px(cv, 48, 46, WOOD[4])


def stone_pedestal(cv):
    D.shadow(cv, 18)
    O.block(cv, 12, 49, 50, 3, 9, 3, STONE, seed=53, course=4, brick=9)
    O.block(cv, 19, 43, 25, 4, 25, 3, STONE, kind="plain")
    tint(cv, rect(cv, 22, 33, 40, 34), STONE[1])
    tint(cv, rect(cv, 22, 34, 40, 35), STONE[3])
    O.block(cv, 14, 47, 13, 6, 7, 3, PALESTONE, kind="plain")


def stone_shard(cv):
    D.shadow(cv, 14)
    for pts, seed in (([(36, 61), (40, 38), (47, 30), (48, 61)], 1), ([(16, 61), (17, 46), (22, 40), (26, 61)], 2),
                      ([(26, 61), (22, 30), (30, 6), (37, 24), (38, 61)], 3)):
        monolith(cv, pts, DARKSTONE, seed=seed, moss=False, strata=1, facet=0.3)
    for x, y in ((29, 20), (31, 34), (43, 44), (20, 52)):
        K.base(cv, rect(cv, x, y, x + 2, y + 2), GOLD, 4, sep=False)
        px(cv, x + 1, y + 1, GOLD[2])


def answer_tablet(cv):
    D.shadow(cv, 18)
    O.block(cv, 23, 39, 42, 0, 19, 2, STONE, seed=78, course=5, brick=8)
    top = polym(cv, [(12, 38), (16, 18), (48, 18), (52, 38)])
    K.base(cv, top, PALESTONE, 3)
    hline(cv, 16, 48, 18, PALESTONE[4])
    tint(cv, top & (cv.XX < 15 + (38 - cv.YY) * 0.2), PALESTONE[4])
    O.block(cv, 12, 52, 38, 0, 4, 0, PALESTONE, kind="plain")
    for y in range(22, 36, 4):
        for x in range(18 + (y % 8 == 2) * 3, 47, 7):
            hline(cv, x, x + 4, y, PALESTONE[1])
            px(cv, x, y + 1, PALESTONE[4])


# ------------------------------------------------------------------ group C: big

def iron_gate(cv):
    D.shadow(cv, 30)
    for x in (2, 54):
        O.block(cv, x, x + 6, 8, 4, 53, 2, STONE, seed=x, course=6, brick=6)
        O.block(cv, x - 1, x + 7, 5, 2, 3, 2, PALESTONE, kind="plain")
    for x in range(12, 53, 4):
        vline(cv, x, 14, 61, IRON[3])
        vline(cv, x + 1, 14, 61, IRON[1])
        for y in range(14, 61):
            cv.out[y, x] = IRON.out
            cv.out[y, x + 1] = IRON.out
        tip = polym(cv, [(x - 1, 14), (x + 0.5, 9), (x + 2, 14)])
        K.base(cv, tip, IRON, 3)
        px(cv, x, 11, IRON[4])
    for y in (22, 46):
        K.hstrap(cv, 10, 54, y, 3, IRON, rivets=8)
    # Scrollwork between the bands, the lock.
    for x in range(16, 50, 8):
        for k in range(6):
            a = k * 1.0
            px(cv, x + math.cos(a) * 2, 34 + math.sin(a) * 2, IRON[3])
    D.bump(cv, CX, 34, 3, 3, GOLD, sep=False)
    px(cv, 32, 35, GOLD[0])


def carriage(cv):
    D.shadow(cv, 28)
    O.block(cv, 8, 54, 14, 6, 34, 3, BLUE, kind="plain")
    roof = rect(cv, 6, 10, 58, 15)
    K.base(cv, roof, DARKWOOD, 3)
    hline(cv, 6, 58, 10, DARKWOOD[4])
    hline(cv, 6, 58, 14, DARKWOOD[1])
    for x in (8, 56):
        D.bump(cv, x, 9, 1.6, 1.6, GOLD, sep=False)
    for x0 in (13, 40):
        w = rect(cv, x0, 24, x0 + 10, 36)
        tint(cv, w, CLOTH[1])
        tint(cv, rect(cv, x0 + 1, 25, x0 + 9, 30), GOLD[3])
        tint(cv, rect(cv, x0 + 1, 25, x0 + 3, 30), GOLD[4])
        tint(cv, rect(cv, x0 + 1, 31, x0 + 9, 36), RED[2])
        hline(cv, x0, x0 + 10, 24, GOLD[2])
        vline(cv, x0, 24, 36, GOLD[2])
        vline(cv, x0 + 10, 24, 36, GOLD[1])
    door = rect(cv, 27, 22, 36, 46)
    tint(cv, door, BLUE[1])
    tint(cv, door & (cv.XX < 28), BLUE[3])
    tint(cv, rect(cv, 28, 25, 35, 32), BLUE[0])
    px(cv, 34, 36, GOLD[4])
    K.hstrap(cv, 8, 54, 40, 2, GOLD)
    tint(cv, rect(cv, 8, 20, 54, 21), BLUE[3])
    for cx in (15, 48):
        wheel(cv, cx, 52, 9, mat=DARKWOOD, rim=D.Mat("5a3a10", "8a5a1a", "b8862e", "dcae48", "f4d482", out="3a2408"), hub=GOLD, spokes=8)


# ------------------------------------------------------------------ group C: household

def hatch(cv):
    fr = rect(cv, 9, 36, 55, 60)
    K.base(cv, fr, DARKWOOD, 1)
    hline(cv, 9, 55, 36, DARKWOOD[3])
    for x0 in (12, 33):
        top = rect(cv, x0, 39, x0 + 19, 58)
        K.planks(cv, top, WOOD, n=4, vertical=True, tone=3, seed=x0, knots=1)
        for y in (42, 54):
            K.hstrap(cv, x0, x0 + 19, y, 2, IRON, rivets=3)
    ring = ell(cv, CX, 48, 3.4, 2.4) & ~ell(cv, CX, 48, 1.6, 1.0)
    tint(cv, ring, IRON[3])
    px(cv, 30, 46, IRON[4])


def horn_post(cv):
    D.shadow(cv, 10)
    K.round_post(cv, 24, 10, 62, 5, WOOD, seed=59)
    O.rail(cv, 26, 44, 17, 3, DARKWOOD, seed=59)
    vline(cv, 40, 20, 28, CLOTH[3])
    horn = D.bezier([(26, 33), (36, 28), (48, 30), (54, 38)], 30)
    D.tube(cv, horn, 2.5, 7, BONE.r, BONE.out)
    for t in (0.25, 0.5, 0.75):
        x, y = horn[int(t * 29)]
        px(cv, x, y - 1, BONE[1])
        px(cv, x, y, BONE[1])
    K.base(cv, rect(cv, 36, 27, 39, 33), GOLD, 3, sep=False)
    px(cv, 36, 28, GOLD[4])
    tint(cv, ell(cv, 54, 38, 1.8, 2.4), BONE[0])


def writing_desk(cv):
    D.shadow(cv, 20)
    for x in (12, 48):
        O._leg(cv, x, 40, 62, mat=DARKWOOD)
    O.block(cv, 10, 51, 30, 8, 10, 3, DARKWOOD, kind="plain")
    dr = rect(cv, 20, 40, 42, 47)
    tint(cv, dr, DARKWOOD[3])
    hline(cv, 20, 42, 40, DARKWOOD[4])
    hline(cv, 20, 42, 46, DARKWOOD[1])
    px(cv, 31, 43, GOLD[4])
    px(cv, 31, 44, GOLD[2])
    paper = polym(cv, [(16, 32), (30, 31), (31, 37), (17, 38)])
    K.base(cv, paper, CLOTH, 4, sep=False)
    for y in (33, 35):
        hline(cv, 19, 28, y, CLOTH[1])
    tint(cv, paper & (cv.XX >= 29), CLOTH[3])
    D.cylinder(cv, 40, 31, 35, 2.6, 1.2, DARKSTONE)
    for k in range(8):
        px(cv, 42 + k * 0.4, 31 - k, CLOTH[4])
        px(cv, 43 + k * 0.4, 31 - k, CLOTH[2])
    # A candle stub at the back.
    K.base(cv, rect(cv, 46, 28, 48, 32), WAX, 3, sep=False)


def cauldron(cv):
    D.shadow(cv, 18)
    for x in (16, 47):
        for k in range(8):
            px(cv, x + (k / 3 if x > 30 else -k / 3), 52 + k, IRON[1])
    for k in range(4):
        D.bump(cv, 20 + k * 8, 60, 3.4, 2, DARKSTONE if k % 2 else STONE, sep=False)
    for x, y in ((24, 58), (35, 59), (40, 57)):
        px(cv, x, y, EMBER)
    pt = ell(cv, CX, 46, 16, 12) & (cv.YY >= 36)
    D.separate(cv, pt, IRON[0])
    u = (cv.XX - CX) / 16
    t = np.where(u < -0.6, 3, np.where(u < -0.25, 4, np.where(u < 0.3, 2, 1)))
    cv.shaded(pt, t.astype(int), IRON.r, IRON.out)
    tint(cv, pt & (cv.YY > 54), IRON[1])
    for x in (16, 48):
        D.bump(cv, x, 40, 2, 1.6, IRON, sep=False)
    rim = ell(cv, CX, 36, 16, 4)
    K.base(cv, rim, IRON, 3)
    tint(cv, rim & (cv.XX < 22) & (cv.YY < 36), IRON[4])
    brew = ell(cv, CX, 36.4, 13.4, 2.6)
    tint(cv, brew, GREEN[3])
    tint(cv, ell(cv, CX + 2, 37, 9, 1.4), GREEN[2])
    tint(cv, ell(cv, 27, 36, 3, 0.8), GREEN[4])
    for x, y in ((36, 35), (24, 37), (31, 34)):
        px(cv, x, y, GREEN[4])
        px(cv, x + 1, y, D.C("dfffc8"))
    for x, y in ((34, 30), (28, 27), (32, 24)):
        px(cv, x, y, GREEN[4])


def _rack(cv, top=18):
    for x in (12, 50):
        K.round_post(cv, x + 1, top, 62, 3, WOOD, seed=x)
    O.rail(cv, 11, 54, top + 1, 3, WOOD, seed=top)


def herb_rack(cv):
    D.shadow(cv, 20)
    _rack(cv)
    rnd = random.Random(62)
    for k, x in enumerate(range(17, 50, 6)):
        mat = [GREEN, LEAF, PURPLE, STRAW][k % 4]
        vline(cv, x, 22, 25, CLOTH[3])
        h = rnd.randrange(12, 18)
        bunch = polym(cv, [(x - 3, 25), (x + 3, 25), (x + 1, 25 + h), (x - 1, 25 + h)])
        K.base(cv, bunch, mat, 2)
        tint(cv, bunch & (cv.XX < x), mat[3])
        for j in range(3):
            px(cv, x - 2 + j * 2, 28 + j * 3, mat[4])
            px(cv, x - 1 + j, 30 + j * 3, mat[1])
        O.rope(cv, x - 3, x + 4, 25)
    O.block(cv, 14, 48, 51, 3, 7, 2, WOOD, kind="wood", seed=62)


def jar_shelf(cv):
    D.shadow(cv, 20)
    O.block(cv, 11, 50, 8, 4, 53, 3, WOOD, kind="wood", seed=63)
    inner = rect(cv, 14, 15, 47, 58)
    tint(cv, inner, DARKWOOD[1])
    tint(cv, inner & (cv.XX < 15), DARKWOOD[0])
    rnd = random.Random(63)
    for y in (15, 30, 45):
        x = 15
        while x < 43:
            w = rnd.choice((5, 6, 7))
            mat = rnd.choice([GREEN, RED, BLUE, GOLD, CLAY])
            h = rnd.randrange(8, 12)
            jar = rect(cv, x, y + 13 - h, min(x + w, 47), y + 13)
            K.base(cv, jar, mat, 2, sep=False)
            vline(cv, x, y + 13 - h, y + 13, mat[4])
            vline(cv, x + 1, y + 13 - h + 2, y + 11, mat[3])
            vline(cv, min(x + w, 47) - 1, y + 13 - h, y + 13, mat[1])
            lid = rect(cv, x + 1, y + 11 - h, min(x + w, 47) - 1, y + 13 - h)
            K.base(cv, lid, CLOTH, 3, sep=False)
            px(cv, x + w // 2, y + 13 - h - 1, CLOTH[1])
            tint(cv, rect(cv, x + 1, y + 17 - h, min(x + w, 47) - 1, y + 19 - h), CLOTH[4])
            x += w + 1
        sh = rect(cv, 13, y + 13, 48, y + 15)
        K.base(cv, sh, WOOD, 3, sep=False)
        hline(cv, 13, 48, y + 13, WOOD[4])
        hline(cv, 13, 48, y + 14, WOOD[1])


def loom(cv):
    D.shadow(cv, 20)
    for x in (12, 50):
        K.round_post(cv, x + 1, 14, 62, 4, WOOD, seed=x)
    for y in (16, 46):
        O.rail(cv, 12, 54, y, 3, WOOD, seed=y)
    cl = rect(cv, 16, 19, 48, 40)
    K.base(cv, cl, BLUE, 2, sep=False)
    for y in range(21, 40, 3):
        hline(cv, 16, 48, y, BLUE[3])
    for x in range(16, 48, 2):
        vline(cv, x, 19, 40, BLUE[1] if x % 4 else BLUE[2])
    tint(cv, rect(cv, 16, 30, 48, 32), GOLD[3])
    tint(cv, rect(cv, 16, 30, 48, 31), GOLD[4])
    for x in range(17, 48, 3):
        vline(cv, x, 40, 46, CLOTH[4])
    # The shuttle on the threads, the beater bar.
    sh = rect(cv, 26, 41, 38, 43)
    K.base(cv, sh, PALEWOOD, 3, sep=False)
    O.block(cv, 10, 52, 52, 3, 5, 2, WOOD, kind="plain")


def spinning_wheel(cv):
    D.shadow(cv, 20)
    O.slab(cv, 12, 46, 45, 3, 4, 2, WOOD, seed=65)
    for x in (14, 43):
        O._leg(cv, x, 52, 62)
    wheel(cv, 26, 30, 13, mat=DARKWOOD, rim=WOOD, hub=DARKWOOD, spokes=8)
    vline(cv, 26, 43, 46, WOOD[2])
    for k in range(20):
        px(cv, 26 + k, 42 - k * 0.8, CLOTH[3])
    K.round_post(cv, 46, 26, 46, 3, WOOD, cap=False, seed=65)
    D.bump(cv, 46, 24, 4, 3.6, CLOTH)
    for y in (22, 24, 26):
        hline(cv, 43, 49, y, CLOTH[2])


def grain_sacks(cv):
    D.shadow(cv, 20)
    for cx, cy in ((21, 49), (43, 49), (32, 40)):
        body = polym(cv, [(cx - 9, cy + 11), (cx - 10, cy), (cx - 7, cy - 8), (cx - 3, cy - 10), (cx + 3, cy - 10),
                          (cx + 7, cy - 8), (cx + 10, cy), (cx + 9, cy + 11)])
        D.separate(cv, body, SACK[0])
        cv.shaded(body, np.clip(D.lit_tone(cv, cx, cy, 10, 11, 0.15), 1, 4), SACK.r, SACK.out)
        # Creases, a stencilled mark, a tied neck.
        for k in range(3):
            px(cv, cx - 5 + k * 4, cy + 7 - k % 2, SACK[1])
            px(cv, cx - 4 + k * 4, cy + 8 - k % 2, SACK[1])
        tint(cv, ell(cv, cx + 1, cy + 2, 2.6, 2) & ~ell(cv, cx + 1, cy + 2, 1.4, 1), SACK[1])
        neck = polym(cv, [(cx - 3, cy - 10), (cx - 4, cy - 15), (cx + 4, cy - 15), (cx + 3, cy - 10)])
        K.base(cv, neck, SACK, 3)
        O.rope(cv, cx - 3, cx + 4, cy - 12)
    for x, y in ((29, 26), (32, 25), (35, 26), (14, 60), (50, 60)):
        px(cv, x, y, STRAW[4])


def tool_rack(cv):
    D.shadow(cv, 20)
    O.block(cv, 11, 51, 18, 3, 44, 2, PALEWOOD, kind="plain")
    K.planks(cv, rect(cv, 11, 21, 51, 62), PALEWOOD, n=5, vertical=True, tone=2, seed=67)
    for x, y in ((21, 25), (36, 23), (46, 23), (18, 39), (40, 39)):
        px(cv, x, y, IRON[4])
    saw = polym(cv, [(15, 26), (27, 26), (27, 31), (15, 34)])
    K.base(cv, saw, IRON, 3)
    tint(cv, saw & (cv.YY < 27), IRON[4])
    for x in range(16, 27, 2):
        px(cv, x, 33 - (x - 15) * 0.25, IRON[1])
    K.base(cv, rect(cv, 27, 25, 31, 30), WOOD, 2)
    D.tube(cv, [(36, 24 + k) for k in range(18)], 2, 2, WOOD.r, WOOD.out)
    hd = rect(cv, 32, 22, 41, 26)
    K.base(cv, hd, IRON, 2)
    hline(cv, 32, 41, 22, IRON[4])
    for x0 in (45, 48):
        D.tube(cv, [(x0 + (k / 6 if x0 > 46 else -k / 6), 24 + k) for k in range(20)], 1.6, 1.6, IRON.r, IRON.out)
    path = D.bezier([(18, 42), (16, 50), (24, 56), (30, 52)], 20)
    D.tube(cv, path, 2, 1, IRON.r, IRON.out)
    K.base(cv, rect(cv, 17, 38, 20, 43), WOOD, 2)
    D.tube(cv, [(40, 40 + k) for k in range(18)], 2, 2, WOOD.r, WOOD.out)
    sp = polym(cv, [(35, 40), (45, 40), (44, 44), (36, 44)])
    K.base(cv, sp, IRON, 3)
    hline(cv, 35, 45, 40, IRON[4])


def pelt_rug(cv):
    m = polym(cv, [(12, 24), (20, 20), (28, 22), (36, 20), (44, 21), (52, 25), (48, 32), (53, 40),
                   (46, 46), (38, 44), (30, 46), (22, 44), (14, 46), (11, 38), (15, 32)])
    cv.fill(m, FUR[2], FUR.out)
    tint(cv, ell(cv, 32, 33, 15, 8), FUR[3])
    tint(cv, ell(cv, 30, 31, 9, 4), FUR[4])
    rnd = random.Random(68)
    # Tufts of fur along the pile, darker toward the edges.
    for _ in range(40):
        x, y = rnd.randint(12, 52), rnd.randint(21, 45)
        if m[y, x]:
            d = ((x - 32) / 18) ** 2 + ((y - 33) / 11) ** 2
            c = FUR[1] if d > 0.7 else FUR[4] if d < 0.2 else FUR[2]
            px(cv, x, y, c)
            px(cv, x + 1, y + 1, c)
    for x, y in ((18, 28), (42, 29), (22, 40), (40, 40)):
        hline(cv, x, x + 3, y, FUR[1])


def antler_mount(cv):
    shield = polym(cv, [(24, 26), (40, 26), (40, 42), (32, 50), (24, 42)])
    K.planks(cv, shield, DARKWOOD, n=2, vertical=True, tone=3, seed=69, knots=0)
    edge = shield & ~polym(cv, [(26, 28), (38, 28), (38, 41), (32, 47), (26, 41)])
    tint(cv, edge, DARKWOOD[1])
    tint(cv, edge & (cv.YY < 28), DARKWOOD[4])
    head = polym(cv, [(28, 30), (36, 30), (34, 42), (32, 45), (30, 42)])
    K.base(cv, head, FUR, 3)
    tint(cv, head & (cv.XX >= 34), FUR[2])
    tint(cv, head & (cv.YY > 41), FUR[1])
    px(cv, 32, 44, DARKWOOD[0])
    for sd in (-1, 1):
        main = D.bezier([(CX + sd * 3, 30), (CX + sd * 10, 24), (CX + sd * 15, 10)], 24)
        D.tube(cv, main, 3, 2, BONE.r, BONE.out)
        for (t, ln) in ((0.45, 7), (0.7, 6)):
            x, y = main[int(t * 23)]
            D.tube(cv, [(x + sd * k * 0.2, y - k) for k in range(ln)], 2, 1.4, BONE.r, BONE.out)
    for x in (30, 34):
        px(cv, x, 34, DARKWOOD[0])
        px(cv, x, 33, BONE[4])


def stool(cv):
    D.shadow(cv, 10)
    for x, dy in ((22, 0), (38, 0), (30, -2)):
        O._leg(cv, x, 46 + dy, 61)
    O.rail(cv, 23, 41, 54, 2, WOOD, seed=70)
    D.cylinder(cv, CX, 41, 45, 11, 3.6, WOOD)
    for x in (26, 31, 36):
        tint(cv, ell(cv, CX, 41, 10, 3) & (np.abs(cv.XX - x - 0.5) < 0.5), WOOD[2])
    tint(cv, ell(cv, 28, 40, 4, 1) & ell(cv, CX, 41, 10, 3), WOOD[4])


def firewood(cv):
    D.shadow(cv, 20)
    logs = [(16, 56), (27, 56), (38, 56), (49, 56), (21, 48), (32, 48), (43, 48), (27, 40), (38, 40)]
    for k, (x, y) in enumerate(logs):
        D.bump(cv, x, y, 5.5, 4.4, WOOD)
        K.log_end(cv, x - 0.5, y - 0.4, 4.2, 3.4, PALEWOOD, bark=WOOD)
        if k % 3 == 0:
            for j in range(3):
                px(cv, x - 1 + j, y - 0.4 - 1 + j, PALEWOOD[1])
    ax = rect(cv, 51, 30, 53, 46)
    K.base(cv, ax, WOOD, 3)
    head = polym(cv, [(49, 30), (56, 28), (57, 34), (51, 34)])
    K.base(cv, head, IRON, 3)
    tint(cv, head & (cv.XX >= 56), IRON[4])


def dresser(cv):
    D.shadow(cv, 20)
    O.block(cv, 11, 50, 22, 6, 36, 3, WOOD, kind="plain")
    for y in (30, 40, 50):
        d = rect(cv, 14, y, 47, y + 8)
        K.planks(cv, d, WOOD, n=1, tone=3, seed=y, knots=0)
        hline(cv, 14, 47, y + 8, WOOD[1])
        for x in (22, 38):
            px(cv, x, y + 4, GOLD[4])
            px(cv, x + 1, y + 4, GOLD[2])
            px(cv, x, y + 5, GOLD[1])
    # A mirror on the back edge, a bottle and a bowl on top.
    mr = ell(cv, 30.5, 13, 8, 9) & (cv.YY < 23)
    K.base(cv, mr, WOOD, 2)
    tint(cv, mr & (cv.XX < 24), WOOD[3])
    gl = ell(cv, 30.5, 13, 6, 7) & (cv.YY < 23)
    tint(cv, gl, BLUE[3])
    tint(cv, gl & (cv.XX > 32), BLUE[2])
    tint(cv, ell(cv, 28, 10, 1.6, 3), BLUE[4])
    D.cylinder(cv, 42, 22, 27, 1.6, 0.8, GREEN)
    D.bump(cv, 18, 26, 3.6, 1.6, CLAY, sep=False)


def cradle(cv):
    D.shadow(cv, 20)
    for x in (14, 47):
        O._leg(cv, x, 50, 58)
    rocker = D.bezier([(10, 56), (32, 62), (54, 56)], 30)
    D.tube(cv, rocker, 3, 3, WOOD.r, WOOD.out)
    O.block(cv, 12, 50, 28, 5, 22, 3, WOOD, kind="wood", seed=73)
    tint(cv, rect(cv, 14, 29, 48, 33), CLOTH[3])
    D.bump(cv, 21, 30, 5, 2.6, CLOTH, sep=False)
    q = rect(cv, 27, 29, 48, 33)
    tint(cv, q, BLUE[3])
    for x in range(28, 48, 4):
        px(cv, x, 30, BLUE[4])
        px(cv, x + 2, 32, BLUE[2])
    hood = ell(cv, 16, 30, 6, 10) & (cv.YY < 36)
    K.cloth(cv, hood, WOOD, folds=1, tone=3)
    tint(cv, ell(cv, 17, 31, 4, 7) & (cv.YY < 35), WOOD[0])


def pots_rack(cv):
    D.shadow(cv, 20)
    _rack(cv)
    for x, r, mat in ((20, 6, COPPER), (33, 7, IRON), (46, 5, COPPER)):
        vline(cv, x, 22, 27, IRON[1])
        pt = ell(cv, x, 33 + r * 0.4, r, r) & (cv.YY >= 27)
        D.separate(cv, pt, mat[0])
        u = (cv.XX - x) / r
        t = np.where(u < -0.55, 3, np.where(u < -0.2, 4, np.where(u < 0.35, 2, 1)))
        cv.shaded(pt, t.astype(int), mat.r, mat.out)
        hline(cv, x - r, x + r, 27, mat[4])
        hline(cv, x - r, x + r, 28, mat[1])
        hd = rect(cv, x + r - 1, 29, x + r + 4, 31)
        K.base(cv, hd, DARKWOOD, 2)
    O.block(cv, 14, 48, 51, 3, 7, 2, WOOD, kind="wood", seed=74)


def yarn_basket(cv):
    D.shadow(cv, 18)
    for cx, cy, mat in ((24, 36, RED), (36, 34, BLUE), (30, 30, GOLD), (40, 40, PURPLE), (22, 42, GREEN)):
        D.bump(cv, cx, cy, 6, 5.5, mat)
        for k in range(3):
            for x in range(cx - 4, cx + 4):
                px(cv, x, cy - 2 + k * 2 + (x - cx) * 0.3, mat[1])
        px(cv, cx - 2, cy - 3, mat[4])
    D.tube(cv, [(40 + k * 0.6, 34 - k) for k in range(14)], 1.4, 1.2, IRON.r, IRON.out)
    basket = polym(cv, [(12, 40), (52, 40), (48, 60), (16, 60)])
    K.base(cv, basket, STRAW, 2)
    for y in range(42, 60, 3):
        for x in range(13 + (y % 2) * 2, 51, 4):
            hline(cv, x, x + 2, y, STRAW[3])
            px(cv, x + 2, y + 1, STRAW[1])
    hline(cv, 12, 52, 40, STRAW[4])
    hline(cv, 12, 52, 41, STRAW[3])
    tint(cv, basket & (cv.XX > 47 - (cv.YY - 40) * 0.2), STRAW[1])


def lever(cv):
    D.shadow(cv, 14)
    O.block(cv, 18, 43, 44, 6, 16, 3, STONE, seed=77, course=5, brick=8)
    slot = rect(cv, 24, 46, 38, 48)
    tint(cv, slot, DARKSTONE[0])
    D.tube(cv, [(30 + k * 0.6, 47 - k) for k in range(24)], 3, 2, IRON.r, IRON.out)
    D.bump(cv, 44, 22, 4, 4, RED)
    px(cv, 42, 20, RED[4])


def cobweb(cv):
    thread, light = D.C("c8c4d0"), D.C("eeeaf4")
    ox, oy = 52, 6
    angles = [math.radians(a) for a in (95, 112, 130, 148, 166, 185)]
    for a in angles:
        for r in range(0, 18):
            px(cv, ox + r * math.cos(a), oy + r * math.sin(a) * 0.9 + 0.5, thread)
    for r in (4, 7, 10, 13, 16):
        for a0, a1 in zip(angles, angles[1:]):
            for t in np.linspace(0, 1, 12):
                a = a0 + (a1 - a0) * t
                sag = math.sin(t * math.pi) * 1.2
                px(cv, ox + (r - sag) * math.cos(a), oy + (r - sag) * math.sin(a) * 0.9 + 0.5, light if r in (7, 13) else thread)
    # A dewdrop and a little spider.
    px(cv, 44, 13, light)
    D.bump(cv, 41, 20, 1.4, 1.2, DARKSTONE, sep=False)
    for dx in (-2, 2):
        px(cv, 41 + dx, 19, DARKSTONE[1])
        px(cv, 41 + dx, 21, DARKSTONE[1])


def wall_carving(cv):
    m = rect(cv, 17, 5, 48, 36)
    cv.fill(m, STONE[2], STONE.out)
    hline(cv, 17, 48, 5, STONE[4])
    vline(cv, 17, 5, 36, STONE[3])
    tint(cv, rect(cv, 46, 6, 48, 36), STONE[1])
    tint(cv, rect(cv, 17, 35, 48, 36), STONE[1])
    tint(cv, ell(cv, 32.5, 20, 10, 10) & ~ell(cv, 32.5, 20, 8, 8), STONE[1])
    tint(cv, ell(cv, 32.5, 20, 8, 8) & ~ell(cv, 32.5, 20, 7, 7) & (cv.XX < 32), STONE[4])
    tint(cv, ell(cv, 32.5, 20, 10, 10) & ~ell(cv, 32.5, 20, 9, 9) & (cv.XX > 34) & (cv.YY > 20), STONE[3])
    for a in range(0, 360, 60):
        for r in range(2, 7):
            px(cv, 32.5 + r * math.cos(math.radians(a)), 20 + r * math.sin(math.radians(a)), STONE[1])
        px(cv, 32.5 + 7.5 * math.cos(math.radians(a + 30)), 20 + 7.5 * math.sin(math.radians(a + 30)), STONE[0])
    D.bump(cv, 21, 34, 2.4, 1.4, MOSS, sep=False)
    for x, y in ((40, 9), (22, 28)):
        px(cv, x, y, STONE[0])
        px(cv, x + 1, y, STONE[3])


def chains(cv):
    for x0, y1 in ((24, 38), (40, 30)):
        for k, y in enumerate(range(3, y1, 4)):
            if k % 2:
                ln = rect(cv, x0 - 1, y, x0 + 1, y + 4)
                K.base(cv, ln, IRON, 3)
                px(cv, x0 - 1, y, IRON[4])
            else:
                ring = rect(cv, x0 - 2, y, x0 + 2, y + 4) & ~rect(cv, x0 - 1, y + 1, x0 + 1, y + 3)
                K.base(cv, ring, IRON, 2)
                px(cv, x0 - 2, y, IRON[4])
                px(cv, x0 + 1, y + 3, IRON[1])
        cuff = rect(cv, x0 - 3, y1, x0 + 3, y1 + 3)
        K.base(cv, cuff, IRON, 3)
        hline(cv, x0 - 3, x0 + 3, y1, IRON[4])
        px(cv, x0, y1 + 1, IRON[0])


def ivy_wall(cv):
    rnd = random.Random(93)
    K.base(cv, rect(cv, 10, 6, 54, 9), LEAF, 2)
    tint(cv, rect(cv, 10, 6, 54, 7), LEAF[3])
    for k in range(6):
        x = 12 + k * 7 + rnd.randrange(-1, 2)
        ln = rnd.randrange(14, 29)
        path = [(x + math.sin(t * 0.4 + k) * 1.5, 6 + t) for t in range(ln)]
        for (lx, ly) in path:
            px(cv, lx, ly, LEAF[1])
        for j, (lx, ly) in enumerate(path[::4]):
            sd = -2 if j % 2 else 2
            D.bump(cv, lx + sd, ly + 1, 2.6, 2.0, LEAF, sep=False)
            px(cv, lx + sd - 1, ly, LEAF[4])
    for x in range(11, 53, 3):
        px(cv, x, 6, LEAF[4])


# ------------------------------------------------------------------ group C: peoples

def elf_lamp(cv):
    D.shadow(cv, 7)
    O.block(cv, 25, 37, 57, 2, 3, 2, PALESTONE, kind="plain")
    path = D.bezier([(32, 58), (31, 40), (34, 22), (30, 12)], 40)
    D.tube(cv, path, 3, 2, D.SILK.r, D.SILK.out)
    for k in range(0, 40, 8):
        x, y = path[k]
        px(cv, x - 1, y, D.SILK[4])
    for sd in (-1, 1):
        D.tube(cv, D.bezier([(31, 14), (31 + sd * 6, 10), (31 + sd * 4, 4)], 14), 1.6, 1, D.SILK.r, D.SILK.out)
        D.bump(cv, 31 + sd * 5, 9, 1.6, 1.2, LEAF, sep=False)
    D.bump(cv, 31, 8, 4, 4, GLOW)
    tint(cv, ell(cv, 30, 7, 1.5, 1.5), GLOW[4])
    for x, y in ((25, 4), (37, 6), (34, 2)):
        px(cv, x, y, GLOW[4])


def elf_basin(cv):
    D.shadow(cv, 14)
    O.block(cv, 21, 41, 57, 2, 3, 2, PALESTONE, kind="plain")
    path = D.bezier([(32, 58), (30, 50), (34, 44), (32, 38)], 30)
    D.tube(cv, path, 6, 4, PALESTONE.r, PALESTONE.out)
    for k in range(4):
        x, y = path[5 + k * 6]
        px(cv, x - 2, y, PALESTONE[4])
        px(cv, x + 2, y + 1, PALESTONE[1])
    D.cylinder(cv, CX, 32, 36, 17, 5, PALESTONE, open_top=True)
    for x in range(18, 48, 5):
        px(cv, x, 37 - abs(x - 32) * 0.08, PALESTONE[1])
    tint(cv, ell(cv, CX, 32.5, 14, 3), GLOW[2])
    tint(cv, ell(cv, CX + 2, 33, 10, 1.6), GLOW[1])
    tint(cv, ell(cv, 27, 32, 5, 1.2), GLOW[4])
    for x, y in ((22, 26), (40, 24), (33, 21), (28, 18)):
        px(cv, x, y, GLOW[4])
    D.bump(cv, 44, 34, 2.2, 1.2, LEAF, sep=False)


def dwarf_keg(cv):
    D.shadow(cv, 20)
    # A cradle of stone, the keg lying on it.
    for x in (16, 44):
        O.block(cv, x, x + 5, 50, 2, 10, 1, STONE, kind="plain")
    bd = ell(cv, CX, 44, 20, 11)
    D.separate(cv, bd, WOOD[0])
    v = (cv.YY - 44) / 11
    t = np.where(v < -0.6, 4, np.where(v < -0.2, 3, np.where(v < 0.45, 2, 1)))
    cv.shaded(bd, t.astype(int), WOOD.r, WOOD.out)
    for y in (38, 43, 48):
        tint(cv, bd & (np.abs(cv.YY - 0.5 - y - ((cv.XX - CX) / 20) ** 2 * 0) < 0.5), WOOD[1])
    for x in (20, 44):
        band = bd & (np.abs(cv.XX - x) < 1.2)
        tint(cv, band, IRON[2])
        tint(cv, band & (cv.YY < 38), IRON[4])
        px(cv, x, 44, IRON[4])
    fc = ell(cv, 13, 44, 4, 10)
    K.base(cv, fc, PALEWOOD, 3)
    tint(cv, ell(cv, 13, 44, 2.6, 8), PALEWOOD[2])
    tint(cv, fc & (cv.XX < 11), PALEWOOD[4])
    tap = rect(cv, 6, 44, 11, 47)
    K.base(cv, tap, COPPER, 3)
    hline(cv, 6, 11, 44, COPPER[4])
    K.base(cv, rect(cv, 6, 47, 8, 52), COPPER, 2)
    px(cv, 7, 53, D.C("e8b040"))


def dwarf_table(cv):
    D.shadow(cv, 21)
    for x in (13, 44):
        O.block(cv, x, x + 6, 41, 0, 21, 0, STONE, seed=x, course=5, brick=6)
    O.block(cv, 10, 51, 31, 8, 6, 3, STONE, kind="plain")
    tint(cv, rect(cv, 10, 37, 51, 38), STONE[4])
    for x in (22, 40):
        D.cylinder(cv, x, 30, 36, 3, 1.4, COPPER, hoops=(33,), hoop_mat=COPPER)
        tint(cv, ell(cv, x, 30, 2, 0.8), CLOTH[4])
        K.base(cv, rect(cv, x + 3, 31, x + 5, 34), COPPER, 2, sep=False)
    D.bump(cv, 31, 34, 4, 2, STRAW, sep=False)
    px(cv, 30, 33, STRAW[4])


def dwarf_trophy(cv):
    D.shadow(cv, 18)
    O.block(cv, 14, 47, 49, 4, 9, 3, STONE, seed=85, course=4, brick=9)
    for sd in (-1, 1):
        D.tube(cv, [(30.5 + sd * (12 - k * 0.6), 14 + k) for k in range(36)], 2, 2, WOOD.r, WOOD.out)
        blade = polym(cv, [(30.5 + sd * 12, 12), (30.5 + sd * 19, 9), (30.5 + sd * 20, 20), (30.5 + sd * 13, 18)])
        K.base(cv, blade, IRON, 3)
        tint(cv, blade & ((cv.XX - 30.5) * sd > 18), IRON[4])
    sh = ell(cv, 30.5, 32, 13, 13)
    K.base(cv, sh, COPPER, 2)
    tint(cv, sh & (cv.XX < 24) & (cv.YY < 32), COPPER[3])
    ring = sh & ~ell(cv, 30.5, 32, 11, 11)
    tint(cv, ring, GOLD[2])
    tint(cv, ring & (cv.XX < 28) & (cv.YY < 30), GOLD[4])
    for a in range(0, 360, 45):
        px(cv, 30.5 + 12 * math.cos(math.radians(a)), 32 + 12 * math.sin(math.radians(a)), GOLD[4])
    boss = ell(cv, 30.5, 32, 4, 4)
    tint(cv, boss, GOLD[3])
    tint(cv, ell(cv, 29, 30.5, 1.5, 1.5), GOLD[4])


def goblin_totem(cv):
    D.shadow(cv, 9)
    K.round_post(cv, CX, 20, 62, 6, DARKWOOD, cap=False, seed=86)
    # Painted bands and notches down the pole.
    for y in (36, 46):
        b = rect(cv, 29, y, 36, y + 3)
        tint(cv, b, RED[2])
        tint(cv, b & (cv.XX < 30), RED[3])
    for y in (41, 52, 56):
        px(cv, 31, y, DARKWOOD[0])
        px(cv, 32, y + 1, DARKWOOD[0])
    D.bump(cv, CX, 16, 7, 6, BONE)
    jaw = rect(cv, 28, 19, 37, 24)
    K.base(cv, jaw, BONE, 2)
    tint(cv, jaw & (cv.XX < 29), BONE[3])
    for x in (28, 34):
        tint(cv, ell(cv, x + 1.5, 16.5, 1.8, 1.6), RED[1])
        px(cv, x + 1, 16, D.C("ffd040"))
    for x in (30, 32, 34):
        px(cv, x, 23, BONE[0])
    for sd in (-1, 1):
        D.tube(cv, D.bezier([(CX + sd * 5, 12), (CX + sd * 10, 10), (CX + sd * 9, 2)], 14), 3, 1, BONE.r, BONE.out)
    for x in (25, 40):
        vline(cv, x, 26, 34, CLOTH[3])
        D.bump(cv, x, 35, 2, 2, GREEN, sep=False)
        px(cv, x - 1, 34, GREEN[4])


def goblin_scrap(cv):
    D.shadow(cv, 21)
    rnd = random.Random(87)
    pieces = [((20, 52), IRON, 8, 5), ((36, 54), WOOD, 9, 4), ((44, 47), IRON, 6, 5),
              ((26, 45), COPPER, 6, 4), ((34, 42), DARKWOOD, 7, 4), ((15, 57), STONE, 5, 3)]
    for (x, y), m, w, h in pieces:
        pts = [(x - w, y + h), (x - w + rnd.randrange(0, 3), y - h), (x + w - rnd.randrange(0, 3), y - h + rnd.randrange(0, 2)), (x + w, y + h)]
        mm = polym(cv, pts)
        K.base(cv, mm, m, 2)
        tint(cv, mm & (cv.YY < y - h + 2), m[4])
        tint(cv, mm & (cv.XX > x + w - 2), m[1])
        if m is IRON:
            for j in range(2):
                px(cv, x - w + 2 + j * 4, y, D.C("8a4a20"))
            px(cv, x, y - h + 3, IRON[4])
    D.cylinder(cv, 44, 36, 44, 4, 1.6, IRON, hoops=(40,), hoop_mat=COPPER)
    D.tube(cv, [(28 + k, 40 - k * 0.6) for k in range(14)], 2, 2, WOOD.r, WOOD.out)
    D.bump(cv, 19, 44, 3, 2.4, D.Mat("6a2a14", "8e3a1a", "b05a2a", "c87a3e", "e0a060", out="44180a"))
    px(cv, 18, 43, CLOTH[4])


def goblin_bed(cv):
    D.shadow(cv, 21)
    straw = polym(cv, [(10, 52), (14, 44), (50, 42), (54, 50), (50, 60), (14, 60)])
    K.base(cv, straw, STRAW, 2)
    tint(cv, straw & (cv.YY < 48), STRAW[3])
    rnd = random.Random(88)
    for _ in range(30):
        x, y = rnd.randint(11, 53), rnd.randint(43, 59)
        if straw[y, x]:
            hline(cv, x, x + rnd.randint(2, 4), y, STRAW[4] if y < 50 else STRAW[1])
    for x in (9, 55):
        px(cv, x, 51, STRAW[3])
    pelt = polym(cv, [(22, 44), (46, 42), (48, 52), (24, 54)])
    K.base(cv, pelt, FUR, 2)
    tint(cv, pelt & (cv.XX < 30), FUR[3])
    for _ in range(12):
        x, y = rnd.randint(23, 47), rnd.randint(43, 53)
        if pelt[y, x]:
            px(cv, x, y, FUR[1] if rnd.random() < 0.5 else FUR[4])
    D.bump(cv, 16, 46, 5, 3, CLOTH)
    px(cv, 14, 45, CLOTH[4])
    for x, y in ((30, 46), (38, 48)):
        hline(cv, x, x + 3, y, FUR[1])


C_PIECES = {
    "stone_planter": stone_planter, "standing_stone": standing_stone, "menhir": menhir, "carved_pillar": carved_pillar,
    "rune_stele": rune_stele, "chime_stone": chime_stone, "stone_pedestal": stone_pedestal, "stone_shard": stone_shard,
    "answer_tablet": answer_tablet, "iron_gate": iron_gate, "carriage": carriage, "hatch": hatch, "horn_post": horn_post,
    "writing_desk": writing_desk, "cauldron": cauldron, "herb_rack": herb_rack, "jar_shelf": jar_shelf, "loom": loom,
    "spinning_wheel": spinning_wheel, "grain_sacks": grain_sacks, "tool_rack": tool_rack, "pelt_rug": pelt_rug,
    "antler_mount": antler_mount, "stool": stool, "firewood": firewood, "dresser": dresser, "cradle": cradle,
    "pots_rack": pots_rack, "yarn_basket": yarn_basket, "lever": lever, "cobweb": cobweb, "wall_carving": wall_carving,
    "chains": chains, "ivy_wall": ivy_wall, "elf_lamp": elf_lamp, "elf_basin": elf_basin, "dwarf_keg": dwarf_keg,
    "dwarf_table": dwarf_table, "dwarf_trophy": dwarf_trophy, "goblin_totem": goblin_totem, "goblin_scrap": goblin_scrap,
    "goblin_bed": goblin_bed,
}


B_PIECES = {
    "floor": floor, "rubble": rubble, "statue": statue, "bone_pile": bone_pile, "crate": crate, "barrel": barrel, "well": well,
    "stall": stall, "signpost": signpost, "rug": rug, "shelf": shelf, "plant_pot": plant_pot, "table": table, "cage": cage, "tent": tent,
    "obelisk": obelisk, "spike_trap": spike_trap, "ballista": ballista, "soil": soil, "scarecrow": scarecrow, "waystone": waystone,
    "waystone_lit": waystone_lit, "gravestone": gravestone, "cart": cart, "root_cutter": root_cutter, "root_delver": root_delver,
    "root_tender": root_tender, "root_hollow": root_hollow, "furnace": furnace, "trophy_stand": trophy_stand, "anvil": anvil,
    "weapon_rack": weapon_rack, "hay_bale": hay_bale, "flower_bed": flower_bed, "cupboard": cupboard, "fountain": fountain,
}
PIECES = dict(B_PIECES)
PIECES.update(C_PIECES)
D.PROPS.update(PIECES)


if __name__ == "__main__":
    args = sys.argv[1:]
    zoom = 4
    if "--zoom" in args:
        i = args.index("--zoom")
        zoom = int(args[i + 1])
        args = args[:i] + args[i + 2:]
    if args and args[0] == "--preview":
        names = args[2:] or list(PIECES)
        O._sheet([D.picture(n) for n in names], names, zoom).save(args[1])

"""The magma slime: a heavy blob of molten rock. Its crown has cooled into a
few big dark slabs of crust, split apart by seams of white-hot melt; below
them the orange melt is bare and sags over its lip in drips. Two white-hot
slits glare out of the front slab, and sparks rise off it. It hops,
squashing and stretching so the seams open and close; it swells, the seams
blazing, and spits a gob of lava; it dies slumping into a puddle that cools
to black stone with a few last embers. Seen as the world is, from the side
and a little above, facing right. Its hops come from slime_body.py.
"""
import math

import numpy as np

import monster_paint as P
from monsters import slime_body as S

SIZE = 96
G = P.GROUND
MELT = P.ramp("ffd25a", "f2801e", "b43a14")
CINDER = P.ramp("b4542c", "6e2c1e", "3a1a18")
CRUST = P.ramp("6e5452", "40302f", "221a1c")
STONE = P.ramp("5e5658", "3a3438", "201c22")
HOT = P.H("fff6c8")
SEAM = P.H("ffc040")
EMBER = P.H("ffa030")
RED = P.H("e0481a")

# The slabs of crust in the dome's own units (x across, y down, its top at
# -1): the crown, the brow over the eyes, the back flank and a small one
# between them.
SLABS = [
    [(-0.95, -0.2), (-0.8, -0.72), (-0.35, -1.04), (0.05, -1.0), (0.02, -0.55), (-0.3, -0.25)],
    [(0.16, -0.97), (0.6, -0.82), (0.97, -0.42), (0.9, -0.08), (0.45, -0.14), (0.14, -0.5)],
    [(-1.02, 0.05), (-0.9, -0.1), (-0.46, -0.12), (-0.38, 0.3), (-0.75, 0.42), (-1.0, 0.3)],
    [(-0.25, -0.12), (0.06, -0.38), (0.3, -0.06), (0.2, 0.26), (-0.15, 0.28)],
]
ANIMS = S.anims()


def _grow(m):
    g = m.copy()
    g[1:] |= m[:-1]
    g[:-1] |= m[1:]
    g[:, 1:] |= m[:, :-1]
    g[:, :-1] |= m[:, 1:]
    return g


def _shrunk(poly, k):
    mx = sum(x for x, _ in poly) / len(poly)
    my = sum(y for _, y in poly) / len(poly)
    return [(mx + (x - mx) * k, my + (y - my) * k) for x, y in poly]


def _shot(pic, x, y):
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            d = math.hypot(dx, dy)
            if d <= 2.6:
                pic.glow(x + dx, y + dy, HOT if d < 1.1 else MELT.r[3] if d < 2.0 else RED)
    pic.glow(x - 1, y - 1, CRUST.r[1])
    for j in range(4):
        pic.glow(x - 4 - j * 2, y + j * 0.5 + (j % 2), EMBER if j % 2 else RED)


def _done(pic):
    return P.snap(pic.finish(), [MELT, CINDER, CRUST, STONE], [HOT, SEAM])


def draw(p):
    pic = P.Pic()
    melt, t, lean = p["melt"], p["t"], p["lean"]
    sq = p["sq"] * (1 - melt) + melt * 1.6
    r = 10.5
    rx = r * (1 + sq * 0.32) * (1 + p["swell"] * 0.1)
    ry = max(1.6, r * 0.86 * (1 - sq * 0.38) * (1 + p["swell"] * 0.12))
    cx = 46 + p["bx"]
    base = G + p["by"]
    cy = base - ry * 0.92
    pic.shadow(cx, rx * (0.95 if p["by"] == 0 else 0.7), alpha=60)
    if melt >= 1.0:
        # Cooled to a puddle of black stone, a few embers still in it.
        pic.blob(cx, base - 1.4, rx * 1.12, 2.4, STONE, bias=0.1, lo=1, hi=3)
        for k, dx in enumerate((-7, -3, 2, 6)):
            if (k + int(t * 4)) % 3:
                pic.px(cx + dx, base - 2 - (k % 2), EMBER)
        pic.px(cx + 1, base - 3, RED)
        return _done(pic)
    cool = max(0.0, (melt - 0.15) / 0.6)
    body = MELT if cool < 0.35 else (CINDER if cool < 0.8 else STONE)
    dome = pic.blob(cx, cy, rx, ry, body, bias=0.1, lo=2, hi=4)
    if p["by"] == 0:
        dome |= pic.blob(cx + lean * 0.2, base - 1.2, rx * 1.08, 2.0, body, sep=False, lo=2, hi=3)

    def at(u, v):
        return (cx + u * rx + lean * max(0.0, -v) * 0.5, cy + v * ry)

    if cool < 0.8:
        # The slabs, drawn apart a little more as it swells or squashes, and
        # the melt blazing in the seams between them.
        k = 0.92 - p["swell"] * 0.1 - p["glow"] * 0.05 - max(0.0, p["sq"]) * 0.06
        slabs = np.zeros_like(dome)
        for i, poly in enumerate(SLABS):
            slabs |= pic.form([at(u, v) for u, v in _shrunk(poly, k)], CRUST, bias=0.15, sep=False, lo=1, hi=3 if i < 2 else 2)
        seam = _grow(slabs) & ~slabs & dome
        if cool < 0.35:
            pic.cv.rgba[seam] = HOT if (p["glow"] > 0.5 or p["swell"] > 0.6) else SEAM
        pic.line(at(-0.6, -0.66), at(-0.38, -0.42), SEAM if cool < 0.35 else CINDER.r[3])
    if melt < 0.5:
        for i, (u, v) in enumerate(((0.4, -0.36), (0.74, -0.3))):
            x, y = at(u, v)
            x, y = int(round(x)), int(round(y))
            if p["eye"] > 0.5:
                # A glaring slit: white-hot, its lower edge orange.
                hi = 2 if i == 0 else 1
                for dx in range(-2, hi + 1):
                    pic.glow(x + dx, y - 1, CRUST.r[0])
                pic.glow(x - 2, y, CRUST.r[0])
                pic.glow(x + hi, y, CRUST.r[0])
                for dx in range(-1, hi):
                    pic.glow(x + dx, y, HOT)
            else:
                pic.px(x - 1, y, EMBER)
                pic.px(x, y, EMBER)
        if p["mouth"] > 0.2:
            x0, y0 = at(0.5, 0.06)
            h = 1 + int(p["mouth"] * 2)
            for k in range(h + 1):
                for dx in range(4):
                    pic.px(x0 + dx, y0 + k, CRUST.r[0] if k in (0, h) else HOT)
    if cool < 0.35:
        # Drips of melt down its lip and sparks rising off the crown.
        for i, (u, ph) in enumerate(((0.74, 0.0), (-0.56, 0.5))):
            x, y = at(u, 0.38)
            for j in range(1 + int((t + ph) * 3) % 3):
                pic.px(x, y + j, MELT.r[4])
        for i in range(2):
            life = (t + i * 0.5) % 1.0
            pic.glow(cx - 2 + i * 5 + math.sin(life * 6 + i) * 1.2, cy - ry - 3 - life * 8, EMBER if i else SEAM)
    if p["shot"] >= 0:
        s = p["shot"]
        x = cx + rx + 3 + s * 34
        y = cy - ry * 0.1 - math.sin(s * math.pi) * 6
        if x + 3 < P.F - 3:
            _shot(pic, x, y)
    return _done(pic)

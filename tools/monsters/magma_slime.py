"""The magma slime: a heavy blob of molten rock under a skin of cooling
crust that breaks into dark plates, the orange melt glowing in the cracks
between them and dripping from its lip. Two white-hot slits for eyes. It
hops, squashing and stretching so the cracks open and close; it swells,
the cracks blazing, and spits a gob of lava; struck, it flares; it dies
slumping into a puddle that cools to black stone with a few last embers.
Seen as the world is (slime_body.py).
"""
import math

import numpy as np

import monster_paint as P
from monsters import slime_body as S

SIZE = 96
MELT = P.ramp("ffd060", "f07a20", "b03a18")
CRUST = P.ramp("6a5050", "3e2e32", "221a20")
STONE = P.ramp("5a5054", "3a3438", "221e24")
HOT = P.H("fff4c0")
EMBER = P.H("ffa030")
RED = P.H("e8501c")

# The plates: seeds on the unit dome, so the crust moves with the body.
SEEDS = [(-0.7, -0.1), (-0.3, -0.55), (0.15, -0.7), (0.6, -0.35), (-0.55, 0.45), (-0.05, 0.05), (0.45, 0.3), (0.85, 0.2), (0.0, 0.7),
         (-0.95, 0.5), (0.3, -0.2)]


def _inside(pic, b, p):
    cv = pic.cv
    cx, cy, rx, ry = b["cx"], b["cy"], b["rx"], b["ry"]
    u = (cv.XX - cx - b["lean"] * 0.4) / rx
    v = (cv.YY - cy) / ry
    d = np.stack([(u - sx) ** 2 + (v - sy) ** 2 for sx, sy in SEEDS])
    d.sort(axis=0)
    gap = np.sqrt(d[1]) - np.sqrt(d[0])
    # Cracks widen as it squashes, swells or flares.
    width = 0.11 + max(0.0, b["p"]["sq"]) * 0.08 + b["p"]["swell"] * 0.12 + b["p"]["glow"] * 0.04
    plate = b["mask"] & (gap > width)
    edge = (u ** 2 + v ** 2) > 0.92
    plate &= ~(edge & (v > 0.4))
    tone = np.clip(P.lit_tone(cv, cx, cy, rx, ry, 0.15), 1, 3)
    pic.lay(plate, tone, CRUST, sep=False)
    # The melt shows brightest in the widest cracks.
    hot = b["mask"] & ~plate & (gap < width * 0.35)
    cv.rgba[hot] = MELT.r[4] if b["p"]["glow"] > 0.5 else MELT.r[3]
    # A drip of melt from its lip.
    t = b["p"]["t"]
    fx = b["front"] - 3
    for k in range(1 + int(t * 6) % 3):
        pic.px(fx, b["base"] - 2 + k, MELT.r[3], solid_only=False)


def _face(pic, b, p):
    cx, cy, rx, ry, lean = b["cx"], b["cy"], b["rx"], b["ry"], b["lean"]
    ex, ey = cx + rx * 0.35 + lean * 0.6, cy - ry * 0.1
    for dx in (0, 4):
        if p["eye"] > 0.5:
            for ox in (-1, 0, 1, 2):
                pic.glow(ex + dx + ox, ey - 1, CRUST.r[0])
                pic.glow(ex + dx + ox, ey + 1, CRUST.r[0])
            pic.glow(ex + dx - 1, ey, CRUST.r[0])
            pic.glow(ex + dx + 2, ey, CRUST.r[0])
            pic.glow(ex + dx, ey, HOT)
            pic.glow(ex + dx + 1, ey, HOT)
        else:
            pic.px(ex + dx, ey + 1, EMBER)
            pic.px(ex + dx + 1, ey + 1, EMBER)
    if p["mouth"] > 0.2:
        mx, my = ex + 0.5, ey + 3.5
        for k in range(int(1 + p["mouth"] * 2)):
            pic.line((mx + k * 0.3, my + k), (mx + 3 - k * 0.3, my + k), EMBER if k == 0 else HOT)


def _shot(pic, x, y, k):
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            d = math.hypot(dx, dy)
            if d <= 2.6:
                pic.glow(x + dx, y + dy, HOT if d < 1.1 else MELT.r[3] if d < 2.0 else RED)
    pic.glow(x - 1, y - 1, CRUST.r[1])
    for j in range(4):
        pic.glow(x - 4 - j * 2, y + j * 0.5 + (j % 2), EMBER if j % 2 else RED)


def _puddle(pic, b, p):
    cx, base = b["cx"], b["base"]
    cv = pic.cv
    m = b["mask"]
    tone = np.clip(P.lit_tone(cv, cx, base - 2, b["rx"], 3, 0.1), 1, 3)
    pic.lay(m, tone, STONE, sep=False)
    for k, dx in enumerate((-6, -2, 3, 7)):
        if (k + int(p["t"] * 4)) % 3:
            pic.px(cx + dx, base - 2 - (k % 2), EMBER)
    pic.px(cx + 1, base - 3, RED)


SPEC = dict(mat=MELT, r=10.0, inside=_inside, face=_face, shot=_shot, puddle=_puddle)
ANIMS = S.anims()


def draw(p):
    return S.draw(SPEC, p)

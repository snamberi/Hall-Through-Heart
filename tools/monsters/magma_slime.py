"""The magma slime: a heavy blob of molten rock under a skin of cooling
crust that breaks into dark plates, the orange melt glowing in the cracks
between them and dripping from its lip. It squashes and stretches as it
hops; it swells, opens a glowing maw and spits a gob of lava; struck, its
plates jolt apart and the glow flares; it dies slumping into a puddle that
cools to black stone with a few last embers.
"""
import math

import numpy as np

import monster_kit as K
from monster_kit import C, ramp, ellipse, polygon

SIZE = 96
CRUST = ramp("6a5a56", "4e4240", "38302e", "262020", "181414")
MELT = ramp("fff0a0", "ffc040", "ff8020", "d04010", "8a2008")
OUT = C("120a08")


def pose(**kw):
    p = dict(bx=0.0, sx=1.0, sy=1.0, air=0.0, mouth=0.0, glow=0.5, split=0.0, melt=0.0, cool=0.0, gob=0.0, drip=0.0)
    p.update(kw)
    return p


ANIMS = {
    "idle": [pose(sy=1.0, glow=0.4), pose(sx=1.03, sy=0.97, glow=0.55, drip=0.3), pose(sx=1.06, sy=0.94, glow=0.7, drip=0.6), pose(sx=1.03, sy=0.97, glow=0.55, drip=0.9)],
    "walk": [pose(sx=1.15, sy=0.82), pose(sx=0.9, sy=1.15, air=0.3, bx=2), pose(sx=0.88, sy=1.18, air=0.8, bx=5), pose(sx=0.95, sy=1.08, air=1.0, bx=8),
             pose(sx=1.0, sy=1.0, air=0.7, bx=10), pose(sx=1.05, sy=0.95, air=0.3, bx=12), pose(sx=1.2, sy=0.78, bx=13), pose(sx=1.08, sy=0.92, bx=13)],
    "windup": [pose(sx=1.0 + k * 0.04, sy=1.0 + k * 0.05, glow=0.5 + k * 0.12, mouth=k * 0.15, bx=-k * 0.3) for k in (0, 1, 2, 3, 3.6, 4)],
    "lunge": [pose(sx=0.9, sy=1.12, mouth=1.0, glow=1.0, gob=0.2), pose(sx=1.15, sy=0.86, mouth=1.0, glow=1.0, gob=0.6, bx=-2),
              pose(sx=1.1, sy=0.9, mouth=0.6, glow=0.8, gob=1.0, bx=-2), pose(sx=1.04, sy=0.96, mouth=0.3, glow=0.6, bx=-1), pose(glow=0.5), pose()],
    "hurt": [pose(split=1.0, glow=1.0, sx=1.1, sy=0.9, bx=-2), pose(split=0.5, glow=0.8, bx=-2), pose(split=0.1, glow=0.6, bx=-1)],
    "death": [pose(split=1.0, glow=1.0, sx=1.1, sy=0.9), pose(split=1.2, glow=0.9, melt=0.25, sx=1.25, sy=0.75), pose(split=1.4, glow=0.8, melt=0.5, sx=1.4, sy=0.55),
              pose(glow=0.6, melt=0.75, sx=1.55, sy=0.4), pose(glow=0.45, melt=1.0, sx=1.65, sy=0.3, cool=0.25), pose(glow=0.3, melt=1.0, sx=1.65, sy=0.3, cool=0.55),
              pose(glow=0.15, melt=1.0, sx=1.65, sy=0.3, cool=0.8), pose(glow=0.05, melt=1.0, sx=1.65, sy=0.3, cool=1.0)],
    "rest": [pose(sx=1.15, sy=0.8, glow=0.3), pose(sx=1.16, sy=0.79, glow=0.35), pose(sx=1.17, sy=0.78, glow=0.4), pose(sx=1.16, sy=0.79, glow=0.35)],
    "scratch": [pose(sx=1.05, sy=0.95, drip=0.5), pose(sx=0.97, sy=1.03), pose(sx=1.05, sy=0.95, drip=0.9), pose()],
    "stretch": [pose(), pose(sx=0.85, sy=1.25, glow=0.7), pose(sx=0.8, sy=1.32, glow=0.9, mouth=0.5), pose(sx=1.1, sy=0.9)],
}

# Seeds of the crust's plates over the blob (in units of its radius): each
# pixel belongs to the nearest, and the melt shows where two meet.
SEEDS = [(-0.6, -0.4), (-0.1, -0.65), (0.45, -0.45), (0.8, 0.0), (-0.85, 0.15), (-0.35, 0.1), (0.2, -0.05),
         (0.55, 0.45), (-0.55, 0.6), (0.0, 0.55), (0.95, 0.5), (-0.95, -0.35)]

# (Older layout kept for reference.) Where the crust's plates sit on the blob (in units of its radius), each
# a rough polygon; between them the melt shows through.
PLATES = [
    [(-0.85, -0.05), (-0.55, -0.55), (-0.18, -0.62), (-0.25, -0.15), (-0.6, 0.15)],
    [(-0.12, -0.68), (0.32, -0.7), (0.5, -0.32), (0.1, -0.2)],
    [(0.56, -0.28), (0.82, -0.18), (0.9, 0.2), (0.55, 0.25), (0.4, -0.05)],
    [(-0.5, 0.25), (-0.15, -0.05), (0.32, 0.02), (0.38, 0.4), (-0.05, 0.6), (-0.45, 0.55)],
    [(-0.95, 0.25), (-0.65, 0.3), (-0.55, 0.65), (-0.88, 0.55)],
    [(0.5, 0.35), (0.85, 0.32), (0.75, 0.62), (0.45, 0.6)],
]


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 46 + p["bx"]
    rx = 14 * p["sx"]
    ry = 12 * p["sy"]
    lift = p["air"] * 10
    cy = G - ry - lift + 1
    cv.shadow(cx, (rx + 2) * (1 - p["air"] * 0.3), alpha=int(75 - p["air"] * 25))
    glow = p["glow"]
    # The melt: a glowing body, brightest at its heart.
    blob = ellipse(cx, cy, rx, ry)
    inside = blob[0]
    d = np.sqrt(((K.XX - cx) / rx) ** 2 + ((K.YY - cy) / ry) ** 2)
    heat = np.clip(1.0 - d + glow * 0.5, 0, 1)
    tone = np.select([heat > 0.85, heat > 0.6, heat > 0.35, heat > 0.15], [0, 1, 2, 3], 4)
    for k in range(5):
        cv.flat(inside & (tone == k), MELT[k], glow=True)
    cv.body = inside.copy()
    # The crust: plates over the whole blob, the melt glowing only in the
    # cracks between them, which widen when it is struck or melting.
    cool = p["cool"]
    split = p["split"]
    if p["melt"] < 1.0:
        ux = (K.XX - cx) / rx
        uy = (K.YY - cy) / ry
        dists = np.stack([np.hypot(ux - sx, uy - sy) for sx, sy in SEEDS])
        part = np.sort(dists, axis=0)
        width = 0.07 + split * 0.09 + p["melt"] * 0.25 + (1 - np.clip(d, 0, 1)) * 0.02
        crust = inside & ((part[1] - part[0]) > width) & (d < 0.97 - p["melt"] * 0.4)
        nz = np.sqrt(np.clip(1 - d * d, 0, 1))
        lit = ux * K.LIGHT[0] + uy * K.LIGHT[1] + nz * K.LIGHT[2]
        which = np.argmin(dists, axis=0)
        jitter = (which * 37 % 5) * 0.05 - 0.1
        lit = lit + jitter
        tone = np.select([lit > 0.8, lit > 0.5, lit > 0.15, lit > -0.25], [0, 1, 2, 3], 4)
        for k in range(5):
            m = crust & (tone == k)
            cv.rgba[m] = CRUST[k]
            cv.glow[m] = False
        # Plates lift a little at their edges: a lit lip along each crack.
        lip = crust & ~np.roll(crust, 1, axis=0)
        cv.rgba[lip & (uy < 0.3)] = CRUST[0]
    if cool > 0:
        # Cooling to stone: the melt dulls from the edge inwards.
        stone = inside & (d > 1.0 - cool * 1.1)
        cv.rgba[stone] = CRUST[2]
        cv.glow[stone] = False
    # The maw opening, deep and white-hot.
    if p["mouth"] > 0.1:
        m = ellipse(cx + rx * 0.55, cy + ry * 0.1, 2.5 + p["mouth"] * 1.5, 1 + p["mouth"] * 2.2)[0]
        cv.flat(m & inside, MELT[0], glow=True)
        cv.flat(ellipse(cx + rx * 0.55, cy + ry * 0.1, 1.2 + p["mouth"], 0.5 + p["mouth"])[0] & inside, C("ffffff"), glow=True)
    # Eyes: two slits of brighter melt in the crust.
    if p["melt"] < 0.5 and cool == 0:
        for dx in (0.25, 0.5):
            ex, ey = cx + rx * dx, cy - ry * 0.25
            cv.line((ex - 1, ey), (ex + 1, ey - 0.5), MELT[0], glow=True)
    # A drip running from the lip.
    if p["drip"] > 0:
        x = cx - rx * 0.3
        y0 = cy + ry * 0.7
        for k in range(int(2 + p["drip"] * 4)):
            cv.put(x, y0 + k, MELT[1 if k < 3 else 2], glow=True)
    # The spat gob flying ahead.
    if p["gob"] > 0:
        gx = cx + rx + 4 + p["gob"] * 18
        gy = cy - 2 - math.sin(p["gob"] * math.pi) * 6
        g = ellipse(gx, gy, 3.2, 2.8)[0]
        cv.flat(g, MELT[1], glow=True)
        cv.flat(ellipse(gx - 0.8, gy - 0.8, 1.4, 1.2)[0], MELT[0], glow=True)
        for k in range(4):
            cv.put(gx - 4 - k * 2, gy + (k % 2), MELT[2 + (k > 1)], glow=True)
    # Embers rising off it.
    if glow > 0.6 and cool < 0.5:
        for k in range(3):
            cv.put(cx - 6 + k * 6, cy - ry - 3 - (k * 3 + int(glow * 4)) % 6, MELT[1], glow=True)
    cv.outline(OUT)
    cv.halo(MELT[2], alpha=int(70 * glow), reach=1)
    return cv.image()

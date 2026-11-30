"""The ember wisp: a floating flame with a dark, glowing ember for a heart
and two bright eyes in it. Its fire is drawn frame by frame as licking
tongues that rise, split and fall back, shedding sparks. It swells and
shakes white-hot before it bursts in a ring of flame; struck, it gutters;
it dies sinking to a coal that smoulders out.
"""
import math

import numpy as np

import monster_kit as K
from monster_kit import C, ramp, ellipse

SIZE = 96
FIRE = ramp("fffbe0", "ffe070", "ffa830", "f06a18", "b0300c")
CORE = ramp("6a3020", "4a2018", "301410", "200c0a", "140806")
EYE = C("fff8d0")
OUT = C("3a0e04")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, size=1.0, heat=0.5, shake=0.0, burst=0.0, gutter=0.0, sink=0.0, coal=0.0, eye=1.0, lean=0.0)
    p.update(kw)
    return p


ANIMS = {
    "idle": [pose(t=k / 4, by=-math.sin(k / 4 * math.tau)) for k in range(4)],
    "walk": [pose(t=k / 8, by=-math.sin(k / 8 * math.tau) * 1.5, lean=-1.5) for k in range(8)],
    "windup": [pose(t=k / 6, size=1.0 + k * 0.06, heat=0.5 + k * 0.1, shake=k * 0.4) for k in range(6)],
    "lunge": [pose(t=0.1, size=1.4, heat=1.0, burst=0.25), pose(t=0.3, size=0.9, heat=1.0, burst=0.5), pose(t=0.5, size=0.6, heat=0.9, burst=0.75),
              pose(t=0.7, size=0.5, heat=0.7, burst=1.0), pose(t=0.85, size=0.7, heat=0.6), pose(t=1.0, size=0.9, heat=0.5)],
    "hurt": [pose(t=0.2, size=0.75, gutter=1.0, eye=0.0, bx=-2), pose(t=0.5, size=0.85, gutter=0.5, eye=0.0, bx=-1), pose(t=0.8, size=0.95, gutter=0.2)],
    "death": [pose(t=0.1, size=0.9, gutter=1.0, eye=0.0), pose(t=0.3, size=0.75, gutter=1.0, eye=0.0, sink=0.2), pose(t=0.5, size=0.6, gutter=1.0, eye=0.0, sink=0.45),
              pose(t=0.7, size=0.45, gutter=1.0, eye=0.0, sink=0.7, coal=0.3), pose(t=0.9, size=0.3, gutter=1.0, eye=0.0, sink=0.9, coal=0.6),
              pose(t=0.1, size=0.15, gutter=1.0, eye=0.0, sink=1.0, coal=0.85), pose(t=0.3, size=0.0, eye=0.0, sink=1.0, coal=1.0),
              pose(t=0.5, size=0.0, eye=0.0, sink=1.0, coal=1.0, heat=0.0)],
    "rest": [pose(t=k / 4, size=0.8, heat=0.3, by=4, eye=0.5) for k in range(4)],
    "scratch": [pose(t=k / 4, lean=(1 if k % 2 else -1) * 2) for k in range(4)],
    "stretch": [pose(t=0.0), pose(t=0.3, size=1.2), pose(t=0.6, size=1.3, heat=0.8), pose(t=0.9, size=1.05)],
}


def _flame_field(cx, base, size, t, lean, gutter):
    """A field of heat over the frame: a teardrop of fire whose top is torn
    into tongues that rise and fall with the time `t`."""
    ux = (K.XX - cx) / (11 * size)
    uy = (K.YY - base) / (13 * size)
    up = np.clip(-uy, 0, 3)
    # The flame narrows as it rises; its edge licks side to side in tongues.
    sway = np.sin(up * 3.2 - t * math.tau * 2) * 0.22 * up + lean * 0.08 * up
    half = np.where(uy > 0, np.sqrt(np.clip(1 - uy * uy, 0, 1)), np.clip(1.0 - up * 0.55, 0, 1))
    tongues = 0.5 + 0.5 * np.sin((ux - sway) * 9 + t * math.tau * 3)
    reach = 1.0 - up * (0.25 + 0.35 * tongues) * (1 + gutter * 0.8)
    heat = np.where(half > 0.04, 1.0 - np.abs(ux - sway) / np.maximum(half, 0.04), -1.0)
    heat = np.minimum(heat, reach * 1.6)
    heat = np.where(uy > 0, np.minimum(heat, 1.0 - uy * uy), heat)
    return heat


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 46 + p["bx"] + (math.sin(p["t"] * 40) * p["shake"])
    base = G - 24 + p["by"] + p["sink"] * 20
    size = p["size"]
    heat_k = p["heat"]
    if p["coal"] < 1 or heat_k > 0:
        cv.shadow(cx, 7 + size * 4, alpha=40)
    if size > 0.05:
        heat = _flame_field(cx, base, size, p["t"], p["lean"], p["gutter"])
        hot = heat + heat_k * 0.25
        layers = [(0.05, FIRE[4]), (0.25, FIRE[3]), (0.45, FIRE[2]), (0.65, FIRE[1]), (0.82, FIRE[0])]
        for threshold, colour in layers:
            m = hot > threshold
            cv.flat(m, colour, glow=True)
        # The ember heart, dark with a red glow, and its eyes.
        core = ellipse(cx + 1, base + 3 * size, 4.5 * size + 0.5, 4 * size + 0.5)
        cv.paint(core, CORE)
        cv.glow[core[0]] = False
        cv.flat(ellipse(cx + 2, base + 4 * size, 2.5 * size, 2 * size)[0] & core[0], FIRE[3], glow=True)
        if p["eye"] > 0.3 and size > 0.5:
            for dx in (0.5, 3.5):
                cv.put(cx + dx * size, base + 1.5 * size, EYE, glow=True)
                cv.put(cx + dx * size, base + 2.5 * size, FIRE[1], glow=True)
    # The coal it dies to.
    if p["coal"] > 0:
        coal = ellipse(cx + 1, G - 2, 4, 2.4)
        cv.paint(coal, CORE)
        if heat_k > 0 or p["coal"] < 1:
            for (dx, dy) in ((-1, -1), (1, 0), (2, -1)):
                cv.put(cx + 1 + dx, G - 2 + dy, FIRE[3] if p["coal"] < 0.9 else FIRE[4], glow=True)
    # Sparks shed upward.
    if size > 0.2:
        for k in range(4):
            phase = (p["t"] * 1.7 + k * 0.27) % 1.0
            x = cx - 6 + k * 4 + math.sin(phase * 6 + k) * 2
            y = base - 14 * size - phase * 14
            cv.put(x, y, FIRE[1] if phase < 0.5 else FIRE[3], glow=True)
    # The burst: a ring of flame tongues thrown outward.
    if p["burst"] > 0:
        r = 6 + p["burst"] * 22
        for k in range(14):
            a = k / 14 * math.tau + p["burst"] * 0.3
            for j in range(5):
                rr = r - j * 1.6
                x = cx + math.cos(a) * rr
                y = base + math.sin(a) * rr * 0.75
                cv.put(x, y, FIRE[min(j, 4)] if p["burst"] < 0.8 else FIRE[min(j + 2, 4)], glow=True)
    cv.outline(OUT, skip_glow=False)
    cv.halo(FIRE[2], alpha=int(60 + 50 * heat_k), reach=2)
    return cv.image()

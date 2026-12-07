"""The ember wisp: a living flame drifting a hand's height off the ground,
red at its edge, orange through, yellow-white at its core, its top torn
into tongues that lick up, split and fall back. In its heart floats a dark
coal with two bright eyes in it, and a few sparks always rise off it. It
swells and shakes white-hot, then bursts in a ring of fire; struck, it
gutters low; it dies sinking to a coal that smoulders out.
Seen as the world is, from the side and a little above.
"""
import math

import monster_paint as P

SIZE = 96
G = P.GROUND
RED = P.ramp("f07040", "c8381c", "8a2018")
ORANGE = P.ramp("ffc060", "ff8a28", "e05a1c")
YELLOW = P.ramp("fffce0", "fff0a0", "ffd060")
COAL = P.ramp("6a4a44", "3a2a2c", "1e161a")
EYE = P.H("fff8d0")
SPARK = P.H("ffe080")
SPARK2 = P.H("ff9a30")
SMOKE = P.ramp("7a7276", "58525a", "3a3640")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, size=1.0, heat=0.5, shake=0.0, burst=0.0, gutter=0.0, sink=0.0, coal=0.0, eye=1.0, lean=0.0)
    p.update(kw)
    return p


ANIMS = {
    "idle": [pose(t=k / 4, by=-math.sin(k / 4 * math.tau)) for k in range(4)],
    "walk": [pose(t=k / 8, by=-math.sin(k / 8 * math.tau) * 1.5, lean=-1.5) for k in range(8)],
    "windup": [pose(t=k / 6, size=1.0 + k * 0.06, heat=0.5 + k * 0.1, shake=k * 0.4) for k in range(6)],
    "lunge": [pose(t=0.1, size=1.35, heat=1.0, burst=0.25), pose(t=0.3, size=0.9, heat=1.0, burst=0.5), pose(t=0.5, size=0.6, heat=0.9, burst=0.75),
              pose(t=0.7, size=0.5, heat=0.7, burst=1.0), pose(t=0.85, size=0.7, heat=0.6), pose(t=1.0, size=0.9, heat=0.5)],
    "hurt": [pose(t=0.2, size=0.75, gutter=1.0, eye=0.0, bx=-2), pose(t=0.5, size=0.85, gutter=0.5, eye=0.0, bx=-1), pose(t=0.8, size=0.95, gutter=0.2)],
    "death": [pose(t=0.1, size=0.9, gutter=1.0, eye=0.0), pose(t=0.3, size=0.75, gutter=1.0, eye=0.0, sink=0.2),
              pose(t=0.5, size=0.6, gutter=1.0, eye=0.0, sink=0.45), pose(t=0.7, size=0.45, gutter=1.0, eye=0.0, sink=0.7, coal=0.3),
              pose(t=0.9, size=0.3, gutter=1.0, eye=0.0, sink=0.9, coal=0.6), pose(t=0.1, size=0.15, gutter=1.0, eye=0.0, sink=1.0, coal=0.85),
              pose(t=0.3, size=0.0, eye=0.0, sink=1.0, coal=1.0), pose(t=0.5, size=0.0, eye=0.0, sink=1.0, coal=1.0, heat=0.0)],
    "rest": [pose(t=k / 4, size=0.8, heat=0.3, by=4, eye=(0.0 if k in (2, 3) else 1.0)) for k in range(4)],
    "scratch": [pose(t=k / 4, lean=(1 if k % 2 else -1) * 2) for k in range(4)],
    "stretch": [pose(t=0.0), pose(t=0.3, size=1.2), pose(t=0.6, size=1.3, heat=0.8), pose(t=0.9, size=1.05)],
}


def _flame(cx, base, w, h, t, lean, phase=0.0, tongues=True):
    """The outline of a flame: a round bottom narrowing to a swaying tip,
    with tongues licking up off its shoulders."""
    pts = []
    n = 22
    for k in range(n + 1):
        s = k / n  # round the flame from the tip down one side and up the other
        a = s * math.tau
        y = -math.cos(a)  # 1 at the bottom... -1 at the top
        side = math.sin(a)
        up = (1 - y) / 2  # 0 bottom, 1 tip
        hw = w * (1.0 if up < 0.45 else max(0.08, (1 - (up - 0.45) / 0.55)) ** 1.1)
        sway = math.sin(t * math.tau + up * 3 + phase) * up * 2.2 + lean * up
        x = cx + side * hw * 1.0 + sway
        yy = base - (1 - y) / 2 * h
        pts.append((x, yy))
    out = [pts]
    if tongues:
        for k, (off, ph) in enumerate(((-0.55, 0.0), (0.5, 0.45), (-0.1, 0.75))):
            life = (t + ph + phase) % 1.0
            rise = math.sin(life * math.pi)
            if rise < 0.15:
                continue
            bx = cx + w * off + lean * 0.6
            by = base - h * (0.55 + 0.1 * k)
            tip = (bx + math.sin(life * 5) * 1.5 + lean, by - h * 0.45 * rise)
            out.append([(bx - 2.0, by + 1.5), tip, (bx + 2.0, by + 1.5)])
    return out


def draw(p):
    pic = P.Pic()
    t = p["t"]
    size = p["size"]
    cx = 46 + p["bx"] + math.sin(t * 40) * p["shake"]
    float_h = 10 * (1 - p["sink"])
    base = G - float_h + p["by"]
    if size > 0.05:
        pic.shadow(46, 6 * max(0.4, size), alpha=int(40 + 20 * size))
    w = 6.5 * size * (1 - p["gutter"] * 0.25)
    h = 20 * size * (1 - p["gutter"] * 0.35)
    lean = p["lean"] - p["gutter"] * 1.5
    hot = p["heat"]
    if size > 0.05:
        for shape in _flame(cx, base, w, h, t, lean):
            pic.poly(shape, RED, bias=0.1)
        for shape in _flame(cx + 0.3, base - 1.0, w * 0.7, h * 0.72, t, lean, 0.3, tongues=size > 0.5):
            pic.poly(shape, ORANGE, sep=False, bias=0.1)
        core_k = 0.32 + hot * 0.2
        pic.poly(_flame(cx + 0.5, base - 1.5, w * core_k, h * core_k * 1.05, t, lean, 0.6, tongues=False)[0], YELLOW, sep=False, bias=0.1)
    # The coal heart and its eyes.
    coal_r = 3.0 * max(0.55, min(1.0, size)) if size > 0.05 else 0
    hy = base - h * 0.3
    if p["coal"] > 0:
        # Sunk to the ground: a lump of coal, last embers, a thread of smoke.
        cy = G - 2
        pic.blob(46, cy, 3.6, 2.2, COAL, bias=0.1)
        fade = p["coal"]
        if p["heat"] > 0:
            for dx, dy in ((-1, 0), (1, -1), (2, 0)):
                pic.px(46 + dx, cy + dy, SPARK2 if fade < 0.9 else ORANGE.r[2])
        for k in range(3 if p["heat"] else 2):
            y = cy - 4 - k * 3 - t * 2
            pic.px(46 + math.sin(k + t * 6) * 1.2, y, SMOKE.r[2 + k % 2], solid_only=False)
    elif coal_r:
        pic.blob(cx + 0.5 + lean * 0.3, hy, coal_r, coal_r * 0.9, COAL, bias=0.2)
        ex, ey = cx + 0.5 + lean * 0.3, hy
        if p["eye"] > 0.5:
            pic.glow(ex - 1, ey, EYE)
            pic.glow(ex + 1.5, ey, EYE)
        else:
            pic.px(ex - 1, ey + 0.5, SPARK2)
            pic.px(ex + 1.5, ey + 0.5, SPARK2)
    # Sparks rising off it.
    if size > 0.3:
        for k in range(3):
            life = (t * 2 + k / 3) % 1.0
            x = cx + (k - 1) * 3 + math.sin(life * 6 + k) * 1.5
            y = base - h - 1 - life * 8
            if y > 2:
                pic.glow(x, y, SPARK if k % 2 else SPARK2)
    # The burst: a ring of fire thrown out round it.
    if p["burst"]:
        r = 4 + p["burst"] * 15
        for k in range(32):
            a = k / 32 * math.tau
            x, y = cx + math.cos(a) * r, base - h * 0.3 + math.sin(a) * r * 0.55
            if k % 4 != 3 and 1 < x < P.F - 2 and 1 < y < P.F - 2:
                pic.glow(x, y, YELLOW.r[3] if p["burst"] < 0.6 and k % 2 else ORANGE.r[3] if k % 2 else RED.r[3])
    return pic.finish()

"""The ember wisp: a living flame drifting a hand's height off the ground.
Its body is a round-bottomed flame, red at the edge, orange through and
white-yellow at the heart, its top torn into tongues that lick up and
stream back, with two small flicks of flame for arms. In its heart floats
a dark coal, cracked with fire, with two bright eyes in it, and sparks
always rise off it. It swells and shakes white-hot, then bursts in a ring
of fire; struck, it gutters low; it dies sinking to a coal on the ground
that smoulders out. Seen as the world is, from the side and a little
above, facing right.
"""
import math

import monster_paint as P

SIZE = 96
G = P.GROUND
RED = P.ramp("f2683a", "c8341a", "861c16")
ORANGE = P.ramp("ffc25a", "ff8c26", "e2581a")
YELLOW = P.ramp("fffde6", "fff0a2", "ffd25e")
COAL = P.ramp("6e4c44", "3c2a2a", "1e1618")
SMOKE = P.ramp("8a8286", "625c62", "3e3a42")
EYE = P.H("fffbe0")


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


def _flame(cx, base, w, h, t, lean, phase=0.0, lick=1.0):
    """A flame's outline: a round bottom of radius w, narrowing to a tip h
    above its base that sways, its upper edges waving like licking fire."""
    right, left = [], []
    n = 16
    for k in range(n + 1):
        d = k / n * h
        u = d / h
        if d < w:
            hw = math.sqrt(max(0.0, w * w - (w - d) ** 2))
        else:
            hw = w * ((h - d) / (h - w)) ** 1.15
        if u > 0.45:
            hw *= 1 + 0.32 * lick * math.sin(d * 1.4 - t * math.tau * 2 + phase)
        sway = math.sin(t * math.tau + u * 3 + phase) * u * 2.0 + lean * u * 1.2
        right.append((cx + hw + sway, base - d))
        left.append((cx - hw + sway, base - d))
    return right + left[::-1]


def _done(pic):
    return P.snap(pic.finish(), [RED, ORANGE, YELLOW, COAL, SMOKE], [EYE])


def draw(p):
    pic = P.Pic()
    t, sz, heat = p["t"], p["size"], p["heat"]
    shake = (1 if int(t * 12) % 2 else -1) * min(1.0, p["shake"])
    cx = 46 + p["bx"] + shake
    gut = p["gutter"]
    lean = p["lean"] - gut * 2.0
    base = G - 9 + p["by"] + p["sink"] * 8
    pic.shadow(46 + p["bx"], 3 + 4 * max(sz, 0.4), alpha=int(40 + p["sink"] * 15))
    if p["coal"] > 0:
        # The coal it leaves on the ground, its last embers going out, smoke rising.
        c = p["coal"]
        pic.blob(cx, G - 2, 3.2, 2.2, COAL, bias=0.2)
        for k, (dx, dy) in enumerate(((-1, -3), (1, -2), (2, -3))):
            if k < 3 - int(c * 3) or heat > 0.3:
                pic.px(cx + dx, G + dy, ORANGE.r[3] if k else RED.r[3])
        for k in range(3):
            life = (t + k / 3) % 1.0
            pic.glow(cx - 1 + math.sin(life * 5 + k) * 1.5, G - 6 - life * 10 - k, SMOKE.r[3] if k % 2 else SMOKE.r[2])
    if sz <= 0.05:
        return _done(pic)
    w, h = 6.4 * sz, 19 * sz * (1 - gut * 0.25)
    # Arms: two small flicks off its sides, flung wide as it bursts.
    for side in (-1, 1):
        fl = 1 + p["burst"] * 0.8
        root = (cx + side * w * 0.75, base - h * 0.38)
        tip = (root[0] + side * 4.5 * sz * fl, root[1] - 4.0 * sz * fl + math.sin(t * math.tau + side) * 1.0)
        pic.tube([root, ((root[0] + tip[0]) / 2 + side * 0.5, root[1] - 0.5), tip], 2.6 * sz + 0.6, 0.6, RED, sep=False, lo=2, hi=4)
    pic.form(_flame(cx, base, w, h, t, lean), RED, bias=0.1, lo=2, hi=4)
    hot = 0.6 + heat * 0.5
    pic.form(_flame(cx + 0.3, base - 0.8, w * 0.7, h * 0.72 * hot, t, lean * 0.8, 0.8, 0.7), ORANGE, sep=False, lo=2, hi=4)
    pic.form(_flame(cx + 0.5, base - 1.5, w * 0.42 * hot, h * 0.45 * hot, t, lean * 0.6, 1.6, 0.4), YELLOW, sep=False, lo=3, hi=4)
    # Tongues torn off its tip, rising and fading.
    for k, ph in enumerate((0.0, 0.5)):
        life = (t + ph) % 1.0
        x = cx + lean * 1.2 + math.sin(life * 4 + k) * 1.5 - life * 1.5
        y = base - h - 2 - life * 6 * sz
        if life < 0.7:
            pic.glow(x, y, ORANGE.r[3] if life < 0.35 else RED.r[3])
            pic.glow(x, y + 1, RED.r[2])
    # The coal heart with its eyes.
    ccx, ccy = cx + 0.8 + lean * 0.3, base - w * 1.05
    cr = max(1.6, 3.3 * sz)
    pic.blob(ccx, ccy, cr, cr * 0.9, COAL, bias=0.2)
    pic.line((ccx - cr * 0.5, ccy + cr * 0.4), (ccx - cr * 0.1, ccy + cr * 0.75), ORANGE.r[2])
    if p["eye"] > 0.5:
        for dx in (0.2, 2.2):
            pic.glow(ccx + dx, ccy - 1, EYE)
            pic.glow(ccx + dx, ccy, YELLOW.r[2])
    else:
        pic.line((ccx, ccy), (ccx + 3, ccy), ORANGE.r[2])
    # Sparks rising.
    for k in range(3):
        life = (t + k / 3) % 1.0
        pic.glow(cx - 4 + k * 4 + math.sin(life * 6 + k * 2) * 1.5, base - h * 0.6 - life * 14, YELLOW.r[2] if k % 2 else ORANGE.r[3])
    if p["burst"] > 0:
        # A ring of fire racing out from it.
        b = p["burst"]
        rr = 5 + b * 15
        for k in range(18):
            if (k + int(b * 4)) % 3 == 0:
                continue
            a = k / 18 * math.tau
            x, y = ccx + math.cos(a) * rr, ccy + math.sin(a) * rr * 0.55
            if 2 <= x < P.F - 3 and 2 <= y <= G:
                pic.glow(x, y, YELLOW.r[2] if b < 0.6 else ORANGE.r[3])
                pic.glow(x, y + 1, RED.r[3])
    return _done(pic)

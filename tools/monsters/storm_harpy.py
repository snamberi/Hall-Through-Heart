"""The storm harpy: half woman, half bird. Broad ragged wings in place of
arms, slate-blue feathers edged with white; a feathered breast and
haunches; scaled bird legs ending in hooked yellow talons; a sharp pale
face under a wild mane of white hair that crackles with sparks. It beats
its wings to hover, climbs, then folds them and dives talons first with
lightning streaking behind; struck, its feathers fly; it dies falling in a
tumble of loose feathers. Wing tip to wing tip it stays inside one tile.
Seen three-quarters from the front, head turned the way it flies.
"""
import math

import monster_paint as P

SIZE = 96
G = P.GROUND
FEATHER = P.ramp("a8bcd8", "6a7ea4", "3e4a6a")
EDGE = P.H("eef4ff")
SKIN = P.ramp("f0dcd0", "c8a8a0", "8a6e70")
HAIR = P.ramp("ffffff", "d0dcec", "8c9ab4")
LEG = P.ramp("e8c070", "b08a40", "6e5428")
TALON = P.H("2a2430")
EYE = P.H("ffe870")
SPARK = P.H("f4fcff")
SPARK2 = P.H("8ad0ff")

BEAT = [(1.0, 1.0), (0.3, 1.0), (-0.6, 0.85), (0.0, 0.6)]


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, wing=1.0, spread=1.0, tilt=0.0, mouth=0.0, eye=1.0, legs=0.0, bolt=0.0, fly=0.0, ground=0.0, flat=0.0,
             spin=0.0)
    p.update(kw)
    return p


def _beat(n, by=0.0, tilt=0.0):
    out = []
    for k in range(n):
        s = k / n * len(BEAT)
        i = int(s) % len(BEAT)
        j = (i + 1) % len(BEAT)
        f = s - int(s)
        out.append(pose(t=k / n, wing=P.lerp(BEAT[i][0], BEAT[j][0], f), spread=P.lerp(BEAT[i][1], BEAT[j][1], f), tilt=tilt,
                        by=by + math.sin(k / n * math.tau) * 1.5))
    return out


ANIMS = {
    "idle": _beat(4),
    "walk": _beat(8, tilt=0.6),
    "windup": [pose(t=k / 6, wing=1.0 + k * 0.03, spread=1.0, tilt=-0.4 - k * 0.1, by=-k * 1.0, mouth=k / 5, legs=k / 5) for k in range(6)],
    "lunge": [pose(t=0.0, wing=0.7, spread=0.35, tilt=2.0, bx=2, by=2, legs=1.0, bolt=0.3, mouth=1),
              pose(t=0.2, wing=0.65, spread=0.3, tilt=2.4, bx=6, by=6, legs=1.0, bolt=0.7, mouth=1),
              pose(t=0.4, wing=-0.4, spread=0.8, tilt=1.2, bx=8, by=7, legs=1.0, bolt=1.0, mouth=1),
              pose(t=0.6, wing=-0.6, spread=0.9, tilt=0.5, bx=6, by=4, legs=0.5, bolt=0.5), pose(t=0.8, wing=0.4, spread=1.0, bx=3, by=1),
              pose(t=1.0, wing=1.0, spread=1.0)],
    "hurt": [pose(t=0.1, wing=-0.5, spread=0.4, tilt=-1.4, bx=-3, eye=0.0, mouth=1, fly=1.0), pose(t=0.4, wing=-0.2, spread=0.6, tilt=-0.7, bx=-2, eye=0.0, fly=0.6),
             pose(t=0.7, wing=0.4, spread=0.85, bx=-1)],
    "death": [pose(t=0.1, wing=-0.5, spread=0.4, tilt=-1.5, eye=0.0, mouth=1, fly=1.0), pose(t=0.25, wing=0.7, spread=0.6, tilt=-2.2, eye=0.0, by=4, fly=0.8),
              pose(t=0.4, wing=0.0, spread=0.8, tilt=-1.0, eye=0.0, by=9, fly=0.6), pose(t=0.55, eye=0.0, ground=1.0, flat=0.6, fly=0.4),
              pose(t=0.7, eye=0.0, ground=1.0, flat=1.0, fly=0.2), pose(t=0.8, eye=0.0, ground=1.0, flat=1.0),
              pose(t=0.9, eye=0.0, ground=1.0, flat=1.0), pose(t=1.0, eye=0.0, ground=1.0, flat=1.0)],
    "rest": [pose(t=k / 4, ground=1.0, wing=-0.9, spread=0.3, eye=(0.0 if k in (2, 3) else 1.0)) for k in range(4)],
    "scratch": [pose(ground=1.0, wing=-0.9, spread=0.3, tilt=0.8), pose(ground=1.0, wing=-0.6, spread=0.4, tilt=-0.4),
                pose(ground=1.0, wing=-0.9, spread=0.3, tilt=0.8), pose(ground=1.0, wing=-0.9, spread=0.3)],
    "stretch": [pose(ground=1.0, wing=-0.9, spread=0.3), pose(ground=1.0, wing=0.3, spread=0.9), pose(ground=1.0, wing=0.9, spread=1.0, mouth=1),
                pose(ground=1.0, wing=-0.9, spread=0.3)],
}


def _wing(pic, sh, side, raise_, spread, mat, drop=0.0):
    """Arm out to the wrist, then a fan of long flight feathers hanging from
    it, each a ragged point edged in white."""
    def at(o, ang, ln):
        r = math.radians(ang)
        return (o[0] + side * math.cos(r) * ln, o[1] - math.sin(r) * ln + drop * ln * 0.15)
    a = raise_ * 55
    wrist = at(sh, a, 6.4)
    k = 0.55 + 0.45 * spread
    tips = [at(wrist, a - 5 - 25 * (1 - spread) - j * (20 + 6 * spread), (11.5 - j * 1.3) * k) for j in range(5)]
    hip = (sh[0] + side * 0.5, sh[1] + 6)
    pts = [sh, wrist]
    for j, tp in enumerate(tips):
        pts.append(tp)
        if j < len(tips) - 1:
            pts.append(P.lerp2(P.lerp2(tp, tips[j + 1], 0.5), wrist, 0.3))
    pts.append(P.lerp2(tips[-1], hip, 0.5))
    pts.append(hip)
    pic.poly(pts, mat, bias=0.15)
    # Each flight feather parted from the next by a dark line from the
    # notch toward the wrist.
    for j in range(len(tips) - 1):
        notch = P.lerp2(P.lerp2(tips[j], tips[j + 1], 0.5), wrist, 0.3)
        pic.line(notch, P.lerp2(notch, wrist, 0.55), mat.r[1], True)
    # The coverts: a lighter scalloped band along the arm.
    for j in range(4):
        q = P.lerp2(sh, wrist, 0.2 + j * 0.25)
        c = P.lerp2(q, P.lerp2(tips[1], tips[2], 0.5), 0.22)
        pic.blob(c[0], c[1], 1.6, 1.4, mat, sep=False, lo=3, hi=4)
    pic.line(sh, wrist, mat.r[4], True)
    # White tips on the flight feathers.
    for tp in tips:
        pic.line(P.lerp2(wrist, tp, 0.8), P.lerp2(wrist, tp, 0.95), EDGE, True)


def draw(p):
    pic = P.Pic()
    t = p["t"]
    ground = p["ground"]
    tilt = p["tilt"]
    cx = 46 + p["bx"]
    cy = (G - 22 + p["by"]) if not ground else G - 13 + p["flat"] * 6
    pic.shadow(46 + p["bx"] * 0.6, 8 if not ground else 10, alpha=55 if not ground else 70)
    # Lightning streaking behind the dive.
    if p["bolt"]:
        x, y = cx - 3, cy - 1
        for k in range(int(3 + p["bolt"] * 5)):
            nx = x - 3
            ny = y - (3.5 if k % 2 == 0 else -0.5)
            for j in range(4):
                q = P.lerp2((x, y), (nx, ny), j / 4)
                if 1 < q[0] and 1 < q[1]:
                    pic.glow(q[0], q[1], SPARK)
                    pic.glow(q[0] + 1, q[1], SPARK2)
            x, y = nx, ny
    shl, shr = (cx - 3.0, cy - 3.5), (cx + 3.0, cy - 3.5)
    if ground:
        f = p["flat"]
        w = -0.2 if f else p["wing"]
        sp = 0.6 + f * 0.4 if f else p["spread"]
        _wing(pic, shl, -1, w, sp, P.far(FEATHER), drop=f)
    else:
        _wing(pic, shl, -1, p["wing"], p["spread"], P.far(FEATHER))
    # Legs: feathered haunches, scaled shins, hooked talons; forward in a dive.
    lf = p["legs"]
    for dx, near in ((-1.6, False), (1.6, True)):
        hip = (cx + dx * 0.8, cy + 4)
        if ground and p["flat"]:
            knee, foot = (hip[0] + dx * 2.5, hip[1] + 3), (hip[0] + dx * 4.5, hip[1] + 4.5)
        else:
            knee = (hip[0] + dx * 0.6 + lf * 3, hip[1] + 4 - lf * 1.0)
            foot = (knee[0] - 0.5 + lf * 3.5, (knee[1] + 4.5 - lf * 1.5) if not ground else G - 1)
        m = LEG if near else P.far(LEG)
        pic.blob(hip[0], hip[1] + 1, 2.0, 2.4, FEATHER if near else P.far(FEATHER), sep=False)
        pic.bone([(hip[0], hip[1] + 2), knee, foot], [1.4, 1.2, 1.0], m)
        for j in range(3):
            a = 0.2 + j * 0.6 + lf * 0.6
            pic.line(foot, (foot[0] + math.cos(a) * 2.0 * (1 if j else -1), foot[1] + math.sin(a) * 1.2), TALON, False)
    # Feathered breast and the pale shoulders above it.
    pic.blob(cx, cy + 1, 3.6, 5.0, FEATHER, bias=0.15)
    pic.blob(cx + 0.5, cy - 2.5, 3.0, 2.2, SKIN, sep=False, bias=0.2)
    # Scalloped rows of breast feathers.
    for row in range(3):
        y = cy + 0.5 + row * 1.8
        for j in range(-1, 2):
            x = cx + j * 2.0 + (row % 2)
            pic.px(x, y, FEATHER.r[1])
            pic.px(x - 1, y - 1, FEATHER.r[4])
    # The head, turned the way it flies, under a wild white mane.
    hx, hy = cx + 1.0 + tilt * 0.7, cy - 7.5 + abs(tilt) * 0.5
    for j in range(5):
        a = math.radians(150 + j * 22)
        ln = 5.5 + (j % 2) * 1.5 + math.sin(t * math.tau + j) * 0.8
        pic.tube([(hx - 0.5, hy - 1), (hx - 0.5 + math.cos(a) * ln * 0.6, hy - 1 + math.sin(a) * ln * 0.6),
                  (hx - 0.5 + math.cos(a + 0.3) * ln, hy - 1 + math.sin(a + 0.3) * ln)], 2.4, 0.8, HAIR)
    pic.blob(hx, hy, 3.4, 3.6, SKIN, bias=0.2)
    pic.blob(hx + 1.2, hy + 2.2, 1.6, 1.2, SKIN, sep=False, lo=2)
    pic.tube([(hx - 2.5, hy - 2.5), (hx + 0.5, hy - 3.6), (hx + 2.5, hy - 2.4)], 2.2, 1.2, HAIR, sep=False)
    ex, ey = hx + 0.6, hy - 0.2
    if p["eye"] > 0.5:
        pic.px(ex, ey, EYE)
        pic.px(ex + 2, ey, EYE)
        pic.px(ex - 0.5, ey - 1, SKIN.r[0])
        pic.px(ex + 2.5, ey - 1, SKIN.r[0])
    else:
        pic.line((ex - 0.5, ey), (ex + 0.5, ey), SKIN.r[0])
        pic.line((ex + 1.5, ey), (ex + 2.5, ey), SKIN.r[0])
    pic.px(hx + 2.4, hy + 1, SKIN.r[1])
    if p["mouth"] > 0.3:
        pic.line((hx + 0.8, hy + 2), (hx + 2.0, hy + 2), SKIN.r[0])
        pic.px(hx + 1.4, hy + 2.6, SKIN.r[0])
    else:
        pic.line((hx + 0.8, hy + 2), (hx + 1.8, hy + 2), SKIN.r[1])
    # Sparks crackling in the mane.
    for j in range(3):
        if (j + int(t * 8)) % 2:
            a = math.radians(170 + j * 40)
            pic.glow(hx - 0.5 + math.cos(a) * 6.5, hy - 1 + math.sin(a) * 6.5, SPARK if j % 2 else SPARK2)
    # Near wing.
    if ground:
        f = p["flat"]
        w = -0.25 if f else p["wing"]
        sp = 0.6 + f * 0.4 if f else p["spread"]
        _wing(pic, shr, 1, w, sp, FEATHER, drop=f)
    else:
        _wing(pic, shr, 1, p["wing"] - 0.05, p["spread"], FEATHER)
    # Loose feathers flying when struck or falling.
    if p["fly"]:
        for j in range(int(2 + p["fly"] * 4)):
            a = j * 1.9 + p["fly"]
            r = 8 + (1 - p["fly"]) * 10 + j
            x, y = cx + math.cos(a) * r, cy - 2 + math.sin(a) * r * 0.7
            pic.glow(x, y, FEATHER.r[3])
            pic.glow(x + 1, y + 1, EDGE)
    return pic.finish()

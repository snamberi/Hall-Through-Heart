"""The carrion bat: a big, ragged bat with a furred body, tall ears, small
red eyes and bared fangs. Its wings are leather stretched between long
finger bones, torn at the edges, and beat in a full stroke: raised, swept
back, driven down and drawn in. Wing tip to wing tip it stays inside one
tile. It rears back with its wings high, then swoops down fangs first;
struck, its wings crumple; it dies dropping to the ground with its wings
spread flat. Seen as the world is, three-quarters from the front, head turned the way it flies.
"""
import math

import monster_paint as P

SIZE = 96
G = P.GROUND
FUR = P.ramp("6e544a", "463430", "2a1e1e")
LEATHER = P.ramp("84505e", "4e2838", "28121e")
FINGER = P.H("d8b0a0")
RUFF = P.ramp("d4bca4", "a08670", "5e4a3c")
EAR = P.H("e89a98")
BONE = P.H("3a2628")
EYE = P.H("ff4a3a")
FANG = P.H("f4ecdc")
MOUTH = P.H("2a1416")

# One wingbeat as how high the wings are raised (1 up in a V, 0 out level,
# -1 driven down) with how far the fingers are spread.
BEAT = [(1.0, 1.0), (0.35, 1.0), (-0.7, 0.9), (-0.1, 0.55)]


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, wing=1.0, spread=1.0, tilt=0.0, mouth=0.0, eye=1.0, ground=0.0, flat=0.0)
    p.update(kw)
    return p


def _beat(n, by=0.0):
    out = []
    for k in range(n):
        s = k / n * len(BEAT)
        i = int(s) % len(BEAT)
        j = (i + 1) % len(BEAT)
        f = s - int(s)
        out.append(pose(t=k / n, wing=P.lerp(BEAT[i][0], BEAT[j][0], f), spread=P.lerp(BEAT[i][1], BEAT[j][1], f),
                        by=by + math.sin(k / n * math.tau) * 1.5))
    return out


ANIMS = {
    "idle": _beat(4),
    "walk": [dict(f, tilt=0.6) for f in _beat(8)],
    "windup": [pose(t=k / 6, wing=1.0 + k * 0.04, spread=1.0, tilt=-0.5 - k * 0.15, by=-k * 0.8, mouth=k / 5) for k in range(6)],
    "lunge": [pose(t=0.0, wing=0.6, spread=0.4, tilt=2.0, bx=2, by=2, mouth=1), pose(t=0.2, wing=0.5, spread=0.35, tilt=2.5, bx=6, by=6, mouth=1),
              pose(t=0.4, wing=-0.3, spread=0.8, tilt=1.5, bx=8, by=7, mouth=1), pose(t=0.6, wing=-0.7, spread=0.9, tilt=0.5, bx=6, by=4, mouth=0.5),
              pose(t=0.8, wing=0.4, spread=1.0, bx=3, by=1), pose(t=1.0, wing=1.0, spread=1.0)],
    "hurt": [pose(t=0.1, wing=-0.6, spread=0.35, tilt=-1.5, bx=-3, eye=0.0, mouth=1), pose(t=0.4, wing=-0.3, spread=0.5, tilt=-0.8, bx=-2, eye=0.0),
             pose(t=0.7, wing=0.4, spread=0.8, bx=-1)],
    "death": [pose(t=0.1, wing=-0.6, spread=0.4, tilt=-1.5, eye=0.0, mouth=1), pose(t=0.25, wing=0.6, spread=0.7, tilt=-2.0, eye=0.0, by=4),
              pose(t=0.4, wing=0.1, spread=0.9, tilt=-1.0, eye=0.0, by=9), pose(t=0.55, eye=0.0, ground=1.0, flat=0.6),
              pose(t=0.7, eye=0.0, ground=1.0, flat=1.0), pose(t=0.8, eye=0.0, ground=1.0, flat=1.0),
              pose(t=0.9, eye=0.0, ground=1.0, flat=1.0), pose(t=1.0, eye=0.0, ground=1.0, flat=1.0)],
    "rest": [pose(t=k / 4, ground=1.0, eye=(0.0 if k in (2, 3) else 1.0)) for k in range(4)],
    "scratch": [pose(ground=1.0, tilt=0.8), pose(ground=1.0, tilt=-0.4, mouth=0.5), pose(ground=1.0, tilt=0.8), pose(ground=1.0)],
    "stretch": [pose(ground=1.0), pose(ground=1.0, flat=0.5, wing=0.6, spread=1.0), pose(ground=1.0, flat=0.6, wing=0.9, spread=1.0, mouth=1),
                pose(ground=1.0)],
}


def _wing(pic, sh, side, raise_, spread, mat, torn, drop=0.0):
    """Arm out to the wrist, three finger bones fanned down from it towards
    the body, leather stretched between them, scalloped and torn."""
    def at(o, ang, ln):
        r = math.radians(ang)
        return (o[0] + side * math.cos(r) * ln, o[1] - math.sin(r) * ln + drop * ln * 0.15)
    a = raise_ * 55
    wrist = at(sh, a, 6.5)
    k = 0.55 + 0.45 * spread
    tips = [at(wrist, a - 8 - 30 * (1 - spread), 12.0 * k), at(wrist, a - 50 - 20 * (1 - spread), 10.5 * k), at(wrist, a - 92 - 10 * (1 - spread), 8.5 * k)]
    hip = (sh[0] + side * 0.5, sh[1] + 5.5)
    pts = [sh, wrist, tips[0]]
    for j in range(2):
        m = P.lerp2(tips[j], tips[j + 1], 0.5)
        pts.append(P.lerp2(m, wrist, 0.3 + (0.15 if torn and j == 1 else 0)))
        pts.append(tips[j + 1])
    pts.append(P.lerp2(P.lerp2(tips[2], hip, 0.5), wrist, 0.22))
    pts.append(hip)
    pic.form(pts, mat, bias=0.1)
    # The arm and finger bones standing out pale through the leather.
    fb = FINGER if mat is LEATHER else P.darker(FINGER, 0.8)
    pic.line(sh, wrist, fb, True)
    for tp in tips:
        pic.line(wrist, P.lerp2(wrist, tp, 0.92), fb, True)
    # A ragged hole torn in the near wing.
    if torn:
        q = P.lerp2(P.lerp2(tips[0], tips[1], 0.5), wrist, 0.45)
        pic.px(q[0], q[1], mat.r[0], True)
        pic.px(q[0] + side, q[1] + 1, mat.r[0], True)
    hook = at(wrist, a + 40, 1.6)
    pic.px(hook[0], hook[1] - 0.5, BONE, False)


def draw(p):
    pic = P.Pic()
    ground = p["ground"]
    cx = 46 + p["bx"]
    cy = (G - 18 + p["by"]) if not ground else G - 5
    tilt = p["tilt"]
    pic.shadow(46 + p["bx"] * 0.6, 8 if not ground else 10, alpha=55 if not ground else 70)
    shl, shr = (cx - 2.5, cy - 2.0), (cx + 2.5, cy - 2.0)
    if ground:
        f = p["flat"]
        w = -0.15 if f else -0.9
        sp = 0.5 + f * 0.5 if f else 0.3
        _wing(pic, (shl[0], shl[1] + 2), -1, w + f * 0.1, sp, P.far(LEATHER), False, drop=f)
        _wing(pic, (shr[0], shr[1] + 2), 1, w, sp, LEATHER, True, drop=f)
    else:
        _wing(pic, shl, -1, p["wing"], p["spread"], P.far(LEATHER), False)
        _wing(pic, shr, 1, p["wing"] - 0.05, p["spread"], LEATHER, True)
    # The body: a furred barrel between the wings, feet hooked under.
    bx, by = cx, cy + 1.5
    for dx, m in ((-1.5, P.far(FUR)), (1.5, FUR)):
        ft = (bx + dx, by + 6 if not ground else G - 1)
        pic.tube([(bx + dx, by + 3), ft], 1.4, 1.0, m)
        pic.px(ft[0], ft[1], BONE, False)
    pic.blob(bx, by, 3.8, 4.8, FUR, bias=0.1)
    # A shaggy pale ruff round the neck.
    pic.form([(bx - 3.8, by - 3.5), (bx - 1.5, by - 5.0), (bx + 2.0, by - 5.0), (bx + 4.0, by - 3.0), (bx + 3.0, by - 0.5), (bx + 1.5, by + 0.8),
              (bx, by - 0.2), (bx - 1.5, by + 0.8), (bx - 3.2, by - 0.8)], RUFF, sep=False, bias=0.2)
    for k in range(3):
        pic.px(bx - 1.5 + k * 1.5, by - 0.2 + (k % 2), RUFF.r[1])
    # The head, turned the way it flies; tilt lifts or ducks it.
    hx, hy = bx + 1.0 + tilt * 0.6, by - 6.0 + abs(tilt) * 0.6
    for dx, m in ((-2.2, P.far(FUR)), (1.0, FUR)):
        pic.form([(hx + dx - 1.8, hy - 1.0), (hx + dx - 0.6 + dx * 0.3, hy - 7.0), (hx + dx + 1.8, hy - 1.4)], m)
    pic.line((hx + 0.6, hy - 2.0), (hx + 0.7, hy - 4.5), EAR)
    pic.blob(hx, hy, 3.2, 2.9, FUR, bias=0.15)
    # A pushed-up snout towards the right.
    pic.blob(hx + 1.8, hy + 1.0, 1.6, 1.3, FUR, sep=False, lo=2)
    # The leaf of the nose, pink.
    pic.px(hx + 2.4, hy + 0.2, EAR)
    pic.px(hx + 2.4, hy + 0.9, MOUTH)
    if p["eye"] > 0.5:
        for ex in (hx - 1.0, hx + 1.3):
            pic.glow(ex, hy - 0.8, EYE)
            pic.glow(ex, hy - 0.1, P.H("a8201e"))
    else:
        pic.line((hx - 1.4, hy - 0.4), (hx - 0.2, hy - 0.4), MOUTH)
        pic.line((hx + 0.8, hy - 0.6), (hx + 2.0, hy - 0.6), MOUTH)
    m = p["mouth"]
    pic.line((hx + 0.2, hy + 2.0), (hx + 2.8, hy + 1.8), MOUTH)
    if m > 0.3:
        pic.line((hx + 0.4, hy + 2.8), (hx + 2.4, hy + 2.8), MOUTH, False)
        for fx in (hx + 0.6, hx + 2.2):
            pic.px(fx, hy + 2.4, FANG, False)
            pic.px(fx, hy + 3.2, FANG, False)
    else:
        for fx in (hx + 0.8, hx + 2.2):
            pic.px(fx, hy + 2.4, FANG, False)
            pic.px(fx, hy + 3.2, FANG, False)
    return pic.finish()

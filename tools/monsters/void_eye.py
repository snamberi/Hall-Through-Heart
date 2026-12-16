"""The void eye: a great floating eye set in a fleshy violet mantle, three
pale horns sweeping back off its crown and a fringe of tentacles trailing
beneath it that curl as it drifts. The eye looks ahead, so it is seen
turned: an oval of white with a few red veins, a big violet iris and a
slit pupil, a heavy lid folded over it. It narrows the pupil and draws in
motes of light before it fires a beam; struck, it squeezes shut; it dies
as the iris goes grey and it sinks to the ground, tentacles limp. Seen as
the world is, from the side and a little above, facing right.
"""
import math

import numpy as np

import monster_paint as P

SIZE = 96
G = P.GROUND
FLESH = P.ramp("c87ea2", "8a426e", "4a2242")
HORN = P.ramp("ece0ca", "b4a28a", "6e6050")
WHITE = P.ramp("fffaf4", "eadcd8", "b4a2b0")
IRIS = P.ramp("d08cff", "9a4ae6", "5a1ea8")
IRIS_DEAD = P.ramp("8a7c96", "5c5068", "3a3044")
PUPIL = P.H("1a0a26")
VEIN = P.H("d0708e")
BEAM = P.H("f6e6ff")
BEAM2 = P.H("c478ff")
BEAM3 = P.H("8042e0")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, open=1.0, slit=0.5, gather=0.0, beam=0.0, dead=0.0, sink=0.0, look=0.0)
    p.update(kw)
    return p


def _drift(n):
    return [pose(t=k / n, by=-math.sin(k / n * math.tau) * 1.5) for k in range(n)]


ANIMS = {
    "idle": _drift(4),
    "walk": _drift(8),
    "windup": [pose(t=k / 6, slit=0.5 - k * 0.08, gather=k / 5, open=1.0 + k * 0.04) for k in range(6)],
    "lunge": [pose(t=0.0, slit=0.1, beam=1.0, open=1.15), pose(t=0.2, slit=0.1, beam=1.0, open=1.15), pose(t=0.4, slit=0.12, beam=0.7, open=1.1),
              pose(t=0.6, slit=0.2, beam=0.35, open=1.0), pose(t=0.8, slit=0.35), pose(t=1.0)],
    "hurt": [pose(t=0.1, open=0.0, bx=-3), pose(t=0.4, open=0.2, bx=-2), pose(t=0.7, open=0.7, bx=-1)],
    "death": [pose(t=0.1, open=0.3), pose(t=0.25, open=0.6, dead=0.4, sink=0.1), pose(t=0.4, open=0.6, dead=0.8, sink=0.3),
              pose(t=0.55, open=0.5, dead=1.0, sink=0.5), pose(t=0.7, open=0.4, dead=1.0, sink=0.7), pose(t=0.85, open=0.3, dead=1.0, sink=0.9),
              pose(t=0.95, open=0.25, dead=1.0, sink=1.0), pose(t=1.0, open=0.2, dead=1.0, sink=1.0)],
    "rest": [pose(t=k / 4, open=(0.35 if k < 2 else 0.0), sink=0.4) for k in range(4)],
    "scratch": [pose(look=-1.0), pose(look=1.0), pose(look=-1.0, t=0.5), pose()],
    "stretch": [pose(), pose(open=1.15, slit=0.8), pose(open=1.2, slit=0.9, t=0.5), pose(open=0.9)],
}


def _done(pic):
    return P.snap(pic.finish(), [FLESH, HORN, WHITE, IRIS, IRIS_DEAD], [PUPIL, VEIN, BEAM, BEAM2, BEAM3])


def draw(p):
    pic = P.Pic()
    t, sink, dead = p["t"], p["sink"], p["dead"]
    cx = 46 + p["bx"]
    cy = G - 22 + p["by"] + sink * 13
    pic.shadow(cx, 9, alpha=int(42 + sink * 22))
    # Tentacles from under the mantle, far ones first, trailing behind and
    # curling at the tips; limp on the ground once it has sunk.
    for k in (1, 3, 0, 2, 4):
        far = k % 2 == 1
        rx0 = cx - 6 + k * 2.8
        root = (rx0, cy + 5)
        sway = math.sin(t * math.tau + k * 1.1)
        ln = 11 + (k % 3) * 2
        tip_y = min(G - 0.5, cy + 5 + ln * (1 - sink * 0.5))
        tip = (rx0 - 4 + sway * 2 + sink * (k - 2) * 4, tip_y)
        mid = (rx0 - 1.5 - sway * 1.2 + sink * (k - 2) * 2, (root[1] + tip[1]) / 2)
        curl = (tip[0] + 1.6 + sway * 0.8, tip[1] - 1.6 + sink * 1.2)
        pic.tube([root, mid, tip, curl], 2.6 if far else 3.2, 0.8, FLESH, bias=0.1, hi=2 if far else 4)
    # Horns sweeping back off the crown, behind the mantle.
    for k, (x0, y0, ln) in enumerate(((-6.5, -6.5, 7), (-2.5, -8.8, 9), (1.8, -9.2, 7))):
        r0 = (cx + x0, cy + y0)
        pic.tube([r0, (r0[0] - ln * 0.5, r0[1] - ln * 0.55), (r0[0] - ln, r0[1] - ln * 0.4), (r0[0] - ln * 1.25, r0[1] - ln * 0.05)],
                 3.0, 0.5, HORN, bias=0.15, hi=3 if k != 1 else 4)
    # The mantle, a fleshy hood round the eye, with two soft folds.
    pic.form([(cx - 11, cy + 2), (cx - 10, cy - 5), (cx - 5, cy - 9.5), (cx + 2, cy - 10), (cx + 8, cy - 6.5), (cx + 10.5, cy - 0.5),
              (cx + 8, cy + 6), (cx + 1, cy + 8.5), (cx - 6, cy + 7.5)], FLESH, bias=0.15)
    pic.crease([(cx - 8, cy - 4), (cx - 7.5, cy + 0.5), (cx - 5, cy + 5)], FLESH, 1)
    pic.crease([(cx - 4.5, cy - 7.5), (cx - 3.5, cy - 3.5)], FLESH, 1)
    # The eye: as open as its lids let it be.
    ex, ey, erx, ery = cx + 3.6, cy - 0.4, 5.6, 5.6
    op = max(0.0, min(1.0, p["open"]))
    cv = pic.cv
    if op > 0.08:
        top, bot = ey - ery * op, ey + ery * op * 0.85
        white = ((((cv.XX - ex) / erx) ** 2 + ((cv.YY - ey) / ery) ** 2) <= 1.0) & (cv.YY >= top) & (cv.YY <= bot)
        pic.lay(white, np.full(white.shape, 3), WHITE, bias=0.2, lo=2, hi=4)
        ix = ex + 1.5 + p["look"] * 1.5
        iris = white & ((((cv.XX - ix) / 3.4) ** 2 + ((cv.YY - ey) / 3.8) ** 2) <= 1.0)
        pic.lay(iris, np.full(iris.shape, 3), IRIS_DEAD if dead > 0.5 else IRIS, sep=False, bias=0.3, lo=1, hi=4)
        if dead > 0.5:
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                pic.px(ix + dx - 0.5, ey + dy - 0.5, PUPIL)
        else:
            w = 1 if p["slit"] < 0.4 else 2
            for dy in range(-3, 4):
                for dx in range(w):
                    x, y = int(ix + dx), int(round(ey + dy))
                    if 0 <= y < cv.h and iris[y, x]:
                        pic.px(x, y, PUPIL)
            pic.px(ix - 2, ey - 2, WHITE.r[4])
            pic.px(ix - 1, ey - 2, WHITE.r[4])
        pic.line((ex - 5, ey - 0.5), (ex - 3, ey), VEIN)
        pic.line((ex - 4.5, ey + 2.5), (ex - 2.8, ey + 1.6), VEIN)
        # The heavy upper lid folded over it.
        pic.crease([(ex - 5, top - 0.5), (ex, top - 1.6), (ex + 5, top - 0.2)], FLESH, 1)
    else:
        pic.line((ex - 5, ey), (ex + 5.5, ey + 0.5), FLESH.r[0])
        pic.crease([(ex - 4, ey - 2), (ex + 1, ey - 2.8), (ex + 5, ey - 1.5)], FLESH, 1)
    if p["gather"] > 0:
        g = p["gather"]
        for k in range(6):
            a = k / 6 * math.tau + t * 2
            rr = 3 + (1 - g) * 9
            pic.glow(ex + 3 + math.cos(a) * rr, ey + math.sin(a) * rr * 0.8, BEAM2 if k % 2 else BEAM)
    if p["beam"] > 0:
        b = p["beam"]
        x0, y0 = int(ex + 4), int(round(ey))
        for x in range(x0, P.F - 3):
            pic.glow(x, y0, BEAM)
            if b > 0.3:
                pic.glow(x, y0 - 1, BEAM2)
                pic.glow(x, y0 + 1, BEAM2)
            if b > 0.7 and x % 3:
                pic.glow(x, y0 - 2, BEAM3)
                pic.glow(x, y0 + 2, BEAM3)
        for dy in (-3, 3):
            pic.glow(x0, y0 + dy, BEAM2)
            pic.glow(x0 + 1, y0 + dy * 1.4, BEAM3)
    return _done(pic)

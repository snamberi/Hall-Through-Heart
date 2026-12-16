"""The familiar (a spellcaster's conjured companion): a small floating
spirit like a cat, deep blue with a pale muzzle and chest, a big round
head with tall ears pink inside, round glowing eyes, little feathered
wings that never stop beating and a curling wisp of a tail ending in a
star. It gathers a mote of light between its front paws and flings it;
struck, it tumbles; it fades into sparks. Seen as the world is, from the
side and a little above, facing right.
"""
import math

import numpy as np
from PIL import Image

import monster_paint as P

SIZE = 96
G = P.GROUND
FUR = P.ramp("8492f4", "5462ca", "333c92")
PALE = P.ramp("e0e4ff", "aab2f2", "7a84d2")
WING = P.ramp("c8d2ff", "8e9cec", "5c68ba")
EAR = P.H("f0b4d8")
NOSE = P.H("f08cbc")
EYE = P.H("fff6a8")
EYE2 = P.H("ffd24a")
MOTE = P.H("e4ccff")
STAR = P.H("ffffff")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, flap=0.0, tilt=0.0, paws=0.0, mote=0.0, shot=0.0, eye=1.0, fade=0.0, tumble=0.0, ears=0.0, sit=0.0)
    p.update(kw)
    return p


def _hover(n, fast=False):
    return [pose(t=k / n, by=-math.sin(k / n * math.tau) * 1.5, flap=math.sin(k / n * math.tau * (2 if fast else 1)), tilt=(0.6 if fast else 0.0))
            for k in range(n)]


ANIMS = {
    "idle": _hover(4),
    "walk": _hover(8, True),
    "windup": [pose(t=k / 6, flap=math.sin(k * 1.4), paws=k / 5, mote=k / 5, by=-k * 0.4, ears=k / 5) for k in range(6)],
    "lunge": [pose(t=0.1, flap=1, tilt=1.5, paws=1.0, shot=0.2, bx=1), pose(t=0.3, flap=-1, tilt=1.0, shot=0.5, bx=1), pose(t=0.5, flap=0.6, shot=0.85),
              pose(t=0.7, flap=-0.4), pose(t=0.85, flap=0.5), pose(t=1.0)],
    "hurt": [pose(tumble=1.0, bx=-3, by=-1, eye=0.0, flap=-0.8), pose(tumble=0.5, bx=-2, eye=0.0), pose(tumble=0.15, bx=-1)],
    "death": [pose(tumble=1.0, eye=0.0), pose(tumble=1.0, eye=0.0, fade=0.2, by=2), pose(fade=0.4, eye=0.0, by=4), pose(fade=0.6, eye=0.0, by=5),
              pose(fade=0.8, eye=0.0, by=6), pose(fade=0.95, eye=0.0, by=6), pose(fade=1.0, eye=0.0, by=6, t=0.5), pose(fade=1.0, eye=0.0, by=6, t=0.9)],
    "rest": [pose(t=k / 4, sit=1.0, flap=-1.0, eye=(0.0 if k in (2, 3) else 1.0)) for k in range(4)],
    "scratch": [pose(ears=1.0, paws=0.4), pose(ears=-0.5), pose(ears=1.0, paws=0.4), pose()],
    "stretch": [pose(), pose(flap=1.3, paws=0.6), pose(flap=1.6, paws=1.0, ears=1.0), pose(flap=0.5)],
}


def _wing(pic, root, flap, far):
    """A small feathered wing: a leading edge and four feathers fanned back."""
    mat = WING
    hi = 2 if far else 4
    lift = flap * 0.55 + (0.12 if far else 0.0)
    for k in range(4):
        a = -2.0 - k * 0.28 + lift
        ln = [7.5, 9.0, 8.0, 6.0][k] * (0.9 if far else 1.0)
        tip = (root[0] + math.cos(a) * ln, root[1] + math.sin(a) * ln)
        pic.tube([root, tip], 2.6, 0.8, mat, bias=0.2, sep=k == 0, hi=hi)


def _done(pic, p):
    img = P.snap(pic.finish(), [FUR, PALE, WING], [EAR, NOSE, EYE, EYE2, MOTE, STAR])
    if p["fade"] <= 0:
        return img
    # Coming apart: pixels go from the bottom up, sparks rise off it.
    a = np.array(img)
    rng = np.random.default_rng(5)
    ys = np.arange(a.shape[0])[:, None] / a.shape[0]
    gone = rng.random(a.shape[:2]) < np.clip(p["fade"] * 1.6 - (0.85 - ys) * 1.2, 0, 1)
    a[gone & (a[..., 3] >= 200)] = 0
    img = Image.fromarray(a, "RGBA")
    sp = P.Pic()
    cx = 46 + p["bx"]
    for k in range(6):
        life = (p["fade"] * 0.8 + k * 0.15 + p["t"] * 0.3) % 1.0
        sp.glow(cx - 6 + k * 2.4 + math.sin(life * 6 + k) * 1.5, G - 14 + p["by"] - life * 16, STAR if k % 2 else MOTE)
    return Image.alpha_composite(img, sp.finish())


def draw(p):
    pic = P.Pic()
    t, fl, sit = p["t"], p["flap"], p["sit"]
    cx = 46 + p["bx"]
    cy = G - 17 + p["by"] + sit * 9
    T = P.Frame(pivot=(cx, cy), angle=p["tumble"] * 1.1 + p["tilt"] * 0.08)

    def at(x, y):
        return T((cx + x, cy + y))

    pic.shadow(46 + p["bx"], 7, alpha=int(48 * (1 - p["fade"])))
    # The tail: a wisp curling up behind it, a star at its tip.
    sway = math.sin(t * math.tau) * 1.2
    tail = [at(-5, 2), at(-9.5, 1.5), at(-12.5, -2.5 + sway), at(-11, -7)]
    pic.tube(tail, 2.6, 0.9, FUR, bias=0.1)
    _wing(pic, at(-1.5, -3.5), fl, True)
    # Far paw, then the body, chest and the tucked hind paw.
    pic.tube([at(2.5, 1.0), at(4.5 + p["paws"] * 2, 3.5 - p["paws"] * 4.5)], 2.2, 1.8, FUR, hi=2)
    pic.form([at(-7, 1.5), at(-6, -2.5), at(-1, -4.5), at(3, -3), at(4.5, 1), at(2, 4.5), at(-3, 5.2), at(-6.5, 4)], FUR, bias=0.15)
    pic.form([at(1.2, -2.6), at(4.2, -1), at(3.8, 2.6), at(1.4, 4.2), at(0, 1)], PALE, sep=False, lo=2, hi=4)
    hp = at(-3, 4.8)
    pic.blob(hp[0], hp[1], 2.6, 1.7, FUR, bias=0.2)
    # The head: ears first (far, then near), the round skull, the muzzle.
    hx, hy = at(4.5, -7)
    e = p["ears"]
    pic.poly([(hx - 3.4, hy - 3.0), (hx - 0.2, hy - 4.2), (hx - 2.4 - e * 0.8, hy - 9.0 - e * 0.6)], FUR, hi=2)
    pic.blob(hx, hy, 5.4, 4.8, FUR, bias=0.15)
    pic.poly([(hx + 0.6, hy - 3.8), (hx + 4.4, hy - 2.6), (hx + 2.8 + e * 0.6, hy - 9.4 - e * 0.8)], FUR, bias=0.2)
    pic.form([(hx + 1.8, hy - 4.0), (hx + 3.4, hy - 3.4), (hx + 2.7 + e * 0.5, hy - 7.6 - e * 0.6)], P.mono("f0b4d8"), sep=False, lo=2, hi=2)
    pic.blob(hx + 3.3, hy + 1.8, 2.4, 1.6, PALE, sep=False, lo=2, hi=4)
    pic.px(hx + 5.4, hy + 1.0, NOSE)
    pic.px(hx + 4.6, hy + 2.6, FUR.r[1])
    if p["eye"] > 0.5:
        ex, ey = int(round(hx + 1.6)), int(round(hy - 1.4))
        for dx in (0, 1):
            pic.glow(ex + dx, ey, EYE)
            pic.glow(ex + dx, ey + 1, EYE2)
        pic.glow(ex, ey, STAR)
        pic.glow(ex - 3, ey, EYE)
        pic.glow(ex - 3, ey + 1, EYE2)
    else:
        pic.line((hx + 1, hy - 0.6), (hx + 2.6, hy - 0.6), FUR.r[0])
        pic.line((hx - 2.4, hy - 0.6), (hx - 1.4, hy - 0.6), FUR.r[0])
    # The near paw, raised with the mote of light it gathers.
    paw = at(4.5 + p["paws"] * 2.5, 3.5 - p["paws"] * 5.5)
    pic.tube([at(2.5, 0.5), paw], 2.4, 2.0, FUR, bias=0.15)
    pic.px(paw[0], paw[1], PALE.r[3])
    if p["mote"] > 0 and p["shot"] <= 0:
        mx, my = paw[0] + 2.5, paw[1] - 1.5
        r = 0.6 + p["mote"] * 1.8
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                d = math.hypot(dx, dy)
                if d <= r:
                    pic.glow(mx + dx, my + dy, STAR if d < r * 0.5 else MOTE)
    _wing(pic, at(-0.5, -3.0), fl, False)
    # The star at the tail's tip, twinkling.
    tip = tail[-1]
    pic.glow(tip[0], tip[1] - 1, STAR)
    for dx, dy in ((-1, -1), (1, -1), (0, -2), (0, 0)):
        if dx == 0 or int(t * 8) % 2:
            pic.glow(tip[0] + dx, tip[1] + dy - (1 if dy == 0 else 0), MOTE)
    if p["shot"] > 0:
        x, y = cx + 10 + p["shot"] * 30, cy - 4
        if x + 3 < P.F - 3:
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0), (0, -1), (2, 1), (1, 2)):
                pic.glow(x + dx, y + dy, STAR if abs(dx) + abs(dy) <= 1 else MOTE)
            for k in range(4):
                pic.glow(x - 3 - k * 2, y + 1 + (k % 2) * 0.5, MOTE)
    return _done(pic, p)

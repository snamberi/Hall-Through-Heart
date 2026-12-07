"""The familiar (a spellcaster's conjured companion): a small floating
spirit like a cat, deep blue with a paler muzzle and chest, big ears,
round glowing eyes, little feathered wings that never stop beating and a
wisp of a tail ending in a spark. It gathers a mote of light between its
paws and flings it; struck, it tumbles; it fades into sparks. Seen as the
world is, from the side and a little above, facing right.
"""
import math

import monster_paint as P

SIZE = 96
G = P.GROUND
FUR = P.ramp("7e8cf0", "5260c8", "343c90")
PALE = P.ramp("d8dcff", "a8b0f0", "7a84d0")
WING = P.ramp("b8c4ff", "8a98e8", "5c68b8")
EYE = P.H("fff6a8")
MOTE = P.H("e0c8ff")
STAR = P.H("ffffff")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, flap=0.0, tilt=0.0, paws=0.0, mote=0.0, shot=0.0, eye=1.0, fade=0.0, tumble=0.0, ears=0.0, sit=0.0)
    p.update(kw)
    return p


def _hover(n, fast=False):
    return [pose(t=k / n, flap=math.sin(k / n * math.tau * (2 if fast else 1)), by=-math.sin(k / n * math.tau) * 1.5, tilt=1.0 if fast else 0.0)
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
    mat = P.far(WING) if far else WING
    a = math.radians(-120 + flap * 40) if not far else math.radians(-100 + flap * 40)
    feathers = []
    for k in range(3):
        ang = a + (k - 1) * 0.35
        ln = 7.5 - abs(k - 1) * 1.8
        feathers.append((root[0] + math.cos(ang) * ln, root[1] + math.sin(ang) * ln))
    pts = [root] + feathers + [(root[0] + 2.0, root[1] + 1.0)]
    pic.poly(pts, mat, sep=True, bias=0.15)


def draw(p):
    pic = P.Pic()
    if p["fade"] >= 1.0:
        # Only sparks drifting up where it was.
        for k in range(6):
            x = 46 + math.sin(k * 2.1 + p["t"] * 6) * 6
            y = G - 22 - k * 3 - p["t"] * 4
            pic.glow(x, y, STAR if k % 2 else MOTE)
        return pic.finish()
    cx = 46 + p["bx"]
    cy = G - 24 + p["by"] + p["sit"] * 15
    tilt = p["tilt"] - p["tumble"] * 3
    pic.shadow(cx, 7 * (1 - p["fade"] * 0.6), alpha=int(50 * (1 - p["fade"] * 0.7)))
    # Far wing, the tail wisp behind.
    _wing(pic, (cx - 1, cy - 3), p["flap"], True)
    tail = [(cx - 5, cy + 1)]
    for k in range(1, 5):
        t = k / 4
        tail.append((cx - 5 - t * 8, cy + 1 - t * 4 + math.sin(t * 3 + p["t"] * math.tau) * 2))
    pic.tube(tail, 3.0, 1.2, FUR)
    pic.glow(tail[-1][0] - 1, tail[-1][1], STAR)
    pic.glow(tail[-1][0] - 1, tail[-1][1] - 1, MOTE)
    pic.glow(tail[-1][0] - 2, tail[-1][1], MOTE)
    # Body: a round little torso, pale chest, tucked paws.
    pic.blob(cx, cy, 6.0, 5.0, FUR, bias=0.05)
    pic.blob(cx + 3.0, cy + 1.5, 2.8, 3.0, PALE, sep=False)
    paw_y = cy + 4.5 - p["paws"] * 3.5
    for dx, near in ((1.5, False), (4.0, True)):
        m = PALE if near else P.far(PALE)
        pic.blob(cx + dx + p["paws"] * 1.5, paw_y, 1.6, 1.4, m)
    # Head: big, round, two tall ears.
    hx, hy = cx + 4.0 + tilt * 0.5, cy - 7.0 + abs(tilt) * 0.3
    ear = p["ears"]
    for dx, near in ((-2.5, False), (1.5, True)):
        m = FUR if near else P.far(FUR)
        base = (hx + dx, hy - 3.5)
        tip = (base[0] - 1.5 - ear * 1.0, base[1] - 5.5 + ear * 0.5)
        pic.poly([(base[0] - 2.2, base[1] + 1), tip, (base[0] + 2.2, base[1] + 1)], m)
        if near:
            pic.poly([(base[0] - 1.0, base[1] + 0.5), (tip[0] + 0.4, tip[1] + 2.0), (base[0] + 1.0, base[1] + 0.5)], PALE, sep=False, light=2)
    pic.blob(hx, hy, 5.4, 4.8, FUR, bias=0.05)
    pic.blob(hx + 3.0, hy + 1.8, 2.4, 1.8, PALE, sep=False)
    pic.px(hx + 5.0, hy + 1.0, P.H("2a2050"))
    # Eyes: round and shining.
    if p["eye"] > 0.5:
        for dx in (0.8, 3.4):
            pic.px(hx + dx, hy - 1, P.H("1a1440"))
            pic.px(hx + dx + 1, hy - 1, P.H("1a1440"))
            pic.px(hx + dx, hy, P.H("1a1440"))
            pic.px(hx + dx + 1, hy, P.H("1a1440"))
            pic.glow(hx + dx, hy - 1, EYE)
    else:
        for dx in (0.8, 3.4):
            pic.line((hx + dx, hy), (hx + dx + 1.5, hy), P.H("1a1440"))
    _wing(pic, (cx + 0.5, cy - 2.5), p["flap"], False)
    # The mote of light gathered between its paws, or flung ahead.
    if p["mote"] and not p["shot"]:
        r = 1 + p["mote"] * 1.5
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if dx * dx + dy * dy <= r * r:
                    pic.glow(cx + 7 + dx, paw_y - 2 + dy, STAR if dx * dx + dy * dy <= 1 else MOTE)
    if p["shot"]:
        x = cx + 9 + p["shot"] * 22
        if x + 3 < P.F - 2:
            for dx in range(-2, 3):
                for dy in range(-1, 2):
                    if abs(dx) + abs(dy) <= 2:
                        pic.glow(x + dx, cy + dy, STAR if abs(dx) + abs(dy) <= 1 else MOTE)
            for k in range(4):
                pic.glow(x - 4 - k * 2, cy + (k % 2), MOTE)
    img = pic.finish()
    if p["fade"]:
        import numpy as np
        from PIL import Image
        a = np.array(img)
        rng = np.random.default_rng(int(p["fade"] * 100))
        gone = rng.random(a.shape[:2]) < p["fade"]
        a[gone & (a[..., 3] > 0)] = 0
        img = Image.fromarray(a, "RGBA")
    return img

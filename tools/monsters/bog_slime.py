"""The bog slime: a heap of murky green bog-jelly that has swallowed the
marsh as it crept through it: a leaf, a twig and an old knucklebone hang
dim inside it among rising bubbles, duckweed clings to its crown and it
leaves drips as it goes. Two small black eyes with a glint sit low on its
front. It hops, swells and spits a gob of bog water; struck, it wobbles;
it dies melting into a puddle with the bone left in it.
Seen as the world is (slime_body.py).
"""
import math

import monster_paint as P
from monsters import slime_body as S

SIZE = 96
JELLY = P.ramp("8ad0a0", "3e8a72", "1c4a48")
DEEP = P.ramp("3e8a72", "2c6a5c", "18403e")
WEED = P.ramp("c8e070", "8ab040", "4e7028")
BONE = P.H("d8d0b0")
LEAF = P.H("a88a3a")
TWIG = P.H("6a4e34")
BUBBLE = P.H("c8f4e0")
EYE = P.H("142010")
GLINT = P.H("f0ffe0")
MOUTH = P.H("1e3018")


def _inside(pic, b, p):
    cx, cy, rx, ry, t = b["cx"], b["cy"], b["rx"], b["ry"], p["t"]
    # The darker core where it is deepest.
    pic.blob(cx - rx * 0.1, cy + ry * 0.25, rx * 0.6, ry * 0.5, DEEP, sep=False, lo=1, hi=2)
    # Things it has swallowed, drifting a little.
    bx, by = cx - rx * 0.35, cy + ry * 0.3 + math.sin(t * math.tau) * 0.5
    pic.line((bx - 1.5, by), (bx + 1.5, by + 0.5), BONE)
    pic.px(bx - 2, by - 1, BONE)
    pic.px(bx - 2, by + 1, BONE)
    pic.px(bx + 2, by, BONE)
    pic.px(bx + 2, by + 1.5, BONE)
    pic.line((cx + rx * 0.1, cy + ry * 0.05), (cx + rx * 0.35, cy - ry * 0.2), TWIG)
    lx, ly = cx - rx * 0.05, cy - ry * 0.15
    pic.px(lx, ly, LEAF)
    pic.px(lx + 1, ly, LEAF)
    pic.px(lx + 1, ly - 1, LEAF)
    # Bubbles rising through it.
    for k in range(3):
        ph = (t + k / 3) % 1.0
        x = cx + rx * (-0.6 + k * 0.45)
        y = cy + ry * 0.6 - ph * ry * 1.2
        pic.px(x, y, BUBBLE)
    # Duckweed on its crown.
    for dx in (-0.45, -0.1, 0.25):
        x, y = b["cx"] + b["lean"] * 0.8 + rx * dx, b["top"] + ry * 0.08 + abs(dx) * ry * 0.6
        pic.blob(x, y, 1.6, 0.9, WEED, sep=False, lo=2, hi=4)
    # A drip from its front lip.
    dl = 1 + (int(t * 4) % 3)
    fx = b["front"] - 2 + b["lean"] * 0.3
    for k in range(dl):
        pic.px(fx, b["base"] - 2 + k * 0, JELLY.r[3])


def _face(pic, b, p):
    cx, cy, rx, ry, lean = b["cx"], b["cy"], b["rx"], b["ry"], b["lean"]
    ex, ey = cx + rx * 0.3 + lean * 0.6, cy - ry * 0.2
    for dx in (0, 4):
        x = ex + dx
        if p["eye"] > 0.5:
            for ox, oy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                pic.px(x + ox, ey + oy, EYE)
            pic.px(x, ey, GLINT)
        else:
            pic.line((x - 0.5, ey + 1), (x + 1, ey + 1), EYE)
    if p["mouth"] > 0.2:
        mx, my = ex + 1, ey + 3.5
        h = int(1 + p["mouth"] * 2)
        for k in range(h):
            pic.line((mx - 0.5 + k * 0.3, my + k), (mx + 2.5 - k * 0.3, my + k), MOUTH)
    else:
        pic.line((ex + 0.5, ey + 3), (ex + 2.5, ey + 3), MOUTH)


def _shot(pic, x, y, k):
    pic.blob(x, y, 2.4, 2.0, JELLY, sep=True)
    pic.px(x - 1, y - 1, JELLY.r[4])
    for j in range(3):
        pic.glow(x - 4 - j * 2.5, y + j * 0.6 + 1, JELLY.r[3] if j % 2 else JELLY.r[2])


def _puddle(pic, b, p):
    cx, base = b["cx"], b["base"]
    pic.blob(cx + 2, base - 3, 2.5, 1.2, DEEP, sep=False, lo=1, hi=2)
    pic.line((cx - 3, base - 2), (cx, base - 1.5), BONE)
    pic.px(cx - 4, base - 3, BONE)
    pic.px(cx + 1, base - 1, BONE)
    pic.blob(cx + 5, base - 2.5, 1.6, 0.8, WEED, sep=False, lo=2, hi=4)
    if int(p["t"] * 2) % 2 == 0:
        pic.px(cx - 6, base - 3, BUBBLE)


SPEC = dict(mat=JELLY, r=10.0, inside=_inside, face=_face, shot=_shot, puddle=_puddle)
ANIMS = S.anims()


def draw(p):
    return S.draw(SPEC, p)

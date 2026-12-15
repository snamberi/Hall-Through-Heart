"""The sand scorpion: a big desert scorpion the colour of dune sand, its
back a row of overlapping plates banded darker, four jointed legs a side,
two heavy pincers held forward, and a segmented tail arched high over its
back ending in a dark bulb and a hooked sting. It raises its tail and opens
its claws, then drives the sting forward over its head; struck, it pulls
in; it dies tipped on its side, legs curled, tail limp along the sand.
Seen as the world is, from the side and a little above.
"""
import math

import monster_paint as P

SIZE = 96
G = P.GROUND
SHELL = P.ramp("ecd08c", "c09a58", "7e6034")
BAND = P.ramp("c09a58", "8e6c3a", "5a4222")
STING = P.ramp("b0584a", "7a3430", "48201e")
EYE = P.H("1a1210")
CLAW = P.ramp("c88a48", "8a5a2c", "4a2e18")

# Tail segment directions in degrees (0 ahead, -90 up), base to tip.
TAIL_REST = [-120, -88, -55, -20, 25]
TAIL_HIGH = [-112, -92, -70, -42, -8]
TAIL_STRIKE = [-85, -52, -18, 12, 48]
TAIL_LIMP = [-165, -140, -110, -75, -40]


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, walk=0.0, tail=0.0, claws=0.0, pinch=0.0, curl=0.0, side=0.0, eye=1.0, low=0.0, rub=0.0)
    p.update(kw)
    return p


def _tail_dirs(p):
    """tail: 0 rest, 1 high (winding up), 2 striking, -1 limp."""
    k = p["tail"]
    if k < 0:
        a, b, f = TAIL_REST, TAIL_LIMP, -k
    elif k <= 1:
        a, b, f = TAIL_REST, TAIL_HIGH, k
    else:
        a, b, f = TAIL_HIGH, TAIL_STRIKE, min(1.0, k - 1)
    return [P.lerp(x, y, f) for x, y in zip(a, b)]


ANIMS = {
    "idle": [pose(t=k / 4, by=[0, -0.3, -0.5, -0.3][k], tail=[0, 0.08, 0.15, 0.08][k], pinch=[0, 0.3, 0, 0][k]) for k in range(4)],
    "walk": [pose(t=k / 8, walk=1.0, by=-0.4 * abs(math.sin(k / 8 * math.tau * 2)), tail=0.1 * math.sin(k / 8 * math.tau)) for k in range(8)],
    "windup": [pose(t=k / 6, tail=k / 5, claws=k / 5, bx=-k * 0.4) for k in range(6)],
    "lunge": [pose(tail=1.5, claws=1.0, bx=1), pose(tail=2.0, claws=0.8, bx=3), pose(tail=2.0, claws=0.6, bx=3, pinch=1.0),
              pose(tail=1.6, claws=0.4, bx=2), pose(tail=0.8, claws=0.2, bx=1), pose(tail=0.2)],
    "hurt": [pose(tail=-0.2, low=0.6, bx=-3, eye=0.0, claws=0.4), pose(tail=-0.1, low=0.3, bx=-2, eye=0.0), pose(bx=-1)],
    "death": [pose(tail=-0.2, low=0.5, eye=0.0, claws=0.6), pose(tail=-0.4, low=0.8, eye=0.0, curl=0.2), pose(tail=-0.6, low=1.0, eye=0.0, curl=0.45),
              pose(tail=-0.8, low=1.0, eye=0.0, curl=0.7, side=0.5), pose(tail=-1.0, low=1.0, eye=0.0, curl=0.9, side=1.0),
              pose(tail=-1.0, low=1.0, eye=0.0, curl=1.0, side=1.0), pose(tail=-1.0, low=1.0, eye=0.0, curl=1.0, side=1.0),
              pose(tail=-1.0, low=1.0, eye=0.0, curl=1.0, side=1.0)],
    "rest": [pose(t=k / 4, low=0.8, tail=-0.25, eye=(0.0 if k in (2, 3) else 1.0)) for k in range(4)],
    "scratch": [pose(rub=1.0), pose(rub=0.5, pinch=1.0), pose(rub=1.0), pose(rub=0.2)],
    "stretch": [pose(), pose(tail=0.6, claws=0.6), pose(tail=1.0, claws=1.0, pinch=1.0), pose(tail=0.3)],
}


def _claw(pic, root, p, near):
    """Arm out ahead, a heavy pincer at the end with two fingers."""
    mat = CLAW if near else P.far(CLAW)
    up = p["claws"] * 4
    el = (root[0] + 3, root[1] - 3.0 - up * 0.4)
    hand = (el[0] + 4.0 + p["rub"] * -2, el[1] + 1.0 - up * 0.6 + p["rub"] * -1)
    tipm = STING if near else P.far(STING)
    pic.bone([root, el, hand], [2.4, 2.2, 2.2], mat, bias=0.2)
    # The palm: a heavy swollen pincer.
    pic.form([(hand[0] - 0.8, hand[1] - 1.6), (hand[0] + 2.6, hand[1] - 2.6), (hand[0] + 4.6, hand[1] - 1.4), (hand[0] + 4.6, hand[1] + 1.4),
              (hand[0] + 2.2, hand[1] + 2.2), (hand[0] - 0.8, hand[1] + 1.4)], mat, bias=0.25)
    gap = 0.8 + p["claws"] * 2.0 * (1 - p["pinch"])
    base = (hand[0] + 4.2, hand[1])
    # Two fingers, the upper one hooked down at its tip, a gap between,
    # darkening to red-black at their points.
    up = [(base[0], base[1] - 1.4), (base[0] + 2.6, base[1] - 1.8 - gap * 0.6), (base[0] + 4.6, base[1] - gap * 0.4)]
    lo = [(base[0], base[1] + 1.2), (base[0] + 2.4, base[1] + 1.2 + gap * 0.4), (base[0] + 3.8, base[1] + gap * 0.1)]
    pic.tube(up[:2], 2.4, 1.6, mat, bias=0.2)
    pic.tube(up[1:], 1.6, 0.7, tipm)
    pic.tube(lo[:2], 2.0, 1.4, mat, bias=0.2)
    pic.tube(lo[1:], 1.4, 0.6, tipm)


def draw(p):
    pic = P.Pic()
    cx = 44 + p["bx"]
    low = p["low"]
    lift = 3.2 * (1 - low * 0.7) - p["by"]
    side = p["side"]
    by = G - lift - 3.0
    pic.shadow(cx, 15, alpha=60)
    cu = p["curl"]
    # ---- legs: four a side, the far ones first.
    def leg(k, near):
        base = (cx + 3 - k * 2.6, by + (2.2 if near else -0.8))
        reach = [10, 5, -3, -10][k] + (0 if near else -1)
        foot = [cx + 3 - k * 2.6 + reach, G - (0 if near else 2.5)]
        if p["walk"]:
            ph = p["t"] * math.tau + (0 if (k + near) % 2 else math.pi)
            foot[0] += math.sin(ph) * 2.2
            foot[1] -= max(0.0, math.cos(ph)) * 2.0
        d = 1 if reach > 0 else -1
        # The far legs arch high over the back; the near ones bend out
        # below the side so they do not stripe the body.
        knee = ((base[0] + foot[0]) / 2 + d * 0.5, (by - 3.5 * (1 - low * 0.4)) if not near else by + 1.2)
        if cu:
            # Curled in under the body like a closing hand.
            knee = P.lerp2(knee, (base[0] + d * 3.0, base[1] - 2.5), cu)
            foot = [P.lerp(foot[0], base[0] + d * 1.0, cu), P.lerp(foot[1], base[1] + 0.5, cu)]
        mat = BAND if near else P.far(BAND, 2)
        pic.bone([base, knee, tuple(foot)], [1.4, 1.1, 0.7], mat, bias=0.2)
    for k in (3, 2, 1, 0):
        leg(k, False)
    _claw(pic, (cx + 6, by - 0.5), p, False)
    # ---- the tail, segment by segment from the rear of the body.
    root = (cx - 9.5, by - 1.0)
    pts = [root]
    lens = [4.2, 4.0, 3.8, 3.6, 3.2]
    for d, ln in zip(_tail_dirs(p), lens):
        a = math.radians(d)
        q = pts[-1]
        pts.append((q[0] + math.cos(a) * ln, q[1] + math.sin(a) * ln))
    if p["tail"] < 0:
        # Limp: it lies along the sand.
        pts = [(x, min(y, G - 1.5)) for x, y in pts]
    # Each segment a bead of shell, smaller toward the tip, a dark joint
    # between them.
    for j in range(len(pts) - 1):
        m = P.lerp2(pts[j], pts[j + 1], 0.5)
        r = 2.0 - j * 0.15
        pic.form([(m[0] - r, m[1]), (m[0] - r * 0.6, m[1] - r), (m[0] + r * 0.6, m[1] - r), (m[0] + r, m[1]),
                  (m[0] + r * 0.6, m[1] + r), (m[0] - r * 0.6, m[1] + r)], SHELL, bias=0.25)
    # A dark ring at every joint so the segments read.
    for j in range(1, len(pts) - 1):
        a0 = math.atan2(pts[j + 1][1] - pts[j - 1][1], pts[j + 1][0] - pts[j - 1][0]) + math.pi / 2
        r = 2.0 - j * 0.15
        q = pts[j]
        pic.line((q[0] - math.cos(a0) * r, q[1] - math.sin(a0) * r), (q[0] + math.cos(a0) * r, q[1] + math.sin(a0) * r), BAND.r[0])
    # The bulb and the hooked sting.
    tip = pts[-1]
    pic.form([(tip[0] - 2.8, tip[1]), (tip[0] - 1.6, tip[1] - 2.4), (tip[0] + 1.4, tip[1] - 2.4), (tip[0] + 3.0, tip[1]),
              (tip[0] + 1.4, tip[1] + 2.4), (tip[0] - 1.6, tip[1] + 2.2)], STING, bias=0.25)
    a = math.radians(_tail_dirs(p)[-1] + 70)
    sting = (tip[0] + math.cos(a) * 4.6, tip[1] + math.sin(a) * 4.6)
    mid = (tip[0] + math.cos(a - 0.5) * 2.6, tip[1] + math.sin(a - 0.5) * 2.6)
    pic.tube([tip, mid, sting], 1.8, 0.5, P.ramp("5a2a26", "34161a", "1c0c10"))
    # ---- the body: a long abdomen of overlapping plates, the head-shield
    # before it.
    abd = [(cx - 12.5, by + 0.6), (cx - 11.5, by - 2.8), (cx - 6.0, by - 4.4), (cx + 1.0, by - 4.2), (cx + 3.0, by - 1.0),
           (cx + 2.0, by + 2.6), (cx - 6.0, by + 3.2), (cx - 11.0, by + 2.6)]
    pic.form(abd, SHELL, bias=0.2)
    head = (cx + 5.0, by - 0.3)
    pic.form([(head[0] - 3.6, head[1] - 3.4), (head[0] + 2.4, head[1] - 3.2), (head[0] + 4.8, head[1] - 1.0), (head[0] + 4.4, head[1] + 2.0),
              (head[0] - 3.2, head[1] + 2.8)], SHELL, bias=0.3)
    # The plates: a dark seam and a lit lip on each.
    for j in range(4):
        x = cx - 9 + j * 3.2
        pic.line((x, by - 3.6 + abs(j - 1.5) * 0.3), (x + 0.4, by + 2.4), BAND.r[0])
        pic.line((x + 1, by - 3.8 + abs(j - 1.5) * 0.3), (x + 1.4, by - 2.0), SHELL.r[4])
    # The head-shield: a dark seam where it meets the abdomen.
    pic.line((head[0] - 3.4, head[1] - 3.0), (head[0] - 3.0, head[1] + 2.4), BAND.r[0])
    if p["eye"] > 0.5:
        pic.px(head[0] + 1.5, head[1] - 2.2, EYE)
        pic.px(head[0] + 3.0, head[1] - 1.8, EYE)
    else:
        pic.line((head[0] + 1, head[1] - 2), (head[0] + 3, head[1] - 2), BAND.r[0])
    # Near legs and claw over the body.
    for k in (3, 2, 1, 0):
        leg(k, True)
    _claw(pic, (cx + 7, by + 1.0), p, True)
    img = pic.finish()
    if side:
        # Tipped over on its side: lean the whole drawing back a little.
        import numpy as np
        from PIL import Image
        a = np.array(img)
        for y in range(a.shape[0]):
            sh = int(round((G - y) * 0.12 * side))
            if sh:
                a[y] = np.roll(a[y], -sh, axis=0)
        img = Image.fromarray(a, "RGBA")
    return img

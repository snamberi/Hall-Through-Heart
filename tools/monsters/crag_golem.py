"""The crag golem: a hulk of fitted boulders, a broad cracked chest and a
small head sunk between massive shoulders, arms of stacked stones ending
in fists the size of its head, short pillar legs. Moss and small ferns
grow in its joints, and an amber light glows through the seams between its
stones, brightest in the chest. It raises both fists high and brings them
down in a slam that cracks the ground; struck, chips fly; it dies coming
apart, its stones tumbling into a heap with the light going out.
"""
import math

import numpy as np

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 128
STONE = ramp("b4aca0", "8e8678", "6a6458", "4a463e", "302e28")
FAR = K.darker(STONE, 0.74)
MOSS = ramp("9ac860", "74a040", "547a2e", "3a5a20", "263c14")
GLOW = ramp("fff0b0", "ffc860", "f09030", "b85a18", "7a3410")
OUT = C("141210")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=0.0, step=(0.0, 0.0), arms=0.0, slam=0.0, crack=0.0, chips=0.0, crumble=0.0, glow=0.6, head=0.0)
    p.update(kw)
    return p


def _stomp():
    out = []
    for i in range(8):
        a = i / 8 * math.tau
        out.append(pose(by=-max(0, math.sin(a)) * 1.5, lean=1.0 + math.sin(a) * 0.6, step=(math.sin(a) * 5, max(0, math.cos(a)) * 3), head=math.sin(a) * 0.5))
    return out


ANIMS = {
    "idle": [pose(glow=g) for g in (0.5, 0.65, 0.8, 0.65)],
    "walk": _stomp(),
    "windup": [pose(arms=k / 5 * 0.88, lean=-k * 0.5, glow=0.6 + k * 0.08) for k in range(6)],
    "lunge": [pose(arms=1.0, slam=0.3, lean=0, glow=1.0), pose(slam=0.75, lean=3, glow=1.0, bx=2), pose(slam=1.0, lean=4, crack=0.6, glow=1.0, bx=3),
              pose(slam=1.0, lean=4, crack=1.0, glow=0.8, bx=3), pose(slam=0.5, lean=2, crack=0.5, bx=2), pose(lean=1)],
    "hurt": [pose(chips=1.0, bx=-3, lean=-2, glow=1.0), pose(chips=0.5, bx=-2, lean=-1), pose(chips=0.15, bx=-1)],
    "death": [pose(chips=1.0, lean=-2, glow=1.0), pose(crumble=0.15, glow=0.8), pose(crumble=0.3, glow=0.6), pose(crumble=0.45, glow=0.45), pose(crumble=0.6, glow=0.3),
              pose(crumble=0.8, glow=0.15), pose(crumble=1.0, glow=0.05), pose(crumble=1.0, glow=0.0)],
    "rest": [pose(by=3, lean=2, glow=0.3, head=1) for _ in range(4)],
    "scratch": [pose(head=-1.5), pose(head=1.5), pose(head=-1.5), pose()],
    "stretch": [pose(), pose(arms=0.6, lean=-1), pose(arms=0.9, lean=-1.5, glow=0.9), pose()],
}


S = 1.3


def _boulder(cx, cy, rx, ry, seed):
    rx, ry = rx * S, ry * S
    """A rough rounded stone: an ellipse with a broken edge."""
    rng = np.random.default_rng(seed)
    n = 9
    pts = []
    for k in range(n):
        a = k / n * math.tau
        r = 1.0 + rng.uniform(-0.12, 0.08)
        pts.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r))
    inside = polygon(pts)[0]
    e = ellipse(cx, cy, rx, ry)
    return inside, e[1], e[2], e[3]


def _seams(cv, mask, glow):
    """The light showing through the seam round a stone."""
    edge = mask & ~K._shrink(mask)
    k = 1 if glow > 0.95 else 2 if glow > 0.75 else 3 if glow > 0.35 else 4
    if glow <= 0.05:
        return
    cv.rgba[edge] = GLOW[k]
    cv.glow[edge] = glow > 0.75


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 60 + p["bx"]
    cr = p["crumble"]
    cv.shadow(cx + 2, 30 + cr * 6, alpha=75)
    glow = p["glow"]
    rng = np.random.default_rng(2)
    if cr >= 0.5:
        # A heap of stones settling, the light going out between them.
        k = (cr - 0.5) * 2
        stones = [(-16, -5, 9, 6), (-4, -6, 10, 7), (10, -5, 9, 6), (20, -3, 6, 4), (-24, -3, 6, 4), (-10, -13 + k * 4, 8, 6), (5, -14 + k * 5, 9, 6), (-1, -21 + k * 9, 6, 5)]
        for j, (dx, dy, rx, ry) in enumerate(stones):
            m = cv.paint(_boulder(cx + dx, G + dy, rx, ry, j), STONE if j % 3 else FAR)
            _seams(cv, m, glow)
        cv.paint(ellipse(cx - 6, G - 8 + k * 3, 4, 2), MOSS)
        cv.outline(OUT)
        return cv.image()
    lean = p["lean"]
    sink = cr * 20
    hip = (cx - 2, G - 22 * S + p["by"] + sink)
    chest = (cx + 1 + lean, hip[1] - 16 * S + sink * 0.2)
    sx, up = p["step"]
    arms = p["arms"]
    slam = p["slam"]

    def arm(far):
        tones = FAR if far else STONE
        sh = (chest[0] + (-10 if far else 10) * S, chest[1] - 4 * S)
        if slam > 0:
            fist = (chest[0] + (16 + slam * 6 + (-3 if far else 0)) * S, K.lerp(chest[1] - 30 * S, G - 8, slam))
        else:
            fist = (K.lerp(sh[0] + 6 * S, chest[0] + (0 if far else 4) * S, arms), K.lerp(G - 20 * S + sink, chest[1] - 22 * S, arms))
        el = (K.lerp(sh[0], fist[0], 0.5) + (2 if arms < 0.5 else -3), K.lerp(sh[1], fist[1], 0.5))
        for (x, y, rx, ry, sd) in ((sh[0], sh[1], 8, 7, 11 + far), (el[0], el[1], 6, 6, 13 + far), (fist[0], fist[1], 8.5, 7.5, 17 + far)):
            m = cv.paint(_boulder(x, y, rx, ry, sd), tones)
            _seams(cv, m, glow * (0.6 if far else 1.0))
        for j in range(3):
            cv.line((fist[0] + 2 + j * 2.5, fist[1] - 5), (fist[0] + 3 + j * 2.5, fist[1] + 2), tones[3])
        return fist

    # Far leg and arm.
    lf = (hip[0] - 7 * S - sx * 0.5, G - 9 - max(0, -up))
    m = cv.paint(_boulder(lf[0], lf[1], 6.5, 7.5, 3), FAR)
    _seams(cv, m, glow * 0.6)
    fist_far = arm(True)
    # The body: hips, a broad cracked chest of stones fitted together.
    pieces = [(hip[0], hip[1], 13, 8, 4), (chest[0] - 6 * S, chest[1] + 2 * S, 10, 10, 5), (chest[0] + 7 * S, chest[1] + 1 * S, 10, 10, 6),
              (chest[0], chest[1] - 7 * S, 13, 7, 7), (hip[0] + 1, hip[1] - 9 * S, 11, 7, 8)]
    masks = []
    for (x, y, rx, ry, sd) in pieces:
        m = cv.paint(_boulder(x, y, rx, ry, sd), STONE)
        _seams(cv, m, glow)
        masks.append(m)
    cv.body = np.any(masks, axis=0)
    # The core glowing through a crack in the chest.
    core = ellipse(chest[0] + 1, chest[1] + 1, 3.5, 4)[0]
    cv.flat(core, GLOW[1] if glow > 0.5 else GLOW[3], glow=glow > 0.3)
    cv.put(chest[0] + 1, chest[1], GLOW[0], glow=True)
    # Moss in the joints and a little fern.
    for (dx, dy) in ((-10, -8), (-8, -9), (8, -10), (-2, 6), (0, 7), (11, 4)):
        cv.put(chest[0] + dx, chest[1] + dy, MOSS[(dx + dy) % 3])
    cv.line((chest[0] - 9, chest[1] - 9), (chest[0] - 11, chest[1] - 14), MOSS[2])
    cv.put(chest[0] - 12, chest[1] - 14, MOSS[1])
    # The head sunk between the shoulders: a small stone, a slit of light.
    head = (chest[0] + 3 + p["head"], chest[1] - 15 * S)
    hm = cv.paint(_boulder(head[0], head[1], 6, 5, 9), STONE)
    _seams(cv, hm, glow * 0.7)
    cv.line((head[0] + 1, head[1]), (head[0] + 5, head[1] - 0.5), GLOW[1] if glow > 0.2 else STONE[4], glow=glow > 0.2)
    # Near leg and arm.
    rf = (hip[0] + 7 * S + sx * 0.5, G - 9 - up)
    m = cv.paint(_boulder(rf[0], rf[1], 7, 8, 1), STONE)
    _seams(cv, m, glow)
    fist = arm(False)
    # The slam: cracks across the ground and flying grit.
    if p["crack"] > 0:
        base = (fist[0] + 2, G - 1)
        for j, ang in enumerate((-0.2, 0.15, 3.0, 2.7)):
            length = 8 + p["crack"] * 14
            x, y = base
            for s in range(int(length)):
                x += math.cos(ang) * 1.0
                y += math.sin(ang) * 0.25 + (0.5 if s % 3 == 0 else 0)
                cv.put(x, y, C("2a2420"))
        for j in range(8):
            a = math.radians(200 + j * 18)
            cv.put(base[0] + math.cos(a) * (8 + p["crack"] * 8), base[1] - 2 + math.sin(a) * (6 + p["crack"] * 6), STONE[j % 3])
    if p["chips"] > 0:
        for j in range(7):
            a = j / 7 * math.tau
            r = 18 + p["chips"] * 10
            cv.put(chest[0] + math.cos(a) * r, chest[1] + math.sin(a) * r * 0.7, STONE[1 + j % 3])
    cv.outline(OUT)
    cv.halo(GLOW[2], alpha=int(50 * glow), reach=1)
    return cv.image()

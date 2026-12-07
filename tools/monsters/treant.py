"""The treant: an old tree that has pulled its roots from the ground and
walks on them. A thick trunk of furrowed bark, a split in it like a mouth,
a hollow knot above where two green lights burn for eyes, two great
branch-arms knotted at the elbow with twiggy fingers, and a wide crown of
leaves full of moss and a bird's nest. It raises its arms and brings them
crashing down while roots burst from the ground before it; struck, bark
and leaves fly; it dies falling, becoming a log in a drift of leaves.
"""
import math

import numpy as np

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 128
BARK = ramp("9a7a58", "7a5c40", "5a422c", "3e2c1c", "281c12")
FAR = K.darker(BARK, 0.72)
LEAF = ramp("a8d070", "7cae4e", "5a8a3a", "3e6a2a", "28481a")
LEAF_FAR = K.darker(LEAF, 0.75)
MOSS = ramp("b4d878", "8ab858", "68943e", "4a6e2c", "30481c")
EYE = C("b8ff70")
HOLLOW = C("140c08")
OUT = C("120c08")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=0.0, step=(0.0, 0.0), arms=0.0, slam=0.0, roots=0.0, sway=0.0, fly=0.0, fall=0.0, mouth=0.2, eye=1.0, t=0.0)
    p.update(kw)
    return p


def _stride():
    out = []
    for i in range(8):
        a = i / 8 * math.tau
        out.append(pose(by=-max(0, math.sin(a)) * 1.5, step=(math.sin(a) * 6, max(0, math.cos(a)) * 3), sway=math.sin(a) * 1.2, lean=1, t=i / 8))
    return out


ANIMS = {
    "idle": [pose(sway=s, t=k / 4) for k, s in enumerate((0, 0.6, 1.0, 0.6))],
    "walk": _stride(),
    "windup": [pose(arms=k / 5 * 0.88, lean=-k * 0.5, mouth=0.2 + k * 0.12, sway=-k * 0.3) for k in range(6)],
    "lunge": [pose(arms=1.0, slam=0.3, mouth=1.0), pose(slam=0.7, lean=3, bx=2, mouth=1.0), pose(slam=1.0, lean=4, bx=3, roots=0.5, mouth=0.8),
              pose(slam=1.0, lean=4, bx=3, roots=1.0, mouth=0.6), pose(slam=0.5, lean=2, bx=2, roots=0.6), pose(roots=0.2)],
    "hurt": [pose(fly=1.0, bx=-3, lean=-2, eye=0.0, mouth=0.8), pose(fly=0.5, bx=-2, lean=-1), pose(fly=0.15, bx=-1)],
    "death": [pose(fly=1.0, lean=-2, eye=0.0), pose(lean=2, eye=0.0, fly=0.4), pose(fall=0.2, eye=0.0), pose(fall=0.45, eye=0.0), pose(fall=0.7, eye=0.0),
              pose(fall=1.0, eye=0.0, t=0.0), pose(fall=1.0, eye=0.0, t=0.4), pose(fall=1.0, eye=0.0, t=0.8)],
    "rest": [pose(by=2, sway=s, eye=0.3) for s in (0, 0.3, 0.6, 0.3)],
    "scratch": [pose(arms=0.4), pose(arms=0.2, sway=1), pose(arms=0.4), pose()],
    "stretch": [pose(), pose(arms=0.6, sway=-1), pose(arms=0.9, sway=-1.5, mouth=0.8), pose()],
}


def _crown(cv, cx, cy, rx, ry, seed, sway):
    rng = np.random.default_rng(seed)
    blobs = []
    for k in range(9):
        a = k / 9 * math.tau
        blobs.append(ellipse(cx + math.cos(a) * rx * 0.6 + sway, cy + math.sin(a) * ry * 0.5, rx * 0.5, ry * 0.5, tufts=(0.01, math.tau - 0.01, 7, 0.12)))
    blobs.append(ellipse(cx + sway, cy, rx * 0.7, ry * 0.7))
    crown = union(*blobs)
    m = cv.paint(crown, LEAF)
    ys, xs = m.nonzero()
    for y, x in zip(ys, xs):
        n = rng.random()
        if n < 0.07:
            cv.rgba[y, x] = LEAF[0]
        elif n < 0.13:
            cv.rgba[y, x] = LEAF[3]
    return m


def _arm(cv, sh, hand, tones, leaf=True):
    el = (K.lerp(sh[0], hand[0], 0.5) + 2, K.lerp(sh[1], hand[1], 0.5) - 3)
    cv.paint(union(capsule(sh[0], sh[1], el[0], el[1], 4.5, 3.6), capsule(el[0], el[1], hand[0], hand[1], 3.6, 2.4), ellipse(el[0], el[1], 4.2, 4)), tones)
    ang = math.atan2(hand[1] - el[1], hand[0] - el[0])
    for k in (-1, 0, 1):
        a = ang + k * 0.5
        tip = (hand[0] + math.cos(a) * 7, hand[1] + math.sin(a) * 7)
        cv.paint(capsule(hand[0], hand[1], tip[0], tip[1], 1.4, 0.6), tones)
        if leaf and k != 0:
            cv.paint(ellipse(tip[0], tip[1] - 1, 2.2, 1.6), LEAF)
    return el


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 60 + p["bx"]
    fall = p["fall"]
    cv.shadow(cx + 2, 32 + fall * 10, alpha=75)
    rng = np.random.default_rng(7)
    if fall >= 1.0:
        # The log, its crown spread on the ground, leaves settling.
        cv.paint(capsule(cx - 30, G - 6, cx + 10, G - 7, 7, 8), BARK)
        for k in range(4):
            cv.line((cx - 26 + k * 9, G - 12), (cx - 24 + k * 9, G - 2), BARK[3])
        cv.paint(ellipse(cx - 32, G - 6, 3, 7), [C("c8a87a"), C("a88a5c"), C("8a6c44"), C("6a5032"), C("4a3622")])
        crown = union(ellipse(cx + 24, G - 7, 14, 7), ellipse(cx + 16, G - 5, 9, 5))
        cv.paint(crown, LEAF)
        for k in range(8):
            x = cx - 20 + k * 7 + math.sin(k * 2 + p["t"] * 5) * 3
            y = G - 30 + ((k * 9 + p["t"] * 30) % 26)
            cv.put(x, y, LEAF[k % 3])
            cv.put(x + 1, y, LEAF[(k + 1) % 3])
        cv.outline(OUT)
        return cv.image()
    lean = p["lean"] + fall * 18
    drop = fall * 14
    sway = p["sway"]
    base = (cx, G - 20 + p["by"] + drop * 0.5)
    top = (cx + 2 + lean, base[1] - 30 + drop)
    sx, up = p["step"]
    arms, slam = p["arms"], p["slam"]
    # Root-legs: thick splayed roots at the foot of the trunk.
    def roots(far):
        tones = FAR if far else BARK
        for k, (dx, spread) in enumerate(((-6, -14), (6, 14)) if not far else ((-2, -9), (3, 10))):
            s_ = (sx if k else -sx) * (1 if not far else -0.6)
            hip = (base[0] + dx, base[1] + 4)
            foot = (hip[0] + spread * 0.6 + s_, G - 1 - (up if k and not far else 0))
            mid = (K.lerp(hip[0], foot[0], 0.5) + spread * 0.15, K.lerp(hip[1], foot[1], 0.5) - 1)
            cv.paint(union(capsule(hip[0], hip[1], mid[0], mid[1], 5.5, 4.4), capsule(mid[0], mid[1], foot[0], foot[1], 4.4, 2.6)), tones)
            for j in (-1, 1):
                cv.paint(capsule(foot[0], foot[1], foot[0] + j * 6 + spread * 0.15, foot[1] + 0.5, 1.8, 0.8), tones)
    roots(True)
    # Far branch-arm.
    if slam > 0:
        fh = (top[0] + 14 + slam * 8, K.lerp(top[1] - 26, G - 6, slam))
    else:
        fh = (K.lerp(top[0] - 14, top[0] - 4, arms), K.lerp(base[1] + 2, top[1] - 26, arms))
    _arm(cv, (top[0] - 8, top[1] + 6), fh, FAR, leaf=False)
    # The crown behind the trunk's top.
    _crown(cv, top[0] - 2, top[1] - 12, 24, 17, 3, sway)
    # The trunk: wide at the root flare, furrowed bark, moss.
    trunk = union(polygon([(base[0] - 12, base[1] + 6), (base[0] + 12, base[1] + 6), (top[0] + 9, top[1]), (top[0] - 9, top[1])], nx=-0.2),
                  ellipse(base[0], base[1] + 4, 13, 6), ellipse(top[0], top[1], 9, 5))
    cv.paint(trunk, BARK)
    cv.body = trunk[0].copy()
    for k in range(6):
        x0 = base[0] - 9 + k * 3.6
        x1 = top[0] - 7 + k * 2.8
        cv.line((x0, base[1] + 4), (x1, top[1] + 3), BARK[3] if k % 2 else BARK[2])
    for (dx, dy) in ((-8, 0), (-7, -2), (-9, 2), (-6, -12), (-8, -14)):
        cv.put(base[0] + dx + lean * 0.3, base[1] + dy, MOSS[(dx + dy) % 3])
    # The face: a hollow knot with two green lights, a split for a mouth.
    face = (K.lerp(base[0], top[0], 0.65) + 3, K.lerp(base[1], top[1], 0.65))
    cv.flat(ellipse(face[0], face[1], 6, 3.5)[0], HOLLOW)
    if p["eye"] > 0.3:
        for dx in (-2.5, 2.5):
            cv.put(face[0] + dx, face[1], EYE, glow=True)
            cv.put(face[0] + dx + 0.6, face[1] - 0.6, C("f0ffd8"), glow=True)
    m = p["mouth"]
    cv.paint(polygon([(face[0] - 4, face[1] + 7), (face[0] + 4, face[1] + 6.5), (face[0] + 2, face[1] + 8 + m * 5), (face[0] - 2, face[1] + 8 + m * 4)]), [HOLLOW] * 5)
    # The crown's front edge over the trunk top, with a nest in it.
    _crown(cv, top[0] + 4, top[1] - 4, 16, 9, 5, sway * 1.2)
    nest = (top[0] - 6 + sway, top[1] - 8)
    cv.paint(ellipse(nest[0], nest[1], 3.5, 2), BARK)
    cv.put(nest[0], nest[1] - 1, C("d8e8f0"))
    roots(False)
    # Near branch-arm.
    if slam > 0:
        nh = (top[0] + 18 + slam * 8, K.lerp(top[1] - 28, G - 4, slam))
    else:
        nh = (K.lerp(top[0] + 12, top[0] + 6, arms), K.lerp(base[1] + 4, top[1] - 28, arms))
    _arm(cv, (top[0] + 6, top[1] + 6), nh, BARK)
    # Roots bursting from the ground before it.
    if p["roots"] > 0:
        for k in range(4):
            x = nh[0] - 6 + k * 7
            h = p["roots"] * (8 + (k % 2) * 5)
            cv.paint(polygon([(x - 2, G), (x + 0.5, G - h), (x + 2.5, G)]), BARK)
            cv.put(x + 0.5, G - h, MOSS[1])
        for k in range(6):
            cv.put(nh[0] - 8 + k * 5, G - 1 - (k % 2), C("6a5038"))
    if p["fly"] > 0:
        for k in range(8):
            a = k / 8 * math.tau
            r = 22 + p["fly"] * 10
            cv.put(top[0] + math.cos(a) * r, top[1] - 4 + math.sin(a) * r * 0.6, LEAF[k % 3] if k % 3 else BARK[1])
    cv.outline(OUT)
    return cv.image()

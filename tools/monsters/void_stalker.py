"""The void stalker: a gaunt hunched walker of living night, its body a
starry void held in a violet edge of light, long thin arms ending in four
blade-like claws, digitigrade legs, and a narrow crescent of a head with a
single violet eye and two swept horns. It flickers as it moves, leaving a
faint afterimage. It crouches, then strikes in a three-slash combo; struck,
it flickers apart; it dies unravelling into motes that drift up and out.
"""
import math

import numpy as np

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
EDGE = ramp("e8b8ff", "b878f0", "7a40c8", "4a2090", "2a1058")
VOID = C("0e0618")
STAR = [C("ffffff"), C("d0b0ff"), C("8ad0ff")]
CLAW = ramp("fff0ff", "e0c8f0", "b49ad0", "7a68a0", "4a3e68")
EYE = C("ff70ff")
OUT = C("08040e")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=0.0, step=(0.0, 0.0), near_hand=(10.0, 8.0), far_hand=(8.0, 9.0), slash=0, crouch=0.0, after=0.0, flick=0.0, unravel=0.0, t=0.0, head=0.0)
    p.update(kw)
    return p


def _prowl():
    out = []
    for i in range(8):
        a = i / 8 * math.tau
        out.append(pose(t=i / 8, by=-abs(math.sin(a)) * 1.2, lean=2, step=(math.sin(a) * 5, max(0, math.cos(a)) * 2.5),
                        near_hand=(11 - math.sin(a) * 2, 9), far_hand=(9 + math.sin(a) * 2, 10), after=0.6 if i % 2 else 0.0))
    return out


ANIMS = {
    "idle": [pose(t=k / 4, by=0.5 * (k % 2), head=0.4 * (k % 2)) for k in range(4)],
    "walk": _prowl(),
    "windup": [pose(t=k / 6, crouch=k / 5, lean=k * 0.6, near_hand=(4 - k, -2 - k * 1.2), far_hand=(2 - k * 0.6, 0 - k)) for k in range(6)],
    "lunge": [pose(lean=4, bx=4, near_hand=(15, -4), far_hand=(6, 4), slash=1, after=1.0), pose(lean=4.5, bx=6, near_hand=(13, 12), far_hand=(14, -3), slash=2, after=1.0),
              pose(lean=5, bx=7, near_hand=(16, 5), far_hand=(12, 12), slash=3, after=1.0), pose(lean=3, bx=5, near_hand=(12, 10), far_hand=(10, 11)),
              pose(lean=2, bx=2), pose()],
    "hurt": [pose(flick=1.0, bx=-3, lean=-1), pose(flick=0.5, bx=-2), pose(flick=0.15, bx=-1)],
    "death": [pose(flick=0.6), pose(unravel=0.15), pose(unravel=0.3), pose(unravel=0.45), pose(unravel=0.6), pose(unravel=0.75), pose(unravel=0.9), pose(unravel=1.0)],
    "rest": [pose(t=k / 4, crouch=1.0, lean=3, near_hand=(8, 12), far_hand=(6, 12)) for k in range(4)],
    "scratch": [pose(head=1.5), pose(head=-1), pose(head=1.5), pose()],
    "stretch": [pose(), pose(near_hand=(6, -12), far_hand=(-4, -10), lean=-1), pose(near_hand=(5, -14), far_hand=(-5, -12), lean=-1.5), pose()],
}


def _figure(cv, p, cx, G, ghost=False):
    lean = p["lean"]
    cr = p["crouch"]
    hip = (cx, G - 20 + p["by"] + cr * 5)
    sh = (cx + 3 + lean, hip[1] - 13 + cr * 2 + abs(lean) * 0.4)
    head = (sh[0] + 4 + p["head"] * 0.3, sh[1] - 4)
    sx, up = p["step"]
    tones = EDGE if not ghost else [c[:3] + (60,) for c in EDGE]

    def leg(far, s, lift):
        h = (hip[0] + (-1 if far else 1), hip[1])
        foot = (h[0] + s + 2, G - 1 - lift)
        knee = (h[0] + 5, h[1] + 6 + cr * 1.5)
        heel = (K.lerp(knee[0], foot[0], 0.55) - 3, K.lerp(knee[1], foot[1], 0.55) + 1)
        sh_ = union(capsule(h[0], h[1], knee[0], knee[1], 2.6, 2.0), capsule(knee[0], knee[1], heel[0], heel[1], 1.8, 1.4),
                    capsule(heel[0], heel[1], foot[0], foot[1], 1.4, 1.2))
        return sh_, foot

    def arm(far, hand_off):
        s = (sh[0] + (-2 if far else 1), sh[1] + 1)
        hand = (s[0] + hand_off[0], s[1] + hand_off[1])
        el = K.ik(s, hand, 8, 8, 1 if hand_off[1] > -4 else -1)
        return union(capsule(s[0], s[1], el[0], el[1], 1.8, 1.4), capsule(el[0], el[1], hand[0], hand[1], 1.4, 1.1)), el, hand

    shapes = []
    l1, f1 = leg(True, -sx, max(0, -up))
    a1, e1, h1 = arm(True, p["far_hand"])
    body = union(ellipse(hip[0], hip[1] - 2, 5.5, 4.5), capsule(hip[0], hip[1] - 2, sh[0], sh[1] + 1, 5, 6.5), ellipse(sh[0], sh[1] + 1, 6.5, 5))
    l2, f2 = leg(False, sx, up)
    a2, e2, h2 = arm(False, p["near_hand"])
    hd = union(ellipse(head[0], head[1], 3.6, 3), polygon([(head[0] - 1, head[1] - 2), (head[0] + 9, head[1] + 1), (head[0] + 1, head[1] + 2.5)]))
    horn = [polygon([(head[0] - 2, head[1] - 2), (head[0] - 9, head[1] - 9), (head[0] - 6, head[1] - 4), (head[0], head[1] - 1)]),
            polygon([(head[0], head[1] - 2.5), (head[0] - 4, head[1] - 11), (head[0] - 2, head[1] - 5), (head[0] + 2, head[1] - 2)])]
    for part in (l1, a1, body, l2, horn[0], horn[1], hd, a2):
        m = cv.paint(part, tones)
        if not ghost:
            # Inside the edge, the void: dark with a scatter of stars.
            inner = m & K._shrink(K._shrink(m))
            cv.rgba[inner] = VOID
    for el, hand, far in ((e1, h1, True), (e2, h2, False)):
        ang = math.atan2(hand[1] - el[1], hand[0] - el[0])
        for k in (-1.5, -0.5, 0.5, 1.5):
            a = ang + k * 0.28
            for j in range(1, 7):
                c = CLAW[0 if j < 3 else 2 if j < 5 else 3]
                if far:
                    c = K.darker([c], 0.75)[0]
                if ghost:
                    c = c[:3] + (90,)
                cv.put(hand[0] + math.cos(a) * j, hand[1] + math.sin(a) * j, c)
    return hip, sh, head


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 42 + p["bx"]
    un = p["unravel"]
    cv.shadow(cx + 2, 12 * (1 - un), alpha=55)
    if p["after"]:
        _figure(cv, dict(p, near_hand=(p["near_hand"][0] - 3, p["near_hand"][1])), cx - 6, G, ghost=True)
        cv.rgba[cv.layer >= 0] = cv.rgba[cv.layer >= 0]
        ghost_layer = cv.layer.copy()
    hip, sh, head = _figure(cv, p, cx, G)
    # Stars in the void, shifting slowly.
    rng = np.random.default_rng(11)
    void = np.all(cv.rgba == np.array(VOID, np.uint8), axis=2)
    ys, xs = void.nonzero()
    for y, x in zip(ys, xs):
        r = (x * 7 + y * 13 + int(p["t"] * 8)) % 23
        if r == 0:
            cv.rgba[y, x] = STAR[(x + y) % 3]
        elif r == 7:
            cv.rgba[y, x] = C("2a1048")
    cv.put(head[0] + 3, head[1], EYE, glow=True)
    cv.put(head[0] + 4, head[1], C("ffffff"), glow=True)
    # Slashes: crescents of violet light.
    if p["slash"]:
        c0 = (sh[0] + 3, sh[1] + 3)
        arcs = {1: (-2.0, -0.4), 2: (0.6, -1.2), 3: (-0.6, 1.0)}
        a0, a1 = arcs[p["slash"]]
        for k in range(22):
            a = a0 + (a1 - a0) * k / 21
            for w in range(3):
                r = 17 - w
                x, y = c0[0] + math.cos(a) * r, c0[1] + math.sin(a) * r
                xi, yi = int(x), int(y)
                if 0 <= xi < K.F and 0 <= yi < K.F and cv.layer[yi, xi] < 0:
                    cv.put(x, y, [C("ffffff"), EDGE[0], EDGE[1]][w], glow=True)
    # Flickering apart when struck: rows of the figure slide sideways.
    if p["flick"] > 0:
        img = cv.rgba.copy()
        lay = cv.layer.copy()
        for y in range(K.F):
            if (y // 2) % 3 == 0:
                shift = int(p["flick"] * (3 if (y // 6) % 2 else -3))
                cv.rgba[y] = np.roll(img[y], shift, axis=0)
                cv.layer[y] = np.roll(lay[y], shift, axis=0)
    # Unravelling into motes that drift up and out.
    if un > 0:
        filled = (cv.layer >= 0) & (cv.rgba[:, :, 3] > 0)
        ys, xs = filled.nonzero()
        keep = rng.random(len(ys)) > un
        moved = []
        for y, x, k in zip(ys, xs, keep):
            if not k:
                c = cv.rgba[y, x].copy()
                cv.rgba[y, x] = 0
                cv.layer[y, x] = -1
                if rng.random() < 0.12:
                    moved.append((x + rng.normal(0, 4) * un, y - un * 20 * rng.random(), c))
        for x, y, c in moved:
            cv.put(x, y, EDGE[rng.integers(0, 3)], glow=True)
    cv.outline(OUT)
    cv.halo(EDGE[2], alpha=60, reach=1)
    return cv.image()

"""The dune mummy: a gaunt figure bound in sand-yellowed linen, wound in
bands that cross its body, loose strips trailing from its arms and waist,
a gold collar and two amber eyes burning in a gap of its wrappings. It
drags one foot as it walks, arms reaching. It raises both hands high and
rakes them down; struck, sand puffs from it; it dies unwinding, the bands
falling into a pile of linen and sand with the collar on top.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
LINEN = ramp("efe2bc", "d4c298", "ae9c74", "847452", "5a4e36")
FAR = K.darker(LINEN, 0.74)
GAP = C("1a120a")
GOLD = ramp("ffe890", "f0c040", "c08a20", "8a5e14", "5a3c0c")
EYE = C("ffb030")
SAND = ramp("f0d8a0", "d8bc80", "b89a60", "8a7244", "5e4c2e")
OUT = C("1c140c")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=0.0, step=(0.0, 0.0), drag=0.0, near_hand=(8.0, 4.0), far_hand=(7.0, 6.0), puff=0.0, eye=1.0, unwind=0.0, head=0.0, smear=0)
    p.update(kw)
    return p


def _shuffle():
    out = []
    for i in range(8):
        a = i / 8 * math.tau
        out.append(pose(by=-max(0, math.sin(a)) * 0.8, lean=1.0, step=(math.sin(a) * 4, max(0, math.cos(a)) * 1.5), drag=max(0, -math.sin(a)),
                        near_hand=(9 + math.sin(a), 3), far_hand=(8 - math.sin(a), 5), head=math.sin(a) * 0.5))
    return out


ANIMS = {
    "idle": [pose(), pose(by=0.5, head=0.5), pose(by=1, head=1, near_hand=(8, 5)), pose(by=0.5, head=0.5)],
    "walk": _shuffle(),
    "windup": [pose(lean=-k * 0.45, near_hand=(4 - k * 0.6, -4 - k * 2.2), far_hand=(3 - k * 0.5, -3 - k * 2.0)) for k in range(6)],
    "lunge": [pose(lean=2, near_hand=(13, -4), far_hand=(11, -3), smear=1), pose(lean=3.5, bx=2, near_hand=(14, 6), far_hand=(12, 7), smear=2),
              pose(lean=3.5, bx=3, near_hand=(10, 14), far_hand=(9, 14), smear=3), pose(lean=2, bx=2, near_hand=(8, 10), far_hand=(7, 10)),
              pose(lean=1, bx=1), pose()],
    "hurt": [pose(puff=1.0, bx=-3, lean=-2, eye=0.0, near_hand=(3, 6), far_hand=(2, 7)), pose(puff=0.5, bx=-2, lean=-1, eye=0.0), pose(puff=0.1, bx=-1)],
    "death": [pose(puff=1.0, lean=-2, eye=0.0), pose(unwind=0.15, puff=0.6, eye=0.0), pose(unwind=0.3, eye=0.0), pose(unwind=0.5, eye=0.0),
              pose(unwind=0.7, eye=0.0), pose(unwind=0.9, eye=0.0), pose(unwind=1.0, eye=0.0), pose(unwind=1.0, eye=0.0)],
    "rest": [pose(by=2, lean=2, eye=0.4, near_hand=(5, 10), far_hand=(4, 10)), pose(by=2.5, lean=2, eye=0.4, near_hand=(5, 10), far_hand=(4, 10)),
             pose(by=2.5, lean=2.2, eye=0.1, near_hand=(5, 10), far_hand=(4, 10)), pose(by=2, lean=2, eye=0.4, near_hand=(5, 10), far_hand=(4, 10))],
    "scratch": [pose(head=-1), pose(head=1), pose(head=-1), pose()],
    "stretch": [pose(), pose(lean=-1, near_hand=(3, -10), far_hand=(1, -9)), pose(lean=-1.5, near_hand=(2, -12), far_hand=(0, -11)), pose()],
}


def _bands(cv, mask, seed, step=3):
    """Lines of wrapping across a limb or the body, each band slanting a
    little differently, a darker edge where one overlaps the next."""
    ys, xs = mask.nonzero()
    if len(ys) == 0:
        return
    for y, x in zip(ys, xs):
        slant = ((y * 2 + x * (1 if (y // step + seed) % 2 else -1)) % (step * 2))
        if slant == 0:
            cv.rgba[y, x] = LINEN[3]
        elif slant == 1:
            cv.rgba[y, x] = LINEN[1] if cv.rgba[y, x][0] > LINEN[2][0] else LINEN[2]


def _limb(cv, a, b, r1, r2, tones, seed, seam=None):
    shape = capsule(a[0], a[1], b[0], b[1], r1, r2)
    m = cv.paint(shape, tones, seam=seam, only=cv.body if seam else None)
    _bands(cv, m, seed)
    return m


def _pile(cv, cx, G, k):
    cv.paint(union(ellipse(cx, G - 2, 13, 3.5), ellipse(cx - 3, G - 4, 8, 3)), SAND)
    for j in range(5):
        y = G - 3 - j * 1.4 * k
        x0 = cx - 10 + j * 2
        cv.paint(capsule(x0, y, x0 + 14 - j * 2, y + (1 if j % 2 else -1), 1.3, 1.1), LINEN)
    cv.paint(ellipse(cx + 2, G - 4 - 6 * k, 4, 1.6), GOLD)
    cv.put(cx + 2, G - 4 - 6 * k, GOLD[0])


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 44 + p["bx"]
    un = p["unwind"]
    cv.shadow(cx + 1, 12 + un * 4, alpha=65)
    if un >= 0.5:
        _pile(cv, cx, G, (un - 0.5) * 2)
        # The last loose strips drifting down.
        for j in range(3):
            y = G - 20 + un * 14 + j * 3
            cv.line((cx - 6 + j * 5, y), (cx - 3 + j * 5, y + 3), LINEN[1])
        cv.outline(OUT)
        return cv.image()
    sag = un * 16
    lean = p["lean"]
    hip = (cx, G - 17 + p["by"] + sag)
    sh = (cx + 2 + lean, hip[1] - 13)
    head = (sh[0] + 2 + p["head"] * 0.3, sh[1] - 6)
    sx, up = p["step"]
    # Far limbs.
    ff = (hip[0] - sx - 1 - p["drag"] * 2, G - 1)
    knee = K.ik((hip[0] - 1, hip[1]), ff, 8, 8, -1)
    _limb(cv, (hip[0] - 1, hip[1]), knee, 2.4, 2.0, FAR, 1)
    _limb(cv, knee, ff, 2.0, 1.6, FAR, 2)
    fs = (sh[0] - 3, sh[1] + 1)
    fh = (fs[0] + p["far_hand"][0], fs[1] + p["far_hand"][1])
    fe = K.ik(fs, fh, 6.5, 6.5, 1 if p["far_hand"][1] > -4 else -1)
    _limb(cv, fs, fe, 2.0, 1.7, FAR, 3)
    _limb(cv, fe, fh, 1.7, 1.4, FAR, 4)
    # The body: a narrow wrapped trunk, a gold collar at the throat.
    body = union(ellipse(hip[0], hip[1] - 2, 5, 4.5), capsule(hip[0], hip[1] - 3, sh[0], sh[1] + 2, 4.5, 5.2))
    m = cv.paint(body, LINEN)
    cv.body = m.copy()
    _bands(cv, m, 5)
    # Strips hanging loose from the waist.
    for k, dx in enumerate((-4, -1, 3)):
        a = (hip[0] + dx, hip[1] + 1)
        b = (a[0] - 3 - k + lean * 0.4, a[1] + 6 + k)
        cv.paint(polygon([(a[0] - 0.8, a[1]), (a[0] + 0.8, a[1]), (b[0] + 0.6, b[1]), (b[0] - 0.6, b[1])], nx=-0.2), LINEN)
    cv.paint(polygon([(sh[0] - 4.5, sh[1]), (sh[0] + 5, sh[1] - 0.5), (sh[0] + 4, sh[1] + 2.5), (sh[0] - 3.5, sh[1] + 3)], ny=-0.5), GOLD)
    for k in range(4):
        cv.put(sh[0] - 3 + k * 2.2, sh[1] + 2, GOLD[3] if k % 2 else C("3a8ac0"))
    # The head: wrapped round, one gap where the eyes burn.
    hd = union(ellipse(head[0], head[1], 4.2, 4.6), ellipse(head[0] + 2, head[1] + 1.5, 2.6, 2.2))
    m = cv.paint(hd, LINEN)
    _bands(cv, m, 7, step=2)
    cv.paint(polygon([(head[0] - 1, head[1] - 1.5), (head[0] + 4.5, head[1] - 2), (head[0] + 4.5, head[1] + 0.5), (head[0] - 0.5, head[1] + 0.5)]), [GAP] * 5)
    if p["eye"] > 0.3:
        for dx in (0.8, 3.3):
            cv.put(head[0] + dx, head[1] - 0.7, EYE, glow=True)
    # A loose strip blowing from the head.
    cv.paint(polygon([(head[0] - 3, head[1] - 2), (head[0] - 2, head[1] - 3), (head[0] - 9 - lean, head[1] + 1), (head[0] - 9 - lean, head[1] + 2)]), LINEN)
    # Near leg and arm.
    nf = (hip[0] + sx + 1, G - 1 - up)
    knee = K.ik((hip[0] + 1, hip[1] + 1), nf, 8, 8, -1)
    _limb(cv, (hip[0] + 1, hip[1] + 1), knee, 2.6, 2.2, LINEN, 8, seam=LINEN[4])
    _limb(cv, knee, nf, 2.2, 1.8, LINEN, 9)
    cv.paint(capsule(nf[0], nf[1], nf[0] + 3, nf[1], 1.4, 1.2), LINEN)
    ns = (sh[0] + 1, sh[1] + 1.5)
    nh = (ns[0] + p["near_hand"][0], ns[1] + p["near_hand"][1])
    ne = K.ik(ns, nh, 7, 7, 1 if p["near_hand"][1] > -4 else -1)
    _limb(cv, ns, ne, 2.3, 2.0, LINEN, 10, seam=LINEN[4])
    _limb(cv, ne, nh, 2.0, 1.6, LINEN, 11)
    # Long dark fingers clawing from the wrappings, and a trailing strip.
    ang = math.atan2(nh[1] - ne[1], nh[0] - ne[0])
    for k in (-1, 0, 1):
        a = ang + k * 0.45
        for j in range(1, 4):
            cv.put(nh[0] + math.cos(a) * (1 + j), nh[1] + math.sin(a) * (1 + j), C("3a2e20") if j > 1 else LINEN[3])
    cv.paint(polygon([(ne[0] - 1, ne[1]), (ne[0] + 1, ne[1]), (ne[0] - 2, ne[1] + 7), (ne[0] - 3, ne[1] + 6)]), LINEN)
    # The rake's smear, sand-coloured.
    if p["smear"]:
        c0 = (sh[0] + 2, sh[1] + 4)
        a0 = {1: (-1.8, -0.8), 2: (-1.0, 0.4), 3: (-0.2, 1.2)}[p["smear"]]
        for k in range(20):
            a = a0[0] + (a0[1] - a0[0]) * k / 19
            for w in range(3):
                x, y = c0[0] + math.cos(a) * (15 - w), c0[1] + math.sin(a) * (15 - w)
                xi, yi = int(x), int(y)
                if 0 <= xi < K.F and 0 <= yi < K.F and cv.layer[yi, xi] < 0:
                    cv.put(x, y, SAND[w])
    # Puffs of sand when struck.
    if p["puff"] > 0:
        for k in range(7):
            a = k / 7 * math.tau
            d = 6 + p["puff"] * 6
            cv.put(sh[0] + math.cos(a) * d, sh[1] + 4 + math.sin(a) * d * 0.7, SAND[k % 3])
    cv.outline(OUT)
    return cv.image()

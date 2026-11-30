"""The rotten corpse: a dead villager walking, grey-green swollen flesh,
ribs showing through a tear in a filthy shirt, trousers tied with rope and
ripped at the knee, bare feet, lank hair, one eye clouded white and the jaw
hanging slack. Flies circle it. It shambles with its arms out, lurches and
claws downward; struck, it sags back; it dies pitching forward onto its
face and lying still.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
FLESH = ramp("b4bc94", "8e9a72", "6c7854", "4c563a", "323a26")
FAR = K.darker(FLESH, 0.74)
SHIRT = ramp("b4a88a", "8e8268", "6a604c", "4a4236", "302a22")
TROUSERS = ramp("6a6a82", "50506a", "3a3a50", "282838", "1a1a26")
HAIR = ramp("4a4038", "36302a", "26201c", "1a1612", "100c0a")
WOUND = ramp("8a3a3a", "6a2828", "4a1a1a", "321010", "200808")
RIB = C("d8d0b0")
EYE_DEAD = C("e8ecd8")
FLY = C("141414")
OUT = C("12140c")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=0.0, head=0.0, jaw=0.3, step=(0.0, 0.0), near_hand=(9.0, 2.0), far_hand=(8.0, 4.0), sag=0.0, fall=0.0, t=0.0, smear=0)
    p.update(kw)
    return p


def _shamble():
    out = []
    for i in range(8):
        a = i / 8 * math.tau
        out.append(pose(by=-max(0, math.sin(a)) * 1.0, lean=1.2 + math.sin(a) * 0.4, head=math.sin(a) * 0.8 - 0.5,
                        step=(math.sin(a) * 4.5, max(0, math.cos(a)) * 2), near_hand=(10 + math.sin(a), 2 + math.cos(a) * 0.5),
                        far_hand=(9 - math.sin(a), 4), jaw=0.3 + 0.1 * math.cos(a), t=i / 8))
    return out


ANIMS = {
    "idle": [pose(t=k / 4, head=-0.3 * k, jaw=0.3 + 0.05 * k, by=0.3 * k) for k in range(4)],
    "walk": _shamble(),
    "windup": [pose(lean=-k * 0.4, jaw=0.3 + k * 0.12, near_hand=(5 - k * 0.6, -2 - k * 2.0), far_hand=(4, -1 - k * 1.2), t=k / 6) for k in range(6)],
    "lunge": [pose(lean=3, bx=2, jaw=1.0, near_hand=(14, -3), far_hand=(12, 1), smear=1), pose(lean=4.5, bx=4, jaw=1.0, near_hand=(14, 8), far_hand=(12, 9), smear=2),
              pose(lean=4.5, bx=5, jaw=0.8, near_hand=(10, 15), far_hand=(9, 14), smear=3), pose(lean=3, bx=4, jaw=0.6, near_hand=(9, 11), far_hand=(8, 11)),
              pose(lean=1.8, bx=2), pose()],
    "hurt": [pose(sag=1.0, bx=-3, lean=-2.5, head=-2, jaw=0.9, near_hand=(3, 8), far_hand=(2, 8)), pose(sag=0.5, bx=-2, lean=-1.5, jaw=0.6), pose(sag=0.1, bx=-1)],
    "death": [pose(sag=1.0, lean=-2, jaw=1.0), pose(lean=2, jaw=0.8, near_hand=(6, 10), far_hand=(5, 10)), pose(fall=0.2, jaw=0.8), pose(fall=0.45),
              pose(fall=0.7), pose(fall=0.9), pose(fall=1.0), pose(fall=1.0, t=0.5)],
    "rest": [pose(by=2, lean=3, head=2, jaw=0.6, near_hand=(4, 12), far_hand=(3, 12), t=k / 4) for k in range(4)],
    "scratch": [pose(head=1.5, jaw=0.6), pose(head=-1, jaw=0.2), pose(head=1.5, jaw=0.6), pose()],
    "stretch": [pose(), pose(lean=-1, near_hand=(3, -9), far_hand=(2, -8), jaw=0.8), pose(lean=-1.5, near_hand=(2, -11), far_hand=(1, -10), jaw=1.0), pose()],
}


def _flies(cv, cx, cy, t):
    for k in range(3):
        a = t * math.tau * 2 + k * 2.1
        cv.put(cx + math.cos(a) * (7 + k * 2), cy + math.sin(a * 1.3) * 3 - k * 2, FLY)


def _lying(cv, cx, G, t):
    """Face down on the ground: legs behind, arms flung forward."""
    cv.paint(union(capsule(cx - 14, G - 2, cx - 4, G - 3, 2.4, 2.6), capsule(cx - 13, G - 1, cx - 4, G - 2, 2.2, 2.4)), TROUSERS)
    cv.paint(ellipse(cx - 16, G - 2, 1.8, 1.4), FLESH)
    cv.paint(union(ellipse(cx + 1, G - 4, 7, 3.5)), SHIRT)
    cv.paint(capsule(cx + 4, G - 3, cx + 14, G - 2, 1.8, 1.6), FLESH)
    cv.paint(ellipse(cx + 9, G - 5, 3.8, 3), HAIR)
    cv.paint(capsule(cx + 6, G - 2, cx + 16, G - 1, 1.6, 1.4), FAR)
    _flies(cv, cx + 2, G - 12, t)


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 44 + p["bx"]
    fall = p["fall"]
    cv.shadow(cx + 1 + fall * 3, 12 + fall * 6, alpha=65)
    if fall >= 0.9:
        _lying(cv, cx, G, p["t"])
        cv.outline(OUT)
        return cv.image()
    lean = p["lean"] + fall * 14
    drop = fall * 12
    hip = (cx, G - 17 + p["by"] + drop * 0.6)
    sh = (cx + 2 + lean, hip[1] - 13 + drop)
    head = (sh[0] + 3 + p["head"] * 0.3 + fall * 4, sh[1] - 5 + p["head"] * 0.4 + fall * 3)
    sx, up = p["step"]
    # Far leg and arm.
    ff = (hip[0] - sx - 1, G - 1)
    knee = K.ik((hip[0] - 1, hip[1]), ff, 8.5, 8.5, -1)
    cv.paint(union(capsule(hip[0] - 1, hip[1], knee[0], knee[1], 2.8, 2.4), capsule(knee[0], knee[1], ff[0], ff[1] - 2, 2.4, 2.0)), K.darker(TROUSERS, 0.75))
    cv.paint(capsule(ff[0], ff[1] - 2, ff[0] + 2, ff[1], 1.5, 1.4), FAR)
    fs = (sh[0] - 3, sh[1] + 1)
    fh = (fs[0] + p["far_hand"][0], fs[1] + p["far_hand"][1])
    fe = K.ik(fs, fh, 7, 7, 1)
    cv.paint(union(capsule(fs[0], fs[1], fe[0], fe[1], 2.0, 1.6), capsule(fe[0], fe[1], fh[0], fh[1], 1.6, 1.3)), FAR)
    # The body: a swollen belly under a torn shirt, ribs bared at the tear.
    body = union(ellipse(hip[0] + 0.5, hip[1] - 2, 6, 5), capsule(hip[0] + 1, hip[1] - 4, sh[0], sh[1] + 2, 6, 5.2))
    m = cv.paint(body, SHIRT)
    cv.body = m.copy()
    tear = ellipse(sh[0] + 1, sh[1] + 6, 3.2, 3.6)[0] & m
    cv.flat(tear, FLESH[2])
    for k in range(3):
        y = int(sh[1] + 4 + k * 2)
        cv.line((sh[0] - 1, y), (sh[0] + 3, y - 0.5), RIB)
    cv.flat(ellipse(sh[0] + 2.2, sh[1] + 9, 1.5, 1)[0] & m, WOUND[1])
    # Torn hem and rope belt.
    for k in range(5):
        x = hip[0] - 5 + k * 2.5
        cv.put(x, hip[1] + 2 + (k % 2), SHIRT[3])
    cv.line((hip[0] - 5, hip[1]), (hip[0] + 6, hip[1] - 0.5), C("9a8a60"))
    # The head: lank hair, a clouded eye and a dark one, the jaw hanging.
    hd = union(ellipse(head[0], head[1], 4.3, 4.5), ellipse(head[0] + 2.5, head[1] + 1.5, 2.5, 2.3))
    cv.paint(hd, FLESH, seam=FLESH[4], only=cv.body)
    cv.paint(polygon([(head[0] - 4.5, head[1] - 1), (head[0] - 3, head[1] - 4.5), (head[0] + 2, head[1] - 5), (head[0] + 4, head[1] - 3),
                      (head[0] - 1, head[1] - 2.5), (head[0] - 3, head[1] + 4), (head[0] - 5, head[1] + 3)], nx=-0.2, ny=-0.5), HAIR)
    cv.put(head[0] + 1.5, head[1] - 0.5, EYE_DEAD)
    cv.put(head[0] + 1.5, head[1] + 0.5, FLESH[3])
    cv.put(head[0] + 3.8, head[1] - 0.5, C("1a1410"))
    j = p["jaw"]
    cv.paint(polygon([(head[0] + 1, head[1] + 2.5), (head[0] + 4.5, head[1] + 2), (head[0] + 4, head[1] + 3 + j * 3), (head[0] + 1.5, head[1] + 3 + j * 2.5)]), [C("2a0a0c")] * 5)
    cv.paint(capsule(head[0] + 1, head[1] + 4 + j * 2.5, head[0] + 4, head[1] + 4 + j * 3, 1.0, 1.0), FLESH)
    # Near leg: trousers ripped at the knee, a bare foot.
    nf = (hip[0] + sx + 1, G - 1 - up)
    knee = K.ik((hip[0] + 1, hip[1] + 1), nf, 8.5, 8.5, -1)
    cv.paint(union(capsule(hip[0] + 1, hip[1] + 1, knee[0], knee[1], 3.0, 2.6), capsule(knee[0], knee[1], nf[0], nf[1] - 2, 2.6, 2.2)), TROUSERS, seam=TROUSERS[4], only=cv.body)
    cv.paint(ellipse(knee[0] + 0.5, knee[1], 1.6, 1.4), FLESH)
    cv.paint(capsule(nf[0], nf[1] - 2, nf[0] + 3, nf[1], 1.6, 1.4), FLESH)
    # Near arm, reaching, fingers hooked.
    ns = (sh[0] + 1, sh[1] + 1.5)
    nh = (ns[0] + p["near_hand"][0], ns[1] + p["near_hand"][1])
    ne = K.ik(ns, nh, 7, 7, 1 if p["near_hand"][1] > -3 else -1)
    cv.paint(capsule(ns[0], ns[1], K.lerp(ns[0], ne[0], 0.6), K.lerp(ns[1], ne[1], 0.6), 2.6, 2.3), SHIRT, seam=SHIRT[4], only=cv.body)
    cv.paint(union(capsule(K.lerp(ns[0], ne[0], 0.6), K.lerp(ns[1], ne[1], 0.6), ne[0], ne[1], 2.0, 1.8), capsule(ne[0], ne[1], nh[0], nh[1], 1.8, 1.4)), FLESH)
    ang = math.atan2(nh[1] - ne[1], nh[0] - ne[0])
    for k in (-1, 0, 1):
        a = ang + k * 0.5
        cv.put(nh[0] + math.cos(a) * 2, nh[1] + math.sin(a) * 2, FLESH[1])
        cv.put(nh[0] + math.cos(a + 0.6) * 3, nh[1] + math.sin(a + 0.6) * 3, FLESH[3])
    if p["smear"]:
        c0 = (sh[0] + 2, sh[1] + 4)
        a0 = {1: (-1.8, -0.8), 2: (-1.0, 0.4), 3: (-0.2, 1.2)}[p["smear"]]
        for k in range(20):
            a = a0[0] + (a0[1] - a0[0]) * k / 19
            for w in range(2):
                x, y = c0[0] + math.cos(a) * (15 - w), c0[1] + math.sin(a) * (15 - w)
                xi, yi = int(x), int(y)
                if 0 <= xi < K.F and 0 <= yi < K.F and cv.layer[yi, xi] < 0:
                    cv.put(x, y, [C("c8d0a8"), C("98a07a")][w])
    _flies(cv, head[0], head[1] - 6, p["t"])
    cv.outline(OUT)
    return cv.image()

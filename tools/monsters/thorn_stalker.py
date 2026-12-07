"""The thorn stalker: a lean, low hunter like a great cat grown over with
bramble, its hide bark-brown streaked with moss green, its back and long
tail bristling with hooked thorns, a narrow head with green slit eyes and
a mouth of splintered teeth. It slinks low to the ground. It crouches and
arches its back so the thorns stand on end, then whips its body and flings
a volley of them; struck, it hisses and flattens; it dies curling on its
side as its thorns wilt.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
HIDE = ramp("8a7a52", "6a5c3c", "4e442c", "36301e", "221e12")
FAR = K.darker(HIDE, 0.72)
MOSS = ramp("a8c870", "7aa04c", "567a34", "3a5622", "243814")
THORN = ramp("e8dcb8", "c8b48a", "9a8460", "6a5a40", "443a28")
EYE = C("9aff5a")
TEETH = C("f0e8d0")
OUT = C("10100a")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, low=0.0, arch=0.0, legs=[(0, 0)] * 4, tail=0.0, head=0.0, mouth=0.0, volley=0.0, wilt=0.0, curl=0.0, eye=1.0, flat=0.0)
    p.update(kw)
    return p


def _slink():
    out = []
    for i in range(8):
        a = i / 8 * math.tau
        legs = [(4.5 * math.sin(a + ph), max(0.0, math.cos(a + ph)) * 2.5) for ph in (0, math.pi, math.pi * 0.5, math.pi * 1.5)]
        out.append(pose(legs=legs, low=1.5, tail=math.sin(a) * 1.5, by=-abs(math.sin(a * 2)) * 0.5, head=0.5))
    return out


ANIMS = {
    "idle": [pose(tail=math.sin(k / 4 * math.tau)) for k in range(4)],
    "walk": _slink(),
    "windup": [pose(low=k * 0.6, arch=k / 5, mouth=k * 0.15, tail=k * 0.4) for k in range(6)],
    "lunge": [pose(arch=1.0, mouth=1.0, volley=0.2, bx=1), pose(arch=0.6, mouth=1.0, volley=0.5, bx=2), pose(arch=0.3, mouth=0.6, volley=0.8, bx=2),
              pose(arch=0.1, volley=1.0, bx=1), pose(), pose()],
    "hurt": [pose(flat=1.0, mouth=1.0, bx=-3, eye=0.0), pose(flat=0.5, mouth=0.6, bx=-2), pose(flat=0.1, bx=-1)],
    "death": [pose(flat=1.0, mouth=1.0, eye=0.0), pose(curl=0.3, wilt=0.2, eye=0.0), pose(curl=0.6, wilt=0.4, eye=0.0), pose(curl=1.0, wilt=0.6, eye=0.0),
              pose(curl=1.0, wilt=0.8, eye=0.0), pose(curl=1.0, wilt=1.0, eye=0.0), pose(curl=1.0, wilt=1.0, eye=0.0), pose(curl=1.0, wilt=1.0, eye=0.0)],
    "rest": [pose(low=6, eye=0.3, tail=1, legs=[(5, 0)] * 4), pose(low=6, eye=0.3, tail=1.2, legs=[(5, 0)] * 4), pose(low=6, eye=0.0, tail=1.4, legs=[(5, 0)] * 4),
             pose(low=6, eye=0.3, tail=1.2, legs=[(5, 0)] * 4)],
    "scratch": [pose(head=1.5), pose(head=-0.5, mouth=0.5), pose(head=1.5), pose()],
    "stretch": [pose(), pose(arch=0.6, mouth=0.8), pose(arch=-0.5, low=3, mouth=1.0), pose()],
}


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 42 + p["bx"]
    curl = p["curl"]
    cv.shadow(cx + 2, 22, alpha=65)
    wilt = p["wilt"]
    if curl >= 1.0:
        body = union(ellipse(cx, G - 6, 15, 5.5), ellipse(cx + 12, G - 7, 5, 4.5))
        cv.paint(body, HIDE)
        for k in range(8):
            x = cx - 12 + k * 3.4
            cv.paint(polygon([(x - 1, G - 10), (x - 2 - wilt * 2, G - 13 + wilt * 2), (x + 1, G - 10)]), K.darker(THORN, 1 - wilt * 0.3))
        cv.paint(capsule(cx - 14, G - 6, cx - 18, G - 2, 1.5, 1), HIDE)
        cv.line((cx + 14, G - 7), (cx + 16, G - 6), HIDE[4])
        cv.outline(OUT)
        return cv.image()
    low = p["low"] + p["flat"] * 4 + curl * 6
    arch = p["arch"]
    sh = (cx + 10, G - 18 + low + p["by"] - arch * 1)
    hip = (cx - 10, G - 17 + low + p["by"] - arch * 2)
    mid = ((sh[0] + hip[0]) / 2, (sh[1] + hip[1]) / 2 - arch * 6)
    head = (sh[0] + 9 + p["head"] * 0.4, sh[1] - 2 + p["head"] + p["flat"] * 2)

    def leg(k, far):
        tones = FAR if far else HIDE
        top = (sh if k < 2 else hip)
        top = (top[0] + (-1 if far else 0), top[1] + 3)
        sx, up = p["legs"][k]
        if far:
            sx = -sx
        foot = (top[0] + sx + (2 if k < 2 else -1), G - 1 - up - (1.5 if far else 0))
        bend = -1 if k < 2 else 1
        knee = K.ik(top, foot, 8, 8, bend)
        cv.paint(union(capsule(top[0], top[1], knee[0], knee[1], 3.0 if k >= 2 else 2.6, 2.0), capsule(knee[0], knee[1], foot[0], foot[1], 2.0, 1.5)), tones,
                 seam=None if far else tones[4], only=None if far else cv.body)
        cv.paint(ellipse(foot[0] + 1, foot[1], 2.2, 1.2), tones)
        for c in range(3):
            cv.put(foot[0] + 2.5 + c * 0.5, foot[1] + 0.5 - c * 0.3, THORN[2])

    # The tail: long, thorned, held low and twitching.
    tail = [hip]
    for k in range(1, 7):
        t = k / 6
        tail.append((hip[0] - t * 16, hip[1] - 2 + t * 6 - math.sin(t * 2.5 + p["tail"]) * 4 - arch * 6 * t))
    for a, b in zip(tail, tail[1:]):
        cv.paint(capsule(a[0], a[1], b[0], b[1], 2.2, 1.6), FAR)
    leg(0, True)
    leg(2, True)
    body = union(ellipse(hip[0], hip[1], 7, 5.5), ellipse(mid[0], mid[1] + 1, 9, 5), ellipse(sh[0], sh[1], 7, 6))
    cv.paint(body, HIDE)
    cv.body = body[0].copy()
    # Moss streaks along the flank.
    for k in range(5):
        x = cx - 8 + k * 4
        y = K.lerp(hip[1], sh[1], k / 4) + 1
        cv.line((x, y), (x + 2, y + 1), MOSS[2])
        cv.put(x + 1, y - 1, MOSS[1])
    # The thorns along the spine and tail, standing up when it arches.
    stand = 0.5 + arch * 0.5 - wilt * 0.5
    spine = [hip, mid, sh] + tail[1:4]
    pts = []
    for k in range(9):
        t = k / 8
        x = K.lerp(hip[0], sh[0], t)
        y = K.lerp(hip[1], sh[1], t) - math.sin(t * math.pi) * arch * 6 - 5
        pts.append((x, y))
    for (x, y) in tail[1:5]:
        pts.append((x, y - 2))
    for k, (x, y) in enumerate(pts):
        h = (3 + (k % 2) * 1.5) * (0.4 + stand)
        lean = -1.5 - (1 - stand) * 2
        cv.paint(polygon([(x - 1.2, y + 2), (x + lean, y - h), (x + 1.2, y + 2)]), THORN)
    leg(1, False)
    leg(3, False)
    # The head: narrow, flat-browed, slit eyes, splintered teeth.
    cv.paint(capsule(sh[0] + 3, sh[1] - 1, head[0] - 2, head[1], 3.6, 3.0), HIDE, seam=HIDE[4], only=cv.body)
    hd = union(ellipse(head[0], head[1], 4.5, 3.6), capsule(head[0] + 1, head[1] + 0.5, head[0] + 7, head[1] + 1.5, 2.6, 1.6))
    cv.paint(hd, HIDE)
    cv.paint(polygon([(head[0] - 3, head[1] - 2), (head[0] - 4, head[1] - 7), (head[0] - 0.5, head[1] - 3)], nx=-0.3), HIDE)
    cv.paint(polygon([(head[0] - 2, head[1] - 3), (head[0] - 6, head[1] - 6), (head[0] - 1, head[1] - 4)]), THORN)
    if p["eye"] > 0.3:
        cv.put(head[0] + 1.5, head[1] - 1, EYE, glow=True)
        cv.put(head[0] + 2.5, head[1] - 1, EYE, glow=True)
        cv.put(head[0] + 2, head[1] - 1, C("102008"))
    else:
        cv.line((head[0] + 1, head[1] - 1), (head[0] + 3, head[1] - 1), HIDE[4])
    m = p["mouth"]
    if m > 0.1:
        cv.paint(polygon([(head[0] + 1, head[1] + 1.5), (head[0] + 7.5, head[1] + 1), (head[0] + 7, head[1] + 1.5 + m * 3), (head[0] + 2, head[1] + 2 + m * 1.5)]), [C("2a0e0a")] * 5)
        for k in range(3):
            cv.put(head[0] + 3 + k * 1.6, head[1] + 1.8, TEETH)
            cv.put(head[0] + 3.5 + k * 1.6, head[1] + 1.8 + m * 2.4, TEETH)
    else:
        cv.line((head[0] + 2, head[1] + 1.5), (head[0] + 7, head[1] + 1.5), HIDE[4])
    # The volley of thorns flung forward.
    if p["volley"] > 0:
        v = p["volley"]
        for k in range(5):
            x = sh[0] + 6 + v * 30 + (k % 3) * 3
            y = sh[1] - 10 + k * 3 + v * k * 0.8
            if x + 4 >= K.F:
                continue            # already out of the frame
            cv.paint(polygon([(x - 3, y - 0.8), (x + 2, y), (x - 3, y + 0.8)]), THORN)
            cv.put(x - 4, y, THORN[3])
    cv.outline(OUT)
    return cv.image()

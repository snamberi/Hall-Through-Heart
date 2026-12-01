"""The dire boar: a massive boar, its shoulders rising in a great hump
crested with a ridge of dark bone spines, a coarse bristled coat, short
thick legs on cloven hooves, long curved tusks and a small furious red
eye. It paws the ground and drops its head before it charges in a full
gallop, tusks low; struck, it squeals and rears; it dies toppling onto
its side, legs kicking still.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
HIDE = ramp("8a6a54", "6a4e3e", "4e382c", "36261e", "221812")
FAR = K.darker(HIDE, 0.72)
SNOUT = ramp("c49a8a", "a07a6c", "7a5a50", "56403a", "3a2a26")
TUSK = ramp("fff8e8", "ece0c4", "c8b894", "9a8a6a", "6a5e48")
SPINE = ramp("5a4a44", "443632", "302624", "201818", "140e0e")
HOOF = C("1e1614")
EYE = C("ff3a20")
OUT = C("120c0a")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, head=0.0, legs=[(0, 0)] * 4, rear=0.0, paw=0.0, side=0.0, kick=0.0, mouth=0.0, eye=1.0, shadow=1.0, dust=0.0)
    p.update(kw)
    return p


def _trot(fast=False):
    out = []
    amp = 6 if fast else 3.5
    for i in range(8):
        a = i / 8 * math.tau
        legs = []
        for k, ph in enumerate((0, math.pi, math.pi * 0.5, math.pi * 1.5) if not fast else (0, 0.4, math.pi, math.pi + 0.4)):
            legs.append((amp * math.sin(a + ph), max(0.0, math.cos(a + ph)) * (3.5 if fast else 2)))
        out.append(pose(legs=legs, by=-abs(math.sin(a)) * (1.5 if fast else 0.8), head=(1.5 if fast else 0.3), dust=1.0 if fast and i % 2 else 0.0))
    return out


ANIMS = {
    "idle": [pose(), pose(by=0.5), pose(by=1, head=0.5), pose(by=0.5)],
    "walk": _trot(),
    "windup": [pose(paw=1.0 if k % 2 else 0.0, head=k * 0.5, by=k * 0.2, legs=[(0, 0), (-1, 0), (0, 0), (0, 0)]) for k in range(6)],
    "lunge": [dict(f, bx=2 + i * 2, head=3, mouth=0.6) for i, f in enumerate(_trot(True)[:6])],
    "hurt": [pose(rear=0.8, bx=-3, mouth=1.0, eye=0.0), pose(rear=0.4, bx=-2, mouth=0.6), pose(rear=0.1, bx=-1)],
    "death": [pose(rear=0.8, mouth=1.0, eye=0.0), pose(side=0.3, eye=0.0, mouth=0.8), pose(side=0.6, eye=0.0), pose(side=1.0, eye=0.0, kick=1.0, shadow=1.2),
              pose(side=1.0, eye=0.0, kick=-1.0, shadow=1.2), pose(side=1.0, eye=0.0, kick=0.5, shadow=1.2), pose(side=1.0, eye=0.0, shadow=1.2), pose(side=1.0, eye=0.0, shadow=1.2)],
    "rest": [pose(by=5, head=1.5, eye=0.4, legs=[(2, -4)] * 4), pose(by=5.5, head=1.5, eye=0.4, legs=[(2, -4)] * 4),
             pose(by=5.5, head=1.6, eye=0.0, legs=[(2, -4)] * 4), pose(by=5, head=1.5, eye=0.4, legs=[(2, -4)] * 4)],
    "scratch": [pose(head=2, mouth=0.4), pose(head=2.5), pose(head=2, mouth=0.4), pose()],
    "stretch": [pose(), pose(head=-1, mouth=0.8), pose(head=-1.5, mouth=1.0, by=-1), pose()],
}


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 44 + p["bx"]
    side = p["side"]
    cv.shadow(cx + 2, 22 * p["shadow"], alpha=70)
    if side >= 1.0:
        # On its side: belly towards us, legs out stiff and kicking.
        body = union(ellipse(cx, G - 7, 18, 7), ellipse(cx + 10, G - 9, 8, 6))
        cv.paint(body, HIDE)
        for k, x in enumerate((-8, -3, 6, 11)):
            kick = p["kick"] * (1 if k % 2 else -1) * 2
            cv.paint(capsule(cx + x, G - 11, cx + x + 4 + kick, G - 19, 2.2, 1.6), FAR if k % 2 else HIDE)
            cv.put(cx + x + 4 + kick, G - 20, HOOF)
        cv.paint(union(ellipse(cx + 20, G - 6, 6, 4.5), ellipse(cx + 25, G - 5, 3, 2.5)), HIDE)
        cv.paint(capsule(cx + 26, G - 7, cx + 29, G - 11, 1.1, 0.6), TUSK)
        cv.line((cx - 14, G - 13), (cx + 14, G - 14), SPINE[1])
        cv.outline(OUT)
        return cv.image()
    rear = p["rear"]
    hump = (cx + 6, G - 26 + p["by"] - rear * 4)
    hip = (cx - 10, G - 21 + p["by"] + rear * 3)
    head = (cx + 19 + p["head"] * 0.5, G - 18 + p["by"] + p["head"] * 2 - rear * 6)

    def leg(k, far):
        tones = FAR if far else HIDE
        base = (hip if k >= 2 else (hump[0] + 1, hump[1] + 6))
        ox = -2 if far else 0
        sx, up = p["legs"][k + (0 if not far else 0)] if k < len(p["legs"]) else (0, 0)
        if far:
            sx = -sx
        top = (base[0] + ox + (2 if k < 2 else 0), base[1] + 4)
        foot = (top[0] + sx + (1 if k < 2 else -1), G - 1 - up - (1.5 if far else 0))
        if k < 2 and p["paw"] and not far:
            foot = (top[0] + 4, G - 5)
        if k < 2 and rear > 0:
            foot = (top[0] + 5 * rear, G - 1 - rear * 8)
        knee = (K.lerp(top[0], foot[0], 0.5) + (1.5 if k < 2 else -1.5), K.lerp(top[1], foot[1], 0.5))
        cv.paint(union(capsule(top[0], top[1], knee[0], knee[1], 3.4, 2.4), capsule(knee[0], knee[1], foot[0], foot[1] - 1, 2.4, 1.8)), tones,
                 seam=None if far else tones[4], only=None if far else cv.body)
        cv.paint(ellipse(foot[0] + 0.5, foot[1] - 0.5, 2, 1.3), [HOOF] * 5)

    leg(0, True)
    leg(2, True)
    # The body: a deep barrel rising to the shoulder hump, bristled along
    # the back and belly.
    body = union(ellipse(cx - 6, G - 18 + p["by"] + rear * 1.5, 12, 8.5, tufts=(math.pi * 1.0, math.pi * 1.95, 12, 0.12)),
                 ellipse(hump[0], hump[1] + 6, 10, 10, tufts=(math.pi * 1.1, math.pi * 1.9, 9, 0.12)),
                 ellipse(cx - 2, G - 14 + p["by"], 13, 6, tufts=(math.pi * 0.1, math.pi * 0.9, 10, 0.1)))
    cv.paint(body, HIDE)
    cv.body = body[0].copy()
    # Bristle strokes through the coat.
    for k in range(14):
        x = cx - 16 + k * 2.4
        y = G - 22 + p["by"] + math.sin(k * 1.7) * 3
        if cv.body[int(y), int(x)]:
            cv.line((x, y), (x - 1, y + 2), HIDE[3] if k % 2 else HIDE[1])
    # The crest of bone spines over the hump and back.
    for k in range(7):
        t = k / 6
        x = K.lerp(hip[0] - 2, hump[0] + 6, t)
        y = K.lerp(hip[1] - 7, hump[1] - 4, t) - math.sin(t * math.pi) * 3
        h = 3 + math.sin(t * math.pi) * 4
        cv.paint(polygon([(x - 1.5, y + 2), (x - 1.5 - 1, y - h), (x + 1.2, y + 2)]), SPINE)
    leg(1, False)
    leg(3, False)
    # The head: long wedge to a flat snout, a tufted ear, tusks, eye.
    hs = union(ellipse(head[0] - 4, head[1] - 1, 7, 6.5), capsule(head[0] - 2, head[1], head[0] + 7, head[1] + 2, 5, 3.5))
    cv.paint(hs, HIDE, seam=HIDE[4], only=cv.body)
    cv.paint(ellipse(head[0] + 8.5, head[1] + 2, 2.6, 3), SNOUT)
    cv.put(head[0] + 9, head[1] + 1, SNOUT[4])
    cv.put(head[0] + 9, head[1] + 3, SNOUT[4])
    cv.paint(polygon([(head[0] - 7, head[1] - 4), (head[0] - 10, head[1] - 10), (head[0] - 4, head[1] - 6)], nx=-0.4), HIDE)
    if p["eye"] > 0.3:
        cv.put(head[0] - 1, head[1] - 2, EYE, glow=True)
        cv.put(head[0] - 1, head[1] - 3, HIDE[4])
    else:
        cv.line((head[0] - 2, head[1] - 2), (head[0], head[1] - 2), HIDE[4])
    if p["mouth"] > 0.2:
        cv.line((head[0] + 2, head[1] + 4), (head[0] + 8, head[1] + 4 + p["mouth"] * 2), C("3a1614"))
    for dx, tones in ((0, TUSK), (-1.5, K.darker(TUSK, 0.8))):
        root = (head[0] + 4 + dx, head[1] + 3.5)
        mid = (root[0] + 4, root[1] + 1)
        tip = (mid[0] + 3, mid[1] - 6)
        cv.paint(union(capsule(root[0], root[1], mid[0], mid[1], 1.6, 1.4), capsule(mid[0], mid[1], tip[0], tip[1], 1.4, 0.5)), tones)
    # Dust kicked up by the charge.
    if p["dust"]:
        for k in range(6):
            cv.put(cx - 18 - k * 2, G - 2 - (k % 3), C("b8a27c")[:3] + (200 - k * 25,))
    cv.outline(OUT)
    return cv.image()

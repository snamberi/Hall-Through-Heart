"""The bog lurker: a long, low swamp reptile, a wide flat head with eyes
set high on top, a lipless mouth full of uneven teeth, a back ridged with
rough plates and fringed with trailing weed, a heavy tail, short splayed
legs. It sinks into the mud until only its eyes and ridge show, then bursts
out jaws first in a spray of mud; struck, it thrashes; it dies rolling onto
its pale belly and sinking.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
HIDE = ramp("7a8a5c", "5a6a44", "425032", "2e3822", "1e2416")
FAR = K.darker(HIDE, 0.72)
BELLY = ramp("d8d0a8", "bcb288", "988e68", "6e664a", "4a4432")
PLATE = ramp("6a6a4a", "50503a", "3a3a2a", "28281e", "1a1a12")
WEED = ramp("8ab05a", "6a9040", "4a6c2c", "34501e", "223612")
MUD = ramp("8a7458", "6a5640", "4e3e2e", "36281e", "221812")
EYE = C("ffd040")
TEETH = C("e8e0c8")
OUT = C("10120a")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, sink=0.0, burst=0.0, jaw=0.1, legs=[(0, 0)] * 4, tail=0.0, head=0.0, thrash=0.0, belly=0.0, spray=0.0, eye=1.0)
    p.update(kw)
    return p


def _crawl():
    out = []
    for i in range(8):
        a = i / 8 * math.tau
        legs = [(3.5 * math.sin(a + ph), max(0.0, math.cos(a + ph)) * 1.5) for ph in (0, math.pi, math.pi, 0)]
        out.append(pose(legs=legs, tail=math.sin(a) * 2, head=math.sin(a + 1) * 0.6, by=-0.3 * (i % 2)))
    return out


ANIMS = {
    "idle": [pose(tail=math.sin(k / 4 * math.tau) * 0.8, jaw=0.1 + 0.05 * (k % 2)) for k in range(4)],
    "walk": _crawl(),
    "windup": [pose(sink=k / 5, tail=k * 0.2) for k in range(6)],
    "lunge": [pose(sink=0.6, burst=0.4, jaw=1.0, spray=1.0, bx=4), pose(sink=0.2, burst=1.0, jaw=1.0, spray=0.7, bx=8, head=-2),
              pose(burst=0.7, jaw=0.3, spray=0.4, bx=9, head=-1), pose(burst=0.3, jaw=0.2, bx=9), pose(bx=8), pose(bx=7)],
    "hurt": [pose(thrash=1.0, jaw=0.8, bx=-2, eye=0.0), pose(thrash=-0.6, jaw=0.5, bx=-2), pose(thrash=0.2, bx=-1)],
    "death": [pose(thrash=1.0, jaw=1.0, eye=0.0), pose(thrash=-1.0, jaw=0.8, eye=0.0), pose(belly=0.5, eye=0.0), pose(belly=1.0, eye=0.0),
              pose(belly=1.0, sink=0.2, eye=0.0), pose(belly=1.0, sink=0.35, eye=0.0), pose(belly=1.0, sink=0.45, eye=0.0), pose(belly=1.0, sink=0.5, eye=0.0)],
    "rest": [pose(sink=0.55, eye=0.5), pose(sink=0.55, eye=0.5, tail=0.3), pose(sink=0.55, eye=0.1), pose(sink=0.55, eye=0.5)],
    "scratch": [pose(head=1.5, jaw=0.6), pose(head=-0.5), pose(head=1.5, jaw=0.6), pose()],
    "stretch": [pose(), pose(jaw=0.8, head=-1), pose(jaw=1.0, head=-1.5, tail=1.5), pose()],
}


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 40 + p["bx"]
    sink = p["sink"]
    burst = p["burst"]
    cv.shadow(cx + 4, 24, alpha=60)
    lift = burst * 10
    th = p["thrash"]
    body_y = G - 8 + p["by"] + sink * 7 - lift
    head = (cx + 20 + p["head"], body_y - 1 - burst * 4 + th * 1.5)
    if p["belly"] >= 1.0:
        # Rolled over: the pale belly up, short legs in the air.
        body = union(ellipse(cx, body_y, 16, 5), ellipse(cx + 18, body_y + 1, 7, 4))
        cv.paint(body, BELLY)
        for k in range(5):
            cv.line((cx - 10 + k * 5, body_y - 3), (cx - 10 + k * 5, body_y + 3), BELLY[3])
        for x in (-8, 8):
            cv.paint(capsule(cx + x, body_y - 3, cx + x + 2, body_y - 8, 1.6, 1.2), HIDE)
        cv.paint(capsule(cx - 15, body_y, cx - 28, body_y + 2, 3.2, 1.2), HIDE)
    else:
        def leg(k, far):
            tones = FAR if far else HIDE
            top = (cx + (10 if k < 2 else -9) - (2 if far else 0), body_y + 2)
            sx, up = p["legs"][k]
            foot = (top[0] + sx + (3 if k < 2 else -2) * (1 if not far else 0.6), G - 1 - up - (1.5 if far else 0) + sink * 6)
            knee = (K.lerp(top[0], foot[0], 0.5) + 3 * (1 if k < 2 else -1), top[1] + 1)
            cv.paint(union(capsule(top[0], top[1], knee[0], knee[1], 2.6, 2.2), capsule(knee[0], knee[1], foot[0], foot[1], 2.2, 1.6)), tones)
            for c in range(3):
                cv.put(foot[0] + 1 + c, foot[1] + 0.5 - (c == 1), PLATE[1])
        leg(0, True)
        leg(2, True)
        # Tail, long and heavy, swaying.
        tail = [(cx - 14, body_y)]
        for k in range(1, 7):
            t = k / 6
            tail.append((cx - 14 - t * 18, body_y + 1 + t * 3 + math.sin(t * 3 + p["tail"]) * 2.5 * t + th * 2 * t))
        for j, (a, b) in enumerate(zip(tail, tail[1:])):
            cv.paint(capsule(a[0], a[1], b[0], b[1], 4.5 - j * 0.65, 4 - j * 0.65), HIDE)
        body = union(ellipse(cx, body_y, 16, 6), ellipse(cx + 12, body_y, 7, 5.5))
        cv.paint(body, HIDE)
        cv.body = body[0].copy()
        cv.paint(ellipse(cx + 2, body_y + 4, 13, 2.5), BELLY)
        cv.paint(ellipse(cx, body_y - 0.5, 16, 5.5), HIDE)
        # Back plates in two rows and weed trailing off them.
        for k in range(9):
            x = cx - 18 + k * 4.4
            y = body_y - 5 + abs(k - 4) * 0.4
            cv.paint(polygon([(x - 2, y + 1.5), (x, y - 2), (x + 2, y + 1.5)]), PLATE)
            if k % 3 == 1:
                cv.line((x, y), (x - 2, y + 5), WEED[2])
                cv.put(x - 2, y + 6, WEED[3])
        leg(1, False)
        leg(3, False)
        # The head: wide and flat, eyes high on top, the jaw opening.
        jaw = p["jaw"]
        upper = union(ellipse(head[0] - 2, head[1] - 1, 7, 4.5), capsule(head[0], head[1] - 1, head[0] + 10, head[1] - jaw * 2, 3.5, 2.2))
        cv.paint(upper, HIDE, seam=HIDE[4], only=cv.body)
        lower = capsule(head[0] - 2, head[1] + 2, head[0] + 9, head[1] + 2 + jaw * 6, 2.6, 1.6)
        if jaw > 0.3:
            cv.paint(polygon([(head[0], head[1] + 0.5), (head[0] + 10, head[1] - jaw * 2), (head[0] + 9, head[1] + 2 + jaw * 6), (head[0], head[1] + 2)]), [C("4a1a1a")] * 5)
            for k in range(5):
                t = k / 4
                cv.put(K.lerp(head[0] + 1, head[0] + 9, t), K.lerp(head[1] + 1, head[1] - jaw * 2 + 1.5, t), TEETH)
                cv.put(K.lerp(head[0] + 1, head[0] + 8, t), K.lerp(head[1] + 1.5, head[1] + 1 + jaw * 6, t), TEETH)
        cv.paint(lower, BELLY)
        cv.line((head[0] + 1, head[1] + 1), (head[0] + 10, head[1] + 0.5 - jaw * 2), HIDE[4])
        for dx in (-1, 2):
            cv.paint(ellipse(head[0] + dx, head[1] - 4.5, 2, 1.7), HIDE)
            if p["eye"] > 0.3:
                cv.put(head[0] + dx + 0.5, head[1] - 5, EYE, glow=True)
                cv.put(head[0] + dx + 0.5, head[1] - 4.5, C("1a1408"))
        cv.put(head[0] + 9, head[1] - 2.5, HIDE[4])
    # The mud it lies in: everything below the mud line is hidden, a flat
    # pool spreads round it with a ring of ripples.
    if sink > 0 or p["belly"] > 0:
        line = G - 2.5
        cut = (K.YY > line) & (cv.layer >= 0)
        cv.rgba[cut] = 0
        cv.layer[cut] = -1
        pool = ellipse(cx + 2, G - 1.5, 27, 3.2)
        cv.paint(pool, MUD, bands=(0.95, 0.7, 0.3, -0.2))
        for k in range(14):
            a = k / 14 * math.tau
            cv.put(cx + 2 + math.cos(a) * 24, G - 1.5 + math.sin(a) * 2.4, MUD[0])
    if p["spray"] > 0:
        for k in range(10):
            a = math.radians(200 + k * 14)
            r = 6 + p["spray"] * 10 + (k % 3) * 2
            cv.paint(ellipse(head[0] + math.cos(a) * r * 0.9, G - 6 + math.sin(a) * r * 0.8, 1.4, 1.2), MUD)
    cv.outline(OUT)
    return cv.image()

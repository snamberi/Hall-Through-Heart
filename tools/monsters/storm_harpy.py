"""The storm harpy: half woman, half bird. Wings in place of arms, broad
and ragged, slate-blue feathers edged with white; a feathered breast and
haunches; scaled bird legs ending in hooked yellow talons; a sharp pale
face under a wild mane of white hair that crackles with sparks. It beats
its wings to hover, climbs, then folds them and dives talons first with
lightning streaking behind; struck, its feathers fly; it dies falling in a
tumble of loose feathers.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
FEATHER = ramp("b8c8e0", "8aa0c4", "607aa4", "425680", "2a3858")
FAR = K.darker(FEATHER, 0.72)
SKIN = ramp("f0dccc", "d4bca8", "aa9280", "7e6a5a", "54463c")
HAIR = ramp("c8d4e4", "a0b0c8", "7a8aa4", "5a6880", "3c4658")
LEG = ramp("e8c060", "c89a3c", "9a7224", "6c4e16", "44300c")
TALON = C("1e1a18")
SPARK = [C("ffffff"), C("d0f0ff"), C("80d0ff")]
EYE = C("ffe040")
OUT = C("10121c")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, flap=0.0, dive=0.0, talons=0.0, bolt=0, scream=0.0, flutter=0.0, fall=0.0, t=0.0, eye=1.0)
    p.update(kw)
    return p


ANIMS = {
    "idle": [pose(t=k / 4, flap=math.sin(k / 4 * math.tau), by=-math.cos(k / 4 * math.tau) * 1.5) for k in range(4)],
    "walk": [pose(t=k / 8, flap=math.sin(k / 8 * math.tau * 2), by=-math.cos(k / 8 * math.tau) * 1.5) for k in range(8)],
    "windup": [pose(t=k / 6, flap=1.0 if k % 2 else 0.6, by=-k * 1.4, scream=k / 5) for k in range(6)],
    "lunge": [pose(dive=0.4, flap=-1.2, by=-6, bx=4, talons=0.5, bolt=1), pose(dive=0.8, flap=-1.4, by=0, bx=10, talons=1.0, bolt=2),
              pose(dive=1.0, flap=-1.4, by=5, bx=14, talons=1.0, bolt=3), pose(dive=0.4, flap=0.8, by=2, bx=12, talons=0.4), pose(flap=1.0, bx=8), pose(flap=0.3, bx=6)],
    "hurt": [pose(flutter=1.0, bx=-1, flap=-0.8, scream=1.0, eye=0.0), pose(flutter=0.5, bx=-2, flap=0.3), pose(flutter=0.1, bx=-1)],
    "death": [pose(flutter=1.0, flap=1.2, scream=1.0, eye=0.0), pose(fall=0.2, flap=-0.6, eye=0.0, flutter=0.5), pose(fall=0.45, flap=0.8, eye=0.0, flutter=0.4),
              pose(fall=0.7, flap=-1.0, eye=0.0, flutter=0.3), pose(fall=1.0, eye=0.0), pose(fall=1.0, eye=0.0, t=0.3), pose(fall=1.0, eye=0.0, t=0.6), pose(fall=1.0, eye=0.0, t=0.9)],
    "rest": [pose(by=14, flap=-1.3, eye=0.5) for _ in range(4)],
    "scratch": [pose(scream=0.4), pose(), pose(scream=0.4), pose()],
    "stretch": [pose(), pose(flap=1.4), pose(flap=1.6, scream=0.8), pose(flap=0.5)],
}


def _wing(cv, shoulder, flap, far, ragged=True):
    tones = FAR if far else FEATHER
    ang = math.radians((-150 + flap * 50) if far else (-30 - flap * 50))
    span = 26
    wrist = (shoulder[0] + math.cos(ang) * span * 0.45, shoulder[1] + math.sin(ang) * span * 0.45)
    tip = (shoulder[0] + math.cos(ang) * span, shoulder[1] + math.sin(ang) * span)
    # Long flight feathers hanging from the arm, longest at the tip.
    n = 6
    for k in range(n):
        t = k / (n - 1)
        root = (K.lerp(shoulder[0], tip[0], 0.2 + t * 0.8), K.lerp(shoulder[1], tip[1], 0.2 + t * 0.8))
        length = 7 + t * 7 + (k % 2) * 2
        down = ang + (math.pi / 2 if not far else -math.pi / 2) * (0.75 if flap > -0.5 else 0.25)
        end = (root[0] + math.cos(down) * length, root[1] + math.sin(down) * length + 2)
        cv.paint(capsule(root[0], root[1], end[0], end[1], 2.4, 1.3), tones)
        cv.put(end[0], end[1], HAIR[0] if not far else HAIR[2])
    cv.paint(union(capsule(shoulder[0], shoulder[1], wrist[0], wrist[1], 2.8, 2.2), capsule(wrist[0], wrist[1], tip[0], tip[1], 2.2, 1.0)), tones)
    cv.line(shoulder, tip, tones[0])


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 44 + p["bx"]
    fall = p["fall"]
    cy = G - 30 + p["by"] + fall * 24
    cv.shadow(cx + 1, 11 + fall * 6, alpha=45 + int(fall * 25))
    if fall >= 1.0:
        cv.paint(union(ellipse(cx, G - 4, 7, 3.5), ellipse(cx + 7, G - 5, 3, 2.6)), FEATHER)
        cv.paint(polygon([(cx - 4, G - 3), (cx - 20, G - 1), (cx - 18, G - 4), (cx - 6, G - 6)]), FEATHER)
        cv.paint(polygon([(cx + 2, G - 4), (cx + 16, G - 1), (cx + 14, G - 3)]), FAR)
        cv.paint(ellipse(cx + 9, G - 6, 3, 2), HAIR)
        for k in range(5):
            x = cx - 14 + k * 7 + math.sin(p["t"] * 6 + k) * 2
            y = G - 12 - (k % 3) * 5 + p["t"] * 6
            cv.line((x, y), (x + 2, y + 1), FEATHER[1])
        cv.outline(OUT)
        return cv.image()
    dive = p["dive"]
    sh = (cx + 2 + dive * 4, cy - 4 + dive * 2)
    _wing(cv, (sh[0] - 2, sh[1] - 1), p["flap"], True)
    # Legs: tucked when flying, thrust forward, talons open, in the dive.
    tal = p["talons"]
    for far in (True, False):
        tones = K.darker(LEG, 0.75) if far else LEG
        hip = (cx - 1 + (0 if not far else -2), cy + 6)
        foot = (hip[0] + 2 + tal * 10, hip[1] + 8 - tal * 2)
        knee = (hip[0] - 3 + tal * 3, hip[1] + 4)
        cv.paint(union(ellipse(hip[0], hip[1], 3.4, 3), capsule(hip[0], hip[1], knee[0], knee[1], 2.6, 1.6)), FEATHER if not far else FAR)
        cv.paint(capsule(knee[0], knee[1], foot[0], foot[1], 1.2, 1.0), tones)
        for k in (-1, 0, 1):
            a = math.radians(30 + k * 40 - tal * 40)
            cv.line(foot, (foot[0] + math.cos(a) * 3, foot[1] + math.sin(a) * 3), TALON)
    # The body: feathered breast and a fan of tail feathers.
    for k in range(4):
        a = math.radians(150 + k * 12 - dive * 30)
        cv.paint(capsule(cx - 3, cy + 5, cx - 3 + math.cos(a) * 11, cy + 5 + math.sin(a) * 6 + 4, 1.8, 1.2), FAR if k % 2 else FEATHER)
    body = union(ellipse(cx, cy + 2, 5.5, 7), ellipse(sh[0], sh[1] + 1, 5, 4.5))
    cv.paint(body, FEATHER)
    cv.body = body[0].copy()
    for k in range(2):
        y = cy + 1 + k * 3
        cv.line((cx - 1, y), (cx + 2, y + 1), FEATHER[0])
    # The head: a sharp pale face, a wild white mane full of sparks.
    head = (sh[0] + 3 + dive * 2, sh[1] - 6 + dive * 2)
    mane = union(ellipse(head[0] - 2, head[1] - 1, 5.5, 5.5), polygon([(head[0] - 6, head[1] - 3), (head[0] - 13, head[1] - 7 + dive * 4), (head[0] - 9, head[1] + 1)]),
                 polygon([(head[0] - 5, head[1] + 1), (head[0] - 12, head[1] + 4 + dive * 2), (head[0] - 6, head[1] + 4)]))
    cv.paint(mane, HAIR)
    face = union(ellipse(head[0] + 1.5, head[1] + 0.5, 3.8, 4.4), polygon([(head[0] + 3, head[1] + 1), (head[0] + 7, head[1] + 2.5), (head[0] + 3, head[1] + 4)]))
    cv.paint(face, SKIN)
    if p["eye"] > 0.3:
        cv.put(head[0] + 2, head[1] - 0.5, EYE, glow=True)
        cv.put(head[0] + 2.5, head[1] - 1.5, SKIN[4])
    else:
        cv.line((head[0] + 1.5, head[1] - 0.5), (head[0] + 3.5, head[1] - 0.5), SKIN[4])
    if p["scream"] > 0.3:
        cv.flat(ellipse(head[0] + 3.5, head[1] + 2.5, 1.2, 0.8 + p["scream"])[0], C("3a0a10"))
    for k in range(3):
        a = p["t"] * 7 + k * 2.1
        cv.put(head[0] - 3 + math.cos(a) * 6, head[1] - 2 + math.sin(a) * 5, SPARK[k], glow=True)
    _wing(cv, (sh[0], sh[1]), p["flap"], False)
    # Feathers flying off when struck.
    if p["flutter"] > 0:
        for k in range(6):
            a = k / 6 * math.tau
            r = 10 + p["flutter"] * 8
            x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.7
            cv.line((x, y), (x + 2, y - 1), FEATHER[k % 3])
    # Lightning streaking behind the dive.
    if p["bolt"]:
        x, y = cx - 6, cy - 8
        for k in range(6 + p["bolt"] * 2):
            nx = x - 3
            ny = y - 2 + (3 if k % 2 else -2)
            cv.line((x, y), (nx, ny), SPARK[k % 2], glow=True)
            x, y = nx, ny
    cv.outline(OUT)
    cv.halo(SPARK[2], alpha=60, reach=1)
    return cv.image()

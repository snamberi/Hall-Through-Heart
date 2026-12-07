"""The void eye: a great floating eye wrapped in a fleshy violet mantle
with heavy lids, a ring of short horns round it and a fringe of tentacles
trailing below that curl as it drifts. The iris is a swirl of cold violet
round a slit pupil. It narrows the pupil and gathers light before it fires
a beam; struck, it squeezes shut; it dies as the iris goes dark and it
sinks, the tentacles going limp.
"""
import math

import numpy as np

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
FLESH = ramp("b48ad0", "8a62b0", "634490", "442e6a", "2c1c48")
FAR = K.darker(FLESH, 0.72)
WHITE = ramp("fbf4ff", "e4d8f0", "c4b4d8", "9a8ab4", "6e6290")
IRIS = ramp("d890ff", "a848e8", "7428c0", "4a1488", "2a0858")
HORN = ramp("e8dcd0", "c4b4a4", "948272", "6a5a4e", "463a32")
PUPIL = C("08020e")
VEIN = C("c05a8a")
OUT = C("12081e")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, lid=0.0, pupil=0.0, charge=0.0, beam=0, look=0.0, sink=0.0, limp=0.0, dead=0.0, squeeze=0.0)
    p.update(kw)
    return p


ANIMS = {
    "idle": [pose(t=k / 4, by=-math.sin(k / 4 * math.tau) * 1.5, look=(0.3 if k == 2 else 0.0)) for k in range(4)],
    "walk": [pose(t=k / 8, by=-math.sin(k / 8 * math.tau) * 2, look=0.5) for k in range(8)],
    "windup": [pose(t=k / 6, pupil=k / 5, charge=k / 5, lid=-0.2 * k / 5, look=0.6) for k in range(6)],
    "lunge": [pose(t=0.1, pupil=1.0, charge=1.0, beam=1, look=0.7, bx=-1), pose(t=0.3, pupil=1.0, charge=1.0, beam=2, look=0.7, bx=-2),
              pose(t=0.5, pupil=1.0, charge=0.8, beam=3, look=0.7, bx=-2), pose(t=0.7, pupil=0.6, charge=0.3, beam=1, look=0.6, bx=-1),
              pose(t=0.85, pupil=0.3, look=0.4), pose(t=1.0)],
    "hurt": [pose(squeeze=1.0, lid=1.0, bx=-3, by=-1), pose(squeeze=0.5, lid=0.6, bx=-2), pose(squeeze=0.1, lid=0.2, bx=-1)],
    "death": [pose(squeeze=1.0, lid=0.8), pose(lid=0.3, dead=0.3, sink=0.1, limp=0.2), pose(lid=0.4, dead=0.6, sink=0.3, limp=0.5),
              pose(lid=0.5, dead=0.8, sink=0.55, limp=0.8), pose(lid=0.6, dead=1.0, sink=0.8, limp=1.0), pose(lid=0.7, dead=1.0, sink=1.0, limp=1.0),
              pose(lid=0.7, dead=1.0, sink=1.0, limp=1.0), pose(lid=0.7, dead=1.0, sink=1.0, limp=1.0)],
    "rest": [pose(t=k / 4, lid=0.85, by=4) for k in range(4)],
    "scratch": [pose(look=-0.8), pose(look=0.8), pose(look=-0.5), pose()],
    "stretch": [pose(), pose(lid=-0.3, pupil=-0.4), pose(lid=-0.4, pupil=-0.6, by=-1), pose()],
}


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 46 + p["bx"]
    cy = G - 30 + p["by"] + p["sink"] * 22
    r = 13
    cv.shadow(cx, 12, alpha=45 + int(p["sink"] * 25))
    limp = p["limp"]
    # Tentacles below, behind the body: they curl with time, or hang limp.
    for k in range(6):
        base = (cx - 9 + k * 3.6, cy + r - 4)
        far = k % 2 == 0
        tones = FAR if far else FLESH
        pts = [base]
        length = 14 - abs(k - 2.5) * 1.5
        for j in range(1, 7):
            t = j / 6
            sway = math.sin(p["t"] * math.tau + k * 1.3 + t * 3) * 3 * t * (1 - limp)
            pts.append((base[0] + sway - t * 3 * (1 - limp), base[1] + t * length * (1 + limp * 0.4) - (0 if limp else t * t * 2)))
        if p["sink"] >= 1:
            pts = [(x + (y - base[1]) * (0.6 if k > 2 else -0.6), y) for x, y in pts]
        pts = [(x, min(y, G - 1)) for x, y in pts]
        for j in range(len(pts) - 1):
            w = 2.2 - j * 0.3
            cv.paint(capsule(pts[j][0], pts[j][1], pts[j + 1][0], pts[j + 1][1], max(w, 0.6), max(w - 0.3, 0.5)), tones)
        if not far:
            for j in (1, 3):
                cv.put(pts[j][0] + 1, pts[j][1], tones[0])
    # Horns round the mantle.
    for k in range(7):
        a = math.radians(-160 + k * 23)
        root = (cx + math.cos(a) * (r + 1), cy + math.sin(a) * (r + 1))
        tip = (cx + math.cos(a) * (r + 7 - abs(k - 3) * 0.6), cy + math.sin(a) * (r + 7 - abs(k - 3) * 0.6) - 1)
        side = (-math.sin(a) * 1.8, math.cos(a) * 1.8)
        cv.paint(polygon([(root[0] - side[0], root[1] - side[1]), tip, (root[0] + side[0], root[1] + side[1])], nx=math.cos(a) * 0.5, ny=math.sin(a) * 0.5), HORN)
    # The mantle: a fleshy sphere, veined.
    sq = p["squeeze"]
    mantle = ellipse(cx, cy, r + sq * 1.5, r - sq * 1.5)
    cv.paint(mantle, FLESH)
    cv.body = mantle[0].copy()
    for k in range(5):
        a = math.radians(30 + k * 28)
        cv.line((cx + math.cos(a) * (r - 1), cy + math.sin(a) * (r - 1)), (cx + math.cos(a + 0.2) * (r - 4), cy + math.sin(a + 0.2) * (r - 4)), FLESH[3])
    # The eyeball in its socket, looking a little ahead.
    ex, ey = cx + 2, cy - 0.5
    er = 9.5
    ball = ellipse(ex, ey, er, er * 0.9)
    cv.paint(ball, WHITE)
    for k in range(4):
        a = math.radians(140 + k * 30)
        cv.line((ex + math.cos(a) * er * 0.95, ey + math.sin(a) * er * 0.85), (ex + math.cos(a) * er * 0.6, ey + math.sin(a) * er * 0.55), VEIN)
    look = p["look"]
    ix, iy = ex + 2.5 + look * 1.5, ey + 0.5
    dead = p["dead"]
    iris_tones = IRIS if dead < 0.5 else K.darker(IRIS, 0.5)
    ir = 6.5 - p["pupil"] * 0.4
    iris = ellipse(ix, iy, ir * 0.85, ir)
    cv.paint(iris, iris_tones, bands=(0.6, 0.3, 0.0, -0.3))
    # Swirl lines in the iris.
    for k in range(6):
        a = k / 6 * math.tau + p["t"] * 0.5
        cv.line((ix + math.cos(a) * 1.8, iy + math.sin(a) * 2.2), (ix + math.cos(a + 0.6) * ir * 0.75, iy + math.sin(a + 0.6) * ir * 0.9), iris_tones[0 if k % 2 else 2])
    # The slit pupil: narrowing as it charges, a cold glow behind it.
    pw = max(0.6, 1.8 - p["pupil"] * 1.2)
    pupil = ellipse(ix, iy, pw, ir * 0.8)[0]
    cv.flat(pupil, PUPIL)
    if p["charge"] > 0:
        cv.flat(ellipse(ix, iy, pw * 0.6, ir * 0.8 * p["charge"])[0], C("f0d0ff"), glow=True)
    cv.put(ix - 2, iy - 3, C("ffffff"))
    cv.put(ix - 1.2, iy - 3.4, C("ffffff"))
    # Lids: heavy folds of the mantle closing over the ball.
    lid = max(-0.4, min(1.0, p["lid"] + sq * 0.6))
    if lid != 0:
        top = ey - er * 0.9
        cut = top + (er * 1.8) * max(lid, 0) * 0.5
        upper = (K.YY < cut + 1) & ball[0]
        if lid > 0:
            cv.paint((upper, ball[1], ball[2], ball[3]), FLESH)
            lower = (K.YY > ey + er * 0.9 - (er * 1.8) * lid * 0.5) & ball[0]
            cv.paint((lower, ball[1], ball[2], ball[3]), FLESH)
            cv.line((ex - er, cut + 1), (ex + er, cut + 1), FLESH[4])
    # Gathering light as it charges: motes drawn in toward the eye.
    if p["charge"] > 0 and not p["beam"]:
        for k in range(6):
            a = k / 6 * math.tau + p["charge"] * 2
            d = 20 - p["charge"] * 12
            cv.put(ix + math.cos(a) * d, iy + math.sin(a) * d, IRIS[0], glow=True)
    # The beam.
    if p["beam"]:
        w = {1: 1, 2: 3, 3: 2}[p["beam"]]
        for x in range(int(ix + 4), K.F - 2):
            for dy in range(-w, w + 1):
                c = C("ffffff") if abs(dy) < w * 0.5 else IRIS[1] if abs(dy) < w else IRIS[2]
                cv.put(x, iy + dy, c, glow=True)
    cv.outline(OUT)
    cv.halo(IRIS[2], alpha=int(90 * max(p["charge"], 0.3 if p["beam"] else 0)), reach=1)
    return cv.image()

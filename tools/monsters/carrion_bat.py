"""The carrion bat: a big, ragged bat with a furred body, tall ears, small
red eyes and bared fangs. Its wings are leather stretched between long
finger bones, torn at the edges, and beat in a full stroke: up, spread,
down and folded. It rears back with its wings high, then swoops down fangs
first; struck, its wings crumple; it dies dropping to the ground with its
wings spread flat.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
FUR = ramp("8a7468", "6a564c", "4e3e38", "362a26", "221a18")
SKIN = ramp("b07a6e", "8e5c54", "6c4240", "4c2c2e", "30191c")
BONE = ramp("a88a80", "866a62", "644c48", "48343a", "2e2226")
EYE = C("ff3a2a")
FANG = C("f4ecdc")
OUT = C("140c0e")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, flap=0.0, tilt=0.0, mouth=0.3, crumple=0.0, ground=0.0, eye=1.0, shadow=1.0, ears=0.0)
    p.update(kw)
    return p


def _beat(fast=False):
    out = []
    n = 8 if fast else 4
    for i in range(n):
        a = i / n * math.tau
        out.append(pose(flap=math.sin(a), by=-math.cos(a) * 1.5, tilt=1.0 if fast else 0.0, mouth=0.3))
    return out


ANIMS = {
    "idle": _beat(),
    "walk": _beat(True),
    "windup": [pose(flap=1.0, by=-k * 0.8, bx=-k * 0.6, tilt=-k * 0.4, mouth=0.3 + k * 0.15, ears=k * 0.3) for k in (0, 1, 2, 3, 3.6, 4)],
    "lunge": [pose(flap=-0.2, bx=4, by=3, tilt=2.5, mouth=1.0), pose(flap=-0.8, bx=9, by=6, tilt=3.0, mouth=1.0),
              pose(flap=-1.0, bx=11, by=7, tilt=3.0, mouth=0.8), pose(flap=-0.4, bx=9, by=5, tilt=2.0, mouth=0.5),
              pose(flap=0.4, bx=4, by=2, tilt=1.0), pose(flap=0.8)],
    "hurt": [pose(crumple=0.8, bx=-3, by=-2, eye=0.0, mouth=0.9), pose(crumple=0.5, bx=-2, eye=0.0, mouth=0.6), pose(crumple=0.2, bx=-1)],
    "death": [pose(crumple=0.9, eye=0.0, mouth=1.0), pose(crumple=1.0, by=5, eye=0.0, mouth=0.8), pose(crumple=0.8, by=11, eye=0.0),
              pose(crumple=0.4, by=16, eye=0.0, ground=0.6), pose(ground=1.0, eye=0.0, shadow=1.3), pose(ground=1.0, eye=0.0, shadow=1.3),
              pose(ground=1.0, eye=0.0, shadow=1.3), pose(ground=1.0, eye=0.0, shadow=1.3)],
    "rest": [pose(ground=0.5, flap=-1.2, eye=0.5), pose(ground=0.5, flap=-1.2, eye=0.5, by=0.5), pose(ground=0.5, flap=-1.2, eye=0.1), pose(ground=0.5, flap=-1.2, eye=0.5)],
    "scratch": [pose(ears=1), pose(ears=-0.5), pose(ears=1), pose()],
    "stretch": [pose(flap=0.5), pose(flap=1.3), pose(flap=1.6, mouth=0.9), pose(flap=0.6)],
}


def _wing(cv, shoulder, flap, crumple, far, ground, tilt):
    """A wing: the arm out to the wrist, three fingers fanning from it,
    and the torn membrane between them and the body."""
    skin = K.darker(SKIN, 0.72) if far else SKIN
    bone = K.darker(BONE, 0.72) if far else BONE
    side = -1 if far else 1
    span = 34 * (1 - crumple * 0.55)
    if ground >= 0.5:
        # Spread flat on the ground.
        ang = math.radians(180 if far else 0) + (0.15 if far else -0.15)
        lift = 0.0
    else:
        # The stroke: flap 1 = raised high, -1 = swept down.
        ang = math.radians(-26 - flap * 44 - tilt * 6)
        if far:
            ang = math.radians(-154 + flap * 44 - tilt * 6)
        lift = 0.0
    wrist = (shoulder[0] + math.cos(ang) * span * 0.55, shoulder[1] + math.sin(ang) * span * 0.55 - lift)
    elbow = (K.lerp(shoulder[0], wrist[0], 0.5) - math.sin(ang) * 2, K.lerp(shoulder[1], wrist[1], 0.5) + math.cos(ang) * 2)
    tips = []
    for k, (spread, length) in enumerate(((-0.55, 1.0), (0.05, 0.92), (0.65, 0.72))):
        a = ang + spread * (1 if not far else -1) + crumple * 0.9 * (1 if not far else -1)
        tips.append((wrist[0] + math.cos(a) * span * 0.7 * length, wrist[1] + math.sin(a) * span * 0.7 * length))
    hip = (shoulder[0] - 7, shoulder[1] + 5)
    # Membrane, scalloped between the finger tips.
    pts = [shoulder, wrist] + [tips[0]]
    for a, b in ((tips[0], tips[1]), (tips[1], tips[2])):
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        cx, cy = (shoulder[0] + hip[0]) / 2, (shoulder[1] + hip[1]) / 2
        pts.append((K.lerp(mid[0], cx, 0.18), K.lerp(mid[1], cy, 0.18)))
        pts.append(b)
    pts.append((K.lerp(tips[2][0], hip[0], 0.55), K.lerp(tips[2][1], hip[1], 0.55) + 1.5))
    pts.append(hip)
    cv.paint(polygon(pts, nx=-0.2 * side, ny=-0.3), skin, bands=(0.7, 0.45, 0.1, -0.4))
    # Veins and a tear in the leather.
    for t in tips:
        cv.line(wrist, t, bone[2])
    cv.line(shoulder, elbow, bone[1])
    cv.line(elbow, wrist, bone[1])
    cv.paint(ellipse(wrist[0], wrist[1], 1.3, 1.3), bone)
    cv.put(wrist[0] + math.cos(ang - 1.2) * 1.5, wrist[1] + math.sin(ang - 1.2) * 1.5 - 1, bone[0])
    return tips


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    ground = p["ground"]
    cx = 46 + p["bx"]
    cy = G - 27 + p["by"] + ground * 23
    if ground >= 1:
        cy = G - 4
    cv.shadow(cx, (10 if ground < 0.5 else 16) * p["shadow"] * (1 if ground > 0 else 0.8), alpha=55 if ground < 0.5 else 70)
    tilt = p["tilt"]
    shoulder = (cx + 2 + tilt, cy - 3)
    _wing(cv, (shoulder[0] - 2, shoulder[1] - 1), p["flap"], p["crumple"], True, ground, tilt)
    # The body: a furred barrel, the legs tucked under with hooked claws.
    body = union(ellipse(cx, cy, 6.5, 8 - ground * 2.5, tufts=(math.pi * 0.2, math.pi * 0.95, 7, 0.12)),
                 ellipse(cx - 1, cy + 5 - ground * 2, 4.5, 4))
    cv.paint(body, FUR)
    cv.body = body[0].copy()
    for dx in (-2, 1):
        foot = (cx + dx - 2, cy + 10 - ground * 6)
        cv.line((cx + dx, cy + 7 - ground * 3), foot, SKIN[2])
        cv.put(foot[0] - 1, foot[1] + 1, BONE[1])
    # The head: blunt snout, tall ears, red eyes, fangs.
    head = (cx + 6 + tilt * 1.5, cy - 6 + tilt * 0.8 + ground * 3)
    cv.paint(union(ellipse(head[0], head[1], 5, 4.5), ellipse(head[0] + 4, head[1] + 1.5, 2.6, 2.2)), FUR, seam=FUR[4], only=cv.body)
    for dx, lean in ((-2.5, -1.5), (0.8, 0.5)):
        e = p["ears"]
        cv.paint(polygon([(head[0] + dx - 1.8, head[1] - 2), (head[0] + dx + lean - e, head[1] - 10 + abs(e)), (head[0] + dx + 2, head[1] - 2.5)], nx=-0.3), SKIN if dx > 0 else K.darker(SKIN, 0.8))
        cv.put(head[0] + dx + lean * 0.5, head[1] - 5, SKIN[3])
    if p["eye"] > 0.3:
        cv.put(head[0] + 2, head[1] - 1, EYE, glow=True)
        cv.put(head[0] + 2.8, head[1] - 1, C("ffb0a0"), glow=True)
    else:
        cv.line((head[0] + 1.5, head[1] - 1), (head[0] + 3, head[1] - 1), FUR[4])
    m = p["mouth"]
    mouth = ellipse(head[0] + 4.5, head[1] + 3 + m, 2.2, 0.6 + m * 1.5)[0]
    cv.flat(mouth, C("2a0a0e"))
    cv.put(head[0] + 3.6, head[1] + 2.5, FANG)
    cv.put(head[0] + 3.6, head[1] + 3.5, FANG)
    cv.put(head[0] + 5.4, head[1] + 2.5, FANG)
    cv.put(head[0] + 5.5, head[1] + 1, SKIN[1])
    _wing(cv, shoulder, p["flap"], p["crumple"], False, ground, tilt)
    cv.outline(OUT)
    return cv.image()

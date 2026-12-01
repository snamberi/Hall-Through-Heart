"""The marsh toad: a squat, warty toad the green-brown of bog water, a
pale speckled belly, big golden eyes with a dark bar of a pupil, and a
wide mouth. It sits on folded hind legs, its throat pulsing; it hops in
long bounds, crouches, swells its throat and springs mouth agape; struck,
it squashes flat; it dies rolled on its back, legs splayed.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
SKIN = ramp("b2a868", "8a8044", "665e30", "454020", "2c2914")
FAR = K.darker(SKIN, 0.74)
BELLY = ramp("f0e8bc", "d8cc98", "b4a676", "8a7e58", "625a40")
WART = ramp("c8b878", "a49458", "7e7040", "5a5030", "3c3420")
EYE = ramp("ffe070", "f0c040", "c89020", "8a6018", "5a3e10")
PUPIL = C("1a1408")
MOUTH = C("4a1a1e")
TONGUE = ramp("f0889a", "d8687a", "b04a5a", "7e3040", "521e2a")
OUT = C("141a0c")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, crouch=0.0, air=0.0, stretch=0.0, throat=0.0, mouth=0.0, squash=0.0, flip=0.0, eye=1.0, shadow=1.0, tongue=0.0)
    p.update(kw)
    return p


ANIMS = {
    "idle": [pose(throat=0.0), pose(throat=0.5), pose(throat=1.0), pose(throat=0.4)],
    "walk": [pose(crouch=0.5), pose(crouch=0.8, bx=-1), pose(air=0.4, stretch=0.8, bx=2), pose(air=0.9, stretch=1.0, bx=5),
             pose(air=1.0, stretch=0.7, bx=8), pose(air=0.6, stretch=0.3, bx=10), pose(air=0.1, crouch=0.6, bx=11), pose(crouch=0.4, bx=11)],
    "windup": [pose(crouch=k / 4, throat=k / 4, bx=-k * 0.4) for k in (0, 1, 2, 3, 3.6, 4)],
    "lunge": [pose(air=0.5, stretch=1.0, bx=6, mouth=1.0, tongue=0.5), pose(air=0.8, stretch=1.0, bx=12, mouth=1.0, tongue=1.0),
              pose(air=0.5, stretch=0.6, bx=16, mouth=0.8, tongue=0.6), pose(air=0.1, crouch=0.6, bx=17, mouth=0.4),
              pose(crouch=0.3, bx=17, mouth=0.1), pose(bx=17)],
    "hurt": [pose(squash=1.0, eye=0.0, mouth=0.6, bx=-2), pose(squash=0.5, eye=0.0, bx=-2), pose(squash=0.1, bx=-1)],
    "death": [pose(squash=1.0, eye=0.0, mouth=1.0), pose(air=0.4, flip=0.3, eye=0.0, mouth=0.8), pose(air=0.5, flip=0.7, eye=0.0),
              pose(flip=1.0, eye=0.0, shadow=1.1), pose(flip=1.0, eye=0.0, shadow=1.1), pose(flip=1.0, eye=0.0, shadow=1.1),
              pose(flip=1.0, eye=0.0, shadow=1.1), pose(flip=1.0, eye=0.0, shadow=1.1)],
    "rest": [pose(crouch=0.6, eye=0.3), pose(crouch=0.6, eye=0.3, throat=0.4), pose(crouch=0.6, eye=0.0, throat=0.6), pose(crouch=0.6, eye=0.3)],
    "scratch": [pose(mouth=0.5, tongue=0.3), pose(), pose(mouth=0.5, tongue=0.3), pose()],
    "stretch": [pose(), pose(stretch=0.5, mouth=0.4), pose(stretch=0.8, mouth=1.0), pose(stretch=0.2)],
}


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    flip = p["flip"]
    sq = p["squash"]
    cx = 40 + p["bx"]
    lift = p["air"] * 12
    crouch = p["crouch"]
    st = p["stretch"]
    cv.shadow(cx + 2, 15 * p["shadow"] * (1 - p["air"] * 0.3), alpha=int(70 - p["air"] * 25))
    cy = G - 10 - lift + crouch * 2 + sq * 3 + flip * 2
    hw = 12 + sq * 3 + st * 2
    hh = 8.5 - sq * 3 - crouch * 0.5 - st * 0.5
    if flip > 0.5:
        # Rolled on its back: the pale belly up, legs splayed in the air.
        belly = ellipse(cx, cy - 2, 12, 7)
        cv.paint(belly, BELLY)
        for (sx, sy, ex, ey) in ((-6, -4, -14, -14), (-2, -6, -6, -16), (5, -5, 9, -15), (8, -3, 16, -10)):
            cv.paint(union(capsule(cx + sx, cy + sy, cx + (sx + ex) / 2, cy + ey + 3, 2.4, 1.8), capsule(cx + (sx + ex) / 2, cy + ey + 3, cx + ex, cy + ey, 1.8, 1.2)), SKIN)
            for k in (-1, 0, 1):
                cv.put(cx + ex + k, cy + ey - 1, SKIN[1])
        cv.paint(ellipse(cx + 10, cy + 1, 5, 4), SKIN)
        cv.line((cx + 11, cy + 3), (cx + 13, cy + 3), PUPIL)
        cv.outline(OUT)
        return cv.image()
    # Far legs.
    hip = (cx - 6, cy + 2)
    if p["air"] > 0.2:
        foot = (hip[0] - 10 - st * 4, hip[1] + 5)
    else:
        foot = (hip[0] + 3, G - 1)
    cv.paint(union(capsule(hip[0] - 1, hip[1] - 1, foot[0] + 4, foot[1] - 3, 3.0, 2.0), capsule(foot[0] + 4, foot[1] - 3, foot[0], foot[1], 2.0, 1.5)), FAR)
    arm = (cx + 7, cy + 4)
    hand = (arm[0] + 4 + st * 5, G - 1 if p["air"] < 0.2 else cy + 8)
    cv.paint(capsule(arm[0], arm[1], hand[0], hand[1], 1.8, 1.4), FAR)
    # The body: broad and flat, lit from above, its belly pale.
    body = union(ellipse(cx, cy, hw, hh), ellipse(cx + hw * 0.55, cy - 1.5, 7, hh * 0.8))
    cv.paint(body, SKIN)
    cv.body = body[0].copy()
    cv.paint(ellipse(cx + 2, cy + hh * 0.55, hw * 0.8, hh * 0.45), BELLY, under=False)
    # Re-draw the back over the belly's top edge so only the lower half shows.
    cv.paint(ellipse(cx - 0.5, cy - hh * 0.25, hw * 0.95, hh * 0.78), SKIN)
    # Warts and dark blotches along the back.
    for k, (dx, dy) in enumerate(((-8, -3), (-4, -6), (0, -6), (4, -5), (-6, 0), (-1, -2), (6, -2), (-10, 1))):
        x, y = cx + dx * hw / 12, cy + dy * hh / 8.5
        if k % 3 == 0:
            cv.paint(ellipse(x, y, 1.6, 1.3), [SKIN[3]] * 5)
        else:
            cv.put(x, y, WART[0])
            cv.put(x + 1, y + 1, WART[2])
    # The throat sac.
    if p["throat"] > 0.1:
        cv.paint(ellipse(cx + hw * 0.6, cy + hh * 0.7, 3 + p["throat"] * 3, 2 + p["throat"] * 2.5), BELLY)
    # The mouth: a long line, opening wide, the tongue lashing out.
    mx, my = cx + hw * 0.55 + 6, cy + 1
    if p["mouth"] > 0.1:
        gap = p["mouth"] * 4
        cv.paint(polygon([(mx - 9, my), (mx + 1.5, my - 0.5), (mx + 1.5, my + gap), (mx - 6, my + gap * 0.5)]), [MOUTH] * 5)
        if p["tongue"] > 0:
            tip = (mx + 2 + p["tongue"] * 18, my + gap * 0.5 + 1)
            cv.paint(capsule(mx - 2, my + gap * 0.5, tip[0], tip[1], 1.3, 1.6), TONGUE)
            cv.paint(ellipse(tip[0], tip[1], 2.4, 2), TONGUE)
    else:
        cv.line((mx - 9, my), (mx + 1, my - 0.5), SKIN[4])
    # The eye: a golden bulge with a dark bar, a lid when shut.
    ex, ey = cx + hw * 0.45, cy - hh * 0.85
    cv.paint(ellipse(ex, ey, 3.6, 3.2), SKIN)
    if p["eye"] > 0.2:
        cv.paint(ellipse(ex + 0.4, ey - 0.3, 2.6, 2.3), EYE)
        cv.line((ex - 1, ey - 0.3), (ex + 2, ey - 0.3), PUPIL)
        cv.put(ex - 0.6, ey - 1.6, C("fff8d8"))
    else:
        cv.line((ex - 2, ey), (ex + 2.5, ey), SKIN[4])
    # Near legs: the folded hind leg with its long foot, the front arm.
    hip = (cx - 5, cy + 3)
    if p["air"] > 0.2:
        knee = (hip[0] - 5 - st * 2, hip[1] + 3)
        foot = (hip[0] - 13 - st * 5, hip[1] + 6)
    else:
        knee = (hip[0] + 4 - crouch, hip[1] - 2 - crouch)
        foot = (hip[0] + 1, G - 1)
    cv.paint(union(ellipse(hip[0] - 1, hip[1] - 1, 5, 4), capsule(hip[0], hip[1], knee[0], knee[1], 3.4, 2.6), capsule(knee[0], knee[1], foot[0], foot[1], 2.4, 1.8)),
             SKIN, seam=SKIN[4], only=cv.body)
    cv.paint(capsule(foot[0], foot[1], foot[0] + 6, foot[1], 1.2, 1.0), SKIN)
    for k in range(3):
        cv.put(foot[0] + 6 + k * 0, foot[1] - 1 + k, SKIN[1])
    arm = (cx + 8, cy + 4)
    hand = (arm[0] + 3 + st * 5, G - 1 if p["air"] < 0.2 else cy + 9)
    cv.paint(capsule(arm[0], arm[1], hand[0], hand[1], 2.2, 1.6), SKIN, seam=SKIN[4], only=cv.body)
    for k in (-1, 0, 1):
        cv.put(hand[0] + 1 + k, hand[1], SKIN[1])
    cv.outline(OUT)
    return cv.image()

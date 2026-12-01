"""The shore crab: a wide, ridged shell the colour of cooked coral, dotted
and barnacled, on six jointed legs that scuttle in a blur. Two eyes on
stalks; one great pincer and one small. It lifts both claws open, then
lunges and snaps the big one shut; struck, its eyes fold down; it dies on
its back with its legs curling.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
SHELL = ramp("f49a6a", "dc6e48", "b04a32", "7e3024", "521c18")
UNDER = ramp("f8dcb4", "e8bc90", "c89a70", "9a7254", "6a4c3a")
FAR = K.darker(SHELL, 0.72)
CLAW_TIP = ramp("4a2a26", "3a201c", "2a1614", "1e100e", "140a0a")
EYE = C("101010")
OUT = C("2a0e0c")
BARNACLE = ramp("eae6dc", "c8c2b4", "a09a8c", "787266", "524c44")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, steps=[(0, 0)] * 6, claw_up=0.0, open_=0.2, reach=0.0, eyes=1.0, flip=0.0, shadow=1.0, low=0.0)
    p.update(kw)
    return p


def _scuttle():
    out = []
    for i in range(8):
        steps = []
        for leg in range(6):
            a = i / 8 * math.tau + (math.pi if leg % 2 else 0)
            steps.append((2.5 * math.sin(a), max(0.0, math.cos(a)) * 2.5))
        out.append(pose(by=-0.5 * (i % 2), steps=steps, bx=math.sin(i / 8 * math.tau) * 0.8, open_=0.2 + 0.1 * math.sin(i)))
    return out


ANIMS = {
    "idle": [pose(), pose(open_=0.4), pose(by=0.5, open_=0.5), pose(open_=0.3)],
    "walk": _scuttle(),
    "windup": [pose(claw_up=k / 4, open_=0.2 + k * 0.2, bx=-k * 0.4, low=k * 0.3) for k in (0, 1, 2, 3, 3.6, 4)],
    "lunge": [pose(claw_up=0.6, open_=1.0, reach=0.6, bx=3), pose(claw_up=0.2, open_=0.6, reach=1.0, bx=6), pose(claw_up=0.0, open_=0.0, reach=1.0, bx=6),
              pose(claw_up=0.0, open_=0.0, reach=0.6, bx=4), pose(open_=0.1, reach=0.2, bx=2), pose()],
    "hurt": [pose(eyes=0.0, bx=-3, by=-1, open_=0.6), pose(eyes=0.2, bx=-2), pose(eyes=0.7, bx=-1)],
    "death": [pose(eyes=0.0, bx=-2, open_=1.0), pose(eyes=0.0, by=-3, flip=0.3), pose(eyes=0.0, by=-2, flip=0.65), pose(eyes=0.0, flip=1.0, shadow=1.1),
              pose(eyes=0.0, flip=1.0, shadow=1.1, steps=[(0, -2)] * 6), pose(eyes=0.0, flip=1.0, shadow=1.1, steps=[(0, -3)] * 6),
              pose(eyes=0.0, flip=1.0, shadow=1.1, steps=[(0, -3)] * 6), pose(eyes=0.0, flip=1.0, shadow=1.1, steps=[(0, -3)] * 6)],
    "rest": [pose(low=3, eyes=0.4), pose(low=3, eyes=0.4, open_=0.3), pose(low=3, eyes=0.1), pose(low=3, eyes=0.4)],
    "scratch": [pose(claw_up=0.3, open_=0.8), pose(claw_up=0.1, open_=0.0), pose(claw_up=0.3, open_=0.8), pose()],
    "stretch": [pose(), pose(claw_up=0.7, open_=1.0), pose(claw_up=1.0, open_=1.0, by=-1), pose(claw_up=0.3)],
}


def _claw(cv, root, up, open_, reach, big, far):
    """An arm with its pincer: upper arm, forearm, a fat hand and a hinged
    lower finger that opens and snaps."""
    shell = FAR if far else SHELL
    size = 1.3 if big else 0.8
    ang = math.radians(-20 - up * 70 + reach * 25)
    elbow = (root[0] + 3 * size + reach * 3, root[1] - 2 - up * 4)
    hand = (elbow[0] + math.cos(ang) * 4 * size + reach * 5, elbow[1] + math.sin(ang) * 4 * size)
    cv.paint(union(capsule(root[0], root[1], elbow[0], elbow[1], 2.0 * size, 1.8 * size), capsule(elbow[0], elbow[1], hand[0], hand[1], 1.8 * size, 2.4 * size)), shell)
    palm = ellipse(hand[0] + 2 * size, hand[1], 4.8 * size, 3.8 * size)
    cv.paint(palm, shell)
    fa = ang - 0.15
    tip = (hand[0] + 4 * size + math.cos(fa) * 6 * size, hand[1] + math.sin(fa) * 6 * size - 1)
    cv.paint(union(polygon([(hand[0] + 3 * size, hand[1] - 3.2 * size), (tip[0], tip[1]), (hand[0] + 6 * size, hand[1] + 0.2)], nx=-0.3, ny=-0.4),
                   ellipse(K.lerp(hand[0] + 4 * size, tip[0], 0.4), K.lerp(hand[1] - 1.5 * size, tip[1], 0.4), 1.8 * size, 1.6 * size)), shell)
    la = fa + 0.15 + open_ * 0.7
    low = (hand[0] + 4 * size + math.cos(la) * 5.5 * size, hand[1] + math.sin(la) * 5.5 * size + 1.5)
    cv.paint(polygon([(hand[0] + 3 * size, hand[1] + 2.2 * size), (low[0], low[1]), (hand[0] + 6 * size, hand[1] + 0.8)], nx=-0.2, ny=0.4), K.darker(shell, 0.88))
    cv.put(tip[0], tip[1], CLAW_TIP[0])
    cv.put(low[0], low[1], CLAW_TIP[0])
    # Teeth along the inner edge.
    for t in (0.4, 0.65):
        cv.put(K.lerp(hand[0] + 2, tip[0], t), K.lerp(hand[1], tip[1], t) + 1, UNDER[0])


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    flip = p["flip"]
    cx = 46 + p["bx"]
    cy = G - 11 + p["by"] + p["low"] + flip * 3
    cv.shadow(cx, 18 * p["shadow"], alpha=70)

    def legs(far):
        tones = FAR if far else SHELL
        for k in range(3):
            hip = (cx - 4 + k * 4 - (1 if far else 0), cy + 2 - (2 if far else 0))
            sx, lift = p["steps"][k + (3 if far else 0)]
            side = -1 if k < 2 else 1
            if flip > 0.5:
                foot = (hip[0] + side * 6 + sx, cy - 12 - k + lift)
            else:
                foot = (hip[0] + side * (11 - k * 2) + sx + (k - 1) * 4, G - 1 - (2 if far else 0) - lift)
            knee = K.ik(hip, foot, 7, 8, -1 if foot[0] > hip[0] else 1)
            if flip > 0.5:
                knee = (K.lerp(hip[0], foot[0], 0.5) + side * 3, min(hip[1], foot[1]) - 2)
            cv.paint(union(capsule(hip[0], hip[1], knee[0], knee[1], 1.4, 1.2), capsule(knee[0], knee[1], foot[0], foot[1], 1.2, 0.5)), tones)
            cv.put(knee[0], knee[1] - 1, tones[0])

    if flip < 0.5:
        _claw(cv, (cx + 5, cy - 1), p["claw_up"] * 0.8, p["open_"], p["reach"] * 0.6, False, True)
    legs(True)
    # The shell: wide and domed, ridged along its front edge, barnacled.
    if flip < 0.5:
        shell = union(ellipse(cx, cy - 2, 13, 7.5), ellipse(cx, cy + 1.5, 12, 4.5))
        cv.paint(shell, SHELL)
        cv.body = shell[0].copy()
        for k in range(7):
            x = cx - 11 + k * 3.7
            cv.put(x, cy + 3.5 + abs(k - 3) * 0.3, SHELL[3])
            cv.put(x + 1, cy + 4 + abs(k - 3) * 0.3, SHELL[4])
        for (dx, dy) in ((-6, -6), (-3, -7), (2, -6.5), (6, -5), (-8, -3), (8, -2)):
            cv.put(cx + dx, cy + dy, SHELL[0] if dy < -5 else SHELL[1])
        for (dx, dy) in ((-7, -4), (-5, -5)):
            cv.paint(ellipse(cx + dx, cy + dy, 1.3, 1.1), BARNACLE)
        cv.paint(ellipse(cx + 1, cy + 4, 9, 2), UNDER, under=True)
    else:
        belly = union(ellipse(cx, cy - 2, 12, 6), ellipse(cx, cy + 1, 13, 4))
        cv.paint(belly, UNDER)
        cv.body = belly[0].copy()
        for k in range(4):
            cv.line((cx - 6 + k * 4, cy - 6), (cx - 7 + k * 4, cy + 2), UNDER[3])
    legs(False)
    # Eyes on stalks.
    if flip < 0.5:
        for dx, tall in ((4, 1.0), (7, 0.9)):
            h = 4 * p["eyes"] * tall + 1
            base = (cx + dx, cy - 6)
            top = (base[0] + 1, base[1] - h)
            cv.line(base, top, SHELL[2])
            cv.paint(ellipse(top[0], top[1] - 1, 1.4, 1.4), [EYE] * 5)
            cv.put(top[0] - 0.5, top[1] - 1.5, C("e8e8e8"))
        # Mouthparts.
        cv.put(cx + 10, cy - 1, UNDER[2])
        cv.put(cx + 10, cy, UNDER[3])
        _claw(cv, (cx + 8, cy), p["claw_up"], p["open_"], p["reach"], True, False)
    else:
        _claw(cv, (cx + 9, cy - 2), 0.9, 0.3, 0.0, True, False)
    cv.outline(OUT)
    return cv.image()

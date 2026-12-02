"""The ash wraith: a spirit of grey ash with no legs, its body thinning
into a curling trail of smoke; a cowl of smouldering cinders round a
cracked bone mask; long skeletal hands; and in the hollow of its chest a
cold blue soul-fire that shows through the ash. Flakes drift off it as it
glides. It draws the soul-fire out into its hands and casts a bolt of it;
struck, the ash scatters and reforms; it dies collapsing into a falling
drift of ash, the blue fire guttering out last.
"""
import math

import numpy as np

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
ASH = ramp("a8a4a6", "84808a", "625e6a", "44404c", "2c2832")
FAR = K.darker(ASH, 0.74)
EMBER = C("ff8a40")
BONE = ramp("f0e6d4", "d4c6ae", "a8987e", "7a6c56", "52483a")
SOUL = ramp("ffffff", "d8f4ff", "9ad8ff", "5aa0e0", "2e60a8")
OUT = C("141218")
# Drawn a quarter larger than it first was: at 20 pixels tall it read as a
# grey smudge beside the other monsters.
Z = 1.25


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, lean=0.0, near_hand=(9.0, 8.0), far_hand=(6.0, 9.0), soul=0.5, bolt=0.0, scatter=0.0, fall=0.0, tail=0.0)
    p.update(kw)
    return p


ANIMS = {
    "idle": [pose(t=k / 4, by=-math.sin(k / 4 * math.tau) * 1.5, tail=math.sin(k / 4 * math.tau)) for k in range(4)],
    "walk": [pose(t=k / 8, by=-math.sin(k / 8 * math.tau) * 1.5, tail=math.sin(k / 8 * math.tau) * 1.5, lean=1.2) for k in range(8)],
    "windup": [pose(t=k / 6, soul=0.5 + k * 0.1, lean=-k * 0.3, near_hand=(4 - k * 0.2, 4 - k * 0.6), far_hand=(3, 4 - k * 0.5)) for k in range(6)],
    "lunge": [pose(t=0.1, soul=1.0, lean=2, near_hand=(13, 1), far_hand=(11, 3), bolt=0.25), pose(t=0.3, soul=0.8, lean=2.5, near_hand=(14, 2), far_hand=(12, 4), bolt=0.6),
              pose(t=0.5, soul=0.6, lean=2, near_hand=(12, 4), far_hand=(10, 5), bolt=1.0), pose(t=0.7, lean=1), pose(t=0.85), pose(t=1.0)],
    "hurt": [pose(scatter=1.0, bx=-3), pose(scatter=0.5, bx=-2), pose(scatter=0.15, bx=-1)],
    "death": [pose(scatter=0.6, soul=1.0), pose(fall=0.15, soul=0.9), pose(fall=0.3, soul=0.8), pose(fall=0.45, soul=0.7), pose(fall=0.6, soul=0.5),
              pose(fall=0.75, soul=0.3), pose(fall=0.9, soul=0.1), pose(fall=1.0, soul=0.0)],
    "rest": [pose(t=k / 4, by=5, soul=0.3, near_hand=(5, 12), far_hand=(3, 12)) for k in range(4)],
    "scratch": [pose(lean=1), pose(lean=-1), pose(lean=1), pose()],
    "stretch": [pose(), pose(near_hand=(10, -6), far_hand=(-6, -6), soul=0.8), pose(near_hand=(12, -8), far_hand=(-8, -8), soul=1.0), pose()],
}


def _hand(cv, s, hx, hy, tones, bone):
    hand = (s[0] + hx * Z, s[1] + hy * Z)
    el = K.ik(s, hand, 6.5 * Z, 6.5 * Z, 1 if hy > -3 else -1)
    cv.paint(union(capsule(s[0], s[1], el[0], el[1], 2.2 * Z, 1.6 * Z), capsule(el[0], el[1], hand[0], hand[1], 1.4 * Z, 1.0 * Z)), tones)
    ang = math.atan2(hand[1] - el[1], hand[0] - el[0])
    for k in (-1, 0, 1):
        a = ang + k * 0.4
        for j in range(1, 7):
            cv.put(hand[0] + math.cos(a) * j, hand[1] + math.sin(a) * j, bone[1] if j < 4 else bone[3])
    return hand


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 46 + p["bx"]
    cy = G - 30 * Z + p["by"]
    fall = p["fall"]
    cv.shadow(cx, 11 * Z + fall * 4, alpha=40 + int(fall * 30))
    rng = np.random.default_rng(3)
    if fall < 1.0:
        lean = p["lean"]
        chest = (cx + 1 + lean * Z, cy)
        # The far arm.
        _hand(cv, (chest[0] - 3 * Z, chest[1] - 3 * Z), p["far_hand"][0], p["far_hand"][1], FAR, K.darker(BONE, 0.75))
        # The body: shoulders and chest of ash, thinning into a smoke trail
        # that curls down and back.
        trail = []
        for k in range(9):
            t = k / 8
            trail.append((chest[0] - 1 - t * 8 * Z + math.sin(t * 4 + p["tail"]) * 3 * Z, chest[1] + 4 * Z + t * 18 * Z, (6.5 * (1 - t) + 0.8) * Z))
        shapes = [ellipse(chest[0], chest[1], 7 * Z, 6.5 * Z)]
        for a, b in zip(trail, trail[1:]):
            shapes.append(capsule(a[0], a[1], b[0], b[1], a[2], b[2]))
        body = union(*shapes)
        cv.paint(body, ASH, bands=(0.8, 0.5, 0.1, -0.35))
        cv.body = body[0].copy()
        # Ash texture: specks lighter and darker, ember sparks in the folds.
        ys, xs = body[0].nonzero()
        for y, x in zip(ys, xs):
            n = rng.random()
            if n < 0.08:
                cv.rgba[y, x] = ASH[0]
            elif n < 0.14:
                cv.rgba[y, x] = ASH[3]
            elif n < 0.155 and y > chest[1]:
                cv.rgba[y, x] = EMBER
        # The soul-fire showing through the chest.
        s = p["soul"]
        if s > 0:
            cv.flat(ellipse(chest[0] + 1, chest[1] + 1, (2.5 + s * 1.5) * Z, (3 + s * 1.5) * Z)[0], SOUL[3], glow=True)
            cv.flat(ellipse(chest[0] + 1, chest[1] + 0.5, (1.4 + s) * Z, (1.8 + s) * Z)[0], SOUL[1], glow=True)
            cv.put(chest[0] + 1, chest[1], SOUL[0], glow=True)
            # Ribs of ash over it.
            for k in range(3):
                cv.line((chest[0] - 3, chest[1] - 3 + k * 3), (chest[0] + 6, chest[1] - 3.5 + k * 3), ASH[2])
        # The cowl of cinders and the cracked mask.
        hd = (chest[0] + 3 * Z, chest[1] - 9 * Z)
        cv.paint(union(ellipse(hd[0] - 1, hd[1], 6 * Z, 5.5 * Z), polygon([(hd[0] - 5 * Z, hd[1] - 2 * Z), (hd[0] - 10 * Z, hd[1] + 3 * Z), (hd[0] - 4 * Z, hd[1] + 3 * Z)])), ASH)
        for k in range(9):
            a = math.radians(195 + k * 18)
            cv.put(hd[0] - 1 + math.cos(a) * 6 * Z, hd[1] + math.sin(a) * 5.5 * Z, EMBER if k % 2 else ASH[0])
        mask = union(ellipse(hd[0] + 1.5 * Z, hd[1] + 0.5 * Z, 3.2 * Z, 3.8 * Z), ellipse(hd[0] + 2.5 * Z, hd[1] + 2.5 * Z, 2 * Z, 1.6 * Z))
        cv.paint(mask, BONE)
        cv.line((hd[0] + 1.5, hd[1] - 4.5), (hd[0] + 2.5, hd[1] + 0.5), BONE[4])
        for dx in (0.6 * Z, 3 * Z):
            cv.flat(ellipse(hd[0] + dx, hd[1] + 0.3, 1.2, 1.5)[0], C("0a0a10"))
            cv.put(hd[0] + dx, hd[1] + 0.3, SOUL[2], glow=True)
        # The near arm, the soul-fire drawn into its hands, then cast.
        hand = _hand(cv, (chest[0] + 1, chest[1] - 3 * Z), p["near_hand"][0], p["near_hand"][1], ASH, BONE)
        if p["soul"] > 0.6 and not p["bolt"]:
            r = (p["soul"] - 0.5) * 5
            cv.flat(ellipse(hand[0] + 1, hand[1] - 1, r, r)[0], SOUL[2], glow=True)
            cv.flat(ellipse(hand[0] + 1, hand[1] - 1, r * 0.5, r * 0.5)[0], SOUL[0], glow=True)
        if p["bolt"]:
            bx = hand[0] + 4 + p["bolt"] * 16
            by = hand[1]
            cv.flat(ellipse(bx, by, 3.5, 2.5)[0], SOUL[2], glow=True)
            cv.flat(ellipse(bx + 0.5, by, 1.8, 1.2)[0], SOUL[0], glow=True)
            for k in range(7):
                cv.put(bx - 4 - k * 2, by + math.sin(k * 1.3) * 1.5, SOUL[min(1 + k // 2, 4)], glow=True)
        # Ash flakes drifting off.
        for k in range(5):
            ph = (p["t"] + k * 0.21) % 1.0
            cv.put(chest[0] - 8 - ph * 11 + k, chest[1] - 8 + ph * 14 - k * 2, ASH[1 + k % 3])
    # Scattering when struck: the edge blows apart into flecks.
    if p["scatter"] > 0:
        filled = cv.layer >= 0
        ys, xs = filled.nonzero()
        sc = p["scatter"]
        for y, x in zip(ys, xs):
            if rng.random() < sc * 0.25:
                c = cv.rgba[y, x].copy()
                cv.rgba[y, x] = 0
                cv.layer[y, x] = -1
                nx, ny = int(x - sc * rng.integers(2, 7)), int(y + rng.integers(-2, 3))
                if 0 <= nx < K.F and 0 <= ny < K.F and cv.layer[ny, nx] < 0:
                    cv.rgba[ny, nx] = c
    # Dying: a drift of ash settling, the body coming apart from the top.
    if fall > 0:
        filled = cv.layer >= 0
        cut = (K.YY < (cy - 23 + fall * 56)) & filled
        cv.rgba[cut] = 0
        cv.layer[cut] = -1
        pile = ellipse(cx - 2, G - 1.5, 5 + fall * 13, 1 + fall * 3.5)
        cv.paint(pile, ASH)
        for k in range(10):
            x = cx - 10 + k * 2.2 + math.sin(k * 3.1) * 2
            y = cy - 10 + fall * 30 + (k * 7) % 12
            if y < G - 2:
                cv.put(x, y, ASH[k % 4])
        if p["soul"] > 0:
            cv.put(cx - 1, G - 3, SOUL[2], glow=True)
    cv.outline(OUT)
    cv.halo(SOUL[3], alpha=int(70 * p["soul"]), reach=1)
    return cv.image()

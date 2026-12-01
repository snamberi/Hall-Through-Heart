"""The veinheart: a heart that kept beating after its body was gone, and
grew veins to walk on. A great dark-red heart, glossy and furrowed, cut
arteries rising from its top and dripping, a mesh of blue and red veins
over its skin, carried on six thick vein-legs that writhe like roots. It
swells and shrinks with every beat. It rears up on its veins and slams
down; struck, it spurts; it dies as the beat slows and stops and it sags
into a dark pool.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
HEART = ramp("e8606a", "c03a48", "8e2232", "601422", "3a0a14")
VEIN_R = ramp("d04a5a", "a83242", "7a2030", "541420", "340a12")
VEIN_B = ramp("7a8ad0", "5a68b0", "404c88", "2c3462", "1c2040")
ARTERY = ramp("f0b0b0", "d88a8e", "b0646a", "84444c", "582c32")
FAT = ramp("f4e6c0", "dcc89a", "b8a274", "8a7854", "5e5238")
BLOOD = ramp("c0202c", "981826", "70101c", "4a0a12", "2c060a")
OUT = C("1a0408")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, beat=0.0, rear=0.0, slam=0.0, legs=0.0, spurt=0.0, sag=0.0, pool=0.0, drip=0.0)
    p.update(kw)
    return p


ANIMS = {
    "idle": [pose(beat=b, drip=k / 4) for k, b in enumerate((0.0, 1.0, 0.4, 0.8))],
    "walk": [pose(beat=(1.0 if k % 4 == 1 else 0.3), legs=k / 8, by=-abs(math.sin(k / 8 * math.tau)) * 1.2, drip=k / 8) for k in range(8)],
    "windup": [pose(rear=k / 5, beat=0.5 + k * 0.1, legs=0.1 * k) for k in range(6)],
    "lunge": [pose(rear=1.0, slam=0.3, beat=1.0), pose(slam=0.8, beat=1.0, bx=3), pose(slam=1.0, beat=0.6, bx=4), pose(slam=0.6, bx=3, beat=0.3),
              pose(slam=0.2, bx=1), pose()],
    "hurt": [pose(spurt=1.0, bx=-3, beat=1.0), pose(spurt=0.5, bx=-2, beat=0.6), pose(spurt=0.1, bx=-1)],
    "death": [pose(spurt=1.0, beat=1.0), pose(beat=0.6, sag=0.15), pose(beat=0.2, sag=0.3, pool=0.2), pose(sag=0.5, pool=0.4), pose(sag=0.7, pool=0.6),
              pose(sag=0.85, pool=0.8), pose(sag=1.0, pool=1.0), pose(sag=1.0, pool=1.0)],
    "rest": [pose(by=4, beat=b, legs=0.0) for b in (0.0, 0.5, 0.2, 0.5)],
    "scratch": [pose(legs=0.25), pose(legs=0.5), pose(legs=0.75), pose()],
    "stretch": [pose(), pose(rear=0.5), pose(rear=0.8, beat=1.0), pose()],
}


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 46 + p["bx"]
    sag = p["sag"]
    cv.shadow(cx, 18 + sag * 4, alpha=70)
    if p["pool"] > 0:
        cv.paint(ellipse(cx, G - 1, 8 + p["pool"] * 14, 1.5 + p["pool"] * 2), BLOOD, bands=(0.95, 0.7, 0.3, -0.2))
    beat = p["beat"]
    rear = p["rear"]
    slam = p["slam"]
    lift = rear * 8 - slam * 6
    ch = (cx + rear * -1 + slam * 3, G - 22 + p["by"] - lift + sag * 12)
    s = 1.0 + beat * 0.07 - sag * 0.1
    # The vein-legs: six thick roots from the heart's underside to the
    # ground, writhing as it walks; splayed out when it slams.
    for k in range(6):
        far = k % 2 == 0
        tones = K.darker(VEIN_R if k % 3 else VEIN_B, 0.75) if far else (VEIN_R if k % 3 else VEIN_B)
        root = (ch[0] - 7 + k * 2.8, ch[1] + 8 * s)
        spread = (k - 2.5) * (5 + slam * 5 + rear * 2 + sag * 3)
        foot = (root[0] + spread + math.sin(p["legs"] * math.tau + k) * 2.5, G - 1 - (1.5 if far else 0))
        if sag > 0.5:
            foot = (root[0] + spread * 1.3, G - 1)
        mid = (K.lerp(root[0], foot[0], 0.5) + math.sin(k * 1.9 + p["legs"] * 6) * 2, K.lerp(root[1], foot[1], 0.5) - 2 - rear * 3)
        cv.paint(union(capsule(root[0], root[1], mid[0], mid[1], 2.4, 1.9), capsule(mid[0], mid[1], foot[0], foot[1], 1.9, 1.3)), tones)
        for j in (-1, 1):
            cv.line(foot, (foot[0] + j * 3, foot[1] + 0.5), tones[2])
    # The heart: two lobes and a point, glossy, furrowed between the
    # chambers, banded with fat at the top.
    heart = union(ellipse(ch[0] - 4 * s, ch[1] - 2, 8 * s, 8.5 * s), ellipse(ch[0] + 5 * s, ch[1] - 1, 7 * s, 8 * s),
                  polygon([(ch[0] - 11 * s, ch[1]), (ch[0] + 11 * s, ch[1] + 1), (ch[0] + 3, ch[1] + 13 * s), (ch[0] - 1, ch[1] + 13 * s)], ny=0.3))
    cv.paint(heart, HEART)
    cv.body = heart[0].copy()
    cv.line((ch[0], ch[1] - 7 * s), (ch[0] + 1.5, ch[1] + 9 * s), HEART[3])
    cv.line((ch[0] + 1, ch[1] - 7 * s), (ch[0] + 2.5, ch[1] + 9 * s), HEART[1])
    cv.paint(ellipse(ch[0] - 1, ch[1] - 7 * s, 8 * s, 2.5), FAT)
    # Veins over the skin.
    for (a, b, col) in (((ch[0] - 8, ch[1] - 4), (ch[0] - 4, ch[1] + 6), VEIN_B[1]), ((ch[0] - 4, ch[1] + 6), (ch[0] - 1, ch[1] + 10), VEIN_B[1]),
                        ((ch[0] + 4, ch[1] - 5), (ch[0] + 8, ch[1] + 3), VEIN_R[0]), ((ch[0] + 8, ch[1] + 3), (ch[0] + 4, ch[1] + 9), VEIN_R[0]),
                        ((ch[0] - 6, ch[1] + 1), (ch[0] - 9, ch[1] + 4), VEIN_B[2])):
        cv.line(a, b, col)
    # A highlight glint, brighter on the beat.
    cv.put(ch[0] - 6, ch[1] - 5, C("ffd0d4"))
    if beat > 0.5:
        cv.put(ch[0] - 7, ch[1] - 4, C("ffd0d4"))
        cv.put(ch[0] - 5, ch[1] - 6, C("fff0f0"))
    # The cut arteries rising from the top, dripping.
    for k, (dx, h, w) in enumerate(((-4, 8, 2.6), (1, 10, 2.2), (6, 6, 2.0))):
        base = (ch[0] + dx * s, ch[1] - 7 * s)
        top = (base[0] + (k - 1) * 1.5, base[1] - h * (1 - sag * 0.5))
        cv.paint(capsule(base[0], base[1], top[0], top[1], w, w * 0.9), ARTERY if k != 1 else VEIN_B)
        cv.flat(ellipse(top[0], top[1], w * 0.7, w * 0.4)[0], BLOOD[3])
        if (p["drip"] * 3 + k) % 1.0 < 0.5 and sag < 0.5:
            cv.put(top[0] + w, top[1] + 2 + (p["drip"] * 8 + k * 3) % 6, BLOOD[0])
    # A spurt when struck.
    if p["spurt"] > 0:
        for k in range(8):
            t = k / 7
            cv.put(ch[0] + 1 + t * 10 * p["spurt"], ch[1] - 14 - math.sin(t * math.pi) * 8 * p["spurt"], BLOOD[0 if k % 2 else 1])
    # The slam's shock: cracks and a ring of dust.
    if slam > 0.7:
        for k in range(10):
            a = k / 10 * math.tau
            r = 18 + (slam - 0.7) * 20
            cv.put(ch[0] + math.cos(a) * r, G - 1 + math.sin(a) * 2.5, C("c8b8a0"))
    cv.outline(OUT)
    return cv.image()

"""The veinheart: a heart that kept beating after its body was gone, and
grew veins to walk on. A great dark-red heart, glossy and furrowed, tilted
as a heart sits, cut arteries rising from its top and dripping, a mesh of
blue and red veins over its skin, carried on six thick vein-legs that
writhe like roots. It swells and shrinks with every beat. It rears up on
its veins and slams down; struck, it spurts; it dies as the beat slows and
stops and it sags into a dark pool. Seen as the world is, from the side.
"""
import math

import monster_paint as P

SIZE = 96
G = P.GROUND
HEART = P.ramp("c4404e", "861e30", "480c18")
ARTERY = P.ramp("d0606c", "9a3040", "5a1626")
VEIN = P.ramp("7a8ae0", "4a58b0", "2a3270")
RED_VEIN = P.H("e8606a")
BLOOD = P.H("8a1420")
BLOOD2 = P.H("c02838")
POOL = P.ramp("8a2030", "5a1420", "320a14")
GLOSS = P.H("ffd0d4")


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


def _heart_pts(cx, cy, sx, sy, ang):
    """The outline of a heart, its point turned down and a little back."""
    pts = []
    for k in range(40):
        t = k / 40 * math.tau
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        x, y = x / 16 * sx, y / 16 * sy
        c, s = math.cos(ang), math.sin(ang)
        pts.append((cx + x * c - y * s, cy + x * s + y * c))
    return pts


def draw(p):
    pic = P.Pic()
    sag = p["sag"]
    beat = p["beat"] * (1 - sag)
    rear = p["rear"] * (1 - p["slam"])
    slam = p["slam"]
    cx = 46 + p["bx"]
    lift = 7 * (1 - sag * 0.8) - p["by"] - rear * 4 + slam * 3
    cy = G - lift - 9
    sx, sy = 9.0 * (1 + beat * 0.08 + sag * 0.15), 10.0 * (1 + beat * 0.08 - sag * 0.4)
    ang = math.radians(-18 - rear * 22 + slam * 20)
    pic.shadow(cx, 12, alpha=60)
    # The pool it sags into.
    if p["pool"]:
        pic.blob(cx, G - 1, 6 + p["pool"] * 9, 1.6 + p["pool"] * 0.8, POOL, bias=0.3)
    # Six vein-legs writhing down to the ground, far ones first.
    t = p["legs"]
    for k in range(6):
        near = k % 2 == 1
        a = (k - 2.5) / 2.5
        base = (cx + a * 5 - 1, cy + sy * 0.45)
        sway = math.sin(t * math.tau + k * 1.3) * 1.8
        foot = (cx + a * 13 + sway + (rear * 3 if a > 0 else 0), G - (0 if near else 2) - (rear * 6 if a > 0.3 else 0))
        # Out and down like a root: bowed outward, then gripping.
        mid = (base[0] + (foot[0] - base[0]) * 0.75 + a * 2 + sway * 0.5, base[1] + (foot[1] - base[1]) * 0.35 - 1 + sag * 3)
        if sag > 0.5:
            foot = (foot[0] + a * 4 * sag, G - 0.5)
            mid = ((base[0] + foot[0]) / 2, G - 1.5)
        mat = (ARTERY if near else P.far(ARTERY)) if k % 3 else (VEIN if near else P.far(VEIN))
        pic.tube([base, mid, foot], 2.6, 1.2, mat, bias=0.1)
        # Root-like fingers where it grips the ground.
        if sag < 0.5:
            for d in (-1, 1):
                pic.px(foot[0] + d, foot[1] + 0.5, mat.r[1], False)
    # Arteries cut off at the top, rising from the heart.
    top = (cx - 1, cy - sy * 0.55)
    for k, (dx, h, bend, m) in enumerate(((-3.5, 7, -2, ARTERY), (0.5, 9, 2, ARTERY), (3.5, 5.5, 3, VEIN))):
        b = (top[0] + dx, top[1] + 2)
        e = (b[0] + bend, b[1] - h * (1 - sag * 0.5))
        pic.tube([b, (b[0] + bend * 0.3, b[1] - h * 0.6), e], 3.0 if k < 2 else 2.4, 2.6 if k < 2 else 2.0, m, bias=0.2)
        # The cut end, dark inside, a drop of blood forming.
        pic.px(e[0], e[1], BLOOD)
        pic.px(e[0] + 0.8, e[1], BLOOD)
        if k < 2:
            dl = (p["drip"] * 3 + k * 1.5) % 3
            pic.px(e[0] + 1.5, e[1] + 1 + dl, BLOOD2, False)
    # The heart itself.
    pts = _heart_pts(cx, cy, sx, sy, ang)
    pic.poly(pts, HEART, bias=0.0, hi=3)
    # The furrow between the chambers, and the veins over its skin.
    pic.line((cx - 1, cy - sy * 0.35), (cx + 2.5, cy + sy * 0.55), HEART.r[1])
    for (a, b, c) in (((cx - 5, cy - 3), (cx - 3, cy + 1), (cx - 4, cy + 5)), ((cx + 2, cy - 4), (cx + 5, cy - 1), (cx + 4, cy + 3))):
        pic.line(a, b, VEIN.r[3])
        pic.line(b, c, VEIN.r[2])
    pic.line((cx - 2, cy + 3), (cx + 1, cy + 5), RED_VEIN)
    pic.line((cx + 3, cy - 2), (cx + 6, cy + 0), RED_VEIN)
    # Gloss on the lit shoulder.
    if sag < 0.7:
        pic.px(cx - 5, cy - sy * 0.35, GLOSS)
        pic.px(cx - 4, cy - sy * 0.45, GLOSS)
        pic.px(cx - 5.5, cy - sy * 0.2, HEART.r[4])
    # Spurting when struck.
    if p["spurt"]:
        for k in range(int(3 + p["spurt"] * 5)):
            a = math.radians(-60 - k * 14)
            r = 4 + k * 1.3 * p["spurt"]
            pic.glow(cx + 5 + math.cos(a) * r, cy - 2 + math.sin(a) * r, BLOOD2 if k % 2 else BLOOD)
    # The slam: a ring of dust where it lands.
    if slam > 0.7:
        for k in range(14):
            a = k / 14 * math.tau
            x, y = cx + math.cos(a) * 15, G - 1 + math.sin(a) * 3
            if k % 3:
                pic.glow(x, y, POOL.r[2] if k % 2 else HEART.r[2])
    return pic.finish()

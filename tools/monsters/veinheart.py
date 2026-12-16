"""The veinheart: a heart that kept beating after its body was gone, and
grew veins to walk on. A great dark-red heart, glossy, tilted as a heart
sits with its point down and forward, a groove down its front and blue
and red vessels branching over its skin; the cut aorta arches back off its
top beside two more cut vessels, dripping. It walks on six thick
vein-legs, red and blue in turn, that bend like roots and spread at the
foot. It swells and shrinks with every beat. It rears up on its veins and
slams down; struck, blood spurts from its cut vessels; it dies as the beat
slows and stops and it sags into a dark pool. Seen as the world is, from
the side and a little above, facing right.
"""
import math

import monster_paint as P

SIZE = 96
G = P.GROUND
HEART = P.ramp("cc4654", "8a2032", "4a0e1c")
ARTERY = P.ramp("e07a84", "a43446", "5c1628")
VEIN = P.ramp("8494e6", "4c5ab4", "2a3272")
POOL = P.ramp("8a2030", "5a1420", "320a14")
CORONARY = P.H("5a64c8")
RED_VEIN = P.H("e8707a")
BLOOD = P.H("5a0c18")
BLOOD2 = P.H("c42a3a")
GLOSS = P.H("ffd4d8")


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

# The heart in its own units round its middle, point down and forward.
HEART_PTS = [(-8.5, -2), (-7.5, -6.5), (-3.5, -8.6), (1.5, -8.4), (5.5, -6.8), (8.6, -3), (9, 1.5), (7, 5.5), (3.5, 8.2), (1.2, 9.2),
             (-2.5, 7.6), (-6.5, 4.4)]


def _done(pic):
    return P.snap(pic.finish(), [HEART, ARTERY, VEIN, POOL], [GLOSS, BLOOD2])


def draw(p):
    pic = P.Pic()
    beat, rear, slam, sag = p["beat"], p["rear"], p["slam"], p["sag"]
    cx = 46 + p["bx"]
    cy = G - 18 + p["by"] - rear * 5 + slam * 2 + sag * 9
    sw = 1 + beat * 0.07
    kx, ky = sw * (1 + sag * 0.35), sw * (1 - sag * 0.45)
    T = P.Frame(pivot=(cx, cy), angle=-0.3 * rear + 0.22 * slam)

    def at(x, y):
        return T((cx + x * kx, cy + y * ky))

    pic.shadow(cx, 14, alpha=60)
    if p["pool"] > 0:
        pic.blob(cx + 1, G - 0.6, 6 + p["pool"] * 11, 1.4 + p["pool"] * 1.3, POOL, bias=0.1, sep=False, lo=1, hi=3)
    # Six vein-legs, far ones first: each bends out like a root and spreads
    # at the foot; a walk lifts them three at a time.
    legs = []
    for k in range(6):
        far = k % 2 == 1
        side = (k // 2) - 1                       # -1 back, 0 middle, 1 front
        root = at(side * 4.5 + (1.5 if far else 0), 5.5)
        lift = 2.5 if ((p["legs"] * 2 + k * 0.5) % 1.0) < 0.3 and p["legs"] > 0 else 0.0
        reach = 1 + p["slam"] * 0.5 + sag * 0.6
        foot = (root[0] + side * 6 * reach + (1 if side == 0 else 0) * 2, G - lift)
        if side > 0 and rear > 0:
            foot = (foot[0] + rear * 2, foot[1] - rear * 6)
        knee = ((root[0] + foot[0]) / 2 + side * 2.5, min(root[1], foot[1]) - 2.5 + sag * 4)
        legs.append((far, k, root, knee, foot))
    for far, k, root, knee, foot in sorted(legs, key=lambda l: not l[0]):
        mat = VEIN if k in (0, 3, 4) else ARTERY
        pic.tube([root, knee, foot], 3.6 if not far else 3.0, 1.6, mat, bias=0.1, hi=2 if far else 4)
        if foot[1] >= G - 0.5:
            for dx in (-1.6, 1.6):
                pic.line(foot, (foot[0] + dx, G), mat.r[1], False)
    # The cut vessels off its top: the aorta arching back, the pulmonary
    # trunk forward and a blue vein behind; all drawn under the heart.
    ends = []
    for pts, w, mat in (([at(-1.5, -7.0), at(-1.0, -12.5), at(-4.0, -15.0), at(-7.5, -14.0)], 3.8, ARTERY),
                        ([at(3.5, -7.0), at(5.0, -11.5), at(7.5, -13.0)], 3.2, ARTERY),
                        ([at(-6.5, -5.0), at(-9.5, -9.0)], 3.0, VEIN)):
        pic.tube(pts, w, w * 0.85, mat, bias=0.15)
        ends.append(pts[-1])
    pic.form([at(x, y) for x, y in HEART_PTS], HEART, bias=0.15)
    for e in ends:
        pic.px(e[0], e[1], BLOOD)
        pic.px(e[0] - 1, e[1], BLOOD)
    # Its groove, the vessels branching over it and the wet shine.
    pic.crease([at(0.5, -7.5), at(2.6, 0), at(2.2, 7.5)], HEART, 1)
    pic.crease([at(-0.5, -6.5), at(1.2, -1), at(1.0, 6)], P.mono("5a64c8"), 2)
    pic.crease([at(1.2, -2), at(4.5, 1), at(6.2, 4)], P.mono("5a64c8"), 2)
    pic.crease([at(-3, -7.5), at(-5.6, -3), at(-6, 2)], P.mono("e8707a"), 2)
    for (x, y) in ((-5, -5), (-4, -6), (-3, -6.6)):
        g = at(x, y)
        pic.px(g[0], g[1], GLOSS)
    # Blood: a drip off the aorta, or spurting from every cut end.
    a = ends[0]
    if p["drip"] > 0 and p["spurt"] == 0 and sag < 0.5:
        d = (p["drip"] * 12) % 12
        pic.glow(a[0], a[1] + 1 + d, BLOOD2)
        pic.glow(a[0], a[1] + 2 + d, BLOOD2)
    if p["spurt"] > 0:
        s = p["spurt"]
        for e, dirx in zip(ends, (-1, 1, -1)):
            for k in range(5):
                f = k / 4
                pic.glow(e[0] + dirx * f * 7 * s, e[1] - math.sin(f * math.pi) * 5 * s - f * 1.5, BLOOD2 if k % 2 else HEART.r[3])
    return _done(pic)

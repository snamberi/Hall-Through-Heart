"""The spore shambler: a lumbering walker made of fungus, a great domed cap
spotted pale for a head with frilled gills beneath that glow faintly and
two dim eyes in the dark of them, a body of knotted pale stalks wrapped in
shelf fungi, thick arms ending in root-like fingers, and feet that trail
threads into the ground. It squeezes its cap and bursts out a cloud of
spores; struck, spores puff from it; it dies slumping into a mound that
sprouts a crop of small mushrooms.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
CAP = ramp("e88a9a", "c86478", "9a4458", "6c2c3e", "461a28")
SPOT = ramp("fff4f0", "eedcd8", "ccb4b0", "a08884", "786460")
STALK = ramp("f0e6d0", "d4c6aa", "aea084", "847860", "5a5240")
FAR = K.darker(STALK, 0.74)
SHELF = ramp("d8a870", "b88850", "8e6638", "644626", "402c16")
GILL = ramp("fff0a0", "e8d070", "b89a48", "806a30", "54441e")
SPORE = [C("f8f0b0"), C("e0d890"), C("c8c070")]
OUT = C("140e0e")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=0.0, step=(0.0, 0.0), near_hand=(7.0, 10.0), far_hand=(5.0, 11.0), squeeze=0.0, cloud=0.0, puff=0.0, slump=0.0, sprout=0.0, cap_tilt=0.0, eye=1.0)
    p.update(kw)
    return p


def _lumber():
    out = []
    for i in range(8):
        a = i / 8 * math.tau
        out.append(pose(by=-max(0, math.sin(a)) * 1.2, lean=0.8 + math.sin(a) * 0.5, step=(math.sin(a) * 4, max(0, math.cos(a)) * 1.5),
                        cap_tilt=math.sin(a) * 0.8, near_hand=(7 + math.sin(a) * 1.5, 10), far_hand=(5 - math.sin(a) * 1.5, 11)))
    return out


ANIMS = {
    "idle": [pose(cap_tilt=0), pose(by=0.5, cap_tilt=0.3), pose(by=1, cap_tilt=0.6), pose(by=0.5, cap_tilt=0.3)],
    "walk": _lumber(),
    "windup": [pose(squeeze=k / 5, lean=-k * 0.3, near_hand=(4, 2 - k * 1.5), far_hand=(2, 3 - k * 1.4)) for k in range(6)],
    "lunge": [pose(squeeze=0.0, cloud=0.3, lean=1.5, near_hand=(10, 4), far_hand=(8, 5)), pose(cloud=0.6, lean=1.5, near_hand=(10, 6), far_hand=(8, 7)),
              pose(cloud=0.9, lean=1, near_hand=(9, 8), far_hand=(7, 9)), pose(cloud=1.0, lean=0.5), pose(cloud=1.0), pose(cloud=0.7)],
    "hurt": [pose(puff=1.0, bx=-3, lean=-2, eye=0.0, cap_tilt=-2), pose(puff=0.5, bx=-2, lean=-1), pose(puff=0.15, bx=-1)],
    "death": [pose(puff=1.0, lean=-2, eye=0.0), pose(slump=0.2, eye=0.0), pose(slump=0.4, eye=0.0), pose(slump=0.6, eye=0.0), pose(slump=0.8, eye=0.0),
              pose(slump=1.0, sprout=0.3), pose(slump=1.0, sprout=0.7), pose(slump=1.0, sprout=1.0)],
    "rest": [pose(by=2, lean=1.5, eye=0.4, cap_tilt=1.5), pose(by=2, lean=1.5, eye=0.4, cap_tilt=1.7), pose(by=2, lean=1.5, eye=0.1, cap_tilt=1.9), pose(by=2, lean=1.5, eye=0.4, cap_tilt=1.7)],
    "scratch": [pose(cap_tilt=-1.5), pose(cap_tilt=1.5), pose(cap_tilt=-1.5), pose()],
    "stretch": [pose(), pose(near_hand=(4, -8), far_hand=(2, -7), squeeze=0.3), pose(near_hand=(3, -10), far_hand=(1, -9), squeeze=0.6), pose()],
}


def _cap(cv, cx, cy, w, h, squeeze):
    w = w * (1 + squeeze * 0.12)
    h = h * (1 - squeeze * 0.15)
    gills = ellipse(cx, cy + h * 0.25, w * 0.9, h * 0.35)
    cv.paint(gills, GILL, bands=(0.8, 0.5, 0.1, -0.3))
    for k in range(9):
        x = cx - w * 0.8 + k * w * 0.2
        cv.line((x, cy + h * 0.1), (cx + (x - cx) * 0.4, cy + h * 0.45), GILL[3])
    cap = union(ellipse(cx, cy - h * 0.1, w, h * 0.75), cut_bottom := None) if False else ellipse(cx, cy - h * 0.1, w, h * 0.75)
    inside, nx, ny, nz = cap
    inside = inside & (K.YY < cy + h * 0.2)
    cv.paint((inside, nx, ny, nz), CAP)
    for (dx, dy, r) in ((-0.5, -0.45, 0.16), (0.1, -0.6, 0.12), (0.5, -0.3, 0.14), (-0.15, -0.15, 0.1), (0.75, -0.05, 0.09), (-0.8, -0.05, 0.08)):
        cv.paint(ellipse(cx + dx * w, cy + dy * h, r * w, r * w * 0.8), SPOT)
    # A frilled rim.
    for k in range(13):
        x = cx - w + k * w / 6
        cv.put(x, cy + h * 0.2 + (k % 2), CAP[3])


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 44 + p["bx"]
    slump = p["slump"]
    cv.shadow(cx + 1, 14 + slump * 4, alpha=65)
    if slump >= 1.0:
        mound = union(ellipse(cx, G - 4, 14, 5), ellipse(cx + 4, G - 6, 8, 4))
        cv.paint(mound, STALK)
        _cap(cv, cx + 8, G - 7, 9, 6, 0)
        for k in range(5):
            s = p["sprout"] * (2 + (k % 3))
            if s > 0.4:
                x = cx - 10 + k * 4.5
                cv.line((x, G - 4), (x, G - 4 - s * 1.5), STALK[1])
                cv.paint(ellipse(x, G - 4 - s * 1.5 - 1, 1.2 + s * 0.5, 0.8 + s * 0.3), CAP)
        cv.outline(OUT)
        return cv.image()
    sink = slump * 14
    lean = p["lean"]
    hip = (cx, G - 15 + p["by"] + sink)
    sh = (cx + 2 + lean, hip[1] - 12)
    sx, up = p["step"]
    # Far leg and arm.
    ff = (hip[0] - sx - 1, G - 1)
    cv.paint(union(capsule(hip[0] - 1, hip[1], (hip[0] + ff[0]) / 2, (hip[1] + ff[1]) / 2, 3, 2.6), capsule((hip[0] + ff[0]) / 2, (hip[1] + ff[1]) / 2, ff[0], ff[1] - 1, 2.6, 2.6)), FAR)
    fs = (sh[0] - 3, sh[1] + 1)
    fh = (fs[0] + p["far_hand"][0], fs[1] + p["far_hand"][1])
    fe = K.ik(fs, fh, 7, 7, 1)
    cv.paint(union(capsule(fs[0], fs[1], fe[0], fe[1], 2.6, 2.2), capsule(fe[0], fe[1], fh[0], fh[1], 2.2, 1.8)), FAR)
    # The body: knotted stalks, a ridge of shelf fungus up one side.
    body = union(ellipse(hip[0], hip[1] - 2, 6.5, 5), capsule(hip[0], hip[1] - 3, sh[0], sh[1] + 2, 6, 6.5))
    cv.paint(body, STALK)
    cv.body = body[0].copy()
    for k in range(4):
        x = hip[0] - 4 + k * 2.6
        cv.line((x, hip[1] + 1), (x + lean * 0.5 + 1, sh[1] + 3), STALK[3] if k % 2 else STALK[2])
    for k in range(3):
        y = hip[1] - 3 - k * 4
        cv.paint(ellipse(hip[0] - 5 + k * 0.6, y, 3.4 - k * 0.4, 1.4), SHELF)
    cv.paint(ellipse(sh[0] + 4, sh[1] + 6, 2.6, 1.2), SHELF)
    # The cap, tilting, with eyes in the dark under its rim.
    head = (sh[0] + 2 + p["cap_tilt"], sh[1] - 6)
    _cap(cv, head[0], head[1], 11, 9, p["squeeze"])
    if p["eye"] > 0.3:
        for dx in (1, 4.5):
            cv.put(head[0] + dx, head[1] + 3.5, C("fff8c0"), glow=True)
    # Near leg, root-footed, and the near arm.
    nf = (hip[0] + sx + 1, G - 1 - up)
    mid = ((hip[0] + 1 + nf[0]) / 2 + 1, (hip[1] + nf[1]) / 2)
    cv.paint(union(capsule(hip[0] + 1, hip[1] + 1, mid[0], mid[1], 3.4, 3), capsule(mid[0], mid[1], nf[0], nf[1] - 1, 3, 3)), STALK, seam=STALK[4], only=cv.body)
    for k in (-2, 0, 2):
        cv.line((nf[0], nf[1] - 1), (nf[0] + k * 1.5 + 2, nf[1] + 0.5), STALK[3])
    ns = (sh[0] + 1, sh[1] + 1.5)
    nh = (ns[0] + p["near_hand"][0], ns[1] + p["near_hand"][1])
    ne = K.ik(ns, nh, 7, 7, 1 if p["near_hand"][1] > -3 else -1)
    cv.paint(union(capsule(ns[0], ns[1], ne[0], ne[1], 3, 2.6), capsule(ne[0], ne[1], nh[0], nh[1], 2.6, 2.0)), STALK, seam=STALK[4], only=cv.body)
    ang = math.atan2(nh[1] - ne[1], nh[0] - ne[0])
    for k in (-1, 0, 1):
        a = ang + k * 0.5
        cv.line(nh, (nh[0] + math.cos(a) * 4, nh[1] + math.sin(a) * 4), STALK[2])
    cv.outline(OUT)
    # The spore cloud: soft, overlapping billows of dust, no outline, thick
    # near the cap and thinning as they spread.
    if p["cloud"] > 0 or p["puff"] > 0:
        import numpy as np
        c = max(p["cloud"], p["puff"] * 0.45)
        rng = np.random.default_rng(5)
        dens = np.zeros((K.F, K.F))
        for k in range(22):
            a = rng.random() * math.tau
            r = (2 + rng.random() * 20) * (0.4 + c)
            x = head[0] + math.cos(a) * r
            y = head[1] + 3 + math.sin(a) * r * 0.65
            rr = 3.5 + rng.random() * 4 * (0.5 + c)
            dens += np.clip(1 - ((K.XX - x) ** 2 + (K.YY - y) ** 2) / (rr * rr), 0, 1)
        empty = cv.rgba[:, :, 3] == 0
        for k, (lo, col) in enumerate(((0.15, SPORE[2]), (0.5, SPORE[1]), (1.0, SPORE[0]))):
            m = (dens > lo) & empty
            cv.rgba[m] = col[:3] + (min(240, int((160 + k * 40) * (1.15 - c * 0.35))),)
        for k in range(10):
            x = head[0] + rng.normal(0, 8) * (0.5 + c)
            y = head[1] + 3 + rng.normal(0, 5) * (0.5 + c)
            cv.put(x, y, C("fffbe0"))
    return cv.image()

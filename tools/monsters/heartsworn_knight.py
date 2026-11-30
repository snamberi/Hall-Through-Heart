"""The heartsworn knight: sworn to the Heart's blood, and given more of it
than any body can hold. A tall knight in dark crimson plate, a closed helm
with a slit visor and a crest of red horsehair, a ragged tabard, and set in
the breastplate a living heart behind a grille that glows and beats, its
light leaking red through every joint of the armour. It fights with a long
greatsword in a three-strike combo: a rising cut, a heavy downward chop
and a lunging thrust. Struck, the heart flares; it dies kneeling on its
sword, then falling as the light goes out.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 128
S = 1.15
PLATE = ramp("b4606a", "8a3e48", "642a34", "441c24", "2c1218")
FAR = K.darker(PLATE, 0.72)
TRIM = ramp("f0d8a0", "d4b070", "a8844a", "7a5e30", "52401e")
CLOTH = ramp("5a2a34", "441e28", "32161e", "221016", "160a0e")
CREST = ramp("ff6a6a", "e03a40", "a82230", "761420", "4a0a14")
STEEL = ramp("ffffff", "dce2ea", "aab4c2", "7a8494", "4e5664")
HEART = ramp("ffd0d0", "ff6a70", "e02a3a", "a01828", "600a18")
OUT = C("140608")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=0.0, step=(0.0, 0.0), sword=0.0, cut=0, beat=0.4, flare=0.0, kneel=0.0, fall=0.0, light=1.0, head=0.0, cape=0.0)
    p.update(kw)
    return p


def _march():
    out = []
    for i in range(8):
        a = i / 8 * math.tau
        out.append(pose(by=-abs(math.sin(a)) * 1.2, step=(math.sin(a) * 5, max(0, math.cos(a)) * 2.5), lean=0.6, beat=0.9 if i % 4 == 0 else 0.3, cape=math.sin(a)))
    return out


# sword: an angle in turns for the blade; the grip sits where the hands
# are, which follows the swing.
ANIMS = {
    "idle": [pose(beat=b, cape=b * 0.5) for b in (0.3, 1.0, 0.5, 0.8)],
    "walk": _march(),
    "windup": [pose(sword=-0.05 - k * 0.07, lean=-k * 0.3, beat=0.5 + k * 0.1, step=(-k * 0.6, 0)) for k in range(6)],
    "lunge": [pose(sword=-0.4, cut=1, lean=1, beat=1.0, step=(3, 0)), pose(sword=-0.15, cut=2, lean=3, bx=2, beat=1.0, step=(5, 0)),
              pose(sword=0.15, cut=2, lean=4, bx=3, beat=1.0, step=(6, 0)), pose(sword=0.0, cut=3, lean=5, bx=6, beat=1.0, step=(9, 0)),
              pose(sword=0.05, lean=3, bx=5, step=(6, 0)), pose(sword=0.1, lean=1, bx=2)],
    "hurt": [pose(flare=1.0, bx=-3, lean=-2, beat=1.0), pose(flare=0.5, bx=-2, lean=-1), pose(flare=0.1, bx=-1)],
    "death": [pose(flare=1.0, lean=-2, beat=1.0), pose(kneel=0.4, light=0.8, sword=0.22), pose(kneel=0.8, light=0.6, sword=0.25), pose(kneel=1.0, light=0.45, sword=0.25, head=2),
              pose(kneel=1.0, light=0.3, sword=0.25, head=3), pose(kneel=1.0, light=0.15, sword=0.25, head=4, lean=4), pose(fall=1.0, light=0.0), pose(fall=1.0, light=0.0)],
    "rest": [pose(kneel=1.0, sword=0.25, head=1.5, beat=b) for b in (0.2, 0.5, 0.3, 0.5)],
    "scratch": [pose(head=-1.5), pose(head=1.5), pose(head=-1.5), pose()],
    "stretch": [pose(), pose(sword=-0.3, lean=-1), pose(sword=-0.45, lean=-1.5, beat=1.0), pose()],
}


def _limb(cv, a, b, r1, r2, tones, seam=None):
    shape = capsule(a[0], a[1], b[0], b[1], r1, r2)
    cv.paint(shape, tones, seam=seam, only=cv.body if seam else None)


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 58 + p["bx"]
    fall = p["fall"]
    cv.shadow(cx + 2, 18 + fall * 10, alpha=75)
    light = p["light"]
    glow = HEART[1] if light > 0.5 else HEART[2] if light > 0.2 else HEART[4]
    if fall >= 1.0:
        cv.paint(union(capsule(cx - 22, G - 4, cx + 6, G - 5, 5, 6.5), ellipse(cx + 12, G - 5, 5.5, 4.5)), PLATE)
        cv.paint(capsule(cx + 12, G - 8, cx + 22, G - 10, 1.6, 1.0), CREST)
        cv.paint(polygon([(cx - 30, G - 1), (cx + 30, G - 2), (cx + 32, G - 1), (cx - 30, G)]), STEEL)
        cv.paint(ellipse(cx - 8, G - 8, 3, 2.5), [HEART[4]] * 5)
        cv.outline(OUT)
        return cv.image()
    kneel = p["kneel"] + fall
    lean = p["lean"] + fall * 12
    hip = (cx, G - 22 * S + p["by"] + kneel * 8)
    sh = (cx + 2 + lean, hip[1] - 16 * S + fall * 6)
    head = (sh[0] + 2 + p["head"] * 0.4, sh[1] - 8 + p["head"] * 0.6)
    sx, up = p["step"]
    # The ragged tabard's back hanging behind.
    cv.paint(polygon([(hip[0] - 6, hip[1] - 4), (hip[0] + 2, hip[1] - 4), (hip[0] - 2, hip[1] + 12), (hip[0] - 6 - p["cape"], hip[1] + 14), (hip[0] - 9 - p["cape"] * 1.5, hip[1] + 10)]), CLOTH)

    def leg(far, s, lift):
        tones = FAR if far else PLATE
        h = (hip[0] + (-2 if far else 2), hip[1])
        if kneel > 0.5:
            knee = (h[0] + (7 if not far else -3), G - 3)
            foot = (h[0] - (6 if not far else 9), G - 1.5)
        else:
            foot = (h[0] + s + 1, G - 1 - lift)
            knee = K.ik(h, foot, 10, 10, -1)
        _limb(cv, h, knee, 3.6, 3.0, tones, seam=None if far else tones[4])
        cv.paint(ellipse(knee[0] + 0.5, knee[1], 3, 2.8), TRIM if not far else K.darker(TRIM, 0.7))
        _limb(cv, knee, foot, 3.0, 2.6, tones)
        cv.paint(capsule(foot[0] - 1, foot[1] - 1, foot[0] + 4, foot[1] - 0.5, 2, 1.6), tones)
        cv.put(knee[0], knee[1] + 3, glow, glow=light > 0.3)

    leg(True, -sx, max(0, -up))
    # The sword: the grip in both hands, the blade at the swing's angle.
    ang = (p["sword"] - 0.1) * math.tau
    if p["cut"] == 3:
        ang = 0.0
    if kneel > 0.5 and fall < 0.5:
        ang = math.pi / 2 * 0.95
    grip = (sh[0] + 6 + math.cos(ang) * 4, sh[1] + 6 + math.sin(ang) * 4)
    if p["cut"] == 3:
        grip = (sh[0] + 10, sh[1] + 4)
    if kneel > 0.5 and fall < 0.5:
        grip = (sh[0] + 8, hip[1] - 2)
    L = min(32, (K.GROUND - 1 - grip[1]) / max(0.2, math.sin(ang))) if math.sin(ang) > 0.2 else 32
    tip = (grip[0] + math.cos(ang) * L, grip[1] + math.sin(ang) * L)
    pommel = (grip[0] - math.cos(ang) * 6, grip[1] - math.sin(ang) * 6)
    blade = polygon([(grip[0] - math.sin(ang) * 2, grip[1] + math.cos(ang) * 2), (tip[0], tip[1]), (grip[0] + math.sin(ang) * 2, grip[1] - math.cos(ang) * 2)], nx=-0.3, ny=-0.4)
    cv.paint(blade, STEEL)
    cv.line(grip, (K.lerp(grip[0], tip[0], 0.85), K.lerp(grip[1], tip[1], 0.85)), STEEL[3])
    cv.paint(capsule(grip[0] - math.sin(ang) * 5, grip[1] + math.cos(ang) * 5, grip[0] + math.sin(ang) * 5, grip[1] - math.cos(ang) * 5, 1.4, 1.4), TRIM)
    cv.paint(capsule(grip[0], grip[1], pommel[0], pommel[1], 1.2, 1.2), CLOTH)
    cv.paint(ellipse(pommel[0], pommel[1], 2, 2), TRIM)
    # Far arm on the grip.
    fs = (sh[0] - 4, sh[1] + 2)
    fe = K.ik(fs, grip, 8, 8, 1)
    _limb(cv, fs, fe, 3.2, 2.8, FAR)
    _limb(cv, fe, grip, 2.8, 2.6, FAR)
    # The body: plate cuirass with the heart behind its grille.
    body = union(ellipse(hip[0], hip[1] - 3, 7, 5), capsule(hip[0], hip[1] - 4, sh[0], sh[1] + 3, 6.5, 8), ellipse(sh[0], sh[1] + 2, 9.5, 5.5))
    cv.paint(body, PLATE)
    cv.body = body[0].copy()
    cv.line((sh[0] - 6, sh[1] + 9), (sh[0] + 6, sh[1] + 9.5), PLATE[4])
    cv.line((hip[0] - 6, hip[1] - 5), (hip[0] + 6, hip[1] - 4.5), TRIM[2])
    hc = (sh[0] + 1, sh[1] + 4)
    b = p["beat"] + p["flare"]
    cv.flat(ellipse(hc[0], hc[1], 3 + b * 0.8, 3 + b * 0.8)[0], glow, glow=light > 0.3)
    if light > 0.3:
        cv.flat(ellipse(hc[0] - 0.6, hc[1] - 0.6, 1.2 + b * 0.4, 1.2 + b * 0.4)[0], HEART[0], glow=True)
    for k in range(-2, 3):
        cv.line((hc[0] + k * 1.5, hc[1] - 4), (hc[0] + k * 1.5, hc[1] + 4), TRIM[3])
    # Joints leaking red light.
    for (x, y) in ((sh[0] - 7, sh[1] + 2), (sh[0] + 8, sh[1] + 2), (hip[0] - 6, hip[1] - 2), (hip[0] + 6, hip[1] - 2)):
        cv.put(x, y, glow, glow=light > 0.3)
    # The tabard's front, ragged.
    cv.paint(polygon([(hip[0] - 4, hip[1] - 3), (hip[0] + 5, hip[1] - 3), (hip[0] + 6 + p["cape"] * 0.5, hip[1] + 11), (hip[0] + 2, hip[1] + 9), (hip[0] - 1, hip[1] + 12),
                      (hip[0] - 4, hip[1] + 9)]), CLOTH)
    cv.paint(ellipse(hip[0] + 1, hip[1] + 3, 1.8, 1.6), [HEART[3]] * 5)
    # Pauldrons and the helm: a closed great helm, a slit, a red crest.
    cv.paint(ellipse(sh[0] - 6, sh[1] + 0.5, 4.5, 3.5), PLATE, seam=PLATE[4], only=cv.body)
    hm = union(ellipse(head[0], head[1], 5, 5.5), polygon([(head[0] - 5, head[1] + 2), (head[0] + 5.5, head[1] + 1), (head[0] + 4.5, head[1] + 5.5), (head[0] - 4, head[1] + 5.5)]))
    cv.paint(hm, PLATE)
    cv.line((head[0] - 1, head[1] + 0.5), (head[0] + 5, head[1]), C("100406"))
    if light > 0.3:
        cv.put(head[0] + 3, head[1] + 0.3, HEART[1], glow=True)
    cv.line((head[0], head[1] - 5), (head[0], head[1] + 5), TRIM[2])
    crest = [(head[0] - 1, head[1] - 5)]
    for k in range(1, 6):
        t = k / 5
        crest.append((head[0] - 1 - t * 10, head[1] - 6 + t * 7 + math.sin(t * 3 + p["cape"]) * 1.5))
    for j, (a, b_) in enumerate(zip(crest, crest[1:])):
        cv.paint(capsule(a[0], a[1], b_[0], b_[1], 2.2 - j * 0.3, 1.8 - j * 0.3), CREST)
    leg(False, sx, up)
    # Near arm on the grip, over the body.
    ns = (sh[0] + 4, sh[1] + 2)
    ne = K.ik(ns, (grip[0] + math.cos(ang) * 2, grip[1] + math.sin(ang) * 2), 8, 8, 1)
    _limb(cv, ns, ne, 3.4, 3.0, PLATE, seam=PLATE[4])
    _limb(cv, ne, (grip[0] + math.cos(ang) * 2, grip[1] + math.sin(ang) * 2), 3.0, 2.8, PLATE)
    cv.paint(ellipse(ns[0], ns[1] - 0.5, 4.5, 3.5), PLATE)
    cv.paint(ellipse(ne[0], ne[1], 2.4, 2.2), TRIM)
    # The arcs of the combo.
    if p["cut"]:
        c0 = (sh[0] + 4, sh[1] + 6)
        a0, a1 = {1: (1.4, -1.2), 2: (-1.3, 1.1), 3: (-0.1, 0.1)}[p["cut"]]
        for k in range(72):
            a = a0 + (a1 - a0) * k / 71
            for w in range(3):
                r = 34 - w
                if p["cut"] == 3:
                    x, y = c0[0] + 10 + k * 0.5, c0[1] - 2 + (w - 1)
                else:
                    x, y = c0[0] + math.cos(a) * r, c0[1] + math.sin(a) * r
                xi, yi = int(x), int(y)
                if 0 <= xi < K.F and 0 <= yi < K.F and cv.layer[yi, xi] < 0:
                    cv.put(x, y, [C("ffffff"), HEART[0], HEART[1]][w], glow=True)
    cv.outline(OUT)
    cv.halo(HEART[2], alpha=int(60 * light), reach=1)
    return cv.image()

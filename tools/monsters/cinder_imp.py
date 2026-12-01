"""The cinder imp: a small pot-bellied devil of charred red skin cracked
with glowing seams, curled horns, big pointed ears and a wide fanged grin.
It hovers on little leather wings that never stop beating, a tail ending in
a flame lashing behind. It draws back an arm while a fireball grows in its
palm, then hurls it; struck, it tumbles; it dies in a puff of ash, falling
to a smouldering heap.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
SKIN = ramp("d8604a", "b04034", "862c28", "5c1c1e", "3a1014")
FAR = K.darker(SKIN, 0.72)
WING = ramp("8a3a34", "6a2a28", "4e1e1e", "361416", "220c0e")
HORN = ramp("f0e0c8", "c8b090", "967c60", "6a5440", "44362a")
SEAM = C("ffb040")
FIRE = ramp("fffbe0", "ffe070", "ffa830", "f06a18", "b0300c")
EYE = C("fff070")
OUT = C("1c0808")
ASH = ramp("8a8480", "6a6460", "4c4644", "343030", "222020")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, flap=0.0, lean=0.0, arm=(6.0, 6.0), far_arm=(4.0, 7.0), ball=0.0, thrown=0.0, grin=0.5, eye=1.0,
             tumble=0.0, ash=0.0, heap=0.0, tail=0.0)
    p.update(kw)
    return p


def _hover(n, fast=False):
    return [pose(t=k / n, flap=math.sin(k / n * math.tau * (2 if fast else 1)), by=-math.sin(k / n * math.tau) * 1.5, lean=1.0 if fast else 0.0,
                 tail=math.sin(k / n * math.tau)) for k in range(n)]


ANIMS = {
    "idle": _hover(4),
    "walk": _hover(8, True),
    "windup": [pose(t=k / 6, flap=math.sin(k * 1.6), lean=-k * 0.4, arm=(-2 - k * 0.8, -3 - k * 0.8), ball=k / 5, grin=0.5 + k * 0.1) for k in range(6)],
    "lunge": [pose(t=0.1, flap=1, lean=2, arm=(12, -2), ball=1.0, thrown=0.1, grin=1.0), pose(t=0.3, flap=-1, lean=2.5, arm=(13, 4), thrown=0.4, grin=1.0),
              pose(t=0.5, flap=0.5, lean=1.5, arm=(10, 7), thrown=0.8, grin=0.8), pose(t=0.7, flap=-0.5, lean=0.8, arm=(8, 7), grin=0.6),
              pose(t=0.85, flap=0.6, arm=(7, 6)), pose(t=1.0)],
    "hurt": [pose(tumble=0.35, bx=-3, by=-1, eye=0.0, grin=0.0), pose(tumble=0.15, bx=-2, eye=0.0, grin=0.2), pose(tumble=0.05, bx=-1)],
    "death": [pose(tumble=0.4, eye=0.0, grin=0.0), pose(tumble=0.7, by=4, eye=0.0, grin=0.0), pose(tumble=1.0, by=9, eye=0.0, ash=0.3),
              pose(tumble=1.0, by=14, eye=0.0, ash=0.6), pose(heap=0.6, ash=0.8), pose(heap=1.0, ash=1.0), pose(heap=1.0, ash=1.0, t=0.5), pose(heap=1.0, ash=1.0, t=0.9)],
    "rest": [pose(t=k / 4, by=8, flap=-0.8, eye=0.5) for k in range(4)],
    "scratch": [pose(arm=(2, -8), grin=0.8), pose(arm=(3, -7)), pose(arm=(2, -8), grin=0.8), pose()],
    "stretch": [pose(), pose(flap=1.2, arm=(4, -10), far_arm=(-4, -9)), pose(flap=1.4, arm=(5, -11), far_arm=(-5, -10), grin=1.0), pose(flap=0.4)],
}


def _wing(cv, root, flap, far):
    tones = K.darker(WING, 0.75) if far else WING
    ang = math.radians((-150 if far else -30) + (1 if far else -1) * flap * 35)
    tip = (root[0] + math.cos(ang) * 12, root[1] + math.sin(ang) * 12)
    mid = (root[0] + math.cos(ang + (0.9 if not far else -0.9)) * 9, root[1] + math.sin(ang + (0.9 if not far else -0.9)) * 9)
    low = (root[0] + (-2 if far else 2), root[1] + 6)
    cv.paint(polygon([root, tip, (K.lerp(tip[0], mid[0], 0.6), K.lerp(tip[1], mid[1], 0.6) + 1.5), mid, (K.lerp(mid[0], low[0], 0.5), K.lerp(mid[1], low[1], 0.5) + 1), low]), tones, bands=(0.7, 0.4, 0.05, -0.4))
    cv.line(root, tip, HORN[3] if not far else HORN[4])


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    if p["heap"] > 0:
        # A smouldering heap of ash and two horns.
        cv.shadow(46, 10, alpha=60)
        h = p["heap"]
        heap = ellipse(46, G - 3 * h, 9, 4 * h + 0.5)
        cv.paint(heap, ASH)
        for (dx, dy) in ((-3, -2), (2, -1), (5, -3)):
            if (p["t"] * 10 + dx) % 3 < 1.5:
                cv.put(46 + dx, G - 3 * h + dy, FIRE[3], glow=True)
        for dx in (-4, 3):
            cv.paint(polygon([(46 + dx, G - 4), (46 + dx + 3, G - 9), (46 + dx + 2, G - 4)]), HORN)
        cv.outline(OUT)
        return cv.image()
    tumble = p["tumble"]
    cx = 44 + p["bx"] - tumble * 3
    cy = G - 30 + p["by"] + tumble * 3
    cv.shadow(cx + 1, 9, alpha=45)
    # Struck or dying, it is thrown back: leaning away, wings folded.
    lean = p["lean"] - tumble * 4
    if tumble > 0:
        p = dict(p, flap=-1.2 * tumble, arm=(-3, -6 * tumble), far_arm=(-5, -5 * tumble))
    sh = (cx + 2 + lean, cy - 5)
    _wing(cv, (sh[0] - 4, sh[1]), p["flap"], True)
    # The tail lashing behind, its flame tip.
    tail = [(cx - 4, cy + 5)]
    for k in range(1, 6):
        t = k / 5
        tail.append((cx - 4 - t * 10, cy + 5 + math.sin(t * 3 + p["tail"] * 2) * 3 - t * 5))
    for j in range(len(tail) - 1):
        cv.paint(capsule(tail[j][0], tail[j][1], tail[j + 1][0], tail[j + 1][1], 1.4 - j * 0.15, 1.2 - j * 0.15), FAR)
    tx, ty = tail[-1]
    for k, (dx, dy, c) in enumerate(((0, 0, 2), (-1, -1, 1), (0, -2, 1), (-1, -3, 0), (1, -1, 2), (0, 1, 3))):
        cv.put(tx + dx, ty + dy, FIRE[c], glow=True)
    # Far arm and leg.
    far_s = (sh[0] - 3, sh[1] + 1)
    fh = (far_s[0] + p["far_arm"][0], far_s[1] + p["far_arm"][1])
    cv.paint(capsule(far_s[0], far_s[1], fh[0], fh[1], 1.6, 1.2), FAR)
    cv.paint(union(capsule(cx - 2, cy + 6, cx - 3, cy + 12, 1.8, 1.4), capsule(cx - 3, cy + 12, cx - 1, cy + 14, 1.3, 1.0)), FAR)
    # The body: a round belly, narrow chest, cracked with glowing seams.
    body = union(ellipse(cx, cy + 3, 6, 6.5), ellipse(sh[0] - 1, sh[1] + 1, 5, 4))
    cv.paint(body, SKIN)
    cv.body = body[0].copy()
    for (a, b) in (((cx - 3, cy), (cx - 1, cy + 4)), ((cx + 2, cy + 2), (cx + 4, cy + 5)), ((cx - 1, cy + 5), (cx + 1, cy + 8))):
        cv.line(a, b, SEAM, glow=True)
    # Near leg, hanging with a clawed foot.
    cv.paint(union(capsule(cx + 2, cy + 7, cx + 2, cy + 13, 2.0, 1.5), capsule(cx + 2, cy + 13, cx + 4, cy + 15, 1.4, 1.0)), SKIN, seam=SKIN[4], only=cv.body)
    # The head: big ears, curled horns, a wide grin, yellow eyes.
    head = (sh[0] + 4 + lean * 0.5, sh[1] - 6)
    for dx, flip_ in ((-5, -1), (4, 1)):
        cv.paint(polygon([(head[0] + dx * 0.6, head[1] - 1), (head[0] + dx * 1.7, head[1] - 4 + flip_ * 0), (head[0] + dx * 0.5, head[1] + 2)], nx=-0.3 * flip_), SKIN if dx > 0 else FAR)
    cv.paint(union(ellipse(head[0], head[1], 5.5, 5), ellipse(head[0] + 3, head[1] + 2, 3, 2.5)), SKIN, seam=SKIN[4], only=cv.body)
    for dx, lean_h in ((-2.5, -1), (1.5, 1)):
        base = (head[0] + dx, head[1] - 4)
        tip = (base[0] + lean_h * 2 - 2, base[1] - 5)
        cv.paint(polygon([(base[0] - 1.4, base[1] + 1), tip, (base[0] + 1.4, base[1] + 1)]), HORN)
        cv.put(tip[0] - 1, tip[1] + 1, HORN[0])
    if p["eye"] > 0.3:
        for dx in (1, 4):
            cv.put(head[0] + dx, head[1] - 1, EYE, glow=True)
            cv.put(head[0] + dx, head[1], FIRE[2], glow=True)
    else:
        for dx in (1, 4):
            cv.line((head[0] + dx - 1, head[1] - 1), (head[0] + dx + 1, head[1]), SKIN[4])
    g = p["grin"]
    cv.line((head[0] + 0.5, head[1] + 2.5), (head[0] + 6, head[1] + 2 - g), C("2a0808"))
    if g > 0.3:
        cv.line((head[0] + 1, head[1] + 3.5), (head[0] + 5.5, head[1] + 3 - g * 0.5), C("2a0808"))
        for k in range(3):
            cv.put(head[0] + 1.5 + k * 1.8, head[1] + 2.5 - g * 0.3 * k / 2, C("f4ecdc"))
    _wing(cv, (sh[0] - 1, sh[1]), p["flap"], False)
    # The near arm and the fireball it conjures.
    s = (sh[0] + 1, sh[1] + 1)
    hand = (s[0] + p["arm"][0], s[1] + p["arm"][1])
    elbow = K.ik(s, hand, 4.5, 4.5, 1 if p["arm"][0] >= 0 else -1)
    cv.paint(union(capsule(s[0], s[1], elbow[0], elbow[1], 1.8, 1.4), capsule(elbow[0], elbow[1], hand[0], hand[1], 1.4, 1.2)), SKIN, seam=SKIN[4], only=cv.body)
    for k in (-1, 0, 1):
        cv.put(hand[0] + 1, hand[1] + k * 0.8, SKIN[1])
    ball = p["ball"]
    if ball > 0 and not p["thrown"]:
        r = 1.5 + ball * 2.5
        cv.flat(ellipse(hand[0], hand[1] - r, r, r)[0], FIRE[2], glow=True)
        cv.flat(ellipse(hand[0] - r * 0.25, hand[1] - r * 1.2, r * 0.6, r * 0.6)[0], FIRE[0], glow=True)
    if p["thrown"]:
        bx = hand[0] + 4 + p["thrown"] * 30
        by = hand[1] - 2
        cv.flat(ellipse(bx, by, 4, 3.5)[0], FIRE[2], glow=True)
        cv.flat(ellipse(bx + 0.5, by - 0.5, 2.2, 2)[0], FIRE[0], glow=True)
        for k in range(5):
            cv.put(bx - 5 - k * 2, by + math.sin(k) * 1.5, FIRE[min(k + 1, 4)], glow=True)
    if p["ash"] > 0:
        for k in range(8):
            a = k * 0.9
            d = p["ash"] * 10
            cv.put(cx + math.cos(a) * d, cy + math.sin(a) * d * 0.6 - p["ash"] * 6, ASH[k % 3])
    cv.outline(OUT)
    cv.halo(FIRE[2], alpha=70, reach=1)
    return cv.image()

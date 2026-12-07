"""The frost troll: a huge, stooped troll, long-armed and pot-bellied, its
hide a pale blue-grey crusted with frost on the shoulders and knuckles, a
shaggy white mane running down its back, a heavy brow over small eyes,
tusks jutting from an underbite, a loincloth of hide, and a club that is a
single jagged block of ice. It heaves the club over its head and brings it
down in a burst of ice shards; struck, it grunts and sways; it dies
toppling forward onto its face, the club shattering.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 128
S = 1.32
HIDE = ramp("c4d0dc", "9aaabc", "74869a", "52627a", "364256")
FAR = K.darker(HIDE, 0.74)
MANE = ramp("ffffff", "e4eaf0", "c0ccd8", "92a0b0", "687484")
FROST = ramp("ffffff", "e0f4ff", "b0e0ff", "7ab8e8", "4a88c0")
ICE = ramp("f0fcff", "c8ecff", "90d0f4", "5aa8dc", "3478b0")
HIDE_CLOTH = ramp("a88a64", "86684a", "644c34", "463422", "2c2014")
TUSK = ramp("fffaf0", "ece0c8", "c8b898", "9a8a6c", "6a5e48")
EYE = C("ffe060")
OUT = C("10141c")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=0.0, step=(0.0, 0.0), club=0.0, smash=0.0, shards=0.0, sway=0.0, fall=0.0, mouth=0.3, eye=1.0, head=0.0, breath=0.0)
    p.update(kw)
    return p


def _lumber():
    out = []
    for i in range(8):
        a = i / 8 * math.tau
        out.append(pose(by=-max(0, math.sin(a)) * 1.6, lean=2 + math.sin(a) * 0.8, step=(math.sin(a) * 6, max(0, math.cos(a)) * 3), head=math.sin(a) * 0.6, breath=(i % 4 == 0)))
    return out


ANIMS = {
    "idle": [pose(), pose(by=0.6, breath=1), pose(by=1, head=0.5), pose(by=0.6)],
    "walk": _lumber(),
    "windup": [pose(club=k / 5 * 0.7, lean=-k * 0.6, mouth=0.3 + k * 0.12) for k in range(6)],
    "lunge": [pose(club=1.0, smash=0.3, mouth=1.0), pose(smash=0.7, lean=4, bx=2, mouth=1.0), pose(smash=1.0, lean=6, bx=3, shards=0.5, mouth=0.8),
              pose(smash=1.0, lean=6, bx=3, shards=1.0, mouth=0.6), pose(smash=0.5, lean=3, bx=2), pose(lean=2)],
    "hurt": [pose(sway=1.0, bx=-3, lean=-2, mouth=1.0, eye=0.0), pose(sway=0.5, bx=-2, lean=-1, mouth=0.6), pose(sway=0.1, bx=-1)],
    "death": [pose(sway=1.0, lean=-2, mouth=1.0, eye=0.0), pose(lean=2, mouth=0.8, eye=0.0), pose(fall=0.2, eye=0.0), pose(fall=0.4, eye=0.0), pose(fall=0.65, eye=0.0),
              pose(fall=0.9, eye=0.0), pose(fall=1.0, eye=0.0), pose(fall=1.0, eye=0.0)],
    "rest": [pose(by=3, lean=4, head=2, eye=0.3) for _ in range(4)],
    "scratch": [pose(head=1.5, mouth=0.6), pose(head=-1), pose(head=1.5, mouth=0.6), pose()],
    "stretch": [pose(), pose(club=0.5, mouth=0.8), pose(club=0.65, lean=-1.5, mouth=1.0), pose()],
}


def _club(cv, grip, ang, tones=ICE):
    """A long, rough slab of ice, narrow at the grip and widening, its
    edges broken into jagged teeth."""
    length = 30
    end = (grip[0] + math.cos(ang) * length, grip[1] + math.sin(ang) * length)
    px, py = -math.sin(ang), math.cos(ang)
    left, right = [], []
    for k in range(9):
        t = k / 8
        w = 1.6 + t * 3.8 + (1.2 if k % 2 else 0) * (t > 0.3)
        x, y = grip[0] + (end[0] - grip[0]) * t, grip[1] + (end[1] - grip[1]) * t
        left.append((x + px * w, y + py * w))
        right.append((x - px * (w - (0.8 if k % 2 else 0)), y - py * (w - (0.8 if k % 2 else 0))))
    tip = (end[0] + math.cos(ang) * 3, end[1] + math.sin(ang) * 3)
    cv.paint(polygon(left + [tip] + right[::-1], nx=-0.4, ny=-0.4), tones, bands=(0.8, 0.45, 0.05, -0.4))
    cv.line(grip, (K.lerp(grip[0], end[0], 0.8), K.lerp(grip[1], end[1], 0.8)), tones[0])
    for t in (0.45, 0.7, 0.9):
        x, y = grip[0] + (end[0] - grip[0]) * t, grip[1] + (end[1] - grip[1]) * t
        cv.line((x + px * 3, y + py * 3), (x - px * 1, y - py * 1), tones[3])
    return end


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 58 + p["bx"]
    fall = p["fall"]
    cv.shadow(cx + 3, 26 + fall * 10, alpha=75)
    if fall >= 1.0:
        body = union(capsule(cx - 24, G - 5, cx + 4, G - 6, 6, 9), ellipse(cx + 14, G - 6, 7, 5.5))
        cv.paint(body, HIDE)
        cv.paint(union(capsule(cx - 22, G - 11, cx + 6, G - 13, 3, 4)), MANE)
        cv.paint(capsule(cx + 18, G - 3, cx + 34, G - 2, 3, 2.6), FAR)
        for k in range(7):
            x = cx + 30 + (k % 4) * 4 - 2
            y = G - 3 - (k // 4) * 3
            cv.paint(polygon([(x, y - 2), (x + 3, y), (x, y + 1.5), (x - 2, y)]), ICE)
        cv.outline(OUT)
        return cv.image()
    lean = p["lean"] + fall * 14 + math.sin(p["sway"] * 3) * p["sway"] * 2
    drop = fall * 18
    hip = (cx - 2, G - 28 * S * 0.8 + p["by"] + drop * 0.5)
    sh = (cx + 4 + lean, hip[1] - 20 * S * 0.8 + drop)
    head = (sh[0] + 9 + p["head"] * 0.5 + fall * 3, sh[1] + 1 + p["head"] * 0.4 + fall * 2)
    sx, up = p["step"]
    club_k, smash = p["club"], p["smash"]
    if smash > 0:
        grip = (sh[0] + 6 + smash * 10, K.lerp(sh[1] - 12, sh[1] + 8, smash))
        ang = math.radians(K.lerp(-110, 60, smash))
    else:
        grip = (K.lerp(sh[0] + 10, sh[0] + 2, club_k), K.lerp(sh[1] + 20, sh[1] - 12, club_k))
        ang = math.radians(K.lerp(60, -110, club_k))
    # Far leg and arm (resting on nothing: knuckles near the ground).
    ff = (hip[0] - 4 - sx, G - 1)
    knee = K.ik((hip[0] - 3, hip[1]), ff, 11, 11, -1)
    cv.paint(union(capsule(hip[0] - 3, hip[1], knee[0], knee[1], 5, 4), capsule(knee[0], knee[1], ff[0], ff[1] - 2, 4, 3.4)), FAR)
    cv.paint(ellipse(ff[0] + 2, ff[1] - 1.5, 4.5, 2.4), FAR)
    fs = (sh[0] - 7, sh[1] + 2)
    fh = (sh[0] - 8, G - 16 + drop * 0.3)
    fe = K.ik(fs, fh, 12, 12, 1)
    cv.paint(union(capsule(fs[0], fs[1], fe[0], fe[1], 4.2, 3.6), capsule(fe[0], fe[1], fh[0], fh[1], 3.6, 3.2)), FAR)
    cv.paint(ellipse(fh[0], fh[1], 4, 3.5), FAR)
    # The body: a hunched back, pot belly, loincloth.
    body = union(ellipse(hip[0], hip[1] - 4, 11, 10), ellipse(sh[0] - 3, sh[1] + 5, 12, 10), ellipse(hip[0] + 4, hip[1] - 2, 10, 9))
    cv.paint(body, HIDE)
    cv.body = body[0].copy()
    cv.paint(polygon([(hip[0] - 8, hip[1] + 2), (hip[0] + 10, hip[1] + 2), (hip[0] + 8, hip[1] + 12), (hip[0] + 2, hip[1] + 10), (hip[0] - 5, hip[1] + 12)], ny=-0.2), HIDE_CLOTH)
    cv.line((hip[0] - 9, hip[1] + 2), (hip[0] + 11, hip[1] + 2), HIDE_CLOTH[4])
    # The mane down its back, and frost on the shoulders.
    mane = []
    for k in range(7):
        t = k / 6
        x = K.lerp(sh[0] - 4, hip[0] - 9, t)
        y = K.lerp(sh[1] - 4, hip[1] - 4, t)
        mane.append(ellipse(x - 2, y, 4.5 - t, 4 - t * 0.5, tufts=(math.pi * 0.6, math.pi * 1.4, 4, 0.3)))
    cv.paint(union(*mane), MANE)
    for k in range(8):
        cv.put(sh[0] - 6 + k * 2, sh[1] - 2 + abs(k - 3.5) * 0.6, FROST[k % 3])
    # The head jutting forward: heavy brow, small eyes, tusks, mane over it.
    hd = union(ellipse(head[0], head[1], 6.5, 6), ellipse(head[0] + 4, head[1] + 3, 4.5, 3.6))
    cv.paint(hd, HIDE, seam=HIDE[4], only=cv.body)
    cv.paint(ellipse(head[0] - 1, head[1] - 4, 6, 3.5, tufts=(math.pi, math.pi * 2, 5, 0.3)), MANE)
    cv.line((head[0] + 1, head[1] - 1.5), (head[0] + 6, head[1] - 1), HIDE[4])
    if p["eye"] > 0.3:
        cv.put(head[0] + 3.5, head[1] - 0.5, EYE, glow=True)
    m = p["mouth"]
    cv.paint(polygon([(head[0] + 2, head[1] + 3), (head[0] + 8.5, head[1] + 2.5), (head[0] + 8, head[1] + 3.5 + m * 3), (head[0] + 3, head[1] + 4 + m * 2)]), [C("2a1418")] * 5)
    for dx in (3.5, 7):
        cv.paint(polygon([(head[0] + dx - 1, head[1] + 4 + m * 2), (head[0] + dx + 0.5, head[1] - 0.5), (head[0] + dx + 1, head[1] + 4 + m * 2)]), TUSK)
    if p["breath"]:
        for k in range(4):
            cv.put(head[0] + 11 + k * 2, head[1] + 2 - k * 0.5, FROST[1][:3] + (160 - k * 30,))
    # Near leg.
    nf = (hip[0] + 6 + sx, G - 1 - up)
    knee = K.ik((hip[0] + 4, hip[1] + 1), nf, 11, 11, -1)
    cv.paint(union(capsule(hip[0] + 4, hip[1] + 1, knee[0], knee[1], 5.4, 4.4), capsule(knee[0], knee[1], nf[0], nf[1] - 2, 4.4, 3.6)), HIDE, seam=HIDE[4], only=cv.body)
    cv.paint(ellipse(nf[0] + 2.5, nf[1] - 1.5, 5, 2.6), HIDE)
    # The near arm and its ice club.
    ns = (sh[0] + 2, sh[1] + 2)
    ne = K.ik(ns, grip, 11, 11, 1 if grip[1] > ns[1] - 4 else -1)
    _club(cv, grip, ang) if smash == 0 or True else None
    cv.paint(union(capsule(ns[0], ns[1], ne[0], ne[1], 4.6, 4), capsule(ne[0], ne[1], grip[0], grip[1], 4, 3.4)), HIDE, seam=HIDE[4], only=cv.body)
    cv.paint(ellipse(grip[0], grip[1], 4, 3.6), HIDE)
    for k in range(3):
        cv.put(grip[0] - 2 + k * 2, grip[1] - 3, FROST[1])
    # The burst of ice shards from the impact.
    if p["shards"] > 0:
        base = (grip[0] + math.cos(ang) * 18, G - 2)
        for k in range(9):
            a = math.radians(200 + k * 17)
            r = 6 + p["shards"] * 14 + (k % 3) * 2
            x, y = base[0] + math.cos(a) * r, base[1] + math.sin(a) * r * 0.8
            cv.paint(polygon([(x, y - 2.5), (x + 1.8, y), (x, y + 1.5), (x - 1.8, y)]), ICE)
    cv.outline(OUT)
    return cv.image()

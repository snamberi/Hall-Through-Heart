"""The ash wraith: a spirit of grey ash with no legs, its body thinning into
a curling trail of smoke; a cowl of smouldering cinders round a cracked
bone mask with two dark eye-holes; long skeletal hands; and in the hollow
of its chest a cold blue soul-fire that shows through the ash. Flakes drift
off it as it glides. It draws the soul-fire out into its hands and casts a
bolt of it; struck, the ash scatters and reforms; it dies collapsing into a
falling drift of ash, the blue fire guttering out last.
Seen as the world is, from the side and a little above.
"""
import math

import numpy as np
from PIL import Image

import monster_paint as P

SIZE = 96
G = P.GROUND
ASH = P.ramp("a8a2a4", "6e686e", "403c44")
COWL = P.ramp("5a4e50", "3a3236", "221c22")
BONE = P.ramp("f0e8d4", "c8bca0", "8a7e6a")
CINDER = P.H("ff8a30")
CINDER2 = P.H("ffc060")
SOUL = P.H("bff4ff")
SOUL2 = P.H("4ab8ff")
SOUL3 = P.H("2a6ad0")
FLAKE = P.H("8a8488")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, lean=0.0, hands=0.0, draw=0.0, shot=-1.0, eye=1.0, scatter=0.0, fall=0.0, sit=0.0)
    p.update(kw)
    return p


def _glide(n, lean=0.0):
    return [pose(t=k / n, by=-math.sin(k / n * math.tau) * 1.2, lean=lean) for k in range(n)]


ANIMS = {
    "idle": _glide(4),
    "walk": _glide(8, 2.0),
    "windup": [pose(t=k / 6, lean=-k * 0.3, hands=k / 5, draw=k / 5, by=-k * 0.3) for k in range(6)],
    "lunge": [pose(t=0.0, lean=2.5, hands=1.3, shot=0.1), pose(t=0.2, lean=2.0, hands=1.1, shot=0.35), pose(t=0.4, lean=1.0, hands=0.7, shot=0.6),
              pose(t=0.6, lean=0.5, hands=0.4, shot=0.85), pose(t=0.8, hands=0.2), pose(t=1.0)],
    "hurt": [pose(t=0.1, lean=-3, bx=-3, eye=0.0, scatter=1.0), pose(t=0.4, lean=-2, bx=-2, eye=0.0, scatter=0.5), pose(t=0.7, lean=-0.5, bx=-1)],
    "death": [pose(t=0.1, eye=0.0, scatter=0.3), pose(t=0.25, eye=0.0, fall=0.15, scatter=0.4), pose(t=0.4, eye=0.0, fall=0.3, scatter=0.5),
              pose(t=0.55, eye=0.0, fall=0.45), pose(t=0.7, eye=0.0, fall=0.6), pose(t=0.85, eye=0.0, fall=0.75), pose(t=0.95, eye=0.0, fall=0.9),
              pose(t=1.0, eye=0.0, fall=1.0)],
    "rest": [pose(t=k / 4, sit=1.0, eye=(0.0 if k in (2, 3) else 1.0)) for k in range(4)],
    "scratch": [pose(t=0.0, hands=0.4, lean=1), pose(t=0.25, hands=0.2), pose(t=0.5, hands=0.4, lean=1), pose(t=0.75)],
    "stretch": [pose(), pose(hands=0.7, by=-1), pose(hands=1.1, by=-2, draw=0.3), pose(hands=0.3)],
}


def _soul(pic, x, y, r):
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            d = math.hypot(dx, dy * 1.2)
            if d <= r:
                pic.glow(x + dx, y + dy, SOUL if d < r * 0.4 else SOUL2 if d < r * 0.8 else SOUL3)


def _heap(p):
    pic = P.Pic()
    k = p["fall"]
    w = 4 + k * 6
    pic.blob(46, G - 1.5, w, 1.5 + k * 1.2, ASH, bias=0.1)
    pic.blob(48, G - 2.5 - k * 0.5, 2.2, 1.6, BONE, sep=False)
    pic.px(48.5, G - 2.5, BONE.r[1])
    if k < 1.0:
        _soul(pic, 45, G - 4, 1.4 * (1 - k) + 0.4)
    # Ash still sifting down.
    for j in range(int(6 * (1 - k)) + 1):
        pic.glow(40 + j * 2.5, G - 8 - ((j * 7 + int(p["t"] * 10)) % 12), FLAKE)
    return pic.finish()


def draw(p):
    if p["fall"] >= 0.55:
        return _heap(p)
    pic = P.Pic()
    t = p["t"]
    lean = p["lean"]
    cx = 46 + p["bx"]
    fall = p["fall"]
    waist = G - 12 + p["by"] + p["sit"] * 5 + fall * 14
    top = waist - 16 + fall * 4
    pic.shadow(46 + p["bx"] * 0.5, 6, alpha=45)
    # Tattered strips of ash streaming back from it, and the smoke tail
    # curling away beneath.
    for k, (y0, ln, w) in enumerate(((top + 6, 9, 2.2), (top + 11, 10, 2.4), (waist - 1, 8, 2.0))):
        wv = math.sin(t * math.tau + k * 1.7)
        pts = [(cx - 2, y0), (cx - 2 - ln * 0.5, y0 + 2 + wv), (cx - 2 - ln, y0 + 1 - wv * 1.5)]
        pic.tube(pts, w, 0.8, ASH, bias=0.2, lo=2)
    pts = []
    for j in range(6):
        s_ = j / 5
        pts.append((cx - 1 - s_ * (6 + lean * 0.8) + math.sin(t * math.tau + s_ * 4) * 2 * s_, waist + s_ * 9 - s_ * s_ * 3))
    pic.tube(pts, 5.0, 1.0, ASH, bias=0.1)
    # Far arm.
    sh = (cx + 2 + lean * 0.5, top + 6)
    reach = p["hands"]
    far_hand = (sh[0] + 4 + reach * 3.5, sh[1] + 6 - reach * 6)
    pic.bone([(sh[0] - 1, sh[1]), (sh[0] + 2, sh[1] + 4.5 - reach * 2), far_hand], [1.6, 1.2, 1.0], P.far(BONE))
    # The ash body: a shroud broad at the shoulders, ragged at its back
    # edge, narrowing into the tail.
    L_ = lean * 0.5
    body = [(cx - 1.5, waist + 3), (cx - 3.5, waist - 3), (cx - 4.5 + L_, top + 8), (cx - 3.5 + L_, top + 5), (cx - 1 + L_, top + 3.5),
            (cx + 4 + L_, top + 4), (cx + 5.5 + L_, top + 8), (cx + 4 + L_ * 0.6, waist - 4), (cx + 1.5, waist + 1)]
    pic.form(body, ASH, bias=0.1)
    pic.crease([(cx - 0.5 + L_, top + 9), (cx + 0.5 + L_ * 0.6, waist - 2), (cx, waist + 2)], ASH, 1)
    # The hollow in the chest: a rent in the ash, two ribs across it, the
    # soul-fire burning behind them.
    chest = (cx + 2.5 + L_, top + 9)
    rent = [(chest[0] - 1.6, chest[1] - 2.8), (chest[0] + 1.6, chest[1] - 2.4), (chest[0] + 2.0, chest[1] + 1.4),
            (chest[0] + 0.2, chest[1] + 3.0), (chest[0] - 1.8, chest[1] + 1.2)]
    pic.form(rent, P.ramp("2a2230", "1c1620", "100c14"), sep=False, lo=1, hi=2)
    if fall < 0.3 and p["draw"] < 0.7:
        _soul(pic, chest[0], chest[1], 1.6 + math.sin(t * math.tau) * 0.3)
    for dy in (-1.2, 1.0):
        pic.line((chest[0] - 1.6, chest[1] + dy), (chest[0] + 1.8, chest[1] + dy - 0.4), BONE.r[2])
    # The cowl: a tall hood whose point droops back, ragged at its hem,
    # the bone mask looking out of its dark.
    hx, hy = cx + 2 + lean, top + 1
    cowl = [(hx - 6.5, hy + 3.5), (hx - 5.5, hy - 2.0), (hx - 7.5, hy - 6.5), (hx - 2.5, hy - 5.5), (hx + 1.5, hy - 5.0),
            (hx + 4.5, hy - 2.5), (hx + 5.2, hy + 1.5), (hx + 3.6, hy + 4.8), (hx + 0.5, hy + 5.6), (hx - 2.0, hy + 6.8),
            (hx - 3.5, hy + 5.0)]
    pic.form(cowl, COWL, bias=0.15)
    inner = [(hx - 0.2, hy - 2.6), (hx + 3.8, hy - 1.6), (hx + 4.4, hy + 1.8), (hx + 3.0, hy + 4.2), (hx + 0.4, hy + 3.8)]
    pic.form(inner, P.ramp("221c22", "150f15", "0a080a"), sep=False, lo=1, hi=2)
    mask = [(hx + 0.9, hy - 1.4), (hx + 3.4, hy - 1.2), (hx + 4.4, hy + 0.8), (hx + 3.8, hy + 3.4), (hx + 2.0, hy + 4.0), (hx + 0.8, hy + 2.0)]
    pic.form(mask, BONE, bias=0.3, lo=2)
    ex, ey = hx + 2, hy + 0.2
    for ox in (0, 2):
        pic.px(ex + ox, ey, COWL.r[0])
        pic.px(ex + ox, ey + 1, COWL.r[0])
        if p["eye"] > 0.5:
            pic.glow(ex + ox, ey, SOUL2)
    # A crack down the mask, and the slit of a mouth.
    pic.line((hx + 3.6, hy - 1.0), (hx + 3.0, hy + 1.6), BONE.r[1])
    pic.line((hx + 2.0, hy + 3.0), (hx + 3.6, hy + 2.8), BONE.r[1])
    # Cinders smouldering along the cowl's edge.
    for k, (dx, dy) in enumerate(((-7.0, -6.0), (-5.0, -5.4), (-2.5, -5.2), (1.0, -4.8), (3.6, -2.8), (-6.0, 2.5), (-2.5, 6.2))):
        if (k + int(t * 4)) % 3:
            pic.glow(hx + dx, hy + dy, CINDER if k % 2 else CINDER2)
    # Near arm: long skeletal fingers.
    hand = (sh[0] + 5 + reach * 3.5, sh[1] + 7 - reach * 6.5)
    pic.bone([sh, (sh[0] + 2.5, sh[1] + 5 - reach * 2), hand], [1.8, 1.3, 1.1], BONE)
    for k in range(3):
        a = 0.2 - reach * 0.8 + k * 0.35
        pic.line(hand, (hand[0] + math.cos(a) * 3.2, hand[1] + math.sin(a) * 3.2), BONE.r[2], False)
    if p["draw"] > 0 and p["shot"] < 0:
        _soul(pic, hand[0] + 2, hand[1] - 1, 1.0 + p["draw"] * 1.8)
        # The thread of soul-fire drawn out of its chest.
        for k in range(4):
            q = P.lerp2(chest, (hand[0] + 2, hand[1] - 1), (k + 1) / 5)
            if p["draw"] > k / 5:
                pic.glow(q[0], q[1], SOUL2)
    if p["shot"] >= 0:
        x = cx + 12 + p["shot"] * 30
        y = top + 7
        if x + 3 < P.F - 2:
            _soul(pic, x, y, 2.2)
            for k in range(5):
                pic.glow(x - 4 - k * 2, y + math.sin(k * 1.9) * 1.2, SOUL3 if k % 2 else SOUL2)
    # Flakes of ash drifting off it.
    for k in range(4):
        life = (t + k / 4) % 1.0
        pic.glow(cx - 4 - k * 2 - life * 3, top + 4 + k * 4 - life * 6, FLAKE)
    img = pic.finish()
    if p["scatter"]:
        a = np.array(img)
        rng = np.random.default_rng(5)
        gone = (rng.random(a.shape[:2]) < p["scatter"] * 0.35) & (a[..., 3] > 0)
        moved = np.zeros_like(a)
        ys, xs = np.nonzero(gone)
        nx = np.clip(xs - 2 - (rng.random(len(xs)) * 4).astype(int), 0, a.shape[1] - 1)
        moved[ys, nx] = a[ys, xs]
        a[gone] = 0
        keep = moved[..., 3] > 0
        a[keep & (a[..., 3] == 0)] = moved[keep & (a[..., 3] == 0)]
        img = Image.fromarray(a, "RGBA")
    return img

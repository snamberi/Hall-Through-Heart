"""The ghost: a hooded spirit of pale cold light drifting a little off the
ground. Its robe hangs from narrow shoulders and frays below into long
tatters that stream back as it moves. Under the hood there is no face,
only a hollow with two cold eyes; thin grey-blue arms end in long fingers.
It draws its hands together round a cold light, mouth opening, and casts
it as a bolt; struck, it flickers; it comes apart into rising wisps when
it dies. Seen as the world is, from the side and a little above.
"""
import math

import numpy as np
from PIL import Image

import monster_paint as P

SIZE = 96
G = P.GROUND
ROBE = P.ramp("eef4ff", "b4c4e4", "7486b4")
INNER = P.ramp("8a9ac8", "5a6896", "343e66")
HAND = P.ramp("dce4f4", "a4b0cc", "6e7a9a")
HOLLOW = P.H("1a1e34")
EYE = P.H("c8f4ff")
EYE2 = P.H("6ad0ff")
BOLT = P.H("e8fcff")
BOLT2 = P.H("8ad8ff")
FADE = P.ramp("a6bce4", "7088c0", "40508a")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, lean=0.0, hands=0.0, orb=0.0, shot=-1.0, mouth=0.0, eye=1.0, fade=0.0, flick=0.0, sit=0.0, rise=0.0)
    p.update(kw)
    return p


def _drift(n, lean=0.0):
    return [pose(t=k / n, by=-math.sin(k / n * math.tau) * 1.5, lean=lean) for k in range(n)]


ANIMS = {
    "idle": _drift(4),
    "walk": _drift(8, 2.0),
    "windup": [pose(t=k / 6, lean=-k * 0.4, hands=k / 5, orb=k / 5, mouth=k / 5, by=-k * 0.4) for k in range(6)],
    "lunge": [pose(t=0.0, lean=2.5, hands=1.4, shot=0.1, mouth=1), pose(t=0.2, lean=2.0, hands=1.2, shot=0.35, mouth=0.8),
              pose(t=0.4, lean=1.0, hands=0.8, shot=0.6, mouth=0.4), pose(t=0.6, lean=0.5, hands=0.4, shot=0.85), pose(t=0.8, hands=0.2),
              pose(t=1.0)],
    "hurt": [pose(t=0.1, lean=-3, bx=-3, eye=0.0, flick=1.0), pose(t=0.4, lean=-2, bx=-2, eye=0.0, flick=0.5), pose(t=0.7, lean=-0.5, bx=-1)],
    "death": [pose(t=0.1, lean=-2, eye=0.0, mouth=1), pose(t=0.25, lean=-1, eye=0.0, mouth=1, fade=0.15, rise=1), pose(t=0.4, eye=0.0, fade=0.3, rise=2),
              pose(t=0.55, eye=0.0, fade=0.45, rise=3), pose(t=0.7, eye=0.0, fade=0.6, rise=4), pose(t=0.85, eye=0.0, fade=0.75, rise=5),
              pose(t=0.95, eye=0.0, fade=0.9, rise=6), pose(t=1.0, eye=0.0, fade=1.0, rise=7)],
    "rest": [pose(t=k / 4, sit=1.0, eye=(0.0 if k in (2, 3) else 1.0)) for k in range(4)],
    "scratch": [pose(t=0.0, hands=0.5, lean=1), pose(t=0.25, hands=0.2), pose(t=0.5, hands=0.5, lean=1), pose(t=0.75)],
    "stretch": [pose(), pose(hands=0.8, by=-1), pose(hands=1.2, by=-2, mouth=0.6), pose(hands=0.3)],
}


def draw(p):
    pic = P.Pic()
    t = p["t"]
    lean = p["lean"]
    cx = 46 + p["bx"]
    hem = G - 7 + p["by"] + p["sit"] * 4 - p["rise"]
    top = hem - 22 + p["sit"] * 2
    pic.shadow(46 + p["bx"] * 0.5, 6, alpha=int(45 * (1 - p["fade"])))
    # Tatters streaming back from the hem.
    for k, (x0, ln) in enumerate(((-5, 9), (-1.5, 7), (2, 5))):
        pts = []
        for j in range(4):
            s = j / 3
            sw = math.sin(t * math.tau + k * 1.3 + s * 2.5) * 1.6 * s
            pts.append((cx + x0 - s * ln * (0.8 + lean * 0.08) - lean * s, hem - 1 + s * 3 + sw))
        pic.tube(pts, 3.0, 0.8, FADE if k else P.far(FADE), bias=0.1)
    # Far arm behind the robe.
    sh = (cx + 1.5 + lean * 0.5, top + 8)
    reach = p["hands"]
    far_hand = (sh[0] + 5 + reach * 3, sh[1] + 5 - reach * 5)
    pic.bone([(sh[0] - 1, sh[1]), (sh[0] + 2.5, sh[1] + 4 - reach * 2), far_hand], [1.8, 1.4, 1.2], P.far(HAND))
    # The robe: narrow at the shoulders, flaring out to a ragged hem.
    sw = math.sin(t * math.tau) * 0.8
    body = [(cx - 3.5 + lean * 0.6, top + 4), (cx + 4.5 + lean * 0.6, top + 4), (cx + 7 + lean * 0.3, top + 12), (cx + 8 + sw, hem - 2),
            (cx + 5.5, hem + 1.5), (cx + 3.5, hem - 1.5), (cx + 1, hem + 2), (cx - 1.5, hem - 1), (cx - 4.5 + sw, hem + 1.5),
            (cx - 6, hem - 2), (cx - 9 + sw, hem), (cx - 7.5, hem - 6), (cx - 5.5, top + 11)]
    pic.form(body, ROBE, bias=0.15)
    # The lower robe thins into cold blue, fading out at the hem.
    low = [(cx - 8.5 + sw, hem - 4.5), (cx + 7.6 + sw * 0.5, hem - 5.5), (cx + 8 + sw, hem - 2), (cx + 5.5, hem + 1.5), (cx + 3.5, hem - 1.5),
           (cx + 1, hem + 2), (cx - 1.5, hem - 1), (cx - 4.5 + sw, hem + 1.5), (cx - 6, hem - 2), (cx - 9 + sw, hem)]
    pic.form(low, FADE, sep=False, bias=0.2)
    # Long fold lines down the robe.
    for x0 in (-3.0, 0.5, 3.5):
        pic.crease([(cx + x0 * 0.6 + lean * 0.5, top + 8), (cx + x0, (top + hem) / 2 + 1), (cx + x0 * 1.3, hem - 2)], ROBE, 1)
    # The hood, deep and peaked, its hollow and the eyes in the dark.
    hx, hy = cx + 1.5 + lean, top + 2.5
    hood = [(hx - 5.5, hy + 4.5), (hx - 6.0, hy - 1.0), (hx - 3.5, hy - 5.0), (hx - 8.5, hy - 8.0), (hx + 1.0, hy - 6.0), (hx + 5.0, hy - 3.0),
            (hx + 6.0, hy + 2.0), (hx + 4.0, hy + 5.5)]
    pic.form(hood, ROBE, bias=0.1)
    pic.form([(hx - 0.2, hy - 2.8), (hx + 3.8, hy - 2.6), (hx + 5.2, hy + 1.5), (hx + 3.6, hy + 4.8), (hx + 0.2, hy + 4.0), (hx - 1.0, hy + 0.5)],
             P.mono("1a1e34"), sep=False, lo=1, hi=1)
    ex, ey = hx + 1.6, hy - 0.4
    if p["eye"] > 0.5:
        for dx in (0, 2.6):
            pic.glow(ex + dx, ey, EYE)
            pic.glow(ex + dx, ey + 1, EYE2)
    else:
        pic.line((ex - 0.5, ey + 0.5), (ex + 0.5, ey + 0.5), INNER.r[3])
        pic.line((ex + 2.1, ey + 0.5), (ex + 3.1, ey + 0.5), INNER.r[3])
    # A wailing mouth, a dark oval, wider as it casts.
    m = 1 + int(p["mouth"] * 2)
    for k in range(m):
        pic.px(ex + 1.3, ey + 2.4 + k, INNER.r[3] if k in (0, m - 1) else INNER.r[1])
    # Wisps of cold light drifting off it.
    for k in range(3):
        a = t * math.tau + k * 2.1
        pic.glow(cx - 6 + k * 5 + math.cos(a) * 1.5, top - 1 - k * 1.5 + math.sin(a) * 2, EYE2 if k % 2 else EYE)
    # Near arm with long fingers.
    hand = (sh[0] + 6 + reach * 3.5, sh[1] + 6 - reach * 5.5)
    pic.bone([sh, (sh[0] + 3, sh[1] + 4.5 - reach * 2), hand], [2.2, 1.6, 1.4], HAND)
    for k in range(3):
        a = -0.4 - reach * 0.6 + k * 0.35
        pic.line(hand, (hand[0] + math.cos(a) * 3, hand[1] + math.sin(a) * 3 + 0.5), HAND.r[2], False)
    # The cold light between its hands, or the bolt flung ahead.
    if p["orb"] > 0 and p["shot"] < 0:
        ox, oy = hand[0] + 2, hand[1] - 1
        r = 0.8 + p["orb"] * 1.6
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                d = math.hypot(dx, dy)
                if d <= r:
                    pic.glow(ox + dx, oy + dy, BOLT if d < r * 0.55 else BOLT2)
    if p["shot"] >= 0:
        x = cx + 12 + p["shot"] * 30
        y = top + 10
        if x + 3 < P.F - 2:
            for dx in range(-2, 3):
                for dy in range(-1, 2):
                    if abs(dx) + abs(dy) <= 2:
                        pic.glow(x + dx, y + dy, BOLT if abs(dx) + abs(dy) <= 1 else BOLT2)
            for k in range(5):
                pic.glow(x - 4 - k * 2, y + math.sin(k * 1.7) * 1.2, BOLT2 if k % 2 else BOLT)
    img = pic.finish()
    if p["flick"] or p["fade"]:
        a = np.array(img)
        if p["flick"]:
            # Struck: the light in it stutters, every other band paler.
            band = (np.arange(a.shape[0]) // 2) % 2 == 0
            sel = band[:, None] & (a[..., 3] > 0)
            a[sel, :3] = np.minimum(255, a[sel, :3].astype(int) + 40).astype(np.uint8)
        if p["fade"]:
            rng = np.random.default_rng(3)
            ys = np.arange(a.shape[0])[:, None] / a.shape[0]
            gone = rng.random(a.shape[:2]) < np.clip(p["fade"] * 1.5 - (ys - 0.4), 0, 1)
            was = a[..., 3] > 0
            a[gone & was] = 0
            # Re-ink the edges the dissolve opened up.
            now = a[..., 3] > 0
            hole = was & ~now
            near = np.zeros_like(hole)
            near[1:] |= hole[:-1]
            near[:-1] |= hole[1:]
            near[:, 1:] |= hole[:, :-1]
            near[:, :-1] |= hole[:, 1:]
            a[now & near] = ROBE.r[0]
        img = Image.fromarray(a, "RGBA")
    if p["fade"]:
        # Wisps rising from where it was.
        wisp = P.Pic()
        for k in range(5):
            life = (p["fade"] + k * 0.17) % 1.0
            x = cx - 4 + k * 2.2 + math.sin(life * 6 + k) * 2
            y = hem - 4 - life * 17
            for j in range(3):
                wisp.glow(x + math.sin(j + k) * 0.7, y - j, ROBE.r[3] if j else ROBE.r[4])
        img = Image.alpha_composite(img, wisp.finish())
    return img

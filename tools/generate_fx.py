#!/usr/bin/env python3
"""Effects as frame animations with shapes: flames, frost shards, forked
sparks, rays, shadow wisps, droplets, pebbles and wind crescents, each drawn
anew in every frame by its own routine (no circles laid over the world).
Only the canvas, the palettes and the outline are shared.

Writes, in assets/effects:
    hands.png        24 x 24, 8 frames; rows fire, frost, lightning, light,
                     dark, water, stone, wind (the glow on a casting hand)
    status.png       16 x 16, 8 life frames + a badge; rows burn, poison,
                     bleed, chill (one particle's life, start to end)
    status_ground.png 48 x 20, 8 frames; rows chill crust, poison pool
    portal.png       32 x 40, 8 frames (the turning portal stone's swirl)
    gate.png         64 x 120, 8 frames; rows E, D, C, B, A, S, red, chapel
    aura.png         64 x 72, 8 frames; rows dark (dark magic round the
                     body), dread (the released dread aura)
    ego_crown.png    32 x 32, 8 frames; rows Proud, Vain, Arrogant,
                     Insufferable
    ego_ring.png     96 x 40, 8 frames; the same four rows

Run from the repository root:  python3 tools/generate_fx.py
"""
import math
import os
import random

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "effects")
FRAMES = 8
OUTLINE = (20, 14, 24)


def C(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def alpha(c, a):
    return c[:3] + (a,)


class Canvas:
    """A frame to draw on, a whole pixel at a time; translucent colours
    blend over what is there."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        if len(c) == 3 or c[3] >= 255:
            self.px[x, y] = tuple(c[:3]) + (255,)
            return
        under = self.px[x, y]
        a = c[3] / 255.0
        ua = under[3] / 255.0
        out = a + ua * (1 - a)
        if out <= 0:
            return
        rgb = tuple(int((c[i] * a + under[i] * ua * (1 - a)) / out) for i in range(3))
        self.px[x, y] = rgb + (int(out * 255),)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def line(self, x0, y0, x1, y1, c):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        seen = set()
        for k in range(steps + 1):
            t = k / steps
            p = (int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t)))
            if p not in seen:
                seen.add(p)
                self.put(p[0], p[1], c)

    def blob(self, cx, cy, rx, ry, c):
        """A small filled oval, for flame bodies and drops."""
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2 <= 1.0:
                    self.put(x, y, c)

    def outline(self, colour=OUTLINE, solid=200):
        """A dark edge round the solid parts (not round soft glow)."""
        pts = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[x, y][3] >= 60:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if self.get(x + dx, y + dy)[3] >= solid:
                        pts.append((x, y))
                        break
        for x, y in pts:
            self.px[x, y] = colour + (255,) if len(colour) == 3 else colour


def sheet(rows, w, h, cols=FRAMES):
    out = Image.new("RGBA", (w * cols, h * len(rows)), (0, 0, 0, 0))
    for r, frames in enumerate(rows):
        for k, img in enumerate(frames):
            out.paste(img, (k * w, r * h))
    return out


# ---------------------------------------------------------------- palettes
FIRE = [C("fff6c0"), C("ffd860"), C("ff9a30"), C("e05420"), C("8a2a18")]
FROST = [C("ffffff"), C("d8f4ff"), C("9ad8f8"), C("5a9ad8"), C("2c5a98")]
STORM = [C("ffffff"), C("e8f4ff"), C("a8c8ff"), C("6a7ae8"), C("3a3a9a")]
HOLY = [C("fffef0"), C("fff0a0"), C("f8d060"), C("d8a038"), C("9a6a28")]
DARK = [C("e0a8ff"), C("a860e0"), C("6a2ea0"), C("3a1460"), C("160822")]
WATER = [C("f0ffff"), C("a8e8ff"), C("58b8f0"), C("2a7ac8"), C("1a4888")]
STONE = [C("e0d4bc"), C("b8a888"), C("8a7a60"), C("5e5040"), C("362c22")]
WIND = [C("ffffff"), C("e4fff0"), C("b0ecd0"), C("78c8a8"), C("4a8a78")]
VENOM = [C("e8ffb0"), C("a8f070"), C("68c840"), C("3a8a28"), C("1e4a18")]
BLOOD = [C("ff8a8a"), C("e03a3a"), C("a81e26"), C("6a0e18"), C("3a0610")]


# ------------------------------------------------------------ hand glows
HX, HY = 12, 15   # where the hand is in a 24 x 24 hand frame


def hand_fire(k):
    """Tongues of flame licking up off the hand, one breaking free."""
    c = Canvas(24, 24)
    t = k / FRAMES * math.tau
    c.blob(HX, HY + 1, 4, 2, alpha(FIRE[3], 110))
    for i, (dx, tall) in enumerate(((-3, 6), (0, 10), (3, 7))):
        h = tall + round(2 * math.sin(t + i * 2.1))
        lean = round(math.sin(t * 2 + i) * 1.2)
        for y in range(h + 1):
            s = y / max(h, 1)
            half = (1 - s) * 2.2 if i != 1 else (1 - s) * 2.8
            x0 = HX + dx + lean * s
            for x in range(int(x0 - half), int(x0 + half) + 1):
                inner = abs(x - x0) < half * 0.45
                col = FIRE[3] if s > 0.7 else FIRE[2]
                if inner:
                    col = FIRE[1] if s > 0.35 else FIRE[0]
                c.put(x, HY - y + 1, col)
    # A loose tongue rising off the top, its height by the frame.
    rise = (k % 4) * 1.5
    tip = (HX + round(math.sin(t) * 2), HY - 10 - rise)
    if k % 4 < 3:
        c.put(tip[0], tip[1], FIRE[1])
        c.put(tip[0], tip[1] + 1, FIRE[2])
    else:
        c.put(tip[0], tip[1], alpha(FIRE[3], 150))
    c.outline(FIRE[4][:3])
    return c.img


def _shard(c, x, y, size, pal, turn):
    """A frost shard: a long diamond, upright or on its side."""
    if turn % 2 == 0:
        for d in range(-size, size + 1):
            w = size - abs(d)
            for e in range(-(w // 2), w // 2 + 1):
                c.put(x + e, y + d, pal[1] if e < 0 or d < 0 else pal[2])
        c.put(x, y - size, pal[0])
    else:
        for d in range(-size, size + 1):
            w = size - abs(d)
            for e in range(-(w // 2), w // 2 + 1):
                c.put(x + d, y + e, pal[1] if e < 0 or d < 0 else pal[2])
        c.put(x - size, y, pal[0])


def hand_frost(k):
    """Shards of ice turning round the hand, a cold mist, a twinkle."""
    c = Canvas(24, 24)
    for i in range(3):
        a = (k / FRAMES + i / 3) * math.tau
        x = HX + round(math.cos(a) * 7)
        y = HY - 2 + round(math.sin(a) * 3)
        _shard(c, x, y, 3 if i != 1 else 4, FROST, (k + i) // 2)
    c.blob(HX, HY - 1, 1, 1, FROST[0])
    c.outline(FROST[4][:3])
    # The twinkle, a four-point star, here and there.
    sx, sy = [(6, 6), (17, 8), (9, 4), (15, 5), (18, 12), (5, 9), (12, 3), (8, 11)][k]
    if k % 2 == 0:
        for d in (-1, 1):
            c.put(sx + d, sy, FROST[0])
            c.put(sx, sy + d, FROST[0])
    c.put(sx, sy, FROST[0])
    return c.img


def hand_lightning(k):
    """Forked sparks jumping off the hand, a new fork every frame."""
    c = Canvas(24, 24)
    rnd = random.Random(k * 7 + 3)
    for f in range(2 if k % 3 else 3):
        a = rnd.uniform(0, math.tau)
        x, y = HX, HY
        pts = [(x, y)]
        length = rnd.randint(7, 10)
        for s in range(4):
            a += rnd.uniform(-0.9, 0.9)
            x += math.cos(a) * length / 4
            y += math.sin(a) * length / 4
            pts.append((x, y))
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            c.line(x0, y0, x1, y1, STORM[0])
        if rnd.random() < 0.6:
            bx, by = pts[2]
            c.line(bx, by, bx + rnd.randint(-4, 4), by + rnd.randint(-4, 4), STORM[1])
    c.outline(STORM[3][:3], solid=250)
    c.put(HX, HY, STORM[0])
    return c.img


def hand_light(k):
    """A small sun on the hand: a bright star with rays that turn and pulse,
    a ring of motes going round."""
    c = Canvas(24, 24)
    long_ray = 5 + (k % 4 == 0) + (k % 4 == 1)
    for i in range(8):
        a = i * math.pi / 4 + (k % 2) * math.pi / 8
        n = long_ray if i % 2 == 0 else 3
        for r in range(2, n + 1):
            col = HOLY[1] if r < n else alpha(HOLY[2], 180)
            c.put(HX + round(math.cos(a) * r), HY - 2 + round(math.sin(a) * r), col)
    c.blob(HX, HY - 2, 2, 2, HOLY[0])
    for i in range(3):
        a = (k / FRAMES + i / 3) * math.tau
        c.put(HX + round(math.cos(a) * 9), HY - 2 + round(math.sin(a) * 4), HOLY[2])
    return c.img


def hand_dark(k):
    """Shadow curling up off the hand in wisps, a violet spark in it."""
    c = Canvas(24, 24)
    c.blob(HX, HY + 1, 4, 2, alpha(DARK[3], 150))
    for i in range(3):
        phase = (k / FRAMES + i / 3) % 1.0
        x0 = HX + (i - 1) * 3
        for s in range(10):
            y = HY - s - phase * 4
            x = x0 + math.sin(s * 0.6 + phase * math.tau + i) * (1 + s * 0.25)
            fade = 1 - s / 10
            col = DARK[2] if s < 5 else DARK[3]
            c.put(x, y, alpha(col, int(255 * min(1, fade * 1.3))))
            if s < 6:
                c.put(x + 1, y, alpha(DARK[3], int(240 * fade)))
    c.put(HX, HY - 1, DARK[0] if k % 2 else DARK[1])
    return c.img


def hand_water(k):
    """Droplets running round the hand in a ring, one flicked away."""
    c = Canvas(24, 24)
    for i in range(5):
        a = (k / FRAMES + i / 5) * math.tau
        x = HX + round(math.cos(a) * 6)
        y = HY - 1 + round(math.sin(a) * 3)
        c.put(x, y, WATER[1])
        c.put(x, y + 1, WATER[2])
        if i == 0:
            c.put(x, y - 1, WATER[0])
    # The flicked drop.
    f = k % 4
    c.put(HX + 7 + f, HY - 4 + f * f // 2, WATER[1])
    c.put(HX + 7 + f, HY - 3 + f * f // 2, WATER[3])
    c.outline(WATER[4][:3])
    return c.img


def hand_stone(k):
    """Pebbles turning round the hand, dust falling from them."""
    c = Canvas(24, 24)
    for i, size in enumerate((2, 1, 2)):
        a = (k / FRAMES + i / 3) * math.tau
        x = HX + round(math.cos(a) * 7)
        y = HY - 2 + round(math.sin(a) * 3)
        for dy in range(size):
            for dx in range(size + 1):
                c.put(x + dx, y + dy, STONE[1] if dy == 0 else STONE[2])
        c.put(x, y, STONE[0])
    c.outline(STONE[4][:3])
    for i in range(2):
        fall = (k + i * 4) % FRAMES
        c.put(HX - 3 + i * 5, HY + 1 + fall, alpha(STONE[2], 200 - fall * 22))
    return c.img


def hand_wind(k):
    """Crescents of wind whirling round the hand, thick at the head and
    thinning to a tail, and a leaf caught in them."""
    c = Canvas(24, 24)
    for i in range(2):
        a0 = (k / FRAMES + i / 2) * math.tau
        for s in range(10):
            a = a0 - s * 0.2
            r = 7.5 - s * 0.15
            x, y = HX + math.cos(a) * r, HY - 2 + math.sin(a) * r * 0.6
            col = WIND[0] if s < 3 else WIND[1] if s < 6 else WIND[2]
            c.put(x, y, col)
            if s < 6:
                c.put(x, y + 1, WIND[2] if s < 3 else WIND[3])
    c.outline(WIND[4][:3])
    a = -k / FRAMES * math.tau
    lx, ly = HX + math.cos(a) * 4, HY - 2 + math.sin(a) * 2.5
    c.put(lx, ly, C("8ad04a")); c.put(lx + 1, ly, C("5a9a30"))
    return c.img


HANDS = [hand_fire, hand_frost, hand_lightning, hand_light, hand_dark, hand_water, hand_stone, hand_wind]


# ----------------------------------------------------------- status marks
def burn_life(k):
    """One flame's life: a spark, a tongue that grows and splits, an ember,
    a wisp of smoke."""
    c = Canvas(16, 16)
    x, base = 8, 13
    if k == 0:
        c.put(x, base, FIRE[1]); c.put(x, base - 1, FIRE[0])
    elif k <= 4:
        h = [0, 4, 7, 9, 8][k]
        for y in range(h):
            s = y / h
            half = (1 - s) * (2.2 if k > 1 else 1.4)
            for xx in range(int(x - half), int(x + half) + 1):
                col = FIRE[0] if abs(xx - x) < half * 0.4 and s < 0.5 else FIRE[1] if s < 0.6 else FIRE[2]
                c.put(xx + (s > 0.6 and k == 4), base - y, col)
        if k == 4:
            c.put(x + 2, base - 9, FIRE[2])
        c.outline(FIRE[4][:3])
    elif k == 5:
        c.blob(x, base - 2, 1.5, 2, FIRE[2]); c.put(x, base - 3, FIRE[1])
        c.outline(FIRE[4][:3])
    elif k == 6:
        c.put(x, base - 4, FIRE[3]); c.put(x, base - 5, alpha(C("6a6060"), 160))
    else:
        c.put(x - 1, base - 8, alpha(C("807878"), 120)); c.put(x, base - 9, alpha(C("807878"), 90))
    return c.img


def poison_life(k):
    """One bubble: it swells as it rises, wobbles, and bursts."""
    c = Canvas(16, 16)
    y = 12 - k
    if k < 5:
        r = [1, 1.5, 2, 2.5, 3][k]
        wob = 0.4 if k % 2 else 0
        for yy in range(int(y - r) - 1, int(y + r) + 2):
            for xx in range(4, 13):
                d = ((xx - 8) / (r + wob)) ** 2 + ((yy - y) / (r - wob)) ** 2
                if 0.45 <= d <= 1.15:
                    c.put(xx, yy, VENOM[2])
                elif d < 0.45:
                    c.put(xx, yy, alpha(VENOM[1], 120))
        c.put(8 - int(r * 0.5), y - int(r * 0.5), VENOM[0])
        c.outline(VENOM[4][:3], solid=250)
    elif k == 5:
        for dx, dy in ((-3, 0), (3, 0), (0, -3), (-2, -2), (2, -2), (0, 2)):
            c.put(8 + dx, y + dy, VENOM[1])
    elif k == 6:
        for dx, dy in ((-4, 1), (4, 1), (-2, -3), (2, -3)):
            c.put(8 + dx, y + dy, alpha(VENOM[2], 180))
    else:
        c.put(5, y + 3, alpha(VENOM[3], 140)); c.put(11, y + 3, alpha(VENOM[3], 140))
    return c.img


def bleed_life(k):
    """One drop of blood: it beads, runs long, falls and splashes."""
    c = Canvas(16, 16)
    x = 8
    if k <= 2:
        r = [1, 1.5, 2][k]
        c.blob(x, 3 + k, r, r + k * 0.5, BLOOD[1])
        c.put(x - 1, 3 + k - 1, BLOOD[0])
        c.outline(BLOOD[4][:3])
    elif k <= 4:
        y = 3 + [0, 0, 0, 4, 8][k]
        for d in range(4):
            c.put(x, y + d, BLOOD[1] if d < 3 else BLOOD[2])
        c.put(x - 1, y + 2, BLOOD[1]); c.put(x + 1, y + 2, BLOOD[2])
        c.put(x, y, BLOOD[0])
        c.outline(BLOOD[4][:3])
    else:
        spread = k - 4
        for dx in range(-spread - 1, spread + 2):
            c.put(x + dx, 14, BLOOD[2] if abs(dx) < spread else BLOOD[3])
        if k < 7:
            c.put(x - spread - 1, 13 - spread, BLOOD[1]); c.put(x + spread + 1, 13 - spread, BLOOD[1])
    return c.img


FLAKES = {
    1: [".#.", "#o#", ".#."],
    2: ["#.#.#", ".###.", "##o##", ".###.", "#.#.#"],
    3: ["#..#..#", ".#.#.#.", "..###..", "###o###", "..###..", ".#.#.#.", "#..#..#"],
    4: ["...#...", "#.###.#", ".#.#.#.", "###o###", ".#.#.#.", "#.###.#", "...#..."],
}


def _flake(c, x, y, size, pal, outline=True):
    rows = FLAKES[size]
    h = len(rows)
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "#":
                c.put(x + i - h // 2, y + j - h // 2, pal[1] if (i + j) % 3 else pal[2])
            elif ch == "o":
                c.put(x + i - h // 2, y + j - h // 2, pal[0])


def chill_life(k):
    """A snow crystal: it forms from a point, opens its arms, turns (its
    arms crossing straight, then slanted), twinkles and melts away."""
    c = Canvas(16, 16)
    x, y = 8, 6 + k // 2
    size = [1, 2, 3, 4, 3, 4, 2, 1][k]
    _flake(c, x, y, size, FROST)
    if k < 6:
        c.outline(FROST[4][:3])
    c.put(x, y, FROST[0])
    if k == 4:
        c.put(x - 6, y - 5, FROST[0]); c.put(x + 6, y - 4, FROST[0])
    if k == 7:
        c.img.putalpha(c.img.getchannel("A").point(lambda v: v // 2))
    return c.img


def badge(kind):
    """The little sign over the head for a status."""
    c = Canvas(16, 16)
    if kind == "burn":
        for y in range(9):
            s = y / 9
            half = (1 - s) * 3.4
            for x in range(int(8 - half), int(8 + half) + 1):
                c.put(x + (y > 6), 13 - y, FIRE[0] if abs(x - 8) < half * 0.4 and s < 0.5 else FIRE[1] if s < 0.55 else FIRE[2])
    elif kind == "poison":
        c.blob(7, 10, 3, 3, VENOM[2])
        for y in range(4, 8):
            half = (y - 4) * 0.7
            for x in range(int(7 - half), int(7 + half) + 1):
                c.put(x, y, VENOM[2])
        c.put(6, 9, VENOM[0]); c.put(6, 10, VENOM[1]); c.put(8, 12, VENOM[3])
        c.blob(12, 5, 1.3, 1.3, VENOM[1]); c.put(12, 4, VENOM[0])
    elif kind == "bleed":
        c.blob(8, 10, 3, 3, BLOOD[1])
        for y in range(4, 8):
            half = (y - 4) * 0.7
            for x in range(int(8 - half), int(8 + half) + 1):
                c.put(x, y, BLOOD[1])
        c.put(7, 9, BLOOD[0]); c.put(7, 10, BLOOD[0])
    else:
        _flake(c, 8, 8, 3, FROST)
    c.outline()
    return c.img


def chill_crust(k):
    """Frost crusting the ground round the feet: crystals in a ring, a
    glint walking round it."""
    c = Canvas(48, 20)
    rnd = random.Random(11)
    for i in range(22):
        a = i / 22 * math.tau
        x = 24 + math.cos(a) * 20
        y = 10 + math.sin(a) * 7
        c.put(x, y, alpha(FROST[2], 200))
        if rnd.random() < 0.6:
            c.put(x + rnd.choice((-1, 1)), y, alpha(FROST[1], 170))
        if i % 4 == 0:
            c.put(x, y - 1, FROST[1]); c.put(x, y - 2, alpha(FROST[0], 200))
    a = k / FRAMES * math.tau
    gx, gy = 24 + math.cos(a) * 20, 10 + math.sin(a) * 7
    for d in (-1, 1):
        c.put(gx + d, gy - 1, FROST[0]); c.put(gx, gy - 1 + d, FROST[0])
    return c.img


def poison_pool(k):
    """A sickly puddle under the feet that bubbles."""
    c = Canvas(48, 20)
    for y in range(20):
        for x in range(48):
            d = ((x - 24) / 17) ** 2 + ((y - 11) / 5.5) ** 2
            if d <= 1.0:
                c.put(x, y, alpha(VENOM[3] if d > 0.6 else VENOM[2], 90 if d > 0.6 else 70))
    for i, (bx, by) in enumerate(((16, 10), (28, 12), (22, 9), (33, 10))):
        step = (k + i * 2) % FRAMES
        if step < 3:
            c.put(bx, by - step, VENOM[1])
            if step == 2:
                c.put(bx - 1, by - 2, VENOM[0]); c.put(bx + 1, by - 2, VENOM[0])
    return c.img


# --------------------------------------------------------------- portals
def portal(k):
    """The swirl in a portal stone: three arms of light winding in to a
    bright eye, motes drawn into it, all in an upright oval."""
    c = Canvas(32, 40)
    cx, cy = 16, 20
    pal = [C("ffffff"), C("e8c8ff"), C("c08af0"), C("8a50d0"), C("4a2a88")]
    for y in range(40):
        for x in range(32):
            d = ((x - cx) / 11) ** 2 + ((y - cy) / 16) ** 2
            if d <= 1.0:
                c.put(x, y, alpha(pal[4], int(110 + 80 * (1 - d))))
    turn = k / FRAMES * math.tau / 3
    for arm in range(3):
        for s in range(40):
            f = s / 40
            a = turn + arm * math.tau / 3 + f * 4.2
            r = 1.5 + f * 9.5
            x = cx + math.cos(a) * r
            y = cy + math.sin(a) * r * 1.45
            col = pal[1] if f < 0.3 else pal[2] if f < 0.7 else pal[3]
            c.put(x, y, col)
    c.blob(cx, cy, 2, 2.5, pal[0])
    for i in range(6):
        f = ((k / FRAMES) + i / 6) % 1.0
        a = i * 1.1 - f * 2
        r = 13 * (1 - f) + 2
        c.put(cx + math.cos(a) * r, cy + math.sin(a) * r * 1.4, alpha(pal[0], int(255 * f)))
    return c.img


GATE_RIMS = [
    ("a8a8b0", "a8a8b0"), ("7ad07a", "7ad07a"), ("6aa8f0", "6aa8f0"), ("b07af0", "b07af0"),
    ("f0a050", "f0a050"), ("f05a4a", "f05a4a"), ("a8a8b0", "e0303a"), ("e8bc4a", "c83a48"),
]


def gate(k, inner_hex, rim_hex, snow=False):
    """A gate: a tall tear in the air on a scorched patch, its rim torn and
    rippling, bands of the rank's colour turning in its dark heart, sparks
    (or, in a red gate, snow) drifting off it."""
    c = Canvas(64, 120)
    inner, rim = C(inner_hex), C(rim_hex)
    rim_light = tuple(min(255, v + 70) for v in rim[:3]) + (255,)
    rim_dark = tuple(int(v * 0.55) for v in rim[:3]) + (255,)
    cx, top, height = 32, 8, 100
    # Scorched ground at its foot.
    for y in range(104, 118):
        for x in range(64):
            d = ((x - cx) / 30) ** 2 + ((y - 111) / 6) ** 2
            if d <= 1.0:
                c.put(x, y, (12, 8, 14, int(110 * (1.2 - d))))
    t = k / FRAMES * math.tau
    for row in range(height):
        y = top + row
        share = row / height
        half = 21 * math.sqrt(max(1 - ((share - 0.5) * 2) ** 2, 0))
        wob = round(math.sin(t + row * 0.35) * 1.5)
        left, right = round(cx - half + wob), round(cx + half + wob)
        if right - left < 2:
            continue
        for x in range(left, right):
            # The heart: near black, lit toward the rim, with arms of the
            # rank's colour winding in to a pale eye.
            nx = (x - cx - wob) / 21.0
            ny = (share - 0.5) * 2
            r = math.sqrt(nx * nx + ny * ny)
            ang = math.atan2(ny, nx)
            arm = math.sin(ang * 2 + r * 9 - t)
            base = (8, 5, 14)
            glow = max(0.0, r - 0.55) * 0.9
            col = tuple(int(base[i] + (inner[i] - base[i]) * glow) for i in range(3)) + (250,)
            c.put(x, y, col)
            if arm > 0.82 and r > 0.12:
                c.put(x, y, alpha(inner, int(70 + 110 * r)))
            elif arm > 0.6 and r > 0.2 and (x + row) % 2:
                c.put(x, y, alpha(inner, int(40 + 50 * r)))
            if r < 0.1:
                c.put(x, y, (240, 236, 255, 200))
            elif r < 0.18:
                c.put(x, y, alpha(inner, 160))
        # The torn rim: thicker in a ripple that runs down it.
        thick = 2 + (math.sin(t * 2 - row * 0.25) > 0.6)
        for e in range(thick):
            c.put(left - 2 + e, y, rim if e else rim_dark)
            c.put(right + 1 - e, y, rim if e else rim_dark)
        c.put(left - 1, y, rim_light if row % 5 else rim)
        if (row + k * 3) % 11 == 0:
            c.put(left - 3, y, alpha(rim_light, 180))
            c.put(right + 2, y + 2, alpha(rim_light, 180))
    rnd = random.Random(5)
    for i in range(12):
        phase = (k / FRAMES * 0.5 + i / 12) % 1.0
        x = cx + math.sin(i * 3.1) * 26
        y = top + height - phase * (height + 10)
        col = (240, 244, 255, int(220 * (1 - phase))) if snow else alpha(rim_light, int(230 * (1 - phase)))
        c.put(x, y, col)
        if i % 3 == 0:
            c.put(x + 1, y, col)
            if snow:
                c.put(x, y + 1, col)
    return c.img


# ------------------------------------------------------------ body auras
def aura_dark(k):
    """Dark magic wrapped round the body: tongues of shadow, thick at the
    root and lit violet on their edges, rising up its sides, curling and
    tearing off at the top; a stain on the ground under it."""
    c = Canvas(64, 72)
    for y in range(60, 71):
        for x in range(64):
            d = ((x - 32) / 18) ** 2 + ((y - 65) / 4) ** 2
            if d <= 1:
                c.put(x, y, alpha(DARK[4], 150 if d < 0.6 else 90))
    for i in range(6):
        phase = (k / FRAMES + i / 6) % 1.0
        x0 = 32 + (i - 2.5) * 6
        tall = 22 + (i % 3) * 7 + round(math.sin(phase * math.tau) * 3)
        for s in range(tall):
            f = s / tall
            y = 66 - s
            x = x0 + math.sin(f * 4 + phase * math.tau + i) * (1 + f * 3)
            w = 3 if f < 0.35 else 2 if f < 0.75 else 1
            for e in range(w):
                col = DARK[3] if e < w - 1 else DARK[2]
                c.put(x + e - w // 2, y, alpha(col, 235 if f < 0.7 else 170))
            if f > 0.4 and s % 3 == 0:
                c.put(x + w - w // 2, y, DARK[1])
    # Torn-off wisps above.
    for i in range(3):
        phase = (k / FRAMES + i / 3) % 1.0
        x = 32 + (i - 1) * 10 + math.sin(phase * 6) * 2
        y = 36 - phase * 26
        a = int(240 * (1 - phase))
        c.put(x, y, alpha(DARK[1], a)); c.put(x + 1, y, alpha(DARK[2], a))
        c.put(x, y + 1, alpha(DARK[2], a)); c.put(x + 1, y + 1, alpha(DARK[3], a))
    return c.img


def aura_dread(k):
    """The released dread: a stain of red-black pressure on the ground round
    the feet with a ripple running out through it, and clots of shadow
    torn up off you."""
    c = Canvas(64, 72)
    pal = [C("f0a0c8"), C("c04080"), C("7a1c52"), C("3a0a2a"), C("180410")]
    for y in range(56, 72):
        for x in range(64):
            d = math.sqrt(((x - 32) / 28) ** 2 + ((y - 65) / 6.5) ** 2)
            if d <= 1:
                ripple = abs(d - k / FRAMES) < 0.08
                c.put(x, y, alpha(pal[2], 170) if ripple else alpha(pal[3] if d < 0.7 else pal[4], 150 if d < 0.7 else 100))
    for i in range(12):
        phase = (k / FRAMES + i / 12) % 1.0
        x = 32 + math.sin(i * 2.3) * (8 + i % 4 * 3)
        y = 64 - phase * 56
        col = pal[1] if phase < 0.45 else pal[2]
        a = int(250 * (1 - phase) ** 0.7)
        size = 2 if i % 3 else 3
        for dy in range(size):
            for dx in range(2):
                c.put(x + dx, y + dy, alpha(col if dy == 0 else pal[3], a))
        if i % 3 == 0:
            c.put(x, y - 1, alpha(pal[0], a))
    return c.img


# --------------------------------------------------------------- ego
EGO_TIERS = [
    [C("fff0ff"), C("d0b0ff"), C("9e6aff"), C("5a30a8")],   # Proud
    [C("fff0ff"), C("f0b0f0"), C("d060d8"), C("7a2a88")],   # Vain
    [C("fff0f0"), C("ffb0c0"), C("f05a88"), C("8a2048")],   # Arrogant
    [C("fff4e0"), C("ffb0a0"), C("ff4a48"), C("8a1418")],   # Insufferable
]


def ego_crown(tier, k):
    """A crown of flame over the head: a gold band with three gems, tongues
    of pride rising off it, more and taller by tier."""
    c = Canvas(32, 32)
    pal = EGO_TIERS[tier]
    tongues = [3, 5, 5, 7][tier]
    tall = [6, 8, 10, 13][tier]
    t = k / FRAMES * math.tau
    band_y = 26
    spread = 3
    for i in range(tongues):
        x = 16 + round((i - (tongues - 1) / 2) * spread)
        middle = 1 - abs(i - (tongues - 1) / 2) / max((tongues - 1) / 2, 1)
        h = round(tall * (0.55 + 0.45 * middle) * (0.85 + 0.25 * math.sin(t + i * 1.7)))
        lean = round(math.sin(t + i) * (1 + tier * 0.3))
        for y in range(h):
            s = y / max(h, 1)
            half = (1 - s) * 1.1
            xc = x + lean * s
            for xx in range(int(xc - half), int(xc + half) + 1):
                c.put(xx, band_y - 1 - y, pal[1] if abs(xx - xc) < half * 0.5 and s < 0.6 else pal[2])
    half = (tongues * spread) // 2 + 1
    for x in range(16 - half, 16 + half + 1):
        c.put(x, band_y, C("f8e088"))
        c.put(x, band_y + 1, C("c89a40"))
    for gx in (16 - half // 2 - 1, 16, 16 + half // 2 + 1):
        c.put(gx, band_y + 1, pal[2] if (k + gx) % 4 else pal[0])
    c.outline(pal[3][:3])
    return c.img


def ego_ring(tier, k):
    """The ring of pride on the ground: runes set round an oval that beats
    like a heart, a thin bright line joining them on the beat."""
    c = Canvas(96, 40)
    pal = EGO_TIERS[tier]
    beat = [1.0, 0.55, 0.2, 0.05, 0.6, 0.15, 0.0, 0.0][k]
    rx = 22 + tier * 6 + round(beat * 2)
    ry = rx * 0.42
    if beat > 0.1:
        steps = int(rx * 6)
        for s_ in range(steps):
            a = math.tau * s_ / steps
            c.put(48 + math.cos(a) * rx, 20 + math.sin(a) * ry, alpha(pal[2], int(150 * beat)))
    count = 12 + tier * 4
    for i in range(count):
        a = math.tau * i / count + k / FRAMES * 0.6
        x, y = round(48 + math.cos(a) * rx), round(20 + math.sin(a) * ry)
        lit = 0.6 + 0.4 * beat
        if i % 3 == 0:
            # A rune: an upright stroke with a bar and a foot.
            for dx, dy in ((0, -2), (0, -1), (0, 0), (0, 1), (-1, -1), (1, -1), (1, 1)):
                c.put(x + dx, y + dy, alpha(pal[1] if dy < 0 else pal[2], int(255 * lit)))
        else:
            c.put(x, y, alpha(pal[1], int(230 * lit)))
            c.put(x + 1, y, alpha(pal[3], int(230 * lit)))
    return c.img


def main():
    os.makedirs(ROOT, exist_ok=True)
    rows = [[fn(k) for k in range(FRAMES)] for fn in HANDS]
    sheet(rows, 24, 24).save(os.path.join(ROOT, "hands.png"))
    rows = []
    for kind, fn in (("burn", burn_life), ("poison", poison_life), ("bleed", bleed_life), ("chill", chill_life)):
        rows.append([fn(k) for k in range(FRAMES)] + [badge(kind)])
    sheet(rows, 16, 16, FRAMES + 1).save(os.path.join(ROOT, "status.png"))
    sheet([[chill_crust(k) for k in range(FRAMES)], [poison_pool(k) for k in range(FRAMES)]], 48, 20).save(os.path.join(ROOT, "status_ground.png"))
    sheet([[portal(k) for k in range(FRAMES)]], 32, 40).save(os.path.join(ROOT, "portal.png"))
    rows = [[gate(k, a, b, snow=(i == 6)) for k in range(FRAMES)] for i, (a, b) in enumerate(GATE_RIMS)]
    sheet(rows, 64, 120).save(os.path.join(ROOT, "gate.png"))
    sheet([[aura_dark(k) for k in range(FRAMES)], [aura_dread(k) for k in range(FRAMES)]], 64, 72).save(os.path.join(ROOT, "aura.png"))
    sheet([[ego_crown(t, k) for k in range(FRAMES)] for t in range(4)], 32, 32).save(os.path.join(ROOT, "ego_crown.png"))
    sheet([[ego_ring(t, k) for k in range(FRAMES)] for t in range(4)], 96, 40).save(os.path.join(ROOT, "ego_ring.png"))
    print("effects: hands, status, status_ground, portal, gate, aura, ego_crown, ego_ring")


if __name__ == "__main__":
    main()

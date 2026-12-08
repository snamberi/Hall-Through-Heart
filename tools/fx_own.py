#!/usr/bin/env python3
"""Effects drawn by hand in code, in the look of the item icons and the
fires (tools/generate_fire.py): shapes with a 1 px outline in the darkest
tone of their own element (never black), lit from the upper left, nested
tones, sparkles as small crosses. tools/generate_fx.py writes the sheets
with these routines.

    hands         the glow on a casting hand or a fist, 24 x 24, 8 frames,
                  rows fire, frost, lightning, light, dark, water, stone, wind
    status        16 x 16, 8 frames of one particle's life + a badge, rows
                  burn, poison, bleed, chill
    status ground 48 x 20, 8 frames, rows chill crust, poison pool

Preview:  python3 tools/fx_own.py OUT.png [zoom]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_fire as gfire                           # noqa: E402
from generate_fx import (Canvas, C, alpha, FRAMES,      # noqa: E402
                         FIRE, FROST, STORM, HOLY, DARK, WATER, STONE, WIND, VENOM, BLOOD)

HX, HY = 12, 15   # where the hand is in a 24 x 24 hand frame
LEAF = [C("c8f080"), C("8ad04a"), C("5a9a30"), C("2e6a22")]
SMOKE = [C("b8b0b0"), C("8a8282"), C("5e5858")]


# ----------------------------------------------------------------- shapes

def fill(c, pixels, tone):
    """Paints {(x, y)} with tone(x, y) (or one colour)."""
    for (x, y) in pixels:
        c.put(x, y, tone(x, y) if callable(tone) else tone)


def oval(cx, cy, rx, ry):
    return {(x, y) for y in range(int(cy - ry) - 1, int(cy + ry) + 2) for x in range(int(cx - rx) - 1, int(cx + rx) + 2)
            if ((x + 0.5 - cx) / max(rx, 0.5)) ** 2 + ((y + 0.5 - cy) / max(ry, 0.5)) ** 2 <= 1.0}


def polygon(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    out = set()
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            px, py = x + 0.5, y + 0.5
            inside = False
            j = len(pts) - 1
            for i in range(len(pts)):
                (xi, yi), (xj, yj) = pts[i], pts[j]
                if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                out.add((x, y))
    return out


def edge_of(pixels):
    return {(x, y) for (x, y) in pixels if any((x + dx, y + dy) not in pixels for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def ring_outline(c, pixels, colour):
    """A coloured outline just outside a shape."""
    for (x, y) in {(x + dx, y + dy) for (x, y) in pixels for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - pixels:
        if c.get(x, y)[3] < 200:
            c.put(x, y, colour)


def sparkle(c, x, y, mid, tip, big=True):
    c.put(x, y, mid)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        c.put(x + dx, y + dy, tip)
    if big:
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            c.put(x + dx, y + dy, alpha(tip, 150))


def drop(cx, cy, r, tall=2.2):
    """A teardrop: a round belly with its point upward."""
    pix = oval(cx, cy, r, r)
    top = cy - r * tall
    for y in range(int(top), int(cy) + 1):
        half = r * (y + 0.5 - top) / (cy - top)
        for x in range(int(cx - half) - 1, int(cx + half) + 2):
            if abs(x + 0.5 - cx) <= half:
                pix.add((x, y))
    return pix


def shade_drop(c, pix, cx, cy, r, pal, outline=True):
    """Lit from the upper left: a highlight, the body, the shaded side."""
    def tone(x, y):
        u, v = x + 0.5 - cx, y + 0.5 - cy
        if -r * 0.75 < u < -r * 0.05 and -r * 0.9 < v < -r * 0.1 and r >= 1.5:
            return pal[0]
        return pal[1] if u + v * 0.6 < r * 0.35 else pal[2]
    fill(c, pix, tone)
    if outline:
        ring_outline(c, pix, pal[4] if len(pal) > 4 else pal[3])


def recolour(img, table):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            p = px[x, y]
            if p[3] and p[:3] in table:
                px[x, y] = table[p[:3]] + (p[3],)
    return img


def flame_image(w, h, k, frames=FRAMES, tongues=None):
    """A flame from the fire strips' own drawing (generate_fire.py)."""
    if tongues is None:
        tongues = [(0.0, 0.9, 0.84)] if w < 9 else [(-0.14, 0.7, 0.66), (0.1, 0.94, 0.7)]
    return gfire.frame_image(w, h, k, frames, tongues)


# ------------------------------------------------------------ hand glows

def hand_fire(k):
    """Tongues of fire licking up off the hand, a lick breaking free."""
    c = Canvas(24, 24)
    fill(c, oval(HX, HY + 1.5, 5, 2), alpha(FIRE[3], 90))
    fr = flame_image(13, 16, k, tongues=[(-0.2, 0.64, 0.56), (0.04, 0.94, 0.66), (0.24, 0.62, 0.5)])
    c.img.alpha_composite(fr, (HX - 6, HY + 2 - 16))
    return c.img


def _shard(c, cx, cy, h, w, pal):
    """An upright ice crystal: a long six-sided prism with pointed ends, its
    left faces lit, a bright ridge down the middle."""
    half = w / 2.0
    pts = [(cx + 0.5, cy - h / 2.0), (cx + 0.5 + half, cy - h / 2.0 + half * 1.2), (cx + 0.5 + half, cy + h / 2.0 - half * 1.2),
           (cx + 0.5, cy + h / 2.0), (cx + 0.5 - half, cy + h / 2.0 - half * 1.2), (cx + 0.5 - half, cy - h / 2.0 + half * 1.2)]
    pix = polygon(pts)
    fill(c, pix, lambda x, y: pal[0] if x == cx and y < cy else pal[1] if x <= cx else pal[2])
    return pix


def hand_frost(k):
    """Ice crystals turning round the hand, a cold mist, a twinkle."""
    c = Canvas(24, 24)
    shards = []
    for i in range(3):
        a = (k / FRAMES + i / 3) * math.tau
        shards.append((math.sin(a), HX + math.cos(a) * 7, HY - 4 + math.sin(a) * 3))
    solid = set()
    for depth, x, y in sorted(shards):
        h, w = (10, 4) if depth > 0.3 else (8, 3) if depth > -0.3 else (6, 3)
        solid |= _shard(c, round(x), round(y), h, w, FROST)
    ring_outline(c, solid, FROST[4])
    c.put(HX, HY - 1, FROST[0])
    sx, sy = [(6, 6), (17, 7), (9, 4), (15, 5), (18, 11), (5, 9), (12, 3), (8, 11)][k]
    if k % 2 == 0:
        sparkle(c, sx, sy, FROST[0], FROST[1], big=False)
    return c.img


def _bolt(rnd, x, y, a, length, runs=3):
    """A crooked path: a few straight runs that kink sharply."""
    pts = [(x, y)]
    for s in range(runs):
        a2 = a + (0.75 if s % 2 else -0.75) * rnd.uniform(0.7, 1.1)
        step = length / runs
        x += math.cos(a2) * step
        y += math.sin(a2) * step
        pts.append((x, y))
    return pts


def hand_lightning(k):
    """Forked bolts jumping off the hand, new ones every frame, a bright
    ball of charge in the palm."""
    c = Canvas(24, 24)
    rnd = random.Random(k * 13 + 5)
    core = set()
    n = 2 if k % 3 else 3
    turn = rnd.uniform(0, math.tau)
    for f in range(n):
        a = turn + f * math.tau / n + rnd.uniform(-0.3, 0.3)
        pts = _bolt(rnd, HX + math.cos(a) * 2, HY - 1 + math.sin(a) * 2, a, rnd.uniform(8, 10))
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
            for s in range(steps + 1):
                t = s / steps
                core.add((round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)))
        if rnd.random() < 0.7:
            bx, by = pts[1]
            branch = _bolt(rnd, bx, by, a + rnd.choice((-1.1, 1.1)), 4.5, runs=2)
            for (x0, y0), (x1, y1) in zip(branch, branch[1:]):
                steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
                for s in range(steps + 1):
                    t = s / steps
                    core.add((round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)))
        ex, ey = pts[-1]
        sparkle(c, round(ex), round(ey), STORM[0], STORM[2], big=False)
    core = {(x, y) for (x, y) in core if 1 <= x < 23 and 1 <= y < 23}
    ball = oval(HX, HY - 1, 1.8, 1.8)
    # A thin white bolt with a blue shadow along its lower right side, no
    # outline round it (it would swell it to a blob); the ball has one.
    for (x, y) in core:
        for dx, dy in ((1, 0), (0, 1)):
            if (x + dx, y + dy) not in core:
                c.put(x + dx, y + dy, STORM[2])
    fill(c, core, STORM[0])
    fill(c, ball, lambda x, y: STORM[0] if (x - HX) + (y - HY) < -1 else STORM[1])
    ring_outline(c, ball, STORM[3])
    return c.img


def hand_light(k):
    """A small sun on the hand: rays that turn and pulse round a bright
    heart, three motes going round."""
    c = Canvas(24, 24)
    cx, cy = HX, HY - 2
    pulse = (k % 4) / 4.0
    for i in range(8):
        a = i * math.pi / 4 + (math.pi / 8 if (k // 2) % 2 else 0)
        n = (5 + round(math.sin(pulse * math.tau) * 1)) if i % 2 == 0 else 3
        for r in range(3, n + 1):
            col = HOLY[1] if r < n else HOLY[2]
            c.put(cx + round(math.cos(a) * r), cy + round(math.sin(a) * r), col)
    heart = oval(cx + 0.5, cy + 0.5, 2.4, 2.4)
    fill(c, heart, lambda x, y: HOLY[0] if x + y <= cx + cy else HOLY[1])
    ring_outline(c, heart, HOLY[3])
    for i in range(3):
        a = (k / FRAMES + i / 3) * math.tau
        sparkle(c, cx + round(math.cos(a) * 9), cy + round(math.sin(a) * 4), HOLY[0], HOLY[2], big=False)
    return c.img


DARK_FIRE = {gfire.SPARK[0]: DARK[0][:3], gfire.DEEP: DARK[1][:3], gfire.RED: DARK[2][:3],
             gfire.ORANGE: DARK[2][:3], gfire.YELLOW: DARK[3][:3], gfire.CORE: DARK[4][:3]}


def hand_dark(k):
    """Shadow burning up off the hand like a black flame, its rim glowing
    violet, motes of it drifting away."""
    c = Canvas(24, 24)
    fill(c, oval(HX, HY + 1.5, 5, 2), alpha(DARK[3], 120))
    fr = flame_image(13, 16, (k + 3) % FRAMES, tongues=[(-0.22, 0.72, 0.52), (0.02, 0.96, 0.6), (0.24, 0.66, 0.5)])
    c.img.alpha_composite(recolour(fr, DARK_FIRE), (HX - 6, HY + 2 - 16))
    for i in range(2):
        life = ((k / FRAMES) + i * 0.5) % 1.0
        mx = HX + (-5 if i else 5) + round(math.sin(life * 6) * 1)
        my = HY - 4 - round(life * 9)
        c.put(mx, my, alpha(DARK[0], int(255 * (1 - life * 0.6))))
    return c.img


def hand_water(k):
    """A ribbon of water running round the hand, droplets flung off it."""
    c = Canvas(24, 24)
    band = set()
    for i in range(2):
        a0 = (k / FRAMES + i / 2) * math.tau
        for s in range(14):
            a = a0 - s * 0.16
            x, y = HX + math.cos(a) * 7, HY - 2 + math.sin(a) * 3.2
            band.add((round(x), round(y)))
            if s < 7:
                band.add((round(x), round(y) + 1))
    fill(c, band, lambda x, y: WATER[1] if (x, y + 1) in band else WATER[2])
    heads = [(round(HX + math.cos((k / FRAMES + i / 2) * math.tau) * 7), round(HY - 2 + math.sin((k / FRAMES + i / 2) * math.tau) * 3.2)) for i in range(2)]
    for hx, hy in heads:
        c.put(hx, hy, WATER[0])
    solid = set(band)
    f = k % 4
    dx, dy = HX + 5 + f, HY - 6 + f * f // 2
    d = drop(dx + 0.5, dy + 0.5, 1.2, 1.8)
    shade_drop(c, d, dx + 0.5, dy + 0.5, 1.2, WATER, outline=False)
    solid |= d
    ring_outline(c, solid, WATER[4])
    return c.img


def _rock(c, x, y, size):
    rows = {1: ["##", "##"], 2: [".##.", "####", "###.", ".##."], 3: [".###.", "#####", "#####", ".###."]}[size]
    pix = {(x + i, y + j) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch == "#"}
    fill(c, pix, lambda px, py: STONE[0] if (px - 1, py) not in pix and (px, py - 1) not in pix else
         STONE[1] if py - y < len(rows) / 2 and px - x < len(rows[0]) - 1 else STONE[2])
    return pix


def hand_stone(k):
    """Pebbles turning round the hand, dust falling from them."""
    c = Canvas(24, 24)
    rocks = []
    for i, size in enumerate((3, 2, 2)):
        a = (k / FRAMES + i / 3) * math.tau
        rocks.append((math.sin(a), HX + round(math.cos(a) * 6) - 1, HY - 3 + round(math.sin(a) * 3), size))
    solid = set()
    for depth, x, y, size in sorted(rocks):
        solid |= _rock(c, x, y, size if depth > -0.4 else max(1, size - 1))
    ring_outline(c, solid, STONE[4])
    for i in range(3):
        fall = (k + i * 3) % FRAMES
        c.put(HX - 4 + i * 4, HY + 1 + fall, alpha(STONE[1], 220 - fall * 25))
    return c.img


def hand_wind(k):
    """Crescents of wind whirling round the hand, thick at the head and
    thinning to a tail, and a leaf caught in them."""
    c = Canvas(24, 24)
    solid = set()
    for i in range(2):
        a0 = (k / FRAMES + i / 2) * math.tau
        for s in range(12):
            a = a0 - s * 0.19
            r = 8 - s * 0.18
            x, y = round(HX + math.cos(a) * r), round(HY - 2 + math.sin(a) * r * 0.55)
            col = WIND[0] if s < 2 else WIND[1] if s < 6 else WIND[2]
            c.put(x, y, col)
            solid.add((x, y))
            if s < 5:
                c.put(x, y + 1, WIND[2])
                solid.add((x, y + 1))
    a = -k / FRAMES * math.tau
    lx, ly = round(HX + math.cos(a) * 4), round(HY - 2 + math.sin(a) * 2)
    leaf = {(lx, ly), (lx + 1, ly), (lx + 1, ly - 1), (lx + 2, ly - 1)} if k % 2 else {(lx, ly), (lx + 1, ly), (lx, ly - 1), (lx + 1, ly + 1)}
    fill(c, leaf, lambda x, y: LEAF[1] if x == lx else LEAF[2])
    ring_outline(c, solid, WIND[4])
    ring_outline(c, leaf, LEAF[3])
    return c.img


HANDS = [hand_fire, hand_frost, hand_lightning, hand_light, hand_dark, hand_water, hand_stone, hand_wind]


# ----------------------------------------------------------- status marks

def _paste_flame(c, w, h, k, base=14, tongues=None, x=8):
    fr = flame_image(w, h, k, tongues=tongues)
    c.img.alpha_composite(fr, (x - w // 2, base + 1 - h))


def burn_life(k):
    """One flame's life: a spark catches, a tongue grows tall and splits,
    sinks to an ember and goes up in a wisp of smoke."""
    c = Canvas(16, 16)
    if k == 0:
        c.put(8, 13, FIRE[1]); c.put(8, 12, FIRE[0]); c.put(7, 13, FIRE[3]); c.put(9, 13, FIRE[3])
    elif k <= 4:
        w, h = [(0, 0), (5, 7), (7, 10), (9, 13), (11, 14)][k]
        _paste_flame(c, w, h, k * 2, tongues=None if k < 3 else [(-0.14, 0.72, 0.66), (0.12, 0.94, 0.7)])
    elif k == 5:
        _paste_flame(c, 5, 6, 3)
    elif k == 6:
        ember = {(7, 14), (8, 14), (9, 14), (8, 13)}
        fill(c, ember, lambda x, y: FIRE[1] if y == 13 else FIRE[3])
        fill(c, oval(8, 10, 1.4, 1.2), alpha(SMOKE[1], 170))
    else:
        fill(c, oval(7.5, 7, 1.6, 1.3), alpha(SMOKE[0], 120))
        c.put(9, 5, alpha(SMOKE[1], 90))
    return c.img


def _bubble(c, cx, cy, r):
    pix = oval(cx, cy, r, r)
    rim = edge_of(pix)
    fill(c, pix - rim, alpha(VENOM[2], 130))
    fill(c, rim, lambda x, y: VENOM[1] if x + y < cx + cy else VENOM[2])
    c.put(round(cx - r * 0.45 - 0.5), round(cy - r * 0.45 - 0.5), VENOM[0])
    ring_outline(c, pix, VENOM[4])


def poison_life(k):
    """One bubble: it swells as it rises, wobbles, and bursts into
    droplets."""
    c = Canvas(16, 16)
    if k < 5:
        r = [1.3, 1.8, 2.4, 3.0, 3.4][k]
        _bubble(c, 8, 12.5 - k * 1.3, r)
    else:
        spread = [0, 0, 0, 0, 0, 4.0, 5.5, 6.5][k]
        cy = 6.0 + (k - 5)
        for i in range(6):
            a = i * math.tau / 6 + 0.3
            x, y = round(8 + math.cos(a) * spread), round(cy + math.sin(a) * spread * 0.8)
            if k == 5:
                d = {(x, y), (x, y + 1)}
                fill(c, d, lambda px, py: VENOM[1] if py == y else VENOM[2])
                ring_outline(c, d, VENOM[4])
            elif k == 6:
                c.put(x, y, VENOM[1]); c.put(x, y + 1, VENOM[3])
            else:
                c.put(x, y + 1, alpha(VENOM[2], 150))
    return c.img


def bleed_life(k):
    """One drop of blood: it beads, runs long, falls and splashes."""
    c = Canvas(16, 16)
    if k <= 4:
        cx, cy, r, tall = [(8, 4, 1.2, 1.6), (8, 4.6, 1.6, 1.9), (8, 5.4, 2.0, 2.4), (8, 8.5, 1.8, 2.8), (8, 11.5, 1.6, 3.4)][k]
        d = drop(cx, cy, r, tall)
        shade_drop(c, d, cx, cy, r, BLOOD)
    else:
        spread = k - 4
        pool = {(x, 14) for x in range(8 - spread - 1, 8 + spread + 1)} | {(x, 13) for x in range(8 - spread, 8 + spread)}
        fill(c, pool, lambda x, y: BLOOD[1] if y == 13 else BLOOD[2])
        if k < 7:
            for side in (-1, 1):
                x, y = 8 + side * (spread + 1), 12 - (2 if k == 5 else 1)
                c.put(x, y, BLOOD[1])
                pool.add((x, y))
        ring_outline(c, pool, BLOOD[4])
        if k == 7:
            c.img.putalpha(c.img.getchannel("A").point(lambda v: v * 3 // 4))
    return c.img


FLAKES = {
    1: [".#.", "#o#", ".#."],
    2: ["#.#.#", ".###.", "##o##", ".###.", "#.#.#"],
    3: ["#..#..#", ".#.#.#.", "..###..", "###o###", "..###..", ".#.#.#.", "#..#..#"],
    4: ["...#...", "#.###.#", ".#.#.#.", "###o###", ".#.#.#.", "#.###.#", "...#..."],
}


def _flake(c, x, y, size, pal=FROST):
    rows = FLAKES[size]
    h = len(rows)
    pix = set()
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            p = (x + i - h // 2, y + j - h // 2)
            if ch == "#":
                c.put(p[0], p[1], pal[1] if (i + j) % 3 else pal[2])
                pix.add(p)
            elif ch == "o":
                c.put(p[0], p[1], pal[0])
                pix.add(p)
    return pix


def chill_life(k):
    """A snow crystal: it forms from a point, opens its arms, turns,
    twinkles and melts away."""
    c = Canvas(16, 16)
    x, y = 8, 6 + k // 2
    size = [1, 2, 3, 4, 3, 4, 2, 1][k]
    pix = _flake(c, x, y, size)
    if k < 7:
        ring_outline(c, pix, FROST[4])
    if k == 4:
        sparkle(c, x - 5, y - 4, FROST[0], FROST[1], big=False)
    if k == 7:
        c.img.putalpha(c.img.getchannel("A").point(lambda v: v // 2))
    return c.img


def badge(kind):
    """The little sign over the head for a status."""
    c = Canvas(16, 16)
    if kind == "burn":
        _paste_flame(c, 11, 14, 2, base=14, tongues=[(-0.16, 0.72, 0.66), (0.1, 0.96, 0.72)])
    elif kind == "poison":
        d = drop(7, 10, 3.4, 1.9)
        shade_drop(c, d, 7, 10, 3.4, VENOM)
        _bubble(c, 12.5, 4.5, 1.6)
    elif kind == "bleed":
        d = drop(8, 10, 3.6, 2.0)
        shade_drop(c, d, 8, 10, 3.6, BLOOD)
    else:
        pix = _flake(c, 8, 8, 4)
        ring_outline(c, pix, FROST[4])
    return c.img


def chill_crust(k):
    """Frost crusting the ground round the feet: little ice crystals in a
    ring, rime between them, a glint walking round."""
    c = Canvas(48, 20)
    rnd = random.Random(11)
    for i in range(40):
        a = i / 40 * math.tau
        x, y = round(24 + math.cos(a) * 20), round(10 + math.sin(a) * 6.5)
        c.put(x, y, alpha(FROST[2], 170))
        if rnd.random() < 0.5:
            c.put(x + rnd.choice((-1, 1)), y + rnd.choice((0, 1)), alpha(FROST[1], 150))
    solid = set()
    for i in range(12):
        a = (i + 0.5) / 12 * math.tau
        x, y = round(24 + math.cos(a) * 20), round(10 + math.sin(a) * 6.5)
        front = math.sin(a) > 0
        h = 4 if front else 3
        pix = {(x, y - j) for j in range(h)} | ({(x + 1, y), (x + 1, y - 1)} if i % 2 else {(x - 1, y)})
        fill(c, pix, lambda px, py: FROST[0] if py == y - h + 1 else FROST[1] if px <= x else FROST[2])
        solid |= pix
    ring_outline(c, solid, FROST[3])
    a = k / FRAMES * math.tau
    sparkle(c, round(24 + math.cos(a) * 20), round(10 + math.sin(a) * 6.5) - 2, FROST[0], FROST[1], big=False)
    return c.img


def poison_pool(k):
    """A sickly puddle under the feet: a darker rim, a sheen on it, bubbles
    that rise and pop."""
    c = Canvas(48, 20)
    pool = oval(24, 11, 17, 5.5)
    rim = edge_of(pool)
    fill(c, pool - rim, lambda x, y: alpha(VENOM[1], 120) if ((x - 19) / 7) ** 2 + ((y - 9) / 2) ** 2 < 1 else alpha(VENOM[2], 140))
    fill(c, rim, alpha(VENOM[3], 200))
    for x in range(15, 19):
        c.put(x, 8, alpha(VENOM[0], 170))
    for i, (bx, by) in enumerate(((16, 11), (29, 12), (23, 10), (34, 10))):
        step = (k + i * 2) % FRAMES
        if step < 2:
            b = {(bx, by - step), (bx + 1, by - step)}
            fill(c, b, VENOM[1])
            c.put(bx, by - step - 1, VENOM[3]); c.put(bx + 1, by - step - 1, VENOM[3])
        elif step == 2:
            for dx, dy in ((-1, -2), (2, -2), (0, -3), (1, -3)):
                c.put(bx + dx, by + dy, VENOM[0])
    return c.img


if __name__ == "__main__":
    from PIL import Image
    out = sys.argv[1] if len(sys.argv) > 1 else "fx_preview.png"
    z = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    rows = [[f(k) for k in range(FRAMES)] for f in HANDS]
    rows += [[f(k) for k in range(FRAMES)] + [badge(n)] for f, n in ((burn_life, "burn"), (poison_life, "poison"), (bleed_life, "bleed"), (chill_life, "chill"))]
    rows += [[chill_crust(k) for k in range(FRAMES)], [poison_pool(k) for k in range(FRAMES)]]
    W = max(sum(i.width + 2 for i in r) for r in rows)
    H = sum(max(i.height for i in r) + 2 for r in rows)
    img = Image.new("RGBA", (W, H), (58, 70, 58, 255))
    y = 0
    for r in rows:
        x = 0
        for i in r:
            img.alpha_composite(i, (x, y)); x += i.width + 2
        y += max(i.height for i in r) + 2
    img.resize((W * z, H * z), Image.NEAREST).save(out)
    print(out, img.size)

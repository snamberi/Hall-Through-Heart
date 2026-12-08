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
    portal        32 x 40, 8 frames, the swirl in a portal stone
    gate          64 x 120, 8 frames, rows E, D, C, B, A, S, red, chapel
    aura          64 x 72, 8 frames, rows dark (round the body), dread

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


def fade(col, a):
    """A fading pixel is either solid or clearly see-through, never a
    near-solid blend that makes a new colour where it overlaps."""
    return alpha(col, 255) if a >= 200 else alpha(col, min(a, 170))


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


# ----------------------------------------------------- portals and gates

def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def ramp(hexcode):
    """Five tones from one colour: two lighter, the colour, two darker
    leaning violet (shadows cool, never black)."""
    base = C(hexcode)[:3]
    return [mix(base, (255, 255, 255), 0.72), mix(base, (255, 255, 255), 0.38), base,
            mix(base, (40, 16, 60), 0.5), mix(base, (16, 6, 26), 0.78)]


def swirl(nx, ny, k, arms=3, twist=2.4):
    """Where a point falls in a turning spiral, 0..1 across one arm; the
    arms wind one step inward each loop of the animation."""
    r = math.hypot(nx, ny)
    a = math.atan2(ny, nx)
    return (a / math.tau * arms + r * twist - k / FRAMES) % 1.0, r


PORTAL = [C("ffffff"), C("e8c8ff"), C("c08af0"), C("8a50d0"), C("4a2a88"), C("2a1458")]


def portal(k):
    """The swirl in a portal stone: three arms of light winding in to a
    bright eye inside an upright oval, its rim lit, motes drawn in."""
    c = Canvas(32, 40)
    cx, cy, rx, ry = 16, 20, 11, 16
    shape = oval(cx, cy, rx, ry)
    for (x, y) in shape:
        nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
        v, r = swirl(nx, ny, k)
        if r < 0.14:
            col = PORTAL[0]
        elif r < 0.24:
            col = PORTAL[1]
        elif r > 0.86:
            col = PORTAL[2] if nx + ny < -0.2 else PORTAL[3]
        elif v < 0.12:
            col = PORTAL[1]
        elif v < 0.4:
            col = PORTAL[2]
        elif v < 0.62:
            col = PORTAL[3]
        else:
            col = PORTAL[4]
        c.put(x, y, col)
    ring_outline(c, shape, PORTAL[5])
    for i in range(4):
        f = ((k / FRAMES) + i / 4) % 1.0
        a = i * 1.6 - f * 2.4
        r = 0.8 * (1 - f) + 0.2
        c.put(round(cx + math.cos(a) * r * rx), round(cy + math.sin(a) * r * ry), alpha(PORTAL[0], int(140 + 115 * f)))
    return c.img


GATE_RIMS = [
    ("a8a8b0", "a8a8b0"), ("7ad07a", "7ad07a"), ("6aa8f0", "6aa8f0"), ("b07af0", "b07af0"),
    ("f0a050", "f0a050"), ("f05a4a", "f05a4a"), ("a8a8b0", "e0303a"), ("e8bc4a", "c83a48"),
]


def gate(k, inner_hex, rim_hex, snow=False):
    """A gate: a tall torn rift in the air on a scorched patch. Its ragged
    rim, lit on the left, ripples; arms of the rank's colour turn in its
    dark heart round a pale eye; sparks (in a red gate, snow) drift up."""
    c = Canvas(64, 120)
    inner, rim = ramp(inner_hex), ramp(rim_hex)
    cx, top, height, wide = 32, 8, 100, 21
    t = k / FRAMES * math.tau
    # Scorched ground at its foot, lit in the rank's colour near the rift.
    for (x, y) in oval(cx, 111, 29, 6):
        d = ((x + 0.5 - cx) / 29) ** 2 + ((y + 0.5 - 111) / 6) ** 2
        c.put(x, y, (14, 8, 18, int(130 * (1.15 - d))))
    for (x, y) in edge_of(oval(cx, 110, 20, 4)):
        if y >= 109:
            c.put(x, y, alpha(rim[1], 110))
    rnd = random.Random(3)
    jag = [rnd.choice((0, 0, 1, 1, 2, -1)) for _ in range(height)]
    body = {}
    for row in range(height):
        y = top + row
        sh = row / (height - 1)
        half = wide * math.sin(math.pi * sh) ** 0.8 + (jag[row] if 4 < row < height - 4 else 0)
        wob = round(math.sin(t + row * 0.3) * 1.2)
        if half < 1.0:
            continue
        for x in range(round(cx - half + wob), round(cx + half + wob)):
            body[(x, y)] = (x + 0.5 - cx - wob) / wide, (sh - 0.5) * 2
    shape = set(body)
    outer = edge_of(shape)
    second = edge_of(shape - outer)
    for (x, y), (nx, ny) in body.items():
        if (x, y) in outer:
            col = rim[3]
        elif (x, y) in second:
            col = rim[0] if nx < -0.2 and (y + k) % 7 else rim[1] if nx < 0.2 else rim[2]
        else:
            v, r = swirl(nx, ny * 1.15, k, arms=3, twist=2.0)
            night = mix(inner[4], (8, 5, 14), 0.6)
            if r < 0.07:
                col = (246, 242, 255)
            elif r < 0.13:
                col = inner[0]
            elif r > 0.84:
                col = inner[3] if v < 0.5 else inner[4]
            elif v < 0.06:
                col = inner[1]
            elif v < 0.2:
                col = inner[2]
            elif v < 0.3:
                col = inner[3]
            elif v < 0.42:
                col = inner[4]
            else:
                col = night
        c.put(x, y, col + (255,))
    # The rim thickens where a ripple runs down it.
    for (x, y) in outer:
        row = y - top
        if math.sin(t * 2 - row * 0.25) > 0.6:
            for dx in (-1, 1):
                if (x + dx, y) not in shape:
                    c.put(x + dx, y, rim[2] + (255,))
    ring_outline(c, {p for p in ((x, y) for y in range(120) for x in range(64)) if c.get(*p)[3] == 255 and p[1] < 104}, rim[4] + (255,))
    for i in range(12):
        phase = (k / FRAMES * 0.5 + i / 12) % 1.0
        x = round(cx + math.sin(i * 3.1) * 26)
        y = round(top + height - phase * (height + 6))
        if y < 2:
            continue
        a = int(240 * (1 - phase))
        if c.get(x, y)[3] > 0:
            continue
        if snow:
            c.put(x, y, fade((246, 242, 255), a))
            if i % 3 == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if c.get(x + dx, y + dy)[3] == 0:
                        c.put(x + dx, y + dy, fade(inner[0], a * 2 // 3))
        elif i % 3 == 0:
            sparkle(c, x, y, fade(rim[0], a), fade(rim[1], a), big=False)
        else:
            c.put(x, y, fade(rim[0], a))
    return c.img


# ------------------------------------------------------------ body auras

def aura_dark(k):
    """Dark magic wrapped round the body: the violet shadow flame of the
    dark hand, big, licking up behind it; a stain on the ground; licks of
    shadow torn off the top and rising."""
    c = Canvas(64, 72)
    stain = oval(32, 65.5, 18, 3.6)
    fill(c, stain, lambda x, y: alpha(DARK[4], 170) if ((x + 0.5 - 32) / 18) ** 2 + ((y + 0.5 - 65.5) / 3.6) ** 2 < 0.6 else alpha(DARK[3], 130))
    fr = gfire.frame_image(36, 44, k, FRAMES, [(-0.33, 0.62, 0.3), (-0.17, 0.9, 0.34), (0.0, 0.72, 0.3), (0.17, 0.94, 0.34), (0.33, 0.66, 0.3)])
    c.img.alpha_composite(recolour(fr, DARK_FIRE), (14, 66 - 44))
    for i in range(3):
        life = ((k / FRAMES) + i / 3) % 1.0
        x = round(32 + (i - 1) * 10 + math.sin(life * 6) * 2)
        y = round(26 - life * 20)
        piece = gfire.BIG_LICK if life < 0.5 else gfire.SMALL_LICK
        a = int(255 * (1 - life * 0.7))
        for (dx, dy), col in piece.items():
            c.put(x + dx, y + dy, fade(DARK_FIRE[col], a))
    return c.img


DREAD = [C("f0a0c8"), C("c04080"), C("7a1c52"), C("3a0a2a"), C("180410")]


def aura_dread(k):
    """The released dread: a stain of red-black pressure on the ground round
    the feet with a ripple running out through it, and clots of shadow torn
    up off it, lit on top."""
    c = Canvas(64, 72)
    cx, cy, rx, ry = 32, 65, 27, 5.5
    stain = oval(cx, cy, rx, ry)
    for (x, y) in stain:
        d = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
        c.put(x, y, alpha(DREAD[3], 160) if d < 0.65 else alpha(DREAD[4], 120))
    fill(c, edge_of(stain), alpha(DREAD[2], 190))
    grow = k / FRAMES
    if grow > 0.12:
        fill(c, edge_of(oval(cx, cy, rx * grow, ry * grow)), alpha(DREAD[1], int(220 * (1.1 - grow))))
    for i in range(12):
        life = ((k / FRAMES) + i / 12) % 1.0
        side = -1 if i % 2 else 1
        x = round(cx + side * (6 + (i * 5) % 13) + math.sin(life * 5 + i) * 1.5)
        y = round(62 - life * 52)
        size = 3 if life < 0.4 and i % 3 else 2 if life < 0.75 else 1
        a = int(255 * (1 - life) ** 0.6)
        clot = {(x + dx, y + dy) for dx in range(size) for dy in range(size)}
        if size == 3:
            clot -= {(x, y), (x + 2, y + 2)}
        fill(c, clot, lambda px, py: fade(DREAD[0] if py == y and size > 2 else DREAD[1] if px < x + size - 1 else DREAD[2], a))
        if size > 1:
            for (ox, oy) in {(px + dx, py + dy) for (px, py) in clot for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - clot:
                c.put(ox, oy, fade(DREAD[2], a))
    return c.img


# --------------------------------------------------------------- ego aura

# Red and night blue: the pride burning off you.
EGO_RED = [(255, 150, 150), (255, 48, 60), (214, 18, 44), (140, 10, 32), (74, 6, 22)]
EGO_NAVY = [(84, 96, 168), (52, 60, 124), (32, 36, 84), (20, 22, 54)]
EGO_W, EGO_H, EGO_FOOT = 80, 96, 88
# By tier (Proud, Vain, Arrogant, Insufferable): height of the flame, its
# half width, tongues in it, red flames nested inside it, embers.
EGO_TIERS = [(44, 17, 11, 1, 5), (52, 20, 13, 2, 9), (62, 23, 15, 3, 14), (72, 26, 17, 3, 22)]


def _ego_shape(tier, k, sw=1.0, sh=1.0, salt=0):
    """A flame round the body: many narrow tongues with sharp tips. The
    outer ones flare out from the feet first, then turn and shoot straight
    up, so the whole opens like a torn crown of spikes over a tall middle;
    the left side burns taller and wilder than the right. Each tongue
    flickers on its own beat."""
    tall, half, n, _, _ = EGO_TIERS[tier]
    cx = EGO_W / 2
    rnd = random.Random(tier * 31 + salt * 977 + 5)
    sizes = [rnd.uniform(0.92, 1.04) if j % 2 == (n // 2) % 2 else rnd.uniform(0.74, 0.86) for j in range(n // 2 + 1)]
    shape = set()
    # A broad body of flame in the middle that the tongues rise out of.
    beat = math.sin(k / FRAMES * math.tau * 2 + salt)
    body_h = tall * sh * (0.6 + 0.05 * beat)
    for r in range(int(body_h)):
        t = r / body_h
        w = half * sw * 0.58 * (1 - t) ** 0.9
        y = EGO_FOOT - 1 - r
        for x in range(int(cx - w - 1), int(cx + w + 2)):
            if abs(x + 0.5 - cx) <= w + 0.35:
                shape.add((x, y))
    for i in range(n):
        f = (i / (n - 1) - 0.5) * 2
        side = -1 if f < 0 else 1
        seed = rnd.uniform(0, math.tau)
        beat = math.sin(k / FRAMES * math.tau * (1 + i % 2) + seed)
        # The left (proud) side reaches higher and flares wider.
        lean = 1 + 0.34 * abs(f) ** 0.7 if f < 0 else 1 - 0.16 * abs(f)
        h = tall * sh * (1.0 - 0.5 * abs(f) ** 2.0) * (0.86 + 0.14 * beat) * sizes[min(i, n - 1 - i)] * lean
        if abs(f) < 0.2:
            h = max(h, tall * sh * (0.92 + 0.08 * beat))
        bx = cx + f * half * sw * 0.68
        out = abs(f) * half * sw * (0.4 if f < 0 else 0.3)
        sway = math.sin(k / FRAMES * math.tau + seed) * 1.2
        hw = half * sw * rnd.uniform(0.18, 0.25) * (1.1 if f < 0 else 1.0)
        rows = int(h)
        for r in range(rows):
            t = r / rows
            if abs(f) < 0.2:
                c = bx + (cx - bx) * t + (sway - half * sw * 0.12) * t * t
            else:
                # Out from the body, then up.
                c = bx + side * out * (1 - (1 - min(t / 0.55, 1.0)) ** 2) + sway * t * t
            w = hw * (1 - t) ** 1.05
            y = EGO_FOOT - 1 - r
            for x in range(int(c - w - 1), int(c + w + 2)):
                if abs(x + 0.5 - c) <= w + 0.35 and 0 < x < EGO_W - 1 and y > 0:
                    shape.add((x, y))
    return shape


# A lighter crimson caught along the lit edges of the red spikes.
EGO_CRIMSON = (255, 96, 112)


def _ego_spiral(tier, k, back, front):
    """Thin threads of energy winding up round the body: where a thread
    passes in front it is drawn on the front sheet (over the player), where
    it goes round the back on the flame behind, so the aura has depth."""
    tall, half, _, _, _ = EGO_TIERS[tier]
    cx = EGO_W / 2
    rnd = random.Random(tier * 53 + 11)
    span = 0.07 + 0.01 * tier
    for s in range(1 + tier // 2):
        start = rnd.random()
        turn0 = rnd.uniform(0, math.tau)
        head = (k / FRAMES + start) % 1.0
        drawn = set()
        for j in range(200):
            back_by = j * 0.0015
            life = head - back_by
            if life < 0.04 or back_by > span:
                break
            # Wider round the middle of the body than at the feet or head.
            radius = half * (0.42 + 0.22 * math.sin(math.pi * min(life * 1.2, 1.0)))
            theta = turn0 + life * math.tau * 2.2
            x = int(cx + radius * math.sin(theta))
            y = int(EGO_FOOT - 4 - life * tall * 0.9)
            if (x, y) in drawn or not (0 < x < EGO_W - 1 and 0 < y < EGO_H - 1):
                continue
            drawn.add((x, y))
            fresh = back_by / span
            col = EGO_RED[0] if fresh < 0.12 else EGO_RED[1] if fresh < 0.7 else EGO_RED[2]
            a = 255 if fresh < 0.7 and life < 0.88 else 150
            if math.cos(theta) > 0:
                _ego_put(front, x, y, col, a)
            elif back.get(x, y)[3] > 0:
                _ego_put(back, x, y, col, a)


_EGO_CACHE = {}


def _ego_put(c, x, y, col, a):
    """A fading pixel of the aura: see-through only over nothing; over the
    flame it is solid or left out, so no blend makes a new colour."""
    if c.get(x, y)[3] > 0:
        if a >= 120:
            c.put(x, y, col + (255,))
        return
    c.put(x, y, fade(col, a))


def _ego_frames(tier, k):
    """The ego aura for one tier and frame: (behind the body, in front)."""
    if (tier, k) in _EGO_CACHE:
        return _EGO_CACHE[(tier, k)]
    c = Canvas(EGO_W, EGO_H)
    front = Canvas(EGO_W, EGO_H)
    tall, half, n, red, embers = EGO_TIERS[tier]
    cx = EGO_W // 2
    # The ground splash: night blue round a red glow.
    gx = half + 8
    for (x, y) in oval(cx, EGO_FOOT, gx, 4.5):
        d = math.hypot((x + 0.5 - cx) / gx, (y + 0.5 - EGO_FOOT) / 4.5)
        c.put(x, y, alpha(EGO_NAVY[3], 150) if d > 0.7 else alpha(EGO_RED[4], 200))

    def edge(shape):
        return {p for p in shape if any((p[0] + dx, p[1] + dy) not in shape for dx, dy in ((1, 0), (-1, 0), (0, -1)))}
    outer = _ego_shape(tier, k)
    e0 = edge(outer)
    for (x, y) in outer:
        col = (EGO_NAVY[1] if x < cx else EGO_NAVY[2]) if (x, y) in e0 else EGO_NAVY[3]
        c.put(x, y, col + (255,))
    # Red flames nested inside, each a bright jagged edge over a darker
    # fill, so their spikes stack up inside one another; a lighter crimson
    # runs in from the lit (left) side of some of their edges.
    mid = outer
    layers = [(0.8, 0.86, EGO_RED[4]), (0.6, 0.7, EGO_RED[4]), (0.4, 0.52, EGO_RED[4])][:red]
    for n_, (sw, sh, inside) in enumerate(layers):
        layer = _ego_shape(tier, (k + 3 + n_ * 2) % FRAMES, sw, sh, n_ + 1) & outer
        el = edge(layer)
        for (x, y) in layer:
            col = (EGO_RED[1] if x <= cx else EGO_RED[2]) if (x, y) in el else inside
            c.put(x, y, col + (255,))
        for (x, y) in layer - el:
            if n_ == 0 and (x - 1, y) in el and (x - 2, y) not in layer and ((y + k // 2) // 3) % 3 == 0:
                c.put(x, y, EGO_CRIMSON + (255,))
        if n_ == 0:
            mid = layer
    # Bright streaks running up through the dark red, new ones every frame.
    rnd = random.Random(tier * 101 + k)
    for i in range(2 + tier):
        x = cx + rnd.randint(-half // 2, half // 2)
        y = EGO_FOOT - 2
        for step in range(int(tall * 0.55)):
            y -= 1
            if step % 5 == 4:
                x += rnd.choice((-1, 1))
            if (x, y) in mid and c.get(x, y)[:3] in (EGO_RED[4], EGO_RED[3]):
                c.put(x, y, EGO_RED[1] + (255,))
    # A thin broken ring of energy round the feet, its dashes running round;
    # its near half is on the front sheet, before the feet.
    rx, ry = half * 0.62 + 5, 3.5
    for (x, y) in edge_of(oval(cx, EGO_FOOT - 0.5, rx, ry)):
        ang = math.atan2((y + 0.5 - EGO_FOOT + 0.5) / ry, (x + 0.5 - cx) / rx)
        if (ang / math.tau * 9 + k / FRAMES) % 1.0 < 0.58:
            col = EGO_RED[0] if (ang / math.tau * 9 + k / FRAMES) % 1.0 < 0.12 else EGO_RED[1]
            (front if y + 0.5 >= EGO_FOOT - 0.5 else c).put(x, y, col + (255,))
    _ego_spiral(tier, k, c, front)
    # Embers rising off it: thin streaks, a bright head and a fading tail,
    # drifting outward as they climb. One in four passes before the body.
    rnd = random.Random(tier * 17 + 3)
    for i in range(embers):
        life = ((k / FRAMES) + rnd.random()) % 1.0
        side = rnd.choice((-1, 1))
        x0 = cx + side * rnd.uniform(half * 0.3, half + 6)
        x = round(x0 + side * life * rnd.uniform(2, 7))
        y = round(EGO_FOOT - 6 - life * tall * rnd.uniform(0.6, 1.0))
        length = 2 + (i + tier) % 3
        target = front if i % 4 == 0 and abs(x - cx) < half * 0.5 else c
        a = int(255 * (1 - life) ** 0.5)
        for j in range(length + 1):
            yy = y + j
            if not (1 <= yy < EGO_FOOT - 2 and 0 < x < EGO_W - 1):
                continue
            if target is c and c.get(x, yy)[3] > 0 and c.get(x, yy)[:3] not in (EGO_NAVY[3], EGO_RED[4]):
                continue
            col = (EGO_RED[0] if i % 3 == 0 else EGO_RED[1]) if j == 0 else EGO_RED[1] if j < length else EGO_RED[2]
            _ego_put(target, x, yy, col, a if j < length else min(a, 150))
    _EGO_CACHE[(tier, k)] = (c.img, front.img)
    return c.img, front.img


def ego_aura(tier, k):
    """Pride made visible, behind the body: a tall torn flame flaring out
    from the feet and up to a point over the head, taller and wilder on the
    left. Night blue outside, red flames nested within, a dark heart within
    those, each edged with a bright line (a lighter crimson along the lit
    edges) so their spikes show; a red glow on the ground with a broken ring
    of energy running round it; threads of energy winding up round the
    body; thin embers rising. Taller, wider and redder by tier."""
    return _ego_frames(tier, k)[0]


def ego_aura_front(tier, k):
    """What of the ego aura passes before the body: the near half of the
    ring at the feet, the threads where they wind round the front, and a
    few rising embers. Drawn over the player."""
    return _ego_frames(tier, k)[1]


# ------------------------------------------------------------ projectiles

# A shot in flight, 24 x 24, its middle where the shot is. Drawn in 16
# directions (0 = flying right, then clockwise a sixteenth of a turn at a
# time; y runs down the screen) and 4 frames each, so it is never a turned
# picture. Rows: arrow, arcane orb, fireball, frost shard.
SHOT = 24
SHOT_DIRS = 16
SHOT_FRAMES = 4
ARCANE = [C("f4e8ff"), C("c8a4ff"), C("9a6af0"), C("6a40c8"), C("2e1a66")]
WOOD = [C("c89a62"), C("8a6038"), C("4e3220")]
STEEL = [C("ffffff"), C("dfe6ee"), C("9aa6b4"), C("3c4658")]
FLETCH = [C("e06058"), C("a83a3a"), C("5a1a20")]
ICE = [C("ffffff"), C("c8f0ff"), C("7ac8f0"), C("3a8ad0"), C("1a4a7a")]


def _shot_frame():
    return Canvas(SHOT, SHOT)


def _axes(d):
    a = d / SHOT_DIRS * math.tau
    return math.cos(a), math.sin(a)


def _local(d):
    """Pixel -> (u along the flight, v across it), for every pixel."""
    ca, sa = _axes(d)
    m = SHOT / 2
    for y in range(SHOT):
        for x in range(SHOT):
            px, py = x + 0.5 - m, y + 0.5 - m
            yield x, y, px * ca + py * sa, -px * sa + py * ca


def _at(d, u, v):
    ca, sa = _axes(d)
    m = SHOT / 2
    return m + u * ca - v * sa, m + u * sa + v * ca


def _pix(d, u, v):
    """The whole pixel a point of the shot falls in."""
    x, y = _at(d, u, v)
    return int(math.floor(x)), int(math.floor(y))


def _lit(d, v):
    """Is this side of the shot (v across it) toward the light, up and left?"""
    ca, sa = _axes(d)
    return v * (sa - ca) > 0.05 or (abs(sa - ca) <= 0.05 and v < 0)


def _line(x0, y0, x1, y1):
    """Whole pixels along a line, one per step of its longer axis."""
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    out = []
    for i in range(n + 1):
        t = i / max(n, 1)
        p = (int(math.floor(x0 + (x1 - x0) * t)), int(math.floor(y0 + (y1 - y0) * t)))
        if not out or out[-1] != p:
            out.append(p)
    return out


def _outline(c, pix, colour):
    for (x, y) in {(x + dx, y + dy) for (x, y) in pix for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - pix:
        if 0 < x < SHOT - 1 and 0 < y < SHOT - 1 and c.get(x, y)[3] == 0:
            c.put(x, y, colour + (255,))


def shot_arrow(d, k):
    """An arrow: a steel head with barbs, a wooden shaft lit on one side,
    red fletching at the back, and dashes of air streaming off it."""
    c = _shot_frame()
    # The air it parts, dashes running back.
    for i in range(3):
        u = -11 - ((i * 3 + k) % 4) - i * 2.5
        x, y = _pix(d, u, (i - 1) * 1.5)
        if 0 < x < SHOT - 1 and 0 < y < SHOT - 1:
            c.put(x, y, alpha(C("ffffff"), 110))
    # The shaft: a light line and a darker one on its shaded side.
    sx0, sy0 = _at(d, -8, 0)
    sx1, sy1 = _at(d, 4, 0)
    shaft = _line(sx0, sy0, sx1, sy1)
    ca, sa = _axes(d)
    # One pixel to the shaded side, along whichever screen axis is across it.
    off = (0, 1) if abs(ca) >= abs(sa) else (1 if sa > 0 else -1, 0)
    if abs(ca) >= abs(sa) and _lit(d, 1):
        off = (0, -1)
    dark = set()
    for (x, y) in shaft:
        dark.add((x + off[0], y + off[1]))
    for (x, y) in dark - set(shaft):
        c.put(x, y, WOOD[2] + (255,))
    for (x, y) in shaft:
        c.put(x, y, WOOD[0] + (255,))
    # The head.
    head = set()
    for x, y, u, v in _local(d):
        if 3.2 <= u <= 9.2 and abs(v) <= (9.2 - u) * 0.42 + 0.2:
            head.add((x, y))
    for (x, y) in head:
        u = (x + 0.5 - SHOT / 2) * ca + (y + 0.5 - SHOT / 2) * sa
        v = -(x + 0.5 - SHOT / 2) * sa + (y + 0.5 - SHOT / 2) * ca
        col = STEEL[0] if u > 7.4 else STEEL[1] if _lit(d, v) or abs(v) < 0.5 else STEEL[2]
        c.put(x, y, col + (255,))
    _outline(c, head, STEEL[3])
    # Fletching: two vanes swept back.
    for side in (-1, 1):
        for start in (-5.0, -6.5):
            fx0, fy0 = _at(d, start, side * 0.6)
            fx1, fy1 = _at(d, start - 3.0, side * 2.6)
            for (x, y) in _line(fx0, fy0, fx1, fy1):
                if c.get(x, y)[:3] != WOOD[0]:
                    c.put(x, y, (FLETCH[0] if _lit(d, side) else FLETCH[1]) + (255,))
    vanes = {(x, y) for y in range(SHOT) for x in range(SHOT) if c.get(x, y)[:3] in (FLETCH[0], FLETCH[1])}
    _outline(c, vanes, FLETCH[2])
    return c.img


def shot_arcane(d, k):
    """An orb of raw magic: a dark violet rim, a body lit on its upper left,
    a white heart that throbs; two threads of it twist away behind, and two
    motes circle it."""
    c = _shot_frame()
    beat = (0, 1, 0, -1)[k]
    # The twisting threads behind.
    for strand in (0, 1):
        pts = []
        for i in range(20):
            u = -2.5 - i * 0.4
            v = 1.7 * math.sin(u * 0.85 + k * math.pi / 2 + strand * math.pi) * (1 + u / 14)
            x, y = _at(d, u, v)
            pts.append((int(math.floor(x)), int(math.floor(y))))
        for i, (x, y) in enumerate(pts):
            if 0 < x < SHOT - 1 and 0 < y < SHOT - 1 and c.get(x, y)[3] == 0:
                col = ARCANE[1 + strand] if i < 13 else ARCANE[3]
                c.put(x, y, fade(col, 255 if i < 15 else 150))
    body = set()
    r = 3.4 + 0.3 * beat
    for x, y, u, v in _local(d):
        if math.hypot(u - 1, v) <= r:
            body.add((x, y))
    for (x, y) in body:
        u = (x + 0.5 - SHOT / 2)
        w = (y + 0.5 - SHOT / 2)
        hx, hy = _at(d, 1, 0)
        ox, oy = x + 0.5 - hx, y + 0.5 - hy
        col = ARCANE[2]
        if ox + oy < -1.2:
            col = ARCANE[1]
        if ox + oy > 2.6:
            col = ARCANE[3]
        c.put(x, y, col + (255,))
    hx, hy = _at(d, 1, 0)
    heart = [(int(hx - 0.5), int(hy - 0.5))]
    if k % 2 == 0:
        heart += [(int(hx + 0.5), int(hy - 0.5)), (int(hx - 0.5), int(hy + 0.5))]
    for (x, y) in heart:
        c.put(x, y, ARCANE[0] + (255,))
    _outline(c, body, ARCANE[4])
    # Two motes circling.
    for m in (0, 1):
        a = k / SHOT_FRAMES * math.tau + m * math.pi
        x, y = int(math.floor(hx + 5.6 * math.cos(a))), int(math.floor(hy + 5.6 * math.sin(a) * 0.8))
        if c.get(x, y)[3] == 0:
            c.put(x, y, ARCANE[0] + (255,))
    return c.img


def shot_fire(d, k):
    """A fireball: a round head whose colours deepen from a pale core to a
    red rim, flames streaming back off it and licking, sparks flying off."""
    c = _shot_frame()
    ph = k * math.pi / 2
    shape = set()
    for x, y, u, v in _local(d):
        if math.hypot(u - 1.2, v) <= 3.6 + 0.25 * math.sin(ph):
            shape.add((x, y))
        elif -9.6 <= u <= 1.2:
            t = (1.2 - u) / 10.8
            w = 3.4 * (1 - t) ** 0.65 + 0.4 * math.sin(u * 1.1 + ph) * (1 - t)
            mid = 0.6 * math.sin(u * 0.5 + ph) * t
            if abs(v - mid) <= w:
                shape.add((x, y))
    # Depth inward from the edge.
    depth = {}
    frontier = [p for p in shape if any((p[0] + dx, p[1] + dy) not in shape for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for p in frontier:
        depth[p] = 0
    i = 0
    while i < len(frontier):
        p = frontier[i]; i += 1
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (p[0] + dx, p[1] + dy)
            if q in shape and q not in depth:
                depth[q] = depth[p] + 1
                frontier.append(q)
    ca, sa = _axes(d)
    tones = [gfire.RED, gfire.ORANGE, gfire.YELLOW, gfire.CORE]
    for (x, y), dep in depth.items():
        u = (x + 0.5 - SHOT / 2) * ca + (y + 0.5 - SHOT / 2) * sa
        cap = 3 if u > -1.5 else 2 if u > -4.5 else 1 if u > -7.5 else 0
        c.put(x, y, tones[min(dep, cap)] + (255,))
    _outline(c, shape, gfire.DEEP)
    # Sparks thrown off behind.
    rnd = random.Random(d * 7 + k)
    for i in range(2):
        x, y = _pix(d, rnd.uniform(-12, -7), rnd.uniform(-4, 4))
        if 0 < x < SHOT - 1 and 0 < y < SHOT - 1 and c.get(x, y)[3] == 0:
            c.put(x, y, gfire.SPARK[i] + (255,))
    return c.img


def shot_frost(d, k):
    """A shard of ice: a long crystal with a sharp point, its lit facet pale
    and its shaded one blue, a white ridge down its spine and a glint that
    runs along it; frost motes left glittering behind."""
    c = _shot_frame()
    pts = [(8.8, 0), (1.6, 2.6), (-5.0, 1.7), (-6.0, 0.7), (-6.0, -0.7), (-5.0, -1.7), (1.6, -2.6)]
    poly = [_at(d, u, v) for u, v in pts]
    shape = polygon(poly)
    ca, sa = _axes(d)
    glint = 6 - k * 3.2
    for (x, y) in shape:
        u = (x + 0.5 - SHOT / 2) * ca + (y + 0.5 - SHOT / 2) * sa
        v = -(x + 0.5 - SHOT / 2) * sa + (y + 0.5 - SHOT / 2) * ca
        col = ICE[1] if _lit(d, v) else ICE[3]
        if abs(v) < 0.55:
            col = ICE[0] if abs(u - glint) < 1.2 or u > 6 else ICE[2]
        c.put(x, y, col + (255,))
    _outline(c, shape, ICE[4])
    rnd = random.Random(d * 5 + k * 13)
    for i in range(3):
        x, y = _pix(d, -9 - i * 2.2 - rnd.random() * 1.5, rnd.uniform(-2.5, 2.5))
        if 0 < x < SHOT - 1 and 0 < y < SHOT - 1 and c.get(x, y)[3] == 0:
            c.put(x, y, fade(ICE[1] if i == 0 else ICE[2], 255 if i == 0 else 150))
    return c.img


SHOTS = [shot_arrow, shot_arcane, shot_fire, shot_frost]


def projectile_rows():
    return [[f(d, k) for d in range(SHOT_DIRS) for k in range(SHOT_FRAMES)] for f in SHOTS]


if __name__ == "__main__":
    from PIL import Image
    out = sys.argv[1] if len(sys.argv) > 1 else "fx_preview.png"
    z = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    rows = [[f(k) for k in range(FRAMES)] for f in HANDS]
    rows += [[f(k) for k in range(FRAMES)] + [badge(n)] for f, n in ((burn_life, "burn"), (poison_life, "poison"), (bleed_life, "bleed"), (chill_life, "chill"))]
    rows += [[chill_crust(k) for k in range(FRAMES)], [poison_pool(k) for k in range(FRAMES)]]
    if "--shots" in sys.argv:
        rows = [[f(d, 0) for d in range(SHOT_DIRS)] for f in SHOTS] + [[f(2, k) for k in range(SHOT_FRAMES)] for f in SHOTS]
    if "--ego" in sys.argv:
        def both(t, k):
            img = ego_aura(t, k).copy()
            img.alpha_composite(ego_aura_front(t, k))
            return img
        rows = [[both(t, k) for k in range(FRAMES)] for t in range(4)]
    if "--group3" in sys.argv:
        rows = [[portal(k) for k in range(FRAMES)]] + [[gate(k, a, b, snow=(i == 6)) for k in range(FRAMES)] for i, (a, b) in enumerate(GATE_RIMS[:2] + GATE_RIMS[6:])] + \
            [[aura_dark(k) for k in range(FRAMES)], [aura_dread(k) for k in range(FRAMES)]]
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

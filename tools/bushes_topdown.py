#!/usr/bin/env python3
"""Bushes redrawn in the style of the grand trees (texture pass, phase 6).

A bush is a mound of big rounded leaf lobes (tools/trees_topdown.py's
lobe): scalloped edges, a lit crescent on the upper left, a shaded
underside, leaf marks, the lobes at the back a tone darker, all inside one
dark outline. Each kind adds its own touch: berries with a glint, snow
lying on the tops of the lobes, thorny twigs poking out, a dry shrub of
fewer, smaller lobes on bare stems, spores on the fungal bush.

Sway is drawn: four frames down each column (at rest, leaning right, at
rest with the leaves fluttered, leaning left), the top lobes moving a
pixel, the base staying put. Writes cells 14-19 of
assets/sprites/flora_tall.png (64 x 96 cells, four frames stacked).

Run: python3 tools/bushes_topdown.py
"""
import math
import os
import random

from PIL import Image

from generate_flora import Canvas, C
from trees_topdown import lobe, SUMMER

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sprites")
W, H = 64, 96
BASE = 89
SWAY = [0, 1, 0, -1]


def five(light, mid, dark):
    l, m, d = C(light), C(mid), C(dark)
    hi = tuple(min(255, int(v + (255 - v) * 0.4)) for v in l[:3]) + (255,)
    deep = tuple(int(v * 0.68) for v in d[:3]) + (255,)
    return [deep, d, m, l, hi]


def shadow(c, rx=21):
    for y in range(BASE - 3, BASE + 4):
        for x in range(32 - rx, 32 + rx + 1):
            u, v = (x - 32) / rx, (y - BASE) / 3.5
            if u * u + v * v <= 1:
                c.img.putpixel((x, y), (0, 0, 0, 80))


def mound(seed, size=1.0):
    """Lobes (cx, cy, r, depth) for a rounded bush, back row first."""
    r = random.Random(seed)
    s = size
    lobes = [
        (32 + r.randint(-2, 2), BASE - 17 * s, 10 * s, 1),
        (21 + r.randint(-1, 1), BASE - 12 * s, 8 * s, 1),
        (43 + r.randint(-1, 1), BASE - 12 * s, 8 * s, 1),
        (26 + r.randint(-1, 1), BASE - 8 * s, 9 * s, 0),
        (39 + r.randint(-1, 1), BASE - 7 * s, 9 * s, 0),
        (32, BASE - 12 * s, 9 * s, 0),
    ]
    if r.random() < 0.5:
        lobes.append((14, BASE - 5 * s, 6 * s, 0))
    if r.random() < 0.5:
        lobes.append((50, BASE - 5 * s, 6 * s, 0))
    return lobes


def draw_lobes(c, lobes, tones, seed, sway, flutter):
    for k, (cx, cy, rad, depth) in enumerate(sorted(lobes, key=lambda q: (-q[3], q[1]))):
        lift = max(0.0, (BASE - cy) / 18.0)
        dx = round(sway * min(1.0, lift))
        lobe(c, cx + dx, cy, rad, tones, seed * 31 + k, depth, bumps=9, flutter=flutter)


def twigs(c, seed, count, thorns=False, sway=0):
    r = random.Random(seed)
    bark = [C("2e2018"), C("4a3626"), C("6b4f36")]
    for _ in range(count):
        x0 = 32 + r.randint(-8, 8)
        ang = r.uniform(-2.6, -0.55)
        length = r.randint(12, 22)
        for s in range(length):
            px = x0 + math.cos(ang) * s + sway * (s / length)
            py = BASE - 1 + math.sin(ang) * s
            c.put(px, py, bark[2] if s % 4 == 0 else bark[1])
            if thorns and s % 4 == 2:
                c.put(px + 1, py - 1, C("e0d6bc"))
                c.put(px - 1, py - 1, C("a89c82"))


def berries(c, colour, seed, count=9):
    r = random.Random(seed)
    b = five(*colour)
    placed = 0
    for _ in range(200):
        if placed >= count:
            break
        x, y = r.randrange(14, 50), r.randrange(BASE - 26, BASE - 3)
        if all((x + dx, y + dy) in c.filled for dx in (-1, 0, 1, 2) for dy in (-1, 0, 1, 2)):
            c.put(x, y, b[3]); c.put(x + 1, y, b[2]); c.put(x, y + 1, b[1]); c.put(x + 1, y + 1, b[0])
            c.put(x, y, b[4])
            placed += 1


def snow_caps(c):
    for x in range(c.w):
        col = [y for y in range(c.h) if (x, y) in c.filled]
        if not col:
            continue
        top = min(col)
        c.put(x, top, C("ffffff"))
        c.put(x, top + 1, C("e8eef6"))
        if x % 3:
            c.put(x, top + 2, C("b8c8da"))
    # And on the tops of the front lobes, where they overhang the back ones.
    for (x, y) in list(c.filled):
        if (x, y - 1) in c.filled and c.img.getpixel((x, y - 1)) == C("0c0a10"):
            pass


def spores(c, seed, colour):
    r = random.Random(seed)
    for _ in range(16):
        x, y = r.randrange(12, 52), r.randrange(BASE - 28, BASE - 2)
        if (x, y) in c.filled:
            c.put(x, y, colour)
            if r.random() < 0.4:
                c.put(x + 1, y, colour)


def finish(c):
    c.outline()
    return c.img


def bush(tones, seed, sway, flutter, kind="plain"):
    c = Canvas(W, H)
    shadow(c, 21 if kind != "dry" else 16)
    if kind == "dry":
        twigs(c, seed, 10, sway=sway)
        lobes = [(24, BASE - 15, 6, 1), (40, BASE - 17, 6, 1), (32, BASE - 10, 7, 0), (20, BASE - 6, 5, 0), (44, BASE - 6, 5, 0)]
    else:
        if kind == "thorn":
            twigs(c, seed, 7, thorns=True, sway=sway)
        lobes = mound(seed)
    draw_lobes(c, lobes, tones, seed, sway, flutter)
    if kind == "thorn":
        # Thorny tips poking out through the leaves.
        r = random.Random(seed + 3)
        for _ in range(8):
            x, y = r.randrange(14, 50), r.randrange(BASE - 28, BASE - 6)
            if (x, y) in c.filled and (x, y - 2) not in c.filled:
                c.put(x, y - 1, C("5a4030"))
                c.put(x, y - 2, C("e0d6bc"))
    if kind == "berry":
        berries(c, ("f07070", "c0303a", "701820"), seed)
    if kind == "thorn":
        berries(c, ("f4ecc8", "d8c890", "a89860"), seed + 1, 6)
    if kind == "fungal":
        spores(c, seed, C("f8d8f0"))
    if kind == "snow":
        snow_caps(c)
    return finish(c)


BUSHES = {
    14: (SUMMER, 7, "plain"),
    15: (SUMMER, 9, "berry"),
    16: (five("5a7c78", "3d5a58", "2a4040"), 10, "snow"),
    17: (five("8a7a4a", "6a5a34", "4a3e24"), 12, "thorn"),
    18: (five("b8aa7a", "8a7a50", "64583a"), 13, "dry"),
    19: (five("d080b0", "a04878", "6c2c52"), 14, "fungal"),
}


def main():
    path = os.path.join(ROOT, "flora_tall.png")
    sheet = Image.open(path).convert("RGBA")
    for cell, (tones, seed, kind) in BUSHES.items():
        for frame, s in enumerate(SWAY):
            img = bush(tones, seed, s, 1 if frame == 2 else 0, kind)
            sheet.paste((0, 0, 0, 0), (cell * W, frame * H, cell * W + W, frame * H + H))
            sheet.paste(img, (cell * W, frame * H))
    sheet.save(path)
    print("bushes redrawn:", len(BUSHES))


if __name__ == "__main__":
    main()

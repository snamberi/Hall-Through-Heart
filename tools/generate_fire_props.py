#!/usr/bin/env python3
"""Draws the props that burn as whole animated pictures:
assets/sprites/fire_props.png, one row per prop, six 64 px frames each
(the decorations' own framing: the prop's foot on row 54).

Before, these props were a still picture with a flame laid over it,
which never sat right (and some had a flame painted in as well). Now
each frame is the whole prop: its own art with the painted flame taken
out, then a fire drawn into it pixel by pixel for that frame (tongues
that sway and reach, a white-gold heart, orange body, red tips), the
prop's own surfaces lit warm by the fire and flickering with it, and for
the big fires a few sparks lifting off.

Rows, in order: brazier, lantern, candles, torch, wall torch, fireplace,
campfire, altar.

Run from the project folder:  python3 tools/generate_fire_props.py
"""
import math
import os

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sprites")
FRAMES = 6
SIZE = 64

CORE = (255, 248, 206)
YELLOW = (255, 214, 82)
ORANGE = (255, 146, 44)
RED = (222, 74, 30)
DEEP = (150, 34, 18)
COAL = (92, 26, 16)
EMBER = (200, 70, 30)
SOOT = (30, 22, 18)
WARM = (255, 186, 112)

# Each prop: where its art is, which painted flames to take out, and the
# fires to draw. A fire: (x, y of its base in the frame, height, width,
# tongues, sparks). "clear" boxes: (x0, y0, x1, y1, fill) where fill is
# None (transparent), "coal" or "soot".
PROPS = [
    {"name": "brazier", "sheet": "decor.png", "index": 3,
     "clear": [(18, 14, 46, 28, None), (18, 28, 46, 34, "coal")],
     "fires": [(32, 30, 17, 14, 3, True), (24, 31, 9, 6, 1, False), (40, 31, 9, 6, 1, False)]},
    {"name": "lantern", "sheet": "decor.png", "index": 10, "clear": [],
     "fires": [(32, 24, 7, 4, 1, False)], "glass": (26, 13, 38, 26)},
    {"name": "candles", "sheet": "decor.png", "index": 18, "clear": [],
     "fires": [(24, 39, 7, 4, 1, False), (31, 33, 8, 4, 1, False), (38, 41, 7, 4, 1, False), (28, 44, 6, 3, 1, False)]},
    {"name": "torch", "sheet": "decor.png", "index": 27,
     "clear": [(24, 4, 40, 20, None)],
     "fires": [(32, 21, 14, 8, 2, False)]},
    {"name": "wall_torch", "sheet": "decor.png", "index": 89, "clear": [],
     "fires": [(32, 15, 12, 7, 2, False)]},
    {"name": "fireplace", "sheet": "decor.png", "index": 28,
     "clear": [(18, 40, 46, 60, "soot")],
     "fires": [(32, 57, 15, 18, 4, True), (16, 14, 5, 3, 1, False), (50, 14, 5, 3, 1, False)]},
    {"name": "campfire", "sheet": "props.png", "index": 11, "clear": [],
     "fires": [(32, 50, 20, 15, 4, True)]},
    {"name": "altar", "sheet": "props.png", "index": 4, "clear": [],
     "fires": [(32, 28, 12, 7, 2, False)]},
]


def is_flame_colour(c):
    r, g, b, a = c
    return a > 0 and r > 190 and 70 < g < 235 and b < 120 and r - b > 110


def clear_painted(img, boxes):
    px = img.load()
    for x0, y0, x1, y1, fill in boxes:
        for y in range(y0, y1):
            for x in range(x0, x1):
                if not is_flame_colour(px[x, y]):
                    continue
                if fill is None:
                    px[x, y] = (0, 0, 0, 0)
                elif fill == "coal":
                    px[x, y] = (EMBER if (x * 7 + y * 3) % 5 == 0 else COAL) + (255,)
                else:
                    px[x, y] = SOOT + (255,)


def flame_pixels(cx, base, height, width, tongues, frame):
    """The fire for one frame: {(x, y): colour}."""
    out = {}
    rank = {DEEP: 0, RED: 1, ORANGE: 2, YELLOW: 3, CORE: 4}
    phase = 2.0 * math.pi * frame / FRAMES
    for j in range(tongues):
        spread = 0.0 if tongues == 1 else (j / (tongues - 1) - 0.5) * width * 0.55
        seed = j * 1.7 + 0.6
        tall = height * (1.0 if j == tongues // 2 else 0.72) * (1.0 + 0.16 * math.sin(phase + seed))
        wide = width * (0.62 if tongues > 1 else 1.0)
        rows = max(int(round(tall)), 2)
        for r in range(rows):
            t = r / rows
            half = wide / 2.0 * (1.0 - t) ** 0.6 * (1.0 + 0.12 * math.sin(phase * 2 + seed + t * 4))
            sway = math.sin(phase + seed + t * 2.6) * t * wide * 0.32
            centre = cx + spread + sway
            y = base - r
            x0 = int(math.floor(centre - half))
            x1 = int(math.ceil(centre + half))
            for x in range(x0, x1 + 1):
                d = abs(x - centre) / max(half, 0.6)
                if d > 1.15:
                    continue
                if t > 0.82:
                    colour = RED if d < 0.7 else DEEP
                elif t < 0.38 and d < 0.42:
                    colour = CORE
                elif t < 0.7 and d < 0.66:
                    colour = YELLOW
                elif d < 0.9:
                    colour = ORANGE
                else:
                    colour = RED
                old = out.get((x, y))
                if old is None or rank[colour] > rank[old]:
                    out[(x, y)] = colour
    return out


def light(img, cx, cy, reach, strength):
    px = img.load()
    for y in range(SIZE):
        for x in range(SIZE):
            c = px[x, y]
            if c[3] == 0:
                continue
            d = math.hypot(x - cx, (y - cy) * 1.2)
            if d > reach:
                continue
            k = strength * (1.0 - d / reach) ** 1.6
            px[x, y] = tuple(int(c[i] + (WARM[i] - c[i]) * k) for i in range(3)) + (c[3],)


def frame_of(prop, base, frame):
    img = base.copy()
    flicker = 0.85 + 0.15 * math.sin(2.0 * math.pi * frame / FRAMES * 2 + 0.7)
    for cx, by, height, width, tongues, sparks in prop["fires"]:
        light(img, cx, by - height * 0.45, height * 1.9 + 6, 0.32 * flicker)
    if "glass" in prop:
        # The lantern's panes glow with the flame behind them.
        x0, y0, x1, y1 = prop["glass"]
        px = img.load()
        for y in range(y0, y1):
            for x in range(x0, x1):
                c = px[x, y]
                if c[3] and c[0] > 180 and c[1] > 140:
                    k = 0.2 * flicker
                    px[x, y] = tuple(min(255, int(c[i] + (CORE[i] - c[i]) * k)) for i in range(3)) + (255,)
    px = img.load()
    for cx, by, height, width, tongues, sparks in prop["fires"]:
        for (x, y), colour in flame_pixels(cx, by, height, width, tongues, frame).items():
            if 0 <= x < SIZE and 0 <= y < SIZE:
                px[x, y] = colour + (255,)
        if sparks:
            for k in range(3):
                rise = (frame * 3 + k * 7) % 14
                sx = cx + ((k * 5 + frame * 2) % 9) - 4
                sy = int(by - height - 1 - rise)
                if 0 <= sx < SIZE and 0 <= sy < SIZE and rise < 12:
                    px[sx, sy] = (YELLOW if rise < 6 else ORANGE) + (255,)
    return img


def main():
    sheets = {}
    out = Image.new("RGBA", (SIZE * FRAMES, SIZE * len(PROPS)), (0, 0, 0, 0))
    for row, prop in enumerate(PROPS):
        sheet = sheets.setdefault(prop["sheet"], Image.open(os.path.join(ROOT, prop["sheet"])).convert("RGBA"))
        base = sheet.crop((prop["index"] * SIZE, 0, prop["index"] * SIZE + SIZE, SIZE))
        clear_painted(base, prop["clear"])
        for frame in range(FRAMES):
            out.paste(frame_of(prop, base, frame), (frame * SIZE, row * SIZE))
    out.save(os.path.join(ROOT, "fire_props.png"))
    print("fire props drawn: " + ", ".join(p["name"] for p in PROPS))


if __name__ == "__main__":
    main()
    # Everything but trees, houses and structures fits one tile.
    import fit_one_tile
    fit_one_tile.main()

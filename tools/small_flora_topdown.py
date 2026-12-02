#!/usr/bin/env python3
"""Grass tufts and pebbles redrawn (texture pass, phase 6).

The ground cover's grasses were a few thin lines; here each is a full
clump: a dozen or more blades fanning out from one root, curving outward,
the blades at the back a tone darker, each blade dark at its root and lit
toward its tip (the left-leaning ones catching the light), with a soft
shadow under the clump. Pebbles are a little heap of faceted stones drawn
with tools/rock_kit.py.

Patches cells of assets/sprites/flora_small.png (32 x 32 each).
Run: python3 tools/small_flora_topdown.py
"""
import math
import os
import random

from PIL import Image

from generate_flora import Canvas, C
import rock_kit as rk

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sprites")
S = 32


def tones(light, mid, dark):
    l, m, d = C(light), C(mid), C(dark)
    hi = tuple(min(255, int(v + (255 - v) * 0.4)) for v in l[:3]) + (255,)
    deep = tuple(int(v * 0.66) for v in d[:3]) + (255,)
    return [deep, d, m, l, hi]


def shadow(c, cx, cy, rx, alpha=70):
    for y in range(cy - 2, cy + 3):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / 2.2) ** 2 <= 1 and 0 <= x < S and 0 <= y < S:
                c.img.putpixel((x, y), (0, 0, 0, alpha))


def blade(c, x0, y0, height, lean, t, back):
    """A blade rising from (x0, y0), curving `lean` pixels by its tip."""
    lit = lean <= 0
    for k in range(height):
        f = k / max(height - 1, 1)
        x = x0 + lean * f * f
        y = y0 - k
        tone = 1 if f < 0.3 else 2 if f < 0.65 else 3 if (lit or f > 0.85) else 2
        if f > 0.88 and lit:
            tone = 4
        tone = max(0, tone - back)
        c.put(round(x), y, t[tone])
        if k < 2:
            c.put(round(x) + 1, y, t[max(0, tone - 1)])


def tuft(t, seed, tall=False, twiggy=False):
    c = Canvas(S, S)
    r = random.Random(seed)
    shadow(c, 16, 28, 9)
    count = 16 if not twiggy else 9
    blades = []
    for i in range(count):
        x = 16 + r.randint(-6, 6)
        h = r.randint(8, 14) if tall else r.randint(5, 11)
        if abs(x - 16) > 4:
            h -= 2
        lean = (x - 16) * 0.6 + r.uniform(-2.0, 2.0)
        back = 1 if i < count // 2 else 0
        blades.append((back, x, h, lean))
    # Back blades first, then the front ones.
    for back, x, h, lean in sorted(blades, key=lambda b: -b[0]):
        blade(c, x, 28 - (0 if back == 0 else 1), h, lean, t, back)
    if twiggy:
        for _ in range(5):
            x, y = r.randint(10, 22), r.randint(16, 26)
            if (x, y) in c.filled:
                c.put(x + 1, y - 1, C("e0d6bc"))
    c.outline()
    return c.img


def pebbles(seed):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    c = Canvas(S, S)
    shadow(c, 16, 27, 11)
    img.alpha_composite(c.img)
    for k, (cx, cy, rx, ry) in enumerate(((12, 24, 6, 4), (21, 25, 5, 3.5), (16, 20, 4, 3))):
        rock = rk.Rock(S, S, seed + k, base="787482", facets=4.0)
        rock.mass(cx, cy, rx, ry, 0.9, corners=6)
        layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        rock.draw(layer)
        img.alpha_composite(layer)
    return img


CELLS = {
    6: lambda: tuft(tones("8ac060", "5e9a44", "2e5a28"), 1),
    7: lambda: tuft(tones("7ab050", "4e8a3a", "264a20"), 2),
    9: lambda: tuft(tones("c8b878", "a89858", "887840"), 4),
    10: lambda: tuft(tones("eef2f6", "a8c0c4", "6a8a8a"), 5),
    13: lambda: pebbles(8),
    18: lambda: tuft(tones("8a6a3a", "6a4a2a", "4a301c"), 12, twiggy=True),
    19: lambda: tuft(tones("c05a6a", "8e2c44", "5c1830"), 13),
}


def main():
    path = os.path.join(ROOT, "flora_small.png")
    sheet = Image.open(path).convert("RGBA")
    for cell, make in CELLS.items():
        sheet.paste((0, 0, 0, 0), (cell * S, 0, cell * S + S, S))
        sheet.paste(make(), (cell * S, 0))
    sheet.save(path)
    print("small flora redrawn:", len(CELLS))


if __name__ == "__main__":
    main()

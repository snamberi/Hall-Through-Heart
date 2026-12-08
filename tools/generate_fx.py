#!/usr/bin/env python3
"""Effects as frame animations with shapes, each drawn anew in every frame
by its own routine (no circles laid over the world). The hand glows,
status marks, portal, gates and auras are drawn by hand in
tools/fx_own.py; this file keeps the canvas, the palettes and the ego
marks, and writes every sheet.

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
    # The hands, status marks, portal, gates and auras are drawn by hand in
    # tools/fx_own.py.
    from fx_own import (HANDS, burn_life, poison_life, bleed_life, chill_life, badge, chill_crust, poison_pool,
                        portal, gate, GATE_RIMS, aura_dark, aura_dread)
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

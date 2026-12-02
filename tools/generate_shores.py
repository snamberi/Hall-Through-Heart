#!/usr/bin/env python3
"""Shores: where each kind of land meets water, drawn for that land and for
the side the land lies on, in the three-quarter view of the houses (we look
down from the south, so a bank's face shows on land north of the water,
and nowhere else).

Each piece is laid on the water tile, over the moving water and its foam
(scripts/effects/water_surface.gd), and holds:
    - the land's own ground running out over the edge in a ragged line
      (its pixels taken from assets/tiles/terrain.png),
    - with land to the north, the bank's face below that line, in the
      land's own stuff: earth under grass (with the blades hanging over its
      lip and roots in it), wet sand, black peat, ice under a lip of snow,
      stone blocks, timber piles under boards; to the sides, only a narrow
      rim of it; to the south, a dark wet band on the land itself,
    - a dark wet line where the water touches it,
    - a lighter shelf of shallow water along the bank, the colour of the
      bed there (pale over sand, brown over earth, grey over stone).

Every piece reaches exactly D0 pixels into the tile where it meets the
tile's sides, so pieces join any neighbour.

Columns (44 px each), in two variants of 19 (0-18, then 19-37):
    0-14   the land's sides, as a mask less one: bit 1 north, 2 east,
           4 south, 8 west (so column 0 is land to the north, 8 north and
           west, 14 all four): one drawing for each set, so two banks
           meeting in a corner never paint over each other
    15-18  land at a corner only: NE, SE, SW, NW
Rows are terrain types (scripts/world/terrain_tiles.gd Type); water rows
stay empty.

Writes assets/tiles/shores.png. Run from the repository root:
    python3 tools/generate_shores.py
"""
import math
import os
import random

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
N = 44
D0 = 8          # how far land reaches into the tile at the tile's sides
TYPES = ["deep_water", "shallow_water", "mud", "ash", "dead_grass", "dark_grass", "bog", "rock",
         "snow", "frostpine", "salt", "thorn", "crimson", "fungal", "tar", "sand", "cinder", "voidscar",
         "plank", "wall", "cave_floor", "peak", "path", "track", "flagstone"]


def C(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (c[3] if len(c) > 3 else 255,)


def hash2(x, y, seed=0):
    h = (x * 374761393 + y * 668265263 + seed * 982451653) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 0xFFFFFFFF


# Each land's bank: what kind of edge it has, its face (top to bottom),
# how tall the face stands, and the bed seen through the shallows.
#   kind: grass (blades over the lip, roots), powder (sand, salt, ash:
#   low and grainy), wet (mud, bog, tar: low, glossy), snow (a white lip and
#   icicles over ice), stone (blocks), plank (piles), void (a violet seam).
BANKS = {
    "mud":        dict(kind="wet", face=["2e2620", "241d18", "1a1512"], h=2, bed="4a3e30"),
    "ash":        dict(kind="powder", face=["5a5860", "46454c", "34333a"], h=3, bed="6a6870"),
    "dead_grass": dict(kind="grass", face=["6a5638", "56452e", "443624", "33291c"], h=6, bed="6a5a3a"),
    "dark_grass": dict(kind="grass", face=["4a3a28", "3c2f20", "2e2418", "221a12"], h=6, bed="4a4030"),
    "bog":        dict(kind="wet", face=["2a3022", "20261a", "171c13"], h=2, bed="3a4430"),
    "rock":       dict(kind="stone", face=["6a6570", "54505a", "403c46", "2e2b33"], h=6, bed="6a6670"),
    "snow":       dict(kind="snow", face=["c8e4f4", "a8cce4", "88b0d0", "6a94b8"], h=5, bed="9ab8cc"),
    "frostpine":  dict(kind="grass", face=["5a5450", "4a4442", "3a3634", "2c2928"], h=6, bed="5a6466"),
    "salt":       dict(kind="powder", face=["8a8882", "76746e", "62605a"], h=3, bed="a8a69e"),
    "thorn":      dict(kind="grass", face=["5a4632", "4a3a28", "3a2d1f", "2a2016"], h=6, bed="5a4a34"),
    "crimson":    dict(kind="grass", face=["5a3234", "4a282a", "3a1f21", "2a1618"], h=6, bed="5a3a3a"),
    "fungal":     dict(kind="grass", face=["4a3a56", "3c2f48", "2e243a", "21192c"], h=6, bed="4a3c56"),
    "tar":        dict(kind="wet", face=["161418", "0e0c10", "08070a"], h=2, bed="2a2830"),
    "sand":       dict(kind="powder", face=["8a7650", "766440", "5e5034"], h=3, bed="b8a478"),
    "cinder":     dict(kind="powder", face=["3a2a28", "2c201e", "201716"], h=3, bed="4a3836"),
    "voidscar":   dict(kind="void", face=["2a2040", "1a1428", "0e0a18"], h=4, bed="3a2e58"),
    "plank":      dict(kind="plank", face=["6b4f36", "4a3626", "33251a"], h=6, bed="5a5040"),
    "wall":       dict(kind="stone", face=["3e3848", "2e2a36", "201d26", "16141a"], h=6, bed="4a4656"),
    "cave_floor": dict(kind="stone", face=["4a4852", "3a3842", "2c2a32", "201e24"], h=5, bed="4a4852"),
    "peak":       dict(kind="stone", face=["8a8794", "6e6b78", "55525e", "3e3c46"], h=6, bed="8a8794"),
    "path":       dict(kind="grass", face=["7a6448", "604e38", "4a3c2a", "362c1e"], h=5, bed="7a6a50", blades=False),
    "track":      dict(kind="grass", face=["6a5a40", "544732", "403626", "30281c"], h=5, bed="6a5c44", blades=False),
    "flagstone":  dict(kind="stone", face=["7e7a76", "64605c", "4c4844", "36332f"], h=5, bed="7e7a76"),
}
RIM = 2          # how much of the face shows on a bank seen from the side
SHELF = 6        # how far the shallow shelf reaches from the waterline


def ragged(seed, length=N, lo=5, hi=12):
    """A wandering edge depth along a strip, pinned to D0 at both ends."""
    r = random.Random(seed)
    d, out = D0, []
    swell = r.uniform(0, math.tau)
    for x in range(length):
        d = max(lo, min(hi, d + r.choice((-1, -1, 0, 0, 0, 1, 1))))
        out.append(d + 1.8 * math.sin(swell + x * 0.17))
    for x in range(length):
        k = min(x, length - 1 - x)
        if k < 7:
            w = k / 7
            out[x] = D0 * (1 - w) + out[x] * w
    return [round(v) for v in out]


def radial(seed):
    """A corner's reach by angle (0..90 degrees in 16 steps), D0 at both
    ends, a little rounder in the middle."""
    r = random.Random(seed)
    bulge = r.uniform(0.5, 2.5)
    return [D0 + bulge * math.sin(math.pi * k / 15) + r.choice((-0.5, 0, 0.5)) * math.sin(math.pi * k / 15)
            for k in range(16)]


class Piece:
    def __init__(self, land_tile, bank, seed):
        self.img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        self.px = self.img.load()
        self.tile = land_tile
        self.bank = bank
        self.seed = seed
        self.face = [C(h) for h in bank["face"]]
        self.bed = C(bank["bed"])

    def put(self, x, y, c):
        if not (0 <= x < N and 0 <= y < N) or c is None:
            return
        if len(c) == 3 or c[3] >= 255:
            self.px[x, y] = tuple(c[:3]) + (255,)
            return
        u = self.px[x, y]
        a, ua = c[3] / 255, u[3] / 255
        out = a + ua * (1 - a)
        rgb = tuple(int((c[i] * a + u[i] * ua * (1 - a)) / out) for i in range(3))
        self.px[x, y] = rgb + (int(out * 255),)

    def ground(self, x, y):
        return self.tile.getpixel((x % N, y % N))

    def face_pixel(self, x, row, rows):
        """The bank's face, `row` pixels down a face `rows` tall."""
        kind = self.bank["kind"]
        f = self.face
        share = row / max(rows, 1)
        if kind == "stone":
            # Blocks: courses 3 pixels tall, joints staggered.
            course = row // 3
            joint = (x + course * 5 + self.seed) % 9 == 0
            if row % 3 == 2 or joint:
                return f[-1]
            return f[0] if row % 3 == 0 and not joint else f[1] if course % 2 == 0 else f[2]
        if kind == "plank":
            # Piles: upright posts with dark gaps between, wet at the foot.
            if x % 7 == 0:
                return f[2]
            return f[0] if x % 7 == 1 else f[1] if share < 0.7 else f[2]
        if kind == "snow":
            # Ice: pale, with bright streaks running down it.
            streak = hash2(x, 3, self.seed) > 0.75
            i = min(len(f) - 1, int(share * len(f)))
            return f[max(0, i - 1)] if streak else f[i]
        # Earth and the rest: shade down the face, a darker seam (strata)
        # and the odd stone or root.
        i = min(len(f) - 1, int(share * len(f)))
        c = f[i]
        if kind == "grass" and row == rows // 2 and hash2(x, row, self.seed) > 0.4:
            c = f[min(len(f) - 1, i + 1)]
        spot = hash2(x, row, self.seed + 7)
        if kind == "grass" and spot > 0.93 and 0 < row < rows - 1:
            c = shade(f[0], 1.25)          # a pale stone in the bank
        if kind == "grass" and spot < 0.05 and row > 0:
            c = C("2a1c10")                # a root end
        if kind == "wet" and spot > 0.85:
            c = shade(f[0], 1.6)           # a wet gleam
        if kind == "powder" and spot > 0.8:
            c = shade(c, 1.15)
        return c

    def shelf(self, x, y, s):
        """The shallow water along the bank, `s` pixels out from the line."""
        if s == 0:
            self.put(x, y, (8, 14, 22, 150))      # the wet line
            return
        if s < SHELF:
            keep = 1 - (s - 1) / SHELF
            if keep > 0.5 or hash2(x, y, self.seed + 11) < keep * 1.6:
                self.put(x, y, self.bed[:3] + (int(95 * keep + 25),))


def lip(p, x, y, kind, dir_down):
    """What hangs over the very edge of the land: grass blades, a snow lip."""
    if kind == "grass" and p.bank.get("blades", True):
        g = p.ground(x, y - 1 if dir_down else y + 1)
        hang = int(hash2(x, 1, p.seed) * 3.2)
        for k in range(hang):
            p.put(x, y + (k if dir_down else -k), shade(g, 0.9 - 0.1 * k))
    elif kind == "snow":
        p.put(x, y, C("ffffff"))
        if dir_down and hash2(x, 2, p.seed) > 0.72:
            for k in range(1 + int(hash2(x, 5, p.seed) * 3)):
                p.put(x, y + 1 + k, C("e8f6ff") if k == 0 else C("b8dcf0"))
    elif kind == "void":
        p.put(x, y, C("9a6cf0"))


SIDE_BITS = {"n": 1, "e": 2, "s": 4, "w": 8}


def compose(p, sides):
    """The water tile with land along each of `sides` (any of n, e, s, w):
    one drawing for the whole set, so where two banks meet in a corner the
    land of one is never painted over by the other's face or shallows.
    Land to the north shows its face; to the east and west a narrow rim;
    to the south a dark wet band on the land itself."""
    rows = p.bank["h"]
    deps = {k: ragged(p.seed + 17 * (i + 1)) for i, k in enumerate("nesw")}
    kind = p.bank["kind"]
    for y in range(N):
        for x in range(N):
            # How far out from each bank's edge this pixel lies (< 0: on it).
            out = {}
            if "n" in sides:
                out["n"] = y - deps["n"][x]
            if "s" in sides:
                out["s"] = (N - 1 - deps["s"][x]) - y
            if "w" in sides:
                out["w"] = x - deps["w"][y]
            if "e" in sides:
                out["e"] = (N - 1 - deps["e"][y]) - x
            if min(out.values()) < 0:
                c = p.ground(x, y)
                if "s" in out and -2 < out["s"] < 0 and all(v >= 0 for k, v in out.items() if k != "s"):
                    c = shade(c, 0.72 if out["s"] > -1 else 0.86)
                p.put(x, y, c)
                continue
            if "n" in out and out["n"] < rows:
                p.put(x, y, p.face_pixel(x, out["n"], rows))
                continue
            rim = [v for k, v in out.items() if k in "ew" and v < RIM]
            if rim:
                p.put(x, y, p.face_pixel(y, rows - RIM + min(rim), rows))
                continue
            gap = min(v - (rows if k == "n" else RIM if k in "ew" else 0) for k, v in out.items())
            p.shelf(x, y, gap)
    # What hangs over the edges: grass, a lip of snow.
    if "n" in sides:
        for x in range(N):
            e = deps["n"][x]
            if not any(k in sides and v for k, v in (("w", x < deps["w"][e] if "w" in sides else False),
                                                    ("e", (N - 1 - x) < deps["e"][e] if "e" in sides else False))):
                lip(p, x, e, kind, True)
    if "s" in sides:
        for x in range(N):
            e = N - deps["s"][x]
            if kind == "snow":
                p.put(x, e, C("e8f2fa"))
            elif kind == "grass" and p.bank.get("blades", True) and hash2(x, 9, p.seed) > 0.6:
                p.put(x, e - 1, shade(p.ground(x, e + 2), 1.05))


def corner(p, at_bottom, mirror=False):
    """Land at a corner only (top-left, or bottom-left with at_bottom;
    mirrored for the right). Land on top shows its face where its edge
    looks south, only a rim where it looks east."""
    reach = radial(p.seed + 3)
    rows = p.bank["h"]
    for y in range(N):
        for x in range(N):
            cy = (N - 1 - y) if at_bottom else y
            dist = math.hypot(x, cy)
            theta = math.atan2(cy, x)                 # 0 along the side edge, 90 deg down/up the other
            r = reach[min(15, int(theta / (math.pi / 2) * 15.999))]
            s = dist - r
            if s < 0:
                c = p.ground(x, y)
                if at_bottom and s > -2:
                    c = shade(c, 0.72 if s > -1 else 0.86)
                p.put(x, y, c)
                continue
            if at_bottom:
                p.shelf(x, y, int(s))
                continue
            south = math.sin(theta)
            tall = RIM + (rows - RIM) * south
            if s < tall:
                row = int(rows - tall + s)
                p.put(x, y, p.face_pixel(x, max(0, row), rows))
            else:
                p.shelf(x, y, int(s - tall))
    if not at_bottom:
        # The lip along the edge where it looks south.
        for x in range(N):
            for y in range(N):
                if p.px[x, y][3] and p.px[x, y] == tuple(p.ground(x, y)) and y + 1 < N and p.px[x, y + 1] != tuple(p.ground(x, y + 1)):
                    if math.atan2(y, max(x, 1)) > 0.5:
                        lip(p, x, y + 1, p.bank["kind"], True)
    if mirror:
        p.img = p.img.transpose(Image.FLIP_LEFT_RIGHT)
        p.px = p.img.load()


MASKS = [[k for k in "nesw" if m & SIDE_BITS[k]] for m in range(1, 16)]
COLUMNS = len(MASKS) + 4      # the 15 sets of sides, then 4 lone corners


def pieces(name, land_tile, seed):
    bank = BANKS[name]

    def make(k):
        return Piece(land_tile, bank, seed * 31 + k)

    out = []
    for k, sides in enumerate(MASKS):
        p = make(0)
        compose(p, sides)
        out.append(p.img)
    p = make(4); corner(p, False, mirror=True); out.append(p.img)   # NE
    p = make(5); corner(p, True, mirror=True); out.append(p.img)    # SE
    p = make(6); corner(p, True); out.append(p.img)                 # SW
    p = make(7); corner(p, False); out.append(p.img)                # NW
    return out


def main():
    terrain = Image.open(os.path.join(ROOT, "assets", "tiles", "terrain.png")).convert("RGBA")
    sheet = Image.new("RGBA", (2 * COLUMNS * N, len(TYPES) * N), (0, 0, 0, 0))
    for row, name in enumerate(TYPES):
        if name not in BANKS:
            continue
        land = terrain.crop((0, row * N, N, row * N + N))
        for variant in range(2):
            for col, img in enumerate(pieces(name, land, row * 2 + variant + 1)):
                sheet.paste(img, ((variant * COLUMNS + col) * N, row * N))
    sheet.save(os.path.join(ROOT, "assets", "tiles", "shores.png"))
    print("shores: %d lands x %d pieces x 2 variants" % (len(BANKS), COLUMNS))


if __name__ == "__main__":
    main()

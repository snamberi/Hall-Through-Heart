"""The ground, third pass: every land terrain redrawn in the reference
pack's look (.claude/skills/hth-dimraeth-reference, terrain.jpg): a calm,
flat ground colour, a few soft patches a tone lighter or darker, and small
chunky details (grass clumps, pebble clusters, leaves, cracks) with no
single-pixel speckle and no outline. Sprites standing on it read clearly.

Seamless: the patches come from a field that all variants of a terrain
share near the tile's edges (any variant sits next to any other), and every
detail keeps inside the tile. Variants 0-5 are plain; 6-11 each carry one
larger feature (shown rarely, terrain_tiles.gd pick_variant).

Registered in generate_ground.PAINTERS (see _third_pass there), so
`python3 tools/generate_art.py tiles` draws terrain.png and fringes.png
with it; then `python3 tools/generate_shores.py`.

    python3 tools/ground_own.py --preview OUT.png
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image

N = 44
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def C(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


# ------------------------------------------------------------------ fields

def _smooth(t):
    return t * t * (3 - 2 * t)


def pnoise(seed, n):
    """Value noise repeating every tile, n lattice cells across."""
    table = np.random.RandomState(seed % (2 ** 31)).rand(n, n)
    g = (np.arange(N) + 0.5) / (N / n)
    i0 = np.floor(g).astype(int)
    f = _smooth(g - i0)
    i0 %= n
    i1 = (i0 + 1) % n
    a = table[np.ix_(i0, i0)] * (1 - f[None, :]) + table[np.ix_(i0, i1)] * f[None, :]
    b = table[np.ix_(i1, i0)] * (1 - f[None, :]) + table[np.ix_(i1, i1)] * f[None, :]
    return a * (1 - f[:, None]) + b * f[:, None]


_d = np.minimum.outer(np.arange(N), np.arange(N))
_d = np.minimum(np.minimum(np.arange(N)[:, None], np.arange(N)[None, :]),
                np.minimum(N - 1 - np.arange(N)[:, None], N - 1 - np.arange(N)[None, :]))
EDGE = _smooth(np.clip((_d - 2.0) / 8.0, 0, 1))


def field(key, variant, scales=((2, 0.6), (4, 0.3), (11, 0.1))):
    """Soft mottling: shared by every variant at the edges, its own inside."""
    total = np.zeros((N, N))
    for k, (n, w) in enumerate(scales):
        shared = pnoise(key * 977 + k, n)
        own = pnoise(key * 977 + 500 + variant * 31 + k, n)
        total += w * (shared + (own - shared) * EDGE)
    return total / sum(w for _n, w in scales)


SCALES = ((2, 0.35), (4, 0.45), (11, 0.2))
GRAIN = ((11, 0.45), (22, 0.55))


_NEAR = _smooth(np.clip((_d - 1.0) / 6.0, 0, 1))
EDGE_CALM = 0.55


def ground_value(key, variant, scales=SCALES, grain_w=0.3):
    """The soft field plus a fine grain. Every variant shares a narrow band
    at the tile's edges, and that band holds only small shapes (a big
    shape there would repeat along every seam as a bar); each tile's own
    large patches take over within a few pixels and keep their strength
    right across the tile, so they fall anywhere, not only in the middle."""
    own = sum(w * pnoise(key * 977 + 500 + variant * 31 + k, n) for k, (n, w) in enumerate(scales))
    own /= sum(w for _n, w in scales)
    # The shared band is also quieter (EDGE_CALM), so its shapes rarely
    # reach a darker or lighter shade and the seam reads as plain ground.
    edge = 0.5 + EDGE_CALM * (0.5 * pnoise(key * 977 + 41, 4) + 0.5 * pnoise(key * 977 + 43, 11) - 0.5)
    # Mixing two fields flattens them where they meet: lift the mix so its
    # strength runs smoothly from the calm band up to the tile's own field.
    mixed = edge * (1 - _NEAR) + own * _NEAR
    lift = (EDGE_CALM * (1 - _NEAR) + _NEAR) / np.sqrt((EDGE_CALM * (1 - _NEAR)) ** 2 + _NEAR ** 2)
    f = 0.5 + (mixed - 0.5) * lift
    grain = field(key + 7, variant, scales=GRAIN)
    return 0.5 + (f - 0.5) * 0.85 + grain_w * (grain - 0.5)


_CUTS = {}


def ground_cuts(key, scales, lo, hi, grain_w=0.3):
    """Where one shade turns into the next, the same for every variant of
    a terrain (so shared edges match): quantiles of all twelve variants'
    fields. About 3 % deepest shade, 15-25 % darker, 9-15 % lighter."""
    k = (key, scales, lo, hi, grain_w)
    if k not in _CUTS:
        pool = np.concatenate([ground_value(key, v, scales, grain_w).ravel() for v in range(12)])
        dark = float(np.clip(0.19 + (lo - 0.37) * 1.2, 0.1, 0.3))
        light = float(np.clip(0.12 + (0.63 - hi) * 0.8, 0.06, 0.2))
        _CUTS[k] = tuple(np.quantile(pool, q) for q in (0.03, dark, 1 - light))
    return _CUTS[k]


def clean(levels):
    """No lone pixels: one unlike all four neighbours takes their value
    (wrapping, so it stays seamless)."""
    out = levels.copy()
    nb = [np.roll(levels, s, a) for s, a in ((1, 0), (-1, 0), (1, 1), (-1, 1))]
    lone = (nb[0] != levels) & (nb[1] != levels) & (nb[2] != levels) & (nb[3] != levels)
    out[lone] = nb[0][lone]
    return out


# ------------------------------------------------------------------ canvas

class Ground:
    def __init__(self, tones, seed):
        self.t = tones
        self.a = np.zeros((N, N, 4), np.uint8)
        self.r = random.Random(seed)
        self.used = np.zeros((N, N), bool)
        self.key, self.variant = 0, 0

    def base(self, lo=0.37, hi=0.63, tones=(1, 2, 3), scales=SCALES, grain=0.3):
        """The ground in four close shades of its own colour (two a little
        darker, the base, one a little lighter), cut from a seamless soft
        field roughened by a fine grain, so the shades meet in ragged,
        irregular clusters. Lone pixels are folded into their neighbours
        (no speckle).

        The field keeps the same strength over the whole tile, and the cuts
        between shades are the same for every variant of a terrain (taken
        from all twelve together): patches fall anywhere, and tiles laid
        side by side no longer show a dark blob in each middle and a pale
        ring round it, the grid the old edge-calmed field drew. `lo` raises
        the share of darker ground, `hi` lowers the share of lighter;
        `grain` is how much the fine grain roughens the patches' edges."""
        t = self.t
        mid = t[tones[1]]
        shades = [mix(mid, t[tones[0]], 0.62), mix(mid, t[tones[0]], 0.3), mid, mix(mid, t[tones[2]], 0.42)]
        v = ground_value(self.key, self.variant, scales, grain)
        levels = np.digitize(v, ground_cuts(self.key, scales, lo, hi, grain))
        levels = clean(clean(levels))
        # A few tiny clusters (2-4 px) a shade off, inside the tile, where
        # the ground would otherwise lie flat.
        r = self.r
        for _ in range(r.randint(2, 5)):
            x, y = r.randint(4, N - 6), r.randint(4, N - 6)
            k = levels[y, x]
            k2 = max(0, min(3, k + r.choice((-1, -1, 1))))
            for dx, dy in r.choice((((0, 0), (1, 0)), ((0, 0), (1, 0), (1, 1)), ((0, 0), (0, 1), (1, 1)),
                                    ((0, 0), (1, 0), (2, 1), (1, 1)))):
                levels[y + dy, x + dx] = k2
        for k in range(4):
            self.a[levels == k] = shades[k]
        self.levels = levels
        texture(self, mid)
        return None

    def paint(self, x, y, c, margin=1):
        """Texture: like put, but does not reserve the pixel, so details
        (stones, tufts, pools) may still land on it."""
        x, y = int(x), int(y)
        if margin <= x < N - margin and margin <= y < N - margin:
            self.a[y, x] = c

    def put(self, x, y, c, margin=2):
        x, y = int(x), int(y)
        if margin <= x < N - margin and margin <= y < N - margin:
            self.a[y, x] = c
            self.used[y, x] = True

    def get(self, x, y):
        return tuple(self.a[int(y) % N, int(x) % N])

    def free(self, x, y, w, h, margin=3):
        x0, y0 = int(x - w / 2) - 1, int(y - h / 2) - 1
        if x0 < margin or y0 < margin or x0 + w + 2 > N - margin or y0 + h + 2 > N - margin:
            return False
        return not self.used[y0:y0 + h + 3, x0:x0 + w + 3].any()

    def spot(self, w, h, margin=3, tries=40):
        for _ in range(tries):
            x, y = self.r.uniform(margin + w / 2, N - margin - w / 2), self.r.uniform(margin + h / 2, N - margin - h / 2)
            if self.free(x, y, w, h, margin):
                return x, y
        return None

    def spot_near(self, w, h, centre, margin=3, tries=40):
        """A free spot close to `centre`, looking further out the more
        tries fail."""
        cx, cy = centre
        for k in range(tries):
            spread = 4 + k * 0.4
            x, y = self.r.gauss(cx, spread), self.r.gauss(cy, spread * 0.8)
            if margin + w / 2 <= x <= N - margin - w / 2 and margin + h / 2 <= y <= N - margin - h / 2 and self.free(x, y, w, h, margin):
                return x, y
        return None

    def image(self):
        return Image.fromarray(self.a, "RGBA")


# ----------------------------------------------------------------- texture
# The ground's own surface, drawn as small features over the whole tile:
# grass as tufts of blades, dirt as grit, stone as cracked plates, snow
# as wind scallops. Same tones as the ground (a step up and down from its
# base), lit from the upper left, every feature kept inside the tile.

GRASSY = ("dead_grass", "dark_grass", "thorn", "crimson", "frostpine", "bog")
GRITTY = ("mud", "track", "ash", "cinder", "tar", "sand", "fungal", "voidscar")
STONY = ("mountain", "peak", "cave_floor", "salt")
SNOWY = ("snow",)


def _density(g, n=4, lo=0.0, hi=1.0):
    """Where the texture is thick or thin on this tile (its own lumps)."""
    d = pnoise(g.key * 131 + g.variant * 17 + 3, n)
    return lo + (hi - lo) * d


def texture(g, mid):
    name = getattr(g, "name", "")
    t = g.t
    if name in GRASSY:
        tufts(g, mix(mid, t[4], 0.55), mix(mid, t[3], 0.5), mix(mid, t[0], 0.55),
              thick=0.62 if name in ("dark_grass", "dead_grass", "crimson", "thorn") else 0.42)
    elif name in GRITTY:
        grit(g, mix(mid, t[4], 0.5), mix(mid, t[0], 0.6), thick=0.5 if name in ("sand", "salt") else 0.42)
    elif name in STONY:
        plates(g, mid)
    elif name in SNOWY:
        scallops(g, mid)


def tufts(g, tip, body, root, thick=0.55):
    """A carpet of small grass tufts: two or three 1 px blades from one
    root, leaning apart, the tip a tone lighter, a dark root pixel under
    them; thick in some places, thin in others."""
    r = random.Random(g.key * 7 + g.variant * 101 + 11)
    dens = _density(g, 4, 0.1, 1.0)
    for gy in range(3, N - 2, 3):
        for gx in range(2, N - 2, 3):
            x = gx + r.randint(-1, 1)
            y = gy + r.randint(-1, 1)
            if not (2 <= x < N - 3 and 4 <= y < N - 2):
                continue
            if r.random() > thick * dens[y, x]:
                continue
            blades = r.choice((((0, 2, 0), (1, 3, 1)), ((-1, 2, -1), (0, 3, 0), (1, 2, 1)), ((0, 3, -1), (1, 2, 1)), ((0, 2, 0),)))
            for dx, h, lean in blades:
                for k in range(h):
                    px = x + dx + (lean if k == h - 1 and h >= 3 else 0)
                    g.paint(px, y - k, tip if k == h - 1 else body)
            g.paint(x, y + 1, root)
            if r.random() < 0.5:
                g.paint(x + 1, y + 1, root)


def grit(g, light, dark, thick=0.45):
    """Grit and small stones: a lit grain with its dark shadow under-right
    (2-3 px each), in drifts across the ground."""
    r = random.Random(g.key * 11 + g.variant * 97 + 5)
    dens = _density(g, 4, 0.15, 1.0)
    for gy in range(2, N - 2, 4):
        for gx in range(2, N - 2, 4):
            x, y = gx + r.randint(-1, 2), gy + r.randint(-1, 2)
            if not (1 <= x < N - 3 and 1 <= y < N - 3) or r.random() > thick * dens[y, x]:
                continue
            shape = r.choice(("dot", "dot", "pair", "dent"))
            if shape == "dot":
                g.paint(x, y, light)
                g.paint(x + 1, y + 1, dark)
            elif shape == "pair":
                g.paint(x, y, light)
                g.paint(x + 1, y, light)
                g.paint(x + 1, y + 1, dark)
                g.paint(x + 2, y + 1, dark)
            else:
                # A small dent: shaded on its upper left, lit lip below.
                g.paint(x, y, dark)
                g.paint(x + 1, y, dark)
                g.paint(x + 1, y + 1, light)


def plates(g, mid):
    """Rock: a few big slabs split by cracks that open and close (not the
    closed outlines of paving), each crack lit on its far lip and shaded on
    its near one, some slabs a shade darker. The slabs meet across tile
    edges (their sites near the edges are the same on every variant), so
    the rock runs on."""
    t = g.t
    crack = mix(mid, t[0], 0.55)
    lip = mix(mid, t[4], 0.4)
    shadeside = mix(mid, t[0], 0.25)
    grid = 3
    step = N / grid
    pts = []
    for j in range(grid):
        for i in range(grid):
            edge = i in (0, grid - 1) or j in (0, grid - 1)
            rr = random.Random(g.key * 7919 + (j * grid + i) * 31 + (0 if edge else g.variant * 7 + 1))
            pts.append(((i + 0.5) * step + rr.uniform(-4.5, 4.5), (j + 0.5) * step + rr.uniform(-4.5, 4.5)))
    best, second, owner = _voronoi(pts)
    # Where a crack shows: a seamless field shared by every variant near
    # the edges (so a crack that crosses an edge carries on), its own inside.
    open_ = field(g.key + 21, g.variant, scales=((4, 0.6), (11, 0.4))) > 0.53
    joint = ((second - best) < 1.1) & open_
    ys, xs = np.mgrid[0:N, 0:N]
    py = np.array([p[1] for p in pts])[owner]
    px = np.array([p[0] for p in pts])[owner]
    dx = (xs + 0.5 - px + N / 2) % N - N / 2
    dy = (ys + 0.5 - py + N / 2) % N - N / 2
    near = ((second - best) < 2.2) & ~joint & open_
    r = random.Random(g.key * 3 + g.variant)
    for k in range(len(pts)):
        edge_site = k // grid in (0, grid - 1) or k % grid in (0, grid - 1)
        if not edge_site and r.random() < 0.5:
            m = (owner == k) & (g.levels >= 2) & ((second - best) > 2.2)
            g.a[m] = np.array(shadeside, np.uint8)
    g.a[near & ((dx + dy) < 0)] = lip
    g.a[near & ((dx + dy) >= 0) & (dy > 0)] = shadeside
    g.a[joint] = crack


def scallops(g, mid):
    """Snow: wind scallops (a short pale crest over a blue-shadowed hollow)
    and a few glints where the sun catches the crust."""
    t = g.t
    r = random.Random(g.key * 5 + g.variant * 13)
    hollow = mix(mid, t[1], 0.45)
    crest = t[4]
    for _ in range(r.randint(2, 4)):
        ln = r.randint(8, 13)
        x, y = r.randint(3, N - 4 - ln), r.randint(5, N - 6)
        bow = r.choice((-1, 1)) * r.uniform(1.0, 1.8)
        for k in range(ln):
            u = k / (ln - 1) * 2 - 1
            yy = y + round(bow * (1 - u * u))
            g.paint(x + k, yy, crest)
            if 1 < k < ln - 2:
                g.paint(x + k, yy + 1, hollow)
                if abs(u) < 0.4:
                    g.paint(x + k, yy + 2, hollow)
    for _ in range(r.randint(1, 3)):
        x, y = r.randint(3, N - 4), r.randint(3, N - 4)
        g.paint(x, y, (255, 255, 255, 255))


# ----------------------------------------------------------------- details

def clump(g, x, y, low, mid, tip, size=5, shade=None):
    """A chunky grass clump: blades of 1 px from a shared base, tallest a
    little off the middle and falling away to the sides, neighbouring
    blades a pixel apart in height so their tips stand free (not a flat
    row of teeth), the outer blades leaning out; a darker ground shadow
    under it."""
    r = g.r
    half = size // 2
    peak = r.choice((4, 5, 5, 6)) if size >= 5 else r.choice((3, 4, 4))
    top = r.choice((-1, 0, 0, 1)) if half > 1 else 0
    for dx in range(-half, half + 1):
        if abs(dx) == half and r.random() < 0.3:
            continue
        fall = abs(dx - top) / (half + 1)
        h = peak * (1 - 0.6 * fall) - (1 if (dx + half) % 2 else 0) + r.choice((-1, 0, 0, 0, 1))
        h = max(2, int(round(h)))
        lean = (1 if dx > 0 else -1) if abs(dx) == half and h >= 3 else 0
        for k in range(h):
            c = tip if k == h - 1 else mid if k >= h // 2 else low
            g.put(x + dx + (lean if k == h - 1 else 0), y - k, c)
    if shade is not None:
        for dx in range(-half, half + 1):
            g.put(x + dx, y + 1, shade)


def pebble(g, x, y, w, h, light, mid, dark, shade=None):
    """A rounded stone: lit top-left, its lower edge a tone darker, a
    ground shadow to the lower right. Its corners are knocked off at
    random, so no two stones are the same lozenge."""
    r = g.r
    cut = 1.15 + r.uniform(-0.1, 0.12)
    tilt = r.uniform(-0.25, 0.25)
    for yy in range(h):
        for xx in range(w):
            u, v = (xx - (w - 1) / 2) / (w / 2), (yy - (h - 1) / 2) / (h / 2)
            if u * u + v * v + tilt * u * v > cut:
                continue
            c = light if (u + v < -0.5) else dark if (v > 0.45 or u + v > 0.9) else mid
            g.put(x + xx, y + yy, c)
    if shade is not None:
        for xx in range(1, w):
            if g.get(x + xx, y + h)[:3] != light[:3]:
                g.put(x + xx, y + h, shade)
        g.put(x + w, y + h - 1, shade)


STONE_SIZES = ((7, 5), (6, 4), (6, 4), (5, 4), (5, 3), (4, 3), (4, 3), (3, 2))
# Where a smaller stone may lie against the first: beside, below, before.
STONE_PLACES = ((6, 2), (5, -1), (-4, 2), (-3, 3), (2, 4), (4, 3), (-5, 0))


def stones(g, x, y, P, n=3):
    """Two to four pebbles together (the reference's clusters): one larger
    stone and smaller ones lying against it, sizes and places picked per
    cluster so the same three stones are not stamped on every tile. Drawn
    back to front so the nearer stone overlaps."""
    r = g.r
    n = max(1, min(4, n + r.choice((-1, 0, 0, 0, 1))))
    first = STONE_SIZES[r.randrange(4)]
    rest = sorted((STONE_SIZES[r.randrange(3, len(STONE_SIZES))] for _ in range(n - 1)), reverse=True)
    places = r.sample(STONE_PLACES, n - 1)
    flip = -1 if r.random() < 0.5 else 1
    group = [(x - first[0] // 2, y - first[1] // 2, first)]
    for (w, h), (dx, dy) in zip(rest, places):
        group.append((x - first[0] // 2 + flip * dx + (0 if flip > 0 else first[0] - w), y - first[1] // 2 + dy, (w, h)))
    for sx, sy, (w, h) in sorted(group, key=lambda s: s[1] + s[2][1]):
        pebble(g, sx, sy, w, h, P["stone_l"], P["stone"], P["stone_d"], P["shade"])


def leaf(g, x, y, light, dark, flip=False):
    pts = [(0, 0, light), (1, 0, light), (2, 1, dark), (1, 1, light), (0, 1, dark)] if not flip else \
          [(2, 0, light), (1, 0, light), (0, 1, dark), (1, 1, light), (2, 1, dark)]
    for dx, dy, c in pts:
        g.put(x + dx, y + dy, c)


def bloom(g, x, y, petal, centre, stem=None):
    for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
        g.put(x + dx, y + dy, petal)
    g.put(x, y, centre)
    if stem is not None:
        g.put(x, y + 2, stem)


def crack(g, x, y, length, dark, lip, steps=None):
    r = g.r
    px, py = x, y
    for _ in range(length):
        nx, ny = px + r.choice((1, 1, 1, 0)), py + r.choice((-1, 0, 0, 1))
        g.put(nx, ny, dark)
        if g.get(nx, ny + 1)[:3] != dark[:3]:
            g.put(nx, ny + 1, lip)
        px, py = nx, ny


def ellipse(g, cx, cy, rx, ry, fn):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = u * u + v * v
            if d <= 1.0:
                fn(x, y, u, v, d)


def blob_shape(g, cx, cy, rx, ry, lobes=7, lo=0.8, hi=1.08):
    """The pixels of a wobbly round shape (a puddle, a drift): an ellipse
    whose radius swells and dips round it, with lone corner pixels shaved
    so the edge steps cleanly."""
    r = g.r
    wob = [r.uniform(lo, hi) for _ in range(lobes)]
    cells = set()
    for y in range(int(cy - ry * hi) - 1, int(cy + ry * hi) + 2):
        for x in range(int(cx - rx * hi) - 1, int(cx + rx * hi) + 2):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            a = (math.atan2(v, u) + math.pi) / (2 * math.pi) * lobes
            k = wob[int(a) % lobes] * (1 - (a % 1)) + wob[(int(a) + 1) % lobes] * (a % 1)
            if u * u + v * v <= k * k:
                cells.add((x, y))
    for _ in range(2):
        cells = {c for c in cells if sum((c[0] + dx, c[1] + dy) in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) >= 2}
    return cells


def pool(g, cx, cy, rx, ry, deep, mid, sheen, bank):
    """Still water sunk in the ground, seen from above: an irregular
    outline, the far bank's shadow lying on the water along its top edge,
    deep water below, one or two short dashes of sky sheen, a lighter lip
    on the ground along the top contour and a dark wet line under the
    near edge."""
    r = g.r
    cells = blob_shape(g, cx, cy, rx, ry)
    if not cells:
        return
    for x, y in cells:
        g.put(x, y, mid if (x, y - 1) not in cells or (x, y - 2) not in cells and y < cy else deep)
    for x, y in cells:
        if (x, y - 1) not in cells and y < cy + ry * 0.3:
            g.put(x, y - 1, bank)
        if (x, y + 1) not in cells and y > cy:
            g.put(x, y + 1, mix(g.t[0], deep, 0.5))
    rows = sorted({y for _x, y in cells})
    for k in range(r.choice((1, 2, 2))):
        yy = int(round(cy + ry * r.uniform(-0.05, 0.35))) + k * 2
        xs = sorted(x for x, y in cells if y == yy and (x - 1, y) in cells and (x + 1, y) in cells)
        if len(xs) < 3:
            continue
        ln = min(len(xs) - 2, r.randint(2, 4) if k else r.randint(3, 5))
        x0 = xs[0] + 1 + r.randrange(max(1, len(xs) - ln - 1)) if k else xs[0] + max(1, (len(xs) - ln) // 3)
        for x in range(x0, x0 + ln):
            if (x, yy) in cells:
                g.put(x, yy, sheen)
    del rows


def free_centre(g, rx, ry, margin=4):
    """A random middle for a large feature that keeps it inside the tile,
    so featured tiles do not all have the same thing in the same place."""
    r = g.r
    return r.uniform(margin + rx, N - margin - rx), r.uniform(margin + 1 + ry, N - margin - 1 - ry)


def patch(g, cx, cy, rx, ry, light, mid, shade):
    """A soft raised patch (drift, moss): lit top-left, a darker underside."""
    # The outline wobbles more than a capsule's, so drifts and crusts are
    # each their own shape; the upper-left half lit, the underside's edge
    # in shade, no rim all round.
    cells = blob_shape(g, cx, cy, rx * 1.05, ry * 1.05, lobes=6, lo=0.72, hi=1.1)
    for x, y in cells:
        u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
        g.put(x, y, shade if (x, y + 1) not in cells and v > 0.2 else light if u + v < -0.35 else mid)


# --------------------------------------------------------------- palettes

def palette(t, **extra):
    # Stones take the ground's own colour, nudged toward grey: they belong
    # to the place instead of being the same white pebble everywhere.
    grey = C("8e8a94")
    P = {"t": t, "shade": t[0], "stone": mix(t[3], grey, 0.35), "stone_l": mix(t[4], grey, 0.25), "stone_d": mix(t[1], grey, 0.2)}
    P.update(extra)
    return P


def scatter(g, items, count):
    """Places about `count` details, each from items: (weight, w, h,
    draw(x, y)), grouped round one or two spots of the tile rather than
    spread evenly: some tiles come out nearly bare, some lush."""
    r = g.r
    roll = r.random()
    if roll < 0.45:
        count = r.choice((0, 0, 1))
    elif roll > 0.75:
        count += 3
    centres = [(r.uniform(13, N - 13), r.uniform(13, N - 13)) for _ in range(r.choice((1, 1, 2)))]
    total = sum(w for w, *_ in items)
    for k in range(count):
        pick = r.uniform(0, total)
        for w, bw, bh, fn in items:
            pick -= w
            if pick <= 0:
                spot = g.spot_near(bw, bh, centres[k % len(centres)])
                if spot:
                    fn(int(spot[0]), int(spot[1]))
                break


# ---------------------------------------------------------------- terrains

def ground(name, tones, variant, seed):
    """One 44 px tile of terrain `name` in its five tones (deep..light)."""
    t = tones
    key = sum(ord(ch) * (k + 1) for k, ch in enumerate(name))
    g = Ground(t, seed)
    g.key, g.variant = key, variant
    g.name = name
    r = g.r
    featured = variant >= 6
    P = palette(t)
    shade = t[0]

    def grassy(low, mid, tip, n, extras=(), feature=None, lo=0.36, hi=0.64):
        g.base(lo, hi)
        items = [(3, 5, 5, lambda x, y: clump(g, x, y, low, mid, tip, size=r.choice((5, 7, 7)), shade=shade)),
                 (2, 3, 4, lambda x, y: clump(g, x, y, low, mid, tip, size=3, shade=shade))] + list(extras)
        if featured and feature:
            feature()
        scatter(g, items, n)

    if name == "dead_grass":
        straw = (C("8a8650"), C("a8a464"), C("d0c880"))
        grassy(*straw, r.randint(3, 6), extras=[
            (1, 4, 4, lambda x, y: [bloom(g, x, y, C("e8d890"), C("b08a30")), bloom(g, x + 3, y + 2, C("e8d890"), C("b08a30"))]),
            (1, 11, 7, lambda x, y: stones(g, x, y, P, 2))],
            feature=lambda: stones(g, 18 + r.randint(-6, 6), 20 + r.randint(-6, 6), P, 3))
    elif name == "dark_grass":
        moss = (C("2e4a34"), C("41623f"), C("5e8248"))
        litter = [(C("7a5a2e"), C("4e3a20")), (C("8a3a2a"), C("5a2418"))]

        def leaves(x, y):
            for k in range(3):
                lc = litter[r.randrange(2)]
                leaf(g, x + k * 3 - 3 + r.randint(-1, 1), y + r.randint(-2, 2), lc[0], lc[1], flip=r.random() < 0.5)

        def root():
            # A surfacing root: thick where it leaves the soil, bending
            # once, thinning to a tip, sometimes with a rootlet; its own
            # course, direction and length on every tile, a shadow under it.
            flip = r.random() < 0.5
            x0, x1 = r.randint(5, 10), r.randint(29, 38)
            y0 = r.randint(12, 32)
            y1 = max(9, min(35, y0 + r.randint(-9, 9)))
            bend = r.uniform(-5, 5)
            fork = r.uniform(0.3, 0.55) if r.random() < 0.6 else None
            for x in range(x0, x1 + 1):
                tt = (x - x0) / (x1 - x0)
                y = round(y0 + (y1 - y0) * tt + bend * math.sin(math.pi * tt))
                xx = N - 1 - x if flip else x
                g.put(xx, y, C("4e3624"))
                if tt < 0.7:
                    g.put(xx, y - 1, C("6e5034"))
                g.put(xx, y + 1, shade)
                if fork is not None and abs(tt - fork) < 0.5 / (x1 - x0):
                    for k in range(1, r.randint(5, 7)):
                        g.put(xx + (-k if flip else k), y + 1 + k // 2, C("4e3624"))
        grassy(*moss, r.randint(3, 6), extras=[(2, 9, 6, leaves), (1, 11, 7, lambda x, y: stones(g, x, y, P, 2))], feature=root)
    elif name == "frostpine":
        g.base()
        snow = (C("e8eef4"), C("c4d0dc"), C("94a4b8"))

        def needles(x, y):
            for k in range(5):
                xx, yy = x + r.randint(-4, 4), y + r.randint(-3, 3)
                g.put(xx, yy, t[0])
                g.put(xx + 1, yy + 1, t[0])

        def cone(x, y):
            for dy, w in ((0, 1), (1, 2), (2, 2), (3, 1)):
                for dx in range(w):
                    g.put(x + dx, y + dy, C("8a5a30") if dx == 0 else C("5a3a20"))
        if featured:
            rx, ry = r.uniform(7, 10), r.uniform(4, 6)
            patch(g, *free_centre(g, rx * 1.1, ry * 1.1), rx, ry, *snow)
        scatter(g, [(2, 9, 7, needles), (1, 3, 5, cone), (1, 8, 5, lambda x, y: patch(g, x, y, 4, 2.5, *snow))], r.randint(2, 4))
    elif name == "thorn":
        heath = (C("4a4428"), C("625a30"), C("7e7440"))

        def heather(x, y):
            clump(g, x, y, *heath, size=5, shade=shade)
            for k in range(3):
                g.put(x - 1 + k, y - 3 - (k % 2), C("a04a6a") if k % 2 else C("c8708a"))

        def twig():
            # A fallen thorn branch at its own angle, pale thorns along it.
            ln = r.randint(12, 18)
            slope = r.uniform(-0.45, 0.45)
            x = r.randint(5, N - 6 - ln)
            y = r.randint(10, 33)
            flip = r.random() < 0.5
            for k in range(ln):
                xx = N - 1 - (x + k) if flip else x + k
                yy = round(y + k * slope)
                g.put(xx, yy, C("5a3a22"))
                g.put(xx, yy + 1, shade)
                if k % 5 == 2:
                    g.put(xx, yy - 1, C("d8c8a8"))
        grassy(*heath, r.randint(2, 3), extras=[(2, 6, 6, heather), (1, 11, 7, lambda x, y: stones(g, x, y, P, 2))], feature=twig)
    elif name == "crimson":
        moor = (C("5a2430"), C("7a3440"), C("a04a52"))

        def berries(x, y):
            for dx, dy in ((0, 0), (2, 1), (1, 2)):
                g.put(x + dx, y + dy, C("d84a4a"))
                g.put(x + dx, y + dy + 1, C("7a1a22"))
        grassy(*moor, r.randint(2, 4), extras=[(1, 4, 4, berries)],
               feature=lambda: stones(g, 20 + r.randint(-6, 6), 20 + r.randint(-6, 6), P, 3))
    elif name == "mud":
        g.base(0.4, 0.66)
        wet = C("2a2622")

        def puddle(x, y):
            pool(g, x, y, r.uniform(3.5, 5.5), r.uniform(1.6, 2.4), wet, C("3e4048"), C("6a7680"), t[3])
        if featured:
            rx, ry = r.uniform(7, 11), r.uniform(3.5, 5.5)
            pool(g, *free_centre(g, rx * 1.1, ry * 1.1), rx, ry, wet, C("3e4048"), C("6a7680"), t[3])
        scatter(g, [(2, 11, 6, puddle), (2, 11, 7, lambda x, y: stones(g, x, y, P, 2))], r.randint(1, 3))
    elif name == "cave_floor":
        g.base(0.38, 0.66)
        if featured:
            rx, ry = r.uniform(6, 10), r.uniform(3.5, 5)
            pool(g, *free_centre(g, rx * 1.1, ry * 1.1), rx, ry, C("1a1c24"), C("2e3440"), C("5a6a80"), t[3])
        scatter(g, [(3, 12, 9, lambda x, y: stones(g, x, y, P, r.choice((2, 3)))),
                    (1, 10, 4, lambda x, y: crack(g, x - 4, y, 8, t[0], t[3]))], r.randint(2, 3))
    elif name == "ash":
        g.base(0.34, 0.6)

        def charcoal(x, y):
            pebble(g, x, y, 3, 2, C("4a4648"), C("2a2628"), C("1a1818"))

        def ember(x, y):
            charcoal(x, y)
            g.put(x + 1, y, C("f08a2e"))
            g.put(x + 1, y + 1, C("b8401a"))

        def drift(x, y):
            patch(g, x, y, 5, 2.4, t[4], t[3], t[1])
        if featured:
            cx, cy = free_centre(g, 8, 6)
            for k in range(r.randint(3, 4)):
                ember(int(cx + r.uniform(-8, 8)), int(cy + r.uniform(-6, 6)))
        scatter(g, [(3, 6, 4, charcoal), (2, 11, 6, drift)], r.randint(2, 4))
    elif name == "bog":
        g.base(0.4, 0.66)
        reeds = (C("3e4a2c"), C("5a6a38"), C("8a9a50"))

        def puddle(x, y):
            pool(g, x, y, r.uniform(3.5, 5), r.uniform(1.6, 2.2), C("1a2220"), C("2a3a34"), C("5a7a70"), t[3])
        if featured:
            rx, ry = r.uniform(7, 11), r.uniform(3.5, 5.5)
            cx, cy = free_centre(g, rx * 1.1, ry * 1.1)
            pool(g, cx, cy, rx, ry, C("1a2220"), C("2a3a34"), C("5a7a70"), t[3])
            # Reeds stand at the pool's edge.
            for side in r.sample((-1, 1), r.choice((1, 2))):
                clump(g, int(cx + side * rx * r.uniform(0.6, 0.9)), int(cy - ry * 0.4), *reeds, size=r.choice((3, 5)), shade=shade)
        scatter(g, [(2, 10, 5, puddle), (2, 5, 5, lambda x, y: clump(g, x, y, *reeds, size=5, shade=shade))], r.randint(2, 4))
    elif name in ("mountain", "peak"):
        g.base(0.36, 0.62, scales=((2, 0.3), (4, 0.5), (11, 0.2)))
        snow = (C("f4f8fc"), C("d0dae4"), C("98a8bc"))

        def slab(x, y):
            w, h = r.randint(6, 9), r.randint(4, 6)
            for yy in range(h):
                for xx in range(w):
                    if (xx in (0, w - 1)) and (yy in (0, h - 1)):
                        continue
                    c = t[3] if yy == 0 or xx == 0 else t[1] if yy == h - 1 or xx == w - 1 else t[2]
                    g.put(x - w // 2 + xx, y - h // 2 + yy, c)
            for xx in range(1, w):
                g.put(x - w // 2 + xx, y - h // 2 + h, t[0])
        items = [(3, 12, 9, lambda x, y: stones(g, x, y, palette(t, stone=t[3], stone_l=t[4], stone_d=t[1]), r.choice((2, 3)))),
                 (1, 10, 4, lambda x, y: crack(g, x - 4, y, 8, t[0], t[3]))]
        if name == "peak":
            items.append((3, 11, 6, lambda x, y: patch(g, x, y, 5, 2.6, *snow)))
        if featured:
            if name == "peak":
                rx, ry = r.uniform(7, 11), r.uniform(4, 6)
                cx, cy = free_centre(g, rx * 1.1, ry * 1.1)
                patch(g, cx, cy, rx, ry, *snow)
                if r.random() < 0.6:
                    patch(g, max(8, min(36, cx + r.choice((-1, 1)) * rx * 0.9)), min(37, cy + ry * 0.7), rx * 0.4, ry * 0.5, *snow)
            else:
                cx, cy = free_centre(g, 7, 5)
                stones(g, int(cx), int(cy), palette(t, stone=t[3], stone_l=t[4], stone_d=t[1]), 3)
                crack(g, r.randint(5, 14), r.randint(8, 36), r.randint(10, 15), t[0], t[3])
        scatter(g, items, r.randint(2, 3))
    elif name == "snow":
        g.base(0.34, 0.6)

        def drift(x, y):
            patch(g, x, y, r.uniform(4, 6), r.uniform(2, 3), t[4], t[3], t[1])

        def twig(x, y):
            for k in range(5):
                g.put(x - 2 + k, y - (k % 3 == 2), C("5a4a3e"))
        if featured:
            cx, cy = free_centre(g, 7, 5)
            stones(g, int(cx), int(cy), palette(t, stone=C("6a6a78"), stone_l=C("9a9aa8"), stone_d=C("44444e")), 3)
            # Snow lies on the stones' lee side.
            patch(g, cx + 4, cy + 5, r.uniform(3.5, 5), r.uniform(1.8, 2.4), t[4], t[3], t[1])
        scatter(g, [(3, 12, 7, drift)], r.randint(2, 3))
    elif name == "salt":
        g.base(0.32, 0.64, tones=(2, 3, 4), scales=((2, 0.5), (4, 0.4), (11, 0.1)), grain=0.14)
        # Crust plates: soft raised rims between flat panes (owned by the
        # tile, so no lattice repeats).

        def plate(x, y):
            patch(g, x, y, r.uniform(4, 6), r.uniform(2.2, 3.2), t[4], t[3], t[1])

        def crystal(x, y):
            for dx, dy, c in ((0, 0, C("ffffff")), (1, 0, t[3]), (0, 1, t[3]), (1, 1, t[1])):
                g.put(x + dx, y + dy, c)
        if featured:
            cx, cy = free_centre(g, 9, 6)
            plate(cx, cy)
            plate(cx + r.choice((-1, 1)) * r.uniform(6, 9), cy + r.uniform(4, 7))
        scatter(g, [(2, 12, 8, plate), (2, 3, 3, crystal)], r.randint(2, 4))
    elif name == "fungal":
        g.base(0.38, 0.64)

        def thread(x, y):
            px, py = x - 5, y
            for k in range(11):
                px += 1
                py += r.choice((-1, 0, 0, 1)) if k % 2 else 0
                g.put(px, py, t[3])

        def caps(x, y):
            for dx, dy in ((0, 0), (3, 1), (1, 3)):
                g.put(x + dx, y + dy, C("f0a0d0"))
                g.put(x + dx + 1, y + dy, C("c05a8a"))
                g.put(x + dx, y + dy + 1, C("e8dcd0"))
        if featured:
            # A fairy ring: caps of two sizes round an open, uneven arc,
            # never the same ring in the same place.
            R, Ry = r.uniform(7, 9.5), r.uniform(4.5, 6)
            cx, cy = free_centre(g, R * 1.1 + 1, Ry * 1.1 + 1, margin=3)
            n = r.randint(6, 9)
            start, arc = r.uniform(0, math.tau), math.tau * r.uniform(0.7, 0.92)
            for k in range(n):
                a = start + arc * k / (n - 1) + r.uniform(-0.12, 0.12)
                rr = r.uniform(0.88, 1.1)
                x, y = int(round(cx + math.cos(a) * R * rr)), int(round(cy + math.sin(a) * Ry * rr))
                if r.random() < 0.4:
                    g.put(x - 1, y, C("f0a0d0"))
                g.put(x, y, C("f0a0d0"))
                g.put(x + 1, y, C("c05a8a"))
                g.put(x, y + 1, C("e8dcd0"))
        scatter(g, [(2, 12, 5, thread), (2, 6, 6, caps)], r.randint(2, 3))
    elif name == "tar":
        g.base(0.4, 0.68)

        def blob(x, y, rx, ry):
            pool(g, x, y, rx, ry, C("0a0a0c"), C("16141a"), C("5a5468"), t[3])
            g.put(x + rx * 0.3, y + ry * 0.2, C("8a7aa0"))
        if featured:
            rx, ry = r.uniform(7, 11), r.uniform(3.5, 5.5)
            blob(*free_centre(g, rx * 1.1, ry * 1.1), rx, ry)
        scatter(g, [(3, 10, 6, lambda x, y: blob(x, y, r.uniform(3, 4.5), r.uniform(1.6, 2.4))),
                    (1, 11, 7, lambda x, y: stones(g, x, y, palette(t, stone=t[3], stone_l=t[4], stone_d=t[0]), 2))], r.randint(2, 3))
    elif name == "sand":
        g.base(0.34, 0.66)
        # Wind ripples: soft lit crest over a shaded trough, short and
        # wavering, each kept inside the tile.

        def ripple(x, y):
            ln = r.randint(8, 13)
            ph = r.uniform(0, 6)
            for k in range(ln):
                yy = y + round(1.2 * math.sin(k * 0.5 + ph))
                g.put(x - ln // 2 + k, yy, t[3])
                g.put(x - ln // 2 + k, yy + 1, t[1])
        sp = palette(t, stone=C("a89070"), stone_l=C("d0bc94"), stone_d=C("7a6648"))
        if featured:
            cx, cy = free_centre(g, 8, 6)
            stones(g, int(cx), int(cy), sp, 3)
            # A bleached bone fragment beside the stones.
            bx, by = int(cx + r.choice((-1, 1)) * r.uniform(6, 9)), int(cy + r.uniform(3, 6))
            for dx in range(r.randint(2, 4)):
                g.put(bx + dx, by, C("e8dcc8"))
                g.put(bx + dx, by + 1, C("c8b8a0"))
        scatter(g, [(3, 14, 4, ripple), (1, 11, 7, lambda x, y: stones(g, x, y, sp, 2))], r.randint(2, 4))
    elif name == "cinder":
        g.base(0.38, 0.66)

        def lava_crack(x, y):
            px, py = x - 5, y
            for k in range(10):
                px += 1
                py += r.choice((-1, 0, 1)) if k % 2 else 0
                g.put(px, py, C("f08a2e"))
                g.put(px, py + 1, C("8a2a14"))
                if k % 3 == 1:
                    g.put(px, py - 1, C("ffd070"))

        def clinker(x, y):
            pebble(g, x, y, 4, 3, C("5a4440"), C("3a2a28"), C("201616"), t[0])
        if featured:
            cx, cy = free_centre(g, 8, 7)
            lava_crack(int(cx + r.uniform(-2, 3)), int(cy - r.uniform(3, 6)))
            lava_crack(int(cx - r.uniform(-2, 3)), int(cy + r.uniform(3, 6)))
        scatter(g, [(2, 12, 5, lava_crack), (3, 6, 5, clinker)], r.randint(2, 3))
    elif name == "voidscar":
        g.base(0.4, 0.68)

        def rift(x, y, ln=8, slope=0.0):
            px, py = x - ln // 2, y - round(slope * ln / 2)
            drift = 0.0
            for k in range(ln):
                px += 1
                drift += slope
                py += (r.choice((-1, 0, 1)) if k % 2 else 0) + int(drift)
                drift -= int(drift)
                g.put(px, py, C("9a6cf0"))
                g.put(px, py + 1, C("3a2468"))
            g.put(px - 3, py - 1, C("e0c8ff"))

        def glint(x, y):
            for dx, dy, c in ((0, 0, C("c8a8ff")), (1, 0, C("7a54c0")), (0, 1, C("7a54c0"))):
                g.put(x + dx, y + dy, c)
        if featured:
            # One long scar across the tile, a short branch off it.
            cx, cy = free_centre(g, 10, 6)
            rift(int(cx), int(cy), r.randint(14, 18), r.uniform(-0.45, 0.45))
            rift(int(cx + r.uniform(-4, 4)), int(cy + r.choice((-1, 1)) * r.uniform(4, 6)), r.randint(5, 7))
        scatter(g, [(2, 10, 5, rift), (2, 3, 3, glint)], r.randint(2, 3))
    elif name == "track":
        g.base(0.36, 0.64)
        sp = palette(t, stone=C("8a7c66"), stone_l=C("b0a488"), stone_d=C("5e5444"))

        def prints(x, y):
            for k in range(2):
                for dx in range(2):
                    g.put(x + dx + k * 4, y + k * 2, t[1])
        if featured:
            # Grass in the middle ridge and at the verge, never twice the same.
            for size in (5, 3, 3)[:r.randint(2, 3)]:
                clump(g, r.randint(7, 36), r.randint(10, 38), C("4a5a30"), C("62783a"), C("86a050"), size=size, shade=shade)
        scatter(g, [(3, 12, 9, lambda x, y: stones(g, x, y, sp, r.choice((2, 3)))), (1, 8, 4, prints)], r.randint(2, 3))
    elif name == "path":
        cobbles(g, t, key, variant)
    elif name == "flagstone":
        slabs(g, t, key, variant)
    else:
        g.base()
    return g.image()


def cells(seed, grid, jitter):
    """Seamless Voronoi sites: a jittered grid whose edge sites are shared
    by every variant (so stones meet across tiles)."""
    pts = []
    step = N / grid
    for j in range(grid):
        for i in range(grid):
            edge = i == 0 or j == 0
            rr = random.Random(seed * 7919 + (j * grid + i) * 31 + (0 if edge else 0))
            pts.append(((i + 0.5) * step + rr.uniform(-jitter, jitter), (j + 0.5) * step + rr.uniform(-jitter, jitter)))
    return pts


def _voronoi(pts):
    """Nearest and second-nearest distance per pixel, wrapping."""
    best = np.full((N, N), 1e9)
    second = np.full((N, N), 1e9)
    owner = np.zeros((N, N), int)
    ys, xs = np.mgrid[0:N, 0:N] + 0.5
    for k, (px, py) in enumerate(pts):
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                d = np.hypot(xs - px - ox, ys - py - oy)
                nb = d < best
                second = np.where(nb, best, np.minimum(second, d))
                owner = np.where(nb, k, owner)
                best = np.where(nb, d, best)
    return best, second, owner


def cobbles(g, t, key, variant):
    """Village road: pale rounded cobbles (home.jpg), each lit on its upper
    left, in dark earth joints. The stones are the same on every variant
    (so the road runs on); a variant only tints a few stones and lays a
    tuft or a pebble in a joint."""
    pale = [C("4a3e30"), C("8a8070"), C("a8a090"), C("c4bcaa"), C("dcd6c6")]
    t = pale
    pts = cells(key, 4, 3.2)
    best, second, owner = _voronoi(pts)
    joint = (second - best) < 2.2
    ys, xs = np.mgrid[0:N, 0:N] + 0.5
    rr = random.Random(key * 13 + variant)
    tint = {k: rr.choice((0, 0, 0, 1, -1)) for k in range(len(pts))}
    for k, (px, py) in enumerate(pts):
        own = owner == k
        dx = ((xs - px + N / 2) % N - N / 2)
        dy = ((ys - py + N / 2) % N - N / 2)
        lit = -dx - dy
        tone = np.where(lit > 6.0, 4, np.where(lit < -5.0, 2, 3))
        tone = np.clip(tone + tint[k], 1, 4)
        for k2 in range(5):
            g.a[own & (tone == k2)] = t[k2]
    g.a[joint] = t[0]
    edge_dark = (second - best < 2.6) & ~joint
    lower = ((ys - np.array([pts[o][1] for o in owner.ravel()]).reshape(N, N) + N / 2) % N - N / 2) > 0
    g.a[edge_dark & lower] = t[1]
    if variant >= 6:
        for _ in range(2):
            x, y = rr.randint(6, 38), rr.randint(6, 38)
            if joint[y, x]:
                clump(g, x, y, C("4a5a30"), C("62783a"), C("86a050"), size=3)


def slabs(g, t, key, variant):
    """Flagstones: large flat slabs in a running bond, lit along their top
    and left, a shaded lower edge, mortar between. Joints are the same on
    every variant; variants wear, chip or moss a slab inside the tile."""
    rows = [(0, 15, 0), (15, 29, 0), (29, 44, 0)]
    widths = [(0, 22, 44), (0, 11, 33, 44), (0, 17, 44)]
    rr = random.Random(key * 17 + variant)
    g.base(0.35, 0.65, tones=(2, 3, 3))
    for (y0, y1, _), xs_ in zip(rows, widths):
        for x0, x1 in zip(xs_, xs_[1:]):
            tint = rr.choice((0, 0, 1)) if 4 < x0 < 40 and 4 < y0 < 40 else 0
            for y in range(y0, y1):
                for x in range(x0, x1):
                    if y == y0 or x == x0:
                        c = t[0]
                    elif y == y0 + 1 or x == x0 + 1:
                        c = t[4]
                    elif y == y1 - 1:
                        c = t[1]
                    else:
                        continue
                    g.a[y % N, x % N] = c
            if tint and variant >= 6:
                patch(g, x0 + 6, y1 - 4, 3.5, 2, mix(t[3], C("6a8a44"), 0.55), mix(t[2], C("5a7a3a"), 0.5), mix(t[1], C("3a5a2a"), 0.4))


def water(base, light, dark, accent, variant, frame):
    """Open water, calm (the moving sky, foam and swell are drawn over it by
    scripts/effects/water_surface.gd): a flat body, two long soft bands of
    deeper water, a few short glints that rock a pixel to and fro."""
    a = np.zeros((N, N, 4), np.uint8)
    a[:] = base
    r = random.Random(97 + variant * 13)
    ys, xs = np.mgrid[0:N, 0:N] + 0.5
    deep = mix(base, dark, 0.55)
    for _ in range(2):
        cx, cy = r.uniform(14, 30), r.uniform(10, 34)
        rx, ry = r.uniform(9, 13), r.uniform(2.2, 3.4)
        wav = 0.6 * np.sin(xs * 0.35 + r.uniform(0, 6))
        a[(((xs - cx) / rx) ** 2 + ((ys - cy - wav) / ry) ** 2) <= 1] = deep
    sway = (0, 1, 2, 1)[frame % 4]
    for _ in range(4):
        w = r.randint(3, 6)
        x, y = r.randint(4, N - 7 - w), r.randint(5, N - 6)
        for k in range(w):
            a[y, x + k + sway] = mix(light, accent, 0.6) if 0 < k < w - 1 else light
    return Image.fromarray(a, "RGBA")


# --------------------------------------------------------------- the hook

NAMES = ("dead_grass", "dark_grass", "frostpine", "thorn", "crimson", "mud", "cave_floor", "ash", "bog",
         "mountain", "peak", "snow", "salt", "fungal", "tar", "sand", "cinder", "voidscar", "track", "path", "flagstone")


def painter(name):
    def paint(tile, _field, variant):
        img = ground(name, tile.t, variant, tile.r.randrange(1 << 30))
        tile.img.paste(img, (0, 0))
    return paint


def register(painters):
    for name in NAMES:
        painters[name] = painter(name)


def preview(out, only=None, zoom=1):
    import generate_ground as GG
    import generate_art as GA
    from PIL import ImageDraw
    pw, ph, per = 5, 3, 5
    rows = [(r, row) for r, row in enumerate(GA.TILES) if row[0] in (only or NAMES)]
    W = per * (pw * N + 8)
    H = ((len(rows) + per - 1) // per) * (ph * N + 16)
    sheet = Image.new("RGBA", (W, H), (30, 30, 30, 255))
    d = ImageDraw.Draw(sheet)
    rnd = random.Random(2)
    for k, (r, (name, _s, base, light, dark, _a)) in enumerate(rows):
        tiles = [GG.draw(r, name, base, light, dark, v) for v in range(12)]
        gx, gy = (k % per) * (pw * N + 8), (k // per) * (ph * N + 16)
        for y in range(ph):
            for x in range(pw):
                v = rnd.randrange(6) if rnd.random() < 0.8 else 6 + rnd.randrange(6)
                sheet.alpha_composite(tiles[v], (gx + x * N, gy + 14 + y * N))
        d.text((gx + 2, gy + 1), name, fill=(255, 255, 255, 255))
    sheet.resize((sheet.width * zoom, sheet.height * zoom), Image.NEAREST).save(out)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--preview"]:
        preview(sys.argv[2], sys.argv[3].split(",") if len(sys.argv) > 3 else None, int(sys.argv[4]) if len(sys.argv) > 4 else 1)

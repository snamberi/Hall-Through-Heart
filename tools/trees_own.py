#!/usr/bin/env python3
"""The trees, bushes, tall plants and the first five flowers, drawn by this
code at the game's own pixel size, in the look of the reference pack
(.claude/skills/hth-dimraeth-reference): crowns of overlapping leaf
clusters, each lit on its upper left with dark blue-green hollows between,
leafy notched edges, earthy greens, thick trunks with spreading roots, and
a one-pixel outline in each material's own darkest tone (never black).
Nothing is taken from any image: every pixel comes from the shapes below.

Order: Flora.Tall (tall sheet 64 x 96, foot row 90; grand sheet from
GREAT_OAK, 96 x 128, foot row 122), then five flowers for the small sheet
(32 x 32, foot row 29). Four sway frames come from tools/sway.py.

    python3 tools/trees_own.py                 writes the sheets
    python3 tools/trees_own.py --preview OUT   a zoomed look on grass
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SPRITES = os.path.join(HERE, "..", "assets", "sprites")

TALL = ["OAK", "OAK_2", "DEAD", "PINE", "SNOW_PINE", "THORN", "CRIMSON", "MUSHROOM", "BONE", "CHARRED", "CRYSTAL", "SALT", "WILLOW", "CACTUS",
        "BUSH", "BERRY_BUSH", "SNOW_BUSH", "THORN_BUSH", "DRY_SHRUB", "FUNGAL_BUSH",
        "BROAD_OAK", "TALL_OAK", "SLENDER_PINE", "SLENDER_SNOW_PINE", "SQUAT_PINE", "AUTUMN_OAK", "CHERRY", "RED_MAPLE",
        "GREAT_OAK", "BIRCH", "APPLE", "BEECH", "GREAT_WILLOW", "CYPRESS", "GREAT_FIR", "GREAT_SNOW_FIR", "MOUNTAIN_PINE", "PALM",
        "BLOODWOOD", "THORNWOOD", "SPORE_TREE", "ASH_HUSK", "FALLEN_LOG"]
FIRST_GRAND = TALL.index("GREAT_OAK")


def C(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def R(*hexes):
    return [C(h) for h in hexes]


# Ramps, deepest first; the outline is the sixth colour of each material.
# Summer leaves stay green (the season shader recolours green pixels).
LEAF = R("1e3b2d", "2f5a35", "48783a", "6b9a43", "a3c55c")
LEAF_OUT = C("15281e")
CONIFER = R("142c2a", "1f4a40", "2f6650", "468464", "77ad84")
CONIFER_OUT = C("0f201e")
BARK = R("2c1d16", "45301f", "5f432b", "7c5b3b", "9b7750")
BARK_OUT = C("1f140e")
BIRCH = R("4a4644", "8e8a82", "c8c3b6", "e4e0d4", "f6f4ec")
BEECH_BARK = R("3e3c42", "5e5c64", "807e86", "a4a2a8", "c2c0c4")
DEAD = R("2e2826", "4a403a", "665a50", "857868", "a69888")
CHAR = R("120e0e", "221a18", "352a26", "4a3c36", "5e4e46")
EMBER = R("6a1a0c", "b8401a", "f08a2e", "ffc860", "fff0b0")
SNOW = R("7f93ad", "a9bdd3", "cfdbe8", "eaf0f6", "ffffff")
AUTUMN = R("5a2614", "8e4018", "c26a22", "e8982e", "f8c860")
MAPLE = R("4a0f16", "7a1a22", "ab2c30", "d4493f", "f07a5c")
CHERRY = R("7a3a52", "b05a7a", "d886a2", "f0b4c6", "ffe2ec")
CRIMSON = R("3e0c14", "68141e", "92222a", "bc3a3a", "e06a5a")
BLOOD = R("2e070c", "520c16", "7a1620", "a42630", "cc4a48")
THORN_LEAF = R("2a2a14", "44401e", "625a2a", "807838", "a29a54")
OLIVE = R("2e3416", "4a5222", "687030", "889044", "aab060")
WILLOW = R("2a4422", "426a2e", "5f8c36", "86b048", "b8d870")
PALM = R("1e3a1e", "2e5a2a", "467e34", "68a03e", "9cc858")
STRAW = R("5a4420", "7e6230", "a68642", "c8a85a", "e4cc84")
MUSH_CAP = R("5a0e12", "8e1a1c", "c02c26", "e04a36", "f47a5a")
MUSH_STEM = R("8a7a62", "b4a284", "d6c6a6", "ece0c4", "faf2e0")
BONE = R("5c5242", "857a66", "ad9f86", "d2c6ac", "efe6d2")
CRYSTAL = R("2e1a5a", "4e2e8e", "7448c0", "a078e8", "dcc8ff")
SALT = R("7e7466", "a89e8c", "cfc6b2", "e8e2d2", "fbf8f0")
CACTUS = R("1e4024", "2e5e30", "44803c", "62a04a", "92c46a")
SPORE = R("3a1e4a", "5e3274", "8a52a2", "b47ec8", "e0b8ec")
SPORE_STEM = R("6e6466", "948a8a", "bab0ac", "d8d0c8", "f0eae2")
FUNGAL = R("4a1e3a", "742e56", "a04a7a", "c874a0", "eaa8c8")
MOSS = R("23381c", "34532a", "4c7234", "6c9440", "9cbc5a")
RED = R("6a0e12", "a01c1e", "d23a2e", "f06a4e", "ffb090")
WHITE = R("b0a8a0", "d8d2ca", "f0ece4", "faf8f2", "ffffff")
BLUE = R("2a2e6a", "3e4a9e", "5a6ec8", "86a0e6", "bcd0ff")
PURPLE = R("3a1a5a", "5a2a86", "7e44b0", "a46ad4", "d0a8f0")
YELLOW = R("7a5410", "b8861a", "e8b62a", "f8d850", "fff09a")
STEM = R("1e3a1a", "2e5426", "46742e", "62963a", "8eb858")


def darker(c, k=0.62):
    return tuple(int(v * k) for v in c[:3]) + (255,)


# What each pixel of a tree is (Canvas.kind). The sheets carry it in the
# alpha of solid pixels, so the season shader turns only the leaves and
# the felling art (tools/generate_felling.py) can part leaves from wood:
# leaves 255, fruit and blossom 253, everything else (wood, grass) 254.
OTHER, WOOD, LEAVES, FRUIT, GROUND = 0, 1, 2, 3, 4
MARK = {LEAVES: 255, FRUIT: 253}


class Canvas:
    """RGBA picture with a material per pixel (for the outline), a layer
    number per pixel (front shapes cast hollows on those behind) and a kind
    per pixel (wood, leaves, fruit, ground). Every piece of wood is also
    kept whole in its own picture (`wood`, `wood_out`), with the parts the
    leaves hide: that is the tree once its crown is shaken off."""

    def __init__(self, w, h, foot):
        self.w, self.h, self.foot = w, h, foot
        self.rgba = np.zeros((h, w, 4), np.uint8)
        self.out = np.zeros((h, w, 4), np.uint8)     # outline colour per pixel
        self.layer = np.full((h, w), -1, int)
        self.depth = np.full((h, w), -1, int)
        self.kind = np.zeros((h, w), np.uint8)
        self.wood = np.zeros((h, w, 4), np.uint8)
        self.wood_out = np.zeros((h, w, 4), np.uint8)
        self.mode = LEAVES
        self.marks = False
        # Hidden: drawn into the wood picture only (a trunk inside a crown).
        self.hidden = False
        self.count = 0
        self.posts = []
        self.ramps = []          # every ramp laid (rim_light steps along them)
        self.YY, self.XX = np.mgrid[0:h, 0:w].astype(float) + 0.5

    def _mark(self, mask, outline):
        if self.mode == WOOD:
            self.wood[mask] = self.rgba[mask] if not self.hidden else self.wood[mask]
            self.wood_out[mask] = outline
        if not self.hidden:
            self.kind[mask] = self.mode

    def fill(self, mask, colour, outline):
        if self.hidden:
            self.wood[mask] = colour
            self.wood_out[mask] = outline
            return self.count
        self.count += 1
        self.rgba[mask] = colour
        self.out[mask] = outline
        self.layer[mask] = self.count
        self._mark(mask, outline)
        return self.count

    def shaded(self, mask, tone_map, ramp, outline):
        """Fills mask with ramp[tone_map]."""
        if self.hidden:
            for k in range(5):
                self.wood[mask & (tone_map == k)] = ramp[k]
            self.wood_out[mask] = outline
            return self.count
        self.count += 1
        self.ramps.append(ramp)
        for k in range(5):
            m = mask & (tone_map == k)
            self.rgba[m] = ramp[k]
        self.out[mask] = outline
        self.layer[mask] = self.count
        self._mark(mask, outline)
        return self.count

    def put(self, x, y, colour, outline=None):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            if self.hidden:
                self.wood[y, x] = colour
                self.wood_out[y, x] = outline or darker(colour)
                return
            self.rgba[y, x] = colour
            self.out[y, x] = outline or darker(colour)
            if self.mode == WOOD:
                self.wood[y, x] = colour
                self.wood_out[y, x] = outline or darker(colour)
            self.kind[y, x] = self.mode
            if self.layer[y, x] < 0:
                self.count += 1
                self.layer[y, x] = self.count

    def as_kind(self, mode, hidden=False):
        """`with cv.as_kind(WOOD):` what is drawn inside is of that kind."""
        cv = self

        class _Kind:
            def __enter__(self):
                self.saved = (cv.mode, cv.hidden)
                cv.mode, cv.hidden = mode, hidden or cv.hidden

            def __exit__(self, *exc):
                cv.mode, cv.hidden = self.saved
        return _Kind()

    def shadow(self, cx, half, ry=3.0, alpha=70, contact=True):
        """A soft shadow on the ground round the foot, and (contact) a
        darker, narrower one right where the thing meets the ground."""
        def disc(h, r_y, a, x0):
            cy = self.foot
            for y in range(int(cy - r_y), int(cy + r_y) + 1):
                if not 0 <= y < self.h:
                    continue
                w = h * math.sqrt(max(0.0, 1 - ((y - cy) / r_y) ** 2))
                for x in range(int(x0 - w), int(x0 + w) + 1):
                    if 0 <= x < self.w and self.rgba[y, x, 3] < a:
                        self.rgba[y, x] = (0, 0, 0, a)
        disc(half, ry, alpha, cx)
        if contact:
            disc(half * 0.6, max(1.5, ry * 0.5), min(150, alpha + 45), cx + 1)

    def outline(self):
        """One pixel round the silhouette, each in the material's own darkest
        tone (never black), and no second ring."""
        self.rgba, self.kind = outlined(self.rgba, self.out, self.kind)

    def image(self):
        # Only the trees and bushes carry their kinds (see MARK).
        rgba = marked(self.rgba, self.kind) if self.marks else self.rgba
        row = getattr(self, "contact_row", None)
        if row is not None:
            rgba = contact_shadow(rgba, row)
        return Image.fromarray(rgba, "RGBA")


def outlined(rgba, out, kind, solid_at=200):
    """`rgba` with one pixel round its silhouette, each in the outline colour
    (`out`) of the pixel it edges, lifted off near-black toward its own hue
    (guide 5); and `kind` with the ring taking the kind it edges."""
    rgba = rgba.copy()
    kind = kind.copy()
    h, w = rgba.shape[:2]
    solid = rgba[..., 3] >= solid_at
    ring = np.zeros_like(solid)
    colour = np.zeros_like(rgba)
    ring_kind = np.zeros_like(kind)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        src = np.zeros_like(solid)
        ys = slice(max(0, -dy), h - max(0, dy))
        yd = slice(max(0, dy), h - max(0, -dy))
        xs = slice(max(0, -dx), w - max(0, dx))
        xd = slice(max(0, dx), w - max(0, -dx))
        src[yd, xd] = solid[ys, xs]
        new = src & ~solid & ~ring
        shifted = np.zeros_like(out)
        shifted[yd, xd] = out[ys, xs]
        colour[new] = shifted[new]
        sk = np.zeros_like(kind)
        sk[yd, xd] = kind[ys, xs]
        ring_kind[new] = sk[new]
        ring |= new
    lum = colour[..., 0] * 0.299 + colour[..., 1] * 0.587 + colour[..., 2] * 0.114
    low = ring & (lum < 38)
    k = np.where(low, 38.0 / np.maximum(lum, 8.0), 1.0)[..., None]
    lifted = np.clip(colour[..., :3] * k, 0, 255).astype(np.uint8)
    colour[..., :3] = np.where(low[..., None], lifted, colour[..., :3])
    rgba[ring] = colour[ring]
    rgba[ring, 3] = 255
    kind[ring] = ring_kind[ring]
    return rgba, kind


def rim_light(cv, min_out=30):
    """After the outline: the pixels just inside it on the upper and left
    sides step one tone up the ramp they were laid in, so a figure's lit
    edge reads against the ground (light from the upper left). Colours of
    no laid ramp are left, and no light pixel goes against a near-black
    outline. Used by the creature painters."""
    up = {}
    for r in cv.ramps:
        rr = [tuple(int(v) for v in c[:3]) for c in r]
        for k in range(len(rr) - 1):
            up.setdefault(rr[k], rr[k + 1])
    rgba = cv.rgba
    solid = rgba[..., 3] >= 200
    h, w = solid.shape
    pad = np.zeros((h + 2, w + 2), bool)
    pad[1:-1, 1:-1] = solid
    edge = np.zeros_like(solid)
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        edge |= solid & ~pad[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx]
    pe = np.zeros((h + 2, w + 2), bool)
    pe[1:-1, 1:-1] = edge
    lit = solid & ~edge & (pe[0:h, 1:w + 1] | pe[1:h + 1, 0:w])
    lum = lambda c: 0.299 * int(c[0]) + 0.587 * int(c[1]) + 0.114 * int(c[2])
    for y, x in zip(*np.nonzero(lit)):
        n = up.get(tuple(int(v) for v in rgba[y, x, :3]))
        if n is None:
            continue
        if lum(n) > 70 and any(edge[yy, xx] and lum(rgba[yy, xx]) < min_out
                               for yy, xx in ((y - 1, x), (y, x - 1)) if 0 <= yy and 0 <= xx):
            continue
        rgba[y, x, :3] = n


def marked(rgba, kind):
    """Solid pixels carry their kind in their alpha (see MARK)."""
    rgba = rgba.copy()
    solid = rgba[..., 3] >= 200
    a = np.full(kind.shape, 254, np.uint8)
    for k, v in MARK.items():
        a[kind == k] = v
    rgba[..., 3] = np.where(solid, a, rgba[..., 3])
    return rgba


def contact_shadow(rgba, row, depth=3, strength=(140, 105)):
    """A darker, tight shadow right under where a building meets the
    ground: two rows under the lowest solid pixel of each column near `row`,
    reaching one pixel past either end."""
    out = rgba.copy()
    h, w = rgba.shape[:2]
    solid = rgba[..., 3] >= 200
    feet = {}
    for x in range(w):
        col = np.nonzero(solid[max(0, row - depth):row + 1, x])[0]
        if len(col):
            feet[x] = max(0, row - depth) + int(col[-1])
    for x in list(feet):
        for nx in (x - 1, x + 1):
            if 0 <= nx < w and nx not in feet:
                feet[nx] = feet[x] - 1
    for x, y in feet.items():
        for k, a in enumerate(strength):
            yy = y + 1 + k
            if yy < h and out[yy, x, 3] < a:
                out[yy, x] = (0, 0, 0, a)
    return out


def _tone(lit):
    return np.select([lit > 0.62, lit > 0.24, lit > -0.16, lit > -0.56], [4, 3, 2, 1], 0)


def leaf_noise(cv, seed, cell=3.0):
    """Smooth noise with leaf-sized lumps (about `cell` px), -1..1. Added to
    a cluster's light it breaks the tone edges into leafy lumps, so a big
    cluster no longer shows rings of tone round its middle."""
    rnd = np.random.RandomState(seed % (2 ** 31))
    gw, gh = int(cv.w / cell) + 3, int(cv.h / cell) + 3
    table = rnd.rand(gh, gw) * 2 - 1
    gx, gy = cv.XX / cell, cv.YY / cell
    x0, y0 = np.floor(gx).astype(int), np.floor(gy).astype(int)
    fx, fy = gx - x0, gy - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = table[y0, x0] * (1 - fx) + table[y0, x0 + 1] * fx
    b = table[y0 + 1, x0] * (1 - fx) + table[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


def fold_lone(tone, mask):
    """Inside `mask`, a pixel whose tone differs from all four neighbours
    takes the tone most of them have (no speckle)."""
    t = tone.copy()
    nb = [np.roll(tone, s, a) for s, a in ((1, 0), (-1, 0), (1, 1), (-1, 1))]
    lone = mask & (nb[0] != tone) & (nb[1] != tone) & (nb[2] != tone) & (nb[3] != tone)
    stack = np.stack(nb)
    best = np.zeros_like(tone)
    count = np.full(tone.shape, -1)
    for k in range(5):
        c = (stack == k).sum(axis=0)
        better = c > count
        best = np.where(better, k, best)
        count = np.where(better, c, count)
    t[lone] = best[lone]
    return t


# ----------------------------------------------------------------- parts

def crown(cv, clusters, ramp, outline, seed, leaf_marks=True, hollow=True, light=None):
    """Leaf clusters [(cx, cy, r, depth)], drawn back to front (depth 0 is
    furthest), lower ones over higher ones. Each has a soft scalloped edge,
    is lit on its upper left and shaded on its lower right; a nearer cluster
    casts a thin hollow on the one behind it."""
    rnd = random.Random(seed)
    order = sorted(range(len(clusters)), key=lambda i: (clusters[i][3], clusters[i][1]))
    ids = {}
    leafy = leaf_noise(cv, seed * 31 + 7)
    for i in order:
        cx, cy, r, depth = clusters[i]
        bumps = max(4, int(r * 0.45))
        ph, ph2 = rnd.uniform(0, math.tau), rnd.uniform(0, math.tau)
        dx = (cv.XX - cx) / r
        dy = (cv.YY - cy) / r
        ang = np.arctan2(dy, dx)
        edge = 1.0 + 0.17 * np.abs(np.sin(bumps * ang + ph)) + 0.05 * np.sin(2 * bumps * ang + ph2) - 0.08
        # Leaf tips: the cluster's rim breaks into small leaves, one or two
        # pixels proud, a few pixels apart, so the crown's outline reads as
        # leaves rather than as a smooth cloud.
        n_tips = max(8, int(r * 1.6))
        tips = np.array([rnd.choice((0.0, 0.0, 1.0, 1.5, 2.2)) for _ in range(n_tips)]) / r
        bins = (((ang + math.pi) / math.tau) * n_tips + ph).astype(int) % n_tips
        frac = (((ang + math.pi) / math.tau) * n_tips + ph) % 1.0
        room = (cv.XX >= 6) & (cv.XX < cv.w - 6) & (cv.YY >= 4)     # tips never reach the frame
        edge = edge + tips[bins] * (1.0 - np.abs(frac - 0.5) * 2.0) ** 0.6 * room
        d = np.sqrt(dx * dx + dy * dy)
        inside = d <= edge
        nz = np.sqrt(np.clip(1.0 - (d / edge) ** 2, 0, 1))
        lit = 1.15 * (-0.6 * dx / edge - 0.8 * dy / edge + 0.4 * nz) - 0.24 * (2 - depth)
        if light is not None:
            # The crown as a whole is lit from above: its underside in shade.
            ly, lh = light
            lit = lit - 0.62 * (cv.YY - ly) / lh
        # Leaf lumps break the tone edges, more on big clusters (whose
        # rings showed most); lone pixels are folded back in.
        lit = lit + min(0.42, 0.016 * r + 0.1) * leafy
        ids[i] = cv.shaded(inside, fold_lone(_tone(lit), inside), ramp, outline)
        cv.depth[inside] = depth
    mine = np.isin(cv.layer, list(ids.values()))
    if hollow:
        # Hollows: just below-right of a nearer cluster's edge, on the cluster
        # behind it, one or two pixels deep.
        dep = cv.depth
        shade = np.zeros_like(mine)
        for sy, sx in ((1, 1), (2, 1), (1, 2), (1, 0), (2, 2)):
            front = np.full_like(dep, -1)
            front[sy:, sx:] = dep[:dep.shape[0] - sy, :dep.shape[1] - sx]
            shade |= (front > dep) & (dep >= 0)
        cv.rgba[shade & mine] = ramp[0]
        # A second, softer step of shade just beyond the hollow, so each
        # cluster stands off the one behind it at game size.
        soft = np.zeros_like(mine)
        for sy, sx in ((3, 2), (2, 3), (3, 1)):
            front = np.full_like(dep, -1)
            front[sy:, sx:] = dep[:dep.shape[0] - sy, :dep.shape[1] - sx]
            soft |= (front > dep) & (dep >= 0)
        soft &= mine & ~shade
        for k in range(1, 5):
            m = soft & np.all(cv.rgba == np.array(ramp[k], np.uint8), axis=-1)
            cv.rgba[m] = ramp[k - 1]
    # Each puff's upper-left edge catches the light: a crisp rim one tone
    # up (two on the crown's lit upper half), which is what tells one puff
    # from the next at game size.
    lay = cv.layer
    for i in order:
        cx, cy, r, depth = clusters[i]
        m = lay == ids[i]
        if not m.any():
            continue
        prev = np.zeros_like(m)
        prev[1:, 1:] = m[:-1, :-1]
        up = np.zeros_like(m)
        up[1:] = m[:-1]
        rim = m & ~(prev & up) & ((cv.XX - cx) + (cv.YY - cy) < 0)
        step = 2 if (light is None or cy < light[0]) else 1
        for k in range(4, -1, -1):
            sel = rim & np.all(cv.rgba == np.array(ramp[k], np.uint8), axis=-1)
            cv.rgba[sel] = ramp[min(4, k + step)]
    if leaf_marks:
        # Leaf shapes: little leaves (two pixels and a tip) a tone lighter
        # on each cluster's lit side, a tone darker on its shaded side, many
        # of them, so the crown reads as leaves and not as smooth balls.
        for i in order:
            cx, cy, r, depth = clusters[i]
            for _ in range(int(r * 2.4)):
                a = rnd.uniform(0, math.tau)
                rr = rnd.uniform(0.25, 0.75) * r
                x, y = int(cx + math.cos(a) * rr), int(cy + math.sin(a) * rr)
                if not (1 <= x < cv.w - 2 and 1 <= y < cv.h - 2) or cv.layer[y, x] != ids[i] or cv.layer[y, x + 1] != ids[i]:
                    continue
                lit_side = (x - cx) + (y - cy) < -r * 0.15
                if not lit_side and rnd.random() < 0.45:
                    continue
                cur = tuple(cv.rgba[y, x])
                k = ramp.index(cur) if cur in ramp else 2
                # Two tones off the cluster, so single leaves show at game
                # size: pale leaves catching the sun, dark ones in the shade.
                if lit_side:
                    nk = 4 if k >= 2 else k + 2
                else:
                    nk = max(0, k - 2) if k >= 2 else 0
                if nk == k:
                    nk = max(0, k - 1) if lit_side else k
                cv.rgba[y, x] = ramp[nk]
                cv.rgba[y, x + 1] = ramp[nk]
                # The leaf's tip, up and to the side it leans.
                tx = x + (2 if (x + y) % 2 else -1)
                if 0 <= tx < cv.w and cv.layer[y - 1, tx] == ids[i]:
                    cv.rgba[y - 1, tx] = ramp[nk]
    # The crown's rim never takes the deepest tone, so its outline always
    # stays darker than the leaves just inside it.
    rim = mine.copy()
    rim[1:-1, 1:-1] = mine[1:-1, 1:-1] & ~(mine[:-2, 1:-1] & mine[2:, 1:-1] & mine[1:-1, :-2] & mine[1:-1, 2:])
    lum = lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
    ol = max(38.0, lum(outline))     # outlined() lifts dark outlines to 38
    for _ in range(2):
        for k in range(3):
            if lum(ramp[k]) * 0.92 + 4 < ol + 6:
                cv.rgba[rim & np.all(cv.rgba == np.array(ramp[k], np.uint8), axis=-1)] = ramp[k + 1]
        grown = rim.copy()
        grown[1:-1, 1:-1] |= mine[1:-1, 1:-1] & (rim[:-2, 1:-1] | rim[2:, 1:-1] | rim[1:-1, :-2] | rim[1:-1, 2:])
        rim = grown
    return ids


def crown_shadow(cv, mask_rows, ramp, depth=4):
    """The crown's shadow on the wood under it: the `depth` rows of trunk and
    boughs just below the leaves a tone darker (light comes from above)."""
    leaves = cv.kind == LEAVES
    wood = cv.kind == WOOD
    under = np.zeros_like(leaves)
    for k in range(1, depth + 1):
        under[k:] |= leaves[:-k]
    m = under & wood
    for k in range(1, 5):
        sel = m & np.all(cv.rgba == np.array(ramp[k], np.uint8), axis=-1)
        cv.rgba[sel] = ramp[k - 1]


def trunk(cv, x, top, w_bottom, w_top, ramp, outline, lean=0.0, roots=3, grooves=True, seed=0):
    """A trunk from the foot up to `top`, tapering, bending by `lean` at the
    top; bark lit on the left with grooves; roots spreading at the foot."""
    foot = cv.foot
    rnd = random.Random(seed)
    mask = np.zeros((cv.h, cv.w), bool)
    tone = np.zeros((cv.h, cv.w), int)
    span = max(foot - top, 1)
    # The lit, mid and shaded bands wander a little up the trunk, so it
    # reads as a round, uneven trunk, not a striped pipe.
    wob = [rnd.uniform(-0.07, 0.07) for _ in range(int(span / 5) + 3)]

    def wander(y):
        f = (foot - y) / 5.0
        i = int(f)
        return wob[i] + (wob[i + 1] - wob[i]) * (f - i)
    for y in range(int(top), foot + 1):
        t = (foot - y) / span
        w = w_bottom + (w_top - w_bottom) * t
        # The foot flares into the roots over the lowest few pixels.
        base = max(0.0, 1 - (foot - y) / max(4.0, w_bottom * 1.3))
        w += w_bottom * 0.8 * base * base
        c = x + lean * t * t
        x0, x1 = c - w / 2, c + w / 2
        for xx in range(int(math.floor(x0)), int(math.ceil(x1))):
            if not 0 <= xx < cv.w:
                continue
            u = (xx + 0.5 - x0) / max(w, 1)
            if u < 0 or u > 1:
                continue
            u += wander(y)
            k = 4 if u < 0.1 else 3 if u < 0.3 else 2 if u < 0.56 else 1 if u < 0.86 else 0
            mask[y, xx] = True
            tone[y, xx] = k
    if grooves:
        # Bark: a few long grooves, each a tone darker with its lit lip on
        # the left, wavering up the trunk at their own heights.
        for _ in range(max(3, int(w_bottom * span / 30))):
            gy = rnd.uniform(top + 2, foot - 2)
            ln = rnd.randint(5, 12)
            gu = rnd.uniform(0.3, 0.8)
            for s in range(ln):
                y = int(gy) - s
                if y < top or y > foot:
                    break
                row = np.nonzero(mask[y])[0]
                if len(row) < 4:
                    continue
                gx = int(round(row[0] + gu * (len(row) - 1) + rnd.choice((-0.4, 0, 0, 0.4))))
                if mask[y, gx]:
                    tone[y, gx] = max(0, tone[y, gx] - 2)
                    if gx - 1 >= row[0] and tone[y, gx - 1] < 4 and gu < 0.6:
                        tone[y, gx - 1] = min(4, tone[y, gx - 1] + 1)
    # Roots: flaring out along the ground, thick at the trunk.
    for k in range(roots):
        side = -1 if k % 2 == 0 else 1
        reach = rnd.uniform(4.5, 8.5) + w_bottom * 0.35
        y0 = foot - rnd.uniform(3, 6)
        for s in range(int(reach) + 1):
            t = s / max(reach, 1)
            px = x + side * (w_bottom / 2 - 1 + s)
            py = y0 + t * (foot - y0)
            th = max(1, int(round(2.8 * (1 - t))))
            for d in range(th):
                yy, xx = int(py) + d, int(px)
                if 0 <= yy <= foot and 0 <= xx < cv.w:
                    mask[yy, xx] = True
                    tone[yy, xx] = 2 if side < 0 and d == 0 else 1
    with cv.as_kind(WOOD):
        cv.shaded(mask, tone, ramp, outline)


def limb(cv, a, b, wa, wb, ramp, outline):
    """A branch from a to b, tapering, lit on its upper left."""
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) * 2 + 2
    mask = np.zeros((cv.h, cv.w), bool)
    tone = np.zeros((cv.h, cv.w), int)
    vx, vy = b[0] - a[0], b[1] - a[1]
    ln = max(math.hypot(vx, vy), 1e-6)
    nx, ny = -vy / ln, vx / ln
    for k in range(n + 1):
        t = k / n
        cx, cy = a[0] + vx * t, a[1] + vy * t
        w = wa + (wb - wa) * t
        for s in np.linspace(-w / 2, w / 2, max(2, int(w * 2) + 1)):
            px, py = int(cx + nx * s), int(cy + ny * s)
            if 0 <= px < cv.w and 0 <= py < cv.h:
                mask[py, px] = True
                lit = -(nx * s) * 0.4 - ny * s * 0.4
                tone[py, px] = 3 if lit > 0.3 else 2 if lit > -0.4 else 1
    with cv.as_kind(WOOD):
        cv.shaded(mask, tone, ramp, outline)


def branches(cv, x, y, ramp, outline, spread, length, depth, width, seed, droop=0.0):
    """A bare crown: branches forking upward (dead and charred trees)."""
    rnd = random.Random(seed)

    def grow(px, py, ang, ln, w, d):
        ex, ey = px + math.cos(ang) * ln, py + math.sin(ang) * ln + droop * ln * 0.2
        limb(cv, (px, py), (ex, ey), w, max(1.0, w * 0.6), ramp, outline)
        if d <= 0:
            return
        for side in (-1, 1):
            # Uneven: one side often shorter, or missing at the tips.
            if d == 1 and rnd.random() < 0.3:
                continue
            grow(ex, ey, ang + side * rnd.uniform(0.3, 0.75) * spread, ln * rnd.uniform(0.5, 0.8), max(1.0, w * 0.62), d - 1)
    grow(x, y, -math.pi / 2 + rnd.uniform(-0.15, 0.15), length, width, depth)


def tier_pine(cv, cx, top, bottom, width, tiers, ramp, outline, snow=False, seed=0):
    """A conifer of `tiers` skirts, each a broad triangle with a fringe of
    needles along its foot, the upper skirts over the lower; snow lying on
    their upper faces for a snowy pine."""
    rnd = random.Random(seed)
    span = bottom - top
    ids = []
    for i in reversed(range(tiers)):
        t0 = i / tiers
        apex = top + span * (t0 * 0.78)
        foot_y = top + span * min(1.0, (i + 1) / tiers * 0.92 + 0.08)
        half = width / 2 * (0.32 + 0.68 * (i + 1) / tiers)
        dx = (cv.XX - cx)
        rel = (cv.YY - apex) / max(foot_y - apex, 1)
        fringe = 1.6 * np.abs(np.sin((cv.XX + i * 3) * 0.95))
        inside = (rel >= 0) & (cv.YY <= foot_y + fringe) & (np.abs(dx) <= half * np.clip(rel, 0, 1) + 0.6)
        u = dx / max(half, 1)
        lit = -0.8 * u - 0.6 * (rel - 0.5) - 0.15
        tone = _tone(lit)
        # The skirt's own underside a tone darker.
        tone = np.where(cv.YY > foot_y - 1.5, np.maximum(tone - 1, 0), tone)
        ids.append(cv.shaded(inside, tone, ramp, outline))
    # Hollows under each skirt's fringe.
    lay = cv.layer
    front = np.full_like(lay, -1)
    front[1:, :] = lay[:-1, :]
    shade = (front > lay) & np.isin(lay, ids) & (cv.rgba[..., 0] != SNOW[4][0])
    cv.rgba[shade] = ramp[0]
    if snow:
        # Snow on each skirt's upper face where it shows: pixels with no
        # needles (or a higher skirt's fringe) just above, left of centre.
        tree = np.isin(lay, ids)
        above = np.zeros_like(tree)
        above[1:] = tree[:-1] & (lay[:-1] == lay[1:])
        top_edge = tree & ~above
        below = np.zeros_like(top_edge)
        below[1:] = top_edge[:-1]
        u_all = (cv.XX - cx) / max(width / 2, 1)
        lit_side = u_all < 0.45
        snow_top = top_edge & lit_side
        snow_under = below & tree & lit_side & (u_all < 0.1)
        cv.rgba[snow_top] = SNOW[4]
        cv.rgba[snow_under] = SNOW[2]
        # Only the snow is edged in its dark cold blue-grey.
        cv.out[snow_top | snow_under] = C("2e3c50")
    # Needle marks.
    for _ in range(int(width * span / 40)):
        x, y = rnd.randrange(int(cx - width / 2), int(cx + width / 2)), rnd.randrange(int(top), int(bottom))
        if 0 <= x < cv.w - 1 and 0 <= y < cv.h - 1 and cv.layer[y, x] in ids and cv.layer[y + 1, x] == cv.layer[y, x]:
            cur = tuple(cv.rgba[y, x])
            if cur in ramp:
                k = ramp.index(cur)
                nk = min(4, k + 1) if x < cx else max(0, k - 1)
                cv.rgba[y, x] = ramp[nk]
                cv.rgba[y + 1, x] = ramp[nk]


SNOW_OUT = C("2e3c50")


def snow_on(cv, tree, cx, half, seed, same=None, keep=None):
    """Snow lying on every upper face of `tree` (a mask): clumps one to
    three pixels deep on the lit left, thinner and in shaded blue toward
    the right, with gaps where the boughs shed it, so it reads as snow
    lying in lumps, not a white line traced round each edge. `same`, a
    per-pixel layer, makes a face wherever the pixel above belongs to
    another layer (the bough above); `keep` masks pixels to leave alone.
    Only the snow is edged in its cold blue-grey."""
    h, w = tree.shape
    above = np.zeros_like(tree)
    if same is None:
        above[1:] = tree[:-1]
    else:
        above[1:] = tree[:-1] & (same[:-1] == same[1:])
    face = tree & ~above
    rnd = np.random.RandomState(seed % (2 ** 31))
    # Per column: how deep the snow lies and whether it lies at all,
    # changing smoothly every few pixels (clumps, not a dotted line).
    knots = rnd.rand(w // 3 + 3)
    xs = np.arange(w) / 3.0
    i0 = xs.astype(int)
    fr = xs - i0
    lump = knots[i0] * (1 - fr) + knots[i0 + 1] * fr
    u = (np.arange(w) + 0.5 - cx) / max(half, 1)
    depth = np.where(u < 0.25, 1 + 2.2 * lump, np.where(u < 0.6, 0.6 + 1.6 * lump, 1.1 * lump - 0.3))
    lies = lump > np.where(u < 0.25, 0.12, np.where(u < 0.6, 0.3, 0.55))
    snow = np.zeros((h, w), int)  # 0 none, else snow tone + 1
    for y, x in zip(*np.nonzero(face)):
        if not lies[x]:
            continue
        d = max(1, int(round(depth[x])))
        lit = u[x] < 0.45
        for k in range(d):
            yy = y + k
            if yy >= h or not tree[yy, x] or (keep is not None and keep[yy, x]):
                break
            last = k == d - 1 and d > 1
            tone = (2 if last else 4 if k == 0 else 3) if lit else (1 if last else 2)
            snow[yy, x] = max(snow[yy, x], tone + 1)
    m = snow > 0
    for k in range(5):
        cv.rgba[snow == k + 1] = SNOW[k]
    cv.out[m] = SNOW_OUT
    return m


def dots(cv, area, count, colour, hi, seed, size=2):
    """Fruit, berries or blossom: small round accents on the crown."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = area
    placed = 0
    for _ in range(count * 6):
        if placed >= count:
            break
        x, y = rnd.randrange(int(x0), int(x1)), rnd.randrange(int(y0), int(y1))
        if not (0 <= x < cv.w - size and 0 <= y < cv.h - size) or cv.rgba[y, x, 3] < 200:
            continue
        with cv.as_kind(FRUIT):
            for dy in range(size):
                for dx in range(size):
                    cv.put(x + dx, y + dy, colour, darker(colour, 0.55))
            cv.put(x, y, hi, darker(colour, 0.55))
        placed += 1


def ellipse_mask(cv, cx, cy, rx, ry):
    return ((cv.XX - cx) / rx) ** 2 + ((cv.YY - cy) / ry) ** 2 <= 1.0


def lit_tone(cv, cx, cy, rx, ry, bias=0.0):
    dx, dy = (cv.XX - cx) / rx, (cv.YY - cy) / ry
    nz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    return _tone(-0.55 * dx - 0.75 * dy + 0.45 * nz + bias)


def blob(cv, cx, cy, rx, ry, ramp, outline, bias=0.0):
    m = ellipse_mask(cv, cx, cy, rx, ry)
    cv.shaded(m, lit_tone(cv, cx, cy, rx, ry, bias), ramp, outline)
    return m


def poly(cv, pts, colour, outline):
    from PIL import ImageDraw
    img = Image.new("L", (cv.w, cv.h), 0)
    ImageDraw.Draw(img).polygon(pts, fill=255)
    m = np.array(img) > 0
    cv.fill(m, colour, outline)
    return m


def grass_tuft(cv, x, ramp=LEAF, outline=LEAF_OUT):
    """A small tuft of grass at the foot (as the reference's trees stand in)."""
    with cv.as_kind(GROUND):
        for k, (dx, h) in enumerate(((-2, 3), (-1, 4), (0, 3), (1, 5), (2, 3))):
            for j in range(h):
                cv.put(x + dx, cv.foot - 1 - j, ramp[3] if j == h - 1 else ramp[2], outline)


# --------------------------------------------------------------- species

def round_tree(cv, cx, crown_y, crown_w, crown_h, ramp, out, seed, trunk_h=None, trunk_w=7, bark=BARK, bark_out=BARK_OUT,
               lumps=9, fruit=None, blossom=None, lean=0.0):
    """A broadleaf: thick trunk with roots and two boughs, then a crown of
    leaf clusters, back ones darker, front ones lit."""
    rnd = random.Random(seed)
    cv.shadow(cx, crown_w * 0.42, ry=3.2)
    top = crown_y + crown_h * 0.2
    trunk(cv, cx, top, trunk_w * 1.25, max(3, trunk_w * 0.6), bark, bark_out, lean=lean, roots=4, seed=seed)
    fork = crown_y + crown_h * 0.58
    for side in (-1, 1):
        limb(cv, (cx + lean * 0.6, fork), (cx + side * crown_w * 0.24 + lean, crown_y + crown_h * 0.12), max(2, trunk_w * 0.42), 1.6, bark, bark_out)
    clusters = []
    hx, hy = crown_w / 2, crown_h / 2
    r0 = min(hx * 0.46, hy * 0.62)
    jit = lambda v: v * rnd.uniform(0.9, 1.1)

    def row(n, y, spread, r, depth):
        for k in range(n):
            u = (k + 0.5) / n - 0.5 if n > 1 else 0.0
            clusters.append((cx + lean + u * 2 * spread + rnd.uniform(-1, 1), y + abs(u) * hy * 0.25 + rnd.uniform(-1, 1), jit(r), depth))
    # A dome of clumps: the top, a back row, a full middle row, a lower front row.
    row(1, crown_y - hy * 0.62, 0, r0 * 0.85, 0)
    row(3, crown_y - hy * 0.38, hx * 0.55, r0 * 0.95, 0)
    row(max(3, lumps // 2), crown_y + hy * 0.02, hx * 0.66, r0, 1)
    row(3, crown_y + hy * 0.38, hx * 0.42, r0 * 0.92, 2)
    crown(cv, clusters, ramp, out, seed, light=(crown_y, hy))
    crown_shadow(cv, None, bark)
    if fruit:
        dots(cv, (cx - hx * 0.8, crown_y - hy * 0.4, cx + hx * 0.8, crown_y + hy * 0.7), fruit[0], fruit[1], fruit[2], seed + 1)
    if blossom:
        dots(cv, (cx - hx * 0.9, crown_y - hy * 0.8, cx + hx * 0.9, crown_y + hy * 0.6), blossom[0], blossom[1], blossom[2], seed + 2)
    grass_tuft(cv, cx - trunk_w // 2 - 3)
    grass_tuft(cv, cx + trunk_w // 2 + 3)


def bush(cv, cx, w, h, ramp, out, seed, berries=None, snow=False, outline_ramp=None):
    cv.shadow(cx, w * 0.5, ry=2.6)
    rnd = random.Random(seed)
    base = cv.foot - 1
    clusters = []
    for k in range(5):
        u = (k + 0.5) / 5 - 0.5
        clusters.append((cx + u * w * 0.75, base - h * 0.55 - (0.25 - abs(u)) * h * 0.4, h * rnd.uniform(0.34, 0.42), 0))
    for k in range(4):
        u = (k + 0.5) / 4 - 0.5
        clusters.append((cx + u * w * 0.7, base - h * 0.3, h * rnd.uniform(0.34, 0.4), 2))
    crown(cv, clusters, ramp, out, seed)
    if berries:
        dots(cv, (cx - w * 0.45, base - h * 0.85, cx + w * 0.45, base - 2), berries[0], berries[1], berries[2], seed + 3)
    if snow:
        # Snow in lumps on the bush's outer top only (on inner faces it
        # reads as white cracks).
        snow_on(cv, cv.rgba[..., 3] >= 200, cx, w / 2, seed * 7 + 5)


def willow(cv, cx, crown_y, w, h, ramp, out, seed, trunk_w=7):
    rnd = random.Random(seed)
    cv.shadow(cx, w * 0.45, ry=3.2)
    hidden_trunk(cv, cx, crown_y - h * 0.3, trunk_w, 3, seed)
    with cv.as_kind(WOOD, hidden=True):
        for side in (-1, 1):
            limb(cv, (cx, crown_y), (cx + side * w * 0.3, crown_y - h * 0.2), max(2, trunk_w * 0.4), 1.6, BARK, BARK_OUT)
    trunk(cv, cx, crown_y + h * 0.1, trunk_w, trunk_w * 0.6, BARK, BARK_OUT, seed=seed)
    clusters = [(cx + (k / 6 - 0.5) * w * 0.76, crown_y - h * 0.15 + abs(k / 6 - 0.5) * h * 0.2, w * 0.19, k % 2) for k in range(7)]
    crown(cv, clusters, ramp, out, seed)
    # Hanging curtains of leaves, swaying a little, each its own length.
    for k in range(int(w / 3.2)):
        x = cx - w * 0.44 + k * 3.2 + rnd.uniform(-0.5, 0.5)
        y0 = crown_y - h * 0.05 + abs(x - cx) * 0.25
        ln = rnd.uniform(h * 0.55, h * 0.95)
        lit_side = x < cx
        for j in range(int(ln)):
            xx = x + math.sin(j * 0.25 + k) * 0.8
            t = j / ln
            # Each curtain two pixels wide, its tone changing in runs of
            # three or four pixels (no speckle), lighter on the lit side.
            run = (j // 4 + k) % 3
            tone = (3 if lit_side else 2) - (1 if t > 0.6 else 0) - (1 if run == 2 else 0)
            tone = max(1, tone)
            cv.put(xx, y0 + j, ramp[tone], out)
            cv.put(xx + 1, y0 + j, ramp[max(0, tone - 1)], out)


def palm(cv, cx, top, ramp, out, seed, bend=10):
    rnd = random.Random(seed)
    cv.shadow(cx + bend * 0.5, 16, ry=3)
    foot = cv.foot
    # A ringed trunk curving to one side.
    pts = []
    n = foot - top
    for j in range(n + 1):
        t = j / n
        pts.append((cx + bend * t * t, foot - j))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        limb(cv, (x0, y0), (x1, y1), 5.5 - 2.0 * (foot - y0) / n, 5.5 - 2.0 * (foot - y1) / n, R("4a3418", "6e5226", "947034", "b8924a", "d8b46a"), C("2e2010"))
    with cv.as_kind(WOOD):
        for j in range(4, n, 3):
            x, y = pts[j]
            for dx in range(-2, 3):
                cv.put(x + dx, y, (110, 82, 38, 255), C("2e2010"))
    tx, ty = pts[-1]
    # Fronds: feathered blades fanning out and drooping.
    for k in range(8):
        a = -math.pi / 2 + (k - 3.5) / 3.5 * 1.55 + rnd.uniform(-0.1, 0.1)
        ln = rnd.uniform(22, 28)
        prev = (tx, ty)
        for s in range(1, int(ln)):
            t = s / ln
            x = tx + math.cos(a) * s
            y = ty + math.sin(a) * s + (t * t) * 13
            tone = 3 if math.cos(a) < 0 else 2
            cv.put(x, y, ramp[tone], out)
            cv.put(x, y + 1, ramp[tone - 1], out)
            cv.put(x + 1, y, ramp[tone], out)
            if t > 0.12:
                # Leaflets hanging from the rib, longer toward the middle.
                n = 2 + int(3 * math.sin(math.pi * t))
                for j in range(1, n + 1):
                    cv.put(x - 0.5, y + 1 + j, ramp[max(0, tone - (1 if j > 2 else 0))], out)
                    if s % 2 == 0:
                        cv.put(x + 0.8, y + 1 + j, ramp[max(0, tone - 1)], out)
            prev = (x, y)
    for k in range(3):
        cv.put(tx - 1 + k, ty + 2, (110, 60, 30, 255), C("3a1e10"))


def cypress(cv, cx, top, w, ramp, out, seed):
    cv.shadow(cx, w * 0.6, ry=3)
    hidden_trunk(cv, cx, top + 12, 5, 2, seed, stubs=True)
    trunk(cv, cx, cv.foot - 10, 5, 4, BARK, BARK_OUT, roots=2, seed=seed)
    span = cv.foot - 8 - top
    clusters = []
    for k in range(9):
        t = k / 8
        y = top + span * (0.08 + 0.86 * t)
        r = w / 2 * (0.45 + 0.55 * math.sin(math.pi * (0.25 + 0.75 * t)))
        for side in (-1, 1):
            clusters.append((cx + side * r * 0.35, y, r * 0.75, 0 if side > 0 else 1))
        clusters.append((cx - r * 0.1, y + 1, r * 0.7, 2))
    crown(cv, clusters, ramp, out, seed)


def thorny(cv, cx, ramp, out, seed, crown_w=40, crown_y=None, height=None, berries=True):
    """A twisted thorn tree: a gnarled trunk, sparse clusters, thorns on its boughs."""
    rnd = random.Random(seed)
    crown_y = crown_y or cv.foot - 52
    cv.shadow(cx, crown_w * 0.4, ry=3)
    trunk(cv, cx, crown_y + 10, 7, 4, BARK, BARK_OUT, lean=-3, seed=seed)
    tips = []
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.55
        ex, ey = cx - 2 + math.cos(a) * crown_w * 0.42, crown_y + 8 + math.sin(a) * 18
        limb(cv, (cx - 2, crown_y + 12), (ex, ey), 2.5, 1.2, BARK, BARK_OUT)
        tips.append((ex, ey))
    clusters = [(x, y, crown_w * rnd.uniform(0.17, 0.21), k % 2) for k, (x, y) in enumerate(tips)]
    clusters += [(cx + rnd.uniform(-10, 10), crown_y + rnd.uniform(-4, 6), crown_w * 0.2, 2) for _ in range(3)]
    crown(cv, clusters, ramp, out, seed)
    for (x, y) in tips:
        for k in range(3):
            cv.put(x + rnd.uniform(-5, 5), y + rnd.uniform(-2, 6), BONE[3], BARK_OUT)
    if berries:
        dots(cv, (cx - crown_w * 0.5, crown_y - 12, cx + crown_w * 0.5, crown_y + 14), 6, RED[2], RED[4], seed + 7)


def bare(cv, cx, ramp, out, seed, top_h, w_bottom=7, embers=False, spread=1.0):
    cv.shadow(cx, 14, ry=3)
    trunk_top = cv.foot - top_h * 0.45
    trunk(cv, cx, trunk_top, w_bottom, w_bottom * 0.6, ramp, out, lean=-1, seed=seed)
    rnd = random.Random(seed)
    for k, a in enumerate((-math.pi / 2 - 0.55 * spread, -math.pi / 2 + 0.1, -math.pi / 2 + 0.6 * spread)):
        ln = top_h * rnd.uniform(0.2, 0.28)
        start = (cx + (k - 1) * 1.5, trunk_top + 2)
        end = (start[0] + math.cos(a) * ln, start[1] + math.sin(a) * ln)
        limb(cv, start, end, w_bottom * 0.45, 2, ramp, out)
        branches(cv, end[0], end[1], ramp, out, spread=0.9, length=ln * 0.5, depth=3, width=2.0, seed=seed + k * 13)
    if embers:
        for _ in range(16):
            x, y = rnd.randrange(int(cx - w_bottom), int(cx + w_bottom)), rnd.randrange(int(trunk_top), cv.foot - 2)
            if cv.rgba[y, x, 3] >= 200 and tuple(cv.rgba[y, x]) in ramp[:3]:
                with cv.as_kind(WOOD):
                    cv.put(x, y, EMBER[2], out)
                    cv.put(x, y + 1, EMBER[1], out)
    grass_tuft(cv, cx - w_bottom // 2 - 3, STRAW, darker(STRAW[0]))


def dry_shrub(cv, cx, seed):
    rnd = random.Random(seed)
    cv.shadow(cx, 16, ry=2.5)
    foot = cv.foot
    out = darker(STRAW[0], 0.7)
    for k in range(26):
        a = -math.pi / 2 + rnd.uniform(-1.2, 1.2)
        ln = rnd.uniform(10, 24) * (1 - abs(a + math.pi / 2) * 0.35)
        x0 = cx + rnd.uniform(-4, 4)
        for s in range(int(ln)):
            t = s / ln
            x = x0 + math.cos(a) * s
            y = foot - 1 + math.sin(a) * s
            tone = 3 if math.cos(a) < 0 else 2
            if t > 0.8:
                tone = 4 if math.cos(a) < 0 else 3
            cv.put(x, y, STRAW[tone], out)
        if rnd.random() < 0.4:
            cv.put(x0 + math.cos(a) * ln, foot - 1 + math.sin(a) * ln - 1, STRAW[4], out)


def thorn_bush(cv, cx, seed):
    rnd = random.Random(seed)
    cv.shadow(cx, 20, ry=2.6)
    foot = cv.foot
    for k in range(9):
        x0 = cx + rnd.uniform(-14, 14)
        y0 = foot - 1
        ex, ey = x0 + rnd.uniform(-10, 10), foot - rnd.uniform(12, 22)
        mid = ((x0 + ex) / 2 + rnd.uniform(-5, 5), (y0 + ey) / 2 - 4)
        limb(cv, (x0, y0), mid, 2.2, 1.6, BARK, BARK_OUT)
        limb(cv, mid, (ex, ey), 1.6, 1.0, BARK, BARK_OUT)
        for t in (0.3, 0.6, 0.85):
            x = mid[0] + (ex - mid[0]) * t
            y = mid[1] + (ey - mid[1]) * t
            cv.put(x + (1 if k % 2 else -1), y, BONE[3], BARK_OUT)
    dots(cv, (cx - 16, foot - 22, cx + 16, foot - 4), 7, RED[2], RED[4], seed)
    clusters = [(cx + rnd.uniform(-12, 12), foot - rnd.uniform(6, 16), rnd.uniform(3.5, 5), k % 2) for k in range(5)]
    crown(cv, clusters, THORN_LEAF, darker(THORN_LEAF[0], 0.7), seed, hollow=False)


def fungal_bush(cv, cx, seed):
    rnd = random.Random(seed)
    cv.shadow(cx, 20, ry=2.6)
    foot = cv.foot
    clusters = [(cx + (k - 2) * 6, foot - 9 - (2 - abs(k - 2)) * 2.5, rnd.uniform(6, 8), k % 2) for k in range(5)]
    crown(cv, clusters, FUNGAL, darker(FUNGAL[0], 0.7), seed)
    for k in range(5):
        x, y = cx + rnd.uniform(-15, 15), foot - rnd.uniform(4, 18)
        cap = ellipse_mask(cv, x, y, 3.6, 2.0) & (cv.YY < y + 0.6)
        cv.shaded(cap, lit_tone(cv, x, y, 3.6, 2.0, 0.2), SPORE, darker(SPORE[0], 0.7))
        cv.put(x, y + 1, SPORE_STEM[3])



def bezier(pts, n=60):
    """Points along a Bezier curve through control points `pts`."""
    P = np.array(pts, float)
    out = []
    for t in np.linspace(0, 1, n):
        Q = P.copy()
        while len(Q) > 1:
            Q = Q[:-1] * (1 - t) + Q[1:] * t
        out.append(Q[0])
    return out


def tube(cv, path, w0, w1, ramp, outline, bias=0.0, draw=True):
    """A rounded tube along `path`, tapering from w0 to w1, lit like a
    cylinder from the upper left. Returns (mask, tone, ox, oy, along):
    ox/oy are each pixel's offset from the tube's spine in radii."""
    best = np.full((cv.h, cv.w), np.inf)
    ox = np.zeros((cv.h, cv.w))
    oy = np.zeros_like(ox)
    along = np.zeros_like(ox)
    n = len(path)
    for i, (px, py) in enumerate(path):
        r = max(0.7, (w0 + (w1 - w0) * i / max(n - 1, 1)) / 2)
        dx = (cv.XX - px) / r
        dy = (cv.YY - py) / r
        d = dx * dx + dy * dy
        b = d < best
        best = np.where(b, d, best)
        ox = np.where(b, dx, ox)
        oy = np.where(b, dy, oy)
        along = np.where(b, i / max(n - 1, 1), along)
    inside = (best <= 1.0) & (cv.YY <= cv.foot)
    nz = np.sqrt(np.clip(1 - best, 0, 1))
    tone = _tone(-0.75 * ox - 0.55 * oy + 0.35 * nz - 0.1 + bias)
    if draw:
        cv.shaded(inside, tone, ramp, outline)
    return inside, tone, ox, oy, along


def separate(cv, mask, colour):
    """Before drawing `mask` over earlier shapes: a 1 px edge of `colour`
    where it borders them, so overlapping parts stay readable."""
    solid = cv.rgba[..., 3] >= 200
    ring = np.zeros_like(mask)
    ring[1:, :] |= mask[:-1, :]
    ring[:-1, :] |= mask[1:, :]
    ring[:, 1:] |= mask[:, :-1]
    ring[:, :-1] |= mask[:, 1:]
    ring &= ~mask & solid
    cv.rgba[ring] = colour


def post(cv, x, y, colour):
    """A pixel laid after the outline (floating spores, sparkles)."""
    cv.posts.append((int(x), int(y), colour))


STONE = R("2e2a36", "4a4552", "6a6474", "8e889a", "b4aec0")
PINK = R("6a1e3a", "a83a62", "e0708e", "f8a8bc", "ffe0e8")
ORANGE = R("6a2a0c", "a8481a", "e07a2a", "f8a84a", "ffd890")


def mushroom(cv, cx):
    """A giant toadstool: a domed, spotted cap with gills under its rim, a
    fibrous stem with a skirt and a bulbous foot, and a few young ones."""
    cv.shadow(cx, 20, ry=3.4)
    foot = cv.foot
    stem_out = darker(MUSH_STEM[0], 0.7)
    cap_out = darker(MUSH_CAP[0], 0.75)
    # Stem: a slight curve, bulbous foot.
    m, tone, ox, oy, _ = tube(cv, bezier([(cx + 1, foot - 3), (cx + 2, foot - 20), (cx - 1, foot - 40)]), 11, 8, MUSH_STEM, stem_out, bias=0.25, draw=False)
    base = ellipse_mask(cv, cx + 0.5, foot - 4.5, 8, 4.5) & (cv.YY <= foot)
    m |= base
    tone = np.where(base & ~(np.abs(ox) <= 1), lit_tone(cv, cx + 0.5, foot - 4, 8, 4.5, 0.25), tone)
    # Fibres: a few broken vertical streaks a tone darker.
    fib = m & (np.abs(np.sin(cv.XX * 2.1)) > 0.93) & (np.sin(cv.YY * 0.7 + cv.XX) > 0.2) & (tone >= 2)
    tone = np.where(fib, tone - 1, tone)
    cv.shaded(m, tone, MUSH_STEM, stem_out)
    # The skirt: a hanging ring under the cap.
    ring_y = foot - 30
    skirt = ellipse_mask(cv, cx + 1, ring_y, 7.5, 2.6) & (cv.YY >= ring_y - 1)
    separate(cv, skirt, MUSH_STEM[1])
    cv.shaded(skirt, np.where(cv.YY > ring_y + 1, 2, np.where(cv.XX < cx, 4, 3)), MUSH_STEM, stem_out)
    # Gills: the underside under the rim, lines radiating from the stem.
    cap_y = foot - 44
    gills = ellipse_mask(cv, cx, cap_y + 5, 22, 4.5) & (cv.YY >= cap_y + 3)
    ang = np.arctan2(cv.YY - (cap_y + 2), (cv.XX - cx) * 0.35)
    gt = np.where(np.sin(ang * 26) > 0.35, 1, 2)
    gt = np.where(cv.YY > cap_y + 7, 1, gt)
    cv.shaded(gills, gt, MUSH_STEM, stem_out)
    # Stem top shows through the gills.
    neck = (np.abs(cv.XX - cx + 0.5) <= 3.5) & (cv.YY >= cap_y + 5) & (cv.YY <= cap_y + 10)
    cv.shaded(neck, np.where(cv.XX < cx - 1, 2, 1), MUSH_STEM, stem_out)
    # Cap: a dome whose rim droops at the sides.
    rx, ry = 24, 17
    u = (cv.XX - cx) / rx
    rim = cap_y + 4 + 3.0 * u * u
    cap = ellipse_mask(cv, cx, cap_y + 4, rx, ry) & (cv.YY <= rim)
    dx, dy = (cv.XX - cx) / rx, (cv.YY - (cap_y + 2)) / ry
    nz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lit = -0.55 * dx - 0.7 * dy + 0.5 * nz - 0.15
    tone = _tone(lit)
    tone = np.where(cv.YY > rim - 1.5, np.minimum(tone, 1), tone)     # rim's lip in shade
    cv.shaded(cap, tone, MUSH_CAP, cap_out)
    # Warts: white flecks, larger on the crown, squashed towards the rim.
    rnd = random.Random(17)
    spots = [(-11, -9, 3.0), (-2, -13, 2.6), (8, -10, 3.2), (16, -3, 2.2), (-17, -1, 2.0), (2, -4, 2.4), (-8, 0, 1.8), (10, 1, 1.6), (-3, -19, 1.5)]
    for sx, sy, r in spots:
        x, y = cx + sx, cap_y + 4 + sy
        squash = 1 - 0.45 * abs(sx) / rx
        sm = ellipse_mask(cv, x, y, r * squash + 0.3, r * 0.7) & cap & (cv.YY < rim - 1)
        cv.rgba[sm] = WHITE[3]
        sh = sm & (cv.XX > x) & (cv.YY > y)
        cv.rgba[sh] = WHITE[1]
    # Young toadstools at the foot.
    for bx, h, r in ((cx - 15, 7, 4.2), (cx - 10, 4, 3.0), (cx + 15, 5, 3.4)):
        for y in range(foot - h, foot):
            cv.put(bx, y, MUSH_STEM[3], stem_out)
            cv.put(bx + 1, y, MUSH_STEM[1], stem_out)
        cm = ellipse_mask(cv, bx + 0.5, foot - h, r, r * 0.8) & (cv.YY < foot - h + 1)
        cv.shaded(cm, lit_tone(cv, bx + 0.5, foot - h, r, r * 0.8, 0.1), MUSH_CAP, cap_out)
        cv.put(bx - 1, foot - h - 2, WHITE[3])


def crystal_cluster(cv, cx):
    """Crystals: six-sided prisms growing from a grey-violet rock, each with
    a lit left face, a mid front face and a dark right face, faceted tips."""
    cv.shadow(cx, 18, ry=3.2)
    foot = cv.foot
    out = darker(CRYSTAL[0], 0.7)
    stone_out = darker(STONE[0], 0.8)
    # Rock the cluster grows from.
    for (dx, dy, rx, ry) in ((-8, -4, 9, 5), (7, -4, 10, 5.5), (0, -2, 12, 4)):
        m = ellipse_mask(cv, cx + dx, foot + dy, rx, ry) & (cv.YY <= foot)
        separate(cv, m, STONE[0])
        cv.shaded(m, lit_tone(cv, cx + dx, foot + dy, rx, ry, -0.1), STONE, stone_out)
    shards = [(-12, -26, 30, 9), (13, 24, 34, 9), (18, 44, 18, 7), (-19, -46, 16, 6), (1, 5, 56, 13), (-6, -12, 26, 9), (8, 14, 20, 8)]
    tips = []
    for (dx, deg, L, w) in shards:
        a = math.radians(deg)
        bx, by = cx + dx, foot - 4
        ax, ay = math.sin(a), -math.cos(a)           # along the shard
        nx, ny = math.cos(a), math.sin(a)            # across it
        rx_, ry_ = cv.XX - bx, cv.YY - by
        v = rx_ * ax + ry_ * ay
        u = rx_ * nx + ry_ * ny
        tip_h = w * 0.75
        half = w / 2
        body = (v >= 0) & (v <= L - tip_h) & (np.abs(u) <= half)
        tip = (v > L - tip_h) & (v <= L) & (np.abs(u) <= half * (L - v) / tip_h)
        m = body | tip
        k = np.where(u < -half / 3, 3, np.where(u <= half / 3, 2, 1))
        k = np.where(tip, np.where(u < -half / 3 * (L - v) / tip_h, 4, np.where(u <= 0.5, 3, 2)), k)
        k = np.where(body & (v < 5), np.maximum(k - 1, 0), k)              # foot in the rock's shade
        # A streak of inner light up the front face.
        streak = body & (np.abs(u + half * 0.05) < 0.6) & (v > L * 0.25) & (v < L * 0.7)
        k = np.where(streak, 4, k)
        separate(cv, m, CRYSTAL[0])
        cv.shaded(m, k, CRYSTAL, out)
        tips.append((bx + ax * L, by + ay * L, w))
    # A sparkle near the tallest tip.
    tx, ty, _ = max(tips, key=lambda t: -t[1])
    for ddx, ddy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
        post(cv, tx - 4 + ddx, ty + 6 + ddy, CRYSTAL[4])


def salt_spire(cv, cx):
    """Salt: a cluster of cubic salt crystals, each with a bright top, a lit
    left face and a shaded right face, stepped (hopper) rims on their tops,
    small cubes stacked on and around the big one."""
    cv.shadow(cx, 20, ry=3.2)
    foot = cv.foot
    out = darker(SALT[0], 0.6)

    def cube(x, y, a, h, tilt=0.0):
        bf = (x, y)
        bl, br = (x - a, y - a * 0.5 + tilt), (x + a, y - a * 0.5 - tilt)
        tf, tl, tr = (x, y - h), (x - a, y - a * 0.5 - h + tilt), (x + a, y - a * 0.5 - h - tilt)
        tb = (x, y - a - h)
        for pts, k in (([bf, bl, tl, tf], 3), ([bf, br, tr, tf], 1), ([tf, tl, tb, tr], 4)):
            from PIL import ImageDraw
            img = Image.new("L", (cv.w, cv.h), 0)
            ImageDraw.Draw(img).polygon(pts, fill=255)
            m = np.array(img) > 0
            separate(cv, m, SALT[0])
            cv.fill(m, SALT[k], out)
        # Hopper steps: a smaller rhombus inset on the top, the front edge lit.
        ins = 0.45
        cxx, cyy = x, y - h - a * 0.5
        for (px, py), (qx, qy) in (((cxx - a * ins, cyy), (cxx, cyy + a * 0.5 * ins)), ((cxx, cyy + a * 0.5 * ins), (cxx + a * ins, cyy))):
            n = int(max(abs(qx - px), abs(qy - py)) * 2) + 1
            for t in np.linspace(0, 1, n):
                cv.put(px + (qx - px) * t, py + (qy - py) * t, SALT[2], out)
        for yy in range(int(y - h) + 1, int(y)):
            cv.put(x - 1, yy, SALT[4], out)
        # Faint growth lines across the shaded face.
        for k in range(1, int(h / 4)):
            yy = y - k * 4
            for t in np.linspace(0, 1, int(a * 2)):
                cv.put(x + 1 + (a - 1) * t, yy - (a * 0.5) * t, SALT[0], out)

    cube(cx - 12, foot - 1, 7, 11)
    cube(cx + 15, foot - 1, 6, 9)
    cube(cx + 2, foot - 2, 11, 19)
    cube(cx + 1, foot - 24, 6, 9)
    cube(cx - 5, foot + 0.5, 4, 5)
    for bx, r in ((cx - 21, 1.8), (cx + 22, 1.6), (cx + 9, 1.4)):
        m = ellipse_mask(cv, bx, foot - 1, r + 0.6, r * 0.8)
        separate(cv, m, SALT[0])
        cv.shaded(m, lit_tone(cv, bx, foot - 1, r + 0.6, r * 0.8, 0.2), SALT, out)


def cactus(cv, cx):
    """A saguaro: ribbed, rounded columns with arms that bend up from
    elbows, rows of pale spines on the ribs, flowers on top."""
    cv.shadow(cx, 15, ry=3)
    foot = cv.foot
    out = darker(CACTUS[0], 0.7)
    spine = (226, 220, 184, 255)

    def ribbed(path, w0, w1, ribs):
        m, tone, ox, oy, along = tube(cv, path, w0, w1, CACTUS, out, bias=0.15, draw=False)
        groove = np.zeros_like(m)
        for r in ribs:
            groove |= np.abs(ox - r) < 0.11
        tone = np.where(groove & m, np.maximum(tone - 1, 0), tone)
        separate(cv, m, CACTUS[0])
        cv.shaded(m, tone, CACTUS, out)
        return m, ox, along

    arms = [
        (bezier([(cx - 3, foot - 24), (cx - 16, foot - 23), (cx - 15, foot - 32), (cx - 15, foot - 46)]), 8, 7),
        (bezier([(cx + 3, foot - 16), (cx + 15, foot - 15), (cx + 13, foot - 24), (cx + 13, foot - 34)]), 7, 6),
    ]
    marks = []
    for path, w0, w1 in arms:
        m, ox, along = ribbed(path, w0, w1, (-0.35, 0.35))
        marks.append(m)
    m, ox, along = ribbed(bezier([(cx, foot - 2), (cx, foot - 30), (cx, foot - 54)]), 13, 11, (-0.55, 0.0, 0.5))
    marks.append(m)
    # Spines: pale specks along the ridges, every few pixels.
    for mm in marks:
        ys, xs = np.nonzero(mm)
        for y, x in zip(ys, xs):
            if (y * 3 + x * 5) % 11 == 0 and tuple(cv.rgba[y, x]) in (CACTUS[3], CACTUS[2]) and mm[y, max(0, x - 1)] and mm[y, min(cv.w - 1, x + 1)]:
                cv.rgba[y, x] = spine
    # Flowers on the crown and the left arm.
    for fx, fy in ((cx - 2, foot - 60), (cx + 3, foot - 59), (cx - 15, foot - 50)):
        for ddx, ddy, col in ((0, 0, PINK[3]), (1, 0, PINK[2]), (0, 1, PINK[2]), (1, 1, PINK[1]), (0, -1, PINK[4])):
            cv.put(fx + ddx, fy + ddy, col, darker(PINK[0], 0.8))
    grass_tuft(cv, cx - 9, STRAW, darker(STRAW[0]))
    grass_tuft(cv, cx + 10, STRAW, darker(STRAW[0]))


def bone_arch(cv, cx):
    """A great beast's remains, side on: a backbone arching out of the sand,
    ribs curving down from it to the ground , a horned skull lying at its end."""
    cv.shadow(cx, 26, ry=3.4)
    foot = cv.foot
    out = darker(BONE[0], 0.7)
    spine = bezier([(cx - 27, foot - 1), (cx - 20, foot - 58), (cx + 12, foot - 52), (cx + 16, foot - 12)], 120)
    ribs = (0.2, 0.38, 0.56, 0.74)
    for far in (False,):
        for k, t in enumerate(ribs):
            sx, sy = spine[int(t * (len(spine) - 1))]
            lean = (t - 0.5) * 14
            ox = -6 if far else 1
            pts = [(sx + ox * 0.3, sy + 1), (sx + ox + 12 + lean * 0.3, sy + 6), (sx + ox + 11 + lean, foot - 8), (sx + ox + 3 + lean * 1.1, foot)]
            m, tone, *_ = tube(cv, bezier(pts, 60), 4.2, 1.8, BONE, out, bias=-0.45 if far else 0.05, draw=False)
            m &= cv.YY <= foot
            separate(cv, m, BONE[0])
            cv.shaded(m, tone, BONE, out)
    # The backbone itself, then knuckled vertebrae along it.
    bm, bt, *_ = tube(cv, spine, 2.4, 4.0, BONE, out, bias=0.05, draw=False)
    bm &= cv.YY <= foot
    separate(cv, bm, BONE[0])
    cv.shaded(bm, bt, BONE, out)
    for k in range(9):
        t = 0.2 + 0.8 * k / 8
        vx, vy = spine[int(t * (len(spine) - 1))]
        r = 2.6 - 1.0 * abs(t - 0.5)
        m = ellipse_mask(cv, vx, vy, r, r * 0.9) & (cv.YY <= foot)
        separate(cv, m, BONE[0])
        cv.shaded(m, lit_tone(cv, vx, vy, r, r * 0.9, 0.15), BONE, out)
    # Skull at the backbone's end, a horn curling back from it.
    sx, sy = cx + 20, foot - 6
    horn, ht, *_ = tube(cv, bezier([(sx, sy - 5), (sx + 2, sy - 14), (sx + 8, sy - 15), (sx + 8, sy - 9)], 40), 4.5, 1.5, BONE, out, bias=0.1, draw=False)
    separate(cv, horn, BONE[0])
    cv.shaded(horn, ht, BONE, out)
    skull = (ellipse_mask(cv, sx, sy, 7, 5.5) | ellipse_mask(cv, sx + 5, sy + 2.5, 5, 3.5)) & (cv.YY <= foot)
    separate(cv, skull, BONE[0])
    cv.shaded(skull, lit_tone(cv, sx + 1, sy, 9, 7, 0.15), BONE, out)
    for ddx, ddy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        cv.rgba[int(sy - 1 + ddy), int(sx - 1 + ddx)] = BONE[0]
    cv.rgba[int(sy + 3), int(sx + 3):int(sx + 9)] = BONE[1]
    for t in range(int(sx + 3), int(sx + 9), 2):
        cv.rgba[int(sy + 4), t] = BONE[4]
    grass_tuft(cv, cx - 28, STRAW, darker(STRAW[0]))
    grass_tuft(cv, cx + 4, STRAW, darker(STRAW[0]))


def hidden_trunk(cv, x, top, w_bottom, w_top, seed, ramp=BARK, outline=BARK_OUT, stubs=False):
    """The trunk running on up inside a conifer's needles to near its tip:
    drawn only into the wood picture (what lies on the ground once the
    needles are shaken off)."""
    with cv.as_kind(WOOD, hidden=True):
        trunk(cv, x, top, w_bottom, w_top, ramp, outline, roots=0, seed=seed)
        if stubs:
            # The stubs of its boughs, snapped short, a side at a time.
            foot = cv.foot - 12
            rnd = random.Random(seed + 5)
            y = foot - 4
            k = 0
            while y > top + 8:
                side = -1 if k % 2 else 1
                t = (foot - y) / max(foot - top, 1)
                w = w_bottom + (w_top - w_bottom) * t
                limb(cv, (x + side * w * 0.3, y), (x + side * (w / 2 + 1.6), y - 2), 2.0, 1.4, ramp, outline)
                y -= rnd.randint(9, 15)
                k += 1


def needle_pad(cv, x, y, rx, ry, ramp, out, seed):
    """A flat cloud of pine needles: tufted top edge lit from the upper
    left, a flat shaded underside, needle strokes across it."""
    rnd = random.Random(seed)
    u = (cv.XX - x) / rx
    ph = rnd.uniform(0, 6)
    tuft = 1.4 * np.abs(np.sin(cv.XX * 0.9 + ph)) + 0.8 * np.abs(np.sin(cv.XX * 0.37 + ph * 2))
    topy = y - ry * np.sqrt(np.clip(1 - u * u, 0, 1)) + tuft * 0.8
    boty = y + ry * 0.5 * np.sqrt(np.clip(1 - u * u, 0, 1)) + 1.2 * np.abs(np.sin(cv.XX * 0.8 + ph))
    m = (np.abs(u) <= 1.0) & (cv.YY >= topy) & (cv.YY <= boty)
    v = (cv.YY - topy) / np.maximum(boty - topy, 1)
    lit = -0.55 * u - 1.3 * (v - 0.35) + 0.1
    tone = _tone(lit)
    tone = np.where(cv.YY > boty - 1.2, 0, tone)
    for _ in range(int(rx * ry * 0.35)):
        px, py = int(rnd.uniform(x - rx * 0.9, x + rx * 0.9)), int(rnd.uniform(y - ry * 0.8, y + ry * 0.3))
        if 0 <= px < cv.w - 1 and 0 <= py < cv.h - 1 and m[py, px] and m[py + 1, px + 1]:
            t = int(tone[py, px])
            nt = min(4, t + 1) if v[py, px] < 0.45 else max(0, t - 1)
            tone[py, px] = nt
            tone[py + 1, px + (1 if px > x else -1) if 0 <= px + (1 if px > x else -1) < cv.w else px] = nt
    separate(cv, m, ramp[0])
    cv.shaded(m, tone, ramp, out)
    return m


def bonsai(cv, cx, ramp, out, seed):
    """The mountain pine: a windswept, twisting trunk with flat, tiered
    clouds of needles on long boughs."""
    cv.shadow(cx, 30, ry=3.4)
    foot = cv.foot
    path = bezier([(cx + 2, foot), (cx - 12, foot - 32), (cx + 18, foot - 62), (cx + 2, foot - 96)], 90)
    m, tone, ox, oy, along = tube(cv, path, 13, 5, BARK, BARK_OUT, draw=False)
    m &= cv.YY <= foot
    grooves = m & (np.abs(np.sin(ox * 4.2 + cv.YY * 0.15)) < 0.18) & (tone >= 1)
    tone = np.where(grooves, tone - 1, tone)
    with cv.as_kind(WOOD):
        cv.shaded(m, tone, BARK, BARK_OUT)
    trunk(cv, cx + 2, foot - 5, 13, 11, BARK, BARK_OUT, roots=4, seed=seed)

    def at(t):
        return path[min(len(path) - 1, int(t * (len(path) - 1)))]
    pads = [
        (0.30, (cx - 26, foot - 46), 14, 6),
        (0.52, (cx + 26, foot - 60), 15, 6.5),
        (0.70, (cx - 22, foot - 78), 16, 6.5),
        (0.92, (cx + 22, foot - 92), 12, 5.5),
        (1.00, (cx + 1, foot - 101), 21, 8),
    ]
    for k, (t, (px, py), rx, ry) in enumerate(pads):
        sx, sy = at(t)
        if t < 1.0:
            b = bezier([(sx, sy), ((sx + px) / 2, sy - 3), (px, py + 2)], 30)
            bm, bt, *_ = tube(cv, b, 4.5, 2.5, BARK, BARK_OUT, draw=False)
            with cv.as_kind(WOOD):
                cv.shaded(bm, bt, BARK, BARK_OUT)
        needle_pad(cv, px + rx * 0.25, py - ry * 0.6, rx * 0.7, ry * 0.8, ramp, out, seed + k * 5)
        needle_pad(cv, px, py, rx, ry, ramp, out, seed + k * 5 + 1)


def bough_pine(cv, cx, top, bottom, width, levels, ramp, out, seed, snow=False):
    """A full, bushy spruce: tiers of drooping boughs whose lower edges hang
    in lobes, needle strokes on each, the upper tiers over the lower."""
    rnd = random.Random(seed)
    span = bottom - top
    ids = []
    for i in reversed(range(levels)):
        t1 = (i + 1) / levels
        apex = top + span * (i / levels) * 0.72
        foot_y = top + span * t1
        half = width / 2 * (0.24 + 0.76 * t1 ** 0.85)
        dx = cv.XX - cx
        rel = (cv.YY - apex) / max(foot_y - apex, 1)
        nl = max(2, int(round(2 * half / 15)))
        lobe_w = 2 * half / nl
        f = ((dx + half) / lobe_w) % 1.0 * 2 - 1
        hang = foot_y + 2.4 * (1 - f * f) + 3.0 * (np.abs(dx) / max(half, 1)) ** 2
        # Needle tips along the lower edge: runs of one to three columns
        # hanging a pixel lower, at random, not a regular saw-tooth.
        tips = np.zeros(cv.w)
        col, on = 0, rnd.random() < 0.5
        while col < cv.w:
            run = rnd.choice((1, 1, 2, 2, 3))
            tips[col:col + run] = 1.0 if on else 0.0
            col, on = col + run, not on
        teeth = np.broadcast_to(tips, cv.XX.shape)
        side = half * np.clip(rel, 0, 1) ** 0.85 + 0.5
        inside = (rel >= 0) & (np.abs(dx) <= side) & (cv.YY <= hang + teeth)
        u = dx / max(half, 1)
        lit = -0.8 * u - 0.8 * (rel - 0.45) + 0.12 + 0.2 * (1 - np.abs(f)) * (rel > 0.6)
        tone = _tone(lit)
        gap = (np.abs(f) > 0.88) & (rel > 0.75)
        tone = np.where(gap, np.maximum(tone - 1, 0), tone)
        tone = np.where(cv.YY > hang - 1, np.maximum(tone - 1, 0), tone)
        # Each bough's lobe: a lit crest along its middle and a dark crease
        # between lobes, so the boughs read one by one.
        crest = (np.abs(f) < 0.35) & (rel > 0.55) & (cv.YY < hang - 2)
        tone = np.where(crest & (u < 0.3), np.minimum(tone + 1, 4), tone)
        crease = (np.abs(f) > 0.8) & (rel > 0.5)
        tone = np.where(crease, np.maximum(tone - 1, 0), tone)
        # Needle strokes: diagonals of two or three pixels sweeping down and
        # out from the trunk, pale on the lit side, dark on the shaded side.
        for _ in range(int(half * (foot_y - apex) * 0.3)):
            px, py = int(rnd.uniform(cx - half, cx + half)), int(rnd.uniform(apex + 2, foot_y))
            dxs = 1 if px > cx else -1
            ln = rnd.choice((2, 2, 3))
            pts = [(py + k, px + dxs * k) for k in range(ln)]
            if all(0 <= yy < cv.h and 0 <= xx < cv.w and inside[yy, xx] for yy, xx in pts):
                tt = int(tone[py, px])
                lit_here = (px - cx) < half * 0.25 and rel[py, px] < 0.85
                nt = min(4, tt + 1) if lit_here else max(0, tt - 1)
                for yy, xx in pts:
                    tone[yy, xx] = nt
        ids.append(cv.shaded(inside, tone, ramp, out))
    lay = cv.layer
    front = np.full_like(lay, -1)
    front[1:, :] = lay[:-1, :]
    shade = (front > lay) & np.isin(lay, ids)
    # The hollow under each tier two pixels deep near the trunk.
    front2 = np.full_like(lay, -1)
    front2[2:, :] = lay[:-2, :]
    deep = (front2 > lay) & np.isin(lay, ids) & (np.abs(cv.XX - cx) < width * 0.3)
    cv.rgba[shade | deep] = ramp[0]
    if snow:
        # Snow lying in lumps on each tier's upper face (snow_on).
        snow_on(cv, np.isin(lay, ids), cx, width / 2, seed * 7 + 3, same=lay)


def spore_tree(cv, cx, seed):
    """A giant fungus: a pale, curving stalk on rooting feet, a great
    umbrella cap with glowing spots and hanging threads, two shelf caps on
    short side stalks, spores drifting off it."""
    rnd = random.Random(seed)
    cv.shadow(cx, 30, ry=3.4)
    foot = cv.foot
    so = darker(SPORE_STEM[0], 0.7)
    co = darker(SPORE[0], 0.7)
    for side, reach in ((-1, 12), (1, 10), (-1, 6)):
        r, rt, *_ = tube(cv, bezier([(cx + side * 2, foot - 8), (cx + side * reach * 0.7, foot - 4), (cx + side * reach, foot)], 30), 5, 2, SPORE_STEM, so, draw=False)
        cv.shaded(r, rt, SPORE_STEM, so)
    stalk = bezier([(cx, foot), (cx - 6, foot - 40), (cx + 8, foot - 72), (cx - 1, foot - 92)], 90)
    m, tone, ox, oy, along = tube(cv, stalk, 15, 8, SPORE_STEM, so, bias=0.1, draw=False)
    rings = m & (np.abs(np.sin(cv.YY * 0.5 + ox * 1.2)) < 0.14)
    tone = np.where(rings, np.maximum(tone - 1, 0), tone)
    cv.shaded(m, tone, SPORE_STEM, so)

    def cap(x, y, rx, ry, spots):
        under = ellipse_mask(cv, x, y + 1, rx - 1, ry * 0.4) & (cv.YY >= y)
        separate(cv, under, SPORE_STEM[0])
        cv.shaded(under, np.where(np.sin((cv.XX - x) * 1.4) > 0.3, 1, 2), SPORE_STEM, so)
        u = (cv.XX - x) / rx
        rim = y + 1.5 + 2.5 * u * u
        top = ellipse_mask(cv, x, y + 1, rx, ry) & (cv.YY <= rim)
        dx, dy = (cv.XX - x) / rx, (cv.YY - y) / ry
        nz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
        t = _tone(-0.5 * dx - 0.7 * dy + 0.5 * nz - 0.1)
        t = np.where(cv.YY > rim - 1.2, np.minimum(t, 1), t)
        separate(cv, top, SPORE[0])
        cv.shaded(top, t, SPORE, co)
        for _ in range(spots):
            px, py = rnd.uniform(x - rx * 0.75, x + rx * 0.75), rnd.uniform(y - ry * 0.8, y - 1)
            if top[int(py), int(px)] and top[int(py), int(px) + 1]:
                cv.rgba[int(py), int(px)] = SPORE[4]
                cv.rgba[int(py), int(px) + 1] = SPORE[3]
        return top

    for (t, ex, ey, rx, ry) in ((0.42, cx - 26, foot - 58, 13, 6), (0.28, cx + 25, foot - 40, 14, 6.5)):
        sx, sy = stalk[int(t * (len(stalk) - 1))]
        b, bt, *_ = tube(cv, bezier([(sx, sy), ((sx + ex) / 2, sy - 1), (ex, ey + 2)], 30), 5, 3, SPORE_STEM, so, draw=False)
        cv.shaded(b, bt, SPORE_STEM, so)
        cap(ex, ey, rx, ry, 4)
    top_y = foot - 98
    cap(cx - 1, top_y, 36, 17, 10)
    # Threads hanging from the great cap's rim.
    for k in range(9):
        x = int(cx - 30 + k * 7.5 + rnd.uniform(-1, 1))
        u = (x - cx + 1) / 36
        y0 = int(top_y + 2 + 2.5 * u * u)
        for j in range(int(rnd.uniform(4, 10))):
            if 0 <= y0 + j < cv.h and cv.rgba[y0 + j, x, 3] == 0:
                cv.put(x, y0 + j, SPORE[2] if j < 3 else SPORE[3], co)
    # Drifting spores.
    for _ in range(9):
        x, y = rnd.uniform(cx - 40, cx + 40), rnd.uniform(top_y - 18, foot - 30)
        post(cv, x, y, SPORE[4])
        post(cv, x + 1, y, SPORE[3])


def fallen_log(cv, cx):
    """A fallen trunk: a rounded log with bark furrows, a sawn end showing
    its rings, a broken end in splinters, moss on its back, a branch stub
    and bracket fungi on its side."""
    cv.shadow(cx, 36, ry=3.2)
    foot = cv.foot
    y = foot - 8
    m, tone, ox, oy, along = tube(cv, [(x, y) for x in np.linspace(cx - 30, cx + 28, 60)], 15, 14, BARK, BARK_OUT, draw=False)
    jag = cv.XX < cx - 30 + 3.2 * np.abs(np.sin(cv.YY * 1.35)) + 1.0
    m &= ~jag
    furrow = np.zeros_like(m)
    for k in (-0.55, -0.1, 0.35, 0.72):
        furrow |= np.abs(oy - k - 0.06 * np.sin(cv.XX * 0.45 + k * 5)) < 0.075
    tone = np.where(furrow & m, np.maximum(tone - 1, 0), tone)
    cracks = m & (((cv.XX.astype(int) * 7) % 23) == 0) & (oy > -0.4)
    tone = np.where(cracks, np.maximum(tone - 1, 0), tone)
    cv.shaded(m, tone, BARK, BARK_OUT)
    # Broken end: pale splinters on the left.
    wood = R("5a3c20", "8a6036", "b88c58", "d8b07a", "eed0a0")
    for k, (sy, ln) in enumerate(((y - 5, 4), (y - 1, 6), (y + 3, 3))):
        for j in range(ln):
            cv.put(cx - 29 - j, sy + (j // 2) * (1 if k == 2 else -1) * 0, wood[3] if j < ln - 1 else wood[2], darker(wood[0], 0.7))
    # Sawn end on the right with rings.
    end = ellipse_mask(cv, cx + 29, y, 4.2, 7.4)
    rr = np.sqrt(((cv.XX - cx - 29.5) / 4.2) ** 2 + ((cv.YY - y) / 7.4) ** 2)
    et = np.where((rr * 4).astype(int) % 2 == 0, 3, 2)
    et = np.where(rr > 0.82, 1, et)
    et = np.where(rr < 0.15, 1, et)
    separate(cv, end, BARK[0])
    cv.shaded(end, et, wood, darker(wood[0], 0.7))
    # Moss over its back, strands hanging down.
    moss = m & (oy < -0.5 + 0.25 * np.sin(cv.XX * 0.33)) & (np.sin(cv.XX * 0.21 + 1) > -0.45)
    cv.rgba[moss] = MOSS[2]
    cv.rgba[moss & (oy < -0.72)] = MOSS[3]
    cv.rgba[moss & (oy < -0.86) & (cv.XX < cx + 10)] = MOSS[4]
    rnd = random.Random(3)
    ys, xs = np.nonzero(moss)
    for _ in range(8):
        i = rnd.randrange(len(xs))
        x0 = xs[i]
        col = np.nonzero(moss[:, x0])[0]
        yb = col.max()
        for j in range(1, rnd.randint(2, 4)):
            if m[yb + j, x0]:
                cv.rgba[yb + j, x0] = MOSS[1]
    # A branch stub on top.
    st, stt, *_ = tube(cv, bezier([(cx - 6, y - 4), (cx - 8, y - 8), (cx - 10, y - 10)], 20), 5, 4, BARK, BARK_OUT, draw=False)
    separate(cv, st, BARK[0])
    cv.shaded(st, stt, BARK, BARK_OUT)
    cv.rgba[ellipse_mask(cv, cx - 10, y - 10, 1.6, 1.2) & st] = wood[3]
    # Bracket fungi on its side.
    for bx, by, r in ((cx + 8, y + 2, 3.4), (cx + 13, y - 1, 2.6), (cx - 18, y + 3, 2.8)):
        bm = ellipse_mask(cv, bx, by, r, r * 0.6) & (cv.YY <= by + 0.5)
        separate(cv, bm, wood[0])
        cv.shaded(bm, np.clip(lit_tone(cv, bx, by, r, r * 0.6, 0.2), 1, 3), wood, darker(wood[0], 0.7))
    grass_tuft(cv, cx - 20)
    grass_tuft(cv, cx + 4)
    grass_tuft(cv, cx + 22)


# --------------------------------------------------------------- flowers

def _bloom_cells(kind, x, y, k):
    """Pixels (dx, dy, tone index into the bloom ramp) of one bloom."""
    if kind == "daisy":
        cells = [(-2, 0, 3), (2, 0, 2), (0, -2, 4), (0, 2, 2), (-1, -1, 4), (1, -1, 3), (-1, 1, 3), (1, 1, 1), (-3, 0, 3), (3, 0, 1), (0, -3, 3)]
        return cells, [(0, 0, 3), (1, 0, 2), (0, 1, 1)]
    if kind == "tulip":
        cells = []
        for dy in range(-1, 4):
            for dx in range(-2, 3):
                if dy == 3 and abs(dx) == 2:
                    continue
                cells.append((dx, dy, 3 if dx < -0.5 else 2 if dx < 1 else 1))
        cells += [(-2, -2, 4), (0, -2, 3), (2, -2, 2)]
        cells += [(0, 0, 1), (0, 1, 1)]                 # the seam between petals
        return cells, []
    if kind == "bluebell":
        return [(-1, 0, 3), (0, 0, 2), (1, 0, 1), (-1, 1, 3), (0, 1, 2), (1, 1, 1), (-2, 2, 3), (-1, 2, 2), (0, 2, 0), (1, 2, 1), (2, 2, 1)], []
    if kind == "lupine":
        cells = []
        for dy in range(0, 9):
            half = 0 if dy < 2 else 1
            for dx in range(-half, half + 1):
                cells.append((dx, dy, 3 if dx < 0 or (dx == 0 and dy % 3 == 0) else 2 if dx == 0 else 1))
        return cells, []
    # lily: a six-pointed star with a spotted throat.
    cells = [(0, -3, 4), (0, -2, 3), (-3, -1, 3), (-2, -1, 3), (3, -1, 2), (2, -1, 2), (-2, 2, 2), (-1, 1, 3), (2, 2, 1), (1, 1, 2), (-1, -1, 4), (1, -1, 3), (-1, 0, 3), (1, 0, 2), (0, 1, 2)]
    return cells, [(0, 0, 2), (0, -1, 1)]


FLOWER_PLANS = {
    # kind: (bloom positions relative to the foot, bloom ramps per bloom, centre ramp)
    "daisy": ([(-7, -13), (1, -19), (7, -11), (-1, -9)], [WHITE] * 4, YELLOW),
    "tulip": ([(-6, -15), (2, -19), (7, -12)], [RED, YELLOW, RED], None),
    "bluebell": ([(-6, -12), (-2, -8), (5, -13), (8, -9), (1, -18)], [BLUE] * 5, None),
    "lupine": ([(-5, -21), (1, -24), (6, -18)], [PURPLE, PINK, PURPLE], None),
    "lily": ([(-5, -15), (5, -19)], [YELLOW, ORANGE], ORANGE),
}


def flower(kind, seed):
    """A clump of flowers: a fan of broad leaves at the foot, thin stems,
    blooms of two colours at staggered heights (Dimraeth: clumps of two or
    three colours)."""
    cv = Canvas(32, 32, 29)
    rnd = random.Random(seed)
    cx = 16
    foot = cv.foot
    so = darker(STEM[0], 0.75)
    plan, ramps, centre = FLOWER_PLANS[kind]
    # Stems first, then the leaves over their feet, then the blooms.
    for (bx, by) in plan:
        top = (cx + bx, foot + by + (0 if kind != "bluebell" else -2))
        mid = (cx + bx * 0.4, foot + by * 0.5)
        for (x, y) in bezier([(cx + bx * 0.15, foot - 1), mid, top], 40):
            cv.put(x, y, STEM[2], so)
    for ang, ln in ((-160, 7), (-128, 9), (-52, 9), (-22, 7), (-100, 6)):
        a = math.radians(ang)
        x1, y1 = cx + math.cos(a) * ln, foot - 1 + math.sin(a) * ln
        path = bezier([(cx, foot - 1), (cx + math.cos(a) * ln * 0.5, foot - 1 + math.sin(a) * ln * 0.7 - 1), (x1, y1 + 1)], 30)
        m, t, *_ = tube(cv, path, 3.2, 1.0, STEM, so, bias=0.2, draw=False)
        m &= cv.YY < foot
        cv.shaded(m, np.clip(t, 1, 4), STEM, so)
    for i, (bx, by) in enumerate(plan):
        ramp = ramps[i]
        po = darker(ramp[0], 0.8)
        x, y = cx + bx, foot + by
        cells, mid = _bloom_cells(kind, x, y, i)
        for dx, dy, k in cells:
            cv.put(x + dx, y + dy, ramp[k], po)
        for dx, dy, k in mid:
            cv.put(x + dx, y + dy, centre[k + 1], po)
    cv.outline()
    return cv.image()


# --------------------------------------------------------------- the list

def draw(name, k, keep=False):
    """The picture of TALL[k] (keep: the Canvas itself, see Canvas)."""
    grand = k >= FIRST_GRAND
    cv = Canvas(96, 128, 122) if grand else Canvas(64, 96, 90)
    cx = cv.w // 2
    cv.marks = True
    f = cv.foot
    s = 100 + k * 7
    if name == "OAK":
        round_tree(cv, cx, f - 46, 50, 38, LEAF, LEAF_OUT, s)
    elif name == "OAK_2":
        round_tree(cv, cx + 1, f - 50, 44, 40, LEAF, LEAF_OUT, s, trunk_w=6, lumps=8, lean=2)
    elif name == "BROAD_OAK":
        round_tree(cv, cx, f - 42, 56, 32, LEAF, LEAF_OUT, s, trunk_w=8, lumps=11)
    elif name == "TALL_OAK":
        round_tree(cv, cx, f - 56, 38, 44, LEAF, LEAF_OUT, s, trunk_w=6, lumps=8)
    elif name == "AUTUMN_OAK":
        round_tree(cv, cx, f - 46, 50, 38, AUTUMN, darker(AUTUMN[0], 0.7), s)
    elif name == "RED_MAPLE":
        round_tree(cv, cx, f - 48, 46, 40, MAPLE, darker(MAPLE[0], 0.7), s, trunk_w=6)
    elif name == "CHERRY":
        round_tree(cv, cx, f - 46, 50, 36, CHERRY, darker(CHERRY[0], 0.6), s, trunk_w=6, bark=R("2e1c1c", "4a2c2a", "64403a", "80564c", "9c6e62"), bark_out=C("201212"))
    elif name == "CRIMSON":
        round_tree(cv, cx, f - 48, 46, 38, CRIMSON, darker(CRIMSON[0], 0.7), s, trunk_w=6, bark=R("1e1416", "322226", "483236", "604448", "785a5c"), bark_out=C("140c0e"))
    elif name == "DEAD":
        bare(cv, cx, DEAD, darker(DEAD[0], 0.7), s, 76)
    elif name == "CHARRED":
        bare(cv, cx, CHAR, C("0c0808"), s, 72, w_bottom=8, embers=True)
    elif name == "PINE":
        cv.shadow(cx, 20, ry=3)
        hidden_trunk(cv, cx, f - 84 + 6, 6, 3, s, stubs=True)
        trunk(cv, cx, f - 14, 6, 5, BARK, BARK_OUT, roots=2, seed=s)
        bough_pine(cv, cx, f - 84, f - 10, 46, 6, CONIFER, CONIFER_OUT, seed=s)
    elif name == "SNOW_PINE":
        cv.shadow(cx, 20, ry=3)
        hidden_trunk(cv, cx, f - 84 + 6, 6, 3, s, stubs=True)
        trunk(cv, cx, f - 14, 6, 5, BARK, BARK_OUT, roots=2, seed=s)
        bough_pine(cv, cx, f - 84, f - 10, 46, 6, CONIFER, CONIFER_OUT, seed=s, snow=True)
    elif name == "SLENDER_PINE":
        cv.shadow(cx, 14, ry=3)
        hidden_trunk(cv, cx, f - 86 + 6, 5, 3, s, stubs=True)
        trunk(cv, cx, f - 14, 5, 4, BARK, BARK_OUT, roots=2, seed=s)
        bough_pine(cv, cx, f - 86, f - 10, 32, 7, CONIFER, CONIFER_OUT, seed=s)
    elif name == "SLENDER_SNOW_PINE":
        cv.shadow(cx, 14, ry=3)
        hidden_trunk(cv, cx, f - 88 + 6, 5, 3, s, stubs=True)
        trunk(cv, cx, f - 14, 5, 4, BARK, BARK_OUT, roots=2, seed=s)
        bough_pine(cv, cx, f - 88, f - 10, 32, 7, CONIFER, CONIFER_OUT, seed=s, snow=True)
    elif name == "SQUAT_PINE":
        cv.shadow(cx, 26, ry=3.2)
        hidden_trunk(cv, cx, f - 66 + 6, 7, 3, s, stubs=True)
        trunk(cv, cx, f - 12, 7, 6, BARK, BARK_OUT, roots=3, seed=s)
        bough_pine(cv, cx, f - 66, f - 9, 52, 5, CONIFER, CONIFER_OUT, seed=s)
    elif name == "THORN":
        thorny(cv, cx, THORN_LEAF, darker(THORN_LEAF[0], 0.7), s)
    elif name == "MUSHROOM":
        mushroom(cv, cx)
    elif name == "BONE":
        bone_arch(cv, cx)
    elif name == "CRYSTAL":
        crystal_cluster(cv, cx)
    elif name == "SALT":
        salt_spire(cv, cx)
    elif name == "WILLOW":
        willow(cv, cx, f - 50, 48, 40, WILLOW, darker(WILLOW[0], 0.7), s)
    elif name == "CACTUS":
        cactus(cv, cx)
    elif name == "BUSH":
        bush(cv, cx, 34, 24, LEAF, LEAF_OUT, s)
    elif name == "BERRY_BUSH":
        bush(cv, cx, 34, 24, LEAF, LEAF_OUT, s, berries=(8, RED[2], RED[4]))
    elif name == "SNOW_BUSH":
        bush(cv, cx, 34, 24, CONIFER, CONIFER_OUT, s, snow=True)
    elif name == "THORN_BUSH":
        thorn_bush(cv, cx, s)
    elif name == "DRY_SHRUB":
        dry_shrub(cv, cx, s)
    elif name == "FUNGAL_BUSH":
        fungal_bush(cv, cx, s)
    elif name == "GREAT_OAK":
        round_tree(cv, cx, f - 74, 86, 62, LEAF, LEAF_OUT, s, trunk_w=13, lumps=12)
    elif name == "BIRCH":
        round_tree(cv, cx, f - 82, 54, 54, LEAF, LEAF_OUT, s, trunk_w=6, bark=BIRCH, bark_out=darker(BIRCH[0], 0.7), lumps=9)
        with cv.as_kind(WOOD):
            for y in range(f - 48, f - 4, 5):
                cv.put(cx - 1 + (y % 3) - 1, y, BIRCH[0], darker(BIRCH[0], 0.7))
                cv.put(cx + (y % 3) - 1, y, BIRCH[0], darker(BIRCH[0], 0.7))
    elif name == "APPLE":
        round_tree(cv, cx, f - 64, 76, 54, LEAF, LEAF_OUT, s, trunk_w=9, lumps=11, fruit=(12, RED[2], RED[4]), blossom=(5, WHITE[3], WHITE[4]))
    elif name == "BEECH":
        round_tree(cv, cx, f - 74, 80, 60, LEAF, LEAF_OUT, s, trunk_w=9, bark=BEECH_BARK, bark_out=darker(BEECH_BARK[0], 0.7), lumps=12)
    elif name == "GREAT_WILLOW":
        willow(cv, cx, f - 78, 70, 64, WILLOW, darker(WILLOW[0], 0.7), s, trunk_w=11)
    elif name == "CYPRESS":
        cypress(cv, cx, f - 108, 40, CONIFER, CONIFER_OUT, s)
    elif name == "GREAT_FIR":
        cv.shadow(cx, 34, ry=3.4)
        hidden_trunk(cv, cx, f - 118 + 6, 9, 3, s, stubs=True)
        trunk(cv, cx, f - 20, 9, 7, BARK, BARK_OUT, roots=3, seed=s)
        bough_pine(cv, cx, f - 118, f - 14, 78, 7, CONIFER, CONIFER_OUT, seed=s)
    elif name == "GREAT_SNOW_FIR":
        cv.shadow(cx, 34, ry=3.4)
        hidden_trunk(cv, cx, f - 118 + 6, 9, 3, s, stubs=True)
        trunk(cv, cx, f - 20, 9, 7, BARK, BARK_OUT, roots=3, seed=s)
        bough_pine(cv, cx, f - 118, f - 14, 78, 7, CONIFER, CONIFER_OUT, seed=s, snow=True)
    elif name == "MOUNTAIN_PINE":
        bonsai(cv, cx, CONIFER, CONIFER_OUT, s)
    elif name == "PALM":
        palm(cv, cx - 8, f - 92, PALM, darker(PALM[0], 0.7), s, bend=16)
    elif name == "BLOODWOOD":
        round_tree(cv, cx, f - 72, 80, 58, BLOOD, darker(BLOOD[0], 0.6), s, trunk_w=11,
                   bark=R("1e0e10", "34181c", "4c2428", "663236", "804446"), bark_out=C("120608"), lumps=12)
    elif name == "THORNWOOD":
        thorny(cv, cx, OLIVE, darker(OLIVE[0], 0.7), s, crown_w=74, crown_y=f - 80, berries=False)
    elif name == "SPORE_TREE":
        spore_tree(cv, cx, s)
    elif name == "ASH_HUSK":
        bare(cv, cx, CHAR, C("0c0808"), s, 110, w_bottom=12, embers=True, spread=1.2)
    elif name == "FALLEN_LOG":
        fallen_log(cv, cx)
    # Before the outline: the felling art turns these and outlines after.
    cv.bare_rgba, cv.bare_out, cv.bare_kind = cv.rgba.copy(), cv.out.copy(), cv.kind.copy()
    cv.outline()
    for x, y, colour in cv.posts:
        if 0 <= x < cv.w and 0 <= y < cv.h:
            cv.rgba[y, x] = colour
    return cv if keep else cv.image()


FLOWERS = ["daisy", "tulip", "bluebell", "lupine", "lily"]


def pictures():
    return [(name, draw(name, k)) for k, name in enumerate(TALL)]


def main(argv):
    import sway
    pics = pictures()
    if argv[:1] == ["--preview"]:
        cols = 8
        w, h = 96, 128
        rows = (len(pics) + 1 + cols - 1) // cols
        sheet = Image.new("RGBA", (cols * w, rows * h + 40), (104, 132, 84, 255))
        for i, (_n, p) in enumerate(pics):
            sheet.alpha_composite(p, (i % cols * w + (w - p.width) // 2, i // cols * h + (h - p.height)))
        for k, kind in enumerate(FLOWERS):
            sheet.alpha_composite(flower(kind, k + 1), (k * 40 + 8, rows * h + 4))
        z = int(argv[2]) if len(argv) > 2 else 2
        sheet.resize((sheet.width * z, sheet.height * z), Image.NEAREST).save(argv[1])
        return
    import generate_flora as GF
    import generate_trees as GT
    tall_path = os.path.join(SPRITES, "flora_tall.png")
    grand_path = os.path.join(SPRITES, "flora_grand.png")
    small_path = os.path.join(SPRITES, "flora_small.png")
    tall = Image.open(tall_path).convert("RGBA")
    grand = Image.open(grand_path).convert("RGBA")
    small = Image.open(small_path).convert("RGBA")
    for k, (name, pic) in enumerate(pics):
        if k < FIRST_GRAND:
            kind, reach = GF.tall_sway(k)
            sheet, fw, fh, col = tall, 64, 96, k
        else:
            kind, reach = GT.grand_sway(k - FIRST_GRAND)
            sheet, fw, fh, col = grand, 96, 128, k - FIRST_GRAND
        for f, fr in enumerate(sway.frames(pic, kind, reach, seed=k + 1)):
            sheet.paste((0, 0, 0, 0), (col * fw, f * fh, col * fw + fw, f * fh + fh))
            sheet.paste(fr, (col * fw, f * fh))
    for k, kind in enumerate(FLOWERS):
        small.paste((0, 0, 0, 0), (k * 32, 0, k * 32 + 32, 32))
        small.paste(flower(kind, k + 1), (k * 32, 0))
    tall.save(tall_path)
    grand.save(grand_path)
    small.save(small_path)
    print("trees, bushes and flowers drawn:", len(pics), "+", len(FLOWERS))
    import small_own
    small_own.main([])


if __name__ == "__main__":
    main(sys.argv[1:])

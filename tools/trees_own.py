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


class Canvas:
    """RGBA picture with a material per pixel (for the outline) and a layer
    number per pixel (front shapes cast hollows on those behind)."""

    def __init__(self, w, h, foot):
        self.w, self.h, self.foot = w, h, foot
        self.rgba = np.zeros((h, w, 4), np.uint8)
        self.out = np.zeros((h, w, 4), np.uint8)     # outline colour per pixel
        self.layer = np.full((h, w), -1, int)
        self.depth = np.full((h, w), -1, int)
        self.count = 0
        self.YY, self.XX = np.mgrid[0:h, 0:w].astype(float) + 0.5

    def fill(self, mask, colour, outline):
        self.count += 1
        self.rgba[mask] = colour
        self.out[mask] = outline
        self.layer[mask] = self.count

    def shaded(self, mask, tone_map, ramp, outline):
        """Fills mask with ramp[tone_map]."""
        self.count += 1
        for k in range(5):
            m = mask & (tone_map == k)
            self.rgba[m] = ramp[k]
        self.out[mask] = outline
        self.layer[mask] = self.count
        return self.count

    def put(self, x, y, colour, outline=None):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            self.rgba[y, x] = colour
            self.out[y, x] = outline or darker(colour)
            if self.layer[y, x] < 0:
                self.count += 1
                self.layer[y, x] = self.count

    def shadow(self, cx, half, ry=3.0, alpha=70):
        for y in range(int(self.foot - ry), int(self.foot + ry) + 1):
            if not 0 <= y < self.h:
                continue
            w = half * math.sqrt(max(0.0, 1 - ((y - self.foot) / ry) ** 2))
            for x in range(int(cx - w), int(cx + w) + 1):
                if 0 <= x < self.w and self.rgba[y, x, 3] == 0:
                    self.rgba[y, x] = (0, 0, 0, alpha)

    def outline(self):
        """One pixel round the silhouette, each in the material's own darkest
        tone (never black), and no second ring."""
        solid = self.rgba[..., 3] >= 200
        ring = np.zeros_like(solid)
        colour = np.zeros_like(self.rgba)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            src = np.zeros_like(solid)
            ys = slice(max(0, -dy), self.h - max(0, dy))
            yd = slice(max(0, dy), self.h - max(0, -dy))
            xs = slice(max(0, -dx), self.w - max(0, dx))
            xd = slice(max(0, dx), self.w - max(0, -dx))
            src[yd, xd] = solid[ys, xs]
            new = src & ~solid & ~ring
            shifted = np.zeros_like(self.out)
            shifted[yd, xd] = self.out[ys, xs]
            colour[new] = shifted[new]
            ring |= new
        # Never near-black: an outline darker than this is lifted toward its
        # own hue until it reads as dark brown, dark green... (guide 5).
        lum = colour[..., 0] * 0.299 + colour[..., 1] * 0.587 + colour[..., 2] * 0.114
        low = ring & (lum < 38)
        k = np.where(low, 38.0 / np.maximum(lum, 8.0), 1.0)[..., None]
        lifted = np.clip(colour[..., :3] * k, 0, 255).astype(np.uint8)
        colour[..., :3] = np.where(low[..., None], lifted, colour[..., :3])
        self.rgba[ring] = colour[ring]

    def image(self):
        return Image.fromarray(self.rgba, "RGBA")


def _tone(lit):
    return np.select([lit > 0.62, lit > 0.24, lit > -0.16, lit > -0.56], [4, 3, 2, 1], 0)


# ----------------------------------------------------------------- parts

def crown(cv, clusters, ramp, outline, seed, leaf_marks=True, hollow=True, light=None):
    """Leaf clusters [(cx, cy, r, depth)], drawn back to front (depth 0 is
    furthest), lower ones over higher ones. Each has a soft scalloped edge,
    is lit on its upper left and shaded on its lower right; a nearer cluster
    casts a thin hollow on the one behind it."""
    rnd = random.Random(seed)
    order = sorted(range(len(clusters)), key=lambda i: (clusters[i][3], clusters[i][1]))
    ids = {}
    for i in order:
        cx, cy, r, depth = clusters[i]
        bumps = max(4, int(r * 0.45))
        ph, ph2 = rnd.uniform(0, math.tau), rnd.uniform(0, math.tau)
        dx = (cv.XX - cx) / r
        dy = (cv.YY - cy) / r
        ang = np.arctan2(dy, dx)
        edge = 1.0 + 0.1 * np.abs(np.sin(bumps * ang + ph)) + 0.04 * np.sin(2 * bumps * ang + ph2) - 0.05
        d = np.sqrt(dx * dx + dy * dy)
        inside = d <= edge
        nz = np.sqrt(np.clip(1.0 - (d / edge) ** 2, 0, 1))
        lit = -0.6 * dx / edge - 0.8 * dy / edge + 0.4 * nz - 0.2 * (2 - depth)
        if light is not None:
            # The crown as a whole is lit from above: its underside in shade.
            ly, lh = light
            lit = lit - 0.45 * (cv.YY - ly) / lh
        ids[i] = cv.shaded(inside, _tone(lit), ramp, outline)
        cv.depth[inside] = depth
    mine = np.isin(cv.layer, list(ids.values()))
    if hollow:
        # Hollows: just below-right of a nearer cluster's edge, on the cluster
        # behind it, one or two pixels deep.
        dep = cv.depth
        shade = np.zeros_like(mine)
        for sy, sx in ((1, 1), (2, 1), (1, 2)):
            front = np.full_like(dep, -1)
            front[sy:, sx:] = dep[:dep.shape[0] - sy, :dep.shape[1] - sx]
            shade |= (front > dep) & (dep >= 0)
        cv.rgba[shade & mine] = ramp[0]
    if leaf_marks:
        # Leaf shapes: two-pixel marks a tone lighter on each cluster's lit
        # side, fewer a tone darker on its shaded side.
        for i in order:
            cx, cy, r, depth = clusters[i]
            for _ in range(int(r * 0.9)):
                a = rnd.uniform(0, math.tau)
                rr = rnd.uniform(0.25, 0.75) * r
                x, y = int(cx + math.cos(a) * rr), int(cy + math.sin(a) * rr)
                if not (1 <= x < cv.w - 2 and 1 <= y < cv.h - 2) or cv.layer[y, x] != ids[i] or cv.layer[y, x + 1] != ids[i]:
                    continue
                lit_side = (x - cx) + (y - cy) < -r * 0.15
                if not lit_side and rnd.random() < 0.6:
                    continue
                cur = tuple(cv.rgba[y, x])
                k = ramp.index(cur) if cur in ramp else 2
                nk = min(4, k + 1) if lit_side else max(0, k - 1)
                cv.rgba[y, x] = ramp[nk]
                cv.rgba[y, x + 1] = ramp[nk]
    return ids


def trunk(cv, x, top, w_bottom, w_top, ramp, outline, lean=0.0, roots=3, grooves=True, seed=0):
    """A trunk from the foot up to `top`, tapering, bending by `lean` at the
    top; bark lit on the left with grooves; roots spreading at the foot."""
    foot = cv.foot
    rnd = random.Random(seed)
    mask = np.zeros((cv.h, cv.w), bool)
    tone = np.zeros((cv.h, cv.w), int)
    for y in range(int(top), foot + 1):
        t = (foot - y) / max(foot - top, 1)
        w = w_bottom + (w_top - w_bottom) * t
        c = x + lean * t * t
        x0, x1 = c - w / 2, c + w / 2
        for xx in range(int(math.floor(x0)), int(math.ceil(x1))):
            if not 0 <= xx < cv.w:
                continue
            u = (xx + 0.5 - x0) / max(w, 1)
            if u < 0 or u > 1:
                continue
            k = 3 if u < 0.28 else 2 if u < 0.55 else 1 if u < 0.85 else 0
            if u < 0.12 and (y + xx) % 4:
                k = 4
            if grooves and 0.3 < u < 0.85 and ((xx * 5 + y // 3) % 4 == 0):
                k = max(0, k - 1)
            mask[y, xx] = True
            tone[y, xx] = k
    # Roots: flaring out along the ground, thick at the trunk.
    for k in range(roots):
        side = -1 if k % 2 == 0 else 1
        reach = rnd.uniform(4.5, 7.5) + w_bottom * 0.3
        y0 = foot - rnd.uniform(3, 5)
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
        solid = cv.rgba[..., 3] >= 200
        above = np.zeros_like(solid)
        above[1:] = solid[:-1]
        cap = solid & ~above
        cap2 = np.zeros_like(cap)
        cap2[1:] = cap[:-1]
        cv.rgba[cap] = SNOW[4]
        cv.rgba[cap2 & solid] = SNOW[2]
        cv.out[cap | cap2] = C("2e3c50")


def willow(cv, cx, crown_y, w, h, ramp, out, seed, trunk_w=7):
    rnd = random.Random(seed)
    cv.shadow(cx, w * 0.45, ry=3.2)
    trunk(cv, cx, crown_y + h * 0.1, trunk_w, trunk_w * 0.6, BARK, BARK_OUT, seed=seed)
    clusters = [(cx + (k / 6 - 0.5) * w * 0.8, crown_y - h * 0.15 + abs(k / 6 - 0.5) * h * 0.2, w * 0.2, k % 2) for k in range(7)]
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


def mushroom(cv, cx):
    cv.shadow(cx, 16, ry=3)
    foot = cv.foot
    stem = np.zeros((cv.h, cv.w), bool)
    for y in range(foot - 36, foot):
        t = (foot - y) / 36
        w = 9 - 2.5 * t + (2.5 if y > foot - 4 else 0)
        for x in range(int(cx - w / 2), int(cx + w / 2) + 1):
            stem[y, x] = True
    tone = np.where(cv.XX < cx - 1.5, 3, np.where(cv.XX < cx + 2, 2, 1))
    cv.shaded(stem, tone, MUSH_STEM, darker(MUSH_STEM[0], 0.7))
    cap_y = foot - 40
    cap = ellipse_mask(cv, cx, cap_y, 22, 14) & (cv.YY < cap_y + 4)
    cv.shaded(cap, lit_tone(cv, cx, cap_y, 22, 14, 0.1), MUSH_CAP, darker(MUSH_CAP[0], 0.7))
    under = ellipse_mask(cv, cx, cap_y + 4, 21, 3) & (cv.YY >= cap_y + 3)
    cv.shaded(under, np.where(cv.XX < cx, 2, 1), MUSH_STEM, darker(MUSH_STEM[0], 0.7))
    for (dx, dy, r) in ((-12, -4, 2.6), (-3, -9, 2.2), (7, -6, 2.8), (14, 0, 2.0), (-6, 0, 1.8), (2, -1, 1.6)):
        m = ellipse_mask(cv, cx + dx, cap_y + dy, r, r * 0.8) & cap
        cv.rgba[m] = WHITE[3]
    for bx, s in ((cx - 15, 0.45), (cx + 14, 0.38), (cx + 19, 0.28)):
        h = int(10 * s) + 3
        for y in range(foot - h, foot):
            cv.put(bx, y, MUSH_STEM[2])
            cv.put(bx + 1, y, MUSH_STEM[1])
        m = ellipse_mask(cv, bx + 0.5, foot - h, 4 * s + 2, 3 * s + 1.4) & (cv.YY < foot - h + 1)
        cv.shaded(m, lit_tone(cv, bx + 0.5, foot - h, 4 * s + 2, 3 * s + 1.4), MUSH_CAP, darker(MUSH_CAP[0], 0.7))
    grass_tuft(cv, cx - 7)
    grass_tuft(cv, cx + 8)


def faceted(cv, cx, shards, ramp, out):
    """Crystals or salt spires: tall shards, each with a lit left face, a
    mid face and a dark right face."""
    cv.shadow(cx, 15, ry=3)
    foot = cv.foot
    for (dx, h, w, tilt) in shards:
        x = cx + dx
        apex = (x + tilt, foot - h)
        left = [(x - w / 2, foot), apex, (x - w * 0.05 + tilt * 0.4, foot)]
        right = [(x - w * 0.05 + tilt * 0.4, foot), apex, (x + w / 2, foot)]
        poly(cv, [(x - w / 2, foot), (x - w / 2 + tilt * 0.3, foot - h * 0.78), apex, (x + w / 2 + tilt * 0.2, foot - h * 0.8), (x + w / 2, foot)], ramp[1], out)
        poly(cv, left, ramp[3], out)
        poly(cv, right, ramp[1], out)
        poly(cv, [(x - w * 0.05 + tilt * 0.4, foot), apex, (x + w * 0.12 + tilt * 0.4, foot)], ramp[2], out)
        cv.put(apex[0] - 1, apex[1] + 2, ramp[4], out)
        cv.put(apex[0] - 1, apex[1] + 3, ramp[4], out)


def cactus(cv, cx):
    cv.shadow(cx, 12, ry=3)
    foot = cv.foot
    out = darker(CACTUS[0], 0.7)

    def column(x, y0, y1, w):
        m = (np.abs(cv.XX - x) <= w / 2) & (cv.YY >= y0 + w / 2) & (cv.YY <= y1)
        m |= ellipse_mask(cv, x, y0 + w / 2, w / 2, w / 2)
        u = (cv.XX - x) / (w / 2)
        cv.shaded(m, _tone(-0.9 * u + 0.1), CACTUS, out)
        for k in (-1, 1):
            rib = m & (np.abs(cv.XX - (x + k * w * 0.22)) < 0.5)
            cv.rgba[rib] = CACTUS[1] if k > 0 else CACTUS[2]
    column(cx, foot - 46, foot, 10)
    for side, (y_arm, h_arm) in ((-1, (foot - 28, 14)), (1, (foot - 22, 12))):
        ax = cx + side * 9
        bar = (np.abs(cv.YY - y_arm) <= 3) & (cv.XX >= min(cx, ax)) & (cv.XX <= max(cx, ax))
        cv.shaded(bar, np.where(cv.YY < y_arm, 3, 1), CACTUS, out)
        column(ax, y_arm - h_arm, y_arm + 3, 7)
    rnd = random.Random(5)
    for _ in range(26):
        x, y = rnd.randrange(cx - 13, cx + 14), rnd.randrange(foot - 46, foot - 2)
        if cv.rgba[y, x, 3] >= 200:
            cv.put(x, y, (236, 230, 200, 255), out)
    for dx in (-2, 0, 2):
        cv.put(cx + dx, foot - 47, (240, 120, 150, 255), darker((240, 120, 150, 255)))


def bone_arch(cv, cx):
    cv.shadow(cx, 16, ry=3)
    foot = cv.foot
    out = darker(BONE[0], 0.7)
    for side in (-1, 1):
        prev = None
        for j in range(44):
            t = j / 43
            x = cx + side * (11 - 9 * t * t) + side * math.sin(t * 2.4) * 2
            y = foot - j
            w = 6 - 3.5 * t
            for s in np.linspace(-w / 2, w / 2, int(w * 2) + 1):
                u = s / max(w / 2, 1)
                cv.put(x + s, y, BONE[3] if u < -0.3 else BONE[2] if u < 0.4 else BONE[1], out)
    # A broken vertebra and shards at the ribs' foot.
    m = ellipse_mask(cv, cx, foot - 3, 6, 3)
    cv.shaded(m, lit_tone(cv, cx, foot - 3, 6, 3), BONE, out)
    for dx in (-15, 9):
        m = ellipse_mask(cv, cx + dx, foot - 1.5, 2.5, 1.5)
        cv.shaded(m, lit_tone(cv, cx + dx, foot - 1.5, 2.5, 1.5), BONE, out)
    grass_tuft(cv, cx - 14)
    grass_tuft(cv, cx + 13)


def cypress(cv, cx, top, w, ramp, out, seed):
    cv.shadow(cx, w * 0.6, ry=3)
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


def bonsai(cv, cx, ramp, out, seed):
    """The mountain pine: a crooked trunk and flat clouds of needles."""
    rnd = random.Random(seed)
    cv.shadow(cx, 24, ry=3)
    foot = cv.foot
    pts = [(cx, foot), (cx - 2, foot - 20), (cx + 6, foot - 40), (cx - 4, foot - 62), (cx + 2, foot - 80)]
    for a, b in zip(pts, pts[1:]):
        limb(cv, a, b, 9 - 1.5 * pts.index(a), 8 - 1.5 * pts.index(a), BARK, BARK_OUT)
    trunk(cv, cx, foot - 6, 11, 8, BARK, BARK_OUT, roots=4, seed=seed)
    pads = [(cx - 22, foot - 52, 16, 6), (cx + 20, foot - 64, 18, 6), (cx - 8, foot - 84, 20, 7), (cx + 14, foot - 38, 12, 5)]
    for px, py, rx, ry in pads:
        limb(cv, (cx + (2 if px > cx else -2), py + 6), (px, py + 2), 3, 2, BARK, BARK_OUT)
        clusters = [(px + (k - 1.5) * rx * 0.45, py + (0 if k in (1, 2) else 1.5), ry * 1.05, 1) for k in range(4)]
        clusters += [(px + (k - 0.5) * rx * 0.4, py - ry * 0.45, ry * 0.85, 0) for k in range(2)]
        crown(cv, clusters, ramp, out, seed + int(px))


def spore_tree(cv, cx, seed):
    cv.shadow(cx, 26, ry=3)
    foot = cv.foot
    out_stem = darker(SPORE_STEM[0], 0.7)
    stalk = np.zeros((cv.h, cv.w), bool)
    for y in range(foot - 100, foot):
        t = (foot - y) / 100
        w = 13 - 6 * t + (5 if y > foot - 5 else 0)
        stalk[y, int(cx - w / 2):int(cx + w / 2) + 1] = True
    cv.shaded(stalk, np.where(cv.XX < cx - 2, 3, np.where(cv.XX < cx + 2, 2, 1)), SPORE_STEM, out_stem)
    for k, (dy, rx) in enumerate(((-92, 18), (-72, 26), (-50, 32), (-28, 24))):
        y = foot + dy
        side = (-1) ** k * 3
        cap = ellipse_mask(cv, cx + side, y, rx, 7) & (cv.YY < y + 2)
        cv.shaded(cap, lit_tone(cv, cx + side, y, rx, 7, 0.1), SPORE, darker(SPORE[0], 0.7))
        under = ellipse_mask(cv, cx + side, y + 2, rx - 1, 2.2) & (cv.YY >= y + 1)
        cv.shaded(under, np.where(cv.XX < cx, 2, 1), SPORE_STEM, out_stem)
        rnd = random.Random(seed + k)
        for _ in range(int(rx / 4)):
            sx, sy = rnd.uniform(cx + side - rx * 0.7, cx + side + rx * 0.6), rnd.uniform(y - 5, y - 1)
            if ellipse_mask(cv, cx + side, y, rx, 7)[int(sy), int(sx)]:
                cv.put(sx, sy, SPORE[4], darker(SPORE[0], 0.7))
                cv.put(sx + 1, sy, SPORE[3], darker(SPORE[0], 0.7))


def fallen_log(cv, cx):
    cv.shadow(cx, 34, ry=3)
    foot = cv.foot
    y = foot - 8
    body = (np.abs(cv.YY - y) <= 7) & (np.abs(cv.XX - cx) <= 32)
    u = (cv.YY - y) / 7
    cv.shaded(body, _tone(-0.95 * u), BARK, BARK_OUT)
    for x in range(cx - 30, cx + 30, 5):
        for k in range(4):
            cv.put(x + k, y + (x // 5 % 3) - 1, BARK[1], BARK_OUT)
    end = ellipse_mask(cv, cx + 32, y, 4, 7.5)
    cv.shaded(end, np.where(((cv.XX - cx - 32) ** 2 + (cv.YY - y) ** 2 * 0.3).astype(int) % 6 < 3, 3, 2), R("6a4a2a", "a07a4a", "c8a070", "e0c08e", "f0d8aa"), BARK_OUT)
    moss = body & (cv.YY < y - 4) & (np.sin(cv.XX * 0.4) > -0.3)
    cv.rgba[moss] = MOSS[3]
    cv.rgba[moss & (cv.YY < y - 5.5)] = MOSS[4]
    for mx in (cx - 18, cx + 10):
        cap = ellipse_mask(cv, mx, y - 9, 3.5, 2) & (cv.YY < y - 8.5)
        cv.shaded(cap, lit_tone(cv, mx, y - 9, 3.5, 2), R("6e4a30", "946a44", "b88a5a", "d4aa74", "eacb98"), C("3e2818"))
        cv.put(mx, y - 7, MUSH_STEM[2])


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


# --------------------------------------------------------------- flowers

def flower(kind, seed):
    cv = Canvas(32, 32, 29)
    rnd = random.Random(seed)
    cx = 16
    # Leaves fanning from the foot.
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.55
        ln = rnd.uniform(5, 8)
        for s in range(int(ln)):
            x = cx + math.cos(a) * s
            y = cv.foot - 1 + math.sin(a) * s
            cv.put(x, y, STEM[3] if math.cos(a) < 0 else STEM[2], darker(STEM[0], 0.7))
            cv.put(x + (1 if a > -math.pi / 2 else -1), y, STEM[2], darker(STEM[0], 0.7))
    heads = [(-6, -13), (0, -18), (6, -12)] if kind != "lupine" else [(-4, -14), (3, -19)]
    for hx, hy in heads:
        for j in range(abs(hy) - 2):
            cv.put(cx + hx * j / abs(hy), cv.foot - 1 - j, STEM[2], darker(STEM[0], 0.7))
        x, y = cx + hx, cv.foot + hy
        if kind == "daisy":
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)):
                cv.put(x + dx, y + dy, WHITE[3] if dx + dy <= 0 else WHITE[1], darker(WHITE[0], 0.7))
            cv.put(x, y, YELLOW[3], darker(YELLOW[0]))
        elif kind == "tulip":
            m = ellipse_mask(cv, x, y, 2.6, 3.4)
            cv.shaded(m, lit_tone(cv, x, y, 2.6, 3.4), RED, darker(RED[0], 0.7))
            cv.put(x, y - 3, RED[2], darker(RED[0], 0.7))
            cv.put(x - 2, y - 3, RED[3], darker(RED[0], 0.7))
            cv.put(x + 2, y - 3, RED[1], darker(RED[0], 0.7))
        elif kind == "bluebell":
            for k in range(3):
                bx, by = x + k * 1.5 - 1, y + k * 2.5
                m = ellipse_mask(cv, bx + 1, by + 1, 1.8, 1.8)
                cv.shaded(m, lit_tone(cv, bx + 1, by + 1, 1.8, 1.8), BLUE, darker(BLUE[0], 0.7))
                cv.put(bx + 1, by + 3, BLUE[1], darker(BLUE[0], 0.7))
        elif kind == "lupine":
            for k in range(7):
                for dx in (-1, 0, 1):
                    tone = 3 if dx < 0 else 2 if dx == 0 else 1
                    if k < 2 and dx != 0:
                        continue
                    cv.put(x + dx, y + k, PURPLE[min(4, tone + (1 if k % 2 else 0))], darker(PURPLE[0], 0.7))
        else:
            for dx, dy in ((0, -3), (-3, -1), (3, -1), (-2, 2), (2, 2), (0, -2), (-2, -1), (2, -1), (-1, 1), (1, 1)):
                cv.put(x + dx, y + dy, YELLOW[3] if dy < 0 else YELLOW[2], darker(YELLOW[0], 0.7))
            cv.put(x, y, YELLOW[0], darker(YELLOW[0], 0.7))
    cv.outline()
    return cv.image()


# --------------------------------------------------------------- the list

def draw(name, k):
    grand = k >= FIRST_GRAND
    cv = Canvas(96, 128, 122) if grand else Canvas(64, 96, 90)
    cx = cv.w // 2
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
        trunk(cv, cx, f - 14, 6, 5, BARK, BARK_OUT, roots=2, seed=s)
        tier_pine(cv, cx, f - 82, f - 10, 46, 5, CONIFER, CONIFER_OUT, seed=s)
    elif name == "SNOW_PINE":
        cv.shadow(cx, 20, ry=3)
        trunk(cv, cx, f - 14, 6, 5, BARK, BARK_OUT, roots=2, seed=s)
        tier_pine(cv, cx, f - 82, f - 10, 46, 5, CONIFER, CONIFER_OUT, snow=True, seed=s)
    elif name == "SLENDER_PINE":
        cv.shadow(cx, 14, ry=3)
        trunk(cv, cx, f - 14, 5, 4, BARK, BARK_OUT, roots=2, seed=s)
        tier_pine(cv, cx, f - 86, f - 10, 30, 6, CONIFER, CONIFER_OUT, seed=s)
    elif name == "SLENDER_SNOW_PINE":
        cv.shadow(cx, 14, ry=3)
        trunk(cv, cx, f - 14, 5, 4, BARK, BARK_OUT, roots=2, seed=s)
        tier_pine(cv, cx, f - 86, f - 10, 30, 6, CONIFER, CONIFER_OUT, snow=True, seed=s)
    elif name == "SQUAT_PINE":
        cv.shadow(cx, 24, ry=3)
        trunk(cv, cx, f - 12, 7, 6, BARK, BARK_OUT, roots=3, seed=s)
        tier_pine(cv, cx, f - 62, f - 8, 56, 4, CONIFER, CONIFER_OUT, seed=s)
    elif name == "THORN":
        thorny(cv, cx, THORN_LEAF, darker(THORN_LEAF[0], 0.7), s)
    elif name == "MUSHROOM":
        mushroom(cv, cx)
    elif name == "BONE":
        bone_arch(cv, cx)
    elif name == "CRYSTAL":
        faceted(cv, cx, [(-9, 34, 12, 3), (6, 50, 14, -2), (14, 26, 9, -4), (-1, 22, 9, 1)], CRYSTAL, darker(CRYSTAL[0], 0.7))
    elif name == "SALT":
        faceted(cv, cx, [(-7, 42, 12, 2), (6, 56, 13, -1), (13, 30, 9, -3), (-14, 24, 8, 2)], SALT, darker(SALT[0], 0.6))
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
        trunk(cv, cx, f - 20, 9, 7, BARK, BARK_OUT, roots=3, seed=s)
        tier_pine(cv, cx, f - 118, f - 14, 80, 6, CONIFER, CONIFER_OUT, seed=s)
    elif name == "GREAT_SNOW_FIR":
        cv.shadow(cx, 34, ry=3.4)
        trunk(cv, cx, f - 20, 9, 7, BARK, BARK_OUT, roots=3, seed=s)
        tier_pine(cv, cx, f - 118, f - 14, 80, 6, CONIFER, CONIFER_OUT, snow=True, seed=s)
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
    cv.outline()
    return cv.image()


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


if __name__ == "__main__":
    main(sys.argv[1:])

"""Hall Through Heart's buildings, drawn by our own code in the reference
pack's look (.claude/skills/hth-dimraeth-reference): houses with depth
(eaves that overhang and cast a shadow, roofs thick at their edges,
chimneys with a side and a top, doors set into their walls, some open so
you see in), calm walls and roofs (courses and tiles in two or three
tones, no grain), every part edged 1 px in a deep tone of its own
material, never black. Light from the upper left: west roof slopes lit,
east slopes in shade.

Same view and frame as before (tools/generate_houses.py): 256 x 256, the
ground row at 248, the front square to you, the roof seen from above
running back up the screen. Each house keeps its width, door, chimney and
the ground its walls stand on, recorded for scripts/world/house_art.gd.

    python3 tools/buildings_own.py --preview OUT.png [human|elf|dwarf|goblin] [--zoom N]
"""
import math
import os
import random
import sys
import zlib

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from trees_own import Canvas, C, R, darker, bezier, tube, separate  # noqa: E402
import decor_own as D  # noqa: E402
from decor_own import Mat, rect, polym, ell, paint, tint, px, hline, vline, bump, cylinder  # noqa: E402

W = H = 256
GROUND = 248
CX = W // 2


def rnd(*key):
    return random.Random(zlib.crc32(repr(key).encode()))


def mat3(light, mid, dark, out=None):
    """Five tones from three: deep, dark, mid, light, highlight."""
    l, m, d = C(light), C(mid), C(dark)
    deep = darker(d, 0.72)
    hi = tuple(min(255, int(v * 1.1 + 12)) for v in l[:3]) + (255,)
    k = Mat("000000", "000000", "000000", "000000", "000000")
    k.r = [deep, d, m, l, hi]
    k.out = C(out) if out else darker(d, 0.55)
    return k


def lift(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,)


# ------------------------------------------------------------------ materials

TIMBER = mat3("7a5236", "5a3a24", "3a2416", out="24160c")
OAK = mat3("b08458", "8a6440", "63452a", out="3a2616")
HSTONE = mat3("aca4c2", "8a82a4", "625a7c", out="3a3450")
GLASS = mat3("bfe8f6", "6aaedc", "3a6aa4", out="22406a")
WARMGLASS = mat3("ffe6a8", "ffc060", "d88830", out="6a3a10")
IRON = D.IRON
GOLD = D.GOLD
ROOFS = {
    "red": (mat3("d8805a", "b65a3c", "84392a", out="4e1e14"), "tile"),
    "orange": (mat3("eeb468", "d68a44", "a85c2c", out="5e3014"), "tile"),
    "slate": (mat3("9aa2b4", "727c90", "4e5668", out="2c3240"), "slate"),
    "thatch": (mat3("e0c07a", "bc9650", "84642e", out="4a3414"), "thatch"),
    "blue": (mat3("84a0d0", "5a76aa", "3a5078", out="1e2c48"), "slate"),
    "green": (mat3("90b070", "6a8a52", "46603a", out="243620"), "tile"),
    "brown": (mat3("b48c66", "8a6644", "5e442c", out="342414"), "tile"),
}
FLOWERS = [D.RED, D.GOLD, D.PURPLE, D.CLOTH]
MOSS = mat3("8aa850", "5e8038", "3e5a2a", out="22341a")


# ------------------------------------------------------------------ roof

class Roof:
    """A gabled roof from above: its ridge from `top` (the back) down to
    `apex` (the front), each slope `half` wide, falling `k` px per px out
    from the ridge; `run` deep."""

    def __init__(self, cx, apex, half, k, run, shape="gable", curl=0):
        self.cx, self.apex, self.half, self.k, self.run = cx, apex, half, k, run
        self.top = apex - run
        self.shape, self.curl = shape, curl

    def fall(self, u):
        """How far the roof's edge has fallen `u` px out from the ridge."""
        if self.shape == "dome":
            t = np.clip(u / self.half, 0, 1)
            f = self.half * self.k * (1 - np.sqrt(1 - t * t)) * 1.25
        else:
            f = u * self.k
        if self.curl:
            f = f - self.curl * np.clip((u - self.half + 14) / 14.0, 0, 1) ** 2
        return f

    def coords(self, cv):
        u = np.abs(cv.XX - self.cx)
        v = cv.YY - (self.top + self.fall(u))
        return u, v

    def mask(self, cv):
        u, v = self.coords(cv)
        return (u <= self.half) & (v >= 0) & (v <= self.run)

    def front_y(self, x):
        return self.apex + self.fall(abs(x + 0.5 - self.cx))


def draw_roof(cv, roof, mat, kind, seed, fascia=TIMBER, edge=3):
    """Courses run along the ridge (lines of equal distance from it), each
    course's lower, outer edge dark; tiles staggered along them. West slope
    lit, east in shade; the front edge thick, in the fascia's wood."""
    m = roof.mask(cv)
    u, v = roof.coords(cv)
    west = cv.XX < roof.cx
    tone = np.where(west, 3, 2)
    tw, th = {"tile": (8, 10), "slate": (7, 8), "thatch": (9, 0), "leaf": (8, 9), "turf": (10, 0)}[kind]
    course = np.floor(u / tw).astype(int)
    cu = u - course * tw
    if th:
        # Each tile's outer end is rounded: the dark lip under it curls in
        # at the tile's two corners, so the courses read as rows of
        # overlapping round-ended tiles, not a grid.
        tt = ((v + (course % 2) * th / 2) % th) / th
        lower = cu > tw - 1.3 - 2.2 * (2 * tt - 1) ** 4
    else:
        lower = cu > tw - 1.3
    # The slope turns away from the light toward its eaves: its outer
    # quarter a tone deeper, the change broken along the tiles' edges.
    outer = (u > roof.half * 0.74) | ((u > roof.half * 0.64) & (course % 2 == 1))
    tone = np.where(outer, tone - 1, tone)
    tone = np.where(lower, tone - 1, tone)
    if th:
        vv = v + (course % 2) * th / 2
        joint = (vv % th) < 1.0
        tone = np.where(joint & ~lower, tone - 1, tone)
        row = np.floor(vv / th).astype(int)
        # Each tile raised: a lit lip along its edge nearer the ridge and
        # just under the joint above it, so the courses read as shingles.
        lip = (cu < 1.0) & ~joint & ((vv % th) < th - 2)
        tone = np.where(lip & west, np.minimum(tone + 1, 4), tone)
        under = ((vv % th) >= 1.0) & ((vv % th) < 2.0) & ~lower
        tone = np.where(under & ~west, np.minimum(tone + 1, 4), tone)
        # Weathered patches: whole runs of tiles a tone darker or lighter,
        # in clusters, not lone blotches.
        h = ((course * 73856093) ^ (row * 19349663) ^ (seed * 83492791)) % 1000
        r_ = rnd("roofpatch", seed)
        blob = np.zeros(u.shape)
        for _ in range(3):
            bu, bv, br = r_.uniform(6, roof.half * 0.8), r_.uniform(0, roof.run), r_.uniform(6, 10)
            side = r_.choice((-1, 1))
            bx = roof.cx + side * bu
            blob = np.maximum(blob, 1 - np.hypot((cv.XX - bx) / br, (v - bv) / (br * 0.7)))
        tile_h = (h % 100) / 100.0
        # Every tile its own fired colour: about one in three a tone off
        # its neighbours, so the roof has life at game size.
        off = (h // 7) % 6
        body = ~lower & ~joint
        tone = np.where(body & (off == 0), np.minimum(tone + 1, 4), tone)
        tone = np.where(body & (off == 1), np.maximum(tone - 1, 0), tone)
        # Whole tiles only: a tile is in the patch or not.
        dark_patch = (blob > 0.25 + 0.6 * tile_h) & ~lower & ~joint & (h % 3 == 0)
        tone = np.where(dark_patch, tone - 1, tone)
        tone = np.where((h < 45) & ~lower & ~joint & ~dark_patch, np.minimum(tone + 1, 4), tone)
    else:
        # Thatch and turf: soft bundles, a lit streak down each.
        streak = (np.floor(v / 5 + course * 1.7) % 4 == 0) & (cu < 2)
        tone = np.where(streak, np.minimum(tone + 1, 4), tone)
    # The ridge: a cap along the middle.
    cap = u < 2.2
    tone = np.where(cap, np.where(west, 4, 2), tone)
    # Shade under the back edge where the ridge rises out of sight.
    tone = np.clip(tone, 0, 4)
    separate(cv, m, mat[0])
    cv.shaded(m, tone, mat.r, mat.out)
    # Moss and lichen where the roof stays damp: cushions along the shaded
    # slope's lower courses and in the odd joint, lit on their tops.
    r_m = rnd("moss", seed, kind)
    if kind in ("tile", "slate", "leaf") and r_m.random() < 0.75:
        mossy = np.zeros(m.shape, bool)
        for _ in range(r_m.randint(3, 6)):
            # A cushion of three or four lumps, along a course.
            mu = r_m.uniform(roof.half * 0.4, roof.half - 4)
            mv = r_m.uniform(roof.run * 0.2, roof.run - edge - 4)
            side = 1 if r_m.random() < 0.7 else -1
            for j in range(r_m.randint(2, 4)):
                mx = roof.cx + side * (mu + r_m.uniform(-2.5, 2.5) - j * 1.5)
                my = roof.top + roof.fall(abs(mx - roof.cx)) + mv + j * 2.5
                rr_ = r_m.uniform(2.6, 4.2)
                mossy |= ((cv.XX - mx) / (rr_ * 1.25)) ** 2 + ((cv.YY - my) / rr_) ** 2 <= 1
        mossy &= m & (v < roof.run - edge)
        cv.rgba[mossy] = MOSS[2]
        top_ = mossy & ~np.roll(mossy, 1, axis=0)
        cv.rgba[top_] = MOSS[3]
        bot_ = mossy & ~np.roll(mossy, -1, axis=0)
        cv.rgba[bot_] = MOSS[1]
        speck = mossy & (((cv.XX * 3 + cv.YY * 5 + seed) % 7) == 0)
        cv.rgba[speck] = MOSS[4]
    # The thick front edge: fascia boards under the eave.
    front = m & (v > roof.run - edge)
    cv.rgba[front] = np.where(west[front][:, None], np.array(fascia[2]), np.array(fascia[1]))
    tint(cv, m & (v > roof.run - edge) & (v <= roof.run - edge + 1), fascia[3])
    # The side eaves: a dark line where the slope ends.
    tint(cv, m & (u > roof.half - 1), mat[1])
    return m


def bargeboards(cv, roof, wood=TIMBER, width=4):
    """Heavy boards along the gable's front edge, meeting at the apex."""
    u = np.abs(cv.XX - roof.cx)
    fy = roof.apex + roof.fall(u)
    m = (u <= roof.half) & (cv.YY >= fy - 1) & (cv.YY < fy + width - 1)
    separate(cv, m, wood[0])
    cv.fill(m, wood[2], wood.out)
    tint(cv, m & (cv.YY < fy), wood[3])
    tint(cv, m & (cv.YY >= fy + width - 2), wood[1])
    # A finial at the apex.
    tint(cv, rect(cv, roof.cx - 1, roof.apex - 4, roof.cx + 1, roof.apex + 1), wood[3])
    return m


def eave_shadow(cv, roof, x0, x1, depth=7):
    """The roof's shadow on the gable and wall just under its edge."""
    u = np.abs(cv.XX - roof.cx)
    fy = roof.apex + roof.fall(u)
    m = (cv.XX >= x0) & (cv.XX <= x1) & (cv.YY >= fy) & (cv.YY < fy + depth) & (cv.rgba[..., 3] > 200)
    near = m & (cv.YY < fy + 3)
    cv.rgba[m] = (cv.rgba[m].astype(int) * np.array([0.8, 0.78, 0.86, 1])).astype(np.uint8)
    cv.rgba[near] = (cv.rgba[near].astype(int) * np.array([0.86, 0.84, 0.9, 1])).astype(np.uint8)


# ------------------------------------------------------------------ walls

def plaster(cv, m, mat, seed):
    """Plaster: soft stains low on the wall, a damp band along its foot,
    a little trowel texture (lit and dark specks in short strokes) and a
    hairline crack or two."""
    cv.fill(m, mat[3], mat.out)
    r = rnd("plaster", seed)
    ys, xs = np.nonzero(m)
    if not len(xs):
        return
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    # The wall's right end turns a little from the light.
    tint(cv, m & (cv.XX > x1 - (x1 - x0) * 0.16) & ((cv.XX + cv.YY) % 2 == 0), mat[2])
    tint(cv, m & (cv.XX > x1 - (x1 - x0) * 0.09), mat[2])
    for _ in range(5):
        cx, cy = r.uniform(x0 + 8, x1 - 8), r.uniform(y0 + (y1 - y0) * 0.45, y1 - 4)
        rx_, ry_ = r.uniform(6, 13), r.uniform(3, 6)
        st = m & ell(cv, cx, cy, rx_, ry_)
        tint(cv, st & ((cv.XX + cv.YY) % 2 == 0), mat[2])
        tint(cv, m & ell(cv, cx, cy + 1, rx_ * 0.6, ry_ * 0.55), mat[2])
    # Damp along the foot: two rows, the upper one broken.
    tint(cv, m & (cv.YY >= y1 - 1), mat[2])
    tint(cv, m & (cv.YY == y1 - 2) & ((cv.XX * 7 + seed) % 5 < 3), mat[2])
    # Trowel strokes.
    for _ in range(int((x1 - x0) * (y1 - y0) / 90)):
        sx, sy = r.randint(x0 + 1, max(x0 + 1, x1 - 3)), r.randint(y0 + 1, max(y0 + 1, y1 - 3))
        c = mat[4] if r.random() < 0.3 else mat[2]
        for k in range(r.randint(2, 3)):
            if m[sy, sx + k] and tuple(cv.rgba[sy, sx + k]) == tuple(mat[3]):
                cv.rgba[sy, sx + k] = c
    # A hairline crack from a corner of the wall.
    for _ in range(r.randint(0, 2)):
        cx, cy = r.randint(x0 + 3, max(x0 + 3, x1 - 3)), r.randint(y0 + 2, max(y0 + 2, y1 - 8))
        for k in range(r.randint(4, 7)):
            cx += r.choice((-1, 0, 1))
            cy += 1
            if 0 <= cy < cv.h and 0 <= cx < cv.w and m[cy, cx]:
                cv.rgba[cy, cx] = mat[1]


def stone_courses(cv, m, mat, seed, rows=(8, 7), sizes=(12, 22), lip=True):
    """Dressed stone: courses of blocks, each block one of two tones, the
    joints dark, each block lit along its top."""
    cv.fill(m, mat[2], mat.out)
    ys, xs = np.nonzero(m)
    if not len(xs):
        return
    r = rnd("stone", seed)
    y = ys.max() + 1
    k = 0
    while y > ys.min():
        h = rows[k % len(rows)]
        y0 = max(ys.min(), y - h)
        x = xs.min() - r.randrange(0, sizes[0])
        while x < xs.max():
            w = r.randrange(*sizes)
            blk = m & rect(cv, x + 1, y0 + 1, x + w, y)
            # Each block its own stone: light, mid or dark, a bevel lit on
            # its top and left, shaded on its bottom and right.
            t = r.choice((3, 2, 2, 3, 1, 2))
            tint(cv, blk, mat[t])
            if lip:
                tint(cv, blk & rect(cv, x + 1, y0 + 1, x + w, y0 + 2), mat[min(t + 1, 4)])
                tint(cv, blk & rect(cv, x + 1, y0 + 1, x + 2, y), mat[min(t + 1, 4)])
            if y - y0 >= 4 and w >= 4:
                tint(cv, blk & rect(cv, x + 1, y - 1, x + w, y), mat[max(t - 1, 0)])
                tint(cv, blk & rect(cv, x + w - 1, y0 + 1, x + w, y), mat[max(t - 1, 0)])
                # A chipped corner, a pit, or a hairline crack.
                roll = r.random()
                if roll < 0.25:
                    cx_ = x + w - 1 if r.random() < 0.5 else x + 1
                    tint(cv, blk & rect(cv, cx_, y0 + 1, cx_ + 1, y0 + 2), mat[1])
                elif roll < 0.45:
                    sx, sy = x + r.randint(2, max(2, w - 3)), y0 + r.randint(2, max(2, y - y0 - 2))
                    tint(cv, blk & rect(cv, sx, sy, sx + 1, sy + 1), mat[max(t - 1, 0)])
                    tint(cv, blk & rect(cv, sx - 1, sy - 1, sx, sy), mat[min(t + 1, 4)])
                elif roll < 0.58 and y - y0 >= 5:
                    sx = x + r.randint(2, max(2, w - 3))
                    for k in range(1, y - y0 - 1):
                        tint(cv, blk & rect(cv, sx, y0 + k, sx + 1, y0 + k + 1), mat[max(t - 1, 0)])
                        if r.random() < 0.4:
                            sx += r.choice((-1, 1))
            tint(cv, m & rect(cv, x, y0, x + 1, y), mat[1])
            x += w
        tint(cv, m & rect(cv, xs.min(), y0, xs.max() + 1, y0 + 1), mat[1])
        y = y0
        k += 1
    # Moss in the lowest joints, where the wall stays damp.
    if ys.max() >= GROUND - 14:
        for _ in range(max(1, (xs.max() - xs.min()) // 14)):
            mx = r.randint(xs.min() + 1, max(xs.min() + 1, xs.max() - 4))
            my = ys.max() - r.randint(0, 3)
            for kk in range(r.randint(2, 5)):
                if m[my, mx + kk]:
                    px(cv, mx + kk, my, MOSS[2] if kk % 2 else MOSS[3])


def planks(cv, m, mat, seed, width=6, vertical=True):
    cv.fill(m, mat[2], mat.out)
    ys, xs = np.nonzero(m)
    if not len(xs):
        return
    r = rnd("planks", seed)
    if vertical:
        for x in range(xs.min(), xs.max() + 1, width):
            tint(cv, m & rect(cv, x, ys.min(), x + width, ys.max() + 1), mat[3] if r.random() < 0.4 else mat[2])
            tint(cv, m & rect(cv, x, ys.min(), x + 1, ys.max() + 1), mat[1])
            tint(cv, m & rect(cv, x + 1, ys.min(), x + 2, ys.max() + 1), mat[4] if r.random() < 0.3 else mat[3])
    else:
        for y in range(ys.min(), ys.max() + 1, width):
            tint(cv, m & rect(cv, xs.min(), y, xs.max() + 1, y + width), mat[3] if r.random() < 0.4 else mat[2])
            tint(cv, m & rect(cv, xs.min(), y + width - 1, xs.max() + 1, y + width), mat[1])
            tint(cv, m & rect(cv, xs.min(), y, xs.max() + 1, y + 1), mat[4] if r.random() < 0.3 else mat[3])


def foundation(cv, x0, x1, h, mat, seed):
    m = rect(cv, x0 - 2, GROUND - h, x1 + 3, GROUND + 1)
    separate(cv, m, mat[0])
    stone_courses(cv, m, mat, seed + 7, rows=(h // 2 + 1, h - h // 2 - 1), sizes=(10, 18))
    hline(cv, x0 - 2, x1 + 3, GROUND - h, mat[4])
    # Grass growing up against the foot of the wall, in tufts.
    r = rnd("footgrass", seed)
    x = x0 - 1
    while x < x1 + 2:
        x += r.randint(5, 14)
        if x >= x1 + 2:
            break
        for k, hgt in enumerate(r.choice(((2, 3, 2), (3, 4), (2, 3, 3, 2), (2,)))):
            for j in range(hgt):
                px(cv, x + k, GROUND - j, D.LEAF[2 if j < hgt - 1 else 3])


def beam(cv, x0, y0, x1, y1, wood=TIMBER):
    """A hewn timber: lit and shaded edges, grain and drying checks along
    it, an oak peg near each end."""
    m = rect(cv, x0, y0, x1, y1)
    cv.fill(m, wood[2], wood.out)
    r = rnd("beam", int(x0), int(y0), int(x1), int(y1))
    horiz = x1 - x0 > y1 - y0
    if horiz:
        hline(cv, x0, x1, y0, wood[3])
        hline(cv, x0, x1, y1 - 1, wood[1])
        L, T = int(x1 - x0), int(y1 - y0)
    else:
        vline(cv, x0, y0, y1, wood[3])
        vline(cv, x1 - 1, y0, y1, wood[1])
        L, T = int(y1 - y0), int(x1 - x0)
    if T >= 3:
        for _ in range(max(1, L // 7)):
            a = r.randint(1, max(1, T - 2))
            b0 = r.randint(0, max(0, L - 6))
            ln = r.randint(3, 9)
            c = wood[1] if r.random() < 0.7 else wood[3]
            for k in range(ln):
                x, y = (x0 + b0 + k, y0 + a) if horiz else (x0 + a, y0 + b0 + k)
                if 0 <= int(x) < cv.w and 0 <= int(y) < cv.h and m[int(y), int(x)]:
                    px(cv, x, y, c)
        if L >= 16:
            for e in (2, L - 4):
                x, y = (x0 + e, y0 + T // 2) if horiz else (x0 + T // 2, y0 + e)
                px(cv, x, y, wood[0])
                px(cv, x - (0 if horiz else 1), y - (1 if horiz else 0), wood[4])
    return m


def brace(cv, a, b, wood=TIMBER, w=3):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for i in range(n):
        x = a[0] + (b[0] - a[0]) * i / max(n - 1, 1)
        y = a[1] + (b[1] - a[1]) * i / max(n - 1, 1)
        for d in range(w):
            px(cv, x + d, y, wood[3] if d == 0 else wood[2] if d < w - 1 else wood[1])


# ------------------------------------------------------------------ openings

def window(cv, x, y, w, h, frame=TIMBER, glass=GLASS, arched=False, shutters=None, box=None, sill=True, lit=False,
           panes=True):
    """A window set into the wall: a frame, the glass lit at its upper
    left, cross bars, a sill that juts out, shutters, a flower box."""
    g = glass if not lit else WARMGLASS
    outer = rect(cv, x - 2, y - 2, x + w + 2, y + h + 2)
    if arched:
        outer = rect(cv, x - 2, y + w / 2, x + w + 2, y + h + 2) | ell(cv, x + w / 2, y + w / 2, w / 2 + 2, w / 2 + 2)
    paint(cv, outer, frame, 2)
    inner = rect(cv, x, y, x + w, y + h)
    if arched:
        inner = rect(cv, x, y + w / 2, x + w, y + h) | ell(cv, x + w / 2, y + w / 2, w / 2, w / 2)
    cv.rgba[inner] = g[2]
    tint(cv, inner & (cv.YY < y + h * 0.45), g[3])
    tint(cv, inner & (cv.XX < x + w * 0.35) & (cv.YY < y + h * 0.75), g[3])
    # Two diagonal streaks of reflected sky across the glass.
    d_ = (cv.XX - x) + (cv.YY - y)
    tint(cv, inner & (np.abs(d_ - w * 0.55) < 1.0), g[4])
    tint(cv, inner & (np.abs(d_ - w * 0.85) < 0.5), g[4])
    tint(cv, inner & ell(cv, x + w * 0.28, y + h * 0.25 + (w / 3 if arched else 0), w * 0.16, h * 0.12), g[4])
    tint(cv, inner & (cv.YY >= y + h - 2), g[1])
    if lit:
        # Curtains drawn back at the sides of a lit window.
        for cx0 in (x, x + w - 3):
            cur = inner & (cv.XX >= cx0) & (cv.XX < cx0 + 3) & (cv.YY < y + h - 1)
            tint(cv, cur, D.RED[2])
            tint(cv, cur & ((cv.XX - cx0) == (0 if cx0 == x else 2)), D.RED[1])
            tint(cv, cur & ((cv.XX - cx0) == 1), D.RED[3])
    # The reveal: the frame's inner top and left in shadow (the wall is thick).
    tint(cv, inner & (cv.YY < y + 1), frame[0])
    tint(cv, inner & (cv.XX < x + 1), frame[1])
    if panes:
        tint(cv, inner & (np.abs(cv.XX - (x + w / 2)) < 0.8), frame[2])
        if h > 12:
            tint(cv, inner & (np.abs(cv.YY - (y + h * 0.55)) < 0.8), frame[2])
    if shutters:
        for sx in (x - 2 - w // 2 - 1, x + w + 3):
            s = rect(cv, sx, y - 2, sx + w // 2, y + h + 2)
            paint(cv, s, shutters, 2)
            for yy in range(y, y + h + 1, 3):
                hline(cv, sx + 1, sx + w // 2 - 1, yy, shutters[1])
            vline(cv, sx, y - 2, y + h + 2, shutters[3])
    if sill:
        s = rect(cv, x - 4, y + h + 2, x + w + 4, y + h + 5)
        paint(cv, s, frame, 3)
        hline(cv, x - 4, x + w + 4, y + h + 2, frame[4])
        hline(cv, x - 4, x + w + 4, y + h + 4, frame[1])
    if box:
        b = rect(cv, x - 3, y + h + 5, x + w + 3, y + h + 10)
        paint(cv, b, OAK, 2)
        hline(cv, x - 3, x + w + 3, y + h + 5, OAK[3])
        r = rnd("box", x, y)
        for fx in range(x - 1, x + w + 2, 4):
            bump(cv, fx + 1, y + h + 4, 2.6, 2.2, D.LEAF, sep=False)
        for fx in range(x, x + w + 1, 5):
            mm = r.choice(box)
            bump(cv, fx + 1, y + h + 3, 1.8, 1.6, mm, sep=False)
            px(cv, fx + 1, y + h + 3, mm[4])


def door(cv, cx, floor_y, w, h, wood=OAK, frame=TIMBER, round_top=True, iron=False, step=HSTONE, open_door=False,
         surround=None):
    """A door set into the wall: a heavy frame round it, the leaf of planks
    with iron straps; or standing open, the dark room inside with light on
    its floor and the leaf swung in. A step before it. Returns its middle."""
    x0 = int(cx - w // 2)
    sur = surround or frame
    top = floor_y - h
    outer = rect(cv, x0 - 3, top + (w // 2 if round_top else 0) - 3, x0 + w + 3, floor_y + 1)
    if round_top:
        outer |= ell(cv, cx, top + w / 2, w / 2 + 3, w / 2 + 3) & (cv.YY < top + w / 2 + 1)
    paint(cv, outer, sur, 2)
    tint(cv, outer & (cv.XX < x0), sur[3])
    hole = rect(cv, x0, top + (w // 2 if round_top else 0), x0 + w, floor_y + 1)
    if round_top:
        hole |= ell(cv, cx, top + w / 2, w / 2, w / 2) & (cv.YY < top + w / 2 + 1)
    if open_door:
        cv.rgba[hole] = D.DARKWOOD[0]
        # The room's floor catching the daylight, the leaf turned inward.
        tint(cv, hole & (cv.YY > floor_y - 6) & (cv.XX < cx + 2), D.PALEWOOD[1])
        tint(cv, hole & (cv.YY > floor_y - 3) & (cv.XX < cx + 6), D.PALEWOOD[2])
        tint(cv, hole & (cv.XX >= x0 + w - 5), wood[1])
        tint(cv, hole & (cv.XX >= x0 + w - 5) & (cv.XX < x0 + w - 4), wood[2])
        tint(cv, hole & rect(cv, x0 + 2, top + w // 2, x0 + 7, floor_y - 10), D.DARKWOOD[1])
    else:
        cv.rgba[hole] = wood[2]
        rr = rnd("door", cx, floor_y)
        for x in range(x0, x0 + w, 5):
            # Each plank its own tone, a grain streak or two down it.
            tint(cv, hole & rect(cv, x + 1, 0, x + 5, 256), wood[rr.choice((2, 2, 3, 1))])
            for _ in range(2):
                gx = x + rr.randint(2, 3)
                gy = rr.randint(top + 4, floor_y - 6)
                tint(cv, hole & rect(cv, gx, gy, gx + 1, gy + rr.randint(4, 9)), wood[1])
        for x in range(x0 + 4, x0 + w, 5):
            tint(cv, hole & rect(cv, x, 0, x + 1, 256), wood[0])
        tint(cv, hole & rect(cv, x0, 0, x0 + 2, 256), wood[3])
        # The arch's shadow inside the frame's top.
        tint(cv, hole & (cv.YY < top + (w // 2 if round_top else 0) + 2), wood[1])
        if not iron:
            for yy in (top + w // 2 + 5, floor_y - 8):
                tint(cv, hole & rect(cv, x0, yy, x0 + w * 0.6, yy + 2), D.DARKWOOD[1])
                tint(cv, hole & rect(cv, x0, yy, x0 + w * 0.6, yy + 1), D.DARKWOOD[2])
                for nx in range(x0 + 2, int(x0 + w * 0.6), 4):
                    tint(cv, hole & rect(cv, nx, yy, nx + 1, yy + 1), IRON[3])
        if iron:
            for yy in (top + w // 2 + 4, floor_y - 9):
                tint(cv, hole & rect(cv, x0, yy, x0 + w, yy + 2), IRON[2])
                tint(cv, hole & rect(cv, x0, yy, x0 + w, yy + 1), IRON[3])
        ring = ell(cv, x0 + w - 5, floor_y - h * 0.45, 1.8, 1.8)
        tint(cv, ring & hole, GOLD[3])
    if step is not None:
        s = rect(cv, x0 - 5, floor_y + 1, x0 + w + 5, floor_y + 5)
        paint(cv, s, step, 3)
        hline(cv, x0 - 5, x0 + w + 5, floor_y + 1, step[4])
        hline(cv, x0 - 5, x0 + w + 5, floor_y + 4, step[1])
    return cx


def chimney(cv, x, base_y, height, mat, w=14, ember=False, seed=0):
    """A stone chimney standing on the roof: its front, a darker east
    side, a cap with the dark flue seen from above. Returns where smoke
    leaves it."""
    top = base_y - height
    front = rect(cv, x, top + 4, x + w, base_y)
    separate(cv, front, mat[0])
    stone_courses(cv, front, mat, seed + 31, rows=(5, 4), sizes=(5, 9))
    side = polym(cv, [(x + w, top + 4), (x + w + 4, top + 2), (x + w + 4, base_y - 3), (x + w, base_y)])
    paint(cv, side, mat, 1)
    cap = rect(cv, x - 2, top, x + w + 2, top + 5)
    paint(cv, cap, mat, 3)
    hline(cv, x - 2, x + w + 2, top, mat[4])
    flue = rect(cv, x + 2, top + 1, x + w - 2, top + 3)
    cv.rgba[flue] = D.DARKSTONE[0] if not ember else C("8a2a12")
    return (x + w // 2, top)


def lantern(cv, x, y, chain=4):
    vline(cv, x, y - chain, y, IRON[1])
    cap = polym(cv, [(x - 3, y + 1), (x, y - 1), (x + 3, y + 1)])
    paint(cv, cap, IRON, 2)
    body = rect(cv, x - 2, y + 1, x + 3, y + 7)
    paint(cv, body, IRON, 1)
    tint(cv, rect(cv, x - 1, y + 2, x + 2, y + 6), WARMGLASS[3])
    px(cv, x - 1, y + 2, WARMGLASS[4])


def vines(cv, x0, x1, y0, y1, seed, count=4):
    r = rnd("vines", seed)
    for _ in range(count):
        x = r.randrange(x0, x1)
        ln = r.randrange(int((y1 - y0) * 0.4), int(y1 - y0))
        for t in range(0, ln, 3):
            xx = x + math.sin(t * 0.3 + x) * 2
            bump(cv, xx + r.choice((-2, 2)), y1 - t, 2.4, 2.0, D.LEAF, sep=False)


def ground_shadow(cv, x0, x1, alpha=70):
    """The soft shadow a building throws on the ground, and a darker,
    tighter contact shadow along its foot."""
    m = ell(cv, (x0 + x1) / 2 + 6, GROUND - 1, (x1 - x0) / 2 + 14, 8) & (cv.rgba[..., 3] == 0)
    cv.rgba[m] = (0, 0, 0, alpha)
    cv.contact_row = cv.foot


def round_tower(cv, cx, r, height, mat, roof_mat, seed, cone=40, flag=True):
    """A round stone tower with a cone roof."""
    top = GROUND - height
    body = rect(cv, cx - r, top, cx + r, GROUND) | ell(cv, cx, GROUND, r, r * 0.35)
    separate(cv, body, mat[0])
    stone_courses(cv, body, mat, seed + 5, rows=(7, 6), sizes=(8, 14))
    u = (cv.XX - cx) / r
    tint(cv, body & (u > 0.45), mat[1])
    tint(cv, body & (u < -0.55), mat[3])
    for wy in (top + 16, top + 44):
        if wy < GROUND - 30:
            window(cv, cx - 4, wy, 7, 12, frame=mat, arched=True, sill=False, panes=False)
    cone_m = polym(cv, [(cx - r - 5, top + 2), (cx, top - cone), (cx + r + 5, top + 2)]) | ell(cv, cx, top + 2, r + 5, 4)
    separate(cv, cone_m, roof_mat[0])
    uu = (cv.XX - cx)
    tone = np.where(uu < -r * 0.2, 3, np.where(uu < r * 0.35, 2, 1))
    stripe = (np.floor((cv.YY - (top - cone)) / 5) % 2 == 0) & (np.abs(uu) > 1)
    tone = np.where(stripe, np.maximum(tone - 1, 1), tone)
    cv.shaded(cone_m, tone, roof_mat.r, roof_mat.out)
    if flag:
        vline(cv, cx, top - cone - 12, top - cone, IRON[2])
        f = polym(cv, [(cx + 1, top - cone - 12), (cx + 12, top - cone - 9), (cx + 1, top - cone - 6)])
        paint(cv, f, D.RED, 3)


def record(people, seed, x0, x1, run, door_x, smoke=None):
    import generate_houses as G
    G.DOORS[(people, seed)] = door_x
    G.FOOTPRINTS[(people, seed)] = (x0, x1 + 1, int(run * 1.4))
    if smoke:
        G.CHIMNEYS[(people, seed)] = smoke


_DOWN = None


def _ramp_down(cv):
    """Colour -> one tone darker, from every ramp laid on this canvas and
    every material of the building and decor modules."""
    global _DOWN
    if _DOWN is None:
        _DOWN = {}
        for mod in (sys.modules[__name__], D):
            for v in list(vars(mod).values()):
                mats = v if isinstance(v, (list, tuple)) else [v]
                for mm in mats:
                    if isinstance(mm, Mat):
                        r = [tuple(int(c) for c in t[:3]) for t in mm.r]
                        for k in range(1, len(r)):
                            _DOWN.setdefault(r[k], r[k - 1])
            for v in list(vars(mod).values()):
                if isinstance(v, dict):
                    for mm in v.values():
                        mm = mm[0] if isinstance(mm, tuple) and mm and isinstance(mm[0], Mat) else mm
                        if isinstance(mm, Mat):
                            r = [tuple(int(c) for c in t[:3]) for t in mm.r]
                            for k in range(1, len(r)):
                                _DOWN.setdefault(r[k], r[k - 1])
    down = dict(_DOWN)
    for rr in getattr(cv, "ramps", []):
        r = [tuple(int(c) for c in t[:3]) for t in rr]
        for k in range(1, len(r)):
            down.setdefault(r[k], r[k - 1])
    return down


def relief(cv):
    """Depth on the walls: every part laid over the wall (beams, frames,
    sills, signs, the roof's edge) casts a shadow two pixels down and to
    the right on whatever lies behind it, one tone darker in that
    material's own ramp. Light comes from the upper left."""
    lay = cv.layer
    solid = cv.rgba[..., 3] >= 200
    h, w = lay.shape
    shade = np.zeros((h, w), bool)
    for dy, dx in ((1, 0), (1, 1), (0, 1), (2, 1), (2, 2), (1, 2)):
        front = np.full_like(lay, -1)
        front[dy:, dx:] = lay[:h - dy, :w - dx]
        fs = np.zeros_like(solid)
        fs[dy:, dx:] = solid[:h - dy, :w - dx]
        shade |= fs & (front > lay) & (lay >= 0)
    shade &= solid
    down = _ramp_down(cv)
    lum = lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
    ys, xs = np.nonzero(shade)
    for y, x in zip(ys, xs):
        c = tuple(int(v) for v in cv.rgba[y, x, :3])
        n = down.get(c)
        # A pale wall's ramp steps are small: there the shadow is a cooler,
        # deeper shade of the wall's own colour so it still reads.
        if n is None or lum(c) - lum(n) < 16:
            n = (int(c[0] * 0.78), int(c[1] * 0.76), int(c[2] * 0.82))
        cv.rgba[y, x, :3] = n


def finish(cv):
    relief(cv)
    cv.outline()
    for x, y, c in cv.posts:
        px(cv, x, y, c)
    return cv


# ================================================================== human

def human_house(spec, seed):
    cv = Canvas(W, H, GROUND)
    ww = spec["w"]
    x0, x1 = CX - ww // 2, CX + ww // 2 - 1
    storeys = spec["storeys"]
    wall_h = 46 if storeys == 1 else 78
    beam_y = GROUND - wall_h
    k = 0.78
    over = 10
    half = ww // 2 + over
    apex = beam_y - (ww // 2) * k
    run = min(int(ww * 0.8), int(apex) - 10)
    roof_mat, kind = ROOFS[spec["roof"]]
    stone_wall = spec["roof"] in ("slate", "blue") or spec.get("stone")
    p = C(spec["plaster"])
    wallmat = mat3("%02x%02x%02x" % tuple(min(255, int(v * 1.05)) for v in p[:3]), spec["plaster"],
                   "%02x%02x%02x" % tuple(int(v * 0.86) for v in p[:3]))
    shutters = None
    if spec.get("shutters"):
        sc = C(spec["shutters"])
        shutters = mat3("%02x%02x%02x" % tuple(min(255, int(v * 1.18)) for v in sc[:3]), spec["shutters"],
                        "%02x%02x%02x" % tuple(int(v * 0.72) for v in sc[:3]))
    box = FLOWERS if spec.get("box") else None
    ground_shadow(cv, x0 - over, x1 + over)

    if spec.get("lean"):
        lx0, lx1 = x1 - 6, x1 + 30
        shed = rect(cv, lx0, GROUND - 30, lx1, GROUND)
        separate(cv, shed, TIMBER[0])
        planks(cv, shed, OAK, seed, width=6)
        inside = rect(cv, lx0 + 4, GROUND - 24, lx1 - 4, GROUND - 1)
        cv.rgba[inside] = D.DARKWOOD[0]
        for row in range(3):
            for kx in range(4):
                lx, ly = lx0 + 9 + kx * 6 + (row % 2) * 3, GROUND - 5 - row * 6
                bump(cv, lx, ly, 3, 3, D.WOOD, sep=False)
                tint(cv, ell(cv, lx - 0.4, ly - 0.4, 1.6, 1.6), D.PALEWOOD[3])
        lr = polym(cv, [(lx0 - 2, GROUND - 31), (lx1 + 4, GROUND - 31), (lx1 + 4, GROUND - 37), (lx0 - 2, GROUND - 45)])
        paint(cv, lr, roof_mat, 2)
        tint(cv, lr & (cv.YY > GROUND - 34), roof_mat[1])

    # The front wall and the gable above it.
    front = rect(cv, x0, beam_y, x1 + 1, GROUND)
    u = np.abs(cv.XX - CX)
    gab = (u <= ww / 2) & (cv.YY >= apex + u * k) & (cv.YY < beam_y)
    if stone_wall:
        separate(cv, front | gab, HSTONE[0])
        stone_courses(cv, front | gab, HSTONE, seed)
    else:
        separate(cv, front | gab, wallmat[0])
        plaster(cv, front | gab, wallmat, seed)
    foundation(cv, x0, x1, 12, HSTONE, seed)
    # The timber frame: corner posts, the beam under the gable, a floor
    # beam between storeys, braces in the corners.
    for xx in (x0, x1 - 4):
        beam(cv, xx, beam_y, xx + 5, GROUND - 12)
    beam(cv, x0, beam_y - 1, x1 + 1, beam_y + 5)
    if storeys == 2:
        beam(cv, x0, beam_y + 34, x1 + 1, beam_y + 39)
    if ww >= 140:
        posts = (CX - 2,) if storeys == 1 else (x0 + ww // 3, x1 - ww // 3 - 3)
        for xx in posts:
            beam(cv, xx, beam_y + 5, xx + 5, GROUND - 12)
    if not stone_wall:
        brace(cv, (x0 + 5, beam_y + 18), (x0 + 18, beam_y + 5))
        brace(cv, (x1 - 20, beam_y + 5), (x1 - 7, beam_y + 18))
    for side in (-1, 1):
        sx = CX + side * (ww // 4) - 2
        t = int(apex + abs(sx + 2 - CX) * k) + 4
        beam(cv, sx, t, sx + 4, beam_y)

    roof = Roof(CX, apex, half, k, run)
    draw_roof(cv, roof, roof_mat, kind, seed)
    eave_shadow(cv, roof, x0, x1)
    tint(cv, rect(cv, x0, beam_y + 5, x1 + 1, beam_y + 8) & (cv.rgba[..., 3] > 200) & ~gab, wallmat[2] if not stone_wall else HSTONE[1])
    gy = int((apex + beam_y) / 2) - 2
    if storeys == 2 or spec.get("dormer"):
        window(cv, CX - 9, gy - 6, 18, 14)
    else:
        o = ell(cv, CX, gy + 3, 7, 7)
        paint(cv, o, TIMBER, 2)
        g = ell(cv, CX, gy + 3, 5, 5)
        cv.rgba[g] = GLASS[2]
        tint(cv, g & (cv.XX < CX) & (cv.YY < gy + 3), GLASS[3])
        tint(cv, g & (np.abs(cv.XX - CX) < 0.8), TIMBER[2])
    bargeboards(cv, roof)
    smoke = None
    if spec.get("chimney"):
        chx = CX + half // 2 - 4
        base = int(roof.top + (chx + 7 - CX) * k + run * 0.55)
        smoke = chimney(cv, chx, base, 22 + storeys * 6, HSTONE, ember=spec.get("ember", False), seed=seed)
    if spec.get("dormer"):
        dx = CX - half // 2 - 8
        dy = int(roof.top + (half // 2) * k + run * 0.35)
        dm = polym(cv, [(dx - 2, dy + 14), (dx - 2, dy + 2), (dx + 10, dy - 8), (dx + 22, dy + 2), (dx + 22, dy + 14)])
        paint(cv, dm, wallmat, 3)
        window(cv, dx + 4, dy + 2, 12, 10, sill=False)
        dr = polym(cv, [(dx - 5, dy + 4), (dx + 10, dy - 10), (dx + 25, dy + 4), (dx + 25, dy + 1), (dx + 10, dy - 13), (dx - 5, dy + 1)])
        paint(cv, dr, roof_mat, 3)

    floor_y = GROUND - 13
    open_door = bool(spec.get("sign")) or seed % 4 == 1
    if ww < 126 or spec.get("sign"):
        door_cx = door(cv, x0 + 23, floor_y, 22, 36, round_top=kind != "thatch", iron=stone_wall, open_door=open_door)
        window(cv, x1 - 34, floor_y - 32, 22, 18, shutters=shutters, box=box, lit=seed % 3 == 0)
    else:
        door_cx = door(cv, CX, floor_y, 22, 36, round_top=kind != "thatch", iron=stone_wall, open_door=open_door)
        for wx in (x0 + 14, x1 - 33):
            window(cv, wx, floor_y - 32, 20, 18, shutters=shutters, box=box, lit=(wx < CX) and seed % 3 == 0)
    if storeys == 2:
        wy = beam_y + 10
        spots = (x0 + 16, x1 - 34) if ww < 150 else (x0 + 16, CX - 10, x1 - 34)
        for wx in spots:
            window(cv, wx, wy, 20, 16, box=box if wx != CX - 10 else None)
    if spec.get("porch"):
        py = floor_y - 46
        for ppx in (door_cx - 18, door_cx + 16):
            beam(cv, ppx, py, ppx + 3, floor_y + 1)
        pr = polym(cv, [(door_cx - 24, py + 2), (door_cx - 20, py - 10), (door_cx + 22, py - 10), (door_cx + 26, py + 2)])
        separate(cv, pr, roof_mat[0])
        cv.fill(pr, roof_mat[3], roof_mat.out)
        for xx in range(door_cx - 22, door_cx + 26, 6):
            tint(cv, pr & rect(cv, xx, 0, xx + 1, 256), roof_mat[2])
        tint(cv, pr & (cv.YY > py - 1), TIMBER[2])
    if spec.get("sign"):
        sx, sy = x1 - 4, floor_y - 52
        beam(cv, sx, sy, sx + 24, sy + 3)
        for kx in (sx + 7, sx + 19):
            vline(cv, kx, sy + 3, sy + 7, IRON[1])
        board = rect(cv, sx + 4, sy + 7, sx + 23, sy + 23)
        paint(cv, board, D.PALEWOOD, 3)
        hline(cv, sx + 4, sx + 23, sy + 7, D.PALEWOOD[4])
        hline(cv, sx + 4, sx + 23, sy + 22, D.PALEWOOD[1])
        mark = spec["sign"]
        if mark == "inn":
            paint(cv, rect(cv, sx + 9, sy + 11, sx + 16, sy + 19), GOLD, 3, sep=False)
            paint(cv, rect(cv, sx + 16, sy + 12, sx + 19, sy + 16), GOLD, 2, sep=False)
            hline(cv, sx + 9, sx + 16, sy + 11, D.CLOTH[4])
        elif mark == "smith":
            paint(cv, polym(cv, [(sx + 7, sy + 12), (sx + 20, sy + 12), (sx + 18, sy + 15), (sx + 10, sy + 15)]), IRON, 3, sep=False)
            paint(cv, rect(cv, sx + 12, sy + 15, sx + 16, sy + 19), IRON, 2, sep=False)
        else:
            bump(cv, sx + 13.5, sy + 15, 5, 4, D.STRAW, sep=False)
            hline(cv, sx + 11, sx + 17, sy + 13, D.STRAW[4])
    if spec.get("vines"):
        vines(cv, x0 + 4, x1 - 4, beam_y + 8, floor_y, seed, 5)
    lantern(cv, door_cx + 17, floor_y - 40)
    if spec.get("tower"):
        # A round stair tower at the front corner, standing before the eave.
        round_tower(cv, x0 - 4, 18, wall_h + 52, HSTONE, roof_mat, seed, cone=46)
    finish(cv)
    record(0, seed, x0 - (24 if spec.get("tower") else 0), x1 + (30 if spec.get("lean") else 0), run, door_cx, smoke)
    return cv


# ==================================================================== elf

ELF_ROOFS = [mat3("a8d898", "6aaa6a", "3e7450", out="1e3a28"), mat3("9ad8d0", "58aaa4", "327472", out="183a3a"),
             mat3("dce4ec", "a4b0c4", "6a7890", out="343c50"), mat3("f0c870", "c8963e", "8a5a22", out="4a2e10"),
             mat3("c4dc84", "88ac4e", "52722c", out="2a3c16")]
BIRCH = mat3("f6f2e8", "e0dace", "b4ae9e", out="6a6458")
LIVING = mat3("b0926a", "86684a", "5a4430", out="33261a")
ELF_GLASS = mat3("e4fff8", "a8ecdc", "62b8b0", out="2a5a58")


def birch(cv, m, seed):
    """Upright pale birch boards, a few short dark bark marks on them."""
    planks(cv, m, BIRCH, seed, width=8)
    r = rnd("birch", seed)
    ys, xs = np.nonzero(m)
    for _ in range(len(xs) // 260):
        x, y = r.randrange(xs.min(), xs.max()), r.randrange(ys.min(), ys.max())
        if m[y, x] and (x - xs.min()) % 8 > 2:
            hline(cv, x, x + 3, y, BIRCH[1] if r.random() < 0.6 else C("6a645a"))


def elf_house(spec, seed):
    cv = Canvas(W, H, GROUND)
    ww = spec["w"]
    form = spec["form"]
    x0, x1 = CX - ww // 2, CX + ww // 2 - 1
    storeys = 2 if form in ("hall", "tiers", "crescent") and ww >= 128 else 1
    wall_h = 46 if storeys == 1 else 78
    beam_y = GROUND - wall_h
    k = 1.0 if form == "spire" else 0.85
    half = ww // 2 + 12
    shape = "dome" if form == "dome" else "gable"
    curl = 10 if form in ("crescent", "hall") else 6
    tmp = Roof(CX, 0, half, k, 0, shape, curl)
    apex = beam_y - float(tmp.fall(ww / 2))
    run = min(int(ww * 0.8), int(apex) - 12)
    roof_mat = ELF_ROOFS[spec["roof"]]
    ground_shadow(cv, x0 - 12, x1 + 12)
    if form == "spire":
        round_tower(cv, x1 + 6, 16, wall_h + 60, BIRCH, roof_mat, seed, cone=60, flag=False)
    roof = Roof(CX, apex, half, k, run, shape, curl)
    u = np.abs(cv.XX - CX)
    front = rect(cv, x0, beam_y, x1 + 1, GROUND)
    gab = (u <= ww / 2) & (cv.YY >= apex + roof.fall(u)) & (cv.YY < beam_y)
    separate(cv, front | gab, BIRCH[0])
    birch(cv, front | gab, seed)
    # Living wood: corner posts that flare into roots at the foot.
    for xx, side in ((x0, -1), (x1 - 5, 1)):
        beam(cv, xx, beam_y, xx + 6, GROUND, LIVING)
        foot = polym(cv, [(xx + (0 if side < 0 else 6), GROUND - 12), (xx + 3 + side * 10, GROUND), (xx + 3, GROUND)])
        paint(cv, foot, LIVING, 2)
    beam(cv, x0 - 2, beam_y, x1 + 3, beam_y + 5, LIVING)
    if storeys == 2:
        beam(cv, x0, beam_y + 36, x1 + 1, beam_y + 40, LIVING)
        if form == "tiers":
            # A skirt of leaf scales between the storeys.
            sk = polym(cv, [(x0 - 8, beam_y + 46), (x0 - 2, beam_y + 34), (x1 + 3, beam_y + 34), (x1 + 9, beam_y + 46)])
            separate(cv, sk, roof_mat[0])
            cv.fill(sk, roof_mat[2], roof_mat.out)
            for xx in range(x0 - 6, x1 + 8, 7):
                tint(cv, sk & ell(cv, xx + 3.5, beam_y + 44, 3.5, 3) , roof_mat[3])
                tint(cv, sk & ell(cv, xx + 3.5, beam_y + 45.5, 3.5, 1) & (cv.YY > beam_y + 45), roof_mat[1])
    draw_roof(cv, roof, roof_mat, "leaf", seed, fascia=LIVING)
    # Leaf scales: round lower edges along each course.
    rm = roof.mask(cv)
    uu, vv = roof.coords(cv)
    scal = rm & (((vv + (np.floor(uu / 8) % 2) * 4.5) % 9) > 7.6) & (uu > 2.5)
    tint(cv, scal & (cv.XX < CX), roof_mat[2])
    tint(cv, scal & (cv.XX >= CX), roof_mat[1])
    eave_shadow(cv, roof, x0, x1)
    gy = int((apex + beam_y) / 2) - 2
    window(cv, CX - 7, gy - 8, 14, 18, frame=LIVING, glass=ELF_GLASS, arched=True, sill=False, panes=False)
    bargeboards(cv, roof, LIVING, 4)
    # A carved curl at the ridge's front end.
    curlm = ell(cv, CX, apex - 5, 4, 4) & ~ell(cv, CX + 1, apex - 5, 2, 2)
    paint(cv, curlm, LIVING, 3)
    floor_y = GROUND - 2
    door_cx = door(cv, CX, floor_y, 22, 34, wood=LIVING, frame=LIVING, round_top=True, step=BIRCH, open_door=seed % 3 == 1)
    for wx in (x0 + 12, x1 - 28):
        window(cv, wx, floor_y - 38, 16, 22, frame=LIVING, glass=ELF_GLASS, arched=True, sill=False)
    if storeys == 2:
        for wx in (x0 + 14, x1 - 28):
            window(cv, wx, beam_y + 8, 14, 20, frame=LIVING, glass=ELF_GLASS, arched=True, sill=False)
    for lx in (x0 + 6, x1 - 6):
        lantern(cv, lx, beam_y + 10, chain=5)
        tint(cv, rect(cv, lx - 1, beam_y + 12, lx + 2, beam_y + 16), ELF_GLASS[3])
    if form in ("roots", "crescent"):
        vines(cv, x0 + 4, x1 - 4, beam_y + 8, floor_y, seed, 6)
    if form == "roots":
        # Raised on its own roots: great roots arching out at both corners.
        for side in (-1, 1):
            xx = x0 + 2 if side < 0 else x1 - 2
            path = bezier([(xx, GROUND - 30), (xx + side * 14, GROUND - 14), (xx + side * 20, GROUND)], 24)
            tube(cv, path, 8, 4, LIVING.r, LIVING.out)
    finish(cv)
    record(1, seed, x0 - 6, x1 + (24 if form == "spire" else 6), run, door_cx)
    return cv


# ================================================================== dwarf

DWARF_STONES = [mat3("b4aca0", "8e8678", "625c52", out="38342c"), mat3("a8a4ac", "807c88", "58546a", out="302e3c"),
                mat3("b89e86", "8e7660", "604c3c", out="3a2c20"), mat3("9aa0a4", "72787e", "4e5458", out="2c3034")]
DSLATE = mat3("767a88", "565a68", "3a3e4a", out="22242c")
TURF = mat3("94ba62", "6e9448", "4a7032", out="263a1a")
DBEAM = mat3("5a4636", "3e2e22", "261a12", out="1a120a")


def dwarf_house(spec, seed):
    cv = Canvas(W, H, GROUND)
    ww = spec["w"]
    form = spec["form"]
    stone = DWARF_STONES[spec["stone"]]
    x0, x1 = CX - ww // 2, CX + ww // 2 - 1
    wall_h = 92 if form == "tower" else 52
    beam_y = GROUND - wall_h
    k = 0.55 if form != "tower" else 0.8
    half = ww // 2 + 8
    apex = beam_y - (ww // 2) * k
    run = min(int(ww * (0.7 if form != "tower" else 0.9)), int(apex) - 12)
    roof_mat, kind = (TURF, "turf") if form in ("turf", "hill") else (DSLATE, "slate")
    ground_shadow(cv, x0 - 8, x1 + 8)
    u = np.abs(cv.XX - CX)
    front = rect(cv, x0, beam_y, x1 + 1, GROUND)
    gab = (u <= ww / 2) & (cv.YY >= apex + u * k) & (cv.YY < beam_y)
    separate(cv, front | gab, stone[0])
    stone_courses(cv, front | gab, stone, seed, rows=(10, 9), sizes=(14, 26))
    # Heavy quoins at the corners.
    for xx in (x0, x1 - 7):
        for k2, yy in enumerate(range(GROUND - 10, beam_y, -10)):
            w = 8 if k2 % 2 else 11
            qx = xx if xx == x0 else xx - (w - 8)
            q = rect(cv, qx, yy - 9, qx + w, yy)
            paint(cv, q, stone, 3)
            hline(cv, qx, qx + w, yy - 9, stone[4])
            hline(cv, qx, qx + w, yy - 1, stone[1])
    beam(cv, x0 - 3, beam_y, x1 + 4, beam_y + 6, DBEAM)
    for bx in range(x0 + 6, x1, 18):
        paint(cv, rect(cv, bx, beam_y + 1, bx + 3, beam_y + 5), IRON, 3, sep=False)
    roof = Roof(CX, apex, half, k, run)
    draw_roof(cv, roof, roof_mat, kind, seed, fascia=DBEAM, edge=4)
    eave_shadow(cv, roof, x0, x1)
    bargeboards(cv, roof, DBEAM, 5)
    if kind == "turf":
        r = rnd("turf", seed)
        for side in (-1, 1):
            for uu in range(0, half, 3):
                x = CX + side * uu
                y = int(apex + uu * k) + 4
                vline(cv, x, y, y + r.randint(1, 4), TURF[r.randint(1, 3)])
        for _ in range(5):
            uu, vv = r.uniform(8, half - 8), r.uniform(6, run - 10)
            x = CX + r.choice((-1, 1)) * uu
            y = roof.top + uu * k + vv
            bump(cv, x, y, 1.8, 1.6, r.choice((D.GOLD, D.CLOTH, D.PURPLE)), sep=False)
    chx = CX + half // 2 - (4 if form != "forge" else 0)
    base = int(roof.top + (chx + 8 - CX) * k + run * 0.6)
    if form == "forge":
        smoke = chimney(cv, chx - 4, base, 42, stone, w=20, ember=True, seed=seed)
    else:
        smoke = chimney(cv, chx, base, 24, stone, w=14, seed=seed)
    floor_y = GROUND - 1
    # The round door in a deep stone arch, a carved keystone above.
    arch = (rect(cv, CX - 19, floor_y - 26, CX + 19, floor_y + 1) | ell(cv, CX, floor_y - 26, 19, 19)) & (cv.YY <= floor_y)
    paint(cv, arch, stone, 1)
    for a in range(0, 181, 30):
        t = math.radians(180 + a)
        hline(cv, CX + 17 * math.cos(t), CX + 17 * math.cos(t) + 2, floor_y - 26 + 17 * math.sin(t), stone[3])
    door_cx = door(cv, CX, floor_y, 26, 38, wood=D.WOOD, frame=DBEAM, round_top=True, iron=True, step=stone,
                   open_door=seed % 4 == 2)
    ks = polym(cv, [(CX - 5, floor_y - 48), (CX + 5, floor_y - 48), (CX + 3, floor_y - 40), (CX - 3, floor_y - 40)])
    paint(cv, ks, stone, 4)
    vline(cv, CX, floor_y - 47, floor_y - 42, D.GLOW[3])
    wy = floor_y - 36
    for wx in (x0 + 14, x1 - 28):
        recess = rect(cv, wx - 4, wy - 4, wx + 18, wy + 16)
        paint(cv, recess, stone, 1)
        window(cv, wx, wy, 14, 12, frame=DBEAM, lit=True)
    if form == "tower":
        for wy2 in (beam_y + 10, beam_y + 40):
            window(cv, CX - 6, wy2, 12, 14, frame=DBEAM, lit=True)
    if form == "forge":
        fg = rect(cv, x1 - 2, GROUND - 26, x1 + 18, GROUND)
        separate(cv, fg, stone[0])
        stone_courses(cv, fg, stone, seed + 3, rows=(7, 6), sizes=(6, 10))
        mouth = rect(cv, x1 + 2, GROUND - 20, x1 + 15, GROUND - 6)
        cv.rgba[mouth] = C("3a140c")
        tint(cv, mouth & (cv.YY > GROUND - 10), C("e0682a"))
        tint(cv, mouth & (cv.YY > GROUND - 8), C("ffc050"))
    if form == "hill":
        # Dug into the hill: earth and grass banked against both sides.
        for side in (-1, 1):
            xx = x0 if side < 0 else x1
            mound = polym(cv, [(xx - side * 16, GROUND), (xx - side * 12, GROUND - 34), (xx - side * 2, GROUND - 40),
                               (xx + side * 10, GROUND - 30), (xx + side * 22, GROUND - 12), (xx + side * 30, GROUND)])
            separate(cv, mound, TURF[0])
            cv.fill(mound, TURF[2], TURF.out)
            tint(cv, mound & (cv.YY < GROUND - 30), TURF[3])
            tint(cv, mound & (cv.YY > GROUND - 10), TURF[1])
            for sx, sy in ((xx + side * 8, GROUND - 14), (xx + side * 18, GROUND - 6)):
                bump(cv, sx, sy, 3.4, 2.4, stone, sep=False)
            for gx in range(-12, 24, 5):
                vline(cv, xx + side * gx, GROUND - 34 + abs(gx - 4), GROUND - 31 + abs(gx - 4), TURF[4])
    finish(cv)
    record(2, seed, x0 - 4, x1 + (18 if form == "forge" else 4), run, door_cx, smoke)
    return cv


# ================================================================== goblin

HIDES = [mat3("c0a070", "9a7c52", "6e5636", out="3a2a18"), mat3("948460", "726446", "4e4432", out="2a2418"),
         mat3("aa6a50", "86503c", "5a3426", out="34180e")]


def _hide_panels(cv, m, seed, cx):
    """One main hide, lit to the left and shaded to the right, with a few
    patches of other hides stitched on."""
    r = rnd("hides", seed)
    main = HIDES[seed % 3]
    ys, xs = np.nonzero(m)
    w = xs.max() - xs.min()
    tone = np.where(cv.XX < cx - w * 0.2, 3, np.where(cv.XX < cx + w * 0.15, 2, 1))
    cv.shaded(m, tone, main.r, main.out)
    for _ in range(5):
        hm = HIDES[(seed + r.randrange(1, 3)) % 3]
        px0 = r.uniform(xs.min() + 4, xs.max() - 18)
        py0 = r.uniform(ys.min() + (ys.max() - ys.min()) * 0.3, ys.max() - 16)
        pw, ph = r.uniform(10, 18), r.uniform(9, 15)
        patch = m & polym(cv, [(px0, py0 + 2), (px0 + pw, py0), (px0 + pw - 1, py0 + ph), (px0 + 1, py0 + ph + 1)])
        tint(cv, patch, hm[3] if px0 < cx - 10 else hm[2] if px0 < cx + 8 else hm[1])
        edge = patch & ~(np.roll(patch, 1, 0) & np.roll(patch, -1, 0) & np.roll(patch, 1, 1) & np.roll(patch, -1, 1))
        stitch = edge & (((cv.XX + cv.YY).astype(int) % 3) == 0)
        tint(cv, stitch, C("3a2a1a"))
    # Seams running from the top down the tent.
    top = ys.min()
    for dx in (-0.45, 0.45):
        for y in range(top + 4, ys.max(), 2):
            x = cx + dx * (y - top) * (w / max(1, ys.max() - top)) * 0.9
            if m[int(y), int(x)] if 0 <= int(x) < W else False:
                px(cv, x, y, main[0])


WAR = mat3("d8684e", "aa3e2c", "6e2218", out="3a0e08")
FURM = mat3("ece2cc", "c8b898", "8e7e62", out="4a3e2c")


def cone_mask(cv, cx, ay, by, R, ry):
    """A cone standing on an ellipse: apex (cx, ay), base centre (cx, by)."""
    t = np.clip((cv.YY - ay) / (by - ay), 0, None)
    u = (cv.XX - cx) / R
    within = (cv.YY >= ay) & (np.abs(cv.XX - cx) <= R * np.minimum(t, 1) + 0.5)
    return within & (cv.YY <= by + ry * np.sqrt(np.clip(1 - u * u, 0, 1)))


def side_tone(u):
    """Light from the upper left on a round body: lit, mid, shade, a highlight."""
    tone = np.where(u < -0.25, 3, np.where(u < 0.3, 2, 1))
    return np.where((u > -0.72) & (u < -0.48), 4, tone)


def hide_cone(cv, m, cx, ay, by, R, ry, seed, gores=7, bands=(0.55,)):
    """Hides sewn in gores from the top down, lit to the left, a band of war
    paint round it and a fringe of fur along its foot."""
    r = rnd("cone", seed)
    t = np.clip((cv.YY - ay) / (by - ay), 0.02, 1)
    u = np.clip((cv.XX - cx) / (R * t), -1, 1)
    a = np.arcsin(u)
    g = (a + math.pi / 2) / (math.pi / gores)
    gi = np.floor(g).astype(int)
    tone = side_tone(u)
    main = HIDES[seed % 3]
    other = HIDES[(seed + 1) % 3]
    picks = [main if k % 2 == 0 else other for k in range(gores + 1)]
    if gores > 3:
        picks[r.randrange(1, gores)] = HIDES[(seed + 2) % 3]
    for k, mat in enumerate(picks):
        gm = m & (gi == k)
        cv.shaded(gm, tone, mat.r, mat.out)
    frac = g % 1
    seam = m & ((frac < 0.06) | (frac > 0.94)) & (t > 0.12)
    tint(cv, seam, main[0])
    tint(cv, seam & ((cv.YY.astype(int) % 7) == 0) & (np.abs(u) < 0.8), FURM[2])
    for b in bands:
        zig = b + 0.035 * np.sign(np.sin(a * gores * 2))
        band = m & (np.abs(t - zig) < 0.03)
        tint(cv, band & (tone >= 3), WAR[3])
        tint(cv, band & (tone == 2), WAR[2])
        tint(cv, band & (tone <= 1), WAR[1])
    # Fur along the foot.
    foot = by + ry * np.sqrt(np.clip(1 - ((cv.XX - cx) / R) ** 2, 0, 1))
    fur = m & (foot - cv.YY < 5 + 1.5 * np.sin(cv.XX * 1.3))
    cv.shaded(fur, np.clip(tone, 1, 4), FURM.r, FURM.out)


def skull(cv, x, y, s=1.0, horns=False):
    if horns:
        for side in (-1, 1):
            path = [(x + side * (4 + 6 * q) * s, y - 1 * s - 7 * q * q * s) for q in np.linspace(0, 1, 10)]
            tube(cv, path, 3 * s, 1, D.BONE.r, D.BONE.out)
    bump(cv, x, y, 5 * s, 4.4 * s, D.BONE)
    paint(cv, rect(cv, x - 3 * s, y + 2 * s, x + 3 * s + 1, y + 6 * s), D.BONE, 2, sep=False)
    for side in (-1, 1):
        tint(cv, ell(cv, x + side * 2 * s, y, 1.3 * s, 1.5 * s), D.DARKWOOD[0])
    for k in range(-2, 3, 2):
        px(cv, x + k * s, y + 4 * s, D.BONE[1])


def tent_door(cv, m, cx, bottom, top, w, flap=HIDES[0]):
    """A triangle opening on the dark inside, a fire glowing on its floor,
    the right flap tied back."""
    hole = polym(cv, [(cx - w, bottom + 1), (cx - 1, top), (cx + 1, top), (cx + w, bottom + 1)]) & m
    cv.rgba[hole] = D.DARKWOOD[0]
    tint(cv, hole & (cv.YY > bottom - (bottom - top) * 0.3), C("3a1a10"))
    tint(cv, hole & ell(cv, cx, bottom, w * 0.45, 4), C("7a2c12"))
    tint(cv, hole & ell(cv, cx, bottom, w * 0.2, 2), C("e08a3a"))
    fl = polym(cv, [(cx + 1, top), (cx + w + 1, bottom + 1), (cx + w * 0.55, bottom + 1), (cx + w * 0.25, top + (bottom - top) * 0.45)]) & m
    paint(cv, fl, flap, 3, sep=False)
    tint(cv, fl & (cv.XX < cx + w * 0.38), flap[4])
    ty = top + (bottom - top) * 0.5
    hline(cv, cx + w * 0.3, cx + w * 0.75, ty, D.CLOTH[1])


def stakes(cv, x0, x1, y_rope):
    for side in (-1, 1):
        xx = (x0 if side < 0 else x1) + side * 10
        vline(cv, xx, GROUND - 6, GROUND, D.WOOD[1])
        px(cv, xx, GROUND - 7, D.WOOD[3])
        ex, ey = (x0 if side < 0 else x1) - side * 2, y_rope
        n = int(max(abs(ex - xx), abs(ey - GROUND + 6)))
        for k in range(n):
            q = k / n
            px(cv, xx + (ex - xx) * q, GROUND - 6 + (ey - GROUND + 6) * q, C("c8b48a"))


def war_banner(cv, x, top, side, mat=D.RED):
    vline(cv, x, top, GROUND, D.WOOD[1])
    vline(cv, x + 1, top, GROUND, D.WOOD[2])
    px(cv, x, top - 1, D.BONE[3])
    f = rect(cv, x + (2 if side > 0 else -13), top + 3, x + (14 if side > 0 else -1), top + 24)
    f |= polym(cv, [(x + (2 if side > 0 else -13), top + 24), (x + (8 if side > 0 else -7), top + 30), (x + (14 if side > 0 else -1), top + 24)])
    paint(cv, f, mat, 2)
    cx = x + (8 if side > 0 else -7)
    tint(cv, ell(cv, cx, top + 13, 4, 3), D.BONE[3])
    tint(cv, ell(cv, cx, top + 13, 1.4, 1.6), D.DARKWOOD[0])


def goblin_tent(kind, seed):
    cv = Canvas(W, H, GROUND)
    if kind == "cone":
        R, ay, by, ry = 46, GROUND - 124, GROUND - 7, 7
        x0, x1, depth = CX - R, CX + R, 44
        ground_shadow(cv, x0 - 6, x1 + 6)
        for dx in (-9, -2, 6):
            tube(cv, [(CX + dx * (1 - q), ay + 14 - 26 * q) for q in np.linspace(0, 1, 12)][::-1], 2, 2, D.WOOD.r, D.WOOD.out)
        m = cone_mask(cv, CX, ay, by, R, ry)
        separate(cv, m, HIDES[1][0])
        hide_cone(cv, m, CX, ay, by, R, ry, seed, gores=7, bands=(0.42,))
        tent_door(cv, m, CX, GROUND, GROUND - 46, 15)
        skull(cv, CX, GROUND - 56, 1.0)
        stakes(cv, x0, x1, GROUND - 30)
    elif kind == "ridge":
        h, run, hw = 66, 36, 52
        x0, x1, depth = CX - hw, CX + hw, 48
        ground_shadow(cv, x0 - 6, x1 + 6)
        apex = GROUND - h
        main, other = HIDES[seed % 3], HIDES[(seed + 1) % 3]
        for side in (-1, 1):
            ex = CX + side * hw
            sl = polym(cv, [(ex, GROUND), (CX, apex), (CX, apex - run), (ex, GROUND - run)])
            s = np.abs(cv.XX - CX) / hw
            v = (apex + (GROUND - apex) * s) - cv.YY
            bandi = np.floor(v / 12).astype(int)
            tone = np.where(side < 0, 3, 1) + np.where(s < 0.25, (0 if side < 0 else 1), 0)
            tone = np.where((side < 0) & (s > 0.55) & (s < 0.7), 4, tone)
            for k in range(4):
                mat = main if k % 2 == 0 else other
                cv.shaded(sl & (bandi == k), tone, mat.r, mat.out)
            tint(cv, sl & ((v % 12) < 1), main[0])
            fur = sl & (cv.YY > (GROUND - run) + (np.abs(cv.XX - ex) / hw) * 0 - 1) & (np.abs(cv.XX - ex) < 4)
            cv.shaded(fur, np.full(cv.XX.shape, 3 if side < 0 else 2), FURM.r, FURM.out)
        # The ridge pole, out at both ends.
        tube(cv, [(CX, apex - run - 6 + q) for q in range(run + 10)], 3, 3, D.WOOD.r, D.WOOD.out)
        gm = polym(cv, [(CX - hw, GROUND), (CX, apex), (CX + hw, GROUND)])
        separate(cv, gm, main[0])
        u = (cv.XX - CX) / hw
        cv.shaded(gm, side_tone(u * 1.4), main.r, main.out)
        band = gm & (np.abs(cv.YY - (apex + h * 0.4) - 2 * np.sign(np.sin(cv.XX * 0.6))) < 2)
        tint(cv, band, WAR[2])
        edge = gm & (np.abs(np.abs(cv.XX - CX) - (cv.YY - apex) * hw / h) < 3)
        cv.shaded(edge, np.where(cv.XX < CX, 3, 2), FURM.r, FURM.out)
        tent_door(cv, gm, CX, GROUND, GROUND - 42, 14, flap=other)
        skull(cv, CX, apex + 10, 0.9)
        stakes(cv, x0, x1, GROUND - 20)
    elif kind == "lean":
        x0, x1, depth = CX - 50, CX + 50, 40
        ground_shadow(cv, x0 - 6, x1 + 10)
        front, back = GROUND - 40, GROUND - 74
        # Inside: the back wall, the floor, a bedroll and a pot.
        inner = rect(cv, x0 + 3, back + 6, x1 - 3, GROUND)
        separate(cv, inner, D.DARKWOOD[0])
        cv.fill(inner, HIDES[1][1], HIDES[1].out)
        tint(cv, inner & (cv.YY > GROUND - 22), D.SOIL[1])
        tint(cv, inner & (cv.YY > GROUND - 22) & (cv.YY < GROUND - 19), D.DARKWOOD[1])
        roll = ell(cv, CX - 18, GROUND - 12, 18, 6)
        paint(cv, roll, FURM, 2, sep=False)
        tint(cv, roll & (cv.YY < GROUND - 14), FURM[3])
        for x in (CX - 28, CX - 18, CX - 8):
            vline(cv, x, GROUND - 17, GROUND - 7, FURM[1])
        cylinder(cv, CX + 22, GROUND - 16, GROUND - 6, 6, 2, D.IRON, open_top=True)
        # The roof: hides over a frame, seen from above, low at the front.
        roofm = polym(cv, [(x0 - 4, front), (x0 + 2, back), (x1 + 6, back + 6), (x1 + 4, front + 4)])
        main, other = HIDES[seed % 3], HIDES[(seed + 2) % 3]
        bandi = np.floor((cv.XX - x0) / 17).astype(int)
        tone = np.where(cv.YY > front - 6, 2, 3)
        tone = np.where((cv.YY > back + 4) & (cv.YY < back + 8), 4, tone)
        separate(cv, roofm, main[0])
        for k in range(8):
            mat = main if k % 2 == 0 else other
            cv.shaded(roofm & (bandi == k), tone, mat.r, mat.out)
        tint(cv, roofm & (((cv.XX - x0) % 17) < 1), main[0])
        band = roofm & (np.abs(cv.YY - (back + 18)) < 2) & ((cv.XX // 4) % 2 == 0)
        tint(cv, band, WAR[2])
        fur = roofm & (cv.YY > front - 3 + (cv.XX - x0) * 4 / 100)
        cv.shaded(fur, np.full(cv.XX.shape, 2), FURM.r, FURM.out)
        for x in (x0 + 2, x1 - 4):
            beam(cv, x, front - 2, x + 4, GROUND, D.WOOD)
        tube(cv, [(x0 - 8 + q, front + 2 - q * 0.04) for q in range(116)], 3, 3, D.WOOD.r, D.WOOD.out)
        skull(cv, CX + 2, front + 6, 0.9, horns=True)
        # A ring of stones round the cold fire.
        for k in range(8):
            ang = k * math.tau / 8
            bump(cv, x1 + 12 + 8 * math.cos(ang), GROUND - 5 + 3 * math.sin(ang), 2.4, 2, D.STONE, sep=False)
        tint(cv, ell(cv, x1 + 12, GROUND - 5, 4, 1.4), C("4a4440"))
    elif kind == "yurt":
        R = 54
        wall_top, base = GROUND - 44, GROUND - 6
        x0, x1, depth = CX - R - 8, CX + R + 8, 56
        ground_shadow(cv, x0, x1)
        wallm = rect(cv, CX - R, wall_top, CX + R + 1, base) | (ell(cv, CX, base, R, 6) & (cv.YY >= base))
        separate(cv, wallm, HIDES[0][0])
        u = np.clip((cv.XX - CX) / R, -1, 1)
        a = np.arcsin(u)
        tone = side_tone(u)
        main, other = HIDES[(seed + 1) % 3], HIDES[seed % 3]
        pi_ = np.floor((a + math.pi / 2) / (math.pi / 6)).astype(int)
        for k in range(7):
            mat = main if k % 2 == 0 else other
            cv.shaded(wallm & (pi_ == k), tone, mat.r, mat.out)
        # Posts between the hides, ropes lashed round.
        fr = ((a + math.pi / 2) / (math.pi / 6)) % 1
        tint(cv, wallm & ((fr < 0.05) | (fr > 0.95)), D.WOOD[1])
        for y0 in (wall_top + 12, base - 10):
            ring = wallm & (np.abs(cv.YY - (y0 + 6 * np.sqrt(1 - u * u))) < 1.2)
            tint(cv, ring, C("c8b48a"))
            tint(cv, ring & (((cv.XX + cv.YY).astype(int) % 3) == 0), C("8a7650"))
        # Door: a wooden frame, a rolled flap above.
        df = rect(cv, CX - 13, GROUND - 40, CX + 14, GROUND)
        paint(cv, df, D.WOOD, 2)
        dh = rect(cv, CX - 10, GROUND - 34, CX + 11, GROUND)
        cv.rgba[dh] = D.DARKWOOD[0]
        tint(cv, dh & (cv.YY > GROUND - 8), C("3a1a10"))
        tint(cv, dh & ell(cv, CX, GROUND, 7, 3), C("7a2c12"))
        rollm = ell(cv, CX, GROUND - 38, 15, 4)
        paint(cv, rollm, other, 3)
        tint(cv, rollm & (cv.YY > GROUND - 37), other[2])
        # The roof: a low cone of hides, fur at the eave, a smoke ring on top.
        R2, ay = R + 10, wall_top - 52
        rm = cone_mask(cv, CX, ay, wall_top + 2, R2, 10) & (cv.YY >= ay + 9)
        rm |= ell(cv, CX, ay + 9, R2 * 9 / (wall_top + 2 - ay) + 1, 3)
        separate(cv, rm, HIDES[2][0])
        hide_cone(cv, rm, CX, ay, wall_top + 2, R2, 10, seed + 1, gores=9, bands=(0.62,))
        hole = ell(cv, CX, ay + 9, 8, 2.4)
        paint(cv, hole & rm, D.WOOD, 2, sep=False)
        tint(cv, ell(cv, CX, ay + 9, 6, 1.4), D.DARKWOOD[0])
        for dx in (-7, -3, 3, 7):
            tube(cv, [(CX + dx + dx * 0.25 * q, ay + 9 - q) for q in range(7)], 2, 2, D.WOOD.r, D.WOOD.out)
        skull(cv, CX, wall_top + 2, 1.0, horns=True)
        stakes(cv, x0, x1, wall_top + 4)
    else:
        R, ay, by, ry = 66, GROUND - 158, GROUND - 9, 9
        x0, x1, depth = CX - R, CX + R, 66
        ground_shadow(cv, x0 - 24, x1 + 24)
        for dx in (-12, -4, 5, 13):
            tube(cv, [(CX + dx * (1 - q), ay + 18 - 34 * q) for q in np.linspace(0, 1, 14)][::-1], 3, 2, D.WOOD.r, D.WOOD.out)
        vline(cv, CX + 1, ay - 40, ay - 6, D.WOOD[1])
        f = polym(cv, [(CX + 2, ay - 40), (CX + 20, ay - 35), (CX + 2, ay - 29)])
        paint(cv, f, D.GREEN, 3)
        m = cone_mask(cv, CX, ay, by, R, ry)
        separate(cv, m, HIDES[1][0])
        hide_cone(cv, m, CX, ay, by, R, ry, seed, gores=9, bands=(0.36, 0.7))
        tent_door(cv, m, CX, GROUND, GROUND - 64, 20)
        skull(cv, CX, GROUND - 76, 1.3, horns=True)
        # Great tusks either side of the door.
        for side in (-1, 1):
            path = [(CX + side * (30 - 8 * q - 6 * q * q), GROUND - 2 - 40 * q) for q in np.linspace(0, 1, 18)]
            tube(cv, path, 7, 2, D.BONE.r, D.BONE.out)
        war_banner(cv, x0 - 16, GROUND - 76, -1)
        war_banner(cv, x1 + 16, GROUND - 76, 1)
        stakes(cv, x0 + 4, x1 - 4, GROUND - 40)
    finish(cv)
    record(3, seed, x0, x1, depth, CX)
    return cv


GOBLIN = ["cone", "ridge", "lean", "yurt", "leader"]


# ================================================================== structures
# assets/sprites/structures.png (tools/generate_structures.py): 256 x 256,
# the same view and ground row as the houses. Each keeps the ground it
# covers and its door (scripts/world/structure_art.gd).

STRUCTURE_GROUND = {
    # left, width, depth rows, door (from the frame's middle)
    "stall": (-78, 156, 37, 0), "smithy": (-64, 150, 44, 36), "pavilion": (-74, 148, 51, 0),
    "watchtower": (-42, 84, 43, 0), "mausoleum": (-68, 135, 65, 0), "crypt": (-48, 130, 37, 0),
    "shrine": (-64, 127, 51, 0), "barn": (-94, 163, 78, 0),
}
STRIPE = mat3("f2e8d4", "d8ccb4", "aa9c84", out="5a4e3c")


def s_record(kind):
    import generate_structures as G
    left, width, rows, dr = STRUCTURE_GROUND[kind]
    G.FOOTPRINTS[kind] = (CX + left, CX + left + width, 2 * (rows - 2))
    G.DOORS[kind] = CX + dr


def gable_house(cv, x0, x1, wall_h, roof_mat, kind, seed, k=0.78, over=10, wall="stone", wallmat=HSTONE, run=None,
                fascia=TIMBER):
    """The shell shared by houses and structures: a front wall and gable,
    the roof from above. Returns the roof and the wall's top row."""
    ww = x1 - x0 + 1
    cx = (x0 + x1 + 1) / 2
    beam_y = GROUND - wall_h
    half = ww / 2 + over
    apex = beam_y - (ww / 2) * k
    run = run or min(int(ww * 0.8), int(apex) - 10)
    u = np.abs(cv.XX - cx)
    front = rect(cv, x0, beam_y, x1 + 1, GROUND)
    gab = (u <= ww / 2) & (cv.YY >= apex + u * k) & (cv.YY < beam_y)
    separate(cv, front | gab, wallmat[0])
    if wall == "stone":
        stone_courses(cv, front | gab, wallmat, seed)
    elif wall == "planks":
        planks(cv, front | gab, wallmat, seed, width=7)
    else:
        plaster(cv, front | gab, wallmat, seed)
    roof = Roof(cx, apex, half, k, run)
    draw_roof(cv, roof, roof_mat, kind, seed, fascia=fascia)
    eave_shadow(cv, roof, x0, x1)
    return roof, beam_y


def awning(cv, x0, x1, y0, y1, a, b, scallop=True):
    """A striped cloth awning seen from above and in front, scalloped hem."""
    m = polym(cv, [(x0 + 4, y0), (x1 - 4, y0), (x1, y1), (x0, y1)])
    separate(cv, m, a[0])
    w = 10
    stripe = (np.floor((cv.XX - x0) / w) % 2 == 0)
    cv.fill(m, a[2], a.out)
    tint(cv, m & stripe, b[3])
    tint(cv, m & ~stripe & (cv.XX < (x0 + x1) / 2), a[3])
    tint(cv, m & (cv.YY < y0 + 2), a[4])
    if scallop:
        for x in range(int(x0), int(x1), w):
            hem = ell(cv, x + w / 2, y1, w / 2, 3) & (cv.YY >= y1)
            cv.fill(hem, (b if (x - x0) // w % 2 == 0 else a)[2], a.out)


def stall():
    cv = Canvas(W, H, GROUND)
    x0, x1 = CX - 48, CX + 48
    ground_shadow(cv, x0 - 20, x1 + 20)
    for x in (x0 + 2, x1 - 6):
        beam(cv, x, GROUND - 98, x + 5, GROUND, OAK)
    counter = D.box(cv, x0 - 2, x1 + 2, GROUND - 40, 9, 31, OAK, seams=3)
    _ = counter
    r = rnd("stall")
    for k, x in enumerate(range(x0 + 4, x1 - 4, 9)):
        mm = [D.RED, D.GOLD, D.GREEN, D.PURPLE, D.CLAY][k % 5]
        for j in range(3):
            bump(cv, x + 4 + (j % 2) * 3, GROUND - 38 - j * 2, 3.4, 2.8, mm, sep=False)
    awning(cv, x0 - 14, x1 + 14, GROUND - 120, GROUND - 92, D.RED, STRIPE)
    sign = rect(cv, x1 + 8, GROUND - 82, x1 + 22, GROUND - 66)
    vline(cv, x1 + 10, GROUND - 92, GROUND - 82, IRON[1])
    vline(cv, x1 + 20, GROUND - 92, GROUND - 82, IRON[1])
    paint(cv, sign, D.PALEWOOD, 3)
    bump(cv, x1 + 15, GROUND - 74, 3, 3, D.RED, sep=False)
    for cx_, mat in ((x0 - 22, None), (x1 + 22, None)):
        _ = mat
    D.box(cv, x0 - 30, x0 - 12, GROUND - 16, 4, 12, D.WOOD, seams=1)
    D.box(cv, x0 - 26, x0 - 14, GROUND - 28, 3, 9, D.WOOD)
    cylinder(cv, x1 + 22, GROUND - 20, GROUND - 2, 8, 3, D.WOOD, hoops=(GROUND - 16, GROUND - 6))
    finish(cv)
    s_record("stall")
    return cv


def smithy():
    cv = Canvas(W, H, GROUND)
    x0, x1 = CX - 64, CX + 62
    ground_shadow(cv, x0, x1 + 22)
    roof_mat = ROOFS["slate"][0]
    roof, beam_y = gable_house(cv, x0, x1, 62, roof_mat, "slate", 41, k=0.55, run=48)
    # Open on the left: the forge's glow inside, the hearth, bellows.
    hole = rect(cv, x0 + 8, beam_y + 10, x0 + 84, GROUND - 4)
    cv.rgba[hole] = D.DARKSTONE[1]
    tint(cv, hole & (cv.YY > GROUND - 14), C("3e3430"))
    forge = rect(cv, x0 + 14, GROUND - 26, x0 + 50, GROUND - 4)
    paint(cv, forge, HSTONE, 2)
    tint(cv, rect(cv, x0 + 18, GROUND - 22, x0 + 46, GROUND - 14), C("6a1e0e"))
    tint(cv, rect(cv, x0 + 20, GROUND - 20, x0 + 44, GROUND - 16), C("e0682a"))
    tint(cv, rect(cv, x0 + 24, GROUND - 19, x0 + 40, GROUND - 17), C("ffc050"))
    D.anvil(cv) if False else None
    an = polym(cv, [(x0 + 56, GROUND - 22), (x0 + 78, GROUND - 22), (x0 + 76, GROUND - 17), (x0 + 60, GROUND - 17)])
    paint(cv, an, IRON, 3)
    paint(cv, rect(cv, x0 + 63, GROUND - 17, x0 + 72, GROUND - 4), D.WOOD, 2)
    for x in (x0 + 8, x0 + 82):
        beam(cv, x - 3, beam_y + 4, x + 2, GROUND, TIMBER)
    beam(cv, x0, beam_y + 4, x0 + 86, beam_y + 10, TIMBER)
    for k2, x in enumerate(range(x0 + 20, x0 + 78, 10)):
        vline(cv, x, beam_y + 10, beam_y + 22, IRON[1])
        paint(cv, rect(cv, x - 1, beam_y + 22, x + 2, beam_y + 26), IRON, 3, sep=False)
    dcx = door(cv, CX + 36, GROUND - 2, 22, 36, iron=True, open_door=True)
    window(cv, x1 - 22, GROUND - 40, 12, 12, lit=True)
    smoke = chimney(cv, int(CX + 20), int(roof.top + 40), 34, HSTONE, w=16, ember=True, seed=4)
    _ = smoke, dcx
    cylinder(cv, x1 + 14, GROUND - 22, GROUND - 2, 8, 3, D.WOOD, top_mat=D.WATER, hoops=(GROUND - 18, GROUND - 7))
    bargeboards(cv, roof, TIMBER)
    finish(cv)
    s_record("smithy")
    return cv


def pavilion():
    cv = Canvas(W, H, GROUND)
    r = 72
    ground_shadow(cv, CX - r, CX + r)
    body = rect(cv, CX - r + 6, GROUND - 60, CX + r - 6, GROUND) | ell(cv, CX, GROUND, r - 6, 8)
    separate(cv, body, D.RED[0])
    cv.fill(body, STRIPE[3], STRIPE.out)
    stripe = np.floor((cv.XX - CX + r) / 12) % 2 == 0
    tint(cv, body & stripe, D.RED[2])
    tint(cv, body & (cv.XX > CX + r * 0.45), STRIPE[2])
    tint(cv, body & stripe & (cv.XX > CX + r * 0.45), D.RED[1])
    tint(cv, body & stripe & (cv.XX < CX - r * 0.45), D.RED[3])
    cone = polym(cv, [(CX - r, GROUND - 58), (CX - 4, GROUND - 138), (CX + 4, GROUND - 138), (CX + r, GROUND - 58)]) | \
        ell(cv, CX, GROUND - 58, r, 10)
    separate(cv, cone, D.RED[0])
    cv.fill(cone, STRIPE[3], STRIPE.out)
    ang = np.arctan2(cv.XX - CX, (cv.YY - (GROUND - 140)))
    seg = np.floor(ang / 0.16) % 2 == 0
    tint(cv, cone & seg, D.RED[2])
    tint(cv, cone & (cv.XX > CX + 20), STRIPE[2])
    tint(cv, cone & seg & (cv.XX > CX + 20), D.RED[1])
    for x in range(CX - r + 4, CX + r - 4, 12):
        hem = ell(cv, x + 6, GROUND - 52, 6, 4) & (cv.YY > GROUND - 52)
        cv.fill(hem, D.GOLD[3] if (x // 12) % 2 else D.BLUE[2], D.GOLD.out)
    door_m = polym(cv, [(CX - 14, GROUND), (CX - 14, GROUND - 30), (CX, GROUND - 42), (CX + 14, GROUND - 30), (CX + 14, GROUND)])
    cv.rgba[door_m] = D.DARKWOOD[0]
    tint(cv, door_m & (cv.YY > GROUND - 5), C("6a4a2a"))
    paint(cv, rect(cv, CX - 18, GROUND - 52, CX + 18, GROUND - 44), D.BLUE, 2)
    for x in range(CX - 14, CX + 16, 7):
        bump(cv, x, GROUND - 48, 1.6, 1.6, D.GOLD, sep=False)
    vline(cv, CX, GROUND - 158, GROUND - 136, IRON[2])
    f = polym(cv, [(CX + 1, GROUND - 158), (CX + 22, GROUND - 153), (CX + 1, GROUND - 147)])
    paint(cv, f, D.RED, 3)
    bump(cv, CX, GROUND - 138, 3, 3, D.GOLD)
    for side in (-1, 1):
        for t in range(18):
            px(cv, CX + side * (r - 2 + t * 0.6), GROUND - 56 + t * 3.0, D.CLOTH[1])
    finish(cv)
    s_record("pavilion")
    return cv


def round_stone(cv, m, cx, r, mat, seed, ry=8, h=8, cols=9):
    """Stone courses wrapped round a tower: the blocks narrow toward its
    sides, the courses curve like rings seen from above, each block lit
    by where it faces (left lit, right in shade) and one of two tones."""
    u = np.clip((cv.XX - cx) / r, -1, 1)
    a = np.arcsin(u)
    yy = cv.YY - ry * np.sqrt(1 - u * u)
    row = np.floor(yy / h).astype(int)
    col = (a + math.pi / 2) / (math.pi / cols) + (row % 2) * 0.5
    ci = np.floor(col).astype(int)
    tone = side_tone(u)
    tone = np.where(tone == 4, 3, tone)
    hsh = ((row * 73856093) ^ (ci * 19349663) ^ (seed * 83492791)) % 1000
    tone = np.where(hsh < 300, tone + 1, np.where(hsh > 850, tone - 1, tone))
    lip = (yy % h) < 1.6
    tone = np.where(lip & (u < 0.4), tone + 1, tone)
    tone = np.clip(tone, 1, 4)
    cv.shaded(m, tone, mat.r, mat.out)
    joint = ((yy % h) < 0.8) | ((col % 1) < 0.07 / max(0.25, 1))
    tint(cv, m & joint, mat[1])
    tint(cv, m & joint & (u > 0.55), mat[0])


def watchtower():
    cv = Canvas(W, H, GROUND)
    r = 34
    ground_shadow(cv, CX - r - 12, CX + r + 20)
    top = GROUND - 150
    body = rect(cv, CX - r, top, CX + r + 1, GROUND - 8) | ell(cv, CX, GROUND - 8, r, 8)
    # The broken top: a jagged line of stones across it.
    xs = [CX - r, CX - 26, CX - 18, CX - 12, CX - 6, CX, CX + 6, CX + 12, CX + 20, CX + 28, CX + r]
    ys = [top, top - 2, top + 3, top - 4, top + 6, top + 14, top + 12, top + 24, top + 30, top + 42, top + 44]
    jag = np.interp(cv.XX[0], xs, ys)
    step = ((cv.XX[0] // 5) % 2) * 3
    jag = jag + step
    body &= cv.YY >= jag[None, :]
    separate(cv, body, HSTONE[0])
    round_stone(cv, body, CX, r, HSTONE, 77, ry=8)
    # Through the break: the wall's broken top lit from above, the far
    # inside wall in shade.
    rim = body & (cv.YY < jag[None, :] + 3)
    tint(cv, rim, HSTONE[4])
    inner = ell(cv, CX, top + 12, r - 7, 9) & (cv.YY >= jag[None, :] + 3)
    tint(cv, inner & body, D.DARKSTONE[1])
    tint(cv, inner & body & (cv.YY > top + 14), D.DARKSTONE[0])
    for y in range(top + 6, top + 22, 5):
        tint(cv, inner & body & (np.abs(cv.YY - y) < 0.6), D.DARKSTONE[2])
    # A plinth round its foot.
    plinth = (rect(cv, CX - r - 2, GROUND - 20, CX + r + 3, GROUND - 6) | ell(cv, CX, GROUND - 6, r + 2, 8)) & ~(cv.YY < GROUND - 20)
    separate(cv, plinth, HSTONE[0])
    round_stone(cv, plinth, CX, r + 2, HSTONE, 78, ry=8, h=7, cols=11)
    tint(cv, plinth & (np.abs(cv.YY - (GROUND - 20 + 8 * np.sqrt(np.clip(1 - ((cv.XX - CX) / (r + 2)) ** 2, 0, 1)))) < 1), HSTONE[4])
    # Door, slit windows, a crack, moss.
    door_m = (rect(cv, CX - 10, GROUND - 32, CX + 10, GROUND + 1) | ell(cv, CX, GROUND - 32, 10, 10))
    surround = (rect(cv, CX - 13, GROUND - 32, CX + 13, GROUND + 1) | ell(cv, CX, GROUND - 32, 13, 13)) & ~door_m
    paint(cv, surround, HSTONE, 3)
    tint(cv, surround & (cv.XX > CX + 6), HSTONE[2])
    cv.rgba[door_m] = D.DARKSTONE[0]
    for y in range(GROUND - 26, GROUND, 6):
        hline(cv, CX - 6, CX + 6, y, D.WOOD[2])
        px(cv, CX + 6, y, D.WOOD[1])
    for wy, wx in ((top + 52, CX - 6), (top + 92, CX + 8)):
        window(cv, wx, wy, 7, 14, frame=HSTONE, arched=True, sill=False, panes=False, glass=mat3("3a3640", "2e2a34", "1e1c24"))
    crack(cv, [(CX + 14, top + 40), (CX + 18, top + 56), (CX + 15, top + 70), (CX + 20, top + 84)], mat=HSTONE)
    vines(cv, CX - r + 4, CX - 6, top + 30, GROUND - 6, 5, 3)
    for x, y in ((CX + 20, top + 36), (CX - 28, top + 6), (CX + 24, GROUND - 22)):
        moss_on(cv, x, y, 3)
    # Fallen stones at its foot.
    for x, y, w in ((CX - r - 10, GROUND - 3, 6), (CX + r + 8, GROUND - 4, 6), (CX + r + 18, GROUND - 2, 5)):
        D.box(cv, x - w, x + w, y - 6, 3, 4, HSTONE)
    finish(cv)
    s_record("watchtower")
    return cv


def mausoleum():
    cv = Canvas(W, H, GROUND)
    x0, x1 = CX - 52, CX + 52
    ground_shadow(cv, x0 - 16, x1 + 16)
    stone = mat3("c8c2b4", "a49e90", "767064", out="3e3a32")
    D.box(cv, x0 - 16, x1 + 16, GROUND - 12, 4, 8, stone, seams=1)
    body = rect(cv, x0, GROUND - 74, x1 + 1, GROUND - 12)
    separate(cv, body, stone[0])
    stone_courses(cv, body, stone, 51, rows=(9, 8), sizes=(16, 26))
    # The roof of stone slabs, and under its front edge a pediment that
    # fills right up to it.
    k, half = 0.5, 62
    apex = GROUND - 110
    roof = Roof(CX, apex, half, k, 34)
    draw_roof(cv, roof, stone, "slate", 3, fascia=stone)
    u = np.abs(cv.XX - CX)
    ped = (u <= half - 2) & (cv.YY >= apex + u * k) & (cv.YY < GROUND - 72)
    separate(cv, ped, stone[0])
    cv.fill(ped, stone[3], stone.out)
    edge = ped & (cv.YY < apex + u * k + 3)
    tint(cv, edge, stone[4])
    tymp = (u <= half - 14) & (cv.YY >= apex + 7 + u * k) & (cv.YY < GROUND - 79)
    tint(cv, tymp, stone[2])
    tint(cv, tymp & (cv.YY < apex + 9 + u * k), stone[1])
    bump(cv, CX, GROUND - 88, 5, 5, stone)
    tint(cv, ell(cv, CX, GROUND - 88, 2, 2), stone[1])
    for side in (-1, 1):
        leaf = ell(cv, CX + side * 14, GROUND - 85, 6, 2)
        tint(cv, leaf, stone[3])
        tint(cv, leaf & (cv.YY > GROUND - 85), stone[1])
    # The entablature, then columns across the front.
    paint(cv, rect(cv, x0 - 8, GROUND - 79, x1 + 9, GROUND - 72), stone, 4)
    hline(cv, x0 - 8, x1 + 9, GROUND - 76, stone[2])
    hline(cv, x0 - 8, x1 + 9, GROUND - 72, stone[1])
    for x in range(x0 - 6, x1 + 8, 6):
        px(cv, x, GROUND - 74, stone[2])
    for x in (x0 + 6, x0 + 26, x1 - 32, x1 - 12):
        cylinder(cv, x + 3, GROUND - 70, GROUND - 16, 4, 1.4, stone)
        for y in range(GROUND - 66, GROUND - 18, 4):
            px(cv, x + 3, y, stone[2])
        paint(cv, rect(cv, x - 2, GROUND - 72, x + 9, GROUND - 68), stone, 3)
        paint(cv, rect(cv, x - 2, GROUND - 17, x + 9, GROUND - 12), stone, 3)
    d = rect(cv, CX - 14, GROUND - 58, CX + 15, GROUND - 12) | ell(cv, CX, GROUND - 58, 14, 10)
    paint(cv, d, stone, 1)
    gate = rect(cv, CX - 11, GROUND - 56, CX + 12, GROUND - 12) | ell(cv, CX, GROUND - 56, 11, 8)
    cv.rgba[gate] = D.DARKSTONE[0]
    for x in range(CX - 10, CX + 11, 4):
        tint(cv, gate & rect(cv, x, 0, x + 1, 256), IRON[2])
    tint(cv, gate & (np.abs(cv.YY - (GROUND - 36)) < 1), IRON[2])
    for x in (x0 - 10, x1 + 10):
        cylinder(cv, x, GROUND - 26, GROUND - 14, 5, 2, stone, open_top=True)
        bump(cv, x, GROUND - 27, 4, 2, D.GREEN, sep=False)
    for x, y in ((x0 + 4, GROUND - 14), (x1 - 8, GROUND - 60), (CX + 30, apex - 14)):
        moss_on(cv, x, y, 2)
    finish(cv)
    s_record("mausoleum")
    return cv


def crypt():
    cv = Canvas(W, H, GROUND)
    stone = DWARF_STONES[1]
    dark = D.DARKSTONE
    x0, x1 = CX - 40, CX + 40
    ground_shadow(cv, x0 - 16, x1 + 40)
    # A low gabled stone house of the dead, its roof of heavy slabs.
    wall_h = 62
    top = GROUND - wall_h
    k = 0.5
    apex = top - 44 * k
    roof = Roof(CX, apex, 48, k, 30)
    draw_roof(cv, roof, stone, "slate", 13, fascia=stone)
    face = rect(cv, x0, top, x1 + 1, GROUND)
    u = np.abs(cv.XX - CX)
    gab = (u <= 40) & (cv.YY >= apex + u * k + 2) & (cv.YY < top)
    separate(cv, face | gab, stone[0])
    stone_courses(cv, face | gab, stone, 71, rows=(9, 8), sizes=(12, 20))
    # Corner buttresses with stone urns on top.
    for bx in (x0 - 8, x1 - 2):
        D.box(cv, bx, bx + 10, top + 6, 4, wall_h - 10, stone, seams=4)
        cylinder(cv, bx + 5, top - 4, top + 6, 4, 1.6, stone, open_top=True)
    # A moulded cornice and the pediment's edge.
    paint(cv, rect(cv, x0 - 2, top - 2, x1 + 3, top + 3), stone, 4)
    hline(cv, x0 - 2, x1 + 3, top + 3, stone[1])
    edge = (np.abs(cv.YY - (apex + u * k)) < 2.5) & (u <= 44)
    paint(cv, edge, stone, 4, sep=False)
    # Pointed doorway, steps going down into the dark.
    door = polym(cv, [(CX - 16, GROUND), (CX - 16, GROUND - 30), (CX - 10, GROUND - 42), (CX, GROUND - 50),
                      (CX + 10, GROUND - 42), (CX + 16, GROUND - 30), (CX + 16, GROUND)])
    surround = polym(cv, [(CX - 21, GROUND), (CX - 21, GROUND - 31), (CX - 13, GROUND - 46), (CX, GROUND - 56),
                          (CX + 13, GROUND - 46), (CX + 21, GROUND - 31), (CX + 21, GROUND)])
    paint(cv, surround & ~door, stone, 3)
    tint(cv, surround & ~door & (cv.XX > CX + 8), stone[2])
    cv.rgba[door] = dark[0]
    for s_ in range(5):
        y = GROUND - 4 - s_ * 5
        w = 15 - s_ * 2
        tint(cv, door & rect(cv, CX - w, y, CX + w + 1, y + 2), dark[2 - min(s_, 2) // 2])
    # The iron gate, one leaf shut, one swung open.
    for x in range(CX - 15, CX, 4):
        tint(cv, door & rect(cv, x, 0, x + 1, 256), IRON[2])
    tint(cv, door & (cv.XX < CX) & (np.abs(cv.YY - (GROUND - 22)) < 1), IRON[2])
    for i in range(4):
        x = CX + 20 + i * 3
        vline(cv, x, GROUND - 32 + i, GROUND - 2 + i // 2, IRON[2])
    for y in (GROUND - 30, GROUND - 18, GROUND - 6):
        hline(cv, CX + 19, CX + 30, y, IRON[1])
    # A carved skull for a keystone.
    skull(cv, CX, GROUND - 60, 1.1)
    # Moss on the slabs and the stones.
    for x, y in ((CX - 30, top - 6), (CX + 18, apex - 10), (x0 + 2, GROUND - 8), (x1 - 6, top + 12)):
        moss_on(cv, x, y, 3)
    # Grave markers: a leaning slab with a cross, a little round headstone.
    slab = polym(cv, [(x1 + 18, GROUND), (x1 + 22, GROUND - 40), (x1 + 38, GROUND - 38), (x1 + 36, GROUND)])
    paint(cv, slab, stone, 2)
    tint(cv, slab & (cv.XX < x1 + 23), stone[3])
    vline(cv, x1 + 29, GROUND - 32, GROUND - 16, stone[1])
    hline(cv, x1 + 25, x1 + 33, GROUND - 27, stone[1])
    hs = rect(cv, x0 - 26, GROUND - 16, x0 - 14, GROUND) | ell(cv, x0 - 20, GROUND - 16, 6, 6)
    paint(cv, hs, stone, 2)
    tint(cv, hs & (cv.XX < x0 - 22), stone[3])
    moss_on(cv, x0 - 20, GROUND - 2, 2)
    finish(cv)
    s_record("crypt")
    return cv


def shrine():
    cv = Canvas(W, H, GROUND)
    x0, x1 = CX - 54, CX + 54
    ground_shadow(cv, x0 - 10, x1 + 10)
    stone = mat3("e0dacc", "bcb4a2", "8a8272", out="4a4438")
    lacq = D.RED
    green = mat3("7ab08c", "4a8a66", "2c5e46", out="14301e")
    # The platform and its step.
    D.box(cv, x0 - 10, x1 + 10, GROUND - 20, 7, 13, stone, seams=1)
    D.box(cv, CX - 22, CX + 22, GROUND - 7, 3, 4, stone)
    floor = GROUND - 20
    # Back posts and a lattice screen between them.
    screen = rect(cv, x0 + 8, GROUND - 92, x1 - 8, floor)
    separate(cv, screen, D.DARKWOOD[0])
    cv.fill(screen, D.DARKWOOD[1], D.DARKWOOD.out)
    lat = screen & ((((cv.XX + cv.YY) % 8) == 0) | (((cv.XX - cv.YY) % 8) == 0))
    tint(cv, lat, lacq[1])
    for x in (x0 + 6, x1 - 12):
        beam(cv, x, GROUND - 94, x + 6, floor, mat3("9a3428", "6e2018", "4a140e"))
    # The saint: a hooded figure in robes on a pedestal, a halo behind.
    halo = ell(cv, CX, GROUND - 78, 13, 13) & ~ell(cv, CX, GROUND - 78, 10, 10)
    paint(cv, halo, D.GOLD, 3)
    D.box(cv, CX - 13, CX + 13, GROUND - 40, 3, 18, stone, seams=1)
    robe = polym(cv, [(CX - 14, GROUND - 40), (CX - 9, GROUND - 70), (CX + 9, GROUND - 70), (CX + 14, GROUND - 40)])
    separate(cv, robe, stone[0])
    u = (cv.XX - CX) / 14
    cv.shaded(robe, side_tone(u), stone.r, stone.out)
    for dx in (-5, 0, 5):
        for y in range(GROUND - 62, GROUND - 41, 1):
            if (y + dx) % 5:
                px(cv, CX + dx + (y - (GROUND - 62)) * dx * 0.02, y, stone[1])
    hood = ell(cv, CX, GROUND - 76, 8, 9)
    paint(cv, hood, stone, 3)
    tint(cv, hood & (cv.XX > CX + 2), stone[2])
    tint(cv, ell(cv, CX, GROUND - 74, 4.4, 5), stone[1])
    tint(cv, ell(cv, CX - 0.5, GROUND - 73, 3, 4), stone[2])
    for side in (-1, 1):
        hands = ell(cv, CX + side * 3, GROUND - 56, 3.4, 2.6)
        paint(cv, hands, stone, 4, sep=False)
    # Offerings: a bowl, candles, flowers.
    cylinder(cv, CX, GROUND - 26, GROUND - 22, 5, 1.6, D.CLAY, open_top=True)
    for x in (CX - 18, CX + 18):
        cylinder(cv, x, GROUND - 28, GROUND - 20, 2, 1, D.WAX)
        px(cv, x, GROUND - 30, D.GLOW[4])
        px(cv, x, GROUND - 29, D.GLOW[3])
    for x, c in ((CX - 28, D.PURPLE), (CX + 28, D.RED)):
        for k in range(3):
            bump(cv, x + (k - 1) * 3, GROUND - 24 - (k % 2) * 2, 1.8, 1.8, c, sep=False)
    # Front posts, a beam with lanterns.
    for x in (x0, x1 - 7):
        beam(cv, x, GROUND - 96, x + 8, floor, lacq)
        paint(cv, rect(cv, x - 2, floor - 5, x + 10, floor), stone, 3)
    paint(cv, rect(cv, x0 - 6, GROUND - 100, x1 + 6, GROUND - 93), lacq, 3)
    hline(cv, x0 - 6, x1 + 6, GROUND - 93, lacq[1])
    for x in (x0 + 18, x1 - 18):
        lantern(cv, x, GROUND - 88, chain=4)
    # A hipped roof of green tiles, its eaves turned up at the corners.
    ye, yr = GROUND - 100, GROUND - 140
    ex0, ex1, rx = x0 - 14, x1 + 14, 26
    front = polym(cv, [(ex0, ye), (CX - rx, yr), (CX + rx, yr), (ex1, ye)])
    for side in (-1, 1):
        ex = ex0 if side < 0 else ex1
        front |= polym(cv, [(ex, ye + 1), (ex + side * 10, ye - 9), (ex - side * 8, ye - 6)])
    separate(cv, front, green[0])
    t = np.clip((cv.YY - yr) / (ye - yr), 0, 1)
    half = rx + (ex1 - CX - rx) * t
    s = (cv.XX - CX) / np.maximum(half, 1)
    chan = np.floor((s + 1) * 9).astype(int)
    tone = np.where(chan % 2 == 0, 3, 2)
    tone = np.where(s > 0.55, tone - 1, tone)
    tone = np.where(s < -0.6, tone + 1, tone)
    cv.shaded(front, np.clip(tone, 1, 4), green.r, green.out)
    for y in range(yr + 6, ye, 7):
        tint(cv, front & (np.abs(cv.YY - y) < 0.6), green[1])
    ends = np.zeros(cv.XX.shape, bool)
    for x in range(ex0 + 2, ex1 - 1, 5):
        ends |= ell(cv, x, ye, 2.4, 2.2)
    paint(cv, ends & ~rect(cv, 0, 0, 256, ye - 2), green, 4, sep=False)
    ridge = rect(cv, CX - rx - 3, yr - 5, CX + rx + 4, yr + 1)
    paint(cv, ridge, green, 2)
    hline(cv, CX - rx - 3, CX + rx + 4, yr - 5, green[4])
    for x in (CX - rx - 4, CX + rx + 4):
        tube(cv, [(x, yr - 2), (x + (-4 if x < CX else 4), yr - 9)], 3, 2, D.GOLD.r, D.GOLD.out)
    bump(cv, CX, yr - 8, 4, 4, D.GOLD)
    vline(cv, CX, yr - 16, yr - 11, D.GOLD[2])
    finish(cv)
    s_record("shrine")
    return cv


def barn():
    cv = Canvas(W, H, GROUND)
    x0, x1 = CX - 70, CX + 68
    ground_shadow(cv, x0 - 24, x1)
    red = mat3("c0503e", "9a3428", "6a2018", out="3a100a")
    roof_mat = ROOFS["brown"][0]
    roof, beam_y = gable_house(cv, x0, x1, 70, roof_mat, "tile", 61, k=0.72, over=8, wall="planks", wallmat=red, run=50)
    # White trim, the big doors with their cross braces, a loft door.
    for x in (x0, x1 - 4):
        beam(cv, x, beam_y, x + 5, GROUND, D.CLOTH)
    dx0, dx1 = CX - 30, CX + 30
    dm = rect(cv, dx0, GROUND - 58, dx1, GROUND)
    paint(cv, dm, red, 3)
    for xa, xb in ((dx0, CX), (CX, dx1)):
        tint(cv, rect(cv, xa, GROUND - 58, xb, GROUND - 55), D.CLOTH[3])
        tint(cv, rect(cv, xa, GROUND - 3, xb, GROUND), D.CLOTH[3])
        tint(cv, rect(cv, xa, GROUND - 58, xa + 3, GROUND), D.CLOTH[3])
        for t in range(56):
            for d in range(3):
                px(cv, xa + 3 + t * (xb - xa - 6) / 56 + d, GROUND - 4 - t, D.CLOTH[3])
                px(cv, xb - 3 - t * (xb - xa - 6) / 56 + d - 2, GROUND - 4 - t, D.CLOTH[2])
    tint(cv, rect(cv, CX - 1, GROUND - 58, CX + 1, GROUND), D.CLOTH[2])
    loft = rect(cv, CX - 10, beam_y - 26, CX + 10, beam_y - 6)
    paint(cv, loft, D.CLOTH, 3)
    tint(cv, rect(cv, CX - 7, beam_y - 23, CX + 7, beam_y - 9), D.DARKWOOD[0])
    for k2 in range(3):
        bump(cv, CX - 3 + k2 * 3, beam_y - 11, 3, 2, D.STRAW, sep=False)
    bargeboards(cv, roof, D.CLOTH, 4)
    for x, y in ((x0 - 16, GROUND - 2), (x0 - 4, GROUND - 2), (x0 - 10, GROUND - 14)):
        D.box(cv, x - 8, x + 8, y - 12, 4, 8, D.STRAW)
        vline(cv, x - 3, y - 8, y, D.WOOD[3])
        vline(cv, x + 3, y - 8, y, D.WOOD[3])
    finish(cv)
    s_record("barn")
    return cv


STRUCTURES = {"stall": stall, "smithy": smithy, "pavilion": pavilion, "watchtower": watchtower,
              "mausoleum": mausoleum, "crypt": crypt, "shrine": shrine, "barn": barn}


# ================================================================== castle
# assets/sprites/castle.png: 512 x 384, the gate's middle on column 256 and
# the ground on row 376 (Prop.create_castle).

CSTONE = mat3("b4b0c0", "8e8a9e", "666278", out="34303e")
CROOF = mat3("6a86c0", "4a64a0", "2e4274", out="18223e")


def merlons(cv, x0, x1, top, mat, step=10, w=6, h=7):
    for x in range(int(x0), int(x1) - w + 1, step):
        m = rect(cv, x, top - h, x + w, top + 1)
        paint(cv, m, mat, 3)
        hline(cv, x, x + w, top - h, mat[4])
        vline(cv, x + w - 1, top - h, top, mat[1])


def wall_block(cv, x0, x1, top, bottom, mat, seed, walk=6):
    """A stretch of curtain wall: its face, the wall-walk seen from above,
    merlons along the front edge."""
    face = rect(cv, x0, top, x1, bottom)
    separate(cv, face, mat[0])
    stone_courses(cv, face, mat, seed, rows=(8, 7), sizes=(12, 22))
    walkm = rect(cv, x0, top - walk, x1, top)
    paint(cv, walkm, mat, 3, sep=False)
    hline(cv, x0, x1, top - walk, mat[1])
    merlons(cv, x0, x1, top, mat)


def castle_tower(cv, cx, r, base, height, seed, cone=56, flag=True):
    top = base - height
    body = rect(cv, cx - r, top, cx + r, base) | ell(cv, cx, base, r, r * 0.3)
    separate(cv, body, CSTONE[0])
    stone_courses(cv, body, CSTONE, seed, rows=(8, 7), sizes=(8, 14))
    u = (cv.XX - cx) / r
    tint(cv, body & (u > 0.5), CSTONE[1])
    tint(cv, body & (u < -0.6), CSTONE[3])
    # A corbelled ring under the roof.
    ring = rect(cv, cx - r - 3, top, cx + r + 3, top + 7)
    paint(cv, ring, CSTONE, 3)
    for x in range(int(cx - r - 2), int(cx + r + 3), 5):
        vline(cv, x, top + 4, top + 7, CSTONE[1])
    for wy in range(top + 22, base - 30, 36):
        window(cv, cx - 4, wy, 8, 12, frame=CSTONE, arched=True, sill=False, panes=False, lit=(wy // 36) % 2 == 0)
    cm = polym(cv, [(cx - r - 6, top + 1), (cx, top - cone), (cx + r + 6, top + 1)]) | ell(cv, cx, top + 1, r + 6, 4)
    separate(cv, cm, CROOF[0])
    uu = cv.XX - cx
    tone = np.where(uu < -r * 0.25, 3, np.where(uu < r * 0.3, 2, 1))
    rows = (np.floor((cv.YY - (top - cone)) / 6) % 2 == 0) & (np.abs(uu) > 1)
    tone = np.where(rows, np.maximum(tone - 1, 1), tone)
    cv.shaded(cm, tone, CROOF.r, CROOF.out)
    if flag:
        vline(cv, cx, top - cone - 16, top - cone, IRON[2])
        f = polym(cv, [(cx + 1, top - cone - 16), (cx + 16, top - cone - 12), (cx + 1, top - cone - 8)])
        paint(cv, f, D.RED, 3)
    else:
        bump(cv, cx, top - cone - 1, 2, 2, D.GOLD, sep=False)


PAVE = mat3("d2cab8", "b0a896", "867e70", out="4a443a")


def castle():
    cv = Canvas(512, 384, 376)
    G = 376
    m = ell(cv, 256, G, 196, 12) & (cv.rgba[..., 3] == 0)
    cv.rgba[m] = (0, 0, 0, 60)
    yard_top, yard_bot = 206, 322
    # The courtyard floor, paved, seen from above, the walls' shadow on it.
    yard = rect(cv, 124, yard_top, 389, yard_bot)
    separate(cv, yard, PAVE[0])
    stone_courses(cv, yard, PAVE, 5, rows=(7, 6), sizes=(9, 16), lip=False)
    tint(cv, yard & (cv.YY < yard_top + 8), PAVE[1])
    tint(cv, yard & (cv.XX < 134), PAVE[1])
    path = rect(cv, 240, 290, 273, yard_bot) & yard
    tint(cv, path, PAVE[3])
    tint(cv, path & ((cv.YY % 7) == 0), PAVE[2])
    # The far wall and its towers.
    wall_block(cv, 118, 394, 152, yard_top, CSTONE, 11)
    for cx in (118, 394):
        castle_tower(cv, cx, 22, yard_top + 4, 124, 3 + cx, cone=46)
    # The side walls: their wall-walks seen from above, merlons on the outside.
    for xa, xb, out_x in ((104, 124, 104), (389, 409, 403)):
        walk = rect(cv, xa, yard_top - 4, xb, yard_bot)
        separate(cv, walk, CSTONE[0])
        stone_courses(cv, walk, CSTONE, xa, rows=(6, 6), sizes=(8, 12), lip=False)
        tint(cv, walk & (cv.XX >= xb - 3), CSTONE[1] if xa < 200 else CSTONE[3])
        for y in range(yard_top, yard_bot - 4, 10):
            mm = rect(cv, out_x, y, out_x + 6, y + 6)
            paint(cv, mm, CSTONE, 4)
            hline(cv, out_x, out_x + 6, y + 6, CSTONE[1])
    # In the yard: a well, a cart, crates and hay by the walls.
    cylinder(cv, 166, 254, 270, 11, 4, CSTONE, top_mat=D.WATER)
    for x in (156, 174):
        vline(cv, x, 236, 258, D.WOOD[1])
        vline(cv, x + 1, 236, 258, D.WOOD[2])
    wr = polym(cv, [(150, 240), (165, 228), (180, 240)])
    paint(cv, wr, D.RED, 2)
    tint(cv, wr & (cv.XX < 165), D.RED[3])
    hline(cv, 157, 175, 244, D.WOOD[1])
    D.box(cv, 342, 360, 252, 4, 12, D.WOOD, seams=1)
    D.box(cv, 360, 374, 258, 3, 9, D.WOOD)
    D.box(cv, 140, 160, 296, 5, 10, D.STRAW, seams=0)
    cylinder(cv, 364, 290, 304, 6, 2.4, D.WOOD, hoops=(294, 300))
    # The keep, standing in the yard: two floors, a door up steps, a slate
    # roof and turrets at its front corners.
    kx0, kx1, kfoot = 200, 312, 292
    ktop = kfoot - 98
    kk = 0.56
    kapex = ktop - 56 * kk
    kroof = Roof(256, kapex, 64, kk, 40)
    draw_roof(cv, kroof, CROOF, "slate", 21, fascia=mat3("5a4a3e", "3e2e22", "261a12"))
    u = np.abs(cv.XX - 256)
    kface = rect(cv, kx0, ktop, kx1 + 1, kfoot)
    kgab = (u <= 56) & (cv.YY >= kapex + u * kk + 2) & (cv.YY < ktop)
    separate(cv, kface | kgab, CSTONE[0])
    stone_courses(cv, kface | kgab, CSTONE, 61)
    bargeboards(cv, kroof, mat3("5a4a3e", "3e2e22", "261a12"), 4)
    eave_shadow(cv, kroof, kx0, kx1)
    paint(cv, rect(cv, kx0 - 2, kfoot - 8, kx1 + 3, kfoot), CSTONE, 2)
    hline(cv, kx0 - 2, kx1 + 3, kfoot - 8, CSTONE[4])
    hline(cv, kx0, kx1, ktop + 44, CSTONE[4])
    for wx in (214, 250, 286):
        window(cv, wx, ktop + 14, 12, 20, frame=CSTONE, arched=True, lit=wx != 250, sill=False)
    for wx in (214, 286):
        window(cv, wx, ktop + 54, 12, 20, frame=CSTONE, arched=True, lit=wx == 214, sill=False)
    rose = ell(cv, 256, kapex + 22, 7, 7)
    paint(cv, rose, CSTONE, 2)
    tint(cv, ell(cv, 256, kapex + 22, 4.5, 4.5), WARMGLASS[3])
    door(cv, 256, kfoot, 20, 30, iron=True, round_top=True, step=CSTONE)
    chimney(cv, 292, int(kroof.top + 34), 24, CSTONE, w=12, seed=2)
    for cx in (kx0 - 1, kx1 + 2):
        castle_tower(cv, cx, 11, kfoot, 128, 7 + cx, cone=34, flag=False)
    # The front wall, lower, so the yard shows over it.
    wall_block(cv, 112, 400, yard_bot, G, CSTONE, 13)
    for wx in (164, 342):
        window(cv, wx, 340, 5, 14, frame=CSTONE, sill=False, panes=False, glass=mat3("3a3640", "2e2a34", "1e1c24"))
    # The gatehouse stands out in front of the wall.
    gx0, gx1, gtop = 214, 298, 300
    D.box(cv, gx0, gx1, gtop - 8, 8, 0, CSTONE, lip=True)
    gh = rect(cv, gx0, gtop, gx1 + 1, G)
    separate(cv, gh, CSTONE[0])
    stone_courses(cv, gh, CSTONE, 17, rows=(8, 7), sizes=(10, 18))
    tint(cv, gh & (cv.XX > gx1 - 4), CSTONE[1])
    merlons(cv, gx0, gx1 + 1, gtop - 8, CSTONE, step=10)
    arch = rect(cv, 234, 330, 279, G + 1) | ell(cv, 256, 330, 22, 22)
    paint(cv, arch, CSTONE, 4)
    gate = rect(cv, 239, 332, 274, G + 1) | ell(cv, 256, 332, 17, 17)
    cv.rgba[gate] = D.DARKSTONE[0]
    tint(cv, gate & (cv.YY > G - 8), PAVE[1])
    for x in range(241, 273, 5):
        tint(cv, gate & rect(cv, x, 0, x + 2, G - 14), IRON[2])
    for y in range(320, G - 14, 7):
        tint(cv, gate & rect(cv, 0, y, 512, y + 2), IRON[2])
    tint(cv, gate & (cv.YY >= G - 16) & (cv.YY < G - 14) & (cv.XX % 5 < 2), IRON[3])
    for x in (222, 280):
        ban = polym(cv, [(x, 304), (x + 11, 304), (x + 11, 336), (x + 5, 342), (x, 336)])
        paint(cv, ban, D.RED, 2)
        tint(cv, ban & (cv.XX < x + 3), D.RED[3])
        bump(cv, x + 5, 318, 2.6, 2.6, D.GOLD, sep=False)
    crest = polym(cv, [(248, 304), (264, 304), (264, 316), (256, 322), (248, 316)])
    paint(cv, crest, D.BLUE, 2)
    tint(cv, polym(cv, [(251, 307), (256, 305), (261, 307), (259, 312), (253, 312)]), D.GOLD[3])
    for cx in (gx0, gx1 + 1):
        castle_tower(cv, cx, 12, G, 80, 41 + cx, cone=28, flag=False)
    # The great corner towers.
    for cx in (112, 400):
        castle_tower(cv, cx, 30, G, 150, 31 + cx, cone=60)
    vines(cv, 146, 200, 340, G - 2, 4, 3)
    vines(cv, 318, 366, 340, G - 2, 8, 3)
    cv.outline()
    return cv


# ================================================================== ruins
# assets/sprites/ruins.png (tools/generate_ruins.py): pieces of the dead
# god in 160 x 144 cells, standing on row 136, centred. Pale warm
# limestone, moss in its cracks, a crimson vein here and there.

LIME = mat3("e6dcc4", "c4b89c", "948870", out="4e4636")
VEIN = mat3("e0607a", "b02a44", "6a1228", out="3a0a14")
MOSS = D.GREEN


def ruin_canvas():
    cv = Canvas(160, 144, 136)
    return cv


def ruin_shadow(cv, half):
    m = ell(cv, 80, 136, half, 5) & (cv.rgba[..., 3] == 0)
    cv.rgba[m] = (0, 0, 0, 60)


def crack(cv, pts, mat=LIME, vein=False):
    for a, b in zip(pts, pts[1:]):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
        for i in range(n):
            x = a[0] + (b[0] - a[0]) * i / max(n - 1, 1)
            y = a[1] + (b[1] - a[1]) * i / max(n - 1, 1)
            if cv.rgba[int(y), int(x), 3] > 200:
                px(cv, x, y, VEIN[2] if vein else mat[1])


def moss_on(cv, x, y, n=3, seed=0):
    r = rnd("moss", x, y, seed)
    for _ in range(n):
        bump(cv, x + r.uniform(-4, 4), y + r.uniform(-1, 2), r.uniform(2, 3.4), r.uniform(1.4, 2.2), MOSS, sep=False)


def colossus_face():
    cv = ruin_canvas()
    ruin_shadow(cv, 62)
    face = ell(cv, 80, 84, 48, 56) & (cv.YY <= 134)
    separate(cv, face, LIME[0])
    tone = np.clip(D.lit_tone(cv, 80, 84, 48, 56, 0.1), 1, 4) if hasattr(D, "lit_tone") else None
    from trees_own import lit_tone
    tone = np.clip(lit_tone(cv, 80, 84, 48, 56, 0.15), 1, 4)
    cv.shaded(face, tone, LIME.r, LIME.out)
    # Sunk in the earth: a lip of soil along its foot.
    soil = ell(cv, 80, 132, 58, 5) & (cv.YY >= 128)
    cv.fill(soil, D.SOIL[2], D.SOIL.out)
    tint(cv, soil & (cv.YY < 131), MOSS[2])
    # Brow, closed eyes, nose, lips: carved in shade.
    for side in (-1, 1):
        ex = 80 + side * 18
        brow = ell(cv, ex, 70, 12, 4) & (cv.YY < 70)
        tint(cv, brow, LIME[1])
        lid = ell(cv, ex, 78, 10, 3) & (cv.YY > 78)
        tint(cv, lid & ~ell(cv, ex, 77, 9, 3), LIME[1])
        hline(cv, ex - 8, ex + 8, 80, LIME[0])
    nose = polym(cv, [(78, 74), (74, 100), (86, 100), (82, 74)])
    tint(cv, nose & (cv.XX > 80), LIME[2])
    hline(cv, 74, 87, 101, LIME[1])
    hline(cv, 70, 91, 112, LIME[1])
    tint(cv, ell(cv, 80, 114, 9, 2) & (cv.YY > 113), LIME[2])
    # The broken circlet on the brow, the empty socket where the heart was.
    circ = ell(cv, 80, 44, 44, 18) & ~ell(cv, 80, 46, 44, 16) & (cv.YY < 48) & face
    tint(cv, circ, D.GOLD[2])
    tint(cv, circ & (cv.XX < 70), D.GOLD[3])
    sock = polym(cv, [(80, 46), (86, 53), (80, 60), (74, 53)])
    paint(cv, sock, VEIN, 1)
    tint(cv, polym(cv, [(80, 49), (83, 53), (80, 57), (77, 53)]), C("2a0610"))
    crack(cv, [(84, 58), (92, 70), (90, 84), (98, 96)], vein=True)
    crack(cv, [(50, 60), (56, 72), (52, 88)])
    for x, y in ((40, 100), (116, 96), (60, 126), (104, 124)):
        moss_on(cv, x, y)
    cv.outline()
    return cv.image()


def colossus_hand():
    cv = ruin_canvas()
    ruin_shadow(cv, 64)
    palm = ell(cv, 82, 112, 42, 20) & (cv.YY <= 134)
    from trees_own import lit_tone
    separate(cv, palm, LIME[0])
    cv.shaded(palm, np.clip(lit_tone(cv, 82, 112, 42, 20, 0.1), 1, 4), LIME.r, LIME.out)
    fingers = [((52, 104), (36, 90), 9), ((64, 96), (58, 54), 9), ((80, 94), (80, 44), 10), ((96, 96), (104, 56), 9)]
    for (a, b, w) in fingers:
        path = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, 30)]
        tube(cv, path, w, w - 1, LIME.r, LIME.out)
        for t in (0.4, 0.75):
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            hline(cv, x - w / 2 + 1, x + w / 2 - 1, y, LIME[1])
    # The snapped finger lying beside it.
    stub = [(112, 98), (116, 92)]
    tube(cv, [(112 + 4 * t, 98 - 6 * t) for t in np.linspace(0, 1, 8)], 9, 9, LIME.r, LIME.out)
    tint(cv, ell(cv, 116, 92, 3.4, 2.4), LIME[1])
    tube(cv, [(124 + 22 * t, 124 - 4 * t) for t in np.linspace(0, 1, 20)], 9, 8, LIME.r, LIME.out)
    tint(cv, ell(cv, 124, 124, 2.4, 3.4), LIME[1])
    _ = stub
    crack(cv, [(70, 106), (78, 116), (74, 126)], vein=True)
    for x, y in ((50, 124), (100, 126), (82, 100)):
        moss_on(cv, x, y)
    cv.outline()
    return cv.image()


def pier(cv, x0, x1, top, mat=LIME, seed=0):
    m = rect(cv, x0, top, x1, 136)
    separate(cv, m, mat[0])
    stone_courses(cv, m, mat, seed, rows=(9, 8), sizes=(x1 - x0 + 2, x1 - x0 + 3))
    tint(cv, m & (cv.XX >= x1 - 3), mat[1])
    tint(cv, m & (cv.XX < x0 + 2), mat[3])
    cap = rect(cv, x0 - 3, top - 5, x1 + 3, top)
    paint(cv, cap, mat, 3)
    hline(cv, x0 - 3, x1 + 3, top - 5, mat[4])
    base = rect(cv, x0 - 3, 128, x1 + 3, 136)
    paint(cv, base, mat, 2)


def broken_arch():
    cv = ruin_canvas()
    ruin_shadow(cv, 56)
    pier(cv, 36, 52, 44, seed=1)
    pier(cv, 108, 124, 52, seed=2)
    # The arch: voussoirs from the left pier, broken off past the crown.
    for k in range(9):
        a0 = math.radians(180 + k * 17)
        a1 = math.radians(180 + (k + 1) * 17 - 2)
        cx, cy, r0, r1 = 80, 44, 30, 42
        pts = [(cx + r0 * math.cos(a0), cy + r0 * math.sin(a0)), (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0)),
               (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1)), (cx + r0 * math.cos(a1), cy + r0 * math.sin(a1))]
        stone = polym(cv, pts)
        paint(cv, stone, LIME, 3 if k < 4 else 2)
    vines(cv, 50, 92, 14, 60, 3, 3)
    for x, y in ((44, 40), (116, 48)):
        moss_on(cv, x, y)
    cv.outline()
    return cv.image()


def arch_stumps():
    cv = ruin_canvas()
    ruin_shadow(cv, 50)
    pier(cv, 40, 56, 92, seed=3)
    pier(cv, 104, 118, 112, seed=4)
    for x, y in ((48, 88), (110, 108)):
        moss_on(cv, x, y)
    crack(cv, [(46, 96), (50, 110), (47, 124)])
    cv.outline()
    return cv.image()


def column_drum():
    cv = ruin_canvas()
    ruin_shadow(cv, 54)
    body = rect(cv, 34, 108, 120, 134)
    separate(cv, body, LIME[0])
    t = (cv.YY - 121) / 13
    tone = np.where(t < -0.5, 4, np.where(t < 0, 3, np.where(t < 0.6, 2, 1)))
    cv.shaded(body, tone, LIME.r, LIME.out)
    for y in range(110, 134, 5):
        tint(cv, body & (np.abs(cv.YY - y) < 0.6), LIME[1])
    end = ell(cv, 122, 121, 7, 13)
    paint(cv, end, LIME, 3)
    tint(cv, ell(cv, 122, 121, 4, 9), LIME[2])
    for x in range(126, 129):
        px(cv, x, 112, LIME[1])
    crack(cv, [(70, 110), (76, 122), (72, 132)], vein=True)
    moss_on(cv, 50, 132)
    moss_on(cv, 96, 108)
    cv.outline()
    return cv.image()


def fallen_stones():
    cv = ruin_canvas()
    ruin_shadow(cv, 40)
    for x, y, w, h in ((62, 124, 14, 10), (90, 126, 12, 9), (76, 112, 12, 9), (104, 132, 8, 5), (52, 132, 7, 4)):
        D.box(cv, x - w, x + w, y - h, 5, h * 2 - 5, LIME)
    moss_on(cv, 74, 108)
    moss_on(cv, 98, 120)
    cv.outline()
    return cv.image()


RUINS = [colossus_face, colossus_hand, broken_arch, arch_stumps, column_drum, fallen_stones]


# ================================================================== manor
# assets/sprites/manor.png: the House at Saint Lull's, 128 x 128.

def manor_art():
    cv = Canvas(128, 128, 124)
    m = ell(cv, 66, 124, 60, 5) & (cv.rgba[..., 3] == 0)
    cv.rgba[m] = (0, 0, 0, 60)
    white = mat3("f4f0e6", "dcd6c8", "b0a896", out="5e584a")
    slate = ROOFS["slate"][0]
    blue = mat3("6a84c0", "445e98", "2c3e6a", out="182440")
    # Chimneys at both ends, a wide hipped roof, the bell tower in the middle.
    for x in (12, 104):
        c = rect(cv, x, 22, x + 10, 46)
        paint(cv, c, D.CLAY, 2)
        tint(cv, rect(cv, x, 22, x + 3, 46), D.CLAY[3])
        paint(cv, rect(cv, x - 1, 20, x + 11, 24), D.CLAY, 3)
    roof = polym(cv, [(2, 64), (16, 36), (112, 36), (125, 64)])
    separate(cv, roof, slate[0])
    cv.fill(roof, slate[2], slate.out)
    tint(cv, roof & (cv.XX < 40), slate[3])
    for y in range(40, 64, 5):
        tint(cv, roof & (np.abs(cv.YY - y) < 0.6), slate[1])
    tint(cv, roof & (cv.YY > 61), TIMBER[2])
    for x in (30, 92):
        dm = rect(cv, x - 7, 44, x + 7, 58)
        paint(cv, dm, white, 3)
        window(cv, x - 4, 47, 8, 9, frame=white, sill=False, lit=True)
        dr = polym(cv, [(x - 9, 46), (x, 38), (x + 9, 46)])
        paint(cv, dr, slate, 3)
    body = rect(cv, 8, 62, 120, 118)
    separate(cv, body, white[0])
    plaster(cv, body, white, 5)
    for xq in (8, 114):
        for k, y in enumerate(range(112, 62, -7)):
            w = 6 if k % 2 else 8
            q = rect(cv, xq if xq < 60 else xq + 6 - w, y - 6, (xq if xq < 60 else xq + 6 - w) + w, y)
            paint(cv, q, HSTONE, 3)
    paint(cv, rect(cv, 6, 112, 122, 120), HSTONE, 2)
    hline(cv, 6, 122, 112, HSTONE[4])
    for wy in (68, 92):
        for wx in (18, 36, 82, 100):
            window(cv, wx, wy, 10, 13, frame=white, shutters=blue, lit=True, box=FLOWERS if wy == 92 else None)
    # The door under a little pediment, steps before it.
    door(cv, 64, 112, 14, 24, wood=D.RED, frame=white, round_top=True, step=HSTONE)
    ped = polym(cv, [(52, 86), (64, 78), (76, 86)])
    paint(cv, ped, white, 3)
    # The bell tower.
    tw = rect(cv, 52, 14, 76, 62)
    separate(cv, tw, white[0])
    cv.fill(tw, white[3], white.out)
    tint(cv, rect(cv, 72, 14, 76, 62), white[2])
    bell_hole = rect(cv, 57, 18, 71, 32) | ell(cv, 64, 18, 7, 5)
    cv.rgba[bell_hole] = D.DARKWOOD[0]
    bump(cv, 64, 26, 4, 4.4, D.GOLD)
    clock = ell(cv, 64, 44, 6, 6)
    paint(cv, clock, white, 4)
    vline(cv, 64, 40, 45, D.DARKWOOD[1])
    hline(cv, 64, 68, 44, D.DARKWOOD[1])
    cap = polym(cv, [(48, 15), (64, 3), (80, 15)])
    paint(cv, cap, slate, 3)
    tint(cv, cap & (cv.XX > 64), slate[2])
    vline(cv, 64, 1, 4, D.GOLD[3])
    vines(cv, 10, 30, 70, 110, 2, 2)
    cv.outline()
    return cv.image()


# ================================================================== small buildings
# The decor sheet's buildings (64 x 64, foot on row 61) and props.png's
# cave, portal and house: the same buildings drawn small.

def small_house(cv, x0, x1, wall_h, roof_mat, wallmat, seed, k=0.7, wall="plaster", door_w=8):
    ww = x1 - x0
    cx = (x0 + x1) / 2
    beam_y = 61 - wall_h
    half = ww / 2 + 3
    apex = beam_y - (ww / 2) * k
    run = min(int(ww * 0.6), int(apex) - 1)
    u = np.abs(cv.XX - cx)
    front = rect(cv, x0, beam_y, x1, 62)
    gab = (u <= ww / 2) & (cv.YY >= apex + u * k) & (cv.YY < beam_y)
    separate(cv, front | gab, wallmat[0])
    if wall == "stone":
        stone_courses(cv, front | gab, wallmat, seed, rows=(4, 3), sizes=(5, 9))
    elif wall == "planks":
        planks(cv, front | gab, wallmat, seed, width=4)
    else:
        cv.fill(front | gab, wallmat[3], wallmat.out)
    roof = Roof(cx, apex, half, k, run)
    m = roof.mask(cv)
    uu, vv = roof.coords(cv)
    west = cv.XX < cx
    tone = np.where(west, 3, 2)
    tone = np.where((uu % 4) > 2.8, tone - 1, tone)
    tone = np.where(vv > run - 2, 1, tone)
    separate(cv, m, roof_mat[0])
    cv.shaded(m, tone, roof_mat.r, roof_mat.out)
    fy = apex + u * k
    tint(cv, (u <= ww / 2) & (cv.YY >= fy) & (cv.YY < fy + 2) & (cv.rgba[..., 3] > 200) & ~m, wallmat[1])
    return roof, beam_y


def decor_farmhouse(cv):
    D.shadow(cv, 28)
    red = mat3("c0503e", "9a3428", "6a2018", out="3a100a")
    roof, beam_y = small_house(cv, 6, 58, 24, ROOFS["brown"][0], red, 1, wall="planks")
    dm = rect(cv, 22, 44, 42, 62)
    paint(cv, dm, red, 3)
    for xa, xb in ((22, 32), (32, 42)):
        for t in range(16):
            px(cv, xa + 1 + t * (xb - xa - 2) / 16, 60 - t, D.CLOTH[3])
            px(cv, xb - 2 - t * (xb - xa - 2) / 16, 60 - t, D.CLOTH[3])
    hline(cv, 22, 42, 44, D.CLOTH[3])
    loft = rect(cv, 28, beam_y - 10, 36, beam_y - 3)
    paint(cv, loft, D.CLOTH, 3)
    tint(cv, rect(cv, 30, beam_y - 8, 34, beam_y - 4), D.DARKWOOD[0])


def decor_manor(cv):
    D.shadow(cv, 30)
    white = mat3("f4f0e6", "dcd6c8", "b0a896", out="5e584a")
    roof, beam_y = small_house(cv, 2, 62, 26, ROOFS["slate"][0], white, 2, k=0.45)
    for wx in (8, 18, 41, 51):
        for wy in (40, 50):
            w = rect(cv, wx, wy, wx + 5, wy + 6)
            cv.rgba[w] = WARMGLASS[3]
            px(cv, wx, wy, WARMGLASS[4])
    door(cv, 32, 60, 6, 11, wood=D.RED, frame=white, round_top=True, step=None)
    tw = rect(cv, 27, 6, 37, 28)
    paint(cv, tw, white, 3)
    cap = polym(cv, [(25, 7), (32, 0), (39, 7)])
    paint(cv, cap, ROOFS["slate"][0], 3)
    bump(cv, 32, 13, 2, 2.4, D.GOLD, sep=False)


def decor_ruined_tower(cv):
    D.shadow(cv, 20)
    r = 15
    top = 14
    body = rect(cv, 32 - r, top, 32 + r, 61) | ell(cv, 32, 61, r, 3)
    jag = np.interp(cv.XX[0], [32 - r, 26, 31, 36, 42, 32 + r], [top, top + 2, top - 3, top + 9, top + 14, top + 20])
    body &= cv.YY >= jag[None, :]
    separate(cv, body, HSTONE[0])
    stone_courses(cv, body, HSTONE, 5, rows=(4, 3), sizes=(4, 8))
    tint(cv, body & (cv.XX > 40), HSTONE[1])
    d = rect(cv, 28, 50, 36, 62) | ell(cv, 32, 50, 4, 4)
    cv.rgba[d] = D.DARKSTONE[0]
    win = rect(cv, 30, 30, 34, 38)
    cv.rgba[win] = D.DARKSTONE[0]
    vines(cv, 18, 26, 30, 60, 1, 2)
    for x in (12, 52):
        bump(cv, x, 60, 3, 2, HSTONE, sep=False)


ROCK = mat3("a29eb0", "7a768e", "545066", out="2a2836")
RUNE_STONE = mat3("b4bccc", "8890a8", "5e6480", out="2c3044")
CRYSTAL = mat3("d8f6ff", "7ad0f4", "3484c4", out="18406a")


def lumps(cv, parts, mat, seed=0):
    """Rock made of a few boulders, each lit from the upper left, with
    a crack or two across them."""
    from trees_own import lit_tone
    whole = np.zeros(cv.XX.shape, bool)
    for cx, cy, rx, ry in parts:
        whole |= ell(cv, cx, cy, rx, ry)
    whole &= cv.YY <= 61
    separate(cv, whole, mat[0])
    for cx, cy, rx, ry in parts:
        mm = ell(cv, cx, cy, rx, ry) & (cv.YY <= 61)
        cv.shaded(mm, np.clip(lit_tone(cv, cx, cy, rx, ry, 0.25), 1, 4), mat.r, mat.out)
        # Each boulder's outline where it lies over the one behind.
        rim = mm & ~ell(cv, cx, cy, rx - 1, ry - 1) & (cv.YY > cy) & (cv.XX > cx - rx * 0.3)
        tint(cv, rim, mat[1])
    return whole


def art_cave(cv):
    """A crag of rock cut in flat faces, lit from the upper left, a cave
    mouth in its foot."""
    D.shadow(cv, 30)
    outline_pts = [(4, 61), (3, 53), (6, 46), (6, 39), (11, 32), (15, 24), (22, 18), (29, 13), (35, 13), (41, 16),
                   (46, 20), (51, 26), (55, 32), (57, 39), (60, 46), (61, 54), (60, 61)]
    whole = polym(cv, outline_pts)
    separate(cv, whole, ROCK[0])
    paint(cv, whole, ROCK, 2, sep=False)
    faces = [
        ([(11, 32), (15, 24), (22, 18), (29, 13), (28, 22), (21, 28)], 4),
        ([(29, 13), (35, 13), (41, 16), (46, 20), (39, 24), (28, 22)], 3),
        ([(6, 39), (11, 32), (21, 28), (19, 38), (8, 43)], 3),
        ([(3, 53), (6, 46), (6, 39), (8, 43), (19, 38), (20, 50), (13, 57), (4, 61)], 2),
        ([(21, 28), (28, 22), (39, 24), (43, 33), (19, 38)], 3),
        ([(39, 24), (46, 20), (51, 26), (55, 32), (57, 39), (46, 40), (43, 33)], 2),
        ([(46, 40), (57, 39), (60, 46), (61, 54), (60, 62), (47, 62), (44, 50)], 1),
        ([(13, 57), (20, 50), (24, 62), (4, 62), (4, 61)], 1),
    ]
    for pts, t in faces:
        paint(cv, polym(cv, pts) & whole, ROCK, t, sep=False)
    for pts, t in faces:
        for a, b in zip(pts, pts[1:]):
            crack(cv, [a, b], mat=ROCK)
    # Lit top edges, a few strata and cracks.
    for a, b in (((15, 24), (22, 18)), ((22, 18), (29, 13)), ((11, 32), (15, 24))):
        n = 12
        for i in range(n):
            x = a[0] + (b[0] - a[0]) * i / n
            y = a[1] + (b[1] - a[1]) * i / n
            px(cv, x, y + 1, ROCK[4])
    for x0, y, w in ((24, 30, 6), (48, 30, 4), (9, 48, 5), (52, 50, 5)):
        hline(cv, x0, x0 + w, y, ROCK[1])
    crack(cv, [(34, 16), (33, 20), (35, 23)], mat=ROCK)
    # The mouth: a dark rim, the deep dark inside, a few drips of rock.
    mouth = polym(cv, [(18, 62), (19, 52), (22, 44), (27, 39), (33, 38), (38, 40), (42, 46), (44, 53), (45, 62)])
    core = polym(cv, [(22, 62), (23, 53), (26, 46), (30, 43), (34, 42), (38, 45), (40, 52), (41, 62)])
    paint(cv, mouth, ROCK, 1, sep=False)
    cv.rgba[mouth & ~core & (cv.XX > 36)] = D.DARKSTONE[1]
    cv.rgba[core] = D.DARKSTONE[0]
    for x, y, h in ((28, 42, 3), (33, 41, 4), (37, 43, 3)):
        for k in range(h):
            px(cv, x, y + k, ROCK[2] if k < h - 1 else ROCK[3])
    # Moss tufts on the ledges, pebbles and grass at its foot.
    for x, y in ((19, 21), (24, 17), (43, 19), (9, 36)):
        for dx in range(-2, 3):
            px(cv, x + dx, y - (1 if abs(dx) < 2 else 0), D.GREEN[3] if dx < 1 else D.GREEN[2])
            px(cv, x + dx, y + 1 - (1 if abs(dx) < 2 else 0), D.GREEN[2])
    for x, y in ((10, 61), (50, 61), (56, 60)):
        bump(cv, x, y - 1, 2.4, 1.6, ROCK, sep=False)
    for x in (6, 15, 47, 58):
        for k in range(3):
            px(cv, x + k - 1, 61 - (k % 2) - 1, D.GREEN[3])


def art_portal(cv):
    D.shadow(cv, 24)
    cx, cy = 32, 31
    # The swirl: arms of light turning in toward a bright heart.
    inner = ell(cv, cx, cy, 14, 18)
    dx, dy = cv.XX - cx, (cv.YY - cy) * 14 / 18
    rr = np.sqrt(dx * dx + dy * dy)
    th = np.arctan2(dy, dx)
    arm = ((th + rr * 0.42) % (math.tau / 3)) / (math.tau / 3)
    tone = np.where(arm < 0.33, 1, np.where(arm < 0.66, 2, 3))
    tone = np.where(rr < 5, 4, tone)
    separate(cv, inner, D.PURPLE[0])
    cv.shaded(inner, tone, D.PURPLE.r, D.PURPLE.out)
    tint(cv, inner & (rr >= 12.5), D.PURPLE[1])
    tint(cv, ell(cv, cx, cy, 2.5, 3), D.GLOW[4])
    # The ring: ten dressed stones, lit from the upper left, a rune on each.
    ring = ell(cv, cx, cy, 22, 26) & ~inner
    separate(cv, ring, RUNE_STONE[0])
    ang = np.arctan2((cv.YY - cy) / 26, (cv.XX - cx) / 22)
    seg = np.floor((ang + math.pi) / (math.tau / 10)).astype(int)
    light = -np.cos(ang - math.radians(-135))
    for k in range(10):
        mm = ring & (seg == k)
        a_mid = -math.pi + (k + 0.5) * math.tau / 10
        l = -math.cos(a_mid - math.radians(-135))
        t = 4 if l > 0.6 else 3 if l > 0 else 2 if l > -0.6 else 1
        cv.shaded(mm, np.full(cv.XX.shape, t), RUNE_STONE.r, RUNE_STONE.out)
        rx, ry = cx + 18.5 * math.cos(a_mid), cy + 22.5 * math.sin(a_mid)
        px(cv, rx, ry, D.PURPLE[4])
        px(cv, rx, ry + 1, D.PURPLE[3])
    joint = ring & ((((ang + math.pi) / (math.tau / 10)) % 1) < 0.08)
    tint(cv, joint, RUNE_STONE[1])
    tint(cv, ring & ~ell(cv, cx, cy, 21, 25), RUNE_STONE[1])
    _ = light
    # It stands on two blocks and a step.
    D.box(cv, 6, 58, 55, 2, 4, RUNE_STONE)
    for x0 in (8, 42):
        D.box(cv, x0, x0 + 14, 46, 3, 6, RUNE_STONE)
    for x, y in ((6, 14), (57, 22), (10, 44), (54, 8)):
        px(cv, x, y, D.GLOW[4])


def decor_waygate(cv):
    """The waystone: a squared pillar on a heap of rubble, banded in gold,
    runes glowing up its face, a crystal floating over its cap."""
    D.shadow(cv, 22)
    for x, y, rx, ry in ((16, 58, 6, 4), (48, 58, 6, 4), (24, 60, 6, 3), (40, 60, 6, 3), (32, 59, 8, 3)):
        bump(cv, x, y, rx, ry, ROCK)
    shaft = rect(cv, 25, 20, 37, 58)
    sidef = rect(cv, 37, 20, 40, 58)
    separate(cv, shaft | sidef, RUNE_STONE[0])
    stone_courses(cv, shaft, RUNE_STONE, 3, rows=(7, 6), sizes=(6, 13))
    paint(cv, sidef, RUNE_STONE, 1, sep=False)
    for y in range(26, 54, 6):
        px(cv, 39, y, RUNE_STONE[0])
    for y in (25, 50):
        paint(cv, rect(cv, 24, y, 41, y + 3), D.GOLD, 3, sep=False)
        hline(cv, 24, 41, y, D.GOLD[4])
        tint(cv, rect(cv, 38, y, 41, y + 3), D.GOLD[2])
    for y in range(31, 48, 5):
        px(cv, 31, y, CRYSTAL[3])
        px(cv, 30, y + 1, CRYSTAL[4])
        px(cv, 32, y + 1, CRYSTAL[3])
        px(cv, 31, y + 2, CRYSTAL[2])
    D.box(cv, 22, 42, 15, 3, 5, RUNE_STONE)
    for x in (24, 39):
        tube(cv, [(x, 15), (x + (2 if x < 30 else -2), 10)], 2, 1, D.GOLD.r, D.GOLD.out)
    gem = polym(cv, [(32, 2), (37, 8), (32, 13), (27, 8)])
    separate(cv, gem, CRYSTAL[0])
    cv.fill(gem, CRYSTAL[2], CRYSTAL.out)
    tint(cv, gem & (cv.XX < 32), CRYSTAL[3])
    tint(cv, gem & (cv.XX < 32) & (cv.YY < 8), CRYSTAL[4])
    tint(cv, gem & (cv.XX > 32) & (cv.YY > 8), CRYSTAL[1])
    for x, y in ((24, 4), (40, 6), (31, 0)):
        if y > 0:
            px(cv, x, y, CRYSTAL[4])


def art_house(cv):
    D.shadow(cv, 28)
    p = mat3("f4e8cc", "e0d0b0", "b4a080", out="5e5038")
    roof, beam_y = small_house(cv, 6, 58, 26, ROOFS["red"][0], p, 3)
    for xx in (6, 55):
        beam(cv, xx, beam_y, xx + 3, 62)
    beam(cv, 6, beam_y, 58, beam_y + 3)
    door(cv, 20, 59, 8, 14, round_top=True, step=None)
    window(cv, 38, 44, 9, 8, sill=False, lit=True)
    foundation_small = rect(cv, 5, 58, 59, 62)
    paint(cv, foundation_small, HSTONE, 2)
    chimney(cv, 42, int(roof.top + 12), 9, HSTONE, w=6)


SMALL_DECOR = {"farmhouse": decor_farmhouse, "manor": decor_manor, "ruined_tower": decor_ruined_tower,
               "waygate": decor_waygate}
SMALL_ART = {"CAVE": (5, art_cave), "PORTAL": (6, art_portal), "HOUSE": (13, art_house)}


def small_picture(fn):
    cv = Canvas(64, 64, 61)
    fn(cv)
    cv.outline()
    return cv.image()


def sheet_row(builder, specs):
    return [builder(s, i).image() for i, s in enumerate(specs)]


def preview(out, people="human", zoom=1, only=None):
    import generate_houses as G
    specs = {"human": (human_house, G.HUMAN), "elf": (elf_house, G.ELF), "dwarf": (dwarf_house, G.DWARF),
             "goblin": (goblin_tent, GOBLIN)}
    if people == "structures":
        imgs = [STRUCTURES[k]().image() for k in STRUCTURES]
        s = Image.new("RGBA", (4 * W, 2 * H), (76, 102, 62, 255))
        for i, im in enumerate(imgs):
            s.alpha_composite(im, ((i % 4) * W, (i // 4) * H))
        s.resize((s.width * zoom, s.height * zoom), Image.NEAREST).save(out)
        return
    fn, sp = specs[people]
    idx = only if only else range(len(sp))
    imgs = [fn(sp[i], i).image() for i in idx]
    per = 5
    rows = (len(imgs) + per - 1) // per
    s = Image.new("RGBA", (per * W, rows * H), (76, 102, 62, 255))
    for i, im in enumerate(imgs):
        s.alpha_composite(im, ((i % per) * W, (i // per) * H))
    s = s.resize((s.width * zoom, s.height * zoom), Image.NEAREST) if zoom != 1 else s
    s.save(out)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--preview":
        zoom = 1
        if "--zoom" in args:
            i = args.index("--zoom")
            zoom = int(args[i + 1])
            args = args[:i] + args[i + 2:]
        only = [int(a) for a in args[3:]] or None
        preview(args[1], args[2] if len(args) > 2 else "human", zoom, only)

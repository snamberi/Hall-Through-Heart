"""Hall Through Heart's small flora (assets/sprites/flora_small.png, 32x32,
foot on row 29), drawn by our own code in the reference pack's look
(.claude/skills/hth-dimraeth-reference): flowers in clumps with broad
leaves, grass of curved blades lit on the upper left, mushrooms, stones,
bones, ferns; ground decals (42-51) with no outline at all, as ground cover.

Indices 0-4 are trees_own.flower(); this file draws 5-58 and keeps every
index's meaning (scripts/world/flora.gd: FLOWERS, MUSHROOMS, STONES, BONES,
PEBBLE_DECAL, DUST_DECAL, and gather_db's herbs).

    python3 tools/small_own.py --preview OUT.png [ZOOM]
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import trees_own as T  # noqa: E402
from trees_own import Canvas, C, R, darker, bezier, tube, ellipse_mask, lit_tone, separate, _tone  # noqa: E402


def mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)) + (255,)


def r5(light, mid, dark):
    """A five-tone ramp from a light, mid and dark colour."""
    L, M, D = C(light), C(mid), C(dark)
    return [darker(D, 0.72), D, M, mix(M, L, 0.55), L]


STEM = T.STEM
LEAF = T.LEAF
STONE = r5("b4b0bc", "7c7888", "56525e")
BROWN = r5("8a6a3a", "6a4a2a", "4a301c")
CREAM = r5("fbf4e2", "e6dac0", "b8a888")
FROST = r5("f4f8fc", "c8d4e0", "8a9cb0")


# ------------------------------------------------------------------ blooms

def bloom_cells(kind):
    """(petal cells, centre cells) as (dx, dy, tone) round a bloom's middle."""
    if kind in ("daisy", "tulip", "bluebell", "lupine", "lily"):
        cells, mid = T._bloom_cells(kind, 0, 0, 0)
        return cells, [(dx, dy, k + 1) for dx, dy, k in mid]
    if kind == "cup":
        return ([(-2, -2, 4), (0, -2, 3), (2, -2, 2), (-2, -1, 3), (-1, -1, 3), (1, -1, 2), (2, -1, 2),
                 (-2, 0, 3), (-1, 0, 3), (0, 0, 2), (1, 0, 2), (2, 0, 1), (-1, 1, 2), (0, 1, 1), (1, 1, 1)], [(0, -1, 3)])
    if kind == "rose":
        cells = [(dx, dy, 3 if dx + dy < 0 else 2 if dx + dy <= 1 else 1)
                 for dy in range(-2, 3) for dx in range(-2, 3) if dx * dx + dy * dy <= 5]
        cells += [(0, 0, 1), (1, -1, 1), (-1, 0, 4), (0, -1, 3)]
        return cells, []
    if kind == "poppy":
        cells = [(dx, dy, 3 if dx + dy < 0 else 2 if dx + dy <= 1 else 1)
                 for dy in range(-2, 2) for dx in range(-2, 3) if dx * dx + (dy + 0.5) ** 2 <= 5.5]
        return cells, [(0, -1, 0), (0, 0, 0)]
    if kind == "sun":
        cells = []
        for a in range(12):
            ang = a * math.pi / 6
            cells.append((round(math.cos(ang) * 3), round(math.sin(ang) * 3), 4 if math.cos(ang) + math.sin(ang) < 0 else 2))
        return cells, [(dx, dy, 1 if dx + dy > 0 else 3 if dx + dy < 0 else 2) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
    if kind == "aster":
        ring = ((-2, 0), (2, 0), (0, -2), (0, 2), (-2, -1), (2, 1), (-1, -2), (1, 2), (-1, 2), (1, -2), (2, -1), (-2, 1))
        return [(dx, dy, 3 if dx + dy <= 0 else 2) for dx, dy in ring], [(0, 0, 2), (-1, 0, 3), (1, 0, 1), (0, -1, 3), (0, 1, 1)]
    if kind == "bud":
        return [(-1, -1, 4), (0, -1, 3), (1, -1, 3), (-1, 0, 3), (0, 0, 3), (1, 0, 2), (-1, 1, 2), (0, 1, 2), (1, 1, 1), (0, -2, 3)], []
    raise ValueError(kind)


def clump(kind, plan, ramps, centre=None, leaf=STEM, leaves=((-160, 7), (-128, 9), (-52, 9), (-22, 7), (-100, 6)), leaf_w=3.2):
    """A clump: a fan of broad leaves at the foot, thin stems, blooms."""
    cv = Canvas(32, 32, 29)
    cx, foot = 16, cv.foot
    so = darker(leaf[0], 0.75)
    for (bx, by) in plan:
        top = (cx + bx, foot + by + (0 if kind != "bluebell" else -2))
        for (x, y) in bezier([(cx + bx * 0.15, foot - 1), (cx + bx * 0.4, foot + by * 0.5), top], 40):
            cv.put(x, y, leaf[2], so)
    for ang, ln in leaves:
        a = math.radians(ang)
        x1, y1 = cx + math.cos(a) * ln, foot - 1 + math.sin(a) * ln
        path = bezier([(cx, foot - 1), (cx + math.cos(a) * ln * 0.5, foot - 1 + math.sin(a) * ln * 0.7 - 1), (x1, y1 + 1)], 30)
        m, t, *_ = tube(cv, path, leaf_w, 1.0, leaf, so, bias=0.2, draw=False)
        m &= cv.YY < foot
        cv.shaded(m, np.clip(t, 1, 4), leaf, so)
    petals, mid = bloom_cells(kind)
    for i, (bx, by) in enumerate(plan):
        ramp = ramps[i % len(ramps)]
        po = darker(ramp[0], 0.8)
        x, y = cx + bx, foot + by
        for dx, dy, k in petals:
            cv.put(x + dx, y + dy, ramp[k], po)
        for dx, dy, k in mid:
            cv.put(x + dx, y + dy, centre[k], po)
    return cv


# ------------------------------------------------------------------ grass

def blades(cv, ramp, seed, n=11, h=(6, 13), spread=6.5, lean=0.5, width=2.4, tip=None, back_bias=-0.35):
    """Grass: curved, tapering blades fanning from the foot, the back ones
    a tone darker, each lit on its upper left."""
    rnd = random.Random(seed)
    out = darker(ramp[0], 0.75)
    foot = cv.foot
    tips = []
    for k in range(n):
        back = k < n // 2
        x0 = 16 + rnd.uniform(-spread, spread) * (0.8 if back else 1.0)
        a = -math.pi / 2 + rnd.uniform(-lean, lean) + (x0 - 16) * 0.04
        ln = rnd.uniform(*h)
        bend = rnd.uniform(-2.5, 2.5)
        x1, y1 = x0 + math.cos(a) * ln + bend, foot - 1 + math.sin(a) * ln
        path = bezier([(x0, foot - 0.5), (x0 + math.cos(a) * ln * 0.5, foot - 1 + math.sin(a) * ln * 0.55), (x1, y1)], 40)
        m, t, *_ = tube(cv, path, width, 0.9, ramp, out, bias=back_bias if back else 0.15, draw=False)
        m &= cv.YY < foot
        separate(cv, m, ramp[0]) if not back else None
        cv.shaded(m, np.clip(t, 0, 4), ramp, out)
        tips.append((x1, y1))
    if tip is not None:
        for x, y in tips:
            cv.put(x, y + 0.5, tip, darker(tip, 0.6))
    return tips


def grass(ramp, seed, tip=None, **kw):
    cv = Canvas(32, 32, 29)
    cv.shadow(16, 10, ry=2, contact=False)
    blades(cv, ramp, seed, tip=tip, **kw)
    return cv


def cattails(cv, xs, seed):
    head = r5("a87a4a", "7a5230", "4e321c")
    for x, top in xs:
        for y in range(int(top) + 5, cv.foot - 2):
            cv.put(x, y, STEM[2], darker(STEM[0], 0.75))
        m = ellipse_mask(cv, x + 0.5, top + 3, 1.6, 3.2)
        cv.shaded(m, np.where(cv.XX < x + 0.5, 3, 2), head, darker(head[0], 0.75))
        cv.put(x, top - 0.5, STEM[3], darker(STEM[0], 0.75))


# ---------------------------------------------------------------- mushrooms

def mushrooms(cap, seed, spots=False, glow=False):
    cv = Canvas(32, 32, 29)
    cv.shadow(16, 10, ry=2, contact=False)
    foot = cv.foot
    so = darker(CREAM[0], 0.7)
    co = darker(cap[0], 0.75)
    posts = []
    for (dx, h, rx, ry) in ((-6, 7, 4.2, 3.4), (5, 12, 6.0, 4.6), (-1, 4, 3.2, 2.6)):
        x = 16 + dx
        sm, st, *_ = tube(cv, [(x, y) for y in np.linspace(foot - 1, foot - h, 12)], 3.4 if rx > 4 else 2.6, 2.4, CREAM, so, bias=0.3, draw=False)
        separate(cv, sm, CREAM[0])
        cv.shaded(sm, st, CREAM, so)
        y = foot - h
        u = (cv.XX - x) / rx
        rim = y + 1 + 1.2 * u * u
        m = ellipse_mask(cv, x, y + 1, rx, ry) & (cv.YY <= rim)
        t = _tone(-0.55 * u - 0.8 * (cv.YY - y) / ry + 0.25)
        t = np.where(cv.YY > rim - 1, np.minimum(t, 1), t)
        separate(cv, m, cap[0])
        cv.shaded(m, t, cap, co)
        if spots:
            for sx, sy in ((-0.45, -0.45), (0.2, -0.7), (0.5, -0.15)):
                cv.put(x + sx * rx, y + 1 + sy * ry, CREAM[4], co)
        if glow:
            posts.append((x - rx * 0.4, y - ry * 0.2))
    return cv, posts


# ------------------------------------------------------------------ stones

def stones(ramp, seed, spec=((-5, 3.2, 6.2, 4.4), (5, 2.6, 4.6, 3.4), (10, 1.6, 2.6, 2.0)), cracks=True):
    cv = Canvas(32, 32, 29)
    cv.shadow(16, 11, ry=2, contact=False)
    foot = cv.foot
    out = darker(ramp[0], 0.8)
    for dx, lift, rx, ry in spec:
        x, y = 16 + dx, foot - lift - 0.5
        m = ellipse_mask(cv, x, y, rx, ry) & (cv.YY <= foot)
        separate(cv, m, ramp[0])
        t = lit_tone(cv, x, y, rx, ry, 0.05)
        cv.shaded(m, t, ramp, out)
        if cracks and rx > 4:
            for k in range(3):
                cv.put(x + 1 + k, y - 1 + k * 0.6, ramp[1], out)
    return cv


def prism(cv, bx, by, deg, L, w, ramp, out):
    """A six-sided crystal: lit left face, front, dark right face, a tip."""
    a = math.radians(deg)
    ax, ay, nx, ny = math.sin(a), -math.cos(a), math.cos(a), math.sin(a)
    rx_, ry_ = cv.XX - bx, cv.YY - by
    v, u = rx_ * ax + ry_ * ay, rx_ * nx + ry_ * ny
    tip_h, half = w * 0.8, w / 2
    body = (v >= 0) & (v <= L - tip_h) & (np.abs(u) <= half)
    tip = (v > L - tip_h) & (v <= L) & (np.abs(u) <= half * (L - v) / tip_h)
    m = (body | tip) & (cv.YY <= cv.foot)
    k = np.where(u < -half / 3, 3, np.where(u <= half / 3, 2, 1))
    k = np.where(tip, np.where(u < 0, 4, 2), k)
    separate(cv, m, ramp[0])
    cv.shaded(m, k, ramp, out)


def cube(cv, x, y, a, h, ramp, out):
    for pts, k in (([(x, y), (x - a, y - a * 0.5), (x - a, y - a * 0.5 - h), (x, y - h)], 3),
                   ([(x, y), (x + a, y - a * 0.5), (x + a, y - a * 0.5 - h), (x, y - h)], 1),
                   ([(x, y - h), (x - a, y - a * 0.5 - h), (x, y - a - h), (x + a, y - a * 0.5 - h)], 4)):
        img = Image.new("L", (cv.w, cv.h), 0)
        ImageDraw.Draw(img).polygon(pts, fill=255)
        m = np.array(img) > 0
        separate(cv, m, ramp[0])
        cv.fill(m, ramp[k], out)


# ------------------------------------------------------------------ decals

def wobbly(cv, cx, cy, rx, ry, rnd, lobes=6):
    """An ellipse whose radius swells and dips round it (puddles, moss
    cushions): an irregular, hand-shaped outline instead of a perfect one."""
    wob = [rnd.uniform(0.8, 1.1) for _ in range(lobes)]
    dx, dy = (cv.XX - cx) / rx, (cv.YY - cy) / ry
    a = (np.arctan2(dy, dx) + math.pi) / (2 * math.pi) * lobes
    i = a.astype(int) % lobes
    f = a - np.floor(a)
    k = np.take(wob, i) * (1 - f) + np.take(wob, (i + 1) % lobes) * f
    return dx * dx + dy * dy <= k * k


def decal_canvas():
    return Canvas(32, 32, 29)


def finish_decal(cv, alpha):
    """Ground cover: no outline; see-through so the ground shows."""
    a = cv.rgba[..., 3]
    cv.rgba[..., 3] = np.where(a > 0, np.minimum(a, alpha), 0).astype(np.uint8)
    return cv.image()


def decal(kind, seed):
    rnd = random.Random(seed)
    cv = decal_canvas()
    dark = (40, 30, 24, 255)
    if kind == "cracks":
        # A jagged crack across the ground, two branches off it; a pale lip
        # under each dark line.
        def crack(x, y, dx, n, d):
            for _ in range(n):
                nx, ny = x + dx * 2.5, y + rnd.uniform(-1.3, 1.3)
                for t in np.linspace(0, 1, 6):
                    px, py = x + (nx - x) * t, y + (ny - y) * t
                    cv.put(px, py, dark)
                    if cv.rgba[int(py) + 1, int(px), 3] == 0:
                        cv.put(px, py + 1, (150, 130, 110, 255))
                x, y = nx, ny
                if d and rnd.random() < 0.3:
                    crack(x, y, dx * 0.7, 3, 0)
                    d -= 1
        crack(4, 23, 1, 10, 2)
        return finish_decal(cv, 150)
    if kind == "puddle":
        # An uneven pool of two or three lobes: the far bank's shadow on
        # the water along its upper edge, sky lighter toward the near side,
        # a couple of short glints; no ring of tone round the outline.
        water = r5("c8e0f0", "6a90b0", "3a5a78")
        m = np.zeros((cv.h, cv.w), bool)
        for cx_, cy_, rx, ry in ((16, 25, 11, 3.8), (8.5, 25.6, 5, 2.8), (23, 24.6, 5, 2.6)):
            m |= wobbly(cv, cx_, cy_, rx, ry, rnd)
        above = np.zeros_like(m)
        above[1:] = m[:-1]
        above2 = np.zeros_like(m)
        above2[2:] = m[:-2]
        t = np.where(~above | (~above2 & (cv.XX > 14)), 1, np.where(cv.YY >= 26, 3, 2))
        cv.shaded(m, t, water, water[0])
        for x0, y0, ln in ((11, 24, 5), (19, 26, 2)):
            for x in range(x0, x0 + ln):
                if m[y0, x] and above[y0, x]:
                    cv.put(x, y0, water[4] if x < x0 + ln - 1 else water[3])
        return finish_decal(cv, 205)
    if kind == "roots":
        for k, pts in enumerate(([(2, 24), (9, 22), (16, 25), (24, 23), (30, 26)], [(10, 23), (13, 27), (18, 28)], [(20, 24), (24, 20), (28, 21)])):
            m, t, *_ = tube(cv, bezier(pts, 50), 3.0 - k * 0.6, 1.2, T.BARK, T.BARK_OUT, bias=0.1, draw=False)
            cv.shaded(m, t, T.BARK, T.BARK_OUT)
        return finish_decal(cv, 225)
    if kind == "leaves":
        litter(cv, [r5("e8b04a", "c87a2a", "8a4a1c"), r5("d86a3a", "a8402a", "6a2418")], 6, seed, edge=False)
        return finish_decal(cv, 230)
    if kind == "stones":
        for dx, dy, rx, ry in ((-8, 24, 3.2, 2.0), (-2, 26, 2.2, 1.5), (5, 23, 2.8, 1.8), (10, 26, 1.8, 1.2), (-12, 27, 1.6, 1.1)):
            m = ellipse_mask(cv, 16 + dx, dy, rx, ry)
            cv.shaded(m, lit_tone(cv, 16 + dx, dy, rx, ry, 0.1), STONE, STONE[0])
            under = ellipse_mask(cv, 16 + dx + 0.5, dy + ry * 0.7, rx, ry * 0.5) & ~m & (cv.rgba[..., 3] == 0)
            cv.rgba[under] = (30, 26, 24, 110)
        return cv.image()
    if kind == "ripples":
        for k in range(4):
            y0 = 18 + k * 3.2
            for x in range(3 + k, 30 - k):
                y = y0 + 0.9 * math.sin(x * 0.45 + k)
                cv.put(x, y, (250, 236, 200, 255))
                cv.put(x, y + 1, (120, 96, 60, 255))
        return finish_decal(cv, 115)
    if kind == "drift":
        # A drift of two or three humps of their own heights: each hump's
        # left face lit, its right face and the drift's foot in blue shade
        # (light by the slope, not bands following the outline).
        snow = T.SNOW
        xs = cv.XX[0]
        top = np.full(cv.w, 40.0)
        for hx, hh, hw in ((12, 6.2, 8.5), (20, 4.6, 6.5), (6, 2.6, 4.5)):
            bump = 29 - hh * np.clip(1 - ((xs - hx) / hw) ** 2, 0, 1) ** 1.2
            top = np.minimum(top, np.where(np.abs(xs - hx) < hw, bump, 40.0))
        top = np.round(top)
        m = (cv.YY >= top[None, :]) & (cv.YY <= 29) & (top[None, :] < 29.5)
        slope = np.gradient(top)[None, :] * np.ones((cv.h, 1))
        depth = cv.YY - top[None, :]
        t = np.where(depth < 1, np.where(slope > 0.15, 4, 3), np.where(slope > 0.3, 3, 2))
        t = np.where((slope < -0.25) & (depth >= 1), 1, t)
        t = np.where(cv.YY >= 29, np.minimum(t, 2), t)
        cv.shaded(m, t, snow, snow[0])
        return finish_decal(cv, 230)
    if kind == "ash":
        u = (cv.XX - 16) / 12
        edge = 1 + 0.18 * np.sin(np.arctan2(cv.YY - 24, cv.XX - 16) * 5 + 1)
        m = (u * u + ((cv.YY - 24) / 5) ** 2) <= edge
        cv.fill(m, (110, 106, 104, 255), (60, 56, 54, 255))
        # Charcoal bits and a few pale flakes as small clusters (2-3 px),
        # not a sprinkle of single pixels.
        for k in range(9):
            x, y = int(rnd.uniform(6, 25)), int(rnd.uniform(21, 27))
            c = (40, 36, 36, 255) if k < 6 else (190, 186, 180, 255)
            for dx, dy in rnd.choice((((0, 0), (1, 0)), ((0, 0), (1, 0), (1, 1)), ((0, 0), (0, 1)))):
                if m[y + dy, x + dx]:
                    cv.rgba[y + dy, x + dx] = c
        return finish_decal(cv, 140)
    if kind == "moss":
        moss = T.MOSS
        for cx_, cy_, rx, ry in ((11, 24, 6, 3.2), (19, 25, 7, 3.4), (23, 22.5, 3.5, 2.2), (6, 26, 3, 1.8)):
            m = wobbly(cv, cx_, cy_, rx, ry, rnd)
            cv.shaded(m, lit_tone(cv, cx_, cy_, rx, ry, -0.1), moss, moss[0])
        # Moss tufts: two-pixel marks a tone lighter on the lit upper left
        # of the cushions, never single pixels.
        for _ in range(9):
            x, y = int(rnd.uniform(5, 24)), int(rnd.uniform(21, 27))
            if cv.rgba[y, x, 3] and cv.rgba[y, x + 1, 3] and tuple(cv.rgba[y, x]) in (moss[2], moss[3]):
                cv.rgba[y, x] = cv.rgba[y, x + 1] = moss[4] if tuple(cv.rgba[y, x]) == moss[3] else moss[3]
        return finish_decal(cv, 210)
    if kind == "prints":
        for k, (x, y) in enumerate(((8, 27), (14, 23), (20, 26), (26, 21))):
            pad = ellipse_mask(cv, x, y, 1.6, 1.2)
            cv.fill(pad, dark, dark)
            for tx, ty in ((-1.5, -2.2), (0, -2.8), (1.5, -2.2)):
                cv.put(x + tx, y + ty, dark)
        return finish_decal(cv, 145)
    raise ValueError(kind)


def litter(cv, ramps, n, seed, edge=True):
    """Fallen leaves lying flat: pointed ovals with a midrib and a stalk,
    spread loosely so each reads on its own."""
    rnd = random.Random(seed)
    spots = [(7 + (k % 4) * 6 + rnd.uniform(-1.2, 1.2), 19 + (k // 4) * 4 + rnd.uniform(-0.8, 0.8)) for k in range(12)]
    rnd.shuffle(spots)
    for k in range(n):
        ramp = ramps[k % len(ramps)]
        x, y = spots[k]
        a = rnd.uniform(-0.9, 0.9) + (math.pi if k % 2 else 0)
        ca, sa = math.cos(a), math.sin(a)
        u = (cv.XX - x) * ca + (cv.YY - y) * sa
        v = -(cv.XX - x) * sa + (cv.YY - y) * ca
        width = 1.7 * np.sqrt(np.clip(1 - (u / 3.3) ** 2, 0, 1)) * (1 - 0.35 * np.clip(u / 3.3, 0, 1))
        m = (np.abs(u) <= 3.3) & (np.abs(v) <= width + 0.25)
        t = np.where(v < 0, 3, 2)
        t = np.where((np.abs(v) < 0.45) & (np.abs(u) < 2.6), 1, t)
        if edge:
            separate(cv, m, ramp[0])
        cv.shaded(m, t, ramp, darker(ramp[0], 0.7))
        cv.put(x - ca * 3.9, y - sa * 3.9, ramp[1], darker(ramp[0], 0.7))


# ------------------------------------------------------------------ others

def fern(ramp, seed, frost=False):
    """A fern: arching fronds that taper to a point, their edges cut into
    leaflets (a sawtooth silhouette), a lit midrib down each."""
    cv = Canvas(32, 32, 29)
    cv.shadow(16, 12, ry=2, contact=False)
    out = darker(ramp[0], 0.75)
    foot = cv.foot
    fronds = [(-163, 13, True), (-17, 13, True), (-128, 15, False), (-52, 15, False), (-92, 14, False)]
    for deg, ln, back in fronds:
        a = math.radians(deg)
        droop = 5 if abs(deg + 90) > 50 else 2 if abs(deg + 90) > 20 else 0
        ex, ey = 16 + math.cos(a) * ln, foot - 1 + math.sin(a) * ln * 0.9 + droop
        rib = bezier([(16, foot - 1), (16 + math.cos(a) * ln * 0.55, foot - 2 + math.sin(a) * ln * 0.9), (ex, ey)], 60)
        m, t, ox, oy, along = tube(cv, rib, 6.5, 1.0, ramp, out, bias=-0.3 if back else 0.1, draw=False)
        # Leaflets: notches cut into the edge every couple of pixels.
        notch = (np.sin(along * ln * 2.9) > 0.35) & (np.hypot(ox, oy) > 0.45)
        m &= ~notch & (along > 0.12) & (cv.YY < foot)
        if frost:
            t = np.where(np.hypot(ox, oy) > 0.75, 4, t)
        separate(cv, m, ramp[0])
        cv.shaded(m, t, ramp, out)
        for x, y in rib[8:]:
            cv.put(x, y, ramp[1 if back else 2], out)
    return cv


def ivy():
    cv = Canvas(32, 32, 29)
    leaf = T.LEAF
    out = T.LEAF_OUT
    vine = bezier([(3, 25), (8, 18), (13, 28), (19, 18), (24, 27), (29, 23)], 80)
    for x, y in vine:
        cv.put(x, y, T.BARK[2], T.BARK_OUT)
    for k in range(1, 8):
        x, y = vine[min(79, k * 10)]
        side = -1 if k % 2 else 1
        lx, ly = x + 1, y + side * 2.8
        m = (ellipse_mask(cv, lx - 0.8, ly, 1.6, 1.6) | ellipse_mask(cv, lx + 0.8, ly, 1.6, 1.6) |
             (np.abs(cv.XX - lx) < 1.4 - (cv.YY - ly - 0.5) * 0.6) & (cv.YY > ly) & (cv.YY < ly + 2.6))
        separate(cv, m, leaf[0])
        cv.shaded(m, lit_tone(cv, lx, ly, 2.4, 2.4, 0.2), leaf, out)
        cv.put(lx, ly, leaf[1], out)
    return cv


def nettles(seed):
    cv = Canvas(32, 32, 29)
    cv.shadow(16, 10, ry=2, contact=False)
    ramp = r5("6a9a48", "3e6a34", "24442a")
    out = darker(ramp[0], 0.75)
    for k, (x0, h) in enumerate(((10, 19), (16, 24), (22, 17))):
        stalk = bezier([(x0, cv.foot - 1), (x0 + 1, cv.foot - h * 0.5), (x0 - 1, cv.foot - h)], 40)
        for x, y in stalk:
            cv.put(x, y, ramp[1], out)
        for j in range(3):
            x, y = stalk[int((0.3 + j * 0.25) * 39)]
            for side in (-1, 1):
                for s in range(1, 5):
                    lx = x + side * s
                    ly = y - s * 0.6 + (0.6 * s * s * 0.15)
                    w = 1 if s in (1, 4) else 2
                    for d in range(w):
                        tone = 3 if side < 0 and d == 0 else 2 if d == 0 else 1
                        cv.put(lx, ly + d, ramp[tone], out)
                cv.put(x + side * 5, y - 2.4, ramp[3 if side < 0 else 2], out)
        cv.put(stalk[-1][0], stalk[-1][1] - 1, ramp[3], out)
    return cv


def aloe():
    cv = Canvas(32, 32, 29)
    cv.shadow(16, 11, ry=2, contact=False)
    ramp = r5("b8d090", "7a9a5a", "4a6a3a")
    out = darker(ramp[0], 0.75)
    for k, (deg, ln) in enumerate(((-165, 10), (-15, 10), (-140, 13), (-40, 13), (-112, 15), (-70, 15), (-92, 17))):
        a = math.radians(deg)
        x1, y1 = 16 + math.cos(a) * ln, cv.foot - 1 + math.sin(a) * ln
        m, t, *_ = tube(cv, bezier([(16, cv.foot - 1), (16 + math.cos(a) * ln * 0.5, cv.foot - 2 + math.sin(a) * ln * 0.6), (x1, y1)], 40), 4.2, 0.8, ramp, out, bias=0.15, draw=False)
        m &= cv.YY < cv.foot
        separate(cv, m, ramp[0])
        cv.shaded(m, t, ramp, out)
        cv.put(x1, y1 - 0.5, (230, 120, 90, 255), darker((230, 120, 90, 255), 0.6))
    return cv


def rare_root():
    cv = Canvas(32, 32, 29)
    cv.shadow(16, 10, ry=2, contact=False)
    root = r5("e0b07a", "b0784a", "7a4a2a")
    out = darker(root[0], 0.75)
    for pts, w0 in (([(16, 22), (14, 26), (9, 29)], 4.5), ([(16, 22), (18, 26), (23, 29)], 4.0), ([(16, 18), (16, 23), (16, 28)], 6.5)):
        m, t, *_ = tube(cv, bezier(pts, 40), w0, 1.2, root, out, bias=0.1, draw=False)
        separate(cv, m, root[0])
        cv.shaded(m, t, root, out)
    for y in (21, 24, 27):
        cv.put(15, y, root[1], out)
        cv.put(17, y + 1, root[1], out)
    leaves = r5("a8d070", "5a9a3a", "2e5a26")
    lo = darker(leaves[0], 0.75)
    for deg, ln in ((-130, 9), (-90, 12), (-50, 9)):
        a = math.radians(deg)
        x1, y1 = 16 + math.cos(a) * ln, 18 + math.sin(a) * ln
        m, t, *_ = tube(cv, bezier([(16, 18), (16 + math.cos(a) * ln * 0.5, 17 + math.sin(a) * ln * 0.6), (x1, y1)], 30), 3.6, 1.0, leaves, lo, bias=0.2, draw=False)
        separate(cv, m, leaves[0])
        cv.shaded(m, t, leaves, lo)
    return cv


def lotus():
    cv = clump("cup", [(2, -9)], [r5("ffb0e0", "e070b8", "a04080")], r5("fff0a0", "ffe08a", "c09a40"), leaves=())
    pad = r5("8ac86a", "4a8a3a", "2a5a2a")
    u = cv.XX - 15
    m = ellipse_mask(cv, 15, 25, 11, 3.6) & ~((u > 0) & (np.abs(cv.YY - 25 + u * 0.2) < 0.9) & (u < 8))
    m &= cv.rgba[..., 3] == 0
    cv.shaded(m, np.where(cv.YY < 24, 3, np.where(cv.XX > 20, 1, 2)), pad, darker(pad[0], 0.75))
    m2 = ellipse_mask(cv, 7, 22, 4, 1.6) & (cv.rgba[..., 3] == 0)
    cv.shaded(m2, np.where(cv.YY < 22, 3, 2), pad, darker(pad[0], 0.75))
    return cv


def bones():
    cv = Canvas(32, 32, 29)
    cv.shadow(16, 12, ry=2, contact=False)
    b = T.BONE
    out = darker(b[0], 0.7)
    for pts in (((4, 26), (12, 24.5)), ((9, 27), (16, 26.5))):
        m, t, *_ = tube(cv, [pts[0], pts[1]], 2.4, 2.4, b, out, bias=0.2, draw=False)
        for ex, ey in pts:
            m |= ellipse_mask(cv, ex, ey, 1.8, 1.6)
        separate(cv, m, b[0])
        cv.shaded(m, np.clip(lit_tone(cv, 10, 25, 9, 4, 0.3), 1, 4), b, out)
    sx, sy = 21, 22
    skull = (ellipse_mask(cv, sx, sy, 6, 5) | ellipse_mask(cv, sx + 1, sy + 4, 3.6, 2.4)) & (cv.YY <= cv.foot)
    separate(cv, skull, b[0])
    cv.shaded(skull, lit_tone(cv, sx - 1, sy - 1, 7, 6, 0.2), b, out)
    for ex in (sx - 3, sx + 1):
        for ddx, ddy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            cv.rgba[sy + ddy, ex + ddx] = b[0]
    cv.rgba[sy + 3, sx] = b[1]
    # Teeth: give them the bone's outline colour too, or the outline pass
    # edges them in black (it has no colour for them).
    for x in range(sx - 1, sx + 4, 2):
        cv.rgba[sy + 6, x] = b[1]
        cv.out[sy + 6, x] = out
    return cv


# --------------------------------------------------------------- the list

def P(*plan):
    return list(plan)


THREE = P((-6, -14), (1, -18), (7, -12))
FOUR = P((-7, -12), (-1, -17), (5, -14), (8, -9))


def picture(i):
    """The sprite for small-sheet index i (5-58), or None for 0-4."""
    if i < 5:
        return None
    posts = []
    if i == 5:
        cv = clump("cup", THREE, [r5("ff8a5a", "e05a2a", "a03a18")], r5("ffe08a", "f0b030", "b07a18"))
    elif i in (6, 7):
        cv = grass(T.LEAF, seed=i, n=12)
    elif i == 8:
        cv = grass(r5("9ac060", "5a8a3a", "34582a"), seed=8, n=10, h=(14, 22), lean=0.25, width=2.0, spread=7)
    elif i == 9:
        cv = grass(r5("e4cc84", "a68642", "6e5428"), seed=9, n=12, h=(6, 12))
    elif i == 10:
        cv = grass(r5("c8dce0", "86a4b0", "4e6a78"), seed=10, n=11, tip=FROST[4], spread=5, lean=0.4)
    elif i == 11:
        cv, posts = mushrooms(r5("f07a5a", "c02c26", "7a1418"), 11, spots=True)
    elif i == 12:
        cv, posts = mushrooms(r5("b8f8ff", "4ab0c8", "2a6078"), 12, glow=True)
    elif i == 13:
        cv = stones(STONE, 13)
    elif i == 14:
        coal = r5("6a5a56", "3e3432", "241c1c")
        cv = stones(coal, 14)
        rnd = random.Random(14)
        for _ in range(9):
            x, y = rnd.uniform(8, 25), rnd.uniform(21, 28)
            if cv.rgba[int(y), int(x), 3] and tuple(cv.rgba[int(y), int(x)]) in coal:
                cv.rgba[int(y), int(x)] = T.EMBER[2]
                if cv.rgba[int(y), int(x) + 1, 3]:
                    cv.rgba[int(y), int(x) + 1] = T.EMBER[3]
        posts = [(12, 16), (19, 13)]
    elif i == 15:
        cv = Canvas(32, 32, 29)
        cv.shadow(16, 11, ry=2, contact=False)
        out = darker(T.CRYSTAL[0], 0.7)
        for bx, deg, L, w in ((9, -24, 11, 5), (23, 26, 12, 5), (16, 4, 20, 7), (12, -6, 8, 4)):
            prism(cv, bx, cv.foot - 1, deg, L, w, T.CRYSTAL, out)
        posts = [(14, 9)]
    elif i == 16:
        cv = Canvas(32, 32, 29)
        cv.shadow(16, 12, ry=2, contact=False)
        out = darker(T.SALT[0], 0.6)
        for x, y, a, h in ((9, 28.5, 4, 5), (22, 28.5, 4, 4), (16, 28, 6, 8), (13, 29.5, 3, 3)):
            cube(cv, x, y, a, h, T.SALT, out)
    elif i == 17:
        cv = bones()
    elif i == 18:
        cv = Canvas(32, 32, 29)
        cv.shadow(16, 10, ry=2, contact=False)
        rnd = random.Random(18)
        for k in range(6):
            x0 = 16 + rnd.uniform(-6, 6)
            a = -math.pi / 2 + rnd.uniform(-0.8, 0.8)
            ln = rnd.uniform(9, 15)
            ex, ey = x0 + math.cos(a) * ln, cv.foot - 1 + math.sin(a) * ln
            m, t, *_ = tube(cv, bezier([(x0, cv.foot - 1), ((x0 + ex) / 2 + rnd.uniform(-2, 2), (cv.foot + ey) / 2), (ex, ey)], 30), 2.2, 1.0, BROWN, darker(BROWN[0], 0.75), draw=False)
            m &= cv.YY < cv.foot
            cv.shaded(m, t, BROWN, darker(BROWN[0], 0.75))
            for t_ in (0.45, 0.75):
                cv.put(x0 + (ex - x0) * t_ + (1 if k % 2 else -1), cv.foot - 1 + (ey - cv.foot + 1) * t_, T.BONE[3], darker(BROWN[0], 0.75))
    elif i == 19:
        cv = grass(T.CRIMSON, seed=19, n=12)
    elif i == 20:
        cv = clump("bud", FOUR, [r5("ffffff", "e8eef0", "a8b8b8")], leaf=r5("a8d070", "5a9a3a", "2e5a26"), leaf_w=4.0)
    elif i == 21:
        cv = clump("tulip", P((-5, -13), (1, -20), (6, -14)), [r5("c8e0ff", "5a88e0", "2a4898")])
        posts = [(17, 5)]
    elif i == 22:
        cv, posts = mushrooms(r5("d8a8f0", "8a52a2", "4a2a5e"), 22, spots=True)
        posts = []
    elif i == 23:
        cv = rare_root()
    elif i == 24:
        cv = clump("lily", P((-5, -14), (5, -18)), [r5("eef8ff", "a8d8f0", "6a98b8")], r5("ffffff", "e8f4ff", "a8c8e0"))
    elif i == 25:
        cv = clump("bluebell", P((-6, -12), (-2, -8), (5, -13), (8, -9), (1, -18)), [r5("ff9a9a", "c02a3a", "7a1420")])
    elif i == 26:
        cv, posts = mushrooms(r5("b8ffe0", "3ab088", "1a6048"), 26, glow=True)
    elif i == 27:
        cv = aloe()
    elif i == 28:
        cv = clump("cup", THREE, [r5("ffe08a", "f08a2e", "a8401e")], r5("fff4c0", "ffd86b", "c08a2e"))
    elif i == 29:
        cv = clump("lily", P((-5, -15), (5, -19)), [r5("e8d0ff", "9a6cf0", "4e2e88")], r5("ffffff", "f0e8ff", "b0a0d0"))
    elif i == 30:
        cv = clump("bud", THREE, [r5("fbf8f0", "d8d2c4", "9a9486")], leaf=r5("b8c8a0", "7a8a64", "4a5a3e"))
    elif i == 31:
        cv = clump("daisy", FOUR, [r5("ffd0e4", "e070a0", "9a3a68")], r5("fff4b0", "ffe08a", "c09a40"))
    elif i == 32:
        cv = clump("rose", THREE, [r5("ff8a8a", "c0283a", "6a1020")], leaf=r5("8ab05a", "3e6a34", "24442a"))
    elif i == 33:
        cv = clump("lupine", P((-5, -21), (1, -24), (6, -18)), [r5("e0d0ff", "8a6ae0", "4a3690")])
    elif i == 34:
        cv = clump("sun", P((1, -22), (-6, -14)), [r5("fff07a", "f0b020", "a87010")], r5("a8783a", "6a4220", "3a2410"),
                   leaves=((-150, 8), (-120, 10), (-60, 10), (-30, 8)), leaf_w=4.0)
    elif i == 35:
        cv = clump("poppy", THREE, [r5("ff9a7a", "e0302a", "8a1414")], r5("4a3a3a", "2a2020", "140e0e"))
    elif i == 36:
        cv = clump("aster", THREE, [r5("d8e4ff", "7a98e0", "3e5aa0")], r5("fff4b0", "ffe08a", "c09a40"))
    elif i == 37:
        cv = clump("bluebell", P((-6, -12), (-2, -8), (5, -13), (8, -9), (1, -18)), [r5("ffffff", "c8b8f0", "7a68b0")])
    elif i == 38:
        cv = clump("rose", THREE, [r5("7a5a88", "3a2a48", "1a1222")], leaf=r5("6a8a4a", "34522e", "1e3220"))
    elif i == 39:
        cv = lotus()
    elif i == 40:
        cv = clump("poppy", THREE, [r5("fff0c0", "f0b860", "a87030")], r5("8a5a2a", "5a3a1a", "2a1a0e"))
    elif i == 41:
        cv = clump("aster", THREE, [r5("ffc08a", "e05a2a", "9a2a10")], r5("6a3a20", "3a1a10", "1a0a06"))
    elif 42 <= i <= 51:
        kinds = ["cracks", "puddle", "roots", "leaves", "stones", "ripples", "drift", "ash", "moss", "prints"]
        return decal(kinds[i - 42], i)
    elif i == 52:
        cv = fern(r5("a8d070", "5a8a3a", "2e5a26"), 52)
    elif i == 53:
        cv = fern(r5("c0dcd8", "6a8a84", "34504c"), 53, frost=True)
    elif i == 54:
        cv = Canvas(32, 32, 29)
        cv.shadow(16, 10, ry=2, contact=False)
        blades(cv, r5("9ac060", "5a8a3a", "34582a"), 54, n=9, h=(12, 20), lean=0.3, width=2.0, spread=6)
        cattails(cv, ((11, 6), (17, 3), (22, 8)), 54)
    elif i == 55:
        cv = ivy()
    elif i == 56:
        cv = Canvas(32, 32, 29)
        litter(cv, [r5("f0c060", "d88a2a", "8a4a1c"), r5("e87a4a", "b0402a", "6a2418")], 9, 56)
    elif i == 57:
        cv = Canvas(32, 32, 29)
        litter(cv, [r5("b0a070", "7a6a44", "4a3e24"), r5("9a8050", "6a5434", "3e3020")], 9, 57)
    elif i == 58:
        cv = nettles(58)
    else:
        raise ValueError(i)
    cv.outline()
    for x, y in posts:
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            if 0 <= int(x) + dx < 32 and 0 <= int(y) + dy < 32 and cv.rgba[int(y) + dy, int(x) + dx, 3] == 0:
                cv.rgba[int(y) + dy, int(x) + dx] = (255, 250, 220, 200) if (dx + dy) % 2 == 0 else (255, 230, 160, 120)
    return cv.image()


def pictures():
    return [(i, picture(i)) for i in range(5, 59)]


def main(argv):
    if argv[:1] == ["--preview"]:
        z = int(argv[2]) if len(argv) > 2 else 4
        per = 20
        sheet = Image.new("RGBA", (per * 40, 3 * 44), (104, 132, 84, 255))
        for k in range(5):
            sheet.alpha_composite(T.flower(T.FLOWERS[k], k + 1), (k * 40 + 4, 10))
        for i, p in pictures():
            r, c = divmod(i, per)
            sheet.alpha_composite(p, (c * 40 + 4, r * 44 + 10))
        sheet.resize((sheet.width * z, sheet.height * z), Image.NEAREST).save(argv[1])
        return
    path = os.path.join(T.SPRITES, "flora_small.png")
    small = Image.open(path).convert("RGBA")
    for i, p in pictures():
        small.paste((0, 0, 0, 0), (i * 32, 0, i * 32 + 32, 32))
        small.paste(p, (i * 32, 0))
    small.save(path)
    print("small flora drawn: 5-58")


if __name__ == "__main__":
    main(sys.argv[1:])

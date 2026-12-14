"""Ground, path, trees and plants of the target look."""
import math

import numpy as np
from PIL import Image

from tgt_common import (Canvas, rnd, rgb, tones, disc, poly, line_mask, shifted, put, tube, cluster,
                        OUT, GROUND, FIR, BARK, GREYBARK, RED, LEAF, MOSS, PATH, FLOWER)

TILE = 44


# ------------------------------------------------------------------ ground
def _pnoise(v, salt, x, y, n=4):
    """Smooth noise that repeats every TILE px."""
    out = np.zeros_like(x, dtype=float)
    for k in range(n):
        fx = int(rnd(salt, v, k, "fx") * 3) + 1
        fy = int(rnd(salt, v, k, "fy") * 3) - 1
        ph = rnd(salt, v, k, "ph") * 2 * math.pi
        out += np.sin(2 * math.pi * (fx * x + fy * y) / TILE + ph) / (k + 1)
    return out / 1.6


def tile(v):
    """Dense olive grass, seamless: broad lighter and darker patches, then
    hundreds of short blades lit at the tip, dark at the root."""
    yy, xx = np.mgrid[0:TILE, 0:TILE]
    patch = _pnoise(v, "p", xx, yy) + 0.35 * _pnoise(v, "q", xx * 2, yy * 2)
    level = np.where(patch < -0.45, 0, np.where(patch < 0.35, 1, 2))
    cv = Canvas(TILE, TILE)
    base = [GROUND[3], GROUND[4], GROUND[5]]
    for i in range(3):
        cv.fill(level == i, base[i])
    blade = [(GROUND[4], GROUND[5]), (GROUND[5], GROUND[6]), (GROUND[6], GROUND[7])]
    for k in range(230):
        x, y = int(rnd("bx", v, k) * TILE), int(rnd("by", v, k) * TILE)
        lv = level[y % TILE, x % TILE]
        if rnd("bz", v, k) < 0.25:
            lv = max(0, lv - 1)
        body, tip = blade[lv]
        h = 2 + int(rnd("bh", v, k) * 2)
        lean = 0 if rnd("bl", v, k) < 0.5 else (1 if rnd("bm", v, k) < 0.5 else -1)
        put_w(cv, x, y + 1, GROUND[max(1, lv + 1)])
        for i in range(h):
            put_w(cv, x + (lean if i == h - 1 else 0), y - i, tip if i == h - 1 else body)
    for k in range(40):
        put_w(cv, int(rnd("sx", v, k) * TILE), int(rnd("sy", v, k) * TILE), GROUND[2])
    return cv.image()


def put_w(cv, x, y, c):
    cv.a[y % cv.h, x % cv.w] = rgb(c) + (255,)


def flower_patch(img, x, y, kind, n=8, spread=8):
    c, d = FLOWER[kind]
    for k in range(n):
        px = int(x + (rnd("fp", x, y, k) - 0.5) * spread * 2)
        py = int(y + (rnd("fq", x, y, k) - 0.5) * spread)
        for dx, dy, col in ((0, 0, c), (0, 1, d), (-1, 1, GROUND[6]), (1, 2, GROUND[5])):
            if 0 <= px + dx < img.width and 0 <= py + dy < img.height:
                img.putpixel((px + dx, py + dy), rgb(col) + (255,))


def grass_clump(img, x, y, size=1.0, seed=0):
    """A bright tall clump of blades fanning out."""
    n = int(7 * size) + 3
    for j in range(n):
        f = j / (n - 1) - 0.5
        h = int((5 + rnd("ch", seed, j) * 6) * size * (1 - abs(f) * 0.8))
        for i in range(h):
            c = GROUND[min(8, 4 + (i * 5) // max(h, 1))]
            px = int(x + f * 8 * size + f * i * 0.9)
            py = y - i
            if 0 <= px < img.width and 0 <= py < img.height:
                img.putpixel((px, py), rgb(c) + (255,))


# ------------------------------------------------------------------ path
def flagstone_path(img, pts, half=11, W=None, H=None):
    """Irregular flagstones round scattered seeds, dark joints, each stone
    lit on its upper left; grass creeping into the joints and the rim."""
    W, H = img.size
    a = np.asarray(img).copy()
    mask = np.zeros((H, W), bool)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for t in np.linspace(0, 1, 30):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            hw = half + 1.5 * math.sin(y / 7)
            mask |= disc(W, H, x, y, hw, hw * 0.8, 0.15, int(y), 5)
    ys, xs = np.nonzero(mask)
    seeds = []
    for k in range(600):
        i = int(rnd("seed", k) * len(xs))
        sx, sy = xs[i] + rnd("sj", k), ys[i] + rnd("sk", k)
        if all((sx - a_) ** 2 + ((sy - b_) * 1.35) ** 2 > 52 for a_, b_ in seeds):
            seeds.append((sx, sy))
    seeds = np.array(seeds)
    yy, xx = np.mgrid[0:H, 0:W]
    lab = np.zeros((H, W), int)
    py, px_ = yy[mask], xx[mask]
    dd = (px_[:, None] - seeds[None, :, 0]) ** 2 + ((py[:, None] - seeds[None, :, 1]) * 1.35) ** 2
    order = np.argsort(dd, axis=1)
    near = order[:, 0]
    d1 = np.sqrt(dd[np.arange(len(near)), near])
    d2 = np.sqrt(dd[np.arange(len(near)), order[:, 1]])
    lab[mask] = near + 1
    joint = np.zeros((H, W), bool)
    joint[mask] = (d2 - d1) < 1.4
    rim = mask & ~shifted(mask, 0, 1) | mask & ~shifted(mask, 0, -1) | mask & ~shifted(mask, 1, 0) | mask & ~shifted(mask, -1, 0)
    for s in range(len(seeds)):
        m = (lab == s + 1) & ~joint
        if not m.any():
            continue
        t = tones(m, light=1, shade=1)
        base = 3 + int(rnd("st", s) * 2.3)
        for ti, off in ((1, -1), (2, 0), (3, 1)):
            a[m & (t == ti)] = rgb(PATH[max(0, min(6, base + off))]) + (255,)
        ys_, xs_ = np.nonzero(m)
        for j in range(int(rnd("cr", s) * 3)):
            q = int(rnd("cj", s, j) * len(xs_))
            a[ys_[q], xs_[q]] = rgb(PATH[base - 1]) + (255,)
    a[joint] = rgb(PATH[0]) + (255,)
    a[joint & ((xx * 7 + yy * 3) % 5 == 0)] = rgb(GROUND[4]) + (255,)
    a[rim & ((xx * 5 + yy * 11) % 3 == 0)] = rgb(GROUND[5]) + (255,)
    return Image.fromarray(a, "RGBA")


# ------------------------------------------------------------------ fir
def _scale(cv, x, y, w, h, side, cols):
    """One drooping clump of needles: lit top rim, body, dark tip."""
    rim, body, tip = cols
    for j in range(h):
        half = (w / 2) * (1 - j / h) + 0.3
        cx = x + side * j * 0.55
        for px in range(int(round(cx - half)), int(round(cx + half)) + 1):
            c = rim if j == 0 else (tip if j == h - 1 else body)
            put(cv, px, y + j, c)


def fir(height=80, seed=0):
    """Tiers of drooping needle clumps over a dark core: lit yellow-green
    rims on the left, deep teal on the right, a dark band under each tier."""
    w = int(height * 0.72) + 10
    Hh = height + 6
    G = Hh - 3
    cv = Canvas(w, Hh)
    cx = w / 2
    tube(cv, [(cx, G), (cx, G - 16)], 3.4, 2.6, GREYBARK, seed, mat=2)
    n = max(4, round(height / 15))
    for i in range(n):                                   # bottom tier first
        f = i / (n - 1)
        bot = G - 9 - f * (height - 24)
        hw = height * 0.34 * (1 - f * 0.78) + 3
        top = bot - (height - 12) / n * 1.7
        # shadow of this tier on what is below
        tri = poly(w, Hh, [(cx, top + 2), (cx + hw, bot + 1), (cx - hw, bot + 1)])
        shadow = shifted(tri, 0, -3) & cv.body & ~tri
        cv.a[shadow] = rgb(FIR[1]) + (255,)
        cv.fill(poly(w, Hh, [(cx, top + 3), (cx + hw - 2, bot - 1), (cx - hw + 2, bot - 1)]), FIR[1], 3)
        rows = max(3, int((bot - top) / 3.2))
        for r_ in range(rows):
            g = (r_ + 1) / rows
            y = top + 1 + (bot - top - 3) * g ** 0.9
            half = hw * g
            k_n = max(1, int(half * 2 / 5.5))
            for k in range(k_n + 1):
                x = cx - half + 2 * half * k / k_n + (rnd("sx", seed, i, r_) - 0.5) * 2
                rel = (x - cx) / max(hw, 1)
                side = -1 if rel < -0.12 else (1 if rel > 0.12 else 0)
                lit = -rel * 1.1 + (0.35 if g > 0.55 else -0.25) + (rnd("sl", seed, i, r_, k) - 0.5) * 0.5
                if lit > 0.75:
                    cols = (FIR[8], FIR[6], FIR[4])
                elif lit > 0.2:
                    cols = (FIR[7], FIR[5], FIR[3])
                elif lit > -0.4:
                    cols = (FIR[5], FIR[4], FIR[2])
                else:
                    cols = (FIR[4], FIR[3], FIR[1])
                sw = 5 + int(rnd("sw", seed, i, r_, k) * 3)
                sh = 4 + (1 if g > 0.8 else 0) + int(rnd("sh", seed, i, r_, k) * 2)
                _scale(cv, x, int(y), sw, sh, side, cols)
        cv.mat[cv.body] = 3
    cv.outline(OUT)
    return cv.image(), G


# ------------------------------------------------------------------ gnarled trees
def _branch(cv, seed, x, y, ang, length, r, depth, maxd, ramp, tips, spread):
    pts = [(x, y)]
    a = ang
    for k in range(4):
        a += (rnd("tw", seed, depth, int(x * 7), int(y * 3), k) - 0.5) * 0.7
        x += math.cos(a) * length / 4
        y += math.sin(a) * length / 4
        pts.append((x, y))
    r1 = max(0.5, r * 0.62)
    tube(cv, pts, r, r1, ramp, seed + depth)
    if depth >= maxd or r1 < 0.7:
        tips.append((x, y, depth))
        for j in range(2):                               # twig ends
            ta = a + (j - 0.5) * 1.1
            tube(cv, [(x, y), (x + math.cos(ta) * 4, y + math.sin(ta) * 4 - 1)], 0.5, 0.5, ramp, grooves=False)
        return
    tips.append((x, y, depth))
    kids = 2 if rnd("k3", seed, depth, int(x)) < 0.75 else 3
    for c in range(kids):
        off = (c - (kids - 1) / 2) * spread * (1.2 if kids == 2 else 0.9)
        off += (rnd("sp", seed, depth, c, int(y)) - 0.5) * 0.5
        _branch(cv, seed, x, y, a + off, length * (0.62 + 0.18 * rnd("ln", seed, depth, c)), r1 * 0.95,
                depth + 1, maxd, ramp, tips, spread)


def gnarled(height=110, seed=0, canopy=None, width=None):
    """An old twisted tree: a thick S-bent trunk with a root flare, grooved
    bark lit from the upper left, crooked limbs ending in twigs; canopy
    'red' adds a crimson crown of leaf clumps."""
    Wd = width or int(height * 1.1)
    Hh = height + 8
    G = Hh - 4
    cv = Canvas(Wd, Hh)
    cx = Wd / 2
    ramp = BARK if canopy else GREYBARK if seed % 2 else BARK
    r0 = max(3.5, height / 12)
    fork = height * (0.42 if canopy else 0.36)
    phase = rnd("ph", seed) * 6
    amp = r0 * (0.8 + rnd("amp", seed))
    trunk = [(cx + amp * math.sin(k * 0.8 + phase) * (k / 5) + (rnd("lean", seed) - 0.5) * k * 2,
              G - 2 - fork * k / 5) for k in range(6)]
    # roots
    for k, side in enumerate((-1, -1, 1, 1, -1 if seed % 2 else 1)):
        L = r0 * (1.6 + 1.6 * rnd("rl", seed, k))
        y0 = G - r0 * (0.9 + 0.5 * rnd("ry", seed, k))
        sx = cx + side * r0 * 0.3
        tube(cv, [(sx, y0), (sx + side * L * 0.45, G - 2 - rnd("rh", seed, k) * 2),
                  (sx + side * L, G + 1 - rnd("re", seed, k) * 3)], r0 * 0.6, 0.8, ramp, seed + k)
    tube(cv, trunk, r0, r0 * 0.75, ramp, seed)
    tips = []
    x, y = trunk[-1]
    spread = 0.55 if canopy else 0.75
    mains = 3 if canopy else 2 + (seed % 2)
    for c in range(mains):
        off = (c - (mains - 1) / 2) * (0.75 if canopy else 1.0) + (rnd("mo", seed, c) - 0.5) * 0.4
        _branch(cv, seed * 7 + c, x, y, -math.pi / 2 + off, height * (0.3 if canopy else 0.33), r0 * 0.62, 1,
                3 if canopy else 5, ramp, tips, spread)
    # a crooked side limb low on the trunk
    if not canopy:
        mx, my = trunk[2]
        side = -1 if rnd("sl", seed) < 0.5 else 1
        _branch(cv, seed * 11, mx, my, -math.pi / 2 + side * 1.2, height * 0.2, r0 * 0.4, 3, 5, ramp, tips, 0.7)
    if canopy:
        xs = [t[0] for t in tips if t[2] >= 2] or [cx]
        ys = [t[1] for t in tips if t[2] >= 2] or [G - height * 0.7]
        ccx, ccy = sum(xs) / len(xs), sum(ys) / len(ys)
        rx = max(xs) - min(xs) + 22
        ry = (max(ys) - min(ys)) * 0.8 + 16
        cl = []
        for k in range(int(rx * ry / 46)):
            ang = rnd("ca", seed, k) * 2 * math.pi
            rr = math.sqrt(rnd("cr", seed, k))
            cl.append((ccy + math.sin(ang) * rr * ry / 2, ccx + math.cos(ang) * rr * rx / 2, k))
        for (x, y, d) in tips:
            if d >= 2:
                cl.append((y - 3, x, 900 + len(cl)))
        cl.sort()
        for y, x, k in cl:
            lit = -(x - ccx) / (rx / 2) * 0.55 - (y - ccy) / (ry / 2) * 0.9 + (rnd("cv", seed, k) - 0.5) * 0.5
            cluster(cv, x, y, 5 + 3 * rnd("cz", seed, k), RED, lit, seed * 1000 + k)
    cv.outline(OUT)
    return cv.image(), G


def leafy(height=60, seed=0):
    """A round leafy tree: olive leaf clumps lit on their tops, a short
    trunk below."""
    Wd, Hh = int(height * 1.2), height + 6
    G = Hh - 3
    cv = Canvas(Wd, Hh)
    cx = Wd / 2
    tube(cv, [(cx, G), (cx + 1, G - height * 0.45)], 3.5, 2.5, BARK, seed)
    for k, side in enumerate((-1, 1)):
        tube(cv, [(cx, G - 2), (cx + side * 6, G + 1)], 2, 0.8, BARK, seed)
    cy = G - height * 0.62
    rx, ry = Wd * 0.4, height * 0.33
    cl = []
    for k in range(int(rx * ry / 14)):
        ang = rnd("la", seed, k) * 2 * math.pi
        rr = math.sqrt(rnd("lr", seed, k))
        cl.append((cy + math.sin(ang) * rr * ry, cx + math.cos(ang) * rr * rx, k))
    cl.sort()
    for y, x, k in cl:
        lit = -(x - cx) / rx * 0.6 - (y - cy) / ry * 1.0 + (rnd("lv", seed, k) - 0.5) * 0.5
        cluster(cv, x, y, 4.5 + 2 * rnd("lz", seed, k), LEAF, lit, seed * 1000 + k)
    cv.outline(OUT)
    return cv.image(), G


def fern(seed=0, size=1.0):
    w, h = int(26 * size), int(16 * size)
    cv = Canvas(w, h)
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.42 + (rnd("fa", seed, k) - 0.5) * 0.2
        L = (8 + 4 * rnd("fl", seed, k)) * size
        x, y = w / 2, h - 2
        for j in range(int(L)):
            bend = j / L
            px = x + math.cos(a) * j + math.cos(a) * bend * 2
            py = y + math.sin(a) * j + bend * bend * 6
            c = LEAF[4] if j < L * 0.5 else LEAF[6] if k < 4 else LEAF[5]
            put(cv, px, py, c)
            if j % 2 == 0 and j > 1:
                put(cv, px - math.sin(a), py + 1, LEAF[3])
    cv.outline(OUT)
    return cv.image(), h - 2

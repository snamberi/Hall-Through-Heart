"""Style 1: moody dark fantasy. Night in Gloomwood: jagged dark firs and a
dead gnarled tree, mossy earth with roots and fallen leaves, a mud path with
puddles, a stone-and-timber house under a steep slate roof, a hooded
traveller about 4 heads tall. Muted, cool colours; outlines in each
material's own darkest tone; the light comes from the window, a lantern,
fireflies and the goblin's eyes (stepped pools, no smooth gradient)."""
import math

import numpy as np
from PIL import Image

from kit import Canvas, rnd, rgb, tones, disc, poly, line_mask, shifted

NAME, TITLE = "moody", "1  Moody dark fantasy"
TILE = 44

MOSS = ["141c1a", "1a2622", "22302a", "2c3c33", "3a4c3e"]
EARTH = ["17120f", "211a16", "2c241e", "3a3027", "4a3e32"]
LEAF = ["3a2218", "5a3220", "7a4a2a", "96643a", "b07e4a"]
STONE = ["1a1a22", "282a34", "383a46", "4c4e5c", "666878"]
FIR = ["0a1214", "101e22", "17292c", "213936", "33504a"]
BARK = ["120e10", "1e1818", "2e2626", "443a38", "5c504c"]
SLATE = ["12141c", "1c2030", "282d40", "363c54", "4a516c"]
TIMBER = ["140e0c", "201612", "30221a", "443226", "5a4434"]
PLASTER = ["2a2a2c", "3e3c3c", "524e4a", "666058", "7a7266"]
WARM = ["5a2a10", "a0501a", "e08a2a", "ffc050", "fff0b0"]
IRON = ["101014", "1c1c24", "2c2c38", "44445a", "60607a"]
CLOAK = ["101612", "18241c", "223228", "304436", "445a48"]
SKIN = ["3a2422", "6a4434", "9a6a50", "c08e6c", "d8ac88"]
PUDDLE = ["1a2230", "26324a", "34465e", "4a6280", "7090b0"]
OUT = "0c0a0e"


# ---------------------------------------------------------------- ground
def tile(v):
    cv = Canvas(TILE, TILE)
    cv.fill(np.ones((TILE, TILE), bool), MOSS[2])
    yy, xx = np.mgrid[0:TILE, 0:TILE]
    # soft darker earth showing through, a shape inside the tile
    if v % 3 == 0:
        m = disc(TILE, TILE, 14 + 16 * rnd("e", v), 14 + 16 * rnd("e", v, 1), 8, 4, 0.1, rnd(v), 4)
        cv.fill(m, EARTH[3])
        cv.fill(m & ~shifted(m, 0, -1), MOSS[1])
    # a root crossing, lit along its top
    if v in (4, 7, 10):
        x0 = 4 + 10 * rnd("r", v)
        pts = [(x0 + k * 6, 30 - 10 * math.sin(k / 1.6 + v) + 4 * rnd("r", v, k)) for k in range(6)]
        m = line_mask(TILE, TILE, pts, 2)
        m &= (xx > 2) & (xx < TILE - 3)
        cv.fill(m, BARK[2])
        cv.fill(m & ~shifted(m, 0, -1), BARK[3])
        cv.fill(m & ~shifted(m, 0, 1), BARK[1])
    # fallen leaves: small two-tone pairs in a drift
    nl = 2 + int(rnd("nl", v) * 4) if v % 2 else 1
    for k in range(nl):
        x, y = 4 + int(rnd("l", v, k) * 34), 4 + int(rnd("l", v, k, 1) * 34)
        c = LEAF[2 + int(rnd("lc", v, k) * 2)]
        cv.px(x, y, c)
        cv.px(x + 1, y, LEAF[1])
    # dead grass tufts
    for k in range(1 + v % 3):
        x, y = 5 + int(rnd("t", v, k) * 32), 6 + int(rnd("t", v, k, 1) * 32)
        cv.rows("""
        a.b.a
        .aba.
        """, x, y, {"a": MOSS[3], "b": "5a5a40"})
    if v == 11:
        cv.rows("""
        .cd.
        cddb
        """, 20, 22, {"c": STONE[3], "d": STONE[2], "b": STONE[1]})
    return cv.image()


def overlay(img):
    """The trampled clearing and a mud path with puddles."""
    W, H = img.size
    a = np.asarray(img).copy()
    yy, xx = np.mgrid[0:H, 0:W]
    clear = np.zeros((H, W), bool)
    for cx, cy, rx, ry in [(250, 210, 165, 92), (380, 250, 120, 78), (160, 240, 90, 58)]:
        ang = np.arctan2(yy - cy, xx - cx)
        k = 1 + 0.08 * np.sin(ang * 11) + 0.05 * np.sin(ang * 23 + 2)
        clear |= ((xx - cx) / (rx * k)) ** 2 + ((yy - cy) / (ry * k)) ** 2 < 1
    a[clear] = rgb(MOSS[1]) + (255,)
    bare = np.zeros((H, W), bool)
    for k in range(26):
        cx, cy = 100 + rnd("bp", k) * 400, 130 + rnd("bp", k, 1) * 200
        bare |= disc(W, H, cx, cy, 10 + 18 * rnd("bp", k, 2), 5 + 8 * rnd("bp", k, 3), 0.18, k, 6)
    bare &= clear
    a[bare] = rgb(EARTH[2]) + (255,)
    a[bare & ~shifted(bare, 0, -1)] = rgb(EARTH[1]) + (255,)
    for k in range(60):                      # dead stalks left in the trampled ground
        x, y = int(100 + rnd("ds", k) * 420), int(130 + rnd("ds", k, 1) * 200)
        if clear[y, x]:
            a[y, x] = rgb("4a4a34") + (255,)
            a[y - 1, x + 1] = rgb("5a5a40") + (255,)
    px = lambda y: 218 + 60 * ((y - 176) / 184) ** 2 + 6 * np.sin((y - 176) / 9)
    path = np.zeros((H, W), bool)
    for y in range(170, H):
        cx, half = px(y), 11 + 3 * (y - 176) / 184 + 1.5 * math.sin(y / 4.0)
        path[y, int(cx - half):int(cx + half)] = True
    a[path] = rgb(EARTH[1]) + (255,)
    a[path & ~shifted(path, 0, -1)] = rgb(EARTH[0]) + (255,)
    for k, y in enumerate((214, 262, 318)):
        m = disc(W, H, px(y) + (rnd("pv", k) - 0.5) * 6, y, 7 + 3 * rnd("pw", k), 2.2, 0.12, k, 5) & path
        a[m] = rgb(PUDDLE[1]) + (255,)
        rim = m & ~shifted(m, 0, -1)
        a[rim] = rgb(PUDDLE[3]) + (255,)
        ys, xs = np.nonzero(m)
        if len(xs):                              # one glint of the sky
            a[ys.min() + 1, xs.min() + 2] = rgb(PUDDLE[4]) + (255,)
    return Image.fromarray(a, "RGBA")


# ---------------------------------------------------------------- trees
def fir(scale=1.0, seed=0):
    """Jagged tiers of drooping needles, leaning a little, moonlit on the left."""
    W, H, G = 64, 104, 98
    cv = Canvas(W, H)
    cx = 32
    trunk = poly(W, H, [(cx - 3, G - 14), (cx + 3, G - 14), (cx + 5, G), (cx - 5, G)])
    cv.paint(trunk, BARK, light=1, shade=2)
    tiers = 5
    for i in range(tiers):
        bot = G - 10 - i * 14 * scale
        hw = (25 - i * 4.4) * scale
        top = bot - 22 * scale
        lean = i * 0.8 + (rnd("lean", seed) - 0.5) * 2
        pts = [(cx + lean, top)]
        n = 6
        for k in range(1, n + 1):               # left flank, a spike outward each step
            t = k / n
            pts.append((cx + lean - hw * t - (2.5 if k % 2 else 0) * t, top + (bot - top) * t - (1 if k % 2 else 0)))
        nb = max(4, int(hw / 3.2))
        for k in range(nb + 1):                  # the hem: drooping needle points
            x = cx + lean - hw + 2 * hw * k / nb
            y = bot + (3.5 + 2 * rnd("h", seed, i, k) if k % 2 else -0.5)
            pts.append((x, y))
        for k in range(n, 0, -1):
            t = k / n
            pts.append((cx + lean + hw * t + (2.5 if k % 2 else 0) * t, top + (bot - top) * t - (1 if k % 2 else 0)))
        m = poly(W, H, pts)
        t = tones(m, light=1, shade=3, deep=1)
        cv.paint(m, FIR, t=t)
        cv.edge_line(m, FIR[0])
    cv.outline(OUT)
    return cv.image(), G


def dead_tree(seed=1):
    """A gnarled dead tree: a twisted trunk forking into bare crooked limbs."""
    W, H, G = 96, 110, 104
    cv = Canvas(W, H)
    cx = 48
    limbs = []

    def branch(x, y, ang, length, width, depth):
        pts = [(x, y)]
        a = ang
        for k in range(4):
            a += (rnd("b", seed, depth, x, k) - 0.5) * 0.7
            x += math.cos(a) * length / 4
            y += math.sin(a) * length / 4
            pts.append((x, y))
        limbs.append((pts, width))
        if depth < 4:
            for side in (-1, 1):
                if depth < 2 or rnd("f", seed, depth, side, int(x)) < 0.75:
                    branch(x, y, a + side * (0.35 + 0.45 * rnd("g", seed, depth, side, int(y))),
                           length * (0.58 + 0.12 * rnd("l", seed, depth, side)), max(1, width * 0.58), depth + 1)
            if depth == 1:                       # a stub where a limb broke off
                branch(x, y, a - 0.2, length * 0.25, max(1, width * 0.7), 5)

    branch(cx, G - 2, -math.pi / 2 - 0.08, 40, 9, 0)
    for pts, w in limbs:
        m = line_mask(W, H, pts, w)
        cv.paint(m, BARK, light=1, shade=max(1, int(w // 3)))
    roots = [[(cx, G - 4), (cx - 10, G - 1), (cx - 16, G + 1)], [(cx, G - 4), (cx + 9, G - 1), (cx + 15, G + 1)]]
    for pts in roots:
        cv.paint(line_mask(W, H, pts, 3), BARK, light=1, shade=1)
    cv.outline(OUT)
    return cv.image(), G


def bush():
    W, H, G = 48, 40, 36
    cv = Canvas(W, H)
    for k, (x, y, r) in enumerate([(16, 28, 8), (30, 27, 9), (23, 22, 9), (36, 31, 6), (12, 32, 6)]):
        m = disc(W, H, x, y, r, r * 0.85, 0.22, k, 9)
        cv.paint(m, MOSS, light=1, shade=3, deep=1)
        cv.edge_line(m, MOSS[0])
    for x, y in ((20, 24), (31, 29), (26, 20)):
        cv.px(x, y, "7a1e2a")
        cv.px(x + 1, y, "4a1018")
    cv.outline(OUT)
    return cv.image(), G


# ---------------------------------------------------------------- house
def house():
    W, H, G = 256, 256, 248
    cv = Canvas(W, H)
    L, R = 84, 172
    wall_top = G - 52
    # rough stone lower wall
    stone = np.zeros((H, W), bool)
    stone[G - 24:G, L:R] = True
    cv.fill(stone, STONE[1], 2)
    y = G - 24
    row = 0
    while y < G:
        h = 6 + int(rnd("sh", row) * 3)
        x = L + (row % 2) * 5
        k = 0
        while x < R:
            w = 8 + int(rnd("sw", row, k) * 8)
            m = np.zeros((H, W), bool)
            m[y + 1:min(G, y + h), max(L, x + 1):min(R, x + w)] = True
            m &= ~(shifted(m, 1, 1) ^ m) | m  # keep
            t = tones(m, light=1, shade=1)
            cv.paint(m, STONE, t=t, mat=2)
            x += w
            k += 1
        y += h
        row += 1
    # dark plank upper wall with a timber frame
    up = np.zeros((H, W), bool)
    up[wall_top:G - 24, L:R] = True
    yy, xx = np.mgrid[0:H, 0:W]
    cv.fill(up, PLASTER[1], 3)
    cv.fill(up & ((xx - L) % 7 == 0), PLASTER[0], 3)
    cv.fill(up & (xx < L + 22) & ((xx - L) % 7 != 0), PLASTER[2], 3)
    for x0 in (L, L + 42, R - 5):
        m = up & (xx >= x0) & (xx < x0 + 5)
        cv.paint(m, TIMBER, light=1, shade=1, mat=4)
    beam = np.zeros((H, W), bool)
    beam[G - 27:G - 23, L - 2:R + 2] = True
    cv.paint(beam, TIMBER, light=1, shade=1, mat=4)
    cross = line_mask(W, H, [(L + 5, wall_top + 4), (L + 42, G - 27)], 3) & up
    cv.paint(cross, TIMBER, light=1, shade=1, mat=4)
    # heavy door with iron straps
    dl, dr, dt = 104, 122, G - 34
    door = poly(W, H, [(dl, G), (dl, dt + 4), (dl + 3, dt), (dr - 3, dt), (dr, dt + 4), (dr, G)])
    cv.paint(door, TIMBER, light=1, shade=2, mat=4)
    cv.fill(door & ((xx - dl) % 4 == 3), TIMBER[1], 4)
    for yy0 in (dt + 7, G - 9):
        cv.fill(door & (yy >= yy0) & (yy < yy0 + 2), IRON[2], 5)
        cv.fill(door & (yy == yy0), IRON[3], 5)
    cv.px(dr - 4, G - 18, IRON[4])
    # small window, warm light behind bars
    wl, wr, wt, wb = 140, 156, wall_top + 8, wall_top + 22
    win = np.zeros((H, W), bool)
    win[wt:wb, wl:wr] = True
    cv.fill(win, WARM[2], 6)
    cv.fill(win & (xx < wl + 6) & (yy < wt + 6), WARM[4], 6)
    cv.fill(win & ((xx + yy) % 9 < 3), WARM[3], 6)
    cv.fill(win & ((xx == (wl + wr) // 2) | (yy == (wt + wb) // 2)), TIMBER[1], 4)
    frame = np.zeros((H, W), bool)
    frame[wt - 2:wb + 2, wl - 2:wr + 2] = True
    cv.paint(frame & ~win, TIMBER, light=1, shade=1, mat=4)
    # steep slate roof: irregular shingles, a few missing, moss in the gaps
    rl, rr, rt, rb = L - 12, R + 12, wall_top - 70, wall_top + 6
    roof = poly(W, H, [(rl + 8, rt), (rr - 8, rt), (rr, rb), (rl, rb)])
    cv.fill(roof, SLATE[0], 7)
    y = rt
    row = 0
    while y < rb:
        x = rl - (row % 2) * 4
        k = 0
        while x < rr:
            w = 7 + int(rnd("slw", row, k) * 4)
            if rnd("miss", row, k) > 0.06:
                m = roof & (yy >= y) & (yy < y + 5) & (xx >= x + 1) & (xx < x + w)
                t = tones(m, light=1, shade=1)
                t[(m) & (xx > rr - 28) & (t >= 2)] -= 1
                cv.paint(m, SLATE, t=t, mat=7)
                if rnd("moss", row, k) < 0.12:
                    cv.fill(m & (yy == y + 4), MOSS[3], 7)
            x += w
            k += 1
        y += 5
        row += 1
    ridge = poly(W, H, [(rl + 6, rt - 3), (rr - 6, rt - 3), (rr - 8, rt + 1), (rl + 8, rt + 1)])
    cv.paint(ridge, SLATE, light=1, shade=1, mat=7)
    # the eave's deep shadow on the wall
    cv.fill(up & (yy < wall_top + 5) & (cv.mat == 3), PLASTER[0], 3)
    # a crooked stone chimney
    ch = poly(W, H, [(R - 30, rt - 14), (R - 18, rt - 16), (R - 17, rt + 26), (R - 29, rt + 26)])
    cv.fill(ch, STONE[1], 2)
    for k in range(9):
        m = ch & (yy >= rt - 15 + k * 5) & (yy < rt - 11 + k * 5)
        cv.paint(m, STONE, light=1, shade=1, mat=2)
    cv.outline({2: STONE[0], 3: PLASTER[0], 4: TIMBER[0], 5: IRON[0], 6: TIMBER[0], 7: SLATE[0], "default": OUT})
    return cv.image(), G, (wl + wr) // 2, (wt + wb) // 2


# ---------------------------------------------------------------- props
def gravestone():
    cv = Canvas(16, 20)
    m = poly(16, 20, [(3, 18), (3, 5), (5, 2), (10, 2), (12, 5), (12, 18)])
    cv.paint(m, STONE, light=1, shade=2)
    cv.rows("""
    .a.
    aaa
    .a.
    .a.
    """, 6, 6, {"a": STONE[0]})
    cv.fill(m & (np.mgrid[0:20, 0:16][0] > 15), MOSS[3])
    cv.outline(STONE[0])
    return cv.image(), 18


def lantern():
    cv = Canvas(12, 30)
    yy, xx = np.mgrid[0:30, 0:12]
    post = (xx >= 5) & (xx <= 6) & (yy >= 8) & (yy < 28)
    cv.paint(post, TIMBER, light=1, shade=1, mat=4)
    cv.paint((yy >= 27) & (yy < 29) & (xx >= 3) & (xx <= 8), TIMBER, light=1, shade=1, mat=4)
    cage = (xx >= 3) & (xx <= 8) & (yy >= 1) & (yy < 8)
    cv.fill(cage, IRON[1], 5)
    cv.fill(cage & (xx >= 4) & (xx <= 7) & (yy >= 2) & (yy < 7), WARM[3], 6)
    cv.px(5, 3, WARM[4])
    cv.outline({4: TIMBER[0], 5: IRON[0], 6: IRON[0], "default": OUT})
    return cv.image(), 28


def stump():
    cv = Canvas(22, 16)
    body = poly(22, 16, [(3, 14), (4, 5), (17, 5), (18, 14), (20, 15), (1, 15)])
    cv.paint(body, BARK, light=1, shade=2)
    top = disc(22, 16, 10.5, 5, 7, 2.5)
    cv.fill(top, LEAF[2])
    cv.fill(disc(22, 16, 10.5, 5, 4, 1.4), LEAF[3])
    cv.px(10, 5, LEAF[1])
    axe = line_mask(22, 16, [(13, 4), (18, 0)], 1)
    cv.fill(axe, TIMBER[3])
    cv.rows("""
    ii
    iI
    """, 17, 0, {"i": IRON[2], "I": IRON[4]})
    cv.outline(OUT)
    return cv.image(), 15


def mushrooms():
    cv = Canvas(16, 12)
    cv.rows("""
    ..aAAa.......
    .aAaaaa..aa..
    aaaaaaab.aAa.
    ..sSs....sS..
    ..sSs....sS..
    """, 1, 3, {"a": "6a7a8a", "A": "9ab0c0", "b": "3a4a5a", "s": "8a8a90", "S": "b0b0b8"})
    cv.outline(OUT)
    return cv.image(), 9


# ---------------------------------------------------------------- figures
HERO = """
......xxxx.....
.....xcCCcx....
....xcCCcccx...
...xcCCcccccx..
...xcCcxkkkcx..
..xcCcxkssssx..
..xccxksseses..
..xccxkkssss...
..xcccxkkkk....
..xcccc.kk.....
.xcccCCcccx....
.xccCCCccccx...
xcccCCcccccx.M.
xccCCccccccxMm.
xccCcccccccxm..
xcccctttttcxm..
xcccccctyccx...
xcccccccccccx..
.xcccccccccx...
.xccccxxcccx...
.xccccx.xccx...
..xcccx..xcx...
...xpx...xpx...
...xpx...xpx...
...xpx...xpx...
...xpp...xpp...
...ffff..ffff..
..fffff..fffff.
"""


def hero():
    cv = Canvas(24, 34)
    cv.rows(HERO, 4, 33 - 28, {"x": CLOAK[1], "c": CLOAK[2], "C": CLOAK[3], "k": SKIN[1], "s": SKIN[2],
                               "e": "c8d0d8", "t": TIMBER[2], "y": "8a7a50", "M": IRON[4], "m": IRON[2],
                               "p": TIMBER[1], "f": TIMBER[0]})
    cv.outline(OUT)
    return cv.image(), 32


def goblin_colour(r, g, b, edge, is_outline):
    if is_outline and edge:
        return rgb(OUT)
    import colorsys
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if (h < 0.05 or h > 0.95) and s > 0.5:
        return (255, 70, 50)
    r2, g2, b2 = colorsys.hls_to_rgb(h, l * 0.7, s * 0.6)
    return (int(r2 * 255), int(g2 * 255), int(b2 * 255))


# ---------------------------------------------------------------- scene
def trees():
    a1, g1 = fir(1.0, 1)
    a2, g2 = fir(0.8, 2)
    b, gb = dead_tree()
    return {"a": (a1, g1), "s": (a2, g2), "b": (b, gb)}


def props():
    return [(gravestone(), (150, 205)), (gravestone(), (128, 214)), (lantern(), (262, 186)),
            (stump(), (330, 178)), (mushrooms(), (120, 250))]


SHADOW = (0, 0, 0, 90)
GLOW = ("6a9a6a", "d0ffb0")


def post(img, lights):
    a = np.asarray(img).astype(float)
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    light = np.zeros((H, W, 3))
    for (x, y), r, col, k in lights:
        d = np.hypot(xx - x, (yy - y) * 1.25) / r
        band = np.where(d < 0.35, 1.0, np.where(d < 0.6, 0.7, np.where(d < 0.82, 0.42, np.where(d < 1.0, 0.18, 0.0)))) * k
        light += band[..., None] * np.array(col)
    mult = np.array([0.74, 0.8, 1.0]) + light * 1.0
    a[..., :3] = np.clip(a[..., :3] * mult, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def lights(window, lantern_at, goblin_eye, glows):
    out = [(window, 64, (1.0, 0.7, 0.35), 1.0), (lantern_at, 50, (1.0, 0.75, 0.4), 1.0),
           (goblin_eye, 14, (1.0, 0.25, 0.15), 0.7)]
    out += [((x, y), 13, (0.6, 1.0, 0.55), 0.6) for x, y in glows]
    return out

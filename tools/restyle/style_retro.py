"""Style 5: limited retro palette. Every pixel is one of 16 fixed colours
(DawnBringer's DB16); shading steps through ordered 2x2 checker dither
instead of more tones; chunky, simple shapes with a dark outline: big round
trees, plain pines, a red-roofed cottage with a blue window, a small bold
hero."""
import math

import numpy as np
from PIL import Image

from kit import Canvas, rnd, rgb, tones, disc, poly, line_mask, shifted
import heroes

NAME, TITLE = "retro", "5  Limited retro palette (16 colours)"
TILE = 44

# DawnBringer 16
INK, PLUM, NAVY, GREY, BROWN, DGREEN, RED, OLIVE = "140c1c", "442434", "30346d", "4e4a4e", "854c30", "346524", "d04648", "757161"
BLUE, ORANGE, SILVER, LGREEN, PEACH, CYAN, YELLOW, WHITE = "597dce", "d27d2c", "8595a1", "6daa2c", "d2aa99", "6dc2ca", "dad45e", "deeed6"
DB16 = [INK, PLUM, NAVY, GREY, BROWN, DGREEN, RED, OLIVE, BLUE, ORANGE, SILVER, LGREEN, PEACH, CYAN, YELLOW, WHITE]


def shade(cv, m, dark, mid, light, dither=True):
    """Three colours, the steps between them dithered: dark on the lower
    right, light on the upper left, a checker band at each boundary."""
    t = tones(m, light=3, shade=3)
    yy, xx = np.mgrid[0:cv.h, 0:cv.w]
    chk = (xx + yy) % 2 == 0
    cv.fill(m, mid)
    cv.fill(m & (t <= 1), dark)
    cv.fill(m & (t >= 3), light)
    if dither:
        t2 = tones(m, light=5, shade=5)
        cv.fill(m & (t2 <= 1) & (t > 1) & chk, dark)
        cv.fill(m & (t2 >= 3) & (t < 3) & chk, light)


def tile(v):
    cv = Canvas(TILE, TILE)
    cv.fill(np.ones((TILE, TILE), bool), DGREEN)
    for k in range(2 + v % 3):                      # sparse dithered grass specks
        x, y = 3 + int(rnd("g", v, k) * 36), 3 + int(rnd("g", v, k, 1) * 36)
        cv.rows("""
        a.a
        .a.
        """, x, y, {"a": LGREEN})
    if v in (8, 9, 10):
        x, y = 8 + int(rnd("f", v) * 26), 8 + int(rnd("f", v, 1) * 26)
        cv.rows("""
        .r.
        ryr
        .r.
        """, x, y, {"r": [RED, WHITE, YELLOW][v - 8], "y": YELLOW if v != 10 else ORANGE})
    return cv.image()


def overlay(img):
    W, H = img.size
    a = np.asarray(img).copy()
    yy, xx = np.mgrid[0:H, 0:W]
    clear = np.zeros((H, W), bool)
    for cx, cy, rx, ry in [(250, 210, 165, 92), (380, 250, 120, 78), (160, 240, 90, 58)]:
        clear |= disc(W, H, cx, cy, rx, ry, 0.05, 1, 9)
    chk = (xx + yy) % 2 == 0
    rim = clear & ~(shifted(clear, 2, 2) & shifted(clear, -2, -2) & shifted(clear, 2, -2) & shifted(clear, -2, 2))
    a[clear & ~rim] = rgb(LGREEN) + (255,)
    a[rim & chk] = rgb(LGREEN) + (255,)          # the edge dithered into the dark grass
    for k in range(50):
        x, y = int(100 + rnd("cs", k) * 420), int(130 + rnd("cs", k, 1) * 200)
        if clear[y, x] and not rim[y, x]:
            a[y, x] = rgb(DGREEN) + (255,)
            a[y, x + 2] = rgb(DGREEN) + (255,)
            a[y + 1, x + 1] = rgb(DGREEN) + (255,)
    path = np.zeros((H, W), bool)
    px = lambda y: 218 + 60 * ((y - 176) / 184) ** 2 + 6 * math.sin((y - 176) / 9)
    for y in range(170, H):
        cx, half = px(y), 11 + 3 * (y - 176) / 184
        path[y, int(cx - half):int(cx + half)] = True
    a[path] = rgb(YELLOW) + (255,)
    edge_r = path & ~shifted(path, 3, 0)
    a[edge_r & chk] = rgb(ORANGE) + (255,)
    a[path & ~shifted(path, 1, 0)] = rgb(ORANGE) + (255,)
    a[path & ~shifted(path, -1, 0)] = rgb(BROWN) + (255,)
    return Image.fromarray(a, "RGBA")


def round_tree():
    W, H, G = 64, 92, 88
    cv = Canvas(W, H)
    cx = 32
    trunk = poly(W, H, [(cx - 4, 50), (cx + 4, 50), (cx + 4, G - 2), (cx + 7, G), (cx - 7, G), (cx - 4, G - 2)])
    shade(cv, trunk, PLUM, BROWN, ORANGE, dither=False)
    crown = disc(W, H, cx, 36, 26, 24, 0.07, 2, 8)
    shade(cv, crown, INK, DGREEN, LGREEN)
    for x, y in ((cx - 10, 26), (cx + 4, 20), (cx - 2, 34)):
        cv.rows("""
        aa
        a.
        """, x, y, {"a": YELLOW})
    cv.outline(INK)
    return cv.image(), G


def pine(scale=1.0):
    W, H, G = 48, 92, 88
    cv = Canvas(W, H)
    cx = 24
    yy, xx = np.mgrid[0:H, 0:W]
    trunk = (xx >= cx - 2) & (xx < cx + 2) & (yy >= G - 10) & (yy < G)
    cv.fill(trunk, BROWN)
    cv.fill(trunk & (xx >= cx + 1), PLUM)
    for i in range(3):
        bot = G - 8 - i * 18 * scale
        hw = (20 - i * 5) * scale
        top = bot - 26 * scale
        tri = poly(W, H, [(cx, top), (cx + hw, bot), (cx + hw - 3, bot + 2), (cx - hw + 3, bot + 2), (cx - hw, bot)])
        shade(cv, tri, INK, DGREEN, LGREEN)
    cv.outline(INK)
    return cv.image(), G


def bush():
    W, H, G = 34, 24, 21
    cv = Canvas(W, H)
    m = disc(W, H, 17, 15, 14, 8, 0.1, 3, 6)
    shade(cv, m, INK, DGREEN, LGREEN)
    cv.px(12, 11, RED)
    cv.px(20, 13, RED)
    cv.outline(INK)
    return cv.image(), G


def house():
    W, H, G = 256, 256, 248
    cv = Canvas(W, H)
    yy, xx = np.mgrid[0:H, 0:W]
    chk = (xx + yy) % 2 == 0
    L, R = 88, 168
    wall_top = G - 44
    wall = (yy >= wall_top) & (yy < G) & (xx >= L) & (xx < R)
    cv.fill(wall, WHITE)
    cv.fill(wall & (xx >= R - 14), PEACH)
    cv.fill(wall & (xx >= R - 18) & (xx < R - 14) & chk, PEACH)
    base = wall & (yy >= G - 6)
    cv.fill(base, SILVER)
    cv.fill(base & ((yy == G - 3) | ((xx - L + (yy > G - 3) * 4) % 8 == 0)), GREY)
    for x0 in (L, R - 4):
        cv.fill(wall & ~base & (xx >= x0) & (xx < x0 + 4), BROWN)
    door = (yy >= G - 28) & (yy < G) & (xx >= 104) & (xx < 120)
    cv.fill(door, BROWN)
    cv.fill(door & (xx >= 116), PLUM)
    cv.fill(door & ((xx - 104) % 4 == 3), PLUM)
    cv.px(115, G - 14, YELLOW)
    win = (yy >= wall_top + 10) & (yy < wall_top + 24) & (xx >= 136) & (xx < 152)
    cv.fill(win, BLUE)
    cv.fill(win & (yy < wall_top + 15), CYAN)
    cv.fill(win & ((xx == 144) | (yy == wall_top + 17)), BROWN)
    cv.px(138, wall_top + 12, WHITE)
    cv.px(139, wall_top + 12, WHITE)
    cv.px(138, wall_top + 13, WHITE)
    rl, rr, rt, rb = L - 10, R + 10, wall_top - 48, wall_top + 4
    roof = poly(W, H, [(rl + 8, rt), (rr - 8, rt), (rr, rb), (rl, rb)])
    cv.fill(roof, RED)
    for r_ in range((rb - rt) // 6 + 1):
        y0 = rt + r_ * 6
        cv.fill(roof & (yy == y0 + 5), PLUM)
        cv.fill(roof & (yy > y0) & (yy < y0 + 5) & ((xx - rl + (r_ % 2) * 5) % 10 == 0), PLUM)
        cv.fill(roof & (yy == y0 + 1) & ((xx - rl + (r_ % 2) * 5) % 10 > 1) & ((xx - rl + (r_ % 2) * 5) % 10 < 5), ORANGE)
    cv.fill(roof & (xx > rr - 18) & chk & (cv.a[..., 0] == rgb(RED)[0]), PLUM)
    cv.fill(wall & (yy < wall_top + 4), SILVER)
    cv.fill(wall & (yy >= wall_top + 4) & (yy < wall_top + 6) & chk, SILVER)
    ch = (yy >= rt - 12) & (yy < rt + 8) & (xx >= R - 30) & (xx < R - 20)
    cv.fill(ch, SILVER)
    cv.fill(ch & (xx >= R - 23), GREY)
    cv.outline(INK)
    return cv.image(), G, 144, wall_top + 17


def barrel():
    cv = Canvas(14, 16)
    m = poly(14, 16, [(3, 1), (10, 1), (12, 5), (12, 11), (10, 15), (3, 15), (1, 11), (1, 5)])
    shade(cv, m, PLUM, BROWN, ORANGE)
    yy, xx = np.mgrid[0:16, 0:14]
    cv.fill(m & ((yy == 4) | (yy == 11)), GREY)
    cv.outline(INK)
    return cv.image(), 15


def chest():
    cv = Canvas(16, 14)
    yy, xx = np.mgrid[0:14, 0:16]
    m = (xx >= 1) & (xx < 15) & (yy >= 2) & (yy < 13)
    cv.fill(m, BROWN)
    cv.fill(m & (yy < 6), ORANGE)
    cv.fill(m & (yy == 6), PLUM)
    cv.fill(m & (xx >= 7) & (xx < 9) & (yy >= 5) & (yy < 9), YELLOW)
    cv.outline(INK)
    return cv.image(), 13


def rock():
    cv = Canvas(18, 12)
    m = poly(18, 12, [(2, 10), (4, 4), (8, 2), (13, 3), (16, 9), (15, 11), (3, 11)])
    shade(cv, m, GREY, SILVER, WHITE)
    cv.outline(INK)
    return cv.image(), 11


def mushroom():
    cv = Canvas(12, 12)
    cv.rows("""
    ..rrrr..
    .rwrrrr.
    rrrrrwrr
    .pppppp.
    ...ww...
    ...ww...
    """, 2, 3, {"r": RED, "w": WHITE, "p": PLUM})
    cv.outline(INK)
    return cv.image(), 9


def trees():
    return {"a": round_tree(), "s": pine(0.85), "b": pine(1.0)}


def props():
    return [(barrel(), (305, 175)), (chest(), (330, 178)), (rock(), (470, 262)), (mushroom(), (120, 250))]


def hero():
    return heroes.draw(heroes.THREE, {
        "h": RED, "H": ORANGE, "d": PLUM, "s": PEACH, "S": PEACH, "k": ORANGE, "o": INK, "w": WHITE,
        "c": BLUE, "C": CYAN, "x": NAVY, "t": BROWN, "T": ORANGE, "y": YELLOW, "p": NAVY, "P": BLUE,
        "f": PLUM, "F": BROWN, "M": WHITE, "m": SILVER}, INK)


def goblin_colour(r, g, b, edge, is_outline):
    if is_outline:
        return rgb(INK)

    def d(a, c):
        rm = (a[0] + c[0]) / 2
        return (2 + rm / 256) * (a[0] - c[0]) ** 2 + 4 * (a[1] - c[1]) ** 2 + (2 + (255 - rm) / 256) * (a[2] - c[2]) ** 2
    return min((rgb(c) for c in DB16), key=lambda c: d((r, g, b), c))


SHADOW = (20, 12, 28, 110)
GLOW = (YELLOW, WHITE)


def lights(*a):
    return []


def post(img, lights):
    """Snap the finished view to DB16: soft shadows and glows blend new
    colours, which a 16-colour game cannot show."""
    a = np.asarray(img).astype(int)
    pal = np.array([rgb(c) for c in DB16])
    flat = a[..., :3].reshape(-1, 1, 3)
    rm = (flat[..., 0] + pal[None, :, 0]) / 2
    d = ((2 + rm / 256) * (flat[..., 0] - pal[None, :, 0]) ** 2 + 4 * (flat[..., 1] - pal[None, :, 1]) ** 2
         + (2 + (255 - rm) / 256) * (flat[..., 2] - pal[None, :, 2]) ** 2)
    out = pal[d.argmin(1)].reshape(a.shape[0], a.shape[1], 3)
    res = np.dstack([out, a[..., 3]]).astype(np.uint8)
    return Image.fromarray(res, "RGBA")

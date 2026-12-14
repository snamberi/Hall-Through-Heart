"""Style 4: bold flat, no outlines. Shapes are read by colour alone: pines
of stacked straight-edged triangles split into a lit and a shaded half,
round trees with one crescent of shadow, flat ground fields with a few
dashes, a house of flat planes with a glowing window, a red-cloaked hero
with no outline, magenta glows on a deep teal night-dusk."""
import math

import numpy as np
from PIL import Image

from kit import Canvas, rnd, rgb, disc, poly, shifted
import heroes

NAME, TITLE = "flat", "4  Bold flat, no outlines"
TILE = 44

GROUND = ("1d3c46", "17323b", "25505a")      # base, mark, lighter mark
CLEAR = ("2b6466", "235558", "3a7a78")
PATH = ("d7a25e", "b9834a")
PINE = ("3c9a86", "1f5e5c", "2a7a70")         # lit half, shaded half, the seam
TREE = ("4fb08e", "2a6e66", "7cd0a4")
TRUNK = ("6a2c46", "4a1e36")
ROOF = ("e2626a", "a33a5a", "f08a7a")
WALL = ("ecdcc4", "b8a0a2")
DOOR = "4a2040"
WINDOW = ("ffd26a", "fff2b8")
CLOAK = ("d8445a", "9a2a4a")
STONE = ("8a8aa8", "5e5e80")
CRYSTAL = ("ff6ad0", "b03aa0", "ffd0f4")


def tile(v):
    cv = Canvas(TILE, TILE)
    cv.fill(np.ones((TILE, TILE), bool), GROUND[0])
    for k in range(1 + v % 3):                       # a few short dashes, all one way
        x, y = 4 + int(rnd("d", v, k) * 34), 4 + int(rnd("d", v, k, 1) * 36)
        for j in range(3 + k % 2):
            cv.px(x + j, y, GROUND[1] if k % 2 else GROUND[2])
    if v in (8, 9):
        x, y = 10 + int(rnd("f", v) * 24), 10 + int(rnd("f", v, 1) * 24)
        cv.px(x, y, CRYSTAL[0])
        cv.px(x + 1, y, CRYSTAL[1])
    return cv.image()


def overlay(img):
    W, H = img.size
    a = np.asarray(img).copy()
    yy, xx = np.mgrid[0:H, 0:W]
    clear = np.zeros((H, W), bool)
    for cx, cy, rx, ry in [(250, 210, 165, 92), (380, 250, 120, 78), (160, 240, 90, 58)]:
        # a polygonal clearing: straight facets, no wobble
        pts = [(cx + rx * math.cos(k * math.pi / 6 + 0.2), cy + ry * math.sin(k * math.pi / 6 + 0.2)) for k in range(12)]
        clear |= poly(W, H, pts)
    a[clear] = rgb(CLEAR[0]) + (255,)
    for k in range(40):
        x, y = int(100 + rnd("cd", k) * 420), int(130 + rnd("cd", k, 1) * 200)
        if clear[y, x] and clear[y, min(W - 1, x + 4)]:
            for j in range(4):
                a[y, x + j] = rgb(CLEAR[1] if k % 2 else CLEAR[2]) + (255,)
    # the path: straight segments, a flat lit side
    pts = [(218, 168), (222, 230), (238, 290), (262, 330), (280, 362)]
    left = [(x - 11 - i, y) for i, (x, y) in enumerate(pts)]
    right = [(x + 11 + i, y) for i, (x, y) in enumerate(pts)]
    path = poly(W, H, left + right[::-1])
    a[path] = rgb(PATH[0]) + (255,)
    lit = poly(W, H, [(x + 2, y) for x, y in right] + [(x + 6 + i, y) for i, (x, y) in enumerate(pts)][::-1])
    a[path & lit] = rgb(PATH[1]) + (255,)
    return Image.fromarray(a, "RGBA")


def pine(scale=1.0):
    W, H, G = 52, 96, 92
    cv = Canvas(W, H)
    cx = 26
    yy, xx = np.mgrid[0:H, 0:W]
    trunk = (xx >= cx - 2) & (xx < cx + 2) & (yy >= G - 10) & (yy < G)
    cv.fill(trunk, TRUNK[0])
    cv.fill(trunk & (xx >= cx), TRUNK[1])
    for i in range(3):
        bot = G - 7 - i * 20 * scale
        hw = (21 - i * 5) * scale
        top = bot - 32 * scale
        tri = poly(W, H, [(cx, top), (cx + hw, bot), (cx - hw, bot)])
        cv.fill(tri, PINE[0])
        cv.fill(tri & (xx >= cx), PINE[1])
    return cv.image(), G


def round_tree():
    W, H, G = 64, 96, 92
    cv = Canvas(W, H)
    cx, cy, r = 32, 44, 24
    yy, xx = np.mgrid[0:H, 0:W]
    trunk = (xx >= cx - 3) & (xx < cx + 3) & (yy >= cy) & (yy < G)
    cv.fill(trunk, TRUNK[0])
    cv.fill(trunk & (xx >= cx + 1), TRUNK[1])
    pts = [(cx + r * math.cos(k * math.pi / 5), cy + r * 0.92 * math.sin(k * math.pi / 5)) for k in range(10)]
    crown = poly(W, H, pts)
    cv.fill(crown, TREE[0])
    crescent = crown & ~poly(W, H, [(x - 7, y - 7) for x, y in pts])
    cv.fill(crescent, TREE[1])
    shine = poly(W, H, [(cx - 14, cy - 10), (cx - 6, cy - 18), (cx - 2, cy - 16), (cx - 11, cy - 7)])
    cv.fill(shine & crown, TREE[2])
    return cv.image(), G


def bush():
    W, H, G = 36, 24, 21
    cv = Canvas(W, H)
    pts = [(18 + 14 * math.cos(k * math.pi / 5), 21 - 12 * abs(math.sin(k * math.pi / 5))) for k in range(6)]
    m = poly(W, H, pts)
    cv.fill(m, TREE[0])
    cv.fill(m & ~poly(W, H, [(x - 5, y - 4) for x, y in pts]), TREE[1])
    return cv.image(), G


def house():
    W, H, G = 256, 256, 248
    cv = Canvas(W, H)
    yy, xx = np.mgrid[0:H, 0:W]
    L, R = 86, 170
    wall_top = G - 46
    wall = (yy >= wall_top) & (yy < G) & (xx >= L) & (xx < R)
    cv.fill(wall, WALL[0])
    cv.fill(wall & (xx >= R - 22), WALL[1])
    door = (yy >= G - 30) & (yy < G) & (xx >= 104) & (xx < 120)
    cv.fill(door, DOOR)
    win = (yy >= wall_top + 12) & (yy < wall_top + 26) & (xx >= 136) & (xx < 152)
    cv.fill(win, WINDOW[0])
    cv.fill(win & (xx < 142) & (yy < wall_top + 18), WINDOW[1])
    # the roof: two flat planes and a pale ridge band
    rl, rr, rt, rb = L - 10, R + 10, wall_top - 52, wall_top + 2
    roof = poly(W, H, [(rl + 10, rt), (rr - 10, rt), (rr, rb), (rl, rb)])
    cv.fill(roof, ROOF[0])
    cv.fill(roof & (xx >= (rl + rr) // 2 + 20), ROOF[1])
    cv.fill(roof & (yy < rt + 4), ROOF[2])
    cv.fill(wall & (yy < wall_top + 5), WALL[1])      # the eave's flat shadow
    ch = (yy >= rt - 14) & (yy < rt + 10) & (xx >= R - 30) & (xx < R - 18)
    cv.fill(ch, STONE[0])
    cv.fill(ch & (xx >= R - 23), STONE[1])
    return cv.image(), G, 144, wall_top + 19


def crystal():
    cv = Canvas(14, 22)
    m = poly(14, 22, [(7, 1), (12, 8), (10, 20), (4, 20), (2, 8)])
    cv.fill(m, CRYSTAL[0])
    cv.fill(m & poly(14, 22, [(7, 1), (12, 8), (10, 20), (7, 20)]), CRYSTAL[1])
    cv.px(5, 7, CRYSTAL[2])
    cv.px(5, 8, CRYSTAL[2])
    return cv.image(), 20


def standing_stone():
    cv = Canvas(14, 24)
    m = poly(14, 24, [(4, 2), (10, 1), (12, 22), (2, 22)])
    cv.fill(m, STONE[0])
    cv.fill(m & poly(14, 24, [(8, 1), (10, 1), (12, 22), (8, 22)]), STONE[1])
    return cv.image(), 22


def lantern():
    cv = Canvas(10, 30)
    yy, xx = np.mgrid[0:30, 0:10]
    cv.fill((xx >= 4) & (xx < 6) & (yy >= 8) & (yy < 29), TRUNK[0])
    cv.fill((xx >= 2) & (xx < 8) & (yy >= 1) & (yy < 8), WINDOW[0])
    cv.fill((xx >= 3) & (xx < 5) & (yy >= 2) & (yy < 5), WINDOW[1])
    return cv.image(), 28


def trees():
    return {"a": pine(1.0), "s": pine(0.75), "b": round_tree()}


def props():
    return [(crystal(), (150, 210)), (crystal(), (470, 262)), (standing_stone(), (130, 222)),
            (lantern(), (262, 186))]


def hero():
    rows = """
.....hhhh.....
....hhHHhh....
...hhHHhhhh...
..hhHhhhhhhh..
..hhhhooSohh..
..hhhhoSSSsh..
..hhhhhSSSsh..
..hhhhhhSShh..
...hhhhhhhh...
...cccCCCccc..
..ccccCCCcccc.
..cccccCCccccM
.ccccccCcccccM
.cccccccccccc.m
.cccccccccccc.m
cccccccccccccc.
cccccccccccccc.
cccccccccccccc.
ccccccccccccccc
.cccccccccccccc
.ccccccc.cccccc
..cccccc..ccccc
..ccccc...cccc.
...ccc.....cc..
....pp.....pp..
....pp.....pp..
....pp.....pp..
...fff....fff..
"""
    return heroes.draw(rows, {"h": CLOAK[1], "H": CLOAK[0], "c": CLOAK[0], "C": "ec6a7a", "o": "2a1030",
                              "S": "f0c8b0", "s": "c89888", "M": "ffffff", "m": "a0d0ff",
                              "p": "3a2040", "f": "2a1030"}, None)


def goblin_colour(r, g, b, edge, is_outline):
    import colorsys
    if is_outline and edge:
        return None                                   # no outlines in this style
    if is_outline:
        return (40, 20, 50)
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    l = min((0.3, 0.5, 0.72), key=lambda x: abs(x - l))
    r2, g2, b2 = colorsys.hls_to_rgb(h, l, min(1, s * 1.15))
    return (int(r2 * 255), int(g2 * 255), int(b2 * 255))


SHADOW = (8, 20, 30, 110)
GLOW = ("ff6ad0", "ffe0f8")

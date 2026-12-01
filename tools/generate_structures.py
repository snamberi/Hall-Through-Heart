#!/usr/bin/env python3
"""The structures of the world, at the same scale and in the same
three-quarter view as the houses (tools/generate_houses.py): each a front
face to you, its east side going back and up, roofs laid as planes, light
from the upper left. One routine draws each structure:

    stall       a market stall: striped awning, goods on the counter
    smithy      an open forge under a lean-to roof: hearth, anvil, tools
    pavilion    a travelling merchant's striped tent, its flaps tied back
    watchtower  a ruined round watchtower, its top broken, a ladder
    mausoleum   a graveyard's stone tomb with a pillared porch
    crypt       a sealed crypt's way down: steps into the dark
    shrine      a small roofed shrine on a stone platform
    barn        a farmstead's barn with a hay loft

Writes assets/sprites/structures.png (256 x 256 frames in a row) and
scripts/world/structure_art.gd (each one's frame, door and footprint).

Run from the repository root:  python3 tools/generate_structures.py
"""
import math
import os
import random
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_flora import C, ramp  # noqa: E402
from generate_houses import (Face, W, H, GROUND, FOOT, shade, back, paste_side, plane, blocks, planks, window, door,  # noqa: E402
                             tiles_tex, vines, lantern, box_chimney, round_tower, HUMAN_ROOFS, BANNER, _h)

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
STONE = ramp("aca6b0", "8a8490", "5e5866")
DARK_STONE = ramp("8a8494", "66606e", "44404c")
WOOD = ramp("a87a4e", "7e5634", "56381e")
DARK_WOOD = ramp("6a4a30", "4a3220", "2e2016")
BEAM = C("4a3424")
IRON = C("44484f")
KINDS = ["stall", "smithy", "pavilion", "watchtower", "mausoleum", "crypt", "shrine", "barn"]
DOORS = {}
FOOTPRINTS = {}


def put_face(c, face, x, y):
    for (u, v) in face.filled:
        c.put(x + u, y + v, face.img.getpixel((u, v)))


def post(c, x, top, bottom, wood=WOOD, w=3):
    """A squared timber post, lit on its left."""
    c.fill("rect", (x, top, x + w - 1, bottom), wood[1])
    c.fill("rect", (x, top, x, bottom), wood[0])
    c.fill("rect", (x + w - 1, top, x + w - 1, bottom), wood[2])


def stripes_tex(a, b, lit, width=6, scallop=True):
    """Awning cloth in stripes running down the slope, the lower edge cut
    in scallops."""
    ka = a if lit else shade(a, 0.82)
    kb = b if lit else shade(b, 0.82)

    def tex(s, u, length):
        colour = ka if int(u // width) % 2 == 0 else kb
        if scallop and s > length - 3 and abs((u % width) - width / 2) > width / 2 - 1.2:
            return None
        if s < 1:
            return shade(colour, 1.1)
        return colour
    return tex


def crate(c, x, y, w=14, h=12, wood=WOOD):
    c.fill("rect", (x, y, x + w, y + h), wood[1])
    c.fill("poly", [(x, y), (x + 4, y - 3), (x + w + 4, y - 3), (x + w, y)], wood[0])
    c.fill("poly", [(x + w, y), (x + w + 4, y - 3), (x + w + 4, y + h - 3), (x + w, y + h)], wood[2])
    c.fill("line", (x + 1, y + h - 1, x + w - 1, y + 1), wood[2])
    c.fill("rect", (x, y + h // 2, x + w, y + h // 2), wood[2])


def barrel(c, x, y, w=14, h=18, wood=WOOD):
    for xx in range(x, x + w + 1):
        t = (xx - x) / w
        k = 1.1 - 0.4 * t
        bulge = int(round(math.sin(math.pi * t) * 1.5))
        for yy in range(y - bulge, y + h + bulge):
            colour = wood[1] if (xx - x) % 4 else wood[2]
            c.put(xx, yy, shade(colour, k))
    for yy in (y + 3, y + h - 4):
        c.fill("rect", (x, yy, x + w, yy + 1), IRON)
    c.fill("ellipse", (x, y - 3, x + w, y + 2), DARK_WOOD[1])


def rubble(c, x, y, seed, n=5, stone=STONE):
    r = random.Random(seed)
    for _ in range(n):
        bx, by = x + r.randint(-14, 14), y + r.randint(-4, 3)
        s = r.randint(3, 6)
        c.fill("poly", [(bx - s, by), (bx - s + 2, by - s), (bx + s, by - s + 1), (bx + s, by)], stone[1])
        c.fill("rect", (bx - s + 2, by - s, bx + s - 1, by - s), stone[0])


def gable_roof(c, x0, x1, wall_top, d, roof, kind, seed, pitch=None, over=5, end=None, end_tex=None):
    """A roof with its gable to you: two planes from the ridge back `d`,
    the gable end filled with `end`, bargeboards on its edges. Returns the
    ridge's front point."""
    mid = (x0 + x1) // 2
    pitch = pitch or (x1 - x0) // 2 + 10
    peak = wall_top - pitch
    eave = wall_top + 5
    plane(c, (mid, peak), (x0 - over, eave), d + 4, tiles_tex(roof, True, seed, kind))
    plane(c, (mid, peak), (x1 + over, eave), d + 4, tiles_tex(roof, False, seed + 1, kind))
    for u in range(d + 5):
        c.put(mid + u, peak - back(u) - 1, shade(roof[0], 1.15))
        c.put(mid + u, peak - back(u), shade(roof[2], 0.7))
    if end is not None:
        tri = Face(W, H)
        tri.fill("poly", [(x0, wall_top), (mid, peak + 4), (x1, wall_top)], end[1])
        rr = random.Random(seed)
        for (x, y) in list(tri.filled):
            if end_tex:
                tri.put(x, y, end_tex(x, y))
            elif rr.random() < 0.06:
                tri.put(x, y, end[0] if rr.random() < 0.5 else end[2])
        put_face(c, tri, 0, 0)
    for (a, b) in (((x0 - over - 1, eave + 1), (mid, peak - 1)), ((mid, peak - 1), (x1 + over + 1, eave + 1))):
        c.fill("line", (a[0], a[1] + 1, b[0], b[1] + 1), shade(roof[2], 0.55), 4)
        c.fill("line", (a[0], a[1] - 1, b[0], b[1] - 1), C("6a4a30"), 2)
        c.fill("line", (a[0], a[1] - 1, b[0], b[1] - 1), C("8a6440"), 1)
    return mid, peak


def record(kind, left, right, d, door_x=None):
    FOOTPRINTS[kind] = (left, right, d)
    DOORS[kind] = door_x if door_x is not None else 128


# ===================================================================== stall

def stall():
    """A market stall: a plank counter on four posts under a red and cream
    striped awning that slopes back, crates and a barrel beside it, the
    counter laid with apples, loaves and folded cloth, a painted sign."""
    c = Face(W, H)
    x0, x1, d = 76, 172, 44
    c.shadow(132, GROUND - 10, 64, 14, 60)
    top = GROUND - 92
    # The back posts and the stall's dark inside, seen under the awning.
    for x in (x0 + d - 2, x1 + d - 2):
        post(c, x, top - back(d) + 4, GROUND - back(d))
    c.fill("poly", [(x0 + 2, GROUND - 34), (x1, GROUND - 34), (x1 + d - 4, GROUND - 34 - back(d)), (x0 + d, GROUND - 34 - back(d))], C("3a2a22"))
    # The counter's side going back, then its front of planks.
    side = Face(d, 34)
    planks(side, 0, d - 1, 0, 33, WOOD, 3, width=6)
    paste_side(c, x1 + 1, GROUND - 34, side)
    planks(c, x0, x1, GROUND - 34, GROUND - 1, WOOD, 4, width=6)
    c.fill("rect", (x0 - 2, GROUND - 37, x1 + 2, GROUND - 34), WOOD[0])
    c.fill("poly", [(x0 - 2, GROUND - 37), (x1 + 2, GROUND - 37), (x1 + 2 + 8, GROUND - 41), (x0 + 6, GROUND - 41)], shade(WOOD[0], 1.08))
    # The goods: a heap of apples, loaves, bolts of cloth, a jar.
    r = random.Random(5)
    for k in range(9):
        ax, ay = x0 + 10 + (k % 4) * 5 + (k // 4) * 2, GROUND - 42 - (k // 4) * 3
        c.fill("ellipse", (ax - 2, ay - 2, ax + 2, ay + 2), C("c83a3a") if k % 3 else C("e0b040"))
        c.put(ax - 1, ay - 1, C("ff9a8a"))
    for k in range(3):
        lx = x0 + 40 + k * 10
        c.fill("ellipse", (lx - 4, GROUND - 46, lx + 4, GROUND - 39), C("c88a40"))
        c.fill("line", (lx - 2, GROUND - 44, lx + 1, GROUND - 42), C("f0c880"))
    for k, col in enumerate(("4a6ab0", "6a8a4a", "b8a060")):
        bx = x0 + 72 + k * 7
        c.shade("rect", (bx, GROUND - 48 + k * 2, bx + 6, GROUND - 38), ramp(col, col, col), dither=False)
        c.fill("rect", (bx, GROUND - 48 + k * 2, bx + 6, GROUND - 48 + k * 2), shade(C(col), 1.3))
    # The front posts and the awning.
    for x in (x0, x1 - 2):
        post(c, x, top, GROUND - 1)
    plane(c, (x0 - 10, top + 2), (x1 + 10, top + 2), d + 6, stripes_tex(C("c84a4a"), C("f0e6d0"), True))
    # Its front valance, scalloped, over the posts.
    for x in range(x0 - 10, x1 + 11):
        colour = C("c84a4a") if ((x - x0 + 10) // 6) % 2 == 0 else C("f0e6d0")
        depth = 7 if abs(((x - x0 + 10) % 6) - 3) < 2 else 5
        c.fill("rect", (x, top + 2, x, top + 2 + depth), shade(colour, 0.92))
    # The hanging sign: a painted apple.
    sx = x1 + 12
    c.fill("rect", (sx, top + 10, sx + 12, top + 11), DARK_WOOD[1])
    c.fill("rect", (sx + 1, top + 12, sx + 11, top + 24), C("d8b880"))
    c.fill("ellipse", (sx + 3, top + 14, sx + 9, top + 21), C("c83a3a"))
    crate(c, x0 - 26, GROUND - 14)
    crate(c, x0 - 22, GROUND - 28, 12, 11)
    barrel(c, x1 + d - 2, GROUND - back(d) - 18)
    c.outline()
    record("stall", x0 - 26, x1 + d, d, (x0 + x1) // 2)
    return c


# ==================================================================== smithy

def smithy():
    """A smithy: a stone forge with a glowing hearth and its chimney at the
    back, a lean-to roof of slates on timber posts, an anvil, a quenching
    tub, a rack of tools, and a grindstone."""
    c = Face(W, H)
    x0, x1, d = 64, 192, 56
    c.shadow(140, GROUND - 14, 80, 18, 60)
    roof_front = GROUND - 84
    roof, kind = HUMAN_ROOFS["slate"]
    # The back wall of stone, seen through the open front.
    bw0, bw1 = x0 + d // 2, x1 + d // 2
    by = GROUND - back(d)
    blocks(c, bw0, bw1, roof_front - back(d) - 14, by, STONE, 2, rows=(7, 6), sizes=(10, 18))
    # The forge: a stone hearth against the back wall, coals glowing, its
    # hood and chimney rising through the roof.
    fx0, fx1 = x0 + 20, x0 + 72
    fy = GROUND - 12
    blocks(c, fx0, fx1, fy - 26, fy, DARK_STONE, 3, rows=(6, 5), sizes=(8, 13))
    c.fill("rect", (fx0 + 4, fy - 30, fx1 - 4, fy - 26), C("2a1a14"))
    r = random.Random(7)
    for x in range(fx0 + 5, fx1 - 4):
        for y in range(fy - 31, fy - 26):
            c.lit(x, y, r.choice([C("ff8a30"), C("ffb040"), C("e05a20"), C("ffd070")]))
    blocks(c, fx0 + 8, fx1 - 8, fy - 78, fy - 34, DARK_STONE, 4, rows=(6, 5), sizes=(8, 13))
    c.fill("poly", [(fx0 + 2, fy - 34), (fx1 - 2, fy - 34), (fx1 - 8, fy - 44), (fx0 + 8, fy - 44)], DARK_STONE[1])
    blocks(c, fx0 + 16, fx1 - 16, fy - 150, fy - 78, DARK_STONE, 5, rows=(6, 5), sizes=(8, 13))
    for k, y in enumerate((fy - 156, fy - 166, fy - 178)):
        c.fill("ellipse", (fx0 + 20 + k * 3, y, fx0 + 32 + k * 4, y + 7), C("b4b0b8"))
    # The open front: two posts, the lean-to roof sloping down to you.
    for x in (x0, x1 - 3):
        post(c, x, roof_front, GROUND - 1, DARK_WOOD, 4)
    for x in (x0 + d - 2, x1 + d - 4):
        post(c, x, roof_front - back(d) - 10, GROUND - back(d), DARK_WOOD, 4)
    plane(c, (x0 - 8, roof_front), (x1 + 8, roof_front), d + 8, tiles_tex(roof, True, 9, kind))
    c.fill("rect", (x0 - 8, roof_front + 1, x1 + 8, roof_front + 4), DARK_WOOD[1])
    # The chimney again over the roof, so it stands through it.
    blocks(c, fx0 + 16, fx1 - 16, fy - 150, roof_front - 20, DARK_STONE, 5, rows=(6, 5), sizes=(8, 13))
    # The anvil on its stump, the tub, the tool rack.
    ax = x0 + 92
    c.fill("rect", (ax, GROUND - 14, ax + 14, GROUND - 1), WOOD[1])
    c.fill("poly", [(ax - 8, GROUND - 24), (ax + 18, GROUND - 24), (ax + 22, GROUND - 21), (ax + 16, GROUND - 18), (ax - 2, GROUND - 18)], C("4a4e5a"))
    c.fill("rect", (ax + 2, GROUND - 18, ax + 12, GROUND - 14), C("3a3e48"))
    c.fill("line", (ax - 6, GROUND - 24, ax + 16, GROUND - 24), C("b8c0cc"))
    barrel(c, x1 - 34, GROUND - 16, 16, 15)
    c.fill("ellipse", (x1 - 33, GROUND - 19, x1 - 19, GROUND - 15), C("5a8ac8"))
    rx = x1 + 10
    c.fill("rect", (rx, GROUND - 60 - 8, rx + 30, GROUND - 57 - 8), DARK_WOOD[1])
    for k in range(4):
        tx = rx + 3 + k * 7
        c.fill("rect", (tx, GROUND - 64, tx, GROUND - 40), WOOD[2])
        c.fill("rect", (tx - 2, GROUND - 42 + (k % 2) * 2, tx + 2, GROUND - 38), C("8a8e98"))
    c.outline()
    record("smithy", x0, x1 + d, d, x0 + 100)
    return c


# ================================================================= pavilion

def pavilion():
    """A travelling merchant's pavilion: a round tent of blue and gold
    stripes on a tall centre pole, its front flaps tied back to show rugs,
    cushions and goods inside, a pennant on top, guy ropes to pegs."""
    c = Face(W, H)
    cx, base, r = 128, GROUND - 8, 70
    c.shadow(cx + 8, GROUND - 8, r + 10, 18, 60)
    top = base - 70
    apex = (cx, base - 136)
    blue, gold = C("3a5aa8"), C("e8c060")
    # The wall: a short drum of cloth, shaded round, in stripes.
    for x in range(cx - r, cx + r + 1):
        t = (x - (cx - r)) / (2 * r)
        k = 0.9 + 0.3 * math.sin(math.pi * min(t * 1.5, 1.0)) - 0.35 * max(0.0, t - 0.6)
        sag = int(round(math.sqrt(max(0.0, 1 - ((x - cx) / (r + 0.5)) ** 2)) * r * 0.22))
        colour = blue if ((x - cx) // 10) % 2 == 0 else gold
        for y in range(top + sag, base + sag):
            c.put(x, y, shade(colour, k))
    # The cone roof, stripes running to the apex.
    for x in range(cx - r - 6, cx + r + 7):
        t = (x - (cx - r - 6)) / (2 * r + 12)
        edge = top + int(round(math.sqrt(max(0.0, 1 - ((x - cx) / (r + 6.5)) ** 2)) * (r + 6) * 0.22))
        ytop = apex[1] + abs(x - cx) * (top - apex[1]) / (r + 6)
        for y in range(int(ytop), edge + 3):
            a = math.atan2(y - apex[1], x - cx) if y != apex[1] else 0
            band = int((x - cx) / max(1.0, (y - apex[1]) * 0.18 + 1)) // 4
            colour = blue if band % 2 == 0 else gold
            k = 1.08 - 0.42 * t
            if y > edge:
                colour = shade(colour, 0.85)
            c.put(x, y, shade(colour, k))
    # The doorway: flaps tied back, the inside warm and dim.
    dx0, dx1 = cx - 24, cx + 24
    dy = base - 2
    c.fill("poly", [(dx0, dy + 14), (cx - 6, top - 2), (cx + 6, top - 2), (dx1, dy + 14)], C("3a2820"))
    c.fill("rect", (dx0 + 4, dy + 4, dx1 - 4, dy + 14), C("a83a3a"))
    for k in range(4):
        c.fill("line", (dx0 + 8 + k * 9, dy + 6, dx0 + 8 + k * 9, dy + 13), C("e8c060"))
    c.fill("ellipse", (cx - 16, dy - 6, cx - 4, dy + 4), C("6a3a8a"))
    c.fill("ellipse", (cx + 2, dy - 8, cx + 16, dy + 4), C("2a7a6a"))
    c.fill("rect", (cx - 1, apex[1] + 10, cx + 1, dy + 4), WOOD[2])
    lantern(c, cx + 12, top + 14, chain=4)
    for s in (-1, 1):
        c.fill("poly", [(cx + s * 6, top - 2), (cx + s * 26, dy + 14), (cx + s * 34, dy + 14), (cx + s * 16, top + 30)], shade(blue, 1.05 if s < 0 else 0.8))
        c.fill("line", (cx + s * 18, top + 38, cx + s * 30, top + 40), gold)
    # Guy ropes and pegs, the pole and its pennant.
    for (a, b) in (((cx - r + 4, top + 10), (cx - r - 20, base + 10)), ((cx + r - 4, top + 10), (cx + r + 20, base + 10))):
        c.fill("line", (a[0], a[1], b[0], b[1]), C("d8c8a0"))
        c.fill("rect", (b[0] - 1, b[1] - 3, b[0] + 1, b[1]), WOOD[2])
    c.fill("line", (apex[0], apex[1], apex[0], apex[1] - 18), WOOD[2])
    c.fill("poly", [(apex[0] + 1, apex[1] - 18), (apex[0] + 20, apex[1] - 14), (apex[0] + 1, apex[1] - 9)], C("c84a4a"))
    c.outline()
    record("pavilion", cx - r, cx + r, 40, cx)
    return c


# =============================================================== watchtower

def watchtower():
    """A ruined watchtower: a round tower of old stone, its top broken off
    in a jagged line, a burnt beam sticking out, ivy up one side, a ladder
    to the old doorway, fallen blocks round its foot."""
    c = Face(W, H)
    cx, base, r = 120, GROUND - 2, 40
    height = 170
    c.shadow(cx + 12, GROUND - 6, r + 26, 16, 70)
    round_tower(c, cx, base, r, height, STONE, ramp("7a8cc8", "52649e", "34406e"), 21, flag=False, cone=0)
    # Break the top: cut away a jagged line, leaving the inside dark.
    top = base - height - 12
    jag = random.Random(3)
    line = []
    for x in range(cx - r - 4, cx + r + 5):
        t = (x - (cx - r)) / (2 * r)
        h = int(30 * max(0.0, 1 - abs(t - 0.3) * 1.6) + jag.randint(0, 9) + (14 if t > 0.75 else 0))
        line.append((x, top + 40 - h))
    for (x, cut) in line:
        for y in range(top - 60, cut):
            c.img.putpixel((x, y), (0, 0, 0, 0))
            c.filled.discard((x, y))
        for y in range(cut, cut + 3):
            if (x, y) in c.filled:
                c.put(x, y, shade(STONE[0], 1.12))
    # The hollow inside showing over the far wall.
    for (x, cut) in line:
        if cx - r + 6 < x < cx + r - 6:
            for y in range(cut + 3, cut + 10):
                if (x, y) in c.filled:
                    c.put(x, y, C("2a2630"))
    # A charred beam jutting from the break.
    c.fill("line", (cx + 8, top + 38, cx + 44, top + 22), C("2a2018"), 4)
    c.fill("line", (cx + 8, top + 36, cx + 44, top + 20), C("4a3424"), 1)
    # The old doorway above the ground, its ladder.
    dyy = base - 52
    c.fill("rect", (cx - 9, dyy - 22, cx + 9, dyy), C("1c1a22"))
    c.fill("ellipse", (cx - 9, dyy - 30, cx + 9, dyy - 14), C("1c1a22"))
    for s in (-1, 1):
        c.fill("line", (cx + s * 8, dyy + 2, cx + s * 12 + 4, base + 4), WOOD[1], 2)
    for k in range(6):
        y = dyy + 6 + k * 8
        c.fill("line", (cx - 8 + k // 2, y, cx + 10 + k // 2, y), WOOD[0])
    vines(c, cx - r + 2, cx - r + 18, top + 50, base, 5, 4)
    rubble(c, cx - r - 12, base + 2, 2)
    rubble(c, cx + r + 14, base, 6, 6)
    c.outline()
    record("watchtower", cx - r, cx + r, 2 * r // 2, cx)
    return c


# ================================================================ mausoleum

def mausoleum():
    """A graveyard's mausoleum: a small stone tomb with a pediment carried
    on two pillars over its porch, an iron door, steps, a skull carved in
    the gable, urns either side, moss creeping up the stone."""
    c = Face(W, H)
    x0, x1, d = 76, 172, 70
    wall_top = GROUND - 92
    c.shadow(132 + d // 3, GROUND - back(d) // 2, 70, back(d) // 2 + 8, 70)
    stone = ramp("a8a4ac", "86828c", "5c5866")
    side = Face(d, GROUND - wall_top)
    blocks(side, 0, d - 1, 0, GROUND - wall_top - 1, stone, 2, rows=(8, 7), sizes=(12, 20))
    paste_side(c, x1 + 1, wall_top, side)
    blocks(c, x0, x1, wall_top, GROUND - 1, stone, 3, rows=(8, 7), sizes=(12, 20))
    # The roof: a low stone gable, slabs, an end in stone with a skull.
    roof = ramp("9a96a0", "76727e", "54505c")
    mid, peak = gable_roof(c, x0 - 4, x1 + 4, wall_top, d, roof, "slate", 5, pitch=30, end=stone)
    c.fill("ellipse", (mid - 6, wall_top - 18, mid + 6, wall_top - 7), stone[0])
    c.fill("rect", (mid - 3, wall_top - 7, mid + 3, wall_top - 4), stone[0])
    for ex in (mid - 3, mid + 2):
        c.fill("rect", (ex, wall_top - 14, ex + 1, wall_top - 12), C("2a2630"))
    c.fill("rect", (x0 - 6, wall_top - 2, x1 + 6, wall_top + 2), stone[0])
    # The porch: pillars and the iron door between them, steps.
    for px in (x0 + 10, x1 - 18):
        c.fill("rect", (px, wall_top + 3, px + 8, GROUND - 6), stone[0])
        c.fill("rect", (px, wall_top + 3, px + 1, GROUND - 6), shade(stone[0], 1.1))
        c.fill("rect", (px + 7, wall_top + 3, px + 8, GROUND - 6), stone[2])
        c.fill("rect", (px - 2, wall_top + 3, px + 10, wall_top + 6), stone[1])
        c.fill("rect", (px - 2, GROUND - 9, px + 10, GROUND - 6), stone[1])
    dcx = (x0 + x1) // 2
    c.fill("rect", (dcx - 16, GROUND - 60, dcx + 16, GROUND - 6), C("2a2c34"))
    c.fill("ellipse", (dcx - 16, GROUND - 72, dcx + 16, GROUND - 48), C("2a2c34"))
    for x in range(dcx - 13, dcx + 14, 5):
        c.fill("rect", (x, GROUND - 66, x + 1, GROUND - 6), C("4a4e58"))
    for y in range(GROUND - 54, GROUND - 6, 12):
        c.fill("rect", (dcx - 14, y, dcx + 14, y + 1), C("4a4e58"))
    c.fill("ellipse", (dcx + 7, GROUND - 34, dcx + 11, GROUND - 30), C("8a7a4a"))
    for k in range(2):
        c.fill("rect", (x0 - 2 - k * 3, GROUND - 6 + k * 3, x1 + 2 + k * 3, GROUND - 3 + k * 3), shade(stone[1], 1.05 - 0.08 * k))
    for ux in (x0 - 14, x1 + 6):
        c.fill("ellipse", (ux, GROUND - 22, ux + 10, GROUND - 6), stone[1])
        c.fill("rect", (ux + 2, GROUND - 25, ux + 8, GROUND - 21), stone[0])
    r = random.Random(4)
    for x in range(x0, x1):
        for y in range(GROUND - 14, GROUND - 1):
            if (x, y) in c.filled and r.random() < 0.18 * (y - (GROUND - 14)) / 13:
                c.put(x, y, C("6a8a44"))
    c.outline()
    record("mausoleum", x0 - 14, x1 + d // 2, d, dcx)
    return c


# ==================================================================== crypt

def crypt():
    """A sealed crypt's entrance: a low stone frame over a stair that goes
    down into the dark, its great stone door pushed aside, carved skulls
    on the lintel, cold blue light far below."""
    c = Face(W, H)
    x0, x1, d = 80, 176, 60
    c.shadow(140, GROUND - 14, 76, 22, 60)
    stone = ramp("8a8494", "66606e", "44404c")
    top = GROUND - 70
    # The opening in the ground with its steps going down.
    ox0, ox1 = x0 + 14, x1 - 14
    c.fill("rect", (ox0, GROUND - 46, ox1, GROUND - 1), C("141218"))
    for k in range(6):
        y = GROUND - 4 - k * 7
        w = ox1 - ox0 - 6 - k * 3
        cx = (ox0 + ox1) // 2
        c.fill("rect", (cx - w // 2, y - 2, cx + w // 2, y), shade(stone[1], 1.0 - k * 0.12))
        c.fill("rect", (cx - w // 2, y - 2, cx + w // 2, y - 2), shade(stone[0], 1.0 - k * 0.12))
    for x in range((ox0 + ox1) // 2 - 6, (ox0 + ox1) // 2 + 7):
        c.lit(x, GROUND - 46, C("6a8ad8"))
    # The frame: side walls going back, the front lintel and posts.
    side = Face(d, 70)
    blocks(side, 0, d - 1, 0, 69, stone, 3, rows=(7, 6), sizes=(10, 16))
    paste_side(c, x1 + 1, top, side)
    blocks(c, x0, ox0 - 1, top, GROUND - 1, stone, 4, rows=(7, 6), sizes=(8, 13))
    blocks(c, ox1 + 1, x1, top, GROUND - 1, stone, 5, rows=(7, 6), sizes=(8, 13))
    blocks(c, x0 - 4, x1 + 4, top - 18, top + 2, stone, 6, rows=(10, 10), sizes=(16, 26))
    plane(c, (x0 - 6, top - 18), (x1 + 6, top - 18), d + 6, lambda s, u, length: shade(stone[0], 1.06 - 0.003 * u) if int(u) % 14 else stone[2])
    for sx in (x0 + 26, (x0 + x1) // 2, x1 - 26):
        c.fill("ellipse", (sx - 5, top - 14, sx + 5, top - 5), shade(stone[0], 1.1))
        c.fill("rect", (sx - 3, top - 5, sx + 3, top - 3), shade(stone[0], 1.1))
        c.fill("rect", (sx - 3, top - 11, sx - 2, top - 9), C("1c1a22"))
        c.fill("rect", (sx + 2, top - 11, sx + 3, top - 9), C("1c1a22"))
    # The great door slab pushed aside, leaning on the frame.
    c.fill("poly", [(x1 + 6, GROUND - 2), (x1 + 4, GROUND - 58), (x1 + 30, GROUND - 52), (x1 + 34, GROUND + 2)], stone[1])
    c.fill("line", (x1 + 6, GROUND - 2, x1 + 4, GROUND - 58), stone[0])
    for y in range(GROUND - 46, GROUND - 6, 12):
        c.fill("line", (x1 + 10, y, x1 + 28, y + 2), stone[2])
    rubble(c, x0 - 14, GROUND - 2, 9, 4, stone)
    c.outline()
    record("crypt", x0, x1 + 34, 24, (x0 + x1) // 2)
    return c


# =================================================================== shrine

def shrine():
    """A wayside shrine: a stepped stone platform, four slim pillars, a
    curved roof of green-glazed tiles with upturned eaves and a finial,
    a niche at the back where a small statue stands with offerings."""
    c = Face(W, H)
    x0, x1, d = 82, 174, 56
    c.shadow(130 + d // 3, GROUND - back(d) // 2, 64, back(d) // 2 + 6, 60)
    stone = ramp("c8c0b0", "a49c8c", "746c5e")
    # The platform in two steps, its top going back.
    for k, (a, b, h) in enumerate(((x0 - 10, x1 + 10, 8), (x0 - 4, x1 + 4, 8))):
        y1 = GROUND - k * 8
        sd = Face(d, h)
        blocks(sd, 0, d - 1, 0, h - 1, stone, 7 + k, rows=(h, h), sizes=(10, 16))
        paste_side(c, b + 1, y1 - h, sd)
        blocks(c, a, b, y1 - h, y1 - 1, stone, 9 + k, rows=(h, h), sizes=(12, 20))
        plane(c, (a, y1 - h), (b, y1 - h), d, lambda s, u, length: shade(stone[0], 1.04 - 0.003 * u) if int(u) % 12 else stone[1])
    floor = GROUND - 16
    # The back wall with its niche, the statue and offerings in it.
    bx0, bx1 = x0 + d // 2, x1 + d // 2
    by = floor - back(d)
    blocks(c, bx0, bx1, by - 74, by, stone, 12, rows=(7, 6), sizes=(10, 16))
    ncx = (bx0 + bx1) // 2
    c.fill("rect", (ncx - 12, by - 56, ncx + 12, by - 6), C("4a4038"))
    c.fill("ellipse", (ncx - 12, by - 66, ncx + 12, by - 46), C("4a4038"))
    c.fill("ellipse", (ncx - 5, by - 50, ncx + 5, by - 40), stone[0])
    c.fill("poly", [(ncx - 7, by - 6), (ncx - 5, by - 40), (ncx + 5, by - 40), (ncx + 7, by - 6)], stone[0])
    c.fill("line", (ncx, by - 38, ncx, by - 8), stone[1])
    for k, ox in enumerate((ncx - 10, ncx + 8)):
        c.fill("rect", (ox, by - 10, ox + 2, by - 4), C("f0e8d0"))
        c.lit(ox + 1, by - 12, C("ffd070"))
    # The pillars, back pair first.
    for px in (x0 + d // 2 + 4, x1 + d // 2 - 8):
        c.fill("rect", (px, by - 78, px + 4, by), shade(C("8a3a2a"), 0.8))
    for px in (x0 + 4, x1 - 10):
        c.fill("rect", (px, floor - 84, px + 6, floor), C("a8402e"))
        c.fill("rect", (px, floor - 84, px + 1, floor), C("d0604a"))
        c.fill("rect", (px + 5, floor - 84, px + 6, floor), C("6a2418"))
        c.fill("rect", (px - 2, floor - 4, px + 8, floor), stone[1])
    # The roof: two curved planes swept up at the eaves.
    roof = ramp("6aa88a", "4a8a6a", "2e604a")
    rt = floor - 86
    mid = (x0 + x1) // 2
    peak = rt - 34

    def swept(lit):
        base = tiles_tex(roof, lit, 3, "tile")

        def tex(s, u, length):
            return base(s, u, length)
        return tex
    plane(c, (mid, peak), (x0 - 16, rt + 2), d + 8, swept(True))
    plane(c, (mid, peak), (x1 + 16, rt + 2), d + 8, swept(False))
    for u in range(d + 9):
        c.put(mid + u, peak - back(u) - 1, shade(roof[0], 1.2))
        c.put(mid + u, peak - back(u), C("8a6a3a"))
    tri = Face(W, H)
    tri.fill("poly", [(x0 - 4, rt + 2), (mid, peak + 3), (x1 + 4, rt + 2)], C("8a3a2a"))
    put_face(c, tri, 0, 0)
    c.fill("line", (x0 - 2, rt, mid, peak + 6), C("e8c060"))
    c.fill("line", (mid, peak + 6, x1 + 2, rt), C("e8c060"))
    for (ex, s) in ((x0 - 16, -1), (x1 + 16, 1)):
        c.fill("line", (ex, rt + 2, ex + s * 6, rt - 6), roof[1], 3)
        c.put(ex + s * 7, rt - 8, C("e8c060"))
    c.fill("rect", (mid - 1, peak - 12, mid + 1, peak - 1), C("8a6a3a"))
    c.fill("ellipse", (mid - 3, peak - 18, mid + 3, peak - 11), C("e8c060"))
    c.fill("rect", (x0 - 4, rt + 2, x1 + 4, rt + 6), C("8a3a2a"))
    c.fill("rect", (x0 - 4, rt + 2, x1 + 4, rt + 2), C("c05a40"))
    c.outline()
    record("shrine", x0 - 10, x1 + d // 2, d, mid)
    return c


# ===================================================================== barn

def barn():
    """A farmstead's barn: red planked walls on a stone footing, a gambrel
    roof of old shingles, great double doors with a white cross brace, a
    hay loft door above with hay spilling out, a weathervane."""
    c = Face(W, H)
    x0, x1, d = 50, 150, 80
    wall_top = GROUND - 78
    red = ramp("b8483a", "94342a", "64201c")
    c.shadow(128 + d // 3, GROUND - back(d) // 2, 84, back(d) // 2 + 8, 70)
    side = Face(d, GROUND - wall_top)
    planks(side, 0, d - 1, 0, GROUND - wall_top - 12, red, 3, width=6)
    blocks(side, 0, d - 1, GROUND - wall_top - 11, GROUND - wall_top - 1, STONE, 4, rows=(5, 6), sizes=(8, 14))
    for u in (20, 52):
        window(side, u, 18, 12, 12, frame=C("f0ece0"), sill=False)
    paste_side(c, x1 + 1, wall_top, side)
    planks(c, x0, x1, wall_top, GROUND - 12, red, 5, width=6)
    blocks(c, x0, x1, GROUND - 11, GROUND - 1, STONE, 6, rows=(5, 6), sizes=(8, 14))
    # The gambrel roof: steep lower planes, shallow upper ones.
    roof = ramp("8a7464", "6a5648", "4a3c32")
    mid = (x0 + x1) // 2
    knee_y = wall_top - 36
    peak = wall_top - 58
    for (a, b, lit) in (((x0 + 14, knee_y), (x0 - 6, wall_top + 5), True), ((x1 - 14, knee_y), (x1 + 6, wall_top + 5), False),
                        ((mid, peak), (x0 + 14, knee_y), True), ((mid, peak), (x1 - 14, knee_y), False)):
        plane(c, a, b, d + 4, tiles_tex(roof, lit, int(a[0]), "tile"))
    for u in range(d + 5):
        c.put(mid + u, peak - back(u) - 1, shade(roof[0], 1.15))
    tri = Face(W, H)
    tri.fill("poly", [(x0, wall_top), (x0 + 14, knee_y + 2), (mid, peak + 3), (x1 - 14, knee_y + 2), (x1, wall_top)], red[1])
    for x in range(x0, x1 + 1, 6):
        for y in range(peak, wall_top):
            if (x, y) in tri.filled:
                tri.put(x, y, red[2])
    put_face(c, tri, 0, 0)
    for (a, b) in (((x0 - 6, wall_top + 5), (x0 + 14, knee_y)), ((x0 + 14, knee_y), (mid, peak)), ((mid, peak), (x1 - 14, knee_y)), ((x1 - 14, knee_y), (x1 + 6, wall_top + 5))):
        c.fill("line", (a[0], a[1], b[0], b[1]), C("f0ece0"), 2)
    # The hay loft door with hay spilling, its hoist beam.
    c.fill("rect", (mid - 10, wall_top - 30, mid + 10, wall_top - 6), C("3a2418"))
    r = random.Random(8)
    for k in range(40):
        hx, hy = mid - 9 + r.randint(0, 18), wall_top - 14 + r.randint(0, 8)
        c.put(hx, hy, r.choice([C("e8c870"), C("d0a848"), C("f0dc90")]))
    c.fill("rect", (mid - 2, peak + 6, mid + 2, peak + 10), DARK_WOOD[1])
    # The great doors: two leaves, each with a white X brace.
    dx0, dx1 = mid - 26, mid + 26
    dy0 = GROUND - 60
    for (a, b) in ((dx0, mid - 1), (mid + 1, dx1)):
        c.fill("rect", (a, dy0, b, GROUND - 2), shade(red[1], 0.92))
        c.fill("rect", (a, dy0, b, dy0 + 2), C("f0ece0"))
        c.fill("rect", (a, GROUND - 4, b, GROUND - 2), C("f0ece0"))
        c.fill("rect", (a, dy0, a + 2, GROUND - 2), C("f0ece0"))
        c.fill("rect", (b - 2, dy0, b, GROUND - 2), C("f0ece0"))
        c.fill("line", (a + 2, dy0 + 2, b - 2, GROUND - 4), C("f0ece0"), 2)
        c.fill("line", (b - 2, dy0 + 2, a + 2, GROUND - 4), C("f0ece0"), 2)
    # The weathervane: an iron rooster on the ridge.
    vx, vy = mid + 10, peak - back(10) - 2
    c.fill("rect", (vx, vy - 16, vx, vy), IRON)
    c.fill("poly", [(vx - 6, vy - 18), (vx + 4, vy - 22), (vx + 7, vy - 17), (vx + 2, vy - 14), (vx - 4, vy - 15)], IRON)
    c.fill("rect", (vx - 5, vy - 10, vx + 5, vy - 10), IRON)
    # Hay bales by the doors.
    for (hx, hy) in ((x0 - 22, GROUND - 14), (x0 - 18, GROUND - 26)):
        c.fill("rect", (hx, hy, hx + 18, hy + 11), C("e0c060"))
        c.fill("rect", (hx, hy, hx + 18, hy), C("f0d880"))
        c.fill("rect", (hx + 6, hy, hx + 6, hy + 11), C("8a6a40"))
        c.fill("rect", (hx + 12, hy, hx + 12, hy + 11), C("8a6a40"))
    c.outline()
    record("barn", x0 - 22, x1 + d // 2, d, mid)
    return c


DRAW = {"stall": stall, "smithy": smithy, "pavilion": pavilion, "watchtower": watchtower, "mausoleum": mausoleum,
        "crypt": crypt, "shrine": shrine, "barn": barn}


def main(only=None):
    sheet = Image.new("RGBA", (W * len(KINDS), H), (0, 0, 0, 0))
    for k, kind in enumerate(KINDS):
        if only and kind not in only:
            continue
        sheet.paste(DRAW[kind]().img, (k * W, 0))
    if only:
        return sheet
    sheet.save(os.path.join(ROOT, "assets", "sprites", "structures.png"))
    rise = GROUND - FOOT - H // 2
    lines = [
        "extends RefCounted",
        "## Written by tools/generate_structures.py: each structure's frame in",
        "## assets/sprites/structures.png, and, in pixels from its own position (the",
        "## middle of its front, on the ground), its door and the ground it covers.",
        "",
        "const SPRITE_Y := %d.0" % -rise,
        "const FRAMES := {",
    ]
    for k, kind in enumerate(KINDS):
        lines.append('\t"%s": %d,' % (kind, k))
    lines += ["}", "const DOORS := {"]
    for kind in KINDS:
        lines.append('\t"%s": %d.0,' % (kind, DOORS[kind] - W // 2))
    lines += ["}", "## Rect2(left, top, width, depth).", "const FOOTPRINTS := {"]
    for kind in KINDS:
        a, b, d = FOOTPRINTS[kind]
        depth = (d + 1) // 2
        lines.append('\t"%s": Rect2(%d, %d, %d, %d),' % (kind, a - W // 2, FOOT - depth - 2, b - a, depth + 2))
    lines.append("}")
    with open(os.path.join(ROOT, "scripts", "world", "structure_art.gd"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("structures:", ", ".join(KINDS))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        main(sys.argv[3:]).save(sys.argv[2])
    else:
        main()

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


# The structures are drawn in the same three-quarter top-down view as the
# houses (tools/houses_topdown.py): square to you, roofs and tops seen from
# above running back up the screen, fronts below.
import houses_topdown as td
from houses_topdown import CX, Roof, skin, draw_roof, bargeboards, gable, wall, stone_skin, plank_skin, timber_frame, foundation
from houses_topdown import quoins, chimney, ground_shadow, BLUE_GLASS, TIMBER


def rec(kind, x0, x1, run, door_x):
    FOOTPRINTS[kind] = (x0, x1, int(run * 1.4))
    DOORS[kind] = door_x


def top_slab(c, x0, x1, y_front, depth, stone, seed, joints=14):
    """The flat top of a block seen from above: from its front edge back
    `depth` pixels up the screen, lit, with joints between its slabs."""
    for y in range(y_front - depth, y_front):
        for x in range(x0, x1 + 1):
            colour = stone[0]
            if (x - x0) % joints == 0 or (y - y_front) % 12 == 0:
                colour = stone[1]
            if y == y_front - depth:
                colour = shade(stone[0], 1.1)
            c.put(x, y, colour)
    c.fill("rect", (x0, y_front - 1, x1, y_front), stone[2])


# ===================================================================== stall

def stall():
    """A market stall seen from above: a red and cream striped awning on
    four posts, the counter in front laid with apples, loaves and cloth,
    crates and a barrel beside it, a painted sign hanging from a post."""
    c = Face(W, H)
    x0, x1 = 80, 176
    ground_shadow(c, x0 - 10, x1 + 10)
    # The counter: its top seen from above with the goods, its front of planks.
    top_slab(c, x0, x1, GROUND - 30, 16, ramp("c8a070", "a07a50", "6a4c30"), 2, joints=8)
    wall(c, x0, x1, GROUND - 30, GROUND - 1, plank_skin(WOOD, 4))
    for k in range(10):
        ax, ay = x0 + 8 + (k % 5) * 5, GROUND - 40 + (k // 5) * 5
        c.fill("ellipse", (ax - 2, ay - 2, ax + 2, ay + 2), C("c83a3a") if k % 3 else C("e0b040"))
        c.put(ax - 1, ay - 1, C("ff9a8a"))
    for k in range(3):
        lx = x0 + 42 + k * 10
        c.fill("ellipse", (lx - 4, GROUND - 42, lx + 4, GROUND - 34), C("c88a40"))
        c.fill("line", (lx - 2, GROUND - 40, lx + 1, GROUND - 38), C("f0c880"))
    for k, col in enumerate(("4a6ab0", "6a8a4a", "b8a060")):
        bx = x0 + 74 + k * 7
        c.fill("rect", (bx, GROUND - 44, bx + 6, GROUND - 33), C(col))
        c.fill("rect", (bx, GROUND - 44, bx + 6, GROUND - 44), shade(C(col), 1.3))
    # The front posts and the awning above, seen from over it.
    for x in (x0 - 4, x1 + 1):
        post(c, x, GROUND - 92, GROUND - 1)
    ay0, ay1 = GROUND - 170, GROUND - 92
    for y in range(ay0, ay1 + 1):
        for x in range(x0 - 10, x1 + 11):
            stripe = ((x - x0 + 10) // 9) % 2 == 0
            colour = C("c84a4a") if stripe else C("f0e6d0")
            t = (y - ay0) / (ay1 - ay0)
            colour = shade(colour, 1.06 - 0.16 * t)
            if (x - x0 + 10) % 9 == 0:
                colour = shade(colour, 0.88)
            c.put(x, y, colour)
    for x in range(x0 - 10, x1 + 11):
        colour = C("c84a4a") if ((x - x0 + 10) // 9) % 2 == 0 else C("f0e6d0")
        depth = 7 if abs(((x - x0 + 10) % 9) - 4) < 3 else 4
        c.fill("rect", (x, ay1 + 1, x, ay1 + depth), shade(colour, 0.82))
    c.fill("rect", (x0 - 10, ay0, x1 + 10, ay0 + 1), shade(C("c84a4a"), 1.15))
    sx = x1 + 10
    c.fill("rect", (sx - 6, GROUND - 82, sx + 12, GROUND - 81), DARK_WOOD[1])
    c.fill("rect", (sx, GROUND - 78, sx + 12, GROUND - 64), C("d8b880"))
    c.fill("ellipse", (sx + 3, GROUND - 76, sx + 9, GROUND - 68), C("c83a3a"))
    crate(c, x0 - 30, GROUND - 14)
    crate(c, x0 - 26, GROUND - 28, 12, 11)
    barrel(c, x1 + 14, GROUND - 20)
    c.outline()
    rec("stall", x0 - 30, x1 + 30, 50, (x0 + x1) // 2)
    return c


# ==================================================================== smithy

def smithy():
    """A smithy: a slate roof on posts seen from above, its back wall of
    stone, the forge under it glowing, a stout chimney through the roof,
    an anvil out front, a quenching tub and a rack of tools."""
    c = Face(W, H)
    x0, x1 = 64, 192
    ground_shadow(c, x0, x1)
    roof_colours, kind = ramp("9aa2b4", "727c90", "4e5668"), "slate"
    # Under the roof: the dark inside, the forge's mouth glowing.
    c.fill("rect", (x0 + 4, GROUND - 60, x1 - 4, GROUND - 1), C("2a2026"))
    fx0, fx1 = x0 + 16, x0 + 70
    wall(c, fx0, fx1, GROUND - 40, GROUND - 6, stone_skin(DARK_STONE, 3, sparse=False))
    r = random.Random(7)
    for x in range(fx0 + 6, fx1 - 5):
        for y in range(GROUND - 30, GROUND - 22):
            c.lit(x, y, r.choice([C("ff8a30"), C("ffb040"), C("e05a20"), C("ffd070")]))
    # The roof: one slope tilted toward you, seen from above.
    roof = Roof(GROUND - 70, x1 - CX + 10, 0.0, 96)
    for y in range(int(roof.top), int(roof.apex) + 1):
        for x in range(x0 - 10, x1 + 11):
            v = y - roof.top
            colour = skin(kind, roof_colours, 4)(-1 if x < CX else 1, abs(x - CX) + 200, v, roof.run)
            c.put(x, y, colour if x < x1 - 10 else shade(colour, 0.9))
    c.fill("rect", (x0 - 10, int(roof.apex) + 1, x1 + 10, int(roof.apex) + 4), DARK_WOOD[1])
    c.fill("rect", (x0 - 10, int(roof.top) - 2, x1 + 10, int(roof.top)), shade(roof_colours[0], 1.05))
    for x in (x0, x1 - 4):
        post(c, x, int(roof.apex) + 4, GROUND - 1, DARK_WOOD, 5)
    chimney(c, fx0 + 18, int(roof.top) + 60, 64, DARK_STONE, ember=True, w=20)
    # The anvil, tub and tools in the open before it.
    ax = x0 + 92
    c.fill("rect", (ax, GROUND - 14, ax + 14, GROUND - 1), WOOD[1])
    c.fill("poly", [(ax - 8, GROUND - 26), (ax + 18, GROUND - 26), (ax + 22, GROUND - 22), (ax + 16, GROUND - 18), (ax - 2, GROUND - 18)], C("4a4e5a"))
    c.fill("rect", (ax - 6, GROUND - 26, ax + 16, GROUND - 25), C("b8c0cc"))
    barrel(c, x1 + 4, GROUND - 16, 16, 15)
    c.fill("ellipse", (x1 + 5, GROUND - 20, x1 + 19, GROUND - 15), C("5a8ac8"))
    rx = x1 - 40
    c.fill("rect", (rx, GROUND - 56, rx + 30, GROUND - 54), DARK_WOOD[1])
    for k in range(4):
        tx = rx + 3 + k * 7
        c.fill("rect", (tx, GROUND - 54, tx, GROUND - 32), WOOD[2])
        c.fill("rect", (tx - 2, GROUND - 34 + (k % 2) * 2, tx + 2, GROUND - 30), C("8a8e98"))
    c.outline()
    rec("smithy", x0, x1 + 22, 60, x0 + 100)
    return c


# ================================================================= pavilion

def pavilion():
    """The travelling pavilion, a big top: a tall cone of red and cream
    gores rising to a striped cupola and a gold finial with a long pennant,
    a scalloped valance of blue and gold round its rim, a drum of striped
    cloth below, the front flaps tied back on a lit doorway with a painted
    board over it, bunting strung from side poles, guy ropes pegged out,
    and a ring of sawdust trodden in front."""
    c = Face(W, H)
    cx, base, r = CX, GROUND - 4, 74
    red, cream = ramp("e05a5a", "c0343c", "862028"), ramp("fff6e4", "eadcc0", "b8a888")
    blue, gold = ramp("6a8ad8", "3a5aa8", "26386e"), ramp("fff0a0", "e8c060", "a8802c")
    rope = C("8a7454")
    ground_shadow(c, cx - r - 10, cx + r + 10)
    # Sawdust trodden in front of the door.
    for y in range(base - 4, base + 6):
        for x in range(cx - 40, cx + 41):
            d = ((x - cx) / 40) ** 2 + ((y - base - 1) / 5) ** 2
            if d <= 1 and (x * 7 + y * 3) % 5:
                c.put(x, y, shade(C("c8a870"), 1.0 - 0.15 * d))
    wall_top = base - 50

    def sag(x, rad, k=0.24):
        return int(round(math.sqrt(max(0.0, 1 - ((x - cx) / (rad + 0.5)) ** 2)) * rad * k))

    def gore(u, n=14):
        """Which stripe a point is on, from where it lies across the round
        (-1 left edge .. 1 right edge), so stripes narrow toward the sides."""
        a = math.asin(max(-1.0, min(1.0, u)))
        return int((a + math.pi / 2) / (math.pi / n))

    def light(u):
        return 1.1 - 0.32 * (u + 1) / 2

    # The drum: upright stripes going round, lit on the left.
    for x in range(cx - r, cx + r + 1):
        u = (x - cx) / r
        k = light(u)
        band = gore(u, 18)
        for y in range(wall_top, base + sag(x, r)):
            col = red[1] if band % 2 == 0 else cream[1]
            if y > base + sag(x, r) - 3:
                col = shade(col, 0.8)
            c.put(x, y, shade(col, k))
    door_w, door_h = 20, 28
    # The doorway: an arched mouth, warm light deep inside, a striped rug.
    arch = 11
    top = base - door_h
    for y in range(top, base + 1):
        if y < top + arch:
            dy = top + arch - y
            half = math.sqrt(max(0.0, arch * arch - dy * dy))
        else:
            half = arch
        for x in range(int(round(cx - half)), int(round(cx + half)) + 1):
            glow = 1 - abs(x - cx) / (arch + 1)
            depth = (y - top) / door_h
            c.put(x, y, shade(C("2a1a14"), 0.9 + 1.3 * glow * depth))
    for x in range(cx - 10, cx + 11):
        for y in range(base - 3, base + 1):
            c.put(x, y, C("a83a3a") if (x // 3) % 2 else C("e8c060"))
    # The flaps folded back to either side, tied with gold cord: a striped
    # triangle of cloth each, its folded edge trimmed in gold.
    for side in (-1, 1):
        tie = (cx + side * (arch + 13), top + 14)
        tri = [(cx + side * arch, top + 2), tie, (cx + side * (arch + 1), base)]
        c.fill("poly", tri, shade(cream[1], 0.95 if side < 0 else 0.8))
        c.fill("line", (cx + side * arch, top + 2, tie[0], tie[1]), gold[1])
        c.fill("line", (tie[0], tie[1], cx + side * (arch + 1), base), shade(gold[1], 0.85))
        c.fill("rect", (tie[0] - 1, tie[1] - 1, tie[0] + 1, tie[1] + 1), gold[0])
        c.put(tie[0], tie[1] + 2, gold[2]); c.put(tie[0], tie[1] + 3, gold[1])
    # The roof: a cone from the rim up to the cupola.
    rx, ry = r + 8, int((r + 8) * 0.26)
    # The rim's front lip just overhangs the drum's top.
    cy = wall_top - ry + 4
    apex = cy - 96
    for y in range(apex, cy + ry + 1):
        if y <= cy:
            half = rx * (y - apex) / (cy - apex)
        else:
            half = rx * math.sqrt(max(0.0, 1 - ((y - cy) / ry) ** 2))
        for x in range(int(cx - half), int(cx + half) + 1):
            u = (x - cx) / max(half, 0.5)
            band = gore(u, 14)
            col = red[1] if band % 2 == 0 else cream[1]
            # A seam between gores, and the cloth pulled taut: lighter in
            # the middle of each gore.
            a = math.asin(max(-1.0, min(1.0, u)))
            within = ((a + math.pi / 2) / (math.pi / 14)) % 1.0
            if within < 0.08:
                col = shade(col, 0.82)
            elif 0.35 < within < 0.65:
                col = shade(col, 1.05)
            up = (cy - y) / (cy - apex) if y <= cy else 0
            c.put(x, y, shade(col, light(u) * (1.0 - 0.06 * up)))
    # The valance: scallops of blue and gold hanging under the rim, gold
    # piping along it.
    for x in range(cx - rx, cx + rx + 1):
        u = (x - cx) / rx
        rim = cy + int(round(ry * math.sqrt(max(0.0, 1 - u * u))))
        k = light(u)
        c.put(x, rim, shade(gold[0], k))
        c.put(x, rim + 1, shade(gold[1], k))
        slot = (x - (cx - rx)) // 9
        dx = ((x - (cx - rx)) % 9 - 4) / 4.5
        drop = int(round(6 * math.sqrt(max(0.0, 1 - dx * dx))))
        col = blue[1] if slot % 2 == 0 else gold[1]
        for y in range(rim + 2, rim + 2 + drop):
            c.put(x, y, shade(col, k * (0.9 if y == rim + 1 + drop else 1.0)))
    # The cupola: a little striped drum and cone at the top, a gold finial.
    for x in range(cx - 7, cx + 8):
        u = (x - cx) / 7
        for y in range(apex - 8, apex + 2):
            c.put(x, y, shade(red[1] if gore(u, 6) % 2 == 0 else cream[1], light(u)))
    for y in range(apex - 18, apex - 7):
        half = 9 * (y - (apex - 18)) / 11
        for x in range(int(cx - half), int(cx + half) + 1):
            c.put(x, y, shade(blue[1], light((x - cx) / max(half, 0.5))))
    for x in range(cx - 9, cx + 10):
        c.put(x, apex - 7, gold[1])
    c.fill("ellipse", (cx - 2, apex - 23, cx + 2, apex - 19), gold[1])
    c.put(cx - 1, apex - 22, gold[0])
    c.fill("rect", (cx, apex - 44, cx, apex - 23), C("5a4a3a"))
    # The long pennant, forked, red with a gold band.
    pts = [(cx + 1, apex - 44), (cx + 18, apex - 42), (cx + 32, apex - 38), (cx + 24, apex - 36), (cx + 33, apex - 33), (cx + 16, apex - 34), (cx + 1, apex - 36)]
    c.fill("poly", pts, red[1])
    c.fill("line", (cx + 2, apex - 43, cx + 20, apex - 41), red[0])
    c.fill("line", (cx + 6, apex - 40, cx + 18, apex - 38), gold[1])
    # Side poles with bunting strung up to the cupola, guy ropes pegged out.
    for side in (-1, 1):
        px = cx + side * (rx + 14)
        ptop = base - 70
        c.fill("rect", (px - 1, ptop, px, base + 2), WOOD[1])
        c.fill("rect", (px - 1, ptop, px - 1, base + 2), WOOD[0])
        c.fill("ellipse", (px - 2, ptop - 3, px + 1, ptop), gold[1])
        # The string sags between the pole and the cupola.
        x_a, y_a, x_b, y_b = px, ptop + 1, cx + side * 6, apex - 2
        steps = abs(x_b - x_a)
        for k in range(steps + 1):
            t = k / steps
            x = round(x_a + (x_b - x_a) * t)
            y = round(y_a + (y_b - y_a) * t + 14 * math.sin(math.pi * t))
            c.put(x, y, rope)
            if k % 7 == 3 and 0.08 < t < 0.92:
                colours = (red[1], blue[1], gold[1], C("4a9a5a"))
                flag = colours[(k // 7) % 4]
                for d in range(4):
                    for e in range(-(3 - d) // 2, (3 - d) // 2 + 1):
                        c.put(x + e, y + 1 + d, shade(flag, 1.0 if side < 0 else 0.85))
        # A guy rope from the rim to a peg in the ground.
        gx0, gy0 = cx + side * (rx - 4), cy + 6
        gx1, gy1 = cx + side * (rx + 26), base + 4
        c.fill("line", (gx0, gy0, gx1, gy1), rope)
        c.fill("rect", (gx1 - 1, gy1 - 1, gx1 + 1, gy1 + 1), WOOD[2])
    # The painted board over the door, and lanterns either side.
    bx0, bx1, by = cx - 16, cx + 16, base - door_h - 11
    c.fill("rect", (bx0, by, bx1, by + 9), C("3a5aa8"))
    c.fill("rect", (bx0, by, bx1, by), gold[0])
    c.fill("rect", (bx0, by + 9, bx1, by + 9), gold[2])
    for k, sx in enumerate(range(bx0 + 5, bx1 - 2, 8)):
        c.put(sx, by + 4, gold[0]); c.put(sx - 1, by + 5, gold[1]); c.put(sx + 1, by + 5, gold[1]); c.put(sx, by + 6, gold[1])
    lantern(c, cx - door_w - 14, wall_top + 14, chain=2)
    lantern(c, cx + door_w + 14, wall_top + 14, chain=2)
    c.outline()
    rec("pavilion", cx - r, cx + r, 70, cx)
    return c


# =============================================================== watchtower

def watchtower():
    """A ruined round watchtower seen from above: its wall a ring of stone
    whose broken top you look into, dark inside with a fallen beam, the
    front of the tower below with its old doorway and a ladder, ivy, and
    fallen blocks round its foot."""
    c = Face(W, H)
    cx, base, r = CX, GROUND - 2, 42
    height = 120
    ground_shadow(c, cx - r - 20, cx + r + 20)
    top = base - height
    ry = r // 2
    # The front of the cylinder.
    for x in range(cx - r, cx + r + 1):
        t = (x - (cx - r)) / (2 * r)
        k = 0.88 + 0.3 * math.sin(math.pi * min(t * 1.6, 1.0)) - 0.4 * max(0.0, t - 0.55)
        sag = int(round(math.sqrt(max(0.0, 1 - ((x - cx) / (r + 0.5)) ** 2)) * ry))
        brk = int(18 * max(0.0, 1 - abs(t - 0.75) * 4))
        for y in range(top + sag + brk, base + sag):
            row = (y - top) // 7
            joint = (x * 3 + row * 11) % 13 == 0 or (y - top) % 7 == 6
            c.put(x, y, shade(STONE[2] if joint else STONE[1], k))
    # The top seen from above: the wall's thickness as a lit ring, the dark
    # hollow within, the break dropping the ring on the east.
    for y in range(top - ry - 1, top + ry + 2):
        for x in range(cx - r, cx + r + 1):
            d = ((x - cx) / (r + 0.5)) ** 2 + ((y - top) / (ry + 0.5)) ** 2
            if d > 1:
                continue
            t = (x - (cx - r)) / (2 * r)
            drop = int(18 * max(0.0, 1 - abs(t - 0.75) * 4)) if y > top else 0
            inner = ((x - cx) / (r - 7.5)) ** 2 + ((y - top) / (ry - 4.5)) ** 2
            if inner < 1:
                c.put(x, y + (0 if y <= top else 0), C("1e1a22") if y > top - ry + 6 else C("2e2a34"))
            elif drop == 0:
                c.put(x, y, shade(STONE[0], 1.1) if y < top else STONE[0])
    c.fill("line", (cx - 26, top - 4, cx + 20, top + 8), C("3a2a1e"), 3)
    for x in range(cx - r + 4, cx - r + 30, 6):
        c.put(x, top - ry + 2, C("6a8a44"))
    # The old doorway, the ladder, ivy and fallen stones.
    dyy = base - 30
    c.fill("rect", (cx - 9, dyy - 22, cx + 9, dyy), C("1c1a22"))
    c.fill("ellipse", (cx - 9, dyy - 30, cx + 9, dyy - 14), C("1c1a22"))
    for s in (-1, 1):
        c.fill("line", (cx + s * 8, dyy + 2, cx + s * 11 + 3, base + 14), WOOD[1], 2)
    for kk in range(5):
        y = dyy + 6 + kk * 7
        c.fill("line", (cx - 8 + kk // 2, y, cx + 10 + kk // 2, y), WOOD[0])
    vines(c, cx - r + 2, cx - r + 18, top + 10, base, 5, 4)
    rubble(c, cx - r - 14, base + 4, 2)
    rubble(c, cx + r + 16, base + 2, 6, 6)
    c.outline()
    rec("watchtower", cx - r, cx + r, 2 * r * 0.7, cx)
    return c


# ================================================================ mausoleum

def mausoleum():
    """A graveyard's mausoleum: a stone tomb with a gabled roof of stone
    slabs seen from above, a pediment with a carved skull, two pillars
    by an iron-barred door, steps, urns, moss creeping up its foot."""
    c = Face(W, H)
    stone = ramp("a8a4ac", "86828c", "5c5866")
    ww = 104
    x0, x1 = CX - ww // 2, CX + ww // 2 - 1
    beam_y = GROUND - 62
    ground_shadow(c, x0, x1)
    face = stone_skin(stone, 3, sparse=False)
    wall(c, x0, x1, beam_y, GROUND - 1, face)
    roof = Roof(beam_y - (ww // 2) * 0.6, ww // 2 + 8, 0.6, 90)
    draw_roof(c, roof, skin("slate", ramp("9a96a0", "76727e", "54505c"), 5), [stone[0], stone[1], stone[2]], ramp("8a8692", "6a6672", "4a4652"))
    gable(c, roof, x0, x1, beam_y, face)
    bargeboards(c, roof, stone, 5)
    gy = int(roof.apex) + 22
    c.fill("ellipse", (CX - 6, gy - 6, CX + 6, gy + 5), stone[0])
    c.fill("rect", (CX - 3, gy + 5, CX + 3, gy + 8), stone[0])
    for ex in (CX - 3, CX + 2):
        c.fill("rect", (ex, gy - 2, ex + 1, gy), C("2a2630"))
    c.fill("rect", (x0 - 4, beam_y - 2, x1 + 4, beam_y + 2), stone[0])
    for px in (x0 + 8, x1 - 16):
        c.fill("rect", (px, beam_y + 3, px + 8, GROUND - 6), stone[0])
        c.fill("rect", (px, beam_y + 3, px + 1, GROUND - 6), shade(stone[0], 1.1))
        c.fill("rect", (px + 7, beam_y + 3, px + 8, GROUND - 6), stone[2])
    c.fill("rect", (CX - 14, GROUND - 46, CX + 14, GROUND - 6), C("2a2c34"))
    c.fill("ellipse", (CX - 14, GROUND - 56, CX + 14, GROUND - 36), C("2a2c34"))
    for x in range(CX - 11, CX + 12, 5):
        c.fill("rect", (x, GROUND - 52, x + 1, GROUND - 6), C("4a4e58"))
    c.fill("rect", (CX - 12, GROUND - 30, CX + 12, GROUND - 29), C("4a4e58"))
    for kk in range(2):
        c.fill("rect", (x0 - 2 - kk * 3, GROUND - 6 + kk * 3, x1 + 2 + kk * 3, GROUND - 3 + kk * 3), shade(stone[1], 1.05 - 0.08 * kk))
    for ux in (x0 - 16, x1 + 6):
        c.fill("ellipse", (ux, GROUND - 22, ux + 10, GROUND - 6), stone[1])
        c.fill("rect", (ux + 2, GROUND - 25, ux + 8, GROUND - 21), stone[0])
    r = random.Random(4)
    for x in range(x0, x1):
        for y in range(GROUND - 14, GROUND - 1):
            if (x, y) in c.filled and r.random() < 0.18 * (y - (GROUND - 14)) / 13:
                c.put(x, y, C("6a8a44"))
    c.outline()
    rec("mausoleum", x0 - 16, x1 + 16, 90, CX)
    return c


# ==================================================================== crypt

def crypt():
    """A sealed crypt's way down: a low stone gatehouse whose flat top of
    great slabs you see from above, carved skulls along its lintel, the
    dark opening with steps going down to a cold blue light, the great
    door slab pushed aside."""
    c = Face(W, H)
    stone = ramp("8a8494", "66606e", "44404c")
    x0, x1 = 80, 176
    front_top = GROUND - 66
    ground_shadow(c, x0, x1 + 30)
    top_slab(c, x0 - 4, x1 + 4, front_top, 70, [shade(stone[0], 1.05), stone[1], stone[2]], 6, joints=20)
    wall(c, x0, x1, front_top, GROUND - 1, stone_skin(stone, 4, sparse=False))
    ox0, ox1 = x0 + 18, x1 - 18
    c.fill("rect", (ox0, GROUND - 44, ox1, GROUND - 1), C("141218"))
    for kk in range(6):
        y = GROUND - 4 - kk * 7
        w = ox1 - ox0 - 6 - kk * 3
        c.fill("rect", (CX - w // 2, y - 2, CX + w // 2, y), shade(stone[1], 1.0 - kk * 0.12))
        c.fill("rect", (CX - w // 2, y - 2, CX + w // 2, y - 2), shade(stone[0], 1.0 - kk * 0.12))
    for x in range(CX - 6, CX + 7):
        c.lit(x, GROUND - 44, C("6a8ad8"))
    c.fill("rect", (x0 - 4, front_top - 2, x1 + 4, front_top + 14), stone[1])
    c.fill("rect", (x0 - 4, front_top - 2, x1 + 4, front_top - 2), shade(stone[0], 1.1))
    for sx in (x0 + 18, CX, x1 - 18):
        c.fill("ellipse", (sx - 5, front_top + 1, sx + 5, front_top + 10), shade(stone[0], 1.1))
        c.fill("rect", (sx - 3, front_top + 2, sx - 2, front_top + 4), C("1c1a22"))
        c.fill("rect", (sx + 2, front_top + 2, sx + 3, front_top + 4), C("1c1a22"))
    c.fill("poly", [(x1 + 8, GROUND - 2), (x1 + 6, GROUND - 54), (x1 + 30, GROUND - 48), (x1 + 34, GROUND + 2)], stone[1])
    c.fill("line", (x1 + 8, GROUND - 2, x1 + 6, GROUND - 54), stone[0])
    rubble(c, x0 - 16, GROUND - 2, 9, 4, stone)
    c.outline()
    rec("crypt", x0, x1 + 34, 50, CX)
    return c


# =================================================================== shrine

def shrine():
    """A wayside shrine: a stepped stone platform, red pillars, a roof of
    green glazed tiles seen from above with a gold-trimmed gable, and in
    the back wall's niche a small statue with candles."""
    c = Face(W, H)
    stone = ramp("c8c0b0", "a49c8c", "746c5e")
    ww = 108
    x0, x1 = CX - ww // 2, CX + ww // 2 - 1
    ground_shadow(c, x0 - 10, x1 + 10)
    # The platform: two steps whose tops you see.
    top_slab(c, x0 - 10, x1 + 10, GROUND - 6, 24, stone, 7)
    wall(c, x0 - 10, x1 + 10, GROUND - 6, GROUND - 1, stone_skin(stone, 9, sparse=False))
    beam_y = GROUND - 86
    # The back wall in shadow under the roof, its niche and statue.
    c.fill("rect", (x0 + 6, beam_y, x1 - 6, GROUND - 40), shade(stone[1], 0.8))
    c.fill("rect", (CX - 12, beam_y + 14, CX + 12, GROUND - 42), C("4a4038"))
    c.fill("ellipse", (CX - 5, beam_y + 18, CX + 5, beam_y + 28), stone[0])
    c.fill("poly", [(CX - 7, GROUND - 42), (CX - 5, beam_y + 28), (CX + 5, beam_y + 28), (CX + 7, GROUND - 42)], stone[0])
    for ox in (CX - 16, CX + 14):
        c.fill("rect", (ox, GROUND - 48, ox + 2, GROUND - 42), C("f0e8d0"))
        c.lit(ox + 1, GROUND - 50, C("ffd070"))
    for px in (x0, x1 - 6):
        c.fill("rect", (px, beam_y, px + 6, GROUND - 6), C("a8402e"))
        c.fill("rect", (px, beam_y, px + 1, GROUND - 6), C("d0604a"))
        c.fill("rect", (px + 5, beam_y, px + 6, GROUND - 6), C("6a2418"))
    roof = Roof(beam_y - (ww // 2) * 0.7, ww // 2 + 16, 0.7, 78)
    draw_roof(c, roof, skin("tile", ramp("6aa88a", "4a8a6a", "2e604a"), 3), [C("6aa88a"), C("4a8a6a"), C("2e604a")], ramp("c05a40", "8a3a2a", "5a2418"))
    gable(c, roof, x0 + 6, x1 - 6, beam_y, lambda x, y: C("8a3a2a"))
    bargeboards(c, roof, ramp("f0d070", "c89a40", "8a6420"), 4)
    c.fill("rect", (x0 - 2, beam_y, x1 + 2, beam_y + 4), C("8a3a2a"))
    c.fill("rect", (x0 - 2, beam_y, x1 + 2, beam_y), C("c05a40"))
    c.fill("ellipse", (CX - 3, int(roof.apex) - 10, CX + 3, int(roof.apex) - 3), C("e8c060"))
    c.outline()
    rec("shrine", x0 - 10, x1 + 10, 70, CX)
    return c


# ===================================================================== barn

def barn():
    """A farmstead barn: red planked walls on a stone footing, a big roof
    of weathered shingles seen from above, great double doors with white
    cross braces, a hay loft door in the gable with hay spilling out."""
    c = Face(W, H)
    red = ramp("b8483a", "94342a", "64201c")
    ww = 140
    x0, x1 = CX - ww // 2, CX + ww // 2 - 1
    beam_y = GROUND - 70
    ground_shadow(c, x0, x1)
    face = plank_skin(red, 5, 7)
    wall(c, x0, x1, beam_y, GROUND - 1, face)
    foundation(c, x0, x1, GROUND - 1, STONE, 7, 6)
    roof = Roof(beam_y - (ww // 2) * 0.72, ww // 2 + 10, 0.72, int(min(ww * 0.78, beam_y - (ww // 2) * 0.72 - 10)))
    draw_roof(c, roof, skin("tile", ramp("a08470", "7a6252", "54443a"), 8), [C("a08470"), C("7a6252"), C("54443a")], ramp("f0ece0", "c8c0b0", "8a8478"))
    gable(c, roof, x0, x1, beam_y, face)
    bargeboards(c, roof, ramp("f0ece0", "d0c8b8", "9a9484"), 4)
    c.fill("rect", (x0 - 2, beam_y, x1 + 2, beam_y + 4), ramp("f0ece0", "d0c8b8", "9a9484")[1])
    ly = int(roof.apex) + 26
    c.fill("rect", (CX - 12, ly, CX + 12, ly + 22), C("3a2418"))
    rr = random.Random(8)
    for kk in range(46):
        c.put(CX - 11 + rr.randint(0, 22), ly + 12 + rr.randint(0, 9), rr.choice([C("e8c870"), C("d0a848"), C("f0dc90")]))
    c.fill("rect", (CX - 14, ly - 2, CX + 14, ly - 1), C("f0ece0"))
    dx0, dx1 = CX - 28, CX + 28
    dy0 = GROUND - 58
    for (a, b) in ((dx0, CX - 1), (CX + 1, dx1)):
        c.fill("rect", (a, dy0, b, GROUND - 2), shade(red[1], 0.9))
        for (r0, r1) in (((a, dy0), (b, dy0 + 2)), ((a, GROUND - 4), (b, GROUND - 2)), ((a, dy0), (a + 2, GROUND - 2)), ((b - 2, dy0), (b, GROUND - 2))):
            c.fill("rect", (r0[0], r0[1], r1[0], r1[1]), C("f0ece0"))
        c.fill("line", (a + 2, dy0 + 2, b - 2, GROUND - 4), C("f0ece0"), 2)
        c.fill("line", (b - 2, dy0 + 2, a + 2, GROUND - 4), C("f0ece0"), 2)
    for (hx, hy) in ((x0 - 24, GROUND - 14), (x0 - 20, GROUND - 26)):
        c.fill("rect", (hx, hy, hx + 18, hy + 11), C("e0c060"))
        c.fill("rect", (hx, hy, hx + 18, hy), C("f0d880"))
        c.fill("rect", (hx + 6, hy, hx + 6, hy + 11), C("8a6a40"))
        c.fill("rect", (hx + 12, hy, hx + 12, hy + 11), C("8a6a40"))
    c.outline()
    rec("barn", x0 - 24, x1, roof.run, CX)
    return c


DRAW = {"stall": stall, "smithy": smithy, "pavilion": pavilion, "watchtower": watchtower, "mausoleum": mausoleum,
        "crypt": crypt, "shrine": shrine, "barn": barn}


def main(only=None):
    # Drawn in our own code in the reference pack's look (tools/buildings_own.py);
    # it records each one's door and footprint into this module.
    import buildings_own as bo
    import generate_structures as _module
    sheet = Image.new("RGBA", (W * len(KINDS), H), (0, 0, 0, 0))
    for k, kind in enumerate(KINDS):
        if only and kind not in only:
            continue
        sheet.paste(bo.STRUCTURES[kind]().image(), (k * W, 0))
    if _module is not sys.modules[__name__]:
        DOORS.update(_module.DOORS)
        FOOTPRINTS.update(_module.FOOTPRINTS)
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

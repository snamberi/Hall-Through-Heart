"""Props redrawn in the houses' three-quarter top-down view
(tools/houses_topdown.py): each stands square to you, its front face below
and its top seen from above running back up the screen, no side face; light
from the upper left; a soft shadow at its foot. 64 x 64 canvas, foot near
row 60. One routine per prop; they replace the older drawings of the same
name in the decor sheet (generate_flora.write_decor_sheet).
"""
import math
import random

from generate_flora import C, ramp

WOOD = ramp("b08458", "86603c", "5a3e24")
DARK = ramp("7a5a40", "5a4030", "3a2a20")
PLANK_TOP = ramp("d0a878", "b08a5e", "86683e")
GREY = ramp("b8b4c0", "8a8692", "5e5a66")
GREY_TOP = ramp("d8d4e0", "b0acb8", "86828e")
IRON = ramp("8a8e98", "5a5e68", "3a3c44")
GOLD = ramp("f6d886", "cc9c40", "8a6424")
MOSS = ramp("7aa050", "5a8040", "3a5a2a")


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,)


def slab(c, x0, x1, y0, y1, colours, seams=0, vertical=True, seed=0):
    """A flat face filled with `colours` (light, mid, dark): lit along its
    top and left edges, dark along its bottom and right, with board seams
    every `seams` pixels if given."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            colour = colours[1]
            if seams and ((x - x0) % seams == 0 if vertical else (y - y0) % seams == 0):
                colour = colours[2]
            elif seams and ((x - x0) % seams == 1 if vertical else (y - y0) % seams == 1):
                colour = colours[0]
            if y == y0 or x == x0:
                colour = colours[0]
            if y == y1 or x == x1:
                colour = colours[2]
            c.put(x, y, colour)
    if seed:
        r = random.Random(seed)
        for _ in range((x1 - x0) * (y1 - y0) // 30):
            c.put(r.randint(x0 + 1, x1 - 1), r.randint(y0 + 1, y1 - 1), shade(colours[1], r.choice((0.88, 1.08))))


def top(c, x0, x1, y0, y1, colours, seams=0, vertical=True):
    """A top seen from above: brighter than the front, a lit back edge."""
    slab(c, x0, x1, y0, y1, [shade(colours[0], 1.08), colours[0], colours[1]], seams, vertical)


def flame(c, x, y, h=7, seed=0):
    cols = [C("fff2b0"), C("ffc850"), C("f08a2e"), C("b8401e")]
    r = random.Random(seed)
    for k in range(h):
        w = max(0, int((h - k) * 0.45))
        for dx in range(-w, w + 1):
            t = k / h
            col = cols[0] if abs(dx) < w * 0.4 and t > 0.2 else cols[1] if t > 0.35 else cols[2]
            if k == 0 and abs(dx) == w:
                col = cols[3]
            c.put(x + dx + (r.choice((-1, 0, 0)) if k > h - 3 else 0), y - k, col)


# ===================================================================== crate

def crate(c):
    # A wooden crate: its lid of boards seen from above with a cross brace,
    # the front of planks with a stencilled mark, iron corners.
    c.shadow(32, 60, 20, 3, 80)
    top(c, 14, 50, 22, 34, PLANK_TOP, seams=7)
    c.fill("line", (15, 23, 49, 33), WOOD[2])
    slab(c, 14, 50, 35, 58, WOOD, seams=8, vertical=False)
    c.fill("line", (15, 36, 49, 57), DARK[1], 2)
    for (x, y) in ((14, 35), (47, 35), (14, 55), (47, 55)):
        c.fill("rect", (x, y, x + 3, y + 3), IRON[1])
        c.put(x + 1, y + 1, IRON[0])
    c.fill("rect", (26, 42, 37, 49), shade(WOOD[1], 0.8))
    c.fill("rect", (28, 44, 35, 47), C("c8a878"))


def barrel(c):
    # An oak barrel seen from above-front: its round lid with a bung, the
    # bulging staves below shaded round, two iron hoops.
    c.shadow(32, 60, 16, 3, 80)
    for x in range(17, 48):
        t = (x - 17) / 30
        k = 1.12 - 0.42 * t
        bulge = int(round(math.sin(math.pi * t) * 2))
        for y in range(30 - bulge, 59 + bulge // 2):
            colour = WOOD[1] if (x - 17) % 5 else WOOD[2]
            c.put(x, y, shade(colour, k))
    for y in (35, 50):
        for x in range(16, 49):
            t = (x - 16) / 32
            c.put(x, y, shade(IRON[1], 1.1 - 0.4 * t))
            c.put(x, y + 1, shade(IRON[2], 1.0 - 0.3 * t))
    c.shade("ellipse", (17, 22, 47, 36), PLANK_TOP)
    c.fill("ellipse", (19, 24, 45, 34), C("a07a4e"))
    for x in range(22, 44, 5):
        c.fill("line", (x, 25, x, 33), C("8a6640"))
    c.fill("ellipse", (29, 27, 35, 31), DARK[2])


# ====================================================================== well

def well(c):
    # A village well: a round stone wall whose rim you look down on, dark
    # water inside, two posts and a little tiled roof with a winch, a bucket
    # on its rope.
    c.shadow(32, 61, 24, 3, 80)
    for x in range(10, 55):
        t = (x - 10) / 44
        k = 1.08 - 0.36 * t
        for y in range(40, 60):
            row = (y - 40) // 5
            joint = (y - 40) % 5 == 4 or (x + row * 4) % 9 == 0
            c.put(x, y, shade(GREY[2] if joint else GREY[1], k))
    c.shade("ellipse", (9, 32, 55, 48), GREY_TOP)
    c.fill("ellipse", (14, 35, 50, 45), C("1e2a3a"))
    c.fill("ellipse", (18, 37, 46, 43), C("2e4a6a"))
    c.put(25, 39, C("8ab8e0"))
    c.put(26, 39, C("8ab8e0"))
    for x in (13, 48):
        c.fill("rect", (x, 12, x + 3, 44), WOOD[1])
        c.fill("rect", (x, 12, x, 44), WOOD[0])
    c.fill("rect", (14, 19, 50, 21), DARK[1])
    c.fill("line", (31, 21, 31, 33), C("c8b890"))
    c.fill("rect", (28, 32, 34, 37), WOOD[1])
    c.fill("rect", (28, 32, 34, 32), IRON[0])
    for y in range(3, 15):
        w = (y - 3) * 2 + 10
        for x in range(32 - w // 2, 32 + w // 2 + 1):
            colour = C("c06a4a") if (y // 3 + x // 6) % 2 else C("a8543a")
            if x < 32:
                colour = shade(colour, 1.1)
            c.put(x, y, colour)
    c.fill("rect", (6, 14, 58, 15), C("6a3424"))


# ===================================================================== table

def table(c):
    # A plain table: its top of boards seen from above, the front apron and
    # four legs, a mug and a loaf on it.
    c.shadow(32, 60, 22, 3, 70)
    for x in (12, 49):
        c.fill("rect", (x, 40, x + 3, 59), DARK[1])
        c.fill("rect", (x, 40, x, 59), DARK[0])
    for x in (15, 46):
        c.fill("rect", (x, 36, x + 2, 52), DARK[2])
    top(c, 9, 55, 22, 38, PLANK_TOP, seams=8, vertical=False)
    slab(c, 9, 55, 39, 43, WOOD)
    c.fill("rect", (18, 26, 24, 33), C("8aa0b8"))
    c.fill("rect", (18, 26, 24, 27), C("f4f4f0"))
    c.fill("ellipse", (34, 26, 46, 33), C("c88a40"))
    c.fill("line", (37, 28, 42, 28), C("f0c880"))


# ===================================================================== shelf

def shelf(c):
    # A bookshelf: its top seen from above, three shelves of books in many
    # colours, one lying flat, a candle on top.
    c.shadow(32, 61, 20, 3, 70)
    top(c, 12, 52, 6, 10, WOOD)
    slab(c, 12, 52, 11, 59, DARK)
    books = ["8a2c37", "2c5a8a", "3a7a3a", "8a6a2a", "5a3a7a", "a85a2a", "2a6a6a"]
    r = random.Random(3)
    for row, y0 in enumerate((14, 29, 44)):
        c.fill("rect", (15, y0, 49, y0 + 12), C("2e2018"))
        x = 16
        while x < 47:
            w = r.choice((3, 3, 4))
            h = r.randint(8, 11)
            colour = C(r.choice(books))
            c.fill("rect", (x, y0 + 12 - h, x + w - 1, y0 + 12), colour)
            c.fill("rect", (x, y0 + 12 - h, x, y0 + 12), shade(colour, 1.25))
            c.put(x + 1, y0 + 14 - h, C("e8c060"))
            x += w + (1 if r.random() < 0.3 else 0)
        c.fill("rect", (13, y0 + 13, 51, y0 + 14), WOOD[1])
    c.fill("rect", (20, 3, 22, 7), C("f0e8d0"))
    flame(c, 21, 2, 3)


# ==================================================================== cupboard

def cupboard(c):
    # A painted cupboard: its top seen from above with plates on it, two
    # panelled doors, brass knobs.
    c.shadow(32, 61, 20, 3, 70)
    paint = ramp("7a9ab8", "5a7a98", "3e5672")
    top(c, 12, 52, 10, 16, WOOD)
    for x in (18, 28, 38):
        c.fill("ellipse", (x - 3, 8, x + 5, 14), C("f0ece4"))
        c.fill("ellipse", (x - 1, 10, x + 3, 12), C("c8d8e8"))
    slab(c, 12, 52, 17, 59, paint)
    for x0 in (15, 33):
        slab(c, x0, x0 + 16, 21, 55, [shade(paint[1], 1.08), shade(paint[1], 0.95), paint[2]])
        c.fill("rect", (x0 + 3, 24, x0 + 13, 52), shade(paint[1], 1.02))
    for x in (30, 34):
        c.fill("ellipse", (x - 1, 37, x + 1, 39), GOLD[0])


# =================================================================== hay bale

def hay_bale(c):
    # A bale of hay: its top seen from above, straw ends sticking out, two
    # cords round it.
    c.shadow(32, 60, 22, 3, 70)
    hay = ramp("f0d880", "d8b858", "a88a38")
    top(c, 10, 54, 26, 38, hay)
    slab(c, 10, 54, 39, 58, hay, seed=3)
    r = random.Random(6)
    for _ in range(90):
        x, y = r.randint(11, 53), r.randint(27, 57)
        c.put(x, y, r.choice([hay[0], hay[2], C("c8a040")]))
    for x in (22, 42):
        c.fill("rect", (x, 26, x + 1, 58), C("8a6a40"))
    for x in (10, 54):
        for y in range(28, 58, 3):
            c.put(x + (-1 if x == 10 else 1), y, hay[0])


# ====================================================================== cart

def cart(c):
    # A handcart: its bed of boards seen from above, heaped with sacks and a
    # pumpkin, the front board, two spoked wheels at its sides, the shafts
    # resting on the ground.
    c.shadow(32, 61, 26, 3, 70)
    c.fill("line", (14, 50, 4, 59), DARK[1], 2)
    c.fill("line", (50, 50, 60, 59), DARK[1], 2)
    top(c, 12, 52, 24, 40, PLANK_TOP, seams=6)
    for (x, y, w, h) in ((16, 22, 14, 12), (30, 20, 12, 13)):
        c.shade("ellipse", (x, y, x + w, y + h), ramp("e0d0a8", "c0aa80", "8a7650"))
        c.fill("line", (x + w // 2, y + 1, x + w // 2, y + 4), C("8a7650"))
    c.shade("ellipse", (40, 26, 50, 35), ramp("f0a050", "e07a2a", "a85418"))
    slab(c, 12, 52, 41, 50, WOOD, seams=6)
    for x in (4, 50):
        c.shade("ellipse", (x, 40, x + 11, 61), DARK)
        c.fill("ellipse", (x + 2, 42, x + 9, 59), C("3a2a20"))
        for k in range(4):
            a = k * math.pi / 4
            c.fill("line", (x + 5 + math.cos(a) * 4, 50 + math.sin(a) * 8, x + 5 - math.cos(a) * 4, 50 - math.sin(a) * 8), WOOD[1])
        c.fill("ellipse", (x + 4, 48, x + 7, 52), IRON[0])


# ===================================================================== anvil

def anvil(c):
    # An anvil on its stump: the flat working face seen from above with the
    # horn, the waist and foot below; the stump's cut top round under it.
    c.shadow(32, 60, 18, 3, 80)
    c.shade("ellipse", (18, 44, 46, 52), PLANK_TOP)
    for x in range(18, 47):
        k = 1.1 - 0.35 * (x - 18) / 28
        for y in range(48, 60):
            c.put(x, y, shade(WOOD[1] if (x - 18) % 4 else WOOD[2], k))
    c.fill("poly", [(20, 44), (44, 44), (42, 40), (22, 40)], IRON[2])
    c.fill("rect", (26, 34, 38, 40), IRON[1])
    c.fill("poly", [(8, 26), (16, 24), (50, 24), (52, 26), (52, 34), (16, 34), (14, 30)], IRON[1])
    c.fill("poly", [(10, 26), (16, 25), (50, 25), (50, 29), (16, 29)], shade(IRON[0], 1.15))
    c.fill("rect", (44, 26, 46, 28), C("1e1e24"))
    c.fill("line", (16, 34, 52, 34), IRON[2])


# =================================================================== brazier

def brazier(c):
    # An iron brazier on three legs: its bowl's rim seen from above, full of
    # glowing coals, flames rising from it.
    c.shadow(32, 61, 14, 3, 80)
    for (a, b) in (((22, 44), (16, 60)), ((42, 44), (48, 60)), ((32, 46), (32, 60))):
        c.fill("line", (a[0], a[1], b[0], b[1]), IRON[1], 2)
    c.fill("poly", [(16, 36), (48, 36), (44, 46), (20, 46)], IRON[1])
    c.fill("line", (17, 37, 47, 37), IRON[0])
    c.shade("ellipse", (14, 29, 50, 41), IRON)
    c.fill("ellipse", (17, 31, 47, 39), C("5a2a18"))
    r = random.Random(2)
    for _ in range(40):
        x, y = r.randint(19, 45), r.randint(32, 38)
        c.put(x, y, r.choice([C("ff8a30"), C("ffb040"), C("e05a20"), C("8a3a1a")]))
    flame(c, 26, 34, 9, 1)
    flame(c, 36, 34, 12, 2)


# ================================================================== signpost

def signpost(c):
    # A signpost: the post's top cap seen from above, two pointing boards
    # with letters burnt in, a third pointing back.
    c.shadow(32, 61, 8, 2, 80)
    c.fill("rect", (30, 10, 34, 60), WOOD[1])
    c.fill("rect", (30, 10, 30, 60), WOOD[0])
    c.fill("rect", (34, 10, 34, 60), WOOD[2])
    c.fill("ellipse", (29, 7, 35, 11), PLANK_TOP[0])
    for (y, d) in ((16, 1), (28, -1)):
        x0, x1 = (34, 56) if d > 0 else (8, 30)
        tip = x1 + 6 if d > 0 else x0 - 6
        pts = [(x0, y), (x1, y), (tip, y + 4), (x1, y + 8), (x0, y + 8)] if d > 0 else [(x1, y), (x0, y), (tip, y + 4), (x0, y + 8), (x1, y + 8)]
        c.shade("poly", pts, PLANK_TOP)
        for k in range(4):
            c.fill("rect", (min(x0, x1) + 4 + k * 5, y + 3, min(x0, x1) + 6 + k * 5, y + 5), DARK[2])
    c.fill("rect", (26, 42, 38, 46), PLANK_TOP[1])


# ================================================================= plant pot

def plant_pot(c):
    # A terracotta pot whose rim you see into, dark soil, a leafy plant
    # spilling over it.
    c.shadow(32, 60, 14, 3, 80)
    clay = ramp("e08a58", "c06a3a", "8a4424")
    for x in range(20, 45):
        t = (x - 20) / 24
        for y in range(40, 59):
            if abs(x - 32) <= 12 - (y - 40) * 0.2:
                c.put(x, y, shade(clay[1], 1.12 - 0.4 * t))
    c.shade("ellipse", (18, 35, 46, 44), clay)
    c.fill("ellipse", (21, 37, 43, 42), C("3a2618"))
    r = random.Random(5)
    for k in range(9):
        a = -math.pi / 2 + (k - 4) * 0.33
        ln = r.randint(14, 22)
        ex, ey = 32 + math.cos(a) * ln, 38 + math.sin(a) * ln
        c.fill("line", (32, 38, ex, ey), C("4a8a3a"))
        c.shade("ellipse", (ex - 4, ey - 3, ex + 4, ey + 3), MOSS)


# ==================================================================== statue

def statue(c):
    # A worn statue of a robed figure on a square plinth whose top you see,
    # its hood seen a little from above, moss at its foot.
    c.shadow(32, 61, 18, 3, 80)
    top(c, 16, 48, 46, 51, GREY_TOP)
    slab(c, 16, 48, 52, 60, GREY)
    c.shade("poly", [(24, 48), (40, 48), (38, 24), (26, 24)], GREY)
    for x in (28, 32, 36):
        c.fill("line", (x, 28, x - 1, 47), GREY[2])
    c.shade("ellipse", (25, 20, 39, 28), GREY)
    c.shade("ellipse", (26, 7, 38, 21), GREY_TOP)
    c.fill("ellipse", (28, 11, 36, 20), C("4a4652"))
    c.fill("rect", (40, 16, 41, 46), GREY_TOP[0])
    c.fill("rect", (37, 20, 44, 21), GREY[1])
    for (x, y) in ((17, 58), (18, 57), (47, 59), (25, 46), (38, 40)):
        c.put(x, y, MOSS[1])


# =================================================================== lantern

def lantern(c):
    # A lamp post: an iron post, its lantern's pointed cap seen from above,
    # warm glass panes, a little hook.
    c.shadow(32, 61, 7, 2, 80)
    c.fill("rect", (30, 22, 33, 60), IRON[1])
    c.fill("rect", (30, 22, 30, 60), IRON[0])
    c.fill("rect", (27, 56, 36, 60), IRON[2])
    c.fill("rect", (25, 10, 38, 22), IRON[2])
    c.fill("rect", (27, 12, 36, 20), C("ffd060"))
    c.fill("rect", (31, 12, 32, 20), C("e8a030"))
    c.put(28, 13, C("fff8d0"))
    c.fill("poly", [(23, 10), (31, 2), (32, 2), (40, 10)], IRON[1])
    c.fill("poly", [(24, 9), (31, 3), (31, 9)], IRON[0])
    c.fill("rect", (23, 22, 40, 23), IRON[1])


# ====================================================================== tent

def tent(c):
    # A canvas ridge tent seen from above: two sloping sides running back to
    # a ridge pole, the open triangle of its front with a bedroll inside,
    # guy ropes and pegs.
    c.shadow(32, 61, 26, 3, 70)
    canvas = ramp("e8dcb8", "c8b890", "8a7a58")
    for y in range(8, 48):
        for x in range(6, 59):
            u = abs(x + 0.5 - 32)
            v = y - (8 + u * 0.5)
            if 0 <= v <= 26 and u <= 26:
                colour = canvas[0] if x < 32 else canvas[1]
                if int(v) % 7 == 6:
                    colour = shade(colour, 0.9)
                if u > 24:
                    colour = canvas[2]
                c.put(x, y, colour)
    c.fill("rect", (31, 6, 33, 36), DARK[1])
    c.fill("poly", [(10, 58), (32, 34), (54, 58)], canvas[2])
    c.fill("poly", [(18, 58), (32, 40), (46, 58)], C("3a2e22"))
    c.fill("rect", (24, 52, 40, 57), C("b8404a"))
    c.fill("line", (10, 58, 32, 34), canvas[0], 2)
    c.fill("line", (32, 34, 54, 58), canvas[1], 2)
    for (a, b) in (((7, 40), (2, 60)), ((57, 40), (62, 60))):
        c.fill("line", (a[0], a[1], b[0], b[1]), C("c8b890"))
        c.fill("rect", (b[0] - 1, b[1] - 3, b[0], b[1]), DARK[1])


PROPS = {
    "crate": crate, "barrel": barrel, "well": well, "table": table, "shelf": shelf, "cupboard": cupboard,
    "hay_bale": hay_bale, "cart": cart, "anvil": anvil, "brazier": brazier, "signpost": signpost,
    "plant_pot": plant_pot, "statue": statue, "lantern": lantern, "tent": tent,
}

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


# ================================================================ batch 2

def cage(c):
    # An iron cage on a stone base: its domed top of bars seen from above,
    # a ring to hang it by, the bars in front, a heap of bones inside.
    c.shadow(32, 61, 16, 3, 80)
    top(c, 16, 48, 52, 55, GREY_TOP)
    slab(c, 16, 48, 56, 60, GREY)
    c.fill("ellipse", (20, 44, 44, 54), C("2a2630"))
    c.fill("ellipse", (24, 46, 36, 52), C("e8e0c8"))
    c.fill("rect", (27, 44, 33, 47), C("e8e0c8"))
    for x in range(18, 47, 4):
        c.fill("line", (x, 18 + abs(x - 32) // 3, x, 54), IRON[1] if x < 32 else IRON[2])
    c.shade("ellipse", (17, 12, 47, 26), IRON)
    c.fill("ellipse", (21, 15, 43, 23), C("2a2630"))
    for x in range(22, 44, 5):
        c.fill("line", (x, 15, 32, 19), IRON[1])
    c.fill("rect", (17, 34, 47, 35), IRON[0])
    c.fill("ellipse", (29, 6, 35, 12), IRON[0])


def obelisk(c):
    # A carved obelisk: its pointed top seen a little from above, runes cut
    # down its face, a square foot.
    c.shadow(32, 61, 12, 3, 80)
    stone = ramp("a8a2b8", "7a748e", "4e4862")
    top(c, 20, 44, 54, 56, stone)
    slab(c, 20, 44, 57, 60, stone)
    c.fill("poly", [(24, 54), (40, 54), (38, 12), (26, 12)], stone[1])
    c.fill("poly", [(24, 54), (27, 54), (28, 12), (26, 12)], stone[0])
    c.fill("poly", [(26, 12), (38, 12), (32, 3)], stone[0])
    c.fill("poly", [(32, 3), (38, 12), (33, 12)], stone[2])
    for y in range(18, 50, 7):
        c.fill("rect", (30, y, 34, y + 3), C("8ad0ff"))
        c.put(31, y + 1, C("e0f4ff"))


def spike_trap(c):
    # A spike trap seen from above: a square iron plate with holes, spikes
    # standing up from it in rows.
    c.shadow(32, 58, 22, 3, 60)
    top(c, 10, 54, 36, 56, IRON)
    slab(c, 10, 54, 57, 59, IRON)
    for row, y in enumerate((42, 50)):
        for x in range(16 + row * 4, 52, 8):
            c.fill("poly", [(x - 2, y + 2), (x, y - 10), (x + 2, y + 2)], ramp("e0e6ee", "aab4c2", "6a7480")[0 if x < 32 else 1])
            c.put(x, y - 10, C("ffffff"))


def ballista(c):
    # A ballista on its stand: the great bow across it seen from above, the
    # stock running back, a bolt laid ready, the frame's front legs.
    c.shadow(32, 61, 24, 3, 70)
    for (a, b) in (((22, 42), (14, 60)), ((42, 42), (50, 60))):
        c.fill("line", (a[0], a[1], b[0], b[1]), DARK[1], 3)
    top(c, 26, 38, 12, 46, PLANK_TOP)
    c.fill("line", (4, 26, 32, 20), DARK[1], 3)
    c.fill("line", (32, 20, 60, 26), DARK[2], 3)
    c.fill("line", (5, 27, 32, 36), C("e8e0d0"))
    c.fill("line", (32, 36, 59, 27), C("e8e0d0"))
    c.fill("rect", (31, 6, 33, 40), ramp("e0d0a8", "c0aa80", "8a7650")[0])
    c.fill("poly", [(29, 7), (32, 1), (35, 7)], ramp("e0e6ee", "aab4c2", "6a7480")[1])
    slab(c, 24, 40, 42, 48, WOOD)


def scarecrow(c):
    # A scarecrow: a straw hat seen from above, a sack face with stitched
    # eyes, a patched coat on a cross of poles, straw at the cuffs.
    c.shadow(32, 61, 10, 2, 80)
    c.fill("rect", (31, 24, 33, 60), WOOD[1])
    c.fill("rect", (8, 26, 56, 28), WOOD[1])
    c.fill("rect", (8, 26, 56, 26), WOOD[0])
    c.shade("poly", [(20, 26), (44, 26), (42, 48), (22, 48)], ramp("7a8a5a", "5a6a40", "3e4a2c"))
    c.fill("rect", (25, 32, 30, 37), C("a85a3a"))
    c.fill("rect", (35, 40, 40, 44), C("4a6aa0"))
    for (x, y) in ((6, 26), (6, 28), (5, 27), (57, 26), (57, 28), (58, 27)):
        c.put(x, y, C("e8c870"))
    c.shade("ellipse", (24, 12, 40, 28), ramp("e8d8b0", "d0bc8c", "9a8660"))
    for (x, y) in ((28, 19), (36, 19)):
        c.fill("line", (x - 1, y - 1, x + 1, y + 1), C("3a2a20"))
        c.fill("line", (x - 1, y + 1, x + 1, y - 1), C("3a2a20"))
    c.fill("line", (28, 24, 36, 24), C("3a2a20"))
    c.shade("ellipse", (14, 6, 50, 16), ramp("f0d880", "d8b858", "a88a38"))
    c.shade("ellipse", (23, 2, 41, 12), ramp("f0d880", "d8b858", "a88a38"))
    c.fill("rect", (23, 10, 41, 11), C("a83a3a"))


def torch(c):
    # A standing torch: a wrapped head burning, its top seen from above as a
    # bowl of pitch, the pole driven into the ground.
    c.shadow(32, 61, 5, 2, 80)
    c.fill("rect", (31, 22, 33, 60), WOOD[1])
    c.fill("rect", (31, 22, 31, 60), WOOD[0])
    c.fill("rect", (28, 18, 36, 26), C("8a6a40"))
    for y in (20, 23):
        c.fill("rect", (28, y, 36, y), C("5a4028"))
    c.fill("ellipse", (28, 15, 36, 20), C("3a2418"))
    flame(c, 32, 17, 12, 4)


def fireplace(c):
    # An outdoor stone hearth: its mantel shelf seen from above, a pot on
    # it, the arched firebox with logs burning, stone blocks round it.
    c.shadow(32, 61, 24, 3, 80)
    top(c, 6, 58, 12, 18, GREY_TOP)
    c.fill("rect", (24, 9, 30, 15), C("4a4e58"))
    c.fill("ellipse", (36, 10, 44, 16), C("c06a3a"))
    for y in range(19, 61):
        for x in range(8, 57):
            row = (y - 19) // 6
            joint = (y - 19) % 6 == 5 or (x + row * 5) % 11 == 0
            c.put(x, y, shade(GREY[2] if joint else GREY[1], 1.08 - 0.3 * (x - 8) / 48))
    c.fill("rect", (18, 36, 46, 60), C("1e1614"))
    c.fill("ellipse", (18, 28, 46, 44), C("1e1614"))
    c.fill("rect", (20, 54, 44, 58), WOOD[1])
    c.fill("line", (22, 52, 42, 57), WOOD[2], 2)
    flame(c, 28, 54, 10, 5)
    flame(c, 36, 54, 13, 6)
    c.fill("rect", (6, 18, 58, 19), GREY[2])


def furnace(c):
    # A smelting furnace: a squat stone stack whose top you see into with a
    # glow inside, the arched mouth bright with fire, a bellows beside it.
    c.shadow(32, 61, 22, 3, 80)
    for y in range(18, 61):
        w = 20 - (y - 18) // 6 if y < 30 else 22
        for x in range(32 - w, 32 + w + 1):
            row = (y - 18) // 6
            joint = (y - 18) % 6 == 5 or (x + row * 5) % 10 == 0
            c.put(x, y, shade(GREY[2] if joint else GREY[1], 1.08 - 0.3 * (x - 10) / 44))
    c.shade("ellipse", (14, 10, 50, 24), GREY_TOP)
    c.fill("ellipse", (20, 13, 44, 21), C("3a1a10"))
    c.fill("ellipse", (25, 15, 39, 19), C("ff8a30"))
    c.fill("rect", (22, 42, 42, 60), C("2a1610"))
    c.fill("ellipse", (22, 36, 42, 48), C("2a1610"))
    r = random.Random(8)
    for _ in range(60):
        c.put(r.randint(24, 40), r.randint(46, 59), r.choice([C("ff8a30"), C("ffb040"), C("ffd070"), C("e05a20")]))
    c.fill("poly", [(52, 48), (62, 44), (62, 56), (52, 54)], C("8a5a3a"))
    c.fill("line", (52, 51, 46, 51), WOOD[2], 2)


def trophy_stand(c):
    # A trophy stand: a wooden post on a square base whose top you see, a
    # horned skull mounted on top.
    c.shadow(32, 61, 14, 3, 80)
    top(c, 20, 44, 52, 55, PLANK_TOP)
    slab(c, 20, 44, 56, 60, WOOD)
    c.fill("rect", (30, 26, 34, 52), WOOD[1])
    c.fill("rect", (30, 26, 30, 52), WOOD[0])
    bone = ramp("f4ecd8", "d8ccb0", "a8987a")
    c.fill("poly", [(26, 16), (12, 4), (14, 2), (28, 12)], bone[0])
    c.fill("poly", [(38, 16), (52, 4), (50, 2), (36, 12)], bone[1])
    c.shade("ellipse", (24, 10, 40, 28), bone)
    for x in (28, 35):
        c.fill("ellipse", (x - 1, 16, x + 2, 19), C("2a2020"))
    c.fill("rect", (30, 23, 34, 24), C("4a3a2a"))


def weapon_rack(c):
    # A weapon rack: its top rail seen from above, a sword, a spear and an
    # axe standing in it, the base with slots.
    c.shadow(32, 61, 22, 3, 80)
    top(c, 8, 56, 48, 52, PLANK_TOP)
    slab(c, 8, 56, 53, 59, WOOD)
    for x in (10, 53):
        c.fill("rect", (x, 18, x + 2, 52), WOOD[1])
    steel = ramp("e8eef4", "b4bcc8", "7a8492")
    c.fill("rect", (17, 8, 19, 46), steel[0])
    c.fill("rect", (20, 8, 20, 46), steel[2])
    c.fill("rect", (14, 46, 23, 47), GOLD[1])
    c.fill("rect", (17, 48, 20, 52), DARK[1])
    c.fill("rect", (31, 4, 32, 52), WOOD[1])
    c.fill("poly", [(29, 7), (31.5, 0), (34, 7)], steel[1])
    c.fill("rect", (43, 8, 44, 52), WOOD[1])
    c.fill("poly", [(44, 10), (52, 7), (53, 18), (44, 16)], steel[1])
    c.fill("line", (45, 10, 52, 8), steel[0])
    top(c, 8, 56, 16, 20, PLANK_TOP)


def flower_bed(c):
    # A raised flower bed: its edging of stones seen from above, dark soil,
    # rows of flowers in many colours.
    c.shadow(32, 60, 26, 3, 60)
    top(c, 4, 60, 34, 54, ramp("8a6a4a", "5a3e28", "3a2818"))
    for x in range(4, 61, 6):
        c.fill("rect", (x, 32, x + 5, 35), GREY[0])
        c.fill("rect", (x, 54, x + 5, 59), GREY[1])
    r = random.Random(4)
    cols = ["e04848", "f0d050", "c070f0", "f8f4ec", "f08a3a", "e88aa0"]
    for row, y in enumerate((40, 47)):
        for x in range(9 + row * 3, 58, 7):
            c.fill("line", (x, y, x, y + 4), C("4a8a3a"))
            col = C(r.choice(cols))
            c.fill("ellipse", (x - 2, y - 3, x + 2, y + 1), col)
            c.put(x, y - 1, C("f8e070"))


def fountain(c):
    # A stone fountain: the round basin's rim seen from above, blue water
    # inside rippling, a pedestal with a bowl spilling water.
    c.shadow(32, 61, 28, 3, 70)
    for x in range(4, 61):
        t = (x - 4) / 56
        for y in range(46, 60):
            c.put(x, y, shade(GREY[1] if (x // 7 + (y - 46) // 5) % 2 else GREY[2], 1.1 - 0.35 * t))
    c.shade("ellipse", (3, 34, 61, 54), GREY_TOP)
    c.fill("ellipse", (8, 37, 56, 51), C("3a6aa8"))
    c.fill("ellipse", (14, 39, 50, 49), C("5a8ac8"))
    for (x, y) in ((18, 44), (40, 42), (28, 47)):
        c.fill("line", (x, y, x + 4, y), C("a8d0f0"))
    c.fill("rect", (28, 20, 36, 44), GREY[1])
    c.fill("rect", (28, 20, 29, 44), GREY[0])
    c.shade("ellipse", (20, 14, 44, 24), GREY_TOP)
    c.fill("ellipse", (24, 16, 40, 22), C("5a8ac8"))
    for x in (21, 43):
        c.fill("line", (x, 22, x + (-2 if x < 32 else 2), 38), C("a8d0f0"))
    c.fill("line", (32, 16, 32, 6), C("c8e4f8"))
    c.put(31, 5, C("ffffff"))


def stone_planter(c):
    # A square stone planter: its rim seen from above, a clipped round
    # shrub filling it.
    c.shadow(32, 61, 22, 3, 70)
    top(c, 10, 54, 36, 42, GREY_TOP)
    slab(c, 10, 54, 43, 60, GREY)
    c.fill("rect", (14, 38, 50, 42), C("3a2618"))
    c.shade("ellipse", (12, 10, 52, 44), MOSS)
    r = random.Random(7)
    for _ in range(70):
        x, y = r.randint(16, 48), r.randint(13, 41)
        c.put(x, y, r.choice([MOSS[0], MOSS[2], C("9ac870")]))


def stall(c):
    # A small festival stall: a striped awning seen from above on two
    # posts, a counter with goods, bunting.
    c.shadow(32, 61, 26, 3, 70)
    top(c, 8, 56, 40, 46, PLANK_TOP)
    slab(c, 8, 56, 47, 60, WOOD, seams=6)
    for k in range(6):
        x = 12 + k * 7
        c.fill("ellipse", (x - 2, 40, x + 2, 44), C("c83a3a") if k % 2 else C("e0b040"))
    for x in (8, 54):
        c.fill("rect", (x, 20, x + 2, 60), WOOD[1])
    for y in range(4, 22):
        for x in range(4, 61):
            colour = C("c84a4a") if (x // 7) % 2 == 0 else C("f0e6d0")
            c.put(x, y, shade(colour, 1.08 - 0.18 * (y - 4) / 18))
    for x in range(4, 61):
        colour = C("c84a4a") if (x // 7) % 2 == 0 else C("f0e6d0")
        d = 4 if abs((x % 7) - 3) < 2 else 2
        c.fill("rect", (x, 22, x, 22 + d), shade(colour, 0.82))


def rubble(c):
    # Fallen masonry: squared blocks lying in a heap, their tops seen from
    # above lit, one cracked, grit and moss between.
    c.shadow(32, 60, 24, 3, 70)
    r = random.Random(3)
    for (x, y, w, h, d) in ((10, 48, 16, 9, 5), (28, 50, 18, 8, 5), (44, 46, 12, 10, 4), (18, 38, 14, 9, 5), (34, 36, 12, 9, 4)):
        top(c, x, x + w, y - d, y - 1, GREY_TOP)
        slab(c, x, x + w, y, y + h, GREY)
    c.fill("line", (36, 51, 40, 57), GREY[2])
    for _ in range(14):
        c.put(r.randint(8, 58), r.randint(52, 60), r.choice([GREY[1], GREY[2], MOSS[1]]))


# ================================================================ batch 3

def writing_desk(c):
    # A writing desk: its top seen from above with an open book, a quill in
    # its inkpot and a candle, the front with two little drawers.
    c.shadow(32, 61, 22, 3, 70)
    for x in (10, 51):
        c.fill("rect", (x, 44, x + 3, 60), DARK[1])
    top(c, 8, 56, 26, 40, PLANK_TOP, seams=8, vertical=False)
    slab(c, 8, 56, 41, 47, WOOD)
    for x0 in (14, 36):
        c.fill("rect", (x0, 42, x0 + 13, 46), WOOD[0])
        c.fill("rect", (x0 + 6, 44, x0 + 7, 44), GOLD[1])
    c.fill("poly", [(18, 30), (30, 28), (30, 37), (18, 38)], C("f0e8d4"))
    c.fill("poly", [(31, 28), (43, 30), (43, 38), (31, 37)], C("e0d6c0"))
    for y in (31, 33, 35):
        c.fill("line", (20, y, 28, y - 1), C("8a8070"))
    c.fill("ellipse", (46, 30, 51, 35), C("2a2a3a"))
    c.fill("line", (49, 31, 54, 20), C("f4f0e8"))
    c.fill("rect", (12, 24, 14, 30), C("f0e8d0"))
    flame(c, 13, 23, 3)


def cauldron(c):
    # A witch's cauldron on three stones: its rim seen from above, green
    # brew bubbling inside, fire under it.
    c.shadow(32, 61, 20, 3, 80)
    for x in range(14, 51):
        t = (x - 14) / 36
        for y in range(30, 54):
            if abs(x - 32) <= 18 - max(0, y - 46) * 1.2:
                c.put(x, y, shade(IRON[1] if (x + y) % 9 else IRON[2], 1.0 - 0.45 * t))
    c.shade("ellipse", (12, 22, 52, 36), IRON)
    c.fill("ellipse", (16, 24, 48, 34), C("4ab04a"))
    c.fill("ellipse", (22, 26, 40, 31), C("7ae070"))
    for (x, y) in ((24, 27), (34, 29), (29, 25)):
        c.fill("ellipse", (x - 1, y - 1, x + 2, y + 2), C("b8ff90"))
    for x in (12, 30, 48):
        c.shade("ellipse", (x - 4, 54, x + 4, 60), GREY)
    flame(c, 24, 58, 6, 1)
    flame(c, 38, 58, 7, 2)


def herb_rack(c):
    # A drying rack: its top bar seen from above, bundles of herbs hanging
    # upside down, a basket of cut stems below.
    c.shadow(32, 61, 22, 3, 70)
    for x in (8, 54):
        c.fill("rect", (x, 12, x + 2, 60), WOOD[1])
    top(c, 6, 58, 10, 14, PLANK_TOP)
    cols = [ramp("9ac870", "6a9a4a", "3e6a2a"), ramp("b8a0d8", "8a70b0", "5a4a7a"), ramp("d8c870", "b0a048", "7a6a28")]
    for k, x in enumerate(range(12, 54, 7)):
        cc = cols[k % 3]
        c.fill("line", (x, 15, x, 19), C("c8b890"))
        c.fill("poly", [(x - 3, 20), (x + 3, 20), (x + 1, 36), (x - 1, 36)], cc[1])
        c.fill("line", (x - 2, 21, x - 1, 34), cc[0])
    c.shade("ellipse", (18, 46, 46, 60), ramp("d8b880", "b08a50", "7a5a30"))
    c.fill("ellipse", (21, 47, 43, 53), C("5a7a3a"))


def jar_shelf(c):
    # A shelf of jars: its top seen from above, two rows of jars and
    # bottles in many colours with corks, the shelf boards between.
    c.shadow(32, 61, 20, 3, 70)
    top(c, 10, 54, 6, 10, WOOD)
    slab(c, 10, 54, 11, 59, DARK)
    cols = ["8ad050", "d83a3e", "3a6ae0", "f0c040", "a050e0", "e8e0d0"]
    r = random.Random(2)
    for y0 in (14, 36):
        c.fill("rect", (13, y0, 51, y0 + 18), C("2e2018"))
        x = 14
        while x < 48:
            w = r.choice((5, 6, 7))
            h = r.randint(9, 15)
            col = C(r.choice(cols))
            c.fill("rect", (x, y0 + 18 - h, x + w - 1, y0 + 18), C("d8eef4"))
            c.fill("rect", (x + 1, y0 + 18 - h + 4, x + w - 2, y0 + 17), col)
            c.fill("rect", (x + 1, y0 + 16 - h, x + w - 2, y0 + 18 - h), WOOD[1])
            c.put(x + 1, y0 + 19 - h + 4, C("ffffff"))
            x += w + 1
        c.fill("rect", (11, y0 + 19, 53, y0 + 20), WOOD[1])


def loom(c):
    # A weaving loom: its frame's top beams seen from above, the warp
    # threads stretched down, a band of woven red and gold cloth.
    c.shadow(32, 61, 22, 3, 70)
    for x in (8, 53):
        c.fill("rect", (x, 8, x + 3, 60), WOOD[1])
        c.fill("rect", (x, 8, x, 60), WOOD[0])
    top(c, 6, 58, 6, 11, PLANK_TOP)
    for x in range(13, 52, 2):
        c.fill("line", (x, 12, x, 40), C("e8e0d0"))
    for y in range(28, 46):
        for x in range(12, 52):
            col = C("b8404a") if (y // 3) % 2 else C("e0b050")
            if (x + y) % 4 == 0:
                col = shade(col, 0.85)
            c.put(x, y, col)
    slab(c, 8, 56, 46, 50, WOOD)
    c.fill("rect", (20, 52, 44, 54), DARK[1])


def spinning_wheel(c):
    # A spinning wheel: the big spoked wheel, the bench seen from above
    # with its treadle, a puff of wool on the distaff.
    c.shadow(32, 61, 22, 3, 70)
    top(c, 10, 54, 44, 50, PLANK_TOP)
    for x in (12, 50):
        c.fill("line", (x, 50, x - 3, 60), WOOD[2], 2)
    c.fill("ellipse", (8, 10, 40, 42), WOOD[2])
    c.fill("ellipse", (10, 12, 38, 40), (0, 0, 0, 0))
    for (x, y) in list(c.filled):
        if 10 < x < 38 and 12 < y < 40 and ((x - 24) ** 2 / 196 + (y - 26) ** 2 / 196) < 0.85:
            c.img.putpixel((x, y), (0, 0, 0, 0))
            c.filled.discard((x, y))
    for k in range(6):
        a = k * math.pi / 6
        c.fill("line", (24 + math.cos(a) * 13, 26 + math.sin(a) * 13, 24 - math.cos(a) * 13, 26 - math.sin(a) * 13), WOOD[1])
    c.fill("ellipse", (21, 23, 27, 29), WOOD[0])
    c.fill("line", (24, 42, 24, 46), WOOD[1], 2)
    c.fill("line", (46, 44, 50, 16), WOOD[1], 2)
    c.shade("ellipse", (42, 8, 56, 22), ramp("f8f4ec", "e0d8cc", "b0a898"))


def grain_sacks(c):
    # Sacks of grain stacked: their tied tops seen from above, one open
    # and spilling golden grain.
    c.shadow(32, 61, 24, 3, 70)
    sack = ramp("e8d8b0", "c8b088", "8a7650")
    for (x, y, w, h) in ((8, 34, 22, 26), (32, 34, 24, 26), (20, 16, 22, 24)):
        c.shade("ellipse", (x, y, x + w, y + h), sack)
        c.fill("ellipse", (x + w // 2 - 4, y - 2, x + w // 2 + 4, y + 4), sack[1])
        c.fill("rect", (x + w // 2 - 3, y + 3, x + w // 2 + 3, y + 4), C("8a6a40"))
        c.fill("rect", (x + 4, y + h // 2, x + w - 4, y + h // 2 + 1), shade(sack[2], 0.9))
    c.fill("ellipse", (34, 30, 54, 38), C("e0b858"))
    r = random.Random(3)
    for _ in range(30):
        c.put(r.randint(34, 62), r.randint(54, 61), r.choice([C("e8c060"), C("c89a40")]))


def tool_rack(c):
    # A tool rack: its rail seen from above, a hoe, a rake, a shovel and a
    # scythe hanging from it, a bucket at its foot.
    c.shadow(32, 61, 22, 3, 70)
    for x in (8, 54):
        c.fill("rect", (x, 12, x + 2, 60), WOOD[1])
    top(c, 6, 58, 10, 14, PLANK_TOP)
    steel = ramp("e0e6ee", "aab4c2", "6a7480")
    for k, x in enumerate((15, 25, 35, 45)):
        c.fill("rect", (x, 15, x + 1, 52), WOOD[1])
    c.fill("rect", (12, 48, 19, 52), steel[1])
    for x in range(21, 30, 2):
        c.fill("rect", (x, 48, x, 54), steel[1])
    c.fill("rect", (21, 47, 29, 48), steel[2])
    c.fill("poly", [(32, 46), (39, 46), (38, 56), (33, 56)], steel[1])
    c.fill("line", (46, 15, 55, 22), steel[0], 2)
    c.shade("ellipse", (36, 52, 50, 61), IRON)


def dresser(c):
    # A dresser: its top seen from above with a mirror stand and a comb,
    # three drawers with brass handles.
    c.shadow(32, 61, 22, 3, 70)
    top(c, 8, 56, 22, 30, WOOD)
    c.fill("rect", (26, 4, 38, 22), DARK[1])
    c.fill("rect", (28, 6, 36, 20), C("b8d8e8"))
    c.fill("line", (29, 8, 32, 6), C("ffffff"))
    c.fill("rect", (44, 25, 50, 27), C("e0c8a0"))
    slab(c, 8, 56, 31, 59, WOOD)
    for y in (34, 43, 52):
        c.fill("rect", (11, y, 53, y + 6), WOOD[0])
        c.fill("rect", (11, y + 6, 53, y + 6), WOOD[2])
        for x in (22, 42):
            c.fill("rect", (x - 2, y + 3, x + 2, y + 3), GOLD[1])


def cradle(c):
    # A baby's cradle on rockers: its inside seen from above with a quilt
    # and a pillow, the carved headboard.
    c.shadow(32, 61, 20, 3, 70)
    c.fill("line", (8, 56, 56, 56), DARK[1], 3)
    for x in (16, 48):
        c.fill("rect", (x, 46, x + 2, 56), DARK[1])
    top(c, 12, 52, 28, 44, WOOD)
    c.fill("rect", (15, 30, 49, 42), C("f4ecdc"))
    c.fill("rect", (15, 34, 49, 42), C("a8c8e8"))
    for x in range(17, 49, 6):
        c.fill("rect", (x, 36, x + 2, 38), C("e8f0f8"))
    slab(c, 12, 52, 45, 52, WOOD)
    c.fill("poly", [(12, 28), (16, 16), (48, 16), (52, 28)], WOOD[0])
    c.fill("ellipse", (28, 19, 36, 25), C("e8c060"))


def pots_rack(c):
    # A rack of pots and pans hanging from a beam seen from above, a ladle
    # and a pan swinging.
    c.shadow(32, 61, 22, 3, 70)
    for x in (8, 54):
        c.fill("rect", (x, 10, x + 2, 60), WOOD[1])
    top(c, 6, 58, 8, 12, PLANK_TOP)
    copper = ramp("f0a070", "c8703a", "8a4424")
    for (x, kind) in ((16, "pan"), (28, "pot"), (40, "pan"), (50, "ladle")):
        c.fill("line", (x, 13, x, 18), IRON[1])
        if kind == "pan":
            c.fill("rect", (x - 1, 18, x + 1, 26), IRON[2])
            c.shade("ellipse", (x - 7, 26, x + 7, 40), copper)
        elif kind == "pot":
            c.shade("ellipse", (x - 8, 20, x + 8, 40), IRON)
            c.fill("rect", (x - 8, 22, x + 8, 23), IRON[0])
        else:
            c.fill("rect", (x, 18, x, 34), IRON[0])
            c.shade("ellipse", (x - 3, 33, x + 3, 39), IRON)


def yarn_basket(c):
    # A wicker basket seen from above, full of balls of yarn in many
    # colours, knitting needles stuck in one.
    c.shadow(32, 60, 20, 3, 70)
    wicker = ramp("d8b880", "b08a50", "7a5a30")
    for x in range(14, 51):
        for y in range(36, 58):
            c.put(x, y, wicker[1] if (x + y) % 3 else wicker[2])
    c.shade("ellipse", (12, 30, 52, 44), wicker)
    c.fill("ellipse", (16, 32, 48, 42), C("5a3e24"))
    for (x, y, col) in ((22, 32, "c83a3a"), (32, 30, "4a6ab0"), (42, 33, "e0b040"), (27, 37, "6a9a4a"), (38, 38, "a050c0")):
        c.shade("ellipse", (x - 6, y - 5, x + 6, y + 5), ramp(col, col, col))
        c.fill("line", (x - 4, y - 2, x + 3, y + 3), shade(C(col), 1.25))
    c.fill("line", (34, 26, 40, 16), C("d8d0c0"))
    c.fill("line", (36, 27, 44, 19), C("d8d0c0"))


def firewood(c):
    # A stack of split logs: their cut ends toward you, each ringed in dark
    # bark with pale wood and rings inside, the top row's bark seen from
    # above; a chopping stump with an axe beside it.
    c.shadow(30, 61, 26, 3, 70)
    for row in range(3):
        for k in range(4 - row):
            x = 10 + k * 12 + row * 6
            y = 54 - row * 11
            c.fill("ellipse", (x - 6, y - 6, x + 6, y + 6), C("4a3220"))
            c.shade("ellipse", (x - 5, y - 5, x + 4, y + 4), ramp("ecd09a", "c8a068", "9a7444"))
            c.fill("ellipse", (x - 2, y - 2, x + 1, y + 1), C("a8804a"))
            c.put(x - 1, y - 1, C("6a4a2a"))
    for x in range(20, 46):
        c.put(x, 26, WOOD[1])
        c.put(x, 25, WOOD[0])
    c.shade("ellipse", (50, 46, 62, 52), PLANK_TOP)
    c.fill("rect", (50, 49, 62, 60), WOOD[1])
    c.fill("line", (56, 48, 60, 38), WOOD[2], 2)
    c.fill("poly", [(57, 38), (63, 36), (62, 42)], ramp("e0e6ee", "aab4c2", "6a7480")[1])


def stool(c):
    # A three-legged stool: its round seat seen from above, legs splayed.
    c.shadow(32, 61, 12, 2, 80)
    for (a, b) in (((24, 44), (18, 60)), ((40, 44), (46, 60)), ((32, 46), (32, 60))):
        c.fill("line", (a[0], a[1], b[0], b[1]), WOOD[1], 3)
    c.shade("ellipse", (18, 34, 46, 48), PLANK_TOP)
    c.fill("line", (22, 40, 42, 40), PLANK_TOP[2])


def bones(c):
    # A scatter of old bones seen from above: a skull, a ribcage, long bones
    # and a jaw, half sunk in the earth.
    c.shadow(32, 58, 22, 3, 50)
    bone = ramp("f4ecd8", "d8ccb0", "a8987a")
    for (a, b) in (((10, 52), (26, 46)), ((34, 56), (52, 50)), ((40, 44), (56, 46))):
        c.fill("line", (a[0], a[1], b[0], b[1]), bone[1], 3)
        for p in (a, b):
            c.fill("ellipse", (p[0] - 2, p[1] - 2, p[0] + 2, p[1] + 2), bone[0])
    for k in range(4):
        c.fill("line", (22 + k * 4, 36, 20 + k * 4, 44), bone[1], 2)
    c.fill("line", (21, 36, 36, 36), bone[0], 2)
    c.shade("ellipse", (8, 30, 22, 44), bone)
    for x in (12, 17):
        c.fill("ellipse", (x - 1, 35, x + 2, 38), C("2a2020"))
    c.fill("rect", (13, 41, 17, 42), C("4a3a2a"))


# ================================================================ batch 4

def carriage(c):
    # A covered carriage: its roof seen from above with a luggage rail, the
    # front with a door and lit window, two big wheels and the driver's
    # bench.
    c.shadow(32, 61, 28, 3, 70)
    paint = ramp("4a5a9a", "34447a", "222c52")
    top(c, 10, 54, 8, 20, DARK)
    c.fill("rect", (14, 9, 50, 10), GOLD[1])
    c.shade("ellipse", (20, 6, 30, 12), ramp("c8a878", "a07a50", "6a4c30"))
    slab(c, 10, 54, 21, 50, paint)
    c.fill("rect", (26, 26, 38, 46), shade(paint[1], 0.85))
    c.fill("rect", (28, 28, 36, 36), C("ffd890"))
    c.fill("rect", (32, 28, 32, 36), paint[2])
    c.fill("rect", (10, 21, 54, 22), GOLD[1])
    for x in (4, 46):
        c.shade("ellipse", (x, 42, x + 14, 61), DARK)
        c.fill("ellipse", (x + 2, 44, x + 12, 59), C("2a2020"))
        for k in range(4):
            a = k * math.pi / 4
            c.fill("line", (x + 7 + math.cos(a) * 5, 51 + math.sin(a) * 7, x + 7 - math.cos(a) * 5, 51 - math.sin(a) * 7), GOLD[1])


def dwarf_keg(c):
    # A dwarven ale keg on its cradle: lying on its side, its round end
    # toward you with a brass tap, iron bands round its belly.
    c.shadow(32, 61, 24, 3, 70)
    c.fill("rect", (12, 50, 52, 60), DARK[1])
    c.fill("rect", (12, 50, 52, 50), DARK[0])
    for y in range(22, 52):
        for x in range(8, 57):
            t = (y - 22) / 30
            c.put(x, y, shade(WOOD[1] if (x // 5) % 2 else WOOD[2], 1.15 - 0.5 * t))
    for x in (16, 46):
        c.fill("rect", (x, 22, x + 2, 51), IRON[1])
    c.shade("ellipse", (2, 20, 24, 54), PLANK_TOP)
    c.fill("ellipse", (5, 23, 21, 51), C("a07a4e"))
    c.fill("rect", (11, 34, 15, 38), GOLD[1])
    c.fill("rect", (12, 38, 14, 43), GOLD[2])
    c.put(13, 44, C("e8b040"))


def dwarf_table(c):
    # A heavy stone dwarf table: its slab top seen from above with a tankard
    # and a plate of meat, thick squared legs.
    c.shadow(32, 61, 24, 3, 80)
    for x in (10, 46):
        slab(c, x, x + 8, 40, 60, GREY)
    top(c, 6, 58, 20, 36, GREY_TOP, seams=13)
    slab(c, 6, 58, 37, 42, GREY)
    c.fill("rect", (14, 23, 22, 32), C("8a8e98"))
    c.fill("rect", (14, 23, 22, 25), C("f4f0e0"))
    c.fill("ellipse", (32, 24, 50, 34), C("e8e4dc"))
    c.fill("ellipse", (36, 26, 46, 32), C("a8502a"))


def goblin_bed(c):
    # A goblin's bed: a heap of straw and furs on the ground seen from
    # above, a bone pillow, a ragged blanket.
    c.shadow(32, 58, 26, 3, 50)
    c.shade("ellipse", (4, 30, 60, 60), ramp("e0c870", "b8a048", "8a7030"))
    c.shade("ellipse", (12, 34, 54, 56), ramp("9a7a5a", "7a5a3e", "5a4028"))
    c.fill("poly", [(18, 44), (50, 40), (52, 54), (16, 56)], C("6a7a4a"))
    for x in range(18, 52, 5):
        c.fill("line", (x, 55, x + 2, 58), C("6a7a4a"))
    c.fill("line", (14, 38, 26, 36), C("e8e0c8"), 3)


def goblin_scrap(c):
    # A goblin's scrap pile: broken shields, a bent pot, gears and rope
    # heaped up, seen from above.
    c.shadow(32, 60, 26, 3, 60)
    c.shade("ellipse", (6, 34, 58, 60), ramp("8a7a6a", "6a5a4a", "4a3e34"))
    c.shade("ellipse", (8, 30, 28, 48), ramp("c84a4a", "8a2a2a", "5a1a1a"))
    c.fill("line", (10, 39, 26, 39), C("e8c060"))
    c.shade("ellipse", (32, 28, 52, 44), IRON)
    c.fill("ellipse", (36, 30, 48, 38), C("2a2a30"))
    for (x, y) in ((24, 50), (44, 52)):
        c.fill("ellipse", (x - 4, y - 4, x + 4, y + 4), C("a87a3a"))
        c.fill("ellipse", (x - 1, y - 1, x + 1, y + 1), C("4a3a2a"))
    c.fill("line", (14, 54, 34, 46), C("c8b890"), 2)


def elf_basin(c):
    # An elven basin: a pale stone bowl on a slender stem, its water seen
    # from above glowing faintly, leaves floating on it.
    c.shadow(32, 61, 14, 3, 70)
    pale = ramp("f0ece4", "d0ccc4", "9a968e")
    c.fill("rect", (29, 34, 35, 58), pale[1])
    c.fill("rect", (29, 34, 29, 58), pale[0])
    c.shade("ellipse", (22, 54, 42, 61), pale)
    c.shade("ellipse", (10, 22, 54, 40), pale)
    c.fill("ellipse", (14, 24, 50, 36), C("6ac8c0"))
    c.fill("ellipse", (20, 26, 44, 33), C("9ae8e0"))
    for (x, y) in ((22, 29), (38, 31)):
        c.fill("ellipse", (x - 2, y - 1, x + 2, y + 1), C("6aa858"))
    c.put(30, 27, C("ffffff"))


def stone_pedestal(c):
    # A stone pedestal: its square top seen from above, a carved band, a
    # stepped foot.
    c.shadow(32, 61, 18, 3, 80)
    top(c, 16, 48, 14, 22, GREY_TOP)
    slab(c, 18, 46, 23, 50, GREY)
    c.fill("rect", (18, 30, 46, 33), GREY[2])
    top(c, 12, 52, 50, 53, GREY_TOP)
    slab(c, 12, 52, 54, 60, GREY)


def carved_pillar(c):
    # A carved stone pillar: its round top seen from above, fluting down its
    # shaft, a square base and capital.
    c.shadow(32, 61, 14, 3, 80)
    top(c, 18, 46, 52, 55, GREY_TOP)
    slab(c, 18, 46, 56, 60, GREY)
    for x in range(22, 43):
        t = (x - 22) / 20
        for y in range(14, 52):
            col = GREY[1] if (x - 22) % 4 else GREY[2]
            c.put(x, y, shade(col, 1.12 - 0.4 * t))
    top(c, 18, 46, 8, 13, GREY_TOP)
    c.fill("rect", (18, 13, 46, 14), GREY[2])


def iron_gate(c):
    # An iron gate between two stone posts: the posts' caps seen from
    # above, the bars and their spear tips, a ring handle.
    c.shadow(32, 61, 28, 3, 70)
    for x in (4, 50):
        slab(c, x, x + 10, 14, 60, GREY)
        top(c, x - 1, x + 11, 8, 13, GREY_TOP)
    for x in range(17, 49, 4):
        c.fill("rect", (x, 18, x + 1, 60), IRON[1])
        c.fill("poly", [(x - 1, 18), (x + 0.5, 13), (x + 2, 18)], IRON[0])
    for y in (24, 54):
        c.fill("rect", (15, y, 49, y + 1), IRON[1])
    c.fill("ellipse", (29, 36, 35, 42), GOLD[1])


def hatch(c):
    # A trapdoor in the ground seen from above: a frame of boards, two
    # leaves bound with iron, a ring to lift them.
    c.shadow(32, 58, 24, 3, 40)
    top(c, 8, 56, 34, 58, DARK)
    for x0 in (11, 33):
        top(c, x0, x0 + 20, 37, 55, PLANK_TOP, seams=5)
        for y in (40, 51):
            c.fill("rect", (x0, y, x0 + 20, y + 1), IRON[1])
    c.fill("ellipse", (28, 43, 36, 49), IRON[0])
    c.fill("ellipse", (30, 45, 34, 47), DARK[2])


def root_hollow(c):
    # A rootling hollow: a stump whose cut top you see with its rings, a
    # doorway at its foot glowing warm, roots spreading.
    c.shadow(32, 61, 24, 3, 70)
    bark = ramp("8a6a48", "6a4a30", "4a3220")
    for x in range(12, 53):
        for y in range(22, 60):
            c.put(x, y, shade(bark[1] if (x // 4) % 2 else bark[2], 1.12 - 0.4 * (x - 12) / 40))
    c.shade("ellipse", (10, 14, 54, 30), PLANK_TOP)
    c.fill("ellipse", (18, 18, 46, 26), C("c89a64"))
    c.fill("ellipse", (26, 20, 38, 24), C("b08850"))
    c.fill("rect", (24, 40, 40, 59), C("2a1a10"))
    c.fill("ellipse", (24, 34, 40, 46), C("2a1a10"))
    c.fill("ellipse", (28, 46, 36, 56), C("f0b040"))
    for (a, b) in (((12, 56), (2, 61)), ((52, 56), (62, 61)), ((20, 59), (16, 63))):
        c.fill("line", (a[0], a[1], b[0], b[1]), bark[1], 3)


def standing_stone(c):
    # A great standing stone: rough grey, its top seen a little from above,
    # lichen and a carved spiral glowing faintly.
    c.shadow(32, 61, 16, 3, 80)
    c.shade("poly", [(18, 60), (46, 60), (44, 14), (36, 6), (24, 8), (20, 16)], GREY)
    c.fill("poly", [(24, 8), (36, 6), (44, 14), (34, 12), (22, 14)], GREY_TOP[0])
    for k in range(18):
        a = k * 0.6
        r = 1 + k * 0.45
        c.put(round(32 + math.cos(a) * r), round(34 + math.sin(a) * r), C("8ad0ff"))
    for (x, y) in ((22, 50), (24, 48), (40, 44), (42, 46), (26, 22)):
        c.put(x, y, MOSS[0])


# ================================================================ batch 5

def _mini_roof(c, x0, x1, apex_y, run, colours, k=0.7):
    """A little gabled roof seen from above, as the houses' are: two slopes
    running back to a ridge down the middle."""
    cx = (x0 + x1) / 2
    half = (x1 - x0) / 2
    for y in range(int(apex_y - run) - 1, int(apex_y + half * k) + 2):
        for x in range(x0, x1 + 1):
            u = abs(x + 0.5 - cx)
            v = y - (apex_y - run + u * k)
            if 0 <= v <= run and u <= half:
                tone = colours[0] if x < cx else colours[1]
                if int(v) % 5 == 4 or int(u) % 6 == 5:
                    tone = shade(tone, 0.82)
                c.put(x, y, tone)
    for y in range(int(apex_y - run) - 1, int(apex_y) + 1):
        c.put(int(cx), y, DARK[0])
        c.put(int(cx) - 1, y, DARK[1])


def farmhouse(c):
    # A small farmhouse: red plank walls, a shingled roof seen from above,
    # white-trimmed doors, a hay loft window.
    c.shadow(32, 61, 26, 3, 70)
    red = ramp("c8584a", "a43c30", "742620")
    slab(c, 8, 56, 36, 60, red, seams=4)
    _mini_roof(c, 4, 60, 34, 26, [C("a08470"), C("7a6252")])
    c.fill("poly", [(8, 36), (32, 18), (56, 36)], red[1])
    c.fill("line", (6, 37, 32, 17), C("f0ece0"), 2)
    c.fill("line", (32, 17, 58, 37), C("e0d8c8"), 2)
    c.fill("rect", (28, 26, 36, 33), C("3a2418"))
    c.fill("rect", (29, 30, 35, 33), C("e8c870"))
    for x0 in (22, 33):
        c.fill("rect", (x0, 44, x0 + 9, 60), shade(red[1], 0.88))
        c.fill("line", (x0, 44, x0 + 9, 60), C("f0ece0"))
        c.fill("line", (x0 + 9, 44, x0, 60), C("f0ece0"))
        c.fill("rect", (x0, 44, x0 + 9, 44), C("f0ece0"))


def _rootling_stump(c, gem):
    bark = ramp("8a6a48", "6a4a30", "4a3220")
    for x in range(16, 49):
        for y in range(28, 60):
            c.put(x, y, shade(bark[1] if (x // 4) % 2 else bark[2], 1.12 - 0.4 * (x - 16) / 32))
    c.shade("ellipse", (14, 20, 50, 36), PLANK_TOP)
    c.fill("ellipse", (22, 24, 42, 32), C("c89a64"))
    c.fill("ellipse", (28, 26, 36, 30), C("b08850"))
    for x in (26, 38):
        c.fill("ellipse", (x - 2, 40, x + 2, 44), C(gem))
        c.put(x - 1, 41, C("ffffff"))
    for (a, b) in (((16, 56), (8, 61)), ((48, 56), (56, 61))):
        c.fill("line", (a[0], a[1], b[0], b[1]), bark[1], 3)


def root_cutter(c):
    # A rootling woodcutter's stump: glowing green eyes in its bark, a tiny
    # axe stuck in its cut top.
    c.shadow(32, 61, 20, 3, 70)
    _rootling_stump(c, "9aff6a")
    c.fill("line", (36, 26, 44, 12), WOOD[2], 2)
    c.fill("poly", [(42, 10), (50, 8), (50, 16), (44, 15)], ramp("e0e6ee", "aab4c2", "6a7480")[1])


def root_delver(c):
    # A rootling delver's stump: amber eyes, a little pick and a lump of ore
    # on its cut top.
    c.shadow(32, 61, 20, 3, 70)
    _rootling_stump(c, "ffb040")
    c.fill("line", (26, 28, 36, 14), WOOD[2], 2)
    c.fill("line", (30, 14, 42, 18), IRON[0], 2)
    c.shade("ellipse", (36, 24, 44, 30), ramp("d08a6a", "a06040", "6a3a24"))


def root_tender(c):
    # A rootling tender's stump: pink eyes, flowers growing from its top, a
    # small watering can beside it.
    c.shadow(32, 61, 22, 3, 70)
    _rootling_stump(c, "ff8ac8")
    for (x, col) in ((24, "f0a0c0"), (32, "f8f4ec"), (40, "f0d050")):
        c.fill("line", (x, 28, x, 18), C("4a8a3a"))
        c.fill("ellipse", (x - 3, 14, x + 3, 20), C(col))
        c.put(x, 17, C("f8e070"))
    c.shade("rect", (50, 48, 58, 58), ramp("8ab0e0", "5a8ac8", "3a5a9a"))
    c.fill("line", (58, 50, 62, 46), C("5a8ac8"))


def _waystone(c, lit):
    stone = ramp("9a98a8", "72707e", "4e4c5a")
    top(c, 14, 50, 52, 55, GREY_TOP)
    slab(c, 14, 50, 56, 60, GREY)
    c.fill("poly", [(20, 52), (44, 52), (42, 12), (32, 4), (22, 12)], stone[1])
    c.fill("poly", [(20, 52), (24, 52), (25, 12), (22, 12)], stone[0])
    c.fill("poly", [(22, 12), (32, 4), (42, 12), (32, 9)], shade(stone[0], 1.1))
    glow = C("8ad0ff") if lit else C("4a5a6a")
    for (y, w) in ((18, 4), (26, 6), (34, 4), (42, 6)):
        c.fill("rect", (32 - w // 2, y, 32 + w // 2, y + 2), glow)
    if lit:
        for (x, y) in ((16, 20), (48, 24), (14, 40), (50, 44), (32, 1)):
            c.put(x, y, C("c8f0ff"))


def waystone(c):
    # A sleeping waystone: a tall carved stone on a plinth whose top you
    # see, its runes dark.
    c.shadow(32, 61, 18, 3, 80)
    _waystone(c, False)


def waystone_lit(c):
    # An awakened waystone: its runes alight, motes of light about it.
    c.shadow(32, 61, 18, 3, 80)
    _waystone(c, True)


def chime_stone(c):
    # A chime stone: a hanging slab of blue-grey stone on a wooden frame, a
    # beater on a cord, its note marked by a rune.
    c.shadow(32, 61, 22, 3, 70)
    for x in (10, 52):
        c.fill("rect", (x, 10, x + 2, 60), WOOD[1])
    top(c, 8, 56, 8, 12, PLANK_TOP)
    for x in (24, 40):
        c.fill("line", (x, 13, x, 20), C("c8b890"))
    stone = ramp("a8b8c8", "7a8a9e", "4e5a6a")
    slab(c, 18, 46, 20, 46, stone)
    c.fill("rect", (30, 28, 34, 38), C("8ad0ff"))
    c.fill("line", (48, 30, 50, 46), C("c8b890"))
    c.shade("ellipse", (46, 46, 54, 52), PLANK_TOP)


def answer_tablet(c):
    # A stone tablet for answers: its slanted top seen from above with words
    # cut in it, a stand of stone below.
    c.shadow(32, 61, 18, 3, 80)
    slab(c, 24, 40, 40, 60, GREY)
    top(c, 12, 52, 18, 38, GREY_TOP)
    for y in range(22, 36, 4):
        for x in range(16, 48, 6):
            c.fill("rect", (x, y, x + 3, y + 1), GREY[2])
    slab(c, 12, 52, 39, 42, GREY)


def antler_mount(c):
    # A stag's antlers mounted on a wooden shield.
    c.shadow(32, 58, 12, 2, 50)
    c.shade("poly", [(22, 30), (42, 30), (42, 46), (32, 54), (22, 46)], WOOD)
    bone = ramp("f0e6d0", "d0c0a0", "9a8868")
    for side in (-1, 1):
        x0 = 32 + side * 4
        c.fill("line", (x0, 30, x0 + side * 14, 10), bone[0 if side < 0 else 1], 2)
        c.fill("line", (x0 + side * 6, 22, x0 + side * 16, 22), bone[1], 2)
        c.fill("line", (x0 + side * 10, 16, x0 + side * 6, 6), bone[1], 2)
    c.shade("ellipse", (27, 26, 37, 36), ramp("a8805a", "86603c", "5a3e24"))


def dwarf_trophy(c):
    # A dwarven trophy: crossed axes behind a round shield on a stone base
    # whose top you see.
    c.shadow(32, 61, 18, 3, 80)
    top(c, 16, 48, 50, 54, GREY_TOP)
    slab(c, 16, 48, 55, 60, GREY)
    steel = ramp("e0e6ee", "aab4c2", "6a7480")
    for side in (-1, 1):
        c.fill("line", (32 - side * 18, 48, 32 + side * 14, 10), WOOD[1], 2)
        x = 32 + side * 14
        c.fill("poly", [(x, 10), (x + side * 8, 6), (x + side * 9, 16), (x + side * 2, 16)], steel[1])
    c.shade("ellipse", (20, 18, 44, 44), ramp("c8a060", "a07a3e", "6a4c24"))
    c.fill("ellipse", (28, 26, 36, 34), IRON[0])
    for a in range(0, 360, 45):
        c.put(round(32 + math.cos(math.radians(a)) * 10), round(31 + math.sin(math.radians(a)) * 10), IRON[1])


def ruined_tower(c):
    # A broken stump of a round tower: you look into its open top, dark
    # inside, its rim jagged, fallen stones at its foot.
    c.shadow(32, 61, 24, 3, 80)
    for x in range(10, 55):
        t = (x - 10) / 44
        for y in range(24, 60):
            row = (y - 24) // 6
            joint = (y - 24) % 6 == 5 or (x + row * 5) % 10 == 0
            c.put(x, y, shade(GREY[2] if joint else GREY[1], 1.1 - 0.4 * t))
    c.shade("ellipse", (9, 14, 55, 34), GREY_TOP)
    c.fill("ellipse", (16, 18, 48, 30), C("1e1a22"))
    c.fill("rect", (26, 44, 36, 59), C("1c1a22"))
    c.fill("ellipse", (26, 39, 36, 49), C("1c1a22"))
    rubble_bits = random.Random(5)
    for _ in range(4):
        x, y = rubble_bits.randint(4, 60), rubble_bits.randint(56, 61)
        c.fill("rect", (x - 2, y - 2, x + 2, y), GREY_TOP[1])


def horn_post(c):
    # A signal horn on a post: the post's cap seen from above, a great curved
    # horn hanging from a bracket by a cord.
    c.shadow(32, 61, 8, 2, 80)
    c.fill("rect", (22, 12, 26, 60), WOOD[1])
    c.fill("rect", (22, 12, 22, 60), WOOD[0])
    c.fill("ellipse", (21, 9, 27, 13), PLANK_TOP[0])
    c.fill("rect", (26, 18, 42, 20), DARK[1])
    c.fill("line", (40, 21, 40, 28), C("c8b890"))
    bone = ramp("f0e6d0", "d0c0a0", "9a8868")
    c.fill("line", (30, 32, 48, 30), bone[1], 3)
    c.fill("line", (48, 30, 54, 36), bone[1], 5)
    c.fill("line", (30, 32, 48, 30), bone[0])
    c.fill("rect", (36, 29, 37, 33), GOLD[1])


PROPS = {
    "crate": crate, "barrel": barrel, "well": well, "table": table, "shelf": shelf, "cupboard": cupboard,
    "hay_bale": hay_bale, "cart": cart, "anvil": anvil, "brazier": brazier, "signpost": signpost,
    "plant_pot": plant_pot, "statue": statue, "lantern": lantern, "tent": tent,
    "cage": cage, "obelisk": obelisk, "spike_trap": spike_trap, "ballista": ballista, "scarecrow": scarecrow,
    "torch": torch, "fireplace": fireplace, "furnace": furnace, "trophy_stand": trophy_stand,
    "weapon_rack": weapon_rack, "flower_bed": flower_bed, "fountain": fountain, "stone_planter": stone_planter,
    "stall": stall, "rubble": rubble,
    "writing_desk": writing_desk, "cauldron": cauldron, "herb_rack": herb_rack, "jar_shelf": jar_shelf, "loom": loom,
    "spinning_wheel": spinning_wheel, "grain_sacks": grain_sacks, "tool_rack": tool_rack, "dresser": dresser,
    "cradle": cradle, "pots_rack": pots_rack, "yarn_basket": yarn_basket, "firewood": firewood, "stool": stool,
    "bones": bones,
    "carriage": carriage, "dwarf_keg": dwarf_keg, "dwarf_table": dwarf_table, "goblin_bed": goblin_bed,
    "goblin_scrap": goblin_scrap, "elf_basin": elf_basin, "stone_pedestal": stone_pedestal, "carved_pillar": carved_pillar,
    "iron_gate": iron_gate, "hatch": hatch, "root_hollow": root_hollow, "standing_stone": standing_stone,
    "farmhouse": farmhouse, "root_cutter": root_cutter, "root_delver": root_delver, "root_tender": root_tender,
    "chime_stone": chime_stone, "answer_tablet": answer_tablet,
    "antler_mount": antler_mount, "dwarf_trophy": dwarf_trophy, "ruined_tower": ruined_tower, "horn_post": horn_post,
}

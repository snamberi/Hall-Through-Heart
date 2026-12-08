"""Raw materials: ores, coal, cores, ingots and logs, each drawn by hand
(hand.py). Rocks are cut into planes (a lit top, a half-lit left face, a
front, a shaded right face) with the edges between them drawn; ingots are
cast bars seen from above the front; logs show ridged bark and a cut end
with its rings."""
import math

from icon_kit import Icon
from item_icons import item
from hand import H, part, paint, poly, line, ell, lit, dome, crystal

# rock planes: top, left, front, right, dark edge, lit edge
STONE = ("d0ccd4", "aaa6b2", "8a8692", "686470", "4e4a56", "e8e4ec")
BROWNROCK = ("b8a89c", "988a80", "7a6e66", "5c524c", "463e3a", "d4c6ba")
DARKROCK = ("9a98a4", "7a7884", "605e6a", "46444e", "34323c", "b4b2be")
IRONROCK = ("b8b0b4", "988e94", "7c7278", "605860", "4e4650", "d0c8cc")
BLUEROCK = ("a0aabc", "808a9e", "646e82", "4a5266", "363c4e", "bcc6d6")
QUARTZ = ("f2eee8", "dcd6cc", "c4bcb0", "a29a8e", "7e7668", "ffffff")
SLATE = ("7e8696", "646c7c", "4e5462", "3a3e4a", "2a2c36", "9aa2b0")
BLACKROCK = ("5a5460", "48424e", "3a343e", "2a2630", "1e1a22", "746c7a")
COALC = ("626878", "4a4e5c", "383c48", "2a2c36", "1c1e26", "8a92a6")
OBSID = ("6e5a8e", "4a3c64", "382c4e", "261e36", "18121e", "b8a0e8")


def _rock(icon, cols, shape=None):
    """A rock cut into planes with the edges between them drawn: the edge
    under the lit top is bright, the others dark."""
    rock, top, left, right, edges = shape or ROCK_A
    rock, top, left, right = poly(rock), poly(top), poly(left), poly(right)

    def tone(x, y):
        if (x, y) in top:
            return cols[0]
        if (x, y) in right:
            return cols[3]
        if (x, y) in left:
            return cols[1]
        return cols[2]
    part(icon, rock, cols[2], tone)
    for n, (a, b) in enumerate(edges):
        if n not in (0, 2):
            continue
        for p in line(a, b):
            if p in rock:
                icon.colour[p] = H(cols[5] if n == 0 else cols[4])
    return rock


ROCK_A = ([(4, 18), (8, 10), (15, 6), (24, 8), (29, 15), (27, 25), (17, 29), (8, 27)],
          [(8, 10), (15, 6), (24, 8), (21, 14), (11, 15)],
          [(4, 18), (8, 10), (11, 15), (12, 23), (8, 27)],
          [(24, 8), (29, 15), (27, 25), (21, 22), (21, 14)],
          [((11, 15), (21, 14)), ((11, 15), (12, 23)), ((21, 14), (21, 22)), ((12, 23), (21, 22))])

# a low slab for crystals to grow out of
ROCK_LOW = ([(3, 22), (7, 17), (16, 15), (26, 17), (29, 22), (27, 28), (16, 30), (5, 28)],
            [(7, 17), (16, 15), (26, 17), (23, 20), (9, 20)],
            [(3, 22), (7, 17), (9, 20), (10, 26), (5, 28)],
            [(26, 17), (29, 22), (27, 28), (23, 26), (23, 20)],
            [((9, 20), (23, 20)), ((9, 20), (10, 26)), ((23, 20), (23, 26)), ((10, 26), (23, 26))])


def _deposit(icon, rock, cells, cols, glint=None):
    """Clusters of ore in the rock: each cell's lit corner bright, its
    lower edge dark. cols = (lit, base, dark)."""
    for cl in cells:
        cs = set(cl)
        for (x, y) in cl:
            if (x, y) not in rock:
                continue
            li = (x - 1, y) not in cs or (x, y - 1) not in cs
            dk = (x + 1, y) not in cs and (x, y + 1) not in cs
            icon.colour[(x, y)] = H(cols[0] if li and not dk else cols[2] if dk else cols[1])
    if glint:
        icon.dots(glint, H("ffffff"))


def _cluster(cx, cy, r):
    return [(x, y) for y in range(int(cy - r), int(cy + r) + 1) for x in range(int(cx - r), int(cx + r) + 1)
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 0.3]


def _halo(icon, pts, colour):
    for (x, y) in pts:
        if (x, y) not in icon.colour:
            icon.put(x, y, H(colour), part=False)
            icon.no_outline.add((x, y))


# ------------------------------------------------------------------- ores

@item("stone")
def stone():
    # A plain grey stone chunk, cleanly faceted, a hairline crack and a
    # fleck of pale quartz.
    icon = Icon()
    rock = _rock(icon, STONE)
    paint(icon, [p for p in line((15, 17), (18, 21)) + line((18, 21), (17, 25)) if p in rock], STONE[4])
    paint(icon, [(14, 9), (15, 9), (14, 10)], "fafafc")
    return icon


@item("copper_ore")
def copper_ore():
    # Brown-grey rock with green malachite stains and raw copper nuggets
    # glinting orange.
    icon = Icon()
    rock = _rock(icon, BROWNROCK)
    _deposit(icon, rock, [[(8, 20), (9, 20), (8, 21)], [(24, 18), (25, 18), (24, 19), (25, 19)], [(18, 25), (19, 25)]],
             ("8ae0a8", "3ca86a", "1e6a48"))
    _deposit(icon, rock, [_cluster(13.5, 10.5, 1.8), _cluster(19, 18, 2.3), _cluster(11, 22, 1.5), _cluster(24, 12, 1.4)],
             ("ffc890", "e07a3c", "8a3c1e"), glint=[(18, 17), (13, 10)])
    return icon


@item("tin_ore")
def tin_ore():
    # Dark grey rock full of little whitish tin crystals, each a bright
    # face and a dark side.
    icon = Icon()
    rock = _rock(icon, DARKROCK)
    for (x, y) in ((12, 9), (18, 8), (21, 12), (14, 13), (8, 17), (17, 17), (24, 17), (10, 23), (20, 23), (15, 26), (26, 21)):
        if (x, y) in rock:
            icon.colour[(x, y)] = H("f4f6fa")
            for p, c in (((x + 1, y), "a8acb8"), ((x, y + 1), "c8ccd4"), ((x + 1, y + 1), "5e6270")):
                if p in rock:
                    icon.colour[p] = H(c)
    return icon


@item("iron_ore")
def iron_ore():
    # Grey rock spotted with rust-orange iron, the spots in clusters.
    icon = Icon()
    rock = _rock(icon, IRONROCK)
    _deposit(icon, rock, [
        [(12, 9), (13, 9), (14, 9), (12, 10), (13, 10), (14, 10), (13, 11)],
        [(17, 16), (18, 16), (16, 17), (17, 17), (18, 17), (19, 17), (17, 18), (18, 18)],
        [(7, 19), (8, 19), (7, 20), (8, 20), (8, 21)],
        [(23, 12), (24, 12), (23, 13), (24, 13)],
        [(13, 24), (14, 24), (15, 24), (14, 25), (15, 25)],
        [(24, 20), (25, 20), (24, 21)],
    ], ("f09a58", "c0602e", "7a3418"))
    icon.dots([(18, 17), (13, 10)], H("c8d4e4"))
    return icon


@item("silver_ore")
def silver_ore():
    # Blue-grey rock threaded with bright silver wire veins.
    icon = Icon()
    rock = _rock(icon, BLUEROCK)
    for path in (((7, 14), (11, 12), (14, 13), (19, 9), (23, 10)), ((9, 24), (13, 19), (17, 20), (21, 16), (26, 17)), ((15, 25), (19, 23))):
        for a, b in zip(path, path[1:]):
            for (x, y) in line(a, b):
                if (x, y) in rock:
                    icon.colour[(x, y)] = H("f4f8ff")
                    if (x, y + 1) in rock:
                        icon.colour[(x, y + 1)] = H("8890a4")
    icon.dots([(19, 9), (13, 19)], H("ffffff"))
    return icon


@item("gold_ore")
def gold_ore():
    # Pale grey-white quartz rock with fat gold nuggets set in it.
    icon = Icon()
    rock = _rock(icon, QUARTZ)
    _deposit(icon, rock, [_cluster(14, 10, 2.4), _cluster(20, 18, 2.8), _cluster(9, 21, 1.8), _cluster(24, 12, 1.5), _cluster(15, 25, 1.4)],
             ("fff0a0", "f0c040", "a87018"), glint=[(13, 9), (19, 17)])
    icon.sparkle(27, 5)
    return icon


@item("mithril_ore")
def mithril_ore():
    # Slate rock with pale cyan mithril crystals breaking out of its top.
    icon = Icon()
    cols = ("f4ffff", "c4f4f8", "8ae0e8", "5ab8cc", "3a8aa4", "246078")
    crystal(icon, cols, 7, 5, 7, 20, lean=-2)
    crystal(icon, cols, 19, 5, 6, 20, lean=2)
    crystal(icon, cols, 12, 7, 2, 20)
    _rock(icon, SLATE, ROCK_LOW)
    icon.dots([(15, 5), (14, 8)], H("ffffff"))
    return icon


@item("adamantite_ore")
def adamantite_ore():
    # Black rock split by jagged red adamantite shards.
    icon = Icon()
    cols = ("ffe0d8", "ff9a8a", "ec5a50", "c0343a", "8a1e2c", "5a1020")
    crystal(icon, cols, 5, 5, 10, 21, lean=-3)
    crystal(icon, cols, 21, 4, 8, 21, lean=3)
    crystal(icon, cols, 12, 6, 3, 21, lean=1)
    crystal(icon, cols, 17, 4, 11, 21, lean=0)
    _rock(icon, BLACKROCK, ROCK_LOW)
    paint(icon, [(11, 24), (12, 25), (19, 23)], "ec5a50")
    return icon


@item("obsidian_ore")
def obsidian_ore():
    # A chunk of black volcanic glass: few, large, sharp facets with a
    # violet sheen and a bright glassy glint.
    icon = Icon()
    shape = ([(5, 16), (10, 7), (19, 4), (27, 10), (28, 20), (21, 28), (10, 27)],
             [(10, 7), (19, 4), (27, 10), (17, 13)],
             [(5, 16), (10, 7), (17, 13), (12, 24), (10, 27)],
             [(27, 10), (28, 20), (21, 28), (19, 19), (17, 13)],
             [((10, 7), (17, 13)), ((17, 13), (12, 24)), ((17, 13), (19, 19)), ((12, 24), (21, 28))])
    rock = _rock(icon, OBSID, shape)
    paint(icon, [p for p in line((12, 8), (17, 6)) if p in rock], "c8b0f0")
    paint(icon, [p for p in line((8, 15), (10, 11)) if p in rock], "8a74b0")
    icon.dots([(13, 8), (14, 7)], H("ffffff"))
    return icon


@item("coal")
def coal():
    # Lumps of coal: a big faceted black chunk with a smaller one beside
    # it, their faces catching a dull blue-grey shine.
    icon = Icon()
    big = ([(3, 17), (7, 8), (15, 5), (22, 9), (23, 19), (16, 26), (6, 25)],
           [(7, 8), (15, 5), (22, 9), (13, 13)],
           [(3, 17), (7, 8), (13, 13), (10, 22), (6, 25)],
           [(22, 9), (23, 19), (16, 26), (16, 18), (13, 13)],
           [((7, 8), (13, 13)), ((13, 13), (10, 22)), ((13, 13), (16, 18)), ((10, 22), (16, 26))])
    small = ([(18, 23), (21, 18), (27, 17), (30, 22), (28, 28), (21, 29)],
             [(21, 18), (27, 17), (30, 22), (24, 22)],
             [(18, 23), (21, 18), (24, 22), (21, 29)],
             [(30, 22), (28, 28), (24, 22)],
             [((24, 22), (21, 18)), ((24, 22), (24, 28))])
    _rock(icon, COALC, big)
    _rock(icon, COALC, small)
    icon.dots([(11, 8), (24, 19)], H("aab4cc"))
    return icon


@item("ember_core")
def ember_core():
    # A fist-sized stone heart from an ember creature: cracked black crust,
    # orange fire glowing through the cracks.
    icon = Icon()
    ball = ell(16, 16, 11.5, 11.5)
    part(icon, ball, "3a3036", dome(("6a5a5c", "4e4246", "3a3036", "261e24"), 12, 12, 11.5, 11.5, hi=0.7, mid=0.15, lo=-0.4))
    for path in (((16, 5), (15, 10), (18, 14), (16, 18)), ((16, 18), (10, 21), (7, 20)), ((16, 18), (20, 23), (19, 27)),
                 ((18, 14), (24, 12), (27, 14)), ((15, 10), (10, 9))):
        for a, b in zip(path, path[1:]):
            for (x, y) in line(a, b):
                if (x, y) in ball:
                    near = math.hypot(x - 16, y - 16) < 5
                    icon.colour[(x, y)] = H("fff0a0" if near else "ffa040")
                    for q in ((x + 1, y), (x, y + 1)):
                        if q in ball and icon.colour[q] != H("ffa040") and icon.colour[q] != H("fff0a0"):
                            icon.colour[q] = H("c04a20")
    _halo(icon, [(3, 16), (29, 15), (16, 3), (6, 7), (26, 26)], "ff8a40")
    return icon


@item("magma_core")
def magma_core():
    # A molten heart: a ball of bright lava with plates of dark crust
    # floating on it, cracks of yellow between, a drip falling below.
    icon = Icon()
    ball = ell(16, 15, 11.5, 11)
    part(icon, ball, "e05a20", dome(("fff0a0", "ffc040", "f07a28", "b83a18"), 12, 11, 11.5, 11, hi=0.6, mid=0.0, lo=-0.55))
    plates = [[(9, 6), (15, 5), (16, 10), (11, 14), (6, 11)], [(18, 5), (25, 8), (26, 14), (19, 12)], [(5, 17), (12, 16), (13, 23), (7, 23)],
              [(16, 15), (25, 17), (23, 24), (15, 24)]]
    for pl in plates:
        pp = poly(pl) & ball
        part(icon, pp, "4a3a3a", lambda x, y, pp=pp: "8a6a5e" if (x - 1, y) not in pp or (x, y - 1) not in pp else "3a2c2e" if (x + 1, y) not in pp or (x, y + 1) not in pp else "5e4a46")
    drip = {(16, 26), (16, 27), (15, 27), (16, 28), (16, 29), (15, 28)}
    part(icon, drip, "f07a28", lambda x, y: "ffc040" if x == 15 else "f07a28" if y < 29 else "b83a18")
    _halo(icon, [(3, 15), (29, 14), (16, 2), (5, 6), (27, 24), (16, 31)], "ffa040")
    return icon


# ----------------------------------------------------------------- ingots

def _bar(icon, cols, x0, x1, yt, d, h, s, base=None):
    """A cast bar seen from above the front: the top face (lit, a shine
    streak), the long front face, the right end in shade, sloped ends `s`
    pixels in. cols = (shine, top, front, end, dark). Returns the faces."""
    top = poly([(x0 + s + d, yt), (x1 - s, yt), (x1 - s - d, yt + d), (x0 + s, yt + d)])
    front = poly([(x0 + s, yt + d), (x1 - s - d, yt + d), (x1 - d, yt + d + h), (x0, yt + d + h)])
    end = poly([(x1 - s - d, yt + d), (x1 - s, yt), (x1, yt + h), (x1 - d, yt + d + h)]) - front
    left = poly([(x0, yt + d + h), (x0 + s, yt + d), (x0 + s + d, yt), (x0 + d, yt + h)]) - front - top
    allp = top | front | end | left
    span = x1 - x0

    def tone(x, y):
        if (x, y) in top:
            k = (x - x0) + (y - yt) * 1.6
            return cols[0] if span * 0.22 < k < span * 0.22 + 2.2 else cols[1]
        if (x, y) in front:
            if y >= yt + d + h - 0.5 or (x, y + 1) not in allp:
                return cols[4]
            return cols[2] if y > yt + d else cols[1]
        if (x, y) in left:
            return cols[2]
        return cols[3] if (x, y + 1) in allp else cols[4]
    part(icon, allp, base or cols[2], tone)
    return top, front, end


@item("copper_ingot")
def copper_ingot():
    # A short cast copper bar with sloped ends and a round pour mark.
    icon = Icon()
    top, _, _ = _bar(icon, ("ffd0a8", "f0a070", "c86e3e", "9a4c28", "6a3018"), 5, 27, 9, 6, 8, 2)
    paint(icon, [(15, 11), (16, 11), (14, 12), (17, 12), (15, 13), (16, 13)], "b85e30")
    paint(icon, [(15, 12), (16, 12)], "d88050")
    return icon


@item("bronze_ingot")
def bronze_ingot():
    # Two bronze bars stacked crosswise, dull golden brown.
    icon = Icon()
    cols = ("f8dca0", "e0b070", "b8864a", "8e6030", "5e3e1e")
    _bar(icon, cols, 3, 23, 14, 5, 7, 2)
    _bar(icon, cols, 12, 29, 6, 5, 7, 2)
    return icon


@item("iron_ingot")
def iron_ingot():
    # A plain grey iron bar with a smith's hammer stamp on top.
    icon = Icon()
    _bar(icon, ("e4eaf2", "b4bcc8", "8a92a2", "666e80", "464c5c"), 4, 28, 9, 6, 9, 2)
    paint(icon, [(15, 11), (16, 11), (17, 11), (18, 11), (16, 12), (16, 13)], "666e80")
    return icon


@item("silver_ingot")
def silver_ingot():
    # A polished silver bar, bright with a long reflection and a crescent
    # moon stamp.
    icon = Icon()
    _bar(icon, ("ffffff", "e8eef6", "c0c8d8", "98a2b8", "6a7488"), 4, 28, 9, 6, 9, 2)
    paint(icon, [(18, 10), (17, 11), (17, 12), (18, 13)], "98a2b8")
    paint(icon, [(x, 19) for x in range(7, 22)], "ffffff")
    icon.sparkle(27, 5)
    return icon


@item("gold_ingot")
def gold_ingot():
    # A classic trapezoid gold bar, gleaming, stamped with a little crown.
    icon = Icon()
    _bar(icon, ("fffadc", "ffe080", "f0b840", "c08428", "8a5618"), 3, 29, 9, 6, 10, 4)
    paint(icon, [(15, 11), (17, 11), (19, 11), (15, 12), (16, 12), (17, 12), (18, 12), (19, 12)], "c08428")
    icon.sparkle(27, 5)
    return icon


@item("mithril_ingot")
def mithril_ingot():
    # A slim pale mithril bar, so light it seems to glow, a rune line on top.
    icon = Icon()
    _bar(icon, ("ffffff", "c8f8fc", "8ae0e8", "5ab8cc", "3a8aa4"), 3, 29, 11, 5, 6, 2)
    paint(icon, [(x, 13) for x in range(11, 23, 2)] + [(x, 14) for x in range(12, 22, 4)], "5ab8cc")
    _halo(icon, [(4, 10), (28, 9), (16, 26), (8, 25)], "c8f8fc")
    return icon


@item("adamantite_ingot")
def adamantite_ingot():
    # A heavy six-sided adamantite billet, red-black with hot red edges.
    icon = Icon()
    top, front, end = _bar(icon, ("ff9a8a", "6a3a44", "4a2630", "321820", "1e0e14"), 3, 29, 7, 7, 11, 3)
    for (x, y) in top | front | end:
        if (x, y - 1) not in top | front | end or ((x, y) in front and (x, y - 1) in top):
            icon.colour[(x, y)] = H("ff7060" if x < 20 else "e04a40")
    paint(icon, [p for p in front if (p[0] + 1, p[1]) in end], "c0343a")
    return icon


@item("obsidian_ingot")
def obsidian_ingot():
    # A bar of black glass, glossy, a violet crack through it.
    icon = Icon()
    _, front, _ = _bar(icon, ("c8b0f0", "4a3c64", "2e2440", "221a30", "140e1c"), 4, 28, 9, 6, 9, 2)
    paint(icon, [p for p in line((11, 16), (14, 19)) + line((14, 19), (13, 23)) if p in front], "8a64d0")
    return icon


@item("heartstone_ingot")
def heartstone_ingot():
    # A red heartstone bar with a heart raised on top that pulses with light.
    icon = Icon()
    _bar(icon, ("ffc0c4", "f06070", "c83048", "9a1e38", "641026"), 4, 28, 11, 6, 8, 2)
    heart = {(13, 8), (14, 8), (16, 8), (17, 8), (12, 9), (13, 9), (14, 9), (15, 9), (16, 9), (17, 9), (18, 9),
             (13, 10), (14, 10), (15, 10), (16, 10), (17, 10), (14, 11), (15, 11), (16, 11), (15, 12)}
    part(icon, heart, "e03048", lambda x, y: "fff0f0" if (x, y) in ((13, 8), (13, 9)) else "ff6a7a" if x + y < 24 else "e03048" if x + y < 27 else "9a1830")
    _halo(icon, [(15, 5), (10, 7), (20, 7)], "ff9aa4")
    return icon


@item("void_ingot")
def void_ingot():
    # A bar of void metal: deep violet-black with a slow swirl and stars
    # inside it, its edges fading into purple haze.
    icon = Icon()
    top, front, _ = _bar(icon, ("8a62c8", "3a2666", "2a1a4e", "1e1238", "140c26"), 4, 28, 9, 6, 9, 2)
    for (x, y) in front:
        if 0.6 < math.hypot((x - 14) / 6, (y - 19) / 3) < 0.95 and x < 18:
            icon.colour[(x, y)] = H("5e3e98")
    icon.dots([(12, 18), (19, 20), (9, 21), (16, 11)], H("fff4c0"))
    _halo(icon, [(3, 13), (29, 10), (5, 26), (27, 25), (16, 7), (22, 6)], "8a62c8")
    return icon


# ------------------------------------------------------------------- logs

def _log(icon, x0, x1, cy, ry, rx_end, bark, end, rings=(0.66, 0.4), ridges=True, cracks=None):
    """A log lying across: ridged bark along it, lit on top, and its cut
    end at the right with rings. bark = (top, lit ridge, upper, lower
    ridge, lower, crack, underside); end = (rim, ring, light, shade, pith)."""
    y0, y1 = int(cy - ry + 0.5), int(cy + ry - 0.5)
    body = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1)}
    body |= ell(x0 + 0.5, cy, 2.4, ry - 0.1)
    if cracks is None:
        cracks = {y0 + 3: (x0 + 1, x0 + 7, x0 + 12, x0 + 18), y0 + 6: (x0 + 3, x0 + 10, x0 + 15), y0 + 9: (x0, x0 + 6, x0 + 11, x0 + 17),
                  y0 + 12: (x0 + 2, x0 + 8, x0 + 14), y0 + 15: ()}
    mid = cy

    def tone(x, y):
        if y <= y0 + 1:
            return bark[0]
        if y >= y1:
            return bark[6]
        if ridges and y in cracks and not any(abs(x - b) <= 1 for b in cracks[y]):
            return bark[5]
        if ridges and y - 1 in cracks:
            return bark[1] if y < mid else bark[3]
        return bark[2] if y < mid else bark[4]
    part(icon, body, bark[4], tone)
    face = ell(x1 + 0.5, cy, rx_end, ry)

    def rt(x, y):
        r = math.hypot((x + 0.5 - x1 - 0.5) / rx_end, (y + 0.5 - cy) / ry)
        if r > 0.84:
            return end[0]
        if any(lo < r <= lo + 0.08 for lo in rings):
            return end[1]
        if r <= 0.14:
            return end[4]
        return end[2] if (x - x1) + (y - cy) < 0 else end[3]
    part(icon, face, end[2], rt)
    return body, face


OAKBARK = ("b0804e", "a07042", "8a5a34", "7e5232", "6a4428", "4e3018", "4a2e1a")
OAKEND = ("5a3820", "c8985c", "eccc94", "dcb47a", "a8784a")


@item("oak_wood")
def oak_wood():
    # An oak log: thick ridged brown bark, a cream end with brown rings
    # and a split, the stub of a cut branch on top.
    icon = Icon()
    _log(icon, 3, 22, 18.5, 8.5, 5.8, OAKBARK, OAKEND)
    for i in range(5):
        p = (24 + i // 2, 19 + i)
        if p in icon.colour:
            icon.colour[p] = H("6e4628")
    stub = {(x, y) for y in range(7, 11) for x in range(8, 12)}
    part(icon, stub, "7a5434", lambda x, y: "b0804e" if x == 8 else "6a4428" if x == 11 else "8a5a34")
    cap = {(8, 6), (9, 6), (10, 6), (11, 6), (9, 5), (10, 5)}
    part(icon, cap, "e0bc80", lambda x, y: "eccc94" if x < 10 else "c8985c")
    return icon


@item("pine_wood")
def pine_wood():
    # Two slim pine logs, one on the other: grey-red flaky bark, pale
    # yellow ends with close rings, a bead of amber resin.
    icon = Icon()
    bark = ("b8988a", "a8867a", "8e6e64", "7e5e56", "6a4e48", "4a3430", "443030")
    endc = ("7e5a3e", "d8b070", "f8e4a8", "ead08c", "c89a58")
    flaky = {2: (1, 5, 9, 13), 5: (3, 7, 11, 15), 8: (0, 4, 8, 12)}
    _log(icon, 2, 22, 23, 5.5, 4, bark, endc, rings=(0.7, 0.5, 0.3), cracks={23 - 5 + k: tuple(2 + v for v in vs) for k, vs in flaky.items()})
    _log(icon, 8, 26, 12.5, 5.5, 4, bark, endc, rings=(0.7, 0.5, 0.3), cracks={12 - 5 + k: tuple(8 + v for v in vs) for k, vs in flaky.items()})
    resin = {(14, 16), (15, 16), (14, 17), (15, 17), (15, 18)}
    part(icon, resin, "e09a30", {(14, 16): "fff0b0", (15, 16): "f8c050", (14, 17): "f0a838", (15, 17): "c07018", (15, 18): "a85a10"})
    return icon


@item("ancient_wood")
def ancient_wood():
    # A great dark log from an ancient tree, so many rings they blur, moss
    # over its back and two pale mushrooms growing from it.
    icon = Icon()
    bark = ("6e5040", "5e4234", "4a3428", "40302a", "36261e", "241812", "1e140e")
    endc = ("3a2618", "b49464", "d8bc8a", "c8a878", "8e6e48")
    _log(icon, 2, 21, 19, 10, 7, bark, endc, rings=(0.74, 0.62, 0.5, 0.38, 0.26))
    moss = {}
    for (cx, cy, r) in ((5, 10, 2.4), (9, 9, 2.6), (13, 9.5, 2.4), (17, 10, 2.2), (11, 12, 2.0)):
        for (x, y) in ell(cx, cy, r, r * 0.8):
            v = lit(x, y, cx, cy, r, r * 0.8)
            moss[(x, y)] = "a8d860" if v > 0.5 else "6aa83a" if v > -0.2 else "3e7a2a"
    part(icon, set(moss), "5a9a34", moss)
    for (mx, my) in ((20, 6), (24, 8)):
        capp = {(mx + i, my) for i in range(-2, 3)} | {(mx + i, my - 1) for i in range(-1, 2)}
        part(icon, capp, "e8dcc4", lambda x, y, mx=mx: "fff8ea" if x < mx or y < my else "d0c0a0")
        stem = {(mx, my + 1), (mx, my + 2)}
        part(icon, stem, "e8dcc4", lambda x, y: "f4ecdc")
    return icon


@item("heartwood")
def heartwood():
    # Heartwood: deep red-brown bark, and in the cut end red rings round a
    # glowing crimson heart.
    icon = Icon()
    bark = ("9a5a4a", "8a4a3c", "703a30", "6a3430", "582a26", "3a1a18", "321614")
    endc = ("5a2a24", "c84a5a", "f0a8a8", "e08890", "ff4a5a")
    _, face = _log(icon, 3, 22, 18.5, 8.5, 5.8, bark, endc, rings=(0.66, 0.42))
    for (x, y) in face:
        r = math.hypot((x + 0.5 - 22.5) / 5.8, (y + 0.5 - 18.5) / 8.5)
        if r < 0.26:
            icon.colour[(x, y)] = H("fff0f0" if r < 0.1 else "ff4a5a")
    _halo(icon, [(29, 18), (28, 12), (28, 25)], "ff7a8a")
    return icon


@item("spiritwood")
def spiritwood():
    # Spiritwood: smooth pale grey-green bark, an end of teal rings that
    # glow, a small wisp drifting off it.
    icon = Icon()
    bark = ("d4e0d8", "c4d2c8", "a8bab0", "94a89c", "7e9488", "62766c", "56685e")
    endc = ("3a8a86", "6ef0e0", "c8fff4", "a8f0e4", "ffffff")
    body, _ = _log(icon, 3, 22, 18.5, 8.5, 5.8, bark, endc, rings=(0.66, 0.42), ridges=False)
    for (x, y) in ((6, 14), (7, 14), (12, 21), (13, 21), (17, 15), (9, 24)):
        if (x, y) in body:
            icon.colour[(x, y)] = H("7e9488")
    _halo(icon, [(27, 8), (28, 7), (29, 5), (28, 4), (26, 9)], "a8fff0")
    icon.dots([(29, 5)], H("ffffff"))
    return icon

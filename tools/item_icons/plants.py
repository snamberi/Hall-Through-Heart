"""Herbs, flowers, mushrooms, crops and seeds, each drawn by hand
(hand.py). A leaf is lit on the half that faces the upper-left light and
shaded on the other, with a pale midrib; caps and roots are lit as round
forms; glows are loose pixels with no outline."""
import math

from icon_kit import Icon
from item_icons import item
from hand import H, part, paint, poly, line, ell, lit, dome, cyl, bezier, blob, tube, lumps

LEAFG = ("c0ec80", "7cc04a", "4a9030", "2c5c22")
DEEPG = ("a0d868", "5ea838", "3a7a28", "22501c")
STEMG = ("8ac850", "5a9a34", "3e7426")
TWINE = ("f0dcaa", "d0b47a", "a08450")
SOIL = ("a8825a", "7a5a3a", "54402a")
WOOD4 = ("e0b078", "b8844e", "8e5e34", "5e3a20")


def _hash(x, y, n):
    return (((x * 73856093) ^ (y * 19349663)) >> 3) % n


def _halo(icon, pts, colour):
    for (x, y) in pts:
        if (x, y) not in icon.colour:
            icon.put(x, y, H(colour), part=False)
            icon.no_outline.add((x, y))


def _leaf(icon, a, b, w, cols=LEAFG, bend=0.0, vein=True, root=None, tip=None,
          peak=0.42, blunt=False):
    """A pointed leaf or petal from a (stem end) to b (tip), w its half
    width at the widest, bent sideways by `bend` pixels. The half facing
    the light is cols[1] with a cols[0] rim, the other half cols[2] with a
    cols[3] rim; a pale midrib down the middle. `root` and `tip` recolour
    the first and last stretch (petal throats, frosted or flaming tips)."""
    (x0, y0), (x1, y1) = a, b
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    pts = bezier(a, (mx + nx * bend, my + ny * bend), b, 48)
    pix = {}
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys) - w - 2)), min(32, int(max(ys) + w + 3))):
        for x in range(max(0, int(min(xs) - w - 2)), min(32, int(max(xs) + w + 3))):
            px, py = x + 0.5, y + 0.5
            i = min(range(len(pts)), key=lambda k: (px - pts[k][0]) ** 2 + (py - pts[k][1]) ** 2)
            t = i / (len(pts) - 1)
            j = min(i + 1, len(pts) - 1)
            k0 = max(i - 1, 0)
            tx, ty = pts[j][0] - pts[k0][0], pts[j][1] - pts[k0][1]
            tl = math.hypot(tx, ty) or 1
            tx, ty = tx / tl, ty / tl
            d = (px - pts[i][0]) * -ty + (py - pts[i][1]) * tx
            along = (px - pts[i][0]) * tx + (py - pts[i][1]) * ty
            if (i == len(pts) - 1 and along > 0.2) or (i == 0 and along < -0.2):
                continue
            if blunt:
                prof = (t / peak) ** 0.6 if t < peak else 1.0
            else:
                prof = (t / peak) ** 0.6 if t < peak else ((1 - t) / (1 - peak)) ** 0.75
            wt = w * prof
            if abs(d) > wt + 0.3:
                continue
            facing = -ty * -0.62 + tx * -0.78  # normal (positive d side) toward the light
            lit_side = (d * facing) > 0 or (abs(facing) < 0.15 and d < 0)
            rim = abs(d) > wt - 0.9 and wt >= 2.0
            if vein and abs(d) < 0.55 and 0.06 < t < 0.88:
                c = cols[0] if lit_side or facing == 0 else cols[1]
            elif lit_side:
                c = cols[0] if rim and wt >= 2.2 else cols[1]
            else:
                c = cols[3] if rim else cols[2]
            if root and t < 0.22:
                c = root if lit_side or not rim else c
            if tip and t > 0.76:
                c = tip[0] if lit_side else tip[1]
            pix[(x, y)] = c
    return part(icon, set(pix), cols[2], pix)


def _stem(icon, pts, cols=STEMG):
    """A thin stem through the given points (1 px), lit on its upper run."""
    pix = []
    for i in range(len(pts) - 1):
        pix += line(pts[i], pts[i + 1])
    pix = set(pix)
    return part(icon, pix, cols[1], lambda x, y: cols[0] if (x - 1, y) not in pix else cols[1])


def _twine(icon, x0, x1, y0, y1):
    pix = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}
    return part(icon, pix, TWINE[1], lambda x, y: TWINE[2] if (x + y) % 3 == 0 or x == x1 else TWINE[0] if y == y0 else TWINE[1])


def _cap(icon, pix, cols, cx, cy, rx, ry, gill=None, gill_rows=1):
    """A mushroom cap lit as a dome; its lowest row(s) are the gills seen
    from the side."""
    tone = dome(cols, cx, cy, rx, ry, hi=0.55, mid=0.05, lo=-0.45)
    low = {}
    if gill:
        for x in {p[0] for p in pix}:
            col = sorted(y for (xx, y) in pix if xx == x)
            for y in col[-gill_rows:]:
                low[(x, y)] = gill
    return part(icon, pix, cols[2], lambda x, y: low.get((x, y)) or tone(x, y))


def _stalk(icon, x0, x1, y0, y1, cols, flare=0):
    pix = {(x, y) for y in range(y0, y1 + 1) for x in range(x0 - (flare if y >= y1 - 1 else 0), x1 + 1 + (flare if y >= y1 - 1 else 0))}
    return part(icon, pix, cols[2], cyl(cols, x0, x1))


def _sparkle(icon, x, y, colour):
    icon.sparkle(x, y, H(colour))


# ================================================================ herbs

@item("healing_herb")
def healing_herb():
    # A bunch of broad green healing leaves tied at the stems with twine.
    icon = Icon()
    for s in ((13, 29), (16, 30), (19, 29)):
        _stem(icon, [(16, 22), s])
    for (tip, w, bend) in (((5, 9), 3.2, 2), ((27, 10), 3.2, -2), ((9, 3), 3.4, 1.5), ((23, 3), 3.4, -1.5), ((16, 1), 3.6, 0)):
        _leaf(icon, (16, 21), tip, w, bend=bend)
    _twine(icon, 13, 19, 21, 23)
    return icon


@item("mana_flower")
def mana_flower():
    # A blue star-shaped flower with a bright centre, humming with little
    # motes of light.
    icon = Icon()
    _stem(icon, [(16, 18), (16, 24), (15, 30)])
    _leaf(icon, (15, 27), (8, 24), 2.0, bend=-1.2)
    _leaf(icon, (16, 25), (23, 22), 1.8, bend=1.0, cols=DEEPG)
    blue = ("d8e8ff", "7ea4f4", "4a6ad4", "2c3c98")
    for a in range(5):
        ang = math.radians(-90 + a * 72)
        _leaf(icon, (16, 12.5), (16 + math.cos(ang) * 10.5, 12.5 + math.sin(ang) * 9.5), 3.4, cols=blue,
              root="b8d4ff", vein=False)
    blob(icon, "a8e8ff", 16, 12.5, 2.8, ("ffffff", "e0fcff", "a8e8ff", "5ab0e0"))
    _sparkle(icon, 4, 6, "c8eaff")
    _sparkle(icon, 28, 21, "c8eaff")
    _halo(icon, [(27, 4), (3, 19), (25, 27)], "a8d8ff")
    return icon


@item("frost_lily")
def frost_lily():
    # A white lily with pale blue tips, frost crystals on its petals.
    icon = Icon()
    _stem(icon, [(16, 17), (16, 30)])
    _leaf(icon, (16, 27), (25, 19), 2.4, bend=1.5)
    _leaf(icon, (16, 29), (8, 23), 2.0, bend=-1, cols=DEEPG)
    white = ("ffffff", "f2f7fc", "c6d6e8", "8aa2c0")
    frost = ("bfe4fc", "7ab4e0")
    for (tip, w, bend) in (((10, 15), 2.6, -1), ((22, 15), 2.6, 1), ((4, 8), 3.0, 1.5), ((28, 8), 3.0, -1.5), ((16, 2), 3.0, 0)):
        _leaf(icon, (16, 15), tip, w, cols=white, tip=frost, bend=bend, vein=False)
    blob(icon, "e0b030", 16, 14, 1.6, ("fff8c0", "f8e070", "e0b030", "a87a18"))
    for (x, y) in ((16, 4), (6, 9), (26, 9)):
        paint(icon, [(x, y)], "ffffff")
    _sparkle(icon, 4, 3, "e8f8ff")
    _halo(icon, [(28, 3), (29, 15), (3, 15)], "c8ecff")
    return icon


@item("bloodcap")
def bloodcap():
    # A bell-shaped mushroom the red of a wound, a pale stalk, a few
    # darker spots.
    icon = Icon()
    _stalk(icon, 13, 19, 17, 28, ("fff8ee", "ece0cc", "c8b89e", "947e64"), flare=1)
    red = ("ff9aa0", "e03446", "b01e34", "6e0e20")
    cap = poly([(5, 19), (7, 10), (11, 5), (16, 3), (21, 5), (25, 10), (27, 19), (23, 17), (16, 18), (9, 17)])
    _cap(icon, cap, red, 14, 9, 11, 10, gill="5a0a18")
    for (x, y) in ((11, 9), (12, 9), (19, 7), (20, 7), (20, 8), (22, 13), (23, 13), (15, 13), (16, 13), (8, 14)):
        paint(icon, [(x, y)], "7a1020" if (x + y) % 2 else "8e1628")
    paint(icon, [(10, 6), (11, 6), (9, 7)], "ffd0d4")
    paint(icon, [(14, 29), (13, 29)], "947e64")
    return icon


@item("poison_mushroom")
def poison_mushroom():
    # A toadstool: a broad purple cap with white warts, a ringed stalk.
    icon = Icon()
    pale = ("fffcf4", "ece2d0", "c8b89e", "947e64")
    _stalk(icon, 13, 19, 15, 29, pale, flare=1)
    ring = {(x, y) for y in (20, 21) for x in range(11, 22)} | {(x, 22) for x in range(12, 21)}
    part(icon, ring, pale[2], lambda x, y: pale[0] if y == 20 and x < 17 else pale[1] if y == 20 else pale[2] if y == 21 else pale[3])
    purple = ("d8a0f0", "a050c8", "783498", "4a1c66")
    cap = {(x, y) for (x, y) in ell(16, 15, 14, 11) if y <= 15}
    _cap(icon, cap, purple, 12, 12, 14, 9, gill="3e1450")
    for (x, y) in ((9, 8), (15, 6), (21, 8), (12, 12), (19, 11), (25, 12), (6, 13), (16, 10)):
        paint(icon, [(x, y), (x + 1, y)], "fffaf0")
        paint(icon, [(x + 1, y + 1)], "c8b8d0")
    paint(icon, [(8, 6), (9, 5), (10, 5)], "f0d0ff")
    return icon


@item("spore_cap")
def spore_cap():
    # A squat yellow-green cap on a short stalk, its gills puffing a cloud
    # of spores up into the air.
    icon = Icon()
    _stalk(icon, 13, 19, 22, 29, ("fffcec", "eae2c4", "c8bc98", "948866"), flare=1)
    cap = {(x, y) for (x, y) in ell(16, 22, 13, 9) if y <= 23}
    _cap(icon, cap, ("eef0a0", "b8c048", "8a9430", "5a6420"), 12, 18, 13, 7, gill="6a5a28", gill_rows=2)
    for (x, y) in ((10, 16), (16, 15), (21, 17), (13, 19), (24, 20)):
        paint(icon, [(x, y)], "eef0a0" if x < 18 else "a8b040")
    puff = ("fcffd8", "e4ec90", "b8c060", "8a9440")
    for (x, y, r) in ((16, 9, 2.8), (10, 6, 2.2), (22, 5, 2.4), (15, 2, 1.8), (6, 11, 1.4), (27, 10, 1.4)):
        for (px, py) in ell(x, y, r, r * 0.85):
            if (px, py) not in icon.colour:
                v = (px - x) + (py - y)
                icon.put(px, py, H(puff[0] if v < -1 else puff[1] if v < 1.5 else puff[2]), part=False)
                icon.no_outline.add((px, py))
    _halo(icon, [(4, 4), (26, 1), (9, 1), (20, 0), (12, 11), (21, 11), (29, 5)], "e4ec90")
    return icon


@item("glowshroom")
def glowshroom():
    # Three teal mushrooms glowing from inside, light spots on their caps.
    icon = Icon()
    stalk = ("f4fffc", "d0f4ec", "98d8cc", "5ea8a0")
    teal = ("c8fff0", "4ae0c0", "28a898", "146a68")
    for (x, y, r, h) in ((21, 11, 7, 18), (10, 15, 5.5, 14), (16, 22, 4.5, 8)):
        _stalk(icon, x - 1, x + 1, y, min(29, y + h), stalk)
        cap = {(px, py) for (px, py) in ell(x, y + 1, r, r * 0.8) if py <= y + 1}
        _cap(icon, cap, teal, x - 1, y - 1, r, r * 0.7, gill="1a7a78")
        paint(icon, [(x - 2, y - int(r * 0.4)), (x + 2, y - 1)], "eafffa")
    _sparkle(icon, 4, 6, "a0ffe0")
    _halo(icon, [(28, 3), (27, 24), (4, 25), (6, 2), (29, 15)], "a0ffe0")
    return icon


@item("desert_aloe")
def desert_aloe():
    # A rosette of thick spiky aloe leaves, pale-spotted, one cut leaf
    # weeping clear sap.
    icon = Icon()
    aloe = ("c8ecc8", "8cc098", "5a8e6a", "386050")
    for (tip, w, bend) in (((3, 15), 2.6, 2), ((8, 5), 2.8, 1), ((24, 3), 2.8, -1.5),
                           ((14, 1), 2.6, 0.5), ((19, 6), 2.4, -0.3)):
        _leaf(icon, (16, 27), tip, w, cols=aloe, bend=bend)
    _leaf(icon, (16, 27), (25, 16), 2.8, cols=aloe, blunt=True, peak=0.3)
    cut = [(x, y) for (x, y) in icon.colour if x + y in (40, 41) and x >= 21 and y <= 19]
    paint(icon, cut, "e8f8d8")
    for (x, y) in ((8, 9), (6, 13), (22, 8), (12, 6), (11, 15), (15, 11), (19, 21), (14, 19), (22, 14)):
        if icon.colour.get((x, y)) in (H(aloe[1]), H(aloe[2])):
            paint(icon, [(x, y)], "d8f0d8")
    mound = {(x, y) for (x, y) in ell(16, 29, 9, 3)}
    part(icon, mound, SOIL[1], lambda x, y: SOIL[0] if y <= 27 else SOIL[1] if x < 20 else SOIL[2])
    _halo(icon, [(27, 19), (27, 20), (28, 20), (27, 22)], "d8f8ff")
    return icon


@item("emberbloom")
def emberbloom():
    # A flower whose petals are tongues of flame, glowing orange, a dark
    # charred stem.
    icon = Icon()
    char = ("6a4a38", "4a3228", "2e1e18")
    _stem(icon, [(16, 16), (17, 23), (16, 30)], char)
    _leaf(icon, (17, 24), (25, 20), 1.8, cols=("8a6a48", "6a4a32", "4a3022", "2e1c14"), bend=1.2)
    fire = ("fff0a0", "ffb040", "f06a28", "a82a18")
    for (tip, w, bend, tipc) in (((5, 15), 2.4, -2, ("ff8a3a", "d84020")), ((27, 15), 2.4, 2, ("ff8a3a", "d84020")),
                                 ((7, 4), 2.8, 2.5, ("ffd060", "f07a28")), ((25, 4), 2.8, -2.5, ("ffd060", "f07a28")),
                                 ((16, 1), 3.0, 1.5, ("fff0a0", "ffb040"))):
        _leaf(icon, (16, 13.5), tip, w, cols=fire, bend=bend, root="ffd060", tip=tipc, vein=False)
    blob(icon, "ffe080", 16, 13, 2.6, ("ffffff", "fff8d0", "ffe080", "f0a030"))
    _halo(icon, [(4, 1), (27, 0), (20, 0), (3, 9), (29, 9)], "ffb040")
    _sparkle(icon, 28, 17, "ffd080")
    return icon


@item("void_bloom")
def void_bloom():
    # A black-violet flower that grows toward nothing: its petals curl
    # inward round an empty dark eye with a single star.
    icon = Icon()
    dark = ("5a4a6e", "3e3050", "2a1e38")
    _stem(icon, [(16, 20), (15, 25), (16, 30)], dark)
    _leaf(icon, (15, 26), (7, 22), 2.2, cols=("6a5a80", "4a3c60", "32264a", "1e1430"), bend=-1.5)
    violet = ("c8a0ff", "7a52c0", "4e3088", "2a1650")
    for a in range(6):
        ang = math.radians(-90 + a * 60)
        tip = (16 + math.cos(ang) * 12, 12.5 + math.sin(ang) * 11)
        _leaf(icon, (16, 12.5), tip, 3.4, cols=violet, bend=3.0, root="2e1c4e", vein=False)
    eye = ell(16, 12.5, 3.6, 3.4)
    part(icon, eye, "160c24", lambda x, y: "241638" if x + y < 27 else "0c0614")
    paint(icon, [(16, 12)], "ffffff")
    paint(icon, [(15, 12), (17, 12), (16, 11), (16, 13)], "8a70c8")
    _halo(icon, [(3, 4), (29, 6), (28, 23), (4, 21)], "b090ff")
    return icon


@item("saltweed")
def saltweed():
    # A tangle of grey-green succulent stems crusted with white salt.
    icon = Icon()
    sage = ("d4ecc0", "94b884", "64905e", "3e6040")

    def ring(i, n, c):
        return sage[3] if i % 7 == 6 and i < n - 3 else None
    for pts in ([(16, 29), (12, 20), (6, 13), (4, 7)],
                [(16, 29), (20, 19), (25, 12), (27, 5)],
                [(16, 29), (15, 17), (16, 8), (14, 2)],
                [(16, 29), (9, 23), (3, 21)],
                [(16, 29), (23, 25), (29, 22)]):
        path = []
        for k in range(len(pts) - 1):
            path += bezier(pts[k], ((pts[k][0] + pts[k + 1][0]) / 2, (pts[k][1] + pts[k + 1][1]) / 2), pts[k + 1], 12)
        tube(icon, path, 1.7, 1.2, sage, ring=ring)
    for (x, y) in list(icon.colour):
        if icon.colour[(x, y)] in (H(sage[1]), H(sage[0])) and _hash(x, y, 5) < 2:
            icon.colour[(x, y)] = H("ffffff")
    return icon


@item("rare_root")
def rare_root():
    # A knotted pale root twisting like a little figure, hair roots
    # trailing.
    icon = Icon()
    root = ("fff0d0", "dcbc8c", "b08c60", "7a5a3a")
    hair = set()
    for (a, b, c) in (((14, 24), (12, 27), (10, 30)), ((17, 24), (19, 27), (21, 30)), ((8, 15), (5, 17), (3, 19)),
                      ((24, 13), (27, 14), (29, 16)), ((15, 19), (11, 21), (9, 24))):
        hair |= {(round(x), round(y)) for (x, y) in bezier(a, b, c, 14)}
    part(icon, hair, root[2], lambda x, y: root[2])
    tube(icon, bezier((15, 25), (12, 18), (16, 12), 16) + bezier((16, 12), (18, 9), (16, 6), 10), 3.6, 2.6, root)
    tube(icon, bezier((14, 15), (11, 14), (7, 15), 10), 1.8, 1.2, root)
    tube(icon, bezier((17, 14), (21, 11), (25, 13), 10), 1.8, 1.2, root)
    tube(icon, bezier((13, 22), (12, 25), (14, 27), 8), 1.8, 1.4, root)
    tube(icon, bezier((17, 22), (19, 25), (18, 27), 8), 1.8, 1.4, root)
    for (x, y) in ((14, 18), (17, 18), (15, 21), (16, 14)):
        paint(icon, [(x, y)], root[3])
    paint(icon, [(14, 9), (17, 9)], "5a3a22")
    _leaf(icon, (16, 5), (10, 1), 1.8, bend=-0.5)
    _leaf(icon, (16, 5), (22, 1), 1.8, bend=0.5)
    _leaf(icon, (16, 5), (16, 1), 1.4)
    return icon


@item("sunroot")
def sunroot():
    # A plump golden root that glows faintly, its leafy top bright green.
    icon = Icon()
    gold = ("fff6c0", "f8d860", "e0a830", "a86a18")

    def ring(i, n, c):
        return gold[3] if i in (14, 26, 36) else None
    tube(icon, bezier((16, 12), (16, 22), (15, 30), 44), 6.4, 0.8, gold, ring=ring)
    for (tip, w, bend) in (((8, 2), 2.4, -1), ((24, 2), 2.4, 1), ((16, 0), 2.2, 0)):
        _leaf(icon, (16, 9), tip, w, bend=bend)
    _halo(icon, [(6, 14), (26, 14), (8, 23), (24, 23), (5, 19), (27, 19), (11, 28), (20, 29)], "ffe890")
    _sparkle(icon, 26, 8, "fff0b0")
    return icon


# ================================================================ crops

def _ear(icon, x, y, h, cols):
    """A wheat ear: pairs of plump grains either side of a stalk, the top
    one alone, each lit on its upper left."""
    pix = {}
    for k in range(h // 2):
        gy = y + 1 + k * 2
        for (gx, side) in ((x - 1, -1), (x + 1, 1)):
            for (px, py) in ((gx, gy), (gx + side, gy), (gx, gy + 1), (gx + side, gy + 1)):
                if (px, py) not in pix:
                    pix[(px, py)] = cols[0] if (px, py) == (min(gx, gx + side), gy) else cols[1] if py == gy else cols[2] if side < 0 else cols[3]
    for py in range(y - 1, y + 1):
        pix[(x, py)] = cols[0] if py == y - 1 else cols[1]
    for py in range(y + 1, y + h + 1):
        pix.setdefault((x, py), cols[2])
    part(icon, set(pix), cols[2], pix)


@item("wheat")
def wheat():
    # A sheaf of three golden wheat ears with long whiskers, tied with
    # twine round their stalks.
    icon = Icon()
    straw = ("f4dc90", "d8b050", "a87c30")
    stalks = set()
    for (top, bot) in (((8, 15), (12, 30)), ((16, 13), (16, 31)), ((24, 15), (20, 30))):
        stalks |= set(line(top, (16 + (top[0] - 16) // 4, 22))) | set(line((16 + (top[0] - 16) // 4, 22), bot))
    part(icon, stalks, straw[1], lambda x, y: straw[0] if x < 16 else straw[1] if x == 16 else straw[2])
    grain = ("fff0b0", "f0c860", "d0a038", "a87420")
    for (x, y) in ((8, 4), (16, 2), (24, 4)):
        _ear(icon, x, y, 10, grain)
        awns = [(x - 3, y), (x - 4, y - 1), (x + 3, y), (x + 4, y - 1), (x - 3, y + 4), (x - 4, y + 3), (x + 3, y + 4), (x + 4, y + 3),
                (x, y - 2), (x, y - 3)]
        _halo(icon, awns, "f8e8a8")
    _twine(icon, 12, 20, 21, 23)
    return icon


def _potato(icon, cx, cy, rx, ry, cols, eyes, tilt=0.0):
    pix = {(x, y) for y in range(32) for x in range(32)
           if (((x - cx) * math.cos(tilt) + (y - cy) * math.sin(tilt)) / rx) ** 2 + ((-(x - cx) * math.sin(tilt) + (y - cy) * math.cos(tilt)) / ry) ** 2 <= 1}
    tone = dome(cols, cx - 1, cy - 1, rx, ry, hi=0.6, mid=0.05, lo=-0.5)

    def t(x, y):
        c = tone(x, y)
        if _hash(x, y, 9) == 0 and c != cols[0]:
            return cols[2] if c == cols[1] else cols[3]
        return c
    part(icon, pix, cols[2], t)
    for (ex, ey) in eyes:
        paint(icon, [(ex, ey)], cols[3])
        paint(icon, [(ex - 1, ey - 1)], cols[1] if (ex - 1, ey - 1) in pix else cols[3])
    return pix


@item("potato")
def potato():
    # Two brown potatoes with eyes, a little earth on them.
    icon = Icon()
    skin = ("ecc890", "c89a60", "9a7040", "6a4a28")
    _potato(icon, 21, 14, 8, 6.5, skin, [(19, 12), (24, 16), (22, 10)], tilt=-0.4)
    _potato(icon, 11, 21, 8.5, 6.5, skin, [(8, 19), (13, 23), (16, 19)], tilt=0.3)
    for (x, y) in ((7, 25), (15, 26), (14, 25), (26, 18), (25, 19), (5, 22)):
        paint(icon, [(x, y)], SOIL[2])
    return icon


@item("pumpkin")
def pumpkin():
    # A round orange pumpkin with deep ribs and a curled stalk.
    icon = Icon()
    body = ell(16, 19, 14, 10.5)
    ribs = [(-1, 4.5), (5.5, 4), (11, 3.5), (16, 4), (21, 3.5), (26.5, 4), (33, 4.5)]
    orange = ("ffc888", "f08a3a", "c85e20", "8a3814")

    def tone(x, y):
        cx, w = min(ribs, key=lambda r: abs(x + 0.5 - r[0]))
        v = lit(x + 0.5, y + 0.5, cx, 18, max(w, 3), 10.5) - (x - 16) * 0.035
        c = orange[0] if v > 0.62 else orange[1] if v > 0.0 else orange[2] if v > -0.6 else orange[3]
        d = abs(x + 0.5 - cx)
        if d >= w - 0.6 and abs(y - 19) < 8:
            c = orange[3]
        return c
    part(icon, body, orange[2], tone)
    tube(icon, [(16, 10), (16.3, 8), (17, 6), (17.8, 4.5)], 1.8, 1.4, ("b8c878", "7a8a40", "586a2c", "3a4a1c"))
    curl = {(19, 4), (20, 3), (21, 3), (22, 4), (22, 5), (21, 6)}
    part(icon, curl, "5a7a2a", lambda x, y: "7aa040")
    leaf = poly([(12, 9), (7, 6), (9, 4), (13, 7)])
    part(icon, leaf, LEAFG[2], lambda x, y: LEAFG[1] if x + y < 14 else LEAFG[2])
    return icon


@item("carrot")
def carrot():
    # A long orange carrot on the diagonal, ringed, with leafy green tops.
    icon = Icon()
    orange = ("ffc890", "f6862e", "d0601c", "8e3a12")
    for (tip, bend) in (((27, 1), 1), ((30, 7), -1), ((23, 0), 0.5), ((29, 3), 0)):
        _leaf(icon, (21, 10), tip, 1.6, cols=DEEPG if tip[0] == 29 else LEAFG, bend=bend, vein=False)

    def ring(i, n, c):
        return orange[3] if i in (8, 16, 24, 31) and c != orange[0] else None
    tube(icon, bezier((20, 11), (13, 19), (4, 28), 40), 4.2, 0.7, orange, ring=ring)
    for (x, y) in ((13, 15), (9, 20), (16, 17)):
        paint(icon, [(x, y)], "ffe0b8")
    return icon


# ================================================================= seeds

@item("wheat_seeds")
def wheat_seeds():
    # A small cloth bag open at the top, full of golden grain.
    icon = Icon()
    cloth = ("fbf2dc", "e4d4ac", "c0aa7e", "8a7652")
    bag = poly([(7, 13), (25, 13), (27, 19), (28, 27), (25, 30), (7, 30), (4, 27), (5, 19)])
    tone = cyl(cloth, 4, 28)
    part(icon, bag, cloth[2], lambda x, y: cloth[3] if y == 30 or (x in (11, 21) and 20 < y < 29 and _hash(x, y, 2) == 0) else tone(x, y))
    grain = ("fff0b0", "f0c860", "c89a30", "8a6420")
    heap = {(x, y) for (x, y) in ell(16, 13, 10, 5) if y <= 14}
    part(icon, heap, grain[2], lambda x, y: grain[_hash(x, y, 3) + (0 if x + y < 25 else 1)] if y < 14 else grain[3])
    rim = {(x, y) for y in (14, 15) for x in range(6, 27)}
    part(icon, rim, cloth[2], lambda x, y: cloth[0] if y == 14 and x < 20 else cloth[1] if y == 14 else cloth[3])
    paint(icon, [(x, 21) for x in range(6, 27)], "a08450")
    paint(icon, [(x, 22) for x in range(6, 27)], "d0b47a")
    for (x, y) in ((2, 30), (30, 29), (29, 31)):
        part(icon, {(x, y)}, grain[1], lambda xx, yy: grain[1])
    return icon


@item("carrot_seeds")
def carrot_seeds():
    # A folded paper seed packet with a carrot painted on its front.
    icon = Icon()
    paper = ("fffaee", "f0e6d0", "d8c8a8", "a89878")
    packet = {(x, y) for y in range(6, 30) for x in range(7, 26)}
    part(icon, packet, paper[2], lambda x, y: paper[0] if x == 7 else paper[3] if x == 25 or y == 29 else paper[1])
    flap = {(x, y) for y in range(3, 8) for x in range(7, 26) if not (y == 3 and (x + 1) % 3 == 0)}
    part(icon, flap, paper[2], lambda x, y: paper[3] if y == 7 else paper[1] if y == 3 else paper[2])
    frame = {(x, y) for y in range(10, 27) for x in range(10, 23) if x in (10, 22) or y in (10, 26)}
    paint(icon, frame, "e0a060")
    _leaf(icon, (16, 14), (13, 10), 1.2, cols=LEAFG, vein=False)
    _leaf(icon, (16, 14), (19, 10), 1.2, cols=DEEPG, vein=False)
    tube(icon, bezier((16, 14), (16, 19), (16, 25), 20), 2.6, 0.6, ("ffc890", "f6862e", "d0601c", "8e3a12"))
    for (x, y) in ((28, 27), (29, 29), (27, 30)):
        part(icon, {(x, y)}, "a07040", lambda xx, yy: "a07040")
    return icon


@item("potato_seeds")
def potato_seeds():
    # Seed potatoes: cut halves with pale sprouts growing from their eyes.
    icon = Icon()
    skin = ("ecc890", "c89a60", "9a7040", "6a4a28")
    flesh = ("fffae4", "f6e8b8", "e4cc8c", "c8a860")
    sprout = ("fbffe8", "d8ecb0", "9ac070", "c87aa8")
    for (cx, cy, lean) in ((10, 21, -1), (22, 22, 1)):
        body = ell(cx, cy, 7.4, 7.6)
        part(icon, body, skin[2], dome(skin, cx - 2, cy - 2, 7.4, 7.6, hi=0.55, mid=0.0, lo=-0.5))
        face = ell(cx + 0.6, cy + 0.8, 5.6, 6.0)
        ring = ell(cx + 0.6, cy + 0.8, 3.8, 4.2)
        part(icon, face, flesh[2], lambda x, y, cx=cx, cy=cy, face=face, ring=ring:
             flesh[3] if (x, y) in face and (x, y) not in ring and ((x + 1, y) not in face or (x, y + 1) not in face) else
             flesh[2] if (x, y) not in ring and ((x - 1, y) not in face or (x, y - 1) not in face) else
             flesh[2] if (x, y) in ring and not all(n in ring for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))) else
             flesh[0] if x + y < cx + cy - 1 else flesh[1])
        top = (cx + lean * 2, cy - 7)
        tube(icon, bezier(top, (top[0] + lean * 1, top[1] - 4), (top[0] + lean * 3, top[1] - 6), 10), 1.4, 1.0,
             sprout[:3] + ("7aa058",), tip=sprout[3], tip_from=0.75)
        side = (cx - lean * 5, cy - 4)
        tube(icon, bezier(side, (side[0] - lean * 2, side[1] - 2), (side[0] - lean * 2, side[1] - 4), 8), 1.1, 0.9,
             sprout[:3] + ("7aa058",), tip=sprout[3], tip_from=0.7)
    return icon


def _seed(icon, cx, cy, ang, cols, L=4.2, W=2.3):
    """A flat pumpkin seed: a pointed oval with a raised pale rim, the
    middle a step darker, the rim shaded on the lower right."""
    a = math.radians(ang)
    pix = {}
    for y in range(32):
        for x in range(32):
            u = (x + 0.5 - cx) * math.cos(a) + (y + 0.5 - cy) * math.sin(a)
            v = -(x + 0.5 - cx) * math.sin(a) + (y + 0.5 - cy) * math.cos(a)
            if abs(u) > L:
                continue
            w = W * (1 - (u / L) ** 2) ** 0.5 * (1 - 0.25 * max(u, 0) / L)
            if abs(v) <= w + 0.15:
                rim = abs(v) > w - 1.0 or abs(u) > L - 1.2
                up = (x - cx) + (y - cy) < 0
                pix[(x, y)] = (cols[0] if up else cols[3]) if rim else (cols[1] if up else cols[2])
    return part(icon, set(pix), cols[2], pix)


@item("pumpkin_seeds")
def pumpkin_seeds():
    # A little heap of flat cream pumpkin seeds on a leaf.
    icon = Icon()
    _leaf(icon, (2, 25), (30, 19), 8.5, cols=LEAFG, bend=2.0, peak=0.45)
    cream = ("fffcf0", "f0e4c0", "dcc898", "a88a60")
    for (x, y, a) in ((9, 20, 35), (17, 16, -25), (24, 20, 65), (12, 26, -40), (20, 25, 10)):
        _seed(icon, x, y, a, cream, L=4.8, W=2.7)
    return icon


@item("sunroot_seeds")
def sunroot_seeds():
    # Glowing golden seeds in a small wooden dish.
    icon = Icon()
    dish = ell(16, 22, 13.5, 7)
    part(icon, dish, WOOD4[2], lambda x, y: WOOD4[0] if y < 19 and x < 16 else WOOD4[1] if y < 22 or x < 12 else WOOD4[2] if y < 26 else WOOD4[3])
    inside = ell(16, 20, 11, 4.2)
    part(icon, inside, "6a4428", lambda x, y: "5a3820" if y < 19 else "7a5030")
    gold = ("fffad8", "f8d850", "e0a830", "a86a18")
    for (x, y) in ((10, 19), (14, 18), (18, 18), (22, 19), (12, 21), (16, 20), (20, 21), (15, 16), (19, 15.5)):
        blob(icon, gold[2], x, y, 1.6, gold)
    _halo(icon, [(9, 13), (16, 11), (23, 13), (6, 16), (26, 16), (12, 10), (20, 10)], "ffe890")
    _sparkle(icon, 16, 7, "fff0b0")
    return icon


@item("frostberry_seeds")
def frostberry_seeds():
    # A small glass jar of pale blue seeds, frost creeping over the glass.
    icon = Icon()
    glass = ("f4fcff", "cfe6ee", "a8c8d8", "7ea4ba")
    jar = {(x, y) for y in range(8, 30) for x in range(8, 25)} - {(8, 29), (24, 29), (8, 8), (24, 8)}
    part(icon, jar, glass[2], lambda x, y: glass[0] if x == 8 or y == 8 else glass[3] if x == 24 or y == 29 else glass[1])
    seeds = ("e8f8ff", "9ad0f4", "5a9ad4", "3a6aa4")
    seed_pix = {(x, y) for y in range(17, 29) for x in range(9, 24)}

    def bead(x, y):
        ox = (x + (1 if (y // 2) % 2 else 0)) % 2
        oy = y % 2
        if (ox, oy) == (0, 0):
            return seeds[0] if x < 20 else seeds[1]
        if (ox, oy) == (1, 1):
            return seeds[3]
        return seeds[1] if x < 19 else seeds[2]
    part(icon, seed_pix, seeds[2], bead)
    lid = {(x, y) for y in range(4, 8) for x in range(10, 23)}
    part(icon, lid, WOOD4[2], lambda x, y: WOOD4[0] if y == 4 else WOOD4[3] if y == 7 or x == 22 else WOOD4[1])
    frost = {(9, 9), (10, 9), (9, 10), (11, 10), (9, 11), (9, 12), (10, 12), (23, 9), (22, 9), (23, 10), (21, 10),
             (9, 26), (9, 27), (10, 28), (9, 28), (23, 25), (23, 26), (22, 27), (23, 28), (21, 28)}
    paint(icon, frost, "ffffff")
    paint(icon, [(10, 10), (11, 11), (10, 11), (22, 10), (10, 27)], "e0f4ff")
    _shine_line = [(11, 13), (11, 14), (11, 15)]
    paint(icon, _shine_line, "ffffff")
    _sparkle(icon, 27, 5, "e8f8ff")
    return icon

"""Cooked food: roasts, grills, stews, pies, breads and feasts, each drawn
by hand (hand.py). Dishes are seen from a little above the front: plates
and bowls as ovals with a lit front lip, food lit from the upper left with
a glaze highlight, steam drawn as pale wisps without an outline."""
import math

from icon_kit import Icon
from item_icons import item
from hand import H, part, paint, poly, line, ell, lit, dome, cyl, bezier, blob, tube, lumps, leaf

# shine, lit, shade, dark
PLATE = ("ffffff", "eeeae2", "ccc6ba", "9a9488")
ROAST = ("ffd8a0", "d8843c", "a85626", "6a3014")
GOLDEN = ("fff0b0", "f8c860", "d89030", "a06018")
CRUST = ("ffe4a8", "e8b060", "c07a36", "8a4e20")
WOODB = ("e0b078", "b8844e", "8e5e34", "5e3a20")
BONE4 = ("fffaf0", "eee4cc", "c8b896", "8e7c60")
LEAF = ("b8e070", "6ab040", "448a2c", "2a5e20")
LEMON = ("fffcc0", "fff070", "e8c838", "b09020")


def _halo(icon, pts, colour):
    for (x, y) in pts:
        if (x, y) not in icon.colour:
            icon.put(x, y, H(colour), part=False)
            icon.no_outline.add((x, y))


def _steam(icon, xs, y0=2, h=6, colour="f4f4f8"):
    """Wisps of steam rising: short wavy lines of pale pixels, no outline."""
    for x0 in xs:
        _halo(icon, [(x0 + round(math.sin((y - y0) * 1.2)), y) for y in range(y0, y0 + h) if (y - y0) % 3 != 2], colour)


def _plate(icon, cx=16, cy=22, rx=14, ry=7, cols=PLATE):
    """An oval plate seen from above the front: its rim lit, the well a
    shade darker, the front edge showing its thickness."""
    top = ell(cx, cy, rx, ry)
    under = ell(cx, cy + 1.2, rx, ry) - top
    well = ell(cx, cy - 0.3, rx - 2.6, ry - 1.8)

    def tone(x, y):
        if (x, y) in under:
            return cols[3]
        if (x, y) in well:
            return cols[1] if x + 0.5 < cx + rx * 0.35 else cols[2]
        return cols[0] if y + 0.5 > cy else cols[2] if x > cx + rx * 0.4 else cols[1]
    part(icon, top | under, cols[2], tone)
    return well


def _board(icon, x0=3, x1=29, y0=17, y1=27, cols=WOODB):
    """A wooden board seen from above the front: a lit top with grain, a
    dark front edge."""
    top = poly([(x0 + 2, y0), (x1, y0), (x1 - 2, y1 - 2), (x0, y1 - 2)])
    edge = {(x, y) for y in (y1 - 1, y1) for x in range(x0, x1 - 1)}

    def tone(x, y):
        if (x, y) in edge:
            return cols[2] if y == y1 - 1 else cols[3]
        if (y - y0) % 3 == 2 and (x * 5 + y) % 7:
            return cols[2]
        return cols[0] if x + y < x0 + y0 + 8 else cols[1]
    part(icon, top | edge, cols[2], tone)
    return top


def _bowl(icon, cols, soup, cx=16, top=14, rx=13, ry=4, depth=13):
    """A bowl seen from above the front: its rounded body below the rim,
    the near lip lit, the soup inside shaded under the far rim. Returns
    the soup surface. soup = (lit, base, shade)."""
    body = {(x, y) for (x, y) in ell(cx, top, rx, depth) if y + 0.5 >= top}
    part(icon, body, cols[2], lambda x, y: cols[3] if y + 0.5 > top + depth - 2 else cyl(cols, cx - rx, cx + rx)(x, y))
    rim = ell(cx, top, rx, ry)
    inner = ell(cx, top + 0.4, rx - 1.6, ry - 1.1)
    part(icon, rim - inner, cols[1], lambda x, y: cols[0] if y + 0.5 > top and x < cx + rx * 0.5 else cols[1] if y + 0.5 > top else cols[2])
    part(icon, inner, soup[1], lambda x, y: soup[2] if y + 0.5 < top - ry * 0.25 else soup[0] if x < cx - 2 else soup[1])
    return inner


def _tart(icon, filling, cx=16, cy=17, rx=13, ry=7, side=5, crust=CRUST, crimp=True):
    """A round tart or pie seen from above the front: fluted sides, a
    crimped rim, the filling inside. filling(x, y) gives the filling
    colour. Returns the filling pixels."""
    topp = ell(cx, cy, rx, ry)
    sides = ({(x, y) for y in range(int(cy), int(cy + side + ry) + 1) for x in range(32)
              if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy - side) / ry) ** 2 <= 1 and abs(x + 0.5 - cx) <= rx} | set()) - topp
    sides |= {(x, y) for y in range(int(cy), int(cy + side) + 1) for x in range(32) if abs(x + 0.5 - cx) <= rx and (x, y) not in topp}
    part(icon, sides, crust[2], lambda x, y: crust[3] if (x, y + 1) not in sides else crust[1] if x % 2 == 0 and x < cx + rx * 0.4 else crust[2])
    fill = ell(cx, cy, rx - 2.2, ry - 1.6)

    def rim(x, y):
        a = math.atan2(y + 0.5 - cy, x + 0.5 - cx)
        k = int((a + math.pi) / (2 * math.pi) * 22) % 2 if crimp else 0
        lt = y + 0.5 > cy or x < cx - rx * 0.3
        return (crust[0] if k else crust[1]) if lt else (crust[1] if k else crust[2])
    part(icon, topp - fill, crust[1], rim)
    part(icon, fill, "c04040", filling)
    return fill


def _drumstick(icon, cx, cy, r, to, cols=ROAST, frill=False):
    """A drumstick: a round lit leg of meat and its bone end toward `to`."""
    bx, by = to
    tube(icon, [(cx + (bx - cx) * i / 14, cy + (by - cy) * i / 14) for i in range(15)], 1.3, 1.3, BONE4)
    blob(icon, BONE4[2], bx - 0.8, by + 0.8, 1.7, BONE4)
    blob(icon, BONE4[2], bx + 0.8, by - 0.8, 1.7, BONE4)
    if frill:
        fr = {(round(cx + (bx - cx) * 0.62) + dx, round(cy + (by - cy) * 0.62) + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if abs(dx) + abs(dy) <= 1}
        part(icon, fr, "e8e4dc", lambda x, y: "ffffff" if (x + y) % 2 else "c8c4bc")
    meat = ell(cx, cy, r, r * 0.95)
    part(icon, meat, cols[2], dome(cols, cx - r * 0.4, cy - r * 0.4, r, r, hi=0.72, mid=0.08, lo=-0.5))
    return meat


def _grill(icon, pix, step=4, colour="4a2410", slope=1):
    paint(icon, [(x, y) for (x, y) in pix if (x * slope + y) % step == 0], colour)


# ================================================================ grills

@item("toad_legs")
def toad_legs():
    # A pair of grilled toad legs side by side: plump browned thighs, thin
    # shins, webbed feet splayed at the ends, grill marks across.
    icon = Icon()
    cols = ("ffe0a8", "e8a858", "b87434", "7a4418")
    for x0 in (9, 21):
        foot = poly([(x0 - 4, 30), (x0, 24), (x0 + 4, 30)])
        part(icon, foot, cols[2], lambda x, y: cols[1] if x < x0 else cols[2] if (x - x0) % 2 else cols[3])
        tube(icon, [(x0, 13 + i) for i in range(12)], 1.4, 1.1, cols)
        thigh = ell(x0, 9, 4.6, 6.5)
        part(icon, thigh, cols[2], dome(cols, x0 - 2, 6, 4.6, 6.5, hi=0.7, mid=0.08, lo=-0.5))
        paint(icon, [(x, y) for (x, y) in thigh if (x + y) % 4 == 0 and 5 < y < 14], "6a3810")
    return icon


@item("fried_toad_legs")
def fried_toad_legs():
    # Toad legs fried golden in crumbs, piled on a little leaf with a lemon.
    icon = Icon()
    leaf = ell(15, 23, 14, 6)
    part(icon, leaf, LEAF[2], lambda x, y: LEAF[0] if abs(y + 0.5 - 23) < 0.6 else LEAF[1] if y < 23 else LEAF[2] if (x, y + 1) in leaf else LEAF[3])
    for (a, b) in (((6, 21), (22, 6)), ((10, 23), (26, 9))):
        pts = [(a[0] + (b[0] - a[0]) * i / 24, a[1] + (b[1] - a[1]) * i / 24) for i in range(25)]
        pix = tube(icon, pts, 1.4, 3.2, GOLDEN)
        paint(icon, [(x, y) for (x, y) in pix if (((x * 73856093) ^ (y * 19349663)) >> 3) % 5 == 0], "c07a28")
    blob(icon, LEMON[2], 24, 22, 3.6, LEMON)
    paint(icon, [(23, 21), (24, 22), (25, 23)], "fffff0")
    return icon


@item("beef_steak")
def beef_steak():
    # A grilled steak on a board: seared brown, criss-cross grill marks, a
    # sprig of herb.
    icon = Icon()
    _board(icon)
    steak = poly([(6, 15), (11, 9), (22, 8), (27, 12), (25, 21), (14, 23), (7, 21)])
    part(icon, steak, "7a3a20", dome(("c88050", "9a4e2a", "763620", "4a1e12"), 12, 11, 12, 8, hi=0.7, mid=0.05, lo=-0.5))
    paint(icon, [(x, y) for (x, y) in steak if (x + y) % 5 == 0 or (x - y) % 5 == 0], "2e140a")
    paint(icon, [(x, y) for (x, y) in steak if (x, y - 1) not in steak and x < 20], "e0b080")
    sprig = set(line((20, 6), (25, 3)))
    part(icon, sprig, LEAF[2], lambda x, y: LEAF[2])
    for p in ((21, 4), (23, 5), (24, 2), (22, 7)):
        part(icon, {p}, LEAF[1], LEAF[1])
    return icon


@item("grilled_pork")
def grilled_pork():
    # A grilled pork chop with its bone, golden fat edge, char lines.
    icon = Icon()
    pix = poly([(4, 15), (8, 7), (17, 4), (25, 7), (27, 15), (21, 24), (12, 28), (6, 24)])
    part(icon, pix, "c0804a", dome(("ffd8a8", "e8a86a", "c07a48", "8a4e2c"), 12, 10, 13, 12, hi=0.75, mid=0.05, lo=-0.55))
    rim = {(x, y) for (x, y) in pix if (x - 1, y) not in pix or (x, y - 1) not in pix}
    paint(icon, rim, "fff0b0")
    _grill(icon, pix - rim, 5, "5a2c14")
    tube(icon, bezier((24, 9), (28, 17), (20, 25), 30), 1.8, 1.4, BONE4)
    return icon


@item("roast_mutton")
def roast_mutton():
    # A roast leg of mutton, glazed brown, a paper frill on the bone end.
    icon = Icon()
    _drumstick(icon, 12, 19, 9.5, (26, 5), ROAST, frill=True)
    paint(icon, [(8, 14), (9, 13), (10, 12), (7, 16)], "fff0d0")
    return icon


@item("roast_chicken")
def roast_chicken():
    # A whole roast chicken on a plate, golden brown, two drumsticks up.
    icon = Icon()
    _plate(icon, cy=24, ry=6)
    body = ell(16, 18, 10, 7.5)
    part(icon, body, ROAST[2], dome(("ffe0a0", "e8a050", "b86c2c", "7a3e18"), 12, 14, 10, 7.5, hi=0.7, mid=0.05, lo=-0.5))
    for sx in (-1, 1):
        _drumstick(icon, 16 + sx * 6, 13, 3.6, (16 + sx * 8, 5), ("ffe0a0", "e8a050", "b86c2c", "7a3e18"))
    paint(icon, [(11, 16), (12, 15), (13, 15)], "fff4d0")
    return icon


@item("roast_pheasant")
def roast_pheasant():
    # A roast pheasant, darker and smaller, on greens, its tail feathers
    # stuck in for show.
    icon = Icon()
    for (a, b, c) in (((22, 16), (26, 8), (29, 3)), ((21, 17), (27, 12), (30, 9))):
        feather = tube(icon, bezier(a, b, c, 16), 1.0, 0.6, ("f0c070", "c88a3a", "6a3c14", "3a2010"),
                       ring=lambda i, n, cc: "2a1a10" if i % 3 == 0 else None)
    greens = lumps(icon, [(6, 24), (11, 26), (17, 26), (23, 25), (27, 23), (9, 22), (21, 22)], 3.0, LEAF)
    body = ell(15, 18, 8.5, 6.5)
    part(icon, body, ROAST[2], dome(ROAST, 11, 14, 8.5, 6.5, hi=0.72, mid=0.05, lo=-0.5))
    paint(icon, [(11, 14), (12, 13), (13, 13)], "fff0d0")
    return icon


@item("roast_venison")
def roast_venison():
    # Sliced roast venison: three slices fanned on a plate, pink inside, a
    # dark crust, red berry sauce.
    icon = Icon()
    _plate(icon, cy=21, ry=8)
    for k, (cx, cy) in enumerate(((10, 16), (16, 15), (22, 16))):
        sl = ell(cx, cy, 4, 6.5)
        part(icon, sl, "c06a6a", lambda x, y, cx=cx, cy=cy: "4a2214" if math.hypot((x + 0.5 - cx) / 4, (y + 0.5 - cy) / 6.5) > 0.78
             else "f0a0a0" if x + 0.5 < cx else "d07a7a")
    sauce = ell(16, 25, 6, 2.2)
    part(icon, sauce, "a01828", lambda x, y: "ff5a6a" if x < 14 else "c02838" if y < 25 else "7a1020")
    return icon


@item("salmon_steak")
def salmon_steak():
    # A pink salmon steak grilled with marks, a lemon wedge and dill.
    icon = Icon()
    _plate(icon, cy=22, ry=7)
    st = poly([(5, 15), (10, 9), (19, 9), (23, 14), (20, 21), (9, 22)])
    part(icon, st, "f08a70", dome(("ffd8c8", "ffa088", "e07058", "a8483a"), 10, 12, 9, 7, hi=0.72, mid=0.05, lo=-0.5))
    paint(icon, [(x, y) for (x, y) in st if (x - y) % 4 == 0], "8a3a28")
    paint(icon, [(x, y) for (x, y) in st if (x * 3 + y * 7) % 11 == 0], "fff0e8")
    wedge = poly([(22, 18), (29, 14), (28, 21)])
    part(icon, wedge, LEMON[2], lambda x, y: LEMON[0] if (x - 1, y) not in wedge else LEMON[1] if x < 27 else LEMON[3])
    for p in ((24, 8), (25, 7), (26, 9), (27, 8), (25, 10), (23, 9)):
        part(icon, {p}, LEAF[1], LEAF[1] if p[0] % 2 else LEAF[2])
    return icon


@item("jerky")
def jerky():
    # Strips of dried jerky, dark red-brown and twisted, tied in a bundle.
    icon = Icon()
    cols = ("c87058", "8a3a28", "6a2a1c", "441410")
    for k, off in enumerate((-4, 0, 4)):
        pts = [(5 + off * 0.5 + i * 0.55 + math.sin(i * 0.5 + k) * 0.6, 27 - i * 0.6 + off * 0.5) for i in range(38)]
        tube(icon, pts, 1.8, 1.3, cols, ring=lambda i, n, c: cols[3] if i % 5 == 0 else None)
    tie = set(line((10, 14), (18, 22))) | set(line((11, 14), (19, 22)))
    part(icon, tie, "c8b898", lambda x, y: "f4ead8" if x + y < 33 else "c8b898")
    return icon


@item("goat_skewer")
def goat_skewer():
    # A wooden skewer of goat chunks with peppers and onion between.
    icon = Icon()
    tube(icon, [(3 + i * 0.6, 28 - i * 0.6) for i in range(44)], 0.8, 0.7, ("e8c890", "c8a060", "9a7440", "6a4a20"))
    meat = ("c87a50", "8a4a2a", "6a3420", "441c10")
    for k, (cx, cy) in enumerate(((9, 22), (13.5, 17.5), (18, 13), (22.5, 8.5))):
        cols = meat if k % 2 == 0 else (("ff9a80", "e03828", "a81c18", "6a0e10") if k == 1 else ("c8f090", "6ab030", "3e7a20", "24501a"))
        blob(icon, cols[2], cx, cy, 2.9 if k % 2 == 0 else 2.4, cols)
    onion = ell(25.5, 5.5, 1.8, 1.8)
    part(icon, onion, "e8e0f0", lambda x, y: "ffffff" if x + y < 31 else "c8b8d8")
    return icon


@item("spiced_lizard")
def spiced_lizard():
    # A lizard tail roasted with red spice, on a palm leaf.
    icon = Icon()
    leaf = poly([(2, 26), (10, 18), (22, 14), (30, 16), (22, 22), (10, 27)])
    part(icon, leaf, LEAF[2], lambda x, y: LEAF[1] if y < 21 - (x - 10) * 0.12 else LEAF[2] if (x, y + 1) in leaf else LEAF[3])
    paint(icon, line((3, 26), (29, 16)), LEAF[0])
    cols = ("ffb070", "d8602a", "a83a1c", "6a1e10")
    pix = tube(icon, [(6 + i * 0.6, 21 - i * 0.42) for i in range(36)], 1.2, 3.4, cols)
    paint(icon, [(x, y) for (x, y) in pix if (((x * 73856093) ^ (y * 19349663)) >> 3) % 4 == 0], "8a1a10")
    return icon


@item("grilled_minnow")
def grilled_minnow():
    # Three little minnows grilled on a stick, crisp and brown.
    icon = Icon()
    tube(icon, [(3 + i * 0.6, 29 - i * 0.6) for i in range(44)], 0.8, 0.7, ("e8c890", "c8a060", "9a7440", "6a4a20"))
    cols = ("ffe0a0", "d8a058", "a87036", "6a4020")
    for (cx, cy) in ((10, 22), (16, 16), (22, 10)):
        fish = {(x, y) for y in range(32) for x in range(32)
                if abs((x + 0.5 - cx) - (y + 0.5 - cy)) / 5.5 + abs((x + 0.5 - cx) + (y + 0.5 - cy)) / 3.2 <= 1}
        part(icon, fish, cols[2], lambda x, y, cx=cx, cy=cy: cols[0] if (x - cx) + (y - cy) < -1.5 else cols[1] if (x - cx) + (y - cy) < 0.5 else cols[2] if (x - cx) + (y - cy) < 2 else cols[3])
        tail = {(round(cx - 4.5), round(cy + 3.5)), (round(cx - 5.5), round(cy + 3.5)), (round(cx - 4.5), round(cy + 4.5))}
        part(icon, tail, cols[2], lambda x, y: cols[2])
        paint(icon, [(round(cx + 2.5), round(cy - 2.5))], "1a1a22")
    return icon


# ================================================================= stews

def _bits(icon, soup, pts, cols, r=1.2):
    for (cx, cy) in pts:
        b = ell(cx, cy, r, r * 0.8) & soup
        paint(icon, b, lambda x, y, cx=cx, cy=cy: cols[0] if x + y < cx + cy - 0.4 else cols[1] if x + y < cx + cy + 1 else cols[2])


@item("bear_stew")
def bear_stew():
    # A heavy dark wooden bowl of brown bear stew with big chunks of meat.
    icon = Icon()
    soup = _bowl(icon, ("a87a52", "7a5236", "5a3a24", "3a2416"), ("a8683a", "7a4422", "4e2a14"))
    _bits(icon, soup, [(9, 14), (14, 13), (19, 15), (23, 13), (16, 16)], ("c07a50", "8a3a28", "5a2014"), 1.7)
    _steam(icon, (10, 16, 22), 2, 7)
    return icon


@item("carrot_stew")
def carrot_stew():
    # A clay bowl of golden broth with orange carrot coins and green herbs.
    icon = Icon()
    soup = _bowl(icon, ("f0a070", "c86a3a", "9a4a28", "6a2e18"), ("ffd870", "f0b040", "c08028"))
    _bits(icon, soup, [(9, 14), (14, 15), (19, 13), (23, 15), (16, 12)], ("ffb060", "f07a28", "b84a18"), 1.4)
    paint(icon, [(11, 13), (17, 14), (21, 15), (13, 12), (20, 12)], "4a9a30")
    _steam(icon, (11, 17, 22), 2, 7)
    return icon


@item("hare_stew")
def hare_stew():
    # A pot of hare stew, creamy pale brown, a leg bone sticking out.
    icon = Icon()
    tube(icon, [(18 + i * 0.5, 13 - i * 0.6) for i in range(14)], 1.3, 1.2, BONE4)
    blob(icon, BONE4[2], 24.5, 4.5, 1.8, BONE4)
    soup = _bowl(icon, ("aab0bc", "7a8090", "565c6c", "3a3e4a"), ("f0d8b0", "d8b888", "a88a5e"))
    paint(icon, [(18, 13), (19, 12)], BONE4[1])
    _bits(icon, soup, [(9, 14), (13, 15), (22, 15)], ("e8b090", "c08060", "8a5038"), 1.4)
    for x in (4, 28):
        part(icon, {(x, 15), (x, 16)}, "565c6c", lambda xx, yy: "7a8090")
    return icon


@item("trout_stew")
def trout_stew():
    # A blue bowl of clear trout stew, pink fish flakes and green leeks.
    icon = Icon()
    soup = _bowl(icon, ("8ab8f0", "3a74c8", "28529a", "18346a"), ("f4ecd0", "e0d4a8", "b8aa80"))
    _bits(icon, soup, [(9, 14), (15, 15), (21, 13), (18, 15)], ("ffd0c8", "f0a098", "c07068"), 1.3)
    paint(icon, [(12, 13), (13, 13), (23, 15), (24, 15), (16, 12)], "6ab040")
    _steam(icon, (12, 20), 3, 6)
    return icon


@item("ember_stew")
def ember_stew():
    # A black iron bowl of fiery red stew with chilli and a glow above.
    icon = Icon()
    soup = _bowl(icon, ("6a6470", "403a48", "2a2630", "1a161e"), ("ff7a40", "e03a20", "a01c14"))
    _bits(icon, soup, [(10, 14), (16, 15), (21, 13)], ("ff9a80", "d02020", "8a1010"), 1.4)
    paint(icon, [(13, 13), (19, 15), (23, 14)], "6ab030")
    _halo(icon, [(10, 4), (14, 2), (18, 5), (22, 3), (16, 8), (12, 7)], "ffa040")
    return icon


@item("grinders_feast")
def grinders_feast():
    # A whole pumpkin baked hollow, trout and sunroot in its golden broth,
    # ribs down its orange sides, its green stem cap propped on the rim.
    icon = Icon()
    pumpkin = ("ffc070", "f08a2e", "c0601c", "7e3a12")
    soup = _bowl(icon, pumpkin, ("fff0a0", "f8c850", "c89028"), top=15, depth=12)
    for x in (9, 16, 23):
        paint(icon, [(x, y) for y in range(19, 27) if (x, y) in icon.colour and (x, y) not in soup], pumpkin[3])
    _bits(icon, soup, [(10, 15), (17, 16), (22, 14)], ("ffd0c8", "f0a098", "c07068"), 1.4)
    paint(icon, [(13, 14), (14, 14), (20, 16)], "fff070")
    cap = ell(25, 10, 4, 2.2)
    part(icon, cap, pumpkin[2], lambda x, y: pumpkin[1] if x < 25 else pumpkin[2])
    stem = {(25, 7), (25, 8), (26, 6)}
    part(icon, stem, "448a2c", lambda x, y: "6ab040" if y < 7 else "448a2c")
    _steam(icon, (11, 17), 3, 6)
    return icon


@item("pike_chowder")
def pike_chowder():
    # A bread bowl of thick white chowder with fish and potato.
    icon = Icon()
    soup = _bowl(icon, ("f8c880", "d8964a", "a86a2c", "6e4018"), ("ffffff", "f0ece0", "c8c0b0"))
    _bits(icon, soup, [(9, 14), (15, 15), (21, 14)], ("fff4c0", "f0d880", "c0a050"), 1.4)
    paint(icon, [(12, 13), (18, 13), (24, 15)], "8a9a5a")
    _steam(icon, (11, 17, 22), 2, 7)
    return icon


@item("glowfin_soup")
def glowfin_soup():
    # A pale bowl of blue soup that glows, fins floating in it.
    icon = Icon()
    soup = _bowl(icon, ("ffffff", "e4e8f0", "b8c0d0", "8a92a8"), ("c8fff8", "6ae0f0", "3aa8d0"))
    for (x, y) in ((11, 14), (12, 13), (19, 14), (20, 13), (21, 14)):
        if (x, y) in soup:
            icon.colour[(x, y)] = H("2e54b0")
    _halo(icon, [(10, 5), (16, 3), (22, 6), (13, 8), (20, 9)], "a8fff4")
    return icon


@item("glowshroom_soup")
def glowshroom_soup():
    # A wooden bowl of green soup with glowing teal mushroom caps.
    icon = Icon()
    soup = _bowl(icon, ("d8a870", "b07a48", "8a5a32", "5e3a20"), ("a8d060", "6aa038", "4a7a28"))
    _bits(icon, soup, [(9, 14), (15, 13), (21, 14), (18, 16)], ("e0fff8", "6ae8d8", "2ea8a0"), 1.6)
    _halo(icon, [(12, 6), (18, 4), (22, 8), (9, 9)], "8af8e8")
    return icon


# ================================================================== pies

@item("eel_pie")
def eel_pie():
    # A raised pie with an eel's head poking out of the crust.
    icon = Icon()
    _tart(icon, lambda x, y: CRUST[0] if x + y < 30 else CRUST[1] if x + y < 36 else CRUST[2], cy=17, side=7, crimp=True)
    paint(icon, [(x, y) for (x, y) in ell(16, 17, 10, 5) if (x + y) % 6 == 0], CRUST[2])
    head = tube(icon, bezier((16, 16), (15, 8), (21, 5), 16), 2.2, 1.8, ("8a9a5a", "5a6a3a", "3e4a28", "2a321c"))
    icon.colour[(22, 5)] = H("f4f4f0")
    icon.colour[(22, 6)] = H("1a1a22")
    return icon


@item("pork_pie")
def pork_pie():
    # A tall pork pie with fluted golden sides and a hole in the lid.
    icon = Icon()
    fill = _tart(icon, lambda x, y: CRUST[0] if x + y < 26 else CRUST[1], cy=10, rx=11, ry=5, side=15)
    paint(icon, [(15, 10), (16, 10), (15, 9)], "6a3a18")
    paint(icon, [(16, 9)], CRUST[3])
    return icon


@item("pumpkin_pie")
def pumpkin_pie():
    # A pumpkin pie with one slice cut out: orange filling, crimped crust,
    # cream on top.
    icon = Icon()
    fill = _tart(icon, lambda x, y: "ffb060" if x + y < 30 else "f08a30" if x + y < 36 else "c86a20", cy=15, side=5)
    cut = poly([(16, 15), (30, 7), (30, 22)])
    for p in list(cut):
        if p in icon.colour and p[0] > 16:
            icon.colour.pop(p, None)
            icon.part.pop(p, None)
    face = {(x, y) for (x, y) in poly([(16, 15), (24, 11), (24, 17), (16, 20)]) if x >= 16} - cut
    edge = {(x, y) for y in range(15, 22) for x in range(16, 18)}
    part(icon, edge, "f08a30", lambda x, y: CRUST[1] if y > 18 else "e07a28")
    lumps(icon, [(11, 13), (13, 11)], 2.2, ("ffffff", "f8f4ec", "e0d8c8", "b8b0a0"))
    return icon


@item("berry_tart")
def berry_tart():
    # A small round tart heaped with red berries, a crimped edge.
    icon = Icon()
    fill = _tart(icon, lambda x, y: "d02838", cy=16, side=5)
    for (cx, cy) in ((10, 15), (14, 13), (18, 13), (22, 15), (12, 18), (16, 17), (20, 18), (16, 14)):
        blob(icon, "d02838", cx, cy, 1.8, ("ffd0d0", "ff5060", "d02838", "8a1428"))
    return icon


@item("frostberry_tart")
def frostberry_tart():
    # A tart of pale blue frostberries dusted with white sugar.
    icon = Icon()
    _tart(icon, lambda x, y: "7ab0e0", cy=16, side=5)
    for (cx, cy) in ((10, 15), (14, 13), (18, 13), (22, 15), (12, 18), (16, 17), (20, 18), (16, 14)):
        blob(icon, "7ab0e0", cx, cy, 1.8, ("ffffff", "b0dcf8", "7ab0e0", "4a78b8"))
    _halo(icon, [(9, 9), (15, 8), (21, 10), (12, 10), (24, 11)], "ffffff")
    return icon


@item("harvest_pie")
def harvest_pie():
    # A big harvest pie with a lattice crust and wheat ears laid on top.
    icon = Icon()
    fill = _tart(icon, lambda x, y: "8a3a28" if (x + y) % 4 and (x - y) % 4 else CRUST[1] if x + y < 32 else CRUST[2], cy=16, side=5)
    for (a, b) in (((9, 13), (24, 8)), ((10, 15), (25, 10))):
        tube(icon, [(a[0] + (b[0] - a[0]) * i / 12, a[1] + (b[1] - a[1]) * i / 12) for i in range(13)], 0.7, 0.7, ("fff0b0", "f0c860", "c89a30", "8a6418"))
    for (x, y) in ((22, 7), (23, 8), (24, 7), (23, 9), (24, 10), (25, 9)):
        part(icon, {(x, y)}, "c89a30", "f0c860" if (x + y) % 2 else "c89a30")
    return icon


@item("custard_tart")
def custard_tart():
    # A yellow custard tart with a browned top and a dusting of nutmeg.
    icon = Icon()
    fill = _tart(icon, lambda x, y: "fff0a0" if x + y < 28 else "f8d870" if x + y < 36 else "e0b048", cy=16, side=5)
    paint(icon, [(x, y) for (x, y) in fill if math.hypot((x + 0.5 - 16) / 8, (y + 0.5 - 16) / 4) < 0.55 and (x + y) % 2], "e0a040")
    paint(icon, [(x, y) for (x, y) in fill if (((x * 73856093) ^ (y * 19349663)) >> 3) % 9 == 0], "8a5020")
    return icon


# ================================================================= bread

@item("bread")
def bread():
    # A round crusty loaf with three slashes and a dusting of flour.
    icon = Icon()
    loaf = ell(16, 18, 13.4, 8.6) | ell(16, 16, 11, 7.5)

    def tone(x, y):
        nx, ny = (x - 16) / 13.4, (y - 17) / 8.6
        lv = -0.55 * nx - 0.85 * ny
        if y >= 24:
            return "6e3c1e" if y >= 25 else "8e5228"
        return "f0c070" if lv > 0.62 else "d89a48" if lv > 0.1 else "b87436" if lv > -0.45 else "8e5228"
    part(icon, loaf, "c88a40", tone)
    for cx in (9, 15, 21):
        for i in range(6):
            x, y = cx + i // 2, 12 + i
            if (x, y) in loaf:
                icon.colour[(x, y)] = H("f6dca0")
                if (x + 1, y) in loaf:
                    icon.colour[(x + 1, y)] = H("8e5228")
    icon.dots([(8, 12), (12, 10), (19, 10), (24, 13), (6, 15)], H("fff4dc"))
    return icon


@item("pumpkin_bread")
def pumpkin_bread():
    # A loaf tin's worth of orange pumpkin bread, a slice cut to show the
    # crumb, seeds on top.
    icon = Icon()
    top = poly([(4, 11), (8, 7), (24, 7), (27, 10), (23, 13), (4, 13)])
    front = {(x, y) for y in range(12, 27) for x in range(4, 23)}
    side = poly([(22, 12), (27, 10), (27, 23), (22, 26)])
    part(icon, top, "c86a20", lambda x, y: "ffb060" if x < 18 else "e08030")
    part(icon, front, "c86a20", lambda x, y: "ffc888" if (((x * 73856093) ^ (y * 19349663)) >> 3) % 7 == 0 else "c87a30" if (((x * 19349663) ^ (y * 83492791)) >> 3) % 9 == 0 else "f8a858" if x < 15 else "e89040" if y < 25 else "b8641c")
    part(icon, side, "a85418", lambda x, y: "c86a20" if y < 15 else "a85418")
    for (x, y) in ((9, 9), (13, 8), (17, 10), (21, 9)):
        part(icon, {(x, y), (x + 1, y)}, "e8dcb0", lambda xx, yy: "fff8e0" if xx == x else "c8b888")
    return icon


@item("sweet_roll")
def sweet_roll():
    # A spiral sweet roll dripping with white icing.
    icon = Icon()
    roll = ell(16, 17, 12, 10)

    def tone(x, y):
        r = math.hypot((x + 0.5 - 16) / 12, (y + 0.5 - 17) / 10)
        a = math.atan2(y + 0.5 - 17, x + 0.5 - 16)
        s = (r * 4.5 - a / (2 * math.pi)) % 1
        lv = lit(x, y, 16, 17, 12, 10)
        if s < 0.25:
            return "8a4e20"
        return "ffd090" if lv > 0.5 else "e8a858" if lv > -0.2 else "c07a36"
    part(icon, roll, "c07a36", tone)
    icing = [(x, y) for (x, y) in roll if (abs(math.sin(x * 0.9)) > 0.7 and y < 18 + 3 * math.sin(x * 1.3)) and y > 8]
    paint(icon, icing, lambda x, y: "ffffff" if x + y < 30 else "e8e4f0")
    return icon


@item("omelette")
def omelette():
    # A folded yellow omelette on a white plate.
    icon = Icon()
    _plate(icon)
    om = {(x, y) for (x, y) in ell(16, 19, 10, 6.5) if y + 0.5 <= 19 + 4.5}
    part(icon, om, "f0c040", lambda x, y: "fff4b0" if y < 16 and x < 18 else "f8d860" if y < 20 else "e0b038" if (x, y + 1) in om else "b88a20")
    paint(icon, line((7, 20), (25, 20)), "d8a028")
    paint(icon, [(10, 15), (11, 14), (13, 14)], "ffffff")
    return icon


@item("herb_omelette")
def herb_omelette():
    # An omelette flecked with green herbs and a leaf of parsley on top.
    icon = Icon()
    _plate(icon)
    om = {(x, y) for (x, y) in ell(16, 19, 10, 6.5) if y + 0.5 <= 19 + 4.5}
    part(icon, om, "f0c040", lambda x, y: "fff4b0" if y < 16 and x < 18 else "f8d860" if y < 20 else "e0b038" if (x, y + 1) in om else "b88a20")
    paint(icon, line((7, 20), (25, 20)), "d8a028")
    paint(icon, [(x, y) for (x, y) in om if (((x * 73856093) ^ (y * 19349663)) >> 3) % 6 == 0], "4a9a30")
    lumps(icon, [(19, 13), (22, 12), (21, 15)], 1.7, LEAF)
    return icon


@item("crab_cakes")
def crab_cakes():
    # Three golden fried crab cakes stacked on a plate, a lemon slice.
    icon = Icon()
    _plate(icon, cy=23, ry=6)
    for (cx, cy) in ((10, 21), (19, 21), (14.5, 15)):
        cake = ell(cx, cy, 5.2, 3.6) | ell(cx, cy + 1.5, 5.2, 3.6)
        pix = part(icon, cake, GOLDEN[2], dome(GOLDEN, cx - 2, cy - 1.5, 5.2, 4, hi=0.7, mid=0.05, lo=-0.5))
        paint(icon, [(x, y) for (x, y) in cake if (((x * 73856093) ^ (y * 19349663)) >> 3) % 6 == 0], "b06a20")
    blob(icon, LEMON[2], 25, 17, 2.6, LEMON)
    return icon


@item("baked_potato")
def baked_potato():
    # A baked potato split open with a knob of butter melting in it.
    icon = Icon()
    pot = ell(16, 18, 13, 8.5)
    part(icon, pot, "8a5a32", dome(("c89a68", "a8784a", "7e5432", "54361e"), 11, 14, 13, 8.5, hi=0.7, mid=0.05, lo=-0.5))
    split = ell(16, 16, 8, 3.6)
    part(icon, split, "f0e0a8", lambda x, y: "fff8d8" if y > 16 else "e0cc90")
    butter = {(x, y) for y in range(13, 17) for x in range(14, 19)}
    part(icon, butter, "fff070", lambda x, y: "fffce0" if (x == 14 or y == 13) else "f8e070" if x < 18 else "e0c040")
    paint(icon, [(13, 17), (19, 17), (20, 16)], "fff0a0")
    _steam(icon, (12, 18), 3, 6)
    return icon


# ================================================================ feasts

@item("golden_platter")
def golden_platter():
    # A gold platter of fine food: a roast, grapes and a pie slice.
    icon = Icon()
    _plate(icon, cy=22, ry=7, cols=("fff0b0", "f6d870", "e0a838", "a86a20"))
    roast = ell(11, 17, 6.5, 5)
    part(icon, roast, ROAST[2], dome(ROAST, 9, 15, 6.5, 5, hi=0.7, mid=0.05, lo=-0.5))
    for (cx, cy) in ((20, 15), (23, 15), (21.5, 17.5), (24.5, 17.5), (23, 20)):
        blob(icon, "7a3aa0", cx, cy, 1.6, ("e8c0f0", "a060c8", "7a3aa0", "4a1a68"))
    slice_ = poly([(14, 22), (20, 19), (21, 24)])
    part(icon, slice_, CRUST[2], lambda x, y: CRUST[0] if y < 21 else "d04040" if y < 23 else CRUST[2])
    icon.sparkle(28, 9)
    return icon


@item("hunters_feast")
def hunters_feast():
    # A wooden board piled with a roast leg, bread and a mug of ale.
    icon = Icon()
    _board(icon, 2, 30, 18, 28)
    mug = {(x, y) for y in range(6, 21) for x in range(21, 28)}
    part(icon, mug, "8a5a32", cyl(WOODB, 21, 27))
    paint(icon, [(x, y) for (x, y) in mug if y in (9, 17)], "4a4e5c")
    handle = (ell(28, 13, 3, 4) - ell(28, 13, 1.4, 2.2))
    part(icon, {(x, y) for (x, y) in handle if x >= 28}, "8a5a32", lambda x, y: WOODB[2])
    foam = lumps(icon, [(22, 5), (25, 4), (27, 6)], 2.0, ("ffffff", "fff8e8", "e8dcc0", "c0b090"))
    loaf = ell(9, 20, 6.5, 4)
    part(icon, loaf, "c88a40", dome(("f0c070", "d89a48", "b87436", "8e5228"), 7, 18, 6.5, 4, hi=0.7, mid=0.05, lo=-0.5))
    _drumstick(icon, 12, 14, 5, (20, 6))
    return icon


@item("candied_frostberries")
def candied_frostberries():
    # Frostberries coated in clear sugar on sticks, glittering.
    icon = Icon()
    for (x0, x1) in ((9, 13), (16, 16), (23, 19)):
        tube(icon, [(x1 + (x0 - x1) * i / 12, 30 - i * 1.2) for i in range(13)], 0.6, 0.6, ("ffffff", "f0e8d8", "c8b898", "8e7c60"))
    for (cx, cy) in ((9, 11), (16, 9), (23, 11), (12, 7), (20, 6)):
        blob(icon, "7ab0e0", cx, cy, 3.4, ("ffffff", "c8ecff", "8ac0ec", "4a78b8"))
    icon.sparkle(27, 3)
    icon.sparkle(5, 5)
    return icon


@item("thornberry_jam")
def thornberry_jam():
    # A glass jar of dark purple jam, a cloth cover tied with string.
    icon = Icon()
    jar = {(x, y) for y in range(10, 29) for x in range(6, 26) if not (y == 28 and x in (6, 25))}
    part(icon, jar, "a8c0c8", lambda x, y: "e8f4f8" if x <= 7 else "7a98a4" if x >= 24 or y == 28 else "c8dce4")
    jam = {(x, y) for y in range(13, 28) for x in range(8, 24)}
    part(icon, jam, "5a2470", lambda x, y: "8a4aa8" if x < 11 else "5a2470" if x < 20 else "3e1450")
    paint(icon, [(9, 15), (9, 16), (9, 17)], "c8a0e0")
    cloth = {(x, y) for y in range(4, 11) for x in range(4, 28) if y > 4 or 8 <= x <= 23}
    cloth |= {(4, 11), (5, 12), (27, 11), (26, 12), (10, 11), (21, 11)}
    part(icon, cloth, "c04040", lambda x, y: "ffffff" if (x // 2 + y // 2) % 2 == 0 and y < 9 else "e06060" if x < 16 else "b03030")
    string = {(x, 9) for x in range(6, 26)}
    paint(icon, string, "f0e0c0")
    return icon


<<<<<<< HEAD
# ============================================================ feasts
# A whole spread on one board or platter: more than a meal.

@item("heroes_banquet")
def heroes_banquet():
    # A roast on a great platter with a goblet of wine and a loaf beside it.
    icon = Icon()
    _plate(icon, 16, 22.5, 13.5, 5.8, cols=("fff4d8", "e8c878", "c89a40", "8a6420"))
    _drumstick(icon, 14, 20, 6.2, (24, 15))
    loaf = ell(7, 20, 4, 3)
    part(icon, loaf, CRUST[2], lambda x, y: CRUST[0] if y < 19 else CRUST[1] if x < 8 else CRUST[2])
    cup = {(x, y) for y in range(6, 13) for x in range(22, 29) if not (y == 12 and x in (22, 28))} | {(x, y) for y in range(13, 17) for x in range(24, 27)}
    part(icon, cup, "e0a838", lambda x, y: "fff0b0" if x < 24 else "e0a838" if x < 27 else "a86a20")
    paint(icon, [(x, 6) for x in range(23, 28)], "a01830")
    _steam(icon, [12, 16], y0=3, h=6)
=======
@item("heroes_banquet")
def heroes_banquet():
    # A great gold platter: a whole roast bird, a golden goblet of wine and
    # a round of bread, laid out for heroes.
    icon = Icon()
    _plate(icon, cy=23, rx=14.5, ry=6.5, cols=GOLDEN)
    goblet_cup = {(x, y) for y in range(4, 11) for x in range(21, 29) if abs(x + 0.5 - 25) <= 4 - max(0, y - 7) * 0.9}
    part(icon, goblet_cup, GOLDEN[2], cyl(GOLDEN, 21, 28))
    paint(icon, [(x, 4) for x in range(22, 28)], "a01830")
    stem = {(25, y) for y in range(11, 17)} | {(x, 17) for x in range(23, 28)}
    part(icon, stem, GOLDEN[2], lambda x, y: GOLDEN[1] if y < 17 else GOLDEN[3])
    bird = ell(13, 17, 8, 5.6)
    part(icon, bird, ROAST[2], dome(ROAST, 11, 15, 8, 5.6, hi=0.68, mid=0.05, lo=-0.5))
    _drumstick(icon, 7, 19, 2.6, (3, 15))
    _drumstick(icon, 19, 19, 2.6, (23, 16))
    loaf = ell(23, 22, 4, 2.8)
    part(icon, loaf, CRUST[2], dome(CRUST, 22, 21, 4, 2.8, hi=0.7, mid=0.05, lo=-0.5))
    _steam(icon, (11, 15), 3, 6)
    icon.sparkle(4, 8)
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d
    return icon


@item("anglers_feast")
def anglers_feast():
<<<<<<< HEAD
    # A whole baked fish on a long board, lemons and greens round it.
    icon = Icon()
    _board(icon, 2, 29, 18, 28)
    fish = ell(15, 19, 10, 4.2)
    part(icon, fish, "c8a070", lambda x, y: "f0d8a8" if y < 18 else "d8b080" if y < 20 else "a87a48")
    tail = poly([(24, 19), (28, 15), (27, 19), (28, 23)])
    part(icon, tail, "b08a58", lambda x, y: "d8b080" if y < 19 else "8a6a40")
    paint(icon, [(8, 18)], "3a2a20")
    for x in (12, 15, 18, 21):
        paint(icon, [(x, 17), (x + 1, 18)], "8a5a30")
    for cx in (6, 24):
        lemon = ell(cx, 24, 2.4, 1.8)
        part(icon, lemon, "f0d040", lambda x, y: "fff4a0" if x < cx else "d8b020")
    paint(icon, [(11, 24), (12, 23), (13, 24), (17, 24), (18, 23)], "4a9a30")
    _steam(icon, [11, 17], y0=6, h=6)
=======
    # A long blue-rimmed dish with a whole baked fish, lemon slices along
    # its side and a sprig of herbs on top.
    icon = Icon()
    _plate(icon, cy=21, rx=14.5, ry=7, cols=("f4fbff", "d8ecf8", "a8c8e0", "6a90b0"))
    body = {(x, y) for y in range(13, 26) for x in range(5, 24) if ((x + 0.5 - 14) / 9.5) ** 2 + ((y + 0.5 - 19) / 4.6) ** 2 < 1}
    part(icon, body, "c88a48", dome(("ffe0a0", "e0a858", "b87a38", "7e5024"), 12, 17, 9.5, 4.6))
    tail = poly([(23, 19), (29, 14), (28, 19), (29, 24)])
    part(icon, tail, "b87a38", lambda x, y: "e0a858" if y < 19 else "7e5024")
    paint(icon, [(x, 19) for x in range(9, 20) if x % 3 == 0], "7e5024")
    paint(icon, [(7, 17)], "2a1a10")
    paint(icon, [(6, 17)], "ffffff")
    for cx in (9, 15, 21):
        blob(icon, LEMON[2], cx, 26, 1.8, LEMON)
    leaf(icon, (13, 15), (18, 11), 1.4, vein=False, bend=-0.6)
    leaf(icon, (13, 15), (10, 11), 1.2, vein=False, bend=0.6)
    _steam(icon, (8, 20), 3, 6)
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d
    return icon


@item("farmers_feast")
def farmers_feast():
<<<<<<< HEAD
    # A harvest spread: a pie, a wheel of cheese, a loaf and greens on a
    # wooden board.
    icon = Icon()
    _board(icon, 2, 29, 17, 28)
    _tart(icon, lambda x, y: "f0a050" if x + y < 24 else "c87030" if x + y < 29 else "8a4a20", cx=10, cy=17, rx=7.5, ry=4, side=3)
    cheese = poly([(19, 14), (27, 16), (27, 21), (19, 21)])
    part(icon, cheese, "f0c850", lambda x, y: "fff0a0" if y < 16 else "f0c850" if x < 26 else "c89a30")
    for (x, y) in ((22, 18), (25, 19), (21, 20)):
        paint(icon, [(x, y)], "c89a30")
    loaf = ell(16, 24, 5, 2.8)
    part(icon, loaf, CRUST[2], lambda x, y: CRUST[0] if y < 23 else CRUST[1] if x < 18 else CRUST[2])
    paint(icon, [(14, 23), (16, 23), (18, 23)], CRUST[3])
    paint(icon, [(5, 24), (6, 23), (7, 24), (26, 24), (27, 23)], "4a9a30")
=======
    # A farm table board heaped with a pumpkin, a loaf, carrots and a jug
    # of milk.
    icon = Icon()
    _board(icon, 2, 30, 18, 29)
    jug = {(x, y) for y in range(7, 21) for x in range(3, 10) if not (y == 7 and x in (3, 9))}
    part(icon, jug, "d8d2c4", cyl(("ffffff", "f2ede2", "cfc6b4", "9a9282"), 3, 9))
    paint(icon, [(x, 7) for x in range(4, 9)], "fffcf4")
    pumpkin = ell(19, 15, 7.5, 5.8)
    part(icon, pumpkin, "e07a20", lambda x, y: "ffc070" if lit(x, y, 18, 14, 7.5, 5.8) > 0.6 else "f09a38" if lit(x, y, 18, 14, 7.5, 5.8) > 0.0 else
         "c85a18" if lit(x, y, 18, 14, 7.5, 5.8) > -0.5 else "8e3a10")
    for dx in (-3, 0, 3):
        paint(icon, [(19 + dx, y) for y in range(11, 20) if (19 + dx, y) in pumpkin and abs(y - 15) > 1 + abs(dx) * 0], "c85a18")
    paint(icon, [(19, 8), (19, 9), (20, 8)], "4a7a28")
    loaf = ell(11, 22, 5.5, 3.2)
    part(icon, loaf, CRUST[2], dome(CRUST, 10, 21, 5.5, 3.2, hi=0.7, mid=0.05, lo=-0.5))
    for k in range(3):
        tube(icon, [(22 + t * 0.9, 23 + k * 1.6 - t * 0.25) for t in range(8)], 1.4, 0.4, ("ffc080", "f08a30", "c86018", "8a3e10"))
        paint(icon, [(21, 23 + round(k * 1.6))], "5a9a30")
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d
    return icon

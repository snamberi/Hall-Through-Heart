"""Potions, tonics, salves and drinks, each in its own vessel, each drawn
by hand (hand.py). Glass is pale with a bright edge on the lit side and a
cool one on the shaded side; what is inside shows through, lit as a round
body with a bright surface line."""
import math

from icon_kit import Icon
from item_icons import item
from hand import H, part, paint, poly, line, ell, lit, dome, cyl, bezier, blob, tube, lumps, leaf, flame

GLASS = ("eef8fc", "c4dfe8", "a8c8d8", "7ea4ba")
CORK = ("c89a68", "9e7246", "6e4a2c")
GOLD4 = ("fff0b0", "f6d870", "e0a838", "a86a20")
IRON4 = ("c8d0dc", "8e96a4", "5e6678", "3e4250")
WOODB = ("e0b078", "b8844e", "8e5e34", "5e3a20")
CLAY = ("f0a070", "c86a3a", "9a4a28", "6a2e18")


def _halo(icon, pts, colour):
    for (x, y) in pts:
        if (x, y) not in icon.colour:
            icon.put(x, y, H(colour), part=False)
            icon.no_outline.add((x, y))


def _glass(icon, body, liq, fill_y, cx, cy, rx, ry, glass=GLASS):
    """A glass vessel: the body pale glass, the liquid inside from row
    fill_y down lit as a round form (liq = surface, lit, base, shade,
    dark), the rim bright on the upper left and cool on the lower right.
    Returns the liquid pixels."""
    part(icon, body, glass[2], lambda x, y: glass[1])
    inner = {(x, y) for (x, y) in body if all((x + dx, y + dy) in body for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    liquid = {(x, y) for (x, y) in inner if y >= fill_y}

    def tone(x, y):
        if y == fill_y:
            return liq[0]
        v = lit(x, y, cx, cy, rx, ry)
        return liq[1] if v > 0.45 else liq[2] if v > -0.1 else liq[3] if v > -0.55 else liq[4]
    paint(icon, liquid, tone)
    paint(icon, body - inner, lambda x, y: glass[0] if (x - cx) + (y - cy) < -1 else glass[3])
    return liquid


def _cork(icon, x0, x1, y0, y1, cols=CORK, base="9a6a40"):
    pix = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}
    part(icon, pix, base, lambda x, y: cols[0] if x == x0 or y == y0 else cols[2] if x == x1 else cols[1])
    return pix


def _shine(icon, pts):
    for p in pts:
        if p in icon.colour:
            icon.colour[p] = H("ffffff")


# ================================================================ potions

@item("health_potion")
def health_potion():
    # A round flask of red potion, a cork, a heart on a paper label.
    icon = Icon()
    _cork(icon, 14, 18, 2, 6)
    body = ell(16, 20, 9.6, 9.4) | {(x, y) for y in range(7, 12) for x in range(13, 20)} | {(x, 7) for x in range(12, 21)}
    _glass(icon, body, ("ff9aa4", "ff6a74", "e03446", "b01e34", "7c1028"), 14, 16, 20.4, 8.4, 8.2)
    paint(icon, [(x, y) for (x, y) in body if 7 <= y < 14 and 13 < x < 19], GLASS[1])
    label = {(x, y) for y in range(18, 25) for x in range(12, 21) if not (y in (18, 24) and x in (12, 20))}
    part(icon, label, "e8dcc0", lambda x, y: "fff8e8" if y == 18 or x == 12 else "d8c8a4" if (x == 20 or y == 24) else "f4ead4")
    heart = {(14, 20), (15, 20), (17, 20), (18, 20), (14, 21), (15, 21), (16, 21), (17, 21), (18, 21), (15, 22), (16, 22), (17, 22), (16, 23)}
    paint(icon, heart, lambda x, y: "ff6a74" if (x, y) in ((14, 20), (15, 20)) else "d02840")
    _shine(icon, [(10, 13), (9, 14), (9, 15), (12, 12)])
    return icon


@item("mana_potion")
def mana_potion():
    # A tall blue potion in a narrow bottle, a star of light inside, a
    # wax-sealed stopper.
    icon = Icon()
    blob(icon, "a01830", 16, 4, 2.6, ("ff9aa0", "e03040", "a01830", "6a0e20"))
    body = {(x, y) for y in range(6, 11) for x in range(14, 18)}
    body |= {(x, y) for y in range(10, 30) for x in range(32) if abs(x + 0.5 - 16) <= min(6.5, 2 + (y - 10) * 1.6) and not (y == 29 and abs(x + 0.5 - 16) > 5.5)}
    _glass(icon, body, ("b0e0ff", "6ab0ff", "3a74e0", "2448b0", "182a78"), 15, 14, 19, 7, 10)
    paint(icon, [(16, y) for y in range(18, 25)] + [(x, 21) for x in range(13, 20)], "b0e0ff")
    paint(icon, [(16, 21)], "ffffff")
    _shine(icon, [(11, 16), (11, 17), (11, 18), (15, 7)])
    return icon


@item("stamina_tonic")
def stamina_tonic():
    # A squat green tonic jar with a leaf bound to its neck by twine.
    icon = Icon()
    _cork(icon, 11, 20, 4, 8)
    body = {(x, y) for y in range(9, 13) for x in range(11, 21)} | {(x, y) for y in range(12, 29) for x in range(6, 26) if not (y in (12, 28) and x in (6, 25))}
    _glass(icon, body, ("d0ff90", "8ae050", "50b030", "348a24", "1e5a18"), 15, 13, 18, 10, 8)
    paint(icon, [(x, 11) for x in range(11, 21)], "c8b088")
    leaf = poly([(20, 11), (24, 5), (28, 3), (26, 8)])
    part(icon, leaf, "4a9a30", lambda x, y: "a8e070" if x + y < 30 else "4a9a30")
    paint(icon, line((21, 10), (26, 5)), "2e6a20")
    _shine(icon, [(8, 15), (8, 16), (8, 17)])
    return icon


@item("might_elixir")
def might_elixir():
    # A heavy orange elixir in a faceted bottle with an iron cap shaped
    # like a fist.
    icon = Icon()
    cap = ell(16, 5, 4.5, 3.6) | {(x, y) for y in range(6, 10) for x in range(13, 20)}
    part(icon, cap, IRON4[2], lambda x, y: IRON4[0] if x + y < 18 else IRON4[1] if x < 18 else IRON4[2] if y < 9 else IRON4[3])
    paint(icon, [(13, 4), (15, 3), (17, 3), (19, 4), (14, 5), (16, 5), (18, 5)], IRON4[3])
    body = {(x, y) for y in range(10, 30) for x in range(32)
            if abs(x + 0.5 - 16) <= 10 - max(0, 14 - y) * 1.3 - max(0, y - 25) * 1.3}
    _glass(icon, body, ("ffd890", "ffa840", "f07a20", "c05418", "7e3410"), 14, 13, 20, 9, 9)
    for fx in (10, 16, 22):
        paint(icon, [(fx, y) for y in range(15, 28) if (fx, y) in body], "c05418" if fx > 12 else "ffc880")
    _shine(icon, [(8, 15), (8, 16), (8, 17), (8, 18)])
    return icon


@item("heartblood")
def heartblood():
    # A vial of dark heartblood that beats: a heart-shaped glass, the blood
    # inside pulsing brighter at its core.
    icon = Icon()
    _cork(icon, 14, 17, 2, 5, base="5e4438")
    neck = {(x, y) for y in range(6, 10) for x in range(14, 18)}
    heart = ell(10.5, 15, 6.5, 6) | ell(21.5, 15, 6.5, 6) | poly([(4, 17), (28, 17), (16, 30)]) | neck
    liq = _glass(icon, heart, ("c83048", "a01830", "801028", "600c20", "400818"), 12, 16, 18, 11, 11)
    paint(icon, [(x, y) for (x, y) in liq if math.hypot(x + 0.5 - 16, y + 0.5 - 18) < 4.5], lambda x, y: "fff0f0" if math.hypot(x + 0.5 - 16, y + 0.5 - 18) < 1.6 else "ff5a6a" if math.hypot(x + 0.5 - 16, y + 0.5 - 18) < 3 else "d02840")
    _shine(icon, [(7, 12), (7, 13), (8, 11)])
    _halo(icon, [(2, 14), (29, 15), (16, 31)], "ff8a94")
    return icon


@item("aloe_salve")
def aloe_salve():
    # A shallow round tin of pale green salve, its lid leaning beside it,
    # an aloe leaf painted on the lid.
    icon = Icon()
    lid = ell(21, 11, 8, 7.5)
    part(icon, lid, IRON4[2], lambda x, y: IRON4[0] if lit(x, y, 21, 11, 8, 7.5) > 0.5 else IRON4[1] if lit(x, y, 21, 11, 8, 7.5) > -0.3 else IRON4[2])
    paint(icon, [(x, y) for (x, y) in lid if math.hypot(x + 0.5 - 21, y + 0.5 - 11) > 6.6], IRON4[3])
    leaf = poly([(17, 15), (24, 6), (25, 7), (19, 15)])
    paint(icon, leaf, lambda x, y: "8ad050" if x + y < 31 else "4a9a30")
    side = {(x, y) for y in range(20, 27) for x in range(32) if abs(x + 0.5 - 13) <= 10.5} - ell(13, 20, 10.5, 4)
    side |= {(x, y) for (x, y) in ell(13, 25, 10.5, 4) if y + 0.5 >= 25}
    part(icon, side, IRON4[2], lambda x, y: IRON4[3] if (x, y + 1) not in side else cyl(IRON4, 3, 23)(x, y))
    rim = ell(13, 20, 10.5, 4)
    salve = ell(13, 20.3, 9, 2.8)
    part(icon, rim - salve, IRON4[1], lambda x, y: IRON4[0] if y + 0.5 > 20 else IRON4[2])
    part(icon, salve, "a8d890", lambda x, y: "e8ffd8" if x < 10 else "b8e8a0" if y < 21 else "8ac078")
    return icon


@item("bloodcap_draught")
def bloodcap_draught():
    # A brown clay vial of red-black draught, a bloodcap mushroom tied to it.
    icon = Icon()
    _cork(icon, 12, 17, 2, 5)
    vial = {(x, y) for y in range(6, 10) for x in range(12, 18)} | {(x, y) for y in range(9, 29) for x in range(32)
                                                                   if abs(x + 0.5 - 15) <= 8 - max(0, 13 - y) * 1.4 and not (y == 28 and abs(x + 0.5 - 15) > 6.5)}
    part(icon, vial, CLAY[2], lambda x, y: CLAY[3] if y == 28 else cyl(("d8986a", "a86a44", "86502e", "5a321c"), 7, 23)(x, y))
    paint(icon, [(x, 6) for x in range(12, 18)], "6a1020")
    paint(icon, [(12, 7), (12, 8), (13, 9)], "6a1020")
    stem = {(x, y) for y in range(19, 27) for x in (24, 25)}
    part(icon, stem, "e8dcc8", lambda x, y: "fff8ea" if x == 24 else "c8b8a0")
    capp = ell(24.5, 18, 5, 3.5) - {(x, y) for y in range(19, 32) for x in range(32)}
    capp |= {(x, 18) for x in range(20, 30)}
    part(icon, capp, "c02030", lambda x, y: "ff6a6a" if x + y < 40 else "c02030" if y < 18 else "7a1020")
    paint(icon, [(22, 16), (25, 15), (27, 17)], "fff0f0")
    twine = {(x, 22) for x in range(20, 27)}
    paint(icon, twine, "e0cca0")
    return icon


@item("sunroot_elixir")
def sunroot_elixir():
    # A golden elixir in a sun-shaped flask with a gold stopper and rays.
    icon = Icon()
    rays = set()
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        tipx, tipy = 16 + 13.5 * math.cos(a), 18 + 12 * math.sin(a)
        b1 = (16 + 8 * math.cos(a - 0.3), 18 + 8 * math.sin(a - 0.3))
        b2 = (16 + 8 * math.cos(a + 0.3), 18 + 8 * math.sin(a + 0.3))
        rays |= poly([b1, (tipx, tipy), b2])
    part(icon, rays, GOLD4[2], lambda x, y: GOLD4[1] if (x - 16) + (y - 18) < 0 else GOLD4[3])
    body = ell(16, 18, 8.6, 8.6) | {(x, y) for y in range(7, 10) for x in range(14, 18)}
    _glass(icon, body, ("fffce0", "fff070", "f8c830", "d89a20", "a06818"), 12, 14, 16, 8, 8)
    blob(icon, GOLD4[2], 16, 5, 2.3, GOLD4)
    _shine(icon, [(10, 14), (10, 15), (11, 13)])
    _halo(icon, [(1, 10), (30, 12), (2, 26), (29, 27), (16, 31)], "fff0a0")
    return icon


@item("void_tonic")
def void_tonic():
    # A dark violet tonic in a thin crooked bottle; stars swim in it and
    # its purple haze leaks out of the cork.
    icon = Icon()
    _cork(icon, 18, 21, 3, 6, base="5e4438")
    neck = {(x, y) for y in range(7, 13) for x in range(32) if abs(x + 0.5 - (19.5 - (y - 7) * 0.5)) <= 1.6}
    body = neck | {(x, y) for y in range(12, 30) for x in range(32)
                   if abs(x + 0.5 - 15) <= min(7.5, 2 + (y - 12) * 1.2) and not (y == 29 and abs(x + 0.5 - 15) > 6)}
    liq = _glass(icon, body, ("b088e8", "6a40b0", "4a2888", "341a68", "1e0e40"), 17, 13, 22, 7, 8)
    paint(icon, [(12, 21), (17, 24), (14, 26), (18, 19)], "fff4c0")
    _shine(icon, [(9, 19), (9, 20), (9, 21)])
    _halo(icon, [(20, 1), (22, 0), (23, 2), (24, 4), (17, 1)], "a888e0")
    return icon


@item("wardens_draught")
def wardens_draught():
    # A square steel-blue flask bound in iron bands, an iron stopper and a
    # small shield stamped on its front.
    icon = Icon()
    blob(icon, IRON4[2], 16, 5, 2.4, IRON4)
    neck = {(x, y) for y in range(7, 11) for x in range(14, 19)}
    body = neck | {(x, y) for y in range(10, 29) for x in range(8, 25) if not (y in (10, 28) and x in (8, 24))}
    _glass(icon, body, ("c8dcff", "6a8ad0", "4a68b0", "34508a", "203462"), 14, 13, 20, 8, 9)
    for y in (12, 26):
        paint(icon, [(x, y) for x in range(8, 25) if (x, y) in body], lambda x, yy: IRON4[0] if x < 14 else IRON4[2])
    shield = {(x, y) for y in range(16, 23) for x in range(13, 20) if abs(x + 0.5 - 16.5) <= 3.5 - max(0, y - 19) * 1.1}
    part(icon, shield, GOLD4[2], lambda x, y: GOLD4[1] if x < 16 else GOLD4[2])
    paint(icon, [(16, y) for y in range(17, 22)], GOLD4[3])
    _shine(icon, [(10, 14), (10, 15), (10, 16)])
    return icon


# ================================================================== drinks

@item("ember_ale")
def ember_ale():
    # A tankard of red-amber ale with a white head, faint flames over it.
    icon = Icon()
    handle = ell(24, 18, 5, 6) - ell(24, 18, 2.6, 3.6)
    part(icon, {(x, y) for (x, y) in handle if x >= 23}, IRON4[2], lambda x, y: IRON4[1] if y < 17 else IRON4[2])
    mug = {(x, y) for y in range(10, 29) for x in range(6, 24)}
    part(icon, mug, WOODB[2], cyl(WOODB, 6, 23))
    for y in (12, 25):
        paint(icon, [(x, y) for x in range(6, 24)], lambda x, yy: IRON4[0] if x < 12 else IRON4[2])
    paint(icon, [(x, y) for (x, y) in mug if (x - 6) % 4 == 3 and 13 < y < 25], WOODB[3])
    foam = lumps(icon, [(7, 9), (11, 8), (15, 9), (19, 8), (22, 9), (9, 11), (20, 11)], 2.6, ("ffffff", "fff8e8", "e8dcc0", "c0b090"))
    paint(icon, [(21, 12), (21, 13), (21, 14)], "c86a30")
    _halo(icon, [(10, 3), (14, 1), (17, 4), (21, 2), (12, 5)], "ff8a40")
    return icon


@item("hunters_brew")
def hunters_brew():
    # A horn cup of dark bitter brew bound with a leather strap.
    icon = Icon()
    horn = tube(icon, bezier((23, 30), (12, 24), (14, 9), 30), 1.2, 7.5, ("fff4dc", "e8d8b8", "c0aa84", "8a7656"))
    mouth = ell(14, 9, 7.5, 2.8)
    part(icon, mouth, "3a2418", lambda x, y: "8a5a32" if math.hypot((x + 0.5 - 14) / 7.5, (y + 0.5 - 9) / 2.8) > 0.75 else "5a3a24" if x < 12 else "3a2418")
    strap = {(x, y) for (x, y) in horn if 15 <= y <= 17}
    paint(icon, strap, lambda x, y: "b07a4a" if y == 15 else "8a5a32" if y == 16 else "5e3a20")
    return icon


@item("mulled_cider")
def mulled_cider():
    # A clay mug of hot spiced cider with a cinnamon stick and an apple
    # slice, steam curling up.
    icon = Icon()
    handle = ell(24, 19, 5, 5.5) - ell(24, 19, 2.6, 3.2)
    part(icon, {(x, y) for (x, y) in handle if x >= 23}, CLAY[2], lambda x, y: CLAY[1] if y < 18 else CLAY[2])
    mug = {(x, y) for y in range(12, 29) for x in range(5, 24) if not (y == 28 and x in (5, 23))}
    part(icon, mug, CLAY[2], cyl(CLAY, 5, 23))
    rim = {(x, 12) for x in range(5, 24)}
    part(icon, rim, "c87a2a", lambda x, y: "f0a040" if x < 14 else "c87a2a")
    tube(icon, [(12 + i * 0.25, 13 - i * 0.6) for i in range(14)], 1.0, 1.0, ("c88a58", "a0603a", "7a4024", "4e2414"))
    sl = {(x, y) for (x, y) in ell(19, 11, 3, 3) if y <= 12}
    part(icon, sl, "f0e0a0", lambda x, y: "c02030" if math.hypot(x + 0.5 - 19, y + 0.5 - 11) > 2.3 else "fff4c8")
    for x0 in (9, 16):
        _halo(icon, [(x0 + round(math.sin(y * 1.1)), y) for y in range(1, 8) if y % 3 != 2], "f4f4f8")
    return icon


@item("frost_tea")
def frost_tea():
    # A pale blue porcelain cup of icy tea on a saucer, a snowflake on it.
    icon = Icon()
    saucer = ell(16, 25, 14, 4) | {(x, y) for (x, y) in ell(16, 26, 14, 4)}
    part(icon, saucer, "c8d4e4", lambda x, y: "ffffff" if y + 0.5 > 25 and x < 18 else "e0e8f4" if y + 0.5 < 26 else "8a9ab4")
    handle = ell(24, 16, 4.5, 4) - ell(24, 16, 2.2, 2)
    part(icon, {(x, y) for (x, y) in handle if x >= 23}, "c8d4e4", lambda x, y: "e0e8f4" if y < 16 else "9aaac4")
    cup = {(x, y) for y in range(11, 25) for x in range(32) if abs(x + 0.5 - 15) <= 9.5 - max(0, y - 18) * 0.7}
    part(icon, cup, "c8d4e4", cyl(("ffffff", "e8f0fa", "b8c8e0", "8a9ab4"), 5, 24))
    tea = ell(15, 11, 9.5, 2.4)
    part(icon, tea, "a8e0f0", lambda x, y: "ffffff" if math.hypot((x + 0.5 - 15) / 9.5, (y + 0.5 - 11) / 2.4) > 0.8 else "c8f4ff" if x < 13 else "8ad0e8")
    flake = {(14, 17), (14, 18), (14, 19), (14, 20), (14, 21), (12, 19), (13, 19), (15, 19), (16, 19), (12, 17), (16, 21), (12, 21), (16, 17)}
    paint(icon, flake, "6a9ad8")
    return icon


@item("swiftfoot_tea")
def swiftfoot_tea():
    # A tall green glass of mint tea with a sprig of mint and a little
    # winged leaf.
    icon = Icon()
    body = {(x, y) for y in range(8, 30) for x in range(32) if abs(x + 0.5 - 15) <= 7 - max(0, y - 10) * 0.12 and not (y == 29 and abs(x + 0.5 - 15) > 4.5)}
    _glass(icon, body, ("e8ffc8", "a8e070", "70c040", "4a9a30", "2e6a20"), 11, 13, 19, 7, 10)
    stem = set(line((18, 10), (21, 2)))
    part(icon, stem, "2e6a20", lambda x, y: "4a9a30")
    for (cx, cy) in ((20, 4), (22, 6), (19, 7)):
        lumps(icon, [(cx, cy)], 1.6, ("c8f090", "6ac040", "4a9a30", "2e6a20"))
    wing = {(25, 9), (26, 8), (27, 8), (26, 9), (27, 10), (28, 9)}
    part(icon, wing, "c8f0b0", lambda x, y: "ffffff" if y < 9 else "a8e090")
    _shine(icon, [(9, 13), (9, 14), (9, 15), (9, 16)])
    return icon


@item("ironbark_tonic")
def ironbark_tonic():
    # A brown tonic in a squarish iron-banded bottle, a bark chip in it.
    icon = Icon()
    _cork(icon, 13, 18, 2, 6)
    body = {(x, y) for y in range(7, 11) for x in range(13, 19)} | {(x, y) for y in range(10, 30) for x in range(6, 26) if not (y in (10, 29) and x in (6, 25))}
    _glass(icon, body, ("e0b070", "b07a40", "8a5a2c", "6a4020", "4a2a14"), 13, 12, 19, 10, 10)
    for y in (14, 25):
        band = {(x, y) for x in range(6, 26)} | {(x, y + 1) for x in range(6, 26)}
        part(icon, band, IRON4[2], lambda x, yy, y=y: IRON4[0] if yy == y and x < 14 else IRON4[1] if yy == y else IRON4[3])
    chip = {(13, 19), (14, 19), (15, 19), (14, 20), (15, 20), (16, 20), (15, 21)}
    paint(icon, chip, lambda x, y: "c8a070" if y == 19 else "5a3a20")
    _shine(icon, [(8, 17), (8, 18), (8, 19), (8, 20)])
    return icon


@item("sages_infusion")
def sages_infusion():
    # A fine teapot pouring violet infusion, sage leaves round its lid.
    icon = Icon()
    stream = [(26, y) for y in range(15, 30)] + [(27, y) for y in range(17, 30)]
    part(icon, set(stream), "8a5ac8", lambda x, y: "c8a0f0" if x == 26 else "8a5ac8")
    spout = tube(icon, bezier((20, 20), (24, 18), (26, 14), 14), 2.0, 1.1, ("ffffff", "eeeaf4", "c4bcd4", "8a82a0"))
    handle = ell(5, 19, 4, 5) - ell(5, 19, 2, 3)
    part(icon, {(x, y) for (x, y) in handle if x <= 6}, "c4bcd4", lambda x, y: "eeeaf4" if y < 19 else "8a82a0")
    pot = ell(13, 20, 9.5, 8)
    part(icon, pot, "c4bcd4", dome(("ffffff", "eeeaf4", "c4bcd4", "8a82a0"), 10, 16, 9.5, 8, hi=0.7, mid=0.05, lo=-0.5))
    paint(icon, [(x, y) for (x, y) in pot if y in (20, 21)], lambda x, y: "b090e0" if x < 15 else "8a5ac8")
    lid = ell(13, 12, 5, 2)
    part(icon, lid, "c4bcd4", lambda x, y: "ffffff" if x < 13 else "c4bcd4")
    blob(icon, GOLD4[2], 13, 9.5, 1.4, GOLD4)
    for (cx, cy) in ((8, 11), (18, 11), (10, 9), (16, 9)):
        lumps(icon, [(cx, cy)], 1.5, ("c8e0b0", "8aae78", "6a8a5c", "4a6440"))
    return icon


@item("sunroot_cordial")
def sunroot_cordial():
    # A small stemmed glass of glowing gold cordial with a slice of root.
    icon = Icon()
    foot = ell(15, 28, 7, 1.8)
    part(icon, foot, GLASS[2], lambda x, y: GLASS[0] if x < 15 else GLASS[3])
    stem = {(x, y) for y in range(19, 28) for x in (14, 15)}
    part(icon, stem, GLASS[2], lambda x, y: GLASS[0] if x == 14 else GLASS[3])
    bowl = {(x, y) for y in range(6, 20) for x in range(32) if abs(x + 0.5 - 15) <= 10 - (y - 6) * 0.62}
    _glass(icon, bowl, ("fffce0", "fff070", "f8c830", "d89a20", "a06818"), 9, 15, 10, 9, 7)
    sl = ell(24, 7, 3.2, 3.2)
    part(icon, sl, "e8c070", lambda x, y: "a87038" if math.hypot(x + 0.5 - 24, y + 0.5 - 7) > 2.5 else "fff0c0" if x < 24 else "f0d090")
    _halo(icon, [(4, 8), (26, 13), (15, 3), (8, 3)], "fff0a0")
    return icon


# ===================================== connected brews (rare fish, shards)

@item("tempering_oil")
def tempering_oil():
    # A squat iron-bound flask of glowing amber oil, a drip running down
    # its side, for quenching the finest blades.
    icon = Icon()
    _cork(icon, 13, 18, 3, 6, cols=IRON4[:3], base=IRON4[2])
    body = {(x, y) for y in range(7, 11) for x in range(13, 19)} | ell(15.5, 20, 9.5, 8.5)
    _glass(icon, body, ("fff0a0", "ffc850", "f09a28", "c06a18", "7e400e"), 15, 15.5, 20, 8.5, 7.5)
    paint(icon, [(x, 12) for x in range(32) if (x, 12) in body], IRON4[1])
    paint(icon, [(x, 26) for x in range(32) if (x, 26) in body], IRON4[2])
    paint(icon, [(19, y) for y in range(7, 11)] + [(20, 11)], "ffc850")
    _shine(icon, [(9, 17), (9, 18), (10, 16)])
    _halo(icon, [(4, 20), (27, 20), (15, 30)], "ffd070")
    return icon


@item("moonblood_elixir")
def moonblood_elixir():
    # A tall six-sided bottle of dark red elixir; a blood moon shard is
    # sealed into its stopper and a crimson glow hangs round it.
    icon = Icon()
    shard = poly([(16, 1), (18, 4), (16, 7), (14, 4)])
    part(icon, shard, "e04a5e", lambda x, y: "ff9aa8" if x < 16 else "b02a44")
    body = {(x, y) for y in range(7, 11) for x in range(14, 19)}
    body |= {(x, y) for y in range(10, 30) for x in range(32) if abs(x + 0.5 - 16.5) <= min(7.0, 2.5 + (y - 10) * 1.5) - max(0, y - 26) * 1.2}
    _glass(icon, body, ("ff8a94", "e03446", "a81830", "781024", "480818"), 14, 14, 20, 7, 9)
    for fx in (13, 20):
        paint(icon, [(fx, y) for y in range(15, 28) if (fx, y) in body], "ff8a94" if fx < 16 else "781024")
    _shine(icon, [(11, 15), (11, 16), (11, 17)])
    _halo(icon, [(8, 4), (24, 4), (5, 22), (27, 22)], "ff5a6a")
    return icon


@item("deepwater_draught")
def deepwater_draught():
    # A round flask of deep blue water with a pale fish's lure glowing at
    # its heart, bubbles rising to the cork.
    icon = Icon()
    _cork(icon, 14, 18, 2, 6)
    body = ell(16, 20, 9.6, 9.4) | {(x, y) for y in range(7, 12) for x in range(13, 20)}
    liq = _glass(icon, body, ("8ab8f0", "3a6ac0", "234a98", "163274", "0c1e4a"), 13, 16, 20.4, 8.4, 8.2)
    paint(icon, [(x, y) for (x, y) in liq if math.hypot(x + 0.5 - 17, y + 0.5 - 22) < 2.4], lambda x, y: "fffbd0" if math.hypot(x + 0.5 - 17, y + 0.5 - 22) < 1.2 else "b8f0e0")
    paint(icon, line((17, 20), (15, 16)), "8ab8f0")
    for (x, y) in ((12, 17), (13, 14), (20, 16)):
        if (x, y) in liq:
            paint(icon, [(x, y)], "c8e4ff")
    _shine(icon, [(10, 13), (9, 14), (9, 15)])
    return icon


@item("stormfin_tonic")
def stormfin_tonic():
    # A slim pale-blue tonic with a glass fin swept back from its side and
    # a lightning bolt crackling inside it.
    icon = Icon()
    _cork(icon, 13, 17, 2, 5, base="5e4438")
    body = {(x, y) for y in range(6, 10) for x in range(13, 18)}
    body |= {(x, y) for y in range(9, 30) for x in range(32) if abs(x + 0.5 - 15.5) <= min(5.5, 2.5 + (y - 9) * 1.2) and not (y == 29 and abs(x + 0.5 - 15.5) > 4.5)}
    fin = poly([(20, 13), (28, 18), (27, 22), (20, 24)])
    part(icon, fin, GLASS[2], lambda x, y: GLASS[0] if y < 17 else GLASS[1] if x < 24 else GLASS[3])
    _glass(icon, body, ("e4f8ff", "9ad8f8", "5aa8e0", "3478b8", "1e4c84"), 12, 14, 20, 6, 9)
    bolt = line((17, 13), (14, 19)) + line((14, 19), (18, 19)) + line((18, 19), (15, 26))
    paint(icon, bolt, "fff8b0")
    _shine(icon, [(11, 14), (11, 15), (11, 16)])
    return icon


# ================================================================ greater brews

def _flask(cx=16, cy=20, rx=9.6, ry=9.4, neck_x=(13, 20), neck_y=(7, 12)):
    return ell(cx, cy, rx, ry) | {(x, y) for y in range(*neck_y) for x in range(*neck_x)}


@item("greater_health_potion")
def greater_health_potion():
    # A big round flask of bright red potion with a gold collar on its
    # neck, a gold-capped cork and a heart of light glowing inside.
    icon = Icon()
    _cork(icon, 13, 19, 1, 4)
    blob(icon, GOLD4[2], 16, 1.5, 1.5, GOLD4)
    body = ell(16, 20.5, 10.4, 9.8) | {(x, y) for y in range(5, 11) for x in range(13, 20)}
    liq = _glass(icon, body, ("ffb0b8", "ff6070", "e02840", "b01830", "780c22"), 12, 16, 21, 9, 8.6)
    collar = {(x, y) for y in (8, 9) for x in range(12, 21)}
    part(icon, collar, GOLD4[2], lambda x, y: GOLD4[0] if y == 8 and x < 17 else GOLD4[1] if y == 8 else GOLD4[3])
    core = [(x, y) for (x, y) in liq if math.hypot((x + 0.5 - 16) * 0.9, y + 0.5 - 21) < 4.2]
    heart = {(14, 19), (15, 19), (17, 19), (18, 19), (13, 20), (14, 20), (15, 20), (16, 20), (17, 20), (18, 20), (19, 20),
             (14, 21), (15, 21), (16, 21), (17, 21), (18, 21), (15, 22), (16, 22), (17, 22), (16, 23)}
    paint(icon, core, "ff8a96")
    paint(icon, heart, lambda x, y: "ffffff" if (x, y) in ((14, 19), (14, 20)) else "ffe0e4")
    _shine(icon, [(9, 15), (8, 16), (8, 17), (11, 13)])
    _halo(icon, [(4, 12), (28, 14), (27, 27)], "ffb0b8")
    return icon


@item("greater_mana_potion")
def greater_mana_potion():
    # A tall deep-blue bottle with square shoulders and a crystal stopper,
    # a spiral of starlight turning inside.
    icon = Icon()
    stopper = {(x, y) for y in range(1, 6) for x in range(15, 18) if abs(x + 0.5 - 16.5) <= 0.5 + (y - 1) * 0.5} | {(x, 5) for x in range(14, 19)}
    part(icon, stopper, "88d0ff", lambda x, y: "ffffff" if x == 15 else "b8e8ff" if x == 16 else "5a9ae0")
    body = {(x, y) for y in range(6, 10) for x in range(14, 19)} | {(x, y) for y in range(10, 30) for x in range(7, 26)
                                                                   if not (y in (10, 29) and x in (7, 25))}
    liq = _glass(icon, body, ("c0e4ff", "5a9aff", "2e5ee0", "1c3aa8", "101e68"), 13, 13, 18, 8, 10)
    for k in range(10):
        a = k * 0.75
        r = 1 + k * 0.55
        p = (round(16 + math.cos(a) * r), round(21 + math.sin(a) * r * 0.9))
        if p in liq:
            paint(icon, [p], "ffffff" if k < 3 else "b8e0ff")
    _shine(icon, [(9, 13), (9, 14), (9, 15), (9, 16)])
    _halo(icon, [(4, 8), (28, 11), (29, 24)], "a8d8ff")
    return icon


@item("phoenix_potion")
def phoenix_potion():
    # A teardrop flask of molten orange, flames licking up its neck and a
    # gold feather fanned out behind it.
    icon = Icon()
    for k, (tip, w) in enumerate((((28, 6), 2.2), ((30, 13), 2.4), ((29, 21), 2.2))):
        leaf(icon, (19, 15 + k * 2), tip, w, cols=("fff0a0", "ffc040", "e8801c", "a84a14"), vein=True, bend=-1.2)
    body = {(x, y) for y in range(28) for x in range(32)
            if (y >= 8 and math.hypot(x + 0.5 - 14, y + 0.5 - 20) < 8.2) or (6 <= y < 13 and abs(x + 0.5 - 14) <= 1.6 + (y - 6) * 0.45)}
    liq = _glass(icon, body, ("fff4b0", "ffb030", "f06a1c", "c03c14", "7e1e0c"), 13, 12, 19, 7.5, 7.5)
    flame(icon, 14, 23, 9, 3.2)
    blob(icon, "c03c14", 14, 4.5, 1.9, ("ffe0a0", "ff8a30", "c03c14", "7e1e0c"))
    _shine(icon, [(8, 16), (8, 17), (9, 15)])
    _halo(icon, [(4, 11), (3, 24), (23, 29)], "ffc070")
    return icon


@item("swiftness_draught")
def swiftness_draught():
    # A slender teal vial leaning forward, a silver wing swept back from
    # its shoulder and wind lines trailing behind.
    icon = Icon()
    _cork(icon, 15, 18, 2, 5)
    body = {(x, y) for y in range(6, 9) for x in range(15, 19)}
    body |= {(x, y) for y in range(8, 30) for x in range(32) if abs(x + 0.5 - (17 - (y - 8) * 0.12)) <= min(4.6, 1.6 + (y - 8) * 0.9)
             and not (y == 29 and abs(x + 0.5 - 14.5) > 3.5)}
    _glass(icon, body, ("d0fff0", "5ae0c0", "28b098", "1a8074", "0e5050"), 12, 14, 19, 5, 9)
    for k, (tip, w) in enumerate((((4, 9), 1.8), ((3, 14), 1.9), ((5, 19), 1.6))):
        leaf(icon, (12, 13 + k * 2), tip, w, cols=("ffffff", "e4e8f2", "b8c0d0", "8a92a6"), vein=False, bend=1.2)
    _halo(icon, [(x, 24) for x in (3, 5, 7)] + [(x, 27) for x in (5, 7, 9)] + [(x, 5) for x in (6, 8)], "c8fff0")
    _shine(icon, [(13, 13), (12, 15), (12, 16)])
    return icon


def _shield(cx, top, w, h):
    return {(x, y) for y in range(top, top + h) for x in range(32)
            if abs(x + 0.5 - cx) <= w - max(0, y - top - h * 0.45) * w / (h * 0.62)}


@item("fireward_potion")
def fireward_potion():
    # A squat round flask of cool amber with a small iron shield on its
    # front, a flame held back by the shield.
    icon = Icon()
    _cork(icon, 13, 19, 3, 7, base="5e4438")
    body = ell(16, 21, 11, 8.8) | {(x, y) for y in range(8, 13) for x in range(13, 20)}
    _glass(icon, body, ("ffe8b0", "ffb848", "e8801c", "b05418", "70300c"), 15, 14, 21, 10, 8)
    flame(icon, 22, 20, 8, 2.6)
    sh = _shield(14, 15, 5.5, 11)
    part(icon, sh, IRON4[2], lambda x, y: IRON4[0] if x < 12 and y < 18 else IRON4[1] if x < 15 else IRON4[2] if y < 23 else IRON4[3])
    paint(icon, [(14, y) for y in range(16, 24) if (14, y) in sh], "e0402c")
    _shine(icon, [(7, 17), (7, 18), (8, 16)])
    return icon


@item("frostward_potion")
def frostward_potion():
    # A round flask of pale ice-blue with frost creeping up the glass and
    # a six-armed snowflake bright at its middle.
    icon = Icon()
    _cork(icon, 13, 19, 2, 6, cols=("e8f4ff", "b8d0e8", "8aa8c8"), base="a0bcd8")
    body = _flask(16, 20, 9.8, 9.6)
    liq = _glass(icon, body, ("ffffff", "c8ecff", "8ac8f0", "5a98d0", "34649c"), 13, 16, 20.4, 8.4, 8.2)
    for k in range(6):
        a = k * math.pi / 3 + math.pi / 6
        arm = line((16, 21), (round(16 + math.cos(a) * 5), round(21 + math.sin(a) * 5)))
        paint(icon, [p for p in arm if p in liq], "ffffff")
    paint(icon, [(16, 21)], "e8f8ff")
    paint(icon, [(x, y) for (x, y) in liq if y >= 27 and (x * 7 + y) % 3 == 0], "e8f8ff")
    _shine(icon, [(10, 13), (9, 14), (9, 15)])
    _halo(icon, [(4, 10), (28, 12), (3, 26), (29, 26)], "e0f4ff")
    return icon


@item("stoneskin_potion")
def stoneskin_potion():
    # A heavy grey stone jug, rough and chipped, with a thick clay-brown
    # draught at its lip and a rock plug for a stopper.
    icon = Icon()
    STONE4 = ("d8d4dc", "aaa6b2", "7e7a86", "56525e")
    plug = ell(16, 5, 4, 3)
    part(icon, plug, STONE4[2], dome(STONE4, 15, 4, 4, 3))
    jug = {(x, y) for y in range(7, 11) for x in range(12, 21)} | {(x, y) for (x, y) in ell(16, 20, 11, 9.6) if y >= 10}
    part(icon, jug, STONE4[2], lambda x, y: STONE4[0] if lit(x, y, 14, 18, 10, 9) > 0.6 else STONE4[1] if lit(x, y, 14, 18, 10, 9) > 0.0
         else STONE4[2] if lit(x, y, 14, 18, 10, 9) > -0.5 else STONE4[3])
    for (x, y) in ((9, 15), (10, 16), (20, 13), (22, 22), (23, 23), (13, 25), (17, 18)):
        paint(icon, [(x, y)], STONE4[3])
    paint(icon, [(x, 8) for x in range(13, 20)], "8a6a48")
    paint(icon, [(x, 9) for x in range(13, 20)], "6a4a30")
    handle = ell(26, 17, 3.2, 5) - ell(26, 17, 1.4, 3)
    part(icon, {(x, y) for (x, y) in handle if x >= 26}, STONE4[2], lambda x, y: STONE4[1] if y < 16 else STONE4[3])
    return icon


@item("hunters_draught")
def hunters_draught():
    # A leather-wrapped green flask with an arrowhead tied to its neck and
    # a target ring painted on its side.
    icon = Icon()
    _cork(icon, 13, 18, 2, 6)
    body = ell(16, 20, 9.2, 9.4) | {(x, y) for y in range(7, 12) for x in range(13, 19)}
    liq = _glass(icon, body, ("e0ffb0", "90d050", "5a9e2c", "3a7020", "224818"), 13, 15, 20, 8, 8)
    wrap = {(x, y) for (x, y) in body if 22 <= y <= 24}
    part(icon, wrap, "8a5a32", lambda x, y: "c88a58" if y == 22 else "8a5a32" if y == 23 else "5e3a20")
    for r, c in ((3.6, "fff0d0"), (2.2, "c02a2a"), (0.9, "fff0d0")):
        paint(icon, [(x, y) for (x, y) in liq if math.hypot(x + 0.5 - 16, y + 0.5 - 17) < r], c)
    tip = poly([(22, 4), (27, 6), (23, 9)])
    part(icon, tip, IRON4[2], lambda x, y: IRON4[0] if y < 6 else IRON4[1] if x < 25 else IRON4[3])
    paint(icon, line((19, 8), (23, 7)), "e0cca0")
    _shine(icon, [(10, 14), (9, 15), (9, 16)])
    return icon


@item("clarity_elixir")
def clarity_elixir():
    # A faceted crystal bottle of clear violet, a bright eye of light at
    # its centre and a pointed crystal stopper.
    icon = Icon()
    stop = poly([(16, 0), (19, 4), (16, 7), (13, 4)])
    part(icon, stop, "a878e8", lambda x, y: "f0e0ff" if x < 16 and y < 4 else "c8a8f8" if x < 16 else "7a4ac0")
    body = poly([(16, 7), (25, 13), (25, 24), (16, 30), (7, 24), (7, 13)])
    liq = _glass(icon, body, ("f4e8ff", "c098f8", "9060e0", "6a40b8", "40206e"), 12, 14, 18, 8, 9)
    paint(icon, [p for p in line((16, 8), (16, 29)) if p in liq], "b088f0")
    paint(icon, [p for p in line((8, 14), (24, 23)) if p in liq], "7a4ac8")
    eye = {(x, y) for (x, y) in liq if math.hypot((x + 0.5 - 16) * 0.6, y + 0.5 - 19) < 2.1}
    paint(icon, eye, lambda x, y: "ffffff" if abs(x + 0.5 - 16) < 1.2 else "f0e0ff")
    paint(icon, [(16, 19)], "40206e")
    _halo(icon, [(4, 10), (28, 10), (3, 27), (29, 27)], "e0c8ff")
    return icon


@item("giants_draught")
def giants_draught():
    # A huge pot-bellied bottle of red-brown draught bound with rope, too
    # big for one hand, a knotted wooden bung.
    icon = Icon()
    bung = {(x, y) for y in range(1, 6) for x in range(13, 20)}
    part(icon, bung, WOODB[2], lambda x, y: WOODB[0] if x == 13 or y == 1 else WOODB[3] if x == 19 else WOODB[1])
    body = {(x, y) for y in range(5, 9) for x in range(12, 21)} | {(x, y) for (x, y) in ell(16, 20, 13.4, 10.6) if y >= 8}
    _glass(icon, body, ("ffc8a0", "d8703c", "b04a24", "803018", "501a0c"), 12, 13, 19, 12, 9)
    for yy in (14, 25):
        paint(icon, [(x, yy) for (x, y) in body for _ in [0] if y == yy and abs(x + 0.5 - 16) < 13], "e0cca0")
    paint(icon, [(x, y) for (x, y) in body if y == 15 and x % 2 == 0], "a88a60")
    paint(icon, [(12, 6), (20, 6)], "e0cca0")
    _shine(icon, [(6, 15), (5, 16), (5, 17), (6, 18)])
    return icon


@item("elixir_of_fortune")
def elixir_of_fortune():
    # A gold-green elixir in a bottle shaped like a coin purse, a gold coin
    # set into its front and coins glinting around it.
    icon = Icon()
    tie = {(x, y) for y in range(6, 9) for x in range(12, 21)}
    part(icon, tie, GOLD4[2], lambda x, y: GOLD4[0] if y == 6 else GOLD4[3] if y == 8 else GOLD4[1])
    _cork(icon, 14, 18, 2, 5, cols=GOLD4[:3], base=GOLD4[2])
    body = {(x, y) for y in range(9, 30) for x in range(32) if abs(x + 0.5 - 16) <= min(11, 3 + (y - 9) * 1.4) and not (y == 29 and abs(x + 0.5 - 16) > 9)}
    _glass(icon, body, ("f8ffc0", "c8e060", "98b830", "6a8a20", "405814"), 12, 14, 20, 9, 8)
    coin = ell(16, 21, 4.6, 4.6)
    part(icon, coin, GOLD4[2], lambda x, y: GOLD4[0] if lit(x, y, 16, 21, 4.6, 4.6) > 0.5 else GOLD4[1] if lit(x, y, 16, 21, 4.6, 4.6) > -0.2 else GOLD4[3])
    paint(icon, [(16, 19), (16, 20), (16, 21), (16, 22), (16, 23), (15, 20), (17, 22)], GOLD4[3])
    for (x, y) in ((4, 26), (28, 25)):
        blob(icon, GOLD4[2], x, y, 1.6, GOLD4)
    _halo(icon, [(5, 12), (27, 11)], "fff0a0")
    return icon


@item("titans_tonic")
def titans_tonic():
    # A massive iron-banded bottle of dark crimson, gold rivets on its
    # bands and a heavy iron cap.
    icon = Icon()
    cap = {(x, y) for y in range(2, 8) for x in range(11, 22) if not (y == 2 and x in (11, 21))}
    part(icon, cap, IRON4[2], lambda x, y: IRON4[0] if y == 2 else IRON4[1] if x < 16 else IRON4[2] if y < 7 else IRON4[3])
    body = {(x, y) for y in range(8, 30) for x in range(5, 27) if not (y in (8, 29) and x in (5, 26))}
    _glass(icon, body, ("ff9aa0", "c8283c", "961828", "6a0e1c", "400810"), 11, 12, 18, 10, 10)
    for yy in (12, 24):
        band = {(x, y) for y in (yy, yy + 1) for x in range(5, 27)}
        part(icon, band, IRON4[2], lambda x, y: IRON4[1] if y == yy else IRON4[3])
        for x in (8, 16, 24):
            paint(icon, [(x, yy)], GOLD4[1])
    _shine(icon, [(8, 15), (8, 16), (8, 17), (8, 18)])
    return icon


@item("philosophers_draught")
def philosophers_draught():
    # A pale gold draught in a round alchemist's flask, a red stone for a
    # stopper and a ring of old symbols around its belly.
    icon = Icon()
    stone = poly([(16, 0), (19, 3), (16, 6), (13, 3)])
    part(icon, stone, "c02030", lambda x, y: "ffb0b0" if x < 16 and y < 3 else "e04050" if x < 16 else "800c1c")
    body = _flask(16, 20, 10, 9.6, (13, 20), (6, 12))
    liq = _glass(icon, body, ("fffcf0", "f8eec0", "e8d488", "c0a860", "806c38"), 13, 16, 20.4, 8.6, 8.2)
    for k in range(8):
        a = k * math.pi / 4
        p = (round(16 + math.cos(a) * 6), round(20.5 + math.sin(a) * 5.6))
        if p in liq:
            paint(icon, [p, (p[0], p[1] + 1)] if k % 2 else [p, (p[0] + 1, p[1])], "a0803c")
    blob(icon, "c02030", 16, 20.5, 1.6, ("ffd0d0", "e04050", "c02030", "800c1c"))
    _shine(icon, [(10, 13), (9, 14), (9, 15)])
    _halo(icon, [(4, 12), (28, 12)], "fff4c0")
    return icon


@item("elixir_of_life")
def elixir_of_life():
    # A tall teardrop of glowing green-gold life water, a living sprout
    # curling out of its open neck, motes of light rising.
    icon = Icon()
    body = {(x, y) for y in range(30) for x in range(32)
            if (y >= 14 and math.hypot(x + 0.5 - 16, y + 0.5 - 22) < 8) or (8 <= y < 16 and abs(x + 0.5 - 16) <= 1.6 + (y - 8) * 0.75)}
    liq = _glass(icon, body, ("ffffd0", "c8f070", "88d040", "50a030", "2a6820"), 15, 14, 21, 7, 7)
    paint(icon, [(x, y) for (x, y) in liq if math.hypot(x + 0.5 - 16, y + 0.5 - 23) < 3], lambda x, y: "ffffff" if math.hypot(x + 0.5 - 16, y + 0.5 - 23) < 1.4 else "f0ffb0")
    paint(icon, line((16, 7), (16, 4)), "4a9a30")
    leaf(icon, (16, 5), (22, 1), 1.8, vein=False, bend=-0.8)
    leaf(icon, (16, 6), (10, 3), 1.6, vein=False, bend=0.8)
    _halo(icon, [(5, 14), (27, 16), (4, 24), (28, 26), (22, 9)], "f0ffb0")
    _shine(icon, [(11, 19), (10, 20), (10, 21)])
    return icon


@item("ironhide_tonic")
def ironhide_tonic():
    # A riveted iron flask, square-shouldered like a guard's canteen, a
    # slate-grey tonic showing through a slot in its side.
    icon = Icon()
    _cork(icon, 13, 18, 2, 5, cols=IRON4[:3], base=IRON4[2])
    body = {(x, y) for y in range(6, 9) for x in range(13, 19)} | {(x, y) for y in range(9, 29) for x in range(6, 26) if not (y in (9, 28) and x in (6, 25))}
    part(icon, body, IRON4[2], lambda x, y: cyl(IRON4, 6, 25)(x, y) if y < 27 else IRON4[3])
    slot = {(x, y) for y in range(14, 24) for x in range(13, 19)}
    part(icon, slot, "5a6478", lambda x, y: "c8d4e8" if y == 14 else "8a98b0" if x < 16 else "5a6478")
    for (x, y) in ((8, 11), (23, 11), (8, 26), (23, 26), (8, 18), (23, 18)):
        paint(icon, [(x, y)], "eef2f8")
        paint(icon, [(x + 1, y + 1)], IRON4[3])
    paint(icon, [(x, 10) for x in range(7, 25)], IRON4[0])
    return icon


@item("verdant_elixir")
def verdant_elixir():
    # A bright green elixir in a slim bottle wound round with a living
    # vine, its leaves fresh, a flower bud on the stopper.
    icon = Icon()
    blob(icon, "e05a8a", 16, 3, 2.3, ("ffd0e0", "f080a8", "c84070", "8a2048"))
    _cork(icon, 14, 17, 5, 8)
    body = {(x, y) for y in range(9, 30) for x in range(32) if abs(x + 0.5 - 16) <= min(7, 2 + (y - 9) * 1.1) and not (y == 29 and abs(x + 0.5 - 16) > 6)}
    _glass(icon, body, ("e8ffc8", "70e060", "38b040", "228030", "14501e"), 13, 14, 20, 6, 9)
    vine = [(round(16 + math.sin(t * 0.55) * 7.5), 10 + t) for t in range(19)]
    paint(icon, vine, "2e6a20")
    for k, t in enumerate((3, 8, 13, 17)):
        x, y = vine[t]
        side = 1 if math.sin(t * 0.55) > 0 else -1
        leaf(icon, (x, y), (x + side * 5, y - 2), 1.7, vein=False, bend=-side * 0.6)
    _shine(icon, [(12, 15), (11, 17)])
    return icon

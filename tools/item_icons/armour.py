"""Armour and worn gear: helmets, body armour, legs, boots, shields,
rings, belts and bags, each drawn by hand (hand.py): the tone areas are
placed by the drawing, lit from the upper left, with hand-picked four-tone
sets (shine, lit, shade, dark) per material."""
import math

from icon_kit import Icon
from item_icons import item
from hand import H, part, paint, rows, ell, poly, line, lit, blob, cyl, dome, bezier, lr

# shine, lit, shade, dark
PLATE = ("f2f6fc", "c4ccd8", "8e98aa", "5e6678")
CRIM = ("ffa8a4", "e8606a", "b8384a", "7a1e34")
GOLD4 = ("fff0b0", "f6d870", "e0a838", "a86a20")
LEATH = ("dcae78", "b07a4a", "8a5a32", "5e3a20")
DLEATH = ("8a6a58", "6a4c3e", "4c342c", "34221e")
BONE4 = ("fffaf0", "eee4cc", "c8b896", "8e7c60")
BLUE4 = ("9ccaf4", "4a86d0", "2e5ca8", "1e3a78")
VIOL4 = ("c8a8f4", "8a62c8", "5e3e98", "3a2666")
VOID4 = ("9a7ad8", "5e40a0", "422c7c", "2a1a52")
NAVY4 = ("6a8ab8", "3e5a8a", "2c4268", "1e2c48")
CANVAS = ("b4c488", "7e9050", "5e6e3a", "404c28")
TAN4 = ("f6e4b8", "dcc090", "b49a68", "7e6844")
ROPE4 = ("f4e0b0", "d8b880", "aa8a52", "76592e")
REDCLOTH = ("ff9a88", "d84a46", "a8303a", "6e1c2a")
FUR4 = ("ffffff", "eceef4", "c4c4d4", "9694ae")
WOOL4 = ("aca4c0", "877ca0", "645a7e", "463e5c")
WOOD4 = ("dcaa70", "b8864e", "8e6036", "5e3c20")
SILV4 = ("ffffff", "dce2ec", "a8b0c0", "6e768a")
RUBY4 = ("ffd0d4", "ff5a6a", "d02840", "8a1430")
SAPPH4 = ("e0f4ff", "6ab8f8", "2e74d8", "1a3c8e")


def _tone4(cols, v, hi=0.62, mid=0.08, lo=-0.5):
    return cols[0] if v > hi else cols[1] if v > mid else cols[2] if v > lo else cols[3]


def _gem(icon, cx, cy, cols, w=4, h=4):
    """A small cut stone, w by h, its upper-left facet lit, a white glint,
    its lower-right facets dark."""
    pix = {(x, y) for y in range(cy, cy + h) for x in range(cx, cx + w)
           if not ((x in (cx, cx + w - 1)) and (y in (cy, cy + h - 1)) and w > 2 and h > 2)}

    def tone(x, y):
        i, j = x - cx, y - cy
        if i + j <= 1:
            return cols[1]
        if i >= w - 1 or j >= h - 1:
            return cols[3]
        return cols[2]
    part(icon, pix, cols[2], tone)
    icon.colour[(cx + 1, cy + 1) if w > 2 else (cx, cy)] = H(cols[0])
    return pix


def _heart(icon, x0, y0, cols, base):
    spec = {0: ".XX.XX.", 1: "XXXXXXX", 2: "XXXXXXX", 3: ".XXXXX.", 4: "..XXX..", 5: "...X..."}
    pix = {(x0 + i, y0 + j) for j, s in spec.items() for i, c in enumerate(s) if c == "X"}

    def tone(x, y):
        i, j = x - x0, y - y0
        if (i, j) in ((1, 0), (1, 1), (2, 1)):
            return cols[0]
        if i + j <= 4:
            return cols[1]
        return cols[3] if i + j >= 8 or j >= 4 else cols[2]
    return part(icon, pix, base, tone)


def _rivets(icon, pts, hi="f2f6fc", lo="5e6678"):
    for (x, y) in pts:
        if (x, y) in icon.colour:
            icon.colour[(x, y)] = H(hi)
        if (x + 1, y + 1) in icon.colour:
            icon.colour[(x + 1, y + 1)] = H(lo)


# ----------------------------------------------------------------- helmets

@item("helmet")
def helmet():
    # A round iron sallet with a cheek guard each side, a dark eye slit, a
    # riveted brow band and a raised ridge over the crown.
    icon = Icon()
    leg = {"W": "f2f6fc", "L": "c4ccd8", "M": "8e98aa", "D": "5e6678", "B": "6e7486", "b": "9aa2b2", "k": "2e2c3c", "r": "f2f6fc"}
    spec = {
        2: (12, "LLLLLLMM"),
        3: (10, "LLWWLLLLMMMM"),
        4: (9, "LWWWLLLLLMMMMM"),
        5: (8, "LWWLLLLLLLMMMMMD"),
        6: (7, "LWWLLLLLLLLMMMMMDD"),
        7: (7, "LWLLLLLLLLLMMMMMDD"),
        8: (6, "LWWLLLLLLLLLMMMMMMDD"),
        9: (6, "LWLLLLLLLLLLMMMMMMDD"),
        10: (6, "LLLLLLLLLLLLMMMMMMDD"),
        11: (6, "bbbbbbbbbbbbbbbbbbbB"),
        12: (6, "brbbbbrbbbbbbrbbbbrB"),
        13: (6, "BBBBBBBBBBBBBBBBBBBB"),
        14: (6, "LLkkkkkkkkkkkkkkkkDD"),
        15: (6, "LLkkkkkkkkkkkkkkkkDD"),
        16: (6, "LWLLLLLLLLLLMMMMMMDD"),
        17: (6, "LWLLLLLLLLLLMMMMMMDD"),
        18: (6, "LWLLLLLLLLLMMMMMMMDD"),
        19: (6, "LLLLLLkkkkkkkkMMMMDD"),
        20: (6, "LWLLLM........MMMMDD"),
        21: (6, "LWLLMM........MMMMDD"),
        22: (6, "LLLLMM........MMMMDD"),
        23: (6, "LLLMMM........MMMDDD"),
        24: (7, "LLMMM.........MMMDD"),
        25: (7, "LMMMD.........MMDDD"),
        26: (8, "MMDD..........MDD"),
    }
    rows(icon, "8e96a4", spec, leg)
    icon.dots([(8, 22), (10, 22), (9, 24), (22, 22), (24, 22), (23, 24)], H("2e2c3c"))
    return icon


@item("leather_cap")
def leather_cap():
    # A soft leather cap of four sewn panels, a rolled brim, ear flaps
    # laced under the chin.
    icon = Icon()
    for x0 in (6, 22):
        flap = {(x, y) for y in range(18, 26) for x in range(x0, x0 + 5) if not (y == 25 and x in (x0, x0 + 4))}
        part(icon, flap, LEATH[2], lambda x, y, x0=x0: LEATH[3] if (x == x0 + 4 or y == 25) else LEATH[1] if x0 == 6 else LEATH[2])
    lace = set(line((8, 26), (15, 29))) | set(line((24, 26), (17, 29)))
    part(icon, lace, "c8b088", lambda x, y: "efe0bc" if x < 16 else "c8b088")
    knot = {(15, 28), (16, 28), (15, 29), (16, 29)}
    part(icon, knot, "c8b088", {(15, 28): "f6ead0", (16, 28): "d8c49c", (15, 29): "d8c49c", (16, 29): "a8905e"})
    cap = {(x, y) for (x, y) in ell(16, 18, 11, 12.5) if y <= 17}
    part(icon, cap, LEATH[2], dome(LEATH, 13, 13, 11, 10, hi=0.7, mid=0.1, lo=-0.55))
    for (x, y) in cap:
        half = 11 * math.sqrt(max(0.0, 1 - ((y - 18) / 12.5) ** 2))
        for k in (-0.5, 0.0, 0.5):
            if round(16 + k * half - (0.5 if k == 0 else 0)) == x and y > 6:
                icon.colour[(x, y)] = H(LEATH[3] if x >= 16 else "7a4c2a")
                if (x - 1, y) in cap and y % 2 == 0:
                    icon.colour[(x - 1, y)] = H("e8c290")
    blob(icon, LEATH[2], 15.5, 6, 1.6, LEATH)
    brim = {(x, y) for y in range(17, 20) for x in range(4, 29) if not (y == 19 and x in (4, 28))}
    part(icon, brim, LEATH[2], lambda x, y: (LEATH[0] if x < 14 else LEATH[1]) if y == 17 else LEATH[2] if y == 18 else LEATH[3])
    return icon


def _horn(icon, p0, p1, p2, r0, cols):
    pts = bezier(p0, p1, p2, 60)
    pix = {}
    n = len(pts)
    for i, (cx, cy) in enumerate(pts):
        r = r0 * (1 - i / n) + 0.45
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r and (x, y) not in pix:
                    v = lit(x, y, cx, cy, r, r)
                    pix[(x, y)] = cols[0] if i > n * 0.8 else _tone4(cols, v, 0.55, 0.0, -0.45)
    part(icon, set(pix), cols[2], pix)


@item("heartsworn_helm")
def heartsworn_helm():
    # The Heartsworn great helm: crimson plate, a cross-shaped visor glowing
    # red inside, gold trim, two swept horns of pale bone.
    icon = Icon()
    _horn(icon, (9, 13), (2, 13), (3, 3), 2.2, BONE4)
    _horn(icon, (22, 13), (29, 13), (28, 3), 2.2, BONE4)
    helm = ell(15.5, 14, 8, 7.5) | {(x, y) for y in range(13, 28) for x in range(8, 24)}
    helm = {(x, y) for (x, y) in helm if y >= 6}
    part(icon, helm, CRIM[2], cyl(CRIM, 8, 23))
    trim = {(x, y) for (x, y) in helm if y >= 25} | {(x, y) for y in range(6, 13) for x in (15, 16) if (x, y) in helm}
    part(icon, trim, GOLD4[2], lambda x, y: (GOLD4[0] if x < 13 else GOLD4[1] if x < 19 else GOLD4[2]) if y == 25
         else GOLD4[3] if y == 27 else GOLD4[2] if y == 26 else GOLD4[1] if x == 15 else GOLD4[3])
    cross = {(x, y) for y in (15, 16) for x in range(10, 22)} | {(x, y) for x in (15, 16) for y in range(13, 23)}

    def glow(x, y):
        d = math.hypot(x - 15.5, y - 15.5)
        return "fff0b0" if d < 1.2 else "ffa050" if d < 3 else "f04a3a" if d < 5 else "a01830"
    part(icon, cross, "a01830", glow)
    return icon


@item("ember_crown")
def ember_crown():
    # A crown of gold flames: five points shaped like tongues of fire, red
    # and blue stones in the band, embers floating off the tips.
    icon = Icon()
    flames = {}
    for cx, top, bend in ((6, 11, -1), (11, 7, 1), (16, 3, -1), (21, 7, 1), (26, 11, -1)):
        for y in range(top, 20):
            k = (y - top) / (20 - top)
            half = 0.6 + 2.2 * k ** 0.7
            off = bend * 1.1 * math.sin(k * math.pi) * (1 - k)
            for x in range(int(cx - 4), int(cx + 5)):
                d = x - (cx + off)
                if -half <= d <= half:
                    f = (d + half) / (2 * half)
                    c = GOLD4[0] if k < 0.18 else GOLD4[1] if f < 0.45 else GOLD4[2] if f < 0.85 else GOLD4[3]
                    flames[(x, y)] = c
    part(icon, set(flames), GOLD4[2], flames)
    for (x, y), c in flames.items():
        if c == GOLD4[1] and (x - 1, y) in flames and (x + 1, y) in flames and 0 < (x + y) % 6 < 2:
            icon.colour[(x, y)] = H("ffb050")
    band = {(x, y) for y in range(19, 27) for x in range(4, 28)}
    tone = cyl(GOLD4, 4, 27)
    part(icon, band, GOLD4[2], lambda x, y: GOLD4[0] if y == 19 and x < 20 else GOLD4[1] if y == 19 else GOLD4[3] if y == 26 else tone(x, y))
    _gem(icon, 14, 21, RUBY4)
    _gem(icon, 8, 22, SAPPH4, 3, 3)
    _gem(icon, 21, 22, SAPPH4, 3, 3)
    icon.dots([(11, 3), (20, 1), (6, 7), (25, 5)], H("ffb050"))
    icon.dots([(13, 1), (23, 3)], H("ff7040"))
    return icon


# --------------------------------------------------------------- body armour

def _breastplate(icon, cols, base, lames=3, trim=None):
    """A front breastplate: a ridge down the middle catching the light,
    the left plane lit, the right in shade, rounded pauldrons over the
    shoulders and a skirt of lames below the waist."""
    torso = poly([(9, 6), (12, 6), (14, 9), (17, 9), (19, 6), (22, 6), (24, 9), (24, 21), (16, 23), (7, 21), (7, 9)])

    def tone(x, y):
        if y >= 20:
            return cols[2] if x < 16 else cols[3]
        if x == 15:
            return cols[0]
        if x == 16:
            return cols[2]
        if x < 15:
            return cols[0] if (x in (10, 11) and 10 <= y <= 15) else cols[1]
        return cols[3] if x >= 23 else cols[2]
    part(icon, torso, base, tone)
    for k in range(lames):
        y0 = 22 + 2 * k
        band = {(x, y) for y in (y0, y0 + 1) for x in range(8 - k, 24 + k)}
        part(icon, band, base, lambda x, y, y0=y0: (cols[0] if x < 14 else cols[1]) if y == y0 else (cols[2] if x < 20 else cols[3]))
    for cx in (7, 24):
        pad = ell(cx, 10, 5.2, 4.4)
        part(icon, pad, base, dome(cols, cx - 1.5, 8.5, 5, 4.4, hi=0.75, mid=0.15, lo=-0.55))
        for x in range(cx - 4, cx + 5):
            if (x, 12) in pad:
                icon.colour[(x, 12)] = H(cols[3] if x > cx else cols[2])
    if trim:
        neck = {(x, y) for (x, y) in torso if (x, y - 1) not in torso and 6 <= y <= 9 and 10 <= x <= 21}
        neck |= {(x, y + 1) for (x, y) in neck}
        paint(icon, neck, lambda x, y: trim[1] if x < 16 else trim[2])
        hem = {(x, 22 + 2 * lames - 1) for x in range(9 - lames, 23 + lames)}
        paint(icon, hem, lambda x, y: trim[1] if x < 14 else trim[2])
    return torso


@item("chestplate")
def chestplate():
    # An iron breastplate: a ridged chest, round pauldrons, a skirt of
    # three lames below the waist, rivets.
    icon = Icon()
    _breastplate(icon, PLATE, "8e96a4")
    _rivets(icon, [(9, 18), (21, 18), (6, 9), (23, 9)])
    return icon


@item("heartsworn_cuirass")
def heartsworn_cuirass():
    # A crimson breastplate: a raised ridge down the middle, rounded
    # pauldrons, gold trim at the neck and hem, two lames at the waist,
    # and a glowing heart set in the breast.
    icon = Icon()
    _breastplate(icon, CRIM, CRIM[2], lames=2, trim=GOLD4)
    _heart(icon, 12, 12, ("fff0f0", "ff6a7a", "e03048", "9a1830"), "e03048")
    icon.dots([(11, 10), (20, 11)], H("ffd0d4"))
    return icon


@item("leather_vest")
def leather_vest():
    # A laced leather jerkin: a V neck showing a linen shirt, crossed laces
    # down the front, stitched seams, a belt at the waist.
    icon = Icon()
    shirt = poly([(12, 3), (20, 3), (16, 13)])
    part(icon, shirt, "d8ccb4", lambda x, y: "f4ece0" if x < 16 else "d8ccb4")
    vest = poly([(7, 3), (12, 3), (16, 11), (20, 3), (25, 3), (26, 8), (26, 28), (6, 28), (6, 8)])
    vest -= poly([(13, 3), (19, 3), (16, 10)])
    part(icon, vest, LEATH[2], cyl(LEATH, 6, 26))
    for y in range(11, 21):
        icon.colour[(16, y)] = H(LEATH[3])
        if y % 2 == 0:
            for x in (15, 16, 17):
                icon.colour[(x, y)] = H("f0dcae" if x < 17 else "c8b088")
    for (x, y) in vest:
        if x in (9, 23) and 8 <= y <= 27 and y % 2:
            icon.colour[(x, y)] = H("e0b888" if x == 9 else "a87a4a")
        if y == 27:
            icon.colour[(x, y)] = H(LEATH[3])
    belt = {(x, y) for y in range(21, 24) for x in range(6, 27)}
    part(icon, belt, DLEATH[2], lambda x, y: DLEATH[1] if y == 21 else DLEATH[2] if y == 22 else DLEATH[3])
    buckle = {(x, y) for y in range(20, 25) for x in range(14, 19)} - {(15, 22), (16, 22), (17, 22)}
    part(icon, buckle, GOLD4[2], lambda x, y: GOLD4[0] if (x == 14 or y == 20) else GOLD4[3] if (x == 18 or y == 24) else GOLD4[1])
    return icon


@item("fur_cloak")
def fur_cloak():
    # A grey-violet woollen cloak laid out flat: it flares from the
    # shoulders to a wide hem in deep folds, a thick white fur mantle
    # round the shoulders, a gold clasp at the throat.
    icon = Icon()
    body = poly([(10, 8), (22, 8), (28, 27), (4, 27)])
    body |= {(x, y) for x in range(4, 29) for y in range(27, 31) if y <= 28 + 1.6 * math.sin((x - 4) * 0.9)}

    def tone(x, y):
        a = (x - 16) / max(y - 1, 1) * 9
        ph = math.cos(a)
        v = ph - (x - 16) * 0.035
        if (x, y + 1) not in body:
            return WOOL4[3] if ph < 0.3 else WOOL4[2]
        return WOOL4[0] if v > 0.8 else WOOL4[1] if v > 0.05 else WOOL4[2] if v > -0.7 else WOOL4[3]
    part(icon, body, WOOL4[2], tone)
    lumps = [(7, 9), (10, 8), (13, 9), (16, 8), (19, 9), (22, 8), (25, 9), (9, 11), (16, 11), (23, 11)]
    fur = {}
    for y in range(4, 15):
        for x in range(3, 30):
            best = min(lumps, key=lambda c: (x - c[0]) ** 2 + (y - c[1]) ** 2)
            if (x - best[0]) ** 2 + (y - best[1]) ** 2 <= 7.3:
                v = lit(x, y, best[0], best[1], 2.6, 2.6) - (x - 16) * 0.03
                fur[(x, y)] = _tone4(FUR4, v, 0.6, -0.1, -0.6)
    part(icon, set(fur), FUR4[2], fur)
    blob(icon, GOLD4[2], 16, 12, 1.8, GOLD4)
    return icon


# ------------------------------------------------------------------- legs

def _leg(icon, xa, xb, y0, y1, cols, base, taper=1):
    """One upright leg plate from row y0 to y1, xa..xb at the top, `taper`
    pixels narrower each side at the bottom."""
    pix = set()
    for y in range(y0, y1 + 1):
        k = round(taper * (y - y0) / max(y1 - y0, 1))
        pix |= {(x, y) for x in range(xa + k, xb - k + 1)}
    part(icon, pix, base, cyl(cols, xa, xb))
    return pix


def _knee(icon, cx, cy, cols, base, wing=True):
    cop = ell(cx, cy, 3.2, 2.8)
    part(icon, cop, base, dome(cols, cx - 1, cy - 1, 3, 2.8, hi=0.7, mid=0.1, lo=-0.5))
    if wing:
        for side in (-1, 1):
            w = {(cx + side * 3 + side * i, cy + j) for i in range(2) for j in range(-1 + i, 2 - i)}
            part(icon, w, base, lambda x, y: cols[1] if side < 0 else cols[3])


@item("greaves")
def greaves():
    # Iron leg armour: a mail skirt at the hips, plated thighs, domed knee
    # cops with a wing each side, plated shins.
    icon = Icon()
    for xa in (5, 18):
        _leg(icon, xa, xa + 8, 8, 15, PLATE, "8e96a4", 0)
        _leg(icon, xa + 1, xa + 7, 17, 29, PLATE, "8e96a4", 1)
        _knee(icon, xa + 4, 16, PLATE, "8e96a4")
    mail = {(x, y) for y in range(3, 9) for x in range(4, 28) if not (y == 8 and x % 3 == 0)}
    part(icon, mail, "8e96a4", lambda x, y: ("dce2ec" if x < 16 else "a8b0c0") if (x + y) % 2 == 0 and y < 7 else
         ("8e98aa" if x < 20 else "5e6678") if (x + y) % 2 == 0 else ("6e768a" if x < 20 else "4a5064"))
    paint(icon, {(x, 3) for x in range(4, 28)}, lambda x, y: "c4ccd8" if x < 18 else "8e98aa")
    return icon


@item("leather_leggings")
def leather_leggings():
    # Brown leather trousers, a tied drawstring, patched knees, stitched
    # side seams.
    icon = Icon()
    for xa, xb in ((6, 15), (18, 26)):
        pix = {(x, y) for y in range(5, 30) for x in range(xa + (1 if y > 20 and xa == 6 else 0), xb - (1 if y > 20 and xb == 26 else 0) + 1)}
        part(icon, pix, LEATH[2], cyl(LEATH, xa, xb))
        for (x, y) in pix:
            if x == (xa + 1 if xa == 6 else xb - 1) and y % 2 and y > 6:
                icon.colour[(x, y)] = H("e0b888" if xa == 6 else "a87a4a")
            if y == 29:
                icon.colour[(x, y)] = H(LEATH[3])
        px0 = xa + 2
        patch = {(x, y) for y in range(17, 22) for x in range(px0, px0 + 6)}
        part(icon, patch, "a88458", lambda x, y, px0=px0: ("e8cc9c" if x < px0 + 3 else "c8a878") if y > 17 else "f4dcb0")
        paint(icon, [(x, y) for (x, y) in patch if (x in (px0, px0 + 5) or y in (17, 21)) and (x + y) % 2 == 0], "7a5434")
    hip = {(x, y) for y in range(5, 13) for x in range(6, 27)}
    part(icon, hip, LEATH[2], cyl(LEATH, 6, 26))
    band = {(x, y) for y in range(3, 6) for x in range(6, 27)}
    part(icon, band, LEATH[2], lambda x, y: (LEATH[0] if x < 16 else LEATH[1]) if y == 3 else LEATH[2] if y == 4 else LEATH[3])
    cord = set(line((16, 5), (14, 10))) | set(line((17, 5), (19, 9))) | {(16, 5), (17, 5), (16, 4), (17, 4)}
    part(icon, cord, "c8b088", lambda x, y: "f4e8cc" if x <= 16 else "c8b088")
    return icon


@item("heartsworn_greaves")
def heartsworn_greaves():
    # Crimson plate legs with gold-edged knee cops shaped like hearts, a
    # red glow at each knee joint.
    icon = Icon()
    for xa in (5, 18):
        _leg(icon, xa, xa + 8, 3, 16, CRIM, CRIM[2], 0)
        _leg(icon, xa + 1, xa + 7, 17, 29, CRIM, CRIM[2], 1)
        paint(icon, {(x, 3) for x in range(xa, xa + 9)}, lambda x, y: GOLD4[1] if x < xa + 5 else GOLD4[2])
        paint(icon, {(x, 29) for x in range(xa + 1, xa + 8)}, GOLD4[3])
        paint(icon, {(x, 17) for x in range(xa + 1, xa + 8)}, CRIM[3])
        _heart(icon, xa + 1, 12, GOLD4, GOLD4[2])
        paint(icon, {(xa + 4, 14), (xa + 5, 14)}, "ff7a50")
        paint(icon, {(xa + 4, 15)}, "c02838")
        icon.dots([(xa, 19), (xa + 8, 19)], H("ff7040"))
    return icon


def spec_h():
    # a heart one pixel larger than _heart's, drawn behind it as its gold edge
    return [".GG.GG.", "GGGGGGG", "GGGGGGG", ".GGGGG.", "..GGG..", "...G..."]


# ------------------------------------------------------------------ boots

def _boot(icon, x0, cols, base, top=4, sole=("5e4438", "34221e")):
    """A boot seen from the side, toe to the right: a shaft from `top`,
    the foot from row 19, a sole under it."""
    shape = poly([(x0, top), (x0 + 7, top), (x0 + 7, 18), (x0 + 10, 21), (x0 + 11, 24), (x0 + 11, 26), (x0, 26)])
    tone = cyl(cols, x0, x0 + 11)

    def t(x, y):
        if y >= 19 and x > x0 + 6:
            return cols[1] if (x, y - 1) not in shape else cols[2] if y < 25 else cols[3]
        if y >= 25:
            return cols[3]
        return cyl(cols, x0, x0 + 7)(x, y)
    part(icon, shape, base, t)
    so = {(x, y) for y in (27, 28) for x in range(x0, x0 + 12) if not (y == 28 and x == x0 + 11)}
    part(icon, so, sole[0], lambda x, y: sole[0] if y == 27 else sole[1])
    return shape


@item("boots")
def boots():
    # A pair of iron sabatons: plated shins, overlapping lames over the
    # foot, a pointed toe.
    icon = Icon()
    for x0 in (3, 17):
        shape = _boot(icon, x0, PLATE, "8e96a4", top=3, sole=("6e768a", "4a5064"))
        for y in (7, 19, 21, 23):
            paint(icon, {(x, y) for x in range(x0, x0 + 12) if (x, y) in shape}, lambda x, y: PLATE[3] if x > x0 + 6 else PLATE[2])
            paint(icon, {(x, y + 1) for x in range(x0, x0 + 12) if (x, y + 1) in shape and y + 1 < 25}, lambda x, y: PLATE[0] if x < x0 + 4 else PLATE[1])
    return icon


@item("leather_boots")
def leather_boots():
    # Soft brown boots with turned-down cuffs and laces.
    icon = Icon()
    for x0 in (3, 17):
        shape = _boot(icon, x0, LEATH, LEATH[2], top=7)
        cuff = {(x, y) for y in range(4, 9) for x in range(x0 - 1, x0 + 9)}
        part(icon, cuff, "b48a5a", lambda x, y: ("f0d0a0" if x < x0 + 3 else "d8b07a") if y < 7 else ("c0945e" if x < x0 + 5 else "8e6a40"))
        paint(icon, {(x, 8) for x in range(x0 - 1, x0 + 9)}, "6e4a2a")
        for y in range(10, 20, 2):
            paint(icon, {(x0 + 5, y), (x0 + 6, y + 1)}, "f0dcae")
            paint(icon, {(x0 + 6, y), (x0 + 5, y + 1)}, "8a5a32")
    return icon


@item("heartsworn_sabatons")
def heartsworn_sabatons():
    # Crimson plated boots with gold toecaps and spurs.
    icon = Icon()
    for x0 in (4, 18):
        spur = {(x0 - 1, 22), (x0 - 2, 22), (x0 - 3, 21), (x0 - 3, 23), (x0 - 3, 22)}
        part(icon, spur, GOLD4[2], lambda x, y: GOLD4[0] if y < 22 else GOLD4[1] if y == 22 else GOLD4[3])
        shape = _boot(icon, x0, CRIM, CRIM[2], top=3, sole=("6e3a22", "4a2416"))
        for y in (8, 13):
            paint(icon, {(x, y) for x in range(x0, x0 + 8) if (x, y) in shape}, lambda x, y: CRIM[3])
        cap = {(x, y) for (x, y) in shape if x >= x0 + 8 and y >= 20}
        part(icon, cap, GOLD4[2], lambda x, y: GOLD4[0] if (x, y - 1) not in shape else GOLD4[1] if y < 23 else GOLD4[2] if y < 25 else GOLD4[3])
        paint(icon, {(x0 + 1, 3), (x0 + 2, 3), (x0 + 3, 3)}, GOLD4[1])
        paint(icon, {(x0 + 4, 3), (x0 + 5, 3), (x0 + 6, 3), (x0 + 7, 3)}, GOLD4[2])
    return icon


@item("voidwalker")
def voidwalker():
    # Boots of the void: deep violet cloth wound tight up the shin, a
    # pale-violet cuff, the soles drifting off as violet smoke, small stars
    # caught in the cloth.
    icon = Icon()
    for x0 in (3, 17):
        shape = poly([(x0, 5), (x0 + 7, 5), (x0 + 7, 17), (x0 + 10, 20), (x0 + 11, 23), (x0, 23)])
        tone = cyl(VOID4, x0, x0 + 7, shine=False)

        def t(x, y, x0=x0, tone=tone):
            if (y + (x - x0) // 2) % 3 == 0 and y < 19:
                return VOID4[3] if x > x0 + 3 else VOID4[2]
            if y >= 18 and x > x0 + 6:
                return VOID4[1] if (x, y - 1) not in shape else VOID4[2]
            return tone(x, y)
        part(icon, shape, VOID4[2], t)
        cuff = {(x, y) for y in range(3, 6) for x in range(x0 - 1, x0 + 9)}
        part(icon, cuff, "b8a0e8", lambda x, y: ("f0e4ff" if x < x0 + 4 else "d0bcf4") if y == 3 else "b8a0e8" if y == 4 else "8a70c0")
        smoke = {}
        for i, (dx, dy) in enumerate(((0, 24), (1, 24), (2, 25), (3, 24), (4, 24), (5, 25), (6, 24), (7, 24), (8, 24), (9, 25),
                                      (10, 24), (1, 26), (2, 27), (5, 26), (6, 27), (7, 28), (9, 26), (10, 27), (3, 28), (4, 29), (8, 30))):
            smoke[(x0 + dx, dy)] = "c0a8f0" if dy >= 27 else "8a6ac8" if dy >= 26 else "6a4ca8"
        part(icon, set(smoke), "6a4ca8", smoke)
        icon.dots([(x0 + 2, 10), (x0 + 5, 16)], H("fff4c0"))
    return icon


# ----------------------------------------------------------------- shields

@item("shield")
def shield():
    # A heater shield: an iron rim, a blue field with a gold chevron, a
    # boss in the middle, rivets on the rim.
    icon = Icon()
    outer = poly([(5, 3), (26, 3), (26, 14), (24, 20), (21, 25), (16, 29), (15, 29), (10, 25), (7, 20), (5, 14)])
    inner = poly([(7, 5), (24, 5), (24, 14), (22, 19), (19, 24), (16, 26), (15, 26), (12, 24), (9, 19), (7, 14)])
    rim = outer - inner
    part(icon, rim, "8e96a4", lambda x, y: PLATE[1] if (x < 16 and y < 20) or y < 5 and x < 20 else PLATE[2] if x < 22 or y < 5 else PLATE[3])
    paint(icon, {(x, y) for (x, y) in rim if y == 3 and x < 18}, PLATE[0])
    part(icon, inner, BLUE4[2], dome(BLUE4, 12, 10, 14, 16, hi=0.75, mid=0.12, lo=-0.55))
    chev = {(x, y) for (x, y) in inner if 0 <= y - (14 + 0.95 * abs(x - 15.5)) < 3}
    part(icon, chev, GOLD4[2], lambda x, y: GOLD4[0] if y - (14 + 0.95 * abs(x - 15.5)) < 1 and x < 16
         else GOLD4[1] if y - (14 + 0.95 * abs(x - 15.5)) < 1 else GOLD4[2] if x < 16 else GOLD4[3])
    blob(icon, "8e96a4", 15.5, 10.5, 2.7, PLATE)
    _rivets(icon, [(8, 4), (15, 4), (22, 4), (5, 9), (25, 9), (8, 20), (22, 20)])
    return icon


@item("wooden_buckler")
def wooden_buckler():
    # A small round buckler of oak planks bound in a dark iron rim, a
    # steel boss in the middle, rivets round the rim.
    icon = Icon()
    disc = ell(15.5, 15.5, 13.2, 13.2)
    face = ell(15.5, 15.5, 11, 11)
    rim = disc - face
    part(icon, rim, "5a5e6c", lambda x, y: "8e96a4" if lit(x, y, 15.5, 15.5, 13, 13) > 0.3 else "6e7486" if lit(x, y, 15.5, 15.5, 13, 13) > -0.4 else "4a4e5c")
    shade = dome(WOOD4, 12, 12, 12, 12, hi=0.85, mid=0.15, lo=-0.5)

    def plank(x, y):
        if (x - 3) % 5 == 0:
            return "5e3c20"
        if (x - 3) % 5 == 1:
            return WOOD4[0] if shade(x, y) != WOOD4[3] else WOOD4[2]
        return shade(x, y)
    part(icon, face, WOOD4[2], plank)
    blob(icon, "8e96a4", 15.5, 15.5, 3.4, PLATE)
    _rivets(icon, [(15, 3), (4, 15), (26, 15), (15, 27), (7, 7), (23, 7), (7, 23), (23, 23)], "dce2ec", "34363e")
    return icon


# ---------------------------------------------------------------- jewellery

def _band(icon, cx, cy, rx, ry, w, cols, base):
    outer = ell(cx, cy, rx, ry)
    hole = ell(cx, cy + 0.6, rx - w, ry - w)
    band = outer - hole

    def tone(x, y):
        inside = any((x + dx, y + dy) in hole for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if inside:
            return cols[3] if y < cy else cols[1]
        return _tone4(cols, lit(x, y, cx, cy, rx, ry), 0.65, 0.1, -0.5)
    part(icon, band, base, tone)
    return band


@item("ring")
def ring():
    # A plain gold band set with a cut ruby in four claws.
    icon = Icon()
    _band(icon, 15.5, 20.5, 10, 8.5, 3.5, GOLD4, GOLD4[2])
    cup = {(x, y) for y in (11, 12, 13) for x in range(13 - (y - 11) // 2 + 0, 19 + (y - 11) // 2)}
    part(icon, cup, GOLD4[2], lambda x, y: GOLD4[1] if x < 16 else GOLD4[2] if x < 18 else GOLD4[3])
    _gem(icon, 13, 6, RUBY4, 6, 6)
    for p, c in (((12, 6), GOLD4[0]), ((19, 6), GOLD4[1]), ((12, 11), GOLD4[1]), ((19, 11), GOLD4[3])):
        part(icon, {p}, GOLD4[2], c)
    return icon


@item("phoenix_ring")
def phoenix_ring():
    # A ring whose band is two gold wings meeting at a fire opal, flames
    # rising off it.
    icon = Icon()
    _band(icon, 15.5, 21.5, 10, 8, 3.2, GOLD4, GOLD4[2])
    for side in (-1, 1):
        wing = {}
        for i in range(10):
            x = 15.5 + side * (2 + i)
            ytop = 12 - i * 0.55 - (0.8 if i > 6 else 0)
            ybot = 15 - i * 0.25 + (1 if i % 3 == 2 else 0)
            for y in range(int(ytop), int(ybot) + 1):
                xi = int(round(x - 0.5 * side))
                f = (y - ytop) / max(ybot - ytop, 1)
                wing[(xi, y)] = GOLD4[0] if f < 0.25 and side < 0 else GOLD4[1] if f < 0.45 else GOLD4[2] if f < 0.8 else GOLD4[3]
        part(icon, set(wing), GOLD4[2], wing)
    fire = {(15, 4): "fff0b0", (16, 3): "fff0b0", (15, 5): "ffd060", (16, 5): "ffd060", (16, 4): "ffd060", (14, 6): "ffa040",
            (15, 6): "ffd060", (16, 6): "ffa040", (17, 6): "ff7040", (14, 7): "ff7040", (17, 7): "e04a30", (13, 5): "ffa040", (18, 4): "ff7040"}
    part(icon, set(fire), "ff7040", fire)
    blob(icon, "e05a20", 15.5, 10, 2.8, ("fff4d0", "ffb050", "f06a28", "a02a18"))
    icon.dots([(14, 9)], H("80f0d0"))
    return icon


@item("red_eclipse")
def red_eclipse():
    # A blackened silver band holding a blood-red moon, a dark crescent of
    # eclipse eating into it and a red glow bleeding off its rim.
    icon = Icon()
    band = ("d8c8dc", "9a8aa8", "6a5a7c", "443652")
    _band(icon, 15.5, 21.5, 10, 8, 3.2, band, band[2])
    claws = {(11, 13): band[0], (12, 14): band[1], (20, 13): band[1], (19, 14): band[2]}
    part(icon, set(claws), band[2], claws)
    moon = ell(15.5, 9, 5.6, 5.6)
    shadow = ell(18.2, 7.6, 4.4, 4.4)

    def tone(x, y):
        if (x, y) in shadow:
            return "4a1424"
        v = lit(x, y, 15.5, 9, 5.6, 5.6)
        return "ff8a84" if v > 0.55 else "e03a46" if v > -0.1 else "a81e34"
    part(icon, moon, "e03a46", tone)
    icon.dots([(12, 7)], H("ffd8d0"))
    for (x, y) in [(9, 6), (9, 11), (12, 2), (21, 13), (8, 9)]:
        if (x, y) not in icon.colour:
            icon.put(x, y, H("ff5a5a"), part=False)
            icon.no_outline.add((x, y))
    return icon


@item("necklace")
def necklace():
    # A fine gold chain of links hanging to a sapphire drop in a gold
    # setting.
    icon = Icon()
    chain = {}
    for i, (x, y) in enumerate(bezier((3, 2), (15.5, 33), (28, 2), 80)):
        p = (round(x), round(y))
        if p not in chain and y < 20:
            k = len(chain) % 3
            chain[p] = GOLD4[0] if k == 0 else GOLD4[1] if k == 1 else GOLD4[3]
    part(icon, set(chain), GOLD4[2], chain)
    bail = {(15, 18), (16, 18), (14, 19), (15, 19), (16, 19), (17, 19), (14, 20), (17, 20)}
    part(icon, bail, GOLD4[2], lambda x, y: GOLD4[0] if (x < 16 and y < 20) else GOLD4[2] if x < 17 else GOLD4[3])
    drop = {(x, y) for y in range(20, 30) for x in range(10, 22)
            if (y < 25 and abs(x - 15.5) <= (y - 19) * 0.75) or (y >= 25 and (x - 15.5) ** 2 + (y - 25) ** 2 <= 13.5)}

    def tone(x, y):
        if x < 15.5:
            return SAPPH4[1] if y < 25 or x < 14 else SAPPH4[2]
        return SAPPH4[2] if y < 26 else SAPPH4[3]
    part(icon, drop, SAPPH4[2], tone)
    paint(icon, {(14, 23), (13, 25), (13, 26)}, SAPPH4[0])
    paint(icon, {(17, 27), (16, 28), (18, 26)}, SAPPH4[3])
    icon.sparkle(22, 22)
    return icon


# ------------------------------------------------------------------ belts

@item("leather_belt")
def leather_belt():
    # A coiled leather belt: a broad stitched strap, a square brass buckle
    # with its tongue through a hole.
    icon = Icon()
    outer = ell(15.5, 14.5, 13.5, 10.5)
    hole = ell(15.5, 14.5, 9, 6)
    strap = outer - hole

    def tone(x, y):
        r = math.hypot((x - 15.5) / 13.5, (y - 14.5) / 10.5)
        if 0.83 < r < 0.9 and (x + y) % 2 == 0:
            return "e0b888" if y < 15 else "a87a4a"
        if any((x + dx, y + dy) in hole for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))):
            return LEATH[3] if y < 14.5 else LEATH[1]
        return _tone4(LEATH, lit(x, y, 15.5, 14.5, 13.5, 10.5), 0.7, 0.05, -0.55)
    part(icon, strap, LEATH[2], tone)
    tail = {(x, y) for y in range(21, 25) for x in range(17, 30) if not (x == 29 and y in (21, 24))}
    part(icon, tail, LEATH[2], lambda x, y: LEATH[0] if y == 21 else LEATH[1] if y == 22 else LEATH[2] if y == 23 else LEATH[3])
    paint(icon, {(21, 22), (24, 22), (27, 22)}, "4a2e1a")
    frame = {(x, y) for y in range(19, 27) for x in range(11, 19)} - {(x, y) for y in range(21, 25) for x in range(13, 17)}
    part(icon, frame, GOLD4[2], lambda x, y: GOLD4[0] if (x <= 12 and y < 23) or (y <= 20 and x < 16) else GOLD4[3] if (x >= 17 or y >= 25) else GOLD4[1] if x <= 12 or y <= 20 else GOLD4[2])
    under = {(x, y) for y in range(21, 25) for x in range(13, 17)}
    part(icon, under, LEATH[2], lambda x, y: LEATH[1] if y < 23 else LEATH[2])
    tongue = {(13, 22), (14, 22), (15, 22), (16, 22)}
    part(icon, tongue, SILV4[2], lambda x, y: SILV4[1] if x < 15 else SILV4[2])
    return icon


@item("reliquary_belt")
def reliquary_belt():
    # A dark belt hung with three small reliquary pouches, each with a gold
    # clasp, a silver buckle.
    icon = Icon()
    for cx in (5, 16, 27):
        bag = {(x, y) for y in range(11, 24) for x in range(cx - 4, cx + 4) if not (y == 23 and x in (cx - 4, cx + 3))}
        part(icon, bag, DLEATH[2], lambda x, y, cx=cx: DLEATH[0] if x == cx - 3 and y < 20 else DLEATH[1] if x < cx + 1 else DLEATH[2] if x < cx + 3 else DLEATH[3])
        flap = {(x, y) for y in range(11, 17) for x in range(cx - 4, cx + 4) if y <= 15 + (1 if abs(x - cx + 0.5) < 2 else 0)}
        part(icon, flap, "5a3c34", lambda x, y, cx=cx: "9a7262" if y == 11 else "4a2e28" if (x, y + 1) not in flap else "7a5a4a" if x < cx + 1 else "5e3e34")
        clasp = {(cx - 1, 16), (cx, 16), (cx - 1, 17), (cx, 17)}
        part(icon, clasp, GOLD4[2], {(cx - 1, 16): GOLD4[0], (cx, 16): GOLD4[1], (cx - 1, 17): GOLD4[1], (cx, 17): GOLD4[3]})
    strap = {(x, y) for y in range(6, 11) for x in range(1, 31) if not (x in (1, 30) and y in (6, 10))}
    part(icon, strap, DLEATH[2], lambda x, y: DLEATH[0] if y == 6 else DLEATH[1] if y < 9 else DLEATH[2] if y == 9 else DLEATH[3])
    paint(icon, [(x, 8) for x in range(3, 30) if x % 2 and not 12 <= x <= 19], "9a7a68")
    frame = {(x, y) for y in range(4, 13) for x in range(12, 20)} - {(x, y) for y in range(6, 11) for x in range(14, 18)}
    part(icon, frame, SILV4[2], lambda x, y: SILV4[0] if (x == 12 and y < 8) or (y == 4 and x < 15) else SILV4[1] if x <= 13 or y <= 5 else SILV4[3] if (x >= 19 or y >= 12) else SILV4[2])
    paint(icon, {(14, 8), (15, 8), (16, 8), (17, 8)}, SILV4[1])
    return icon


@item("rope_belt")
def rope_belt():
    # A twisted hemp rope tied in a knot with two frayed ends.
    icon = Icon()
    outer = ell(15.5, 12.5, 13.5, 9.5)
    hole = ell(15.5, 12.5, 10, 6)
    rope = outer - hole

    def twist(x, y):
        if (x - y) % 3 == 0:
            return ROPE4[3] if lit(x, y, 15.5, 12.5, 13.5, 9.5) < 0.2 else ROPE4[2]
        return _tone4(ROPE4, lit(x, y, 15.5, 12.5, 13.5, 9.5), 0.6, 0.0, -0.55)
    part(icon, rope, ROPE4[2], twist)
    for sx, ex in ((14, 10), (17, 21)):
        end = {}
        for i, (x, y) in enumerate(bezier((sx, 22), (sx + (ex - sx) * 0.3, 26), (ex, 29), 20)):
            for d in (0, 1):
                p = (round(x) + d, round(y))
                end[p] = ROPE4[1] if d == 0 else ROPE4[2]
                if (p[0] - p[1]) % 3 == 0:
                    end[p] = ROPE4[3]
        for d in (-1, 0, 1, 2):
            end[(ex + d, 30 + (d % 2))] = ROPE4[0] if d < 1 else ROPE4[2]
        part(icon, set(end), ROPE4[2], end)
    blob(icon, ROPE4[2], 15.5, 21, 3.2, ROPE4)
    paint(icon, {(14, 21), (15, 22), (17, 20), (16, 21)}, ROPE4[3])
    return icon


# ------------------------------------------------------------------- bags

def _roll(icon, x0, x1, y0, y1, cols, base):
    """A rolled blanket lying across: lit along its top, its two ends
    showing the spiral of the roll."""
    pix = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}
    h = y1 - y0

    def tone(x, y):
        if x in (x0, x1) or x in (x0 + 1,):
            r = abs(y - (y0 + y1) / 2)
            return cols[3] if r < 1 else cols[1] if x == x0 else cols[2]
        f = (y - y0) / max(h, 1)
        return cols[0] if f < 0.2 and x < x1 - 6 else cols[1] if f < 0.45 else cols[2] if f < 0.8 else cols[3]
    part(icon, pix, base, tone)
    return pix


@item("backpack")
def backpack():
    # A green canvas rucksack: a leather flap with a brass buckle, two side
    # pockets, a rolled blanket strapped on top.
    icon = Icon()
    for x0 in (3, 25):
        pk = {(x, y) for y in range(17, 28) for x in range(x0, x0 + 4)}
        part(icon, pk, CANVAS[3], lambda x, y, x0=x0: CANVAS[3] if y == 17 or x == x0 + 3 else CANVAS[2] if x0 == 25 else CANVAS[1])
    body = {(x, y) for y in range(8, 30) for x in range(6, 26) if not (y == 29 and x in (6, 25))}
    part(icon, body, CANVAS[2], cyl(CANVAS, 6, 25))
    paint(icon, {(x, 29) for x in range(6, 26)}, CANVAS[3])
    _roll(icon, 5, 26, 3, 8, ("b4a4e0", "8a7cc0", "6a5ca0", "4a3e78"), "6a5ca0")
    flap = {(x, y) for y in range(9, 21) for x in range(8, 24) if y < 19 or 11 <= x <= 20}
    part(icon, flap, LEATH[2], lambda x, y: LEATH[0] if y == 9 else LEATH[3] if (x, y + 1) not in flap else LEATH[1] if x < 16 else LEATH[2])
    for sx in (10, 21):
        st = {(sx, y) for y in range(2, 10)} | {(sx + 1, y) for y in range(2, 10)}
        part(icon, st, DLEATH[2], lambda x, y, sx=sx: DLEATH[1] if x == sx else DLEATH[3])
    bk = {(x, y) for y in range(17, 22) for x in range(14, 18)}
    part(icon, bk, GOLD4[2], lambda x, y: GOLD4[0] if (x == 14 and y < 19) else GOLD4[1] if x < 16 else GOLD4[3] if y == 21 or x == 17 else GOLD4[2])
    paint(icon, {(15, 19), (16, 19)}, "4a2e1a")
    return icon


@item("satchel")
def satchel():
    # A leather shoulder satchel: a rounded flap with a strap and buckle, a
    # long strap looping over the top.
    icon = Icon()
    strap = {(x, y) for y in range(1, 14) for x in range(32)
             if 8.0 <= math.hypot((x - 16) / 1.0, (y - 13) * 1.05) <= 10.2 and y <= 12}
    part(icon, strap, "5a3a26", lambda x, y: "8a5a36" if x < 16 and y < 8 else "5e3c22" if y < 9 else "4a2e1a")
    body = {(x, y) for y in range(12, 30) for x in range(4, 28) if not ((x in (4, 27)) and y in (12, 29))}
    part(icon, body, "8e5e3a", lambda x, y: "b07a4a" if x <= 5 else "5e3c22" if (x >= 26 or y >= 28) else "8e5e3a" if x < 20 else "7a4e30")
    flap = {(x, y) for y in range(11, 24) for x in range(4, 28)
            if y <= 18 + 4.6 * math.cos((x - 15.5) / 12.5 * 1.3) and not (x in (4, 27) and y == 11)}
    part(icon, flap, "8e5e3a", lambda x, y: "c08a56" if y <= 12 else "4a2e1a" if (x, y + 1) not in flap else "a06c40" if x < 12 else "8a5a36" if x < 22 else "74482a")
    for x in range(6, 26, 2):
        y = max(yy for (xx, yy) in flap if xx == x) - 1
        icon.colour[(x, y)] = H("d8b080")
    for (x, y) in body:
        if (x, y - 1) in flap and (x, y) not in flap:
            icon.colour[(x, y)] = H("5e3c22")
    st = {(x, y) for y in range(17, 26) for x in (15, 16)}
    part(icon, st, "5a3a26", lambda x, y: "6e4628" if x == 15 else "4a2e1a")
    bk = {(x, y) for y in range(23, 27) for x in range(14, 18)}
    part(icon, bk, "e8bc4a", lambda x, y: "f6d870" if (x == 14 or y == 23) else "a86a20" if (x == 17 or y == 26) else "e0a838")
    icon.dots([(15, 24), (16, 24), (15, 25), (16, 25)], H("4a2e1a"))
    return icon


@item("explorers_pack")
def explorers_pack():
    # A big blue canvas pack: a rolled tan bedroll strapped on top, a dark
    # leather flap with a brass buckle, a front pocket, and a coil of rope
    # hung on its side.
    icon = Icon()
    body = {(x, y) for y in range(8, 30) for x in range(8, 26) if not (y == 29 and x in (8, 25))}
    part(icon, body, NAVY4[2], cyl(NAVY4, 8, 25))
    paint(icon, {(x, 29) for x in range(8, 26)}, NAVY4[3])
    _roll(icon, 6, 27, 2, 8, TAN4, TAN4[2])
    for sx in (11, 22):
        st = {(sx, y) for y in range(1, 9)}
        part(icon, st, DLEATH[2], lambda x, y: DLEATH[2])
    flap = {(x, y) for y in range(9, 18) for x in range(9, 25) if y < 16 or 12 <= x <= 21}
    part(icon, flap, DLEATH[2], lambda x, y: DLEATH[0] if y == 9 else DLEATH[3] if (x, y + 1) not in flap else DLEATH[1] if x < 17 else DLEATH[2])
    bk = {(x, y) for y in range(15, 19) for x in range(15, 19)}
    part(icon, bk, GOLD4[2], lambda x, y: GOLD4[0] if (x == 15 and y == 15) else GOLD4[1] if x < 17 else GOLD4[3] if y == 18 or x == 18 else GOLD4[2])
    pocket = {(x, y) for y in range(21, 28) for x in range(11, 23)}
    part(icon, pocket, NAVY4[2], lambda x, y: NAVY4[0] if y == 21 else NAVY4[3] if (y == 27 or x == 22) else NAVY4[1] if x < 16 else NAVY4[2])
    paint(icon, {(x, 22) for x in range(11, 23)}, NAVY4[3])
    coil = ell(6, 21, 5, 5.5) - ell(6, 21, 2.5, 3)

    def ct(x, y):
        if (x + y) % 3 == 0:
            return ROPE4[3]
        return _tone4(ROPE4, lit(x, y, 6, 21, 5, 5.5), 0.6, 0.0, -0.5)
    part(icon, coil, ROPE4[2], ct)
    return icon


@item("bindle")
def bindle():
    # A red spotted kerchief knotted round the end of a stick, the bundle
    # hanging heavy beneath it, two corners poking up from the knot.
    icon = Icon()
    stick = {}
    for y in range(4, 31):
        c = 31 - y
        stick[(c - 1, y)] = WOOD4[1]
        stick[(c, y)] = WOOD4[3] if y % 7 == 3 else WOOD4[2]
    part(icon, set(stick), WOOD4[2], stick)
    for ex, ey, dx in ((18, 5, -1), (23, 4, 1)):
        ear = {(ex, ey), (ex, ey + 1), (ex + dx, ey + 1), (ex, ey + 2), (ex + dx, ey + 2), (ex - dx, ey + 2)}
        part(icon, ear, REDCLOTH[2], lambda x, y, ex=ex: REDCLOTH[1] if x <= ex else REDCLOTH[2])
    sack = ell(20.5, 17.5, 7.5, 7.5) | ell(20.5, 10, 3, 2.5)
    part(icon, sack, REDCLOTH[2], dome(REDCLOTH, 17.5, 14.5, 7.5, 7.5, hi=0.8, mid=0.15, lo=-0.5))
    knot = ell(20.5, 9, 2.2, 1.8)
    part(icon, knot, REDCLOTH[2], dome(REDCLOTH, 20, 8, 2, 2))
    for (x, y) in ((16, 14), (20, 12), (24, 15), (18, 18), (22, 19), (15, 20), (25, 21), (20, 23)):
        if (x, y) in sack:
            icon.colour[(x, y)] = H("fff4f0" if x + y < 38 else "f0b8b0")
    return icon


@item("bottomless_satchel")
def bottomless_satchel():
    # A dark blue satchel whose open flap shows a swirling violet void with
    # stars inside, a gold clasp, sparkles round it.
    icon = Icon()
    flap = {(x, y) for y in range(3, 14) for x in range(6, 26) if y >= 3 + 1.5 * (abs(x - 15.5) / 10) ** 2 * 3 - 1}
    part(icon, flap, "4a6a9a", lambda x, y: "8aa8d4" if y <= 4 else "6a8ab8" if x < 13 else "4a6a9a" if x < 22 else "3a5480")
    blob(icon, GOLD4[2], 15.5, 5, 1.6, GOLD4)
    body = {(x, y) for y in range(13, 30) for x in range(4, 28) if not ((x in (4, 27)) and y == 29)}
    part(icon, body, NAVY4[2], cyl(NAVY4, 4, 27))
    paint(icon, {(x, 29) for x in range(4, 28)}, NAVY4[3])
    mouth = ell(15.5, 14.5, 10.5, 3.6)

    def void(x, y):
        a = math.atan2((y - 14.5) * 2.8, x - 15.5)
        r = math.hypot((x - 15.5) / 10.5, (y - 14.5) / 3.6)
        s = (a / math.pi * 2 + r * 3.5) % 2
        if r > 0.85:
            return "8aa8d4" if y > 14.5 else "1e2c48"
        return "c8a8f4" if s < 0.35 else "8a62c8" if s < 0.9 else "5e3e98" if s < 1.5 else "3a2666"
    part(icon, mouth, "5e3e98", void)
    icon.dots([(11, 14), (19, 15), (15, 13)], H("fff4c0"))
    for (x, y) in ((8, 20), (20, 24), (13, 26), (24, 19)):
        icon.colour[(x, y)] = H("5a4a9a")
    icon.sparkle(28, 4)
    icon.sparkle(3, 9)
    return icon

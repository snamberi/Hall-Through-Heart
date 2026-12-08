"""What creatures leave behind (hides, feathers, horns, shells, goo) and the
strange things of magic (shards, essence, dust), each drawn by hand
(hand.py): pelts laid out flat with tufted fur, feathers on the diagonal
with barbs, bones and horns as lit tubes, shards cut into planes."""
import math

from icon_kit import Icon
from item_icons import item
from hand import H, part, paint, poly, line, ell, lit, dome, cyl, bezier, blob, tube, lumps, crystal

# shine, lit, shade, dark
BONE4 = ("fffaf0", "eee4cc", "c8b896", "8e7c60")
IVORY4 = ("fffbe8", "f0e4c0", "d0bc8c", "9a8458")
GOLD4 = ("fff0b0", "f6d870", "e0a838", "a86a20")
CRIM = ("ffa8a4", "e8606a", "b8384a", "7a1e34")
VIOL6 = ("faeeff", "c8a0f8", "9a64e8", "7038c0", "4a2290", "2a1258")


def _halo(icon, pts, colour):
    for (x, y) in pts:
        if (x, y) not in icon.colour:
            icon.put(x, y, H(colour), part=False)
            icon.no_outline.add((x, y))


def _drop_glint(icon, pts, colour="ffffff"):
    for p in pts:
        if p in icon.colour:
            icon.colour[p] = H(colour)


# ================================================================ hides

def _pelt_shape(l, r, t, b, neck=2, tail=True, legs=1.0):
    cx = (l + r) / 2
    m = (t + b) / 2
    L = legs
    pts = [(cx - neck, t), (cx + neck, t),
           (r - 3, t + 3), (r + 1 * L, t - 0.5 * L), (r + 2 * L, t + 3), (r - 1, t + 7),
           (r - 1, m),
           (r - 1, b - 7), (r + 2 * L, b - 3), (r + 1 * L, b + 0.5 * L), (r - 3, b - 3),
           (cx + 2, b - 1)]
    if tail:
        pts += [(cx, b + 1)]
    pts += [(cx - 2, b - 1),
            (l + 3, b - 3), (l - 1 * L, b + 0.5 * L), (l - 2 * L, b - 3), (l + 1, b - 7),
            (l + 1, m),
            (l + 1, t + 7), (l - 2 * L, t + 3), (l - 1 * L, t - 0.5 * L), (l + 3, t + 3)]
    return poly(pts)


def _pelt(icon, cols, l=6, r=26, t=4, b=28, neck=2, tail=True, legs=1.0, fur=True, ragged=False, spine=None):
    """A hide laid out flat: four leg flaps, the neck at the top, the tail
    below. Lit across from the upper left, its fur in small tufts (a lit
    hair over a dark one), its edge ragged if shaggy."""
    pix = _pelt_shape(l, r, t, b, neck, tail, legs)
    if ragged:
        pix = {(x, y) for (x, y) in pix if not (((x - 1, y) not in pix or (x + 1, y) not in pix or (y + 1, x) and (x, y + 1) not in pix)
                                                 and (x * 7 + y * 13) % 5 == 0)}
    cx, cy = (l + r) / 2, (t + b) / 2
    base = dome(cols, cx - 4, cy - 4, (r - l) / 1.6, (b - t) / 1.6, hi=9, mid=0.05, lo=-0.75)

    def tone(x, y):
        c = base(x, y)
        if (x, y + 1) not in pix or (x + 1, y) not in pix:
            return cols[3] if c != cols[0] else cols[2]
        if fur:
            h = (((x * 73856093) ^ (y * 19349663)) >> 3) % 11
            if h == 0:
                return cols[0] if c in (cols[1], cols[0]) else cols[1]
            if h == 1 and (x - 1, y - 1) in pix:
                return cols[3] if c != cols[0] else cols[2]
        if spine and abs(x - cx + 0.5) < spine:
            return cols[2] if c in (cols[0], cols[1]) else cols[3]
        return c
    part(icon, pix, cols[2], tone)
    return pix


@item("leather")
def leather():
    # A tanned leather sheet rolled at one end and tied with a thong.
    icon = Icon()
    sheet = poly([(3, 7), (21, 6), (22, 26), (4, 27), (2, 20), (4, 15)])
    part(icon, sheet, "8a5a32", lambda x, y: "d8a870" if x + y < 15 else "b07a4a" if x + y < 30 else "9a6a3e" if (x, y + 1) in sheet else "6a4224")
    for y in (12, 18, 23):
        paint(icon, [(x, y) for x in range(5, 20) if (x + y) % 5 and (x, y) in sheet], "a06e42")
    roll = {(x, y) for y in range(5, 28) for x in range(20, 29) if not (y in (5, 27) and x in (20, 28))}
    part(icon, roll, "8a5a32", cyl(("e0b480", "b07a4a", "8a5a32", "5e3a20"), 20, 28))
    paint(icon, [(x, 5) for x in range(21, 28)], "e0b480")
    thong = {(x, y) for y in (15, 16) for x in range(20, 29)} | {(27, 17), (28, 18), (26, 17), (26, 18)}
    part(icon, thong, "4a2e1a", lambda x, y: "7a5034" if y == 15 else "4a2e1a")
    return icon


@item("wool")
def wool():
    # A fluffy bundle of cream fleece in curly lumps.
    icon = Icon()
    cols = ("fffcf2", "f2ead6", "d4c8ac", "a8987a")
    lumps(icon, [(9, 11), (15, 8), (22, 10), (6, 17), (12, 15), (19, 15), (25, 17), (9, 22), (16, 21), (23, 23), (15, 26)], 4.2, cols)
    for (x, y) in ((10, 10), (16, 7), (13, 14), (20, 14), (7, 16), (10, 21), (17, 20)):
        paint(icon, [(x, y), (x + 1, y + 1)], "d4c8ac")
    return icon


@item("cow_hide")
def cow_hide():
    # A big cowhide: white with black patches.
    icon = Icon()
    pix = _pelt(icon, ("ffffff", "f0eee8", "cac6bc", "9a968c"), 4, 28, 3, 29, fur=False, legs=1.2)
    for (cx, cy, rx, ry) in ((10, 9, 3.5, 2.8), (21, 14, 4, 3.5), (9, 21, 3, 3.2), (19, 25, 2.6, 2), (25, 6, 2, 1.6)):
        for (x, y) in ell(cx, cy, rx, ry):
            if (x, y) in pix:
                icon.colour[(x, y)] = H("5a5662" if (x - cx) + (y - cy) < -1.5 else "36343e" if (x - cx) + (y - cy) < 2 else "24222a")
    return icon


@item("pig_hide")
def pig_hide():
    # A pinkish pigskin, small and bristly, its edges curling.
    icon = Icon()
    cols = ("ffe0e0", "f4b4b4", "d88a90", "a05c66")
    pix = _pelt(icon, cols, 8, 24, 7, 26, neck=2, fur=False, legs=0.8)
    for (x, y) in pix:
        if (x - 1, y) not in pix or (x, y - 1) not in pix:
            icon.colour[(x, y)] = H("fff0f0")
        elif (x * 5 + y * 3) % 9 == 0:
            icon.colour[(x, y)] = H("b8727a")
    return icon


@item("deer_hide")
def deer_hide():
    # A tawny deer hide with a row of pale spots down each side.
    icon = Icon()
    _pelt(icon, ("f4cc90", "d8a060", "b07a40", "7a4e24"), 5, 27, 3, 29, spine=1)
    for y in range(9, 25, 3):
        for x in (12, 20):
            paint(icon, [(x, y), (x + (1 if x < 16 else -1), y + 1)], "fff0d0" if x < 16 else "f0dcb0")
    return icon


@item("hare_pelt")
def hare_pelt():
    # A small soft grey-brown hare pelt with two long ears.
    icon = Icon()
    for ex in (12, 19):
        ear = {(x, y) for y in range(2, 10) for x in range(ex, ex + 3) if not (y == 2 and x != ex + 1)}
        part(icon, ear, "8a7e72", lambda x, y, ex=ex: "c8b8a8" if x == ex else "e8b0b0" if x == ex + 1 and 3 < y < 8 else "7a6e64")
    _pelt(icon, ("e4dcd0", "b8aa9a", "8e8276", "62584e"), 8, 24, 8, 27, neck=3, tail=False, legs=0.9)
    puff = lumps(icon, [(16, 27)], 2.4, ("ffffff", "f4f4f4", "d4d4dc", "a8a8b4"))
    return icon


@item("fox_pelt")
def fox_pelt():
    # A fox pelt: orange fur with a white throat and a long bushy tail
    # tipped white.
    icon = Icon()
    tail = tube(icon, bezier((16, 22), (22, 30), (29, 27), 30), 3.6, 2.4, ("ffc080", "f08a3a", "c85e22", "8a3a14"), tip="fff8f0", tip_from=0.7)
    pix = _pelt(icon, ("ffc080", "f08a3a", "c85e22", "8a3a14"), 6, 26, 3, 23, neck=3, tail=False)
    for (x, y) in pix:
        if y < 9 and abs(x - 15.5) < 4 - (y - 3) * 0.5:
            icon.colour[(x, y)] = H("ffffff" if x < 16 else "e8e4e0")
    return icon


@item("hound_pelt")
def hound_pelt():
    # A grey hound pelt with a dark stripe down the back and a ragged edge.
    icon = Icon()
    pix = _pelt(icon, ("d4d6de", "a4a8b4", "7c808e", "565a66"), 5, 27, 3, 29, ragged=True)
    for (x, y) in pix:
        if abs(x - 15.5) < 2 and 4 < y < 28:
            icon.colour[(x, y)] = H("4a4c58" if x < 16 else "3a3c46")
    return icon


@item("bear_pelt")
def bear_pelt():
    # A huge dark bear pelt with shaggy fur and the paws' claws still on.
    icon = Icon()
    _pelt(icon, ("9a7058", "6e4c3a", "52382a", "36241a"), 5, 27, 3, 29, neck=3, ragged=True, legs=1.3)
    for (x, y) in ((4, 2), (6, 1), (26, 1), (28, 2), (4, 29), (6, 30), (26, 30), (28, 29)):
        if (x, y) in icon.colour:
            icon.colour[(x, y)] = H("f0e8d8")
        else:
            part(icon, {(x, y)}, "c8c0b0", "f0e8d8")
    return icon


@item("frost_pelt")
def frost_pelt():
    # A white-blue pelt of a frost beast, its fur tipped with ice crystals.
    icon = Icon()
    pix = _pelt(icon, ("ffffff", "dceefc", "a8c8e8", "7090c0"), 5, 27, 3, 29, ragged=True)
    for (x, y) in ((10, 8), (20, 10), (13, 16), (22, 20), (9, 22), (17, 25)):
        paint(icon, [(x, y)], "ffffff")
        paint(icon, [(x + 1, y), (x, y + 1)], "8ae0f8")
    icon.sparkle(28, 4)
    return icon


@item("troll_hide")
def troll_hide():
    # A thick green-grey troll hide, leathery and warty, with a seam of
    # coarse black hair.
    icon = Icon()
    pix = _pelt(icon, ("b4c4a4", "8a9c7a", "687a5c", "48563e"), 5, 27, 3, 29, fur=False)
    for (x, y) in ((9, 10), (22, 9), (11, 19), (21, 21), (8, 24), (24, 15), (13, 6)):
        if (x, y) in pix:
            paint(icon, [(x, y)], "c8d8b4")
            paint(icon, [(x + 1, y + 1)], "48563e")
    for y in range(5, 28):
        if y % 2 == 0:
            paint(icon, [(16, y), (15, y + 1)], "2a2c26")
    return icon


# ============================================================== feathers

def _feather(icon, y0, y1, maxw, cols, shaft="f4f0e8", quill=4, band=None, notch=4):
    """A feather on the diagonal from its tip at row y0 to its quill at row
    y1: two vanes either side of the shaft, the upper-left vane lit, the
    lower-right in shade, a split between barbs every `notch` rows.
    band(y) may return a cols set for barred feathers."""
    vane_end = y1 - quill
    pix = {}
    for y in range(y0, y1 + 1):
        c = 31 - y
        pix[(c, y)] = shaft if y <= vane_end else "e8dcc0"
        if y > vane_end:
            continue
        t = (y - y0) / max(vane_end - y0, 1)
        w = max(1, round(maxw * math.sin(math.pi * min(1.0, 0.15 + t ** 0.75 * 0.85))))
        cs = band(y) if band else cols
        for k in range(1, w + 1):
            if k == w and y % notch == 0:
                continue
            pix[(c - k, y)] = cs[0] if k == w else cs[1]
            pix[(c + k, y)] = cs[3] if k == w else cs[2]
    part(icon, set(pix), cols[2], pix)
    return pix


@item("feather")
def feather():
    # A plain white goose feather on the diagonal, its quill showing.
    icon = Icon()
    _feather(icon, 2, 29, 3, ("ffffff", "f2f2f4", "cacad6", "9a9aaa"), shaft="ffffff")
    return icon


@item("pheasant_feather")
def pheasant_feather():
    # A long pheasant tail feather: barred bronze and black, a copper tip.
    icon = Icon()
    bronze = ("f0c070", "c88a3a", "9a6024", "6a3c14")
    black = ("6a5a50", "3a302c", "2a201e", "1a1210")
    copper = ("ffb080", "e07038", "b04a20", "7a2c10")
    _feather(icon, 1, 30, 2, bronze, shaft="f0d8a8", quill=3,
             band=lambda y: copper if y < 6 else (black if (y // 3) % 2 else bronze))
    return icon


@item("harpy_feather")
def harpy_feather():
    # A storm harpy's slate-blue feather, white-edged, crackling at the tip.
    icon = Icon()
    _feather(icon, 4, 29, 3, ("ffffff", "6e88b0", "4a6088", "2e3c5c"), shaft="c8d4e8")
    for p in ((28, 1), (29, 2), (28, 3), (26, 2), (25, 1)):
        _halo(icon, [p], "fff4a0")
    _halo(icon, [(30, 4), (24, 3)], "ffffff")
    return icon


# ============================================================ bones, horns

@item("bone")
def bone():
    # A long bone with knobbed ends, lying on the diagonal.
    icon = Icon()
    tube(icon, [(8 + i * 0.5, 24 - i * 0.5) for i in range(33)], 1.8, 1.8, BONE4)
    for (cx, cy) in ((5.5, 24.5), (8, 27), (24, 5), (26.5, 7.5)):
        blob(icon, BONE4[2], cx, cy, 2.6, BONE4)
    return icon


@item("claw")
def claw():
    # Three hooked black-tipped claws bound together at the root.
    icon = Icon()
    cols = ("fffaf0", "e8dcc4", "bcac90", "86745c")
    for (x0, lean) in ((9, -1), (16, 0), (23, 1)):
        tube(icon, bezier((x0, 23), (x0 + lean * 2, 10), (x0 + 4 + lean, 4), 30), 2.6, 0.6, cols, tip="4a4048", tip_from=0.7)
    wrap = {(x, y) for y in range(22, 27) for x in range(5, 28) if not (y in (22, 26) and x in (5, 27))}
    part(icon, wrap, "8a5a32", lambda x, y: "c8925a" if y == 22 else "5e3a20" if y == 26 else "b07a4a" if (x + y) % 3 else "8a5a32")
    return icon


@item("antler")
def antler():
    # A branching stag antler of pale bone, three tines.
    icon = Icon()
    tube(icon, bezier((6, 28), (12, 10), (27, 5), 40), 2.4, 1.0, BONE4)
    for a, b, c in (((9, 21), (6, 15), (7, 10)), ((13, 13), (12, 7), (14, 2)), ((19, 8), (19, 4), (22, 1)), ((8, 25), (12, 25), (15, 22))):
        tube(icon, bezier(a, b, c, 20), 1.5, 0.6, BONE4)
    blob(icon, "8a7a62", 6, 28, 2.6, ("c8b898", "a8987c", "8a7a62", "5e5040"))
    return icon


@item("boar_tusk")
def boar_tusk():
    # A curved ivory tusk, yellowed at the root, sharp at the tip.
    icon = Icon()
    pts = bezier((5, 25), (12, 6), (28, 12), 40)

    def ring(i, n, c):
        if i < n * 0.25:
            return {IVORY4[0]: "f8e8b0", IVORY4[1]: "e8cc88", IVORY4[2]: "c4a464"}.get(c)
    tube(icon, pts, 3.2, 0.5, IVORY4, ring=ring)
    return icon


@item("goat_horn")
def goat_horn():
    # A ridged goat horn curving back on itself, grey-brown.
    icon = Icon()
    cols = ("d8ccbc", "aa9c8a", "7e7062", "54483e")
    pts = bezier((8, 29), (6, 6), (24, 4), 30) + bezier((24, 4), (30, 4), (27, 12), 14)[1:]
    tube(icon, pts, 3.4, 0.7, cols, ring=lambda i, n, c: cols[3] if i % 4 == 0 and c != cols[0] and i < n * 0.8 else None)
    return icon


@item("fiend_horn")
def fiend_horn():
    # A black fiend horn with a red glowing groove, spiralling to a point.
    icon = Icon()
    cols = ("6a5a6a", "443844", "2e242e", "1c141c")
    pts = bezier((6, 29), (10, 8), (27, 2), 40)
    pix = tube(icon, pts, 3.3, 0.5, cols, ring=lambda i, n, c: "ff5030" if i % 6 == 0 and c in (cols[1], cols[2]) else "c02020" if i % 6 == 1 and c in (cols[1], cols[2]) else None)
    _halo(icon, [(4, 24), (12, 10), (24, 2)], "ff7050")
    return icon


# ======================================================= shells and plates

@item("chitin")
def chitin():
    # A curved plate of dark green-black chitin with a glossy highlight.
    icon = Icon()
    plate = ell(16, 18, 13.5, 10) - ell(16, 29, 12, 8)
    cols = ("7aae90", "3e6650", "2a4838", "18302a")
    part(icon, plate, "2a4838", lambda x, y: cols[0] if (x + y < 20 and y < 13) else cols[1] if x < 17 else cols[2] if x < 25 else cols[3])
    for k, r in enumerate((10.0, 7.0)):
        arc = (ell(16, 22, r + 1.2, r * 0.78 + 1) - ell(16, 22, r, r * 0.78)) & plate
        paint(icon, arc, lambda x, y: "18302a" if x >= 14 else "2a4838")
        paint(icon, {(x, y - 1) for (x, y) in arc if (x, y - 1) in plate and (x, y - 1) not in arc and x < 18}, "6a9a7e")
    paint(icon, [(7, 14), (8, 12), (9, 11), (11, 10), (12, 9)], "d8f8e4")
    return icon


@item("crab_shell")
def crab_shell():
    # An empty red crab shell, wide and bumpy, with the stubs of its legs.
    icon = Icon()
    cols = ("ffb090", "f06a40", "c04a28", "8a2a18")
    for side in (-1, 1):
        for k in range(3):
            leg = tube(icon, [(16 + side * (10 + i * 0.6), 17 + k * 3 + i * 0.4) for i in range(8)], 1.3, 1.0, cols)
    shell = ell(16, 15, 12.5, 9) - {(x, y) for y in range(21, 32) for x in range(32)}
    shell |= {(x, y) for y in range(21, 23) for x in range(7, 26)}
    part(icon, shell, cols[2], dome(cols, 12, 10, 12.5, 9, hi=0.65, mid=0.05, lo=-0.5))
    for (x, y) in ((10, 11), (15, 9), (20, 11), (13, 15), (19, 16)):
        paint(icon, [(x, y)], "ffd0b8")
        paint(icon, [(x + 1, y + 1)], cols[3])
    paint(icon, [(x, 22) for x in range(7, 26)], cols[3])
    return icon


@item("lizard_scale")
def lizard_scale():
    # Three overlapping sunscale plates, gold-green with a bright edge.
    icon = Icon()
    cols = ("fff8a0", "d8d850", "a8a838", "6e7428")
    for (cx, cy) in ((11, 12), (20, 11), (15.5, 20)):
        sc = poly([(cx, cy - 7), (cx + 5, cy - 1), (cx + 3, cy + 6), (cx - 3, cy + 6), (cx - 5, cy - 1)])

        def tone(x, y, cx=cx, cy=cy, sc=sc):
            if (x - 1, y) not in sc or (x, y - 1) not in sc:
                return cols[0]
            if (x + 1, y) not in sc or (x, y + 1) not in sc:
                return cols[3]
            return cols[1] if x < cx else cols[2]
        part(icon, sc, cols[2], tone)
        paint(icon, line((int(cx), int(cy - 5)), (int(cx), int(cy + 4))), "8a8a30")
    return icon


@item("spider_silk")
def spider_silk():
    # A spool-like skein of silk wound round itself, a loose thread trailing.
    icon = Icon()
    sk = ell(14, 17, 10, 9)

    def tone(x, y):
        a = math.atan2(y - 17, x - 14)
        band = int((a + math.pi) / (2 * math.pi) * 22) % 2
        v = lit(x, y, 14, 17, 10, 9)
        base = "ffffff" if v > 0.6 else "e8e8f0" if v > 0.0 else "c4c4d4" if v > -0.55 else "9a9aae"
        return base if band else {"ffffff": "eeeef6", "e8e8f0": "d4d4e0", "c4c4d4": "b0b0c4", "9a9aae": "86869c"}[base]
    part(icon, sk, "c4c4d4", tone)
    thread = set(line((22, 12), (26, 7))) | set(line((26, 7), (28, 3)))
    part(icon, thread, "c4c4d4", lambda x, y: "f4f4fa")
    return icon


# ================================================================== goo

@item("venom_sac")
def venom_sac():
    # A swollen purple sac with green venom sloshing inside and a dripping
    # duct.
    icon = Icon()
    sac = ell(16, 14, 11, 10.5)
    part(icon, sac, "7a3aa0", dome(("e0b0f4", "b070d8", "7a3aa0", "4e2068"), 12, 10, 11, 10.5, hi=0.7, mid=0.1, lo=-0.45))
    venom = ell(16, 17, 7, 5.5) & sac
    paint(icon, venom, lambda x, y: "d4ff80" if y < 14 else "9ae040" if x < 18 else "5ea820")
    paint(icon, [(9, 8), (10, 7), (11, 7)], "fff0ff")
    duct = {(15, 25), (16, 25), (15, 26), (16, 26), (16, 27)}
    part(icon, duct, "7a3aa0", lambda x, y: "b070d8" if x == 15 else "4e2068")
    drop = {(16, 29), (15, 30), (16, 30)}
    part(icon, drop, "9ae040", {(16, 29): "d4ff80", (15, 30): "9ae040", (16, 30): "5ea820"})
    return icon


@item("slime_gel")
def slime_gel():
    # A wobbling blob of lime green gel with a bubble inside.
    icon = Icon()
    gel = {(x, y) for (x, y) in ell(16, 19, 12, 10) if y <= 26}
    part(icon, gel, "6ac83a", dome(("eaffc0", "a8ec60", "6ac83a", "3e8a24"), 12, 14, 12, 10, hi=0.7, mid=0.1, lo=-0.5))
    paint(icon, [(x, 26) for x in range(5, 28)], "3e8a24")
    paint(icon, [(19, 18), (20, 18), (19, 19)], "eaffc0")
    paint(icon, [(20, 19), (21, 19), (20, 20)], "8ad850")
    paint(icon, [(9, 13), (10, 12), (11, 11)], "ffffff")
    return icon


@item("toad_slime")
def toad_slime():
    # A little clay pot of olive toad slime with a drip down its side.
    icon = Icon()
    pot = {(x, y) for y in range(12, 28) for x in range(7 + max(0, 15 - y) // 3, 26 - max(0, 15 - y) // 3) if not (y == 27 and x in (7, 25))}
    part(icon, pot, "a0623a", cyl(("e8b088", "c4804c", "9a5e36", "6a3c22"), 7, 25))
    paint(icon, [(x, 27) for x in range(7, 26)], "6a3c22")
    slime = {(x, y) for y in range(9, 14) for x in range(8, 25) if y >= 11 or 10 <= x <= 22}
    part(icon, slime, "8a9a3a", lambda x, y: "d0e07a" if y < 11 else "aabc50" if x < 18 else "8a9a3a")
    drip = {(10, 14), (10, 15), (10, 16), (11, 14), (10, 17)}
    part(icon, drip, "8a9a3a", lambda x, y: "aabc50" if x == 10 else "6a7a2a")
    return icon


@item("husk_fragment")
def husk_fragment():
    # A dry grey-brown piece of a shed husk, papery and split.
    icon = Icon()
    husk = poly([(6, 12), (14, 5), (24, 7), (27, 15), (22, 24), (13, 27), (8, 22), (10, 17)])
    part(icon, husk, "9a8a76", lambda x, y: "d8ccb8" if x + y < 20 else "b8aa94" if x + y < 33 else "8a7a66" if (x, y + 1) in husk else "5e5244")
    for k in range(4):
        paint(icon, [p for p in line((9 + k * 4, 7 + k), (13 + k * 3, 25 - k)) if p in husk], "7a6a58")
    split = line((18, 10), (21, 17)) + line((21, 17), (19, 22))
    for p in split:
        icon.colour.pop(p, None)
        icon.part.pop(p, None)
    return icon


@item("bat_wing")
def bat_wing():
    # A bat's leathery wing spread: bony fingers with dark membrane
    # scalloped between them.
    icon = Icon()
    wrist = (6, 8)
    tips = [(28, 6), (27, 15), (22, 24), (12, 27)]
    outline = [wrist] + [tips[0]]
    for a, b in zip(tips, tips[1:]):
        mid = ((a[0] + b[0]) / 2 - 3, (a[1] + b[1]) / 2 - 2)
        outline += [mid, b]
    outline += [(6, 20)]
    mem = poly(outline)
    part(icon, mem, "4a3a4e", lambda x, y: "7a6480" if x + y < 22 else "5a4660" if x + y < 34 else "3a2c40")
    for t in tips:
        tube(icon, [(wrist[0] + (t[0] - wrist[0]) * i / 20, wrist[1] + (t[1] - wrist[1]) * i / 20) for i in range(21)], 0.9, 0.6,
             ("e0d0d8", "b0a0b0", "7a6a7e", "4a3c4e"))
    claw = {(5, 6), (6, 6), (5, 5), (4, 4)}
    part(icon, claw, "3a3040", lambda x, y: "e0d0d8" if y < 6 else "8a7a8e")
    return icon


@item("lurker_tongue")
def lurker_tongue():
    # A long pink-grey lurker tongue, forked at the end, coiled once.
    icon = Icon()
    cols = ("ffe0e4", "e8a8b0", "c07a88", "8a5060")
    loop = [(12 + 6.5 * math.cos(a), 18 + 6.5 * math.sin(a)) for a in [math.pi * 0.5 + i * 2 * math.pi / 40 for i in range(41)]]
    tail = [(12 + i * 0.2, 24.5 + i * 0.12) for i in range(8)]
    tube(icon, tail[::-1] + loop, 2.4, 2.2, cols)
    out = bezier((18.5, 18), (24, 14), (25, 7), 20)
    tube(icon, out, 2.2, 1.3, cols)
    for d in (-1, 1):
        fork = [(25 + d * i * 0.6, 7 - i * 0.8) for i in range(6)]
        tube(icon, fork, 1.0, 0.6, cols)
    return icon


@item("scorpion_stinger")
def scorpion_stinger():
    # A scorpion's tail tip: a swollen amber bulb and a black hooked sting
    # with a bead of venom.
    icon = Icon()
    seg = tube(icon, [(4 + i * 0.6, 28 - i * 0.6) for i in range(10)], 2.6, 3.0, ("ffd890", "e0a040", "b07424", "7a4a14"))
    bulb = ell(15, 16, 6.5, 6)
    part(icon, bulb, "e0a040", dome(("ffe8b0", "f0b850", "c08028", "7a4a14"), 12, 13, 6.5, 6, hi=0.65, mid=0.05, lo=-0.5))
    tube(icon, bezier((19, 12), (24, 5), (28, 9), 25), 2.2, 0.5, ("6a5a5e", "3a3034", "2a2226", "1a1216"))
    drop = {(28, 11), (27, 12), (28, 12), (28, 13)}
    part(icon, drop, "9ae040", {(28, 11): "eaffc0", (27, 12): "b8f060", (28, 12): "9ae040", (28, 13): "5ea820"})
    return icon


@item("mummy_wrap")
def mummy_wrap():
    # A roll of old yellowed linen bandage, a loose end hanging, stained.
    icon = Icon()
    strip = {}
    for i, (x, y) in enumerate(bezier((9, 19), (6, 26), (12, 29), 30)):
        for d in range(3):
            strip[(round(x) + d, round(y))] = "efe4c4" if d == 0 else "d0c098" if d == 1 else "a8987a"
    part(icon, set(strip), "c8b890", strip)
    body = {(x, y) for y in range(6, 21) for x in range(4, 22)}
    body |= ell(4.5, 13, 2.2, 7.4)
    part(icon, body, "c8b890", lambda x, y: "f6ecd0" if y <= 7 else "e4d6b0" if y < 11 else "d4c49c" if y < 16 else "b0a07e" if y < 19 else "8e7e60")
    for x in range(6, 21, 4):
        paint(icon, line((x, 6), (x + 2, 20)), "b8a884")
    end = ell(22, 13, 5, 7.5)

    def tone(x, y):
        r = math.hypot((x + 0.5 - 22.5) / 5, (y + 0.5 - 13) / 7.5)
        a = math.atan2(y + 0.5 - 13, x + 0.5 - 22.5)
        if r > 0.86:
            return "8e7e60"
        return "b0a07e" if int(r * 6 + a / math.pi) % 2 else ("f6ecd0" if x < 22 else "e4d6b0")
    part(icon, end, "c8b890", tone)
    paint(icon, [(12, 10), (13, 10), (12, 11), (17, 16)], "a07a50")
    return icon


@item("wraith_cloth")
def wraith_cloth():
    # A tattered scrap of pale ghostly cloth, its ragged end fading away.
    icon = Icon()
    cloth = poly([(4, 5), (14, 3), (24, 6), (28, 12), (25, 17), (27, 24), (21, 21), (18, 27), (14, 22), (9, 26), (8, 19), (4, 21), (5, 13)])

    def tone(x, y):
        ph = math.sin(x * 0.8 + y * 0.12)
        if (x - 1, y) not in cloth or (x, y - 1) not in cloth:
            return "ffffff"
        return "f4f8ff" if ph > 0.45 else "dce4f4" if ph > -0.35 else "b0bcd8"
    part(icon, cloth, "b8c4dc", tone)
    _halo(icon, [(28, 26), (26, 28), (20, 29), (16, 29), (11, 28), (8, 28), (29, 20), (5, 23), (24, 26), (19, 24)], "c8d4ec")
    _halo(icon, [(30, 28), (14, 31), (7, 30)], "e8eefa")
    return icon


@item("crimson_plate")
def crimson_plate():
    # A shard of a Heartsworn Knight's armour: crimson plate broken jagged,
    # a gold trim along one edge, a red light still in its rivet.
    icon = Icon()
    pl = poly([(4, 8), (24, 5), (27, 9), (24, 14), (27, 19), (21, 22), (23, 27), (15, 24), (9, 27), (6, 21)])
    part(icon, pl, CRIM[2], lambda x, y: CRIM[0] if x + y < 18 else CRIM[1] if x + y < 30 else CRIM[2] if (x, y + 1) in pl and (x + 1, y) in pl else CRIM[3])
    trim = {(x, y) for (x, y) in pl if (x, y - 1) not in pl or (x, y - 2) not in pl}
    trim = {(x, y) for (x, y) in trim if y < 10}
    paint(icon, trim, lambda x, y: GOLD4[0] if (x, y - 1) not in pl and x < 14 else GOLD4[1] if (x, y - 1) not in pl else GOLD4[3])
    blob(icon, "e03048", 13.5, 15.5, 2, ("fff0b0", "ff7050", "e03048", "8a1830"))
    _halo(icon, [(11, 12), (17, 13), (13, 19)], "ff9070")
    return icon


@item("stone_heart")
def stone_heart():
    # A golem's heart: a heart shape carved from grey stone, a dim amber
    # light in a crack.
    icon = Icon()
    heart = ell(10.5, 11, 6.5, 6) | ell(21.5, 11, 6.5, 6) | poly([(4, 13), (28, 13), (16, 28)])
    part(icon, heart, "8a8692", lambda x, y: "d0ccd4" if x + y < 15 else "aaa6b2" if x + y < 28 else "8a8692" if x + y < 38 else "605c68")
    crack = line((16, 9), (14, 14)) + line((14, 14), (17, 18)) + line((17, 18), (15, 23))
    paint(icon, crack, lambda x, y: "ffd060" if 13 <= y <= 19 else "c08028")
    _halo(icon, [(16, 5), (12, 16)], "ffc060")
    return icon


@item("heartstone")
def heartstone():
    # Raw heartstone: a rough red crystal shaped like a heart, glowing.
    icon = Icon()
    heart = ell(10.5, 11, 6.5, 6) | ell(21.5, 11, 6.5, 6) | poly([(4, 13), (28, 13), (16, 28)])

    def tone(x, y):
        if x < 16 and y < 13:
            return "ffb0b8" if x + y < 17 else "ff6070"
        if x >= 16 and y < 13:
            return "e03048" if x + y < 31 else "b01e38"
        if x < 16:
            return "e03048" if y < 20 else "b01e38"
        return "8a1030" if y > 16 else "b01e38"
    part(icon, heart, "e03048", tone)
    paint(icon, [(9, 8), (10, 8), (9, 9)], "ffffff")
    _halo(icon, [(2, 10), (29, 11), (16, 30), (5, 22), (27, 21)], "ff8a94")
    return icon


# ================================================================ shards

def _shard_planes(icon, outline, planes, default, base):
    pix = poly(outline)
    polys = [(poly(p), c) for p, c in planes]

    def tone(x, y):
        for pp, c in polys:
            if (x, y) in pp:
                return c
        return default
    part(icon, pix, base, tone)
    return pix


@item("heart_shard")
def heart_shard():
    # A splinter of something vast: a sliver of glowing pink crystal.
    icon = Icon()
    _shard_planes(icon, [(7, 27), (9, 17), (22, 4), (26, 3), (24, 9), (14, 24)],
                  [([(9, 17), (22, 4), (26, 3), (16, 18), (7, 27)], "ffb4c4")], "e05a7a", "e05a7a")
    paint(icon, line((10, 22), (23, 6)), "fff0f4")
    paint(icon, [(14, 21), (18, 17), (22, 12)], "b02a50")
    _halo(icon, [(4, 26), (27, 1), (11, 13), (22, 15)], "ffb4c4")
    return icon


@item("rift_shard")
def rift_shard():
    # A shard from a rift gate: a cracked black-blue crystal with a blue
    # tear of light running through it.
    icon = Icon()
    _shard_planes(icon, [(9, 9), (17, 3), (24, 10), (23, 23), (15, 29), (8, 22)],
                  [([(9, 9), (17, 3), (15, 14), (8, 22)], "3e5a8a"), ([(17, 3), (24, 10), (15, 14)], "4a6aa0"),
                   ([(24, 10), (23, 23), (15, 29), (15, 14)], "1a2440")], "263458", "263458")
    tear = line((16, 6), (14, 13)) + line((14, 13), (17, 19)) + line((17, 19), (15, 26))
    paint(icon, tear, lambda x, y: "ffffff" if 11 <= y <= 15 else "8ad0ff")
    _halo(icon, [(5, 15), (27, 16), (18, 1)], "6ab0ff")
    return icon


@item("void_shard")
def void_shard():
    # A jagged violet shard of nothing, edges hazy, a star inside.
    icon = Icon()
    _shard_planes(icon, [(8, 24), (6, 14), (12, 10), (14, 3), (19, 9), (25, 6), (24, 16), (19, 27)],
                  [([(6, 14), (12, 10), (14, 3), (19, 9), (15, 16)], VIOL6[2]), ([(19, 9), (25, 6), (24, 16), (15, 16)], VIOL6[3])],
                  VIOL6[4], VIOL6[3])
    paint(icon, [(15, 16)], "fff4c0")
    paint(icon, [(14, 16), (16, 16), (15, 15), (15, 17)], "c8a0f8")
    _halo(icon, [(4, 14), (26, 4), (21, 28), (5, 25), (27, 17), (12, 1)], "8a62c8")
    return icon


@item("void_crystal")
def void_crystal():
    # A cluster of deep violet void crystals on a black base, glowing.
    icon = Icon()
    cols = VIOL6
    crystal(icon, cols, 5, 6, 10, 24, lean=-2)
    crystal(icon, cols, 20, 6, 9, 24, lean=2)
    crystal(icon, cols, 11, 8, 3, 24)
    base = {(x, y) for (x, y) in ell(16, 26, 13, 4.5)}
    part(icon, base, "2a2430", lambda x, y: "4a4250" if y < 25 else "2a2430" if y < 28 else "1a161e")
    _halo(icon, [(3, 12), (28, 10), (16, 0), (9, 4), (24, 4)], "c8a0f8")
    return icon


# ================================================================ magic

@item("cultist_sigil")
def cultist_sigil():
    # A cultist's sigil: a bone disc carved with an eye inside a broken
    # circle, hung from a black cord.
    icon = Icon()
    cord = set(line((11, 8), (16, 2))) | set(line((21, 8), (16, 2))) | {(16, 1), (15, 2), (17, 2)}
    part(icon, cord, "2a2430", lambda x, y: "5a5260" if x <= 16 else "3a3440")
    disc = ell(16, 18, 12, 12)
    part(icon, disc, BONE4[2], dome(BONE4, 12, 14, 12, 12, hi=0.75, mid=0.1, lo=-0.55))
    ring = ell(16, 18, 9.5, 9.5) - ell(16, 18, 8.2, 8.2)
    paint(icon, [(x, y) for (x, y) in ring if not (x > 20 and y < 14) and not (x < 12 and y > 22)], "6a5a48")
    eye = {(x, y) for y in range(14, 23) for x in range(9, 24) if abs(y + 0.5 - 18.5) <= 4.2 - abs(x + 0.5 - 16) * 0.62}
    paint(icon, eye, "f8f0e0")
    paint(icon, [(x, y) for (x, y) in eye if (x, y - 1) not in eye or (x, y + 1) not in eye], "6a5a48")
    iris = ell(16, 18.5, 2.6, 2.6) & eye
    paint(icon, iris, lambda x, y: "c070d8" if x + y < 33 else "8a3aa0")
    paint(icon, [(15, 18), (16, 18), (15, 19), (16, 19)], "2a1238")
    paint(icon, [(14, 17)], "ffffff")
    return icon


@item("boss_trophy")
def boss_trophy():
    # A gold cup on a stepped base, two handles, a red stone, for proof that
    # something great fell.
    icon = Icon()
    for side in (-1, 1):
        h = ell(16 + side * 10, 10, 3.5, 4) - ell(16 + side * 10, 10, 1.6, 2)
        h = {(x, y) for (x, y) in h if (x - 16) * side > 7}
        part(icon, h, GOLD4[2], lambda x, y: GOLD4[1] if x < 16 and y < 11 else GOLD4[2] if x < 16 else GOLD4[3])
    cup = {(x, y) for y in range(4, 17) for x in range(32) if abs(x + 0.5 - 16) <= 8.5 - max(0, y - 9) * 0.9}
    part(icon, cup, GOLD4[2], cyl(GOLD4, 7, 24))
    paint(icon, [(x, 4) for x in range(8, 25)], GOLD4[0])
    stem = {(x, y) for y in range(17, 23) for x in range(14, 18)}
    part(icon, stem, GOLD4[2], lambda x, y: GOLD4[1] if x < 16 else GOLD4[3])
    for k, (y0, w) in enumerate(((23, 6), (25, 8), (27, 10))):
        st = {(x, y) for y in (y0, y0 + 1) for x in range(16 - w, 16 + w)}
        part(icon, st, "6a4428", lambda x, y, y0=y0: "a87850" if y == y0 else "6a4428" if x < 20 else "4a2e1a")
    blob(icon, "e03048", 15.5, 10, 2, ("ffd0d4", "ff5a6a", "d02840", "8a1430"))
    icon.sparkle(27, 3)
    return icon


@item("essence")
def essence():
    # A bead of what keeps the dead moving: a pale green-white flame in a
    # tiny stoppered phial.
    icon = Icon()
    cork = {(x, y) for y in range(3, 8) for x in range(13, 19)}
    part(icon, cork, "9a6a40", lambda x, y: "c89a68" if x == 13 or y == 3 else "6e4a2c" if x == 18 else "9e7246")
    neck = {(x, y) for y in range(8, 12) for x in range(13, 19)}
    glass = neck | {(x, y) for y in range(12, 29) for x in range(32) if abs(x + 0.5 - 16) <= 8 - max(0, 15 - y) * 1.3 and not (y == 28 and abs(x + 0.5 - 16) > 6)}
    part(icon, glass, "a8c8d0", lambda x, y: "eef8fc" if x <= 9 or (x == 13 and y < 12) else "7ea4b0" if x >= 22 or y == 28 or (x == 18 and y < 12) else "c8e0e6")
    flame = {(x, y) for y in range(15, 27) for x in range(11, 21) if abs(x + 0.5 - 16) <= (y - 14) * 0.55 and abs(x + 0.5 - 16) <= 4.4 - max(0, y - 23) * 1.2}
    paint(icon, flame, lambda x, y: "ffffff" if abs(x + 0.5 - 16) < 1.2 and y > 19 else "c8ffd8" if abs(x + 0.5 - 16) < 2.5 else "7ae0a0")
    paint(icon, [(10, 14), (10, 15), (10, 16)], "ffffff")
    return icon


@item("enchanted_dust")
def enchanted_dust():
    # A small heap of shimmering silver-violet dust, sparkles rising.
    icon = Icon()
    heap = {(x, y) for y in range(14, 29) for x in range(2, 30) if abs(x + 0.5 - 16) <= (y - 13) * 1.05}

    def tone(x, y):
        v = (16 - x) * 0.08 - (y - 20) * 0.02
        h = (x * 7 + y * 13) % 11
        if h == 0:
            return "ffffff"
        if h == 1:
            return "8a74b8"
        return "e8e0fc" if v > 0.5 else "c8bcf0" if v > -0.1 else "a090d0" if v > -0.6 else "7a68ac"
    part(icon, heap, "a090d0", tone)
    _halo(icon, [(16, 10), (11, 8), (21, 7), (15, 4), (19, 12)], "e8e0fc")
    icon.sparkle(23, 3)
    icon.sparkle(8, 5)
    return icon

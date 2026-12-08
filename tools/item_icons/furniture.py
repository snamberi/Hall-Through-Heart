"""Things to place: furniture, workstations, lights, farm and defence pieces,
and the kits and rootlings, each drawn by hand (hand.py), seen a little
from above and in front: a bright top face, a lit front, the right side
in shade."""
import math

from icon_kit import Icon
from item_icons import item
from hand import (H, part, paint, poly, line, ell, lit, dome, cyl, bezier, blob, tube, lumps, leaf,
                  LEAFG, DEEPG, GOLDC)

# five tones per material: top-face shine, top face, front, side, dark
WOODF = ("f0c890", "d8a468", "b07a46", "8a5a32", "5e3a20")
DARKF = ("c09068", "9a6a46", "7a5236", "5a3a24", "3a2416")
PALEF = ("fff6e0", "f0e0b8", "d8c090", "b09a6a", "7a6648")
STONEF = ("eceaf0", "c8c6d0", "a2a0ac", "7c7a88", "56545f")
DARKSTONEF = ("a8a8b8", "84849a", "66667a", "4c4c5e", "34343f")
IRONF = ("b8c0cc", "8a92a2", "646a7a", "464a58", "2c2e38")
GOLDF = ("fff0b0", "f6d870", "e0a838", "b87e28", "7a4a18")
REDF = ("ff9a9a", "e04a52", "b8303e", "8a1e2e", "5a1020")
BLUEF = ("a8c8f0", "5a8ad0", "3e66b0", "2c4a88", "1c3060")
CREAMF = ("ffffff", "f6f2ea", "e4dccc", "c4b8a4", "8e8270")
STRAWF = ("fff0a8", "f0d070", "d8b050", "b08a38", "7a5a20")
CLAYF = ("f8b080", "e0844a", "c0662e", "944a20", "602c12")
SOILF = ("8a6444", "6a4a30", "54382a", "3e2a1e", "2a1c14")
ROOTF = ("e8c898", "c89a68", "a07448", "7a5434", "52361e")

FIRE = ("fff8d0", "ffd860", "ff9a30", "e85a28", "a82a18")


def _hash(x, y, n):
    return (((x * 73856093) ^ (y * 19349663)) >> 3) % n


def _halo(icon, pts, colour):
    for (x, y) in pts:
        if 0 <= x < 32 and 0 <= y < 32 and (x, y) not in icon.colour:
            icon.put(x, y, H(colour), part=False)
            icon.no_outline.add((x, y))


def _box(icon, x0, x1, yt, yf, yb, cols, side=0, planks=0, top_planks=0, grain=True, base=None, top_tone=None, front_tone=None):
    """A box seen a little from above: the top face from row yt down to
    yf - 1 (slanting `side` pixels to the right as it goes back), the front
    from yf to yb, and a side face `side` pixels wide in shade. `planks`
    marks a seam every so many rows on the front, `top_planks` every so
    many columns on the top. Returns the (top, front, side) pixel sets."""
    top, front, sid = set(), set(), set()
    h = max(yf - yt, 1)
    for y in range(yt, yf):
        s = round(side * (yf - y) / h)
        top |= {(x + s, y) for x in range(x0, x1 + 1)}
    front = {(x, y) for y in range(yf, yb + 1) for x in range(x0, x1 + 1)}
    for k in range(1, side + 1):
        up = round(k * h / side)
        sid |= {(x1 + k, y) for y in range(yf - up, yb - up + 1)}
    pix = {}
    for (x, y) in top:
        c = cols[0] if y == yf - 1 else cols[1]
        if top_planks and (x - x0 - round(side * (yf - y) / h)) % top_planks == top_planks - 1:
            c = cols[2]
        if grain and c == cols[1] and _hash(x, y, 11) == 0:
            c = cols[2]
        pix[(x, y)] = top_tone(x, y) if top_tone else c
    for (x, y) in front:
        c = cols[1] if x == x0 else cols[3] if x == x1 and not side else cols[2]
        if planks and (y - yf) % planks == planks - 1 and y != yb:
            c = cols[3]
        elif grain and c == cols[2] and _hash(x, y, 9) == 0:
            c = cols[3]
        pix[(x, y)] = front_tone(x, y) if front_tone else c
    for (x, y) in sid:
        c = cols[4] if x == x1 + side else cols[3]
        if planks and (y - yf + (x - x1) * h // max(side, 1)) % planks == planks - 1:
            c = cols[4]
        pix[(x, y)] = c
    part(icon, set(pix), base or cols[2], pix)
    return top, front, sid


def _post(icon, x0, x1, y0, y1, cols, base=None):
    """An upright member lit from the left (cols as _box)."""
    pix = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}
    w = x1 - x0
    return part(icon, pix, base or cols[2], lambda x, y: cols[0] if y == y0 and w > 0 else cols[1] if x == x0 else cols[3] if x == x1 else cols[2])


def _rail(icon, x0, x1, y0, y1, cols, base=None):
    """A lying member: its upper row lit, its lower row dark."""
    pix = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}
    return part(icon, pix, base or cols[2], lambda x, y: cols[1] if y == y0 else cols[3] if y == y1 else cols[2])


def _flame(icon, x, yb, h, w=3.0):
    """A tongue of fire standing on row yb: a white-gold core in orange in
    red, its tip leaning a little to the right, a spark above."""
    pts = bezier((x, yb), (x - 0.5, yb - h * 0.6), (x + 0.8, yb - h), 20)
    pix = {}
    for y in range(max(0, yb - h - 1), yb + 1):
        for px in range(int(x - w - 1), int(x + w + 2)):
            t = (yb - y) / h
            if t > 1.0:
                continue
            cx = pts[min(int(t * 20), 20)][0]
            half = w * (1 - t) ** 0.8 * min(1.0, 0.45 + t * 2.2)
            d = abs(px + 0.5 - cx - 0.5)
            if d <= half + 0.2:
                r = d / max(half, 0.6)
                c = FIRE[0] if r < 0.35 and t < 0.55 else FIRE[1] if r < 0.6 and t < 0.75 else FIRE[2] if r < 0.85 else FIRE[3]
                pix[(px, y)] = c
    part(icon, set(pix), FIRE[2], pix)
    _halo(icon, [(round(x + 1), yb - h - 2), (round(x - 1), yb - h - 4)], "ffc070")
    return pix


def _glow(icon, cx, cy, r, colour):
    """Loose glow pixels in a ring round a light."""
    pts = []
    for k in range(10):
        a = k * math.pi / 5 + 0.3
        pts.append((round(cx + math.cos(a) * r), round(cy + math.sin(a) * r * 0.9)))
    _halo(icon, [p for i, p in enumerate(pts) if i % 2 == 0], colour)


def _stones(cols, x0, y0, bw=6, bh=4):
    """Tone a face of laid stone blocks: each block lit on its upper-left
    edge and shaded on its lower-right, mortar between."""
    def tone(x, y):
        row = (y - y0) // bh
        off = (bw // 2) * (row % 2)
        u = (x - x0 + off) % bw
        v = (y - y0) % bh
        if v == bh - 1 or u == bw - 1:
            return cols[4]
        if v == 0 or u == 0:
            return cols[1]
        if v == bh - 2 or u == bw - 2:
            return cols[3]
        return cols[2] if _hash(x // bw + row, row, 3) else cols[1]
    return tone


# ============================================================ workstations

@item("anvil")
def anvil():
    # A blacksmith's anvil: a horn to the left, a flat bright face, a waist,
    # a wide foot, on a stump.
    icon = Icon()
    stump = {(x, y) for y in range(23, 31) for x in range(8, 25)}
    part(icon, stump, WOODF[2], cyl(("f0c890", "d8a468", "b07a46", "6e4628"), 8, 24))
    rings = ell(16, 23, 8.5, 2.2)
    part(icon, rings, WOODF[1], lambda x, y: WOODF[0] if (round(math.hypot((x - 16) / 8.5, (y - 23) / 2.2) * 3) % 2 == 0) else WOODF[1])
    foot = poly([(8, 22), (24, 22), (22, 19), (10, 19)])
    waist = {(x, y) for y in range(14, 19) for x in range(12, 21)}
    head = poly([(6, 9), (27, 9), (28, 10), (26, 14), (9, 14), (6, 12)])
    horn = poly([(1, 9), (7, 9), (8, 13), (4, 11)])
    face = {(x, 8) for x in range(5, 27)} | {(x, 7) for x in range(6, 26)}
    body = foot | waist | head | horn | face

    def tone(x, y):
        if y <= 7:
            return IRONF[0] if x < 20 else IRONF[1]
        if y == 8:
            return "e4e8f0" if x < 22 else IRONF[0]
        if (x, y) in horn:
            return IRONF[1] if y <= 10 else IRONF[3]
        t = cyl(("dce2ec", "8a92a2", "5a6070", "3a3e4a"), 9 if y < 14 else 12 if y < 19 else 8, 27 if y < 14 else 20 if y < 19 else 24)(x, y)
        if y == 13 or y == 21:
            return IRONF[4]
        return t
    part(icon, body, IRONF[2], tone)
    paint(icon, [(22, 10), (23, 10)], IRONF[4])
    return icon


@item("furnace")
def furnace():
    # A squat stone furnace, its arched mouth bright with fire, a chimney
    # smoking.
    icon = Icon()
    _box(icon, 20, 24, 3, 5, 12, STONEF, side=0, grain=False)
    top, front, side = _box(icon, 3, 26, 9, 12, 30, STONEF, side=3, grain=False,
                            front_tone=_stones(STONEF, 3, 12, 6, 4))
    mouth = {(x, y) for (x, y) in ell(15, 22, 6, 6) if y >= 18} | {(x, y) for y in range(22, 30) for x in range(9, 22)}
    part(icon, mouth, "2a1410", lambda x, y: "5a2414" if y < 20 else "3a1a10" if x > 18 else "7a3418" if y > 26 else "4a2014")
    _rail(icon, 8, 22, 29, 30, STONEF)
    _flame(icon, 13, 28, 7, 2.6)
    _flame(icon, 18, 28, 5, 2.0)
    _halo(icon, [(21, 1), (23, 0), (25, 2), (20, 0)], "d0ccd8")
    return icon


@item("crafting_table")
def crafting_table():
    # A sturdy workbench: a thick top with a saw, a hammer and a plane on
    # it, a shelf of planks below.
    icon = Icon()
    for x in (4, 25):
        _post(icon, x, x + 2, 17, 30, DARKF)
    _rail(icon, 4, 27, 24, 25, WOODF)
    _box(icon, 6, 25, 21, 23, 23, PALEF, side=0, top_planks=6)
    _box(icon, 2, 29, 9, 13, 16, WOODF, side=0, planks=0, top_planks=7)
    saw = poly([(5, 8), (14, 8), (14, 10), (6, 11)])
    part(icon, saw, IRONF[1], lambda x, y: IRONF[0] if y == 8 else IRONF[3] if y == 11 or (x % 2 == 0 and y == 10) else IRONF[1])
    _post(icon, 14, 16, 7, 10, DARKF)
    handle = set(line((18, 11), (24, 5))) | set(line((19, 11), (25, 5)))
    part(icon, handle, WOODF[2], lambda x, y: WOODF[1] if (x + y) % 2 else WOODF[3])
    head = {(x, y) for y in range(3, 7) for x in range(22, 27)}
    part(icon, head, IRONF[2], lambda x, y: IRONF[0] if y == 3 else IRONF[4] if x == 26 or y == 6 else IRONF[1])
    return icon


@item("storage_chest")
def storage_chest():
    # A wooden chest bound with iron, a domed lid and a brass lock.
    icon = Icon()
    _box(icon, 3, 28, 15, 15, 29, WOODF, planks=5)
    lid = {(x, y) for (x, y) in ell(15.5, 15, 13, 9) if y < 15 and 3 <= x <= 28}

    def lid_tone(x, y):
        c = WOODF[0] if y < 9 else WOODF[1] if y < 12 else WOODF[2]
        if x >= 26:
            c = WOODF[3]
        if (y - 6) % 4 == 3 and 3 < x < 28:
            c = WOODF[3]
        return c
    part(icon, lid, WOODF[2], lid_tone)
    paint(icon, [(x, 14) for x in range(3, 29)], WOODF[4])
    for x in (6, 24):
        band = {(xx, y) for (xx, y) in lid | {(a, b) for b in range(15, 30) for a in range(3, 29)} if x <= xx <= x + 2}
        part(icon, band, IRONF[2], lambda xx, y, x=x: IRONF[0] if xx == x and y < 15 else IRONF[1] if xx == x else IRONF[3] if xx == x + 2 else IRONF[2])
        paint(icon, [(x + 1, 18), (x + 1, 25)], IRONF[4])
    plate = {(x, y) for y in range(13, 20) for x in range(13, 19)}
    part(icon, plate, GOLDF[2], lambda x, y: GOLDF[0] if (x == 13 or y == 13) else GOLDF[3] if x == 18 or y == 19 else GOLDF[1])
    paint(icon, [(15, 15), (16, 15), (15, 16), (16, 16), (16, 17)], "3a2414")
    paint(icon, [(15, 17)], "5a3a20")
    return icon


@item("bookshelf")
def bookshelf():
    # A tall shelf of books in many colours, one leaning, a candle on top.
    icon = Icon()
    _box(icon, 3, 26, 5, 7, 30, DARKF, side=3, grain=False)
    books = (("e86a72", "b8404a", "7a2030"), ("8aa8e8", "4a6ab0", "2c3e78"), ("8ad070", "5a9a4a", "34642a"),
             ("f8d070", "d8a040", "9a6a20"), ("c08ae8", "8a4ab0", "5a2a78"), ("f0a070", "c86a3a", "8a3e1e"),
             ("e8e0d0", "c8bca4", "8e826c"))
    for k, y0 in enumerate((9, 19)):
        back = {(x, y) for y in range(y0, y0 + 9) for x in range(5, 25)}
        part(icon, back, "2a1a10", lambda x, y: "1e120a" if y < y0 + 2 else "2e1c12")
        x = 5
        i = k * 3
        while x < 24:
            col = books[i % len(books)]
            w = 2 + (i + k) % 2
            h = 8 - (i * 5) % 3
            if x + w > 24:
                break
            if k == 1 and i == 7:
                lean = set()
                for yy in range(h):
                    s = yy // 3
                    lean |= {(x + s + j, y0 + 8 - yy) for j in range(w)}
                part(icon, lean, col[1], lambda px, py, c=col: c[0] if (px + py) % 4 == 0 else c[1])
                x += w + 3
            else:
                bk = {(xx, yy) for yy in range(y0 + 9 - h, y0 + 9) for xx in range(x, x + w)}
                part(icon, bk, col[1], lambda px, py, x=x, w=w, c=col, top=y0 + 9 - h: c[0] if px == x else c[2] if px == x + w - 1 else c[1])
                paint(icon, [(xx, y0 + 9 - h + 2) for xx in range(x, x + w)], GOLDF[2])
                x += w
            i += 1
        _rail(icon, 4, 25, y0 + 9, y0 + 9, DARKF)
    _post(icon, 3, 4, 7, 30, DARKF)
    _post(icon, 25, 26, 7, 30, DARKF)
    candle = {(x, y) for y in range(1, 6) for x in range(8, 11)}
    part(icon, candle, CREAMF[2], lambda x, y: CREAMF[0] if x == 8 else CREAMF[3] if x == 10 else CREAMF[1])
    _halo(icon, [(9, 0)], "ffd060")
    return icon


@item("cupboard")
def cupboard():
    # A painted cupboard with two doors, round knobs and plates on top.
    icon = Icon()
    paintf = ("c8e0f4", "8ab0d4", "6a8eb4", "4e6e94", "344c6a")
    for x in (8, 16, 24):
        pl = ell(x, 5, 3.4, 3.4)
        part(icon, pl, CREAMF[2], lambda px, py, x=x: CREAMF[0] if (px - x) + (py - 5) < -2 else "8ab0d4" if math.hypot(px - x, py - 5) < 1.6 else CREAMF[3] if (px - x) + (py - 5) > 2 else CREAMF[1])
    _box(icon, 3, 26, 7, 9, 30, paintf, side=3, grain=False)
    for x0 in (5, 15):
        door = {(x, y) for y in range(11, 28) for x in range(x0, x0 + 9)}
        part(icon, door, paintf[2], lambda x, y, x0=x0: paintf[1] if x == x0 or y == 11 else paintf[3] if x == x0 + 8 or y == 27 else
             paintf[3] if (x in (x0 + 2,) and 13 <= y <= 25) or (y == 13 and x0 + 2 <= x <= x0 + 6) else
             paintf[0] if (x == x0 + 6 and 13 <= y <= 25) or (y == 25 and x0 + 2 <= x <= x0 + 6) else paintf[2])
    for x in (12, 17):
        blob(icon, GOLDF[2], x, 19, 1.1, GOLDF[:1] + GOLDF[1:4])
    return icon


# ================================================================== homes

@item("bed")
def bed():
    # A wooden bed with a white pillow and a red quilt turned down.
    icon = Icon()
    _post(icon, 2, 5, 5, 30, WOODF)
    head = {(x, y) for (x, y) in ell(3.5, 6, 3, 3)}
    part(icon, head, WOODF[1], lambda x, y: WOODF[0] if x + y < 9 else WOODF[2])
    _post(icon, 26, 29, 14, 30, WOODF)
    _box(icon, 6, 25, 15, 17, 25, CREAMF, grain=False)
    pillow = ell(10, 13, 4.5, 3)
    part(icon, pillow, CREAMF[2], dome(CREAMF[:4], 9, 12, 4.5, 3, hi=0.4, mid=-0.1, lo=-0.6))
    quilt_top = {(x, y) for y in range(12, 17) for x in range(14, 26)}
    quilt_front = {(x, y) for y in range(17, 26) for x in range(14, 26)}

    def q(x, y):
        if y < 17:
            c = REDF[1] if y < 15 else REDF[2]
            if (x - 14) % 4 == 3:
                c = REDF[3]
            return c
        c = REDF[2] if x < 24 else REDF[3]
        if (x - 14) % 4 == 3:
            c = REDF[3] if x < 24 else REDF[4]
        if y == 25:
            c = REDF[4]
        return c
    part(icon, quilt_top | quilt_front, REDF[2], q)
    fold = {(x, y) for y in (12, 13) for x in range(14, 26)}
    part(icon, fold, CREAMF[2], lambda x, y: CREAMF[0] if y == 12 else CREAMF[2])
    _rail(icon, 6, 25, 26, 27, WOODF)
    return icon


@item("chair")
def chair():
    # A wooden chair with a slatted back and a red cushion.
    icon = Icon()
    for x in (8, 22):
        _post(icon, x, x + 1, 2, 30, WOODF)
    for y in (4, 8, 12):
        _rail(icon, 10, 21, y, y + 1, WOODF)
    _box(icon, 6, 25, 15, 19, 20, WOODF, top_planks=0)
    cushion = {(x, y) for (x, y) in ell(15.5, 16.5, 9, 2.8)}
    part(icon, cushion, REDF[2], dome(REDF[:4], 13, 15.5, 9, 2.8, hi=0.55, mid=0.0, lo=-0.55))
    paint(icon, [(15, 16), (16, 16)], REDF[3])
    for x in (6, 24):
        _post(icon, x, x + 1, 21, 30, DARKF)
    _rail(icon, 8, 23, 25, 25, DARKF)
    return icon


@item("bench")
def bench():
    # A long plank bench on two splayed legs.
    icon = Icon()
    for (x, d) in ((5, -1), (24, 1)):
        leg = poly([(x, 16), (x + 3, 16), (x + 3 + d * 2, 28), (x + d * 2, 28)])
        part(icon, leg, DARKF[2], lambda px, py, x=x, d=d: DARKF[1] if px <= x + d * (py - 16) / 6 else DARKF[3])
    _rail(icon, 6, 26, 22, 23, DARKF)
    _box(icon, 1, 30, 9, 13, 16, WOODF, top_planks=0)
    paint(icon, [(x, 11) for x in range(1, 31) if x % 9 != 4], WOODF[2])
    for x in (4, 27):
        paint(icon, [(x, 14)], DARKF[4])
    return icon


@item("dining_table")
def dining_table():
    # A table laid with a white cloth, a candle and a bowl of fruit.
    icon = Icon()
    for x in (5, 25):
        _post(icon, x, x + 2, 19, 30, DARKF)
    top = {(x, y) for y in range(10, 14) for x in range(2, 30)}
    drape = poly([(2, 14), (29, 14), (30, 20), (26, 21), (22, 20), (18, 21), (14, 20), (10, 21), (6, 20), (1, 21)])

    def cloth(x, y):
        if y < 14:
            return CREAMF[0] if y == 13 else CREAMF[1]
        k = x % 4
        return CREAMF[1] if k == 0 else CREAMF[2] if k in (1, 3) else CREAMF[3]
    part(icon, top | drape, CREAMF[2], cloth)
    candle = {(x, y) for y in range(3, 11) for x in range(6, 9)}
    part(icon, candle, CREAMF[2], lambda x, y: "fff4d8" if x == 6 else "d8c8a0" if x == 8 else "f4e8c8")
    _halo(icon, [(7, 1), (7, 2)], "ffd060")
    bowl = {(x, y) for (x, y) in ell(21, 10, 6, 3) if y >= 9}
    part(icon, bowl, WOODF[2], lambda x, y: WOODF[1] if x < 20 else WOODF[3])
    for (x, y, c) in ((18, 7, REDF), (24, 7, GOLDF), (21, 5, ("c0ec80", "7cc04a", "4a9030", "2c5c22", "1c3c14"))):
        blob(icon, c[2], x, y, 2.4, (c[0], c[1], c[2], c[3]))
    return icon


@item("rug")
def rug():
    # A woven red rug with a gold diamond border pattern and tassels.
    icon = Icon()
    red = ("d85a5a", "b83e44", "9a2c38", "6e1e2a")
    gold = ("f8d870", "d8a040", "a87420")

    def tone(x, y):
        bx, by = min(x - 3, 28 - x), min(y - 7, 25 - y)
        b = min(bx, by)
        if b == 0:
            return red[3]
        if b in (2, 3):
            u = (x + y) % 4 if bx > by else (x - y) % 4
            return gold[0] if u == 0 else gold[1] if u in (1, 3) else red[2]
        d = abs(x - 15.5) + abs(y - 16) * 1.4
        if d < 3.5:
            return gold[0] if x < 16 and y < 16 else gold[1]
        if d < 5.5:
            return red[3]
        if d < 7:
            return gold[2]
        c = red[1] if (x + 2 * y) % 5 else red[2]
        return c
    rug = {(x, y) for y in range(7, 26) for x in range(3, 29)}
    part(icon, rug, red[1], tone)
    fringe = {(x, y) for x in range(4, 28, 2) for y in (4, 5, 6, 26, 27, 28)}
    part(icon, fringe, "e8d8b0", lambda x, y: "fff4d8" if y in (4, 26) else "d8c498")
    return icon


@item("fireplace")
def fireplace():
    # A stone hearth with a wooden mantel and a log fire in it.
    icon = Icon()
    _box(icon, 2, 27, 8, 8, 30, STONEF, side=0, grain=False, front_tone=_stones(STONEF, 2, 8, 6, 4))
    _box(icon, 1, 28, 4, 6, 8, DARKF, side=0)
    mouth = {(x, y) for (x, y) in ell(15, 18, 7, 6) if y < 18} | {(x, y) for y in range(18, 31) for x in range(8, 23)}
    part(icon, mouth, "2a1410", lambda x, y: "1e0e0a" if y < 16 else "4a2014" if y > 25 else "2e1610")
    for (a, b) in (((9, 28), (21, 26)), ((10, 26), (21, 29))):
        tube(icon, [(a[0] + (b[0] - a[0]) * t / 10, a[1] + (b[1] - a[1]) * t / 10) for t in range(11)], 1.3, 1.3,
             ("c8925a", "8a5a32", "5e3a20", "3a2414"))
    _flame(icon, 15, 26, 9, 3.4)
    _flame(icon, 11, 26, 5, 2.0)
    _flame(icon, 19, 26, 6, 2.0)
    candle = {(x, y) for y in range(0, 4) for x in range(4, 6)}
    part(icon, candle, CREAMF[2], lambda x, y: CREAMF[0] if x == 4 else CREAMF[2])
    pot = ell(24, 2, 2.4, 2)
    part(icon, pot, CLAYF[2], dome(CLAYF[:4], 23, 1, 2.4, 2))
    return icon


@item("candles")
def candles():
    # Three church candles of different heights on a brass dish, wax
    # dripping.
    icon = Icon()
    dish = ell(16, 27, 13.5, 3.6)
    part(icon, dish, GOLDF[2], lambda x, y: GOLDF[0] if y < 26 and x < 14 else GOLDF[1] if y < 27 else GOLDF[2] if y < 29 else GOLDF[3])
    inner = ell(16, 26.4, 11, 2.2)
    paint(icon, inner, lambda x, y: GOLDF[2] if y < 26 else GOLDF[1])
    wax = ("ffffff", "fbf4e4", "eadcbe", "c8b48e")
    for (x, h) in ((9, 10), (16, 16), (23, 7)):
        body = {(px, py) for py in range(26 - h, 27) for px in range(x - 2, x + 3)}
        part(icon, body, wax[2], lambda px, py, x=x: wax[0] if px == x - 2 else wax[1] if px == x - 1 or px == x else wax[2] if px == x + 1 else wax[3])
        paint(icon, [(x - 2, 27 - h), (x - 2, 28 - h), (x - 2, 29 - h), (x + 1, 27 - h), (x + 1, 28 - h)], wax[0])
        paint(icon, [(px, 26 - h) for px in range(x - 1, x + 2)], wax[3])
        _flame(icon, x, 25 - h, 5, 1.6)
    return icon


@item("torch")
def torch():
    # A wall torch: a wrapped wooden handle in an iron bracket, flaming.
    icon = Icon()
    handle = poly([(14, 12), (18, 12), (17, 30), (15, 30)])
    part(icon, handle, WOODF[2], lambda x, y: WOODF[1] if x <= 15 else WOODF[3] if x >= 17 else WOODF[2])
    wrap = {(x, y) for y in range(10, 15) for x in range(13, 20)}
    part(icon, wrap, "8a6a40", lambda x, y: "c8a070" if (x + y) % 3 == 0 else "8a6a40" if x < 18 else "5e4428")
    _box(icon, 10, 21, 17, 18, 20, IRONF, grain=False)
    plate = {(x, y) for y in range(15, 24) for x in range(24, 27)}
    part(icon, plate, IRONF[2], lambda x, y: IRONF[1] if x == 24 else IRONF[3])
    paint(icon, [(25, 16), (25, 22)], IRONF[4])
    _flame(icon, 16, 10, 9, 3.6)
    return icon


@item("lantern_post")
def lantern_post():
    # A black iron lamp post with a hooked arm and a glowing lantern.
    icon = Icon()
    ironb = ("8a8e9e", "5e6272", "44485a", "30323f", "1e1f28")
    _post(icon, 6, 8, 4, 28, ironb)
    _box(icon, 3, 11, 27, 28, 30, ironb, grain=False)
    arm = set(line((8, 5), (19, 5))) | {(9, 6), (10, 7)}
    part(icon, arm, ironb[2], lambda x, y: ironb[1])
    hook = {(19, 6), (19, 7)}
    part(icon, hook, ironb[2], lambda x, y: ironb[2])
    cap = poly([(14, 10), (19, 7), (24, 10)])
    part(icon, cap, ironb[2], lambda x, y: ironb[1] if x < 19 else ironb[3])
    glass = {(x, y) for y in range(11, 19) for x in range(15, 24)}

    def g(x, y):
        if x in (15, 19, 23) or y in (11, 18):
            return ironb[2] if x != 23 else ironb[3]
        d = math.hypot(x - 18.5, y - 14.5)
        return "fffbe0" if d < 1.6 else "ffe080" if d < 3.2 else "f0b040"
    part(icon, glass, ironb[2], g)
    _box(icon, 15, 23, 19, 19, 20, ironb, grain=False)
    _glow(icon, 19, 14.5, 7.5, "ffe8a0")
    return icon


@item("brazier")
def brazier():
    # An iron bowl on three legs, heaped with burning coals.
    icon = Icon()
    ironb = ("8a8e9e", "5e6272", "44485a", "30323f", "1e1f28")
    for (a, b) in (((10, 20), (5, 30)), ((22, 20), (27, 30)), ((16, 21), (16, 30))):
        pix = set(line(a, b)) | {(x + 1, y) for (x, y) in line(a, b)}
        part(icon, pix, ironb[2], lambda x, y, a=a: ironb[1] if (x - a[0]) * 2 < (y - a[1]) * (1 if a[0] < 16 else -1) + 1 else ironb[3])
    bowl = poly([(3, 14), (29, 14), (25, 21), (7, 21)])
    part(icon, bowl, ironb[2], lambda x, y: ironb[0] if y == 14 else ironb[1] if x < 12 else ironb[2] if x < 22 else ironb[3])
    paint(icon, [(x, 17) for x in range(4, 29)], ironb[4])
    coals = ell(16, 13, 11, 3)
    part(icon, coals, "8a2a14", lambda x, y: "ffd060" if _hash(x, y, 5) == 0 else "e85a28" if (x + y) % 3 else "6a1e10")
    _flame(icon, 11, 13, 7, 2.6)
    _flame(icon, 19, 13, 10, 3.2)
    _flame(icon, 25, 13, 4, 1.6)
    return icon


@item("potted_plant")
def potted_plant():
    # A terracotta pot with a leafy fern spilling over.
    icon = Icon()
    for (tip, w, bend, c) in (((3, 15), 2.4, 2, DEEPG), ((29, 15), 2.4, -2, DEEPG), ((5, 6), 2.6, 1.5, LEAFG),
                              ((27, 6), 2.6, -1.5, LEAFG), ((11, 1), 2.6, 1, LEAFG), ((21, 1), 2.6, -1, LEAFG), ((16, 2), 2.4, 0, DEEPG)):
        leaf(icon, (16, 17), tip, w, cols=c, bend=bend)
    pot = poly([(8, 19), (24, 19), (22, 30), (10, 30)])
    part(icon, pot, CLAYF[2], cyl(CLAYF[1:], 8, 24))
    _box(icon, 7, 25, 16, 17, 19, CLAYF, grain=False)
    paint(icon, [(x, 16) for x in range(8, 25)], SOILF[3])
    return icon


@item("wall_banner")
def wall_banner():
    # A hanging banner on a rod: blue with a gold heart, a swallowtail end.
    icon = Icon()
    cloth = poly([(6, 5), (25, 5), (25, 29), (16, 23), (6, 29)])

    def fold(x, y):
        k = (x - 6) % 6
        c = BLUEF[1] if k in (0, 1) else BLUEF[2] if k in (2, 3) else BLUEF[3]
        if x in (7, 24) and 7 <= y <= 25:
            c = GOLDF[1] if x == 7 else GOLDF[3]
        return c
    part(icon, cloth, BLUEF[2], fold)
    heart = {(x, y) for (x, y) in ell(13, 12, 3, 3) | ell(19, 12, 3, 3) | poly([(10, 13), (22, 13), (16, 19)])}
    part(icon, heart, GOLDF[2], lambda x, y: GOLDF[0] if x + y < 23 else GOLDF[1] if x < 18 else GOLDF[3] if x + y > 34 else GOLDF[2])
    _rail(icon, 3, 28, 3, 4, DARKF)
    for x in (2, 29):
        blob(icon, GOLDF[2], x, 3.5, 1.4, GOLDF[:4])
    return icon


@item("clan_banner")
def clan_banner():
    # A clan's standard: a tall pole with a spear tip, a red banner with a
    # gold trim and a pale crossed-swords mark, and an iron foot.
    icon = Icon()
    _post(icon, 15, 16, 3, 29, DARKF)
    tip = poly([(13, 4), (15.5, 0), (18, 4)])
    part(icon, tip, IRONF[1], lambda x, y: IRONF[0] if x < 16 else IRONF[2])
    _rail(icon, 5, 26, 5, 6, DARKF)
    cloth = poly([(7, 7), (24, 7), (24, 21), (15.5, 25), (7, 21)])

    def tone(x, y):
        k = (x - 7) % 6
        c = REDF[1] if k in (0, 1) else REDF[2] if k in (2, 3) else REDF[3]
        inner = (x - 1, y) in cloth and (x + 1, y) in cloth and (x, y + 1) in cloth
        if not inner:
            c = GOLDF[1] if x < 16 else GOLDF[3]
        return c
    part(icon, cloth, REDF[2], tone)
    for (a, b) in (((10, 10), (21, 20)), ((21, 10), (10, 20))):
        paint(icon, line(a, b), CREAMF[1])
    paint(icon, [(11, 18), (12, 19), (20, 18), (19, 19)], GOLDF[1])
    _box(icon, 11, 20, 27, 28, 30, IRONF, grain=False)
    return icon


@item("weapon_rack")
def weapon_rack():
    # A wooden rack holding a sword, a spear and an axe upright.
    icon = Icon()
    for x in (2, 28):
        _post(icon, x, x + 1, 8, 30, WOODF)
    blade = {(x, y) for y in range(3, 22) for x in range(7, 10)} | {(8, 2)}
    part(icon, blade, "93a0b4", lambda x, y: "f4f8ff" if x == 7 or y == 2 else "c8d2e0" if x == 8 else "65708a")
    _rail(icon, 5, 11, 22, 23, GOLDF)
    _post(icon, 8, 8, 24, 27, DARKF)
    _post(icon, 15, 16, 4, 29, WOODF)
    tip = poly([(13, 6), (15.5, 0), (18, 6)])
    part(icon, tip, "93a0b4", lambda x, y: "f4f8ff" if x < 16 else "65708a")
    _post(icon, 22, 23, 2, 29, WOODF)
    head = poly([(24, 3), (28, 1), (29, 9), (24, 8)])
    part(icon, head, "93a0b4", lambda x, y: "f4f8ff" if x >= 28 else "c8d2e0" if y < 5 else "93a0b4" if x < 27 else "65708a")
    for y in (10, 24):
        _rail(icon, 1, 30, y, y + 1, DARKF)
    return icon


@item("trophy_stand")
def trophy_stand():
    # A wooden plaque with a mounted horned skull.
    icon = Icon()
    plaque = poly([(5, 8), (26, 8), (28, 17), (16, 30), (3, 17)])
    part(icon, plaque, DARKF[2], lambda x, y: DARKF[1] if x + y < 20 else DARKF[3] if x + y > 38 or (x > 22 and y > 14) else DARKF[2])
    inner = poly([(8, 11), (23, 11), (25, 17), (16, 27), (6, 17)])
    paint(icon, {p for p in inner if p not in poly([(9, 12), (22, 12), (24, 17), (16, 26), (7, 17)])}, DARKF[4])
    bone = ("fffaf0", "eee4cc", "c8b896", "8e7c60")
    tube(icon, bezier((11, 12), (5, 11), (3, 3), 20), 2.0, 0.6, bone)
    tube(icon, bezier((21, 12), (27, 11), (29, 3), 20), 2.0, 0.6, bone)
    skull = ell(16, 16, 5.5, 6) | {(x, y) for y in range(19, 25) for x in range(13, 20)}
    part(icon, skull, bone[2], dome(bone, 15, 14, 5.5, 7, hi=0.5, mid=-0.05, lo=-0.55))
    paint(icon, [(13, 15), (14, 15), (13, 16), (18, 15), (19, 15), (19, 16)], "3a2418")
    paint(icon, [(15, 21), (17, 21)], bone[3])
    return icon


@item("stone_statue")
def stone_statue():
    # A small grey statue of a robed figure with folded hands on a plinth.
    icon = Icon()
    _box(icon, 6, 24, 24, 26, 30, STONEF, side=2, grain=False)
    robe = poly([(10, 25), (11, 13), (15, 10), (19, 10), (22, 13), (23, 25)])
    part(icon, robe, STONEF[2], lambda x, y: STONEF[1] if x < 14 else STONEF[3] if x > 20 else STONEF[2] if (x - 10) % 4 else STONEF[3])
    head = ell(16.5, 6, 3.6, 4)
    part(icon, head, STONEF[2], dome(STONEF[:2] + STONEF[2:4], 15, 4, 3.6, 4, hi=0.5, mid=0.0, lo=-0.5))
    hood = {(x, y) for (x, y) in ell(16.5, 7, 4.8, 5) if y <= 7} - head
    part(icon, hood, STONEF[3], lambda x, y: STONEF[2] if x < 16 else STONEF[3])
    hands = ell(16.5, 16, 3, 1.8)
    part(icon, hands, STONEF[1], lambda x, y: STONEF[0] if y < 16 else STONEF[2])
    paint(icon, [(15, 6), (18, 6)], STONEF[4])
    paint(icon, [(x, 24) for x in range(11, 23)], STONEF[4])
    return icon


@item("fountain")
def fountain():
    # A round stone fountain with water rising from a basin and splashing.
    icon = Icon()
    basin = ell(16, 24, 14.5, 6.5)
    part(icon, basin, STONEF[2], lambda x, y: STONEF[0] if y < 21 and x < 14 else STONEF[1] if y < 24 else STONEF[2] if x < 24 else STONEF[3])
    water = ell(16, 23, 12, 4)
    paint(icon, water, lambda x, y: "d8f0ff" if (x + y * 2) % 7 == 0 else "6aa8e0" if y < 23 else "4a88c8")
    _post(icon, 14, 18, 10, 23, STONEF)
    bowl = {(x, y) for (x, y) in ell(16, 10, 7, 3)}
    part(icon, bowl, STONEF[2], lambda x, y: STONEF[0] if y < 9 else STONEF[1] if x < 16 else STONEF[3])
    paint(icon, ell(16, 9.4, 5, 1.4), "6aa8e0")
    spout = set(line((16, 2), (16, 8)))
    part(icon, spout, "8ac8f0", lambda x, y: "e8f8ff" if y < 5 else "8ac8f0")
    _halo(icon, [(14, 3), (18, 3), (12, 5), (20, 5), (9, 11), (23, 11), (8, 14), (24, 14), (7, 17), (25, 17), (16, 0)], "b8e0ff")
    return icon


# ================================================================== farm

@item("farm_plot")
def farm_plot():
    # A small tilled bed of dark soil in a wooden frame, sprouts in rows.
    icon = Icon()
    _box(icon, 2, 27, 10, 23, 27, WOODF, side=2, grain=False,
         top_tone=lambda x, y: WOODF[1] if y in (10, 11) or x - round(2 * (23 - y) / 13) in (2, 3, 26, 27) else
         SOILF[0] if (y - 12) % 4 == 0 else SOILF[1] if (y - 12) % 4 == 1 else SOILF[2] if (y - 12) % 4 == 2 else SOILF[3])
    for y in (14, 18):
        for x in (8, 13, 18, 23):
            sx = x + round(2 * (23 - y) / 13)
            part(icon, {(sx, y), (sx, y - 1)}, "4a9030", lambda px, py: "7cc04a")
            part(icon, {(sx - 1, y - 2), (sx + 1, y - 2)}, "4a9030", lambda px, py: "c0ec80" if px < sx else "4a9030")
    return icon


@item("flower_bed")
def flower_bed():
    # A stone-edged bed bright with mixed flowers.
    icon = Icon()
    _box(icon, 2, 29, 16, 22, 28, STONEF, grain=False,
         top_tone=lambda x, y: STONEF[1] if y == 16 or x in (2, 29) else SOILF[1] if (x + y) % 3 else SOILF[2],
         front_tone=_stones(STONEF, 2, 22, 7, 3))
    for (x, y, col) in ((6, 12, REDF), (12, 10, GOLDF), (18, 12, ("e8c8ff", "c080f0", "9050c8", "603090")),
                        (24, 10, CREAMF), (27, 14, CLAYF), (9, 16, GOLDF), (21, 16, REDF), (15, 15, CREAMF)):
        part(icon, set(line((x, y + 2), (x, y + 5))), "4a9030", lambda px, py: "5ea838")
        leaf(icon, (x, y + 4), (x + 3, y + 2), 1.2, cols=LEAFG, vein=False)
        blob(icon, col[2], x, y, 2.1, (col[0], col[1], col[2], col[3]))
        paint(icon, [(x, y)], "ffe070" if col is not GOLDF else "c06a20")
    return icon


@item("stone_planter")
def stone_planter():
    # A square stone planter box with a small shrub in it.
    icon = Icon()
    bush = ("c0ec80", "6aac44", "4a8a30", "2c5c22")
    lumps(icon, [(16, 6), (10, 10), (22, 10), (16, 12), (8, 15), (24, 15), (13, 15), (19, 15)], 4.2, bush, squash=0.9)
    for (x, y) in list(icon.colour):
        if icon.colour[(x, y)] == H(bush[1]) and _hash(x, y, 6) == 0:
            icon.colour[(x, y)] = H(bush[0])
    _box(icon, 4, 27, 17, 19, 30, STONEF, grain=False, front_tone=_stones(STONEF, 4, 19, 8, 4),
         top_tone=lambda x, y: STONEF[0] if y == 18 else SOILF[2])
    return icon


@item("hay_bale")
def hay_bale():
    # A square bale of yellow hay tied with two cords.
    icon = Icon()

    def straw(face):
        def t(x, y):
            base = {"top": 1, "front": 2, "side": 3}[face]
            h = _hash(x, y, 7)
            k = base - 1 if h == 0 else base + 1 if h in (1, 2) else base
            return STRAWF[max(0, min(4, k))]
        return t
    top, front, side = _box(icon, 3, 24, 6, 12, 29, STRAWF, side=6, grain=False, top_tone=straw("top"), front_tone=straw("front"))
    paint(icon, side, straw("side"))
    for x in (9, 18):
        cord = {(x, y) for y in range(12, 30)} | {(x + round(6 * (12 - y) / 6), y) for y in range(6, 12)}
        paint(icon, cord, lambda px, py: "8a5a30" if py >= 12 else "a87040")
    for (x, y) in ((2, 20), (2, 26), (31, 12), (12, 30)):
        _halo(icon, [(x, y)], STRAWF[1])
    return icon


@item("scarecrow")
def scarecrow():
    # A scarecrow: a sack head with a stitched face, a straw hat, a patched
    # coat on a cross of poles, straw at the cuffs.
    icon = Icon()
    _post(icon, 15, 16, 12, 30, WOODF)
    _rail(icon, 3, 28, 13, 14, WOODF)
    coat = ("a8c080", "7a9450", "5a7438", "3e5228")
    body = poly([(9, 12), (23, 12), (22, 25), (10, 25)]) | {(x, y) for y in range(12, 17) for x in range(5, 27)}
    part(icon, body, coat[2], lambda x, y: coat[0] if y == 12 else coat[1] if x < 13 else coat[2] if x < 21 else coat[3])
    patch = {(x, y) for y in range(17, 21) for x in range(11, 15)}
    part(icon, patch, REDF[2], lambda x, y: REDF[1] if (x + y) % 2 else REDF[2])
    for x in (2, 3, 28, 29):
        _halo(icon, [(x, 13 + (x % 2)), (x, 15)], STRAWF[1])
    head = ell(16, 8, 4.6, 4.4)
    sack = ("fff0d0", "e8d0a0", "c8a878", "8e7450")
    part(icon, head, sack[2], dome(sack, 15, 7, 4.6, 4.4, hi=0.55, mid=0.0, lo=-0.5))
    paint(icon, [(14, 8), (18, 8)], "3a2418")
    paint(icon, [(14, 11), (15, 10), (16, 11), (17, 10), (18, 11)], "6a4a2a")
    hat = poly([(7, 5), (25, 5), (23, 3), (20, 0), (12, 0), (9, 3)])
    part(icon, hat, STRAWF[2], lambda x, y: STRAWF[0] if y == 0 else STRAWF[1] if y < 4 and x < 18 else STRAWF[3] if y == 5 else STRAWF[2])
    paint(icon, [(x, 3) for x in range(10, 23)], REDF[2])
    return icon


@item("fence")
def fence():
    # A run of wooden fence: three pointed posts and two rails.
    icon = Icon()
    for y in (11, 20):
        _rail(icon, 1, 30, y, y + 2, WOODF)
    for x in (2, 13, 24):
        post = {(px, py) for py in range(7, 30) for px in range(x, x + 5)} | poly([(x, 7), (x + 2, 3), (x + 4, 7)])
        part(icon, post, PALEF[2], lambda px, py, x=x: PALEF[0] if px == x and py > 5 else PALEF[1] if px == x + 1 else PALEF[3] if px == x + 4 else PALEF[2] if _hash(px, py, 9) else PALEF[3])
        paint(icon, [(x + 2, 13), (x + 2, 22)], PALEF[4])
    return icon


# =============================================================== defences

@item("spike_trap")
def spike_trap():
    # A square iron plate with sharp spikes standing up from it.
    icon = Icon()
    plate = poly([(1, 22), (16, 15), (31, 22), (16, 29)])
    part(icon, plate, IRONF[2], lambda x, y: IRONF[1] if y < 22 and x < 16 else IRONF[2] if y < 22 or x < 16 else IRONF[3])
    rim = {(x, y) for (x, y) in plate if (x, y + 1) not in plate}
    paint(icon, rim, IRONF[4])
    for (x, y) in ((16, 17), (9, 21), (23, 21), (16, 25), (12, 23), (20, 23), (16, 21)):
        spike = poly([(x - 1.6, y + 1), (x, y - 9), (x + 1.6, y + 1)])
        part(icon, spike, IRONF[2], lambda px, py, x=x: "e4e8f0" if px < x else IRONF[1] if px == x else IRONF[3])
    return icon


@item("ballista")
def ballista():
    # A wooden ballista: a great bow on a stand, a bolt drawn back.
    icon = Icon()
    for (a, b) in (((11, 18), (5, 30)), ((21, 18), (27, 30))):
        pix = set(line(a, b)) | {(x + 1, y) for (x, y) in line(a, b)}
        part(icon, pix, DARKF[2], lambda x, y: DARKF[1] if (x + y) % 2 else DARKF[3])
    _box(icon, 6, 26, 15, 17, 19, WOODF, grain=False)
    bow = {(round(x), round(y)) for (x, y) in bezier((2, 6), (16, 16), (30, 6), 40)}
    bow |= {(x, y + 1) for (x, y) in bow}
    part(icon, bow, DARKF[2], lambda x, y: DARKF[1] if y < 9 or x < 16 else DARKF[3])
    string = (set(line((3, 7), (16, 18))) | set(line((16, 18), (29, 7)))) - bow
    part(icon, string, "d8ccb4", lambda x, y: "f6f0e2")
    bolt = set(line((16, 4), (16, 18)))
    part(icon, bolt, PALEF[2], lambda x, y: PALEF[1])
    tip = poly([(14, 5), (16, 0), (18, 5)])
    part(icon, tip, IRONF[1], lambda x, y: IRONF[0] if x < 16 else IRONF[3])
    paint(icon, [(15, 17), (17, 17)], REDF[2])
    return icon


# ============================================================ kits & rootlings

@item("house_kit")
def house_kit():
    # A bundle of planks and a roll of thatch tied together, with a hammer
    # tucked in: everything needed to raise a small house.
    icon = Icon()
    for k in range(3):
        y = 9 + k * 4
        plank = poly([(2, y + 8), (26, y - 4), (28, y - 1), (4, y + 11)])
        cols = PALEF if k % 2 else WOODF
        part(icon, plank, cols[2], lambda x, y, plank=plank, cols=cols: cols[0] if (x, y - 1) not in plank else cols[3] if (x, y + 1) not in plank else cols[1] if _hash(x, y, 7) else cols[2])
    sheaf = {(x, y) for y in range(18, 29) for x in range(12, 31) if not ((x in (12, 30)) and y in (18, 28))}

    def st(x, y):
        k = 1 if y < 21 else 2 if y < 26 else 3
        h = _hash(x, y, 6)
        return STRAWF[k - 1] if h == 0 else STRAWF[k + 1] if h == 1 else STRAWF[k]
    part(icon, sheaf, STRAWF[2], st)
    for x in (12, 30):
        _halo(icon, [(x + (1 if x > 16 else -1), y) for y in (19, 21, 24, 27)], STRAWF[1])
    for x in (16, 26):
        paint(icon, [(x, y) for y in range(18, 29)], lambda px, py: "a87040" if py < 22 else "7a4e28")
    handle = set(line((3, 29), (11, 21))) | set(line((4, 29), (12, 21)))
    part(icon, handle, DARKF[2], lambda x, y: DARKF[1] if (x + y) % 2 else DARKF[2])
    head = poly([(9, 17), (14, 22), (16, 20), (11, 15)])
    part(icon, head, IRONF[2], lambda x, y: IRONF[0] if x + y < 28 else IRONF[1] if x - y < -5 else IRONF[3])
    return icon


@item("farmhouse_kit")
def farmhouse_kit():
    # A little model of a farmhouse with a red barn roof, on a board.
    icon = Icon()
    _box(icon, 2, 28, 25, 27, 30, WOODF, top_planks=0)
    wall = {(x, y) for y in range(15, 27) for x in range(5, 26)}
    part(icon, wall, CREAMF[2], lambda x, y: CREAMF[1] if x < 10 else CREAMF[3] if x > 23 else CREAMF[2] if (y - 15) % 3 else CREAMF[3])
    roof = poly([(2, 16), (15.5, 4), (29, 16)])
    part(icon, roof, REDF[2], lambda x, y: REDF[3] if y == 16 or (y - 5) % 3 == 2 else REDF[1] if x < 15.5 else REDF[2])
    door = {(x, y) for y in range(19, 27) for x in range(13, 18)}
    part(icon, door, DARKF[2], lambda x, y: DARKF[1] if x == 13 or y == 19 else DARKF[3] if x == 17 else DARKF[2])
    paint(icon, [(16, 23)], GOLDF[1])
    for x0 in (7, 20):
        win = {(x, y) for y in range(18, 22) for x in range(x0, x0 + 4)}
        part(icon, win, "6a9ac8", lambda x, y, x0=x0: "d8f0ff" if (x - x0) + (y - 18) < 2 else "6a9ac8" if x != x0 + 2 and y != 20 else DARKF[2])
    chim = {(x, y) for y in range(4, 10) for x in range(21, 24)}
    part(icon, chim, STONEF[2], lambda x, y: STONEF[1] if x == 21 else STONEF[3])
    _halo(icon, [(22, 2), (24, 1)], "d0ccd8")
    return icon


@item("root_hollow")
def root_hollow():
    # A hollow stump grown into a doorway, roots spreading, a warm light
    # inside where rootlings rest.
    icon = Icon()
    bark = ("b08a60", "8a6a44", "6a4c30", "4a3420", "2e2014")
    for pts in (((7, 26), (3, 28), (0, 31)), ((25, 26), (29, 28), (31, 31)), ((12, 28), (11, 30), (9, 31)), ((21, 28), (22, 30), (24, 31))):
        tube(icon, bezier(*pts, 12), 2.2, 1.0, bark[:4])
    stump = poly([(5, 29), (6, 10), (9, 6), (23, 6), (26, 10), (27, 29)])

    def t(x, y):
        c = cyl(bark[:4], 5, 27)(x, y)
        if (x + (y // 5)) % 4 == 0 and y > 8:
            c = bark[3] if c != bark[0] else bark[1]
        return c
    part(icon, stump, bark[2], t)
    top = ell(16, 6.5, 8, 2.6)
    part(icon, top, ROOTF[1], lambda x, y: ROOTF[0] if round(math.hypot((x - 16) / 8, (y - 6.5) / 2.6) * 3) % 2 == 0 else ROOTF[1])
    paint(icon, ell(16, 6.5, 3, 1), ROOTF[3])
    door = {(x, y) for (x, y) in ell(16, 19, 5.5, 6) if y < 19} | {(x, y) for y in range(19, 30) for x in range(11, 22)}

    def d(x, y):
        dist = math.hypot((x - 16) * 1.1, (y - 25) * 0.9)
        return "fff0b0" if dist < 2.6 else "f8c050" if dist < 4.6 else "c07028" if dist < 6.2 else "6a3818" if dist < 7.6 else "3a2010"
    part(icon, door, "3a2010", d)
    moss = {(x, y) for x in range(6, 12) for y in (8, 9) if (x, y) in stump} | {(24, 9), (25, 10), (25, 11), (6, 12), (6, 13)}
    paint(icon, moss, lambda x, y: "7cc04a" if (x + y) % 3 else "c0ec80")
    return icon


def _rootling(icon, cols, x=14, y=19):
    """A little root creature: a round lit body, two stubby legs, a pair
    of glowing eyes."""
    for dx in (-3, 3):
        tube(icon, bezier((x + dx, y + 5), (x + dx * 1.2, y + 8), (x + dx * 1.5, y + 11), 8), 1.6, 1.3, cols[:4])
    body = ell(x, y, 6.5, 7)
    part(icon, body, cols[2], dome(cols[:4], x - 1, y - 2, 6.5, 7, hi=0.6, mid=0.05, lo=-0.5))
    for (px, py) in body:
        if _hash(px, py, 13) == 0 and icon.colour[(px, py)] != H(cols[0]):
            icon.colour[(px, py)] = H(cols[3])
    paint(icon, [(x - 3, y - 1), (x + 2, y - 1)], "eaffc0")
    paint(icon, [(x - 3, y), (x + 2, y)], "9ae060")
    return body


@item("rootling_woodcutter")
def rootling_woodcutter():
    # A little root creature with leaf hair and glowing eyes, carrying a
    # tiny axe over its shoulder.
    icon = Icon()
    handle = set(line((18, 24), (26, 8)))
    part(icon, handle, WOODF[2], lambda x, y: WOODF[1])
    head = poly([(24, 7), (29, 4), (30, 11), (26, 11)])
    part(icon, head, IRONF[2], lambda x, y: "e4e8f0" if x >= 29 else IRONF[1] if y < 8 else IRONF[3])
    _rootling(icon, ROOTF, 13, 19)
    for (tip, bend) in (((7, 3), -1), ((13, 2), 0), ((19, 4), 1)):
        leaf(icon, (13, 12), tip, 2.0, bend=bend)
    hand = ell(19, 21, 1.5, 1.5)
    part(icon, hand, ROOTF[2], lambda x, y: ROOTF[1])
    return icon


@item("rootling_delver")
def rootling_delver():
    # A rootling with a miner's lamp of glowing fungus on its head and a
    # little pick in its hands.
    icon = Icon()
    handle = set(line((17, 25), (26, 14)))
    part(icon, handle, WOODF[2], lambda x, y: WOODF[1])
    pick = {(round(x), round(y)) for (x, y) in bezier((22, 11), (26, 12), (30, 17), 14)}
    pick |= {(x, y + 1) for (x, y) in pick}
    part(icon, pick, IRONF[2], lambda x, y: IRONF[0] if y < 13 else IRONF[1] if x < 27 else IRONF[3])
    _rootling(icon, ("d8b080", "a8805a", "84603e", "5e4228", "3e2a18"), 13, 20)
    cap = {(x, y) for (x, y) in ell(13, 12, 6, 3.4) if y <= 13}
    part(icon, cap, IRONF[2], lambda x, y: IRONF[0] if y < 10 and x < 13 else IRONF[1] if x < 15 else IRONF[3])
    lamp = ell(13, 7, 2.6, 2.4)
    part(icon, lamp, "4ad0a8", dome(("f0fff8", "a0ffe0", "4ad0a8", "1e8a78"), 12, 6, 2.6, 2.4))
    _halo(icon, [(9, 4), (17, 4), (13, 2), (8, 8), (18, 8)], "a0ffe0")
    return icon


@item("rootling_tender")
def rootling_tender():
    # A rootling with a flowering crown, holding a tiny watering can.
    icon = Icon()
    _rootling(icon, ("f0d0a0", "c8a070", "a07c50", "785a36", "4e3a22"), 12, 20)
    for (x, y, col) in ((7, 9, ("ffe0f0", "f0a0c0", "c86a98", "8a3a68")), (12, 6, CREAMF), (17, 9, GOLDF)):
        part(icon, set(line((12, 13), (x, y + 2))), "4a9030", lambda px, py: "5ea838")
        blob(icon, col[2], x, y, 2.2, (col[0], col[1], col[2], col[3]))
        paint(icon, [(x, y)], "ffe070" if col is not GOLDF else "c06a20")
    can = {(x, y) for y in range(19, 26) for x in range(19, 27)}
    tin = ("c8e0f4", "8ab0d4", "5a86b8", "3c5e8e")
    part(icon, can, tin[2], lambda x, y: tin[0] if y == 19 else tin[1] if x < 21 else tin[2] if x < 25 else tin[3])
    spout = set(line((26, 21), (30, 16)))
    part(icon, spout, tin[2], lambda x, y: tin[1])
    handle = {(20, 17), (21, 16), (22, 16), (23, 16), (24, 17)}
    part(icon, handle, tin[2], lambda x, y: tin[2])
    _halo(icon, [(31, 17), (31, 19), (30, 21)], "a8d8ff")
    return icon


@item("waygate")
def waygate():
    # A carved rune pillar of your own making: dark stone, a glowing blue
    # rune on its face, a cap stone, light at its foot.
    icon = Icon()
    _box(icon, 4, 26, 26, 27, 30, DARKSTONEF, side=2, grain=False)
    pillar = poly([(9, 27), (10, 7), (22, 7), (23, 27)])
    part(icon, pillar, DARKSTONEF[2], lambda x, y: DARKSTONEF[1] if x < 12 else DARKSTONEF[3] if x > 20 else DARKSTONEF[2] if _hash(x, y, 8) else DARKSTONEF[3])
    cap = poly([(7, 7), (16, 1), (25, 7)])
    part(icon, cap, DARKSTONEF[2], lambda x, y: DARKSTONEF[0] if x < 16 else DARKSTONEF[3])
    rune = set(line((16, 10), (16, 23))) | set(line((12, 13), (16, 17))) | set(line((20, 13), (16, 17))) | set(line((12, 19), (16, 23))) | set(line((20, 19), (16, 23)))
    paint(icon, rune, lambda x, y: "e8f8ff" if (x, y) == (16, 16) else "8ad0ff")
    _halo(icon, [(2, 25), (30, 24), (6, 22), (26, 21), (16, 31)], "a0dcff")
    return icon


@item("barrel")
def barrel():
    # An oak barrel: bulging staves, two iron hoops, a dark round lid with
    # a bung.
    icon = Icon()
    body = {(x, y) for y in range(6, 31) for x in range(32) if abs(x + 0.5 - 16) <= 10 + 1.6 * math.sin(math.pi * (y - 6) / 24)}

    def t(x, y):
        c = cyl(WOODF[:1] + WOODF[1:4], 4, 28)(x, y)
        if (x - 4) % 5 == 4:
            c = WOODF[4] if c in (WOODF[3],) else WOODF[3]
        return c
    part(icon, body, WOODF[2], t)
    for y in (10, 25):
        hoop = {(x, yy) for (x, yy) in body if yy in (y, y + 1)}
        part(icon, hoop, IRONF[2], lambda x, yy, y=y: IRONF[0] if yy == y and x < 14 else IRONF[1] if yy == y else IRONF[3])
    lid = ell(16, 6.5, 10.4, 3.4)
    inner = ell(16, 6.8, 8.4, 2.3)

    def lt(x, y):
        if (x, y) not in inner:
            return WOODF[0] if x < 16 and y < 7 else WOODF[1] if y < 7 else WOODF[3]
        return DARKF[3] if (x - 8) % 4 == 3 else DARKF[1] if y < 6 else DARKF[2]
    part(icon, lid, DARKF[2], lt)
    paint(icon, [(19, 7), (20, 7)], DARKF[4])
    paint(icon, [(19, 6)], DARKF[0])
    return icon


@item("crate")
def crate():
    # A wooden crate of rough planks with a diagonal brace and nail heads.
    icon = Icon()
    top, front, side = _box(icon, 3, 23, 4, 10, 30, PALEF, side=6, planks=7, top_planks=7)
    brace = {(x, y) for (x, y) in front if abs((x - 3) - (30 - y) * 20 / 20) <= 1.2 and 4 <= x <= 22}
    part(icon, brace, WOODF[2], lambda x, y: WOODF[1] if (x + 1, y) in brace else WOODF[3])
    for (x, y) in ((4, 11), (22, 11), (4, 29), (22, 29), (4, 20), (22, 20)):
        paint(icon, [(x, y)], "5a5060")
    return icon

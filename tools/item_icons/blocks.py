"""Building blocks, drawn by hand (hand.py): walls (a block seen from above
and in front, its right side in shade), ground blocks (a slab seen
corner-on) and floor tiles (flat squares). Each block's texture is laid
once and carries across its faces; the top face is a tone lighter, the
side a tone darker, so the same stones turn the corner."""
import math

from icon_kit import Icon
from item_icons import item
from hand import H, part, paint, line, ell, lit, bezier, blob, lumps

# Seven tones per material, light to dark.
STONE7 = ("f2f0f6", "d4d2dc", "b4b2c0", "9694a4", "787688", "5a586a", "3e3c4c")
GREY7 = ("e4e2e8", "c6c4cc", "a6a4ae", "8a8892", "6e6c78", "54525e", "3a3844")
BRICK7 = ("fcc4aa", "e8967a", "cc6e56", "ae5244", "8c3c34", "6a2c28", "4a1c1c")
DBRICK7 = ("b8a8bc", "968498", "7a687e", "5e4e64", "48384e", "34283a", "201826")
HEART7 = ("ffc8cc", "f88a94", "e05462", "c03848", "962838", "6a1a28", "44101a")
ICE7 = ("ffffff", "e8f8ff", "c4ecfc", "9cd8f4", "74bce4", "5096c4", "36709c")
MARBLE7 = ("ffffff", "f6f4f8", "e6e2ec", "d0cad8", "b4aec0", "928ca0", "6e687c")
OBSID7 = ("c8b8f0", "8a78b8", "5e4e88", "463a6a", "342a52", "241c3c", "140e24")
SAND7 = ("fff0cc", "f4dca8", "e4c48c", "d0a874", "b48a5c", "8e6a44", "664a30")
WOOD7 = ("f4cc94", "dcaa70", "c08a54", "a06e40", "7e5432", "5c3c24", "3c2616")
PLASTER7 = ("ffffff", "fbf6ea", "efe6d2", "dcd0b8", "c0b298", "9a8c74", "706452")
ROOT7 = ("d8a878", "b48458", "906640", "704c30", "523622", "3a2618", "24180e")
SOIL7 = ("c49a6c", "a47a50", "86603c", "6a4a2e", "523824", "3c281a", "281a10")


def _hash(x, y, n):
    return (((x * 73856093) ^ (y * 19349663)) >> 3) % n


def _clamp(i):
    return max(0, min(6, i))


# ================================================================= cubes
# A wall block: front x 2..23, y 9..30; the top goes back (up and to the
# right) six rows to y 3; the side face six columns to x 29.

X0, X1, YF, YB, D = 2, 23, 9, 30, 6


def _cube_faces():
    faces = {}
    for y in range(YF - D, YF):
        s = YF - y
        for x in range(X0, X1 + 1):
            faces[(x + s, y)] = ("top", x - X0, y - (YF - D))
    for y in range(YF, YB + 1):
        for x in range(X0, X1 + 1):
            faces[(x, y)] = ("front", x - X0, y - YF)
    for k in range(1, D + 1):
        for y in range(YF - k, YB - k + 1):
            faces[(X1 + k, y)] = ("side", k - 1, y + k - YF)
    return faces


FACES = _cube_faces()
SHIFT = {"top": -1, "front": 0, "side": 1}


def _cube(icon, cols, tex, keep=None, extra=None):
    """Paints a wall block. tex(face, u, v) gives a tone index into cols
    (0 light .. 6 dark) or a hex colour; faces shift the index so the top
    is lighter and the side darker. keep(x, y) may cut pixels away."""
    pix = {}
    for (x, y), (face, u, v) in FACES.items():
        if keep and not keep(x, y):
            continue
        t = tex(face, u, v)
        if isinstance(t, str):
            pix[(x, y)] = t
            continue
        i = _clamp(t + SHIFT[face])
        if face == "side" and u == D - 1:
            i = _clamp(i + 1)
        if face == "top" and v == D - 1 and t < 4:
            i = _clamp(i - 1)
        pix[(x, y)] = cols[i]
    part(icon, set(pix), cols[3], pix)
    return pix


def _courses(u, v, bw, bh, stagger=True, face="front", var=3):
    """Laid blocks: returns a tone index (mortar 6, lit top-left edge 1,
    shaded bottom-right edge 3, body 2 with per-block variation)."""
    if face == "top":
        row = 0
        off = 0
    else:
        row = v // bh
        off = (bw // 2) * (row % 2) if stagger else 0
    uu = u + off
    col = uu // bw
    a, b = uu % bw, (v % bh) if face != "top" else v
    h = bh if face != "top" else D
    if a == bw - 1 or (face != "top" and b == h - 1):
        return 6
    if b == 0 or a == 0:
        return 1
    if a == bw - 2 or b == h - 2:
        return 3
    k = _hash(col + 7, row + 3, var)
    return 2 if k else 3 if _hash(u, v, 5) == 0 else 2


def _side_courses(u, v, bh):
    """Block ends on the shaded side, following the front's courses."""
    b = v % bh
    if b == bh - 1:
        return 6
    if b == 0 or u == 0:
        return 1
    if b == bh - 2:
        return 3
    return 2


def _bricks(bw, bh, top_bh=3):
    def tex(face, u, v):
        if face == "side":
            return _side_courses(u, v, bh)
        if face == "top":
            row = v // top_bh
            uu = u + (bw // 2) * (row % 2)
            if uu % bw == bw - 1 or v % top_bh == top_bh - 1:
                return 6
            return 1 if v % top_bh == 0 else 2
        return _courses(u, v, bw, bh)
    return tex


# ================================================================== walls

@item("stone_wall_block")
def stone_wall_block():
    # Big squared grey stones in two courses, mortar between.
    icon = Icon()
    _cube(icon, STONE7, _bricks(11, 7, 6))
    return icon


@item("brick_wall")
def brick_wall():
    # Red bricks in a running bond with pale mortar.
    icon = Icon()
    tex = _bricks(8, 4, 3)
    _cube(icon, BRICK7, lambda f, u, v: ("e8dcc8" if f != "side" else "c8b8a0") if tex(f, u, v) == 6 else tex(f, u, v))
    return icon


@item("dark_brick_wall")
def dark_brick_wall():
    # Dark purple-grey bricks, narrow, with black mortar.
    icon = Icon()
    _cube(icon, DBRICK7, _bricks(6, 3, 3))
    return icon


def _stones_cells(u, v, size, seed):
    """Round field stones: which stone a point belongs to, how far inside
    its edge, and where the stone's middle is."""
    best = []
    gx, gy = u // size, v // size
    for cx in range(gx - 1, gx + 2):
        for cy in range(gy - 1, gy + 2):
            jx = (_hash(cx + seed, cy, 100) / 100 - 0.5) * size * 0.6
            jy = (_hash(cy + seed, cx + 11, 100) / 100 - 0.5) * size * 0.6
            px, py = cx * size + size / 2 + jx, cy * size + size / 2 + jy
            best.append((math.hypot(u + 0.5 - px, v + 0.5 - py), px, py, cx, cy))
    best.sort()
    d0, px, py, cx, cy = best[0]
    return best[1][0] - d0, px, py, cx, cy


@item("cobble_wall")
def cobble_wall():
    # Rounded field stones of mixed grey-brown set in mortar.
    icon = Icon()
    hues = (("e8e0d0", "cec4b2", "aea290", "8a7e6c"), ("d8d4d8", "bcb6bc", "9c96a0", "78727e"), ("e8d8c0", "d0bc9c", "b09a7a", "8a765a"))
    mortar = ("8a8070", "6e6458", "54483e")

    def tex(face, u, v):
        if face == "top":
            v = v * 2
        gap, px, py, cx, cy = _stones_cells(u, v + (40 if face == "side" else 0), 7, 3 if face != "side" else 9)
        m = 0 if face == "top" else 1 if face == "front" else 2
        if gap < 1.3:
            return mortar[m]
        hue = hues[_hash(cx, cy, 3)]
        lv = lit(u + 0.5, v + 0.5, px, py, 3.5, 3.5)
        i = 0 if lv > 0.6 else 1 if lv > 0.0 else 2 if lv > -0.6 else 3
        i = min(3, i + m)
        return hue[i]
    _cube(icon, STONE7, tex)
    return icon


@item("glass_wall")
def glass_wall():
    # A pane of glass in a lead frame, sky-blue, a bright streak of shine.
    icon = Icon()
    frame = ("8a90a0", "6a7080", "4e5462", "363a46")
    glass = ("f4fcff", "c8e8f8", "9ccce8", "78aed4", "5a90bc")

    def tex(face, u, v):
        if face == "top":
            return frame[0] if v < D - 1 else frame[1]
        if face == "side":
            return frame[2] if u < D - 1 else frame[3]
        if u < 2 or u > 19 or v < 2 or v > 19 or u in (10, 11) or v in (10, 11):
            return frame[1] if (u < 1 or v < 1) else frame[2] if (u > 20 or v > 20) else frame[1] if u in (10, 1) or v in (10, 1) else frame[2]
        d = u + v
        if d in (8, 9, 10) or d in (26, 27):
            return glass[0]
        if (u - 2) + (v - 2) < 3 or (u - 12) + (v - 12) < 3:
            return glass[1]
        return glass[2] if v < 10 or (u + v) % 7 else glass[3]
    _cube(icon, STONE7, tex)
    return icon


@item("heartstone_wall")
def heartstone_wall():
    # Crimson heartstone blocks laced with brighter red veins that glow.
    icon = Icon()
    base = _bricks(11, 7, 6)
    vein = set()
    for pts in (((0, 3), (5, 5), (9, 4)), ((13, 9), (16, 12), (21, 11)), ((3, 16), (7, 18), (10, 17)), ((15, 17), (17, 20), (20, 19))):
        vein |= {(round(x), round(y)) for (x, y) in bezier(pts[0], pts[1], pts[2], 16)}

    def tex(face, u, v):
        if face == "front" and (u, v) in vein:
            return "ffb0b8" if (u + v) % 3 else "fff0f0"
        return base(face, u, v)
    _cube(icon, HEART7, tex)
    for (x, y) in ((1, 13), (24, 27), (8, 31), (30, 16)):
        if (x, y) not in icon.colour and 0 <= y < 32:
            icon.put(x, y, H("ff8a98"), part=False)
            icon.no_outline.add((x, y))
    return icon


@item("ice_wall")
def ice_wall():
    # A block of clear blue ice with cracks and trapped bubbles.
    icon = Icon()
    crack = {(round(x), round(y)) for (x, y) in bezier((3, 2), (9, 10), (7, 20), 30)} | {(round(x), round(y)) for (x, y) in bezier((8, 11), (14, 13), (17, 18), 16)}
    bubbles = {(14, 5), (18, 8), (16, 4), (4, 15), (12, 17)}

    def tex(face, u, v):
        if face == "top":
            return 0 if (u + v) % 9 == 0 else 1
        if face == "side":
            return 3 if v < 14 else 4
        if (u, v) in crack:
            return 0
        if (u - 1, v) in crack:
            return 4
        if (u, v) in bubbles:
            return 0
        if (u - 1, v - 1) in bubbles:
            return 4
        if u + v < 6 or (u < 2 and v < 18):
            return 1
        g = (u + v) / 42
        return 2 if g < 0.45 else 3 if g < 0.8 else 4
    _cube(icon, ICE7, tex)
    return icon


@item("marble_wall")
def marble_wall():
    # Polished white marble with grey veins running across it.
    icon = Icon()
    veins = {(round(x), round(y)) for (x, y) in bezier((0, 4), (9, 9), (21, 6), 40)} | \
            {(round(x), round(y)) for (x, y) in bezier((0, 16), (10, 12), (21, 18), 40)} | \
            {(round(x), round(y)) for (x, y) in bezier((8, 9), (10, 14), (7, 21), 20)}

    def tex(face, u, v):
        if face == "front":
            if (u, v) in veins:
                return 4
            if (u, v - 1) in veins and _hash(u, v, 2) == 0:
                return 3
            if v == 11:
                return 4
            if v == 10 or (u + v) in (5, 6):
                return 0
            return 1 if u < 5 else 2
        if face == "side" and v == 11:
            return 4
        return 1 if face == "top" and (u + v) % 11 else 2
    _cube(icon, MARBLE7, tex)
    return icon


@item("mossy_wall")
def mossy_wall():
    # Old grey stone blocks with green moss creeping over the top and down.
    icon = Icon()
    base = _bricks(11, 7, 6)
    moss = ("c0ec80", "8ac858", "5ea038", "3e7426", "2a5420")
    hang = {u: 1 + _hash(u, 5, 4) + (3 if u in (5, 6, 15) else 0) for u in range(22)}
    hang_side = {u: 1 + _hash(u, 9, 3) for u in range(D)}

    def tex(face, u, v):
        if face == "top":
            return moss[1] if _hash(u, v, 4) else moss[0]
        if face == "front" and v < hang[u]:
            return moss[1] if v < hang[u] - 1 else moss[2]
        if face == "side" and v < hang_side[u]:
            return moss[3]
        if face == "front" and (u, v) in ((15, 14), (16, 14), (4, 21), (19, 20)):
            return moss[2]
        return base(face, u, v)
    _cube(icon, GREY7, tex)
    return icon


@item("obsidian_wall")
def obsidian_wall():
    # Glossy black-violet volcanic glass blocks with sharp highlights.
    icon = Icon()

    def tex(face, u, v):
        if face == "side":
            return 6 if v == 10 else 4
        if face == "top":
            return 1 if (u + 2 * v) % 13 in (0, 1) else 2
        if v == 10 or (v < 10 and u == 11) or (v > 10 and u == 8):
            return 6
        cell_u = u if (v < 10 and u < 11) or (v > 10 and u < 8) else u - (12 if v < 10 else 9)
        cell_v = v if v < 10 else v - 11
        if cell_u + cell_v in (2, 3) or (cell_u + cell_v == 4 and cell_u < 2):
            return 0
        if cell_v == 0 or cell_u == 0:
            return 2
        return 3 if (u * 3 + v) % 11 else 2
    _cube(icon, OBSID7, tex)
    return icon


@item("rootwood_wall")
def rootwood_wall():
    # A wall of grown wood: thick roots woven together, bark brown, a
    # little moss in the gaps.
    icon = Icon()

    def tex(face, u, v):
        if face == "top":
            r = math.hypot((u % 7) - 3, v - 2.5)
            return 0 if r < 1.2 else 1 if r < 2.4 else 3
        wave = math.sin((u + (v // 5) * 3) * 0.55) * 1.2
        band = (v + wave) % 5
        if band < 0.8:
            return "6aa040" if face == "front" and _hash(u, v, 7) == 0 else 6
        if band < 1.8:
            return 1
        if band < 3.2:
            return 2 if _hash(u, v, 6) else 3
        return 3 if band < 4.2 else 4
    _cube(icon, ROOT7, tex)
    return icon


@item("ruined_wall_block")
def ruined_wall_block():
    # A broken old wall: its top crumbled away on one side, cracks, a weed.
    icon = Icon()
    base = _bricks(11, 7, 6)
    crack = {(7, 1), (8, 2), (8, 3), (9, 4), (16, 9), (17, 10), (17, 11), (18, 12)}

    def keep(x, y):
        if x >= 14:
            edge = 4 + ((x - 14) // 3) * 3 + (1 if x % 3 == 0 else 0)
            return y >= edge
        return True

    def tex(face, u, v):
        if face == "front" and (u, v) in crack:
            return 6
        return base(face, u, v)
    pix = _cube(icon, GREY7, tex, keep=keep)
    broken = {(x, y) for (x, y) in pix if x >= 14 and (x, y - 1) not in pix}
    paint(icon, broken, GREY7[1])
    weed = set(line((4, 30), (3, 25))) | {(2, 25), (4, 26), (2, 27)}
    part(icon, weed, "4a9030", lambda x, y: "7cc04a" if y < 27 else "4a9030")
    return icon


@item("sandstone_wall")
def sandstone_wall():
    # Sandstone in soft horizontal layers of buff and rose.
    icon = Icon()

    def tex(face, u, v):
        if face == "top":
            return 1 if (u + v) % 7 else 2
        layer = v // 4
        rose = layer % 2 == 1
        b = v % 4
        if face == "front" and u == (11 if layer < 3 else 5) and b != 3:
            return 5
        i = 1 if b == 0 else 4 if b == 3 else (3 if rose else 2)
        if face == "front" and b == 2 and _hash(u, v, 5) == 0:
            i += 1
        return i
    _cube(icon, SAND7, tex)
    return icon


@item("timber_wall")
def timber_wall():
    # A half-timbered wall: white plaster between dark oak beams in a
    # cross.
    icon = Icon()
    beam = ("b08a62", "8a6444", "6a4a30", "4c341f", "34230f")

    def tex(face, u, v):
        if face == "top":
            return beam[1] if v < D - 1 else beam[0]
        if face == "side":
            return beam[2] if v < 2 or v in (10, 11) or v > 19 else 4
        if u < 2 or u > 19 or v < 2 or v > 19 or v in (10, 11):
            return beam[1] if (u == 0 or v in (0, 10)) else beam[3] if u == 21 or v in (11, 21) else beam[2]
        d = abs((u - 2) - (v - 2) * 18 / 18)
        if d < 1.6 and v < 10:
            return beam[1] if (u - 2) < (v - 2) else beam[3]
        d2 = abs((u - 2) + (v - 12) - 17)
        if d2 < 1.6 and v > 11:
            return beam[1] if (u - 2) + (v - 12) < 17 else beam[3]
        return 1 if (u < 5 or v in (2, 12)) else 2 if _hash(u, v, 9) else 3
    _cube(icon, PLASTER7, tex)
    return icon


@item("wooden_wall")
def wooden_wall():
    # Upright wooden planks with nail heads and grain.
    icon = Icon()

    def tex(face, u, v):
        if face == "top":
            a = u % 6
            return 6 if a == 5 else 0 if a == 0 else 1
        if face == "side":
            return 6 if v in (0, 21) else 3 if (v + u) % 5 else 4
        a = u % 6
        if a == 5:
            return 6
        if face == "front" and a == 2 and v in (2, 19):
            return "3a2c28"
        if a == 0:
            return 1
        if a == 4:
            return 4
        return 3 if (u * 7 + v // 3) % 5 == 0 else 2
    _cube(icon, WOOD7, tex)
    return icon


@item("palisade_wall")
def palisade_wall():
    # A palisade: a row of sharpened logs lashed together.
    icon = Icon()
    bark = ("e0b880", "b8864e", "8e6034", "64401f")
    for x in (3, 8, 13, 18, 23):
        log = {(px, py) for py in range(8, 31) for px in range(x, x + 5)} | {(px, py) for py in range(3, 8) for px in range(x, x + 5) if abs(px + 0.5 - x - 2.5) <= (py - 2.5) * 0.55}
        part(icon, log, bark[2], lambda px, py, x=x: bark[0] if px == x and py > 4 else bark[1] if px == x + 1 else bark[3] if px == x + 4 else bark[2] if _hash(px, py, 7) else bark[3])
        paint(icon, [(x + 2, 4), (x + 1, 6), (x + 2, 5), (x + 3, 6)], "f0d8a8")
    for y in (12, 24):
        rope = {(x, yy) for x in range(2, 29) for yy in (y, y + 1)}
        part(icon, rope, "a88450", lambda x, yy, y=y: "e0c890" if (x + yy) % 3 == 0 else "c8a870" if yy == y else "8e6c40")
    return icon


# =========================================================== ground blocks
# A slab seen corner-on: a diamond top (2..29 across, 6..22 down), soil
# below on the two near sides, 8 rows deep.

def _slab_faces(depth=8):
    faces = {}
    for y in range(32):
        for x in range(32):
            fx, fy = x + 0.5, y + 0.5
            if abs(fx - 16) / 14 + abs(fy - 14) / 8 <= 1.0:
                s = ((fx - 2) / 14 - (fy - 14) / 8) / 2 * 16
                t = ((fx - 2) / 14 + (fy - 14) / 8) / 2 * 16
                faces[(x, y)] = ("top", s, t)
    for x in range(2, 30):
        fx = x + 0.5
        edge = 14 + (fx - 2) * 8 / 14 if fx < 16 else 22 - (fx - 16) * 8 / 14
        for y in range(int(edge), int(edge) + depth + 1):
            if (x, y) not in faces and y < 32:
                faces[(x, y)] = ("left" if fx < 16 else "right", fx, y + 0.5 - edge)
    return faces


SLAB = _slab_faces()


def _slab(icon, top_tex, soil=SOIL7, side_tex=None, overhang=None):
    """Paints a ground slab. top_tex(s, t, x, y) colours the top face
    (s runs to the upper right, t to the lower right, both 0..16); the
    soil below is layered, the left face lit and the right in shade.
    overhang(x) may give how many rows the top cover hangs down a side."""
    pix = {}
    for (x, y), (face, a, b) in SLAB.items():
        if face == "top":
            pix[(x, y)] = top_tex(a, b, x, y)
            continue
        if overhang and b < overhang(x):
            c = top_tex(8, 8, x, y)
            pix[(x, y)] = c if face == "left" else c
            pix[(x, y)] = ("over", face, b)
            continue
        if side_tex:
            pix[(x, y)] = side_tex(face, x, b)
            continue
        i = 2 if face == "left" else 3
        if b > 3.5:
            i += 1
        if _hash(x, y, 6) == 0:
            i += 1 if face == "left" else -1
        pix[(x, y)] = soil[min(i, 4)]
    return pix


def _finish_slab(icon, pix, base, over_cols=None):
    for p, c in list(pix.items()):
        if isinstance(c, tuple):
            face, b = c[1], c[2]
            pix[p] = over_cols[0] if face == "left" and b < 1 else over_cols[1] if face == "left" else over_cols[2]
    part(icon, set(pix), base, pix)


def _tufts(cols, n=5, seed=0):
    """A top-face texture of little blades: a lit blade with a dark root
    below it, scattered."""
    def tex(s, t, x, y):
        h = _hash(x + seed, y, n * 3)
        if h == 0:
            return cols[0]
        if _hash(x + seed, y - 1, n * 3) == 0:
            return cols[3]
        if h in (1, 2):
            return cols[2]
        edge = s < 1.2 or t < 1.2
        return cols[1] if not edge else cols[0]
    return tex


def _hang(x):
    return 1 + _hash(x, 3, 3) + (1 if x % 5 == 0 else 0)


@item("grass_turf")
def grass_turf():
    # A block of turf: bright grass on top with blades hanging over the
    # brown earth edge.
    icon = Icon()
    g = ("c8f080", "86c450", "62a238", "3e7a28")
    pix = _slab(icon, _tufts(g, 5, 1), overhang=_hang)
    _finish_slab(icon, pix, SOIL7[3], (g[1], g[2], g[3]))
    return icon


@item("dry_grass_turf")
def dry_grass_turf():
    # A block of dry straw-yellow grass over dusty earth.
    icon = Icon()
    g = ("fff0b0", "e0c878", "c4a858", "94783a")
    soil = ("d8b890", "bc9c74", "a08058", "84663e", "6a502e", "523c22", "3a2a18")
    pix = _slab(icon, _tufts(g, 5, 7), soil=soil, overhang=lambda x: 1 + _hash(x, 5, 2))
    _finish_slab(icon, pix, soil[3], (g[1], g[2], g[3]))
    return icon


@item("crimson_moss")
def crimson_moss():
    # A block covered in red moss, little bright red spore heads on it.
    icon = Icon()
    m = ("f88a96", "c8404e", "a02c3c", "6e1a2a")
    soil = ("9a6a6a", "7e5252", "684044", "543034", "40242a", "30181e", "201014")
    heads = {(10, 11), (18, 9), (15, 15), (22, 13), (7, 14), (25, 15), (13, 18)}

    def top(s, t, x, y):
        if (x, y) in heads:
            return "ffd0d8"
        if (x, y + 1) in heads:
            return m[3]
        return _tufts(m, 4, 3)(s, t, x, y)
    pix = _slab(icon, top, soil=soil, overhang=_hang)
    _finish_slab(icon, pix, soil[3], (m[1], m[2], m[3]))
    return icon


@item("mushroom_turf")
def mushroom_turf():
    # A block of dark violet loam with small mushrooms sprouting from it.
    icon = Icon()
    loam = ("b4a0c8", "8a76a0", "6e5a84", "4e3e62")
    soil = ("8a7480", "6e5a66", "5a4652", "463640", "342830", "261c22", "181014")
    pix = _slab(icon, _tufts(loam, 6, 5), soil=soil, overhang=lambda x: 1 if x % 4 else 2)
    _finish_slab(icon, pix, soil[3], (loam[1], loam[2], loam[3]))
    for (x, y, c) in ((9, 12, ("ffb0f0", "d868d0", "a040a0")), (19, 11, ("ffe0a0", "e8a040", "b06a20")),
                      (15, 16, ("ffb0f0", "d868d0", "a040a0")), (23, 14, ("f0f0ff", "c8c0e0", "9088b0"))):
        part(icon, {(x, y), (x, y + 1)}, "d8ccb4", lambda px, py: "f0e8d8" if py == y else "c8bca0")
        cap = {(x - 1, y - 1), (x, y - 1), (x + 1, y - 1), (x, y - 2)}
        part(icon, cap, c[1], lambda px, py, c=c, x=x: c[0] if px < x or py == y - 2 else c[1] if px == x else c[2])
    return icon


@item("packed_snow")
def packed_snow():
    # A block of packed snow, white with blue shade, over frozen earth.
    icon = Icon()
    snow = ("ffffff", "eef6fc", "d0e2f2", "a8c4e0")
    soil = ("a8a4b8", "8c88a0", "726e88", "5a5670", "444058", "322e44", "221e30")

    def top(s, t, x, y):
        drift = math.sin(s * 0.7) + math.cos(t * 0.6)
        if s < 1.2 or t < 1.2:
            return snow[0]
        return snow[0] if drift > 1.3 else snow[1] if drift > -0.6 else snow[2]
    pix = _slab(icon, top, soil=soil, overhang=lambda x: 2 + _hash(x, 1, 3))
    _finish_slab(icon, pix, soil[3], (snow[1], snow[2], snow[3]))
    for (x, y) in ((10, 11), (20, 12)):
        icon.sparkle(x, y, H("ffffff"))
    return icon


def _plates(s, t, size, seed):
    """Plates on a top face: the gap to the next plate and the plate id."""
    gap, px, py, cx, cy = _stones_cells(int(s * 2), int(t * 2), size, seed)
    return gap, cx, cy, px, py


@item("salt_flat")
def salt_flat():
    # A block of white salt crust cracked into plates.
    icon = Icon()
    salt = ("ffffff", "f6f2e8", "e6dece", "c8bca4")
    soil = ("e0d0b0", "c8b490", "b09a74", "96805c", "7a6646", "5e4e34", "443822")

    def top(s, t, x, y):
        gap, cx, cy, px, py = _plates(s, t, 9, 4)
        if gap < 1.4:
            return salt[3]
        if gap < 2.6 and (s * 2 + t * 2) < (px + py):
            return salt[0]
        return salt[1] if _hash(cx, cy, 3) else salt[2]
    pix = _slab(icon, top, soil=soil, overhang=lambda x: 1)
    _finish_slab(icon, pix, soil[3], (salt[1], salt[2], salt[3]))
    return icon


@item("ash_heap")
def ash_heap():
    # A block of grey ash with a few embers still glowing in it.
    icon = Icon()
    ash = ("bcb8bc", "989498", "7a7678", "5a5658")
    soil = ("7a7070", "625a5a", "4e4646", "3e3636", "2e2828", "221c1c", "161212")
    embers = {(11, 13): "ffd060", (19, 11): "ff9a30", (16, 17): "ffd060", (23, 15): "ff7a30", (8, 15): "ff9a30"}

    def top(s, t, x, y):
        if (x, y) in embers:
            return embers[(x, y)]
        if (x - 1, y) in embers or (x, y - 1) in embers:
            return "c84a20"
        return _tufts(ash, 5, 11)(s, t, x, y)
    pix = _slab(icon, top, soil=soil, overhang=lambda x: 1 + _hash(x, 2, 2))
    _finish_slab(icon, pix, soil[3], (ash[1], ash[2], ash[3]))
    return icon


@item("cinder_path")
def cinder_path():
    # A path of black cinders with orange glowing bits between.
    icon = Icon()
    soil = ("6a5050", "523c3c", "402e2e", "302222", "241818", "1a1010", "100a0a")

    def top(s, t, x, y):
        gap, cx, cy, px, py = _plates(s, t, 7, 8)
        if gap < 1.0:
            return "ffb040" if _hash(cx, cy, 3) == 0 else "a83a18" if _hash(cx, cy, 3) == 1 else "1e1414"
        lv = lit(s * 2, t * 2, px, py, 2.5, 2.5)
        return "7a6464" if lv > 0.5 else "4e3e3e" if lv > -0.3 else "302424"
    pix = _slab(icon, top, soil=soil)
    _finish_slab(icon, pix, soil[3])
    return icon


@item("clay_mud")
def clay_mud():
    # A slab of wet orange-brown clay with puddles shining in it.
    icon = Icon()
    clay = ("e8a878", "c8845a", "a86a46", "865236")
    soil = ("b4805a", "9a6a48", "805638", "6a442c", "543422", "3e2618", "2a1a10")
    puddles = [(10, 12, 3.2, 1.6), (20, 15, 3.6, 1.8)]

    def top(s, t, x, y):
        for (cx, cy, rx, ry) in puddles:
            d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2
            if d <= 1:
                return "e8f4ff" if (x - cx) + (y - cy) < -1.5 else "8aa4c0" if y < cy else "6a84a4"
            if d <= 1.7:
                return clay[3]
        return clay[1] if _hash(x, y, 5) else clay[0] if _hash(x, y, 2) else clay[2]
    pix = _slab(icon, top, soil=soil)
    _finish_slab(icon, pix, soil[3])
    return icon


@item("flagstones")
def flagstones():
    # A block paved with big flat flagstones in grey and buff.
    icon = Icon()
    stones = (("eae6dc", "ccc6b8", "aca594", "8a8272"), ("e2e2e6", "c4c4ca", "a4a4ac", "84848c"))
    soil = ("a49888", "8a7e6e", "726656", "5c5244", "463e34", "322c24", "201c16")

    def top(s, t, x, y):
        gap, cx, cy, px, py = _plates(s, t, 11, 2)
        if gap < 1.3:
            return "5a5248"
        c = stones[_hash(cx, cy, 2)]
        if gap < 2.4:
            return c[0] if (s * 2 - px) - (t * 2 - py) < 0 else c[2]
        return c[1] if _hash(x, y, 7) else c[2]
    pix = _slab(icon, top, soil=soil)
    _finish_slab(icon, pix, soil[3])
    return icon


@item("stone_path")
def stone_path():
    # Round stepping stones set in packed earth.
    icon = Icon()
    earth = ("c49a6c", "a47a50", "86603c", "6a4a2e")
    stone = ("eceaf2", "c6c4ce", "a2a0ac", "7c7a88")
    steps = [(10, 13, 3.4, 2.2), (17, 10, 3.2, 2.0), (22, 15, 3.2, 2.0), (15, 18, 3.4, 2.0)]

    def top(s, t, x, y):
        for (cx, cy, rx, ry) in steps:
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1:
                lv = lit(x + 0.5, y + 0.5, cx, cy - 0.5, rx, ry)
                return stone[0] if lv > 0.55 else stone[1] if lv > -0.1 else stone[2]
            if ((x + 0.5 - cx) / (rx + 0.6)) ** 2 + ((y - 0.5 - cy) / (ry + 0.6)) ** 2 <= 1:
                return earth[3]
        return earth[1] if _hash(x, y, 5) else earth[0] if _hash(x, y, 2) else earth[2]
    pix = _slab(icon, top)
    _finish_slab(icon, pix, SOIL7[3])
    return icon


@item("wooden_decking")
def wooden_decking():
    # A block of wooden deck boards running corner to corner.
    icon = Icon()

    def top(s, t, x, y):
        k = int(math.floor(y + x * 0.5))
        b = k % 4
        board = k // 4
        if b == 0:
            return WOOD7[5]
        if b == 1:
            return WOOD7[0]
        along = 2 * y - x
        if (along + board * 11) % 30 in (0, 1):
            return WOOD7[5]
        if (along + board * 11) % 30 in (4, 27) and b == 2:
            return "3a2c28"
        return WOOD7[2] if b == 3 else WOOD7[1]

    def side(face, x, b):
        if b < 2:
            return WOOD7[2] if face == "left" else WOOD7[4]
        return SOIL7[3] if face == "left" else SOIL7[4]
    pix = _slab(icon, top, side_tex=side)
    _finish_slab(icon, pix, WOOD7[3])
    return icon


# ================================================================= floors

def _floor(icon, tex, base):
    """A flat floor square x 2..29, y 2..29, its upper and left edges
    catching the light and its lower and right edges in shade."""
    pix = {}
    for y in range(2, 30):
        for x in range(2, 30):
            pix[(x, y)] = tex(x - 2, y - 2)
    part(icon, set(pix), base, pix)
    return pix


@item("floor_plank")
def floor_plank():
    # Floor planks laid side by side with staggered ends and nails.
    icon = Icon()
    ends = {0: 9, 1: 19, 2: 5, 3: 15}

    def tex(u, v):
        p = u // 7
        a = u % 7
        if a == 6:
            return WOOD7[5]
        e = ends[p]
        if v == e:
            return WOOD7[5]
        if v == e + 1 or v == 0:
            return WOOD7[0]
        if a in (1, 5) and v in (e + 2, e - 2):
            return "3a2c28"
        if a == 0:
            return WOOD7[1]
        if a == 5:
            return WOOD7[3]
        return WOOD7[3] if (u * 5 + v // 4) % 9 == 0 else WOOD7[2]
    _floor(icon, tex, WOOD7[3])
    return icon


@item("floor_stone")
def floor_stone():
    # Square grey floor stones, four to a tile, worn smooth.
    icon = Icon()

    def tex(u, v):
        a, b = u % 14, v % 14
        if a == 13 or b == 13:
            return STONE7[6]
        if a == 0 or b == 0:
            return STONE7[1]
        if a == 12 or b == 12:
            return STONE7[4]
        if a + b < 6:
            return STONE7[2]
        return STONE7[3] if _hash(u, v, 9) else STONE7[4]
    _floor(icon, tex, STONE7[3])
    return icon


@item("floor_cobble")
def floor_cobble():
    # Cobbles of mixed shapes packed tightly in a square.
    icon = Icon()
    hues = (("ece2cc", "cebe9e", "ac9c7c", "86785c"), ("e2dcd4", "c4bcb0", "a29a8e", "7e766c"), ("f0dcbc", "d4b890", "b09470", "8a7254"))

    def tex(u, v):
        gap, px, py, cx, cy = _stones_cells(u, v, 6, 5)
        if gap < 1.2:
            return "5a5048"
        h = hues[_hash(cx, cy, 3)]
        lv = lit(u + 0.5, v + 0.5, px, py, 3, 3)
        return h[0] if lv > 0.6 else h[1] if lv > -0.05 else h[2] if lv > -0.6 else h[3]
    _floor(icon, tex, "8a7e6c")
    return icon


@item("floor_sand")
def floor_sand():
    # Raked sand in soft ripples.
    icon = Icon()

    def tex(u, v):
        w = (v + 1.6 * math.sin(u * 0.45)) % 5
        c = SAND7[1] if w < 1 else SAND7[2] if w < 3 else SAND7[3] if w < 4 else SAND7[4]
        if _hash(u, v, 13) == 0:
            c = SAND7[0]
        return c
    _floor(icon, tex, SAND7[3])
    return icon


@item("floor_moss")
def floor_moss():
    # Old flagstones with moss grown thick in the cracks and over a corner.
    icon = Icon()
    moss = ("c0ec80", "8ac858", "5ea038", "3e7426")

    def tex(u, v):
        a, b = u % 14, v % 14
        patch = (u - 2) ** 2 / 90 + (v - 27) ** 2 / 60 <= 1
        if patch:
            return moss[0] if _hash(u, v, 5) == 0 else moss[1] if (u + v) % 3 else moss[2]
        if a == 13 or b == 13:
            return moss[2] if _hash(u, v, 3) else moss[3]
        if (a == 12 or b == 12) and _hash(u, v, 4) == 0:
            return moss[1]
        if a == 0 or b == 0:
            return GREY7[1]
        if a == 12 or b == 12:
            return GREY7[4]
        return GREY7[3] if _hash(u, v, 8) else GREY7[4]
    _floor(icon, tex, GREY7[3])
    return icon


@item("floor_snow")
def floor_snow():
    # Packed snow on a floor, white, blue-shaded footprints across it.
    icon = Icon()
    prints = [(6, 22), (11, 17), (16, 11), (21, 6)]

    def tex(u, v):
        for (px, py) in prints:
            d = ((u + 0.5 - px) / 1.8) ** 2 + ((v + 0.5 - py) / 2.6) ** 2
            if d <= 1:
                return "a8c0dc" if v < py else "c4d6ec"
            if d <= 1.6 and v < py:
                return "ffffff"
        drift = math.sin(u * 0.4) + math.cos(v * 0.35)
        return "ffffff" if drift > 1.4 else "eef4fa" if drift > -0.8 else "dce8f4"
    _floor(icon, tex, "c8d8ec")
    for (x, y) in ((25, 25), (7, 6)):
        icon.sparkle(x, y, H("ffffff"))
    return icon

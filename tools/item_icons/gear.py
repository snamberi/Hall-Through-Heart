"""Mount whistles, pet gear, saddles and barding, worn charms and work
gear, gate keys, tokens and odds and ends, each drawn by hand (hand.py).
Metal and leather are lit from the upper left; rings are seen a little
tilted, their near side lit and their far side in shade."""
import math

from icon_kit import Icon
from item_icons import item
from hand import (H, part, paint, poly, line, ell, lit, dome, cyl, bezier, blob, tube, lumps, leaf, halo, feather,
                  LEAFG, DEEPG)

GOLD5 = ("fff4c0", "f6d870", "e0a838", "b07a24", "744818")
BRASS5 = ("fff0b8", "e8c868", "c89a40", "9a7028", "684818")
SILV5 = ("ffffff", "e4e8f2", "b8c0d0", "8a92a6", "5c6478")
IRON5 = ("c8d0dc", "8e96a4", "646c7c", "464c5a", "2e323e")
BLACK5 = ("8a8498", "5e5a6a", "403c4c", "2c2834", "1c1a22")
LEATH5 = ("e8b480", "c88a58", "a0663c", "784828", "502e18")
DLEATH5 = ("a87a58", "84583c", "643e28", "482a1a", "301a10")
WOOD5 = ("f0c890", "d4a468", "b07a46", "8a5a32", "5e3a20")
BONE5 = ("fffaf0", "efe6d0", "d0c4a4", "a8987a", "786a52")
RED5 = ("ff9aa0", "e04a56", "b8303e", "8a1e2e", "5a1020")
BLUE5 = ("b8d8ff", "6a9ae8", "4470c8", "2c4c98", "1c306a")
CLOTH5 = ("fffcf4", "f2ece0", "dcd2c0", "b8ac96", "8a7e6a")
GLASS5 = ("ffffff", "e4f4fc", "bcdcec", "92bcd4", "6a98b4")


def _fit(icon):
    """Slides a finished picture back inside the frame (its outline two
    pixels clear of the sides and top) so nothing is cut off at 16."""
    solid = [p for p in icon.colour if p not in icon.no_outline]
    if not solid:
        return icon
    xs = [x for (x, y) in solid]
    ys = [y for (x, y) in solid]
    dx = 3 - min(xs) if min(xs) < 3 else 28 - max(xs) if max(xs) > 28 else 0
    dy = 3 - min(ys) if min(ys) < 3 else 0
    if dx or dy:
        mv = lambda p: (p[0] + dx, p[1] + dy)
        icon.colour = {mv(p): c for p, c in icon.colour.items()}
        icon.part = {mv(p): c for p, c in icon.part.items()}
        icon.no_outline = {mv(p) for p in icon.no_outline}
        icon.colour = {p: c for p, c in icon.colour.items() if 0 <= p[0] < 32 and 0 <= p[1] < 32}
    return icon


def _item(name):
    def wrap(f):
        def drawn():
            return _fit(f())
        drawn.__name__ = f.__name__
        return item(name)(drawn)
    return wrap


def _hash(x, y, n):
    return (((x * 73856093) ^ (y * 19349663)) >> 3) % n


def _halo(icon, pts, colour):
    """Glow pixels, kept two pixels inside the frame so they stay clear of
    its edge at 16 px too."""
    halo(icon, [(min(29, max(2, x)), min(29, max(2, y))) for (x, y) in pts], colour)


def _tone4(cols, cx, cy, rx, ry, hi=0.6, mid=0.1, lo=-0.45):
    return dome(cols[:4], cx, cy, rx, ry, hi=hi, mid=mid, lo=lo)


def _band(icon, cx, cy, rx, ry, w, cols, base=None):
    """A ring seen a little tilted: the near (lower) side lit across its
    face, the far (upper) side showing its shaded inside."""
    outer = ell(cx, cy, rx, ry)
    inner = ell(cx, cy - 0.6, rx - w, ry - w * 0.8)
    pix = outer - inner

    def t(x, y):
        near = y + 0.5 > cy
        if near:
            v = lit(x + 0.5, y + 0.5, cx, cy - ry * 0.6, rx, ry)
            return cols[0] if v > 0.3 and (x, y - 1) in inner else cols[1] if x < cx - rx * 0.3 else cols[2] if x < cx + rx * 0.5 else cols[3]
        return cols[3] if (x, y + 1) in inner else cols[2] if x > cx else cols[1]
    part(icon, pix, base or cols[2], t)
    return pix


def _links(icon, pts, cols):
    """A chain: alternate links lit and shaded."""
    pix = {(round(x), round(y)) for (x, y) in pts}
    part(icon, pix, cols[2], lambda x, y: cols[0] if (x + y) % 3 == 0 else cols[1] if (x + y) % 3 == 1 else cols[3])
    return pix


def _loop(icon, cx, cy, r, cols):
    """A small hanging ring (for charms)."""
    pix = {(x, y) for (x, y) in ell(cx, cy, r, r) if math.hypot(x + 0.5 - cx, y + 0.5 - cy) > r - 1.3}
    part(icon, pix, cols[2], lambda x, y: cols[1] if x + y < cx + cy else cols[3])
    return pix


def _cord(icon, pts, cols=("e8d0a0", "c8a870", "8a6a40")):
    pix = set()
    for a, b in zip(pts, pts[1:]):
        pix |= set(line(a, b))
    part(icon, pix, cols[1], lambda x, y: cols[0] if (x + y) % 2 else cols[2])
    return pix


# ============================================================== whistles

def _whistle(icon, a, b, r, cols, mouth=None, hole=True):
    """A whistle lying on the diagonal from its mouthpiece end a to its
    open end b, lit round its body, a dark sound-hole near the mouth."""
    pts = [(a[0] + (b[0] - a[0]) * t / 20, a[1] + (b[1] - a[1]) * t / 20) for t in range(21)]
    tube(icon, pts, r * 0.8, r, cols)
    if mouth:
        mp = pts[:5]
        tube(icon, mp, r * 0.75, r * 0.85, mouth)
    if hole:
        hx, hy = pts[8]
        paint(icon, [(round(hx), round(hy)), (round(hx) + 1, round(hy))], cols[3] if len(cols) < 5 else cols[4])
        paint(icon, [(round(hx), round(hy) - 1)], "1e1614")
    ex, ey = b
    paint(icon, ell(ex, ey, r * 0.7, r * 0.7), "2a1e18")


@_item("pony_whistle")
def pony_whistle():
    # A short wooden whistle on a cord, a little horseshoe charm on it.
    icon = Icon()
    _cord(icon, [(8, 9), (5, 6), (8, 3), (12, 4), (13, 8)])
    _whistle(icon, (10, 10), (24, 24), 3.4, WOOD5[:4], mouth=DLEATH5[:4])
    shoe = {(x, y) for (x, y) in ell(6, 15, 3, 3.2) if math.hypot(x + 0.5 - 6, y + 0.5 - 15) > 1.6 and y >= 13}
    part(icon, shoe, IRON5[2], lambda x, y: IRON5[1] if x < 6 else IRON5[3])
    _cord(icon, [(6, 12), (6, 7)])
    return icon


@_item("horse_whistle")
def horse_whistle():
    # A brass whistle on a leather strap, a horse head stamped on it.
    icon = Icon()
    strap = {(round(x), round(y)) for (x, y) in bezier((9, 9), (2, 6), (8, 2), 20)} | {(round(x) + 1, round(y)) for (x, y) in bezier((9, 9), (2, 6), (8, 2), 20)}
    part(icon, strap, LEATH5[2], lambda x, y: LEATH5[1] if (x + y) % 3 else LEATH5[3])
    _whistle(icon, (10, 10), (25, 25), 3.8, BRASS5[:4])
    stamp = {(17, 16), (18, 16), (16, 17), (17, 17), (18, 18), (17, 19)}
    paint(icon, stamp, BRASS5[4])
    paint(icon, [(x, y) for (x, y) in line((10, 13), (21, 24))][::3], BRASS5[0])
    return icon


@_item("sand_strider_whistle")
def sand_strider_whistle():
    # A whistle of sun-bleached bone wrapped in a blue desert cloth.
    icon = Icon()
    _whistle(icon, (8, 8), (24, 24), 3.4, BONE5[:4])
    for (k0, k1) in ((11, 13), (14, 16)):
        wrap = {(x, y) for (x, y) in icon.colour if k0 * 2 <= x + y <= k1 * 2 + 1 and abs(x - y) < 5}
        part(icon, wrap, BLUE5[2], lambda x, y: BLUE5[1] if x < y else BLUE5[3] if (x + y) % 3 == 0 else BLUE5[2])
    tail = poly([(14, 21), (11, 28), (13, 28), (16, 23)])
    part(icon, tail, BLUE5[2], lambda x, y: BLUE5[1] if x < 13 else BLUE5[2])
    paint(icon, [(12, 29), (12, 28)], BLUE5[0])
    return icon


@_item("frost_elk_whistle")
def frost_elk_whistle():
    # A curved elk horn bound with silver, frost on its tip.
    icon = Icon()
    horn = ("fff8ec", "e8dcc4", "c4b496", "8e7e62")
    pts = bezier((6, 26), (8, 8), (26, 4), 40)

    def ring(i, n, c):
        return SILV5[1] if i in (6, 7, 22, 23) and c in (horn[0], horn[1]) else SILV5[3] if i in (6, 7, 22, 23) else None
    tube(icon, pts, 3.4, 1.2, horn, tip="e8f8ff", tip_from=0.82, ring=ring)
    paint(icon, ell(6, 26, 2.2, 2.2), "3a2e24")
    _halo(icon, [(28, 3), (29, 6), (25, 2), (27, 8)], "e8f8ff")
    return icon


@_item("nightmare_whistle")
def nightmare_whistle():
    # A black iron bell with a burning violet clapper, smoke curling off.
    icon = Icon()
    loop = {(x, y) for (x, y) in ell(16, 5, 2.8, 2.6) if math.hypot(x + 0.5 - 16, y + 0.5 - 5) > 1.3}
    part(icon, loop, BLACK5[2], lambda x, y: BLACK5[1] if x < 16 else BLACK5[3])
    bell = poly([(16, 6), (21, 8), (23, 13), (23, 20), (26, 24), (6, 24), (9, 20), (9, 13), (11, 8)])
    part(icon, bell, BLACK5[2], cyl(BLACK5[:4], 6, 26))
    paint(icon, [(x, 23) for x in range(6, 27)], BLACK5[1])
    clap = ell(16, 26.5, 2.4, 2.4)
    part(icon, clap, "8a4ad0", lambda x, y: "f0d8ff" if x + y < 42 else "b07af0" if x + y < 44 else "6a2ab0")
    _halo(icon, [(12, 28), (20, 28), (16, 29), (7, 5), (6, 3), (25, 4), (26, 2)], "b090ff")
    _halo(icon, [(23, 6), (24, 5)], "9a94a8")
    return icon


# ================================================================ pet gear

@_item("leather_collar")
def leather_collar():
    # A plain leather pet collar with a brass buckle and a round tag.
    icon = Icon()
    _band(icon, 16, 14, 12.5, 9, 3.4, LEATH5)
    buckle = {(x, y) for y in range(19, 25) for x in range(13, 20)}
    hole = {(x, y) for y in range(21, 23) for x in range(15, 18)}
    part(icon, buckle - hole, BRASS5[2], lambda x, y: BRASS5[0] if x == 13 or y == 19 else BRASS5[3] if x == 19 or y == 24 else BRASS5[1])
    paint(icon, hole, LEATH5[3])
    paint(icon, [(16, 21), (16, 22)], BRASS5[2])
    _loop(icon, 24, 23, 1.6, BRASS5)
    tag = ell(24.5, 27, 2.6, 2.6)
    part(icon, tag, SILV5[2], _tone4(SILV5, 23.5, 26, 2.6, 2.6))
    return icon


@_item("silver_collar")
def silver_collar():
    # A slim silver chain collar with a blue gem pendant.
    icon = Icon()
    pts = [(16 + math.cos(a) * 12, 13 + math.sin(a) * 9) for a in (i * math.pi / 40 for i in range(80))]
    _links(icon, pts, SILV5)
    setting = poly([(16, 20), (21, 23), (16, 29), (11, 23)])
    part(icon, setting, SILV5[2], lambda x, y: SILV5[1] if x < 16 else SILV5[3])
    gem = poly([(16, 21), (19, 23), (16, 27), (13, 23)])
    part(icon, gem, BLUE5[2], lambda x, y: BLUE5[0] if (x, y) in ((15, 22), (14, 23)) else BLUE5[1] if x < 16 and y < 24 else BLUE5[2] if y < 25 else BLUE5[3])
    return icon


@_item("spiked_collar")
def spiked_collar():
    # A thick black collar studded with steel spikes all round.
    icon = Icon()
    for k in range(10):
        a = k * math.pi / 5 + 0.3
        cx, cy = 16 + math.cos(a) * 10.5, 15 + math.sin(a) * 8.5
        tx, ty = 16 + math.cos(a) * 13.2, 15 + math.sin(a) * 12
        nx, ny = -math.sin(a) * 1.8, math.cos(a) * 1.8
        sp = poly([(cx + nx, cy + ny), (tx, ty), (cx - nx, cy - ny)])
        part(icon, sp, IRON5[2], lambda x, y, a=a: "f0f4fa" if math.cos(a) < 0 and x < 16 or math.sin(a) < -0.3 else IRON5[1] if math.cos(a) < 0.3 else IRON5[3])
    _band(icon, 16, 15, 11.5, 9, 4.0, BLACK5)
    for k in range(6):
        a = 0.6 + k * 0.38
        paint(icon, [(round(16 + math.cos(a) * 10), round(15 + math.sin(a) * 7.4))], IRON5[0])
    return icon


def _charm_ring(icon, cx, top, cols=SILV5):
    _loop(icon, cx, top + 2, 2.4, cols)


@_item("lucky_charm")
def lucky_charm():
    # A four-leaf clover pressed in a little glass charm on a ring.
    icon = Icon()
    _charm_ring(icon, 16, 2)
    cap = {(x, y) for y in (6, 7) for x in range(14, 19)}
    part(icon, cap, SILV5[2], lambda x, y: SILV5[1] if y == 6 else SILV5[3])
    disc = ell(16, 18, 10, 10.5)
    part(icon, disc, GLASS5[2], lambda x, y: SILV5[1] if math.hypot(x + 0.5 - 16, y + 0.5 - 18) > 9.2 and x + y < 34 else SILV5[3] if math.hypot(x + 0.5 - 16, y + 0.5 - 18) > 9.2 else GLASS5[1] if x + y < 30 else GLASS5[2])
    paint(icon, line((16, 18), (19, 26)), "3a7a28")
    for (dx, dy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        lf = ell(16 + dx * 1.6, 17.5 + dy * 3.8, 2.4, 2.4) | ell(16 + dx * 3.8, 17.5 + dy * 1.6, 2.4, 2.4) | ell(16 + dx * 2.6, 17.5 + dy * 2.6, 2.2, 2.2)
        paint(icon, lf, lambda x, y: "8ad050" if x + y < 31 else "5aa838" if x + y < 36 else "3a7e28")
        paint(icon, line((16, 17), (round(16 + dx * 3), round(17 + dy * 3))), "2e6a22")
    paint(icon, [(10, 13), (11, 12), (12, 11), (10, 14)], "ffffff")
    return icon


@_item("swift_charm")
def swift_charm():
    # A little silver wing on a ring, light blue enamel on its feathers.
    icon = Icon()
    _charm_ring(icon, 8, 3)
    for k, (tip, w) in enumerate((((28, 10), 2.4), ((27, 15), 2.4), ((25, 20), 2.2), ((21, 24), 2.0))):
        leaf(icon, (9, 10 + k * 2), tip, w, cols=(SILV5[0], "a8d4f8" if k % 2 == 0 else "c8e4ff", "7ab0e0", SILV5[3]), vein=False, bend=-1.5)
    base = ell(10, 12, 3.4, 3)
    part(icon, base, SILV5[2], _tone4(SILV5, 9, 11, 3.4, 3))
    return icon


def _heart(cx, cy, r):
    return ell(cx - r * 0.55, cy - r * 0.2, r * 0.62, r * 0.6) | ell(cx + r * 0.55, cy - r * 0.2, r * 0.62, r * 0.6) | \
        poly([(cx - r * 1.15, cy), (cx + r * 1.15, cy), (cx, cy + r * 1.25)])


@_item("heart_charm")
def heart_charm():
    # A small red enamel heart in a gold frame on a ring.
    icon = Icon()
    _charm_ring(icon, 16, 2, GOLD5)
    frame = _heart(16, 16, 11)
    part(icon, frame, GOLD5[2], _tone4(GOLD5, 12, 11, 12, 12))
    enamel = _heart(16, 16, 8.4)
    part(icon, enamel, RED5[2], lambda x, y: RED5[0] if (x - 10) ** 2 + (y - 12) ** 2 < 4 else RED5[1] if x + y < 30 else RED5[2] if x + y < 37 else RED5[3])
    paint(icon, [(10, 11), (11, 11), (10, 12)], "ffe0e4")
    return icon


@_item("taming_treat")
def taming_treat():
    # A bone-shaped biscuit, golden baked, with a little heart iced on it.
    icon = Icon()
    bake = ("fff0c0", "f0c878", "d8a050", "a87430")
    tube(icon, [(8 + t, 16) for t in range(17)], 3.4, 3.4, bake)
    for (x, y) in ((6.5, 12.5), (6.5, 19.5), (25.5, 12.5), (25.5, 19.5)):
        blob(icon, bake[2], x, y, 3.2, bake)
    heart = {(15, 14), (17, 14), (14, 15), (15, 15), (16, 15), (17, 15), (18, 15), (15, 16), (16, 16), (17, 16), (16, 17)}
    paint(icon, heart, lambda x, y: "ffd0e0" if (x, y) in ((15, 14), (14, 15)) else "f07aa0")
    for (x, y) in ((11, 15), (21, 17), (9, 17), (23, 14)):
        paint(icon, [(x, y)], bake[3])
    return icon


# ================================================================ saddles

def _saddle(icon, seat, skirt, frame, cantle=8, horn=True, cloth=None, studs=None, stirrup=IRON5):
    """A saddle seen from the side: a raised cantle at the back (left), the
    seat dipping low in the middle, the pommel and horn at the front, a
    stitched skirt behind and a fender strap down to the stirrup."""
    if cloth:
        pad = poly([(5, 13), (28, 13), (28, 23), (26, 25), (7, 25), (5, 23)])
        part(icon, pad, cloth[2], lambda x, y: cloth[1] if y < 15 else cloth[0] if y == 22 and 6 < x < 27 else
             cloth[3] if y > 23 else cloth[2])
    sk = poly([(4, 14), (27, 14), (27, 20), (25, 22), (6, 22), (4, 20)])
    part(icon, sk, skirt[2], lambda x, y: skirt[3] if y > 20 or x > 25 else skirt[1] if x < 7 else
         skirt[0] if (x, y) in sk and ((x, y + 1) not in sk or y == 15) and x % 2 else skirt[2])
    fender = {(x, y) for y in range(18, 26) for x in range(13, 18)}
    part(icon, fender, skirt[2], lambda x, y: skirt[1] if x == 13 else skirt[3] if x == 17 else skirt[2])
    paint(icon, [(14, 23), (15, 23), (16, 23)], BRASS5[1])
    st = {(x, y) for y in range(26, 30) for x in range(11, 20)} - {(x, y) for y in range(26, 28) for x in range(13, 18)}
    part(icon, st, stirrup[2], lambda x, y: stirrup[1] if y == 26 or x < 13 else stirrup[3] if y == 29 or x > 17 else stirrup[2])
    top = [(round(x), round(y)) for (x, y) in bezier((4, cantle), (15, 23 - cantle * 0.4), (24, 10), 40)]
    tops = {}
    for (x, y) in top:
        tops[x] = min(tops.get(x, 99), y)
    body = {(x, y) for x, ty in tops.items() for y in range(ty, 18)} | {(3, y) for y in range(cantle + 1, 18)} | \
        {(x, y) for x in (25, 26) for y in range(12, 18)}
    lo = 17

    def t(x, y):
        ty = tops.get(x, cantle + 2)
        if y == ty and x < 9:
            return seat[0]
        if y - ty < 2:
            return seat[1]
        if y >= lo:
            return seat[3]
        return seat[3] if x > 24 else seat[2]
    part(icon, body, seat[2], t)
    if horn:
        neck = {(x, y) for y in range(7, 12) for x in (24, 25)}
        part(icon, neck, frame[2], lambda x, y: frame[1] if x == 24 else frame[3])
        cap = ell(25, 6, 2.6, 1.5)
        part(icon, cap, frame[2], lambda x, y: frame[0] if y < 6 and x < 26 else frame[1] if y < 6 else frame[3])
    for x in range(5, 24, 2):
        ty = tops.get(x)
        if ty is not None and ty + 2 < lo:
            paint(icon, [(x, ty + 2)], seat[3])
    if studs:
        for (x, y) in ((7, 19), (11, 21), (20, 21), (24, 19)):
            paint(icon, [(x, y)], studs)


@_item("riding_saddle")
def riding_saddle():
    # A brown leather riding saddle: a high cantle, a horn, stirrups.
    icon = Icon()
    _saddle(icon, LEATH5, DLEATH5, DLEATH5)
    return icon


@_item("racing_saddle")
def racing_saddle():
    # A small light racing saddle, low and flat, on a blue cloth.
    icon = Icon()
    _saddle(icon, ("f8dcb8", "e0b888", "c09464", "8a6a44"), ("e0b888", "c09464", "a07848", "7a5834"), LEATH5,
            cantle=11, horn=False, cloth=BLUE5, stirrup=SILV5)
    return icon


@_item("heartwood_saddle")
def heartwood_saddle():
    # A saddle with a frame of red heartwood, gold studs, a crimson seat.
    icon = Icon()
    heartwood = ("e8a088", "c06a54", "984a3c", "6a2e26")
    _saddle(icon, RED5, heartwood, heartwood, studs=GOLD5[1], stirrup=GOLD5)
    return icon


# ================================================================ barding

@_item("padded_barding")
def padded_barding():
    # Quilted cloth horse armour: a padded blanket stitched in diamonds.
    icon = Icon()
    quilt = ("fff4dc", "eadcbc", "ccb894", "a08c68")
    shape = poly([(5, 6), (27, 6), (28, 24), (24, 27), (20, 24), (16, 27), (12, 24), (8, 27), (4, 24)])

    def t(x, y):
        u, v = (x + y) % 6, (x - y) % 6
        if u == 0 or v == 0:
            return quilt[3]
        if u == 1 or v == 1:
            return quilt[0] if x < 22 else quilt[1]
        return quilt[1] if x < 14 else quilt[2]
    part(icon, shape, quilt[2], t)
    trim = {(x, y) for y in (6, 7) for x in range(5, 28)}
    part(icon, trim, RED5[2], lambda x, y: RED5[1] if y == 6 else RED5[3])
    return icon


def _barding(icon, metal, trim=None, crest=None):
    """A neck guard of overlapping lames curving down from the poll, and a
    chamfron face plate beside it."""
    for k in range(6):
        y = 5 + k * 4
        x0 = 3 + k * 0.8
        lame = {(x, yy) for yy in range(y, y + 5) for x in range(round(x0), round(x0 + 12 - k * 0.3))}
        part(icon, lame, metal[2], lambda x, yy, y=y, x0=x0: (trim[1] if yy == y + 4 else metal[0] if yy == y else metal[1] if x < x0 + 4 else metal[2] if x < x0 + 9 else metal[3]) if trim else
             (metal[0] if yy == y else metal[1] if x < x0 + 4 else metal[2] if x < x0 + 9 else metal[3] if yy < y + 4 else metal[4]))
    face = poly([(20, 4), (27, 4), (28, 10), (26, 27), (23, 29), (20, 27), (19, 10)])
    part(icon, face, metal[2], lambda x, y: metal[0] if x == 20 or y == 4 else metal[1] if x < 23 else metal[2] if x < 26 else metal[3])
    paint(icon, [(x, 12) for x in range(19, 29)], metal[4])
    if trim:
        edge = {(x, y) for (x, y) in face if any((x + dx, y + dy) not in face for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        paint(icon, edge, lambda x, y: trim[0] if x < 23 or y < 6 else trim[2])
    if crest:
        heart = _heart(23.5, 18, 2.6)
        paint(icon, heart, lambda x, y: crest[0] if x + y < 40 else crest[1])
    for y in (7, 24):
        paint(icon, [(23, y)], metal[4] if not trim else trim[1])


@_item("iron_barding")
def iron_barding():
    # Iron horse armour: overlapping plates down a neck piece and a
    # chamfron for the face.
    icon = Icon()
    _barding(icon, IRON5)
    return icon


@_item("heartsteel_barding")
def heartsteel_barding():
    # Crimson heartsteel horse armour with gold trim and a heart crest on
    # the chamfron.
    icon = Icon()
    _barding(icon, ("ffb0b4", "e05a64", "b8364a", "8a2236", "5a1424"), trim=(GOLD5[0], GOLD5[2], GOLD5[3]), crest=(GOLD5[1], GOLD5[3]))
    return icon


# ============================================================ worn things

@_item("hunters_circlet")
def hunters_circlet():
    # A circlet of braided leather and brass with a wolf's tooth at the
    # brow.
    icon = Icon()
    pix = _band(icon, 16, 13, 12, 8.5, 2.6, LEATH5)
    paint(icon, [p for p in pix if (p[0] + p[1]) % 3 == 0], lambda x, y: LEATH5[3] if y < 13 else LEATH5[0])
    for x in (7, 25):
        clasp = {(x, y) for y in range(15, 19)} | {(x + 1, y) for y in range(15, 19)}
        paint(icon, clasp, BRASS5[1] if x < 16 else BRASS5[3])
    tooth = poly([(14, 21), (18, 21), (16, 29)])
    part(icon, tooth, BONE5[2], lambda x, y: BONE5[0] if x < 16 else BONE5[2] if y < 26 else BONE5[3])
    blob(icon, BRASS5[2], 16, 20.5, 1.6, BRASS5[:4])
    return icon


@_item("scholars_band")
def scholars_band():
    # A blue headband with a silver clasp holding a small lens.
    icon = Icon()
    _band(icon, 16, 13, 12, 8.5, 3.2, BLUE5)
    clasp = ell(16, 20, 4.6, 4.6)
    part(icon, clasp, SILV5[2], lambda x, y: SILV5[1] if x + y < 35 else SILV5[3])
    lens = ell(16, 20, 3.2, 3.2)
    part(icon, lens, GLASS5[2], lambda x, y: GLASS5[0] if x + y < 33 else GLASS5[1] if x + y < 37 else GLASS5[3])
    paint(icon, [(14, 18), (15, 18), (14, 19)], "ffffff")
    return icon


@_item("cooks_kerchief")
def cooks_kerchief():
    # A red-and-white checked kerchief knotted at one corner.
    icon = Icon()
    cloth = poly([(4, 7), (25, 7), (15, 28)])

    def t(x, y):
        red = ((x // 3) + (y // 3)) % 2 == 0
        both = (x // 3) % 2 == 0 and (y // 3) % 2 == 0
        shade = (x - 16) * 0.6 + (y - 7) * 0.3 > 4
        if both:
            return RED5[3] if shade else RED5[2]
        if red:
            return RED5[2] if shade else RED5[1]
        return CLOTH5[2] if shade else CLOTH5[0]
    part(icon, cloth, RED5[2], t)
    paint(icon, [(x, 7) for x in range(4, 26)], RED5[0])
    knot = ell(24, 8, 3, 2.6)
    part(icon, knot, RED5[2], _tone4(RED5, 23, 7, 3, 2.6))
    tail = poly([(25, 9), (28, 14), (26, 15), (24, 10)])
    part(icon, tail, RED5[2], lambda x, y: RED5[1] if x < 26 else RED5[3])
    return icon


@_item("woodwrights_apron")
def woodwrights_apron():
    # A brown leather apron with a pocket holding a pencil and a chisel.
    icon = Icon()
    for (a, b) in (((10, 9), (7, 2)), ((21, 9), (24, 2))):
        _cord(icon, [a, b], (LEATH5[1], LEATH5[2], LEATH5[3]))
    apron = poly([(10, 8), (21, 8), (22, 14), (27, 15), (26, 29), (5, 29), (4, 15), (9, 14)])
    part(icon, apron, LEATH5[2], lambda x, y: LEATH5[1] if x < 9 else LEATH5[3] if x > 23 else LEATH5[2] if (x + y // 2) % 7 else LEATH5[3])
    pencil = set(line((12, 18), (12, 13)))
    part(icon, pencil, "e8c040", lambda x, y: "f8e070" if y > 13 else "3a2e24")
    chisel = set(line((19, 19), (19, 12)))
    part(icon, chisel, IRON5[2], lambda x, y: IRON5[0] if y < 15 else WOOD5[1])
    pocket = {(x, y) for y in range(18, 25) for x in range(9, 23)}
    part(icon, pocket, LEATH5[2], lambda x, y: LEATH5[0] if y == 18 else LEATH5[3] if y == 24 or x == 22 else LEATH5[1] if x == 9 else LEATH5[2])
    paint(icon, [(x, 19) for x in range(9, 23) if x % 2], LEATH5[4])
    return icon


@_item("smiths_vest")
def smiths_vest():
    # A heavy grey smith's vest with scorch marks and riveted straps.
    icon = Icon()
    grey = ("c8c4c8", "a09ca4", "7e7a84", "5e5a66", "403c48")
    vest = poly([(6, 6), (12, 4), (16, 11), (20, 4), (26, 6), (27, 28), (5, 28)])
    part(icon, vest, grey[2], lambda x, y: grey[1] if x < 10 else grey[3] if x > 22 else grey[2])
    paint(icon, [(16, y) for y in range(11, 28)], grey[4])
    paint(icon, [(15, y) for y in range(11, 28)], grey[0])
    for y in (15, 22):
        strap = {(x, yy) for x in range(5, 28) for yy in (y, y + 1)}
        part(icon, strap, LEATH5[3], lambda x, yy, y=y: LEATH5[1] if yy == y else LEATH5[3])
        paint(icon, [(8, y), (24, y)], BRASS5[1])
    for (x, y) in ((9, 10), (10, 11), (22, 25), (21, 26), (23, 26), (8, 25)):
        paint(icon, [(x, y)], "3a3036")
    return icon


@_item("alchemists_bandolier")
def alchemists_bandolier():
    # A diagonal leather strap with four small potion vials in loops.
    icon = Icon()
    strap = {(x, y) for x in range(32) for y in range(32) if abs((x + y) - 31) <= 2 and 3 <= x <= 28 and 3 <= y <= 28}
    part(icon, strap, LEATH5[2], lambda x, y: LEATH5[1] if x + y < 30 else LEATH5[3] if x + y > 32 else LEATH5[2])
    for k, liq in enumerate((("b8f0a0", "5ab83a", "2e7a24"), ("ffb0b8", "e03446", "8a1428"), ("b8d8ff", "4a7ae0", "24408a"), ("fff0a0", "e8b830", "a87818"))):
        cx, cy = 8 + k * 5, 26 - k * 5
        body = {(x, y) for y in range(cy - 4, cy + 3) for x in range(cx - 2, cx + 2)}
        part(icon, body, liq[1], lambda x, y, cx=cx, cy=cy, liq=liq: GLASS5[1] if y == cy - 4 else liq[0] if x == cx - 2 else liq[1] if x < cx + 1 else liq[2])
        cork = {(cx - 1, cy - 6), (cx, cy - 6), (cx - 1, cy - 5), (cx, cy - 5)}
        part(icon, cork, WOOD5[2], lambda x, y: WOOD5[1] if x < 16 else WOOD5[2])
        loopband = {(x, cy) for x in range(cx - 3, cx + 3)}
        part(icon, loopband, LEATH5[3], lambda x, y: LEATH5[3])
    return icon


@_item("wayfarers_anklet")
def wayfarers_anklet():
    # A woven cord anklet with a brass bell and a little compass charm.
    icon = Icon()
    pix = _band(icon, 16, 12, 12, 8, 2.2, ("f0dcb0", "d4b47a", "b08c54", "866434"))
    paint(icon, [p for p in pix if (p[0] - p[1]) % 3 == 0], "866434")
    bell = ell(11, 23, 3, 3)
    part(icon, bell, BRASS5[2], _tone4(BRASS5, 10, 22, 3, 3))
    paint(icon, [(10, 25), (11, 25), (12, 25)], BRASS5[4])
    _cord(icon, [(11, 19), (11, 20)])
    comp = ell(21, 24, 4, 4)
    part(icon, comp, SILV5[2], lambda x, y: SILV5[1] if math.hypot(x + 0.5 - 21, y + 0.5 - 24) > 3 and x + y < 45 else SILV5[3] if math.hypot(x + 0.5 - 21, y + 0.5 - 24) > 3 else CLOTH5[0])
    paint(icon, [(21, 22), (21, 23)], "e03446")
    paint(icon, [(21, 25), (21, 26)], IRON5[3])
    _cord(icon, [(21, 19), (21, 20)])
    return icon


@_item("tide_charm")
def tide_charm():
    # A spiral sea shell on a cord, teal and pearly.
    icon = Icon()
    _cord(icon, [(16, 2), (12, 5), (13, 8)])
    _cord(icon, [(16, 2), (20, 5), (19, 8)])
    shell = ell(16, 18, 10, 10)
    teal = ("e8fffc", "8ae0d8", "4ab0b0", "2a7e84", "1a5458")

    def t(x, y):
        dx, dy = x + 0.5 - 16, y + 0.5 - 18
        r = math.hypot(dx, dy)
        a = math.atan2(dy, dx)
        s = (r - (a + math.pi) * 1.4) % 4.4
        if s < 1.0:
            return teal[3]
        if s < 2.0:
            return teal[0] if dx + dy < 0 else teal[1]
        return teal[1] if dx + dy < -4 else teal[2] if dx + dy < 6 else teal[3]
    part(icon, shell, teal[2], t)
    paint(icon, ell(16, 18, 1.4, 1.4), "f8f0ff")
    return icon


@_item("quickstep_spurs")
def quickstep_spurs():
    # A pair of silver spurs with star rowels.
    icon = Icon()
    for (cx, cy) in ((9, 9), (12, 21)):
        rx, ry = 6.0, 4.4
        band = {(x, y) for (x, y) in ell(cx, cy, rx, ry)
                if math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry) > 0.66 and x + 0.5 >= cx - rx * 0.45}
        part(icon, band, SILV5[2], lambda x, y, cx=cx, cy=cy: SILV5[0] if y > cy + 1 and x < cx + 3 else SILV5[1] if y < cy else SILV5[3] if x > cx + 3 else SILV5[2])
        for sy in (round(cy - ry) + 1, round(cy + ry) - 2):
            strap = {(x, y) for x in range(round(cx - rx * 0.45) - 3, round(cx - rx * 0.45)) for y in (sy, sy + 1)}
            part(icon, strap, LEATH5[2], lambda x, y, sy=sy: LEATH5[1] if y == sy else LEATH5[3])
        neck = {(x, y) for x in range(round(cx + rx) - 1, round(cx + rx) + 4) for y in (cy - 1, cy)}
        part(icon, neck, SILV5[2], lambda x, y, cy=cy: SILV5[1] if y == cy - 1 else SILV5[3])
        sx, sy = round(cx + rx) + 7, cy
        star = set()
        for k in range(6):
            a = k * math.pi / 3 + 0.25
            star |= set(line((sx, sy), (round(sx + math.cos(a) * 3.6), round(sy + math.sin(a) * 3.6))))
        star |= ell(sx + 0.5, sy + 0.5, 1.5, 1.5)
        part(icon, star, SILV5[2], lambda x, y, sx=sx, sy=sy: SILV5[3] if (x, y) == (sx, sy) else SILV5[0] if x < sx and y < sy else SILV5[1] if x <= sx or y < sy else SILV5[3])
    return icon


def _glove(icon, x0, y0, cols, cuff, plates=None, flip=False):
    """A work glove standing fingers-up: a broad palm, four finger bumps,
    a thumb out to the side, a cuff below."""
    palm = {(x, y) for y in range(y0 + 6, y0 + 16) for x in range(x0, x0 + 10)}
    fingers = set()
    for k in range(4):
        fx = x0 + k * 2.5 + 1
        fingers |= {(x, y) for (x, y) in ell(fx + 0.5, y0 + 5, 1.3, 4.2) if y >= y0 + 1}
    thumb = ell(x0 + (10.5 if flip else -0.5), y0 + 11, 1.5, 3.6)
    shape = palm | fingers | thumb
    part(icon, shape, cols[2], lambda x, y: cols[0] if (x - 1, y) not in shape and y < y0 + 12 else cols[1] if x < x0 + 4 else cols[2] if x < x0 + 8 else cols[3])
    for k in range(1, 4):
        paint(icon, [(round(x0 + k * 2.5), y) for y in range(y0 + 2, y0 + 7)], cols[3])
    cf = {(x, y) for y in range(y0 + 16, y0 + 20) for x in range(x0 - 1, x0 + 11)}
    part(icon, cf, cuff[2], lambda x, y: cuff[0] if y == y0 + 16 else cuff[1] if x < x0 + 3 else cuff[3] if x > x0 + 8 else cuff[2])
    if plates:
        for k in range(4):
            px = round(x0 + k * 2.5 + 1)
            part(icon, {(px, y0 + 7), (px + 1, y0 + 7), (px, y0 + 8), (px + 1, y0 + 8)}, plates[2],
                 lambda x, y: plates[0] if y == y0 + 7 and x == px else plates[1] if y == y0 + 7 else plates[3])


@_item("miners_gauntlets")
def miners_gauntlets():
    # A pair of thick brown work gloves with iron knuckle plates.
    icon = Icon()
    _glove(icon, 6, 6, LEATH5, DLEATH5, plates=IRON5)
    _glove(icon, 16, 8, LEATH5, DLEATH5, plates=IRON5, flip=True)
    return icon


@_item("duelists_grips")
def duelists_grips():
    # Fine red fencing gloves with gold-stitched cuffs.
    icon = Icon()
    cuff = (GOLD5[0], RED5[3], RED5[3], RED5[4])
    _glove(icon, 6, 6, RED5, cuff)
    _glove(icon, 16, 8, RED5, cuff, flip=True)
    for (x0, y0) in ((6, 6), (16, 8)):
        paint(icon, [(x, y0 + 18) for x in range(x0, x0 + 10, 2)], GOLD5[1])
    return icon


def _roll(icon, x0, x1, cy, ry, cols, stripe=None):
    """A roll of cloth lying on its side: its body lit along the top, the
    spiral showing on its right end."""
    body = {(x, y) for y in range(round(cy - ry), round(cy + ry)) for x in range(x0, x1)}
    part(icon, body, cols[2], lambda x, y: cols[0] if y == round(cy - ry) else cols[1] if y < cy - 1 else cols[2] if y < cy + ry - 2 else cols[3])
    if stripe:
        paint(icon, [(x, round(cy + ry) - 3) for x in range(x0, x1)], stripe)
    rx = ry * 0.6
    end = ell(x1, cy, rx, ry)

    def t(x, y):
        r = math.hypot((x + 0.5 - x1) / rx, (y + 0.5 - cy) / ry) * 3.5
        return cols[3] if round(r) % 2 == 0 else cols[0] if y < cy else cols[1]
    part(icon, end, cols[2], t)
    left = ell(x0, cy, rx * 0.55, ry)
    part(icon, left, cols[2], lambda x, y: cols[1] if y < cy else cols[3])


@_item("brawlers_wraps")
def brawlers_wraps():
    # Two rolls of cloth hand wraps, one unrolled in a strip.
    icon = Icon()
    wrap = ("fffcf4", "ece4d4", "cec2aa", "a09478")
    strip = {(round(x), round(y)) for (x, y) in bezier((19, 24), (25, 28), (29, 27), 40)}
    strip |= {(x, y + 1) for (x, y) in strip} | {(x - 1, y) for (x, y) in strip}
    part(icon, strip, wrap[2], lambda x, y: wrap[1] if (x, y - 1) not in strip else wrap[3] if (x, y + 1) not in strip else wrap[2])
    paint(icon, [(28, 27), (28, 28)], RED5[2])
    _roll(icon, 6, 17, 10, 5, wrap, stripe=RED5[2])
    _roll(icon, 8, 19, 21, 5, wrap, stripe=RED5[2])
    return icon


# ================================================================== odds

@_item("orb_of_awakening")
def orb_of_awakening():
    # The Orb of Awakening: a gold-ringed glass sphere with a slow fire
    # turning inside.
    icon = Icon()
    stand = poly([(10, 27), (22, 27), (20, 23), (12, 23)])
    part(icon, stand, GOLD5[2], lambda x, y: GOLD5[1] if y < 25 else GOLD5[3])
    orb = ell(16, 14, 10, 10)

    def t(x, y):
        dx, dy = x + 0.5 - 16, y + 0.5 - 14
        r = math.hypot(dx, dy)
        a = math.atan2(dy, dx)
        swirl = math.sin(a * 2 + r * 0.6)
        if r > 9:
            return GLASS5[1] if dx + dy < 0 else GLASS5[3]
        if r < 2.5:
            return "fffbe0"
        if swirl > 0.6:
            return "ffd060" if r < 6 else "ff9a30"
        if swirl > 0:
            return "e85a28"
        return "8a2a20" if r > 6 else "b83a20"
    part(icon, orb, "e85a28", t)
    ring = {(x, y) for (x, y) in ell(16, 14, 12, 3.2) if math.hypot((x + 0.5 - 16) / 12, (y + 0.5 - 14) / 3.2) > 0.62 and (y + 0.5 > 14 or (x, y) not in orb)}
    part(icon, ring, GOLD5[2], lambda x, y: GOLD5[0] if y > 15 and x < 16 else GOLD5[1] if y > 14 else GOLD5[3])
    paint(icon, [(11, 8), (12, 7), (10, 9)], "ffffff")
    return icon


@_item("bedroll")
def bedroll():
    # A rolled red blanket tied with two leather straps.
    icon = Icon()
    body = {(x, y) for y in range(10, 24) for x in range(5, 24)}
    part(icon, body, RED5[2], lambda x, y: RED5[0] if y == 11 else RED5[1] if y < 15 else RED5[2] if y < 21 else RED5[3])
    end = ell(24, 16.5, 4.2, 7)

    def t(x, y):
        r = math.hypot((x + 0.5 - 24) / 4.2, (y + 0.5 - 16.5) / 7) * 4
        return RED5[3] if round(r) % 2 == 0 else RED5[1] if x + y < 41 else RED5[2]
    part(icon, end, RED5[2], t)
    left = ell(5, 16.5, 2.4, 7)
    part(icon, left, RED5[2], lambda x, y: RED5[1] if y < 15 else RED5[3])
    for x in (10, 18):
        strap = {(xx, y) for y in range(9, 25) for xx in (x, x + 1)}
        part(icon, strap, LEATH5[3], lambda xx, y, x=x: LEATH5[1] if xx == x else LEATH5[3])
        paint(icon, [(x, 22), (x + 1, 22)], BRASS5[1])
    return icon


@_item("lull_doll")
def lull_doll():
    # Number 31's doll: a small worn rag doll with button eyes, one ear
    # mended with red thread.
    icon = Icon()
    rag = ("fff8ee", "eee2d0", "cebea4", "a8967c")
    for (a, b) in (((12, 22), (10, 29)), ((20, 22), (22, 29)), ((10, 16), (5, 21)), ((22, 16), (27, 21))):
        tube(icon, [(a[0] + (b[0] - a[0]) * t / 8, a[1] + (b[1] - a[1]) * t / 8) for t in range(9)], 2.0, 1.8, rag)
    body = ell(16, 19, 6, 6.5)
    part(icon, body, rag[2], _tone4(rag, 14, 16, 6, 6.5))
    patch = {(x, y) for y in range(19, 22) for x in range(17, 20)}
    part(icon, patch, "8ab0d4", lambda x, y: "a8c8e8" if (x + y) % 2 else "6a90b8")
    for (cx, ear_c) in ((10, 1), (22, 0)):
        ear = ell(cx, 5, 2.4, 2.6)
        part(icon, ear, rag[2], _tone4(rag, cx - 1, 4, 2.4, 2.6))
    paint(icon, [(10, 4), (11, 5), (10, 6), (9, 5)], "d02838")
    head = ell(16, 10, 7, 6.5)
    part(icon, head, rag[2], _tone4(rag, 14, 8, 7, 6.5))
    for x in (13, 19):
        paint(icon, [(x, 10), (x + 1, 10), (x, 11), (x + 1, 11)], "2a2430")
        paint(icon, [(x, 10)], "6a6478")
    paint(icon, [(15, 14), (16, 13), (17, 14)], rag[3])
    paint(icon, [(16, 12)], "e8a8a8")
    return icon


@_item("noble_mask")
def noble_mask():
    # A white porcelain mask with a fixed smile, gold edging, one crack.
    icon = Icon()
    mask = ell(16, 16, 11, 13)
    porc = ("ffffff", "f6f4f8", "dcd8e4", "b0aac0")
    part(icon, mask, porc[2], lambda x, y: GOLD5[1] if math.hypot((x + 0.5 - 16) / 11, (y + 0.5 - 16) / 13) > 0.9 and x + y < 34 else GOLD5[3] if math.hypot((x + 0.5 - 16) / 11, (y + 0.5 - 16) / 13) > 0.9 else _tone4(porc, 13, 11, 11, 13)(x, y))
    for cx in (11, 21):
        eye = {(x, y) for (x, y) in ell(cx, 13, 3, 1.8)}
        paint(icon, eye, "1a1622")
        paint(icon, [(x, 11) for x in range(cx - 2, cx + 3)], porc[3])
    smile = {(round(x), round(y)) for (x, y) in bezier((9, 20), (16, 27), (23, 20), 20)}
    paint(icon, smile, "c83848")
    paint(icon, {(x, y + 1) for (x, y) in smile if 12 < x < 20}, "e87a88")
    paint(icon, [(20, 4), (20, 5), (19, 6), (20, 7), (21, 8), (20, 9)], porc[3])
    paint(icon, [(9, 8), (10, 7)], "ffffff")
    return icon


# ================================================================= keys

def _key(icon, cols, bow, teeth, shaft_x=15, top=12, bottom=28):
    """An upright key: a bow (pixels given) at the top, a round shaft lit
    on its left, the bit with its teeth to the right at the bottom."""
    shaft = {(x, y) for y in range(top, bottom + 1) for x in (shaft_x, shaft_x + 1, shaft_x + 2)}
    part(icon, shaft, cols[2], lambda x, y: cols[0] if x == shaft_x else cols[2] if x == shaft_x + 1 else cols[3])
    bit = set()
    for (y, w) in teeth:
        bit |= {(x, yy) for yy in (y, y + 1) for x in range(shaft_x + 3, shaft_x + 3 + w)}
    part(icon, bit, cols[2], lambda x, y: cols[1] if y % 2 == teeth[0][0] % 2 else cols[3])
    part(icon, bow, cols[2], _tone4(cols, 16, min(p[1] for p in bow) + 2, 7, 7))


def _ringbow(cx, cy, r, hole):
    return {(x, y) for (x, y) in ell(cx, cy, r, r) if math.hypot(x + 0.5 - cx, y + 0.5 - cy) > hole}


@_item("gate_key_e")
def gate_key_e():
    # An E-rank gate key: plain grey iron, a ring bow, one tooth.
    icon = Icon()
    _key(icon, IRON5, _ringbow(16.5, 7.5, 5.4, 2.6), [(25, 4)])
    return icon


@_item("gate_key_d")
def gate_key_d():
    # A D-rank gate key: green bronze, a square bow, two teeth.
    icon = Icon()
    bronze = ("d8f0c0", "8ac878", "5a9a50", "3a6e38", "244a24")
    bow = {(x, y) for y in range(2, 13) for x in range(11, 22)} - {(x, y) for y in range(5, 10) for x in range(14, 19)}
    _key(icon, bronze, bow, [(22, 4), (26, 3)])
    return icon


@_item("gate_key_c")
def gate_key_c():
    # A C-rank gate key: blue steel, a diamond bow with a blue stone.
    icon = Icon()
    steel = ("e0f0ff", "9ac0e8", "6a90c8", "44649a", "2c4068")
    bow = poly([(16.5, 1), (23, 7.5), (16.5, 14), (10, 7.5)])
    _key(icon, steel, bow, [(21, 4), (25, 3)])
    blob(icon, "3a6ae0", 16.5, 7.5, 2.2, ("d8ecff", "6a9aff", "3a6ae0", "1e3a98"))
    return icon


@_item("gate_key_b")
def gate_key_b():
    # A B-rank gate key: violet metal, a bow like a star, glowing.
    icon = Icon()
    violet = ("f0d8ff", "c08af0", "9058d0", "62349e", "3e1e6a")
    bow = set()
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        bow |= poly([(16.5 + math.cos(a) * 6.8, 7.5 + math.sin(a) * 6.8), (16.5 + math.cos(a + 0.6) * 2.6, 7.5 + math.sin(a + 0.6) * 2.6),
                     (16.5 + math.cos(a - 0.6) * 2.6, 7.5 + math.sin(a - 0.6) * 2.6)])
    bow |= ell(16.5, 7.5, 3, 3)
    _key(icon, violet, bow, [(21, 3), (24, 4), (27, 2)])
    paint(icon, ell(16.5, 7.5, 1.2, 1.2), "ffffff")
    _halo(icon, [(8, 4), (25, 4), (9, 13), (24, 13), (16, 0)], "d0a8ff")
    return icon


@_item("gate_key_a")
def gate_key_a():
    # An A-rank gate key: orange-gold with a sun-shaped bow and a red gem.
    icon = Icon()
    sun = ("fff0b0", "ffc060", "e88a30", "b05a1c", "783410")
    bow = ell(16.5, 7.5, 4.6, 4.6)
    for k in range(8):
        a = k * math.pi / 4
        bow |= set(line((round(16.5 + math.cos(a) * 4), round(7.5 + math.sin(a) * 4)), (round(16.5 + math.cos(a) * 6.6), round(7.5 + math.sin(a) * 6.6))))
    _key(icon, sun, bow, [(21, 4), (24, 3), (27, 4)])
    blob(icon, "d02030", 16.5, 7.5, 2.2, ("ffc0c8", "ff5a6a", "d02030", "7a1020"))
    return icon


@_item("gate_key_s")
def gate_key_s():
    # An S-rank gate key: red-black and crowned, a burning eye in its bow.
    icon = Icon()
    rb = ("e07a7a", "b03a40", "7a1e28", "4a1018", "2a080e")
    crown = poly([(9, 7), (10, 1), (13, 4), (16.5, 0), (20, 4), (23, 1), (24, 7)])
    bow = crown | ell(16.5, 9, 6, 4.6)
    _key(icon, rb, bow, [(22, 4), (25, 3), (28, 2)])
    eye = ell(16.5, 9, 3.4, 2)
    paint(icon, eye, lambda x, y: "fff0a0" if abs(x + 0.5 - 16.5) < 1 else "ff8a2a")
    paint(icon, [(16, 9)], "2a080e")
    for (x, y) in ((10, 1), (16, 0), (23, 1)):
        _halo(icon, [(x, y - 1)], "ffb040")
    return icon


@_item("dungeon_key")
def dungeon_key():
    # A big old iron dungeon key with a skull-shaped bow.
    icon = Icon()
    shaft = [(10 + t * 0.85, 10 + t * 0.85) for t in range(20)]
    tube(icon, shaft, 1.8, 1.8, IRON5[:4])
    bit = poly([(22, 26), (26, 21), (28, 23), (24, 28)]) | poly([(24, 23), (27, 26), (26, 27), (23, 24)])
    part(icon, bit, IRON5[2], lambda x, y: IRON5[1] if x + y < 49 else IRON5[3])
    skull = ell(9, 8, 6, 5.4) | {(x, y) for y in range(10, 15) for x in range(6, 13)}
    part(icon, skull, BONE5[2], _tone4(BONE5, 7, 6, 6, 6.5))
    for x in (6, 10):
        paint(icon, [(x, 9), (x + 1, 9), (x, 10), (x + 1, 10)], "1e1a1e")
    paint(icon, [(8, 12), (9, 12)], "4a3e34")
    paint(icon, [(x, 14) for x in range(6, 13) if x % 2], BONE5[3])
    return icon


# =============================================================== tokens

def _coin(icon, cx, cy, rx, ry, cols, rim=1.2, notched=False):
    disc = ell(cx, cy, rx, ry)
    if notched:
        disc = {(x, y) for (x, y) in disc if not (math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry) > 0.9 and round(math.atan2(y - cy, x - cx) * 4) % 2 == 0)}

    def t(x, y):
        d = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
        v = lit(x + 0.5, y + 0.5, cx, cy, rx, ry)
        if d > 1 - rim / rx:
            return cols[0] if v > 0.3 else cols[1] if v > -0.3 else cols[3]
        if d > 1 - (rim + 1) / rx:
            return cols[3] if v > 0 else cols[1]
        return cols[1] if v > 0.35 else cols[2]
    part(icon, disc, cols[2], t)
    return disc


@_item("gold_coins")
def gold_coins():
    # A heap of gold coins, a few standing on edge, one showing a crown.
    icon = Icon()
    for (cx, cy) in ((8, 26), (16, 27), (24, 26), (11, 23), (20, 23), (15, 20)):
        _coin(icon, cx, cy, 4.8, 2.6, GOLD5, rim=1.0)
        paint(icon, [(x, round(cy + 2)) for x in range(cx - 4, cx + 5)], GOLD5[3])
    _coin(icon, 18, 11, 6.4, 7, GOLD5)
    crown = {(15, 13), (16, 13), (17, 13), (18, 13), (19, 13), (20, 13), (21, 13), (15, 12), (18, 12), (21, 12), (15, 11), (18, 10), (21, 11), (16, 12), (17, 12), (19, 12), (20, 12)}
    paint(icon, crown, lambda x, y: GOLD5[4] if y == 13 else GOLD5[3])
    icon.sparkle(26, 5, H("fff4c0"))
    return icon


@_item("blood_token")
def blood_token():
    # A dark red coin stamped with a blood drop, its edge notched.
    icon = Icon()
    dark = ("e88a90", "b04050", "84283a", "5a1828", "380e18")
    _coin(icon, 16, 16, 12.5, 12.5, dark, rim=2, notched=True)
    drop = {(x, y) for (x, y) in ell(16, 19, 4, 4)} | poly([(12.5, 18), (16, 9), (19.5, 18)])
    paint(icon, drop, lambda x, y: "ff8a96" if x < 15 and y < 19 else "d02838" if x + y < 37 else "8a1428")
    return icon


@_item("festival_token")
def festival_token():
    # A bright gold festival token with a ribbon and a star in its middle.
    icon = Icon()
    for (pts, c) in (([(12, 20), (8, 29), (11, 28), (13, 30), (16, 21)], RED5), ([(16, 21), (19, 30), (21, 28), (24, 29), (20, 20)], BLUE5)):
        rib = poly(pts)
        part(icon, rib, c[2], lambda x, y, c=c: c[1] if x < 16 else c[2] if y < 26 else c[3])
    _coin(icon, 16, 13, 10.5, 10.5, GOLD5, rim=1.6)
    star = set()
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = 6 if k % 2 == 0 else 2.6
        pts.append((16 + math.cos(a) * r, 13.5 + math.sin(a) * r))
    star = poly(pts)
    paint(icon, star, lambda x, y: GOLD5[0] if x + y < 29 else GOLD5[1] if x + y < 32 else GOLD5[3])
    return icon


@_item("treasure_map")
def treasure_map():
    # A curling parchment map with a dotted path to a red X.
    icon = Icon()
    parch = ("fff6dc", "f0e0b8", "dcc896", "b8a070", "8a7450")
    sheet = poly([(7, 6), (25, 4), (26, 26), (7, 28)])
    part(icon, sheet, parch[2], lambda x, y: parch[1] if (x + y) % 11 else parch[2])
    for (x0, x1, y0, y1, flip) in ((4, 10, 4, 29, False), (23, 29, 3, 27, True)):
        roll = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1)}
        part(icon, roll, parch[2], cyl(parch[:4], x0, x1 - 1))
        paint(icon, ell((x0 + x1 - 1) / 2, y0 + 0.5, 2.6, 1.2), parch[3])
    path = [(10, 23), (12, 21), (13, 18), (15, 16), (17, 15), (19, 13)]
    paint(icon, path, "8a5a3a")
    paint(icon, [(11, 10), (12, 11), (13, 12), (14, 11)], "6a8a5a")
    for (a, b) in (((19, 9), (23, 13)), ((23, 9), (19, 13))):
        paint(icon, line(a, b), "d02838")
    return icon


@_item("rowboat")
def rowboat():
    # A small wooden rowboat with two oars resting across it.
    icon = Icon()
    OAR4 = ("fff0d0", "ecd0a0", "c8a470", "9a784a")
    inside = {(x, y) for (x, y) in ell(16, 14, 11, 3.2) if y <= 14}
    part(icon, inside, WOOD5[3], lambda x, y: WOOD5[4] if y < 13 else WOOD5[3])
    paint(icon, [(x, y) for x in (11, 12, 20, 21) for y in (12, 13)], WOOD5[1])
    hull = poly([(4, 11), (6, 14), (26, 14), (28, 10), (27, 19), (22, 24), (10, 24), (5, 19)])
    part(icon, hull, WOOD5[2], lambda x, y: WOOD5[0] if y == 14 or (x, y - 1) not in hull else WOOD5[1] if y < 17 else
         WOOD5[3] if y in (18, 21) else WOOD5[2] if y < 22 else WOOD5[3])
    for (a, b, bl) in (((8, 12), (22, 10), (25, 9.6)), ((24, 9), (10, 7), (7, 6.6))):
        shaft = set(line(a, b))
        part(icon, shaft, OAR4[1], lambda x, y: OAR4[0])
        paint(icon, {(x, y + 1) for (x, y) in shaft}, OAR4[2])
        blade = ell(bl[0], bl[1], 2.8, 1.5)
        part(icon, blade, OAR4[2], lambda px, py, b=bl: OAR4[0] if py < b[1] - 0.5 else OAR4[1] if py < b[1] + 0.5 else OAR4[3])
    _halo(icon, [(6, 26), (7, 26), (12, 27), (13, 27), (20, 27), (21, 27), (26, 26)], "a8d0f0")
    return icon


@_item("bandage")
def bandage():
    # A rolled white linen bandage with its end trailing and a red cross.
    icon = Icon()
    strip = {(round(x), round(y)) for (x, y) in bezier((17, 20), (24, 26), (26, 17), 40)}
    strip |= {(x + 1, y) for (x, y) in strip} | {(x + 2, y) for (x, y) in strip}
    part(icon, strip, CLOTH5[2], lambda x, y: CLOTH5[1] if (x - 1, y) not in strip else CLOTH5[3] if (x + 1, y) not in strip else CLOTH5[2])
    side = {(x, y) for y in range(8, 25) for x in range(6, 20)}
    part(icon, side, CLOTH5[2], lambda x, y: CLOTH5[0] if y == 8 else CLOTH5[1] if y < 13 else CLOTH5[2] if y < 21 else CLOTH5[3])
    end = ell(19.5, 16.5, 3.6, 8.4)

    def t(x, y):
        r = math.hypot((x + 0.5 - 19.5) / 3.6, (y + 0.5 - 16.5) / 8.4) * 4
        return CLOTH5[3] if round(r) % 2 == 0 else CLOTH5[0] if x + y < 35 else CLOTH5[2]
    part(icon, end, CLOTH5[2], t)
    left = ell(6, 16.5, 2.4, 8.4)
    part(icon, left, CLOTH5[2], lambda x, y: CLOTH5[1] if y < 16 else CLOTH5[3])
    cross = {(x, y) for x in range(11, 14) for y in range(12, 21)} | {(x, y) for x in range(8, 17) for y in range(15, 18)}
    paint(icon, cross, lambda x, y: RED5[1] if x < 12 or y == 15 else RED5[2])
    return icon


@_item("sand_sack")
def sand_sack():
    # A burlap sack of sand tied at the neck, a little spilling out.
    icon = Icon()
    burlap = ("f0dcae", "d8be88", "b89c68", "8e764c")
    sack = ell(16, 21, 11.5, 8.6) | poly([(11, 13), (21, 13), (19, 6), (13, 6)])
    part(icon, sack, burlap[2], lambda x, y: (burlap[3] if (x + y) % 4 == 0 else burlap[2]) if lit(x, y, 14, 18, 11.5, 11) < -0.2 else
         (burlap[1] if (x - y) % 4 else burlap[2]) if lit(x, y, 14, 18, 11.5, 11) < 0.5 else burlap[0])
    neck = {(x, y) for y in (10, 11) for x in range(12, 21)}
    part(icon, neck, LEATH5[3], lambda x, y: LEATH5[1] if y == 10 else LEATH5[3])
    top = ell(16, 5.5, 3.6, 1.6)
    part(icon, top, "e8c890", lambda x, y: "f8e0a8" if x < 16 else "d8b478")
    spill = poly([(24, 27), (30, 29), (22, 29)])
    part(icon, spill, "e0c48a", lambda x, y: "f4dca8" if y < 28 else "c8a870")
    return icon


@_item("water_bucket")
def water_bucket():
    # A wooden bucket bound with iron, full of water, a rope handle.
    icon = Icon()
    rope = {(round(x), round(y)) for (x, y) in bezier((5, 11), (16, -3), (27, 11), 30)}
    part(icon, rope, "c8a870", lambda x, y: "e8d0a0" if (x + y) % 2 else "a08450")
    body = poly([(5, 11), (27, 11), (24, 29), (8, 29)])

    def t(x, y):
        k = (x - 5) % 5
        c = WOOD5[1] if x < 11 else WOOD5[2] if x < 21 else WOOD5[3]
        return WOOD5[4] if k == 4 and y > 12 else c
    part(icon, body, WOOD5[2], t)
    for y in (15, 25):
        hoop = {(x, yy) for (x, yy) in body if yy in (y, y + 1)}
        part(icon, hoop, IRON5[2], lambda x, yy, y=y: IRON5[0] if yy == y and x < 14 else IRON5[1] if yy == y else IRON5[3])
    top = ell(16, 11, 11, 3)
    water = ell(16, 11.3, 9, 2)
    part(icon, top, WOOD5[1], lambda x, y: (("e8f6ff" if (x + y) % 6 == 0 else "6aa8e0" if y < 11 else "4a88c8") if (x, y) in water else WOOD5[0] if y < 11 else WOOD5[2]))
    return icon


# ============================================ connected gear (workshops)

MOON5 = ("ff9aa8", "e04a5e", "b02a44", "7a1830", "4a0c1e")


@_item("moonblood_collar")
def moonblood_collar():
    # A silver chain collar hung with three blood-red moon shards.
    icon = Icon()
    pts = [(16 + math.cos(a) * 12, 12 + math.sin(a) * 8.5) for a in (i * math.pi / 40 for i in range(80))]
    _links(icon, pts, SILV5)
    for k, cx in enumerate((10, 16, 22)):
        top = 19 if cx == 16 else 18
        shard = poly([(cx, top), (cx + 2.6, top + 4), (cx, top + 10 - abs(cx - 16) * 0.4), (cx - 2.6, top + 4)])
        part(icon, shard, MOON5[2], lambda x, y, cx=cx: MOON5[0] if x < cx and y < 22 else MOON5[1] if x < cx else MOON5[2] if y < 25 else MOON5[3])
    _halo(icon, [(7, 23), (25, 23), (16, 31)], "ff5a6a")
    return icon


@_item("tidecaller_charm")
def tidecaller_charm():
    # A deep-sea scale, blue and shining, set in a gold claw on a ring.
    icon = Icon()
    _charm_ring(icon, 16, 2, GOLD5)
    cap = {(x, y) for y in (6, 7, 8) for x in range(13, 20)}
    part(icon, cap, GOLD5[2], lambda x, y: GOLD5[1] if y == 6 else GOLD5[3] if y == 8 else GOLD5[2])
    scale = ell(16, 18, 8.5, 10) - {(x, y) for y in range(6, 9) for x in range(32)}
    sea = ("c8f4ff", "60c8e8", "2c8ac0", "1c5a90", "123866")
    part(icon, scale, sea[2], lambda x, y: sea[0] if (x - 12) ** 2 + (y - 13) ** 2 < 5 else
         sea[1] if lit(x, y, 16, 18, 8.5, 10) > 0.3 else sea[2] if lit(x, y, 16, 18, 8.5, 10) > -0.3 else sea[3])
    for y in (14, 19, 24):
        paint(icon, [(x, y) for x in range(32) if (x, y) in scale and abs(x + 0.5 - 16) < 6 - (y - 14) * 0.25], sea[3])
    for (x, y) in ((9, 10), (23, 10)):
        paint(icon, [(x, y), (x, y + 1)], GOLD5[1] if x < 16 else GOLD5[3])
    return icon


@_item("eclipse_saddle")
def eclipse_saddle():
    # A dark saddle of black leather on spiritwood, a red moon shard set in
    # its skirt and silver stirrups.
    icon = Icon()
    spirit = ("d8c8f0", "a890d0", "7a62a8", "4e3e78")
    _saddle(icon, BLACK5, ("6a5a7a", "4e4260", "3a3048", "241e30"), spirit, cloth=MOON5, stirrup=SILV5)
    gem = poly([(8, 16), (10, 18), (8, 20), (6, 18)])
    part(icon, gem, MOON5[1], lambda x, y: MOON5[0] if x < 8 else MOON5[2])
    return icon


@_item("heartforged_barding")
def heartforged_barding():
    # Heartstone horse armour glowing red at its seams, trimmed in dark
    # iron, a gold heart on the chamfron.
    icon = Icon()
    _barding(icon, ("ffc8c0", "ff6a6a", "d83a4a", "a02238", "601428"), trim=(IRON5[1], IRON5[3], IRON5[4]), crest=(GOLD5[0], GOLD5[2]))
    _halo(icon, [(2, 6), (2, 18), (29, 8), (29, 22)], "ff7a80")
    return icon


# The Eight Echoes' keys (EightEchoes, level 1175): one pale, ghostly key
# for each great boss's echo, its bow shaped and its stone coloured for
# that boss. All eight open the Heart's chamber.
ECHO5 = ("ffffff", "dce6fa", "aab8dc", "7a86b0", "4e5680")


def _echo_key(bow, teeth, stone, glow, holes=((16.5, 7.5),)):
    icon = Icon()
    _key(icon, ECHO5, bow, teeth)
    for (cx, cy) in holes:
        blob(icon, stone[2], cx, cy, 2.2, stone)
    _halo(icon, [(7, 5), (26, 5), (9, 15), (24, 14), (11, 24), (22, 29)], glow)
    return icon


@_item("echo_key_hollow")
def echo_key_hollow():
    # The Hollow King's echo key: a crowned bow, a green soul-light stone.
    crown = poly([(9, 8), (10, 2), (13, 5), (16.5, 1), (20, 5), (23, 2), (24, 8)]) | ell(16.5, 9, 5.6, 4.4)
    return _echo_key(crown, [(22, 3), (25, 4)], ("e0ffe8", "82ffb0", "40c878", "1e7a48"), "a0ffc8", ((16.5, 8.5),))


@_item("echo_key_cinder")
def echo_key_cinder():
    # The Cinderlord's echo key: a flame-tongued bow, an ember stone.
    bow = ell(16.5, 8.5, 4.8, 4.8)
    for (x, y) in ((11, 2), (16, 0), (21, 2), (9, 6), (24, 6)):
        bow |= set(line((round(16.5 + (x - 16.5) * 0.5), round(8.5 + (y - 8.5) * 0.5)), (x, y)))
    return _echo_key(bow, [(21, 2), (24, 4), (27, 2)], ("fff0c0", "ffb050", "f07020", "9a3a10"), "ffb070", ((16.5, 8.5),))


@_item("echo_key_frost")
def echo_key_frost():
    # The Frostwarden's echo key: a six-pointed snowflake bow, an ice stone.
    bow = ell(16.5, 7.5, 2.8, 2.8)
    for k in range(6):
        a = k * math.pi / 3 - math.pi / 2
        bow |= set(line((16, 7), (round(16.5 + math.cos(a) * 6.4), round(7.5 + math.sin(a) * 6.4))))
    return _echo_key(bow, [(23, 2), (26, 3)], ("ffffff", "c8f0ff", "78c8f0", "3a86b8"), "c8f0ff")


@_item("echo_key_pale")
def echo_key_pale():
    # The Pale Matron's echo key: a bow like a hooded head, a violet stone.
    hood = ell(16.5, 8, 5.8, 6) | poly([(10.5, 9), (22.5, 9), (21, 13), (12, 13)])
    return _echo_key(hood, [(22, 4), (26, 2)], ("f4e0ff", "c89aff", "9058e0", "5a2c98"), "d8b8ff", ((16.5, 9),))


@_item("echo_key_briar")
def echo_key_briar():
    # The Briar Queen's echo key: a thorned ring bow, a rose-red stone.
    bow = _ringbow(16.5, 7.5, 5.2, 2.6)
    for (x, y) in ((10, 3), (23, 3), (9, 10), (24, 10), (16, 1)):
        bow.add((x, y))
    return _echo_key(bow, [(21, 3), (24, 3), (27, 3)], ("ffd8e0", "ff7a90", "d83a5a", "8a1a34"), "ffa0b4")


@_item("echo_key_dune")
def echo_key_dune():
    # The Dune Tyrant's echo key: a scorpion-claw bow, a sand-gold stone.
    bow = ell(16.5, 8.5, 4.2, 4.2) | poly([(9, 3), (12, 1), (14, 6), (11, 7)]) | poly([(24, 3), (21, 1), (19, 6), (22, 7)])
    return _echo_key(bow, [(22, 5)], ("fff4c8", "f8d880", "d8a840", "8a6420"), "ffe4a0", ((16.5, 8.5),))


@_item("echo_key_molten")
def echo_key_molten():
    # The Molten Heart's echo key: a heart-shaped bow, a magma stone.
    heart = ell(13.5, 6, 3.4, 3.2) | ell(19.5, 6, 3.4, 3.2) | poly([(10.2, 7), (22.8, 7), (16.5, 13.5)])
    return _echo_key(heart, [(22, 2), (25, 2), (28, 2)], ("ffe0b0", "ff9040", "e0501a", "8a2810"), "ff9a60", ((16.5, 7.5),))


@_item("echo_key_eye")
def echo_key_eye():
    # The Unblinking Eye's echo key: an eye-shaped bow, a violet pupil.
    eye = poly([(8.5, 7.5), (12, 3.5), (16.5, 2.5), (21, 3.5), (24.5, 7.5), (21, 11.5), (16.5, 12.5), (12, 11.5)])
    icon = _echo_key(eye, [(21, 2), (25, 4)], ("f8d8ff", "d08aff", "a050e8", "5a2090"), "e0b0ff")
    paint(icon, [(16, 7)], "1a0a2a")
    return icon


<<<<<<< HEAD
# ======================================== pet charms (the later four)

@_item("warding_charm")
def warding_charm():
    # A little silver shield on a ring, a blue ward-rune enamelled on it.
    icon = Icon()
    _charm_ring(icon, 16, 2)
    shield = {(x, y) for y in range(8, 29) for x in range(5, 27) if abs(x + 0.5 - 16) <= (10 if y < 18 else 10 - (y - 17) * 0.9)}
    part(icon, shield, SILV5[2], _tone4(SILV5, 12, 14, 11, 11))
    inner = {(x, y) for (x, y) in shield if all((x + dx, y + dy) in shield for dx in (-2, 0, 2) for dy in (-2, 0, 2))}
    part(icon, inner, BLUE5[2], lambda x, y: BLUE5[0] if x + y < 26 else BLUE5[1] if x + y < 33 else BLUE5[2])
    paint(icon, [(16, y) for y in range(12, 24)] + [(13, 15), (14, 16), (18, 16), (19, 15)], SILV5[0])
=======
# ================================================================ pet charms and goods

@_item("warding_charm")
def warding_charm():
    # A little silver shield on a ring, blue enamel and a white cross of
    # warding on its face.
    icon = Icon()
    _charm_ring(icon, 16, 2)
    sh = {(x, y) for y in range(7, 29) for x in range(32) if abs(x + 0.5 - 16) <= 10 - max(0, y - 15) * 10 / 13.5}
    part(icon, sh, SILV5[2], _tone4(SILV5, 12, 10, 11, 12))
    face = {(x, y) for (x, y) in sh if all((x + dx, y + dy) in sh for dx in (-2, 2) for dy in (-2, 2))}
    part(icon, face, BLUE5[2], lambda x, y: BLUE5[0] if x + y < 24 else BLUE5[1] if x + y < 32 else BLUE5[2] if x + y < 38 else BLUE5[3])
    paint(icon, [(16, y) for y in range(11, 24) if (16, y) in face] + [(x, 15) for x in range(11, 22) if (x, 15) in face], lambda x, y: "ffffff" if x < 17 and y < 16 else "dce8ff")
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d
    return icon


@_item("gale_charm")
def gale_charm():
<<<<<<< HEAD
    # A swirl of pale wind caught in a silver ring, a feather in its eye.
    icon = Icon()
    _charm_ring(icon, 16, 2)
    hoop = {(x, y) for y in range(32) for x in range(32) if 8.4 <= math.hypot(x + 0.5 - 16, y + 0.5 - 18) <= 10.4}
    part(icon, hoop, SILV5[2], _tone4(SILV5, 12, 14, 10, 10))
    wind = ("ffffff", "d8fafa", "a8e8e8", "6ac0c8")
    # A spiral of wind winding in to the middle, lit where it turns up-left.
    swirl = set()
    for i in range(160):
        a = i * 0.075
        r = 7.2 - i * 0.042
        swirl.add((int(16 + math.cos(a) * r), int(18 + math.sin(a) * r)))
        swirl.add((int(16.5 + math.cos(a) * r), int(18 + math.sin(a) * r)))
    part(icon, swirl, wind[2], lambda x, y: wind[0] if x + y < 31 else wind[1] if x + y < 36 else wind[3])
=======
    # A pale teal glass disc on a silver ring with a white spiral of wind
    # whirling inside it.
    icon = Icon()
    _charm_ring(icon, 16, 2)
    disc = ell(16, 18, 10.5, 10.5)
    part(icon, disc, "7ad0c8", lambda x, y: SILV5[1] if math.hypot(x + 0.5 - 16, y + 0.5 - 18) > 9.4 and x + y < 34 else SILV5[3]
         if math.hypot(x + 0.5 - 16, y + 0.5 - 18) > 9.4 else "c8f4ee" if x + y < 28 else "7ad0c8" if x + y < 38 else "4a9a98")
    for k in range(34):
        a = k * 0.32
        r = 0.6 + k * 0.24
        p = (round(16 + math.cos(a) * r), round(18 + math.sin(a) * r))
        if math.hypot(p[0] + 0.5 - 16, p[1] + 0.5 - 18) < 9:
            paint(icon, [p], "ffffff")
    halo(icon, [(3, 12), (2, 16), (29, 22), (30, 26)], "c8f4ee")
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d
    return icon


@_item("trophy_charm")
def trophy_charm():
<<<<<<< HEAD
    # A curved fang bound in gold wire on a ring: a beast's trophy.
    icon = Icon()
    _charm_ring(icon, 16, 2, GOLD5)
    fang = poly([(12, 9), (21, 9), (20, 17), (17, 26), (15, 29), (14, 22), (12, 15)])
    part(icon, fang, BONE5[2], lambda x, y: BONE5[0] if x < 15 and y < 18 else BONE5[1] if x < 18 else BONE5[3] if y > 22 else BONE5[2])
    for y in (10, 12):
        band = {(x, yy) for (x, yy) in fang if yy in (y, y + 1)}
        part(icon, band, GOLD5[2], lambda x, yy, y=y: GOLD5[1] if yy == y else GOLD5[3])
    paint(icon, [(14, 16), (14, 17), (15, 20)], "ffffff")
=======
    # A big curved fang on a leather cord, threaded between two bone beads
    # and a red one, a hunter's trophy.
    icon = Icon()
    _cord(icon, [(3, 4), (8, 9), (12, 12), (16, 13), (20, 12), (24, 9), (29, 4)])
    for (x, c) in ((10, BONE5), (22, BONE5)):
        blob(icon, c[2], x, 11.5, 1.9, (c[0], c[1], c[2], c[3]))
    blob(icon, RED5[2], 16, 13.5, 2, (RED5[0], RED5[1], RED5[2], RED5[3]))
    fang = {(x, y) for y in range(15, 30) for x in range(32)
            if abs(x + 0.5 - (16 + (y - 15) ** 1.6 * 0.09)) <= 3.4 * (1 - (y - 15) / 15) ** 0.7}
    part(icon, fang, BONE5[2], lambda x, y: BONE5[0] if x + 0.5 < 15 + (y - 15) * 0.28 else BONE5[1] if x + 0.5 < 17 + (y - 15) * 0.3 else BONE5[3])
    paint(icon, [(x, 16) for x in range(13, 20) if (x, 16) in fang], BONE5[3])
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d
    return icon


@_item("star_charm")
def star_charm():
<<<<<<< HEAD
    # A five-pointed gold star on a ring, a pale gem at its heart.
    icon = Icon()
    _charm_ring(icon, 16, 2, GOLD5)
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = 12.0 if k % 2 == 0 else 5.2
        pts.append((16 + math.cos(a) * r, 18.5 + math.sin(a) * r))
    star = poly(pts)
    part(icon, star, GOLD5[2], lambda x, y: GOLD5[0] if x + y < 30 else GOLD5[1] if x + y < 35 else GOLD5[2] if x + y < 40 else GOLD5[3])
    gem = ell(16, 18.5, 2.6, 2.6)
    part(icon, gem, "fff0a0", lambda x, y: "ffffff" if x + y < 34 else "f0d860")
    _halo(icon, [(4, 10), (28, 10), (16, 31)], "fff4a0")
=======
    # A gold five-pointed star on a ring with a blue gem at its heart,
    # glinting with light.
    icon = Icon()
    _charm_ring(icon, 16, 1, GOLD5)
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = 12 if k % 2 == 0 else 5
        pts.append((16 + math.cos(a) * r, 18 + math.sin(a) * r))
    star = poly(pts)
    part(icon, star, GOLD5[2], lambda x, y: GOLD5[0] if x + y < 26 else GOLD5[1] if x + y < 33 else GOLD5[2] if x + y < 40 else GOLD5[3])
    gem = ell(16, 18, 2.8, 2.8)
    part(icon, gem, BLUE5[2], lambda x, y: BLUE5[0] if x + y < 33 else BLUE5[1] if x + y < 35 else BLUE5[3])
    halo(icon, [(4, 6), (28, 8), (29, 28)], "fff4c0")
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d
    return icon


@_item("fine_goods")
def fine_goods():
<<<<<<< HEAD
    # A trader's bundle: a bolt of fine cloth tied with cord on a small
    # crate, a wax seal on the cord.
    icon = Icon()
    crate = {(x, y) for y in range(18, 29) for x in range(4, 28)}
    part(icon, crate, WOOD5[2], lambda x, y: WOOD5[1] if y == 18 or x == 4 else WOOD5[3] if x == 27 or y == 28 else WOOD5[4] if y in (22, 23) and x % 6 == 0 else WOOD5[2])
    paint(icon, [(x, y) for y in range(19, 28) for x in (10, 21)], WOOD5[3])
    bolt = ell(16, 13, 11, 5.4)
    cloth = ("fff0c8", "f0c870", "d09a40", "a06a28")
    part(icon, bolt, cloth[2], lambda x, y: cloth[0] if y < 11 else cloth[1] if y < 14 else cloth[2] if y < 17 else cloth[3])
    paint(icon, [(x, y) for (x, y) in bolt if (x + y) % 5 == 0 and 10 < y < 16], cloth[3])
    paint(icon, [(16, y) for y in range(8, 19)] + [(17, y) for y in range(8, 19)], "8a2a2a")
    seal = ell(16.5, 13, 2.2, 2.2)
    part(icon, seal, "c03030", lambda x, y: "ff7060" if x + y < 29 else "a02020")
=======
    # A merchant's bale: a bolt of red silk and a roll of cream wool tied
    # with cord, a polished brass ewer standing beside them.
    icon = Icon()
    wool = {(x, y) for (x, y) in ell(13, 23, 10, 5.4)}
    part(icon, wool, CLOTH5[2], lambda x, y: CLOTH5[0] if y < 21 else CLOTH5[1] if y < 24 else CLOTH5[3] if y > 26 else CLOTH5[2])
    paint(icon, [(x, y) for (x, y) in wool if (x + y) % 4 == 0 and 20 < y < 27], CLOTH5[3])
    silk = {(x, y) for (x, y) in ell(13, 15, 9.6, 4.8)}
    part(icon, silk, RED5[2], lambda x, y: RED5[0] if y < 12 and x < 14 else RED5[1] if y < 15 else RED5[2] if y < 18 else RED5[3])
    paint(icon, [(x, 14) for x in range(5, 22) if (x, 14) in silk and x % 2], "f8c060")
    for cx in (8, 17):
        paint(icon, [(cx, y) for y in range(10, 29) if (cx, y) in (silk | wool)], "8a6a40")
    ewer = {(x, y) for y in range(9, 28) for x in range(21, 31) if abs(x + 0.5 - 26) <= (1.6 if y < 14 else 4.2 - abs(y - 21) * 0.22)}
    ewer |= {(x, y) for y in (8, 9) for x in range(23, 29)}
    spout = line((24, 9), (21, 6)) + line((24, 10), (21, 7))
    part(icon, ewer | set(spout), BRASS5[2], cyl(BRASS5, 21, 30))
    handle = {(x, y) for (x, y) in ell(30, 16, 2.4, 4.6) - ell(30, 16, 1.0, 3.0) if x >= 30}
    part(icon, handle, BRASS5[3], lambda x, y: BRASS5[2] if y < 16 else BRASS5[3])
    paint(icon, [(x, 8) for x in range(23, 29)], BRASS5[0])
    paint(icon, [(x, 20) for x in range(23, 30) if (x, 20) in ewer], BRASS5[3])
    halo(icon, [(23, 5), (30, 10)], "fff0b8")
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d
    return icon

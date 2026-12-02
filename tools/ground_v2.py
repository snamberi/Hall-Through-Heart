"""The ground, second pass: the biomes that were still flat noise with a few
specks on them, each redrawn with its own structure.

    sand     wind ripples that wander and run on from tile to tile
    tar      glossy pools with an oily sheen in a pitch-stained crust
    mud      wet mud with a sheen, patches dried into cracked plates
    ash      soft drifts with lit crests, charcoal, the odd ember

Big shapes (pools, plates, drifts) are each tile's own and kept inside it:
shared at the edges, big shapes turned every tile into the same window,
and a stone net made mountains look paved.

Every pattern that reaches a tile's edge is drawn from a field all variants
of a terrain share at their edges (generate_ground.Field), so any variant
sits next to any other without a seam; features stay inside the tile.

Called through generate_ground.PAINTERS (tools/generate_art.py tiles).
"""
import math

from generate_ground import (N, BAYER4, Field, hash2, mix, hsv_shift, stone, crack, bone, puddle, tuft)


def _fill(tile, field, tones, levels, seed=0, dither=0.06):
    """Four soft tones from the field, borders in an ordered dither."""
    for y in range(N):
        for x in range(N):
            v = field.at(x, y) + (hash2(x, y, seed) - 0.5) * 0.02
            d = (BAYER4[y % 4][x % 4] / 16.0 - 0.5) * dither
            k = 0
            for level in levels:
                if v + d >= level:
                    k += 1
            tile.img.putpixel((x, y), tones[k])


def _broad(row, variant):
    """A smooth field for big shapes (pools, drifts, slabs): lattices of 2
    and 4 cells across the tile (22 and 11 pixels), still tiling, still
    shared by all variants at the edges."""
    return Field(row=row, variant=variant, scales=(2, 4))


def _values(field):
    return [[field.at(x, y) for x in range(N)] for y in range(N)]


def _crosses(vals, x, y, level):
    """Whether the contour at `level` passes between this pixel and the one
    right of it or below it (wrapping, so contours run on across tiles)."""
    v = vals[y][x] - level
    return v * (vals[y][(x + 1) % N] - level) < 0 or v * (vals[(y + 1) % N][x] - level) < 0


def _blob(tile, cx, cy, rx, ry, wob_seed, inside, edge=None, margin=2):
    """A rounded blob with a wobbling outline, kept inside the tile: calls
    inside(x, y, q, dy_frac) for each pixel in it (q 0 middle .. 1 rim)."""
    r = __import__("random").Random(wob_seed)
    wob = [r.uniform(0.78, 1.15) for _ in range(10)]
    for y in range(max(margin, int(cy - ry - 2)), min(N - margin, int(cy + ry + 3))):
        for x in range(max(margin, int(cx - rx - 2)), min(N - margin, int(cx + rx + 3))):
            a = math.atan2(y - cy, x - cx)
            k = (a + math.pi) / math.tau * 10
            w = wob[int(k) % 10] + (wob[(int(k) + 1) % 10] - wob[int(k) % 10]) * (k - int(k))
            q = math.hypot((x - cx) / (rx * w), (y - cy) / (ry * w))
            if q <= 1.0:
                inside(x, y, q)


# ---------------------------------------------------------------- sand

def paint_sand(tile, field, variant):
    """Bone Desert: sand in wind ripples. Three ripples down each tile,
    gently bent by the shared fine field so they wobble and run on into the
    next tile; each a soft lit crest with a lee shade under it, broken here
    and there. Grains glint; featured tiles add a shell, a rib bone, a
    half-buried stone or a lizard's track."""
    t = tile.t
    r = tile.r
    tones = [mix(t[1], t[2], 0.8), mix(t[2], t[3], 0.12), mix(t[2], t[3], 0.35), mix(t[2], t[3], 0.55)]
    _fill(tile, field, tones, (0.38, 0.52, 0.66), seed=variant)
    crest = mix(t[3], t[4], 0.4)
    lee = mix(t[1], t[2], 0.72)
    for y in range(N):
        for x in range(N):
            p = (y + (field.at(x, y) - 0.5) * 12.0) / (N / 3.0)
            f = p - math.floor(p)
            # Broken where the shared field dips, so ripples fade in and out.
            if field.at((x + 7) % N, (y + 3) % N) < 0.36:
                continue
            if f < 0.05:
                tile.img.putpixel((x, y), crest)
            elif f < 0.12 and BAYER4[y % 4][x % 4] < 9:
                tile.img.putpixel((x, y), lee)
    for _ in range(16):
        x, y = tile.spot(2)
        tile.put(x, y, t[4] if r.random() < 0.6 else t[1])
    for _ in range(r.randrange(0, 2)):
        x, y = tile.spot(5, N - 7)
        stone(tile, x, y, 3, 2, [hsv_shift(c, ds=-0.25, k=0.8) for c in t])
    if variant >= 6:
        feature = variant % 4
        x, y = tile.spot(11, N - 13)
        if feature == 0:
            shell = [(190, 160, 140, 255), (214, 190, 170, 255), (240, 224, 206, 255)]
            for dy in range(4):
                for dx in range(-dy, dy + 1):
                    tile.put(x + dx, y + dy, shell[2] if dx % 2 == 0 else shell[1])
            for dx in range(-3, 4):
                tile.put(x + dx, y + 4, shell[0])
                tile.darken(x + dx + 1, y + 5)
        elif feature == 1:
            for k in range(9):
                yy = y - int(round(math.sin(k / 8 * math.pi) * 3))
                tile.put(x + k, yy, (236, 228, 208, 255))
                tile.darken(x + k, yy + 1, 0.75)
        elif feature == 2:
            stone(tile, x, y, 7, 4, [hsv_shift(c, ds=-0.25, k=0.8) for c in t])
            for dx in range(-1, 9):
                tile.put(x + dx, y + 4, crest)
        else:
            for k in range(0, 14, 3):
                tile.put(x + k, y, t[1])
                tile.put(x + k + 1, y + 3, t[1])
            for k in range(14):
                tile.put(x + k, y + 1 + (k // 5) % 2, lee)


# ---------------------------------------------------------------- tar

def paint_tar(tile, field, variant):
    """Tar Mire: a crust of pitch-stained earth, dull and cracked, holding
    pools of tar: black, glossy, a band of oily colour across them, a
    bright rim where the crust's lip overhangs, bubbles rising. The pools
    are each tile's own (kept inside it), so the mire never repeats.
    Featured tiles add a bubbling cluster, a skull, a branch stuck fast, or
    a pool holding the sky."""
    r = tile.r
    crust = [(28, 24, 26, 255), (38, 33, 34, 255), (48, 42, 42, 255), (58, 51, 50, 255)]
    pitch = [(6, 5, 8, 255), (12, 11, 15, 255), (20, 18, 24, 255)]
    sheen = [(70, 52, 104, 255), (48, 74, 110, 255), (54, 100, 84, 255), (104, 86, 48, 255)]
    _fill(tile, field, crust, (0.4, 0.55, 0.68), seed=variant)
    pools = []
    for _ in range(r.randrange(1, 4)):
        cx, cy = r.uniform(10, N - 10), r.uniform(10, N - 10)
        rx, ry = r.uniform(5, 11), r.uniform(4, 8)
        pools.append((cx, cy, rx, ry, r.randrange(1 << 20)))
    tar = set()
    for cx, cy, rx, ry, seed in pools:
        def into(x, y, q, cy=cy):
            tar.add((x, y))
            c = pitch[0] if q < 0.55 else pitch[1] if q < 0.85 else pitch[2]
            tile.img.putpixel((x, y), c)
        _blob(tile, cx, cy, rx, ry, seed, into, margin=3)
    oil_seed = r.random() * 6.0
    for x, y in tar:
        # A band of sheen across the pool, its colour shifting along it.
        band = math.sin(x * 0.35 + y * 0.8 + oil_seed)
        if 0.86 < band and BAYER4[y % 4][x % 4] < 8:
            tile.img.putpixel((x, y), sheen[int(x / 4 + oil_seed) % 4])
        if (x, y - 1) not in tar and 0 < y:
            tile.img.putpixel((x, y), (92, 88, 104, 255))
            tile.img.putpixel((x, y - 1), crust[3])
        elif (x, y + 1) not in tar and y < N - 1:
            tile.img.putpixel((x, y + 1), crust[0])
    for _ in range(r.randrange(1, 3)):
        x, y = tile.spot(4, N - 12)
        if (x, y) not in tar:
            crack(tile, x, y, r.randrange(4, 8), crust[0])
    for (x, y) in r.sample(sorted(tar), min(len(tar), r.randrange(2, 5))) if tar else []:
        tile.put(x, y, (130, 126, 142, 255))
        tile.put(x + 1, y + 1, pitch[0])
    if variant >= 6:
        feature = variant % 4
        x, y = tile.spot(11, N - 13)
        if feature == 0:
            for _ in range(5):
                bx, by = x + r.randrange(-4, 5), y + r.randrange(-3, 4)
                for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                    tile.put(bx + dx, by + dy, (70, 66, 80, 255))
                tile.put(bx - 1, by - 1, (150, 146, 160, 255))
                tile.put(bx, by, pitch[0])
        elif feature == 1:
            for dx, dy in ((1, 0), (2, 0), (3, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (0, 2), (4, 2)):
                tile.put(x + dx, y + dy, (200, 190, 168, 255))
            tile.put(x + 1, y + 2, crust[0])
            tile.put(x + 3, y + 2, crust[0])
            for dx in range(-1, 6):
                tile.put(x + dx, y + 3, pitch[2])
        elif feature == 2:
            for k in range(12):
                tile.put(x + k, y - k // 3, (74, 56, 40, 255))
                tile.put(x + k, y - k // 3 + 1, (40, 30, 22, 255))
            tile.put(x + 8, y - 4, (96, 74, 52, 255))
        else:
            puddle(tile, x - 2, y - 1, 11, 5, pitch[1], pitch[0], crust[3], (90, 110, 140, 255))


# ---------------------------------------------------------------- mud

def paint_mud(tile, field, variant):
    """Mudflats: soft, wet mud with a faint sheen along its ripples; here
    and there a patch has dried pale and split into curling plates (each
    tile's own, kept inside it). Bird prints cross it; featured tiles add a
    pool, a worm cast, a snail shell, or a stick stuck upright."""
    t = tile.t
    r = tile.r
    wet = [mix(t[0], t[1], 0.5), mix(t[1], t[2], 0.3), mix(t[1], t[2], 0.65), mix(t[2], t[3], 0.2)]
    _fill(tile, field, wet, (0.4, 0.53, 0.66), seed=variant)
    gloss = mix(t[3], (150, 160, 170, 255), 0.3)
    # Sheen along ripples of the shared field.
    for y in range(N):
        for x in range(N):
            p = (y + (field.at(x, y) - 0.5) * 10.0) / (N / 4.0)
            if p - math.floor(p) < 0.05 and BAYER4[y % 4][x % 4] < 7:
                tile.img.putpixel((x, y), gloss)
    dry = [mix(t[2], t[3], 0.35), mix(t[3], t[4], 0.1), mix(t[3], t[4], 0.4)]
    for _ in range(r.randrange(0, 3)):
        cx, cy = r.uniform(11, N - 11), r.uniform(11, N - 11)
        pts = [(cx + r.uniform(-7, 7), cy + r.uniform(-5, 5)) for _ in range(5)]
        rx, ry = r.uniform(6, 10), r.uniform(4, 7)

        def plate(x, y, q, pts=pts):
            ds = sorted(math.hypot(x - px, (y - py) * 1.2) for px, py in pts)
            if ds[1] - ds[0] < 1.0:
                tile.img.putpixel((x, y), wet[0])
            else:
                tile.img.putpixel((x, y), dry[2] if q < 0.4 else dry[1] if q < 0.8 else dry[0])
        _blob(tile, cx, cy, rx, ry, r.randrange(1 << 20), plate, margin=3)
    if r.random() < 0.5:
        x, y = tile.spot(6, N - 14)
        for k in range(3):
            px, py = x + k * 4, y + (k % 2) * 3
            for dx, dy in ((0, 0), (-1, -1), (1, -1), (0, -2)):
                tile.put(px + dx, py + dy, wet[0])
    for _ in range(r.randrange(1, 3)):
        x, y = tile.spot(4, N - 6)
        stone(tile, x, y, 2, 2, [hsv_shift(c, k=1.1) for c in t])
    if variant >= 6:
        feature = variant % 4
        x, y = tile.spot(10, N - 16)
        if feature == 0:
            puddle(tile, x, y, 11, 6, (52, 66, 80, 255), (36, 46, 58, 255), wet[0], (120, 140, 160, 255))
        elif feature == 1:
            for k in range(7):
                tile.put(x + k % 3, y + k // 3, dry[2] if k % 2 else dry[1])
            tile.darken(x + 1, y + 3)
        elif feature == 2:
            for dy in range(3):
                for dx in range(4):
                    tile.put(x + dx, y + dy, (170, 140, 100, 255) if (dx + dy) % 2 else (120, 96, 66, 255))
            tile.put(x + 1, y + 1, (60, 48, 36, 255))
        else:
            for k in range(8):
                tile.put(x, y - k, (82, 62, 42, 255))
                tile.put(x + 1, y - k, (54, 40, 28, 255))
            tile.darken(x + 2, y + 1)
            tile.darken(x + 3, y + 1)


# ---------------------------------------------------------------- ash

def paint_ash(tile, field, variant):
    """Ashen Waste: soft grey ash; small drifts (each tile's own) with a lit
    crest and a shade in their lee; flecks of white ash, lumps of charcoal
    with a grey bloom, now and then an ember. Featured tiles add a charred
    stump, a scorched bone, a ring of burnt stones, or a smouldering patch."""
    t = tile.t
    r = tile.r
    tones = [mix(t[1], t[2], 0.6), mix(t[2], t[3], 0.1), mix(t[2], t[3], 0.4), mix(t[2], t[3], 0.7)]
    _fill(tile, field, tones, (0.4, 0.53, 0.66), seed=variant + 5)
    lit = mix(t[3], t[4], 0.5)
    shade = mix(t[1], t[2], 0.35)
    for _ in range(r.randrange(2, 5)):
        x, y = tile.spot(6, N - 8)
        w = r.randrange(7, 14)
        for k in range(w):
            yy = y - int(round(math.sin(k / (w - 1) * math.pi) * 2))
            tile.put(x + k, yy, lit)
            if BAYER4[(yy + 1) % 4][(x + k) % 4] < 10:
                tile.put(x + k, yy + 1, shade)
    for _ in range(14):
        x, y = tile.spot(2)
        tile.put(x, y, (226, 222, 214, 255) if r.random() < 0.6 else t[1])
    charcoal = [(20, 18, 20, 255), (38, 36, 40, 255), (96, 94, 100, 255)]
    for _ in range(r.randrange(2, 5)):
        x, y = tile.spot(4, N - 5)
        tile.put(x, y, charcoal[1])
        tile.put(x + 1, y, charcoal[0])
        tile.put(x, y + 1, charcoal[0])
        tile.put(x, y - 1, charcoal[2])
    if r.random() < 0.3:
        x, y = tile.spot(4, N - 5)
        tile.put(x, y, (240, 120, 40, 255))
        tile.put(x + 1, y, (150, 60, 30, 255))
    if variant >= 6:
        feature = variant % 4
        x, y = tile.spot(11, N - 13)
        if feature == 0:
            for dy in range(-3, 3):
                for dx in range(-4, 5):
                    if (dx / 4.5) ** 2 + (dy / 3.2) ** 2 <= 1.0:
                        tile.put(x + dx, y + dy, charcoal[1] if dx + dy > -2 else charcoal[2])
            crack(tile, x - 2, y - 1, 4, (160, 64, 30, 255))
            for dx in range(-3, 4):
                tile.darken(x + dx, y + 3, 0.7)
        elif feature == 1:
            bone(tile, x, y, 7, (190, 184, 170, 255), (120, 114, 104, 255))
            tile.put(x + 3, y, charcoal[1])
        elif feature == 2:
            for k in range(8):
                a = k / 8 * math.tau
                stone(tile, x + int(round(math.cos(a) * 6)), y + int(round(math.sin(a) * 4)), 2, 2,
                      [charcoal[0], charcoal[1], (60, 58, 64, 255), (84, 82, 90, 255), (110, 108, 116, 255)])
        else:
            for _ in range(12):
                dx, dy = r.randrange(-5, 6), r.randrange(-3, 4)
                tile.put(x + dx, y + dy, (180, 70, 30, 255) if r.random() < 0.3 else charcoal[0])

"""Style 3: rich modern pixel. Warm afternoon, natural colours and a lot of
hand-placed detail: an oak crown of many small leaf clusters with branches
showing in its gaps, birches, layered grass blades with clover and tiny
flowers, a thatched cottage with varied stone, ivy and shutters, fences,
crates and logs, a 4-head traveller with a scarf and pack. Outlines in each
material's own deep tone; dappled sunlight."""
import math

import numpy as np
from PIL import Image

from kit import Canvas, rnd, rgb, tones, disc, poly, line_mask, shifted
import heroes

NAME, TITLE = "rich", "3  Rich modern pixel"
TILE = 44

GRASS = ["263f22", "34552a", "466e32", "5e8a3c", "82a852", "a8c470"]
SOIL = ["2e2016", "46301e", "5e4228", "7a5a38", "98784e"]
OAK = ["1e3418", "2c4a20", "40642a", "5a8034", "7ea044", "aac466"]
BIRCHL = ["3a5a22", "52782c", "6e9a36", "92b84a", "bcd86e"]
BARK = ["26180f", "3a2516", "52361f", "6c4a2c", "8a6440"]
BIRCH = ["4a4440", "8a8478", "c4bcac", "e4dccc", "f6f0e4"]
THATCH = ["4a3418", "6e5024", "947030", "b89242", "d8b45e", "eed48a"]
STONE = ["38343a", "56505a", "766e78", "988e96", "b8aeb2"]
PLASTER = ["8a7a64", "ac9a80", "cab89a", "e0d0b0", "f0e4c8"]
WOOD = ["2e1c10", "4a2e1a", "6a4426", "8c5e36", "ae7c4a", "cca06a"]
IVY = ["1e3a1a", "2e5424", "44702e", "62903a"]
GLASS = ["2a3a4a", "3e5a70", "6a8ca0", "a8c8d4", "e8f4f0"]
SKIN = ["5a3428", "9a6448", "c88e68", "e6b490", "f6d8b8"]
PETALS = ["f4f0e8", "f0c8d0", "f8e080", "c8b0e8"]


# ---------------------------------------------------------------- ground
def _blades(cv, x, y, n, seed, tall=4):
    """A clump of grass blades leaning a little, dark at the root, lit tips."""
    for k in range(n):
        bx = x + k - n // 2
        h = 2 + int(rnd("bh", seed, k) * tall)
        lean = 1 if rnd("bl", seed, k) > 0.6 else 0
        for j in range(h):
            c = GRASS[1] if j == 0 else (GRASS[4] if j == h - 1 else GRASS[3])
            cv.px(bx + (lean if j > h // 2 else 0), y - j, c)


def tile(v):
    cv = Canvas(TILE, TILE)
    cv.fill(np.ones((TILE, TILE), bool), GRASS[2])
    yy, xx = np.mgrid[0:TILE, 0:TILE]
    # broad soft darker and lighter areas inside the tile
    for k in range(9 + v % 4):
        x, y = 3 + int(rnd("cl", v, k) * 38), 6 + int(rnd("cl", v, k, 1) * 35)
        _blades(cv, x, y, 2 + int(rnd("cn", v, k) * 3), (v, k))
    if v in (6, 9):                                  # clover
        x, y = 12 + int(rnd("cv", v) * 18), 12 + int(rnd("cv", v, 1) * 18)
        for dx, dy in ((0, 0), (3, 1), (1, 3), (5, 3), (2, 5)):
            cv.rows("""
            .a.
            aAa
            .b.
            """, x + dx, y + dy, {"a": GRASS[4], "A": GRASS[5], "b": GRASS[1]})
    if v in (7, 8, 10):                              # tiny wildflowers
        for k in range(3 + v % 3):
            x, y = 4 + int(rnd("wf", v, k) * 34), 4 + int(rnd("wf", v, k, 1) * 34)
            c = PETALS[int(rnd("wc", v, k) * 4)]
            cv.px(x, y, c)
            cv.px(x + 1, y, c)
            cv.px(x, y + 1, GRASS[1])
    if v == 11:                                      # a pebble pair
        cv.rows("""
        .ab..
        abbc.
        .cc.ab
        ....bc
        """, 16, 20, {"a": STONE[4], "b": STONE[3], "c": STONE[1]})
    return cv.image()


def overlay(img):
    """A sunlit meadow round the house and a cart track: two ruts with
    grass between them, pebbles and grass leaning over the edges."""
    W, H = img.size
    a = np.asarray(img).copy()
    yy, xx = np.mgrid[0:H, 0:W]
    px = lambda y: 218 + 60 * ((y - 176) / 184) ** 2 + 6 * math.sin((y - 176) / 9)
    track = np.zeros((H, W), bool)
    for y in range(170, H):
        cx, half = px(y), 12 + 3 * (y - 176) / 184
        track[y, int(cx - half):int(cx + half)] = True
    centre = np.zeros((H, W), bool)
    for y in range(178, H):
        cx = px(y)
        centre[y, int(cx - 3):int(cx + 3)] = True
    a[track] = rgb(SOIL[3]) + (255,)
    a[track & ~shifted(track, 0, -1)] = rgb(SOIL[1]) + (255,)
    a[track & ~shifted(track, -1, 0)] = rgb(SOIL[2]) + (255,)
    lit = track & ~shifted(track, 2, 0) & shifted(track, -2, 0)
    a[lit] = rgb(SOIL[4]) + (255,)
    a[centre] = rgb(GRASS[2]) + (255,)
    a[centre & ((xx + yy * 3) % 5 == 0)] = rgb(GRASS[3]) + (255,)
    for k in range(40):                              # pebbles and lumps
        y = 176 + int(rnd("pb", k) * 182)
        x = int(px(y) + (rnd("pc", k) - 0.5) * 22)
        if track[y, x] and not centre[y, x]:
            a[y, x] = rgb(SOIL[1]) + (255,)
            a[y - 1, x] = rgb(STONE[3]) + (255,)
    # grass blades leaning over the track's edges
    edge = track & ~(shifted(track, 1, 0) & shifted(track, -1, 0))
    ys, xs = np.nonzero(edge)
    for i in range(0, len(xs), 3):
        x, y = xs[i], ys[i]
        a[y, x] = rgb(GRASS[3]) + (255,)
        if y > 0:
            a[y - 1, x] = rgb(GRASS[4]) + (255,)
    return Image.fromarray(a, "RGBA")


# ---------------------------------------------------------------- trees
def oak(seed=0):
    """A broad oak: a dome of many small leaf clusters lit as one crown,
    darker gaps with branches showing, a thick root-flared trunk."""
    W, H, G = 100, 112, 106
    cv = Canvas(W, H)
    cx, cy = 50, 46
    yy, xx = np.mgrid[0:H, 0:W]
    trunk = poly(W, H, [(cx - 6, 60), (cx + 5, 60), (cx + 6, G - 6), (cx + 12, G), (cx - 13, G), (cx - 7, G - 6)])
    t = tones(trunk, light=2, shade=3)
    cv.paint(trunk, BARK, t=t)
    cv.fill(trunk & ((xx * 3 + yy) % 7 == 0) & (t >= 2), BARK[1])          # bark grooves
    cv.fill(trunk & (yy > G - 10) & (xx < cx - 4) & ((xx + yy) % 3 == 0), OAK[3])  # moss at the foot
    # branches reaching into the crown
    for pts in ([(cx - 2, 64), (cx - 14, 48), (cx - 24, 40)], [(cx + 2, 62), (cx + 15, 50), (cx + 22, 38)],
                [(cx, 62), (cx + 2, 44), (cx - 3, 30)]):
        cv.paint(line_mask(W, H, pts, 3), BARK, light=1, shade=1)
    # the crown's back mass: dark, so gaps read as depth
    back = disc(W, H, cx, cy + 3, 31, 21, 0.12, seed, 6)
    cv.fill(back & ~cv.body, OAK[0])
    cv.fill(back & (cv.a[..., 3] > 0) & (np.isin(cv.mat, [1])) & (yy < 58) & ~trunk, OAK[0])
    # leaf clusters: small, many, lit by where they sit in the crown
    clusters = []
    for k in range(70):
        ang = rnd("ang", seed, k) * 2 * math.pi
        rr = math.sqrt(rnd("rr", seed, k))
        x = cx + math.cos(ang) * rr * 36
        y = cy + math.sin(ang) * rr * 26 - 2
        clusters.append((y, x, k))
    clusters.sort()
    for y, x, k in clusters:
        r = 4.2 + 1.6 * rnd("cr", seed, k)
        m = disc(W, H, x, y, r, r * 0.8, 0.3, k, 5)
        # where it sits: upper-left of the crown is lit, lower-right in shade
        side = ((x - cx) / 40 + (y - cy) / 30)
        t = tones(m, light=1, shade=1)
        shift = 1 if side < -0.5 else (0 if side < 0.2 else (-1 if side < 0.7 else -2))
        t[m] = np.clip(t[m] + shift + 1, 0, 5)
        cols = OAK
        for i in range(6):
            sel = m & (t == i)
            if sel.any():
                cv.a[sel] = rgb(cols[i]) + (255,)
        cv.mat[m] = 1
        if rnd("gap", seed, k) < 0.08:
            cv.px(int(x), int(y), OAK[0])
    cv.outline({1: OAK[0], "default": BARK[0]})
    return cv.image(), G


def birch(seed=0):
    W, H, G = 56, 100, 96
    cv = Canvas(W, H)
    cx = 28
    yy, xx = np.mgrid[0:H, 0:W]
    trunk = poly(W, H, [(cx - 2, 30), (cx + 2, 30), (cx + 3, G), (cx - 3, G)])
    cv.paint(trunk, BIRCH, light=1, shade=1)
    for k in range(9):
        y = 36 + int(rnd("bm", seed, k) * 56)
        cv.fill(trunk & (yy == y) & (xx < cx + 1 + (k % 2)), BIRCH[0])
    clusters = []
    for k in range(48):
        ang = rnd("ba", seed, k) * 2 * math.pi
        rr = math.sqrt(rnd("br", seed, k))
        clusters.append((36 + math.sin(ang) * rr * 22, cx + math.cos(ang) * rr * 12, k))
    clusters.sort()
    for y, x, k in clusters:
        m = disc(W, H, x, y, 3.6, 3.0, 0.3, k, 5)
        side = (x - cx) / 18 + (y - 34) / 28
        t = tones(m, light=1, shade=1) + (1 if side < -0.4 else (0 if side < 0.4 else -1))
        cv.paint(m, BIRCHL, t=np.clip(t, 0, 4))
    cv.outline({"default": BIRCHL[0]})
    return cv.image(), G


def bush():
    W, H, G = 44, 32, 29
    cv = Canvas(W, H)
    pts = []
    for k in range(22):
        ang = rnd("ua", k) * math.pi
        rr = math.sqrt(rnd("ur", k))
        pts.append((22 - math.sin(ang) * rr * 9 + 2, 22 + math.cos(ang) * rr * 16, k))
    pts.sort()
    for y, x, k in pts:
        m = disc(W, H, x, y, 3.8, 3.2, 0.3, k, 5)
        side = (x - 22) / 16 + (y - 20) / 10
        t = tones(m, light=1, shade=1) + 1 + (1 if side < -0.4 else (0 if side < 0.4 else -1))
        cv.paint(m, OAK, t=np.clip(t, 0, 5))
    for x, y, c in ((14, 15, PETALS[0]), (26, 12, PETALS[0]), (31, 19, PETALS[1])):
        cv.px(x, y, c)
        cv.px(x + 1, y, c)
    cv.outline({"default": OAK[0]})
    return cv.image(), G


# ---------------------------------------------------------------- house
def house():
    W, H, G = 256, 256, 248
    cv = Canvas(W, H)
    yy, xx = np.mgrid[0:H, 0:W]
    L, R = 84, 172
    wall_top = G - 50
    # varied fieldstone lower wall
    low = (yy >= G - 20) & (yy < G) & (xx >= L) & (xx < R)
    cv.fill(low, STONE[0], 2)
    k = 0
    y = G - 20
    while y < G:
        x = L + (k % 3) * 3
        j = 0
        while x < R:
            w = 5 + int(rnd("sw", k, j) * 7)
            h = 4 + int(rnd("sh", k, j) * 2)
            m = disc(W, H, x + w / 2, y + h / 2, w / 2, h / 2, 0.08, j, 4) & low
            col = [STONE, ["3a3436", "5a4e4c", "7a6a64", "9a8a80", "baaca0"]][int(rnd("sc", k, j) * 2)]
            cv.paint(m, col, light=1, shade=1, mat=2)
            x += w
            j += 1
        y += 5
        k += 1
    # plaster upper wall with a timber frame and a crack or two
    up = (yy >= wall_top) & (yy < G - 20) & (xx >= L) & (xx < R)
    cv.fill(up, PLASTER[3], 3)
    cv.fill(up & (xx > R - 24), PLASTER[2], 3)
    cv.fill(up & ((xx * 7 + yy * 5) % 23 == 0), PLASTER[2], 3)
    cv.fill(line_mask(W, H, [(L + 60, wall_top + 8), (L + 62, wall_top + 12), (L + 60, wall_top + 15)], 1) & up,
            PLASTER[1], 3)
    for x0 in (L, L + 36, R - 5):
        cv.paint(up & (xx >= x0) & (xx < x0 + 5), WOOD, light=1, shade=1, mat=4)
    for y0 in (G - 23,):
        cv.paint((yy >= y0) & (yy < y0 + 4) & (xx >= L - 1) & (xx < R + 1), WOOD, light=1, shade=1, mat=4)
    for pts in ([(L + 5, wall_top + 2), (L + 36, G - 24)], [(L + 36, wall_top + 2), (L + 5, G - 24)]):
        cv.paint(line_mask(W, H, pts, 3) & up & (xx < L + 36), WOOD, light=1, shade=1, mat=4)
    # a round-topped plank door under a stone arch, a step
    dl, dr, dt = 100, 120, G - 33
    arch = poly(W, H, [(dl - 3, G), (dl - 3, dt + 3), (dl + 2, dt - 3), (dr - 2, dt - 3), (dr + 3, dt + 3), (dr + 3, G)])
    cv.paint(arch, STONE, light=1, shade=1, mat=2)
    door = poly(W, H, [(dl, G), (dl, dt + 4), (dl + 4, dt), (dr - 4, dt), (dr, dt + 4), (dr, G)])
    t = tones(door, light=1, shade=2)
    cv.paint(door, WOOD, t=t, mat=4)
    cv.fill(door & ((xx - dl) % 5 == 4), WOOD[1], 4)
    cv.fill(door & (yy == G - 12), WOOD[0], 4)
    cv.px(dr - 4, G - 17, "e0c060")
    step = (yy >= G - 2) & (yy < G + 1) & (xx >= dl - 5) & (xx < dr + 5)
    cv.paint(step, STONE, light=1, shade=1, mat=2)
    # window with open shutters and a flower box
    wl, wr, wt, wb = 136, 154, wall_top + 7, wall_top + 22
    g = (yy >= wt) & (yy < wb) & (xx >= wl) & (xx < wr)
    cv.fill(g, GLASS[1], 5)
    cv.fill(g & (xx < wl + 8) & (yy < wt + 7), GLASS[2], 5)
    cv.fill(g & (xx == wl + 2) & (yy >= wt + 2) & (yy < wt + 5), GLASS[4], 5)
    cv.fill(g & ((xx == (wl + wr) // 2) | (yy == (wt + wb) // 2)), WOOD[2], 4)
    fr = (yy >= wt - 1) & (yy < wb + 1) & (xx >= wl - 1) & (xx < wr + 1) & ~g
    cv.fill(fr, WOOD[3], 4)
    for sx in (wl - 8, wr + 1):
        sh = (yy >= wt - 1) & (yy < wb + 1) & (xx >= sx) & (xx < sx + 7)
        cv.paint(sh, ["1e3a34", "2a5248", "3a6e60", "52887a", "6ea294"], light=1, shade=1, mat=6)
        cv.fill(sh & ((yy - wt) % 4 == 2), "1e3a34", 6)
    box = (yy >= wb + 1) & (yy < wb + 5) & (xx >= wl - 2) & (xx < wr + 2)
    cv.paint(box, WOOD, light=1, shade=1, mat=4)
    for k in range(7):
        x = wl - 1 + k * 3
        cv.px(x, wb, IVY[3], 4)
        cv.px(x + 1, wb - 1, PETALS[int(rnd("fb", k) * 4)], 4)
        cv.px(x + 1, wb, IVY[2], 4)
    # the thatched roof: thick, rounded eaves, straw strands
    rl, rr, rt, rb = L - 13, R + 13, wall_top - 52, wall_top + 8
    roof = poly(W, H, [(rl + 14, rt), (rr - 14, rt), (rr - 3, rt + 12), (rr, rb - 4), (rr - 4, rb),
                       (rl + 4, rb), (rl, rb - 4), (rl + 3, rt + 12)])
    t = tones(roof, light=2, shade=3, deep=1)
    t[roof & (xx > rr - 30) & (t >= 2)] -= 1
    cv.paint(roof, THATCH, t=t, mat=7)
    for k in range(260):                             # strands: short vertical strokes
        x = rl + 2 + int(rnd("st", k) * (rr - rl - 4))
        y = rt + 2 + int(rnd("st", k, 1) * (rb - rt - 6))
        n = 2 + int(rnd("sn", k) * 3)
        light = x < (rl + rr) / 2 - 10
        for j in range(n):
            if roof[y + j, x]:
                cv.px(x, y + j, THATCH[4] if light and j == 0 else (THATCH[1] if j == n - 1 else THATCH[3]), 7)
    for k in range(3):                               # binding courses across the thatch
        y0 = rt + 14 + k * 14
        cv.fill(roof & (yy == y0) & ((xx + k) % 4 != 0), THATCH[1], 7)
    hem = roof & ~shifted(roof, 0, 1)                # the eave's ragged hem
    cv.fill(hem & (xx % 3 == 0), THATCH[0], 7)
    ridge = poly(W, H, [(rl + 16, rt - 4), (rr - 16, rt - 4), (rr - 12, rt + 3), (rl + 12, rt + 3)])
    cv.paint(ridge, THATCH, light=1, shade=1, mat=7)
    cv.fill(ridge & ((xx // 4) % 2 == 0) & (yy == rt + 1), THATCH[1], 7)
    # the eave's shadow on the plaster
    cv.fill(up & (yy < wall_top + 4) & (cv.mat == 3), PLASTER[1], 3)
    # ivy climbing the left corner
    for k in range(26):
        x = L - 2 + int(rnd("iv", k) * 12)
        y = G - 4 - int(rnd("iv", k, 1) ** 0.7 * 52)
        m = disc(W, H, x, y, 2.2, 1.8, 0.3, k, 4)
        cv.paint(m, IVY + [IVY[3]], light=1, shade=1, mat=8)
    # stone chimney with a cap
    ch = (yy >= rt - 16) & (yy < rt + 8) & (xx >= R - 32) & (xx < R - 20)
    cv.fill(ch, STONE[1], 2)
    for k in range(5):
        m = ch & (yy >= rt - 15 + k * 5) & (yy < rt - 11 + k * 5) & ~((xx - R + 32 + k * 3) % 6 == 0)
        cv.paint(m, STONE, light=1, shade=1, mat=2)
    cap = (yy >= rt - 18) & (yy < rt - 15) & (xx >= R - 34) & (xx < R - 18)
    cv.paint(cap, STONE, light=1, shade=1, mat=2)
    cv.outline({2: STONE[0], 3: PLASTER[0], 4: WOOD[0], 5: WOOD[0], 6: "14281e", 7: THATCH[0], 8: IVY[0],
                "default": WOOD[0]})
    return cv.image(), G, 145, wall_top + 14


# ---------------------------------------------------------------- props
def fence():
    W, H = 26, 16
    cv = Canvas(W, H)
    yy, xx = np.mgrid[0:H, 0:W]
    for x0 in (1, 21):
        cv.paint((xx >= x0) & (xx < x0 + 3) & (yy >= 1) & (yy < 15), WOOD, light=1, shade=1)
    for y0 in (4, 9):
        rail = (yy >= y0) & (yy < y0 + 2) & (xx >= 1) & (xx < 24)
        cv.paint(rail, WOOD, light=1, shade=0)
    cv.fill((yy == 4) & ((xx == 8) | (xx == 15)), WOOD[1])
    cv.outline(WOOD[0])
    return cv.image(), 15


def crate():
    cv = Canvas(16, 16)
    yy, xx = np.mgrid[0:16, 0:16]
    top = (yy >= 1) & (yy < 5) & (xx >= 1) & (xx < 15)
    front = (yy >= 5) & (yy < 15) & (xx >= 1) & (xx < 15)
    cv.fill(top, WOOD[4])
    cv.fill(top & (yy == 3), WOOD[3])
    cv.fill(front, WOOD[2])
    cv.fill(front & ((yy == 5) | (yy == 14) | (xx == 1) | (xx == 14)), WOOD[3])
    cv.fill(line_mask(16, 16, [(2, 13), (13, 6)], 1) & front, WOOD[3])
    cv.fill(front & (xx >= 12), WOOD[1])
    cv.outline(WOOD[0])
    return cv.image(), 15


def logs():
    cv = Canvas(24, 14)
    for k, (x, y) in enumerate(((5, 9), (13, 9), (9, 4))):
        body = poly(24, 14, [(x, y - 3), (x + 12, y - 3), (x + 12, y + 3), (x, y + 3)])
        cv.paint(body, BARK, light=1, shade=1)
        end = disc(24, 14, x, y, 3, 3.2)
        cv.paint(end, ["6a4a2a", "a07a4a", "c8a06a", "e0c088", "f0d8a8"], light=1, shade=1)
        cv.px(x, y, "a07a4a")
    cv.outline(BARK[0])
    return cv.image(), 13


def lantern():
    cv = Canvas(12, 30)
    yy, xx = np.mgrid[0:30, 0:12]
    cv.paint((xx >= 5) & (xx <= 6) & (yy >= 8) & (yy < 28), WOOD, light=1, shade=1)
    cv.paint((yy >= 27) & (yy < 29) & (xx >= 3) & (xx <= 8), WOOD, light=1, shade=1)
    cage = (xx >= 3) & (xx <= 8) & (yy >= 1) & (yy < 8)
    cv.fill(cage, "3a3a44")
    cv.fill(cage & (xx >= 4) & (xx <= 7) & (yy >= 2) & (yy < 7), "f0c060")
    cv.px(5, 3, "fff0c0")
    cv.outline(WOOD[0])
    return cv.image(), 28


def flowers():
    cv = Canvas(12, 9)
    cv.rows("""
    .a...b.
    aya.byb
    .a.g.b.
    ..ggg..
    .gg.gg.
    """, 2, 2, {"a": PETALS[1], "b": PETALS[0], "y": PETALS[2], "g": GRASS[3]})
    return cv.image(), 7


def trees():
    return {"a": oak(0), "s": birch(1), "b": birch(2)}


def props():
    out = [(crate(), (330, 178)), (crate(), (324, 166)), (logs(), (156, 204)), (lantern(), (262, 186))]
    out += [(fence(), (x, 198)) for x in (92, 116, 140)]
    out += [(flowers(), (120 + int(rnd("fl", k) * 380), 190 + int(rnd("fm", k) * 150))) for k in range(10)]
    return out


def hero():
    return heroes.draw(heroes.FOUR, {
        "h": "7a4a2a", "H": "9e6a3e", "d": "4e2e1a", "s": SKIN[2], "S": SKIN[3], "k": SKIN[1], "o": "2a1e1a",
        "w": "ffffff", "c": "5a6e3a", "C": "7a8e4e", "x": "3e4e2a", "t": WOOD[1], "T": WOOD[3], "y": "d8b040",
        "p": "4e4234", "P": "6a5a46", "f": WOOD[0], "F": WOOD[2], "M": "d8dce0", "m": "8a909a",
        "r": "a84a3a", "R": "c86a4e", "b": WOOD[2], "B": WOOD[4]}, "2a1e1a")


def goblin_colour(r, g, b, edge, is_outline):
    import colorsys
    if is_outline:
        return (30, 34, 22) if edge else (r, g, b)
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    r2, g2, b2 = colorsys.hls_to_rgb(h + 0.01, l * 0.95, s * 0.85)
    return (int(r2 * 255), int(g2 * 255), int(b2 * 255))


SHADOW = (20, 30, 10, 90)
GLOW = ("f0e8a0", "fffff0")


def lights(*a):
    return []


def post(img, lights):
    """Dappled afternoon sun through the canopy, in two steps."""
    a = np.asarray(img).astype(float)
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    warm = np.zeros((H, W))
    for k in range(12):
        x, y = 40 + rnd("sun", k) * 560, 60 + rnd("sun", k, 1) * 290
        r = 12 + rnd("sun", k, 2) * 18
        d = np.hypot(xx - x, (yy - y) * 1.6) / r
        warm = np.maximum(warm, np.where(d < 0.65, 1.0, np.where(d < 1.0, 0.5, 0.0)))
    mult = 1 + warm[..., None] * np.array([0.12, 0.10, 0.02])
    a[..., :3] = np.clip(a[..., :3] * mult, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")

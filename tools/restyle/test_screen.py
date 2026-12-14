"""The cute restyle's test screen (docs/STYLE_GUIDE.md, section 12, step 1).

One Gloomwood view drawn at the game's real sizes (44 px tiles, a 32 px
player) in the new look, to settle the style before any game sheet is
redrawn. It writes nothing into assets/: the pieces move into their owning
tools once the user approves the look.

    python3 tools/restyle/test_screen.py OUT_DIR

writes OUT_DIR/test_screen.png (the 640 x 360 view at the game's 2x) and
OUT_DIR/test_pieces.png (each piece alone at 4x).

Every piece is a character grid (one character per pixel, as in
tools/gridart): shapes are typed as rows or built from deliberate lobes and
courses, each character is one palette tone, and the outline is grown last.
Characters and items get the one OUTLINE colour; world art is edged in the
deep tone of its own material (guide section 5).
"""
import math
import os
import sys
import zlib

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
ROOT = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
sys.path.insert(0, os.path.join(TOOLS, "style"))
from palette import OUTLINE, RAMPS  # noqa: E402

EMPTY = "."
TILE = 44


class Style:
    """The cute look (the default). tools/restyle/styles.py subclasses it to
    draw the same scene in other styles: colour() recolours every tone,
    outline is "own" (each piece's own deep tone), "dark" (one dark line
    round everything) or "none", player is the typed figure, detail adds
    ground features and props, post() lights the finished view."""
    name = "cute"
    outline = "own"
    dark = OUTLINE
    detail = 1
    lantern = False

    def colour(self, hexa, kind):
        return hexa

    def post(self, img):
        return img


STYLE = Style()


def hexrgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def sty(h, kind="world"):
    """A palette hex through the current style, as an RGBA tuple."""
    return hexrgb(STYLE.colour(h.lstrip("#"), kind)) + (255,)


def rnd(*key):
    """A stable 0..1 number for a key (never Python's hash(): it changes per run)."""
    return (zlib.crc32(repr(key).encode()) & 0xFFFFFF) / 0xFFFFFF


class Grid:
    """A w x h grid of palette characters."""

    def __init__(self, w, h, kind="world"):
        self.w, self.h = w, h
        self.kind = kind
        self.g = np.full((h, w), EMPTY, dtype="<U1")

    def inside(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h

    def px(self, x, y, c, over=True):
        x, y = int(x), int(y)
        if self.inside(x, y) and (over or self.g[y, x] == EMPTY):
            self.g[y, x] = c

    def get(self, x, y):
        return self.g[int(y), int(x)] if self.inside(x, y) else EMPTY

    def rows(self, text, x0, y0, skip=" ."):
        """Lay typed rows with their top-left on (x0, y0)."""
        rows = text.strip("\n").split("\n")
        ind = min(len(r) - len(r.lstrip(" ")) for r in rows if r.strip())
        for dy, r in enumerate(rows):
            for dx, c in enumerate(r[ind:]):
                if c not in skip:
                    self.px(x0 + dx, y0 + dy, c)

    def outline(self, slot_of, keep=()):
        """Grow a 1 px outline on the empty pixels touching the body edge-on
        (corners open: a softer read). slot_of(char) gives the outline
        character for the material it edges (a str for one colour)."""
        if STYLE.outline == "none":
            return self
        if STYLE.outline == "dark":
            slot_of = "#"
        body = (self.g != EMPTY) & ~np.isin(self.g, list(keep))
        new = []
        for y in range(self.h):
            for x in range(self.w):
                if self.g[y, x] != EMPTY:
                    continue
                for dx, dy in ((0, 1), (-1, 0), (1, 0), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if self.inside(nx, ny) and body[ny, nx]:
                        c = self.g[ny, nx]
                        new.append((x, y, slot_of if isinstance(slot_of, str) else slot_of(c)))
                        break
        for x, y, c in new:          # collect first, then paint (no flooding)
            self.g[y, x] = c
        return self

    def image(self, palette):
        img = np.zeros((self.h, self.w, 4), np.uint8)
        palette = dict(palette)
        palette["#"] = STYLE.dark
        for c, hexa in palette.items():
            m = self.g == c
            if m.any():
                img[m] = sty(hexa, "dark" if c == "#" else self.kind)
        unknown = set(np.unique(self.g)) - set(palette) - {EMPTY}
        if unknown:
            raise ValueError("characters without a colour: %s" % sorted(unknown))
        return Image.fromarray(img, "RGBA")


def ramp_keys(name, keys):
    """Map five characters (deep..shine) onto a palette ramp."""
    return dict(zip(keys, RAMPS[name]))


# --------------------------------------------------------------------------
# Ground: Gloomwood grass, 44 x 44, seamless, quiet, features kept inside.
# --------------------------------------------------------------------------

GLADE = ["2a6e6a", "348a78", "45a888", "62c098", "96e0b4"]   # teal-mint grass (reference 01)
GROUND_PAL = {
    "a": GLADE[2],  # base
    "s": GLADE[1],  # tuft shade, patch rim
    "l": GLADE[3],  # soft lighter patch
    "t": GLADE[4],  # tuft tip in the light
    "w": "fbf7ee",  # flower petal (bone shine)
    "y": "f8cc56",  # flower heart (gold light)
    "p": RAMPS["petal"][2],
    "P": RAMPS["petal"][3],
    "c": "c0bcd0",  # pebble light
    "C": "9893ae",  # pebble
}

TUFT = """
t...t
.t.t.
.sts.
"""
TUFT2 = """
s.t.s
.sts.
"""
FLOWER = """
.w.
wyw
.w.
"""
FLOWER_P = """
.P.
PyP
.P.
"""
PEBBLE = """
.cC.
cCCC
"""


def _patch(g, cx, cy, rx, ry, seed):
    """A soft lighter patch with a scalloped rim, kept inside the tile."""
    for y in range(g.h):
        for x in range(g.w):
            a = math.atan2(y - cy, x - cx)
            wob = 1 + 0.18 * math.sin(a * 5 + seed * 6.28)
            d = ((x - cx) / (rx * wob)) ** 2 + ((y - cy) / (ry * wob)) ** 2
            if d < 1:
                g.px(x, y, "l")


def ground_tile(v):
    """Variant v of 12: 0-5 plain (a tuft or two), 6-11 with one feature."""
    g = Grid(TILE, TILE, "ground")
    g.g[:, :] = "a"
    if v in (6, 7):            # a little clump of tufts
        x, y = 12 + int(rnd(v, 1) * 16), 12 + int(rnd(v, 2) * 16)
        g.rows(TUFT, x, y)
        g.rows(TUFT2, x + 5, y + 2)
        g.rows(TUFT2, x + 2, y + 5)
    n_tufts = (1 + int(rnd(v, "n") * 2)) * STYLE.detail ** 2
    for k in range(n_tufts):
        x = 5 + int(rnd(v, k, "x") * 30)
        y = 5 + int(rnd(v, k, "y") * 32)
        g.rows(TUFT2 if rnd(v, k, "k") > 0.5 else TUFT, x, y)
    if v in (8, 9) or (STYLE.detail > 1 and v in (2, 4)):
        for k in range(2 + v % 2 + 2 * (STYLE.detail - 1)):
            g.rows(FLOWER, 6 + int(rnd(v, k, "fx") * 30), 6 + int(rnd(v, k, "fy") * 30))
    if v == 10:
        g.rows(FLOWER_P, 18, 20)
        g.rows(FLOWER, 25, 25)
    if v == 11:
        g.rows(PEBBLE, 10 + int(rnd(v, "px") * 20), 12 + int(rnd(v, "py") * 20))
    return g.image(GROUND_PAL)


# --------------------------------------------------------------------------
# Pine: tiered, scalloped skirts (reference 01), 64 x 96, ground row 90.
# --------------------------------------------------------------------------

PINE_PAL = {
    "O": RAMPS["foliage_dark"][0],  # outline: the pine's own deep tone
    "d": RAMPS["foliage_dark"][1],  # shade: underside, cast shadow
    "f": RAMPS["foliage_dark"][2],  # base
    "F": RAMPS["foliage_dark"][3],  # light
    "S": RAMPS["foliage_dark"][4],  # shine: scallop crests in full light
    "Q": RAMPS["bark"][0],
    "b": RAMPS["bark"][1],
    "B": RAMPS["bark"][2],
    "L": RAMPS["bark"][3],
}


def pine(scale=1.0):
    """Five skirts, each a dome body behind a hem of round lobes; the lobes
    are lit like the bush's, the middle ones in front and hanging lowest."""
    g = Grid(64, 96)
    cx = 32
    # trunk with a root flare, lit on the left
    for y in range(76, 91):
        flare = max(0, y - 86)
        x0, x1 = cx - 3 - flare, cx + 3 + flare
        for x in range(x0, x1):
            c = "L" if x - x0 < 2 else ("b" if x1 - x <= 2 else "B")
            g.px(x, y, c)
    g.px(cx, 82, "b")
    g.px(cx + 1, 85, "b")
    tiers = [(82, 23, 5.5), (69, 19, 5.0), (56, 15, 4.6), (44, 11, 4.2), (33, 7, 4.0)]
    for i, (hem, hw, r) in enumerate(tiers):
        hw = round(hw * scale)
        top = hem - (16 if i < 4 else 14)
        # the dome body behind the hem
        for y in range(top, hem):
            t = (y - top) / (hem - top)
            half = hw * (0.2 + 0.8 * math.sqrt(t))
            for x in range(int(cx - half), int(cx + half) + 1):
                dx = x + 0.5 - cx
                c = "F" if dx < -half * 0.35 and t < 0.7 else ("d" if dx > half * 0.45 else "f")
                if i == len(tiers) - 1 and t < 0.35:
                    c = "F"
                g.px(x, y, c)
        # the hem: lobes from the outside in, the middle ones lowest
        n = max(2, round(2 * hw / (1.25 * r)))
        xs = [cx - hw + r + k * (2 * hw - 2 * r) / (n - 1) for k in range(n)]
        order = sorted(range(n), key=lambda k: -abs(xs[k] - cx))
        lobes = []
        for k in order:
            lift = 2.5 * (abs(xs[k] - cx) / max(hw, 1)) ** 2
            rr = r * (0.9 + 0.2 * rnd("pine", i, k))
            side = (xs[k] - cx) / max(hw, 1)
            shift = -1 if side > 0.3 else (1 if side < -0.45 else 0)
            lobes.append((xs[k], hem - rr + 1 - lift, rr, shift))
        _lobes(g, lobes, light_from=-140)
    g.outline(lambda c: "Q" if c in "bBL" else "O")
    return g.image(PINE_PAL)


# --------------------------------------------------------------------------
# Bush: a cloud of overlapping round lobes (reference 01, 11), 64 x 96.
# --------------------------------------------------------------------------

BUSH_PAL = {
    "O": RAMPS["foliage"][0],
    "d": RAMPS["foliage"][1],
    "f": RAMPS["foliage"][2],
    "F": RAMPS["foliage"][3],
    "S": RAMPS["foliage"][4],
    "w": "fbf7ee",
    "y": "f8cc56",
}


def _lobes(g, lobes, flowers=(), light_from=-135):
    """Paint lobes back to front; each is lit on its upper left with a light
    rim, its lower right in shade, and edged where it lies over another."""
    darker = {"S": "F", "F": "f", "f": "d", "d": "d", "O": "O"}
    lighter = {"S": "S", "F": "S", "f": "F", "d": "f", "O": "O"}
    for lobe in lobes:
        cx, cy, r = lobe[:3]
        shift = lobe[3] if len(lobe) > 3 else 0
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                d = math.hypot(dx, dy)
                if d > r:
                    continue
                ang = math.atan2(dy, dx)            # -pi/2 is up, pi is left
                lit_side = math.cos(ang - math.radians(light_from))  # 1 toward the upper left
                if d > r - 1.0 and g.get(x, y) != EMPTY and lit_side < 0.2:
                    c = "O"                          # its edge over a lobe behind
                elif d > r - 2.2 and lit_side > 0.35:
                    c = "S" if lit_side > 0.85 and d > r - 1.6 else "F"
                elif math.hypot(dx + r * 0.25, dy + r * 0.25) > r * 0.95:
                    c = "d"
                else:
                    c = "f"
                if shift < 0:
                    c = darker[c]
                elif shift > 0 and c == "f" and dy < 0:
                    c = lighter[c]
                g.px(x, y, c)
    for x, y in flowers:
        g.rows(".w.\nwyw\n.w.", x - 1, y - 1)


def bush():
    g = Grid(64, 96)
    _lobes(g, [(26, 80, 6.5), (37, 79, 7), (31, 75, 7.5), (22, 84, 5.5), (42, 84, 6), (31, 84, 7)],
           flowers=[(25, 78), (38, 82)])
    g.outline("O")
    return g.image(BUSH_PAL)


# --------------------------------------------------------------------------
# The player: chibi, about 2.1 heads, facing right with a three-quarter turn.
# --------------------------------------------------------------------------

PLAYER_PAL = {
    "o": OUTLINE,                    # outline, eyes, mouth
    "w": "fbf7ee",                   # eye glint
    "d": RAMPS["cloth_red"][1],      # hair shade
    "h": RAMPS["cloth_red"][2],      # hair
    "H": RAMPS["cloth_red"][3],      # hair light
    "k": RAMPS["skin"][1],           # skin shade
    "s": RAMPS["skin"][2],
    "S": RAMPS["skin"][3],
    "b": RAMPS["blush"][2],
    "x": RAMPS["cloth_blue"][1],     # tunic shade, far sleeve
    "c": RAMPS["cloth_blue"][2],
    "C": RAMPS["cloth_blue"][3],
    "t": RAMPS["leather"][2],        # belt
    "T": RAMPS["leather"][3],
    "y": RAMPS["gold"][3],           # buckle
    "p": RAMPS["slate"][2],          # trousers
    "P": RAMPS["slate"][3],
    "f": RAMPS["leather"][1],        # boots
    "F": RAMPS["leather"][2],
}

PLAYER = """
......hhhhh.....
....hhHHHHHhh...
...hHHHHHHhhhh..
..hHHHHhhhhhhhh.
.hHHHhhhhhhhhhhh
.hHHhhhhhhhhhhhh
hhHhhhhhhhhhhhhh
hhhhhhhhhdhhdhhh
hhhhhhhdSShSShSh
hhhhhhdSwoSSwoSs
hhhhhhdsooSsoosS
dhhhhkdsooSsooss
dhhhhkksbsssosbs
.dhhhkkssssssss.
..ddhd.kkkkkkk..
.....xcCCCccc...
....xxcCCCcccc..
...xxxcCCccccc..
...xxxcCcccccCc.
...xxxcccccccCc.
...kxxccccccccs.
...k.tTTytttt.s.
.....ccccxccc...
.....cccxxcccc..
......pP..pP....
......pP..pP....
......pp..pp....
.....fFf..fFFf..
.....fff..ffff..
"""


def player():
    g = Grid(24, 34, "char")
    rows = getattr(STYLE, "player", PLAYER).strip("\n").split("\n")
    g.rows("\n".join(rows), 4, 33 - len(rows))
    g.outline("o")
    return g.image(PLAYER_PAL)


# --------------------------------------------------------------------------
# Props: barrel, mossy rock, mushrooms (world art: edged in their own deep).
# --------------------------------------------------------------------------

PROP_PAL = {
    "Q": RAMPS["wood"][0], "v": RAMPS["wood"][1], "w": RAMPS["wood"][2], "W": RAMPS["wood"][3], "T": RAMPS["wood"][4],
    "J": RAMPS["iron"][0], "j": RAMPS["iron"][1], "i": RAMPS["iron"][2], "I": RAMPS["iron"][3],
    "N": RAMPS["stone"][0], "n": RAMPS["stone"][1], "g": RAMPS["stone"][2], "G": RAMPS["stone"][3],
    "K": RAMPS["moss"][0], "m": RAMPS["moss"][2], "M": RAMPS["moss"][3],
    "R": RAMPS["clay"][0], "r": RAMPS["clay"][1], "e": RAMPS["clay"][2], "E": RAMPS["clay"][3],
    "Z": RAMPS["bone"][0], "z": RAMPS["bone"][2], "u": RAMPS["bone"][3], "U": RAMPS["bone"][4],
    "Y": RAMPS["gold"][4], "y": RAMPS["gold"][3], "o": RAMPS["gold"][2],
    "p": RAMPS["petal"][2], "f": RAMPS["foliage"][2], "F": RAMPS["foliage"][3],
}
_PROP_DEEP = {}
for _k, _deep in (("vwWT", "Q"), ("jiI", "J"), ("ngG", "N"), ("mM", "K"), ("reE", "R"), ("zuU", "Z")):
    for _c in _k:
        _PROP_DEEP[_c] = _deep

BARREL = """
..vWWWWWWv..
.vWTTTTTTWv.
.vWTWWWWTWv.
..vWWWWWWv..
IIIIiiiiijjj
WWwwvwwwvwvv
WWwwvwwwvwvv
WWwwvwwwvwvv
WWwwvwwwvwvv
IIIIiiiiijjj
WWwwvwwwvwvv
.Wwwvwwwvwv.
..vvvvvvvv..
"""
ROCK = """
.....MMMm.......
...mMMMMmmmG....
..GmmmmmmGGGgg..
.GGGGGGGGGgggggg
GGGGGGGggggggggn
GGGggggggggggnnn
.ggggggggggnnnn.
..nnnnnnnnnnnn..
"""
MUSHROOMS = """
....eEEEe.......
..eEUEEEEee.....
.eEUUEEEUEee....
.eEEEEEEEeer....
..rrrrrrrrr.....
....uUzz...eEe..
....uUzz..eUEer.
....uuzz..rrrr..
...uuuzzz..uz...
...........uz...
"""


CRATE = """
.WWWWWWWWWW.
WTTTTTTTTTTW
WTWWWWWWWWTW
WTTTTTTTTTTW
wWWWWWWWWWWv
wWwwwwwwwwWv
wwWwwwwwwWwv
wwwWwwwwWwwv
wwwwWwwWwwwv
wwwwwWWwwwwv
wwwwWwwWwwwv
wWWWWWWWWWWv
.vvvvvvvvvv.
"""
FENCE = """
.T..................T.
WWv................WWv
WwvTTTTTTTTTTTTTTTTWwv
WwvWWWWWWWWWWWWWWWWWwv
Wwvvvvvvvvvvvvvvvvvvwv
Wwv................Wwv
WwvTTTTTTTTTTTTTTTTWwv
WwvWWWWWWWWWWWWWWWWWwv
Wwvvvvvvvvvvvvvvvvvvwv
Wwv................Wwv
vvv................vvv
"""
LOGS = """
.zuW.WWWWWWWWWWw.
zuuzWwwwwwwwwwwwv
zuzzwvwwwwvwwwwvv
.zzvWWWWWWWWWWWw.
.zuW.wwwwwwwwwwwv
zuuzWwwvwwwwwvwvv
.zzvvvvvvvvvvvvv.
"""
LANTERN = """
..jjjj..
.jIIIIj.
.jYYyyj.
.jYyyoj.
.jyyooj.
..jjjj..
...vw...
...Wv...
...Wv...
...Wv...
...Wv...
...Wv...
...Wv...
...Wv...
...Wv...
...Wv...
...Wv...
...Wv...
...Wv...
...Wv...
..WWwv..
.vvvvvv.
"""
FLOWERS = """
.p...U.
pyp.UyU
.p.f.U.
..fFf..
"""


def prop(text, w, h):
    g = Grid(w, h)
    g.rows(text, 1, 1)
    g.outline(lambda c: _PROP_DEEP.get(c, "Q"))
    return g.image(PROP_PAL)


# --------------------------------------------------------------------------
# House: a friendly cottage, 256 x 256 frame, ground row 248.
# --------------------------------------------------------------------------

HOUSE_PAL = dict(PROP_PAL)
HOUSE_PAL.update({
    "a": RAMPS["bone"][1], "A": RAMPS["bone"][2], "B": RAMPS["bone"][3],     # plaster wall
    "y": RAMPS["gold"][3], "Y": RAMPS["gold"][4], "o": RAMPS["gold"][2],     # lit window, knob
    "p": RAMPS["petal"][2], "f": RAMPS["foliage"][2], "F": RAMPS["foliage"][3],
    "s": "4a3a52",                                                           # the eave's shadow on plaster
})
_HOUSE_DEEP = dict(_PROP_DEEP)
_HOUSE_DEEP.update({c: "Z" for c in "aAB"})
_HOUSE_DEEP.update({c: "Q" for c in "yYops"})
_HOUSE_DEEP.update({"f": "K", "F": "K"})


def house():
    g = Grid(256, 256)
    G = 248                     # ground row
    L, Rr = 82, 174             # wall
    wall_top = G - 50
    # stone footing
    for y in range(G - 6, G):
        for x in range(L, Rr):
            course = (y - (G - 6)) // 3
            joint = (x - L + (6 if course else 0)) % 12 == 0
            c = "n" if joint or y == G - 1 else ("G" if y == G - 6 or y == G - 3 else "g")
            g.px(x, y, c)
    # plaster wall, lit from the left, timber posts and a sill beam
    for y in range(wall_top, G - 6):
        for x in range(L, Rr):
            c = "B" if x < L + 30 else ("A" if x < Rr - 14 else "a")
            g.px(x, y, c)
    for x0 in (L, Rr - 4):
        for y in range(wall_top, G - 6):
            for x in range(x0, x0 + 4):
                g.px(x, y, "W" if x == x0 else ("v" if x == x0 + 3 else "w"))
    for x in range(L, Rr):
        for y in range(wall_top, wall_top + 4):
            g.px(x, y, "W" if y == wall_top else ("v" if y == wall_top + 3 else "w"))
    # the door: arched, planks lit on the left, a gold knob
    dl, dr, dt = 100, 120, G - 6 - 33
    for y in range(dt - 4, G - 6):
        for x in range(dl - 2, dr + 2):
            cx = (dl + dr) / 2
            if y < dt and ((x + 0.5 - cx) / ((dr - dl) / 2 + 2)) ** 2 + ((y - dt) / 6) ** 2 > 1:
                continue
            frame = x < dl or x >= dr or y < dt - 1
            if frame:
                c = "v"
            else:
                c = "W" if (x - dl) % 5 == 0 else ("v" if (x - dl) % 5 == 4 else "w")
                if x >= dr - 3:
                    c = "v"
            g.px(x, y, c)
    g.px(dr - 5, G - 6 - 15, "o")
    g.px(dr - 5, G - 6 - 16, "Y")
    for x in range(dl - 4, dr + 4):          # a doorstep
        g.px(x, G - 1, "G" if x < dr else "g")
        g.px(x, G - 2, "G")
    # window: warm light, a cross bar, a flower box
    wl, wr, wt, wb = 136, 158, wall_top + 12, wall_top + 30
    for y in range(wt - 2, wb + 2):
        for x in range(wl - 2, wr + 2):
            edge = x < wl or x >= wr or y < wt or y >= wb
            mid = x in ((wl + wr) // 2, (wl + wr) // 2 - 1) or y == (wt + wb) // 2
            if edge or mid:
                c = "w" if (x < wl or y < wt) else "v"
            else:
                c = "Y" if (x - wl) + (y - wt) < 9 else ("y" if (x - wl) + (y - wt) < 22 else "o")
            g.px(x, y, c)
    for y in range(wb + 2, wb + 6):
        for x in range(wl - 3, wr + 3):
            g.px(x, y, "W" if y == wb + 2 else ("v" if y == wb + 5 else "w"))
    for k, x in enumerate(range(wl - 2, wr + 2, 3)):
        g.px(x, wb + 1, "F" if k % 2 else "f")
        g.px(x + 1, wb, "p" if k % 2 == 0 else "f")
        g.px(x + 1, wb + 1, "f")
    # the eave's shadow on the wall
    for y in range(wall_top + 6, wall_top + 12):
        for x in range(L + 4, Rr - 4):
            if g.get(x, y) in "aAB" and (y < wall_top + 10 or (x + y) % 2 == 0):
                g.px(x, y, "s")
    # the roof: chunky tiles seen from above, rounded eaves, a ridge cap
    rl, rr_, rt, rb = L - 10, Rr + 10, wall_top - 52, wall_top + 6
    tw, th = 8, 6
    for y in range(rt, rb):
        row = (y - rt) // th
        ty = (y - rt) % th
        inset = 0
        if y >= rb - 3:
            inset = (y - (rb - 4))            # rounded eave corners
        if y < rt + 3:
            inset = rt + 3 - y
        for x in range(rl + inset, rr_ - inset):
            tx = (x - rl + (4 if row % 2 else 0)) % tw
            # rounded tiles: each hangs in a curve over the row below, a lit
            # crown on its upper left, the gap under its hem in deep shade
            u = (tx - 3.5) / 4.0
            hem = th - 1 - 2.2 * u * u
            if ty > hem:
                c = "R" if ty - hem < 1.2 else "r"
            elif ty > hem - 1.2:
                c = "r"
            elif ty <= 2 and u < 0.1:
                c = "E"
            else:
                c = "e"
            # the whole roof turns from the light toward the right
            if x > rr_ - 26 and c == "E":
                c = "e"
            if x > rr_ - 12 and c == "e" and ty >= 3:
                c = "r"
            g.px(x, y, c)
    for y in range(rt - 5, rt + 1):          # ridge cap
        for x in range(rl + 4 + (rt + 1 - y) // 2, rr_ - 4 - (rt + 1 - y) // 2):
            c = "E" if y == rt - 5 or y == rt - 4 else ("r" if y == rt else "e")
            if (x - rl) % 10 == 0 and y > rt - 4:
                c = "r"
            g.px(x, y, c)
    # chimney: stone, rising through the roof on the right
    cl, cr, ct = Rr - 28, Rr - 16, rt - 14
    for y in range(ct, rt + 14):
        for x in range(cl, cr):
            course = (y - ct) // 4
            joint = (y - ct) % 4 == 3 or (x - cl + (3 if course % 2 else 0)) % 6 == 0
            c = "n" if joint else ("G" if x < cl + 4 else ("g" if x < cr - 3 else "n"))
            g.px(x, y, c)
    for x in range(cl - 1, cr + 1):
        g.px(x, ct, "G")
        g.px(x, ct + 1, "g")
    g.outline(lambda c: _HOUSE_DEEP.get(c, "R"))
    return g.image(HOUSE_PAL)


# --------------------------------------------------------------------------
# The goblin: the existing grid-drawn sheet (already in the OUTLINE colour).
# --------------------------------------------------------------------------

def goblin():
    sheet = Image.open(os.path.join(ROOT, "assets", "sprites", "enemies", "goblin.png")).convert("RGBA")
    fr = sheet.crop((0, 0, 96, 96))
    px = fr.load()
    out = Image.new("RGBA", fr.size)
    po = out.load()
    edge_col = hexrgb(OUTLINE)
    for y in range(96):
        for x in range(96):
            p = px[x, y]
            if p[3] == 0:
                continue
            edge = any(not (0 <= x + dx < 96 and 0 <= y + dy < 96) or px[x + dx, y + dy][3] == 0
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if p[:3] == edge_col and edge:
                if STYLE.outline == "none":
                    continue
                if STYLE.outline == "dark":
                    po[x, y] = sty(STYLE.dark, "dark")
                    continue
            po[x, y] = sty("%02x%02x%02x" % p[:3], "monster")
    return out


# --------------------------------------------------------------------------

def pieces_sheet(items, zoom=4, bg=(69, 168, 136, 255)):
    w = sum(i.width for i in items) + 8 * (len(items) + 1)
    h = max(i.height for i in items) + 16
    img = Image.new("RGBA", (w, h), bg)
    x = 8
    for it in items:
        img.alpha_composite(it, (x, h - 8 - it.height))
        x += it.width + 8
    return img.resize((w * zoom, h * zoom), Image.NEAREST)


def shadow(img, cx, cy, rx, ry):
    """The flat ground-contact shadow: black at about 30 %."""
    from PIL import ImageDraw
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(20, 16, 40, 80))
    img.alpha_composite(layer)


def glow(img, x, y, r=5):
    """A firefly: one bright pixel, a ring, then a soft translucent disc."""
    from PIL import ImageDraw
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = RAMPS["firefly"]
    mid = sty(f[3], "glow")[:3]
    d.ellipse((x - r, y - r, x + r, y + r), fill=mid + (70,))
    d.ellipse((x - r // 2, y - r // 2, x + r // 2 + 1, y + r // 2 + 1), fill=mid + (110,))
    img.alpha_composite(layer)
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        img.putpixel((x + dx, y + dy), sty(f[4], "glow"))


CLEAR = {"base": "62c098", "tuft": "7ed0a8", "tuft_s": "4fb08e"}
PATH = RAMPS["path"]


def clearing_and_path(img):
    """The lighter clearing round the house and the fight, and a worn path
    from the door: tone areas with soft scalloped edges, no outline (in the
    game: a terrain and its fringe tiles)."""
    W, H = img.size
    px = img.load()
    hexc = lambda h: sty(h, "ground")
    blobs = [(250, 210, 170, 95), (380, 250, 120, 80), (160, 240, 90, 60)]
    def inside(x, y, grow=0.0):
        for cx, cy, rx, ry in blobs:
            a = math.atan2(y - cy, x - cx)
            wob = 1 + 0.06 * math.sin(a * 9) + 0.04 * math.sin(a * 17 + 1)
            if ((x - cx) / (rx * wob + grow)) ** 2 + ((y - cy) / (ry * wob + grow)) ** 2 < 1:
                return True
        return False
    for y in range(H):
        for x in range(W):
            if inside(x, y):
                px[x, y] = hexc(CLEAR["base"])
    # tufts in the clearing's own tones
    for k in range(70):
        x, y = int(rnd("ct", k, 1) * W), int(rnd("ct", k, 2) * H)
        if inside(x, y) and inside(x + 5, y + 3):
            for dx, dy, c in ((0, 0, "tuft"), (4, 0, "tuft"), (1, 1, "tuft_s"), (3, 1, "tuft_s"), (2, 1, "tuft"), (2, 2, "tuft_s")):
                px[x + dx, y + dy] = hexc(CLEAR[c])
    # the path: from the door down toward the fight, scalloped edges
    path_x = lambda y: 218 + 60 * ((y - 176) / 184) ** 2 + 6 * math.sin((y - 176) / 9)
    for y in range(170, H):
        t = (y - 176) / 184
        cx = path_x(y)
        half = 11 + 3 * t + 1.5 * math.sin(y / 4.0)
        for x in range(int(cx - half - 1), int(cx + half + 2)):
            d = abs(x + 0.5 - cx)
            if d < half:
                c = PATH[3] if d < half - 2 and (x - cx) < 4 else PATH[2]
                if d > half - 1.5 and (x + y) % 3 == 0:
                    continue
                px[x, y] = hexc(c)
    for k in range(14):                       # a few pebbles in the path
        y = 180 + int(rnd("pp", k) * 170)
        x = int(path_x(y) + (rnd("pq", k) - 0.5) * 14)
        px[x, y] = hexc(PATH[1])
        px[x + 1, y] = hexc(PATH[4])


def scene():
    W, H = 640, 360
    img = Image.new("RGBA", (W, H))
    tiles = [ground_tile(v) for v in range(12)]
    for ty in range(H // TILE + 1):
        for tx in range(W // TILE + 1):
            v = int(rnd("tile", tx, ty) * 12)
            v = v if v >= 6 and rnd("feat", tx, ty) < 0.35 else v % 6
            img.alpha_composite(tiles[v], (tx * TILE, ty * TILE))
    clearing_and_path(img)
    the_pine, the_bush, small_pine = pine(), bush(), pine(0.8)
    things = []  # (foot y, draw)

    def at(sprite, fx, fy, ground_row, shadow_r=None, flip=False):
        spr = sprite.transpose(Image.FLIP_LEFT_RIGHT) if flip else sprite
        def draw():
            if shadow_r:
                shadow(img, fx, fy, *shadow_r)
            img.alpha_composite(spr, (fx - spr.width // 2, fy - ground_row))
        things.append((fy, draw))

    at(house(), 236, 168, 248, (60, 6))
    for fx, fy, sp in ((40, 70, the_pine), (95, 40, small_pine), (390, 60, the_pine), (450, 92, small_pine),
                       (600, 120, the_pine), (560, 70, small_pine), (30, 250, the_pine), (80, 330, small_pine),
                       (610, 300, the_pine), (560, 352, small_pine), (500, 180, small_pine),
                       (10, 150, small_pine), (150, 20, the_pine), (330, 30, small_pine), (640, 200, small_pine),
                       (20, 370, the_pine), (140, 380, the_pine), (470, 380, the_pine), (640, 380, small_pine)):
        at(sp, fx, fy, 90, (16, 4))
    for fx, fy in ((150, 176), (330, 172), (420, 318), (190, 300)):
        at(the_bush, fx, fy, 90, (12, 3))
    at(prop(BARREL, 14, 15), 305, 175, 14, (7, 2))
    at(prop(ROCK, 18, 10), 470, 262, 9, (9, 2))
    at(prop(MUSHROOMS, 18, 12), 120, 250, 11, None)
    if STYLE.detail > 1:
        at(prop(CRATE, 14, 15), 330, 178, 14, (7, 2))
        at(prop(CRATE, 14, 15), 322, 166, 14, None)
        for k, fx in enumerate((92, 114, 136)):
            at(prop(FENCE, 24, 14), fx, 196, 13, None)
        at(prop(LOGS, 20, 10), 150, 200, 9, (10, 2))
        for k in range(10):
            x, y = 120 + int(rnd("fl", k) * 380), 190 + int(rnd("fm", k) * 150)
            at(prop(FLOWERS, 9, 7), x, y, 6, None)
    if STYLE.detail > 1 or STYLE.lantern:
        at(prop(LANTERN, 10, 26), 262, 186, 25, (5, 2))
    at(player(), 300, 238, 31, (7, 2))
    at(goblin(), 380, 252, 72, (8, 2), flip=True)
    for _, draw in sorted(things, key=lambda t: t[0]):
        draw()
    for x, y in ((210, 110), (350, 140), (470, 210), (110, 200), (540, 250), (260, 300)):
        glow(img, x, y)
    return STYLE.post(img)


def main(out):
    os.makedirs(out, exist_ok=True)
    tiles = Image.new("RGBA", (TILE * 6, TILE * 2))
    for v in range(12):
        tiles.alpha_composite(ground_tile(v), ((v % 6) * TILE, (v // 6) * TILE))
    tiles.resize((tiles.width * 3, tiles.height * 3), Image.NEAREST).save(os.path.join(out, "tiles.png"))
    pieces_sheet([house().crop((60, 120, 196, 256)), pine(), bush(), player(), goblin().crop((20, 20, 80, 80)),
                  prop(BARREL, 14, 15), prop(ROCK, 18, 10), prop(MUSHROOMS, 18, 12)]).save(
        os.path.join(out, "test_pieces.png"))
    sc = scene()
    sc.resize((sc.width * 2, sc.height * 2), Image.NEAREST).save(os.path.join(out, "test_screen.png"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")

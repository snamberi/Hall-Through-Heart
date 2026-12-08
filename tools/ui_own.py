#!/usr/bin/env python3
"""The interface kit in the game's one style: dark wood pages inside a
gold frame with gold studs at the corners, leafy vines along the top and
bottom, a gold title plaque crowned with a red gem, and a red ribbon with a
heart hanging from the bottom. Buttons are dark wood edged in copper (gold
when chosen, a gold face for the main action, red for danger); slots are
dark wells in a thin bronze rim.

Drawn in code at art size and saved at twice size (each art pixel is 2x2
screen pixels) into assets/ui/, by generate_ui.py's main(). Nine-slice
margins (texture pixels, already doubled) are in scripts/ui/ui_theme.gd.
"""
import math
import os
import random
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui")
SCALE = 2


def C(h, a=255):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


CLEAR = (0, 0, 0, 0)
# Gold, darkest to brightest. The outline under it is a deep brown, never black.
G_OUT, G_DARK, G_MID, G_LIGHT, G_HI, G_SHINE = (C(h) for h in ("2a1606", "7a4a12", "b87a22", "e0a640", "f8d070", "fff2c0"))
# Copper, for ordinary edges.
K_OUT, K_DARK, K_MID, K_LIGHT = (C(h) for h in ("1c1008", "5a3618", "8e5a2a", "b8803e"))
# The page: dark walnut with long grain.
W_DEEP, W_DARK, W_MID, W_LIGHT, W_GRAIN = (C(h) for h in ("140c07", "21150d", "2a1b11", "322116", "1b110a"))
# Red, for the gem, the ribbon and danger.
R_OUT, R_DARK, R_MID, R_LIGHT, R_HI = (C(h) for h in ("2a0608", "6a1018", "9e1c24", "c8343a", "f07a78"))
# Leaves.
L_OUT, L_DARK, L_MID, L_LIGHT, L_HI = (C(h) for h in ("12260a", "24501a", "3a7a22", "5aa82e", "9ad850"))
STEM = C("4a2e14")


def new(w, h):
    return Image.new("RGBA", (w, h), CLEAR)


def save(img, name):
    img.resize((img.width * SCALE, img.height * SCALE), Image.NEAREST).save(os.path.join(ROOT, name + ".png"))


def put(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def rect(img, x0, y0, x1, y1, c):
    for y in range(y0, y1):
        for x in range(x0, x1):
            put(img, x, y, c)


def grain(img, x0, y0, x1, y1, seed, base=W_MID, light=W_LIGHT, dark=W_GRAIN):
    """Long vertical wood grain that tiles both ways: each column runs a
    few long streaks, wrapping top to bottom."""
    r = random.Random(seed)
    w, h = x1 - x0, y1 - y0
    for x in range(w):
        streaks = []
        for _ in range(r.randint(0, 2)):
            start, length = r.randrange(h), r.randint(h // 4, h // 2 + 1)
            streaks.append((start, length, r.random() < 0.55))
        for y in range(h):
            c = base
            for start, length, is_dark in streaks:
                if (y - start) % h < length:
                    c = dark if is_dark else light
            if r.random() < 0.015:
                c = W_DARK
            put(img, x0 + x, y0 + y, c)


def round_box(img, x0, y0, x1, y1, edge, face, cut=1):
    """A box with its corners cut by `cut` pixels: an edge line round a face."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx = min(x - x0, x1 - 1 - x)
            dy = min(y - y0, y1 - 1 - y)
            if dx + dy < cut:
                put(img, x, y, CLEAR)
                continue
            on_edge = dx == 0 or dy == 0 or dx + dy == cut
            if on_edge:
                put(img, x, y, edge)
            elif face is not None:
                put(img, x, y, face)


# ------------------------------------------------------------------ frame

def gold_bar(img, w, h, inset, width, lit_first=True):
    """A gold band `width` pixels wide running round the image `inset` in:
    lit on its top and left, shaded on its bottom and right."""
    ramp = [G_HI, G_LIGHT, G_MID, G_DARK][:width] if width <= 4 else [G_HI, G_LIGHT, G_MID, G_MID, G_DARK]
    for k in range(width):
        i = inset + k
        top, left = ramp[k], ramp[k]
        bottom, right = ramp[width - 1 - k], ramp[width - 1 - k]
        for x in range(i, w - i):
            put(img, x, i, top)
            put(img, x, h - 1 - i, bottom if k else G_DARK)
        for y in range(i, h - i):
            put(img, i, y, left)
            put(img, w - 1 - i, y, right if k else G_DARK)


def panel():
    """The window: a dark outline, a broad gold bar, a dark channel, a thin
    gold line, then the wooden page. 48x48, margin 12."""
    w = h = 48
    img = new(w, h)
    grain(img, 0, 0, w, h, 11)
    # Outline, gold bar, channel, inner line.
    for i, c in ((0, G_OUT),):
        for x in range(w):
            put(img, x, i, c)
            put(img, x, h - 1 - i, c)
        for y in range(h):
            put(img, i, y, c)
            put(img, w - 1 - i, y, c)
    gold_bar(img, w, h, 1, 3)
    for i, c in ((4, G_OUT), (5, W_DEEP), (6, W_DARK)):
        for x in range(i, w - i):
            put(img, x, i, c)
            put(img, x, h - 1 - i, c)
        for y in range(i, h - i):
            put(img, i, y, c)
            put(img, w - 1 - i, y, c)
    for x in range(7, w - 7):
        put(img, x, 7, G_MID)
        put(img, x, h - 8, G_DARK)
    for y in range(7, h - 7):
        put(img, 7, y, G_MID)
        put(img, w - 8, y, G_DARK)
    for x in range(8, w - 8):
        put(img, x, 8, W_DEEP)
    for y in range(8, h - 8):
        put(img, 8, y, W_DARK)
    # Round the outer corners by a pixel.
    for (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        put(img, x, y, CLEAR)
    save(img, "panel")


def inset():
    """A recessed box inside a page: darker wood, a thin bronze rim."""
    w = h = 20
    img = new(w, h)
    grain(img, 0, 0, w, h, 5, base=W_DARK, light=W_MID, dark=W_DEEP)
    round_box(img, 0, 0, w, h, K_OUT, None, 1)
    for x in range(1, w - 1):
        put(img, x, 1, K_DARK)
        put(img, x, h - 2, K_MID)
    for y in range(1, h - 1):
        put(img, 1, y, K_DARK)
        put(img, w - 2, y, K_MID)
    for x in range(2, w - 2):
        put(img, x, 2, W_DEEP)
    save(img, "inset")


def card(name, rim, rim_lit, face, glow=None):
    """A framed entry (a list row, a column): a thin rim, a face, a soft
    inner line. 24x24, margin 6."""
    w = h = 24
    img = new(w, h)
    grain(img, 0, 0, w, h, 7, base=face, light=_mix(face, (255, 255, 255, 255), 0.06), dark=_mix(face, (0, 0, 0, 255), 0.25))
    round_box(img, 0, 0, w, h, G_OUT, None, 2)
    for x in range(2, w - 2):
        put(img, x, 1, rim_lit)
        put(img, x, h - 2, rim)
    for y in range(2, h - 2):
        put(img, 1, y, rim_lit)
        put(img, w - 2, y, rim)
    for (x, y) in ((1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2)):
        put(img, x, y, G_OUT)
    if glow:
        for x in range(2, w - 2):
            put(img, x, 2, glow)
        for y in range(3, h - 3):
            put(img, 2, y, _mix(glow, face, 0.5))
            put(img, w - 3, y, _mix(glow, face, 0.5))
    save(img, name)


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def slot(name, rim, rim_lit, well=W_DEEP):
    """An item slot: a dark well with its own shadow, in a thin rim. 16x16,
    margin 4."""
    w = h = 16
    img = new(w, h)
    rect(img, 1, 1, w - 1, h - 1, well)
    round_box(img, 0, 0, w, h, G_OUT, None, 1)
    for x in range(1, w - 1):
        put(img, x, 1, rim)
        put(img, x, h - 2, rim_lit)
    for y in range(1, h - 1):
        put(img, 1, y, rim)
        put(img, w - 2, y, rim_lit)
    for x in range(2, w - 2):
        put(img, x, 2, _mix(well, (0, 0, 0, 255), 0.4))
    for y in range(3, h - 2):
        put(img, 2, y, _mix(well, (0, 0, 0, 255), 0.25))
    save(img, name)


def button(name, top, bottom, edge, edge_lit, outline=G_OUT, shine=None):
    """A rounded plaque button: an outline, an edge lit along its top, and a
    face shading from `top` to `bottom`. 20x16, margin 4."""
    w, h = 20, 16
    img = new(w, h)
    for y in range(h):
        t = y / (h - 1)
        c = _mix(top, bottom, t)
        for x in range(w):
            put(img, x, y, c)
    round_box(img, 0, 0, w, h, outline, None, 2)
    for x in range(2, w - 2):
        put(img, x, 1, edge_lit)
        put(img, x, h - 2, edge)
    for y in range(2, h - 2):
        put(img, 1, y, edge_lit if y < h // 2 else edge)
        put(img, w - 2, y, edge_lit if y < h // 2 else edge)
    for (x, y) in ((1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2)):
        put(img, x, y, outline)
    if shine:
        for x in range(3, w - 3):
            put(img, x, 2, shine)
    save(img, name)


def tab(name, top, bottom, edge, edge_lit, shine=None):
    """A tab: a smaller button. 20x14, margin 4."""
    w, h = 20, 14
    img = new(w, h)
    for y in range(h):
        c = _mix(top, bottom, y / (h - 1))
        for x in range(w):
            put(img, x, y, c)
    round_box(img, 0, 0, w, h, G_OUT, None, 2)
    for x in range(2, w - 2):
        put(img, x, 1, edge_lit)
        put(img, x, h - 2, edge)
    for y in range(2, h - 2):
        put(img, 1, y, edge_lit)
        put(img, w - 2, y, edge)
    for (x, y) in ((1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2)):
        put(img, x, y, G_OUT)
    if shine:
        for x in range(3, w - 3):
            put(img, x, 2, shine)
    save(img, name)


def tooltip():
    w = h = 20
    img = new(w, h)
    rect(img, 0, 0, w, h, C("1c120b"))
    round_box(img, 0, 0, w, h, G_OUT, None, 1)
    for x in range(1, w - 1):
        put(img, x, 1, G_MID)
        put(img, x, h - 2, G_DARK)
    for y in range(1, h - 1):
        put(img, 1, y, G_MID)
        put(img, w - 2, y, G_DARK)
    save(img, "tooltip")


def divider():
    """A gold rule with a diamond in the middle and small points at its ends.
    64x5 (art)."""
    w, h = 64, 5
    img = new(w, h)
    mid = w // 2
    for x in range(2, w - 2):
        put(img, x, 2, G_LIGHT)
        put(img, x, 3, G_DARK)
    for dx, dy in ((0, 0), (1, 1), (-1, 1), (0, 2)):
        put(img, 1 + dx + 0, 1 + dy, G_HI)
        put(img, w - 2 + dx, 1 + dy, G_HI)
    # The diamond: a gold rim round a dark heart.
    for y in range(h):
        half = 2 - abs(y - 2)
        for x in range(mid - half - 1, mid + half + 2):
            put(img, x, y, G_OUT)
    for y in range(1, h - 1):
        half = 1 - abs(y - 2)
        for x in range(mid - half - 1, mid + half + 1):
            put(img, x, y, G_HI if y == 1 else G_MID)
    put(img, mid - 1, 2, W_DEEP)
    put(img, mid, 2, W_DEEP)
    save(img, "divider")


def focus_ring():
    w = h = 16
    img = new(w, h)
    round_box(img, 0, 0, w, h, G_SHINE, None, 2)
    round_box(img, 1, 1, w - 1, h - 1, G_LIGHT, None, 2)
    save(img, "focus")


def check(name, on, lit):
    w = h = 12
    img = new(w, h)
    rect(img, 1, 1, w - 1, h - 1, W_DEEP)
    round_box(img, 0, 0, w, h, G_OUT, None, 1)
    rim = G_HI if lit else G_MID
    for x in range(1, w - 1):
        put(img, x, 1, rim)
        put(img, x, h - 2, G_DARK)
    for y in range(1, h - 1):
        put(img, 1, y, rim)
        put(img, w - 2, y, G_DARK)
    if on:
        for x, y in ((3, 6), (4, 7), (5, 8), (6, 7), (7, 6), (8, 5), (9, 4)):
            put(img, x, y, G_SHINE)
            put(img, x, y - 1, G_LIGHT)
    save(img, name)


# ------------------------------------------------------------------- HUD

def _ring(img, cx, cy, r_out, r_in, seed_light=True):
    """A round gold band between two radii, lit from the top left."""
    for y in range(img.height):
        for x in range(img.width):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if r_in <= d <= r_out:
                if d > r_out - 0.9:
                    col = G_OUT
                elif d < r_in + 0.7:
                    col = G_DARK
                else:
                    a = math.atan2(y + 0.5 - cy, x + 0.5 - cx)
                    light = -math.cos(a + math.pi / 4)
                    col = G_HI if light > 0.6 else G_LIGHT if light > 0.0 else G_MID if light > -0.6 else G_DARK
                put(img, x, y, col)


def hud_portrait():
    """The hero's round portrait frame: a thick gold ring with a crown of
    three points and a red gem on top, an open middle where the face shows.
    44x48 (art)."""
    w, h = 44, 48
    img = new(w, h)
    cx, cy = 22, 26
    _ring(img, cx, cy, 20.5, 16.5)
    # A thin inner bead.
    for y in range(h):
        for x in range(w):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if 16.5 <= d < 17.3:
                put(img, x, y, G_DARK)
    # The crown: three gold points over the top of the ring.
    for px_, tall in ((15, 4), (22, 6), (29, 4)):
        for k in range(tall):
            for dx in range(-(tall - k) // 2, (tall - k) // 2 + 1):
                put(img, px_ + dx, 6 - k, G_LIGHT if dx <= 0 else G_MID)
        put(img, px_, 6 - tall, G_HI)
    for x in range(12, 33):
        put(img, x, 6, G_MID)
        put(img, x, 7, G_DARK)
    # The gem.
    for dx, dy, c in ((0, -1, R_LIGHT), (-1, 0, R_MID), (0, 0, R_LIGHT), (1, 0, R_DARK), (0, 1, R_DARK)):
        put(img, 22 + dx, 3 + dy, c)
    put(img, 22, 2, R_HI)
    _outline(img, G_OUT)
    save(img, "hud_portrait")


def _rim(img, w, h, cut, face=None):
    """A rounded two-pixel gold rim: outline, a lit top and left, a shaded
    bottom and right, and a dark line inside it."""
    round_box(img, 0, 0, w, h, G_OUT, face, cut)
    for x in range(cut, w - cut):
        put(img, x, 1, G_HI)
        put(img, x, 2, G_LIGHT)
        put(img, x, h - 3, G_MID)
        put(img, x, h - 2, G_DARK)
        put(img, x, 3, G_OUT)
        put(img, x, h - 4, G_OUT)
    for y in range(cut, h - cut):
        put(img, 1, y, G_LIGHT)
        put(img, 2, y, G_MID)
        put(img, w - 3, y, G_MID)
        put(img, w - 2, y, G_DARK)
        if 3 <= y <= h - 4:
            put(img, 3, y, G_OUT)
            put(img, w - 4, y, G_OUT)
    # Round off the joins at the corners.
    for k in range(1, cut + 1):
        for (x, y, c) in ((k, cut + 1 - k, G_LIGHT), (w - 1 - k, cut + 1 - k, G_MID),
                          (k, h - 2 - cut + k, G_MID), (w - 1 - k, h - 2 - cut + k, G_DARK)):
            put(img, x, y, c)


def hud_frame():
    """The frame every HUD block sits in: a heavy gold band with a lit top
    edge, a dark wooden middle a little see-through, and a riveted gold
    corner piece with a red stone at each corner. 32x32 (art), margin 8."""
    w = h = 32
    img = new(w, h)
    grain(img, 0, 0, w, h, 11, base=C("1c120b", 236), light=C("24170e", 236), dark=C("150d08", 236))
    ramp_top = [G_OUT, G_HI, G_LIGHT, G_MID, G_OUT]
    ramp_bottom = [G_OUT, G_MID, G_DARK, G_DARK, G_OUT]
    for k, (lit, shade) in enumerate(zip(ramp_top, ramp_bottom)):
        for x in range(k, w - k):
            put(img, x, k, lit)
            put(img, x, h - 1 - k, shade)
        for y in range(k, h - k):
            put(img, k, y, lit if k != 1 else G_LIGHT)
            put(img, w - 1 - k, y, shade)
    # A thin inner shadow on the wood.
    for x in range(5, w - 5):
        put(img, x, 5, C("0e0805", 236))
    for y in range(5, h - 5):
        put(img, 5, y, C("120a06", 236))
    # The corner pieces: a gold square with a stone, and a short scroll
    # curling along each edge.
    piece = new(9, 9)
    for y in range(7):
        for x in range(7):
            edge = x in (0, 6) or y in (0, 6)
            put(piece, x, y, G_OUT if edge else (G_HI if x + y < 5 else G_LIGHT if x + y < 8 else G_MID))
    for (x, y, c) in ((3, 2, R_HI), (2, 3, R_LIGHT), (3, 3, R_MID), (4, 3, R_DARK), (3, 4, R_DARK)):
        put(piece, x, y, c)
    for (x, y) in ((7, 2), (8, 3), (2, 7), (3, 8)):
        put(piece, x, y, G_LIGHT)
    for (x, y) in ((7, 3), (3, 7)):
        put(piece, x, y, G_OUT)
    for flip_x in (False, True):
        for flip_y in (False, True):
            p = piece
            if flip_x:
                p = p.transpose(Image.FLIP_LEFT_RIGHT)
            if flip_y:
                p = p.transpose(Image.FLIP_TOP_BOTTOM)
            img.alpha_composite(p, (w - 9 if flip_x else 0, h - 9 if flip_y else 0))
    save(img, "hud_frame")


def hud_slots():
    """HUD slots: a dark well in a bronze-gold rim; lit gold when pointed
    at; bright gold with corner brackets when chosen. 16x16 (art), margin 4."""
    for name, rim, lit, well, brackets in (("hud_slot", G_DARK, G_MID, C("120b07"), False),
                                           ("hud_slot_hover", G_MID, G_HI, C("1a110a"), False),
                                           ("hud_slot_active", G_LIGHT, G_SHINE, C("261808"), True)):
        w = h = 16
        img = new(w, h)
        rect(img, 1, 1, w - 1, h - 1, well)
        round_box(img, 0, 0, w, h, G_OUT, None, 1)
        for x in range(1, w - 1):
            put(img, x, 1, lit)
            put(img, x, h - 2, rim)
        for y in range(1, h - 1):
            put(img, 1, y, lit)
            put(img, w - 2, y, rim)
        for x in range(2, w - 2):
            put(img, x, 2, G_OUT)
        for y in range(3, h - 2):
            put(img, 2, y, _mix(well, (0, 0, 0, 255), 0.4))
        if brackets:
            for (cx, cy, sx, sy) in ((0, 0, 1, 1), (w - 1, 0, -1, 1), (0, h - 1, 1, -1), (w - 1, h - 1, -1, -1)):
                for k in range(4):
                    put(img, cx + k * sx, cy, G_SHINE)
                    put(img, cx, cy + k * sy, G_SHINE)
        save(img, name)


def hud_bar():
    """The frame round a pool bar: a rounded two-pixel gold rim with an open
    middle (the bar's fill shows through), and the same rim round a dark
    face for a tag such as the level. 20x12 (art), margin 5."""
    w, h = 20, 12
    img = new(w, h)
    _rim(img, w, h, 3)
    save(img, "hud_bar")
    face = new(w, h)
    for y in range(h):
        put_row = _mix(C("3a2616"), C("1a110a"), y / (h - 1))
        for x in range(w):
            put(face, x, y, put_row)
    _rim(face, w, h, 3)
    save(face, "hud_tag")


def hud_buttons():
    """A HUD button: dark wood shading down, a two-pixel gold rim; brighter
    when pointed at. 20x18 (art), margin 5."""
    for name, top, bottom in (("hud_button", C("3e2a18"), C("1c120a")), ("hud_button_hover", C("5a3e20"), C("2a1a0e"))):
        w, h = 20, 18
        img = new(w, h)
        for y in range(h):
            c = _mix(top, bottom, y / (h - 1))
            for x in range(w):
                put(img, x, y, c)
        _rim(img, w, h, 3)
        if name.endswith("hover"):
            for x in range(4, w - 4):
                put(img, x, 4, G_DARK)
        save(img, name)


def hud_emblem():
    """A gold sun of eight points with a dark heart: the mark beside the ego
    and experience line. 16x16 (art)."""
    n = 16
    img = new(n, n)
    c = (n - 1) / 2
    for y in range(n):
        for x in range(n):
            dx, dy = x - c, y - c
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            reach = 4.2 + 3.4 * max(0.0, math.cos(a * 4)) ** 3
            if r <= reach:
                light = (-dx - dy) / 8.0
                col = G_SHINE if light > 0.5 else G_HI if light > 0.1 else G_LIGHT if light > -0.3 else G_MID
                put(img, x, y, col)
    for y in range(n):
        for x in range(n):
            if math.hypot(x - c, y - c) < 2.6:
                put(img, x, y, C("3a1c08"))
    put(img, 7, 7, G_SHINE)
    _outline(img, G_OUT)
    save(img, "hud_emblem")


def banner():
    """The plate under an area's name: the title plaque made taller for two
    lines, its body a little see-through over the world. 14x28 and 4x28."""
    h = 28
    cap = new(14, h)
    mid = h // 2
    body_colour = C("1c120b", 226)
    for y in range(h):
        for x in range(14):
            reach = abs(y - mid + 0.5)
            start = int(max(0, 6 - (mid - reach))) if reach > mid - 6 else 0
            if x < start:
                continue
            if x == start or y in (0, h - 1):
                c = G_OUT
            elif x == start + 1 or y in (1, h - 2):
                c = G_HI if y < mid else G_MID
            elif x == start + 2 or y in (2, h - 3):
                c = G_DARK
            elif x == start + 3 or y in (3, h - 4):
                c = G_MID if 3 <= y <= h - 4 else body_colour
            else:
                c = body_colour
            put(cap, x, y, c)
    for dx, dy in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):
        put(cap, 8 + dx, mid + dy, G_HI if dy < 0 or dx < 0 else G_MID)
    save(cap, "banner_cap")
    body = new(4, h)
    for y in range(h):
        for x in range(4):
            c = body_colour
            if y in (0, h - 1):
                c = G_OUT
            elif y == 1:
                c = G_HI
            elif y == h - 2:
                c = G_MID
            elif y in (2, h - 3):
                c = G_DARK
            elif y in (3, h - 4):
                c = G_MID
            put(body, x, y, c)
    save(body, "banner_mid")


def key_cap():
    """A small key cap under a HUD button: dark, gold-edged. 10x10 (art),
    margin 3."""
    w = h = 10
    img = new(w, h)
    round_box(img, 0, 0, w, h, G_OUT, C("1a120c"), 2)
    for x in range(2, w - 2):
        put(img, x, 1, G_MID)
        put(img, x, h - 2, G_DARK)
        put(img, x, h - 3, C("120c08"))
    for y in range(2, h - 2):
        put(img, 1, y, G_MID)
        put(img, w - 2, y, G_DARK)
    save(img, "key_cap")


# ------------------------------------------------------- window dressing

def stud():
    """The gold ball at each corner of a window: 9x9 (art)."""
    n = 9
    img = new(n, n)
    c = (n - 1) / 2
    for y in range(n):
        for x in range(n):
            d = math.hypot(x - c, y - c)
            if d > 4.4:
                continue
            if d > 3.5:
                col = G_OUT
            else:
                light = (-(x - c) - (y - c)) / 4.0
                col = G_SHINE if light > 0.9 else G_HI if light > 0.35 else G_LIGHT if light > -0.2 else G_MID if light > -0.7 else G_DARK
            put(img, x, y, col)
    put(img, 3, 2, G_SHINE)
    save(img, "stud")


def vine():
    """A sprig of leaves along a frame's edge, growing from the left: 32x9
    (art). The game mirrors it for the other side."""
    w, h = 32, 9
    img = new(w, h)
    # The stem: a gentle wave along the bottom.
    for x in range(1, w - 2):
        y = 6 + round(math.sin(x / 4.5) * 1.0)
        put(img, x, y, STEM)
        put(img, x, y + 1, L_OUT)
    leaves = [(3, -1, 1), (8, 1, -1), (13, -1, 1), (18, 1, -1), (23, -1, 1), (28, 1, 1)]
    for x0, side, lean in leaves:
        base_y = 6 + round(math.sin(x0 / 4.5) * 1.0)
        tip_y = base_y - 4 if side < 0 else base_y - 3
        # A leaf: a little almond from the stem up and over.
        shape = [(0, 0), (1, -1), (2, -2), (1, -2), (2, -3), (3, -3), (3, -2), (2, -1), (4, -4)]
        for dx, dy in shape:
            x, y = x0 + dx * lean, base_y + dy + (1 if side > 0 else 0)
            put(img, x, y, L_MID)
        for dx, dy in ((1, -2), (2, -3)):
            put(img, x0 + dx * lean, base_y + dy + (1 if side > 0 else 0), L_LIGHT)
        put(img, x0 + 3 * lean, base_y - 3 + (1 if side > 0 else 0), L_HI)
        put(img, x0 + 4 * lean, base_y - 4 + (1 if side > 0 else 0), L_DARK)
        _ = tip_y
    _outline(img, L_OUT)
    save(img, "vine")


def _outline(img, colour):
    """A one-pixel coloured outline round everything drawn (never black)."""
    w, h = img.size
    px = img.load()
    solid = {(x, y) for y in range(h) for x in range(w) if px[x, y][3]}
    for x, y in list(solid):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in solid:
                px[nx, ny] = colour


def plaque():
    """The title plaque in three pieces: a pointed end cap (the right one is
    the left mirrored), and a middle that tiles. 14x20 and 4x20 (art)."""
    h = 20
    cap = new(14, h)
    mid = h // 2
    for y in range(h):
        for x in range(14):
            # The end: a point of six pixels, then the body.
            reach = abs(y - mid)
            start = max(0, 6 - (mid - reach)) if reach > mid - 6 else 0
            if x < start:
                continue
            edge = x == start or y in (0, h - 1)
            near_edge = x == start + 1 or y in (1, h - 2)
            inner = x == start + 3 or y in (3, h - 4)
            if edge:
                c = G_OUT
            elif near_edge:
                c = G_HI if y < mid else G_MID
            elif x == start + 2 or y in (2, h - 3):
                c = G_DARK
            elif inner and x >= start + 3 and 3 <= y <= h - 4:
                c = G_MID
            else:
                c = C("24170e")
            put(cap, x, y, c)
    # A small gold diamond stud in the point.
    for dx, dy in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):
        put(cap, 8 + dx, mid + dy, G_HI if dy < 0 or dx < 0 else G_MID)
    save(cap, "plaque_cap")
    body = new(4, h)
    for y in range(h):
        for x in range(4):
            c = C("24170e")
            if y == 0 or y == h - 1:
                c = G_OUT
            elif y == 1:
                c = G_HI
            elif y == h - 2:
                c = G_MID
            elif y in (2, h - 3):
                c = G_DARK
            elif y in (3, h - 4):
                c = G_MID
            elif y == 4:
                c = C("1a1009")
            put(body, x, y, c)
    save(body, "plaque_mid")


def crest():
    """The crown on the plaque: gold scrolls either side of a red gem. 32x11
    (art)."""
    w, h = 32, 11
    img = new(w, h)
    cx = w // 2
    # Scrolls: a curl each side, rising from the plaque.
    for side in (-1, 1):
        for t in range(0, 26):
            a = t / 25.0
            x = cx + side * (4 + a * 11)
            y = h - 2 - math.sin(a * math.pi) * 5
            put(img, round(x), round(y), G_LIGHT)
            put(img, round(x), round(y) + 1, G_DARK)
        # The curl at the scroll's end.
        ex = cx + side * 15
        for dx, dy in ((0, -1), (side * -1, -2), (side * -2, -1), (side * -1, 0)):
            put(img, ex + dx, h - 3 + dy, G_HI)
    # The setting and the gem.
    for y in range(h):
        for x in range(w):
            d = math.hypot(x - cx + 0.5, y - 4.5)
            if d <= 4.6:
                put(img, x, y, G_OUT if d > 3.9 else G_MID if d > 3.0 else R_MID)
    for y in range(h):
        for x in range(w):
            d = math.hypot(x - cx + 0.5, y - 4.5)
            if d <= 3.0:
                light = (-(x - cx + 0.5) - (y - 4.5)) / 3.0
                put(img, x, y, R_HI if light > 0.8 else R_LIGHT if light > 0.1 else R_MID if light > -0.6 else R_DARK)
            elif 3.0 < d <= 3.9:
                put(img, x, y, G_HI if (y < 4.5) else G_DARK)
    put(img, cx - 2, 3, (255, 230, 230, 255))
    _outline(img, G_OUT)
    save(img, "crest")


def ribbon():
    """The red ribbon hanging under a window: a gold clasp, a red banner cut
    in a V, and a heart worked on it in pale thread. 20x26 (art)."""
    w, h = 20, 26
    img = new(w, h)
    # The clasp.
    rect(img, 1, 0, w - 1, 3, G_MID)
    for x in range(1, w - 1):
        put(img, x, 0, G_HI)
        put(img, x, 2, G_DARK)
    for y in range(3):
        put(img, 0, y, G_OUT)
        put(img, w - 1, y, G_OUT)
    # The banner.
    x0, x1 = 4, w - 4
    for y in range(3, h):
        for x in range(x0, x1):
            cut = y - (h - 5) - abs(x - (w - 1) / 2.0) * -0.6
            if y >= h - 5 and abs(x - (w - 1) / 2.0) < (y - (h - 6)) * 1.2:
                continue
            c = R_MID
            if x == x0 or x == x1 - 1:
                c = R_DARK
            elif x == x0 + 1:
                c = R_LIGHT
            put(img, x, y, c)
            _ = cut
    # The heart, in pale pink thread.
    heart = [".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."]
    hx, hy = (w - 7) // 2, 9
    for r, row in enumerate(heart):
        for c, ch in enumerate(row):
            if ch == "#":
                edge = r == 0 or c in (0, 6) or row[max(c - 1, 0)] == "." or row[min(c + 1, 6)] == "." or (r + 1 < len(heart) and heart[r + 1][c] == ".")
                put(img, hx + c, hy + r, R_HI if edge else R_DARK)
    _outline(img, R_OUT)
    save(img, "ribbon")


def section():
    """A part of a window (the bag, the character, the inspector): a darker
    well inside a thin gold line, with a small gold diamond at each corner.
    24x24, margin 6."""
    w = h = 24
    img = new(w, h)
    grain(img, 0, 0, w, h, 7, base=C("1a110a"), light=C("1f150d"), dark=C("150d08"))
    for x in range(w):
        put(img, x, 0, G_OUT)
        put(img, x, h - 1, G_OUT)
        put(img, x, 1, G_LIGHT)
        put(img, x, h - 2, G_DARK)
        put(img, x, 2, G_OUT)
        put(img, x, h - 3, G_OUT)
    for y in range(h):
        put(img, 0, y, G_OUT)
        put(img, w - 1, y, G_OUT)
        if 1 <= y <= h - 2:
            put(img, 1, y, G_MID)
            put(img, w - 2, y, G_DARK)
        if 2 <= y <= h - 3:
            put(img, 2, y, G_OUT)
            put(img, w - 3, y, G_OUT)
    # A shadow under the top line, so the well reads as sunk.
    for x in range(3, w - 3):
        put(img, x, 3, C("0e0805"))
    # Corner diamonds sitting on the frame.
    gem = {(2, 0): G_OUT, (1, 1): G_OUT, (2, 1): G_SHINE, (3, 1): G_OUT, (0, 2): G_OUT, (1, 2): G_HI,
           (2, 2): G_LIGHT, (3, 2): G_MID, (4, 2): G_OUT, (1, 3): G_OUT, (2, 3): G_DARK, (3, 3): G_OUT, (2, 4): G_OUT}
    for (cx, cy) in ((0, 0), (w - 5, 0), (0, h - 5), (w - 5, h - 5)):
        for (x, y), c in gem.items():
            put(img, cx + x, cy + y, c)
    for (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        put(img, x, y, CLEAR)
    save(img, "section")


def ribbon_bar(name, top, bottom, lit, shade, inner=G_OUT):
    """A bar with pointed ends: section headers ("Trinkets", "Hotbar
    Slots") and the wide main-action button. A dark outline, a gold rim
    lit along its upper edges, a dark line, then the face. 28x15, the
    points 7 wide."""
    w, h = 28, 15
    mid = h // 2
    img = new(w, h)
    for y in range(h):
        point = abs(y - mid)
        for x in range(point, w - point):
            depth = min(x - point, w - 1 - point - x, y, h - 1 - y)
            upper = y < mid or (y == mid and x < w // 2)
            if depth == 0:
                c = G_OUT
            elif depth == 1:
                c = lit if upper else shade
            elif depth == 2:
                c = inner
            else:
                c = _mix(top, bottom, (y - 3) / max(1, h - 7))
            put(img, x, y, c)
    save(img, name)


def draw_kit():
    os.makedirs(ROOT, exist_ok=True)
    panel()
    inset()
    face = C("2a1b11")
    card("card", K_DARK, K_MID, face)
    card("card_hover", G_DARK, G_MID, C("33221a"))
    card("card_selected", G_LIGHT, G_HI, C("3a2716"), glow=C("6a4a1c"))
    card("card_dim", C("3a2c20"), C("4a3a2c"), C("1e150e"))
    slot("slot", K_DARK, K_MID)
    slot("slot_hover", G_MID, G_LIGHT, C("1c130c"))
    slot("slot_active", G_LIGHT, G_HI, C("2a1c0e"))
    # Buttons: dark wood edged in copper; gold when hovered or pressed.
    button("button", C("3c2818"), C("2a1a10"), K_DARK, K_LIGHT)
    button("button_hover", C("4a3220"), C("342214"), G_MID, G_HI)
    button("button_pressed", C("241710"), C("30200f"), G_LIGHT, G_DARK)
    button("button_disabled", C("2a221c"), C("221a14"), C("3a2e24"), C("4a3c30"))
    # The main action: a gold face.
    button("button_primary", C("f6c24e"), C("c4861e"), C("8a5a14"), G_SHINE, shine=C("ffe8a0"))
    button("button_primary_hover", C("ffd468"), C("d49428"), C("9a6618"), G_SHINE, shine=C("fff4c8"))
    button("button_primary_pressed", C("d0961e"), C("a86c14"), C("6a4210"), G_HI)
    # Danger: dark red, edged in rose.
    button("button_danger", C("5a1e1e"), C("3e1214"), R_LIGHT, R_HI, outline=R_OUT)
    button("button_danger_hover", C("6e2626"), C("4a1618"), R_HI, C("ffb0a8"), outline=R_OUT)
    tab("tab", C("2e1e12"), C("22160c"), K_DARK, K_MID)
    tab("tab_hover", C("3a2818"), C("2a1c10"), G_MID, G_LIGHT)
    tab("tab_active", C("4a3018"), C("33200e"), G_LIGHT, G_SHINE, shine=C("7a5420"))
    tooltip()
    divider()
    focus_ring()
    check("check_off", False, False)
    check("check_on", True, False)
    check("check_off_hover", False, True)
    check("check_on_hover", True, True)
    hud_frame()
    hud_buttons()
    hud_emblem()
    banner()
    hud_slots()
    hud_portrait()
    hud_bar()
    key_cap()
    stud()
    vine()
    plaque()
    crest()
    ribbon()
    section()
    ribbon_bar("ribbon_bar", C("3a2616"), C("24160c"), G_LIGHT, G_DARK)
    ribbon_bar("ribbon_bar_hover", C("4c321c"), C("301e10"), G_HI, G_MID)
    ribbon_bar("ribbon_bar_pressed", C("22150b"), C("2e1d10"), G_MID, G_LIGHT)
    ribbon_bar("ribbon_bar_disabled", C("2a221c"), C("221a14"), C("4a3c30"), C("3a2e24"), inner=C("1a140f"))


if __name__ == "__main__":
    draw_kit()

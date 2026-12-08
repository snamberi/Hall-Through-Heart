#!/usr/bin/env python3
"""Draws the interface art into assets/ui/, as pixel art at twice size
(each art pixel is 2x2 screen pixels). The frames, buttons, tabs, slots and
the window dressing are drawn by tools/ui_own.py in the game's one style
(after the player's own design); this draws the rest: rarity slots, the
pointer, the lock and tick, the slider handles and the menu wheel.

Run from the project folder:  python3 tools/generate_ui.py

Margins (in texture pixels, already doubled) are listed in
scripts/ui/ui_theme.gd.
"""
import math
import os
import random
import zlib
from PIL import Image

import sys  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_own  # noqa: E402

ROOT = os.environ.get("UI_OUT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "ui")
SCALE = 2


def C(h, a=255):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


BRONZE = {"out": C("120c08"), "dark": C("4a3218"), "mid": C("8a6234"), "light": C("c89a52"), "hi": C("f0d088")}
GOLD = {"out": C("1a1206"), "dark": C("7a5418"), "mid": C("c8902e"), "light": C("f2c14e"), "hi": C("fff0b0")}
COPPER = {"out": ui_own.K_OUT, "dark": ui_own.K_DARK, "mid": ui_own.K_MID, "light": ui_own.K_LIGHT, "hi": ui_own.G_HI}
IRON = {"out": C("0c0a08"), "dark": C("2e2924"), "mid": C("4a433a"), "light": C("6e6558"), "hi": C("9a8f7e")}


def save(img, name):
    img = img.resize((img.width * SCALE, img.height * SCALE), Image.NEAREST)
    img.save(os.path.join(ROOT, name + ".png"))


def frame(img, t, metal, inner_line=None):
    """A bevelled metal frame of thickness t round the image: outline, a lit
    top-left edge, a shaded bottom-right edge, and an inner outline."""
    w, h = img.size
    for d in range(t):
        for x in range(d, w - d):
            for y in (d, h - 1 - d):
                img.putpixel((x, y), _band(metal, d, t, y == d))
        for y in range(d, h - d):
            for x in (d, w - 1 - d):
                img.putpixel((x, y), _band(metal, d, t, x == d))
    if inner_line:
        for x in range(t, w - t):
            img.putpixel((x, t), inner_line)
        for y in range(t, h - t):
            img.putpixel((t, y), inner_line)


def _band(metal, d, t, lit):
    if d == 0 or d == t - 1:
        return metal["out"]
    if d == 1:
        return metal["hi"] if lit else metal["dark"]
    if d == t - 2:
        return metal["dark"]
    return metal["light"] if lit else metal["mid"]


RARITY_SLOTS = [
    # (glow colour, metal, glow strength, corner style)
    ("c8c4b8", IRON, 0.0, None),
    ("5fd068", {"out": C("0c120c"), "dark": C("24402a"), "mid": C("3a6a40"), "light": C("5a9a5e"), "hi": C("9ad89a")}, 0.22, None),
    ("4f9dff", {"out": C("0a0e18"), "dark": C("223a64"), "mid": C("33589a"), "light": C("5a86d0"), "hi": C("a8c8ff")}, 0.3, "pips"),
    ("b565f0", {"out": C("120a18"), "dark": C("3e2460"), "mid": C("5e3a8e"), "light": C("8e62c8"), "hi": C("d4b0ff")}, 0.36, "gems"),
    ("ff9a2e", GOLD, 0.42, "filigree"),
    ("ff4d6d", {"out": C("1a0608"), "dark": C("6a1a26"), "mid": C("a0283c"), "light": C("e05a6a"), "hi": C("ffc0c8")}, 0.48, "filigree"),
]


def rarity_slot(index):
    glow, metal, strength, corners = RARITY_SLOTS[index]
    glow = C(glow)
    if index == 0:
        # Plain things sit in the frame's copper.
        metal = COPPER
    w = h = 24
    base = ui_own.W_DEEP
    img = Image.new("RGBA", (w, h))
    for y in range(h):
        for x in range(w):
            d = max(abs(x - 11.5), abs(y - 11.5) * 1.05) / 11.5
            r = (((x - 11.5) ** 2 + (y - 11.5) ** 2) ** 0.5) / 12.0
            t = max(0.0, 1.0 - min(d, r * 1.1))
            band = 0.0 if t < 0.25 else 0.35 if t < 0.5 else 0.65 if t < 0.75 else 1.0
            a = strength * band
            c = tuple(int(base[i] + (glow[i] - base[i]) * a) for i in range(3)) + (255,)
            if strength > 0.0 and (x * 7 + y * 13) % 29 == 0 and band > 0.3:
                c = tuple(min(255, int(v + 18)) for v in c[:3]) + (255,)
            img.putpixel((x, y), c)
    frame(img, 3, metal)
    # The well's shadow under the lip, in the slot's own darkest tone.
    shadow = tuple(int(v * 0.35) for v in base[:3]) + (255,)
    for x in range(3, w - 3):
        img.putpixel((x, 3), shadow)
    for y in range(3, h - 3):
        img.putpixel((3, y), shadow)
    if strength >= 0.3:
        # Finer things: a lit rim of their colour inside the well, brightest
        # on the far edges where the glow catches it.
        lit = tuple(min(255, int(base[i] + (glow[i] - base[i]) * 0.8)) for i in range(3)) + (255,)
        for k in range(5, w - 4):
            img.putpixel((k, h - 4), lit)
            img.putpixel((w - 4, k), lit)
    if index >= 4:
        # A set stone at the top of the frame.
        cx = w // 2 - 2
        for y in range(0, 3):
            for x in range(4):
                edge = x in (0, 3) or y == 0
                img.putpixel((cx + x, y), metal["out"] if edge and y == 0 else (glow if not edge else metal["dark"]))
        img.putpixel((cx + 1, 1), C("ffffff"))
    if corners == "pips":
        for (x, y) in ((1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2)):
            img.putpixel((x, y), metal["hi"])
    elif corners == "gems":
        for (cx, cy) in ((0, 0), (w - 4, 0), (0, h - 4), (w - 4, h - 4)):
            for y in range(4):
                for x in range(4):
                    edge = x in (0, 3) or y in (0, 3)
                    img.putpixel((cx + x, cy + y), metal["out"] if edge else glow)
            img.putpixel((cx + 1, cy + 1), C("ffffff"))
    elif corners == "filigree":
        for (cx, cy, sx, sy) in ((0, 0, 1, 1), (w - 1, 0, -1, 1), (0, h - 1, 1, -1), (w - 1, h - 1, -1, -1)):
            for k in range(6):
                img.putpixel((cx + k * sx, cy), metal["hi"] if k < 3 else metal["light"])
                img.putpixel((cx, cy + k * sy), metal["hi"] if k < 3 else metal["light"])
            for (dx, dy) in ((1, 1), (2, 1), (1, 2)):
                img.putpixel((cx + dx * sx, cy + dy * sy), glow)
            img.putpixel((cx + 4 * sx, cy + 1 * sy), metal["mid"])
            img.putpixel((cx + 1 * sx, cy + 4 * sy), metal["mid"])
        for k in range(8, w - 8, 3):
            if not w // 2 - 3 <= k <= w // 2 + 2:
                img.putpixel((k, 1), metal["hi"])
            img.putpixel((k, h - 2), metal["mid"])
    save(img, "slot_r%d" % index)


def cursor():
    """The pointer: an arrowhead in the style's trim metal, outlined, lit
    along its left edge (art 11x16, hotspot at its tip)."""
    rows = [
        "O..........",
        "OO.........",
        "OhO........",
        "OhLO.......",
        "OhLLO......",
        "OhLLMO.....",
        "OhLLMMO....",
        "OhLLMMMO...",
        "OhLLMMMDO..",
        "OhLLMMMDDO.",
        "OhLLMOOOOOO",
        "OhLOLMO....",
        "OhO.OLMO...",
        "OO..OLMO...",
        "O....OLMO..",
        ".....OOO...",
    ]
    keys = {"O": ui_own.G_OUT, "h": ui_own.G_SHINE, "L": ui_own.G_HI, "M": ui_own.G_LIGHT, "D": ui_own.G_MID}
    img = Image.new("RGBA", (11, 16))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in keys:
                img.putpixel((x, y), keys[ch])
    save(img, "cursor")


def grabber(name, metal):
    # The handle of a slider: a tall stud, big enough to catch.
    w, h = 8, 12
    img = Image.new("RGBA", (w, h))
    for x in range(w):
        for y in range(h):
            edge = min(x, y, w - 1 - x, h - 1 - y)
            c = metal["out"] if edge == 0 else (metal["hi"] if (x == 1 or y == 1) else metal["mid"] if edge == 1 else metal["light"])
            img.putpixel((x, y), c)
    for y in range(4, 8):
        img.putpixel((3, y), metal["dark"])
        img.putpixel((4, y), metal["hi"])
    for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        img.putpixel(p, C("000000", 0))
    save(img, name)


def lock_icon():
    # A small padlock for locked things.
    w = h = 12
    img = Image.new("RGBA", (w, h))
    body, lit, dark = C("8a90a4"), C("c0c6d8"), C("3a4052")
    for x in range(2, 10):
        for y in range(5, 11):
            img.putpixel((x, y), dark if x in (2, 9) or y in (5, 10) else body)
    for x in range(3, 9):
        img.putpixel((x, 6), lit)
    for x, y in ((4, 4), (4, 3), (4, 2), (5, 1), (6, 1), (7, 2), (7, 3), (7, 4)):
        img.putpixel((x, y), body)
    for x, y in ((3, 4), (3, 3), (3, 2), (4, 1), (5, 0), (6, 0), (7, 1), (8, 2), (8, 3), (8, 4)):
        img.putpixel((x, y), dark)
    img.putpixel((5, 7), C("0a0d15"))
    img.putpixel((6, 7), C("0a0d15"))
    img.putpixel((5, 8), C("0a0d15"))
    img.putpixel((6, 8), C("0a0d15"))
    save(img, "lock")


def tick_icon():
    # A green tick in a ring, for done and owned things.
    w = h = 12
    img = Image.new("RGBA", (w, h))
    for x, y in ((2, 6), (3, 7), (4, 8), (5, 7), (6, 6), (7, 5), (8, 4), (9, 3)):
        img.putpixel((x, y), C("a8f080"))
        img.putpixel((x, y + 1), C("5fb040"))
        if y + 2 < h:
            img.putpixel((x, y + 2), C("1a2a14"))
    save(img, "tick")


def wheel():
    """The menu wheel: eight wedges in a bronze ring round a dark hub, with
    a round socket in each wedge for its icon. Drawn once whole, then once
    more per wedge lit gold for when it is pointed at."""
    size = 280
    c = size / 2.0
    # A slim rim: the wedges and the one that is lit carry the weight.
    outer, rim, inner, hub = 134, 129, 52, 48
    sockets = 88
    r = random.Random(5)
    noise = [[r.random() for _ in range(size)] for _ in range(size)]

    def wedge_of(dx, dy):
        a = (math.atan2(dy, dx) + math.pi / 2.0) % (2 * math.pi)
        return int((a + math.pi / 8.0) % (2 * math.pi) / (math.pi / 4.0)) % 8, a

    def draw(lit_index):
        img = Image.new("RGBA", (size, size))
        for y in range(size):
            for x in range(size):
                dx, dy = x + 0.5 - c, y + 0.5 - c
                d = math.hypot(dx, dy)
                if d > outer + 1:
                    continue
                index, a = wedge_of(dx, dy)
                n = noise[y][x]
                lit = (dx + dy) < 0
                if lit_index is not None and index != lit_index:
                    continue
                if d > rim:
                    # The rim: bronze, lit on the top-left.
                    band = d - rim
                    if band > outer - rim - 1:
                        col = BRONZE["out"]
                    elif band < 1:
                        col = BRONZE["out"]
                    else:
                        col = BRONZE["mid"] if lit else BRONZE["dark"]
                    if lit_index is not None:
                        col = GOLD["hi"] if band > 1 and band < outer - rim - 1 else GOLD["mid"]
                elif d > inner:
                    # Wedge bodies, split by bronze spokes.
                    spoke = abs(((a + math.pi / 8.0) % (math.pi / 4.0)) - 0) * d
                    spoke2 = abs((math.pi / 4.0) - ((a + math.pi / 8.0) % (math.pi / 4.0))) * d
                    if min(spoke, spoke2) < 1.6:
                        col = BRONZE["out"]
                    elif min(spoke, spoke2) < 2.8:
                        col = BRONZE["mid"]
                    else:
                        if lit_index is None:
                            base = C("161c2e")
                            if d > rim - 6:
                                base = C("1c2338")
                        else:
                            base = C("4e3c1c")
                            if d > rim - 6:
                                base = C("7a5c26")
                        col = base
                        if d < inner + 3:
                            col = C("0a0d16")
                elif lit_index is None:
                    if d > hub:
                        col = BRONZE["light"] if lit else BRONZE["mid"]
                        if d > inner - 1 or d < hub + 1:
                            col = BRONZE["out"]
                    else:
                        col = C("0c101a") if n > 0.08 else C("10151f")
                        if d > hub - 3:
                            col = C("0a0604")
                else:
                    continue
                img.putpixel((x, y), col)
        # A socket for each icon.
        for index in range(8):
            if lit_index is not None and index != lit_index:
                continue
            a = -math.pi / 2.0 + index * math.pi / 4.0
            sx, sy = c + math.cos(a) * sockets, c + math.sin(a) * sockets - 6
            for y in range(int(sy - 22), int(sy + 23)):
                for x in range(int(sx - 22), int(sx + 23)):
                    d = math.hypot(x + 0.5 - sx, y + 0.5 - sy)
                    if d < 21:
                        lit = (x - sx + y - sy) < 0
                        if d > 19.5:
                            col = BRONZE["out"]
                        elif d > 17.5:
                            if lit_index is None:
                                col = BRONZE["light"] if lit else BRONZE["dark"]
                            else:
                                col = GOLD["hi"] if lit else GOLD["mid"]
                        elif d > 16.5:
                            col = C("0a0604")
                        else:
                            col = C("0a0e18") if lit_index is None else C("2a2210")
                        img.putpixel((x, y), col)
        return img

    img = draw(None)
    img.resize((size * SCALE, size * SCALE), Image.NEAREST).save(os.path.join(ROOT, "wheel.png"))
    sheet = Image.new("RGBA", (size * 8, size))
    for index in range(8):
        sheet.paste(draw(index), (index * size, 0))
    sheet.resize((size * 8 * SCALE, size * SCALE), Image.NEAREST).save(os.path.join(ROOT, "wheel_lit.png"))


def main():
    """The kit (frames, buttons, tabs, slots, window dressing) is drawn by
    ui_own.py in the game's one style; this draws the rest: rarity slots,
    the cursor, the lock and tick, the grabbers and the menu wheel."""
    os.makedirs(ROOT, exist_ok=True)
    for index in range(len(RARITY_SLOTS)):
        rarity_slot(index)
    grabber("grabber", BRONZE)
    grabber("grabber_hover", GOLD)
    lock_icon()
    tick_icon()
    cursor()
    wheel()
    ui_own.draw_kit()


if __name__ == "__main__":
    main()

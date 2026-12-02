"""Hall Through Heart's palette: the one place art tools take colours from.

See docs/STYLE_GUIDE.md. Every ramp has five tones, darkest first:

    0 deep     crevices, the underside, contact with the ground
    1 shade    the side turned from the light
    2 base     the material's own colour
    3 light    planes facing the light
    4 shine    the lit edge, a glint (a few pixels at most)

Ramps are hue-shifted: shade and deep lean cool (toward blue/violet), light
and shine lean warm (toward yellow), so shadows never go grey-muddy.

INK is the only outline colour for anything with an outline (see the
guide's outline rules). SEMANTIC colours carry gameplay meaning and must
not be reused for decoration.

Run this file to redraw docs/style/palette.png.
"""
import os

INK = "0c0a10"

RAMPS = {
    # Plants
    "foliage":      ["3e6a30", "5a923e", "7cb44c", "a2d260", "d2ee8c"],   # summer broadleaf (the season shader's ramp)
    "foliage_dark": ["1e3a2e", "2e5640", "44725a", "64927a", "94b8a0"],   # conifers, Gloomwood
    "bark":         ["2a1e18", "443024", "5e4232", "7a5a42", "967458"],
    "birch":        ["3a3634", "8a8680", "c8c4b8", "e4e0d4", "f6f4ec"],
    # Building materials
    "wood":         ["3a2416", "5a3a24", "7a5236", "9a6e4a", "bc9468"],   # planks, furniture, timber
    "stone":        ["3a3640", "5a5662", "7e7a84", "a4a0a8", "cac6c8"],   # walls, statues, paving
    "slate":        ["2a2e3a", "3a3e4a", "565a68", "767a88", "9ca0ae"],   # dark roofs, dwarf stone
    "clay":         ["5a2418", "8a3a22", "b45a32", "d27e4a", "eaa66c"],   # roof tiles, brick
    "thatch":       ["5a4420", "7e6230", "a68642", "c8a85a", "e4cc84"],
    # Bodies
    "skin":         ["5e3c30", "9c7460", "c99c7c", "e8c4a0", "f8e0c4"],
    "bone":         ["52483a", "7a6c56", "a8987e", "d4c6ae", "f0e6d4"],
    "leather":      ["261812", "38241c", "4e3428", "6a4a3a", "8e6a52"],
    # Cloth (people and banners; clothes layers are drawn in grey and tinted in game)
    "cloth_red":    ["3e0e14", "6a1c24", "9a2c34", "c8444a", "e8746a"],
    "cloth_blue":   ["162038", "223660", "33508a", "4a6ab0", "7a98d0"],
    # Metals and glass
    "iron":         ["1e2028", "3a3e4a", "5c6270", "8a909c", "c4c8d0"],
    "gold":         ["4a2e10", "8a5a1c", "c8902e", "f2c14e", "fff0a0"],
    "glass":        ["1a3a6a", "2a5a9a", "4a9ad8", "9adcf4", "e8f8ff"],
    # Elements and magic
    "snow":         ["6a7e98", "9ab0c8", "c4d4e4", "e6ecf2", "ffffff"],
    "water":        ["0e1320", "141b2b", "23364a", "35506a", "5a7f9a"],
    "fire":         ["6a1a0c", "b8401a", "f08a2e", "ffc860", "fff4c0"],
    "void":         ["0e0a18", "2a2040", "4e3a7a", "9a6cf0", "d8c4ff"],
    "heart":        ["3a0a12", "7a1424", "b4283c", "e2505e", "ff9aa4"],   # the Heart: the game's own crimson
}

# Colours with a meaning in play. Decoration never borrows them.
SEMANTIC = {
    "rarity_common": "c8c4b8", "rarity_uncommon": "5fd068", "rarity_rare": "4f9dff",
    "rarity_epic": "b565f0", "rarity_legendary": "ff9a2e", "rarity_mythic": "ff4d6d",
    "text": "ece6d8", "text_dim": "b0a690", "heading": "e8c878", "gold": "f2c14e",
    "good": "8fd66a", "bad": "e0555a", "info": "6fb6ff",
}

# Each biome's hue family: the ground's base, and the local hue its trees
# and props pick up (docs/STYLE_GUIDE.md, Biomes).
BIOMES = {
    "Withered Fields": ("4a4d32", "olive and straw"),
    "Gloomwood":       ("26382c", "forest green, blue-green hollows"),
    "Rotmire":         ("2e3528", "moss and black water"),
    "Mudflats":        ("3d342c", "wet umber"),
    "Ashen Waste":     ("4b4a4e", "warm ash grey, ember orange"),
    "Cinderlands":     ("3a2a28", "burnt brown, glowing orange"),
    "Mountains":       ("5a5560", "violet-grey stone, lichen yellow-green"),
    "High Peaks":      ("7c7986", "cold grey, snow white"),
    "Frostfields":     ("c8d0d8", "snow white, ice blue shadow"),
    "Frostpine":       ("3d5a58", "teal pine, rust needles"),
    "Pale Flats":      ("c4beb0", "salt white, cream"),
    "Thornheath":      ("4a4030", "brown heath, berry red"),
    "Crimson Moor":    ("4a2830", "heather magenta, peat"),
    "Sporewood":       ("3a2c4a", "plum, lilac accent"),
    "Tar Mire":        ("1c1a1e", "black pitch, oily sheen"),
    "Bone Desert":     ("8a7650", "sand ochre, bleached bone"),
    "Voidscar":        ("1a1428", "black violet, void glow"),
}


def rgb(hex_colour):
    h = hex_colour.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ramp(name):
    """A ramp as five (r, g, b, 255) tuples, darkest first."""
    return [rgb(c) + (255,) for c in RAMPS[name]]


def all_colours():
    out = {rgb(INK)}
    for tones in RAMPS.values():
        out.update(rgb(c) for c in tones)
    return out


def draw_swatches(path):
    from PIL import Image, ImageDraw
    rows = list(RAMPS.items())
    sw, pad, label = 28, 6, 120
    img = Image.new("RGB", (label + 5 * sw + pad * 2, (len(rows) + 3) * (sw + 4) + pad * 2), rgb("1a1820"))
    d = ImageDraw.Draw(img)
    y = pad
    d.text((pad, y + 8), "ink", fill=(230, 230, 230))
    d.rectangle((label, y, label + sw - 1, y + sw - 1), fill=rgb(INK), outline=(90, 90, 90))
    y += sw + 4
    for name, tones in rows:
        d.text((pad, y + 8), name, fill=(230, 230, 230))
        for k, c in enumerate(tones):
            d.rectangle((label + k * sw, y, label + (k + 1) * sw - 1, y + sw - 1), fill=rgb(c))
        y += sw + 4
    d.text((pad, y + 8), "semantic", fill=(230, 230, 230))
    for k, c in enumerate(list(SEMANTIC.values())[:6]):
        d.rectangle((label + k * 16, y, label + (k + 1) * 16 - 1, y + sw - 1), fill=rgb(c))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)


if __name__ == "__main__":
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    draw_swatches(os.path.join(root, "docs", "style", "palette.png"))
    print("palette:", len(RAMPS), "ramps,", len(all_colours()), "colours")

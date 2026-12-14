"""Hall Through Heart's palette: the one place art tools take colours from.

See docs/STYLE_GUIDE.md (the cute restyle of December 2026; the user's
references are in docs/style/references/). Every ramp has five tones,
darkest first:

    0 deep     crevices, the underside, contact with the ground
    1 shade    the side turned from the light
    2 base     the material's own colour
    3 light    planes facing the light
    4 shine    a glint or a glossy highlight (a few pixels at most)

Small things use three tones of a ramp (shade, base, light); big things
may add deep and shine. Ramps are hue-shifted: shade and deep lean cool
(toward teal, blue or plum), light and shine lean warm (toward yellow), so
shadows never go grey-muddy.

OUTLINE is the one outline colour of characters, creatures, items and
pickups. World art (ground, trees, houses, props) is edged in the deep
tone of its own ramp instead. INK is the near-black for materials that are
themselves near-black (tar, void, an open mouth). SEMANTIC colours carry
gameplay meaning and must not be reused for decoration.

Run this file to redraw docs/style/palette.png.
"""
import os

OUTLINE = "2a2140"      # deep plum-navy: the character and item outline
INK = "0c0a10"          # near-black materials only

RAMPS = {
    # Ground and plants: bright, soft, mint to teal (references 01, 11)
    "meadow":       ["3e7e5a", "529a64", "6cb472", "8fcc80", "bde4a0"],   # grass ground, tufts
    "foliage":      ["2e6a4a", "3f8f5a", "5cb86a", "8fd879", "c9f09a"],   # broadleaf crowns, bushes
    "foliage_dark": ["173d4a", "1f5c5e", "2f7e70", "4fa384", "86c99a"],   # tiered pines, Gloomwood
    "blossom":      ["8a6aa8", "b48cc8", "d8b0e0", "f0d2ee", "fff0fa"],   # pastel crowns (reference 03)
    "petal":        ["a84a6a", "d0728e", "f0a0b4", "fac6d2", "fff0f4"],   # flowers, pink patches
    "moss":         ["4e6a2a", "6e8a34", "92aa44", "b8c85e", "dde488"],   # moss on logs and stones
    "bark":         ["3e2230", "63323a", "8c4a3e", "b46e4e", "d6966a"],   # warm red-brown trunks
    "birch":        ["6a6478", "a8a2b4", "d4cede", "ece8f2", "fbf9ff"],
    # Building materials
    "wood":         ["4a2a26", "74443a", "9c6646", "c48a58", "e4b47c"],   # planks, furniture, timber
    "stone":        ["4a4660", "6e6a88", "9893ae", "c0bcd0", "e4e2ee"],   # soft lilac-grey walls, rocks
    "slate":        ["2a2c48", "3e4264", "585e86", "7a82a8", "a4acca"],   # dark roofs
    "clay":         ["6a2a2e", "a3443a", "d06a48", "ec9462", "fcc08a"],   # roof tiles, brick, pots
    "thatch":       ["7a5a2a", "a8823a", "d0aa4c", "ecce6e", "fbe8a0"],
    "path":         ["8a6a4a", "a8885e", "c8a674", "e0c490", "f4e0b0"],   # dirt paths, sand
    # Bodies: people and friendly animals
    "skin":         ["7a4a4a", "b87866", "e6a88a", "f8cfae", "fff0de"],
    "blush":        ["c45a6a", "e07a84", "f4a0a4", "fcc4c4", "ffe4e4"],   # cheeks, noses, inner ears
    "bone":         ["6a5e66", "988c8e", "c8bcb4", "e8e0d4", "fbf7ee"],
    "fur_white":    ["8a86a8", "b8b6d0", "dcdcec", "f2f2fa", "ffffff"],
    "fur_orange":   ["9a4a3a", "cc6e48", "ec965e", "f8bc82", "ffe0b0"],
    "leather":      ["3e2428", "5e3632", "82503e", "a87050", "c89470"],
    # Monsters: deeper and more saturated than the world, so danger reads
    "hide_sick":    ["1a2a24", "2c4a34", "4a6e3e", "72944a", "a4bc66"],   # goblins, rot beasts
    "hide_rot":     ["2a1a2e", "48283e", "6e3a4c", "9a5458", "c47e6a"],   # flesh, ghouls
    "hide_shadow":  ["14142a", "24223e", "383656", "54527a", "7e7ca6"],   # wolves, wraiths
    "menace":       ["5a0a14", "9a1420", "d8282e", "ff5a3a", "ffd060"],   # monster eyes, maws, warnings
    # Cloth (people and banners; clothes layers are drawn in grey and tinted in game)
    "cloth_red":    ["5a1a32", "942c44", "c8484e", "ec7466", "ffa890"],
    "cloth_blue":   ["202a5a", "2e4488", "4266b8", "6a92dc", "a2c4f4"],
    # Metals and glass
    "iron":         ["2e3046", "4a5068", "70788e", "9ea6b8", "d4dae4"],
    "gold":         ["6a3a1e", "a8642a", "e09a38", "f8cc56", "fff2a8"],
    "glass":        ["1e4a7a", "2e76b0", "4ea8e0", "94dcf6", "e6faff"],
    # Elements and magic
    "snow":         ["7a86b4", "a4b0d8", "c8d4ee", "e6eefa", "ffffff"],
    "water":        ["1e3e6a", "2a6698", "3c92c4", "6cc0e2", "b0e8f6"],
    "fire":         ["7a1e1e", "c8462a", "f2862e", "ffc85a", "fff4c0"],
    "void":         ["1e1430", "3e2a60", "644a9a", "9a76e0", "d6c4ff"],
    "heart":        ["4a0e22", "8a1a34", "c4304a", "ec5e6a", "ffa4ac"],   # the Heart: the game's own crimson
    "firefly":      ["4a8a5a", "7cc070", "b8ec7a", "e4ffa8", "ffffe8"],   # glows, wisps (reference 01)
}

# Colours with a meaning in play. Decoration never borrows them.
SEMANTIC = {
    "rarity_common": "c8c4b8", "rarity_uncommon": "5fd068", "rarity_rare": "4f9dff",
    "rarity_epic": "b565f0", "rarity_legendary": "ff9a2e", "rarity_mythic": "ff4d6d",
    "text": "ece6d8", "text_dim": "b0a690", "heading": "e8c878", "gold": "f2c14e",
    "good": "8fd66a", "bad": "e0555a", "info": "6fb6ff",
}

# Each biome's hue family: the ground's base, and the local hue its trees
# and props pick up (docs/STYLE_GUIDE.md, Biomes). Brighter than before the
# restyle; the dark biomes stay darker than the rest but are never black.
BIOMES = {
    "Withered Fields": ("a8b06a", "warm olive and straw"),
    "Gloomwood":       ("3f8a72", "teal forest, mint clearings"),
    "Rotmire":         ("5a7a5a", "moss and murky green water"),
    "Mudflats":        ("8a6e58", "wet umber, puddles"),
    "Ashen Waste":     ("8a8490", "warm ash grey, ember orange"),
    "Cinderlands":     ("7a5048", "burnt brown, glowing orange"),
    "Mountains":       ("8a84a0", "lilac-grey stone, lichen yellow-green"),
    "High Peaks":      ("b0b2c8", "cool grey, snow white"),
    "Frostfields":     ("dce6f2", "snow white, ice-blue shadow"),
    "Frostpine":       ("4e8a86", "teal pine, rust needles"),
    "Pale Flats":      ("ece2cc", "salt white, cream"),
    "Thornheath":      ("9a7a5a", "brown heath, berry red"),
    "Crimson Moor":    ("a05a74", "heather pink, peat"),
    "Sporewood":       ("8a6aa8", "plum and lilac, pastel caps"),
    "Tar Mire":        ("3a3248", "black pitch, oily sheen"),
    "Bone Desert":     ("dcc08a", "sand ochre, bleached bone"),
    "Voidscar":        ("3a2a5a", "black violet, void glow"),
}


def rgb(hex_colour):
    h = hex_colour.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ramp(name):
    """A ramp as five (r, g, b, 255) tuples, darkest first."""
    return [rgb(c) + (255,) for c in RAMPS[name]]


def all_colours():
    out = {rgb(INK), rgb(OUTLINE)}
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
    d.text((pad, y + 8), "outline / ink", fill=(230, 230, 230))
    d.rectangle((label, y, label + sw - 1, y + sw - 1), fill=rgb(OUTLINE), outline=(90, 90, 90))
    d.rectangle((label + sw, y, label + 2 * sw - 1, y + sw - 1), fill=rgb(INK), outline=(90, 90, 90))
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

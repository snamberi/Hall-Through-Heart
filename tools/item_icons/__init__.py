"""Every item icon drawn by its own routine, one function per item, grouped
in modules by kind (weapons.py, armour.py, ...). Shared code is only the
kit in icon_kit.py: palette ramps, shape rasterising, lighting and the
outline. Nothing here draws two items with one function.

    @item("sword")
    def sword(): ...  returns an icon_kit.Icon

tools/generate_item_icons.py takes these in place of its older builders.
Preview one module, 32 and 16 side by side:
    python3 tools/item_icons/__init__.py --preview OUT.png weapons
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

MODULES = ["weapons", "tools", "armour", "gems", "materials", "drops", "food_raw", "food_cooked", "drinks", "plants", "furniture", "blocks", "relics", "gear", "small16"]
DRAWN = {}
GROUPS = {}
# Hand-drawn 16x16 versions, for items whose picture loses what makes it
# itself when the 32 is halved (thin lines, fine patterns). Every other
# item's 16 is made from its 32 by tools/icon_small.py.
SMALL = {}
_current = None


def item(item_id):
    def wrap(fn):
        DRAWN[item_id] = fn
        GROUPS.setdefault(_current, []).append(item_id)
        return fn
    return wrap


def small(item_id):
    def wrap(fn):
        SMALL[item_id] = fn
        return fn
    return wrap


def small_image(item_id, big):
    import icon_small
    return SMALL[item_id]().image() if item_id in SMALL else icon_small.reduce(big)


def load():
    global _current
    for name in MODULES:
        _current = name
        importlib.import_module(name)
    _current = None
    return DRAWN


def preview(path, names):
    from PIL import Image, ImageDraw
    import icon_small
    load()
    ids = [i for n in names for i in GROUPS.get(n, [])] if names else list(DRAWN)
    cols = 5 if "gems" in names else 6
    cw, ch = 32 * 4 + 16 * 4 + 24, 32 * 4 + 18
    rows = (len(ids) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw, rows * ch), (92, 110, 84))
    d = ImageDraw.Draw(sheet)
    for n, item_id in enumerate(ids):
        big = DRAWN[item_id]().image()
        small = small_image(item_id, big)
        x, y = (n % cols) * cw + 4, (n // cols) * ch + 2
        sheet.paste(big.resize((128, 128), Image.NEAREST), (x, y), big.resize((128, 128), Image.NEAREST))
        s4 = small.resize((64, 64), Image.NEAREST)
        sheet.paste(s4, (x + 136, y + 32), s4)
        s1 = small
        sheet.paste(s1, (x + 136 + 24, y + 104), s1)
        d.text((x, y + 128), item_id, fill=(240, 240, 230))
    sheet.save(path)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        import item_icons
        item_icons.preview(sys.argv[2], sys.argv[3:])

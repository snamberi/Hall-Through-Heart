#!/usr/bin/env python3
"""Draws every item's own 32x32 icon into assets/icons/items32.png (and the
16x16 versions into items16.png) and writes scripts/items/item_icons.gd
(item id -> its place in the sheet).

Every item is drawn by its own routine in tools/item_icons/ (one function
per item, grouped in modules by kind). Shared code is only the kit in
icon_kit.py: palette ramps, shapes, lighting and the outline.

Run from the project folder:  python3 tools/generate_item_icons.py
Look a group over at 32 and 16:
    python3 tools/item_icons/__init__.py --preview OUT.png weapons
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from icon_kit import SIZE  # noqa: E402
from PIL import Image  # noqa: E402
import item_icons  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
COLUMNS = 16
ITEMS = item_icons.load()


def build_sheet(ids):
    rows = (len(ids) + COLUMNS - 1) // COLUMNS
    sheet = Image.new("RGBA", (COLUMNS * SIZE, rows * SIZE), (0, 0, 0, 0))
    for index, item_id in enumerate(ids):
        sheet.paste(ITEMS[item_id]().image(), ((index % COLUMNS) * SIZE, (index // COLUMNS) * SIZE))
    return sheet


GD_HEAD = '''class_name ItemIcons
extends RefCounted
## Every item's own 32x32 picture, drawn pixel by pixel by
## tools/generate_item_icons.py into one sheet. INDEX gives an item's place.
## (Generated: change the tool, not this file.)

const SIZE := 32
const COLUMNS := 16
const SHEET := "res://assets/icons/items32.png"
## The same pictures at 16 (tools/icon_small.py), for an item shown at the
## world's own pixel size: lying on the ground, held, in a small slot.
const SMALL_SHEET := "res://assets/icons/items16.png"

static var _sheet: Texture2D
static var _small_sheet: Texture2D
static var _cache := {}
static var _small_cache := {}

'''

GD_TAIL = '''

static func has(id: String) -> bool:
	return INDEX.has(id)


## The biggest square that fits in `rect`, centred, at which the pictures
## stay crisp: 16, 32, 64 or 96 pixels (a whole number of screen pixels for
## each of theirs, or exactly half).
static func snap(rect: Rect2) -> Rect2:
	var side := minf(rect.size.x, rect.size.y)
	var fit := 96.0 if side >= 96.0 else 64.0 if side >= 64.0 else 32.0 if side >= 32.0 else 16.0
	return Rect2((rect.position + (rect.size - Vector2(fit, fit)) / 2.0).round(), Vector2(fit, fit))


## A side for a picture shown in a box about `wanted` pixels across.
static func crisp_side(wanted: float) -> float:
	return 96.0 if wanted >= 90.0 else 64.0 if wanted >= 56.0 else 32.0 if wanted >= 28.0 else 16.0


## The picture at 16 pixels, or null for an item without one.
static func small(id: String) -> Texture2D:
	if not INDEX.has(id):
		return null
	if _small_cache.has(id):
		return _small_cache[id]
	if _small_sheet == null:
		_small_sheet = load(SMALL_SHEET)
	var index: int = INDEX[id]
	var atlas := AtlasTexture.new()
	atlas.atlas = _small_sheet
	@warning_ignore("integer_division")
	atlas.region = Rect2((index % COLUMNS) * SIZE / 2, (index / COLUMNS) * SIZE / 2, SIZE / 2, SIZE / 2)
	_small_cache[id] = atlas
	return atlas


## The picture to draw in a square `side` pixels across: the 16-pixel one
## when it is shown at 16 or less, so no pixel is ever dropped.
static func sized(id: String, side: float) -> Texture2D:
	return small(id) if side <= 16.0 else texture(id)


static func texture(id: String) -> Texture2D:
	if not INDEX.has(id):
		return null
	if _cache.has(id):
		return _cache[id]
	if _sheet == null:
		_sheet = load(SHEET)
	var index: int = INDEX[id]
	var atlas := AtlasTexture.new()
	atlas.atlas = _sheet
	@warning_ignore("integer_division")
	atlas.region = Rect2((index % COLUMNS) * SIZE, (index / COLUMNS) * SIZE, SIZE, SIZE)
	_cache[id] = atlas
	return atlas
'''


def main():
    ids = sorted(ITEMS)
    order_file = os.path.join(ROOT, "tools", "item_icon_order.txt")
    # Keep every item in the place it had: new items go on the end.
    if os.path.exists(order_file):
        old = [line.strip() for line in open(order_file) if line.strip()]
        ids = [i for i in old if i in ITEMS] + [i for i in ids if i not in old]
    with open(order_file, "w") as f:
        f.write("\n".join(ids) + "\n")
    out = os.path.join(ROOT, "assets", "icons", "items32.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    big = build_sheet(ids)
    big.save(out)
    # The same pictures at 16, for the world's own pixel size: hand-drawn
    # where an item has its own, else halved from its 32.
    half = SIZE // 2
    small = Image.new("RGBA", (big.width // 2, big.height // 2), (0, 0, 0, 0))
    for index, item_id in enumerate(ids):
        x, y = (index % COLUMNS) * SIZE, (index // COLUMNS) * SIZE
        small.paste(item_icons.small_image(item_id, big.crop((x, y, x + SIZE, y + SIZE))), (x // 2, y // 2))
    small.save(os.path.join(ROOT, "assets", "icons", "items16.png"))
    lines = ["const INDEX := {"]
    for i, item_id in enumerate(ids):
        lines.append('\t"%s": %d,' % (item_id, i))
    lines.append("}")
    with open(os.path.join(ROOT, "scripts", "items", "item_icons.gd"), "w") as f:
        f.write(GD_HEAD + "\n".join(lines) + GD_TAIL)
    print("%d item icons -> %s" % (len(ids), out))


if __name__ == "__main__":
    main()

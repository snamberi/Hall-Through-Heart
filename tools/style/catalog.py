"""Builds the texture catalog: every picture in the game, named, numbered,
with a thumbnail packed into atlas sheets and a JSON list (textures.json)
for the catalog page. Usage: python3 tools/style/catalog.py REPO_ROOT OUT_DIR
(see .claude/skills/hth-texture-catalog/SKILL.md)."""
import glob, json, os, re, sys
from PIL import Image

ROOT = sys.argv[1]
OUT = sys.argv[2]
os.chdir(ROOT)
CELL = 96
COLS = 16
entries = []


def nice(s):
    return s.replace("_", " ").strip().capitalize()


def parse_names(path, key_re=r'^\s*"([a-z0-9_]+)": \{\s*\n?\s*"name": "([^"]+)"'):
    return {k: n for k, n in re.findall(key_re, open(path).read(), re.M)}


def enum(path, name):
    m = re.search(r'enum %s \{(.*?)\}' % name, open(path).read(), re.S)
    return [x.strip() for x in m.group(1).replace("\n", " ").split(",") if x.strip()]


def add(cat, group, name, img, file, where=""):
    entries.append({"cat": cat, "group": group, "name": name, "img": img, "file": file, "where": where})


def frame(path, x, y, w, h):
    im = Image.open(path).convert("RGBA")
    return im.crop((x, y, min(x + w, im.width), min(y + h, im.height)))


def whole(path):
    return Image.open(path).convert("RGBA")


# --- ground -------------------------------------------------------------
TERRAIN = ['Black Water', 'Shallows', 'Mudflats', 'Ashen Waste', 'Withered Fields', 'Gloomwood', 'Rotmire', 'Mountains',
           'Frostfields', 'Frostpine', 'Pale Flats', 'Thornheath', 'Crimson Moor', 'Sporewood', 'Tar Mire', 'Bone Desert',
           'Cinderlands', 'Voidscar', 'Floorboards', 'Stone Wall', 'Cavern', 'High Peaks', 'Village Road', "Wayfarers' Track", 'Flagstones']
for r, n in enumerate(TERRAIN):
    im = frame("assets/tiles/terrain.png", 0, r * 44, 44 * 4, 44)
    add("Ground and blocks", "Terrain", n, im, "assets/tiles/terrain.png", "row %d" % r)
for r, n in enumerate(["Temple", "Ruin", "Shrine", "Basalt"]):
    add("Ground and blocks", "Structure floors", n + " paving", frame("assets/tiles/floors.png", 0, r * 44, 44 * 4, 44), "assets/tiles/floors.png", "row %d" % r)
for f, n in [("fringes", "Terrain border edges (all terrains)"), ("shores", "Shore edges (all terrains)"), ("cliffs", "Cliff faces")]:
    add("Ground and blocks", "Edges", n, whole("assets/tiles/%s.png" % f), "assets/tiles/%s.png" % f)

# --- trees and plants ---------------------------------------------------
tall = enum("scripts/world/flora.gd", "Tall")
first_grand = tall.index("GREAT_OAK")
for i, n in enumerate(tall):
    if i < first_grand:
        im = frame("assets/sprites/flora_tall.png", i * 64, 0, 64, 96)
        add("Trees and plants", "Trees and bushes", nice(n), im, "assets/sprites/flora_tall.png", "column %d" % i)
    else:
        k = i - first_grand
        im = frame("assets/sprites/flora_grand.png", k * 96, 0, 96, 128)
        add("Trees and plants", "Great trees", nice(n), im, "assets/sprites/flora_grand.png", "column %d" % k)
for i in range(Image.open("assets/sprites/flora_small.png").width // 32):
    add("Trees and plants", "Ground plants, flowers, stones", "Small plant %d" % (i + 1), frame("assets/sprites/flora_small.png", i * 32, 0, 32, 32), "assets/sprites/flora_small.png", "column %d" % i)
add("Trees and plants", "Felling", "Tree felling frames (stumps, falling trees)", whole("assets/sprites/flora_fell.png"), "assets/sprites/flora_fell.png")

# --- creatures ----------------------------------------------------------
enemy_names = parse_names("scripts/enemies/enemy_db.gd")
for path in sorted(glob.glob("assets/sprites/enemies/*.png")):
    key = os.path.basename(path)[:-4]
    im = whole(path)
    f = im.width // 8
    add("Creatures and monsters", "Creatures and monsters", enemy_names.get(key, nice(key)), im.crop((0, 0, f, f)), path, "first frame (whole sheet = all animations)")
for k, n in enumerate(["Rabbit", "Songbird", "Butterfly", "Frog"]):
    add("Creatures and monsters", "Small wildlife", n, frame("assets/sprites/critters.png", k * 8 * 32, 0, 32, 32), "assets/sprites/critters.png", "frames %d-%d" % (k * 8, k * 8 + 7))
for path in sorted(glob.glob("assets/sprites/mounts/*.png")):
    key = os.path.basename(path)[:-4]
    im = whole(path)
    f = im.width // 8
    label = nice(key.replace("_front", "")) + (" (rider overlay: saddle side and rider's leg)" if key.endswith("_front") else "")
    add("Creatures and monsters", "Mounts", label, im.crop((0, 0, f, f)), path, "first frame")

# --- characters ---------------------------------------------------------
add("Characters", "Player", "Player base body", frame("assets/sprites/player_sheet.png", 0, 0, 96, 96), "assets/sprites/player_sheet.png", "first frame")
for f, n in [("npc_merchant", "Merchant"), ("npc_warden", "Warden"), ("husk_sheet", "Husk")]:
    im = whole("assets/sprites/%s.png" % f)
    s = min(im.width // 8, im.height)
    add("Characters", "People", n, im.crop((0, 0, s, s)), "assets/sprites/%s.png" % f, "first frame")
for d, g in [("people", "Body shapes"), ("layers", "Clothes and armour layers"), ("looks", "Hair, faces and looks"), ("weapons", "Held weapons")]:
    for path in sorted(glob.glob("assets/sprites/%s/*.png" % d)):
        im = whole(path)
        s = min(im.width // 8 if im.width >= 8 * 32 else im.width, im.height)
        add("Characters", g, nice(os.path.basename(path)[:-4]), im.crop((0, 0, s, s)), path, "first frame")
add("Characters", "Held weapons", "Held tools (pickaxe, axe...)", whole("assets/sprites/held_tools.png"), "assets/sprites/held_tools.png")

# --- items --------------------------------------------------------------
item_names = parse_names("scripts/items/item_db.gd")
index = re.findall(r'^\t"([a-z0-9_]+)": (\d+),', open("scripts/items/item_icons.gd").read(), re.M)
for key, i in sorted(index, key=lambda kv: item_names.get(kv[0], kv[0])):
    i = int(i)
    add("Items", "Items", item_names.get(key, nice(key)), frame("assets/icons/items32.png", i % 16 * 32, i // 16 * 32, 32, 32), "assets/icons/items32.png", "icon %d (%s)" % (i, key))

# --- decorations, furniture, blocks ----------------------------------------
for i, n in enumerate(enum("scripts/world/prop.gd", "Decor")):
    add("Decorations and furniture", "Decorations and furniture", nice(n), frame("assets/sprites/decor.png", i * 64, 0, 64, 64), "assets/sprites/decor.png", "frame %d" % i)
for i, n in enumerate(enum("scripts/world/prop.gd", "Art")):
    add("Decorations and furniture", "World props", nice(n), frame("assets/sprites/props.png", i * 64, 0, 64, 64), "assets/sprites/props.png", "frame %d" % i)
for i in range(5):
    add("Decorations and furniture", "Gathering spots", "Gathering node %d" % (i + 1), frame("assets/sprites/nodes.png", i * 64, 0, 64, 64), "assets/sprites/nodes.png", "frame %d" % i)
for i, n in enumerate(["Weathered chest", "Iron-bound chest", "Gilded chest", "Voidbound chest", "Chest open 1", "Chest open 2", "Chest open 3", "Chest open 4"]):
    add("Decorations and furniture", "Chests", n, frame("assets/sprites/chests.png", i * 64, 0, 64, 64), "assets/sprites/chests.png", "frame %d" % i)
for f, n in [("banners", "Clan banners"), ("fire_props", "Fires (campfire, torches, braziers)"), ("decor_lit", "Decorations, lit at night"),
             ("decor_turned", "Fences and benches turned"), ("marks", "Ground marks"), ("tent_exit", "Tent exit")]:
    add("Decorations and furniture", "Sheets", n, whole("assets/sprites/%s.png" % f), "assets/sprites/%s.png" % f)

# --- buildings ----------------------------------------------------------
for r, people in enumerate(["Human", "Elf", "Dwarf"]):
    for c in range(15):
        add("Buildings", people + " houses", "%s house %d" % (people, c + 1), frame("assets/sprites/houses.png", c * 256, r * 256, 256, 256), "assets/sprites/houses.png", "row %d, column %d" % (r, c))
for c, n in enumerate(["Cone tent", "Ridge tent", "Lean-to", "Yurt", "Chief's tent"]):
    add("Buildings", "Goblin tents", n, frame("assets/sprites/houses.png", c * 256, 3 * 256, 256, 256), "assets/sprites/houses.png", "row 3, column %d" % c)
for n, i in [("Market stall", 0), ("Smithy", 1), ("Pavilion", 2), ("Watchtower", 3), ("Mausoleum", 4), ("Crypt", 5), ("Shrine", 6), ("Barn", 7)]:
    add("Buildings", "Structures", n, frame("assets/sprites/structures.png", i * 256, 0, 256, 256), "assets/sprites/structures.png", "frame %d" % i)
for f, n in [("castle", "Castle"), ("manor", "Saint Lull's House"), ("ruins", "Ruins"), ("caravan", "Caravan"), ("heartroot", "Heartroot")]:
    add("Buildings", "Landmarks", n, whole("assets/sprites/%s.png" % f), "assets/sprites/%s.png" % f)

# --- effects ------------------------------------------------------------
for path in sorted(glob.glob("assets/effects/*.png")):
    add("Effects", "Effects", nice(os.path.basename(path)[:-4]), whole(path), path, "whole sheet")
for i in range(Image.open("assets/icons/effects.png").width // 24):
    add("Effects", "Status icons", "Status icon %d" % (i + 1), frame("assets/icons/effects.png", i * 24, 0, 24, 24), "assets/icons/effects.png", "icon %d" % i)

# --- interface ----------------------------------------------------------
ab = open("scripts/abilities/ability_db.gd").read()
m = re.search(r'const BASE_ABILITIES := \{(.*?)\n\}', ab, re.S)
base_keys = re.findall(r'^\t"([a-z0-9_]+)": \{', m.group(1), re.M) if m else []
ab_names = dict(re.findall(r'^\t"([a-z0-9_]+)": \{\s*\n?\s*"name": "([^"]+)"', ab, re.M))
for i, k in enumerate(base_keys):
    if i >= (192 // 24) * (288 // 24):
        break
    add("Interface", "Ability icons", ab_names.get(k, nice(k)), frame("assets/icons/abilities.png", i % 8 * 24, i // 8 * 24, 24, 24), "assets/icons/abilities.png", "icon %d (%s)" % (i, k))
mi = open("scripts/ui/map_icons.gd").read()
kinds = re.findall(r'"([a-z_]+)"', re.search(r'const KINDS: Array\[String\] = \[(.*?)\]', mi, re.S).group(1))
for i, k in enumerate(kinds):
    if (i + 1) * 22 <= 1100:
        add("Interface", "Map icons", nice(k), frame("assets/icons/map.png", i * 22, 0, 22, 22), "assets/icons/map.png", "icon %d" % i)
add("Interface", "Small symbols", "Old small icons (gold coin, stat symbols, menu symbols)", whole("assets/icons/items.png"), "assets/icons/items.png")
add("Interface", "Small symbols", "Items at 16 px (on the ground, held)", whole("assets/icons/items16.png"), "assets/icons/items16.png")
for path in sorted(glob.glob("assets/ui/*.png")) + sorted(glob.glob("assets/ui/hub/*.png")):
    group = "Menu hub" if "/hub/" in path else "Interface pieces (in use)"
    add("Interface", group, nice(os.path.basename(path)[:-4]), whole(path), path)
for path in sorted(glob.glob("assets/ui/themes/*/*.png")):
    theme = path.split("/")[-2]
    add("Interface", "Theme: " + theme, nice(os.path.basename(path)[:-4]), whole(path), path)
for path in sorted(glob.glob("assets/icon/*.png")):
    add("Interface", "App icon", nice(os.path.basename(path)[:-4]), whole(path), path)

# --- thumbnails ---------------------------------------------------------
def thumb(im):
    box = im.getbbox()
    if box:
        im = im.crop(box)
    w, h = im.size
    if w == 0 or h == 0:
        return Image.new("RGBA", (CELL, CELL))
    k = min(CELL / w, CELL / h)
    if k >= 1:
        s = int(k)
        im = im.resize((w * s, h * s), Image.NEAREST)
    else:
        im = im.resize((max(1, round(w * k)), max(1, round(h * k))), Image.BOX)
    cell = Image.new("RGBA", (CELL, CELL))
    cell.alpha_composite(im, ((CELL - im.width) // 2, (CELL - im.height) // 2))
    return cell

per_sheet = COLS * COLS
sheets = []
out_list = []
for n, e in enumerate(entries):
    s, k = divmod(n, per_sheet)
    if s == len(sheets):
        sheets.append(Image.new("RGBA", (COLS * CELL, COLS * CELL)))
    sheets[s].alpha_composite(thumb(e["img"]), (k % COLS * CELL, k // COLS * CELL))
    out_list.append({"id": n + 1, "cat": e["cat"], "group": e["group"], "name": e["name"], "file": e["file"], "where": e["where"], "s": s, "k": k})
for s, im in enumerate(sheets):
    h = ((len(entries) - s * per_sheet + COLS - 1) // COLS) * CELL if s == len(sheets) - 1 else im.height
    im.crop((0, 0, im.width, max(CELL, h))).save(os.path.join(OUT, "atlas%d.png" % s), optimize=True)
json.dump(out_list, open(os.path.join(OUT, "textures.json"), "w"))
from collections import Counter
print(len(entries), "entries,", len(sheets), "atlases")
print(Counter(e["cat"] for e in entries))

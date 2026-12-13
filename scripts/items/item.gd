class_name Item
extends RefCounted
## One item or stack of items: a base id from ItemDB plus what was rolled.

var id := ""
var count := 1
## Index into ItemDB.RARITIES.
var rarity := 0
## Item level: scales base power and sets the level requirement.
var level := 1
## Random modifiers: [{"stat", "kind", "value"}].
var mods: Array[Dictionary] = []
## Blacksmith upgrade level; each adds ItemDB.UPGRADE_POWER to base power.
var upgrade := 0
var upgrade_metals: Dictionary = {}
## The enchantment on this item: one modifier {"stat", "kind", "value"}, or empty.
var enchant: Dictionary = {}
## Gem ids set into this item; "" is an empty socket.
var sockets: Array[String] = []
## The named set this piece belongs to (ItemDB.ITEM_SETS), or "".
var set_id := ""
## Materials worked into it, oldest first (see Infusions).
var infusions: Array[String] = []
## A runeword bound into the piece (see Runes), or "".
var runeword := ""
## For forged gear: the tier of metal it was made from (its name and look
## follow the metal, not its level) and how strong that and the materials'
## rarity made it (1.0 is ordinary).
var forged_tier := 0
var quality := 1.0
## Who forged and signed it: a master smith's work carries their name.
var maker := ""
## A keeper: the player has locked this piece so that bulk selling, marking,
## salvaging and discarding leave it alone. Gear only.
var locked := false
## A trinket's level (1 to 3) and how far it is along to the next.
var trinket_level := 1
var trinket_progress := 0.0
## Marked as junk: sold all at once at any merchant ("Sell junk").
var junk := false
## A number that tells this one piece from every other (gear, tools and
## relics; 0 until needed). Loadouts remember pieces by it.
var uid := 0
static var _next_uid := 1
## Newly arrived and not looked at yet: the bag marks it "new" until it is
## hovered or chosen.
var fresh := false


## A gathered or dropped material: always its own rarity (each material
## has one; nothing is rolled).
static func create_rolled(item_id: String, p_count: int = 1, _luck := 0.0) -> Item:
	return create(item_id, p_count)


## This piece's uid, given one first if it had none.
func ensure_uid() -> int:
	if uid == 0:
		uid = _next_uid
		_next_uid += 1
	return uid


static func create(item_id: String, p_count: int = 1) -> Item:
	var item := Item.new()
	item.id = item_id
	item.count = p_count
	item.rarity = int(ItemDB.ITEMS[item_id].get("material_rarity", 0))
	return item


## Returns null for an id that no longer exists.
static func from_dict(data: Dictionary) -> Item:
	var item_id := str(data.get("id", ""))
	if not ItemDB.ITEMS.has(item_id):
		return null
	var item := Item.new()
	item.id = item_id
	item.count = maxi(int(data.get("count", 1)), 1)
	item.rarity = clampi(int(data.get("rarity", ItemDB.ITEMS[item_id].get("material_rarity", 0))), 0, ItemDB.RARITIES.size() - 1)
	# Materials kept from before are their own rarity again.
	if ItemDB.is_material(item_id):
		item.rarity = int(ItemDB.ITEMS[item_id].get("material_rarity", 0))
	item.level = maxi(int(data.get("level", 1)), 1)
	item.upgrade = maxi(int(data.get("upgrade", 0)), 0)
	var saved_metals: Variant = data.get("upgrade_metals", {})
	if saved_metals is Dictionary:
		for metal: String in saved_metals:
			if metal in ItemDB.TIER_INGOTS.values() and int(saved_metals[metal]) > 0:
				item.upgrade_metals[metal] = int(saved_metals[metal])
	var saved_enchant: Variant = data.get("enchant", {})
	if saved_enchant is Dictionary and saved_enchant.has("stat") and saved_enchant.has("value"):
		item.enchant = {
			"stat": str(saved_enchant["stat"]),
			"kind": str(saved_enchant.get("kind", "flat")),
			"value": float(saved_enchant["value"]),
		}
	var saved_sockets: Variant = data.get("sockets", [])
	if saved_sockets is Array:
		for gem: Variant in saved_sockets:
			item.sockets.append(str(gem) if ItemDB.ITEMS.has(str(gem)) else "")
	item.set_id = str(data.get("set", "")) if ItemDB.ITEM_SETS.has(str(data.get("set", ""))) else ""
	item.forged_tier = maxi(int(data.get("forged", 0)), 0)
	item.quality = clampf(float(data.get("quality", 1.0)), 0.3, 3.0)
	item.maker = str(data.get("maker", "")).left(24)
	item.locked = bool(data.get("locked", false))
	item.junk = bool(data.get("junk", false)) and not item.locked
	item.runeword = str(data.get("runeword", "")) if Runes.WORDS.has(str(data.get("runeword", ""))) else ""
	item.fresh = bool(data.get("fresh", false))
	item.trinket_level = clampi(int(data.get("tl", 1)), 1, 3)
	item.trinket_progress = float(data.get("tp", 0.0))
	item.uid = int(data.get("uid", 0))
	_next_uid = maxi(_next_uid, item.uid + 1)
	var saved_infusions: Variant = data.get("infusions", [])
	if saved_infusions is Array:
		for material: Variant in saved_infusions:
			if Infusions.MATERIALS.has(str(material)):
				item.infusions.append(str(material))
	var saved_mods: Variant = data.get("mods", [])
	if saved_mods is Array:
		for mod: Variant in saved_mods:
			if mod is Dictionary and mod.has("stat") and mod.has("value"):
				item.mods.append({
					"stat": str(mod["stat"]),
					"kind": str(mod.get("kind", "flat")),
					"value": float(mod["value"]),
				})
	return item


func to_dict() -> Dictionary:
	if not is_equipment():
		var plain := {"id": id, "count": count}
		# Relics keep the rarity they dropped at; materials have a fixed one.
		if rarity != int(definition().get("material_rarity", 0)):
			plain["rarity"] = rarity
		if fresh:
			plain["fresh"] = true
		if uid != 0 and not is_stackable():
			plain["uid"] = uid
		if junk:
			plain["junk"] = true
		return plain
	var data := {"id": id, "rarity": rarity, "level": level, "upgrade": upgrade, "mods": mods.duplicate(true), "enchant": enchant.duplicate()}
	if not upgrade_metals.is_empty():
		data["upgrade_metals"] = upgrade_metals.duplicate()
	if not sockets.is_empty():
		data["sockets"] = sockets.duplicate()
	if set_id != "":
		data["set"] = set_id
	if not infusions.is_empty():
		data["infusions"] = infusions.duplicate()
	if runeword != "":
		data["runeword"] = runeword
	if forged_tier > 0:
		data["forged"] = forged_tier
	if not is_equal_approx(quality, 1.0):
		data["quality"] = snappedf(quality, 0.001)
	if maker != "":
		data["maker"] = maker
	if locked:
		data["locked"] = true
	if junk:
		data["junk"] = true
	if fresh:
		data["fresh"] = true
	if uid != 0:
		data["uid"] = uid
	if definition().has("trinket"):
		data["tl"] = trinket_level
		data["tp"] = snappedf(trinket_progress, 0.1)
	return data


## The level its metal tier is named and coloured by.
func tier_level() -> int:
	return forged_tier if forged_tier > 0 else level


func definition() -> Dictionary:
	return ItemDB.ITEMS[id]


func is_equipment() -> bool:
	return definition().has("slot")


func is_tool() -> bool:
	return definition().has("tool")


## A pack worn on the back for more room in the bag.
func is_backpack() -> bool:
	return definition().has("backpack")


## A relic from a boss (kept in the relic bag, see Relics).
func is_relic() -> bool:
	return definition().has("relic")


## A belt: bag space, and room for more relics.
func is_belt() -> bool:
	return definition().has("belt")


func is_consumable() -> bool:
	return definition().has("use") or definition().has("satchel") or definition().has("boat") or definition().has("treasure_map") or definition().has("mount") or id == "taming_treat" or Crops.by_seed(id) != ""


## Things that are set down in the world rather than used up.
func is_placeable() -> bool:
	return definition().has("place")


func is_stackable() -> bool:
	return id != "garden_hoe" and not is_equipment() and not is_tool() and not is_backpack() and not is_relic() and not is_belt()


## Colour to tint the icon with (white for icons drawn in their own colours).
func tint() -> Color:
	return definition().get("tint", Color.WHITE)


## The colour to draw the icon in: white for icons that carry their own.
func icon_tint() -> Color:
	if ItemIcons.has(id):
		return Color.WHITE
	return Color.WHITE if int(definition().get("icon", 0)) >= ItemDB.NATURAL_ICONS_FROM else tint()


## What a merchant charges for one of this item, in gold.
func value() -> int:
	var def := definition()
	if def.has("value"):
		return def["value"]
	if is_equipment():
		var worth := (10.0 + level * 6.0) * pow(1.0 + rarity * 0.8, 1.5) * (1.0 + 0.15 * upgrade)
		return roundi(worth * (1.6 if def.get("two_handed", false) or slot() == "chest" else 1.0))
	if is_tool():
		return 60 * int(def["tool"]["tier"]) * int(def["tool"]["tier"])
	var by_rarity: Array[int] = [4, 12, 40, 120, 400, 1200]
	return by_rarity[rarity] * (5 if is_consumable() else 1)


## Whether a blacksmith can upgrade this: it must have damage or armour.
func is_upgradable() -> bool:
	return definition().has("damage") or definition().has("armor")


## "main_hand", "ring", "chest"... or "" for materials.
func slot() -> String:
	return definition().get("slot", "")


func display_name() -> String:
	var def := definition()
	var text: String = def["name"]
	if set_id != "":
		text = "%s %s" % [ItemDB.ITEM_SETS[set_id]["name"], text]
	elif def.get("tiered", false):
		text = "%s %s" % [ItemDB.tier_name(tier_level()), text]
	if maker != "":
		text = "Signed " + text
	return "%s +%d" % [text, upgrade] if upgrade > 0 else text


func color() -> Color:
	return ItemDB.SET_COLOR if set_id != "" else ItemDB.RARITIES[rarity]["color"]


func is_unique() -> bool:
	return definition().has("unique")


## The picture at the world's own pixel size (16 for the drawn items), for
## an item lying on the ground or carried.
func icon_small() -> Texture2D:
	return ItemIcons.small(id) if ItemIcons.has(id) else icon()


## The picture for a square `side` pixels across, never dropping pixels.
func icon_sized(side: float) -> Texture2D:
	return ItemIcons.sized(id, side) if ItemIcons.has(id) else icon()


func icon() -> Texture2D:
	if ItemIcons.has(id):
		return ItemIcons.texture(id)
	if definition().has("ground"):
		return TerrainTiles.icon(definition()["ground"])
	if definition().has("flora"):
		return Flora.small_texture(definition()["flora"])
	if definition().has("decor"):
		return Prop.decor_icon(definition()["decor"])
	if int(definition().get("icon", 0)) >= ItemDB.NATURAL_ICONS_FROM:
		return ItemDB.tinted_icon(definition()["icon"], tint())
	return ItemDB.icon(definition()["icon"])


## Base damage or armor at this item's level and rarity.
func base_power(key: String) -> float:
	var base: float = definition().get(key, 0.0)
	var power: float = base * (1.0 + ItemDB.POWER_PER_LEVEL * (level - 1)) * ItemDB.RARITIES[rarity]["power"] * quality
	# Each upgrade is worth at least one point, so it shows on weak items too.
	return roundf(maxf(power * (1.0 + ItemDB.UPGRADE_POWER * upgrade), roundf(power) + upgrade))


## Modifiers every copy of this item has (not the random ones).
func implicit_modifiers() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for implicit: Dictionary in definition().get("implicit", []):
		var modifier_value: float = implicit["base"] + implicit["per_level"] * level
		# Whole numbers for things like health; fractions stay for percentages.
		if implicit["base"] >= 1.0:
			modifier_value = roundf(modifier_value)
		result.append({"stat": implicit["stat"], "kind": implicit["kind"], "value": modifier_value})
	return result


## The bonus Epic gear and better carries just for being what it is:
## weapons strike harder, armour gives more life, trinkets a little of both.
func rarity_gift() -> Array[Dictionary]:
	var gift: float = ItemDB.RARITIES[rarity]["gift"]
	var result: Array[Dictionary] = []
	if gift <= 0.0 or not is_equipment() or definition().has("trinket"):
		return result
	if definition().has("damage"):
		result.append({"stat": "physical_damage", "kind": "percent", "value": gift})
	elif definition().has("armor"):
		result.append({"stat": "max_health", "kind": "percent", "value": gift * 0.6})
	else:
		result.append({"stat": "physical_damage", "kind": "percent", "value": gift * 0.4})
		result.append({"stat": "max_health", "kind": "percent", "value": gift * 0.3})
	return result


## Everything this item changes when equipped.
func all_modifiers() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if definition().has("damage"):
		result.append({"stat": "physical_damage", "kind": "flat", "value": base_power("damage")})
	if definition().has("armor"):
		result.append({"stat": "armor", "kind": "flat", "value": base_power("armor")})
	result.append_array(implicit_modifiers())
	result.append_array(rarity_gift())
	result.append_array(mods)
	if not enchant.is_empty():
		result.append(enchant)
	for gem in sockets:
		if gem != "":
			result.append(Gems.modifier(gem, slot()))
	for material in infusions:
		result.append(Infusions.modifier(material, level))
	result.append_array(Runes.modifiers(runeword, level))
	return result


## Attribute points needed to equip: {"strength": 14, ...}.
func attribute_requirements() -> Dictionary:
	return attribute_requirements_at(level)


## The same at another item level.
func attribute_requirements_at(at_level: int) -> Dictionary:
	var result := {}
	var requires: Dictionary = definition().get("requires", {})
	for attribute: String in requires:
		result[attribute] = roundi(requires[attribute][0] + requires[attribute][1] * at_level)
	return result

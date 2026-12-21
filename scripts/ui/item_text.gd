class_name ItemText
extends RefCounted
## Words about items, shared by every screen that shows them.

const FLAVOR := {
	"main_hand": "A weapon is only as good as the hand that holds it.",
	"off_hand": "Something solid between you and the rot.",
	"helmet": "Keeps your head where it belongs.",
	"chest": "Sturdy plate that balances protection and movement.",
	"legs": "Guards the legs without slowing the stride much.",
	"boots": "Good boots outlast most adventurers.",
	"necklace": "It hangs warm against the skin.",
	"ring": "A band with something of the old world in it.",
	"artifact": "It was not made by any living hand.",
}


const WEAPON_TYPES := {"swords": "Sword", "greatswords": "Greatsword", "axes": "Axe", "daggers": "Dagger", "spears": "Spear",
	"bows": "Bow", "staves": "Staff", "unarmed": "Fist weapon"}
const ARMOUR_PIECES := {"helmet": "helmet", "chest": "body armour", "legs": "leg armour", "boots": "boots"}
const TOOL_TYPES := {"pickaxe": "Pickaxe", "hatchet": "Hatchet", "rod": "Fishing rod"}


## What kind of thing an item is, in a word or two: "Sword", "Plate
## helmet", "Ring", "Health potion", "Ore", "Furniture"...
static func type_name(item: Item) -> String:
	var def := item.definition()
	var id := item.id
	if id == "garden_hoe":
		return "Garden tool"
	if item.is_relic():
		return "Relic"
	if def.has("pet_gear"):
		return "Pet %s" % def["pet_gear"]
	if Runes.is_rune(id):
		return "Rune"
	if def.has("tack"):
		return "Saddle" if def["tack"] == "saddle" else "Barding"
	if item.is_belt():
		return "Belt"
	if def.has("trinket"):
		return "Trinket (%s)" % str(ItemDB.SLOT_NAMES.get(item.slot(), "charm")).to_lower()
	if def.has("use") and def["use"].has("orb"):
		return "Orb"
	if def.has("weapon"):
		if id in ["club", "halberd", "katana"]:
			return id.capitalize()
		return WEAPON_TYPES.get(def["weapon"]["type"], "Weapon")
	if item.is_equipment():
		var slot := item.slot()
		if slot == "off_hand":
			return "Shield" if def.has("armor") else "Off-hand"
		if ARMOUR_PIECES.has(slot):
			var material := "Leather" if id.contains("leather") else "Fur" if id.contains("fur") else "Cloth" if id.contains("robe") or id.contains("cloth") else "Plate"
			return "%s %s" % [material, ARMOUR_PIECES[slot]]
		return {"necklace": "Necklace", "ring": "Ring", "artifact": "Artifact"}.get(slot, "Gear")
	if item.is_tool():
		return TOOL_TYPES.get(def["tool"]["kind"], "Tool")
	if item.is_backpack():
		return "Backpack"
	if item.is_consumable():
		var course := ItemDB.course_of(id)
		if course != "":
			return {"meal": "Food", "drink": "Drink", "treat": "Treat"}[course]
		for word: String in ["potion", "elixir", "draught", "tonic", "salve"]:
			if id.contains(word):
				return "Potion"
		if id == "bandage":
			return "Bandage"
		if id.ends_with("_whistle"):
			return "Mount whistle"
		if id == "rowboat":
			return "Boat"
		if id == "taming_treat":
			return "Pet treat"
		if id.contains("scroll"):
			return "Scroll"
		if id.contains("map"):
			return "Map"
		if id.contains("seed"):
			return "Seed"
		if def.get("use", {}).has("heal"):
			return "Food"
		return "Consumable"
	if item.is_placeable():
		if def.has("floor"):
			return "Floor tile"
		if def.has("ground"):
			return "Ground tile"
		if def.has("wall"):
			return "Wall"
		if def.has("flora"):
			return "Plant"
		return "Furniture" if def.has("decor") else "Building"
	if def.get("fish", false):
		return "Raw food"
	if id.ends_with("_ore") or id == "stone" or id.contains("ore"):
		return "Ore"
	if id.ends_with("_ingot"):
		return "Ingot"
	if id.ends_with("_wood") or id.ends_with("_log"):
		return "Wood"
	if id.ends_with("_seeds"):
		return "Seed"
	for gem: String in Gems.KINDS:
		if id.contains(gem):
			return "Gem"
	if id.contains("herb") or id.contains("lily") or id.contains("bloom") or id.contains("shroom") or id.contains("weed"):
		return "Herb"
	if id.contains("meat") or id.contains("fish") or id in ["minnow", "trout", "salmon", "carp", "eel"]:
		return "Raw food"
	if id.contains("hide") or id.contains("pelt") or id in ["leather", "wool", "feather", "fur"]:
		return "Hide"
	for word: String in ["bone", "claw", "fang", "horn", "husk", "scale", "eye", "tooth", "venom", "silk", "ichor", "chitin"]:
		if id.contains(word):
			return "Monster part"
	for word: String in ["essence", "dust", "crystal", "heartstone", "void", "rune"]:
		if id.contains(word):
			return "Arcane material"
	return "Material"


## BBCode description of an item, as shown in the inventory's details panel
## and in the tooltip that follows the mouse everywhere items appear.
## `bare` leaves out the name, the kind line and the headline numbers, for
## screens that lay those out themselves (see headline and numbers).
static func describe(item: Item, player: Player, bare: bool = false) -> String:
	var dim := UITheme.DIM.to_html(false)
	var text := UITheme.TEXT.to_html(false)
	var lines: PackedStringArray = []
	var def := item.definition()
	if not bare:
		lines.append("[font_size=20][color=#%s]%s[/color][/font_size]" % [UITheme.accent(item.color()).to_html(false), item.display_name()])
	var rarity: String = ItemDB.RARITIES[item.rarity]["name"]
	if not item.is_equipment():
		var kind := type_name(item)
		if not bare:
			lines.append("[color=#%s]%s[/color]  [color=#%s]-  %s[/color]" % [UITheme.accent(item.color()).to_html(false), rarity, dim, kind])
			lines.append("")
		lines.append("[i][color=#%s]%s[/color][/i]" % [dim, def["text"]])
		if item.is_backpack():
			lines.append("")
			lines.append("[color=#%s]+%d bag slots while worn[/color]" % [UITheme.GOOD.to_html(false), int(def["backpack"])])
		if item.is_belt():
			lines.append("")
			lines.append("[color=#%s]+%d bag slots while worn[/color]" % [UITheme.GOOD.to_html(false), int(def["belt"]["bag"])])
			lines.append("[color=#%s]Wear %d relic%s at once[/color]" % [UITheme.GOOD.to_html(false), 1 + int(def["belt"]["relics"]), "s" if int(def["belt"]["relics"]) > 0 else ""])
		var meal := Hunger.quality_text(item)
		if meal != "":
			lines.append("")
			lines.append("[color=#%s]%s[/color]" % [UITheme.GOOD.to_html(false), meal])
		if item.is_relic():
			lines.append("")
			lines.append(relic_text(item))
		if item.is_tool():
			lines.append("")
			lines.append("[color=#%s]Kept on the belt. Works %d%% as fast as a worn tool.[/color]" % [dim, roundi(def["tool"]["speed"] * 100.0)])
		if Infusions.MATERIALS.has(item.id):
			lines.append("")
			lines.append("[color=#e88aa0]Infuses gear (%s): %s at item level 10[/color]" % [Infusions.MATERIALS[item.id]["name"], Infusions.describe(item.id, 10)])
		var uses := material_uses(item.id)
		if uses != "":
			lines.append("")
			lines.append("[color=#%s]%s[/color]" % [dim, uses])
		if item.is_stackable():
			lines.append("")
			lines.append("[color=#%s]You have %d.[/color]" % [dim, player.inventory.count_of(item.id)])
		if not bare:
			lines.append(_sells_for(item, dim))
		return "\n".join(lines)

	var kind_name: String = type_name(item) + "  -  " + ("Two-handed" if def.get("two_handed", false) else ItemDB.SLOT_NAMES[item.slot()])
	if def.get("magic", false):
		kind_name += ", magic"
	if not bare:
		lines.append("[color=#%s]%s[/color]  [color=#%s]-  %s  -  item level %d[/color]" % [UITheme.accent(item.color()).to_html(false), rarity, dim, kind_name, item.level])
		lines.append("")
	if def.has("damage") and not bare:
		var weapon: Dictionary = def["weapon"]
		lines.append("[color=#%s]Damage[/color]  [font_size=20]%d[/font_size]%s%s" % [text, roundi(item.base_power("damage")), _delta(item, player, "damage"), "  [color=#%s](magic)[/color]" % dim if def.get("magic", false) else ""])
		# What your class makes of it.
		var weapon_kind: String = def.get("weapon", {}).get("type", "")
		var favoured: Array = HeroClasses.CLASSES.get(player.class_id, {}).get("weapons", [])
		if weapon_kind != "" and not favoured.is_empty():
			if weapon_kind in favoured:
				lines.append("[color=#%s]Your class trains with this: +%d%% damage.[/color]" % [UITheme.GOOD.to_html(false), roundi(HeroClasses.WEAPON_BONUS * 100.0)])
			else:
				var penalty := HeroClasses.off_class_penalty(Difficulty.current)
				lines.append("[color=#%s]Not your class's weapon: %d%% damage, %d%% slower.[/color]" % [UITheme.BAD.to_html(false), roundi(float(penalty[0]) * 100.0), roundi(float(penalty[1]) * 100.0)])
		var action := "shots, range" if weapon.has("projectile") else "swings, reach"
		lines.append("[color=#%s]%.2fs between %s %d[/color]" % [dim, weapon["cooldown"], action, roundi(weapon["range"])])
	if def.has("armor") and not bare:
		lines.append("[color=#%s]Armor[/color]  [font_size=20]%d[/font_size]%s" % [text, roundi(item.base_power("armor")), _delta(item, player, "armor")])
	match def.get("weapon", {}).get("type", ""):
		"spears":
			lines.append("The tip of a thrust deals %d%% more damage." % roundi((Player.SPEAR_TIP_DAMAGE - 1.0) * 100.0))
		"daggers":
			lines.append("Three quick hits from behind open an armored foe to your daggers.")
		"bows":
			lines.append("Tap Attack for a quick shot, or hold until the draw meter fills and release to pierce %d%% of monster armor." % roundi(Player.BOW_ARMOR_PIERCE * 100.0))
	if item.forged_tier > 0 or not is_equal_approx(item.quality, 1.0):
		var metal := ItemDB.tier_name(item.forged_tier) if item.forged_tier > 0 else "fine materials"
		lines.append("[color=#%s]Forged from %s  -  %d%% strength[/color]" % [dim, metal, roundi(item.quality * 100.0)])
	if item.maker != "":
		lines.append("[color=#%s]Signed by %s, master smith[/color]" % [dim, item.maker])
	var level_ok: bool = player.leveling.level >= item.level
	lines.append("[i][color=#%s]Requires level %d[/color][/i]" % [UITheme.HEADING.to_html(false) if level_ok else UITheme.BAD.to_html(false), item.level])
	var requirements := item.attribute_requirements()
	for attribute: String in requirements:
		var met: bool = player.attributes.points[attribute] >= requirements[attribute]
		lines.append("[i][color=#%s]Requires %d %s[/color][/i]" % [dim if met else UITheme.BAD.to_html(false), requirements[attribute], Attributes.NAMES[attribute]])
	lines.append("")
	lines.append("[i][color=#%s]%s[/color][/i]" % [dim, FLAVOR.get(item.slot(), "")])
	lines.append("")
	if def.has("on_hit"):
		var effect: Dictionary = def["on_hit"]
		var status: Dictionary = ItemDB.STATUSES[effect["status"]]
		var detail := "slows by %d%%" % roundi(effect["power"] * 100.0) if effect["status"] == "chill" else "%d%% of the hit per second" % roundi(effect["power"] * 100.0)
		lines.append("[color=#%s]Inflicts %s: %s for %.1fs[/color]" % [UITheme.accent(status["color"]).to_html(false), status["name"], detail, effect["duration"]])
	if def.has("life_steal"):
		lines.append("[color=#%s]Heals you for %d%% of damage dealt[/color]" % [UITheme.GOOD.to_html(false), roundi(def["life_steal"] * 100.0)])
	if def.has("unique"):
		lines.append("[color=#ff9a2e]Unique: %s[/color]" % Uniques.TEXT[def["unique"]])
	if def.has("trinket"):
		# A charm grows: its three levels, the one reached marked.
		const TRINKETS := preload("res://scripts/items/trinket_db.gd")
		for line: String in TRINKETS.describe(item.id, item.trinket_level, item.trinket_progress):
			lines.append("[color=#%s]%s[/color]" % [UITheme.GOLD.to_html(false), line])
	for modifier in item.rarity_gift():
		lines.append("[color=#%s]%s: %s[/color]" % [UITheme.accent(item.color()).to_html(false), rarity, ItemDB.describe_modifier(modifier)])
	for modifier in item.implicit_modifiers():
		lines.append("[color=#%s]+[/color] %s" % [UITheme.HEADING.to_html(false), ItemDB.describe_modifier(modifier)])
	for modifier in item.mods:
		lines.append("[color=#%s]+[/color] [color=#%s]%s[/color]" % [UITheme.HEADING.to_html(false), UITheme.INFO.to_html(false), ItemDB.describe_modifier(modifier)])
	if not item.enchant.is_empty():
		lines.append("[color=#c08cff]+ %s  (enchanted)[/color]" % ItemDB.describe_modifier(item.enchant))
	for material in item.infusions:
		lines.append("[color=#%s]~ %s: %s  (infused)[/color]" % ["e88aa0", Infusions.MATERIALS[material]["name"], Infusions.describe(material, item.level)])
	if item.infusions.size() < Infusions.room(item):
		lines.append("[color=#%s]~ %d infusion%s free[/color]" % [dim, Infusions.room(item) - item.infusions.size(), "s" if Infusions.room(item) - item.infusions.size() > 1 else ""])
	if item.runeword != "":
		lines.append("[color=#%s]Runeword: %s  -  %s[/color]" % ["ffb070", Runes.WORDS[item.runeword]["name"], Runes.describe(item.runeword, item.level)])
	for gem in item.sockets:
		if gem == "":
			lines.append("[color=#%s]<> Empty socket[/color]" % dim)
		else:
			lines.append("[color=#%s]<> %s: %s[/color]" % [UITheme.accent(ItemDB.ITEMS[gem]["tint"] as Color).to_html(false), ItemDB.ITEMS[gem]["name"], ItemDB.describe_modifier(Gems.modifier(gem, item.slot()))])
	if item.set_id != "":
		var set_data: Dictionary = ItemDB.ITEM_SETS[item.set_id]
		var worn: int = player.equipment.named_set_counts().get(item.set_id, 0)
		lines.append("")
		lines.append("[color=#%s]%s set  (%d / %d worn)[/color]" % [UITheme.accent(ItemDB.SET_COLOR).to_html(false), set_data["name"], worn, set_data["pieces"].size()])
		for needed: int in set_data["bonuses"]:
			var parts: PackedStringArray = []
			for stat: String in set_data["bonuses"][needed]:
				for kind: String in set_data["bonuses"][needed][stat]:
					var value: float = set_data["bonuses"][needed][stat][kind]
					var text_part := ItemDB.describe_modifier({"stat": stat, "kind": kind, "value": absf(value)})
					parts.append(text_part if value >= 0.0 else "-" + text_part.substr(1))
			lines.append("[color=#%s](%d) %s[/color]" % [UITheme.accent(ItemDB.SET_COLOR).to_html(false) if worn >= needed else dim, needed, ", ".join(parts)])
	# What changes against what is worn in its place.
	var comparison := compare(item, player)
	if comparison != "":
		lines.append("")
		lines.append(comparison)
	# How fine the weapon has grown to look (its grade).
	if item.definition().has("weapon"):
		var grade := PlayerAnimator.weapon_grade(item)
		var next := "" if grade >= 3 else "  ·  next at level %d or +%d" % [PlayerAnimator.GRADE_LEVELS[grade], PlayerAnimator.GRADE_UPGRADES[grade]]
		lines.append("")
		lines.append("[color=#%s]%s[/color]" % ["e8c060" if grade > 0 else dim, ["Plain", "Honed", "Gilded", "Runed"][grade] + next])
	if not bare:
		lines.append("")
		lines.append(_sells_for(item, dim))
	return "\n".join(lines)


## What a merchant pays for it: "Sells for 12 gold" (each, for a stack).
static func _sells_for(item: Item, dim: String) -> String:
	if item.definition().get("no_sell", false):
		return ""
	var each := maxi(roundi(item.value() * Npc.SELL_SHARE), 1)
	var words := "Sells for %d gold" % each
	if item.is_stackable() and item.count > 1:
		words += " each (%d for the stack)" % (each * item.count)
	return "[color=#%s]%s[/color]" % [dim, words]


## The line under an item's name: "Epic  ·  Sword  ·  Level 20".
static func headline(item: Item) -> String:
	var rarity: String = ItemDB.RARITIES[item.rarity]["name"]
	if not item.is_equipment():
		return "%s  ·  %s" % [rarity, type_name(item)]
	var def := item.definition()
	var kind := type_name(item)
	if def.get("two_handed", false):
		kind += ", two-handed"
	return "%s  ·  %s  ·  Level %d" % [rarity, kind, item.level]


## An item's headline numbers, for a row of cells: [[label, value, note,
## better]] where note is how it differs from what is worn ("+6", "-3" or
## "") and better says which way that goes.
static func numbers(item: Item, player: Player) -> Array:
	var cells: Array = []
	var def := item.definition()
	if not item.is_equipment():
		if item.is_stackable():
			cells.append(["In bag", str(player.inventory.count_of(item.id)), "", true])
		if item.value() > 0:
			cells.append(["Worth", "%d g" % item.value(), "", true])
		return cells
	var worn := rival(item, player)
	var mine: bool = worn == item or player.equipment.slot_of(item) != ""
	for key: String in ["damage", "armor"]:
		if not def.has(key):
			continue
		var note := ""
		var better := true
		if not mine:
			var change := item.base_power(key) - (worn.base_power(key) if worn and worn.definition().has(key) else 0.0)
			if absf(change) >= 0.5:
				note = "%s%d" % ["+" if change > 0.0 else "-", roundi(absf(change))]
				better = change > 0.0
		cells.append(["Damage" if key == "damage" else "Armor", str(roundi(item.base_power(key))), note, better])
	if def.has("weapon"):
		var weapon: Dictionary = def["weapon"]
		cells.append(["Shot" if weapon.has("projectile") else "Swing", "%.2fs" % weapon["cooldown"], "", true])
		cells.append(["Range" if weapon.has("projectile") else "Reach", str(roundi(weapon["range"])), "", true])
	if cells.size() < 3 and item.upgrade > 0:
		cells.append(["Upgrade", "+%d" % item.upgrade, "", true])
	if cells.size() < 3:
		cells.append(["Worth", "%d g" % item.value(), "", true])
	return cells


## "Used to make: A, B, C and 4 more", or "" if nothing needs it.
static func material_uses(item_id: String) -> String:
	var names: PackedStringArray = []
	for recipe: Dictionary in RecipeDB.all():
		if recipe["inputs"].has(item_id):
			var name := RecipeDB.display_name(recipe)
			if not name in names:
				names.append(name)
	if names.is_empty():
		return ""
	var shown := names.slice(0, 4)
	return "Used to make: %s%s" % [", ".join(shown), "" if names.size() <= 4 else " and %d more" % (names.size() - 4)]


## A relic's boons at its rarity and its power (BBCode).
static func relic_text(item: Item) -> String:
	var relic_id: String = item.definition()["relic"]
	var data: Dictionary = RelicDB.RELICS[relic_id]
	var good := UITheme.GOOD.to_html(false)
	var lines: PackedStringArray = []
	var mods := RelicDB.mods_at(relic_id, item.rarity)
	for stat: String in mods:
		for kind: String in mods[stat]:
			lines.append("[color=#%s]%s[/color]" % [good, ItemDB.describe_modifier({"stat": stat, "kind": kind, "value": mods[stat][kind]})])
	var ability: Dictionary = data["ability"]
	lines.append("")
	lines.append("[color=#%s]Power: %s[/color]  [color=#%s](G, every %ds)[/color]" % [UITheme.GOLD.to_html(false), ability["name"], UITheme.DIM.to_html(false), roundi(ability["cooldown"])])
	lines.append(ability["text"])
	lines.append("")
	lines.append("[i][color=#%s]Relics have no level: rarer ones are stronger.[/color][/i]" % UITheme.DIM.to_html(false))
	return "\n".join(lines)


## What a recipe makes and needs, with how many of each the player has.
static func describe_recipe(recipe: Dictionary, player: Player) -> String:
	var dim := UITheme.DIM.to_html(false)
	var lines: PackedStringArray = []
	lines.append("[font_size=18][color=#%s]%s[/color][/font_size]" % [UITheme.HEADING.to_html(false), RecipeDB.display_name(recipe)])
	var made: String = recipe.get("item", "")
	if made != "" and ItemDB.ITEMS.has(made):
		lines.append("[i][color=#%s]%s[/color][/i]" % [dim, ItemDB.ITEMS[made].get("text", "")])
	lines.append("")
	lines.append("[color=#%s]Needs[/color]" % dim)
	for item_id: String in recipe["inputs"]:
		var need: int = recipe["inputs"][item_id]
		var have := player.inventory.count_of(item_id)
		lines.append("[color=#%s]%d / %d[/color]  %s" % [(UITheme.GOOD if have >= need else UITheme.BAD).to_html(false), have, need, ItemDB.ITEMS[item_id]["name"]])
	var problem := Crafting.blocked_reason(player, recipe)
	if problem != "":
		lines.append("")
		lines.append("[color=#%s]%s[/color]" % [UITheme.BAD.to_html(false), problem])
	else:
		lines.append("")
		lines.append("[color=#%s]Click to make it[/color]" % UITheme.GOOD.to_html(false))
	return "\n".join(lines)


## A small picture for each stat, from the item icon sheet.
const STAT_ICONS := {
	"physical_damage": 0, "magic_power": 33, "max_health": 35, "health_regen": 35, "max_mana": 36, "mana_regen": 36,
	"max_stamina": 37, "stamina_regen": 37, "critical_chance": 26, "critical_damage": 26, "attack_speed": 31,
	"move_speed": 9, "armor": 7, "damage_taken": 5, "dodge_efficiency": 29, "life_steal": 21, "magic_find": 12,
	"gold_find": 17, "mining_efficiency": 49, "fire_damage": 18, "frost_damage": 19, "shadow_damage": 20,
	"holy_damage": 63, "poison_damage": 24, "fire_resist": 18, "frost_resist": 19, "shadow_resist": 20,
	"holy_resist": 63, "poison_resist": 24, "elemental_resistance": 5, "knockback_resistance": 5,
}


static func stat_icon(stat: String) -> Texture2D:
	return ItemDB.icon(STAT_ICONS.get(stat, 12))


## What using an item does, as [icon, words, colour] lines: what it
## restores, and the buff it gives with its time.
static func effects(item: Item) -> Array:
	var lines: Array = []
	var use: Dictionary = item.definition().get("use", {})
	for pair: Array in [["heal", 35, "health", Color("ff7a7a")], ["mana", 36, "mana", Color("7aa8ff")], ["stamina", 37, "stamina", Color("ffd25a")]]:
		if use.has(pair[0]):
			lines.append([ItemDB.icon(pair[1]), "Restores %d%% %s" % [roundi(float(use[pair[0]]) * 100.0), pair[2]], pair[3]])
	if use.has("buff"):
		var minutes := float(use["duration"]) / 60.0
		var time := "%d min" % roundi(minutes) if minutes >= 1.0 else "%d s" % roundi(use["duration"])
		var parts: PackedStringArray = []
		for stat: String in use["mods"]:
			for kind: String in use["mods"][stat]:
				parts.append(ItemDB.describe_modifier({"stat": stat, "kind": kind, "value": use["mods"][stat][kind]}))
		lines.append([ItemDB.icon(55), "%s (%s): %s" % [use.get("name", "Buff"), time, ", ".join(parts)], UITheme.GOOD])
		var course := ItemDB.course_of(item.id)
		if course != "":
			lines.append([ItemDB.icon(48), "%s: one at a time, works alongside a %s" % [ItemDB.COURSE_NAMES[course], " and a ".join(["meal", "drink", "treat"].filter(func(c: String) -> bool: return c != course))], UITheme.DIM])
	return lines


## How an item compares with what is worn in its place, as BBCode lines:
## each stat that would change, green for better and red for worse.
## What a piece of gear would be measured against: the worn piece in its
## slot, or for a weapon the one in hand (a free second weapon slot is no
## rival worth comparing with).
static func rival(item: Item, player: Player) -> Item:
	var equipment := player.equipment
	if item.slot() == "main_hand" and not item.definition().get("magic", false):
		for slot: String in [equipment.active_slot, "weapon_2", "weapon_3"]:
			if slot in ["weapon_2", "weapon_3"] and equipment.equipped.has(slot):
				return equipment.equipped[slot]
		return null
	return equipment.equipped.get(equipment.target_slot(item))


## Beside a weapon's damage or armour's armor: how far it is above or below
## what is worn in its place, in green or red, so a glance is enough.
static func _delta(item: Item, player: Player, key: String) -> String:
	var worn := rival(item, player)
	if worn == item or player.equipment.slot_of(item) != "":
		return ""
	var change := item.base_power(key) - (worn.base_power(key) if worn and worn.definition().has(key) else 0.0)
	if absf(change) < 0.5:
		return "  [color=#%s](same as worn)[/color]" % UITheme.DIM.to_html(false)
	return "  [color=#%s]%s%d %s[/color]" % [(UITheme.GOOD if change > 0.0 else UITheme.BAD).to_html(false), "+" if change > 0.0 else "-", roundi(absf(change)), "vs worn" if worn else "(slot empty)"]


const ARROW_UP := "res://assets/ui/hub/arrow_up.png"
const ARROW_DOWN := "res://assets/ui/hub/arrow_down.png"


static func compare(item: Item, player: Player) -> String:
	if not item.is_equipment():
		return ""
	var slot := player.equipment.target_slot(item)
	var worn := rival(item, player)
	if worn == item or player.equipment.slot_of(item) != "":
		return ""
	var totals := func(source: Item) -> Dictionary:
		var result := {}
		if source == null:
			return result
		for modifier in source.all_modifiers():
			var key: String = modifier["stat"] + ":" + modifier["kind"]
			result[key] = result.get(key, 0.0) + float(modifier["value"])
		return result
	var mine: Dictionary = totals.call(item)
	var theirs: Dictionary = totals.call(worn)
	var keys: Array = mine.keys()
	for key: String in theirs:
		if not key in keys:
			keys.append(key)
	var lines: PackedStringArray = []
	# The verdict first: is it better, by the measure of a power rating?
	var gain := roundi(PowerRating.piece_points(item) - PowerRating.piece_points(worn))
	if gain > 0:
		lines.append("[img=10x12]%s[/img] [color=#%s][b]Upgrade[/b]  +%d power[/color]" % [ARROW_UP, UITheme.GOOD.to_html(false), gain])
	elif gain < 0:
		lines.append("[img=10x12]%s[/img] [color=#%s][b]Downgrade[/b]  %d power[/color]" % [ARROW_DOWN, UITheme.BAD.to_html(false), gain])
	else:
		lines.append("[color=#%s][b]About the same[/b][/color]" % UITheme.DIM.to_html(false))
	lines.append("[color=#%s]Compared with %s:[/color]" % [UITheme.DIM.to_html(false), worn.display_name() if worn else "an empty %s slot" % str(Equipment.BELT_NAMES.get(slot, ItemDB.SLOT_NAMES.get(slot, slot))).to_lower()])
	var any := false
	for key: String in keys:
		var change: float = mine.get(key, 0.0) - theirs.get(key, 0.0)
		if absf(change) < 0.0005:
			continue
		any = true
		var parts := key.split(":")
		var words := ItemDB.describe_modifier({"stat": parts[0], "kind": parts[1], "value": absf(change)})
		var better := change > 0.0 if parts[0] != "damage_taken" else change < 0.0
		lines.append("[img=10x12]%s[/img] [color=#%s]%s %s[/color]" % [ARROW_UP if better else ARROW_DOWN, (UITheme.GOOD if better else UITheme.BAD).to_html(false), "+" if change > 0.0 else "-", words.substr(1)])
	if not any:
		lines.append("[color=#%s]No difference.[/color]" % UITheme.DIM.to_html(false))
	return "\n".join(lines)

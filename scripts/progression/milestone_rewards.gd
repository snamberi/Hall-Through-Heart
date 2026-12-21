class_name MilestoneRewards
extends RefCounted
## A reward every 50 levels through the slow 301-600 grind (Leveling band
## 3), so the long climb keeps paying out: a title to wear, a whole look
## for the Wardrobe or a recipe nobody else can teach, at 300, 350 ... 600.
## They sit between the feature milestones (325, 375 ... 575), so the
## stretch never goes more than 25 levels without something new.
##
## Nothing is saved for them. Titles are earned by level (TitleBook),
## looks by the highest level reached (Codex.stats["level"], Codex.skins),
## and recipes by the player's level (Crafting.blocked_reason), so a
## character already past a step has its reward at once.
##
## An entry: {"level", "kind": "title" | "look" | "recipe", "key" (the
## title's words, the look's id in Appearance.LOOKS or the recipe's id in
## RecipeDB), "name", "text"}; a title also has "tier" and "bonus" (a
## TitleBook.BONUS kind).

const FIRST := 300
const LAST := 600
const STEP := 50

const LIST := [
	{"level": 300, "kind": "title", "key": "the Grindstone", "tier": 1, "bonus": "guard",
		"name": "Title: the Grindstone", "text": "For stepping into the long climb. +3% armour while worn."},
	{"level": 350, "kind": "look", "key": "ironbound",
		"name": "Look: Ironbound", "text": "Ash and charcoal under a steel hood, for the Wardrobe."},
	{"level": 400, "kind": "recipe", "key": "grinders_feast",
		"name": "Recipe: Grinder's Feast", "text": "A cook's meal for long hunts: +10% maximum HP and armour for 10 minutes. Cooking 30."},
<<<<<<< HEAD
	{"level": 450, "kind": "title", "key": "the Undaunted", "tier": 2, "bonus": "hardy",
		"name": "Title: the Undaunted", "text": "Halfway through the grind and still standing. +3% maximum HP while worn."},
=======
	{"level": 450, "kind": "title", "key": "the Enduring", "tier": 2, "bonus": "hardy",
		"name": "Title: the Enduring", "text": "Halfway through the grind and still standing. +3% maximum HP while worn."},
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d
	{"level": 500, "kind": "recipe", "key": "wardens_draught",
		"name": "Recipe: Warden's Draught", "text": "A potion for hard fights: +15% damage and armour for 2 minutes. Alchemy 35."},
	{"level": 550, "kind": "look", "key": "grave_warden",
		"name": "Look: Grave Warden", "text": "Plum and black under a dusk-violet hood, for the Wardrobe."},
	{"level": 600, "kind": "title", "key": "the Unyielding", "tier": 3, "bonus": "combat",
		"name": "Title: the Unyielding", "text": "For finishing the grind. +4% damage while worn."},
	{"level": 600, "kind": "look", "key": "heartforged",
		"name": "Look: Heartforged", "text": "Crimson and maroon under a deep red hood: the grind's own colours."},
]


## The levels that give a reward, in order.
static func levels() -> Array:
	var out: Array = []
	for entry: Dictionary in LIST:
		if not int(entry["level"]) in out:
			out.append(int(entry["level"]))
	out.sort()
	return out


## The rewards given at exactly this level.
static func at(level: int) -> Array:
	return LIST.filter(func(entry: Dictionary) -> bool: return int(entry["level"]) == level)


## The next level above `level` that gives a reward, or -1 past the last.
static func next_after(level: int) -> int:
	for step: int in levels():
		if step > level:
			return step
	return -1


## The rewards of one kind.
static func of_kind(kind: String) -> Array:
	return LIST.filter(func(entry: Dictionary) -> bool: return entry["kind"] == kind)


## The looks earned by the highest level reached.
static func looks_at(highest_level: int) -> Array[String]:
	var out: Array[String] = []
	for entry: Dictionary in of_kind("look"):
		if highest_level >= int(entry["level"]):
			out.append(str(entry["key"]))
	return out


## The level a look waits for, or 0 if no milestone gives it.
static func look_level(look_id: String) -> int:
	for entry: Dictionary in of_kind("look"):
		if entry["key"] == look_id:
			return int(entry["level"])
	return 0


## Whether this player may make a recipe: a milestone recipe waits for its
## level (everything is open for tests and debugging, as in Unlocks).
static func recipe_open(player: Node, recipe: Dictionary) -> bool:
	if not recipe.has("milestone") or Unlocks.everything_open:
		return true
	var leveling: Variant = player.get("leveling") if player else null
	return leveling != null and int(leveling.level) >= int(recipe["milestone"])


## A reward's picture: the titles' laurel, the Wardrobe's hanger, or the
## dish or potion the recipe makes.
static func icon(entry: Dictionary) -> Texture2D:
	match entry["kind"]:
		"title":
			return MenuIcons.icon("titles")
		"look":
			return MenuIcons.icon("wardrobe")
		"recipe":
			var recipe := RecipeDB.find(str(entry["key"]))
			if recipe.has("item") and ItemDB.ITEMS.has(recipe["item"]):
				return Item.create(recipe["item"]).icon()
	return MenuIcons.icon("progression")

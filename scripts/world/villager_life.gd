class_name VillagerLife
extends RefCounted
## Who lives in a village: names, trades, looks, what they carry and say,
## and the small jobs they ask of a passing stranger.

const NAMES: Array[String] = ["Aldo", "Bree", "Cael", "Dara", "Edda", "Fenn", "Gwen", "Hale", "Ilse", "Joss", "Kett", "Lark",
	"Mira", "Nell", "Oren", "Pell", "Quill", "Rook", "Senna", "Tamsin", "Ulric", "Vesna", "Wren", "Yara", "Zev", "Brann",
	"Corra", "Dunn", "Elsk", "Fara", "Grim", "Hesk", "Ivo", "Jory", "Kira", "Lio", "Maren", "Noll", "Odda", "Piet",
	"Rana", "Sorrel", "Tilda", "Una", "Vale", "Wim", "Ysolde", "Bram", "Cress", "Dov", "Esk", "Fleur", "Gant", "Hild"]
## Who might live here, and how likely each is.
const RACES := {"human": 46.0, "elf": 9.0, "dwarf": 10.0, "beastkin": 7.0, "goblin": 5.0, "orc": 6.0, "lizardfolk": 4.0,
	"stoneborn": 3.0, "merfolk": 3.0, "fairy": 2.0, "demonkin": 2.0, "undead": 1.0}
## Skin tones that look like people rather than slimes, for humans and elves.
const PLAIN_SKINS: Array[int] = [0, 1, 2, 3, 4, 17]
## A trade: its title, what it carries, what it asks for and pays with,
## how it spends the day, and what it says.
## "fetch": [item, count] asked for; "cull": true if they ask for monsters
## dealt with; "pays": [item, count] or ["@gear", rarity].
const JOBS := {
	"farmer": {"title": "Farmer", "carry": "wheat", "fetch": [["wheat", 6], ["carrot", 5], ["potato", 5], ["oak_wood", 8]],
		"pays": [["bread", 3], ["wheat_seeds", 5], ["carrot_seeds", 4], ["pumpkin_seeds", 3], ["cheese", 2]],
		"lines": ["The soil's tired, but it still gives.", "Crows took half the wheat. Husks took the scarecrow.", "Rain soon. My knees say so."]},
	"woodcutter": {"title": "Woodcutter", "carry": "worn_hatchet",
		"wears": [{"l": "chest", "s": "layers/chest_leather", "t": Color.WHITE}, {"l": "boots", "s": "layers/boots_leather", "t": Color.WHITE}], "fetch": [["oak_wood", 12], ["pine_wood", 8]], "cull": true,
		"pays": [["torch", 5], ["jerky", 3], ["might_elixir", 1], ["leather", 2]],
		"lines": ["Oak splits clean if you read the grain.", "Something big has been scratching the trees east of here.", "Never cut a spirit tree at night."]},
	"fisher": {"title": "Fisher", "carry": "fishing_rod", "fetch": [["minnow", 4], ["trout", 3], ["perch", 3]],
		"pays": [["grilled_minnow", 4], ["trout_stew", 2], ["salmon_steak", 2]],
		"lines": ["The fish bite best at dusk.", "There's a golden carp in deep water. I've seen it twice.", "Black water past the shore. Don't swim it."]},
	"miner": {"title": "Miner", "carry": "worn_pickaxe",
		"wears": [{"l": "helmet", "s": "layers/helmet_leather", "t": Color.WHITE}, {"l": "boots", "s": "layers/boots_leather", "t": Color.WHITE}], "fetch": [["copper_ore", 6], ["tin_ore", 6], ["coal", 6], ["iron_ore", 4]],
		"pays": [["copper_ingot", 3], ["iron_ingot", 2], ["coal", 8], ["emerald_1", 1]],
		"lines": ["Coal burns in a furnace, ore goes in after. One ore, one ingot.", "Caves go deeper than anyone's mapped.", "Heartstone hums if you put your ear to it."]},
	"hunter": {"title": "Hunter", "carry": "bow",
		"wears": [{"l": "helmet", "s": "layers/helmet_leather", "t": Color.WHITE}, {"l": "chest", "s": "layers/chest_leather", "t": Color.WHITE},
			{"l": "boots", "s": "layers/boots_leather", "t": Color.WHITE}], "fetch": [["leather", 3], ["deer_hide", 2], ["venison", 3], ["hare_pelt", 3]], "cull": true,
		"pays": [["jerky", 4], ["roast_venison", 2], ["leather", 3], ["taming_treat", 2]],
		"lines": ["Wolves hunt in threes. Watch the flanks.", "Deer won't come near the graveyard. Smart deer.", "Lure a beast with food it likes and it'll follow you home."]},
	"herbalist": {"title": "Herbalist", "carry": "healing_herb", "fetch": [["healing_herb", 4], ["mana_flower", 3], ["wild_berries", 6], ["poison_mushroom", 3]],
		"pays": [["health_potion", 2], ["mana_potion", 2], ["aloe_salve", 1], ["bandage", 4]],
		"lines": ["Bloodcap heals, but it tastes like a coin.", "Glowshrooms only grow where the ground is sick.", "Bring me herbs and I'll keep you breathing."]},
	"baker": {"title": "Baker", "carry": "bread", "fetch": [["wheat", 8], ["egg", 4], ["milk", 2], ["wild_berries", 6]],
		"pays": [["bread", 4], ["sweet_roll", 3], ["custard_tart", 2], ["berry_tart", 2]],
		"lines": ["Fresh bread at dawn, if the flour holds.", "A full belly fights better. Eat before you go.", "Eggs, milk, wheat. That's all a tart needs. And love."]},
	"guard": {"title": "Guard", "carry": "spear",
		"wears": [{"l": "helmet", "s": "layers/helmet_chain", "t": Color(0.74, 0.76, 0.8)}, {"l": "chest", "s": "layers/chest_chain", "t": Color(0.74, 0.76, 0.8)},
			{"l": "legs", "s": "layers/legs_chain", "t": Color(0.66, 0.68, 0.72)}, {"l": "boots", "s": "layers/boots_leather", "t": Color.WHITE}], "fetch": [["bandage", 3], ["iron_ingot", 2]], "cull": true, "night_watch": true,
		"pays": [["health_potion", 2], ["might_elixir", 1], ["@gear", 1], ["dungeon_key", 1]],
		"lines": ["I keep the watch. Someone has to.", "Husks come thicker under a red moon.", "If you hear the bell, run for the fire."]},
	"elder": {"title": "Elder", "carry": "", "fetch": [["bone", 8], ["candles", 2], ["heartwood", 1]], "cull": true, "slow": true,
		"pays": [["@gear", 2], ["treasure_map", 1], ["enchanted_dust", 3], ["heart_shard", 1]],
		"lines": ["Nine bosses, nine pieces, one blade. Or so the song goes.", "The dead in the graveyards don't rest. They never did.", "There's a heart beneath the world. We all feel it beat."]},
	"child": {"title": "Child", "carry": "", "fetch": [["wild_berries", 5], ["feather", 3], ["egg", 2]], "small": true,
		"pays": [["taming_treat", 2], ["sweet_roll", 2], ["topaz_1", 1]],
		"lines": ["Are you an adventurer? Have you killed a dragon?", "I'm not scared of ghosts. Much.", "Mum says not to go past the lanterns."]},
	# --- the elves: guards with blades and longbows, and the sages who lead.
	"bladewarden": {"title": "Bladewarden", "carry": "katana", "people": "elf",
		"wears": [{"l": "chest", "s": "layers/chest_leather", "t": Color(0.75, 0.95, 0.8)}, {"l": "boots", "s": "layers/boots_leather", "t": Color(0.8, 0.95, 0.85)}],
		"fetch": [["mana_flower", 3], ["feather", 4]], "cull": true, "night_watch": true,
		"pays": [["health_potion", 2], ["@gear", 1], ["mana_potion", 2]],
		"lines": ["Our blades are thin so they leave no scar on the wood.", "Walk softly under the old trees, outsider.", "The forest told us you were coming."]},
	"longbow_warden": {"title": "Longbow Warden", "carry": "bow", "people": "elf",
		"wears": [{"l": "chest", "s": "layers/chest_leather", "t": Color(0.7, 0.9, 0.75)}, {"l": "helmet", "s": "layers/hood", "t": Color(0.55, 0.75, 0.6)}],
		"fetch": [["feather", 6], ["oak_wood", 6]], "cull": true, "night_watch": true,
		"pays": [["jerky", 4], ["might_elixir", 1], ["@gear", 1]],
		"lines": ["I can split a falling leaf at two hundred paces.", "Nothing crosses the tree line unseen.", "Strangers keep to the paths. The paths are watched."]},
	"high_sage": {"title": "High Sage", "carry": "staff", "people": "elf", "fetch": [["mana_flower", 4], ["enchanted_dust", 2], ["heartwood", 1]], "cull": true, "slow": true,
		"pays": [["@gear", 2], ["enchanted_dust", 4], ["mana_potion", 3], ["treasure_map", 1]],
		"lines": ["We counted the years before your grandfathers' grandfathers were born.", "The Heart beats slower every century. We listen.",
			"This village answers to the old trees, and the old trees answer to me."]},
	# --- the dwarves: hold guards with axes, and the thane who leads.
	"hold_guard": {"title": "Hold Guard", "carry": "axe", "people": "dwarf",
		"wears": [{"l": "helmet", "s": "layers/helmet_plate_2", "t": Color(0.66, 0.6, 0.52)}, {"l": "chest", "s": "layers/chest_plate_2", "t": Color(0.66, 0.6, 0.52)},
			{"l": "boots", "s": "layers/boots_plate", "t": Color(0.7, 0.66, 0.6)}], "fetch": [["iron_ingot", 3], ["coal", 8]], "cull": true, "night_watch": true,
		"pays": [["iron_ingot", 3], ["might_elixir", 1], ["@gear", 1]],
		"lines": ["Stone remembers. So do we.", "Mind the forge, it bites.", "No husk has ever broken a dwarf door. Not one."]},
	"thane": {"title": "Thane", "carry": "greatsword", "people": "dwarf",
		"wears": [{"l": "chest", "s": "layers/chest_plate_3", "t": Color(1.0, 0.86, 0.6)}, {"l": "helmet", "s": "layers/helmet_plate_3", "t": Color(1.0, 0.86, 0.6)}],
		"fetch": [["gold_ingot", 2], ["iron_ingot", 6], ["heartstone", 1]], "cull": true, "slow": true,
		"pays": [["@gear", 2], ["gold_ingot", 2], ["dungeon_key", 1], ["heart_shard", 1]],
		"lines": ["My hold has stood nine hundred winters. It will stand nine hundred more.", "Bring me good iron and I'll make you a friend of the hold.",
			"Deep under us the Heart is hot. We dig toward it. Carefully."]},
	# --- the crown: a king who rarely visits, the royal household, and guards.
	"king": {"title": "King", "carry": "sword", "people": "human",
		"wears": [{"l": "helmet", "s": "layers/helmet_crown", "t": Color.WHITE}, {"l": "chest", "s": "layers/chest_plate_3", "t": Color(1.0, 0.85, 0.5)},
			{"l": "cape", "s": "layers/cape", "t": Color(0.7, 0.15, 0.2)}], "fetch": [["gold_ingot", 4], ["heart_shard", 1]], "cull": true, "slow": true,
		"pays": [["@gear", 3], ["gold_ingot", 4], ["treasure_map", 2]],
		"lines": ["We ride from village to village. The people must see their king.", "The realm is wide and the night is long. Serve it well.",
			"Kneel if you like. I prefer a strong arm to a bent knee."]},
	"royal": {"title": "Royal", "carry": "", "people": "human",
		"wears": [{"l": "cape", "s": "layers/cape", "t": Color(0.35, 0.3, 0.7)}], "fetch": [["sweet_roll", 3], ["mana_flower", 3]], "slow": true,
		"pays": [["@gear", 2], ["gold_ingot", 1], ["custard_tart", 3]],
		"lines": ["Father says the villages are the realm's true walls.", "The castle is cold. I like the market better.", "You've the look of someone who's seen the Voidscar."]},
	"royal_guard": {"title": "Royal Guard", "carry": "halberd", "people": "human",
		"wears": [{"l": "helmet", "s": "layers/helmet_plate_3", "t": Color(1.0, 0.9, 0.6)}, {"l": "chest", "s": "layers/chest_plate_3", "t": Color(1.0, 0.9, 0.6)},
			{"l": "boots", "s": "layers/boots_plate", "t": Color(0.9, 0.8, 0.55)}], "fetch": [["iron_ingot", 4], ["bandage", 4]], "cull": true, "night_watch": true,
		"pays": [["@gear", 2], ["health_potion", 3], ["dungeon_key", 1]],
		"lines": ["Keep your distance from the crown.", "The castle gate opens for the king alone.", "We are sworn to the realm, not to the man. Usually they're the same."]},
}
## Ordinary trades, any of which a villager might follow.
const TRADES: Array[String] = ["farmer", "woodcutter", "fisher", "miner", "hunter", "herbalist", "baker", "elder", "child"]
## Which trades each people favours.
const PEOPLE_TRADES := {
	"human": TRADES,
	"elf": ["herbalist", "hunter", "fisher", "farmer", "baker", "child"],
	"dwarf": ["miner", "miner", "baker", "hunter", "farmer", "elder", "child"],
}
## Who keeps a village of each people: its guards and its leader, by index.
const KEEPERS := {
	"human": ["guard", "guard", "elder"],
	"elf": ["bladewarden", "longbow_warden", "high_sage"],
	"dwarf": ["hold_guard", "hold_guard", "thane"],
}
## What each trade tends to wear (indices into Appearance's lists).
const WEAR := {
	"farmer": {"hat": [3, 2], "neck": [1]}, "woodcutter": {"hat": [9, 8], "neck": [1]}, "fisher": {"hat": [9, 3, 10], "neck": [1]},
	"miner": {"hat": [8, 2], "neck": [5]}, "hunter": {"hat": [7], "cape": [1, 3], "neck": [2]}, "herbalist": {"hat": [5, 1], "neck": [3, 4]},
	"baker": {"hat": [2], "neck": [3]}, "guard": {"cape": [1, 2], "neck": [5]}, "elder": {"hat": [1, 4], "neck": [3, 4], "cape": [2]},
	"child": {"hat": [5, 9]},
}
## How each people dresses, as indices into Appearance's lists: the
## colours they weave and dye (humans in plain homespun, elves in greens,
## whites and sky, dwarves in forge reds, ochre and leather), the garments
## they cut, and what they add over them. "beard" is how often a grown
## one is bearded, from "beards".
const PEOPLE_DRESS := {
	"human": {"clothes": [0, 0, 1, 3, 7, 10, 11, 15, 16], "trousers": [0, 1, 1, 4, 8, 11], "outfit": [0, 0, 0, 2, 4, 6],
		"dye": [0, 1, 2, 9, 10, 11], "beard": 0.3, "beards": [1, 2, 3, 6, 7]},
	"elf": {"clothes": [2, 6, 8, 11, 13, 17], "trousers": [4, 6, 7], "outfit": [1, 3, 5, 0],
		"dye": [1, 2, 4, 7], "hat": [5, 6], "hat_chance": 0.3, "cape": [2], "cape_chance": 0.25, "beard": 0.0, "beards": [0]},
	"dwarf": {"clothes": [1, 7, 10, 12, 16], "trousers": [1, 2, 5, 8, 10], "outfit": [0, 4, 2],
		"dye": [0, 6, 9, 10], "neck": [2, 5], "neck_chance": 0.35, "beard": 0.85, "beards": [3, 4, 5, 8]},
}
## Garments that set a role apart, whatever the people: elders in robes
## (dwarf elders in long coats), children in plain tunics.
const ROLE_OUTFIT := {"elder": 1, "high_sage": 1, "thane": 3, "child": 0, "royal": 3, "king": 3}


static func _pick(random: RandomNumberGenerator, list: Array) -> int:
	return int(list[random.randi() % list.size()])


## Shared remarks, by the hour.
const MORNING: Array[String] = ["Morning. Mind the mud.", "Up early? Good. Work's waiting.", "The night's done. We made it again."]
const DUSK: Array[String] = ["Getting dark. Best be indoors soon.", "Lanterns are lit. Stay close.", "Hear that? Probably nothing."]
const NIGHT: Array[String] = ["What are you doing out? Get inside!", "Keep your voice down.", "They're out there. Can you hear them?"]


## Rolls one villager of a village: name, trade, look. The same village
## always has the same people.
static func make(village: Vector2i, index: int, world_seed: int, people: String = "human", job_override: String = "") -> Dictionary:
	var random := RandomNumberGenerator.new()
	random.seed = hash(Vector4i(village.x, village.y, index, world_seed + 17))
	var jobs: Array = PEOPLE_TRADES.get(people, TRADES)
	# The first few keep the village (guards, then its leader); the rest
	# follow their own trades.
	var keepers: Array = KEEPERS.get(people, KEEPERS["human"])
	var job: String = job_override if job_override != "" else str(keepers[index]) if index < keepers.size() else jobs[random.randi() % jobs.size()]
	# Elves live among elves and dwarves among dwarves; humans share their
	# villages with everyone.
	var race := _pick_race(random)
	if people != "human" and random.randf() < 0.85:
		race = people
	elif JOBS[job].get("people", "") == "human":
		race = "human"
	var look := Appearance.for_race(race)
	for row in Appearance.OPTIONS:
		if row[0] in ["hair", "clothes", "trousers", "eyes"]:
			look[row[0]] = random.randi() % Appearance.list(row[2]).size()
	if race in ["human", "elf", "dwarf"]:
		look["skin"] = PLAIN_SKINS[random.randi() % PLAIN_SKINS.size()]
	if random.randf() < 0.85:
		var styles := Appearance.styles(race, "hair_style")
		look["hair_style"] = styles[random.randi() % styles.size()]
	# Dressed as their people dress.
	var dress: Dictionary = PEOPLE_DRESS.get(people, PEOPLE_DRESS["human"])
	look["clothes"] = _pick(random, dress["clothes"])
	look["trousers"] = _pick(random, dress["trousers"])
	look["outfit"] = _pick(random, dress["outfit"])
	if ROLE_OUTFIT.has(job):
		look["outfit"] = 3 if job == "elder" and people == "dwarf" else int(ROLE_OUTFIT[job])
	if dress.has("hat") and random.randf() < float(dress["hat_chance"]):
		look["hat"] = _pick(random, dress["hat"])
	if dress.has("cape") and random.randf() < float(dress["cape_chance"]):
		look["cape"] = _pick(random, dress["cape"])
	if dress.has("neck") and random.randf() < float(dress["neck_chance"]):
		look["neck"] = _pick(random, dress["neck"])
	if job != "child" and random.randf() < float(dress["beard"]):
		look["beard"] = _pick(random, dress["beards"])
	if job == "elder":
		look["hair"] = 4
	# Dressed for the work: a hat, maybe something round the neck.
	var wear: Dictionary = WEAR.get(job, {})
	if wear.has("hat") and random.randf() < 0.75:
		look["hat"] = (wear["hat"] as Array)[random.randi() % (wear["hat"] as Array).size()]
	if wear.has("neck") and random.randf() < 0.5:
		look["neck"] = (wear["neck"] as Array)[random.randi() % (wear["neck"] as Array).size()]
	if wear.has("cape") and random.randf() < 0.5:
		look["cape"] = (wear["cape"] as Array)[random.randi() % (wear["cape"] as Array).size()]
	if random.randf() < 0.12:
		look["accessory"] = [1, 3, 4, 5][random.randi() % 4]
	look["dye"] = _pick(random, dress["dye"])
	look["height"] = clampi(int(look.get("height", 2)) + random.randi_range(-1, 1), 0, Appearance.HEIGHTS.size() - 1)
	look["build"] = random.randi() % Appearance.BUILDS.size()
	# Names step through the list from a village's own start, so no two
	# neighbours share one.
	var first := posmod(hash(Vector3i(village.x, village.y, world_seed)), NAMES.size())
	return {"name": NAMES[(first + index * 7) % NAMES.size()], "job": job, "look": look, "key": "villager:%d,%d:%d" % [village.x, village.y, index]}


static func _pick_race(random: RandomNumberGenerator) -> String:
	var total := 0.0
	for race: String in RACES:
		total += RACES[race]
	var roll := random.randf() * total
	for race: String in RACES:
		roll -= RACES[race]
		if roll <= 0.0 and Appearance.RACES.has(race):
			return race
	return "human"


## What people say about each kind of place.
const RUMOURS := {
	"graveyard": "There's a graveyard %s of here. Go near and the dead climb out.",
	"boss": "Something huge waits in an arena %s of here. Leave it be.",
	"dojo": "A master lives in a dojo %s of here. Teaches the old fighting ways, for a price.",
	"dungeon": "There's a sealed crypt %s of here. You'll want a key.",
	"lair": "A lair %s of here. Ancient things sleep in it.",
	"cave": "There's a cave %s of here. Ore down there, and worse.",
	"portal": "A tear in the world opened %s of here. Things come through.",
	"library": "An old library stands %s of here. Full of dust and secrets.",
	"merchant": "A trader camps %s of here. Rare wares, rarer prices.",
	"shrine": "There's a shrine %s of here. Pray and you'll feel stronger.",
	"waystone": "A waystone stands %s of here. Wake it and you can travel back.",
	"watchtower": "An old watchtower %s of here. Bandits used it once.",
	"henge": "Standing stones %s of here. Lay a hand on the capstone.",
	"farmstead": "There's a farmstead %s of here. Good folk.",
	"village": "Another village lies %s of here. Follow the road.",
	"ruin": "Ruins %s of here. Chests, if the husks left any.",
	"camp": "Somebody's camp lies %s of here. Abandoned. Nobody knows why.",
	"obelisk": "There's an obelisk %s of here. It hums at night.",
	"shipwreck": "A wreck washed up %s of here.",
	"altar": "The Altar of Magic lies %s of here, far out. Magic's taught there.",
}


## Something to say when spoken to: about the hour, their work, or what
## lies near.
static func line(job: String, hour: String, rumours: Array[String]) -> String:
	var options: Array[String] = []
	options.append_array(JOBS[job]["lines"])
	options.append_array(rumours)
	options.append_array(rumours)
	match hour:
		"morning":
			options.append_array(MORNING)
		"dusk":
			options.append_array(DUSK)
		"night":
			options.append_array(NIGHT)
	return options.pick_random()


## A short remark said aloud as the player passes.
static func passing_remark(job: String, _name: String, friend: bool) -> String:
	var options: Array[String] = ["Hello there.", "Safe roads.", "Hm?", "Busy day.", "Nice weather. For once."]
	if friend:
		options.append_array(["Good to see you again!", "Back so soon, friend?", "Thanks again for the help."])
	if job == "child":
		options = ["Hi!", "Watch this!", "Are you strong?", "Tag, you're it!"]
	if job in ["guard", "hold_guard", "royal_guard", "bladewarden", "longbow_warden"]:
		options.append_array(["Move along.", "Eyes open out there."])
	return options.pick_random()

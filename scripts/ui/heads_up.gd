class_name HeadsUp
extends Node
## Three small heads-ups that save a trip to a menu:
##
##   * Bag nearly full (Settings > Interface, on by default): once the bag
##     is down to its last BAG_SPACES free spaces, a banner says so before
##     loot starts being left on the ground. It speaks again only after
##     the bag has been cleared out a little.
##   * Ready to craft: the recipe pinned to the tracker gets a banner and a
##     chime the moment the bag, the satchel and your chests nearby hold
##     everything it needs. Nothing is said for a recipe that was already
##     ready when it was pinned or when the game was loaded.
##   * Rare fish biting (Settings > Interface, on by default): when the
##     weather or the hour turns right for a rare fish of the Fishing
##     Journal you have the skill for and have not caught yet, and you
##     carry a rod, a banner says it is biting now. Fish that keep to one
##     kind of water are told while fishing, under the float (see the HUD).

## Free spaces left in the bag when the warning is given.
const BAG_SPACES := 10
## Free spaces again before a second warning can be given.
const BAG_CLEARED := BAG_SPACES + 5
## Seconds between looks at the pinned recipe (chests change too, so the
## bag's own signal is not enough).
const LOOK_EVERY := 0.5

var _player: Player
var _bag_warned := false
## The pinned recipe at the last look, and whether it could be made then.
var _pin_seen := ""
var _pin_ready := false
var _look_left := 0.0
## Seconds between looks at the weather and hour for the rare fish.
const FISH_EVERY := 3.0
## The timed rare fish biting at the last look.
var _fish_seen: Array[String] = []
var _fish_left := 0.0
## False until the first look, so loading a save says nothing.
var _settled := false


func setup(player: Player) -> void:
	_player = player
	# A bag that is already nearly full when the game loads is not news.
	_bag_warned = player.inventory.free_slots() <= BAG_SPACES
	player.inventory.changed.connect(check_bag)


## Gives the bag warning when the free spaces first run low.
func check_bag() -> void:
	var free := _player.inventory.free_slots()
	if not _settled:
		_bag_warned = free <= BAG_SPACES
		return
	if free >= BAG_CLEARED:
		_bag_warned = false
	elif free <= BAG_SPACES and not _bag_warned:
		_bag_warned = true
		if GameSettings.bag_warning:
			Events.announcement.emit("BAG NEARLY FULL", "%d space%s left. Junk sells to any merchant, and To chests in the bag puts things away when a chest is near." % [free, "" if free == 1 else "s"])
			Audio.play_note("ui_click", 0.8, -14.0)


func _process(delta: float) -> void:
	if _player == null:
		return
	_look_left -= delta
	if _look_left > 0.0:
		return
	_look_left = LOOK_EVERY
	if not _settled:
		_settled = true
		_bag_warned = _player.inventory.free_slots() <= BAG_SPACES
		_fish_seen = FishJournal.timed_now(FishJournal.sky_at(_player), _player.professions.level("fishing"))
	check_pin()
	_fish_left -= LOOK_EVERY
	if _fish_left <= 0.0:
		_fish_left = FISH_EVERY
		check_fish()


## Looks at the weather and hour; returns the rare fish told of (if any).
func check_fish() -> Array[String]:
	var now := FishJournal.timed_now(FishJournal.sky_at(_player), _player.professions.level("fishing"))
	var fresh: Array[String] = []
	for id: String in now:
		if not id in _fish_seen and not caught(id):
			fresh.append(id)
	_fish_seen = now
	if fresh.is_empty() or not GameSettings.fish_hints or _player.equipment.tool("rod") == null:
		fresh.clear()
		return fresh
	var detail := "%s are biting now, in any water. The Fishing Journal says where each one bites." % FishJournal.names_of(fresh)
	if fresh.size() == 1:
		detail = "%s is biting now, in any water. %s" % [FishJournal.names_of(fresh), FishJournal.hint(fresh[0])]
	Events.announcement.emit("RARE FISH BITING", detail)
	Audio.play_note("ui_click", 1.4, -12.0)
	return fresh


## Whether a fish is already in the Fishing Journal.
func caught(fish_id: String) -> bool:
	var codex: Node = _player.get_parent().get_node_or_null("Codex") if _player.get_parent() else null
	if codex == null or not "caught" in codex:
		return false
	return int((codex.get("caught") as Dictionary).get(fish_id, 0)) > 0


## Looks at the pinned recipe; returns whether the banner was given.
func check_pin() -> bool:
	var id := _player.pinned_recipe
	if id != _pin_seen:
		_pin_seen = id
		_pin_ready = pin_ready(_player)
		return false
	var now := pin_ready(_player)
	var news: bool = now and not _pin_ready
	_pin_ready = now
	if not news:
		return false
	var recipe := RecipeDB.find(id)
	var made_id: String = recipe.get("equipment", recipe.get("item", ""))
	var name_of := str(ItemDB.ITEMS.get(made_id, {}).get("name", "your pinned recipe"))
	var table := "" if recipe["id"] in RecipeDB.NO_TABLE or _player.near_crafting_table() or Crafting._needs_no_table(_player, recipe) else " Take it to a crafting table."
	Events.announcement.emit("READY TO CRAFT", "You have everything for %s.%s" % [name_of, table])
	Audio.play("level_up", -14.0, 0.2)
	return true


## Whether the bag, the satchel and nearby chests hold all the pinned
## recipe takes (its skill and table are not asked about here).
static func pin_ready(player: Player) -> bool:
	if player.pinned_recipe == "":
		return false
	var recipe := RecipeDB.find(player.pinned_recipe)
	if recipe.is_empty():
		return false
	var inputs := Crafting.inputs_for(player, recipe)
	for item_id: String in inputs:
		if Stash.available(player, item_id) < int(inputs[item_id]):
			return false
	return true

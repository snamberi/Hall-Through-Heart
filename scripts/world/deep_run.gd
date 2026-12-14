class_name DeepRun
extends Node2D
## One floor of a Heartdeep run: counts what is left alive, and when the
## floor is clear opens the stairs down, the way out, and (every fifth
## floor) the hoard. A small cache waits on every other floor.

var rooms: Array = []          # [{"rect": Rect2i, "enemies": []}]
var boss: Enemy
var at_floor := 1
var level := 1
var boss_id := ""

var _room: Room
var _player: Player
var _deep: HeartDeep
var _done := false
var _layer: CanvasLayer
var _label: Label


func setup(room: Room, player: Player, deep: HeartDeep) -> void:
	_room = room
	_player = player
	_deep = deep


func _ready() -> void:
	_layer = CanvasLayer.new()
	_layer.layer = 5
	add_child(_layer)
	_label = UITheme.strong("", 20, UITheme.GOLD)
	_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_label.add_theme_color_override("font_outline_color", Color(0.02, 0.02, 0.04, 0.9))
	_label.add_theme_constant_override("outline_size", 6)
	_label.anchor_left = 0.5
	_label.anchor_right = 0.5
	_label.offset_left = -360.0
	_label.offset_right = 360.0
	_label.offset_top = 128.0
	_label.offset_bottom = 156.0
	_layer.add_child(_label)


func _physics_process(_delta: float) -> void:
	if _done or _player.is_dead():
		return
	var alive := 0
	for info: Dictionary in rooms:
		for enemy: Variant in info["enemies"]:
			if is_instance_valid(enemy) and not enemy.health.is_dead():
				alive += 1
	_label.text = "Heartdeep floor %d   ·   %d left   ·   deepest %d" % [at_floor, alive, _deep.best_floor]
	if alive == 0:
		_finish()


func _finish() -> void:
	_done = true
	var record := _deep.floor_cleared(at_floor)
	var last: Dictionary = rooms[-1]
	var center: Vector2 = _room.cell_position((last["rect"] as Rect2i).get_center())
	LightPillar.spawn(_room, center, Color(1.0, 0.3, 0.4))
	var hoard := HeartDeep.is_hoard_floor(at_floor)
	Events.announcement.emit("FLOOR %d CLEARED" % at_floor, "%s%s" % [
		"A new deepest floor  ·  " if record else "", "the hoard is open, and the stairs go down" if hoard else "the stairs go down"])
	_label.text = "Floor %d cleared   ·   deepest %d" % [at_floor, _deep.best_floor]
	_player.inventory.add_gold(int(18 * level * (1.0 + 0.06 * at_floor) * (3.0 if hoard else 1.0)))
	var items: Array = _hoard() if hoard else _cache()
	var chest := Prop.create(Prop.Art.CHEST, center + Vector2(0, -40), 12.0, "Open the hoard" if hoard else "Open the cache")
	chest.set_chest_grade(3 if hoard else 1)
	chest.on_interact = func(_p: Player) -> void:
		chest.set_art(Prop.Art.CHEST_OPEN)
		Events.loot_opened.emit({"items": items, "title": "Heartdeep hoard, floor %d" % at_floor if hoard else "Heartdeep cache", "take_only": true})
	_room.add_prop(chest)
	var down := Prop.create(Prop.Art.LADDER, center + Vector2(-60, 40), 0.0, "Go down to floor %d" % (at_floor + 1), func(_p: Player) -> void: _deep.descend())
	down.add_light(0.8, 1.4, Color(1.0, 0.35, 0.45))
	_room.add_prop(down)
	_room.add_prop(Prop.create(Prop.Art.PORTAL, center + Vector2(60, 40), 0.0, "Climb out of the Heartdeep", func(_p: Player) -> void:
		(_player.get_parent().get_node("Instances") as Instances).leave()))


## A plain floor's cache: one piece of gear and now and then a shard.
func _cache() -> Array:
	var items: Array = []
	var rarity := 4 if randf() < minf(0.15 + 0.01 * at_floor, 0.6) else 3
	items.append(LootGenerator.make_equipment(level, rarity).to_dict())
	if randf() < 0.2:
		items.append(Item.create("heart_shard").to_dict())
	if randf() < 0.15:
		items.append(Item.create(LootGenerator.random_rune()).to_dict())
	return items


## Every fifth floor: gear that grows rarer and more plentiful with depth,
## Heart and Rift Shards, runes, and the rare finds of the deep.
func _hoard() -> Array:
	var items: Array = []
	@warning_ignore("integer_division")
	var pieces := mini(3 + at_floor / 10, 7)
	var mythic := minf(0.04 + 0.006 * at_floor, 0.5)
	var legendary := minf(0.3 + 0.02 * at_floor, 0.9)
	for index in pieces:
		var roll := randf()
		var rarity := 5 if roll < mythic else (4 if roll < mythic + legendary else 3)
		if index != 0 or boss_id == "" or not _player.boss_rewards.reserve_first_weapon(boss_id, level, rarity):
			items.append(LootGenerator.make_equipment(level, rarity).to_dict())
	@warning_ignore("integer_division")
	items.append(Item.create("heart_shard", 1 + at_floor / 10).to_dict())
	@warning_ignore("integer_division")
	items.append(Item.create("rift_shard", 2 + at_floor / 5).to_dict())
	for rune in (2 if at_floor >= 20 else 1):
		items.append(Item.create(LootGenerator.random_rune()).to_dict())
	if randf() < 0.5:
		items.append(Item.create(Gems.random_gem(level)).to_dict())
	if randf() < minf(0.1 + 0.01 * at_floor, 0.6):
		items.append(LootGenerator.make_unique(level).to_dict())
	if randf() < 0.25:
		items.append(LootGenerator.make_set_piece(level).to_dict())
	if randf() < minf(0.02 + 0.002 * at_floor, 0.15):
		items.append(Item.create("orb_of_awakening").to_dict())
	# Far down, now and then, the bag with no bottom.
	if at_floor >= 30 and randf() < 0.1 and not _player.inventory.satchel and _player.inventory.count_of("bottomless_satchel") == 0:
		items.append(Item.create("bottomless_satchel").to_dict())
	return items

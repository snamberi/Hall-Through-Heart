class_name DiceMenu
extends GameMenu
## The dice table: Hearth Dice (TavernDice) with a villager. Pick a stake
## and roll; click the dice to keep, roll the rest once (or stand); then the
## villager takes their turn and the better hand takes the pot. Each
## villager plays a few games a day, and every third win in a row earns a
## small prize from their table.

## The villager across the table.
var npc: Npc
## Games played today: villager key -> {"day": int, "games": int}.
var games: Dictionary = {}
## Wins in a row, at any table (a loss ends it; a draw doesn't).
var streak := 0
## All-time record: games won, lost and drawn, and gold won less gold lost.
var record := {"won": 0, "lost": 0, "drawn": 0, "net": 0}

var _phase := "stake"
var _stake := 0
var _hand: Array[int] = []
var _keep: Array = []
var _random := RandomNumberGenerator.new()
## Whose table the dice on show are from.
var _table_of := ""

var _title: Label
var _who: Label
var _left: Label
var _stake_row: HBoxContainer
var _mine: Array[DieView] = []
var _theirs: Array[DieView] = []
var _my_hand: Label
var _their_hand: Label
var _buttons: HBoxContainer
var _message: Label
var _streak_label: Label


func _build() -> void:
	content.add_theme_constant_override("separation", 10)
	SaveGame.register("tavern_dice", self)
	_random.randomize()
	_title = UITheme.heading("", 28)
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(_title)
	_who = UITheme.label("", 14, UITheme.DIM)
	_who.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(_who)
	var rules := UITheme.paragraph("Five dice each. Roll, click the dice you keep, and roll the rest once. The better hand takes the pot.", 620.0, 14, UITheme.TEXT)
	rules.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(rules)
	var ranks := UITheme.paragraph("Five of a kind  >  four  >  full house  >  straight  >  three  >  two pairs  >  a pair", 620.0, 13, UITheme.DIM)
	ranks.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(ranks)
	content.add_child(UITheme.rule())
	_their_hand = _row_heading("Their dice")
	_theirs = _dice_row(false)
	_my_hand = _row_heading("Your dice")
	_mine = _dice_row(true)
	content.add_child(UITheme.rule())
	_stake_row = HBoxContainer.new()
	_stake_row.alignment = BoxContainer.ALIGNMENT_CENTER
	_stake_row.add_theme_constant_override("separation", 10)
	content.add_child(_stake_row)
	_buttons = HBoxContainer.new()
	_buttons.alignment = BoxContainer.ALIGNMENT_CENTER
	_buttons.add_theme_constant_override("separation", 10)
	content.add_child(_buttons)
	_message = UITheme.label("", 15, UITheme.TEXT)
	_message.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_message.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_message.custom_minimum_size = Vector2(620, 0)
	content.add_child(_message)
	var foot := HBoxContainer.new()
	foot.add_theme_constant_override("separation", 18)
	foot.alignment = BoxContainer.ALIGNMENT_CENTER
	content.add_child(foot)
	_left = UITheme.label("", 13, UITheme.DIM)
	foot.add_child(_left)
	_streak_label = UITheme.label("", 13, UITheme.GOLD)
	foot.add_child(_streak_label)
	# Leaving in the middle of a game stands on the dice you have.
	visibility_changed.connect(func() -> void:
		if not is_visible_in_tree() and _phase == "hold":
			_finish()
	)


func _row_heading(text: String) -> Label:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	content.add_child(row)
	var name_label := UITheme.strong(text, 15)
	name_label.custom_minimum_size = Vector2(110, 0)
	row.add_child(name_label)
	var hand := UITheme.label("", 15, UITheme.GOLD)
	row.add_child(hand)
	return hand


func _dice_row(clickable: bool) -> Array[DieView]:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 12)
	content.add_child(row)
	var views: Array[DieView] = []
	for i in TavernDice.DICE:
		var die := DieView.new()
		if clickable:
			var index := i
			die.clicked.connect(func() -> void: _toggle(index))
		row.add_child(die)
		views.append(die)
	return views


func _world_level() -> int:
	var world: World = player.get_parent().get_node_or_null("World")
	if world == null or npc == null:
		return player.leveling.level
	var at: Vector2 = npc.square if npc.square != Vector2.ZERO else npc.global_position
	return world.generator.enemy_level_at(world.world_to_cell(at))


func _tier() -> int:
	return TavernDice.tier_for(_world_level())


func _day() -> int:
	var night: DayNight = player.get_parent().get_node_or_null("DayNight")
	return night.day if night else 1


## Games this villager will still play with you today.
func games_left(who: Npc) -> int:
	var entry: Dictionary = games.get(who.villager_key, {})
	if int(entry.get("day", -1)) != _day():
		return TavernDice.GAMES_A_DAY
	return maxi(TavernDice.GAMES_A_DAY - int(entry.get("games", 0)), 0)


## Whether a villager sits down to dice now: grown-ups only, after the
## day's work (dusk and night), or at any hour once their village has an inn.
## "" if they will; otherwise why not.
static func plays_now(who: Npc, by: Player) -> String:
	if who == null or who.villager_name == "" or VillagerLife.JOBS.get(who.job, {}).get("small", false) or who.job == "child":
		return "Dice are for grown-ups."
	var projects: VillageProjects = by.get_parent().get_node_or_null("VillageProjects")
	var world: World = by.get_parent().get_node_or_null("World")
	if projects and world and who.square != Vector2.ZERO and projects.has(world.world_to_cell(who.square), "inn"):
		return ""
	var night: DayNight = by.get_parent().get_node_or_null("DayNight")
	if night == null or night.time > 0.62 or night.is_night() or night.is_night_outside():
		return ""
	return "Villagers play dice after work, at dusk and at night, or any time once the village has an inn."


func refresh() -> void:
	if npc == null or not is_instance_valid(npc):
		return
	var tier: Dictionary = TavernDice.TIERS[_tier()]
	_title.text = "HEARTH DICE WITH %s" % npc.villager_name.to_upper()
	_who.text = "%s: %s" % [tier["name"], tier["title"]]
	if _table_of != npc.villager_key:
		# A new table: clear the last one's dice. A game left half played
		# at the old one (the window closed under it) is called off.
		if _phase == "hold":
			player.inventory.add_gold(_stake)
			var entry: Dictionary = games.get(_table_of, {})
			if not entry.is_empty():
				entry["games"] = maxi(int(entry.get("games", 1)) - 1, 0)
		_table_of = npc.villager_key
		_hand = []
		_keep = []
		_phase = "stake"
		_message.text = ""
	if _phase == "done":
		_phase = "stake"
	_fill()


func _fill() -> void:
	for child in _stake_row.get_children() + _buttons.get_children():
		child.queue_free()
	var left := games_left(npc)
	_left.text = "%d of %d games left with %s today  ·  %s gold" % [left, TavernDice.GAMES_A_DAY, npc.villager_name, InventoryMenu._thousands(player.inventory.gold)]
	_streak_label.text = "Wins in a row: %d" % streak if streak > 0 else ""
	for die in _mine:
		die.kept = false
		die.can_click = _phase == "hold"
	for i in _keep:
		_mine[i].kept = true
	match _phase:
		"stake":
			if _hand.is_empty():
				for die in _mine + _theirs:
					die.face = 0
				_my_hand.text = ""
				_their_hand.text = ""
			if left <= 0:
				_stake_row.add_child(UITheme.label("\"That's enough dice for one day. Come back tomorrow.\"", 15, UITheme.DIM))
			else:
				_stake_row.add_child(UITheme.label("Stake:", 15, UITheme.TEXT))
				for amount: int in TavernDice.stakes(_world_level()):
					var stake := amount
					var button := UITheme.button("%d gold" % stake, func() -> void: _start(stake), 100.0)
					button.disabled = player.inventory.gold < stake
					if button.disabled:
						button.tooltip_text = "You don't have %d gold." % stake
					_stake_row.add_child(button)
		"hold":
			_buttons.add_child(UITheme.button("Roll the rest" if not _keep.is_empty() else "Roll them all", _roll_again, 160.0))
			_buttons.add_child(UITheme.button("Stand", _finish, 110.0))
	_buttons.add_child(UITheme.button("Leave the table", func() -> void:
		player.get_parent().get_node("Menus").close()
	, 150.0))


func _start(stake: int) -> void:
	if _phase != "stake" or games_left(npc) <= 0 or player.inventory.gold < stake:
		return
	_stake = stake
	player.inventory.add_gold(-stake)
	var entry: Dictionary = games.get(npc.villager_key, {})
	if int(entry.get("day", -1)) != _day():
		entry = {"day": _day(), "games": 0}
	entry["games"] = int(entry["games"]) + 1
	games[npc.villager_key] = entry
	SaveGame.request_save()
	_hand = TavernDice.roll(TavernDice.DICE, _random)
	_keep = []
	for die in _theirs:
		die.face = 0
	_their_hand.text = ""
	_show_mine()
	_phase = "hold"
	_message.text = "Click the dice you want to keep, then roll the rest or stand. %d gold in the pot from each of you." % stake
	_fill()


func _show_mine() -> void:
	for i in _hand.size():
		if not i in _keep:
			_mine[i].tumble(_hand[i])
	_my_hand.text = TavernDice.hand_name(_hand)


func _toggle(index: int) -> void:
	if _phase != "hold":
		return
	if index in _keep:
		_keep.erase(index)
	else:
		_keep.append(index)
	_fill()


func _roll_again() -> void:
	if _phase != "hold":
		return
	_hand = TavernDice.reroll(_hand, _keep, _random)
	_show_mine()
	_finish()


## The villager's turn, and who takes the pot.
func _finish() -> void:
	if _phase != "hold":
		return
	_phase = "done"
	_keep = []
	var tier := _tier()
	var mine := TavernDice.score(_hand)
	var turn := TavernDice.villager_turn(tier, mine, _random)
	var theirs: Array[int] = turn["hand"]
	for i in theirs.size():
		_theirs[i].tumble(theirs[i])
	_their_hand.text = TavernDice.hand_name(theirs)
	var rolled := int(turn["rolls"])
	var how := "%s kept their first roll." % npc.villager_name if rolled == 0 else "%s rolled again%s." % [npc.villager_name, "" if rolled == 1 else " twice"]
	var outcome := TavernDice.compare(mine, TavernDice.score(theirs))
	var text := ""
	if outcome > 0:
		player.inventory.add_gold(_stake * 2)
		record["won"] = int(record["won"]) + 1
		record["net"] = int(record["net"]) + _stake
		streak += 1
		text = "%s  %s beats %s: you win %d gold." % [how, TavernDice.hand_name(_hand), TavernDice.hand_name(theirs).to_lower(), _stake]
		npc.say(["Lucky throw!", "Again tomorrow, then.", "Hah, well played."][_random.randi() % 3], 2.5)
		if streak % TavernDice.PRIZE_STREAK == 0:
			text += " " + _give_prize(tier)
	elif outcome < 0:
		record["lost"] = int(record["lost"]) + 1
		record["net"] = int(record["net"]) - _stake
		streak = 0
		text = "%s  %s beats %s: %s takes the pot." % [how, TavernDice.hand_name(theirs), TavernDice.hand_name(_hand).to_lower(), npc.villager_name]
		npc.say(["The dice like me today.", "Better luck next time!", "Mine, I think."][_random.randi() % 3], 2.5)
	else:
		player.inventory.add_gold(_stake)
		record["drawn"] = int(record["drawn"]) + 1
		text = "%s  Both of you have %s, to the pip: you each take back your stake." % [how, TavernDice.hand_name(_hand).to_lower()]
	Chronicle.say(get_tree(), "speech", npc.villager_name, text)
	_message.text = text
	SaveGame.request_save()
	_phase = "stake"
	_fill()


func _give_prize(tier: int) -> String:
	var won := TavernDice.prize(tier, _random)
	var item := Item.create(won[0], int(won[1]))
	var called := "%s x%d" % [item.display_name(), item.count] if item.count > 1 else item.display_name()
	if not player.inventory.add(item):
		# No room: it goes down at your feet instead.
		var loot: Node = player.get_parent().get_node_or_null("Loot")
		if loot:
			loot.drop_item(item, player.global_position + Vector2(20, 0))
		return "%d wins in a row! Your bag is full, so %s sets %s down at your feet." % [streak, npc.villager_name, called]
	Events.rewards_given.emit("DICE PRIZE", "%d wins in a row against %s" % [streak, npc.villager_name], 0, 0, [item])
	return "%d wins in a row: %s hands you %s as a prize." % [streak, npc.villager_name, called]


func save_data() -> Dictionary:
	return {"games": games, "streak": streak, "record": record}


func load_data(data: Dictionary) -> void:
	games = {}
	var saved: Variant = data.get("games", {})
	if saved is Dictionary:
		for key: String in saved:
			var entry: Variant = saved[key]
			if entry is Dictionary:
				games[key] = {"day": int(entry.get("day", 0)), "games": int(entry.get("games", 0))}
	streak = int(data.get("streak", 0))
	var stored: Variant = data.get("record", {})
	record = {"won": 0, "lost": 0, "drawn": 0, "net": 0}
	if stored is Dictionary:
		for key: String in record:
			record[key] = int(stored.get(key, 0))


## One die on the table, drawn in the game's own way: an ink outline, a bone
## face lit from the upper left, dark pips. A kept die wears a gold ring.
class DieView:
	extends Control

	signal clicked

	const INK := Color("0c0a10")
	const FACE_LIGHT := Color("f0e6d4")
	const FACE := Color("d4c6ae")
	const FACE_SHADE := Color("a8987e")
	const PIP := Color("52483a")
	const SIDE := 54.0
	const PIPS := {
		1: [Vector2(0.5, 0.5)],
		2: [Vector2(0.27, 0.27), Vector2(0.73, 0.73)],
		3: [Vector2(0.27, 0.27), Vector2(0.5, 0.5), Vector2(0.73, 0.73)],
		4: [Vector2(0.27, 0.27), Vector2(0.73, 0.27), Vector2(0.27, 0.73), Vector2(0.73, 0.73)],
		5: [Vector2(0.27, 0.27), Vector2(0.73, 0.27), Vector2(0.5, 0.5), Vector2(0.27, 0.73), Vector2(0.73, 0.73)],
		6: [Vector2(0.27, 0.25), Vector2(0.73, 0.25), Vector2(0.27, 0.5), Vector2(0.73, 0.5), Vector2(0.27, 0.75), Vector2(0.73, 0.75)],
	}

	## 1 to 6, or 0 for no die yet.
	var face := 0:
		set(value):
			face = value
			queue_redraw()
	var kept := false:
		set(value):
			kept = value
			queue_redraw()
	var can_click := false:
		set(value):
			can_click = value
			mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if value else Control.CURSOR_ARROW
	var _tumbling := 0.0
	var _lands_on := 0
	var _turn_in := 0.0

	func _init() -> void:
		custom_minimum_size = Vector2(SIDE, SIDE) + Vector2(8, 8)
		mouse_filter = Control.MOUSE_FILTER_STOP

	## Spins through faces for a moment, then lands on `value`.
	func tumble(value: int) -> void:
		_lands_on = value
		_tumbling = 0.45 + randf() * 0.2
		set_process(true)

	func _process(delta: float) -> void:
		if _tumbling <= 0.0:
			set_process(false)
			return
		_tumbling -= delta
		_turn_in -= delta
		if _tumbling <= 0.0:
			face = _lands_on
		elif _turn_in <= 0.0:
			_turn_in = 0.06
			face = randi_range(1, 6)

	func _gui_input(event: InputEvent) -> void:
		if can_click and event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			clicked.emit()
			accept_event()

	func _draw() -> void:
		var box := Rect2(Vector2(4, 4), Vector2(SIDE, SIDE))
		if face == 0:
			draw_rect(box, Color(INK, 0.35))
			draw_rect(box, Color(FACE_SHADE, 0.35), false, 2.0)
			return
		if kept:
			draw_rect(box.grow(4), UITheme.GOLD)
		draw_rect(box, INK)
		var inner := box.grow(-2)
		draw_rect(inner, FACE)
		# Lit from the upper left: a light edge on top and left, shade on the right and below.
		draw_rect(Rect2(inner.position, Vector2(inner.size.x, 3)), FACE_LIGHT)
		draw_rect(Rect2(inner.position, Vector2(3, inner.size.y)), FACE_LIGHT)
		draw_rect(Rect2(inner.position + Vector2(0, inner.size.y - 4), Vector2(inner.size.x, 4)), FACE_SHADE)
		draw_rect(Rect2(inner.position + Vector2(inner.size.x - 4, 0), Vector2(4, inner.size.y)), FACE_SHADE)
		for spot: Vector2 in PIPS.get(face, []):
			var at := (inner.position + spot * inner.size).floor()
			draw_rect(Rect2(at - Vector2(4, 4), Vector2(8, 8)), PIP)

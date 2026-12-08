extends CanvasLayer
## On-screen player status: health, experience, stamina, level, and messages.

const EVIL_HEART := preload("res://scripts/ui/evil_heart.gd")
const PIXEL_DIGITS := preload("res://scripts/ui/pixel_digits.gd")
var _player: Player
var _banner_tween: Tween
var _sprint_tween: Tween
var _sprint_notice: Label

@onready var _health_bar: Control = $HealthBar
@onready var _xp_bar: Control = $XPBar
@onready var _stamina_bar: Control = $StaminaBar
@onready var _mana_bar: Control = $ManaBar
@onready var _level_label: Label = $LevelLabel
@onready var _points_label: Label = $PointsLabel
@onready var _banner: Label = $LevelUpBanner
@onready var _banner_detail: Label = $LevelUpBanner/Detail
@onready var _death_message: Label = $DeathMessage
@onready var _death_summary: Label = $DeathMessage/Summary
@onready var _buff_label: Label = $BuffLabel
@onready var _gather: Control = $Gather
@onready var _boss_bar: Control = $BossBar


func setup(player: Player) -> void:
	_player = player
	UITheme.apply(self)
	# The three pools, one under another and the same width, each named.
	for entry: Array in [[_health_bar, 12.0, 22.0], [_mana_bar, 42.0, 20.0], [_stamina_bar, 70.0, 20.0]]:
		(entry[0] as Control).position = Vector2(44.0, entry[1])
		(entry[0] as Control).size = Vector2(280.0, entry[2])
	_xp_bar.position = Vector2(44.0, 119.0)
	_xp_bar.size = Vector2(210.0, 10.0)
	_level_label.position = Vector2(336.0, 8.0)
	_bind(_health_bar, Color(0.72, 0.13, 0.17), 35, func() -> float:
		return player.health.current / player.health.max_health, func() -> String:
		return "%d / %d" % [ceili(player.health.current), ceili(player.health.max_health)], "HP")
	_bind(_xp_bar, Color(0.95, 0.76, 0.3), -1, func() -> float:
		return float(player.leveling.xp) / player.leveling.xp_to_next())
	_bind(_stamina_bar, Color(0.85, 0.7, 0.25), 37, func() -> float:
		return player.stamina.current / player.stamina.max_value, func() -> String:
		return "%d / %d" % [roundi(player.stamina.current), roundi(player.stamina.max_value)], "STA")
	_sprint_notice = UITheme.label("", 14, UITheme.ON_WORLD_GOLD)
	_sprint_notice.position = Vector2(292, 0)
	_sprint_notice.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_sprint_notice.add_theme_color_override("font_outline_color", Color.BLACK)
	_sprint_notice.add_theme_constant_override("outline_size", 4)
	_sprint_notice.hide()
	_stamina_bar.add_child(_sprint_notice)
	player.sprint_toggled.connect(_show_sprint)
	_bind(_mana_bar, Color(0.25, 0.5, 0.95), 36, func() -> float:
		return player.mana.current / player.mana.max_value, func() -> String:
		return "%d / %d" % [roundi(player.mana.current), roundi(player.mana.max_value)], "MP")
	# Experience: named, with the numbers beside the slim bar.
	Events.xp_gained.connect(func(_amount: int, _source: String) -> void: _xp_flash = 0.45)
	_xp_text = Control.new()
	_xp_text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_xp_text.position = Vector2(4.0, 112.0)
	_xp_text.size = Vector2(330.0, 22.0)
	_xp_text.draw.connect(func() -> void:
		_xp_text.draw_string_outline(UITheme.body_bold(), Vector2(8, 17), "XP", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, 3, Color(0, 0, 0, 0.8))
		_xp_text.draw_string(UITheme.body_bold(), Vector2(8, 17), "XP", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(1.0, 0.86, 0.5))
		var numbers := "%d/%d" % [player.leveling.xp, player.leveling.xp_to_next()]
		PIXEL_DIGITS.draw(_xp_text, Vector2(258, 7), numbers, 2, Color(0.9, 0.86, 0.76))
	)
	add_child(_xp_text)
	$Minimap.setup(player, player.get_parent().get_node("World"))
	player.health.changed.connect(func(_c: float, _m: float) -> void: _health_bar.queue_redraw())
	player.stamina.changed.connect(func(_c: float, _m: float) -> void: _stamina_bar.queue_redraw())
	player.mana.changed.connect(func(_c: float, _m: float) -> void: _mana_bar.queue_redraw())
	player.leveling.xp_changed.connect(func(_x: int, _r: int) -> void: _refresh())
	player.attributes.changed.connect(_refresh)
	player.talents.changed.connect(_refresh)
	player.class_changed.connect(_refresh)
	Events.level_up.connect(_on_level_up)
	Events.profession_level_up.connect(func(id: String, level: int) -> void:
		DamageNumber.spawn_text(player.get_parent(), player.global_position + Vector2(0, -52), "%s %d" % [Professions.NAMES[id], level], UITheme.ON_WORLD_GOLD, 15)
		Audio.play("level_up", -10.0, 0.0)
	)
	_gather.draw.connect(_draw_gather)
	$QuestTracker.setup(player)
	var card := RewardCard.new()
	add_child(card)
	Events.rewards_given.connect(func(heading: String, title: String, xp: int, gold: int, items: Array) -> void:
		var screen := get_viewport().get_visible_rect().size
		card.position.y = clampf(screen.y * 0.5, 300.0, screen.y - 260.0)
		card.show_reward(heading, title, xp, gold, items)
		Audio.play("level_up", -6.0, 0.0)
	)
	Events.announcement.connect(_show_banner)
	# The land underfoot, named as you walk into it.
	var area := AreaBanner.new()
	area.name = "AreaBanner"
	add_child(area)
	area.setup(player)
	var feed := PickupFeed.new()
	feed.name = "PickupFeed"
	add_child(feed)
	var book: QuestBook = player.get_parent().get_node("QuestBook")
	book.entry_updated.connect(feed.note_quest)
	book.entry_read.connect(feed.clear_quest)
	feed.quest_requested.connect(func(id: String) -> void:
		player.get_parent().get_node("Menus").open_quest_entry(id)
	)
	_boss_bar.draw.connect(_draw_boss_bar)
	Events.biome_discovered.connect(func(biome: String, xp: int) -> void:
		DamageNumber.spawn_text(player.get_parent(), player.global_position + Vector2(0, -60), "Discovered: %s  (+%d XP)" % [biome, xp], UITheme.ON_WORLD_INFO, 14)
	)
	# Two bars: the abilities (a dock by the hotbar, or the classic column
	# on the left, as the player likes) and the hotbar along the bottom.
	var tip := ItemTooltip.new()
	_ability_bar = ActionBar.new()
	_ability_bar.show_items = false
	_ability_bar.dock = GameSettings.hud_layout == "compact"
	_ability_bar.setup(player, tip)
	add_child(_ability_bar)
	_item_bar = ActionBar.new()
	_item_bar.show_abilities = false
	_item_bar.setup(player, tip)
	add_child(_item_bar)
	_relic_slot = RelicSlot.new()
	_relic_slot.setup(player)
	add_child(_relic_slot)
	add_child(tip)
	_palette = BuildPalette.new()
	_palette.setup(player, player.get_parent().get_node("Builder"))
	_palette.toggled.connect(_on_build_mode)
	add_child(_palette)
	_place_bars()
	get_viewport().size_changed.connect(_place_bars)
	GameSettings.changed.connect(_place_bars)
	# Buffs as icons to the right of the left-hand blocks, clear of them.
	_buff_label.visible = false
	var buff_bar := BuffBar.new()
	buff_bar.setup(player)
	buff_bar.position = Vector2(166.0, 144.0)
	add_child(buff_bar)
	var menu_button := HudMenuButton.new()
	menu_button.setup(player)
	menu_button.position = Vector2(14.0, 142.0)
	add_child(menu_button)
	# Ego, between the pools and the experience bar.
	var ego_bar := EgoBar.new()
	ego_bar.setup(player)
	ego_bar.position = Vector2(4.0, 96.0)
	add_child(ego_bar)
	# Pride pressing in at the edges of the screen, from Arrogant on.
	var pulse := EgoPulse.new()
	pulse.setup(player)
	add_child(pulse)
	move_child(pulse, 0)
	_death_message.visible = false
	_banner.visible = false
	_refresh()


var _xp_text: Control
var _palette: BuildPalette
## What build mode hides, and what it was showing before.
var _hidden_for_build: Dictionary = {}
var _ability_bar: ActionBar
var _item_bar: ActionBar
var _relic_slot: RelicSlot


func _show_sprint(active: bool) -> void:
	if _sprint_tween:
		_sprint_tween.kill()
	_sprint_notice.text = "Sprint" if active else "Walk"
	_sprint_notice.modulate.a = 1.0
	_sprint_notice.show()
	_sprint_tween = create_tween()
	_sprint_tween.tween_interval(0.9)
	_sprint_tween.tween_property(_sprint_notice, "modulate:a", 0.0, 0.4)
	_sprint_tween.tween_callback(_sprint_notice.hide)


## The ability column keeps to the middle of the left side; the hotbar
## sits along the bottom in the middle.
func _place_bars() -> void:
	if _ability_bar == null:
		return
	var room := get_viewport().get_visible_rect().size
	_ability_bar.set_dock(GameSettings.hud_layout == "compact")
	_item_bar.set_show_worn(GameSettings.show_worn)
	_item_bar.position = Vector2(roundf((room.x - _item_bar.size.x) / 2.0), room.y - _item_bar.size.y - 10.0)
	if _ability_bar.dock:
		# In the bottom-left corner, level with the hotbar; lifted above it
		# when the window is too narrow for both side by side.
		var beside := _item_bar.position.x - 12.0 >= 14.0 + _ability_bar.size.x
		var bottom := room.y - 10.0 if beside else _item_bar.position.y - 12.0
		_ability_bar.position = Vector2(14.0, bottom - _ability_bar.size.y)
		_relic_slot.position = Vector2(14.0, _ability_bar.position.y - _relic_slot.size.y - 8.0)
	else:
		_ability_bar.position = Vector2(14.0, (room.y - _ability_bar.size.y) / 2.0 + 30.0)
		_relic_slot.position = _ability_bar.position + Vector2(4.0, _ability_bar.size.y + 10.0)


## Build mode: everything but the health bar and a boss's bar steps aside,
## and the view pulls back a little.
func _on_build_mode(on: bool) -> void:
	if on:
		_hidden_for_build.clear()
		for child in get_children():
			if child is CanvasItem and child != _palette and child != _health_bar and child != _boss_bar and not child is ItemTooltip and child.name != "LevelUpBanner" and child.name != "DeathMessage":
				_hidden_for_build[child] = (child as CanvasItem).visible
				(child as CanvasItem).visible = false
		_player.view_zoom = 0.5
	else:
		for child: CanvasItem in _hidden_for_build:
			if is_instance_valid(child):
				child.visible = _hidden_for_build[child]
		_hidden_for_build.clear()
		_player.view_zoom = 1.0


## Words for the death screen, by what struck the last blow.
const DEATH_LINES := {
	"blow": ["You have fallen", "Struck down", "The Hall claims another", "Your strength fails you", "Darkness closes in", "Beaten, not broken", "The rot takes you", "Your tale pauses here"],
	"fire": ["Burned to cinders", "The flames take you", "Ash to ash"],
	"burn": ["Burned to cinders", "The flames take you", "Ash to ash"],
	"frost": ["Frozen where you stand", "The cold claims you", "Winter keeps you"],
	"poison": ["The venom wins", "Poison stills your heart", "Rot runs in your veins"],
	"bleed": ["Bled dry", "Your wounds would not close", "The last drop falls"],
	"shadow": ["Swallowed by shadow", "The dark drinks you in", "Your light gutters out"],
	"holy": ["Judged and found wanting", "Burned by the light"],
	"storm": ["Struck from the sky", "The storm takes its due", "Thunder has the last word"],
}


func show_death(xp_lost: int, respawn_name: String) -> void:
	var lines: Array = DEATH_LINES.get(_player.last_harm, DEATH_LINES["blow"])
	if DayNight.blood_moon and randf() < 0.5:
		lines = ["The blood moon feeds", "Red night, red end"]
	_death_message.text = lines.pick_random()
	var share := roundi(float(Difficulty.value("death_loss")) * 100.0)
	if xp_lost <= 0:
		_death_summary.text = "Nothing lost: %s keeps your progress.\nYou keep your gear, gold and bag.  ·  Waking at %s" % [Difficulty.display_name(), respawn_name]
	else:
		_death_summary.text = "Lost %s XP: %d%% of your progress toward level %d.\nYou keep your level, gear, gold and bag.  ·  Waking at %s" % [InventoryMenu._thousands(xp_lost), share, _player.leveling.level + 1, respawn_name]
	var recap := _player.death_recap()
	if recap != "":
		_death_summary.text += "\n\n" + recap
	_player.harm_log.clear()
	_death_message.visible = true


## Death on a Hardcore world: there is no waking.
func show_hardcore_death(day: int) -> void:
	_death_message.text = "Your tale ends here"
	_death_summary.text = "Hardcore  -  level %d, day %d. This world is lost with you." % [_player.leveling.level, day]
	_death_message.visible = true


func hide_death() -> void:
	_death_message.visible = false


func _refresh() -> void:
	_level_label.text = "Lv %d" % _player.leveling.level
	var codex: Node = _player.get_parent().get_node_or_null("Codex")
	if codex and codex.title != "":
		_level_label.text += "   " + codex.title
	# What waits in the menu is said beside the Menu button, which wears the count.
	var notes: PackedStringArray = []
	if _player.attributes.unspent > 0:
		notes.append("%d attribute points" % _player.attributes.unspent)
	if _player.leveling.talent_points > 0:
		notes.append("%d talent points" % _player.leveling.talent_points)
	if _player.class_id == "adventurer" and _player.leveling.level >= HeroClasses.CHOICE_LEVEL:
		notes.append("a class to choose")
	_points_label.visible = false
	HudMenuButton.waiting_note = "" if notes.is_empty() else "Waiting for you: " + ", ".join(notes) + "."
	_xp_bar.queue_redraw()
	# The next unlock, named on the XP bar.
	var next := Unlocks.next_milestone(_player.leveling.level)
	if next > 0:
		var names: Array = Unlocks.opening_at(next).map(func(f: Dictionary) -> String: return str(f["name"]))
		_xp_bar.tooltip_text = "Next at level %d: %s" % [next, " and ".join(names)]
	if _xp_text:
		_xp_text.queue_redraw()


func _on_level_up(level: int) -> void:
	var detail := "Level %d" % level
	if level % Leveling.MILESTONE_INTERVAL == 0:
		detail += "  -  milestone reached"
	Audio.play("level_up", -4.0, 0.0)
	_show_banner("LEVEL UP!", detail)


## Pops the big banner in the middle of the screen, then fades it.
func _show_banner(title: String, detail: String) -> void:
	_banner.text = title
	_banner_detail.text = detail
	if _banner_tween:
		_banner_tween.kill()
	_banner.visible = true
	_banner.modulate.a = 1.0
	_banner.pivot_offset = _banner.size / 2.0
	_banner.scale = Vector2(0.4, 0.4)
	_banner_tween = create_tween()
	_banner_tween.tween_property(_banner, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_banner_tween.tween_interval(1.2)
	_banner_tween.tween_property(_banner, "modulate:a", 0.0, 0.6)
	_banner_tween.tween_callback(_banner.hide)


func _process(_delta: float) -> void:
	_flash_xp(_delta)
	_place_bars()
	if Input.is_action_just_pressed("build_mode") and not get_tree().paused and not _player.is_dead():
		_palette.toggle()
	# The bars' sheen and pulse are redrawn thirty times a second (a change
	# of value redraws them at once, by the signals in setup); the gather
	# and boss bars only while shown.
	if Engine.get_process_frames() % 2 == 0:
		if _gather.visible:
			_gather.queue_redraw()
		if _boss_bar.visible:
			_boss_bar.queue_redraw()
		_health_bar.queue_redraw()
		_stamina_bar.queue_redraw()
		_mana_bar.queue_redraw()


## The prompt for a gatherable node in reach, and the bar while gathering.
func _draw_gather() -> void:
	var font := UITheme.get_theme().default_font
	var width := _gather.size.x
	var draw_share := _player.bow_draw_share()
	if draw_share > 0.0:
		var label := "Armor-piercing shot" if draw_share >= 1.0 else "Drawing bow"
		var color := UITheme.ON_WORLD_GOLD if draw_share >= 1.0 else UITheme.ON_WORLD
		_gather.draw_string_outline(font, Vector2(0, 16), label, HORIZONTAL_ALIGNMENT_CENTER, width, 14, 4, Color.BLACK)
		_gather.draw_string(font, Vector2(0, 16), label, HORIZONTAL_ALIGNMENT_CENTER, width, 14, color)
		var draw_bar := Rect2(Vector2((width - 84.0) * 0.5, 20.0), Vector2(84, 8))
		_gather.draw_rect(draw_bar, Color(0.08, 0.06, 0.04, 0.92))
		_gather.draw_rect(Rect2(draw_bar.position + Vector2(2, 2), Vector2(80.0 * draw_share, 4)), color)
		return
	if _player.state == Player.State.GATHER and _player.gather_seconds > 0.0:
		var share := clampf(_player.gather_progress / _player.gather_seconds, 0.0, 1.0)
		_gather.draw_rect(Rect2(0, 22, width, 12), Color(0.071, 0.054, 0.040, 0.9))
		_gather.draw_rect(Rect2(2, 24, (width - 4.0) * share, 8), UITheme.ON_WORLD_GOLD)
		_gather.draw_rect(Rect2(0, 22, width, 12), UITheme.METAL, false, 1.0)
		return
	if _player.state != Player.State.MOVE:
		return
	var use_key := "[Right click]"
	var npc := _player.nearest_npc()
	if npc:
		var talk := "%s  %s" % [use_key, npc.prompt()]
		_gather.draw_string_outline(font, Vector2(0, 16), talk, HORIZONTAL_ALIGNMENT_CENTER, width, 16, 4, Color.BLACK)
		_gather.draw_string(font, Vector2(0, 16), talk, HORIZONTAL_ALIGNMENT_CENTER, width, 16, UITheme.ON_WORLD_GOLD)
		return
	var prop := _player.nearest_prop()
	if prop:
		var action := "%s  %s" % [use_key, prop.prompt_text] if prop.on_interact.is_valid() else prop.prompt_text
		_gather.draw_string_outline(font, Vector2(0, 16), action, HORIZONTAL_ALIGNMENT_CENTER, width, 16, 4, Color.BLACK)
		_gather.draw_string(font, Vector2(0, 16), action, HORIZONTAL_ALIGNMENT_CENTER, width, 16, UITheme.ON_WORLD_GOLD if prop.on_interact.is_valid() else UITheme.ON_WORLD_DIM)
		return
	# What a left click would work on: the thing under the mouse first.
	var text := ""
	var good := true
	var node: ResourceNode = _player.hover_node if is_instance_valid(_player.hover_node) else _player.nearest_resource()
	if node:
		var reason := node.blocked_reason(_player)
		good = reason == ""
		var pointed := node == _player.hover_node
		text = ("[Left click]  %s" if pointed else "Point and click:  %s") % node.prompt() if good else "%s  -  %s" % [GatherDB.display_name(node.resource_id), reason]
	elif not _player.hover_record.is_empty():
		text = "[Left click]  Take down the %s" % str(ItemDB.ITEMS[Buildings.KINDS[_player.hover_record["kind"]]["item"]]["name"]).to_lower()
	if text == "":
		return
	_gather.draw_string_outline(font, Vector2(0, 16), text, HORIZONTAL_ALIGNMENT_CENTER, width, 16, 4, Color.BLACK)
	_gather.draw_string(font, Vector2(0, 16), text, HORIZONTAL_ALIGNMENT_CENTER, width, 16, UITheme.ON_WORLD if good else UITheme.ON_WORLD_BAD)


## Draws `bar` as an ornate gauge: a dark trough, the fill with a sheen and
## a slow "chip" trail showing what was just lost, bronze frame with corner
## studs, the icon in a little medallion and the numbers on top.
## The pixel-art frame round each bar: a slot's metal lip, its middle
## left open so the fill shows.
var _bar_frame: StyleBoxTexture = _open_frame()


static func _open_frame() -> StyleBoxTexture:
	var box := UITheme.hud_slot("hud_slot_hover")
	box.draw_center = false
	return box


func _bind(bar: Control, fill: Color, icon: int, fraction: Callable, values: Callable = Callable(), title: String = "") -> void:
	var trail := {"value": 1.0}
	bar.draw.connect(func() -> void:
		var size := bar.size
		var share := clampf(fraction.call(), 0.0, 1.0)
		trail["value"] = maxf(share, move_toward(trail["value"], share, get_process_delta_time() * 0.6))
		var inner := Rect2(Vector2(3, 3), size - Vector2(6, 6)) if size.y >= 16.0 else Rect2(Vector2(1, 1), size - Vector2(2, 2))
		bar.draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.02, 0.04, 0.92))
		bar.draw_rect(inner, fill.darkened(0.82))
		bar.draw_rect(Rect2(inner.position, Vector2(inner.size.x * trail["value"], inner.size.y)), Color(1.0, 0.92, 0.8, 0.55))
		var filled := Rect2(inner.position, Vector2(inner.size.x * share, inner.size.y))
		bar.draw_rect(filled, fill)
		bar.draw_rect(Rect2(filled.position, Vector2(filled.size.x, filled.size.y * 0.35)), fill.lightened(0.3))
		bar.draw_rect(Rect2(filled.position + Vector2(0, filled.size.y * 0.75), Vector2(filled.size.x, filled.size.y * 0.25)), fill.darkened(0.3))
		# A light glint sweeping along the fill.
		var sweep := fmod(Time.get_ticks_msec() / 1400.0, 1.6) - 0.3
		if share > 0.02 and sweep > 0.0 and sweep < 1.0:
			var x := inner.position.x + inner.size.x * share * sweep
			bar.draw_rect(Rect2(x, inner.position.y, 4.0, inner.size.y), Color(1, 1, 1, 0.22))
		# Tick marks every tenth.
		for tick in range(1, 10):
			var tx := inner.position.x + inner.size.x * tick / 10.0
			bar.draw_line(Vector2(tx, inner.end.y - 3.0), Vector2(tx, inner.end.y), Color(0, 0, 0, 0.45), 1.0)
		if size.y >= 16.0:
			bar.draw_style_box(_bar_frame, Rect2(Vector2(-3, -3), size + Vector2(6, 6)))
		else:
			# A slim bar gets a slim frame: the slot frame's lip would cover it.
			bar.draw_rect(Rect2(Vector2(-1, -1), size + Vector2(2, 2)), UITheme.METAL, false, 1.0)
			bar.draw_rect(Rect2(Vector2(0, 0), Vector2(size.x, 1)), Color(1, 0.9, 0.6, 0.25))
		if icon >= 0:
			var medal := Vector2(-16.0, size.y / 2.0)
			var radius := maxf(size.y / 2.0 + 3.0, 11.0)
			bar.draw_circle(medal, radius + 2.0, Color(UITheme.EDGE))
			bar.draw_circle(medal, radius, Color(UITheme.WELL).lerp(Color(UITheme.SHADE), 0.5))
			bar.draw_arc(medal, radius, 0.0, TAU, 24, UITheme.METAL, 1.5)
			# The heart on the health bar beats with the player's own.
			var beat := (radius - 3.0) * (1.0 + 0.28 * Heartbeat.pulse if icon == 35 else 1.0)
			if icon == 35 and Heartbeat.tension > 0.22:
				bar.draw_circle(medal, radius + 3.0 + 4.0 * Heartbeat.pulse, Color(0.9, 0.15, 0.15, 0.3 * Heartbeat.pulse))
			if icon == 35 and Difficulty.hardcore:
				# Hardcore: the evil heart beats here instead.
				EVIL_HEART.draw(bar, medal.round(), 2, Time.get_ticks_msec() / 1000.0)
			else:
				bar.draw_texture_rect(ItemDB.icon(icon), Rect2(medal - Vector2(beat, beat), Vector2(beat, beat) * 2.0), false)
		if values.is_valid() and size.y >= 14.0:
			# The pool's name on the left and its numbers beside it, so no
			# bar has to be told apart by colour alone.
			var font := UITheme.body_bold()
			var text: String = values.call()
			var font_size := int(clampf(size.y - 5.0, 12.0, 15.0))
			var y := size.y / 2.0 + font_size * 0.34
			var x := 8.0
			if title != "":
				bar.draw_string_outline(font, Vector2(x, y), title, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 3, Color(0, 0, 0, 0.85))
				bar.draw_string(font, Vector2(x, y), title, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(1, 0.97, 0.9))
				x += font.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x + 8.0
			# The numbers in pixel digits, two screen pixels to a cell.
			PIXEL_DIGITS.draw(bar, Vector2(x, roundf(size.y / 2.0) - 5.0), text.replace(" ", ""), 2, Color(1, 0.97, 0.9))
	)


## The boss bar: the boss's face in a framed medallion, its name and title
## on a banner, an ornate bar with a chip trail, and its modifiers below.
var _boss_trail := 1.0
var _boss_seen: Enemy = null
var _portraits: Dictionary = {}


func _draw_boss_bar() -> void:
	var boss: Enemy = null
	for node in get_tree().get_nodes_in_group("bosses"):
		if node.global_position.distance_to(_player.global_position) < 700.0 and not node.health.is_dead():
			boss = node
			break
	if boss == null:
		_boss_seen = null
		return
	if boss != _boss_seen:
		_boss_seen = boss
		_boss_trail = 1.0
	var font := UITheme.bold()
	var size := _boss_bar.size
	var share := clampf(boss.health.current / boss.health.max_health, 0.0, 1.0)
	_boss_trail = maxf(share, move_toward(_boss_trail, share, get_process_delta_time() * 0.35))
	var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 260.0)
	var bar := Rect2(54, 28, size.x - 62.0, 18)
	# Banner behind the name.
	var banner := Rect2(bar.position.x + 40.0, 2, bar.size.x - 80.0, 24)
	_boss_bar.draw_rect(banner, Color(0.12, 0.03, 0.04, 0.85))
	_boss_bar.draw_rect(banner, UITheme.METAL, false, 1.0)
	var title := "%s%s   Lv %d" % [Enemy.RANK_DATA[boss.rank]["title"] if boss.named_id == "" else "", boss.display_name, boss.level]
	_boss_bar.draw_string_outline(font, Vector2(banner.position.x, 20), title, HORIZONTAL_ALIGNMENT_CENTER, banner.size.x, 19, 5, Color.BLACK)
	_boss_bar.draw_string(font, Vector2(banner.position.x, 20), title, HORIZONTAL_ALIGNMENT_CENTER, banner.size.x, 19, Color(1.0, 0.6, 0.48))
	# The bar.
	_boss_bar.draw_rect(bar.grow(3.0), Color(0.02, 0.02, 0.04, 0.95))
	_boss_bar.draw_rect(bar, Color(0.18, 0.03, 0.04))
	_boss_bar.draw_rect(Rect2(bar.position, Vector2(bar.size.x * _boss_trail, bar.size.y)), Color(1.0, 0.85, 0.6, 0.6))
	var fill := Color(0.78, 0.1, 0.12).lerp(Color(0.95, 0.25, 0.15), pulse * (1.0 - share))
	_boss_bar.draw_rect(Rect2(bar.position, Vector2(bar.size.x * share, bar.size.y)), fill)
	_boss_bar.draw_rect(Rect2(bar.position, Vector2(bar.size.x * share, bar.size.y * 0.35)), fill.lightened(0.3))
	if boss.shield > 0.0:
		_boss_bar.draw_rect(Rect2(bar.position + Vector2(0, bar.size.y - 5.0), Vector2(bar.size.x * boss.shield / boss.shield_max, 5.0)), Color(0.55, 0.8, 1.0))
	for quarter in [0.25, 0.5, 0.75]:
		var x: float = bar.position.x + bar.size.x * quarter
		_boss_bar.draw_line(Vector2(x, bar.position.y), Vector2(x, bar.end.y), Color(0, 0, 0, 0.6), 2.0)
	# The stagger meter under the bar: blows fill it; full, the boss breaks.
	var poise := Rect2(bar.position + Vector2(0, bar.size.y + 5.0), Vector2(bar.size.x * 0.5, 6.0))
	_boss_bar.draw_rect(poise.grow(1.0), Color(0.02, 0.02, 0.04, 0.9))
	if boss.broken_left > 0.0:
		var blink := 0.6 + 0.4 * sin(Time.get_ticks_msec() / 80.0)
		_boss_bar.draw_rect(Rect2(poise.position, Vector2(poise.size.x * boss.broken_left / Enemy.BROKEN_SECONDS, poise.size.y)), Color(1.0, 0.85, 0.3, blink))
		_boss_bar.draw_string_outline(font, poise.position + Vector2(poise.size.x + 8.0, 7.0), "BROKEN  +25% damage", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, 4, Color.BLACK)
		_boss_bar.draw_string(font, poise.position + Vector2(poise.size.x + 8.0, 7.0), "BROKEN  +25% damage", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(1.0, 0.85, 0.3, blink))
	else:
		_boss_bar.draw_rect(Rect2(poise.position, Vector2(poise.size.x * clampf(boss.stagger_meter / boss.stagger_need, 0.0, 1.0), poise.size.y)), Color(0.95, 0.75, 0.3))
	_boss_bar.draw_rect(bar.grow(3.0), Color(UITheme.EDGE), false, 3.0)
	_boss_bar.draw_rect(bar.grow(1.0), Color("d9b26a"), false, 1.0)
	# Spikes on the right end.
	var tip := Vector2(bar.end.x + 3.0, bar.get_center().y)
	_boss_bar.draw_colored_polygon(PackedVector2Array([tip + Vector2(0, -9), tip + Vector2(14, 0), tip + Vector2(0, 9)]), Color(UITheme.EDGE))
	_boss_bar.draw_colored_polygon(PackedVector2Array([tip + Vector2(0, -5), tip + Vector2(9, 0), tip + Vector2(0, 5)]), Color("d9b26a"))
	var numbers := "%d/%d" % [ceili(boss.health.current), ceili(boss.health.max_health)]
	PIXEL_DIGITS.draw(_boss_bar, Vector2(bar.position.x + floorf((bar.size.x - PIXEL_DIGITS.width(numbers, 2)) / 2.0), bar.get_center().y - 5.0), numbers, 2, Color.WHITE)
	# The face, in a medallion overlapping the bar's left end.
	var center := Vector2(30, 34)
	_boss_bar.draw_circle(center, 31.0, Color(UITheme.EDGE))
	_boss_bar.draw_circle(center, 28.0, Color(0.1, 0.04, 0.06))
	_boss_bar.draw_circle(center, 28.0, Color(0.9, 0.2, 0.15, 0.15 + 0.2 * pulse))
	var face := _portrait(boss.enemy_id)
	if face:
		_boss_bar.draw_texture_rect(face, Rect2(center - Vector2(25, 25), Vector2(50, 50)), false)
	_boss_bar.draw_arc(center, 28.0, 0.0, TAU, 40, Color("d9b26a"), 2.0)
	_boss_bar.draw_arc(center, 31.0, 0.0, TAU, 40, UITheme.METAL, 1.0)
	# Modifiers in their colours under the bar.
	var names: PackedStringArray = []
	for id in boss.modifiers:
		names.append(Enemy.MODIFIERS[id]["name"])
	if not names.is_empty():
		var text := "  -  ".join(names)
		_boss_bar.draw_string_outline(UITheme.get_theme().default_font, Vector2(bar.position.x, bar.end.y + 18), text, HORIZONTAL_ALIGNMENT_CENTER, bar.size.x, 13, 3, Color.BLACK)
		_boss_bar.draw_string(UITheme.get_theme().default_font, Vector2(bar.position.x, bar.end.y + 18), text, HORIZONTAL_ALIGNMENT_CENTER, bar.size.x, 13, Color(0.95, 0.8, 0.6))


## The upper part of the first idle frame of an enemy's sheet.
func _portrait(id: String) -> Texture2D:
	if _portraits.has(id):
		return _portraits[id]
	var sheet := EnemyDB.sheet(id)
	var face: Texture2D = null
	if sheet:
		# Find the creature inside the first frame and frame its upper part.
		var frame := Rect2i(0, 0, EnemyDB.frame_size(sheet), EnemyDB.frame_size(sheet))
		var image := sheet.get_image()
		if image:
			var used := image.get_region(frame).get_used_rect()
			var side := maxi(mini(used.size.x, used.size.y), 16)
			side = mini(side, maxi(used.size.x, 16))
			@warning_ignore("integer_division")
			frame = Rect2i(used.position.x + (used.size.x - side) / 2, used.position.y, side, side)
		var atlas := AtlasTexture.new()
		atlas.atlas = sheet
		atlas.region = Rect2(frame)
		face = atlas
	_portraits[id] = face
	return face


## The experience bar flashes bright as experience comes in.
var _xp_flash := 0.0


func _flash_xp(delta: float) -> void:
	if _xp_flash <= 0.0:
		return
	_xp_flash = maxf(_xp_flash - delta, 0.0)
	var glow := 1.0 + _xp_flash * 1.6
	_xp_bar.modulate = Color(glow, glow, glow * 0.9)

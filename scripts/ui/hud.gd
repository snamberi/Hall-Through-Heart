extends CanvasLayer
## On-screen player status: health, experience, stamina, level, and messages.

const EVIL_HEART := preload("res://scripts/ui/evil_heart.gd")
const PIXEL_DIGITS := preload("res://scripts/ui/pixel_digits.gd")
const STATUS_LEFT := 110.0
const STATUS_WIDTH := 192.0
const STATUS_RIGHT := STATUS_LEFT + STATUS_WIDTH
## The pools' tops. Each bar's gold rim reaches 6 pixels out, so these
## leave a little gap between the rims.
const HEALTH_Y := 14.0
const MANA_Y := 50.0
const STAMINA_Y := 81.0
## The experience line: its words, then the slim bar under them.
const XP_LEFT := 14.0
const XP_Y := 110.0
const XP_BAR_Y := 131.0
## The Menu button row, under the experience bar.
const MENU_Y := 150.0
## Gaps between the hotbar, the Ego bar above it and the meters above that.
const EGO_GAP := 4.0
## The gathering and fishing meters' height (the Gather node).
const GATHER_HEIGHT := 38.0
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
	# The hero's face in a round gold frame, top left, with the three pools
	# beside it (each gold rim clear of the next), the level in a tag level
	# with the health bar, and the experience line under the whole block.
	# Ego has a bar of its own above the hotbar.
	_portrait_frame(player)
	for entry: Array in [[_health_bar, HEALTH_Y, 22.0], [_mana_bar, MANA_Y, 17.0], [_stamina_bar, STAMINA_Y, 17.0]]:
		(entry[0] as Control).position = Vector2(STATUS_LEFT, entry[1])
		(entry[0] as Control).size = Vector2(STATUS_WIDTH, entry[2])
	_xp_line = XPLine.new()
	_xp_line.position = Vector2(XP_LEFT, XP_Y)
	_xp_line.setup(player, STATUS_RIGHT - XP_LEFT, XP_BAR_Y + 9.0 - XP_Y)
	add_child(_xp_line)
	_xp_bar.position = Vector2(XP_LEFT, XP_BAR_Y)
	_xp_bar.size = Vector2(STATUS_RIGHT - XP_LEFT, 6.0)
	var ego_bar := EgoBar.new()
	_ego_bar = ego_bar
	ego_bar.setup(player)
	ego_bar.shown_changed.connect(func(_shown: bool) -> void: _place_bars())
	_level_label.position = Vector2(STATUS_RIGHT + 14.0, HEALTH_Y + 11.0 - 16.0)
	_level_label.custom_minimum_size = Vector2(0.0, 32.0)
	var tag := UITheme._frame("hud_tag", 10, 8)
	tag.content_margin_left = 10.0
	tag.content_margin_right = 10.0
	tag.content_margin_top = 2.0
	tag.content_margin_bottom = 2.0
	_level_label.add_theme_stylebox_override("normal", tag)
	_level_label.add_theme_font_override("font", UITheme.body_bold())
	_level_label.add_theme_font_size_override("font_size", UITheme.px(20))
	_level_label.add_theme_color_override("font_color", UITheme.HEADING)
	_level_label.add_theme_constant_override("outline_size", 0)
	_level_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_bind(_health_bar, Color(0.80, 0.14, 0.17), 35, func() -> float:
		return player.health.current / player.health.max_health, func() -> String:
		return "%s / %s" % [InventoryMenu._thousands(ceili(player.health.current)), InventoryMenu._thousands(ceili(player.health.max_health))])
	# The experience bar empties on every level-up, which is not a loss, so
	# it leaves no "just lost" trail unless experience is really taken.
	_xp_trail = _bind(_xp_bar, Color(0.95, 0.76, 0.3), -1, func() -> float:
		return 1.0 if player.leveling.is_max_level() else float(player.leveling.xp) / player.leveling.xp_to_next(), Callable(), false)
	player.leveling.xp_lost.connect(_on_xp_lost)
	_bind(_stamina_bar, Color(0.93, 0.72, 0.2), 37, func() -> float:
		return player.stamina.current / player.stamina.max_value, func() -> String:
		return "%s / %s" % [InventoryMenu._thousands(roundi(player.stamina.current)), InventoryMenu._thousands(roundi(player.stamina.max_value))])
	_sprint_notice = UITheme.label("", 14, UITheme.ON_WORLD_GOLD)
	_sprint_notice.position = Vector2(STATUS_WIDTH + 14.0, 0.0)
	_sprint_notice.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_sprint_notice.add_theme_color_override("font_outline_color", Color.BLACK)
	_sprint_notice.add_theme_constant_override("outline_size", 4)
	_sprint_notice.hide()
	_stamina_bar.add_child(_sprint_notice)
	player.sprint_toggled.connect(_show_sprint)
	_bind(_mana_bar, Color(0.22, 0.48, 0.95), 36, func() -> float:
		return player.mana.current / player.mana.max_value, func() -> String:
		return "%s / %s" % [InventoryMenu._thousands(roundi(player.mana.current)), InventoryMenu._thousands(roundi(player.mana.max_value))])
	Events.xp_gained.connect(func(_amount: int, _source: String) -> void: _xp_flash = 0.45)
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
	)
	# One chime per card, however many payouts it holds.
	card.shown.connect(func() -> void: Audio.play("level_up", -6.0, 0.0))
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
	# The shortcuts follow experience, with buffs tucked below their key caps.
	_buff_label.visible = false
	var menu_button := HudMenuButton.new()
	_menu_button = menu_button
	menu_button.setup(player)
	menu_button.position = Vector2(14.0, MENU_Y)
	add_child(menu_button)
	var buff_bar := BuffBar.new()
	buff_bar.setup(player)
	buff_bar.position = Vector2(menu_button.position.x, menu_button.position.y + menu_button.size.y + 3.0)
	add_child(buff_bar)
	add_child(ego_bar)
	# Pride pressing in at the edges of the screen, from Arrogant on.
	var pulse := EgoPulse.new()
	pulse.setup(player)
	add_child(pulse)
	move_child(pulse, 0)
	_death_message.visible = false
	_banner.visible = false
	_refresh()


var _palette: BuildPalette
## What build mode hides, and what it was showing before.
var _hidden_for_build: Dictionary = {}
var _ability_bar: ActionBar
var _item_bar: ActionBar
var _relic_slot: RelicSlot
## For the screen tour (ScreenTour).
var _portrait_holder: Control
var _ego_bar: EgoBar
var _xp_line: XPLine
var _menu_button: HudMenuButton


## Where a part of the game screen is, for the screen tour to frame:
## "status" (the portrait, the three pools and the level), "experience",
## "menu" (the Menu button and its quick buttons), "minimap", "tracker"
## (the quest list as drawn now), "abilities" or "hotbar". Empty when that
## part is not showing.
func tour_rect(part: String) -> Rect2:
	var parts: Array[Control] = []
	match part:
		"status":
			parts = [_portrait_holder, _health_bar, _mana_bar, _stamina_bar, _level_label]
		"experience":
			parts = [_xp_line, _xp_bar]
		"menu":
			parts = [_menu_button]
		"minimap":
			parts = [$Minimap as Control]
		"abilities":
			parts = [_ability_bar]
		"hotbar":
			parts = [_item_bar]
		"tracker":
			var tracker: Control = $QuestTracker
			var drawn: Rect2 = tracker.get("drawn_panel")
			if not tracker.is_visible_in_tree() or not drawn.has_area():
				return Rect2()
			return tracker.get_global_transform_with_canvas() * drawn
	var result := Rect2()
	for control: Control in parts:
		var rect := ScreenTour.screen_rect(control)
		if not rect.has_area():
			continue
		result = rect if not result.has_area() else result.merge(rect)
	return result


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
	# Ego, once open, sits just above the middle of the hotbar; the
	# gathering and fishing meters rise above it.
	var above := _item_bar.position.y
	if _ego_bar != null:
		_ego_bar.position = Vector2(roundf((room.x - _ego_bar.size.x) / 2.0), above - EGO_GAP - _ego_bar.size.y)
		if _ego_bar.is_open():
			above = _ego_bar.position.y
	var meter_bottom := above - EGO_GAP - room.y + 2.0
	_gather.offset_bottom = meter_bottom
	_gather.offset_top = meter_bottom - GATHER_HEIGHT
	if _ability_bar.dock:
		# In the bottom-left corner, level with the hotbar; lifted above it
		# (and above the Ego bar) when the window is too narrow for both
		# side by side.
		var beside: bool = _item_bar.position.x - 12.0 >= 14.0 + _ability_bar.size.x
		var bottom := room.y - 10.0 if beside else above - 12.0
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


## Death: one big title over the world, nothing more.
func show_death(_xp_lost: int, _respawn_name: String) -> void:
	_show_death_title("You Died")
	_player.harm_log.clear()


## Death on a Hardcore world: there is no waking.
func show_hardcore_death(_day: int) -> void:
	_show_death_title("Your Tale Ends")


func _show_death_title(text: String) -> void:
	_death_message.text = text
	_death_message.add_theme_font_override("font", UITheme.bold())
	_death_message.add_theme_font_size_override("font_size", UITheme.px(84))
	_death_message.add_theme_color_override("font_color", Color("c42a2e"))
	_death_message.add_theme_color_override("font_outline_color", Color("1a0606"))
	_death_message.add_theme_constant_override("outline_size", 12)
	_death_summary.text = ""
	_death_summary.visible = false
	_death_message.visible = true


func hide_death() -> void:
	_death_message.visible = false


func _refresh() -> void:
	_level_label.text = "Lv %d" % _player.leveling.level
	# Point at the tag for the next three things your level opens.
	_level_label.mouse_filter = Control.MOUSE_FILTER_PASS
	_level_label.tooltip_text = Unlocks.next_unlocks_text(_player.leveling.level)
	# The tag hugs its text.
	_level_label.size = Vector2.ZERO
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
	# The next level and the next unlock, named on the experience line.
	var tip := "Max level reached" if _player.leveling.is_max_level() else "Experience toward level %d" % (_player.leveling.level + 1)
	var next := Unlocks.next_milestone(_player.leveling.level)
	if next > 0:
		var names: Array = Unlocks.opening_at(next).map(func(f: Dictionary) -> String: return str(f["name"]))
		tip += "\nNext at level %d: %s" % [next, " and ".join(names)]
	_xp_line.tooltip_text = tip
	_xp_line.queue_redraw()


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
	# Keep a real loss's trail moving until it has drained.
	if not _xp_trail.is_empty() and bool(_xp_trail["loss"]):
		_xp_bar.queue_redraw()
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
	if _player.state == Player.State.GATHER and is_instance_valid(_player.fishing_cast):
		_draw_fishing(font, width)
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
	var node := _player.hover_node
	if not is_instance_valid(node) or node.kind() == "fish" or node.is_queued_for_deletion():
		node = null
	if node == null and _player.hover_record.is_empty():
		var at := _player.fishing_target()
		var aimed: bool = at != Vector2.INF
		if not aimed:
			at = _player.fishing_target(true)
		if at != Vector2.INF:
			var shoal := _player.fishing_spot_at(at)
			text = "[%s]  %s" % [_fishing_control(aimed), shoal.prompt() if shoal else "Cast line"]
		else:
			node = _player.nearest_resource()
	if node:
		var reason := node.blocked_reason(_player)
		good = reason == ""
		var pointed: bool = node == _player.hover_node
		text = ("[Left click]  %s" if pointed else "Point and click:  %s") % node.prompt() if good else "%s  -  %s" % [GatherDB.display_name(node.resource_id), reason]
	elif not _player.hover_record.is_empty():
		text = "[Left click]  Take down the %s" % str(ItemDB.ITEMS[Buildings.KINDS[_player.hover_record["kind"]]["item"]]["name"]).to_lower()
	if text == "":
		return
	_gather.draw_string_outline(font, Vector2(0, 16), text, HORIZONTAL_ALIGNMENT_CENTER, width, 16, 4, Color.BLACK)
	_gather.draw_string(font, Vector2(0, 16), text, HORIZONTAL_ALIGNMENT_CENTER, width, 16, UITheme.ON_WORLD if good else UITheme.ON_WORLD_BAD)


func _fishing_control(aimed: bool) -> String:
	if TouchControls.active:
		return "Use"
	var action := "attack" if aimed and not GameSettings.using_pad else "interact"
	return GameSettings.describe(action).split(" / ")[0]


## The rare fish of the journal that could take this cast's hook, as one
## line ("Could bite here: Riverrunner (new), Moonfish"), looked at again
## every RARE_LOOK_MS while the float waits; "" for none.
const RARE_LOOK_MS := 2000
var _rare_cast := 0
var _rare_at := 0
var _rare_line := ""


func _rare_line_for(cast: FishingCast) -> String:
	var now := Time.get_ticks_msec()
	if cast.get_instance_id() == _rare_cast and now - _rare_at < RARE_LOOK_MS:
		return _rare_line
	_rare_cast = cast.get_instance_id()
	_rare_at = now
	var ids := FishJournal.rare_here(FishJournal.place_at(_player, cast.global_position), _player.professions.level("fishing"))
	var codex: Node = _player.get_parent().get_node_or_null("Codex")
	var caught: Dictionary = codex.get("caught") if codex and "caught" in codex else {}
	var names: PackedStringArray = []
	for id: String in ids:
		var name_text := str(ItemDB.ITEMS.get(id, {}).get("name", id))
		names.append(name_text + ("" if int(caught.get(id, 0)) > 0 else " (new)"))
	_rare_line = "Could bite here: " + ", ".join(names) if not names.is_empty() else ""
	return _rare_line


func _draw_fishing(font: Font, width: float) -> void:
	var cast := _player.fishing_cast
	var left := cast.bite_left()
	var text := "Casting…" if cast.casting() else "Wait for a bite…"
	var color := UITheme.ON_WORLD
	if cast.reeling():
		_draw_reel(cast, font, width)
		return
	if left > 0.0:
		text = "Bite!  [%s] Reel in" % _fishing_control(true)
		color = UITheme.ON_WORLD_GOLD if cast.perfect() else UITheme.ON_WORLD
		var meter := Rect2((width - 104.0) * 0.5, 1.0, 104.0, 8.0)
		_gather.draw_rect(meter, Color(0.071, 0.054, 0.040, 0.94))
		_gather.draw_rect(Rect2(meter.position + Vector2(2, 2), Vector2(100.0 * left, 4.0)), color)
		_gather.draw_rect(meter, UITheme.METAL, false, 1.0)
	_gather.draw_string_outline(font, Vector2(0, -5), text, HORIZONTAL_ALIGNMENT_CENTER, width, 16, 4, Color.BLACK)
	_gather.draw_string(font, Vector2(0, -5), text, HORIZONTAL_ALIGNMENT_CENTER, width, 16, color)
	# The rare fish this water, weather and hour allow, under the prompt.
	var rare := _rare_line_for(cast) if GameSettings.fish_hints else ""
	if rare != "":
		_gather.draw_string_outline(font, Vector2(0, 26), rare, HORIZONTAL_ALIGNMENT_CENTER, width, 13, 3, Color.BLACK)
		_gather.draw_string(font, Vector2(0, 26), rare, HORIZONTAL_ALIGNMENT_CENTER, width, 13, UITheme.ON_WORLD_GOLD)


## The reel: the line's tension, with its green band and red end, and
## under it how far the catch has come in.
func _draw_reel(cast: FishingCast, font: Font, width: float) -> void:
	var running := cast.running()
	var text := "It's running! Ease off" if running else "Hold [%s] to reel, keep it in the green" % _fishing_control(true)
	var color := UITheme.ON_WORLD_GOLD if running else UITheme.ON_WORLD
	var meter := Rect2((width - 124.0) * 0.5, 1.0, 124.0, 8.0)
	var inner := Rect2(meter.position + Vector2(2, 2), Vector2(120.0, 4.0))
	_gather.draw_rect(meter, Color(0.071, 0.054, 0.040, 0.94))
	_gather.draw_rect(Rect2(inner.position + Vector2(inner.size.x * FishingCast.ZONE_LOW, 0), Vector2(inner.size.x * (FishingCast.ZONE_HIGH - FishingCast.ZONE_LOW), 4.0)), Color(0.32, 0.62, 0.3, 0.85))
	_gather.draw_rect(Rect2(inner.position + Vector2(inner.size.x * FishingCast.RED, 0), Vector2(inner.size.x * (1.0 - FishingCast.RED), 4.0)), Color(0.72, 0.2, 0.16, 0.9))
	var mark := roundf(inner.position.x + inner.size.x * cast.tension)
	_gather.draw_rect(Rect2(mark - 1.0, meter.position.y - 1.0, 2.0, meter.size.y + 2.0), Color.WHITE)
	_gather.draw_rect(meter, UITheme.METAL, false, 1.0)
	var catch_bar := Rect2(meter.position + Vector2(0, 10), Vector2(meter.size.x, 6.0))
	_gather.draw_rect(catch_bar, Color(0.071, 0.054, 0.040, 0.94))
	_gather.draw_rect(Rect2(catch_bar.position + Vector2(2, 2), Vector2(120.0 * clampf(cast.progress, 0.0, 1.0), 2.0)), UITheme.ON_WORLD_GOLD)
	_gather.draw_rect(catch_bar, UITheme.METAL, false, 1.0)
	_gather.draw_string_outline(font, Vector2(0, -5), text, HORIZONTAL_ALIGNMENT_CENTER, width, 16, 4, Color.BLACK)
	_gather.draw_string(font, Vector2(0, -5), text, HORIZONTAL_ALIGNMENT_CENTER, width, 16, color)


## Draws `bar` as an ornate gauge: a dark trough, the fill with a sheen and
## a slow "chip" trail showing what was just lost, bronze frame with corner
## studs, the icon in a little medallion and the numbers on top.
## The pixel-art frame round each bar: a rounded gold rim, its middle
## left open so the fill shows.
var _bar_frame: StyleBoxTexture = UITheme._frame("hud_bar", 10, 0)


## With `chip_on_drop` off, a drop leaves no trail unless "loss" is set on
## the returned trail (a real loss, not a reset). Returns the trail.
func _bind(bar: Control, fill: Color, icon: int, fraction: Callable, values: Callable = Callable(), chip_on_drop: bool = true) -> Dictionary:
	var trail := {"value": 1.0, "loss": false}
	bar.draw.connect(func() -> void:
		var size := bar.size
		var share := clampf(fraction.call(), 0.0, 1.0)
		if chip_on_drop or bool(trail["loss"]):
			trail["value"] = maxf(share, move_toward(float(trail["value"]), share, get_process_delta_time() * 0.6))
		else:
			trail["value"] = share
		if float(trail["value"]) <= share:
			trail["loss"] = false
		var framed: bool = size.y >= 16.0
		var inner := Rect2(Vector2(2, 2), size - Vector2(4, 4)) if framed else Rect2(Vector2.ZERO, size)
		bar.draw_rect(inner, fill.darkened(0.84))
		bar.draw_rect(Rect2(inner.position, Vector2(inner.size.x * trail["value"], inner.size.y)), Color(1.0, 0.92, 0.8, 0.5))
		var filled := Rect2(inner.position, Vector2(roundf(inner.size.x * share), inner.size.y))
		bar.draw_rect(filled, fill)
		bar.draw_rect(Rect2(filled.position, Vector2(filled.size.x, roundf(filled.size.y * 0.3))), fill.lightened(0.32))
		bar.draw_rect(Rect2(filled.position + Vector2(0, roundf(filled.size.y * 0.75)), Vector2(filled.size.x, filled.size.y - roundf(filled.size.y * 0.75))), fill.darkened(0.3))
		# A light glint sweeping along the fill.
		var sweep := fmod(Time.get_ticks_msec() / 1400.0, 1.6) - 0.3
		if share > 0.02 and sweep > 0.0 and sweep < 1.0:
			var x := roundf(inner.position.x + inner.size.x * share * sweep)
			bar.draw_rect(Rect2(x, inner.position.y, 4.0, inner.size.y), Color(1, 1, 1, 0.2))
		if framed:
			bar.draw_style_box(_bar_frame, Rect2(Vector2(-6, -6), size + Vector2(12, 12)))
		else:
			# A slim bar gets a slim gold line round it.
			bar.draw_rect(Rect2(Vector2(-1, -1), size + Vector2(2, 2)), Color("2a1606"), false, 1.0)
			bar.draw_rect(Rect2(Vector2(-2, -2), size + Vector2(4, 4)), Color("e0a640"), false, 1.0)
			bar.draw_rect(Rect2(Vector2(-3, -3), size + Vector2(6, 6)), Color("2a1606"), false, 1.0)
		if icon >= 0:
			# The pool's sign over the bar's left end.
			var medal := Vector2(-8.0, roundf(size.y / 2.0))
			# The heart on the health bar beats with the player's own.
			var beat := 13.0 * (1.0 + 0.2 * Heartbeat.pulse if icon == 35 else 1.0)
			if icon == 35 and Heartbeat.tension > 0.22:
				bar.draw_circle(medal, 16.0 + 4.0 * Heartbeat.pulse, Color(0.9, 0.15, 0.15, 0.3 * Heartbeat.pulse))
			if icon == 35 and Difficulty.hardcore:
				# Hardcore: the evil heart beats here instead.
				EVIL_HEART.draw(bar, medal.round(), 2, Time.get_ticks_msec() / 1000.0)
			else:
				bar.draw_texture_rect(ItemDB.icon(icon), Rect2(medal - Vector2(beat, beat), Vector2(beat, beat) * 2.0), false)
		if values.is_valid() and framed:
			# The numbers, light with a dark edge, after the medal.
			var font := UITheme.body_bold()
			var text: String = values.call()
			var font_size := UITheme.px(16 if size.y >= 22.0 else 15)
			var y := roundf(size.y / 2.0 + (font.get_ascent(font_size) - font.get_descent(font_size)) / 2.0)
			bar.draw_string_outline(font, Vector2(14.0, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 4, Color(0.08, 0.03, 0.02, 0.9))
			bar.draw_string(font, Vector2(14.0, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(1, 0.97, 0.9))
	)
	return trail


## The experience bar's trail (from _bind), lit only by a real loss.
var _xp_trail: Dictionary = {}


## Experience really taken (the death penalty): the bar shows the lost
## stretch draining away, and "-N XP" rises where the hero fell.
func _on_xp_lost(amount: int, _reason: String) -> void:
	if amount <= 0 or _xp_trail.is_empty():
		return
	var required := maxf(float(_player.leveling.xp_to_next()), 1.0)
	_xp_trail["value"] = clampf(float(_player.leveling.xp + amount) / required, 0.0, 1.0)
	_xp_trail["loss"] = true
	_xp_bar.queue_redraw()
	DamageNumber.spawn_text(_player.get_parent(), _player.global_position + Vector2(0, -44), "-%d XP" % amount, Color(0.9, 0.32, 0.28), 13)


## The hero's portrait, top left: their head and shoulders as they look
## now, behind a round gold frame with a crown.
func _portrait_frame(player: Player) -> void:
	var frame_art := UITheme.art("hud_portrait")
	var holder := Control.new()
	holder.name = "Portrait"
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.position = Vector2(8.0, 12.0)
	holder.size = frame_art.get_size()
	holder.scale = Vector2(0.86, 0.86)
	add_child(holder)
	_portrait_holder = holder
	# The face shows only inside the ring: a dark disc that clips it.
	var disc := Control.new()
	disc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	disc.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
	var centre := Vector2(44.0, 52.0)
	disc.position = centre - Vector2(36.0, 36.0)
	disc.size = Vector2(72.0, 72.0)
	disc.draw.connect(func() -> void:
		disc.draw_circle(Vector2(36.0, 36.0), 35.0, Color("2a1c12"))
		disc.draw_circle(Vector2(36.0, 30.0), 26.0, Color("3a2818"))
	)
	holder.add_child(disc)
	var face := MenuHub.HubPortrait.new()
	face.size = disc.size
	face.face_at = 0.46
	disc.add_child(face)
	face.setup(player)
	var ring := TextureRect.new()
	ring.texture = frame_art
	ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ring.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	holder.add_child(ring)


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

class_name ProgressionMenu
extends GameMenu
## What opens at which level (Unlocks): the five acts as tabs, and in each
## a track of milestones running down the page, a medallion for each
## level with the features it opens beside it as cards. Those already
## open are lit, the next milestone glows, the rest wait under a lock.
## The grind's milestone rewards (MilestoneRewards, 300-600) have rows of
## their own on the same track, between the features.

const CARD_WIDTH := 330.0

## A feature to show first (from a locked screen), or "".
var focus_id := ""

var _act := -1
var _title: Label
var _sub: Label
var _next: Label
var _bar: ProgressBar
var _count: Label
var _tabs: HBoxContainer
var _scroll: ScrollContainer
var _track: VBoxContainer
var _focus_card: Control


func _build() -> void:
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 18)
	content.add_child(top)
	var left := VBoxContainer.new()
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left.add_theme_constant_override("separation", 2)
	top.add_child(left)
	title = "Progression"
	_title = UITheme.heading("", 26)
	_sub = UITheme.label("", 15, UITheme.DIM)
	left.add_child(_sub)
	var right := VBoxContainer.new()
	right.custom_minimum_size = Vector2(380, 0)
	right.add_theme_constant_override("separation", 4)
	top.add_child(right)
	_next = UITheme.strong("", 16, UITheme.GOLD)
	_next.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	right.add_child(_next)
	_bar = ProgressBar.new()
	_bar.custom_minimum_size = Vector2(380, 14)
	_bar.show_percentage = false
	right.add_child(_bar)
	_count = UITheme.label("", 14, UITheme.DIM)
	_count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	right.add_child(_count)
	_tabs = HBoxContainer.new()
	_tabs.add_theme_constant_override("separation", 6)
	content.add_child(_tabs)
	var frame := UITheme.inset_panel()
	frame.size_flags_vertical = Control.SIZE_EXPAND_FILL
	content.add_child(frame)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	frame.add_child(_scroll)
	_track = VBoxContainer.new()
	_track.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_track.add_theme_constant_override("separation", 0)
	_scroll.add_child(_track)


func refresh() -> void:
	var level := player.leveling.level
	var room := available_size()
	_scroll.custom_minimum_size = Vector2(minf(room.x - 40.0, 980.0), maxf(room.y - 216.0, 260.0))
	var act := Unlocks.act_of(level)
	_title.text = "Progression"
	_sub.text = "Level %d  ·  %s  ·  %s" % [level, act["name"], act["text"]]
	var next := Unlocks.next_milestone(level)
	if next < 0:
		_next.text = "Everything is open."
		_bar.value = 100.0
	else:
		var names: Array = Unlocks.opening_at(next).map(func(f: Dictionary) -> String: return str(f["name"]))
		_next.text = "Next at level %d: %s" % [next, " and ".join(names)]
		var previous := 1
		for milestone: int in Unlocks.milestones():
			if milestone <= level:
				previous = milestone
		_bar.max_value = 1000.0
		var span := maxf(float(next - previous), 1.0)
		var within := float(level - previous) + float(player.leveling.xp) / maxf(float(player.leveling.xp_to_next()), 1.0)
		_bar.value = clampf(within / span, 0.0, 1.0) * 1000.0
	var open_now := Unlocks.FEATURES.filter(func(f: Dictionary) -> bool: return Unlocks.reached(player, f, level)).size()
	_count.text = "%d of %d features open  ·  %d levels to the next" % [open_now, Unlocks.FEATURES.size(), maxi(next - level, 0)] if next > 0 else "%d of %d features open" % [open_now, Unlocks.FEATURES.size()]
	# The act shown: the one holding the feature asked for, else your own.
	if focus_id != "":
		_act = _act_index(Unlocks.level_of(focus_id))
	elif _act < 0:
		_act = _act_index(level)
	_build_tabs(level)
	_build_track(level)
	if _focus_card:
		_scroll_to.call_deferred(_focus_card)
	focus_id = ""


func _act_index(level: int) -> int:
	var found := 0
	for index in Unlocks.ACTS.size():
		if level >= int(Unlocks.ACTS[index]["from"]):
			found = index
	return found


func _build_tabs(level: int) -> void:
	for child in _tabs.get_children():
		child.queue_free()
	for index in Unlocks.ACTS.size():
		var act: Dictionary = Unlocks.ACTS[index]
		var inside: Array = Unlocks.FEATURES.filter(func(f: Dictionary) -> bool: return int(f["level"]) >= int(act["from"]) and int(f["level"]) <= int(act["to"]))
		var open := inside.filter(func(f: Dictionary) -> bool: return Unlocks.reached(player, f, level)).size()
		var label := "%s\n%d / %d" % [str(act["name"]).get_slice(": ", 1), open, inside.size()]
		var i := index
		var tab := UITheme.tab(label, func() -> void:
			_act = i
			refresh()
		, 150.0)
		tab.toggle_mode = true
		tab.button_pressed = index == _act
		if level < int(act["from"]):
			tab.icon = UITheme.lock_texture()
		elif open == inside.size():
			tab.icon = UITheme.tick_texture()
		_tabs.add_child(tab)
	# The Heartline: one track that everything feeds (see Heartline).
	var line := _heartline()
	if line:
		var heart_tab := UITheme.tab("Heartline\nRank %d / %d" % [line.rank, Heartline.MAX_RANK], func() -> void:
			_act = Unlocks.ACTS.size()
			refresh()
		, 150.0)
		heart_tab.toggle_mode = true
		heart_tab.button_pressed = _act == Unlocks.ACTS.size()
		_tabs.add_child(heart_tab)


func _build_track(level: int) -> void:
	for child in _track.get_children():
		_track.remove_child(child)
		child.queue_free()
	_focus_card = null
	if _act >= Unlocks.ACTS.size():
		_build_heartline()
		return
	var act: Dictionary = Unlocks.ACTS[_act]
	var heading := UITheme.heading(act["name"], 22)
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_track.add_child(heading)
	var line := UITheme.label("Levels %d to %d. %s" % [maxi(int(act["from"]), 1), int(act["to"]), act["text"]], 15, UITheme.DIM)
	line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_track.add_child(line)
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 10)
	_track.add_child(gap)
	var levels: Array = Unlocks.milestones().filter(func(l: int) -> bool: return l >= int(act["from"]) and l <= int(act["to"]))
	var next := Unlocks.next_milestone(level)
	var next_reward := MilestoneRewards.next_after(level)
	var reward_levels: Array = MilestoneRewards.levels().filter(func(l: int) -> bool: return _act_index(l) == _act)
	var rows: Array = []
	if _act == 0:
		rows.append(1)
	rows.append_array(levels)
	for reward_level: int in reward_levels:
		if not reward_level in rows:
			rows.append(reward_level)
	rows.sort()
	for index in rows.size():
		var milestone: int = rows[index]
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 14)
		_track.add_child(row)
		var medal := Medallion.new()
		medal.level = milestone
		medal.state = 2 if milestone <= level else 1 if milestone == next or milestone == next_reward else 0
		medal.first = index == 0
		medal.last = index == rows.size() - 1
		medal.reached_next = rows[mini(index + 1, rows.size() - 1)] <= level
		row.add_child(medal)
		var cards := HFlowContainer.new()
		cards.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		cards.add_theme_constant_override("h_separation", 10)
		cards.add_theme_constant_override("v_separation", 10)
		row.add_child(cards)
		if milestone == 1:
			cards.add_child(_start_card())
			continue
		for feature: Dictionary in Unlocks.shown_at(milestone):
			var card := _card(feature, level, milestone == next and str(feature.get("after", "")) == "")
			cards.add_child(card)
			if feature["id"] == focus_id:
				_focus_card = card
		for reward: Dictionary in MilestoneRewards.at(milestone):
			cards.add_child(_reward_card(reward, level, milestone == next_reward))


## The basics open from the first step.
func _start_card() -> Control:
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UITheme.card("card_selected"))
	panel.custom_minimum_size = Vector2(CARD_WIDTH * 2.0 + 10.0, 0)
	var box := VBoxContainer.new()
	panel.add_child(box)
	box.add_child(UITheme.strong("From the first step", 17, UITheme.HEADING))
	box.add_child(UITheme.paragraph("Fighting with your class and your fists, gathering, crafting and cooking, upgrading weapons, villages and merchants, errands and the Quest Book, the map, your race, your class and your main profession.", CARD_WIDTH * 2.0 - 20.0, 14, UITheme.TEXT))
	return panel


func _card(feature: Dictionary, level: int, is_next: bool) -> Control:
	var open := Unlocks.reached(player, feature, level)
	var coming: bool = feature.get("coming", false)
	var panel := PanelContainer.new()
	var focused: bool = feature["id"] == focus_id
	panel.add_theme_stylebox_override("panel", UITheme.card("card_hover" if focused else "card_selected" if open else "card" if is_next else "card_dim"))
	panel.custom_minimum_size = Vector2(CARD_WIDTH, 96)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	panel.add_child(row)
	var picture := TextureRect.new()
	picture.texture = Unlocks.icon(feature["id"])
	picture.custom_minimum_size = Vector2(44, 44)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	picture.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	if not open:
		picture.modulate = Color(0.55, 0.55, 0.6, 0.85)
	row.add_child(picture)
	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", 2)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(words)
	words.add_child(UITheme.strong(feature["name"], 17, UITheme.HEADING if open or is_next else UITheme.DIM))
	words.add_child(UITheme.paragraph(feature["text"], CARD_WIDTH - 80.0, 14, UITheme.TEXT if open or is_next else UITheme.DIM))
	var status := HBoxContainer.new()
	status.add_theme_constant_override("separation", 6)
	words.add_child(status)
	var mark := TextureRect.new()
	mark.texture = UITheme.tick_texture() if open else UITheme.lock_texture()
	mark.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	status.add_child(mark)
	var said := ""
	var colour := UITheme.DIM
	if coming:
		said = "Coming in a later update"
		colour = UITheme.INFO
	elif open:
		said = "Open" + ("  ·  click to open" if feature.has("screen") else "")
		colour = UITheme.GOOD
	elif is_next:
		said = "Next  ·  %d levels to go" % (int(feature["level"]) - level)
		colour = UITheme.GOLD
	else:
		said = Unlocks.opens_text(feature["id"])
	status.add_child(UITheme.label(said, 14, colour))
	if open and feature.has("screen") and not coming:
		panel.mouse_filter = Control.MOUSE_FILTER_STOP
		panel.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		var screen: String = feature["screen"]
		panel.gui_input.connect(func(event: InputEvent) -> void:
			if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
				var menus: Node = player.get_parent().get_node_or_null("Menus")
				if menus:
					menus.open(screen))
	return panel


## A milestone reward of the grind: a title, a look or a recipe.
func _reward_card(reward: Dictionary, level: int, is_next: bool) -> Control:
	var earned: bool = int(reward["level"]) <= level
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UITheme.card("card_selected" if earned else "card" if is_next else "card_dim"))
	panel.custom_minimum_size = Vector2(CARD_WIDTH, 96)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	panel.add_child(row)
	var picture := TextureRect.new()
	picture.texture = MilestoneRewards.icon(reward)
	picture.custom_minimum_size = Vector2(44, 44)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	picture.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	if not earned:
		picture.modulate = Color(0.55, 0.55, 0.6, 0.85)
	row.add_child(picture)
	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", 2)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(words)
	words.add_child(UITheme.label("MILESTONE REWARD", 12, UITheme.GOLD if earned or is_next else UITheme.DIM))
	words.add_child(UITheme.strong(reward["name"], 17, UITheme.HEADING if earned or is_next else UITheme.DIM))
	words.add_child(UITheme.paragraph(reward["text"], CARD_WIDTH - 80.0, 14, UITheme.TEXT if earned or is_next else UITheme.DIM))
	var status := HBoxContainer.new()
	status.add_theme_constant_override("separation", 6)
	words.add_child(status)
	var mark := TextureRect.new()
	mark.texture = UITheme.tick_texture() if earned else UITheme.lock_texture()
	mark.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	status.add_child(mark)
	var where := {"title": "  ·  wear it under Titles", "look": "  ·  in the Wardrobe", "recipe": "  ·  at a crafting table"}
	if earned:
		status.add_child(UITheme.label("Earned" + str(where.get(reward["kind"], "")), 14, UITheme.GOOD))
	elif is_next:
		status.add_child(UITheme.label("Next  ·  %d levels to go" % (int(reward["level"]) - level), 14, UITheme.GOLD))
	else:
		status.add_child(UITheme.label("At level %d" % int(reward["level"]), 14, UITheme.DIM))
	return panel


func _scroll_to(target: Control) -> void:
	if is_instance_valid(target):
		_scroll.ensure_control_visible(target)


## A level on the track: a round medallion with the level in it, on a
## line that runs down the page between milestones. Lit gold once
## reached, glowing on the next one, dark and locked after.
class Medallion:
	extends Control
	var level := 1
	## 0 locked, 1 next, 2 reached.
	var state := 0
	var first := false
	var last := false
	var reached_next := false
	var _t := 0.0

	func _ready() -> void:
		custom_minimum_size = Vector2(86, 118)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _process(delta: float) -> void:
		if state == 1 and is_visible_in_tree():
			_t += delta
			queue_redraw()

	func _draw() -> void:
		var middle := Vector2(size.x / 2.0, 44.0).round()
		var lit := Color(UITheme.METAL)
		var dark := Color(UITheme.LINE, 0.8)
		# The line: up to the last milestone, and down to the next.
		if not first:
			draw_rect(Rect2(middle.x - 2, 0, 4, middle.y - 26), lit if state == 2 or state == 1 else dark)
		if not last:
			draw_rect(Rect2(middle.x - 2, middle.y + 26, 4, size.y - middle.y - 26), lit if reached_next else dark)
		var ring := 24.0
		if state == 1:
			var pulse := 0.5 + 0.5 * sin(_t * 3.0)
			draw_circle(middle, ring + 6.0 + pulse * 3.0, Color(UITheme.GOLD, 0.18 + 0.12 * pulse))
		draw_circle(middle, ring + 2.0, Color(0, 0, 0, 0.6))
		draw_circle(middle, ring, Color(UITheme.WELL))
		draw_arc(middle, ring - 1.0, 0.0, TAU, 40, lit if state > 0 else dark, 3.0)
		if state == 2:
			draw_circle(middle, ring - 5.0, Color(UITheme.METAL, 0.35))
		var font := UITheme.bold()
		var text := str(level)
		var size_px := 19 if level < 1000 else 16
		var colour := UITheme.ON_WORLD_GOLD if state > 0 else UITheme.ON_WORLD_DIM
		draw_string(font, middle + Vector2(-ring, 7), text, HORIZONTAL_ALIGNMENT_CENTER, ring * 2.0, size_px, colour)
		draw_string(UITheme.body(), middle + Vector2(-40, ring + 18), "LEVEL", HORIZONTAL_ALIGNMENT_CENTER, 80.0, 11, UITheme.DIM)


func _heartline() -> Heartline:
	return player.get_parent().get_node_or_null("Heartline") as Heartline if player and player.get_parent() else null


## The Heartline tab: rank, where the points came from, and the perks.
func _build_heartline() -> void:
	var line := _heartline()
	if line == null:
		return
	var heading := UITheme.heading("The Heartline  ·  Rank %d" % line.rank, 22)
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_track.add_child(heading)
	var next_text := "Every rank: +%s%% damage, magic, armour and health." % str(snappedf(Heartline.PER_RANK * 100.0, 0.1))
	if line.rank < Heartline.MAX_RANK:
		next_text = "%d Heart points. Rank %d at %d.  %s" % [line.points, line.rank + 1, Heartline.points_for(line.rank + 1), next_text]
	else:
		next_text = "%d Heart points: the whole line is yours.  %s" % [line.points, next_text]
	var sub := UITheme.label(next_text, 15, UITheme.DIM)
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_track.add_child(sub)
	var bar := ProgressBar.new()
	bar.custom_minimum_size = Vector2(600, 14)
	bar.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	bar.show_percentage = false
	var low := Heartline.points_for(line.rank)
	var high := Heartline.points_for(mini(line.rank + 1, Heartline.MAX_RANK))
	bar.max_value = maxf(float(high - low), 1.0)
	bar.value = clampf(float(line.points - low), 0.0, bar.max_value) if line.rank < Heartline.MAX_RANK else bar.max_value
	_track.add_child(bar)
	var columns := HBoxContainer.new()
	columns.add_theme_constant_override("separation", 20)
	_track.add_child(columns)
	# Where the points come from.
	var sources := PanelContainer.new()
	sources.add_theme_stylebox_override("panel", UITheme.card("card"))
	sources.custom_minimum_size = Vector2(CARD_WIDTH + 60.0, 0)
	columns.add_child(sources)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 3)
	sources.add_child(list)
	list.add_child(UITheme.strong("Everything feeds it", 17, UITheme.HEADING))
	for row: Array in line.breakdown():
		list.add_child(UITheme.label("%s: %d  (%d points)" % [row[0], row[1], row[2]], 14, UITheme.TEXT if int(row[2]) > 0 else UITheme.DIM))
	# The perks along the way.
	var perks := VBoxContainer.new()
	perks.add_theme_constant_override("separation", 8)
	perks.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	columns.add_child(perks)
	for at: int in Heartline.PERKS:
		var perk: Array = Heartline.PERKS[at]
		var reached: bool = line.rank >= at
		var panel := PanelContainer.new()
		panel.add_theme_stylebox_override("panel", UITheme.card("card_selected" if reached else "card_dim"))
		var box := VBoxContainer.new()
		panel.add_child(box)
		box.add_child(UITheme.strong("Rank %d  ·  %s" % [at, perk[1]], 16, UITheme.HEADING if reached else UITheme.DIM))
		box.add_child(UITheme.paragraph(str(perk[2]), CARD_WIDTH, 14, UITheme.TEXT if reached else UITheme.DIM))
		perks.add_child(panel)

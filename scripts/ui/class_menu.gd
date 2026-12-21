class_name ClassMenu
extends GameMenu
## The class's own tree: its class level and experience (from abilities
## used and enemies defeated), its six abilities opening one by one along
## a path as the class level climbs, and its passives, bought with class
## points (one per class level). Older worlds still without a class choose
## one here at level 10, for good, with a confirmation that says so.

var _title: Label
var _note: Label
var _choose_box: GridContainer
var _tree_box: HBoxContainer
var _details: RichTextLabel
var _message: Label


## Where each node of a tree sits, as fractions of its panel: a path that
## winds down the panel so the tree reads as a tree, not a list.
const LAYOUT: Array[Vector2] = [Vector2(0.5, 0.13), Vector2(0.25, 0.38), Vector2(0.75, 0.62), Vector2(0.5, 0.87)]
## The six abilities wind further down their panel.
const ABILITY_LAYOUT: Array[Vector2] = [Vector2(0.5, 0.08), Vector2(0.24, 0.25), Vector2(0.76, 0.42), Vector2(0.24, 0.59), Vector2(0.76, 0.76), Vector2(0.5, 0.92)]
const NODE := 56.0

var _left: VBoxContainer
var _portrait: LookPreview
var _class_name: Label
var _class_text: Label
var _points: Label
var _trees: Dictionary = {}
var _picked := ""
var _picked_ability := false
var _picked_entry: Array = []
var _detail_icon: TextureRect
var _learn: Button
var _to_abilities: Button
## The class a card was chosen for, waiting on Confirm in the pop-up.
var _pending := ""


func _build() -> void:
	# The title is on the window's plaque; this label only carries it.
	title = "Class"
	_title = UITheme.heading("", 28)
	_note = UITheme.label("", 15, UITheme.DIM)
	_note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(_note)
	_choose_box = GridContainer.new()
	_choose_box.columns = 4
	_choose_box.add_theme_constant_override("h_separation", 14)
	_choose_box.add_theme_constant_override("v_separation", 14)
	content.add_child(_choose_box)
	for id in HeroClasses.CHOICES:
		_choose_box.add_child(_card(id))
	# A question left open closes with the screen.
	visibility_changed.connect(func() -> void:
		if not is_visible_in_tree():
			for popup in find_children("*", "PopupPanel", false, false):
				(popup as PopupPanel).hide()
	)
	_tree_box = HBoxContainer.new()
	_tree_box.add_theme_constant_override("separation", 12)
	content.add_child(_tree_box)

	# --- left: the classes, and you in yours
	var left_panel := UITheme.inset_panel()
	_tree_box.add_child(left_panel)
	_left = VBoxContainer.new()
	_left.add_theme_constant_override("separation", 6)
	_left.custom_minimum_size.x = 210.0
	left_panel.add_child(_left)
	_portrait = LookPreview.new()
	_portrait.custom_minimum_size = Vector2(210.0, 190.0)
	_portrait.zoom = 2.4
	_portrait.framed = false
	_left.add_child(_portrait)
	_class_name = UITheme.heading("", 20)
	_class_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_left.add_child(_class_name)
	_class_text = UITheme.label("", 14, UITheme.DIM)
	_class_text.autowrap_mode = TextServer.AUTOWRAP_WORD
	_class_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_class_text.custom_minimum_size.x = 210.0
	_left.add_child(_class_text)
	_level_line = UITheme.strong("", 16, UITheme.HEADING)
	_level_line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_left.add_child(_level_line)
	_xp_bar = ProgressBar.new()
	_xp_bar.show_percentage = false
	_xp_bar.custom_minimum_size = Vector2(210.0, 12.0)
	_left.add_child(_xp_bar)
	_xp_words = UITheme.label("", 13, UITheme.DIM)
	_xp_words.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_xp_words.autowrap_mode = TextServer.AUTOWRAP_WORD
	_xp_words.custom_minimum_size.x = 210.0
	_left.add_child(_xp_words)
	_points = UITheme.strong("", 16, UITheme.GOLD)
	_points.autowrap_mode = TextServer.AUTOWRAP_WORD
	_points.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_points.custom_minimum_size.x = 210.0
	_left.add_child(_points)
	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_left.add_child(spacer)
	# The other classes, out of the way: a list in a pop-up.
	_second_button = UITheme.button("Second class...", _show_second_class, 210.0)
	_left.add_child(_second_button)
	var others := UITheme.button("Other classes...", _show_other_classes, 210.0)
	others.tooltip_text = "See what the other classes were. Your class is for life."
	_left.add_child(others)

	# --- middle: the two trees
	for column: Array in [["abilities", "Class Abilities", "Open as your class level climbs; they go on the Class set."], ["passives", "Passives", "Lasting gifts, bought with class points."]]:
		var panel := UITheme.inset_panel()
		_tree_box.add_child(panel)
		var box := VBoxContainer.new()
		box.add_theme_constant_override("separation", 6)
		panel.add_child(box)
		var head := UITheme.ribbon_header(column[1], 236.0)
		head.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		box.add_child(head)
		var sub := UITheme.label(column[2], 14, UITheme.DIM)
		sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		sub.autowrap_mode = TextServer.AUTOWRAP_WORD
		sub.custom_minimum_size.x = 276.0
		box.add_child(sub)
		var canvas := Control.new()
		canvas.custom_minimum_size = Vector2(276.0, 392.0 if column[0] == "abilities" else 380.0)
		canvas.draw.connect(_draw_links.bind(canvas, column[0]))
		box.add_child(canvas)
		# Room for the lowest node's name under the canvas.
		var foot := Control.new()
		foot.custom_minimum_size.y = 14.0
		box.add_child(foot)
		_trees[column[0]] = canvas

	# --- right: the chosen node
	var right := UITheme.inset_panel()
	_tree_box.add_child(right)
	var right_box := VBoxContainer.new()
	right_box.add_theme_constant_override("separation", 8)
	right_box.custom_minimum_size.x = 290.0
	right.add_child(right_box)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 10)
	right_box.add_child(top)
	_detail_icon = TextureRect.new()
	_detail_icon.custom_minimum_size = Vector2(64, 64)
	_detail_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_detail_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	top.add_child(_detail_icon)
	_details = RichTextLabel.new()
	_details.bbcode_enabled = true
	_details.fit_content = true
	_details.scroll_active = false
	_details.custom_minimum_size = Vector2(216, 0)
	UITheme.font_size(_details, 15, "normal_font_size")
	_details.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_child(_details)
	_ranks = RichTextLabel.new()
	_ranks.bbcode_enabled = true
	_ranks.fit_content = true
	_ranks.scroll_active = false
	_ranks.custom_minimum_size = Vector2(290, 200)
	UITheme.font_size(_ranks, 15, "normal_font_size")
	_ranks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	right_box.add_child(_ranks)
	var fill := Control.new()
	fill.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right_box.add_child(fill)
	_message = UITheme.reason("", 290.0)
	right_box.add_child(_message)
	_learn = UITheme.primary_button("Learn", func() -> void:
		if _picked != "":
			_message.text = "" if player.learn_class_node(_picked) else player.class_node_problem(_picked)
			refresh()
	, 290.0)
	right_box.add_child(_learn)
	# Learning an active skill does not put it on a key: this goes to where that is done.
	_to_abilities = UITheme.button("Go to Abilities to assign it", func() -> void: Events.screen_requested.emit("abilities"), 290.0)
	right_box.add_child(_to_abilities)
	player.class_changed.connect(refresh_if_open)


var _ranks: RichTextLabel
var _level_line: Label
var _xp_bar: ProgressBar
var _xp_words: Label


func refresh() -> void:
	var chosen: bool = player.class_id != "adventurer"
	var level := player.leveling.level
	_choose_box.visible = not chosen
	_tree_box.visible = chosen
	_title.text = "Class Progression" if chosen else "Choose Your Class"
	if title != _title.text:
		set_title(_title.text)
	if not chosen:
		if level < HeroClasses.CHOICE_LEVEL:
			_note.text = "Reach level %d to choose a class. You are level %d." % [HeroClasses.CHOICE_LEVEL, level]
		else:
			_note.text = "Choose your path. This choice is for life: it cannot be changed later."
		for card in _choose_box.get_children():
			var button := card.find_child("Choose", true, false) as Button
			button.disabled = level < HeroClasses.CHOICE_LEVEL
			button.tooltip_text = "Reach level %d first." % HeroClasses.CHOICE_LEVEL if button.disabled else ""
			(card as PanelContainer).add_theme_stylebox_override("panel", UITheme.card("card_selected" if card.name == _pending else "card", 10))
		return
	var data: Dictionary = HeroClasses.CLASSES[player.class_id]
	_note.text = ",  ".join(HeroClasses.describe_bonuses(player.class_id))
	var top: bool = player.class_level >= HeroClasses.MAX_CLASS_LEVEL
	_level_line.text = "Class level %d%s" % [player.class_level, " (highest)" if top else ""]
	_xp_bar.max_value = HeroClasses.xp_to_next(player.class_level)
	_xp_bar.value = _xp_bar.max_value if top else float(player.class_xp)
	_xp_words.text = "Class experience comes from using abilities (class abilities most) and defeating enemies." if top else "%d / %d class experience. Use abilities (class ones most) and defeat enemies." % [player.class_xp, HeroClasses.xp_to_next(player.class_level)]
	_portrait.show_look(player.appearance)
	_portrait.play("attack")
	_class_name.text = data["name"] + ((" / " + str(HeroClasses.CLASSES[player.second_class]["name"])) if player.second_class != "" else "")
	_second_button.text = "Second class..." if player.second_class == "" else "Second: %s" % HeroClasses.CLASSES[player.second_class]["name"]
	if player.second_points_free() > 0:
		_second_button.text += "  ·  %d point%s" % [player.second_points_free(), "" if player.second_points_free() == 1 else "s"]
	_second_button.tooltip_text = "Opens at level %d." % HeroClasses.SECOND_CLASS_LEVEL if player.second_class == "" and level < HeroClasses.SECOND_CLASS_LEVEL else ""
	_class_text.text = data["text"]
	_points.text = "%d class point%s free" % [player.class_points_free(), "" if player.class_points_free() == 1 else "s"]
	var tree: Dictionary = HeroClasses.TREES[player.class_id]
	_fill_tree("abilities", tree["abilities"])
	_fill_tree("passives", tree["passives"])
	if _picked == "" or not _picked_entry in (tree["abilities"] + tree["passives"]):
		_pick(tree["abilities"][0][0], true, tree["abilities"][0])
	else:
		_pick(_picked, _picked_ability, _picked_entry)


## Lays out one tree's nodes: framed icons with rank badges.
func _fill_tree(column: String, entries: Array) -> void:
	var canvas: Control = _trees[column]
	for child in canvas.get_children():
		child.queue_free()
	var abilities: bool = column == "abilities"
	for index in entries.size():
		var entry: Array = entries[index]
		var id: String = entry[0]
		var rank: int = (1 if player.has_class_node(id) else 0) if abilities else player.class_ranks.get(id, 0)
		var max_rank: int = 1 if abilities else entry[2]
		var problem := player.class_node_problem(id)
		var learned: bool = rank > 0
		var open: bool = problem == "" and rank < max_rank
		var layout: Array[Vector2] = ABILITY_LAYOUT if abilities else LAYOUT
		var at: Vector2 = layout[mini(index, layout.size() - 1)] * canvas.custom_minimum_size - Vector2(NODE, NODE) / 2.0
		var node := Button.new()
		node.position = at
		node.size = Vector2(NODE, NODE)
		node.custom_minimum_size = Vector2(NODE, NODE)
		# Learned is gold; can be learned now is lit; chosen is a white ring
		# round whichever it is, so the three never look alike.
		var style := UITheme.slot("slot_active" if learned else "slot_hover" if open else "slot")
		var hover := UITheme.slot("slot_active" if learned else "slot_hover")
		node.add_theme_stylebox_override("normal", style)
		node.add_theme_stylebox_override("hover", hover)
		node.add_theme_stylebox_override("pressed", hover)
		var picture := TextureRect.new()
		picture.texture = AbilityDB.icon(id) if abilities else ItemDB.icon(entry[4])
		picture.modulate = Color.WHITE if learned or open else Color(0.45, 0.45, 0.5)
		picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 10)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
		node.add_child(picture)
		var badge := UITheme.label(("Open" if learned else "Lv %d" % int(entry[1])) if abilities else "%d / %d" % [rank, max_rank], 14, UITheme.GOLD if learned else UITheme.TEXT)
		badge.add_theme_font_override("font", UITheme.body_bold())
		badge.add_theme_color_override("font_outline_color", Color.BLACK)
		badge.add_theme_constant_override("outline_size", 4)
		badge.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
		badge.offset_top = -19.0
		badge.offset_bottom = -3.0
		badge.offset_right = -5.0
		badge.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
		node.add_child(badge)
		if id == _picked:
			var ring := ReferenceRect.new()
			ring.border_color = Color.WHITE
			ring.border_width = 2.0
			ring.editor_only = false
			ring.position = at - Vector2(5, 5)
			ring.size = Vector2(NODE + 10.0, NODE + 10.0)
			ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
			canvas.add_child(ring)
		if not learned and not open and rank < max_rank:
			var lock := TextureRect.new()
			lock.texture = UITheme.lock_texture()
			lock.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			lock.position = Vector2(4, 4)
			lock.size = Vector2(16, 16)
			lock.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			lock.mouse_filter = Control.MOUSE_FILTER_IGNORE
			node.add_child(lock)
		var title: String = AbilityDB.ABILITIES[id]["name"] if abilities else entry[1]
		var caption := UITheme.label(title, 14, UITheme.TEXT if learned or open else UITheme.DIM)
		caption.position = at + Vector2(-46.0, NODE + 4.0)
		caption.size = Vector2(NODE + 92.0, 18.0)
		caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		caption.mouse_filter = Control.MOUSE_FILTER_IGNORE
		canvas.add_child(caption)
		node.pressed.connect(func() -> void:
			_pick(id, abilities, entry)
			refresh()
		)
		node.mouse_entered.connect(func() -> void: _pick(id, abilities, entry))
		UITheme.sounds(node)
		canvas.add_child(node)
	canvas.queue_redraw()


## The lines between a tree's nodes: gold where the path is learned.
func _draw_links(canvas: Control, column: String) -> void:
	if player == null or player.class_id == "adventurer":
		return
	var entries: Array = HeroClasses.TREES[player.class_id][column]
	var layout: Array[Vector2] = ABILITY_LAYOUT if column == "abilities" else LAYOUT
	for index in range(1, entries.size()):
		var from: Vector2 = layout[index - 1] * canvas.custom_minimum_size
		var to: Vector2 = layout[mini(index, layout.size() - 1)] * canvas.custom_minimum_size
		var learned: bool = player.has_class_node(entries[index][0])
		var color := UITheme.GOLD if learned else Color(0.32, 0.32, 0.4)
		# An elbow: out of the parent's side, across, then down into the
		# child, so it never runs through a caption.
		var side := signf(to.x - from.x) if not is_equal_approx(to.x, from.x) else 0.0
		var start := from + (Vector2(side * NODE / 2.0, 0.0) if side != 0.0 else Vector2(0.0, NODE / 2.0 + 18.0))
		var points := PackedVector2Array([start, Vector2(to.x, start.y), to - Vector2(0, NODE / 2.0)])
		if learned:
			canvas.draw_polyline(points, Color(1.0, 0.8, 0.35, 0.3), 7.0)
		canvas.draw_polyline(points, color, 3.0)
		canvas.draw_colored_polygon(PackedVector2Array([points[2] + Vector2(-5, -7), points[2] + Vector2(5, -7), points[2]]), color)


## Shows one node: what it is, and every rank of it.
func _pick(id: String, ability: bool, entry: Array) -> void:
	_picked = id
	_picked_ability = ability
	_picked_entry = entry
	var rank: int = (1 if player.has_class_node(id) else 0) if ability else player.class_ranks.get(id, 0)
	var max_rank: int = 1 if ability else entry[2]
	var head: PackedStringArray = []
	var ranks: PackedStringArray = []
	if ability:
		var data: Dictionary = AbilityDB.ABILITIES[id]
		_detail_icon.texture = AbilityDB.icon(id)
		head.append("[font_size=20][color=#%s]%s[/color][/font_size]" % [UITheme.HEADING.to_html(false), data["name"]])
		head.append("[color=#%s]Class ability  -  opens at class level %d[/color]" % [UITheme.DIM.to_html(false), entry[1]])
		head.append(("[color=#%s]Open  ·  Tier %s  ·  %s %d[/color]" % [UITheme.GOLD.to_html(false), AbilityTiers.NAMES[player.abilities.rank(id)],
			AbilityMastery.rank_name(player.abilities.mastery_level(id)), player.abilities.mastery_level(id)]) if rank > 0 else "[color=#%s]Not yet open[/color]" % UITheme.DIM.to_html(false))
		ranks.append(data["text"])
		ranks.append("")
		var costs: PackedStringArray = []
		if data.get("stamina", 0.0) > 0.0:
			costs.append("%d stamina" % roundi(data["stamina"]))
		if data.get("mana", 0.0) > 0.0:
			costs.append("%d mana" % roundi(data["mana"]))
		ranks.append("[color=#%s]Cooldown %ss   Costs %s[/color]" % [UITheme.INFO.to_html(false), str(data["cooldown"]), " and ".join(costs) if not costs.is_empty() else "nothing"])
		ranks.append("")
		ranks.append("[color=#%s]It goes on the Class set (Tab switches sets): place it on the Abilities screen. Its tier rises with your class tier (class levels %s); its mastery grows as you use it well in combat.[/color]" % [UITheme.DIM.to_html(false), ", ".join(PackedStringArray(HeroClasses.CLASS_TIERS.map(func(l: int) -> String: return str(l))))])
	else:
		_detail_icon.texture = ItemDB.icon(entry[4])
		head.append("[font_size=20][color=#%s]%s[/color][/font_size]" % [UITheme.HEADING.to_html(false), entry[1]])
		head.append("[color=#%s]Passive[/color]" % UITheme.DIM.to_html(false))
		head.append("Rank: [color=#%s]%d / %d[/color]" % [UITheme.GOLD.to_html(false), rank, max_rank])
		for step in range(1, max_rank + 1):
			var parts: PackedStringArray = []
			for stat: String in entry[3]:
				for kind: String in entry[3][stat]:
					var amount: float = entry[3][stat][kind] * step
					var text := ItemDB.describe_modifier({"stat": stat, "kind": kind, "value": absf(amount)})
					parts.append(text if amount >= 0.0 else "-" + text.substr(1))
			var reached: bool = rank >= step
			ranks.append("[color=#%s]Rank %d[/color]   [color=#%s]%s[/color]" % [(UITheme.GOLD if reached else UITheme.DIM).to_html(false), step,
				(UITheme.GOOD if reached else UITheme.TEXT).to_html(false), ", ".join(parts)])
		if entry.size() > 5:
			ranks.append("[color=#%s]%s[/color]" % [UITheme.INFO.to_html(false), entry[5]])
	var problem := player.class_node_problem(id)
	_message.text = ""
	_details.text = "\n".join(head)
	_ranks.text = "\n".join(ranks)
	_learn.visible = not ability
	_learn.disabled = problem != ""
	_learn.text = "Fully learned" if rank >= max_rank else "Learn  ·  1 class point" if rank == 0 else "Learn rank %d  ·  1 class point" % (rank + 1)
	_to_abilities.visible = ability and rank > 0
	if problem != "" and problem != "Fully learned." and problem != "Unlocked.":
		_message.text = problem


func _card(id: String) -> Control:
	var data: Dictionary = HeroClasses.CLASSES[id]
	var card := PanelContainer.new()
	card.name = id
	card.add_theme_stylebox_override("panel", UITheme.card("card", 10))
	card.custom_minimum_size = Vector2(268.0, 0.0)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	card.add_child(box)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 8)
	head.add_child(UITheme.icon(data["icon"], 26.0))
	head.add_child(UITheme.heading(data["name"], 20))
	box.add_child(head)
	var text := UITheme.label(data["text"], 15, UITheme.TEXT)
	text.autowrap_mode = TextServer.AUTOWRAP_WORD
	text.custom_minimum_size = Vector2(244.0, 0.0)
	box.add_child(text)
	# The strengths.
	var bonuses := UITheme.label("  ·  ".join(HeroClasses.describe_bonuses(id)), 14, UITheme.GOOD)
	bonuses.autowrap_mode = TextServer.AUTOWRAP_WORD
	bonuses.custom_minimum_size = Vector2(244.0, 0.0)
	bonuses.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.add_child(bonuses)
	# Its abilities are named when the card is pointed at.
	var names: PackedStringArray = []
	for entry: Array in HeroClasses.TREES[id]["abilities"]:
		names.append(AbilityDB.ABILITIES[entry[0]]["name"])
	card.tooltip_text = "Abilities: " + ", ".join(names)
	var button := UITheme.button("Choose %s" % data["name"], _ask.bind(id), 244.0)
	button.name = "Choose"
	box.add_child(button)
	return card


var _second_button: Button


## The second class waiting on Confirm in its pop-up.
var _second_pending := ""


## The second class: at HeroClasses.SECOND_CLASS_LEVEL, one of the others,
## for half its strengths, its weapons, its abilities as you climb, and its
## passive tree at half strength. Before it is taken: the choice, with what
## each would give. After: what it lends, and its tree to spend points in.
func _show_second_class() -> void:
	_second_pending = ""
	var popup := PopupPanel.new()
	popup.add_theme_stylebox_override("panel", UITheme.get_theme().get_stylebox("panel", "PanelContainer"))
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.custom_minimum_size = Vector2(500.0, 540.0)
	popup.add_child(scroll)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(box)
	_fill_second(box, popup)
	add_child(popup)
	popup.popup_hide.connect(func() -> void:
		_second_pending = ""
		popup.queue_free()
		if is_inside_tree():
			refresh()
	)
	popup.popup_centered()


func _fill_second(box: VBoxContainer, popup: PopupPanel) -> void:
	for child in box.get_children():
		box.remove_child(child)
		child.queue_free()
	var level := player.leveling.level
	if player.second_class != "":
		var id := player.second_class
		var data: Dictionary = HeroClasses.CLASSES[id]
		var head := HBoxContainer.new()
		head.add_theme_constant_override("separation", 10)
		head.add_child(UITheme.icon(data["icon"], 28.0))
		head.add_child(UITheme.heading("Second class: %s" % data["name"], 20))
		box.add_child(head)
		box.add_child(UITheme.paragraph(",  ".join(HeroClasses.describe_second(id)) + "  (half its strengths)", 470.0, 14, UITheme.GOOD))
		box.add_child(UITheme.label("Abilities on your Class set", 15, UITheme.HEADING))
		for ability: String in HeroClasses.second_abilities(id):
			var opens := HeroClasses.second_ability_level(id, ability)
			var open: bool = level >= opens
			box.add_child(_second_row(AbilityDB.icon(ability), AbilityDB.ABILITIES[ability]["name"],
				"Lent at your class tier." if open else "Opens at level %d." % opens, UITheme.INFO if open else UITheme.DIM, AbilityDB.ABILITIES[ability]["text"]))
		var free: int = player.second_points_free()
		box.add_child(UITheme.rule())
		box.add_child(UITheme.label("Its path, at half strength", 15, UITheme.HEADING))
		var next := HeroClasses.next_second_point_level(level)
		box.add_child(UITheme.label("%d point%s free" % [free, "" if free == 1 else "s"] + ("  ·  the next at level %d" % next if next <= Leveling.MAX_LEVEL else ""), 14, UITheme.GOLD))
		for entry: Array in HeroClasses.TREES[id]["passives"]:
			var passive: String = entry[0]
			var rank := int(player.second_ranks.get(passive, 0))
			var each := {}
			for stat: String in entry[3]:
				each[stat] = {}
				for kind: String in entry[3][stat]:
					each[stat][kind] = float(entry[3][stat][kind]) * HeroClasses.SECOND_SHARE
			var words := "Each rank: " + ", ".join(HeroClasses.describe_mods(each))
			if entry.size() > 5:
				words += "  " + str(entry[5])
			var row := _second_row(ItemDB.icon(entry[4]), "%s  %d / %d" % [entry[1], rank, entry[2]], words, UITheme.GOLD if rank > 0 else UITheme.TEXT)
			var problem: String = player.second_node_problem(passive)
			var learn := UITheme.button("Fully learned" if rank >= int(entry[2]) else "Learn", func() -> void:
				player.learn_second_node(passive)
				_fill_second(box, popup)
			, 110.0)
			learn.disabled = problem != ""
			learn.tooltip_text = problem
			row.add_child(learn)
			box.add_child(row)
	else:
		box.add_child(UITheme.heading("Take up a second class", 20))
		box.add_child(UITheme.paragraph("At level %d you may learn a second path, for life: half its strengths, its weapons as your own, its first %d abilities on your Class set (two more at levels %d and %d), and its passive tree at half strength, with a point every %d levels." % [HeroClasses.SECOND_CLASS_LEVEL, HeroClasses.SECOND_ABILITIES, HeroClasses.SECOND_ABILITY_LEVELS[3], HeroClasses.SECOND_ABILITY_LEVELS[4], HeroClasses.SECOND_POINT_LEVELS],
			470.0, 14, UITheme.DIM if level >= HeroClasses.SECOND_CLASS_LEVEL else UITheme.BAD))
		for id: String in HeroClasses.CHOICES:
			if id == player.class_id:
				continue
			var data: Dictionary = HeroClasses.CLASSES[id]
			var lent: PackedStringArray = []
			for ability: String in HeroClasses.second_abilities(id):
				var opens := HeroClasses.second_ability_level(id, ability)
				lent.append(str(AbilityDB.ABILITIES[ability]["name"]) + ("" if opens <= HeroClasses.SECOND_CLASS_LEVEL else " (%d)" % opens))
			var row := _second_row(ItemDB.icon(data["icon"]), data["name"], data["text"], UITheme.TEXT)
			var words := row.get_child(1) as VBoxContainer
			words.add_child(UITheme.paragraph(",  ".join(HeroClasses.describe_second(id)), 330.0, 13, UITheme.GOOD))
			words.add_child(UITheme.paragraph("Lends: " + ", ".join(lent), 330.0, 13, UITheme.INFO))
			# For life, so the first press asks and the second takes it up.
			var asking: bool = _second_pending == id
			var press := func() -> void:
				if _second_pending != id:
					_second_pending = id
				else:
					_second_pending = ""
					_message.text = player.choose_second_class(id)
				_fill_second(box, popup)
			var take := UITheme.primary_button("Confirm", press, 110.0) if asking else UITheme.button("Take up", press, 110.0)
			take.disabled = level < HeroClasses.SECOND_CLASS_LEVEL
			take.tooltip_text = "Reach level %d first." % HeroClasses.SECOND_CLASS_LEVEL if take.disabled else "For life: it cannot be changed later." if asking else ""
			row.add_child(take)
			box.add_child(row)
	box.add_child(UITheme.button("Close", popup.hide, 470.0))


## One line of the second class pop-up: a picture, a name and a few words
## (the words box is the row's second child, for more lines).
func _second_row(texture: Texture2D, name_text: String, words: String, color: Color, tip: String = "") -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	var picture := TextureRect.new()
	picture.texture = texture
	picture.custom_minimum_size = Vector2(32, 32)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	picture.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	picture.tooltip_text = tip
	row.add_child(picture)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 2)
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	box.add_child(UITheme.strong(name_text, 15, color))
	box.add_child(UITheme.paragraph(words, 330.0, 13, UITheme.DIM))
	row.add_child(box)
	return row


## The other classes, for reference: a pop-up list with what each was.
func _show_other_classes() -> void:
	var popup := PopupPanel.new()
	popup.add_theme_stylebox_override("panel", UITheme.get_theme().get_stylebox("panel", "PanelContainer"))
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	popup.add_child(box)
	box.add_child(UITheme.heading("The other classes", 20))
	for id: String in HeroClasses.CHOICES:
		if id == player.class_id:
			continue
		var data: Dictionary = HeroClasses.CLASSES[id]
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 10)
		row.add_child(UITheme.icon(data["icon"], 26.0))
		var words := VBoxContainer.new()
		words.add_child(UITheme.strong(data["name"], 16))
		words.add_child(UITheme.paragraph(data["text"], 420.0, 14, UITheme.DIM))
		row.add_child(words)
		box.add_child(row)
	box.add_child(UITheme.label("Your class is for life.", 14, UITheme.DIM))
	box.add_child(UITheme.button("Close", popup.hide, 460.0))
	add_child(popup)
	popup.popup_centered()
	popup.popup_hide.connect(popup.queue_free)


## Choosing is for life, so it asks first: the class's role, strengths and
## abilities once more, and the word "permanent" by the button.
func _ask(id: String) -> void:
	_pending = id
	refresh()
	var data: Dictionary = HeroClasses.CLASSES[id]
	var popup := PopupPanel.new()
	popup.add_theme_stylebox_override("panel", UITheme.get_theme().get_stylebox("panel", "PanelContainer"))
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 10)
	popup.add_child(box)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 10)
	box.add_child(top)
	top.add_child(UITheme.icon(data["icon"], 32.0))
	top.add_child(UITheme.heading("Become a %s?" % data["name"], 24))
	box.add_child(UITheme.paragraph(data["text"], 480.0, 16, UITheme.TEXT))
	box.add_child(UITheme.label("Strengths", 15, UITheme.HEADING))
	box.add_child(UITheme.paragraph(",  ".join(HeroClasses.describe_bonuses(id)), 480.0, 15, UITheme.GOOD))
	box.add_child(UITheme.label("Abilities", 15, UITheme.HEADING))
	var abilities := HBoxContainer.new()
	abilities.add_theme_constant_override("separation", 12)
	box.add_child(abilities)
	for entry: Array in HeroClasses.TREES[id]["abilities"]:
		var cell := VBoxContainer.new()
		cell.add_theme_constant_override("separation", 2)
		cell.custom_minimum_size.x = 110.0
		var picture := TextureRect.new()
		picture.texture = AbilityDB.icon(entry[0])
		picture.custom_minimum_size = Vector2(36, 36)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		picture.tooltip_text = AbilityDB.ABILITIES[entry[0]]["text"]
		cell.add_child(picture)
		var name_label := UITheme.label(AbilityDB.ABILITIES[entry[0]]["name"], 14, UITheme.INFO)
		name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		cell.add_child(name_label)
		abilities.add_child(cell)
	box.add_child(UITheme.rule())
	box.add_child(UITheme.strong("This is permanent: your class cannot be changed later.", 16, Color("e8a070")))
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 12)
	buttons.alignment = BoxContainer.ALIGNMENT_END
	box.add_child(buttons)
	buttons.add_child(UITheme.button("Cancel", popup.hide, 130.0))
	buttons.add_child(UITheme.primary_button("Become a %s" % data["name"], func() -> void:
		_pending = ""
		_message.text = player.choose_class(id)
		popup.hide()
		refresh()
	, 220.0))
	add_child(popup)
	popup.popup_hide.connect(func() -> void:
		_pending = ""
		popup.queue_free()
		if is_inside_tree():
			refresh()
	)
	popup.popup_centered()
	UITheme.focus_first(buttons)

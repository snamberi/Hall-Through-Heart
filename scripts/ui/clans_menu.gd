class_name ClansMenu
extends GameMenu
## The clan screen. Outside a clan: every clan in this world (on this
## server), strongest first, to join; and the form to found one. Inside:
## your clan's banner (level, experience, rank and power), its members,
## its upgrades, the power rankings of every clan, and a button to look
## at the other clans.

var _tab := "members"
var _body: VBoxContainer
var _leave_armed := false
var _name_edit: LineEdit
var _tag_edit: LineEdit
var _motto_edit: LineEdit
var _colour := ClanLedger.COLOURS[0]
## What has been typed in the form, kept while the screen redraws.
var _typed := {"name": "", "tag": "", "motto": ""}


func _build() -> void:
	custom_minimum_size = Vector2(1000.0, 600.0)
	_body = VBoxContainer.new()
	_body.add_theme_constant_override("separation", 12)
	_body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	content.add_child(_body)
	visibility_changed.connect(func() -> void:
		if visible and Clans.current:
			Clans.current.report_power(true))


func _clans() -> Clans:
	return Clans.current


func refresh() -> void:
	var clans := _clans()
	if clans and not clans.changed.is_connected(_on_changed):
		clans.changed.connect(_on_changed)
	for child in _body.get_children():
		child.queue_free()
	if clans == null:
		_body.add_child(UITheme.label("Clans are not here.", 16))
		return
	if clans.my_clan().is_empty():
		_outside(clans)
	else:
		_inside(clans)


func _on_changed() -> void:
	if is_visible_in_tree():
		refresh()


# --- outside a clan

func _outside(clans: Clans) -> void:
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 14)
	_body.add_child(head)
	head.add_child(UITheme.heading("CLANS", 26))
	var where := "on this server" if Net.online() else "in this world"
	var count := UITheme.label("%d clan%s %s" % [clans.clans.size(), "" if clans.clans.size() == 1 else "s", where], 15, UITheme.DIM)
	count.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(count)
	var columns := HBoxContainer.new()
	columns.add_theme_constant_override("separation", 16)
	columns.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_body.add_child(columns)
	# Every clan, strongest first.
	var list_panel := _panel(columns, Vector2(560.0, 470.0))
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 8)
	list_panel.add_child(list)
	list.add_child(UITheme.strong("Power rankings", 18, UITheme.HEADING))
	var scroll := _scroll(list, 400.0)
	var rows := VBoxContainer.new()
	rows.add_theme_constant_override("separation", 6)
	rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(rows)
	var ranked := clans.rankings()
	if ranked.is_empty():
		rows.add_child(UITheme.paragraph("No clans yet. Found the first one: whoever joins it later fights under your banner.", 500.0, 15, UITheme.DIM))
	for index in ranked.size():
		var clan: Dictionary = clans.clans[ranked[index]["id"]]
		rows.add_child(_clan_row(clan, index + 1, true))
	# Founding a clan.
	var form_panel := _panel(columns, Vector2(380.0, 470.0))
	var form := VBoxContainer.new()
	form.add_theme_constant_override("separation", 8)
	form_panel.add_child(form)
	form.add_child(UITheme.strong("Found a clan", 18, UITheme.HEADING))
	form.add_child(UITheme.paragraph("You lead it: you spend its upgrade points and can cast members out. Costs %d gold." % Clans.FOUND_COST, 340.0, 14))
	form.add_child(UITheme.label("Name", 13, UITheme.DIM))
	_name_edit = _field("The Ember Oath", 24, "name")
	form.add_child(_name_edit)
	form.add_child(UITheme.label("Tag (2 to 4 letters)", 13, UITheme.DIM))
	_tag_edit = _field("EMB", 4, "tag")
	form.add_child(_tag_edit)
	form.add_child(UITheme.label("Motto", 13, UITheme.DIM))
	_motto_edit = _field("We burn together.", 60, "motto")
	form.add_child(_motto_edit)
	form.add_child(UITheme.label("Banner colour", 13, UITheme.DIM))
	var swatches := HBoxContainer.new()
	swatches.add_theme_constant_override("separation", 6)
	form.add_child(swatches)
	for colour: String in ClanLedger.COLOURS:
		var swatch := Button.new()
		swatch.custom_minimum_size = Vector2(32.0, 32.0)
		swatch.toggle_mode = true
		swatch.button_pressed = colour == _colour
		var face := StyleBoxFlat.new()
		face.bg_color = Color(colour)
		face.border_color = Color("f2c14e") if colour == _colour else Color("1a1008")
		face.set_border_width_all(3 if colour == _colour else 1)
		for state in ["normal", "hover", "pressed", "focus"]:
			swatch.add_theme_stylebox_override(state, face)
		swatch.pressed.connect(func() -> void:
			_colour = colour
			refresh())
		swatches.add_child(swatch)
	var note := UITheme.label(clans.last_note, 13, UITheme.BAD)
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	form.add_child(note)
	var found := UITheme.primary_button("Found clan  ·  %d gold" % Clans.FOUND_COST, func() -> void:
		var problem := clans.found(_name_edit.text, _tag_edit.text, _motto_edit.text, _colour)
		if problem != "":
			clans.last_note = problem
			refresh(), 260.0)
	found.disabled = player.inventory.gold < Clans.FOUND_COST
	found.tooltip_text = "You have %d gold." % player.inventory.gold
	form.add_child(found)


# --- inside a clan

func _inside(clans: Clans) -> void:
	var clan := clans.my_clan()
	_body.add_child(_banner(clan, clans))
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 8)
	_body.add_child(tabs)
	for pair: Array in [["members", "Members"], ["upgrades", "Upgrades"], ["rankings", "Power rankings"], ["others", "Other clans"]]:
		var id: String = pair[0]
		var tab := UITheme.tab(pair[1], func() -> void:
			_tab = id
			refresh(), 140.0)
		tab.toggle_mode = true
		tab.button_pressed = _tab == id
		tabs.add_child(tab)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tabs.add_child(gap)
	var leave := UITheme.danger_button("Click again to leave" if _leave_armed else "Leave clan", func() -> void:
		if _leave_armed:
			_leave_armed = false
			clans.leave_clan()
		else:
			_leave_armed = true
			refresh(), 150.0)
	leave.tooltip_text = "Your membership stays until you leave or the founder casts you out, even while you are away." + ("\nAs founder, leaving hands the clan to the member who gave it most." if clans.is_leader() else "")
	tabs.add_child(leave)
	var panel := _panel(_body, Vector2(960.0, 330.0))
	var holder := VBoxContainer.new()
	holder.add_theme_constant_override("separation", 6)
	panel.add_child(holder)
	match _tab:
		"members":
			_members(holder, clan, clans)
		"upgrades":
			_upgrades(holder, clan, clans)
		"rankings":
			_rankings(holder, clans, clans.my_clan_id())
		"others":
			_others(holder, clans)


func _banner(clan: Dictionary, clans: Clans) -> PanelContainer:
	var banner := PanelContainer.new()
	banner.add_theme_stylebox_override("panel", UITheme.card("card_selected", 12))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	banner.add_child(row)
	row.add_child(_flag(clan, 64.0))
	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", 2)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(words)
	words.add_child(UITheme.heading("[%s]  %s" % [clan["tag"], clan["name"]], 24))
	if str(clan.get("motto", "")) != "":
		words.add_child(UITheme.label("\"%s\"" % clan["motto"], 14, UITheme.DIM))
	words.add_child(UITheme.label("Founded by %s  ·  %d member%s" % [clan["leader"], (clan["members"] as Dictionary).size(), "" if (clan["members"] as Dictionary).size() == 1 else "s"], 14))
	var right := VBoxContainer.new()
	right.add_theme_constant_override("separation", 4)
	right.custom_minimum_size.x = 320.0
	row.add_child(right)
	var level := int(clan["level"])
	right.add_child(UITheme.strong("Clan level %d" % level, 18, UITheme.HEADING))
	var bar := ProgressBar.new()
	bar.show_percentage = false
	bar.custom_minimum_size = Vector2(300.0, 12.0)
	bar.max_value = ClanLedger.xp_required(level)
	bar.value = int(clan["xp"])
	right.add_child(bar)
	right.add_child(UITheme.label("%s / %s clan XP  ·  5%% of every kill's XP goes to the clan" % [TitleBook._thousands(int(clan["xp"])), TitleBook._thousands(ClanLedger.xp_required(level))] if level < ClanLedger.MAX_LEVEL else "Highest clan level", 12, UITheme.DIM))
	right.add_child(UITheme.strong("Rank #%d of %d  ·  Power %s" % [clans.rank_of(clan["id"]), clans.clans.size(), TitleBook._thousands(ClanLedger.power_of(clan))], 15, UITheme.GOLD))
	return banner


func _members(holder: VBoxContainer, clan: Dictionary, clans: Clans) -> void:
	var head := HBoxContainer.new()
	holder.add_child(head)
	for pair: Array in [["Member", 300.0], ["Level", 80.0], ["Power", 120.0], ["Clan XP given", 140.0], ["", 120.0]]:
		var label := UITheme.label(pair[0], 13, UITheme.DIM)
		label.custom_minimum_size.x = pair[1]
		head.add_child(label)
	var scroll := _scroll(holder, 250.0)
	var rows := VBoxContainer.new()
	rows.add_theme_constant_override("separation", 4)
	scroll.add_child(rows)
	var names: Array = (clan["members"] as Dictionary).keys()
	names.sort_custom(func(a: String, b: String) -> bool: return int(clan["members"][a].get("power", 0)) > int(clan["members"][b].get("power", 0)))
	var here := _online_names()
	for who: String in names:
		var member: Dictionary = clan["members"][who]
		var row := HBoxContainer.new()
		rows.add_child(row)
		var leader: bool = who == clan["leader"]
		var name_text := ("♛ " if leader else "") + who + ("  ·  " + str(member.get("title", "")) if str(member.get("title", "")) != "" else "")
		var name := UITheme.strong(name_text, 15, UITheme.GOLD if leader else UITheme.TEXT)
		name.custom_minimum_size.x = 280.0
		var dot := UITheme.label("●", 12, UITheme.GOOD if who in here else UITheme.DIM)
		dot.tooltip_text = "Here now" if who in here else "Away"
		dot.mouse_filter = Control.MOUSE_FILTER_PASS
		dot.custom_minimum_size.x = 20.0
		row.add_child(dot)
		row.add_child(name)
		for pair: Array in [[str(member.get("level", 1)), 80.0], [TitleBook._thousands(int(member.get("power", 0))), 120.0], [TitleBook._thousands(int(member.get("given", 0))), 140.0]]:
			var cell := UITheme.label(pair[0], 15)
			cell.custom_minimum_size.x = pair[1]
			row.add_child(cell)
		if clans.is_leader() and who != clans.my_name():
			row.add_child(UITheme.danger_button("Cast out", func() -> void: clans.kick(who), 100.0))


func _upgrades(holder: VBoxContainer, clan: Dictionary, clans: Clans) -> void:
	var points := ClanLedger.points_left(clan)
	holder.add_child(UITheme.strong("%d upgrade point%s to spend%s" % [points, "" if points == 1 else "s", "" if clans.is_leader() else "  (the founder spends them)"], 16, UITheme.GOLD if points > 0 else UITheme.DIM))
	holder.add_child(UITheme.label("The clan earns a point every level. Upgrades help every member, wherever they are.", 13, UITheme.DIM))
	var grid := GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 10)
	holder.add_child(grid)
	for id: String in ClanLedger.UPGRADES:
		var up: Dictionary = ClanLedger.UPGRADES[id]
		var rank := int(clan.get("upgrades", {}).get(id, 0))
		var card := PanelContainer.new()
		card.custom_minimum_size = Vector2(225.0, 112.0)
		card.add_theme_stylebox_override("panel", UITheme.card("card" if rank > 0 else "card_dim", 8))
		grid.add_child(card)
		var box := VBoxContainer.new()
		box.add_theme_constant_override("separation", 2)
		card.add_child(box)
		box.add_child(UITheme.strong("%s  %d/%d" % [up["name"], rank, up["max"]], 16, UITheme.HEADING))
		box.add_child(UITheme.label(up["text"], 13))
		var button := UITheme.button("Upgrade", func() -> void: clans.upgrade(id), 100.0)
		button.disabled = not clans.is_leader() or points <= 0 or rank >= int(up["max"])
		box.add_child(button)


func _rankings(holder: VBoxContainer, clans: Clans, mine: String) -> void:
	holder.add_child(UITheme.label("Every clan by power: its members' power ratings together.", 13, UITheme.DIM))
	var scroll := _scroll(holder, 270.0)
	var rows := VBoxContainer.new()
	rows.add_theme_constant_override("separation", 6)
	scroll.add_child(rows)
	var ranked := clans.rankings()
	for index in ranked.size():
		var clan: Dictionary = clans.clans[ranked[index]["id"]]
		rows.add_child(_clan_row(clan, index + 1, false, clan["id"] == mine))


func _others(holder: VBoxContainer, clans: Clans) -> void:
	holder.add_child(UITheme.label("The other clans here. (To join one, leave yours first.)", 13, UITheme.DIM))
	var scroll := _scroll(holder, 270.0)
	var rows := VBoxContainer.new()
	rows.add_theme_constant_override("separation", 6)
	scroll.add_child(rows)
	for entry: Dictionary in clans.rankings():
		if entry["id"] != clans.my_clan_id():
			rows.add_child(_clan_row(clans.clans[entry["id"]], clans.rank_of(entry["id"]), false))
	if clans.clans.size() <= 1:
		rows.add_child(UITheme.label("No other clans yet.", 15, UITheme.DIM))


# --- pieces

func _clan_row(clan: Dictionary, rank: int, joinable: bool, mine: bool = false) -> PanelContainer:
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", UITheme.card("card_selected" if mine else "card", 8))
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	card.add_child(row)
	var place := UITheme.heading("#%d" % rank, 20)
	place.custom_minimum_size.x = 44.0
	row.add_child(place)
	row.add_child(_flag(clan, 34.0))
	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", 0)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(words)
	words.add_child(UITheme.strong("[%s]  %s" % [clan["tag"], clan["name"]], 16, UITheme.HEADING))
	words.add_child(UITheme.label("Level %d  ·  %d members  ·  led by %s%s" % [int(clan["level"]), (clan["members"] as Dictionary).size(), clan["leader"],
		("  ·  \"%s\"" % clan["motto"]) if str(clan.get("motto", "")) != "" else ""], 12, UITheme.DIM))
	var power := UITheme.strong("Power %s" % TitleBook._thousands(ClanLedger.power_of(clan)), 15, UITheme.GOLD)
	power.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(power)
	if joinable:
		var join := UITheme.primary_button("Join", func() -> void: _clans().join(clan["id"]), 80.0)
		join.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		join.disabled = (clan["members"] as Dictionary).size() >= ClanLedger.MAX_MEMBERS
		row.add_child(join)
	return card


## A clan's banner: a pennant in its colour with its tag.
func _flag(clan: Dictionary, side: float) -> Control:
	var flag := Panel.new()
	flag.custom_minimum_size = Vector2(side, side)
	var face := StyleBoxFlat.new()
	face.bg_color = Color(str(clan.get("colour", "b83a3a")))
	face.border_color = Color("e0b060")
	face.set_border_width_all(2)
	face.corner_radius_bottom_left = int(side / 3.0)
	face.corner_radius_bottom_right = int(side / 3.0)
	flag.add_theme_stylebox_override("panel", face)
	var tag := Label.new()
	tag.text = str(clan.get("tag", ""))
	tag.set_anchors_preset(Control.PRESET_FULL_RECT)
	tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	tag.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	tag.add_theme_font_override("font", UITheme.bold())
	tag.add_theme_font_size_override("font_size", int(side * 0.32))
	tag.add_theme_color_override("font_color", Color("fff4e0"))
	tag.add_theme_constant_override("outline_size", 4)
	tag.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.7))
	flag.add_child(tag)
	return flag


func _panel(parent: Control, minimum: Vector2) -> PanelContainer:
	var panel := PanelContainer.new()
	panel.theme_type_variation = "InsetPanel"
	panel.custom_minimum_size = minimum
	panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(panel)
	return panel


func _scroll(parent: Control, height: float) -> ScrollContainer:
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size.y = height
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(scroll)
	return scroll


func _field(hint: String, longest: int, key: String = "") -> LineEdit:
	var edit := LineEdit.new()
	if key != "":
		edit.text = _typed[key]
		edit.text_changed.connect(func(text: String) -> void: _typed[key] = text)
	edit.placeholder_text = hint
	edit.max_length = longest
	edit.custom_minimum_size = Vector2(320.0, 34.0)
	return edit


func _online_names() -> Array:
	var names: Array = []
	for peer: int in Net.roster:
		names.append(Net.name_of(peer))
	if _clans():
		names.append(_clans().my_name())
	return names

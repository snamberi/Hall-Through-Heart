class_name CraftingMenu
extends GameMenu
## Crafting, a screen of its own (it used to hide in the inventory). On the
## left, every recipe as a picture in a grid, sorted into tabs: what can be
## made by hand anywhere, then each crafting profession; a search; ready
## recipes bright, missing ones dim, locked ones dark with a lock. On the
## right, the chosen recipe: what it makes, every ingredient with how many
## are held, whether a crafting table is needed, and Craft / Craft all.

const COLUMNS := 7
const SLOT := 52.0
const ROWS := 6
const SIDE := 380.0
## [tab id, tab title]: "hand" lists the recipes needing no table.
const TABS: Array[Array] = [["hand", "By hand"], ["building", "Building"], ["blacksmithing", "Smithing"], ["cooking", "Cooking"], ["alchemy", "Alchemy"], ["enchanting", "Enchanting"]]

var _tab := "hand"
var _recipe: Dictionary = {}
var _tabs: Dictionary[String, Button] = {}
var _search: LineEdit
var _grid: GridContainer
var _buttons: Array[Button] = []
var _shown: Array[Dictionary] = []
var _tip: ItemTooltip
var _picture: TextureRect
var _frame: PanelContainer
var _name: Label
var _kind: Label
var _text: Label
var _needs: VBoxContainer
var _station: Label
var _craft: Button
var _craft_all: Button
var _message: Label
var _empty: Label
var _detail: VBoxContainer


func _build() -> void:
	title = "Crafting"
	var columns := HBoxContainer.new()
	columns.add_theme_constant_override("separation", 14)
	content.add_child(columns)

	# --- left: the recipes
	var list_panel := UITheme.section_panel()
	columns.add_child(list_panel)
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 8)
	list_panel.add_child(left)
	var width := COLUMNS * (SLOT + 4.0)
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 4)
	left.add_child(tabs)
	for entry: Array in TABS:
		var id: String = entry[0]
		var tab := UITheme.tab(entry[1], func() -> void: _open_tab(id), (width - 4.0 * (TABS.size() - 1)) / TABS.size())
		tab.toggle_mode = true
		tab.custom_minimum_size.y = 30.0
		UITheme.font_size(tab, 14)
		tabs.add_child(tab)
		_tabs[id] = tab
	_search = UITheme.search_box("Search recipes...", width, refresh)
	left.add_child(_search)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.custom_minimum_size = Vector2(width + 10.0, ROWS * (SLOT + 4.0))
	left.add_child(scroll)
	_grid = GridContainer.new()
	_grid.columns = COLUMNS
	_grid.add_theme_constant_override("h_separation", 4)
	_grid.add_theme_constant_override("v_separation", 4)
	scroll.add_child(_grid)
	var legend := UITheme.label("Bright: ready   ·   Dim: missing something   ·   Lock: needs more skill", 14, UITheme.DIM)
	legend.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	left.add_child(legend)

	# --- right: the chosen recipe
	var side_panel := UITheme.section_panel()
	columns.add_child(side_panel)
	var right := VBoxContainer.new()
	right.add_theme_constant_override("separation", 8)
	right.custom_minimum_size = Vector2(SIDE, 0.0)
	side_panel.add_child(right)
	_empty = UITheme.paragraph("Pick a recipe to see what it makes and what it takes.", SIDE, 15, UITheme.DIM)
	right.add_child(_empty)
	_detail = VBoxContainer.new()
	_detail.add_theme_constant_override("separation", 12)
	_detail.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right.add_child(_detail)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 12)
	_detail.add_child(top)
	_frame = PanelContainer.new()
	_frame.custom_minimum_size = Vector2(64.0, 64.0)
	_frame.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	top.add_child(_frame)
	_picture = UITheme.icon(0, 50.0)
	_picture.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	_frame.add_child(_picture)
	var naming := VBoxContainer.new()
	naming.add_theme_constant_override("separation", 1)
	naming.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(naming)
	_name = UITheme.heading("", 20)
	_name.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_name.custom_minimum_size.x = SIDE - 80.0
	naming.add_child(_name)
	_kind = UITheme.label("", 14, UITheme.DIM)
	naming.add_child(_kind)
	_text = UITheme.paragraph("", SIDE, 14, UITheme.TEXT)
	_detail.add_child(_text)
	_detail.add_child(UITheme.ribbon_header("Ingredients", SIDE))
	_needs = VBoxContainer.new()
	_needs.add_theme_constant_override("separation", 4)
	_detail.add_child(_needs)
	_station = UITheme.label("", 14)
	_detail.add_child(_station)
	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right.add_child(spacer)
	_message = UITheme.reason("", SIDE)
	_message.custom_minimum_size.y = 20.0
	right.add_child(_message)
	_craft = UITheme.ribbon_button("Craft", func() -> void: _make(1), SIDE)
	right.add_child(_craft)
	_craft_all = UITheme.button("Craft all", func() -> void: _make(_most()), SIDE)
	right.add_child(_craft_all)

	_tip = ItemTooltip.new()
	add_child(_tip)
	visibility_changed.connect(func() -> void:
		if not is_visible_in_tree():
			_tip.hide_tip()
	)
	player.inventory.changed.connect(refresh_if_open)


## Every recipe a tab lists.
func recipes_in(tab: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if tab == "hand":
		for id in RecipeDB.NO_TABLE:
			out.append(RecipeDB.find(id))
		return out
	return RecipeDB.for_profession(tab)


## Whether a recipe can be made now: "ready", "missing" or "locked".
func state_of(recipe: Dictionary) -> String:
	if player.professions.level(recipe["profession"]) < recipe["level"] or Crafting.trade_gate(player, recipe) != "":
		return "locked"
	var inputs := Crafting.inputs_for(player, recipe)
	for item_id: String in inputs:
		if Stash.available(player, item_id) < inputs[item_id]:
			return "missing"
	return "ready"


func _open_tab(id: String) -> void:
	_tab = id
	_recipe = {}
	_message.text = ""
	refresh()


func refresh() -> void:
	if player == null:
		return
	for id: String in _tabs:
		_tabs[id].set_pressed_no_signal(id == _tab)
	var words := _search.text.strip_edges().to_lower()
	_shown.clear()
	for recipe in recipes_in(_tab):
		if recipe.has("power") and (player.trinkets == null or not player.trinkets.has_power(str(recipe["power"]))):
			continue
		# A milestone recipe stays out of sight until its level.
		if not MilestoneRewards.recipe_open(player, recipe):
			continue
		if words == "" or RecipeDB.display_name(recipe).to_lower().contains(words):
			_shown.append(recipe)
	# Ready first, then missing something, then locked; each by level.
	var order := {"ready": 0, "missing": 1, "locked": 2}
	_shown.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var sa: int = order[state_of(a)]
		var sb: int = order[state_of(b)]
		return sa < sb if sa != sb else int(a["level"]) < int(b["level"]))
	while _buttons.size() < _shown.size():
		_buttons.append(_make_button(_buttons.size()))
	for index in _buttons.size():
		var button := _buttons[index]
		button.visible = index < _shown.size()
		if not button.visible:
			continue
		var recipe := _shown[index]
		var made := ProfessionsMenu.sample(recipe)
		var state := state_of(recipe)
		button.icon = made.icon()
		button.self_modulate = Color.WHITE
		var tint := made.icon_tint()
		button.add_theme_color_override("icon_normal_color", tint if state == "ready" else Color(tint, 0.45) if state == "missing" else Color(tint.darkened(0.6), 0.5))
		button.add_theme_color_override("icon_hover_color", tint)
		var chosen: bool = not _recipe.is_empty() and recipe["id"] == _recipe["id"]
		button.add_theme_stylebox_override("normal", UITheme.slot("slot_active" if chosen else "slot"))
		(button.get_child(0) as Control).visible = state == "locked"
	if _recipe.is_empty() and not _shown.is_empty():
		_recipe = _shown[0]
	_show_recipe()


func _make_button(index: int) -> Button:
	var button := Button.new()
	button.custom_minimum_size = Vector2(SLOT, SLOT)
	button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	button.expand_icon = false
	button.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	button.add_theme_stylebox_override("hover", UITheme.slot("slot_hover"))
	button.add_theme_stylebox_override("pressed", UITheme.slot("slot_active"))
	button.add_theme_stylebox_override("focus", UITheme.focus_box())
	var lock := TextureRect.new()
	lock.texture = UITheme.lock_texture()
	lock.position = Vector2(SLOT - 20.0, 3.0)
	lock.size = Vector2(16, 16)
	lock.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	lock.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	lock.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.add_child(lock)
	button.pressed.connect(func() -> void:
		if index < _shown.size():
			_recipe = _shown[index]
			_message.text = ""
			refresh())
	button.mouse_entered.connect(func() -> void:
		if index < _shown.size():
			_tip.show_recipe(_shown[index], player))
	button.mouse_exited.connect(func() -> void: _tip.hide_tip())
	UITheme.sounds(button)
	_grid.add_child(button)
	return button


func _show_recipe() -> void:
	_detail.visible = not _recipe.is_empty()
	_empty.visible = _recipe.is_empty()
	_craft.disabled = true
	_craft_all.disabled = true
	if _recipe.is_empty():
		return
	var made := ProfessionsMenu.sample(_recipe)
	var count: int = _recipe.get("count", 1)
	_picture.texture = made.icon()
	_picture.modulate = made.icon_tint()
	_frame.add_theme_stylebox_override("panel", UITheme.rarity_slot(0))
	_name.text = RecipeDB.display_name(_recipe).trim_suffix(" x%d" % count) + ("  x%d" % count if count > 1 else "")
	_kind.text = "%s  -  %s level %d" % [ProfessionsMenu.section(_recipe), Professions.NAMES[_recipe["profession"]], _recipe["level"]]
	if Crafting.extra_needs(_recipe) != "":
		_kind.text += "  (%s)" % Crafting.extra_needs(_recipe)
	_text.text = "Item level %d. Its rarity and bonuses are rolled when it is made." % _recipe["item_level"] if _recipe.has("equipment") else str(made.definition().get("text", ""))
	for child in _needs.get_children():
		child.queue_free()
	var inputs := Crafting.inputs_for(player, _recipe)
	for item_id: String in inputs:
		var need: int = inputs[item_id]
		var have := Stash.available(player, item_id)
		var part := Item.create(item_id)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		var picture := UITheme.icon(0, 28.0)
		picture.texture = part.icon()
		picture.modulate = part.icon_tint()
		row.add_child(picture)
		var words := UITheme.label(part.display_name(), 15)
		words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(words)
		row.add_child(UITheme.strong("%d / %d" % [have, need], 15, UITheme.GOOD if have >= need else UITheme.BAD))
		_needs.add_child(row)
	var by_hand: bool = _recipe["id"] in RecipeDB.NO_TABLE
	if by_hand:
		_station.text = "Made by hand: no table needed."
		_station.add_theme_color_override("font_color", UITheme.GOOD)
	else:
		var at_table := player.near_crafting_table()
		_station.text = "Crafting table: %s." % ("you are at one" if at_table else "stand next to one")
		_station.add_theme_color_override("font_color", UITheme.GOOD if at_table else Color("e8a070"))
	var problem := Crafting.blocked_reason(player, _recipe)
	var batches := _most()
	_craft.disabled = problem != ""
	_craft.tooltip_text = problem
	_craft_all.disabled = problem != "" or batches < 2
	_craft_all.text = "Craft all (%d)" % (batches * count) if batches > 1 else "Craft all"
	if problem != "" and not _message.text.begins_with("Made"):
		_message.add_theme_color_override("font_color", Color("e8a070"))
		_message.text = problem


## How many batches the ingredients at hand cover.
func _most() -> int:
	if _recipe.is_empty():
		return 0
	var most := 999
	var inputs := Crafting.inputs_for(player, _recipe)
	for item_id: String in inputs:
		@warning_ignore("integer_division")
		most = mini(most, Stash.available(player, item_id) / int(inputs[item_id]))
	return most


func _make(times: int) -> void:
	if _recipe.is_empty() or times <= 0:
		return
	var result := ""
	var made := 0
	for i in times:
		result = Crafting.craft(player, _recipe)
		if result != "":
			break
		made += 1
	if made > 0:
		Audio.play("pickup", -6.0)
		_message.add_theme_color_override("font_color", UITheme.GOOD)
		_message.text = "Made %s%s." % [RecipeDB.display_name(_recipe), " x%d" % made if made > 1 else ""]
	else:
		_message.add_theme_color_override("font_color", UITheme.BAD)
		_message.text = result
	refresh()

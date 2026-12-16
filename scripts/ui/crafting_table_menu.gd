class_name CraftingTableMenu
extends GameMenu
## The crafting table's own screen, opened by using a table in the world
## (it used to open the Professions screen). On the left, the trades the
## table serves, each with its level, and a switch to show only what can be
## made now. In the middle, that trade's recipes as pictures in a grid, with
## a search. On the right, the bench: the chosen recipe's ingredients laid
## out as slots with how many are held, an arrow down to what they make,
## how many batches to make, and Craft / Craft all / Pin.

const COLUMNS := 6
const SLOT := 52.0
const ROWS := 6
const SIDE := 360.0
const PART := 64.0
## [category id, title]: "all" lists every recipe, the rest one trade each.
const CATEGORIES: Array[Array] = [["all", "All recipes"], ["building", "Building"], ["blacksmithing", "Smithing"], ["cooking", "Cooking"],
	["alchemy", "Alchemy"], ["enchanting", "Enchanting"], ["salvaging", "Salvaging"]]

var _category := "all"
var _ready_only := false
var _quantity := 1
var _recipe: Dictionary = {}
var _categories: Dictionary[String, Button] = {}
var _ready_box: CheckBox
var _search: LineEdit
var _grid: GridContainer
var _buttons: Array[Button] = []
var _shown: Array[Dictionary] = []
var _none: Label
var _tip: ItemTooltip
var _empty: Label
var _detail: VBoxContainer
var _name: Label
var _kind: Label
var _text: Label
var _parts: GridContainer
var _result: PanelContainer
var _result_icon: TextureRect
var _result_count: Label
var _amount: Label
var _xp_gain: Label
var _message: Label
var _craft: Button
var _craft_all: Button
var _pin: Button


func _build() -> void:
	title = "Crafting Table"
	var note := UITheme.label("Ingredients count from your bag, your satchel and your own chests nearby.", 14, UITheme.DIM)
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(note)
	var columns := HBoxContainer.new()
	columns.add_theme_constant_override("separation", 12)
	content.add_child(columns)

	# --- left: the trades
	var trades_panel := UITheme.section_panel()
	columns.add_child(trades_panel)
	var trades := VBoxContainer.new()
	trades.add_theme_constant_override("separation", 6)
	trades.custom_minimum_size.x = 176.0
	trades_panel.add_child(trades)
	trades.add_child(UITheme.ribbon_header("Trades", 176.0))
	for entry: Array in CATEGORIES:
		var id: String = entry[0]
		var tab := UITheme.tab(entry[1], func() -> void: _open_category(id), 176.0)
		tab.toggle_mode = true
		tab.custom_minimum_size.y = 34.0
		tab.alignment = HORIZONTAL_ALIGNMENT_LEFT
		UITheme.font_size(tab, 15)
		trades.add_child(tab)
		_categories[id] = tab
	var gap := Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	trades.add_child(gap)
	_ready_box = CheckBox.new()
	_ready_box.text = "Only what I can make"
	UITheme.font_size(_ready_box, 14)
	_ready_box.toggled.connect(func(on: bool) -> void:
		_ready_only = on
		refresh())
	trades.add_child(_ready_box)

	# --- middle: the recipes
	var list_panel := UITheme.section_panel()
	columns.add_child(list_panel)
	var middle := VBoxContainer.new()
	middle.add_theme_constant_override("separation", 8)
	list_panel.add_child(middle)
	var width := COLUMNS * (SLOT + 4.0)
	_search = UITheme.search_box("Search recipes...", width + 10.0, refresh)
	middle.add_child(_search)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.custom_minimum_size = Vector2(width + 10.0, ROWS * (SLOT + 4.0))
	middle.add_child(scroll)
	var holder := VBoxContainer.new()
	scroll.add_child(holder)
	_grid = GridContainer.new()
	_grid.columns = COLUMNS
	_grid.add_theme_constant_override("h_separation", 4)
	_grid.add_theme_constant_override("v_separation", 4)
	holder.add_child(_grid)
	_none = UITheme.paragraph("", width, 14, UITheme.DIM)
	holder.add_child(_none)
	var legend := UITheme.label("Bright: ready  ·  Dim: missing  ·  Lock: more skill", 13, UITheme.DIM)
	legend.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	middle.add_child(legend)

	# --- right: the bench
	var bench_panel := UITheme.section_panel()
	columns.add_child(bench_panel)
	var bench := VBoxContainer.new()
	bench.add_theme_constant_override("separation", 8)
	bench.custom_minimum_size = Vector2(SIDE, 0.0)
	bench_panel.add_child(bench)
	bench.add_child(UITheme.ribbon_header("On the bench", SIDE))
	_empty = UITheme.paragraph("Pick a recipe to lay its ingredients on the bench.", SIDE, 15, UITheme.DIM)
	bench.add_child(_empty)
	_detail = VBoxContainer.new()
	_detail.add_theme_constant_override("separation", 8)
	bench.add_child(_detail)
	_parts = GridContainer.new()
	_parts.columns = 5
	_parts.add_theme_constant_override("h_separation", 6)
	_parts.add_theme_constant_override("v_separation", 4)
	var parts_row := CenterContainer.new()
	parts_row.custom_minimum_size.x = SIDE
	parts_row.add_child(_parts)
	_detail.add_child(parts_row)
	var arrow_row := CenterContainer.new()
	arrow_row.add_child(BenchArrow.new())
	_detail.add_child(arrow_row)
	var made := HBoxContainer.new()
	made.add_theme_constant_override("separation", 12)
	_detail.add_child(made)
	_result = PanelContainer.new()
	_result.custom_minimum_size = Vector2(64.0, 64.0)
	_result.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_result.add_theme_stylebox_override("panel", UITheme.rarity_slot(0))
	_result.mouse_entered.connect(func() -> void:
		if not _recipe.is_empty():
			_tip.show_recipe(_recipe, player))
	_result.mouse_exited.connect(func() -> void: _tip.hide_tip())
	made.add_child(_result)
	_result_icon = UITheme.icon(0, 44.0)
	_result_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_result.add_child(_result_icon)
	_result_count = UITheme.strong("", 14, UITheme.HEADING)
	_result_count.size_flags_horizontal = Control.SIZE_SHRINK_END
	_result_count.size_flags_vertical = Control.SIZE_SHRINK_END
	_result_count.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_result.add_child(_result_count)
	var naming := VBoxContainer.new()
	naming.add_theme_constant_override("separation", 1)
	naming.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	made.add_child(naming)
	_name = UITheme.heading("", 19)
	_name.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_name.custom_minimum_size.x = SIDE - 80.0
	naming.add_child(_name)
	_kind = UITheme.label("", 14, UITheme.DIM)
	naming.add_child(_kind)
	_xp_gain = UITheme.label("", 14, UITheme.GOLD)
	naming.add_child(_xp_gain)
	_text = UITheme.paragraph("", SIDE, 14, UITheme.TEXT)
	_detail.add_child(_text)
	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	bench.add_child(spacer)
	var amount := HBoxContainer.new()
	amount.add_theme_constant_override("separation", 6)
	amount.alignment = BoxContainer.ALIGNMENT_CENTER
	bench.add_child(amount)
	amount.add_child(UITheme.label("Batches", 15, UITheme.DIM))
	amount.add_child(UITheme.button("-", func() -> void: _step(-1), 34.0))
	_amount = UITheme.label("1", 17)
	_amount.custom_minimum_size.x = 40.0
	_amount.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	amount.add_child(_amount)
	amount.add_child(UITheme.button("+", func() -> void: _step(1), 34.0))
	_message = UITheme.reason("", SIDE)
	_message.custom_minimum_size.y = 20.0
	bench.add_child(_message)
	_craft = UITheme.ribbon_button("Craft", func() -> void: _make(_quantity), SIDE)
	_craft.custom_minimum_size.y = 36.0
	bench.add_child(_craft)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 8)
	bench.add_child(buttons)
	_craft_all = UITheme.button("Craft all", func() -> void: _make(_most()), SIDE - 98.0)
	buttons.add_child(_craft_all)
	_pin = UITheme.button("Pin", _toggle_pin, 90.0)
	_pin.tooltip_text = "Track this recipe's materials on the game screen."
	buttons.add_child(_pin)

	_tip = ItemTooltip.new()
	add_child(_tip)
	visibility_changed.connect(func() -> void:
		if not is_visible_in_tree():
			_tip.hide_tip()
	)
	player.inventory.changed.connect(refresh_if_open)
	player.professions.changed.connect(refresh_if_open)


## Every recipe a category lists.
func recipes_in(category: String) -> Array[Dictionary]:
	if category != "all":
		return RecipeDB.for_profession(category)
	var out: Array[Dictionary] = []
	for entry: Array in CATEGORIES:
		if entry[0] != "all":
			out.append_array(RecipeDB.for_profession(entry[0]))
	return out


## Whether a recipe can be made now: "ready", "missing" or "locked".
func state_of(recipe: Dictionary) -> String:
	if player.professions.level(recipe["profession"]) < recipe["level"] or Crafting.trade_gate(player, recipe) != "":
		return "locked"
	var inputs := Crafting.inputs_for(player, recipe)
	for item_id: String in inputs:
		if Stash.available(player, item_id) < inputs[item_id]:
			return "missing"
	return "ready"


func _open_category(id: String) -> void:
	_category = id
	_recipe = {}
	_quantity = 1
	_message.text = ""
	refresh()


func refresh() -> void:
	if player == null:
		return
	for entry: Array in CATEGORIES:
		var id: String = entry[0]
		_categories[id].set_pressed_no_signal(id == _category)
		_categories[id].text = entry[1] if id == "all" else "%s   Lv %d" % [entry[1], player.professions.level(id)]
	_ready_box.set_pressed_no_signal(_ready_only)
	var words := _search.text.strip_edges().to_lower()
	_shown.clear()
	var states := {}
	for recipe in recipes_in(_category):
		if recipe.has("power") and (player.trinkets == null or not player.trinkets.has_power(str(recipe["power"]))):
			continue
		# A milestone recipe stays out of sight until its level.
		if not MilestoneRewards.recipe_open(player, recipe):
			continue
		if words != "" and not RecipeDB.display_name(recipe).to_lower().contains(words):
			continue
		var state := state_of(recipe)
		if _ready_only and state != "ready":
			continue
		states[recipe["id"]] = state
		_shown.append(recipe)
	# Ready first, then missing something, then locked; each by level.
	var order := {"ready": 0, "missing": 1, "locked": 2}
	_shown.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var sa: int = order[states[a["id"]]]
		var sb: int = order[states[b["id"]]]
		return sa < sb if sa != sb else int(a["level"]) < int(b["level"]))
	while _buttons.size() < _shown.size():
		_buttons.append(_make_button(_buttons.size()))
	if not _recipe.is_empty() and not _shown.any(func(r: Dictionary) -> bool: return r["id"] == _recipe["id"]):
		_recipe = {}
		_quantity = 1
	if _recipe.is_empty() and not _shown.is_empty():
		_recipe = _shown[0]
	for index in _buttons.size():
		var button := _buttons[index]
		button.visible = index < _shown.size()
		if not button.visible:
			continue
		var recipe := _shown[index]
		var made := ProfessionsMenu.sample(recipe)
		var state: String = states[recipe["id"]]
		button.icon = made.icon()
		var tint := made.icon_tint()
		button.add_theme_color_override("icon_normal_color", tint if state == "ready" else Color(tint, 0.45) if state == "missing" else Color(tint.darkened(0.6), 0.5))
		button.add_theme_color_override("icon_hover_color", tint)
		var chosen: bool = not _recipe.is_empty() and recipe["id"] == _recipe["id"]
		button.add_theme_stylebox_override("normal", UITheme.slot("slot_active" if chosen else "slot"))
		(button.get_child(0) as Control).visible = state == "locked"
	_none.visible = _shown.is_empty()
	_none.text = "Nothing here you can make right now." if _ready_only else "No recipes match."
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
			_quantity = 1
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
	_pin.disabled = _recipe.is_empty()
	if _recipe.is_empty():
		_amount.text = "1"
		_craft.text = "Craft"
		_craft_all.text = "Craft all"
		return
	var made := ProfessionsMenu.sample(_recipe)
	var count: int = _recipe.get("count", 1)
	var batches := _most()
	_quantity = clampi(_quantity, 1, maxi(batches, 1))
	_result_icon.texture = made.icon()
	_result_icon.modulate = made.icon_tint()
	_result_count.text = "x%d" % (count * _quantity) if count * _quantity > 1 else ""
	_name.text = RecipeDB.display_name(_recipe).trim_suffix(" x%d" % count)
	_kind.text = "%s  -  %s Lv %d" % [ProfessionsMenu.section(_recipe), Professions.NAMES[_recipe["profession"]], _recipe["level"]]
	if Crafting.extra_needs(_recipe) != "":
		_kind.text += "  (%s)" % Crafting.extra_needs(_recipe)
	_xp_gain.text = "+%d %s XP" % [roundi(float(_recipe.get("xp", 0.0)) * _quantity), Professions.NAMES[_recipe["profession"]]]
	_text.text = "Item level %d. Its rarity and bonuses are rolled when it is made." % _recipe["item_level"] if _recipe.has("equipment") else str(made.definition().get("text", ""))
	# The ingredients, laid out on the bench, each with held / needed.
	# Taken out at once, not just freed at the frame's end: the bench may be
	# laid out again before then, and old slots must not linger beside new.
	for child in _parts.get_children():
		_parts.remove_child(child)
		child.queue_free()
	var inputs := Crafting.inputs_for(player, _recipe)
	for item_id: String in inputs:
		_parts.add_child(_part(item_id, int(inputs[item_id]) * _quantity))
	_amount.text = str(_quantity)
	var problem := Crafting.blocked_reason(player, _recipe)
	if problem == "" and batches < _quantity:
		problem = "Not enough for %d batches." % _quantity
	_craft.disabled = problem != ""
	_craft.tooltip_text = problem
	_craft.text = "Craft" if _quantity == 1 else "Craft x%d" % _quantity
	_craft_all.disabled = problem != "" or batches < 2
	_craft_all.text = "Craft all (%d)" % (batches * count) if batches > 1 else "Craft all"
	_pin.text = "Unpin" if player.pinned_recipe == _recipe["id"] else "Pin"
	if problem != "" and not _message.text.begins_with("Made"):
		_message.add_theme_color_override("font_color", Color("e8a070"))
		_message.text = problem
	elif problem == "" and not _message.text.begins_with("Made"):
		_message.text = ""


## One ingredient on the bench: its picture in a slot, held / needed under.
func _part(item_id: String, need: int) -> VBoxContainer:
	var have := Stash.available(player, item_id)
	var item := Item.create(item_id)
	var cell := VBoxContainer.new()
	cell.add_theme_constant_override("separation", 2)
	cell.custom_minimum_size.x = PART
	var frame := PanelContainer.new()
	frame.custom_minimum_size = Vector2(48.0, 48.0)
	frame.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	frame.add_theme_stylebox_override("panel", UITheme.slot("slot"))
	var picture := UITheme.icon(0, 32.0)
	picture.texture = item.icon()
	picture.modulate = item.icon_tint() if have >= need else Color(item.icon_tint(), 0.5)
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(picture)
	frame.mouse_entered.connect(func() -> void: _tip.show_item(item, player))
	frame.mouse_exited.connect(func() -> void: _tip.hide_tip())
	cell.add_child(frame)
	var counts := UITheme.strong("%d/%d" % [have, need], 13, UITheme.GOOD if have >= need else UITheme.BAD)
	counts.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	counts.tooltip_text = item.display_name()
	cell.add_child(counts)
	return cell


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


func _step(by: int) -> void:
	_quantity = clampi(_quantity + by, 1, maxi(_most(), 1))
	_show_recipe()


func _toggle_pin() -> void:
	if _recipe.is_empty():
		return
	player.pinned_recipe = "" if player.pinned_recipe == _recipe["id"] else _recipe["id"]
	SaveGame.request_save()
	refresh()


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
	_quantity = 1
	if made > 0:
		Audio.play("pickup", -6.0)
		_message.add_theme_color_override("font_color", UITheme.GOOD)
		_message.text = "Made %s%s." % [RecipeDB.display_name(_recipe), " (%d batches)" % made if made > 1 else ""]
	else:
		_message.add_theme_color_override("font_color", UITheme.BAD)
		_message.text = result
	refresh()


## The arrow from the ingredients down to what they make: whole pixels,
## gold with a brown outline.
class BenchArrow extends Control:
	const SCALE := 3.0
	## The arrow in 9 x 8 cells, row by row: 1 the outline, 2 the fill.
	const CELLS: Array[String] = [
		"..11111..",
		"..12221..",
		"..12221..",
		"111222111",
		".1222221.",
		"..12221..",
		"...121...",
		"....1....",
	]

	func _init() -> void:
		custom_minimum_size = Vector2(9.0, CELLS.size()) * SCALE
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		for y in CELLS.size():
			var row: String = CELLS[y]
			for x in row.length():
				var cell := row[x]
				if cell == ".":
					continue
				draw_rect(Rect2(Vector2(x, y) * SCALE, Vector2(SCALE, SCALE)), UITheme.LINE if cell == "1" else UITheme.GOLD)

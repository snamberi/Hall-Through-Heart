class_name ProfessionsMenu
extends GameMenu
## The professions: each one's level on the left. In the middle, the chosen
## profession's level and experience, and its recipes (or, for gathering,
## what it can gather) grouped and marked ready, missing something, or
## locked, with a filter and a search; or what it knows so far. On the right,
## the chosen recipe: a large picture, what it does, every ingredient with
## how many you hold, and how many to make.

const FILTERS: Array[String] = ["All", "Can make", "Missing", "Locked"]
const FILTER_STATES: Array[String] = ["", "ready", "missing", "locked"]
const ROW := 44.0

const TRADES := preload("res://scripts/progression/trades.gd")
var _rows: Dictionary[String, Dictionary] = {}
var _trade_strip: HBoxContainer
var _selected := "cooking"
var _tab := "recipes"
var _filter := 0
var _search := ""
var _quantity := 1
var _recipe: Dictionary = {}
var _tip: ItemTooltip

# Middle.
var _icon: TextureRect
var _name: Label
var _level: Label
var _xp_bar: Control
var _tabs: Dictionary[String, Button] = {}
var _filter_buttons: Array[Button] = []
var _filter_row: HBoxContainer
var _search_field: LineEdit
var _station: HBoxContainer
var _station_icon: TextureRect
var _station_name: Label
var _xp_gain: Label
## The last recipe looked at in each profession, to come back to.
var _last: Dictionary = {}
var _list: VBoxContainer
## The middle and right: a crafting table's top while a craft is chosen.
# Right.
var _picture: TextureRect
var _title: Label
var _kind: Label
var _text: Label
var _effects: VBoxContainer
var _needs: VBoxContainer
var _produce_icon: TextureRect
var _produce_name: Label
var _amount: Label
var _craft: Button
var _craft_all: Button
var _pin: Button
var _favorite: Button
var _message: Label
var _detail: VBoxContainer
var _empty: Label

## Pictures of what recipes make, by recipe id.
static var _samples: Dictionary = {}


## An item like the one a recipe makes, for its picture and words.
static func sample(recipe: Dictionary) -> Item:
	if not _samples.has(recipe["id"]):
		_samples[recipe["id"]] = LootGenerator.make_equipment(recipe.get("item_level", 1), 0, recipe["equipment"]) if recipe.has("equipment") else Item.create(recipe["item"])
	return _samples[recipe["id"]]


## The group a recipe is listed under.
static func section(recipe: Dictionary) -> String:
	if recipe.has("equipment"):
		return "Arms & armour"
	var item := sample(recipe)
	if item.is_placeable():
		return "Buildings & furniture"
	var use: Dictionary = item.definition().get("use", {})
	if use.get("buff", "") == "food":
		return "Meals"
	if item.is_consumable():
		return "Potions & remedies"
	if item.is_tool() or item.is_backpack() or item.is_belt():
		return "Tools & packs"
	return "Materials"


## Whether a recipe can be made now: "ready", "missing" or "locked".
func state_of(recipe: Dictionary) -> String:
	if player.professions.level(recipe["profession"]) < recipe["level"] or Crafting.trade_gate(player, recipe) != "":
		return "locked"
	var inputs := Crafting.inputs_for(player, recipe)
	for item_id: String in inputs:
		if Stash.available(player, item_id) < inputs[item_id]:
			return "missing"
	return "ready"


func _build() -> void:
	title = "Professions"
	content.add_theme_constant_override("separation", 8)
	_tip = ItemTooltip.new()
	add_child(_tip)
	# --- the character's own professions: main and side, levels and work
	_trade_strip = HBoxContainer.new()
	_trade_strip.alignment = BoxContainer.ALIGNMENT_CENTER
	_trade_strip.add_theme_constant_override("separation", 10)
	content.add_child(_trade_strip)
	var columns := HBoxContainer.new()
	columns.add_theme_constant_override("separation", 10)
	content.add_child(columns)
	_columns = columns
	# The professions' own page: perks by level and today's work orders.
	_trade_page = PanelContainer.new()
	_trade_page.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	_trade_page.custom_minimum_size = Vector2(1100.0, 500.0)
	_trade_page.visible = false
	content.add_child(_trade_page)

	# --- left: every profession
	var left_panel := UITheme.section_panel()
	columns.add_child(left_panel)
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 3)
	left_panel.add_child(left)
	for group: Array in [["Gathering", Professions.GATHERING], ["Crafting", Professions.CRAFTING]]:
		left.add_child(UITheme.ribbon_header(group[0], 214.0))
		for id: String in group[1]:
			var button := Button.new()
			button.toggle_mode = true
			button.custom_minimum_size = Vector2(220.0, 38.0)
			button.pressed.connect(_select.bind(id))
			UITheme.sounds(button)
			left.add_child(button)
			var picture := TextureRect.new()
			picture.texture = ItemDB.icon(Professions.ICONS[id])
			picture.position = Vector2(8, 5)
			picture.size = Vector2(28, 28)
			picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
			button.add_child(picture)
			var name_label := UITheme.label(Professions.NAMES[id], 16)
			name_label.position = Vector2(42, 8)
			name_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
			button.add_child(name_label)
			var level_label := UITheme.label("", 14, UITheme.GOLD)
			level_label.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
			level_label.offset_left = -86.0
			level_label.offset_right = -10.0
			level_label.offset_top = 9.0
			level_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			level_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
			button.add_child(level_label)
			_rows[id] = {"button": button, "level": level_label}

	# --- middle: the chosen profession
	var middle_panel := UITheme.section_panel()
	columns.add_child(middle_panel)
	var middle := VBoxContainer.new()
	middle.add_theme_constant_override("separation", 8)
	middle.custom_minimum_size.x = 350.0
	middle_panel.add_child(middle)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 10)
	middle.add_child(head)
	_icon = UITheme.icon(48, 40.0)
	head.add_child(_icon)
	_name = UITheme.heading("", 22)
	_name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(_name)
	_level = UITheme.label("", 15, UITheme.TEXT)
	head.add_child(_level)
	_xp_bar = Control.new()
	_xp_bar.custom_minimum_size = Vector2(350.0, 20.0)
	_xp_bar.draw.connect(_draw_xp)
	middle.add_child(_xp_bar)
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 6)
	middle.add_child(tabs)
	for tab: Array in [["recipes", "Recipes"], ["favorites", "Favorites"], ["knowledge", "Knowledge"]]:
		var button := UITheme.tab(tab[1], func() -> void:
			_tab = tab[0]
			refresh()
		, 112.0)
		button.custom_minimum_size.y = 32.0
		UITheme.font_size(button, 15)
		tabs.add_child(button)
		_tabs[tab[0]] = button
	_search_field = UITheme.search_box("Search recipes...", 350.0, func() -> void:
		_search = _search_field.text.strip_edges().to_lower()
		refresh()
	)
	middle.add_child(_search_field)
	_filter_row = HBoxContainer.new()
	_filter_row.add_theme_constant_override("separation", 4)
	middle.add_child(_filter_row)
	for index in FILTERS.size():
		var button := UITheme.button(FILTERS[index], func() -> void:
			_filter = index
			refresh()
		, 0.0)
		button.toggle_mode = true
		button.custom_minimum_size.y = 30.0
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		UITheme.font_size(button, 14)
		_filter_row.add_child(button)
		_filter_buttons.append(button)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(350.0, 262.0)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	middle.add_child(scroll)
	_list = VBoxContainer.new()
	_list.add_theme_constant_override("separation", 4)
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_list)

	# --- right: the chosen recipe
	var right_panel := UITheme.section_panel()
	columns.add_child(right_panel)
	var right := VBoxContainer.new()
	right.custom_minimum_size = Vector2(330.0, 0.0)
	right_panel.add_child(right)
	_empty = UITheme.label("", 15, UITheme.DIM)
	_empty.autowrap_mode = TextServer.AUTOWRAP_WORD
	_empty.custom_minimum_size = Vector2(330.0, 0.0)
	right.add_child(_empty)
	_detail = VBoxContainer.new()
	_detail.add_theme_constant_override("separation", 6)
	right.add_child(_detail)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 12)
	_detail.add_child(top)
	var plate := Control.new()
	plate.custom_minimum_size = Vector2(88.0, 78.0)
	plate.draw.connect(func() -> void:
		plate.draw_set_transform(Vector2(44, 66), 0.0, Vector2(1.0, 0.32))
		plate.draw_circle(Vector2.ZERO, 46.0, Color(UITheme.SHADE))
		plate.draw_circle(Vector2.ZERO, 38.0, Color(UITheme.SHADE))
		plate.draw_set_transform(Vector2.ZERO)
	)
	top.add_child(plate)
	_picture = TextureRect.new()
	_picture.position = Vector2(12, 0)
	_picture.size = Vector2(64, 64)
	_picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	plate.add_child(_picture)
	var words := VBoxContainer.new()
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(words)
	_title = UITheme.heading("", 22)
	_title.autowrap_mode = TextServer.AUTOWRAP_WORD
	_title.custom_minimum_size.x = 220.0
	words.add_child(_title)
	_kind = UITheme.label("", 14, UITheme.DIM)
	words.add_child(_kind)
	_text = UITheme.label("", 14, Color("c8bfae"))
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD
	_text.custom_minimum_size.x = 220.0
	words.add_child(_text)
	_effects = VBoxContainer.new()
	_effects.add_theme_constant_override("separation", 2)
	_detail.add_child(_effects)
	var needs_head := HBoxContainer.new()
	_detail.add_child(needs_head)
	var needs_title := UITheme.ribbon_header("Ingredients")
	needs_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	needs_head.add_child(needs_title)
	needs_head.add_child(UITheme.label("Owned / Needed", 14, UITheme.DIM))
	_needs = VBoxContainer.new()
	_needs.add_theme_constant_override("separation", 3)
	_detail.add_child(_needs)
	# Where it is made: a table, or nothing at all.
	_station = HBoxContainer.new()
	_station.add_theme_constant_override("separation", 8)
	_detail.add_child(_station)
	_station_icon = UITheme.icon(54, 26.0)
	_station.add_child(_station_icon)
	_station_name = UITheme.label("", 15)
	_station_name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_station.add_child(_station_name)
	_detail.add_child(UITheme.rule())
	var produce_head := HBoxContainer.new()
	_detail.add_child(produce_head)
	var produce_title := UITheme.ribbon_header("Result")
	produce_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	produce_head.add_child(produce_title)
	_xp_gain = UITheme.label("", 14, Color(0.8, 0.68, 1.0))
	produce_head.add_child(_xp_gain)
	var produce := HBoxContainer.new()
	produce.add_theme_constant_override("separation", 8)
	_detail.add_child(produce)
	_produce_icon = UITheme.icon(0, 34.0)
	produce.add_child(_produce_icon)
	_produce_name = UITheme.label("", 15)
	_produce_name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_produce_name.clip_text = true
	produce.add_child(_produce_name)
	produce.add_child(UITheme.button("-", func() -> void: _step(-1), 34.0))
	_amount = UITheme.label("1", 17)
	_amount.custom_minimum_size.x = 34.0
	_amount.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	produce.add_child(_amount)
	produce.add_child(UITheme.button("+", func() -> void: _step(1), 34.0))
	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right.add_child(spacer)
	_message = UITheme.reason("", 330.0)
	_message.custom_minimum_size.y = 20.0
	right.add_child(_message)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 8)
	right.add_child(buttons)
	_craft = UITheme.ribbon_button("Craft", func() -> void: _make(_quantity), 120.0)
	_craft.custom_minimum_size.y = 36.0
	_craft.expand_icon = false
	buttons.add_child(_craft)
	_craft_all = UITheme.button("Craft all", func() -> void: _make(_most()), 92.0)
	_craft_all.custom_minimum_size.y = 36.0
	buttons.add_child(_craft_all)
	# Pin the recipe to the HUD with what it still needs.
	_pin = UITheme.button("Pin", func() -> void:
		if _recipe.is_empty():
			return
		player.pinned_recipe = "" if player.pinned_recipe == _recipe["id"] else _recipe["id"]
		SaveGame.request_save()
		refresh()
	, 58.0)
	_pin.custom_minimum_size.y = 36.0
	_pin.tooltip_text = "Keep this recipe at the top of the list and track its materials on the game screen."
	buttons.add_child(_pin)
	_favorite = UITheme.button("☆", _toggle_favorite, 44.0)
	_favorite.custom_minimum_size.y = 36.0
	buttons.add_child(_favorite)

	visibility_changed.connect(func() -> void:
		if not is_visible_in_tree():
			_tip.hide_tip()
	)
	player.professions.changed.connect(refresh_if_open)
	player.inventory.changed.connect(refresh_if_open)


## Your three professions as cards (level, progress, what they give), or,
## for a character from before professions, the choice of them.
var _columns: Control
var _trade_page: PanelContainer
var _showing_trades := false


func _refresh_trades() -> void:
	if _building_strip:
		return
	_building_strip = true
	_fill_strip()
	_building_strip = false


var _building_strip := false


func _fill_strip() -> void:
	for child in _trade_strip.get_children():
		_trade_strip.remove_child(child)
		child.queue_free()
	var trades: Node = player.trades
	if trades == null:
		return
	# Today's orders first: a new day's batch announces itself, and that
	# must not rebuild this strip halfway through.
	if trades.has_chosen():
		var day_night: Node = player.get_parent().get_node_or_null("DayNight")
		if day_night:
			trades.new_orders(int(day_night.day))
	if not trades.changed.is_connected(refresh_if_open):
		trades.changed.connect(refresh_if_open)
	if not trades.has_chosen():
		_trade_strip.add_child(UITheme.label("Choose your professions:", 15, UITheme.GOLD))
		var pickers: Array[OptionButton] = []
		for k in 3:
			var pick := OptionButton.new()
			for id: String in TRADES.LIST:
				pick.add_icon_item(TRADES.icon(id), str(TRADES.LIST[id]["name"]))
				pick.set_item_metadata(pick.item_count - 1, id)
			pick.select(k * 4)
			pick.tooltip_text = "Main profession (to level %d)" % TRADES.MAIN_MAX if k == 0 else "Side profession (to level %d)" % TRADES.SIDE_MAX
			_trade_strip.add_child(pick)
			pickers.append(pick)
		_trade_strip.add_child(UITheme.primary_button("Take up", func() -> void:
			var ids: Array[String] = []
			for pick in pickers:
				ids.append(str(pick.get_item_metadata(pick.selected)))
			if not trades.choose(ids[0], [ids[1], ids[2]] as Array[String]):
				Events.announcement.emit("", "Choose three different professions.")
			_refresh_trades()
		, 120.0))
		return
	for id: String in trades.chosen():
		var card := PanelContainer.new()
		card.add_theme_stylebox_override("panel", UITheme.card("card_selected" if id == trades.main else "card", 6))
		card.custom_minimum_size = Vector2(270.0, 0.0)
		_trade_strip.add_child(card)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		card.add_child(row)
		var icon := TextureRect.new()
		icon.texture = TRADES.icon(id)
		icon.custom_minimum_size = Vector2(36.0, 36.0)
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		icon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(icon)
		var words := VBoxContainer.new()
		words.add_theme_constant_override("separation", 4)
		words.alignment = BoxContainer.ALIGNMENT_CENTER
		words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(words)
		var level: int = trades.level(id)
		var top: int = trades.max_level(id)
		var line := HBoxContainer.new()
		words.add_child(line)
		var name_label := UITheme.strong(TRADES.LIST[id]["name"], 16, UITheme.GOLD if id == trades.main else UITheme.TEXT)
		name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		line.add_child(name_label)
		line.add_child(UITheme.strong("%d / %d" % [level, top], 15))
		var share := 1.0 if level >= top else float(trades.xp.get(id, 0.0)) / TRADES.xp_required(level)
		# A gold bar in a dark well, like the profession's own.
		var bar := Control.new()
		bar.custom_minimum_size = Vector2(0.0, 10.0)
		bar.draw.connect(func() -> void:
			var rect := Rect2(Vector2.ZERO, bar.size)
			bar.draw_rect(rect, Color(UITheme.WELL))
			bar.draw_rect(Rect2(Vector2(1, 1), Vector2((rect.size.x - 2.0) * clampf(share, 0.0, 1.0), rect.size.y - 2.0)), Color("d9a441"))
			bar.draw_rect(Rect2(Vector2(1, 1), Vector2((rect.size.x - 2.0) * clampf(share, 0.0, 1.0), 3.0)), Color("f0d28a"))
			bar.draw_rect(rect, Color("8a683a"), false, 1.0))
		words.add_child(bar)
		card.tooltip_text = "%s  ·  %s profession%s\n%s" % [TRADES.LIST[id]["name"], "main" if id == trades.main else "side", ",  mastered" if level >= top else "", TRADES.LIST[id]["text"]]
	var waiting := 0
	for index in trades.orders.size():
		if trades.can_fill(index):
			waiting += 1
	var toggle := UITheme.primary_button(("Back to recipes" if _showing_trades else "Perks & work orders") + ("  (%d ready)" % waiting if waiting > 0 and not _showing_trades else ""), func() -> void:
		_showing_trades = not _showing_trades
		_refresh_trades(), 230.0)
	toggle.custom_minimum_size.y = 44.0
	toggle.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_trade_strip.add_child(toggle)
	_columns.visible = not _showing_trades
	_trade_page.visible = _showing_trades
	if _showing_trades:
		_fill_trade_page(trades)


## Perks (learned and still to come) for each profession followed, and
## today's work orders with what they pay.
func _fill_trade_page(trades: Node) -> void:
	for child in _trade_page.get_children():
		_trade_page.remove_child(child)
		child.queue_free()
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	_trade_page.add_child(row)
	var perks_panel := UITheme.section_panel()
	perks_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(perks_panel)
	var perks := VBoxContainer.new()
	perks.add_theme_constant_override("separation", 6)
	perks.custom_minimum_size.x = 600.0
	perks.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	# Seven perks a profession: the list scrolls.
	var perks_scroll := ScrollContainer.new()
	perks_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	perks_scroll.custom_minimum_size = Vector2(620.0, 460.0)
	perks_panel.add_child(perks_scroll)
	perks_scroll.add_child(perks)
	perks.add_child(_page_head(41, "Perks", "Each profession learns a perk at levels 10, 20, 30, 40, 50, 60 and 75 (side professions stop at %d)." % TRADES.SIDE_MAX))
	for id: String in trades.chosen():
		var top: int = trades.max_level(id)
		perks.add_child(UITheme.rule())
		var head := HBoxContainer.new()
		head.add_theme_constant_override("separation", 8)
		perks.add_child(head)
		var picture := TextureRect.new()
		picture.texture = TRADES.icon(id)
		picture.custom_minimum_size = Vector2(26.0, 26.0)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		head.add_child(picture)
		head.add_child(UITheme.strong("%s  —  Level %d / %d" % [TRADES.LIST[id]["name"], trades.level(id), top], 17, UITheme.GOLD if id == trades.main else UITheme.HEADING))
		for perk: Dictionary in TRADES.PERKS.get(id, []):
			var have: bool = trades.level(id) >= int(perk["level"])
			var reachable: bool = int(perk["level"]) <= top
			var line := HBoxContainer.new()
			line.add_theme_constant_override("separation", 8)
			perks.add_child(line)
			var mark := UITheme.label(("◆  " if have else "◇  ") + "Lv %d" % perk["level"], 14, UITheme.GOOD if have else UITheme.GOLD)
			mark.custom_minimum_size.x = 76.0
			line.add_child(mark)
			var words := UITheme.label("%s: %s%s" % [perk["name"], perk["text"], "" if reachable else "  (main profession only)"], 14, UITheme.TEXT if have else UITheme.DIM)
			words.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			words.custom_minimum_size.x = 510.0
			line.add_child(words)
	var work_panel := UITheme.section_panel()
	work_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(work_panel)
	var work := VBoxContainer.new()
	work.add_theme_constant_override("separation", 8)
	work.custom_minimum_size.x = 440.0
	work_panel.add_child(work)
	work.add_child(_page_head(47, "Work Orders", "Each day every profession you follow asks for a load of its work. Bring it in for experience and gold; new orders come at dawn."))
	work.add_child(UITheme.rule())
	if trades.orders.is_empty():
		work.add_child(UITheme.label("No orders today.", 15, UITheme.DIM))
	for index in trades.orders.size():
		var order: Dictionary = trades.orders[index]
		var card := PanelContainer.new()
		card.add_theme_stylebox_override("panel", UITheme.card("card_dim" if order["done"] else "card", 8))
		work.add_child(card)
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 10)
		card.add_child(line)
		var gold_order: bool = order["item"] == "gold"
		var icon := TextureRect.new()
		icon.texture = Item.create("gold_coins" if gold_order else order["item"]).icon()
		icon.custom_minimum_size = Vector2(36.0, 36.0)
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		line.add_child(icon)
		var words := VBoxContainer.new()
		words.add_theme_constant_override("separation", 0)
		words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		line.add_child(words)
		var have := player.inventory.gold if gold_order else player.inventory.count_of(order["item"])
		var what := "Invest %d gold" % int(order["count"]) if gold_order else "%d %s" % [int(order["count"]), ItemDB.ITEMS[order["item"]]["name"]]
		words.add_child(UITheme.strong("%s  ·  %s" % [TRADES.LIST[order["trade"]]["name"], what], 15))
		words.add_child(UITheme.label("Done" if order["done"] else "You have %d  ·  pays %d XP%s" % [have, int(trades.order_xp(order)), ("" if gold_order else ", %d gold" % trades.order_gold(order)) + ("  ·  First-order bonus" if trades.first_order(order["trade"]) else "")], 13, UITheme.DIM))
		if not order["done"]:
			var hand := UITheme.button("Hand in", func() -> void:
				if trades.fill(index):
					Audio.play("level_up", -10.0)
				_refresh_trades(), 100.0)
			hand.disabled = not trades.can_fill(index)
			line.add_child(hand)


## A page's heading: a picture, its name, and a line on what it is for.
func _page_head(icon: int, words: String, line: String) -> HBoxContainer:
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 10)
	head.add_child(UITheme.icon(icon, 36.0))
	var lines := VBoxContainer.new()
	lines.add_theme_constant_override("separation", 0)
	lines.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(lines)
	lines.add_child(UITheme.heading(words, 22))
	var text := UITheme.label(line, 14, UITheme.DIM)
	text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	lines.add_child(text)
	return head


func refresh() -> void:
	_refresh_trades()
	var professions := player.professions
	for id in _rows:
		var level := professions.level(id)
		(_rows[id]["button"] as Button).set_pressed_no_signal(id == _selected)
		(_rows[id]["level"] as Label).text = "Lv %d / %d" % [level, Professions.MAX_LEVEL]
	_icon.texture = ItemDB.icon(Professions.ICONS[_selected])
	_name.text = Professions.NAMES[_selected]
	_level.text = "Level %d / %d" % [professions.level(_selected), Professions.MAX_LEVEL]
	_xp_bar.queue_redraw()
	var gathering: bool = _selected in Professions.GATHERING
	_tabs["recipes"].text = "Gathers" if gathering else "Recipes"
	for id in _tabs:
		_tabs[id].set_pressed_no_signal(id == _tab)
	_filter_row.visible = _tab == "recipes" and not gathering
	_search_field.visible = _filter_row.visible
	if not gathering:
		var counts := [0, 0, 0, 0]
		var level := professions.level(_selected)
		for recipe in RecipeDB.for_profession(_selected):
			if recipe["level"] > level + 15:
				continue
			counts[0] += 1
			counts[FILTER_STATES.find(state_of(recipe))] += 1
		for index in _filter_buttons.size():
			_filter_buttons[index].text = "%s (%d)" % [FILTERS[index], counts[index]]
			_filter_buttons[index].set_pressed_no_signal(index == _filter)
	for child in _list.get_children():
		child.queue_free()
	if _tab == "favorites" and (_recipe.is_empty() or not _recipe["id"] in player.favorite_recipes):
		_recipe = RecipeDB.find(player.favorite_recipes[0]) if not player.favorite_recipes.is_empty() else {}
	elif _tab != "favorites" and (_recipe.is_empty() or _recipe["profession"] != _selected):
		_recipe = {}
	# Open on something: the last recipe looked at here, or the first that
	# can be made, or the first at all.
	if _recipe.is_empty() and _tab != "favorites" and not gathering:
		var known := RecipeDB.for_profession(_selected).filter(func(r: Dictionary) -> bool: return r["level"] <= professions.level(_selected))
		var back: String = _last.get(_selected, "")
		for recipe: Dictionary in known:
			if recipe["id"] == back:
				_recipe = recipe
		if _recipe.is_empty():
			for recipe: Dictionary in known:
				if state_of(recipe) == "ready":
					_recipe = recipe
					break
		if _recipe.is_empty() and not known.is_empty():
			_recipe = known[0]
	if not _recipe.is_empty():
		_last[_recipe["profession"]] = _recipe["id"]
	if _tab == "favorites":
		_list_favorites()
	elif _tab == "knowledge":
		_list_knowledge()
	elif gathering:
		_list_resources()
	else:
		_list_recipes()
	_show_recipe()


func _draw_xp() -> void:
	var professions := player.professions
	var level := professions.level(_selected)
	var need := Professions.xp_required(level)
	var have: float = professions.xp[_selected]
	var maxed: bool = level >= Professions.MAX_LEVEL
	var rect := Rect2(Vector2.ZERO, _xp_bar.size)
	_xp_bar.draw_rect(rect, Color(UITheme.WELL))
	var share := 1.0 if maxed else clampf(have / maxf(need, 1.0), 0.0, 1.0)
	_xp_bar.draw_rect(Rect2(rect.position + Vector2(2, 2), Vector2((rect.size.x - 4.0) * share, rect.size.y - 4.0)), Color("d9a441"))
	_xp_bar.draw_rect(Rect2(rect.position + Vector2(2, 2), Vector2((rect.size.x - 4.0) * share, (rect.size.y - 4.0) * 0.4)), Color("f0d28a"))
	_xp_bar.draw_rect(rect, Color("8a683a"), false, 1.5)
	var font := UITheme.get_theme().default_font
	var words := "Mastered" if maxed else "%d / %d XP" % [roundi(have), roundi(need)]
	_xp_bar.draw_string_outline(font, Vector2(0, 15), words, HORIZONTAL_ALIGNMENT_CENTER, rect.size.x, 14, 4, Color.BLACK)
	_xp_bar.draw_string(font, Vector2(0, 15), words, HORIZONTAL_ALIGNMENT_CENTER, rect.size.x, 14, Color.WHITE)


## A centred section name with rules either side.
func _section(words: String) -> void:
	var line := Control.new()
	line.custom_minimum_size = Vector2(370.0, 24.0)
	line.draw.connect(func() -> void:
		var font := UITheme.get_theme().default_font
		var width := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x
		var middle := line.size.x / 2.0
		line.draw_line(Vector2(20, 12), Vector2(middle - width / 2.0 - 10.0, 12), Color("8a683a"), 1.0)
		line.draw_line(Vector2(middle + width / 2.0 + 10.0, 12), Vector2(line.size.x - 20.0, 12), Color("8a683a"), 1.0)
		line.draw_string(font, Vector2(0, 17), words, HORIZONTAL_ALIGNMENT_CENTER, line.size.x, 15, UITheme.HEADING)
	)
	_list.add_child(line)


func _toggle_favorite() -> void:
	if _recipe.is_empty():
		return
	var id: String = _recipe["id"]
	if id in player.favorite_recipes:
		player.favorite_recipes.erase(id)
	elif player.favorite_recipes.size() < 8:
		player.favorite_recipes.append(id)
	else:
		_message.text = "Remove a favorite before adding another."
		return
	SaveGame.request_save()
	refresh()


func _list_favorites() -> void:
	if player.favorite_recipes.is_empty():
		_list.add_child(UITheme.label("Star a recipe to keep it here.", 15, UITheme.DIM))
		return
	for id in player.favorite_recipes:
		var recipe := RecipeDB.find(id)
		if not recipe.is_empty():
			_list.add_child(_recipe_row(recipe))


func _list_recipes() -> void:
	var level := player.professions.level(_selected)
	var groups := {}
	var pinned: Dictionary = {}
	for recipe in RecipeDB.for_profession(_selected):
		# Far above the player's skill stays hidden, to keep the list short.
		if recipe["level"] > level + 15:
			continue
		if _search != "" and not RecipeDB.display_name(recipe).to_lower().contains(_search):
			continue
		var state := state_of(recipe)
		if _filter > 0 and state != FILTER_STATES[_filter]:
			continue
		if recipe["id"] == player.pinned_recipe:
			pinned = recipe
			continue
		var group := section(recipe)
		if not groups.has(group):
			groups[group] = []
		groups[group].append(recipe)
	if not pinned.is_empty():
		_section("Pinned recipe")
		_list.add_child(_recipe_row(pinned))
	if groups.is_empty() and pinned.is_empty():
		_list.add_child(UITheme.label("Nothing matches.", 15, UITheme.DIM))
		return
	for group: String in ["Meals", "Potions & remedies", "Arms & armour", "Tools & packs", "Buildings & furniture", "Materials"]:
		if not groups.has(group):
			continue
		if groups.size() > 1:
			_section(group)
		for recipe: Dictionary in groups[group]:
			_list.add_child(_recipe_row(recipe))


## One recipe: picture, name, level, and a mark for whether it can be made.
func _recipe_row(recipe: Dictionary) -> Button:
	var made := sample(recipe)
	var state := state_of(recipe)
	var chosen: bool = not _recipe.is_empty() and recipe["id"] == _recipe["id"]
	var button := Button.new()
	button.custom_minimum_size = Vector2(330.0, ROW)
	var style := UITheme.card("card_selected" if chosen else "card_dim" if state == "locked" else "card", 4)
	var hover := UITheme.card("card_selected" if chosen else "card_hover", 4)
	var pressed := UITheme.card("card_selected", 4)
	button.add_theme_stylebox_override("normal", style)
	button.add_theme_stylebox_override("hover", hover)
	button.add_theme_stylebox_override("pressed", pressed)
	var picture := TextureRect.new()
	picture.texture = made.icon()
	picture.modulate = made.icon_tint() if state != "locked" else Color(made.icon_tint(), 0.4)
	picture.position = Vector2(6, 5)
	picture.size = Vector2(34, 34)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.add_child(picture)
	var color := UITheme.TEXT if state == "ready" else Color("c8a8a0") if state == "missing" else UITheme.DIM
	var name_label := UITheme.label(RecipeDB.display_name(recipe), 16, color)
	name_label.position = Vector2(48, 11)
	name_label.size = Vector2(190, 22)
	name_label.clip_text = true
	name_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.add_child(name_label)
	name_label.size = Vector2(160, 22)
	# Its state in words beside a mark: what can be made, what lacks
	# something, and what needs more skill (and how much).
	var words: String = {"ready": "Can make", "missing": "Missing"}.get(state, "Lv %d" % recipe["level"])
	var state_label := UITheme.label(words, 14, UITheme.GOOD if state == "ready" else Color("e8a070") if state == "missing" else UITheme.DIM)
	state_label.position = Vector2(212, 12)
	state_label.size = Vector2(86, 20)
	state_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	state_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.add_child(state_label)
	var mark := StateMark.make(state, 18.0)
	mark.position = Vector2(304, 13)
	button.add_child(mark)
	button.pressed.connect(func() -> void:
		_recipe = recipe
		if _tab == "favorites":
			_selected = recipe["profession"]
		var output: String = recipe.get("equipment", recipe.get("item", ""))
		if player.professions.level(recipe["profession"]) >= int(recipe["level"]):
			player.remember_recipe_source(output, "Recipe · " + RecipeDB.display_name(recipe))
		_quantity = 1
		_message.text = ""
		refresh()
	)
	button.mouse_entered.connect(func() -> void: _tip.show_recipe(recipe, player))
	button.mouse_exited.connect(func() -> void: _tip.hide_tip())
	UITheme.sounds(button)
	return button


## What a gathering profession can gather, with pictures of what each gives.
func _list_resources() -> void:
	var level := player.professions.level(_selected)
	var entries: Array = []
	for id: String in GatherDB.RESOURCES:
		var data: Dictionary = GatherDB.RESOURCES[id]
		if GatherDB.KINDS[data["kind"]]["profession"] != _selected or data["kind"] == "fish":
			continue
		entries.append([data["level"], GatherDB.display_name(id), data["item"], "" if data["tier"] <= 1 else "tier %d tool" % data["tier"]])
	if _selected == "fishing":
		for fish in GatherDB.FISH:
			entries.append([fish[1], ItemDB.ITEMS[fish[0]]["name"], fish[0], ""])
	entries.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for entry: Array in entries:
		var known: bool = level >= entry[0]
		var given := Item.create(entry[2])
		var row := Panel.new()
		row.custom_minimum_size = Vector2(330.0, ROW)
		row.add_theme_stylebox_override("panel", UITheme.card("card" if known else "card_dim", 4))
		var picture := TextureRect.new()
		picture.texture = given.icon()
		picture.modulate = Color(given.icon_tint(), 1.0 if known else 0.35)
		picture.position = Vector2(6, 5)
		picture.size = Vector2(34, 34)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		row.add_child(picture)
		var name_label := UITheme.label(entry[1], 15, UITheme.TEXT if known else UITheme.DIM)
		name_label.position = Vector2(48, 2)
		row.add_child(name_label)
		var detail := UITheme.label("gives %s%s" % [given.display_name(), "  -  " + entry[3] if entry[3] != "" else ""], 13, UITheme.DIM)
		detail.position = Vector2(48, 22)
		row.add_child(detail)
		var level_label := UITheme.label("Lv %d" % entry[0], 14, UITheme.DIM if known else UITheme.BAD)
		level_label.position = Vector2(246, 12)
		row.add_child(level_label)
		var mark := StateMark.make("ready" if known else "locked", 18.0)
		mark.position = Vector2(300, 13)
		row.add_child(mark)
		row.mouse_entered.connect(func() -> void: _tip.show_item(given, player))
		row.mouse_exited.connect(func() -> void: _tip.hide_tip())
		_list.add_child(row)


## What the profession has given so far, and what comes next.
func _list_knowledge() -> void:
	var professions := player.professions
	var level := professions.level(_selected)
	var lines: PackedStringArray = []
	lines.append("[color=#%s]Level %d of %d[/color]" % [UITheme.HEADING.to_html(false), level, Professions.MAX_LEVEL])
	if _selected in Professions.GATHERING:
		lines.append("Works [color=#%s]%d%%[/color] faster than a beginner." % [UITheme.GOOD.to_html(false), roundi((professions.speed_multiplier(_selected) - 1.0) * 100.0)])
		lines.append("[color=#%s]%d%%[/color] chance of a double yield." % [UITheme.GOOD.to_html(false), roundi(professions.double_chance(_selected) * 100.0)])
		lines.append("")
		lines.append("Point at a %s and left click; the right tool comes to hand." % {"mining": "rock", "woodcutting": "tree", "herbalism": "plant", "fishing": "fishing spot"}.get(_selected, "node"))
		if _selected == "fishing":
			lines.append("Cast into any water in reach; a shoal gives better odds. Wait for the float to go under, then press: while the \"!\" is gold it is a perfect hook. Press too soon and the fish swims off.")
	else:
		var recipes := RecipeDB.for_profession(_selected)
		var known := recipes.filter(func(r: Dictionary) -> bool: return r["level"] <= level)
		lines.append("Knows [color=#%s]%d[/color] of %d recipes." % [UITheme.GOOD.to_html(false), known.size(), recipes.size()])
		lines.append("")
		var upcoming := recipes.filter(func(r: Dictionary) -> bool: return r["level"] > level)
		upcoming.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["level"] < b["level"])
		if not upcoming.is_empty():
			lines.append("[color=#%s]Coming next[/color]" % UITheme.HEADING.to_html(false))
			for recipe: Dictionary in upcoming.slice(0, 6):
				lines.append("Lv %d   %s" % [recipe["level"], RecipeDB.display_name(recipe)])
		if not player.near_crafting_table():
			lines.append("")
			lines.append("[color=#%s]Most recipes need a crafting table nearby.[/color]" % UITheme.BAD.to_html(false))
		if _selected in ["blacksmithing", "enchanting", "salvaging"]:
			lines.append("")
			lines.append("[color=#%s]Upgrade, Enchant and Salvage are on the Inventory screen: select a piece of equipment there.[/color]" % UITheme.DIM.to_html(false))
	lines.append("")
	var level_now := professions.level(_selected)
	lines.append("[color=#%s]Title at level %d: %s%s[/color]" % [UITheme.GOLD.to_html(false), Professions.MASTERY_START, Professions.TITLES[_selected], "  (earned)" if level_now >= Professions.MASTERY_START else ""])
	lines.append("[color=#%s]Title at level %d: %s%s[/color]" % [UITheme.GOLD.to_html(false), Professions.MAX_LEVEL, Professions.GRAND_TITLES[_selected], "  (earned)" if level_now >= Professions.MAX_LEVEL else ""])
	if level_now >= Professions.MASTERY_START and level_now < Professions.MAX_LEVEL:
		lines.append("[color=#%s]Past level %d each level adds less to speed and doubles, but opens master recipes.[/color]" % [UITheme.DIM.to_html(false), Professions.MASTERY_START])
	var text := RichTextLabel.new()
	text.bbcode_enabled = true
	text.fit_content = true
	text.scroll_active = false
	text.custom_minimum_size = Vector2(326.0, 0.0)
	UITheme.font_size(text, 15, "normal_font_size")
	text.text = "\n".join(lines)
	_list.add_child(text)


func _select(id: String) -> void:
	_selected = id
	_recipe = {}
	_filter = 0
	_quantity = 1
	_message.text = ""
	if id in Professions.GATHERING:
		_tab = "recipes"
	refresh()


## How many batches the available ingredients can make.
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


func _show_recipe() -> void:
	_detail.visible = not _recipe.is_empty()
	_empty.visible = _recipe.is_empty()
	_craft.visible = not _selected in Professions.GATHERING
	_craft_all.visible = _craft.visible
	if _recipe.is_empty():
		_empty.text = "Pick a recipe to see what it does and what it needs." if not _selected in Professions.GATHERING else "Everything %s can gather is listed in the middle, with the level each needs." % Professions.NAMES[_selected].to_lower()
		_craft.disabled = true
		_craft_all.disabled = true
		return
	var made := sample(_recipe)
	var count: int = _recipe.get("count", 1)
	_picture.texture = made.icon()
	_picture.modulate = made.icon_tint()
	_title.text = RecipeDB.display_name(_recipe).trim_suffix(" x%d" % count)
	_kind.text = "%s   -   %s Lv %d" % [section(_recipe).trim_suffix("s").replace("Arms & armour", "Arms & armour"), Professions.NAMES[_recipe["profession"]], _recipe["level"]]
	if Crafting.extra_needs(_recipe) != "":
		_kind.text += "  (%s)" % Crafting.extra_needs(_recipe)
	if _recipe.has("equipment"):
		_text.text = "Item level %d. Its rarity and bonuses are rolled when it is made; skill improves the odds." % _recipe["item_level"]
	else:
		_text.text = made.definition().get("text", "")
	# What it does when used.
	for child in _effects.get_children():
		child.queue_free()
	for effect: Array in ItemText.effects(made):
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 6)
		row.add_child(_small_icon(effect[0]))
		var words := UITheme.label(effect[1], 14, effect[2])
		words.autowrap_mode = TextServer.AUTOWRAP_WORD
		words.custom_minimum_size.x = 290.0
		row.add_child(words)
		_effects.add_child(row)
	# Every ingredient, with how many are held.
	for child in _needs.get_children():
		child.queue_free()
	var inputs := Crafting.inputs_for(player, _recipe)
	for item_id: String in inputs:
		var need: int = int(inputs[item_id]) * _quantity
		var bag := player.inventory.bag_count_of(item_id)
		var satchel := player.inventory.satchel_count_of(item_id)
		var nearby := Stash.count(player, item_id)
		var have := bag + satchel + nearby
		var missing := need - have
		var part := Item.create(item_id)
		var row := Panel.new()
		var known: Array = player.recipe_sources.get(item_id, []) if missing > 0 else []
		row.custom_minimum_size = Vector2(330.0, 66.0 if not known.is_empty() else 49.0)
		var style := UITheme.card("card", 4)
		if have < need:
			style.modulate_color = Color(1.0, 0.72, 0.7)
		row.add_theme_stylebox_override("panel", style)
		var picture := TextureRect.new()
		picture.texture = part.icon()
		picture.modulate = part.icon_tint()
		picture.position = Vector2(6, 8)
		picture.size = Vector2(30, 30)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(picture)
		var name_label := UITheme.label(part.display_name(), 15)
		name_label.anchor_right = 1.0
		name_label.offset_left = 44.0
		name_label.offset_top = 4.0
		name_label.offset_right = -161.0
		name_label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		name_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(name_label)
		var sources := UITheme.label("Bag %d  ·  Satchel %d  ·  Nearby chests %d" % [bag, satchel, nearby], 13, UITheme.DIM)
		sources.position = Vector2(44, 23)
		sources.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(sources)
		if not known.is_empty():
			var origin := UITheme.label(" · ".join(known), 12, UITheme.GOLD)
			origin.position = Vector2(44, 43)
			origin.size.x = 306
			origin.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			origin.mouse_filter = Control.MOUSE_FILTER_IGNORE
			row.tooltip_text = "\n".join(known)
			row.add_child(origin)
		var amount_text := "%d / %d" % [have, need]
		if missing > 0:
			amount_text += "  ·  %d short" % missing
		var counts := UITheme.label(amount_text, 15, UITheme.BAD if missing > 0 else UITheme.GOOD)
		counts.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
		counts.offset_left = -156.0
		counts.offset_right = -36.0
		counts.offset_top = 4.0
		counts.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		counts.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(counts)
		var mark := StateMark.make("ready" if have >= need else "missing", 16.0)
		mark.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
		mark.offset_left = -28.0
		mark.offset_right = -10.0
		mark.offset_top = -8.0
		mark.offset_bottom = 8.0
		row.add_child(mark)
		row.mouse_entered.connect(func() -> void: _tip.show_item(part, player))
		row.mouse_exited.connect(func() -> void: _tip.hide_tip())
		_needs.add_child(row)
	var needs_table: bool = not _recipe["id"] in RecipeDB.NO_TABLE
	var at_table := player.near_crafting_table()
	_station_icon.modulate = Color.WHITE if not needs_table or at_table else Color(0.6, 0.6, 0.66)
	if needs_table:
		_station_name.text = "Crafting table:  %s" % ("you are at one" if at_table else "stand next to one")
		_station_name.add_theme_color_override("font_color", UITheme.GOOD if at_table else Color("e8a070"))
	else:
		_station_name.text = "Made by hand: no table needed"
		_station_name.add_theme_color_override("font_color", UITheme.GOOD)
	_xp_gain.text = "+%d %s XP" % [roundi(float(_recipe.get("xp", 0.0)) * _quantity), Professions.NAMES[_recipe["profession"]]]
	_produce_icon.texture = made.icon()
	_produce_icon.modulate = made.icon_tint()
	_produce_name.text = "%s  x%d" % [_title.text, count * _quantity]
	_amount.text = str(_quantity)
	var problem := Crafting.blocked_reason(player, _recipe)
	var batches := _most()
	_craft_all.disabled = batches < 2 or problem != ""
	if problem == "" and batches < _quantity:
		problem = "See the missing quantities above."
	_craft.disabled = problem != ""
	_craft.text = "Craft" if _quantity == 1 else "Craft x%d" % _quantity
	_craft_all.text = "Craft all (%d items)" % (batches * count) if batches > 1 else "Craft all"
	_craft_all.tooltip_text = "%d batches before any bonus servings. Stops if your bag fills." % batches if batches > 1 else ""
	_pin.text = "Unpin" if player.pinned_recipe == _recipe["id"] else "Pin"
	var saved: bool = _recipe["id"] in player.favorite_recipes
	_favorite.text = "★" if saved else "☆"
	_favorite.tooltip_text = "Remove from Favorites" if saved else "Keep in Favorites"
	_craft.tooltip_text = problem
	if problem != "" and (_message.text == "" or not _message.text.begins_with("Made")):
		_message.add_theme_color_override("font_color", Color("e8a070"))
		_message.text = problem
	elif problem == "" and not _message.text.begins_with("Made"):
		_message.text = ""


func _small_icon(texture: Texture2D) -> TextureRect:
	var icon := TextureRect.new()
	icon.texture = texture
	icon.custom_minimum_size = Vector2(20, 20)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	return icon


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
		var completed := "Made %d batch%s." % [made, "" if made == 1 else "es"] if int(_recipe.get("count", 1)) > 1 or _recipe["profession"] == "cooking" else "Made %d." % made
		_message.text = completed if result == "" else "%s %s" % [completed, result]
	else:
		_message.add_theme_color_override("font_color", UITheme.BAD)
		_message.text = result
	refresh()

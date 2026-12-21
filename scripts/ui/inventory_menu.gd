class_name InventoryMenu
extends GameMenu
## Inventory: the bag on the left (searchable and filtered; it scrolls, and
## a backpack adds pockets), the character with what they wear in the
## middle and the weapons and tools the hotbar draws beneath, and the
## chosen item's inspector on the right: what it is, its numbers, what it
## needs, what it gives, then what can be done with it.
##
## Left-click selects an item; right-click equips, unequips, or uses it.
## Hover an item and press 1-9 to put it on the hotbar, or Q to make it
## the quick-use item. A tooltip follows the mouse.

const COLUMNS := 8
const SLOT_SIZE := 46.0
const DOLL_SLOT := 50.0
## From the top of one equipment slot to the top of the next (its name
## sits in the gap).
const DOLL_PITCH := 60.0
const DOLL_SIZE := Vector2(336.0, 300.0)
## Equipment slots down each side of the character.
## The doll's left column is empty now: necklace, rings, artifact, backpack
## and belt live in the Trinkets view with the four charms.
const LEFT_SLOTS: Array[String] = []
## The Trinkets view: the four charms, then what used to hang on the doll.
const TRINKET_SLOTS: Array[String] = ["trinket_head", "trinket_body", "trinket_feet", "trinket_hands", "necklace", "ring_1", "ring_2", "artifact", "backpack", "belt"]
const TRINKETS := preload("res://scripts/items/trinket_db.gd")
const RIGHT_SLOTS: Array[String] = ["helmet", "chest", "legs", "boots", "off_hand"]
## Faint icon shown in an empty equipment slot.
const SLOT_ICONS := {"necklace": 10, "ring_1": 11, "ring_2": 11, "artifact": 12, "backpack": 93, "belt": 115,
	"helmet": 6, "chest": 7, "legs": 8, "boots": 9, "off_hand": 5,
	"combat": 38, "weapon_1": 33, "weapon_2": 0, "weapon_3": 0, "tool_pickaxe": 49, "tool_hatchet": 50, "tool_rod": 51,
	"trinket_head": 6, "trinket_body": 7, "trinket_feet": 9, "trinket_hands": 5}
const BELT_SLOT := 42.0
## Rows of the bag shown at once; the rest scroll.
const VISIBLE_ROWS := 8
const FILTERS: Array[Array] = [["all", "All"], ["gear", "Gear"], ["materials", "Materials"], ["supplies", "Supplies"], ["satchel", "Satchel"]]
const INSPECTOR := 340.0

var _count: Label
var _gold: Label
var _boss_rewards: Button
var _bag_buttons: Array[Button] = []
var _bag_counts: Array[Label] = []
var _bag_locks: Array[TextureRect] = []
var _slot_buttons: Dictionary[String, Button] = {}
## [button, hotbar index (-1: the quick item)] for the supplies row.
var _supply_buttons: Array = []
var _doll: Control
var _trinket_view: Control
var _trinket_switch: Button
var _trinket_info: VBoxContainer
var _set_label: Label
var _detail_icon: TextureRect
var _detail_frame: PanelContainer
var _detail_name: Label
var _detail_kind: Label
var _detail_badges: HBoxContainer
var _numbers: HBoxContainer
var _details: RichTextLabel
var _primary: Button
var _upgrade: Button
var _enchant: Button
var _infuse: Button
var _socket: Button
var _bag_fresh: Array[Panel] = []
var _set_buttons: Array[Button] = []
var _rename_set: Button
var _salvage: HoldButton
var _discard: HoldButton
## From this rarity (rare) salvaging or discarding must be held down.
const HOLD_FROM_RARITY := 2
var _lock: Button
var _secondary: Button
var _pick_toggle: Button
var _search: LineEdit
var _filter := "all"
## The Bottomless Satchel's own buttons, shown in its view.
var _store_all: Button
var _auto_store: Button
var _common: Button
var _grid_width := 0.0
var _filter_buttons: Dictionary = {}
var _scroll: ScrollContainer
## What the bag grid shows now: the whole bag, or what the search and
## filter leave.
var _shown: Array = []
## Marking many items at once (to throw them away together).
var _picking := false
var _marked: Array[Item] = []
## A small junk tag on each bag slot, shown on items marked as junk.
var _bag_junk: Array[Control] = []
var _confirming := false
var _bag_marks: Array[MarkOverlay] = []
var _message: Label
## Under the bag while searching: how many of what is searched for wait in
## your chests, and which ones (Stash.find_everywhere).
var _chest_hint: Label
var _grid: GridContainer
var _tip: ItemTooltip
var _belt_marks: Dictionary[String, ColorRect] = {}

var _selected: Item
var _hovered: Item


func _build() -> void:
	title = "Inventory"
	content.add_theme_constant_override("separation", 10)
	var columns := HBoxContainer.new()
	columns.add_theme_constant_override("separation", 14)
	content.add_child(columns)

	# --- left: the bag
	var bag_panel := UITheme.section_panel()
	columns.add_child(bag_panel)
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 8)
	bag_panel.add_child(left)
	var grid_width := COLUMNS * (SLOT_SIZE + 3.0) + 12.0
	_grid_width = grid_width
	# What the bag holds and the purse, beside the search.
	var purse := HBoxContainer.new()
	purse.add_theme_constant_override("separation", 6)
	left.add_child(purse)
	purse.add_child(UITheme.icon(13, 22.0))
	_count = UITheme.strong("", 16)
	_count.custom_minimum_size.x = 70.0
	purse.add_child(_count)
	purse.add_child(UITheme.icon(ItemDB.GOLD_ICON, 22.0))
	_gold = UITheme.strong("", 16, UITheme.GOLD)
	_gold.custom_minimum_size.x = 84.0
	purse.add_child(_gold)
	_search = UITheme.search_box("Search items...", 0.0, refresh)
	_search.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	purse.add_child(_search)
	var filters := HBoxContainer.new()
	filters.add_theme_constant_override("separation", 4)
	left.add_child(filters)
	for entry: Array in FILTERS:
		var id: String = entry[0]
		var button := UITheme.button(entry[1], func() -> void:
			_filter = id
			refresh()
		, (grid_width - 12.0) / FILTERS.size())
		button.toggle_mode = true
		button.theme_type_variation = "TabButton"
		button.custom_minimum_size.y = 30.0
		filters.add_child(button)
		_filter_buttons[id] = button
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.custom_minimum_size = Vector2(grid_width, VISIBLE_ROWS * (SLOT_SIZE + 3.0))
	left.add_child(_scroll)
	_grid = GridContainer.new()
	_grid.columns = COLUMNS
	_grid.add_theme_constant_override("h_separation", 3)
	_grid.add_theme_constant_override("v_separation", 3)
	_scroll.add_child(_grid)
	_ensure_slots(Inventory.BASE)
	_chest_hint = UITheme.label("", UITheme.SMALL, UITheme.DIM)
	_chest_hint.custom_minimum_size.x = grid_width - 12.0
	_chest_hint.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_chest_hint.mouse_filter = Control.MOUSE_FILTER_PASS
	_chest_hint.visible = false
	left.add_child(_chest_hint)
	var bag_actions := HBoxContainer.new()
	bag_actions.add_theme_constant_override("separation", 4)
	left.add_child(bag_actions)
	var sort := UITheme.button("Sort", func() -> void: player.inventory.sort(), 70.0)
	sort.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bag_actions.add_child(sort)
	var stack := UITheme.button("To chests", func() -> void:
		var moved := Stash.quick_stack(player)
		_message.add_theme_color_override("font_color", UITheme.GOOD if moved > 0 else UITheme.DIM)
		_message.text = "Put %d stack%s into your chests nearby." % [moved, "" if moved == 1 else "s"] if moved > 0 else ("Nothing in the bag matches what your chests nearby hold." if not Stash.chests_near(player).is_empty() else "None of your storage chests is near.")
	, 96.0)
	stack.tooltip_text = "Quick stack: each thing in the bag that a storage chest nearby already holds goes into it. Locked items stay."
	stack.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bag_actions.add_child(stack)
	_pick_toggle = UITheme.button("Select", _toggle_picking, 96.0)
	_pick_toggle.tooltip_text = "Mark several items to throw away together. Locked items are left alone."
	_pick_toggle.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bag_actions.add_child(_pick_toggle)
	# Only while selecting: every common piece at once.
	var common := UITheme.button("Mark common", _mark_common, 112.0)
	common.tooltip_text = "Marks every common piece of gear that is not locked."
	common.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bag_actions.add_child(common)
	_common = common
	_store_all = UITheme.button("Store all", func() -> void:
		var moved := player.inventory.store_all_materials()
		_message.add_theme_color_override("font_color", UITheme.GOOD)
		_message.text = "Stored %d stack%s of materials." % [moved, "" if moved == 1 else "s"] if moved > 0 else "No loose materials in the bag."
	, 96.0)
	_store_all.tooltip_text = "Puts every material in the bag into the satchel (locked ones stay)."
	_store_all.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bag_actions.add_child(_store_all)
	_auto_store = UITheme.button("", func() -> void:
		player.inventory.satchel_auto = not player.inventory.satchel_auto
		SaveGame.request_save()
		refresh()
	, 96.0)
	_auto_store.tooltip_text = "Whether materials you pick up go straight into the satchel."
	_auto_store.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bag_actions.add_child(_auto_store)
	_boss_rewards = UITheme.primary_button("Boss rewards", _open_boss_rewards, 140.0)
	_boss_rewards.custom_minimum_size.y = 0.0
	bag_actions.add_child(_boss_rewards)

	# --- middle: the character and what they wear
	var doll_panel := UITheme.section_panel()
	columns.add_child(doll_panel)
	var middle := VBoxContainer.new()
	middle.add_theme_constant_override("separation", 10)
	doll_panel.add_child(middle)
	var doll := CharacterPreview.new()
	doll.custom_minimum_size = DOLL_SIZE
	doll.offset_x = 46.0
	doll.setup(player)
	middle.add_child(doll)
	_doll = doll
	# Quick equip, in the doll's empty top corner (the figure stands lower).
	var best := UITheme.button("Best armour", _equip_best_armour, 112.0)
	best.custom_minimum_size.y = 28.0
	UITheme.font_size(best, 14)
	best.position = Vector2(DOLL_SIZE.x - 112.0, 0.0)
	best.size = best.custom_minimum_size
	best.tooltip_text = "Puts on the best helmet, chest, legs, boots and off-hand piece in your bag: the most armour, then the most health.\nTrinkets, jewellery, weapons, tools and the hotbar are left alone."
	doll.add_child(best)
	# The Trinkets view, in the doll's place while it is open.
	_trinket_view = _build_trinket_view()
	_trinket_view.visible = false
	if _trinkets_last:
		_show_trinkets.call_deferred(true)
	middle.add_child(_trinket_view)
	var switch := UITheme.ribbon_button("Trinkets", func() -> void: _show_trinkets(not _trinket_view.visible), DOLL_SIZE.x)
	switch.tooltip_text = "Charms that grow as you use them, and your necklace, rings, artifact, backpack and belt."
	middle.add_child(switch)
	_trinket_switch = switch
	# Every slot down each side gets a whole place of its own: the area is
	# as tall as the longer column needs.
	for side: Array in [[RIGHT_SLOTS, 16.0], [LEFT_SLOTS, DOLL_SIZE.x - DOLL_SLOT]]:
		var slots: Array = side[0]
		for row in slots.size():
			var slot: String = slots[row]
			var button := _item_button(DOLL_SLOT)
			button.position = Vector2(side[1], row * DOLL_PITCH)
			button.size = Vector2(DOLL_SLOT, DOLL_SLOT)
			_wire(button, func() -> Item: return player.equipment.get_item(slot), Equipment.BELT_NAMES.get(slot, ItemDB.SLOT_NAMES.get(slot, slot)))
			# The slot's name, always shown, beside it.
			var name_label := UITheme.label(Equipment.BELT_NAMES.get(slot, ItemDB.SLOT_NAMES.get(slot, slot)), 14, UITheme.DIM)
			name_label.position = Vector2(side[1] + DOLL_SLOT + 8.0, row * DOLL_PITCH + (DOLL_SLOT - 18.0) / 2.0)
			name_label.size = Vector2(70.0, 18.0)
			name_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
			doll.add_child(name_label)
			doll.add_child(button)
			_slot_buttons[slot] = button
	var set_row := HBoxContainer.new()
	set_row.add_theme_constant_override("separation", 4)
	middle.add_child(set_row)
	_set_label = UITheme.label("", 14, UITheme.GOOD)
	_set_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_set_label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_set_label.custom_minimum_size.y = 18.0
	middle.add_child(_set_label)
	middle.move_child(_set_label, set_row.get_index())
	# Saved sets of gear, abilities and relics: click wears, right- or
	# Shift-click saves what is worn now.
	for index in Loadouts.SLOTS:
		var set_button := UITheme.button("Set %d" % (index + 1), func() -> void: _use_set(index, Input.is_key_pressed(KEY_SHIFT)), 74.0)
		set_button.custom_minimum_size.y = 26.0
		set_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		UITheme.font_size(set_button, 14)
		set_button.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		set_button.gui_input.connect(func(event: InputEvent) -> void:
			var click := event as InputEventMouseButton
			if click and click.pressed and click.button_index == MOUSE_BUTTON_RIGHT:
				_use_set(index, true)
		)
		set_row.add_child(set_button)
		_set_buttons.append(set_button)
	_rename_set = UITheme.button("Rename", _rename_loadout, 76.0)
	set_row.add_child(_rename_set)
	# The hotbar's slots: the weapons and tools keys 1 to 7 draw (not the
	# belt that is worn: that is an equipment slot), then the supplies and
	# the quick item.
	var quick_title := UITheme.ribbon_header("Hotbar Slots", DOLL_SIZE.x)
	quick_title.tooltip_text = "Keys 1 to 7 draw weapons and tools; 8, 9 and 0 hold supplies; %s uses the quick item.\nHover an item in the bag and press a key to put it there.\n%s marks junk, %s locks  ·  Shift-click equips  ·  Ctrl-click splits" % [GameSettings.describe("quick_use").split(" / ")[0], GameSettings.describe("mark_junk").split(" / ")[0], GameSettings.describe("lock_item").split(" / ")[0]]
	quick_title.mouse_filter = Control.MOUSE_FILTER_PASS
	middle.add_child(quick_title)
	var belt := HBoxContainer.new()
	belt.add_theme_constant_override("separation", 4)
	belt.alignment = BoxContainer.ALIGNMENT_CENTER
	middle.add_child(belt)
	for index in Equipment.BELT.size():
		var slot: String = Equipment.BELT[index]
		var button := _item_button(BELT_SLOT)
		button.tooltip_text = ""
		_wire(button, func() -> Item: return player.equipment.equipped.get(slot), "%s  (key %d)" % [Equipment.BELT_NAMES[slot], index + 1])
		var key := UITheme.label(str(index + 1), 14, UITheme.HEADING)
		key.position = Vector2(4, -2)
		key.mouse_filter = Control.MOUSE_FILTER_IGNORE
		key.add_theme_color_override("font_outline_color", Color.BLACK)
		key.add_theme_constant_override("outline_size", 3)
		button.add_child(key)
		# In hand: a gold bar along the slot's foot, not small print inside it.
		var mark := ColorRect.new()
		mark.color = UITheme.GOLD
		mark.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
		mark.offset_top = -4.0
		mark.offset_bottom = 0.0
		mark.offset_left = 3.0
		mark.offset_right = -3.0
		mark.mouse_filter = Control.MOUSE_FILTER_IGNORE
		button.add_child(mark)
		_belt_marks[slot] = mark
		belt.add_child(button)
		_slot_buttons[slot] = button
		if index == 3:
			var pocket_spacer := Control.new()
			pocket_spacer.custom_minimum_size.x = 6.0
			belt.add_child(pocket_spacer)
	var supplies := HBoxContainer.new()
	supplies.add_theme_constant_override("separation", 4)
	supplies.alignment = BoxContainer.ALIGNMENT_CENTER
	middle.add_child(supplies)
	for index: int in [7, 8, Hotbar.FOOD_SLOT, -1]:
		var button := _item_button(BELT_SLOT)
		var label := "Quick item" if index < 0 else "%s  (key %d)" % [Hotbar.LABELS[index], (index + 1) % 10]
		_wire(button, func() -> Item: return player.hotbar.quick_item() if index < 0 else player.hotbar.item_in(index), label)
		var key := UITheme.label("Q" if index < 0 else str((index + 1) % 10), 14, UITheme.HEADING)
		key.position = Vector2(4, -2)
		key.mouse_filter = Control.MOUSE_FILTER_IGNORE
		key.add_theme_color_override("font_outline_color", Color.BLACK)
		key.add_theme_constant_override("outline_size", 3)
		button.add_child(key)
		if index < 0:
			var pocket_spacer := Control.new()
			pocket_spacer.custom_minimum_size.x = 6.0
			supplies.add_child(pocket_spacer)
		supplies.add_child(button)
		_supply_buttons.append([button, index])

	# --- right: the inspector, then what can be done
	var detail_panel := UITheme.section_panel()
	columns.add_child(detail_panel)
	var right := VBoxContainer.new()
	right.add_theme_constant_override("separation", 8)
	right.custom_minimum_size = Vector2(INSPECTOR, 0.0)
	detail_panel.add_child(right)
	# Name, rarity and kind, and whether it is worn.
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 12)
	right.add_child(top)
	_detail_frame = PanelContainer.new()
	_detail_frame.custom_minimum_size = Vector2(64.0, 64.0)
	_detail_frame.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	top.add_child(_detail_frame)
	_detail_icon = UITheme.icon(0, 50.0)
	_detail_icon.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	_detail_frame.add_child(_detail_icon)
	var naming := VBoxContainer.new()
	naming.add_theme_constant_override("separation", 1)
	naming.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(naming)
	_detail_name = UITheme.heading("", 20)
	_detail_name.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_detail_name.custom_minimum_size.x = INSPECTOR - 80.0
	naming.add_child(_detail_name)
	_detail_kind = UITheme.label("", 14, UITheme.DIM)
	naming.add_child(_detail_kind)
	_detail_badges = HBoxContainer.new()
	_detail_badges.add_theme_constant_override("separation", 6)
	naming.add_child(_detail_badges)
	# The headline numbers in a row of cells.
	_numbers = HBoxContainer.new()
	_numbers.add_theme_constant_override("separation", 0)
	right.add_child(_numbers)
	right.add_child(UITheme.rule())
	# Requirements, what it gives, and its story: this part scrolls while
	# the actions below stay put.
	_details = RichTextLabel.new()
	_details.bbcode_enabled = true
	_details.fit_content = false
	_details.scroll_active = true
	_details.custom_minimum_size = Vector2(INSPECTOR, 110.0)
	_details.size_flags_vertical = Control.SIZE_EXPAND_FILL
	UITheme.font_size(_details, 14, "normal_font_size")
	UITheme.font_size(_details, 14, "bold_font_size")
	UITheme.font_size(_details, 14, "italics_font_size")
	right.add_child(_details)
	_message = UITheme.reason("", INSPECTOR)
	_message.custom_minimum_size.y = 20.0
	right.add_child(_message)
	# The action that matters most for this item, then the routine ones,
	# then the ones that destroy, set apart.
	_primary = UITheme.ribbon_button("Equip", _use_selected, INSPECTOR)
	right.add_child(_primary)
	_secondary = UITheme.button("", _secondary_action, INSPECTOR)
	right.add_child(_secondary)
	var smith := HBoxContainer.new()
	smith.add_theme_constant_override("separation", 4)
	right.add_child(smith)
	_upgrade = UITheme.button("Upgrade", func() -> void: _act(Crafting.upgrade, "upgrade"), 82.0)
	_enchant = UITheme.button("Enchant", func() -> void: _act(Crafting.enchant, "enchant"), 82.0)
	_infuse = UITheme.button("Infuse", _open_infusions, 82.0)
	_infuse.tooltip_text = "Work monster and animal parts into this piece for a lasting bonus."
	_socket = UITheme.button("Gems", _open_gems, 82.0)
	for button: Button in [_upgrade, _enchant, _infuse, _socket]:
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		smith.add_child(button)
	var risky := HBoxContainer.new()
	risky.add_theme_constant_override("separation", 4)
	right.add_child(risky)
	_lock = UITheme.button("Lock", _toggle_lock, 100.0)
	_lock.tooltip_text = "A locked piece cannot be salvaged, discarded or sold in bulk until unlocked."
	_lock.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	risky.add_child(_lock)
	var gap := Control.new()
	gap.custom_minimum_size.x = 14.0
	risky.add_child(gap)
	# Rare and better pieces must be held down to salvage or throw away.
	_salvage = HoldButton.make("Salvage", func() -> void: _act(Crafting.salvage), func() -> bool: return _precious([_selected]), 100.0)
	_salvage.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	risky.add_child(_salvage)
	_discard = HoldButton.make("Discard", _discard_selected, func() -> bool: return _precious(_marked if not _marked.is_empty() else [_selected]), 100.0)
	_discard.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	risky.add_child(_discard)

	_tip = ItemTooltip.new()
	_tip.compare_on_shift = true
	add_child(_tip)
	visibility_changed.connect(func() -> void:
		if not is_visible_in_tree():
			_tip.hide_tip()
	)
	player.inventory.changed.connect(refresh_if_open)
	player.equipment.changed.connect(refresh_if_open)


## Makes sure the bag has a button for every slot (a backpack adds more).
func _ensure_slots(count: int) -> void:
	while _bag_buttons.size() < count:
		var index := _bag_buttons.size()
		var button := _item_button(SLOT_SIZE)
		_wire(button, func() -> Item: return _bag_item(index))
		var count_label := UITheme.label("", 14)
		count_label.add_theme_font_override("font", UITheme.body_bold())
		count_label.add_theme_color_override("font_outline_color", Color.BLACK)
		count_label.add_theme_constant_override("outline_size", 5)
		count_label.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
		count_label.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		count_label.grow_vertical = Control.GROW_DIRECTION_BEGIN
		count_label.position -= Vector2(4, 0)
		count_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
		button.add_child(count_label)
		# A small padlock on pieces the player has locked.
		var lock := TextureRect.new()
		lock.texture = UITheme.lock_texture()
		lock.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		lock.position = Vector2(1, 1)
		lock.size = Vector2(14, 14)
		lock.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		lock.mouse_filter = Control.MOUSE_FILTER_IGNORE
		lock.visible = false
		button.add_child(lock)
		_bag_locks.append(lock)
		var junk_tag := JunkTag.new()
		junk_tag.position = Vector2(2, SLOT_SIZE - 14)
		junk_tag.visible = false
		button.add_child(junk_tag)
		_bag_junk.append(junk_tag)
		# A small gold dot on what has just arrived and not been looked at.
		var fresh := Panel.new()
		var dot := StyleBoxFlat.new()
		dot.bg_color = UITheme.GOLD
		dot.border_color = Color("1a1408")
		dot.set_border_width_all(1)
		dot.set_corner_radius_all(5)
		fresh.add_theme_stylebox_override("panel", dot)
		fresh.position = Vector2(SLOT_SIZE - 13, 3)
		fresh.size = Vector2(10, 10)
		fresh.tooltip_text = "New"
		fresh.mouse_filter = Control.MOUSE_FILTER_IGNORE
		fresh.visible = false
		button.add_child(fresh)
		_bag_fresh.append(fresh)
		_bag_marks.append(MarkOverlay.attach(button))
		_grid.add_child(button)
		_bag_buttons.append(button)
		_bag_counts.append(count_label)
	for index in _bag_buttons.size():
		_bag_buttons[index].visible = index < count


## Which filter an item falls under.
static func category(item: Item) -> String:
	if item.is_equipment() or item.is_tool() or item.is_backpack() or item.is_belt() or item.is_relic():
		return "gear"
	if item.is_consumable() or item.is_placeable():
		return "supplies"
	return "materials"


func _refresh_sets() -> void:
	_rename_set.disabled = true
	for index in _set_buttons.size():
		var button := _set_buttons[index]
		var empty := player.loadouts.is_empty(index)
		var label := player.loadouts.name_of(index)
		button.text = label
		button.modulate = Color(1, 1, 1) if not empty else Color(0.6, 0.6, 0.65)
		button.theme_type_variation = &"PrimaryButton" if player.loadouts.current == index and not empty else &""
		button.tooltip_text = ("%s (empty). Right- or Shift-click to save what you wear now." % label) if empty else ("%s: click to wear its gear, abilities and relics.\nRight- or Shift-click to update it." % label)
		if not empty:
			_rename_set.disabled = false


## Searching the bag also looks in every chest of yours, so "where did I
## put the iron?" has an answer without opening them one by one.
func _show_chest_hint(words: String) -> void:
	var found: Array[Dictionary] = []
	if words != "":
		found = Stash.find_everywhere(player, words)
	_chest_hint.visible = not found.is_empty()
	if found.is_empty():
		_chest_hint.text = ""
		return
	var total := 0
	var every: Array[String] = []
	for entry: Dictionary in found:
		total += int(entry["count"])
		every.append("%s in %s%s" % [_thousands(int(entry["count"])), entry["chest"], " (near)" if entry["near"] else ""])
	var parts: Array[String] = every.slice(0, 3)
	if found.size() > 3:
		parts.append("%d more chest%s" % [found.size() - 3, "" if found.size() == 4 else "s"])
	_chest_hint.text = "In your chests: %s  ·  %s" % [_thousands(total), ",  ".join(parts)]
	_chest_hint.tooltip_text = "In your chests:\n" + "\n".join(every)


func refresh() -> void:
	var rewards := player.boss_rewards.pending.size()
	_boss_rewards.visible = rewards > 0
	_boss_rewards.text = "Boss rewards (%d)" % rewards
	_refresh_sets()
	var inventory := player.inventory
	# Forget a selection that no longer exists (discarded, used up, salvaged).
	if _selected and not _selected in inventory.items and _equipped_slot(_selected) == "":
		_selected = null
	# The whole bag with its empty pockets, or just what is searched for.
	var words := _search.text.strip_edges().to_lower()
	if _filter == "satchel" and not inventory.satchel:
		_filter = "all"
	var narrowed: bool = words != "" or _filter != "all"
	var satchel_view: bool = _filter == "satchel"
	if satchel_view:
		_shown = inventory.satchel_items().filter(func(item: Item) -> bool:
			return words == "" or item.display_name().to_lower().contains(words) or ItemText.type_name(item).to_lower().contains(words))
	elif narrowed:
		_shown = inventory.items.filter(func(item: Item) -> bool:
			return item != null and (_filter == "all" or category(item) == _filter) \
				and (words == "" or item.display_name().to_lower().contains(words) or ItemText.type_name(item).to_lower().contains(words))
		)
	else:
		_shown = inventory.items
	_show_chest_hint(words if not satchel_view else "")
	for id: String in _filter_buttons:
		(_filter_buttons[id] as Button).set_pressed_no_signal(id == _filter)
	# The satchel's tab only once it is bound; the tabs share the row.
	_filter_buttons["satchel"].visible = inventory.satchel
	var tabs := FILTERS.size() if inventory.satchel else FILTERS.size() - 1
	for id: String in _filter_buttons:
		(_filter_buttons[id] as Button).custom_minimum_size.x = (_grid_width - 4.0 * tabs) / tabs
	_pick_toggle.visible = not satchel_view
	_common.visible = not satchel_view and _picking
	_store_all.visible = satchel_view
	_auto_store.visible = satchel_view
	_auto_store.text = "Auto: on" if inventory.satchel_auto else "Auto: off"
	var slots := _shown.size() if narrowed else maxi(inventory.capacity(), inventory.items.size())
	_ensure_slots(maxi(slots, 1))
	_count.text = "%d / %d" % [inventory.items.size(), inventory.capacity()]
	_count.add_theme_color_override("font_color", UITheme.BAD if inventory.items.size() >= inventory.capacity() else UITheme.TEXT)
	if satchel_view:
		var held := 0
		for key: String in inventory.materials:
			held += int(inventory.materials[key])
		_count.text = "Satchel: %s" % _thousands(held)
		_count.add_theme_color_override("font_color", Color("c9a0f0"))
	_gold.text = "%s gold" % _thousands(inventory.gold)
	_marked = _marked.filter(func(item: Item) -> bool: return item in inventory.items)
	for index in _bag_buttons.size():
		if not _bag_buttons[index].visible:
			continue
		var item := _bag_item(index)
		_style_button(_bag_buttons[index], item)
		_bag_counts[index].text = _short_count(item.count) if item and item.count > 1 else ""
		_bag_marks[index].visible = item != null and item in _marked
		_bag_locks[index].visible = item != null and item.locked
		_bag_junk[index].visible = item != null and item.junk
		_bag_fresh[index].visible = item != null and item.fresh
	for slot in _belt_marks:
		_belt_marks[slot].visible = player.equipment.active_slot == slot and player.equipment.equipped.has(slot)
	for slot in _slot_buttons:
		var item: Item = player.equipment.equipped.get(slot)
		var button := _slot_buttons[slot]
		_style_button(button, item)
		var hand := ["combat", "weapon_1"].find(slot)
		if item == null and hand >= 0 and player.hotbar.hand_icon(hand) != null:
			# The combat style and the school of magic are not items, but
			# they are what keys 1 and 2 take up: show them as they are.
			button.icon = player.hotbar.hand_icon(hand)
			_tint_icon(button, Color.WHITE)
			button.tooltip_text = "%s  (key %d)" % [player.hotbar.hand_name(hand), hand + 1]
		elif item == null:
			# A faint outline of what belongs here.
			button.icon = ItemDB.icon(SLOT_ICONS[slot])
			_tint_icon(button, Color(1, 1, 1, 0.3))
	for pair: Array in _supply_buttons:
		var index: int = pair[1]
		var held: Item = player.hotbar.quick_item() if index < 0 else player.hotbar.item_in(index)
		_style_button(pair[0], held)
		if held == null:
			(pair[0] as Button).icon = ItemDB.icon(Hotbar.GHOST_ICONS[index] if index >= 0 else 44)
			_tint_icon(pair[0], Color(1, 1, 1, 0.3))
	if _trinket_view and _trinket_view.visible:
		_fill_trinket_info()
	var progress := player.equipment.set_progress()
	var notes: PackedStringArray = []
	if progress["count"] >= 2:
		notes.append("%s set  %d / %d" % [progress["tier"], progress["count"], ItemDB.SET_SLOTS.size()])
	var attuned := player.equipment.attunement()
	if not attuned.is_empty():
		notes.append(attuned["name"])
	_set_label.text = "   ·   ".join(notes)
	_set_label.visible = not notes.is_empty()
	_pick_toggle.text = "Done" if _picking else "Select"
	_refresh_details()


## A count that fits a slot: 128, 4521, 12k, 3.4m.
static func _short_count(number: int) -> String:
	if number >= 1000000:
		return "%.1fm" % (number / 1000000.0)
	if number >= 10000:
		@warning_ignore("integer_division")
		return "%dk" % (number / 1000)
	return str(number)


## Takes a satchel stack out into the bag: a full stack, all that fits with
## Shift, or one.
func _withdraw(item: Item, amount: int) -> void:
	var moved := player.inventory.withdraw(item.id, item.rarity, amount)
	_message.add_theme_color_override("font_color", UITheme.GOOD if moved > 0 else UITheme.BAD)
	_message.text = "Took out %d %s." % [moved, item.display_name()] if moved > 0 else "Your bag is full."


static func _thousands(number: int) -> String:
	var text := str(absi(number))
	var out := ""
	while text.length() > 3:
		out = "," + text.right(3) + out
		text = text.left(text.length() - 3)
	return ("-" if number < 0 else "") + text + out


func _toggle_lock() -> void:
	if _selected == null:
		return
	_selected.locked = not _selected.locked
	_marked.erase(_selected)
	SaveGame.request_save()
	refresh()


func _refresh_details() -> void:
	var shown := _hovered if _hovered else _selected
	_detail_frame.visible = shown != null
	_numbers.visible = shown != null
	for child in _detail_badges.get_children() + _numbers.get_children():
		child.queue_free()
	if shown == null:
		_detail_name.text = "Nothing chosen"
		_detail_name.add_theme_color_override("font_color", UITheme.DIM)
		_detail_kind.text = ""
		_details.text = "[color=#%s]Click an item to see what it does and what you can do with it.\n\nRight-click equips or uses it at once.[/color]" % UITheme.DIM.to_html(false)
	else:
		_detail_icon.texture = shown.icon()
		_detail_icon.modulate = shown.icon_tint()
		_detail_frame.add_theme_stylebox_override("panel", _frame_style(shown, false))
		_detail_name.text = shown.display_name()
		_detail_name.add_theme_color_override("font_color", shown.color())
		_detail_kind.text = ItemText.headline(shown)
		# Worn or in hand is said in words, not left to the frame's colour.
		var slot := _equipped_slot(shown)
		if slot != "":
			_detail_badges.add_child(UITheme.badge("In hand" if slot == player.equipment.active_slot else "Equipped", "gold"))
		if shown.locked:
			_detail_badges.add_child(UITheme.badge("Locked", "info"))
		if shown.is_equipment() and player.leveling.level < shown.level:
			_detail_badges.add_child(UITheme.badge("Needs level %d" % shown.level, "bad"))
		var cells := ItemText.numbers(shown, player)
		for index in cells.size():
			_numbers.add_child(_number_cell(cells[index], index > 0))
		_details.text = ItemText.describe(shown, player, true)

	var item := _selected
	var worn: bool = item != null and _equipped_slot(item) != ""
	var in_bag: bool = item != null and item in player.inventory.items
	var usable: bool = item != null and (item.is_equipment() or item.is_consumable() or item.is_placeable() or item.is_tool() or item.is_backpack() or item.is_belt() or item.is_relic())
	_primary.disabled = not usable
	_primary.text = "Put in relic bag" if item and item.is_relic() else "Place" if item and item.is_placeable() else "Use" if item and item.is_consumable() else "Unequip" if worn else "Equip"
	_primary.tooltip_text = "" if usable else ("Choose an item first." if item == null else "This is a material: it is used in crafting, not worn or eaten.")
	var keeper: bool = item != null and item.locked
	_discard.disabled = (not in_bag and _marked.is_empty()) or (keeper and _marked.is_empty())
	_discard.text = ("Really? (%d)" % _marked.size() if _confirming else "Discard %d" % _marked.size()) if not _marked.is_empty() else ("Really?" if _confirming else "Discard")
	var precious := _precious(_marked if not _marked.is_empty() else [item])
	if precious and not _confirming:
		_discard.text = "Discard" + (" %d" % _marked.size() if not _marked.is_empty() else "")
	_discard.tooltip_text = "Locked: unlock it first." if keeper else ("Rare or better: hold the button down to throw it away for good." if precious else "Throws the item away for good. Asks twice.")
	_secondary.visible = item != null and (Hotbar.is_food(item.id) or Hotbar.is_supply(item.id) or (item.is_equipment() and item.is_upgradable()))
	if _secondary.visible:
		if item.is_equipment():
			var problem := Crafting.level_up_problem(player, item)
			_secondary.text = "Level up to %d  ·  %d gold" % [item.level + 1, Crafting.level_up_cost(item)]
			if Crafting.level_up_ingots(item) > 0:
				_secondary.text += ", %d %s" % [Crafting.level_up_ingots(item), ItemDB.ITEMS[ItemDB.tier_ingot(item.level)]["name"]]
			_secondary.disabled = problem != "" and not problem.begins_with("Costs") and not problem.begins_with("Needs")
			_secondary.tooltip_text = problem
		else:
			var spot := _hotbar_spot(item)
			var already: bool = player.hotbar.id_in(spot) == item.id
			_secondary.text = ("On hotbar slot %d" if already else "Put on hotbar slot %d") % (spot + 1)
			_secondary.disabled = already
			_secondary.tooltip_text = ""
	var gear: bool = item != null and item.is_equipment()
	_upgrade.disabled = not gear or not item.is_upgradable() or item.upgrade >= ItemDB.MAX_UPGRADE
	_upgrade.tooltip_text = "" if not _upgrade.disabled else ("Only weapons and armour can be upgraded." if not gear or not item.is_upgradable() else "Already at the highest upgrade.")
	_enchant.disabled = not gear
	_enchant.tooltip_text = "" if gear else "Only gear can be enchanted."
	_infuse.disabled = not Infusions.can_infuse(item)
	_socket.disabled = not gear or item.sockets.is_empty()
	_socket.tooltip_text = "" if not _socket.disabled else ("Only gear has sockets." if not gear else "This piece has no sockets.")
	_salvage.disabled = not in_bag or not gear or keeper
	_salvage.tooltip_text = "Locked: unlock it first." if keeper else ("Breaks the piece down into materials. It is gone for good." if gear and in_bag else "Only gear in the bag can be salvaged.")
	# Rare pieces need the button held; the hint says so rather than a longer
	# label, so the row keeps its width.
	_salvage.text = "Salvage"
	if gear and item.rarity >= HOLD_FROM_RARITY and in_bag and not keeper:
		_salvage.tooltip_text = "Rare or better: hold the button down to break it into materials."
	_lock.disabled = item == null or category(item) != "gear" or item.is_stackable()
	_lock.text = "Unlock" if keeper else "Lock"


## One headline number: its name small above, the value large, and how it
## differs from what is worn beside it.
func _number_cell(cell: Array, divided: bool) -> Control:
	var box := HBoxContainer.new()
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	box.add_theme_constant_override("separation", 0)
	if divided:
		var line := ColorRect.new()
		line.color = UITheme.LINE
		line.custom_minimum_size = Vector2(1, 0)
		box.add_child(line)
	var column := VBoxContainer.new()
	column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	column.add_theme_constant_override("separation", -2)
	box.add_child(column)
	var title := UITheme.label(cell[0], 14, UITheme.DIM)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(title)
	var value := UITheme.strong(cell[1], 22)
	value.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(value)
	var note := UITheme.label(("%s vs worn" % cell[2]) if cell[2] != "" else " ", 14, UITheme.GOOD if cell[3] else UITheme.BAD)
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(note)
	return box


func _select(item: Item) -> void:
	_selected = item
	if item:
		item.fresh = false
	_confirming = false
	_message.text = _costs(item)
	_message.add_theme_color_override("font_color", UITheme.DIM)
	refresh()


## Typing in the search box must not also assign hotbar keys.
func _typing() -> bool:
	return get_viewport().gui_get_focus_owner() is LineEdit


func _hover(item: Item) -> void:
	_hovered = item
	# Looking at it is enough: it is no longer new.
	if item and item.fresh:
		item.fresh = false
		_seen_one.call_deferred()
	_refresh_details()


## What upgrading and enchanting the item would cost, as one line.
func _costs(item: Item) -> String:
	if item == null or not item.is_equipment():
		return ""
	var parts: PackedStringArray = []
	if item.is_upgradable() and item.upgrade < ItemDB.MAX_UPGRADE:
		var cost := Crafting.upgrade_cost(item)
		parts.append("Upgrade: %d %s, %d gold" % [cost["ingots"], ItemDB.ITEMS[cost["ingot"]]["name"], cost["gold"]])
		var tier_comparison := Crafting.next_tier_comparison(item)
		if tier_comparison != "":
			parts.append(tier_comparison)
	var enchant := Crafting.enchant_cost(item)
	parts.append("Enchant: %d dust, %d essence" % [enchant["dust"], enchant["essence"]])
	return "\n".join(parts)


## Equips, unequips, or uses the selected item.
func _use_selected() -> void:
	if _selected == null:
		return
	var result := ""
	if _selected.is_placeable():
		result = player.use_item(_selected)
		if result == "":
			# Step out of the menu so the player can choose the spot.
			PauseMenu.close_menus(self)
			return
	elif _selected.is_consumable():
		result = player.use_item(_selected)
	elif _selected.is_relic():
		result = player.relics.store(_selected)
	elif _selected.is_equipment() or _selected.is_tool() or _selected.is_backpack() or _selected.is_belt():
		var slot := _equipped_slot(_selected)
		result = player.equipment.unequip(slot) if slot != "" else player.equipment.equip(_selected)
	_report(result)


## Runs a crafting action (upgrade, enchant, salvage) on the selected item.
func _act(action: Callable, work: String = "") -> void:
	if _selected:
		var result: String = action.call(player, _selected)
		_report(result)
		if result == "" and work != "":
			_forged(work)


## The forge answers good work on a piece: a flash, a ring of sparks over
## its picture and the ring of the hammer (a chime for enchanting).
func _forged(work: String) -> void:
	var tint := Color(1.0, 0.7, 0.3)
	match work:
		"enchant":
			tint = Color(0.75, 0.55, 1.0)
		"infuse":
			tint = Color(0.45, 0.95, 0.7)
		"gem":
			tint = _selected.color() if _selected else Color(0.5, 0.8, 1.0)
	UiSparks.forge(_detail_frame, tint)
	Audio.play_note("mine", 1.35, -6.0)
	if work in ["enchant", "gem"]:
		Audio.play_note("level_up", 1.25, -10.0)


func _report(result: String) -> void:
	refresh()
	if result != "":
		_message.text = result
		_message.add_theme_color_override("font_color", UITheme.BAD)
	else:
		_message.text = _costs(_selected)
		_message.add_theme_color_override("font_color", UITheme.DIM)


func _open_boss_rewards() -> void:
	var popup := PopupPanel.new()
	popup.add_theme_stylebox_override("panel", UITheme.get_theme().get_stylebox("panel", "PanelContainer"))
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	popup.add_child(box)
	box.add_child(UITheme.heading("First-clear weapons", 20))
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(480, 240)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(list)
	var message := UITheme.label("Choose one weapon from each boss.", 14, UITheme.DIM)
	for boss_id: String in player.boss_rewards.pending:
		var choices: Array = player.boss_rewards.pending[boss_id]
		list.add_child(UITheme.heading(BossDB.BOSSES[boss_id]["name"], 17))
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 6)
		list.add_child(row)
		for index in mini(choices.size(), BossRewards.WEAPONS.size()):
			var option := Item.from_dict(choices[index])
			if option == null:
				continue
			var label: String = ["Melee", "Ranged", "Magic"][index]
			var button := UITheme.button(label + "\n" + option.display_name(), func() -> void:
				if player.boss_rewards.claim_weapon(player.inventory, boss_id, index):
					popup.hide()
					refresh()
				else:
					message.text = "Make room in your bag to claim this weapon."
			, 150.0)
			button.custom_minimum_size.y = 58
			button.icon = option.icon()
			button.tooltip_text = "%s · Level %d" % [option.display_name(), option.level]
			row.add_child(button)
	box.add_child(message)
	box.add_child(UITheme.button("Close", popup.hide, 0.0))
	add_child(popup)
	popup.popup_hide.connect(popup.queue_free)
	popup.popup_centered()


## Materials in the bag that can be worked into the chosen piece.
func _open_infusions() -> void:
	var item := _selected
	if not Infusions.can_infuse(item):
		return
	var popup := PopupPanel.new()
	popup.add_theme_stylebox_override("panel", UITheme.get_theme().get_stylebox("panel", "PanelContainer"))
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 6)
	popup.add_child(box)
	box.add_child(UITheme.heading("Infuse %s" % item.display_name(), 18))
	var price := Infusions.cost(item)
	var room := Infusions.room(item)
	box.add_child(UITheme.label("%d of %d infusions used. The next takes %d of a material and %d gold." % [item.infusions.size(), room, price["count"], price["gold"]], 14, UITheme.DIM))
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(420, 300)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(scroll)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 4)
	scroll.add_child(list)
	var seen := {}
	for ingredient in player.inventory.items:
		if ingredient == null or seen.has(ingredient.id) or not Infusions.MATERIALS.has(ingredient.id):
			continue
		seen[ingredient.id] = true
		var have := player.inventory.count_of(ingredient.id)
		var button := UITheme.button("%s (%d)  ->  %s: %s" % [ingredient.display_name(), have, Infusions.MATERIALS[ingredient.id]["name"], Infusions.describe(ingredient.id, item.level)], func() -> void:
			var result := Infusions.infuse(player, item, ingredient.id)
			_report(result)
			if result == "":
				_forged("infuse")
			popup.hide()
		, 400.0)
		button.icon = ingredient.icon()
		button.add_theme_color_override("icon_normal_color", ingredient.tint())
		button.disabled = Infusions.problem(player, item, ingredient.id) != ""
		button.tooltip_text = Infusions.problem(player, item, ingredient.id)
		list.add_child(button)
	if seen.is_empty():
		list.add_child(UITheme.label("No parts to infuse. Hunt animals and monsters: hides, horns,\nfeathers, silk, cores and more all work.", 14, UITheme.DIM))
	box.add_child(UITheme.button("Close", popup.hide, 420.0))
	add_child(popup)
	popup.popup_centered()
	popup.popup_hide.connect(popup.queue_free)


func _open_gems() -> void:
	var item := _selected
	if item == null:
		return
	var popup := PopupPanel.new()
	popup.add_theme_stylebox_override("panel", UITheme.get_theme().get_stylebox("panel", "PanelContainer"))
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 6)
	popup.add_child(box)
	box.add_child(UITheme.heading("Gems for %s" % item.display_name(), 18))
	var free := item.sockets.count("")
	box.add_child(UITheme.label("%d of %d sockets empty" % [free, item.sockets.size()], 14, UITheme.DIM))
	var seen := {}
	for gem in player.inventory.items:
		if gem == null or not gem.definition().has("gem") or seen.has(gem.id):
			continue
		seen[gem.id] = true
		var button := UITheme.button("%s  ->  %s" % [gem.display_name(), ItemDB.describe_modifier(Gems.modifier(gem.id, item.slot()))], func() -> void:
			var result := Gems.insert(player, item, gem)
			_report(result)
			if result == "":
				_forged("gem")
			popup.hide()
		, 360.0)
		button.icon = gem.icon()
		button.add_theme_color_override("icon_normal_color", gem.tint())
		button.disabled = free == 0
		box.add_child(button)
	if seen.is_empty():
		box.add_child(UITheme.label("You have no gems. Mine ore or beat strong foes.", 14, UITheme.DIM))
	box.add_child(UITheme.button("Remove all gems  (%d gold)" % (Gems.REMOVE_COST_PER_LEVEL * item.level), func() -> void:
		_report(Gems.remove_all(player, item))
		popup.hide()
	, 360.0))
	box.add_child(UITheme.button("Close", popup.hide, 360.0))
	add_child(popup)
	popup.popup_centered()
	popup.popup_hide.connect(popup.queue_free)


## Whether any of these is rare or better (and so must be held to lose).
func _precious(items: Array) -> bool:
	for item: Variant in items:
		if item is Item and item.rarity >= HOLD_FROM_RARITY:
			return true
	return false


func _discard_selected() -> void:
	# Throwing plain things away asks twice; precious ones were held down.
	var held := _precious(_marked if not _marked.is_empty() else [_selected])
	if not _confirming and not held:
		_confirming = true
		refresh()
		return
	_confirming = false
	if not _marked.is_empty():
		var count := _marked.size()
		for item in _marked.duplicate():
			if item in player.inventory.items:
				player.inventory.remove(item)
		_marked.clear()
		# The job the marks were for is done: clicks select again.
		_picking = false
		_report("")
		_message.text = "Threw away %d item%s." % [count, "" if count == 1 else "s"]
		return
	if _selected and _selected in player.inventory.items and not _selected.locked:
		var item := _selected
		_selected = null
		player.inventory.remove(item)


## Marking mode: clicks mark items instead of selecting them.
func _toggle_picking() -> void:
	_picking = not _picking
	_confirming = false
	if not _picking:
		_marked.clear()
	refresh()


## Marks every common piece of gear in the bag (the usual junk).
func _mark_common() -> void:
	_picking = true
	_confirming = false
	for item in player.inventory.items:
		if item.is_equipment() and item.rarity == 0 and not item.is_unique() and item.set_id == "" and not item.locked and not item in _marked:
			_marked.append(item)
	refresh()


## Which hotbar slot a usable item goes in: food in 9, potions and other
## usable things in 7 or 8 (whichever is free, or already holds it).
func _hotbar_spot(item: Item) -> int:
	if Hotbar.is_food(item.id):
		return Hotbar.FOOD_SLOT
	for spot: int in [7, 8]:
		if player.hotbar.id_in(spot) == item.id:
			return spot
	for spot: int in [7, 8]:
		if player.hotbar.id_in(spot) == "":
			return spot
	return 7


## The second button: puts a potion or food on the hotbar, or raises a
## weapon or piece of armour a level for gold.
func _secondary_action() -> void:
	var item := _selected
	if item == null:
		return
	if item.is_equipment():
		var result := Crafting.level_up(player, item)
		_report(result)
		if result == "":
			_message.text = "%s is now level %d." % [item.display_name(), item.level]
			_message.add_theme_color_override("font_color", UITheme.GOOD)
		return
	var spot := _hotbar_spot(item)
	var problem := player.hotbar.assign(spot, item)
	_report(problem)
	if problem == "":
		_message.text = "%s is on hotbar slot %d." % [item.display_name(), spot + 1]
		_message.add_theme_color_override("font_color", UITheme.GOOD)


func _bag_item(index: int) -> Item:
	return _shown[index] if index < _shown.size() else null


func _equipped_slot(item: Item) -> String:
	return player.equipment.slot_of(item)


## Connects a slot button to whatever item it currently shows.
## `empty_text` names the slot in the tooltip when nothing is in it.
## The Trinkets view: ten slots, and how each worn charm is growing.
func _build_trinket_view() -> Control:
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 6)
	box.custom_minimum_size = Vector2(DOLL_SIZE.x, DOLL_SIZE.y)
	box.add_child(UITheme.heading("Trinkets", 18))
	var grid := GridContainer.new()
	grid.columns = 5
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 4)
	box.add_child(grid)
	for slot: String in TRINKET_SLOTS:
		var cell := VBoxContainer.new()
		cell.add_theme_constant_override("separation", 0)
		var button := _item_button(DOLL_SLOT)
		var slot_name := str(TRINKETS.SLOT_NAMES.get(slot, Equipment.BELT_NAMES.get(slot, ItemDB.SLOT_NAMES.get(slot, slot))))
		_wire(button, func() -> Item: return player.equipment.get_item(slot), slot_name)
		cell.add_child(button)
		# A thin bar along the slot's foot: how near the trinket is to its next level.
		var bar := Control.new()
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		bar.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		bar.draw.connect(func() -> void:
			var worn: Item = player.equipment.get_item(slot) if player else null
			if worn == null or not TRINKETS.is_trinket(worn.id):
				return
			var need := TRINKETS.goal(worn.id, worn.trinket_level)
			var share := 1.0 if need <= 0 else clampf(worn.trinket_progress / need, 0.0, 1.0)
			var r := Rect2(Vector2(4, bar.size.y - 6), Vector2(bar.size.x - 8, 3))
			bar.draw_rect(r, Color(0, 0, 0, 0.7))
			bar.draw_rect(Rect2(r.position, Vector2(roundf(r.size.x * share), r.size.y)), UITheme.GOLD if need > 0 else UITheme.GOOD))
		button.add_child(bar)
		_trinket_bars.append(bar)
		var label := UITheme.label(slot_name.replace(" charm", ""), 12, Color("a89a80"))
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		label.custom_minimum_size.x = DOLL_SLOT + 6.0
		cell.add_child(label)
		grid.add_child(cell)
		_slot_buttons[slot] = button
	box.add_child(UITheme.rule(DOLL_SIZE.x))
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.add_child(scroll)
	_trinket_info = VBoxContainer.new()
	_trinket_info.add_theme_constant_override("separation", 6)
	_trinket_info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_trinket_info)
	return box


## The bag opens on whichever side (gear or trinkets) was showing last.
static var _trinkets_last := false
var _trinket_bars: Array[Control] = []


func _show_trinkets(on: bool) -> void:
	_trinkets_last = on
	_trinket_view.visible = on
	for bar in _trinket_bars:
		bar.queue_redraw()
	_doll.visible = not on
	_trinket_switch.text = "Back to the character" if on else "Trinkets"
	refresh()


## Each worn charm: its level, what it is doing to grow, and its power;
## an Orb of Awakening, if carried, raises it at once.
func _fill_trinket_info() -> void:
	for child in _trinket_info.get_children():
		child.queue_free()
	var orbs := player.inventory.count_of(TRINKETS.ORB)
	var any := false
	for slot: String in TRINKETS.SLOTS:
		var item: Item = player.equipment.get_item(slot)
		if item == null or not TRINKETS.is_trinket(item.id):
			continue
		any = true
		var data: Dictionary = TRINKETS.TRINKETS[item.id]
		var row := VBoxContainer.new()
		row.add_theme_constant_override("separation", 1)
		_trinket_info.add_child(row)
		var pips := "●".repeat(item.trinket_level) + "○".repeat(TRINKETS.MAX_LEVEL - item.trinket_level)
		row.add_child(UITheme.strong("%s   %s" % [data["name"], pips], 14, UITheme.GOLD))
		var need := TRINKETS.goal(item.id, item.trinket_level)
		if need > 0:
			var bar := ProgressBar.new()
			bar.show_percentage = false
			bar.custom_minimum_size = Vector2(DOLL_SIZE.x - 20.0, 8)
			bar.max_value = need
			bar.value = item.trinket_progress
			row.add_child(bar)
			row.add_child(UITheme.label("%s  %d / %d" % [TRINKETS.ACTIVITIES[data["activity"]], int(item.trinket_progress), need], 12, UITheme.DIM))
			if orbs > 0:
				row.add_child(UITheme.button("Awaken with an Orb (%d)" % orbs, func() -> void:
					_report(player.trinkets.awaken(item))
					refresh()
				, DOLL_SIZE.x - 20.0))
		else:
			row.add_child(UITheme.paragraph("%s: %s" % [data["power_name"], data["power_text"]], DOLL_SIZE.x - 20.0, 12, UITheme.GOOD))
	if not any:
		_trinket_info.add_child(UITheme.paragraph("No charms worn. Trinkets come from chests and great monsters; each grows by doing what it is about (slaying, walking, swimming, crafting...), never by gold.", DOLL_SIZE.x - 20.0, 13, UITheme.DIM))


func _wire(button: Button, item_of: Callable, empty_text: String = "") -> void:
	button.pressed.connect(func() -> void:
		var item: Item = item_of.call()
		if _filter == "satchel" and item != null and not item in player.inventory.items and empty_text == "":
			_withdraw(item, item.count if Input.is_key_pressed(KEY_SHIFT) else ItemDB.MAX_STACK)
			return
		if _picking and item != null and item in player.inventory.items and not item.locked:
			if item in _marked:
				_marked.erase(item)
			else:
				_marked.append(item)
			_confirming = false
			refresh()
			return
		# Ctrl-click: split a stack in half.
		if item != null and Input.is_key_pressed(KEY_CTRL) and item in player.inventory.items:
			@warning_ignore("integer_division")
			var problem := player.inventory.split(item, item.count / 2)
			_report(problem)
			if problem == "":
				_message.add_theme_color_override("font_color", UITheme.GOOD)
				_message.text = "Split the stack of %s." % item.display_name()
			return
		_select(item)
		# Shift-click: the item's main action at once (equip, use, place).
		if item != null and Input.is_key_pressed(KEY_SHIFT):
			_use_selected()
	)
	button.mouse_entered.connect(func() -> void:
		var item: Item = item_of.call()
		_hover(item)
		if item:
			_tip.show_item(item, player)
			Audio.play("ui_hover", -18.0, 0.03)
		elif empty_text != "":
			_tip.show_text(empty_text, "Empty.")
	)
	button.mouse_exited.connect(func() -> void:
		_hover(null)
		_tip.hide_tip()
	)
	button.gui_input.connect(func(event: InputEvent) -> void:
		var click := event as InputEventMouseButton
		# Middle-click: lock or unlock it (locked things cannot be sold or thrown away).
		if click and click.pressed and click.button_index == MOUSE_BUTTON_MIDDLE and item_of.call() and item_of.call() in player.inventory.items:
			var piece: Item = item_of.call()
			piece.locked = not piece.locked
			_report("")
			_message.add_theme_color_override("font_color", UITheme.GOOD)
			_message.text = ("Locked " if piece.locked else "Unlocked ") + piece.display_name() + "."
			refresh()
			return
		if click and click.pressed and click.button_index == MOUSE_BUTTON_RIGHT and item_of.call():
			# Ctrl and right-click: take one off the stack.
			if Input.is_key_pressed(KEY_CTRL) and item_of.call() in player.inventory.items:
				_report(player.inventory.split(item_of.call(), 1))
				return
			if _filter == "satchel" and empty_text == "" and not item_of.call() in player.inventory.items:
				_withdraw(item_of.call(), 1)
				return
			_select(item_of.call())
			_use_selected()
	)


func _item_button(side: float) -> Button:
	var button := Button.new()
	button.custom_minimum_size = Vector2(side, side)
	button.expand_icon = side < 40.0
	button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	button.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	return button


func _tint_icon(button: Button, tint: Color) -> void:
	for state: String in ["icon_normal_color", "icon_hover_color", "icon_pressed_color", "icon_hover_pressed_color", "icon_disabled_color"]:
		button.add_theme_color_override(state, tint)


## A slot frame in the item's rarity colour; the selected item's is bright.
func _frame_style(item: Item, selected: bool) -> StyleBoxTexture:
	return ItemGrid.frame_style(item, selected)


func _style_button(button: Button, item: Item) -> void:
	ItemGrid.style_slot(button, item, item != null and item == _selected, "pack" if button.get_parent() == _grid else "")


## Hotbar keys put the hovered (or selected) item in that slot; the
## quick-use key makes it the quick item.
func _input(event: InputEvent) -> void:
	if not is_visible_in_tree() or _typing():
		return
	var item := _hovered if _hovered else _selected
	if item == null:
		return
	if event.is_action_pressed("mark_junk") and item in player.inventory.items:
		if item.locked:
			_message.add_theme_color_override("font_color", UITheme.BAD)
			_message.text = "%s is locked. Unlock it first." % item.display_name()
		else:
			item.junk = not item.junk
			_message.add_theme_color_override("font_color", UITheme.DIM)
			_message.text = "%s is %s." % [item.display_name(), "marked as junk: sell it with \"Sell junk\" at any merchant" if item.junk else "no longer junk"]
			SaveGame.request_save()
			refresh()
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("lock_item") and item in player.inventory.items:
		item.locked = not item.locked
		if item.locked:
			item.junk = false
		_marked.erase(item)
		_message.add_theme_color_override("font_color", UITheme.GOOD)
		_message.text = "%s is %s." % [item.display_name(), "locked: it will not be sold, salvaged or thrown away in bulk" if item.locked else "unlocked"]
		SaveGame.request_save()
		refresh()
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("quick_use"):
		var refused := player.hotbar.set_quick(item)
		_message.add_theme_color_override("font_color", UITheme.GOOD if refused == "" else UITheme.BAD)
		_message.text = "%s is now your quick-use item." % item.display_name() if refused == "" else refused
		get_viewport().set_input_as_handled()
		return
	for index in Hotbar.SIZE:
		if event.is_action_pressed("hotbar_%d" % (index + 1)):
			var problem := player.hotbar.assign(index, item)
			_tip.hide_tip()
			refresh()
			_message.add_theme_color_override("font_color", UITheme.GOOD if problem == "" else UITheme.BAD)
			_message.text = "%s is on hotbar slot %d." % [item.display_name(), index + 1] if problem == "" else problem
			get_viewport().set_input_as_handled()
			return


## Something stopped being new: redraw the marks (and the menu's count).
func _seen_one() -> void:
	for index in _bag_fresh.size():
		var item := _bag_item(index)
		_bag_fresh[index].visible = item != null and item.fresh
	SaveGame.request_save()
	player.inventory.changed.emit()


## Wears saved set `index`, or with `keep` saves what is worn into it.
func _use_set(index: int, keep: bool) -> void:
	if keep:
		player.loadouts.save_set(index)
		_message.text = "%s saved. %s wears the next set." % [player.loadouts.name_of(index), GameSettings.describe("loadout_next").split(" / ")[0]]
		_message.add_theme_color_override("font_color", UITheme.GOOD)
	else:
		var problem := player.loadouts.wear_set(index)
		_message.text = problem
		_message.add_theme_color_override("font_color", UITheme.BAD)
	refresh()


## Quick equip: the best armour in the bag goes on, and says what changed.
func _equip_best_armour() -> void:
	var put_on := player.equipment.equip_best_armour()
	if put_on.is_empty():
		_message.text = "You already wear the best armour you carry."
		_message.add_theme_color_override("font_color", UITheme.DIM)
	else:
		var names: Array[String] = []
		for item: Item in put_on:
			names.append(item.display_name())
		_message.text = "Put on " + ", ".join(names) + "."
		_message.add_theme_color_override("font_color", UITheme.GOOD)
	refresh()


func _rename_loadout() -> void:
	var loadouts := player.loadouts
	var popup := PopupPanel.new()
	popup.add_theme_stylebox_override("panel", UITheme.get_theme().get_stylebox("panel", "PanelContainer"))
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	popup.add_child(box)
	box.add_child(UITheme.heading("Rename loadout", 18))
	var slots := OptionButton.new()
	for index in Loadouts.SLOTS:
		if not loadouts.is_empty(index):
			var default_name := "Set %d" % (index + 1)
			var name_text := loadouts.name_of(index)
			slots.add_item(default_name if name_text == default_name else "%s · %s" % [default_name, name_text], index)
	if slots.item_count == 0:
		popup.free()
		return
	slots.select(maxi(slots.get_item_index(loadouts.current), 0))
	box.add_child(slots)
	var field := LineEdit.new()
	field.max_length = Loadouts.NAME_LIMIT
	field.placeholder_text = "Leave blank for the default name"
	field.custom_minimum_size.x = 280.0
	box.add_child(field)
	var read_slot := func() -> void:
		field.text = str(loadouts.sets[slots.get_selected_id()].get("name", ""))
		field.select_all()
	slots.item_selected.connect(func(_index: int) -> void: read_slot.call())
	read_slot.call()
	var save_name := func() -> void:
		loadouts.rename_set(slots.get_selected_id(), field.text)
		_refresh_sets()
		popup.hide()
	field.text_submitted.connect(func(_words: String) -> void: save_name.call())
	var buttons := HBoxContainer.new()
	buttons.add_child(UITheme.primary_button("Save name", save_name, 135.0))
	buttons.add_child(UITheme.button("Cancel", popup.hide, 135.0))
	box.add_child(buttons)
	add_child(popup)
	popup.popup_hide.connect(popup.queue_free)
	popup.popup_centered()
	field.grab_focus()


## A small grey tag in the corner of a slot holding junk: a crossed box.
class JunkTag:
	extends Control

	func _ready() -> void:
		size = Vector2(12, 12)
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		tooltip_text = "Junk"

	func _draw() -> void:
		draw_rect(Rect2(0, 0, 12, 12), Color("1a1820"))
		draw_rect(Rect2(1, 1, 10, 10), Color("6e6a78"))
		for k in 6:
			draw_rect(Rect2(3 + k, 3 + k, 1, 1), Color("e8e2ea"))
			draw_rect(Rect2(8 - k, 3 + k, 1, 1), Color("e8e2ea"))

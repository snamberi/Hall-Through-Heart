class_name WaystoneMenu
extends GameMenu
## Travelling between waking waystones.

var _list: VBoxContainer
var _message: Label


func _build() -> void:
	var title := UITheme.heading("WAYSTONES", 30)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(title)
	var note := UITheme.label("Step through to any stone you have woken. The farther, the dearer.", 14, UITheme.DIM)
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(note)
	var panel := UITheme.inset_panel()
	panel.custom_minimum_size = Vector2(640, 420)
	content.add_child(panel)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	panel.add_child(scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 8)
	scroll.add_child(_list)
	_message = UITheme.label("", 14, UITheme.BAD)
	_message.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(_message)


func refresh() -> void:
	var stones: Waystones = player.get_parent().get_node("Waystones")
	for child in _list.get_children():
		child.queue_free()
	var here := (player.get_parent().get_node("World") as World).world_to_cell(player.global_position)
	var nearest_first := func(a: String, b: String) -> bool:
		return Vector2(stones.cell_of(a) - here).length() < Vector2(stones.cell_of(b) - here).length()
	# Starred stones first, then the ones you used last, then your own
	# waygates, then the rest; nearest first within each.
	var starred: Array = []
	var lately: Array = []
	var gates: Array = []
	var rest: Array = []
	for key: String in stones.known:
		if stones.favourites.has(key):
			starred.append(key)
		elif stones.recent.has(key) and key != stones.current:
			lately.append(key)
		elif stones.is_waygate(key):
			gates.append(key)
		else:
			rest.append(key)
	starred.sort_custom(nearest_first)
	# The ones used last, most recent first.
	lately.sort_custom(func(a: String, b: String) -> bool: return stones.recent.find(a) < stones.recent.find(b))
	gates.sort_custom(nearest_first)
	rest.sort_custom(nearest_first)
	_heartdeep_row(stones)
	_group("Favourites", starred, stones, here)
	_group("Recent", lately, stones, here)
	_group("Your waygates" if not starred.is_empty() or not lately.is_empty() else "", gates, stones, here)
	_group("All stones" if not starred.is_empty() or not lately.is_empty() or not gates.is_empty() else "", rest, stones, here)
	if starred.is_empty():
		var hint := UITheme.label("Star a stone to keep it at the top.", 13, UITheme.DIM)
		hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_list.add_child(hint)
		_list.move_child(hint, 0)


## A heading (none for "") and a row for each stone under it.
func _group(heading: String, keys: Array, stones: Waystones, here: Vector2i) -> void:
	if keys.is_empty():
		return
	if heading != "":
		_list.add_child(UITheme.label(heading.to_upper(), 13, UITheme.GOLD))
	for key: String in keys:
		_row(key, stones, here)


func _row(key: String, stones: Waystones, here: Vector2i) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	var star := UITheme.button("★" if stones.favourites.has(key) else "☆", func() -> void:
		stones.toggle_favourite(key)
		refresh()
	, 40.0)
	star.custom_minimum_size = Vector2(40, 34)
	star.tooltip_text = "Take the star away" if stones.favourites.has(key) else "Star it: starred stones stay at the top"
	if stones.favourites.has(key):
		star.add_theme_color_override("font_color", UITheme.GOLD)
	row.add_child(star)
	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.add_child(UITheme.heading(stones.known[key]["name"], 17))
	var distance := roundi(Vector2(stones.cell_of(key) - here).length())
	info.add_child(UITheme.label("You are here" if key == stones.current else "%d tiles away%s" % [distance, "  ·  your waygate" if stones.is_waygate(key) else ""], 13, UITheme.GOLD if stones.is_waygate(key) else UITheme.DIM))
	row.add_child(info)
	var cost := stones.fee(key)
	var button := UITheme.button("Travel  (free)" if cost == 0 else "Travel  (%d gold)" % cost, func() -> void:
		var problem := stones.travel(key)
		if problem == "":
			player.get_parent().get_node("Menus").close()
		else:
			_message.text = problem
	, 170.0)
	button.disabled = key == stones.current
	row.add_child(button)
	_list.add_child(row)


## At the Sanctuary's stone, once it opens at level 1125: the way down into
## the Heartdeep (it has no shaft of its own in the world).
func _heartdeep_row(stones: Waystones) -> void:
	if stones.current != "sanctuary" or not Unlocks.is_open(player, "heartdeep"):
		return
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.add_child(UITheme.heading("The Heartdeep", 17))
	info.add_child(UITheme.label("The endless descent below the Sanctuary", 13, UITheme.DIM))
	row.add_child(info)
	row.add_child(UITheme.button("Go down", func() -> void:
		Events.screen_requested.emit("heartdeep")
	, 170.0))
	_list.add_child(row)
	_list.add_child(UITheme.rule())

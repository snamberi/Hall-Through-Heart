class_name SettingsPanel
extends VBoxContainer
## Every setting, in tabs: Audio, Display (with interface and text size,
## previewed before it applies), Interface (the HUD's layout), Comfort
## (shake, damage numbers, contrast, flashes) and Controls (rebinding in
## groups, with a reset per action and a warning where keys are shared).
## Everything can be reached and changed with the keyboard. A search box
## over the tabs (Ctrl+F) hides the rows that do not match and greys the
## tabs with nothing found. Used on the title screen and in the pause menu.

signal closed

const TABS: Array[String] = ["Audio", "Display", "Graphics", "Interface", "Comfort", "Controls"]
## (Shorter than it was by the search row, so the window stays the same height.)
const FRAME := Vector2(760.0, 400.0)
## Controls, grouped: [heading, actions].
const GROUPS := [
	["Movement", ["move_up", "move_down", "move_left", "move_right", "dodge", "sprint", "mount"]],
	["Combat", ["attack", "parry", "ability_1", "ability_2", "ability_3", "ability_4", "ability_swap", "ability_swap_back", "ability_preview", "lock_on", "relic_ability", "quick_use", "loadout_next", "release_aura", "shadow_swap", "raise_shadow"]],
	["World", ["interact", "build_mode", "recall_home"]],
	["Interface", ["photo_mode", "mark_junk", "lock_item"]],
	["Hotbar", ["hotbar_1", "hotbar_2", "hotbar_3", "hotbar_4", "hotbar_5", "hotbar_6", "hotbar_7", "hotbar_8", "hotbar_9", "hotbar_10"]],
	["Menus", ["toggle_menu", "open_inventory", "open_crafting", "open_quests", "open_map", "open_handbook", "open_system", "open_chat", "ping"]],
]
## Pairs that share a key on purpose (one works in a menu, one in the world).
const SHARED_OK := [["attack", "interact"]]
## Other words a player might search for a setting by.
const KEYWORDS := {
	"master_volume": "sound audio loud quiet mute",
	"music_volume": "sound audio song mute",
	"sfx_volume": "sound audio effects mute",
	"fullscreen": "window borderless resolution",
	"vsync": "tearing frame rate",
	"ui_scale": "hud zoom scale bigger smaller",
	"text_scale": "font letters bigger smaller read",
	"fps_limit": "frame rate framerate performance",
	"world_detail": "quality performance",
	"view_distance": "draw distance performance",
	"particles": "effects performance",
	"shaders": "quality performance",
	"lighting": "light shadows quality",
	"bloom": "glow",
	"screen_shake": "camera motion",
	"shake_strength": "camera motion",
	"high_contrast": "accessibility readability",
	"reduce_flashes": "accessibility epilepsy photosensitive",
	"cinematics": "cutscene camera slow motion letterbox intro skip",
	"colorblind": "color colour blind accessibility",
	"touch_controls": "mobile phone tablet",
	"dev_mode": "cheat console commands debug test panel performance fps balance spawn",
	"show_minimap": "map",
	"hud_layout": "hud abilities",
	"combat_text": "damage numbers floating text",
	"ability_set_order": "tab switch swap ability abilities set sets weapon universal class order cycle hide",
	"ability_skip_empty": "tab switch swap ability abilities set sets weapon universal class empty skip",
}

var _pages: Dictionary[String, Control] = {}
var _tab_buttons: Dictionary[String, Button] = {}
var _binding_buttons: Dictionary[String, Button] = {}
var _conflict_labels: Dictionary[String, Label] = {}
var _listen_banner: Label
## The action waiting for a key, or "".
var _listening := ""
var _current := "Audio"
## What to bring up to date when a setting changes elsewhere. Run from one
## method bound to this panel, so the connection goes when the panel does
## (a lambda connected straight to GameSettings outlived the title screen
## and crashed the game on the next change).
var _listeners: Array[Callable] = []
## Off inside a game window, whose plaque already says Settings.
var show_heading := true
## Every row the search can find: {"nodes": the controls to show or hide,
## "text": the words it is found by, "tab", "action": a control's action
## (its current key is searchable too) or "", "heading": a Controls group
## heading that hides with its rows, or null}.
var _entries: Array[Dictionary] = []
## The tab whose rows are being built, for _searchable.
var _building_tab := ""
var _search: LineEdit
var _search_count: Label
## "Nothing matches", over the frame.
var _no_match: Label
var _scrolls: Array[ScrollContainer] = []


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_theme_constant_override("separation", 12)
	if show_heading:
		var title := UITheme.heading("SETTINGS", 30)
		title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		add_child(title)
	var search_row := HBoxContainer.new()
	search_row.alignment = BoxContainer.ALIGNMENT_CENTER
	search_row.add_theme_constant_override("separation", 12)
	add_child(search_row)
	_search = UITheme.search_box("Search settings  (Ctrl+F)", 340.0, _apply_search)
	_search.text_submitted.connect(func(_text: String) -> void:
		# Enter goes to the first thing found.
		UITheme.focus_first(_pages[_current])
	)
	search_row.add_child(_search)
	_search_count = UITheme.label("", 15, UITheme.DIM)
	_search_count.custom_minimum_size.x = 150.0
	search_row.add_child(_search_count)
	var tabs := HBoxContainer.new()
	tabs.alignment = BoxContainer.ALIGNMENT_CENTER
	tabs.add_theme_constant_override("separation", 8)
	add_child(tabs)
	for tab in TABS:
		var button := UITheme.tab(tab, show_tab.bind(tab), 118.0)
		button.toggle_mode = true
		button.custom_minimum_size.y = 38.0
		tabs.add_child(button)
		_tab_buttons[tab] = button
	var frame := UITheme.inset_panel()
	frame.custom_minimum_size = FRAME
	add_child(frame)
	var holder := Control.new()
	frame.add_child(holder)

	_pages["Audio"] = _page(holder, "Audio", func(page: VBoxContainer) -> void:
		_slider(page, "master_volume", "Master volume")
		_slider(page, "music_volume", "Music")
		_slider(page, "sfx_volume", "Sound effects")
		_check(page, "low_stamina_sound", "Play a soft sound when sprint stamina runs low")
	)
	_pages["Display"] = _page(holder, "Display", func(page: VBoxContainer) -> void:
		_check(page, "fullscreen", "Full screen")
		_check(page, "vsync", "Vertical sync (smoother, may limit frame rate)")
		_slider(page, "ui_scale", "Interface size", 0.7, 1.3, true)
		_text_size(page)
	)
	_pages["Graphics"] = _scroll_page(holder, "Graphics", func(page: VBoxContainer) -> void:
		_preset_row(page)
		_choice(page, "world_detail", "World detail", [[0, "Minimal"], [1, "Medium"], [2, "High"], [3, "Maximum"]], 112.0)
		_choice(page, "particles", "Particles", [[0.25, "25%"], [0.5, "50%"], [1.0, "100%"], [1.5, "150%"]], 112.0)
		_choice(page, "shaders", "Shaders", [["off", "Off"], ["basic", "Basic"], ["full", "Full"]], 112.0)
		_choice(page, "lighting", "Lighting", [[0, "Simple"], [1, "Normal"], [2, "Enhanced"], [3, "Maximum"]], 112.0)
		_choice(page, "weather_fx", "Weather effects", [[0, "Minimal"], [1, "Medium"], [2, "Full"]], 112.0)
		_choice(page, "grass_density", "Grass density", [[0.25, "25%"], [0.5, "50%"], [1.0, "100%"], [1.5, "150%"]], 112.0)
		_choice(page, "view_distance", "View distance", [[0, "Short"], [1, "Medium"], [2, "Long"], [3, "Maximum"]], 112.0)
		_choice(page, "fps_limit", "FPS limit", [[30, "30"], [60, "60"], [120, "120"], [144, "144"], [0, "None"]], 86.0)
		_check(page, "bloom", "Bloom (a soft glow round fire and magic; with Full shaders)")
		_check(page, "fog", "Fog and haze")
		_check(page, "screen_shake", "Screen shake")
		_combat_numbers(page)
	)
	_pages["Interface"] = _scroll_page(holder, "Interface", func(page: VBoxContainer) -> void:
		_choice(page, "hud_layout", "Ability slots", [["compact", "By the hotbar"], ["classic", "Column on the left"]])
		_choice(page, "tracker_mode", "Quest tracker", [["full", "Full"], ["compact", "Compact"], ["off", "Off"]])
		_check(page, "tutorial", "Show the guided tutorial in new worlds")
		_replay_tutorial(page)
		_check(page, "show_worn", "Show worn armour on the hotbar")
		_check(page, "show_minimap", "Show the minimap")
		_check(page, "show_own_name", "Show your name over your head")
		_check(page, "show_own_title", "Show your worn title over your head")
		_combat_numbers(page)
		_choice(page, "wing_display", "Wings of flight", [["flight", "While flying"], ["always", "Always"], ["never", "Never"]], 130.0)
		_check(page, "show_other_player_damage", "Show other players' damage numbers")
		_check(page, "quest_arrows", "Arrows at the screen's edge for objectives and cave exits")
		_check(page, "enemy_info", "Show what a monster is when the mouse rests on it")
		_check(page, "inner_voice", "The Still Voice: quiet advice and analysis of monsters")
		_check(page, "remnants", "Fallen monsters leave remnants to devour")
		_check(page, "system_window", "The Pact: its messages")
		_check(page, "dps_meter", "Damage-per-second meter")
		_check(page, "dev_mode", "Dev mode: \"/\" opens the command console, F9 the test panel (spawn, travel, animations, speed, balance)")
		_choice(page, "pickup_radius", "Loot pulled in from", [[0.5, "Close"], [1.0, "Normal"], [1.5, "Far"], [2.0, "Very far"]], 112.0)
		_choice(page, "loot_filter", "Pick gear up by walking over", [[0, "All"], [1, "Uncommon+"], [2, "Rare+"], [3, "Epic+"]], 112.0)
		_check(page, "loot_quality_sound", "Quiet chime for legendary and mythic drops")
		_check(page, "auto_junk", "Mark plain common gear as junk when it is picked up")
		_check(page, "bag_warning", "Warn when the bag has only a few free spaces left")
		_check(page, "fish_hints", "Say when a rare fish you have not caught starts biting")
	)
	_pages["Comfort"] = _scroll_page(holder, "Comfort", func(page: VBoxContainer) -> void:
		_choice(page, "sprint_mode", "Sprint key", [["toggle", "Press to toggle"], ["hold", "Hold to sprint"]])
		_choice(page, "touch_controls", "Touch controls", [["auto", "On phones"], ["on", "Always"], ["off", "Never"]])
		_check(page, "screen_shake", "Screen shake")
		_slider(page, "shake_strength", "Shake strength", 0.0, 1.5)
		_slider(page, "damage_number_size", "Damage number size", 0.7, 1.6)
		_check(page, "high_contrast", "High contrast text (brighter quiet text, outlined letters)")
		_check(page, "reduce_flashes", "Reduce flashes (lightning and other bright bursts)")
		_choice(page, "cinematics", "Cinematic moments", [["full", "Full", "Boss intros, slow-motion killing blows, act cards and first sights"], ["short", "Short", "Quick cards only: no slow time and no camera moves"], ["off", "Off", "Skip them (the finale's ending still plays)"]], 112.0)
		_choice(page, "colorblind", "Attack warning colours", [["off", "Standard"], ["deuteranopia", "Deuteranopia"], ["protanopia", "Protanopia"], ["tritanopia", "Tritanopia"]], 112.0)
		_check(page, "pause_unfocused", "Pause when the game window loses focus")
		_check(page, "auto_eat", "Eat the food in hotbar slot 0 by itself when peckish (never in a fight)")
		_check(page, "keep_gathering", "Keep gathering: hold the button to move on to the next tree, rock or plant in reach")
		_ability_sets(page)
	)
	_pages["Controls"] = _controls_page(holder)
	_no_match = UITheme.label("No setting matches that search.", 17, UITheme.DIM)
	_no_match.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_no_match.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_no_match.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_no_match.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_no_match.visible = false
	holder.add_child(_no_match)

	var bottom := HBoxContainer.new()
	bottom.alignment = BoxContainer.ALIGNMENT_CENTER
	add_child(bottom)
	bottom.add_child(UITheme.primary_button("Done", func() -> void: closed.emit(), 200.0))
	GameSettings.changed.connect(_on_settings_changed)
	_restore_tab()
	visibility_changed.connect(func() -> void:
		if is_visible_in_tree():
			# Each visit starts with every setting showing.
			if _search.text != "":
				_search.text = ""
				_apply_search()
			_restore_tab()
			_tab_buttons[_current].grab_focus.call_deferred()
	)


func _on_settings_changed() -> void:
	_refresh_bindings()
	for listener: Callable in _listeners:
		listener.call()


func _restore_tab() -> void:
	show_tab(GameSettings.settings_tab if GameSettings.settings_tab in TABS else "Audio", false)


func show_tab(tab: String, remember: bool = true) -> void:
	if not _pages.has(tab):
		return
	_listening = ""
	_current = tab
	if remember:
		GameSettings.remember_settings_tab(tab)
	# Keyboard users moving along the tabs keep the focus on the shown one.
	var focused := get_viewport().gui_get_focus_owner() if is_inside_tree() else null
	if focused != null and focused in _tab_buttons.values():
		_tab_buttons[tab].grab_focus.call_deferred()
	for page_id in _pages:
		_pages[page_id].visible = page_id == tab
		_tab_buttons[page_id].set_pressed_no_signal(page_id == tab)
	_refresh_bindings()


func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	if _listening == "":
		if event is InputEventKey and event.pressed and not event.echo:
			# Ctrl+F (Cmd+F on a Mac) goes to the search box.
			if event.keycode == KEY_F and (event.ctrl_pressed or event.meta_pressed):
				_search.grab_focus()
				_search.select_all()
				get_viewport().set_input_as_handled()
				return
			# Esc in a search with words in it clears them first.
			if event.keycode == KEY_ESCAPE and _search.has_focus() and _search.text != "":
				_search.text = ""
				_apply_search()
				get_viewport().set_input_as_handled()
				return
		# Q and E (or Page Up / Down) step through the tabs.
		if event is InputEventKey and event.pressed and not event.echo and not get_viewport().gui_get_focus_owner() is LineEdit:
			var step := 0
			if event.keycode in [KEY_PAGEUP] or (event.keycode == KEY_Q and event.ctrl_pressed):
				step = -1
			elif event.keycode in [KEY_PAGEDOWN] or (event.keycode == KEY_E and event.ctrl_pressed):
				step = 1
			if step != 0:
				# Past the tabs a search left with nothing.
				var index := TABS.find(_current)
				for _i in TABS.size():
					index = posmod(index + step, TABS.size())
					if not _tab_buttons[TABS[index]].disabled:
						break
				show_tab(TABS[index])
				_tab_buttons[_current].grab_focus()
				get_viewport().set_input_as_handled()
		return
	var accepted: bool = event is InputEventKey or (event is InputEventMouseButton and event.button_index <= MOUSE_BUTTON_MIDDLE)
	if not accepted or not event.is_pressed():
		return
	get_viewport().set_input_as_handled()
	if event is InputEventKey and event.keycode == KEY_ESCAPE:
		var cancelled := _listening
		_listening = ""
		_refresh_bindings()
		_binding_buttons[cancelled].grab_focus()
		return
	var action := _listening
	_listening = ""
	GameSettings.rebind(action, event)
	_binding_buttons[action].grab_focus()


## A page that scrolls, for one with more rows than the frame holds.
func _scroll_page(holder: Control, tab: String, fill: Callable) -> Control:
	_building_tab = tab
	var scroll := ScrollContainer.new()
	_scrolls.append(scroll)
	scroll.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	holder.add_child(scroll)
	var page := VBoxContainer.new()
	page.add_theme_constant_override("separation", 10)
	page.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(page)
	fill.call(page)
	return scroll


## The four presets, and which is in use ("Custom" once a value is changed alone).
func _preset_row(page: Control) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	page.add_child(row)
	var label := UITheme.strong("Preset", 17, UITheme.GOLD)
	label.custom_minimum_size.x = 220.0
	row.add_child(label)
	var buttons: Dictionary = {}
	for preset: String in ["low", "normal", "high", "ultra"]:
		var button := UITheme.button(preset.capitalize(), func() -> void: GameSettings.apply_preset(preset), 112.0)
		button.toggle_mode = true
		row.add_child(button)
		buttons[preset] = button
	var custom := UITheme.label("", 15, UITheme.DIM)
	row.add_child(custom)
	var show_hint := func() -> void:
		for preset: String in buttons:
			(buttons[preset] as Button).set_pressed_no_signal(GameSettings.graphics_preset == preset)
		custom.text = "Custom" if GameSettings.graphics_preset == "custom" else ""
	show_hint.call()
	_listeners.append(show_hint)
	_searchable([row], "Preset graphics quality low normal high ultra custom")


func _page(holder: Control, tab: String, fill: Callable) -> VBoxContainer:
	_building_tab = tab
	var page := VBoxContainer.new()
	page.add_theme_constant_override("separation", 14)
	page.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	holder.add_child(page)
	fill.call(page)
	return page


## A slider with its value beside it. `on_release` waits for the drag to end
## (the interface resizing under the mouse would be dizzying).
func _slider(page: Control, setting: String, title: String, low: float = 0.0, high: float = 1.0, on_release: bool = false) -> HSlider:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	var label := UITheme.label(title, 17)
	label.custom_minimum_size.x = 220.0
	row.add_child(label)
	var slider := HSlider.new()
	slider.min_value = low
	slider.max_value = high
	slider.step = 0.05
	slider.value = GameSettings.get(setting)
	slider.custom_minimum_size = Vector2(320.0, 28.0)
	slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	slider.focus_mode = Control.FOCUS_ALL
	var percent := UITheme.strong("%d%%" % roundi(slider.value * 100.0), 17, UITheme.GOLD)
	percent.custom_minimum_size.x = 64.0
	slider.value_changed.connect(func(value: float) -> void:
		percent.text = "%d%%" % roundi(value * 100.0)
		if on_release and slider.has_focus() and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
			return
		GameSettings.set_value(setting, value)
		if setting == "sfx_volume":
			Audio.play("pickup")
	)
	if on_release:
		slider.drag_ended.connect(func(_changed: bool) -> void: GameSettings.set_value(setting, slider.value))
	row.add_child(slider)
	row.add_child(percent)
	page.add_child(row)
	_searchable([row], title, setting)
	return slider


## Text size on its own, with a line of sample text that shows the size
## before it is applied.
func _text_size(page: Control) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	page.add_child(row)
	var label := UITheme.label("Text size", 17)
	label.custom_minimum_size.x = 220.0
	row.add_child(label)
	var slider := HSlider.new()
	slider.min_value = 0.9
	slider.max_value = 1.25
	slider.step = 0.05
	slider.value = GameSettings.text_scale
	slider.custom_minimum_size = Vector2(320.0, 28.0)
	slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(slider)
	var percent := UITheme.strong("%d%%" % roundi(slider.value * 100.0), 17, UITheme.GOLD)
	percent.custom_minimum_size.x = 64.0
	row.add_child(percent)
	var sample := Label.new()
	sample.text = "Sample: the Heart beats slower in the dark."
	sample.add_theme_font_override("font", UITheme.body())
	sample.add_theme_color_override("font_color", UITheme.TEXT)
	sample.add_theme_font_size_override("font_size", roundi(16 * slider.value))
	page.add_child(sample)
	var apply := UITheme.button("Apply text size", func() -> void: GameSettings.set_value("text_scale", slider.value), 200.0)
	apply.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	apply.disabled = true
	page.add_child(apply)
	slider.value_changed.connect(func(value: float) -> void:
		percent.text = "%d%%" % roundi(value * 100.0)
		sample.add_theme_font_size_override("font_size", roundi(16 * value))
		apply.disabled = is_equal_approx(value, GameSettings.text_scale)
	)
	_listeners.append(func() -> void: apply.disabled = is_equal_approx(slider.value, GameSettings.text_scale))
	_searchable([row, sample, apply], "Text size", "text_scale")


## "Replay the tutorial": in a world it starts again from its first step
## once the menus close; on the title screen, in the next world played.
## "Show me around the screen" does the same for the screen tour.
func _replay_tutorial(page: Control) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	page.add_child(row)
	var note := UITheme.label("", 14, UITheme.DIM)
	var button := UITheme.button("Replay the tutorial", func() -> void:
		if Tutorial.current:
			Tutorial.current.restart()
			note.text = "It starts when you go back to the game."
		else:
			Tutorial.replay_pending = true
			note.text = "It starts in the next world you play."
	, 190.0)
	row.add_child(button)
	var tour := UITheme.button("Show me around the screen", func() -> void:
		if ScreenTour.current:
			ScreenTour.current.restart()
			note.text = "The tour starts when you go back to the game."
		else:
			ScreenTour.replay_pending = true
			note.text = "The tour plays in the next world you play."
	, 230.0)
	row.add_child(tour)
	row.add_child(note)


func _check(page: Control, setting: String, title: String) -> CheckBox:
	var box := CheckBox.new()
	box.text = title
	UITheme.font_size(box, 17)
	box.button_pressed = GameSettings.get(setting)
	box.focus_mode = Control.FOCUS_ALL
	box.toggled.connect(func(on: bool) -> void: GameSettings.set_value(setting, on))
	# Kept true to the setting when it is changed elsewhere (the same
	# toggle can be on two tabs).
	_listeners.append(func() -> void: box.set_pressed_no_signal(GameSettings.get(setting)))
	page.add_child(box)
	_searchable([box], title, setting)
	return box


## The order the switch key (Tab) goes through the weapon, universal and
## class sets: each set's place, Up and Down to move it, whether Tab stops on
## it, and a line saying the whole round.
func _ability_sets(page: Control) -> void:
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 6)
	page.add_child(box)
	var heading := UITheme.heading("Ability sets: the order Tab switches them in", 17)
	box.add_child(heading)
	var rows := VBoxContainer.new()
	rows.add_theme_constant_override("separation", 4)
	box.add_child(rows)
	var round_line := UITheme.label("", 15, UITheme.DIM)
	round_line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(round_line)
	var fill := func() -> void:
		for child in rows.get_children():
			rows.remove_child(child)
			child.queue_free()
		var order := GameSettings.ability_set_order_list()
		for place: int in order.size():
			var index: int = order[place]
			var row := HBoxContainer.new()
			row.add_theme_constant_override("separation", 8)
			rows.add_child(row)
			var name_label := UITheme.label("%d.  %s set" % [place + 1, GameSettings.ability_set_title(index)], 17)
			name_label.custom_minimum_size.x = 220.0
			row.add_child(name_label)
			var up := UITheme.button("Up", func() -> void: GameSettings.move_ability_set(index, -1), 70.0)
			up.disabled = place == 0
			up.tooltip_text = "Tab reaches this set earlier."
			row.add_child(up)
			var down := UITheme.button("Down", func() -> void: GameSettings.move_ability_set(index, 1), 70.0)
			down.disabled = place == order.size() - 1
			down.tooltip_text = "Tab reaches this set later."
			row.add_child(down)
			var shown := CheckBox.new()
			shown.text = "Tab stops here"
			UITheme.font_size(shown, 15)
			shown.focus_mode = Control.FOCUS_ALL
			shown.button_pressed = GameSettings.ability_set_shown(index)
			# The last set still in the cycle cannot be taken out.
			shown.disabled = shown.button_pressed and GameSettings.ability_set_cycle().size() <= 1
			shown.tooltip_text = "Off: Tab passes this set by. You can still fill it in the Abilities screen."
			shown.toggled.connect(func(on: bool) -> void: GameSettings.show_ability_set(index, on))
			row.add_child(shown)
		var names := PackedStringArray()
		for in_cycle: int in GameSettings.ability_set_cycle():
			names.append(GameSettings.ability_set_title(in_cycle))
		if names.size() == 1:
			round_line.text = "Tab stays on the %s set." % names[0]
		else:
			round_line.text = "Tab goes %s, then back to %s. The Class set is passed by until you have a class." % [", ".join(names), names[0]]
	# Rebuilt after the change, not inside the button press that made it.
	_listeners.append(func() -> void: fill.call_deferred())
	fill.call()
	var reset := UITheme.button("Reset order", GameSettings.reset_ability_sets, 140.0)
	reset.tooltip_text = "Back to Weapon, Universal, Class, with Tab stopping at each."
	box.add_child(reset)
	_searchable([box], "Ability sets order Tab switch", "ability_set_order")
	_check(page, "ability_skip_empty", "Tab passes by a universal or class set with nothing put in it")


func _combat_numbers(page: Control) -> void:
	_choice(page, "combat_text", "Combat numbers", [
		["all", "All"],
		["highlights", "Highlights", "Show critical hits, healing and blows worth at least 15% of the target's maximum health."],
		["off", "Off"],
	])


## A row of buttons for a setting with a few named values.
func _choice(page: Control, setting: String, title: String, options: Array, width: float = 150.0) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	page.add_child(row)
	var label := UITheme.label(title, 17)
	label.custom_minimum_size.x = 220.0
	row.add_child(label)
	var buttons: Array[Button] = []
	var words := title
	for option: Array in options:
		for part: String in option.slice(1):
			words += " " + part
		var button := UITheme.button(option[1], func() -> void:
			GameSettings.set_value(setting, option[0])
			for other in buttons:
				other.set_pressed_no_signal(other.text == option[1])
		, width)
		button.toggle_mode = true
		if option.size() > 2:
			button.tooltip_text = option[2]
		button.set_pressed_no_signal(GameSettings.get(setting) == option[0])
		row.add_child(button)
		buttons.append(button)
	# A preset changes many at once: keep the buttons showing the values.
	_listeners.append(func() -> void:
		for index in buttons.size():
			buttons[index].set_pressed_no_signal(GameSettings.get(setting) == options[index][0])
	)
	_searchable([row], words, setting)


func _controls_page(holder: Control) -> Control:
	_building_tab = "Controls"
	var page := VBoxContainer.new()
	page.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	page.add_theme_constant_override("separation", 8)
	holder.add_child(page)
	# The hint and the reset-all button share the top line, so nothing
	# hangs below the frame.
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 8)
	page.add_child(top)
	_listen_banner = UITheme.strong("", 15, UITheme.GOLD)
	_listen_banner.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_listen_banner.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	top.add_child(_listen_banner)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	page.add_child(scroll)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 4)
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(list)
	for group: Array in GROUPS:
		var heading := UITheme.heading(group[0], 17)
		list.add_child(heading)
		for action: String in group[1]:
			if not InputMap.has_action(action):
				continue
			var row := HBoxContainer.new()
			row.add_theme_constant_override("separation", 8)
			list.add_child(row)
			var label := UITheme.label(GameSettings.action_name(action), 15)
			label.custom_minimum_size.x = 210.0
			row.add_child(label)
			var button := Button.new()
			button.custom_minimum_size = Vector2(190.0, 30.0)
			UITheme.font_size(button, 15)
			UITheme.sounds(button)
			button.pressed.connect(func() -> void:
				_listening = action
				_refresh_bindings()
			)
			row.add_child(button)
			_binding_buttons[action] = button
			var reset := UITheme.button("Reset", func() -> void: GameSettings.reset_action(action), 70.0)
			reset.custom_minimum_size.y = 30.0
			reset.tooltip_text = "Put this action back to its default key."
			row.add_child(reset)
			var conflict := UITheme.label("", 14, Color("e8a070"))
			conflict.custom_minimum_size.x = 150.0
			conflict.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			conflict.clip_text = true
			row.add_child(conflict)
			_conflict_labels[action] = conflict
			_searchable([row], "%s %s key binding keybind control" % [GameSettings.action_name(action), group[0]], action, action, heading)
	var reset_all := UITheme.danger_button("Reset all to defaults", GameSettings.reset_bindings, 200.0)
	reset_all.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	top.add_child(reset_all)
	return page


func _refresh_bindings() -> void:
	if _listen_banner:
		_listen_banner.text = "Press a key or mouse button for \"%s\".   Esc cancels." % GameSettings.action_name(_listening) if _listening != "" else "Click or press Enter on a binding, then press the new key. Shared keys are marked."
		_listen_banner.add_theme_color_override("font_color", UITheme.GOLD if _listening != "" else UITheme.DIM)
	for action in _binding_buttons:
		var button := _binding_buttons[action]
		var listening: bool = action == _listening
		button.text = "Press a key..." if listening else GameSettings.describe(action)
		button.theme_type_variation = &"PrimaryButton" if listening else &""
		button.add_theme_color_override("font_color", Color("1a1408") if listening else UITheme.TEXT)
		var shared: PackedStringArray = []
		for other in GameSettings.conflicts(action):
			if [action, other] in SHARED_OK or [other, action] in SHARED_OK:
				continue
			shared.append(GameSettings.action_name(other))
		_conflict_labels[action].text = "" if shared.is_empty() else "Also: " + ", ".join(shared)
		_conflict_labels[action].tooltip_text = _conflict_labels[action].text


## Lets the search find `nodes` by `title`, the setting's name and its
## other words (and, for a control, by the key it is on now).
func _searchable(nodes: Array, title: String, setting: String = "", action: String = "", heading: Control = null) -> void:
	var words := "%s %s %s %s" % [_building_tab, title, setting.replace("_", " "), KEYWORDS.get(setting, "")]
	_entries.append({"nodes": nodes, "text": words.to_lower(), "tab": _building_tab, "action": action, "heading": heading})


## True when every word of `query` is somewhere in `text` (both lower case).
static func matches(text: String, query: String) -> bool:
	for word in query.split(" ", false):
		if not text.contains(word):
			return false
	return true


## Shows only the rows the search words find; with no words, every row.
func _apply_search() -> void:
	var query := _search.text.strip_edges().to_lower()
	var found: Dictionary[String, int] = {}
	var headings: Dictionary = {}
	for entry: Dictionary in _entries:
		var text: String = entry["text"]
		if entry["action"] != "":
			text += " " + GameSettings.describe(entry["action"]).to_lower()
		var shown: bool = query == "" or matches(text, query)
		for node: Control in entry["nodes"]:
			node.visible = shown
		if shown:
			found[entry["tab"]] = found.get(entry["tab"], 0) + 1
		if entry["heading"] != null:
			headings[entry["heading"]] = headings.get(entry["heading"], false) or shown
	for heading: Control in headings:
		heading.visible = headings[heading]
	var total := 0
	for tab in TABS:
		total += found.get(tab, 0)
		_tab_buttons[tab].disabled = query != "" and not found.has(tab)
		_tab_buttons[tab].tooltip_text = "" if query == "" else "%d found here" % found.get(tab, 0)
	_no_match.visible = query != "" and total == 0
	if query == "":
		_search_count.text = ""
	else:
		_search_count.text = "Nothing found" if total == 0 else ("1 setting" if total == 1 else "%d settings" % total)
	# Off a tab with nothing found to the first that has some.
	if query != "" and not found.has(_current):
		for tab in TABS:
			if found.has(tab):
				show_tab(tab, false)
				break
	for scroll in _scrolls:
		scroll.scroll_vertical = 0

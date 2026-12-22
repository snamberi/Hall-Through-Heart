class_name WhatsNew
extends CanvasLayer
## "What's new": a card when a world loads, listing what was added to the
## game since that world was last played. "Got it" puts it away until the
## next additions. A brand-new world starts with everything seen.
##
## When adding a feature to the game, add a line to the end of ENTRIES.

## Oldest first: [date added, name, what it is].
const ENTRIES: Array[Array] = [
	["2026-12-14", "The Heartdeep", "An endless descent below the Sanctuary from level 1125, entered from its waystone: clear a floor, go deeper."],
	["2026-12-14", "The Eight Echoes", "Eight boss echoes, each a key to the Heart's chamber (1175)."],
	["2026-12-14", "The Heart", "The final boss at level 1200, with two endings and credits."],
	["2026-12-14", "Handbook and tutorial", "A guided start and an in-game Handbook (F1) that fills as you unlock things."],
	["2026-12-14", "Eating on screen", "Food goes up to the mouth with two bites and crumbs."],
	["2026-12-15", "Museum of the Wilds", "A hall on every village square with four wings of first finds."],
	["2026-12-15", "Hills and valleys", "Walkable slopes and new cave layouts."],
	["2026-12-15", "Quest tree", "The Quest Book is a branching tree with chapters."],
	["2026-12-15", "Hearth Dice", "A tavern dice game with villagers."],
	["2026-12-15", "Hidden shrines", "Puzzle halls under moss-grown slabs, with relics."],
	["2026-12-15", "Home comfort", "Furnish round your bed for a named comfort level and a better rest."],
	["2026-12-18", "Crops and fish", "Ripe crops glint, rare fish give a heads-up, party pings."],
	["2026-12-18", "Screen tour", "A short tour of the screen at the start of a new world."],
	["2026-12-19", "Ego bar", "Ego gets its own bar above the hotbar."],
	["2026-12-20", "Visible injuries", "Blows leave wounds by what struck; healing knits them."],
	["2026-12-20", "Small comforts", "Map search, grave countdown, next torch lit, waystone stars, rest until dusk or dawn."],
	["2026-12-20", "Unbound Ego", "A full Ego bar burns for 20 seconds, then falls back to Bold."],
	["2026-12-20", "Lock-on", "Alt (or hold the right stick in) locks your aim on a boss or elite."],
	["2026-12-20", "One rest system", "Bed, bedroll and campfire share the same rules; the bed rests best."],
	["2026-12-20", "Weather boards", "Village boards tell today's and tomorrow's weather, and which rare fish it may bring."],
	["2026-12-20", "Heartdeep records", "A records board of the deepest floors on the Heartdeep's page."],
	["2026-12-20", "World pictures", "Each world on the save list shows a picture of where you were."],
	["2026-12-20", "What's new", "This card."],
	["2026-12-20", "Meal quality", "Feasts keep you full longer, raw food fills you less."],
	["2026-12-20", "Hardcore memorial", "The title screen remembers fallen hardcore heroes and what killed them."],
	["2026-12-20", "Dev test states", "Save and load a level, gear and place in one click (F9 panel)."],
	["2026-12-20", "Next unlocks", "Point at your level for the next three things it opens."],
	["2026-12-20", "Smoother play", "New land fills in over a few frames, saves no longer pause the game, and a slow game offers lighter graphics once."],
	["2026-12-22", "Ability uses", "Abilities that hold more than one use show how many are ready on their slot."],
]
## Lines shown at most; the rest are counted.
const MOST := 8
## Seconds after loading before the card rises.
const DELAY := 2.5
## Seconds the card stays up if it is left alone (it counts as seen).
const STAYS := 45.0

var _new: Array = []
var _panel: PanelContainer
## The card is on the screen (world pictures wait for it to go).
static var showing := false


func setup() -> void:
	layer = 61
	var meta := SaveGame.get_section("meta")
	if meta.has("news_seen"):
		var seen := int(meta["news_seen"])
		for index in range(clampi(seen, 0, ENTRIES.size()), ENTRIES.size()):
			_new.append(ENTRIES[index])
	elif int(meta.get("level", 1)) > 1 or int(meta.get("day", 1)) > 1:
		# A world from before this card: what came since its last play.
		var since := Time.get_date_string_from_unix_time(int(meta.get("played_at", 0)))
		for entry: Array in ENTRIES:
			if str(entry[0]) >= since:
				_new.append(entry)
	if _new.is_empty():
		_mark_seen()
		return
	get_tree().create_timer(DELAY).timeout.connect(_show)


func _show() -> void:
	showing = true
	_panel = PanelContainer.new()
	_panel.add_theme_stylebox_override("panel", UITheme.card("card_selected", 14))
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 6)
	_panel.add_child(box)
	var title := UITheme.heading("WHAT'S NEW", 24)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(title)
	var since := UITheme.label("Added since you last played this world", 13, UITheme.DIM)
	since.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(since)
	box.add_child(UITheme.rule())
	# Newest first.
	var shown := 0
	for index in range(_new.size() - 1, -1, -1):
		if shown >= MOST:
			break
		var entry: Array = _new[index]
		box.add_child(UITheme.strong(str(entry[1]), 16, UITheme.GOLD))
		box.add_child(UITheme.paragraph(str(entry[2]), 440.0, 14, UITheme.TEXT))
		shown += 1
	if _new.size() > MOST:
		box.add_child(UITheme.label("and %d more (see the Handbook)" % (_new.size() - MOST), 13, UITheme.DIM))
	var done := UITheme.primary_button("Got it", _close, 140.0)
	done.tooltip_text = "Or press Esc (B on a gamepad)."
	done.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	box.add_child(done)
	var keys := UITheme.label("Esc, or B on a gamepad, also puts it away.", 12, UITheme.DIM)
	keys.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(keys)
	# Top middle of the screen, under where the banners show.
	_panel.reset_size()
	var screen := _panel.get_viewport_rect().size
	_panel.position = Vector2(roundf((screen.x - _panel.size.x) / 2.0), 90.0)
	# Left alone, it goes by itself after a while (and counts as seen).
	get_tree().create_timer(STAYS).timeout.connect(_on_stays_over)


func _on_stays_over() -> void:
	if _panel:
		_close()


## Esc, or B on a gamepad, puts the card away (a gamepad cannot reach
## the button), without opening the menu or dashing.
func _exit_tree() -> void:
	showing = false


func _input(event: InputEvent) -> void:
	if _panel == null:
		return
	var pad_close: bool = event is InputEventJoypadButton and event.pressed and (event as InputEventJoypadButton).button_index == JOY_BUTTON_B
	var key_close: bool = event is InputEventKey and event.pressed and not event.echo and (event as InputEventKey).keycode == KEY_ESCAPE
	if pad_close or key_close:
		_close()
		get_viewport().set_input_as_handled()


func _close() -> void:
	showing = false
	_mark_seen()
	if _panel:
		_panel.queue_free()
		_panel = null


func _mark_seen() -> void:
	if SaveGame.slot_id != "" and int(SaveGame.get_section("meta").get("news_seen", -1)) != ENTRIES.size():
		SaveGame.set_meta_value("news_seen", ENTRIES.size())

class_name BedMenu
extends GameMenu
## Resting in your bed by day: lie down until dusk, or sleep right through
## to the next dawn. Monsters near keep you up (they are outlined in red).
## By night the bed sleeps you to dawn by itself, so this opens by day.

var _clock: Label
var _dusk: Button
var _dawn: Button


func _build() -> void:
	title = "Bed"
	var heading := UITheme.heading("REST", 30)
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(heading)
	_clock = UITheme.label("", 15, UITheme.TEXT)
	_clock.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(_clock)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 12)
	content.add_child(row)
	_dusk = UITheme.primary_button("Rest until dusk", func() -> void: _rest(DayNight.NIGHT_START, "DUSK", "You rest until the light fails."), 200.0)
	row.add_child(_dusk)
	_dawn = UITheme.button("Rest until dawn", func() -> void: _rest(DayNight.WAKE_TIME, "MORNING", "You sleep the night through and wake rested."), 200.0)
	row.add_child(_dawn)
	row.add_child(UITheme.button("Get up", func() -> void: player.get_parent().get_node("Menus").close(), 120.0))
	var note := UITheme.label("Monsters near keep you from resting.", 13, UITheme.DIM)
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(note)


func refresh() -> void:
	var day_night: DayNight = player.get_parent().get_node("DayNight")
	_clock.text = "Day %d  ·  %s  ·  %s" % [day_night.day, day_night.clock(), day_night.phase()]
	var night := day_night.is_night_outside()
	_dusk.disabled = night
	_dawn.text = "Sleep until dawn" if night else "Rest until dawn"


func _rest(target: float, heading: String, words: String) -> void:
	var menus: Node = player.get_parent().get_node("Menus")
	menus.close()
	var blockers := player.sleep_blockers()
	if not blockers.is_empty():
		Events.announcement.emit("YOU CANNOT REST", player.warn_sleep_blockers(blockers))
		return
	var day_night: DayNight = player.get_parent().get_node("DayNight")
	day_night.skip_to(target)
	player.health.heal_full()
	player.stamina.fill()
	player.mana.fill()
	Rest.well_rested(player, "bed")
	if Rest.night_goes_on():
		Events.announcement.emit("RESTED", "You rest a while, but in a friend's world the hours pass as the host's do.")
	else:
		Events.announcement.emit(heading, words)
	SaveGame.request_save()

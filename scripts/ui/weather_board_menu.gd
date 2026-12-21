class_name WeatherBoardMenu
extends GameMenu
## The village weather board: today's outlook, tomorrow's, and the rare
## fish of the Fishing Journal that tomorrow's weather may bring up.
## Every day has an outlook fixed by the world (Atmosphere.outlook), so
## what the board says is what the sky will tend to do.

var _today: Label
var _tomorrow: Label
var _fish: Label


func _build() -> void:
	title = "Weather Board"
	var heading := UITheme.heading("WEATHER", 30)
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(heading)
	for slot in 3:
		var line := UITheme.label("", 15, UITheme.TEXT if slot < 2 else UITheme.DIM)
		line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		line.custom_minimum_size = Vector2(520, 0)
		content.add_child(line)
		match slot:
			0: _today = line
			1: _tomorrow = line
			_: _fish = line
	var close := UITheme.button("Done", func() -> void: player.get_parent().get_node("Menus").close(), 120.0)
	close.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	content.add_child(close)


func refresh() -> void:
	var day_night: DayNight = player.get_parent().get_node_or_null("DayNight")
	var day := day_night.day if day_night else 0
	var lines := Atmosphere.board_text(day).split("\n")
	_today.text = lines[0] if lines.size() > 0 else ""
	_tomorrow.text = lines[1] if lines.size() > 1 else ""
	_fish.text = lines[2] if lines.size() > 2 else ""

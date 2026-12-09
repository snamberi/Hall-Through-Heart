class_name SettingsMenu
extends GameMenu
## The settings screen inside the game (from the pause menu or the wheel).

func _build() -> void:
	title = "Settings"
	var panel := SettingsPanel.new()
	panel.show_heading = false
	panel.closed.connect(func() -> void:
		var node := get_parent()
		while node and not node.has_method("open"):
			node = node.get_parent()
		if node:
			node._go_back()
	)
	content.add_child(panel)

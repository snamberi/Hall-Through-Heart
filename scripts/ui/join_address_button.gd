extends Button
## Copies a paste-ready LAN endpoint. Choose the network when several are available.

var _endpoints := PackedStringArray()
var _picker: PopupMenu


func _ready() -> void:
	custom_minimum_size = Vector2(142, 34)
	size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	UITheme.sounds(self)
	_picker = PopupMenu.new()
	_picker.add_theme_color_override("font_color", UITheme.ON_WORLD)
	add_child(_picker)
	_picker.id_pressed.connect(_copy)
	pressed.connect(_choose_address)


func set_addresses(addresses: PackedStringArray, port: int) -> void:
	_endpoints.clear()
	for address in addresses:
		if not address.is_empty():
			var endpoint := "%s:%d" % [address, port]
			if not endpoint in _endpoints:
				_endpoints.append(endpoint)
	disabled = _endpoints.is_empty()
	text = "Copy join address"
	tooltip_text = "No LAN address available" if disabled else ("Copy %s" % _endpoints[0] if _endpoints.size() == 1 else "Choose a LAN address to copy")
	if _picker:
		_picker.hide()


func _choose_address() -> void:
	if _endpoints.size() == 1:
		_copy(0)
	elif _endpoints.size() > 1:
		_picker.clear()
		for index in _endpoints.size():
			_picker.add_item(_endpoints[index], index)
		var at := get_screen_position() + Vector2(0, size.y)
		_picker.popup(Rect2i(Vector2i(at), Vector2i(ceili(size.x), 0)))


func _copy(index: int) -> void:
	if index < 0 or index >= _endpoints.size():
		return
	DisplayServer.clipboard_set(_endpoints[index])
	text = "Address copied"
	tooltip_text = _endpoints[index]

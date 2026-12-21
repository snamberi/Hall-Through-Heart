class_name WorkshopMenu
extends GameMenu
## Talking to a blacksmith, alchemist or farmer at home: their wares (or
## the farmer's basket), and growing their house into a workshop (see
## Workshops): what the next level costs, what it opens and what it gives.

var npc: Npc
## Opens the settler's shop or basket; set by the menu manager.
var on_wares: Callable

var _title: Label
var _now: Label
var _perk: Label
var _next: Label
var _unlocks: Label
var _cost: VBoxContainer
var _upgrade: Button
var _wares: Button
var _message: Label


func _build() -> void:
	_title = UITheme.heading("", 28)
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(_title)
	var panel := UITheme.inset_panel()
	panel.custom_minimum_size = Vector2(640, 0)
	content.add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	panel.add_child(box)
	_now = UITheme.strong("", 18, UITheme.GOLD)
	box.add_child(_now)
	_perk = UITheme.paragraph("", 600.0, 15)
	box.add_child(_perk)
	box.add_child(HSeparator.new())
	_next = UITheme.strong("", 16)
	box.add_child(_next)
	_unlocks = UITheme.paragraph("", 600.0, 15, UITheme.DIM)
	box.add_child(_unlocks)
	_cost = VBoxContainer.new()
	_cost.add_theme_constant_override("separation", 2)
	box.add_child(_cost)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 16)
	content.add_child(row)
	_upgrade = UITheme.button("Upgrade", func() -> void:
		var info := _info()
		if info.is_empty():
			return
		var problem := Workshops.upgrade(player, info)
		_message.text = problem
		refresh()
	, 220.0)
	row.add_child(_upgrade)
	_wares = UITheme.button("See wares", func() -> void:
		if on_wares.is_valid():
			on_wares.call()
	, 220.0)
	row.add_child(_wares)
	_message = UITheme.label("", 14, UITheme.BAD)
	_message.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_message.autowrap_mode = TextServer.AUTOWRAP_WORD
	_message.custom_minimum_size = Vector2(620, 24)
	content.add_child(_message)


## Opens on a settler afresh.
func show_for(p_npc: Npc) -> void:
	npc = p_npc
	if _message:
		_message.text = ""


func _settlers() -> Settlers:
	return player.get_parent().get_node_or_null("Settlers") as Settlers


## The settler this screen is about.
func _info() -> Dictionary:
	var settlers := _settlers()
	if settlers == null or npc == null or not is_instance_valid(npc):
		return {}
	return settlers.settler(str(npc.offer.get("settler_id", "")))


func refresh() -> void:
	var info := _info()
	if info.is_empty():
		_title.text = "Away"
		return
	var kind := Workshops.kind_of_role(str(info["role"]))
	var at := Workshops.level_of(info)
	_title.text = "%s the %s" % [info["name"], Settlers.ROLES[info["role"]]["title"]]
	_wares.text = "Take the basket" if info["role"] == "farmer" else "See wares"
	_now.text = "Their %s" % Workshops.name_of(kind, at).to_lower() if at > 0 else "Their house: no workshop yet"
	_perk.text = Workshops.perk_text(kind, at)
	for child in _cost.get_children():
		child.queue_free()
	if at >= Workshops.MAX_LEVEL:
		_next.text = "The finest %s there is." % Workshops.name_of(kind, at).to_lower()
		_unlocks.text = "Everything it can make is open to you."
		_upgrade.disabled = true
		return
	_next.text = "Next: %s. %s" % [Workshops.name_of(kind, at + 1), Workshops.perk_text(kind, at + 1)]
	var opens := Workshops.unlocks(kind, at + 1)
	_unlocks.text = "Opens: %s." % ", ".join(opens) if not opens.is_empty() else ""
	var cost := Workshops.next_cost(player, info)
	var gold_ok: bool = player.inventory.gold >= int(cost["gold"])
	_cost.add_child(UITheme.label("%d gold (you have %d)" % [int(cost["gold"]), player.inventory.gold], 15, UITheme.GOOD if gold_ok else UITheme.BAD))
	for item_id: String in cost["items"]:
		var need := int(cost["items"][item_id])
		var have := Stash.available(player, item_id)
		_cost.add_child(UITheme.label("%s  %d / %d" % [ItemDB.ITEMS[item_id]["name"], mini(have, need), need], 15, UITheme.GOOD if have >= need else UITheme.BAD))
	var problem := Workshops.upgrade_problem(player, info)
	_upgrade.disabled = problem != ""
	_upgrade.text = "Build the %s" % Workshops.name_of(kind, at + 1)

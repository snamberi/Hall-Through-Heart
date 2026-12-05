class_name PartyMenu
extends GameMenu
## The party screen: your party (who leads, who is near enough to share
## the fight), invitations waiting for an answer, and everyone else in the
## world with a button to invite them. In a party, each member fighting
## near you adds 10% to the experience you earn (up to 40%), and members
## cannot hurt one another.

var _body: VBoxContainer


func _build() -> void:
	custom_minimum_size = Vector2(900.0, 560.0)
	_body = VBoxContainer.new()
	_body.add_theme_constant_override("separation", 12)
	content.add_child(_body)


func refresh() -> void:
	var clans := Clans.current
	if clans and not clans.changed.is_connected(_on_changed):
		clans.changed.connect(_on_changed)
	for child in _body.get_children():
		child.queue_free()
	_body.add_child(UITheme.heading("PARTY", 26))
	if clans == null or not Net.online():
		_body.add_child(UITheme.paragraph("Parties are for shared games. Host a world or join one from Multiplayer, then invite the others here.\n\nIn a party, each member fighting near you adds 10% to the experience you earn (up to 40% more), you share in each other's kills, and you cannot hurt one another, even where fighting between players is allowed.", 820.0, 16))
		return
	var party := clans.my_party()
	var columns := HBoxContainer.new()
	columns.add_theme_constant_override("separation", 16)
	_body.add_child(columns)
	# Your party.
	var mine := _panel(columns, Vector2(430.0, 440.0))
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	mine.add_child(box)
	box.add_child(UITheme.strong("Your party", 18, UITheme.HEADING))
	if party.is_empty():
		box.add_child(UITheme.paragraph("You are on your own. Invite someone from the list to start a party (up to %d)." % PartyLedger.MAX_MEMBERS, 390.0, 15, UITheme.DIM))
	else:
		var near := clans.party_near()
		var bonus := minf(Clans.PARTY_BONUS * near.size(), Clans.PARTY_BONUS_MAX)
		box.add_child(UITheme.label("%d near you  ·  +%d%% experience" % [near.size(), roundi(bonus * 100.0)], 14, UITheme.GOOD if near.size() > 0 else UITheme.DIM))
		for who: String in party["members"]:
			var row := HBoxContainer.new()
			row.add_theme_constant_override("separation", 8)
			box.add_child(row)
			var leader: bool = who == party["leader"]
			var name_label := UITheme.strong(("♛ " if leader else "") + who + ("  (you)" if who == clans.my_name() else ""), 16, UITheme.GOLD if leader else UITheme.TEXT)
			name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(name_label)
			var peer := _peer_named(who)
			if peer != 0:
				row.add_child(UITheme.label("Lv %d" % int(Net.roster[peer].get("level", 1)), 14, UITheme.DIM))
				var close: bool = who in near
				row.add_child(UITheme.label("near" if close else "far", 13, UITheme.GOOD if close else UITheme.DIM))
			if party["leader"] == clans.my_name() and who != clans.my_name():
				row.add_child(UITheme.danger_button("Remove", func() -> void: clans.kick_from_party(who), 90.0))
		box.add_child(UITheme.rule())
		box.add_child(UITheme.danger_button("Leave party", func() -> void: clans.leave_party(), 160.0))
	# Invitations.
	if not clans.invites.is_empty():
		box.add_child(UITheme.rule())
		box.add_child(UITheme.strong("Invitations", 16, UITheme.HEADING))
		for from: String in clans.invites:
			var row := HBoxContainer.new()
			row.add_theme_constant_override("separation", 8)
			box.add_child(row)
			var who := UITheme.label("%s's party" % from, 15)
			who.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(who)
			row.add_child(UITheme.primary_button("Join", func() -> void: clans.answer_invite(from, true), 80.0))
			row.add_child(UITheme.button("No", func() -> void: clans.answer_invite(from, false), 60.0))
	# Everyone here.
	var others := _panel(columns, Vector2(430.0, 440.0))
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 6)
	others.add_child(list)
	list.add_child(UITheme.strong("Players here", 18, UITheme.HEADING))
	var any := false
	var can_invite: bool = party.is_empty() or party["leader"] == clans.my_name()
	for peer: int in Net.roster:
		var who := Net.name_of(peer)
		if who == clans.my_name():
			continue
		any = true
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		list.add_child(row)
		var tag := clans.tag_of(who)
		var name_label := UITheme.label(("[%s] " % tag if tag != "" else "") + who, 15)
		name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(name_label)
		row.add_child(UITheme.label("Lv %d" % int(Net.roster[peer].get("level", 1)), 14, UITheme.DIM))
		if clans.same_party(who):
			row.add_child(UITheme.badge("In party", "good"))
		else:
			var invite := UITheme.button("Invite", func() -> void:
				clans.invite(who)
				Events.announcement.emit("", "Invited %s to your party." % who), 80.0)
			invite.disabled = not can_invite
			row.add_child(invite)
	if not any:
		list.add_child(UITheme.label("Nobody else is here yet.", 15, UITheme.DIM))
	_body.add_child(UITheme.label("Party members share 50% more in each other's kills, gain up to 40% more experience fighting together, and cannot hurt one another.", 13, UITheme.DIM))


func _on_changed() -> void:
	if is_visible_in_tree():
		refresh()


func _peer_named(who: String) -> int:
	for peer: int in Net.roster:
		if Net.name_of(peer) == who:
			return peer
	return 0


func _panel(parent: Control, minimum: Vector2) -> PanelContainer:
	var panel := PanelContainer.new()
	panel.theme_type_variation = "InsetPanel"
	panel.custom_minimum_size = minimum
	panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(panel)
	return panel

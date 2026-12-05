class_name Clans
extends Node
## This player's side of clans and parties: what the world's keeper last
## said about them (SocietyHost: here, on the host, or on a server), and
## the asking. While in a clan, 5% of the experience from every monster
## felled is given to it too (you keep all of yours), your power rating is
## reported now and then for the rankings, and the clan's upgrades are
## yours. While in a party, members fighting near you earn you more
## experience, and you cannot hurt one another.

signal changed
## A party invitation came: from whom.
signal invited(from: String)

const CLAN_SHARE := 0.05
const SEND_XP_EVERY := 3.0
const POWER_EVERY := 20.0
const FOUND_COST := 500
## Party: each member fighting within this of you adds this much experience
## to what you earn (up to MAX), and shares in your kills.
const PARTY_RANGE := 900.0
const PARTY_BONUS := 0.1
const PARTY_BONUS_MAX := 0.4

static var current: Clans

var clans: Dictionary = {}
var parties: Dictionary = {}
## Who asked us to join their party (and when), waiting for an answer.
var invites: Dictionary = {}
## The world's keeper, when it is this game.
var host: SocietyHost
var last_note := ""

var _player: Player
var _xp_waiting := 0.0
var _xp_left := SEND_XP_EVERY
var _power_left := 2.0
var _power_told := -1
var _prompt: CanvasLayer


func _ready() -> void:
	current = self
	process_mode = Node.PROCESS_MODE_ALWAYS
	SaveGame.register("clans", self)


func _exit_tree() -> void:
	if current == self:
		current = null


func setup(player: Player, day_night: DayNight) -> void:
	_player = player
	if not Net.is_guest():
		_make_host()
		host.day_of = func() -> int: return day_night.day
	Net.world_msg.connect(_on_world_msg)
	Events.enemy_killed.connect(_on_kill)
	Events.boss_defeated.connect(func(_id: String) -> void:
		if not party_near().is_empty():
			_count("party_bosses"))


func _make_host() -> void:
	if host:
		return
	host = SocietyHost.new()
	host.name = "SocietyHost"
	add_child(host)
	host.local_name = my_name()
	host.changed.connect(func() -> void: _take(host.snapshot()))
	host.note_for_me.connect(_on_note)
	if not _saved.is_empty():
		host.clans.load_data(_saved)
	_take(host.snapshot())


# --- saving (the world's clans live with the world, kept by its keeper)

var _saved: Dictionary = {}


func save_data() -> Dictionary:
	return host.clans.save_data() if host else _saved


func load_data(data: Dictionary) -> void:
	_saved = data
	if host:
		host.clans.load_data(data)
		_take(host.snapshot())


# --- who and what

func my_name() -> String:
	if Net.online():
		return Net.name_of(Net.my_id())
	var hero := str(_player.hero_name).strip_edges() if _player else ""
	return hero if hero != "" else "Wanderer"


func my_clan_id() -> String:
	var me := my_name()
	for id: String in clans:
		if (clans[id]["members"] as Dictionary).has(me):
			return id
	return ""


func my_clan() -> Dictionary:
	var id := my_clan_id()
	return clans.get(id, {})


func is_leader() -> bool:
	return my_clan().get("leader", "") == my_name()


func founded_one() -> bool:
	return is_leader() or int(_codex_stat("clans_founded")) > 0


func my_clan_level() -> int:
	return int(my_clan().get("level", 0))


func my_given() -> int:
	var clan := my_clan()
	return int(clan.get("members", {}).get(my_name(), {}).get("given", 0)) if not clan.is_empty() else 0


## Where a clan stands in the power rankings (1 is first), 0 if unknown.
func rank_of(id: String) -> int:
	var list := rankings()
	for index in list.size():
		if list[index]["id"] == id:
			return index + 1
	return 0


func rankings() -> Array:
	var list: Array = []
	for id: String in clans:
		list.append({"id": id, "power": ClanLedger.power_of(clans[id])})
	list.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a["power"]) > int(b["power"]))
	return list


## A name's clan tag ("" if none), for name plates.
func tag_of(who: String) -> String:
	for id: String in clans:
		if (clans[id]["members"] as Dictionary).has(who):
			return str(clans[id]["tag"])
	return ""


func my_party() -> Dictionary:
	var me := my_name()
	for id: String in parties:
		if me in parties[id]["members"]:
			return parties[id]
	return {}


## Whether a name is in this player's party.
var shared_pins: Dictionary = {}


func share_pin(tile: Vector2i, title: String) -> void:
	ask("party_pin", {"tile": tile, "name": title})


func visible_party_pins() -> Dictionary:
	var now := Time.get_ticks_msec()
	for who: String in shared_pins.keys():
		if not same_party(who) or int(shared_pins[who]["until"]) <= now:
			shared_pins.erase(who)
	return shared_pins


func same_party(who: String) -> bool:
	var party := my_party()
	return not party.is_empty() and who != my_name() and who in party["members"]


## Party members fighting near this player (names).
func party_near() -> Array:
	var near: Array = []
	var party := my_party()
	if party.is_empty() or _player == null:
		return near
	for peer: int in Net.roster:
		var who := Net.name_of(peer)
		if who != my_name() and who in party["members"] and Net.place_of(peer).distance_to(_player.global_position) <= PARTY_RANGE:
			near.append(who)
	return near


# --- asking

## Asks the world's keeper. Returns at once; the answer comes as a change
## (or a note saying why not).
func ask(kind: String, op: Dictionary) -> void:
	if host:
		# (The name can change after the keeper started: a renamed hero.)
		host.local_name = my_name()
		host.request(kind, op, my_name(), Net.my_id() if Net.online() else 0)
	elif Net.online():
		Net.sync_ask(kind, op)


func found(clan_name: String, tag: String, motto: String, banner: Variant = {}) -> String:
	if not my_clan().is_empty():
		return "You already belong to a clan."
	if _player and _player.inventory.gold < FOUND_COST:
		return "Founding a clan costs %d gold." % FOUND_COST
	_pending_found = true
	var design := ClanBanner.normalize(banner if banner is Dictionary else {"colour": str(banner)})
	ask("clan", _with_me({"op": "create", "name": clan_name, "tag": tag, "motto": motto, "colour": ClanBanner.COLOURS[design["field"]], "banner": design}))
	return ""


var _pending_found := false


func join(id: String) -> void:
	ask("clan", _with_me({"op": "join", "id": id}))


func leave_clan() -> void:
	ask("clan", {"op": "leave"})


func kick(who: String) -> void:
	ask("clan", {"op": "kick", "name": who})


func set_banner(spec: Dictionary) -> void:
	ask("clan", {"op": "banner", "banner": ClanBanner.normalize(spec)})


func upgrade(id: String) -> void:
	ask("clan", {"op": "upgrade", "u": id})


func invite(who: String) -> void:
	ask("party", {"op": "invite", "to": who})


func answer_invite(from: String, yes: bool) -> void:
	invites.erase(from)
	ask("party", {"op": "accept" if yes else "decline", "from": from})
	changed.emit()


func leave_party() -> void:
	ask("party", {"op": "leave"})


func kick_from_party(who: String) -> void:
	ask("party", {"op": "kick", "name": who})


func _with_me(op: Dictionary) -> Dictionary:
	if _player:
		op["power"] = PowerRating.total(_player)
		op["level"] = _player.leveling.level
		var codex: Codex = _player.get_parent().get_node_or_null("Codex")
		op["title"] = codex.title if codex else ""
	return op


# --- hearing

func _on_world_msg(kind: String, data: Variant, from: int) -> void:
	if not data is Dictionary:
		return
	match kind:
		"society":
			_take(data)
		"society_note":
			var note := str(data.get("kind", ""))
			if from == 1 or note not in ["party_pin", "pin_sent"]:
				_on_note(note, data)


func _on_note(kind: String, data: Dictionary) -> void:
	match kind:
		"party_pin":
			var sender := str(data.get("from", ""))
			if same_party(sender) and data.get("tile") is Vector2i:
				shared_pins[sender] = {"tile": data["tile"], "name": str(data["name"]), "until": Time.get_ticks_msec() + 90000}
				Events.announcement.emit("PIN FROM " + sender.to_upper(), "Open the map and choose Party pins")
		"pin_sent":
			Events.announcement.emit("PIN SHARED", "Your party can open it on the map for 90 seconds")
		"refused":
			last_note = str(data.get("text", ""))
			_pending_found = false
			Events.announcement.emit("", last_note)
		"done":
			last_note = ""
			if str(data.get("op", "")) == "create" and _pending_found:
				_pending_found = false
				if _player:
					_player.inventory.add_gold(-FOUND_COST)
					_player.inventory.changed.emit()
				_count("clans_founded")
				fanfare("CLAN FOUNDED", "[%s] %s" % [my_clan().get("tag", ""), my_clan().get("name", "")])
			elif str(data.get("op", "")) == "join":
				fanfare("YOU JOINED A CLAN", "[%s] %s" % [my_clan().get("tag", ""), my_clan().get("name", "")])
			elif str(data.get("op", "")) == "banner":
				fanfare("A NEW BANNER", "[%s] %s raises its colours" % [my_clan().get("tag", ""), my_clan().get("name", "")])
		"invite":
			var from := str(data.get("from", ""))
			invites[from] = Time.get_ticks_msec() / 1000.0
			invited.emit(from)
			_show_prompt(from)
			changed.emit()
	changed.emit()


func _take(snapshot: Dictionary) -> void:
	var level_before := my_clan_level()
	var id_before := my_clan_id()
	var members_before: Array = (my_clan().get("members", {}) as Dictionary).keys()
	clans = (snapshot.get("clans", {}) as Dictionary).duplicate(true) if snapshot.get("clans") is Dictionary else {}
	parties = (snapshot.get("parties", {}) as Dictionary).duplicate(true) if snapshot.get("parties") is Dictionary else {}
	if level_before > 0 and my_clan_level() > level_before:
		fanfare("CLAN LEVEL %d" % my_clan_level(), "[%s] %s grows stronger: a new upgrade point" % [my_clan().get("tag", ""), my_clan().get("name", "")])
	# Someone new under the banner.
	if id_before != "" and id_before == my_clan_id():
		for who: String in my_clan().get("members", {}):
			if not who in members_before and who != my_name():
				Events.announcement.emit("", "%s joined [%s] %s" % [who, my_clan()["tag"], my_clan()["name"]])
	_apply()
	changed.emit()


func _apply() -> void:
	if _player == null or _player.stats == null:
		return
	_player.stats.set_modifiers("clan", ClanLedger.modifiers(my_clan()))


# --- every so often

func _process(delta: float) -> void:
	if _player == null:
		return
	if not shared_pins.is_empty():
		var count := shared_pins.size()
		visible_party_pins()
		if count != shared_pins.size():
			changed.emit()
	_xp_left -= delta
	if _xp_left <= 0.0:
		_xp_left = SEND_XP_EVERY
		if _xp_waiting >= 1.0 and not my_clan().is_empty():
			ask("clan", {"op": "xp", "n": int(_xp_waiting)})
			_xp_waiting -= floorf(_xp_waiting)
	_power_left -= delta
	if _power_left <= 0.0:
		_power_left = POWER_EVERY
		report_power()
	for from: String in invites.keys():
		if Time.get_ticks_msec() / 1000.0 - float(invites[from]) > PartyLedger.INVITE_SECONDS:
			invites.erase(from)
			changed.emit()


## Tells the clan this player's power (when it has changed).
func report_power(force: bool = false) -> void:
	if my_clan().is_empty():
		return
	var power := PowerRating.total(_player)
	if power != _power_told or force:
		_power_told = power
		ask("clan", _with_me({"op": "power"}))


func _on_kill(info: Dictionary) -> void:
	var xp := float(info.get("xp", 0))
	if xp <= 0.0:
		return
	if not my_clan().is_empty():
		_xp_waiting += xp * CLAN_SHARE
	var near := party_near()
	if not near.is_empty():
		var bonus := roundi(xp * minf(PARTY_BONUS * near.size(), PARTY_BONUS_MAX))
		if bonus > 0:
			_player.leveling.add_xp(bonus, "party")
		_count("party_kills")


func _count(stat: String) -> void:
	var codex: Codex = _player.get_parent().get_node_or_null("Codex") if _player else null
	if codex:
		codex.count(stat)


func _codex_stat(stat: String) -> int:
	var codex: Codex = _player.get_parent().get_node_or_null("Codex") if _player else null
	return int(codex.stats.get(stat, 0)) if codex else 0


# --- the clan's big moments

## The clan's banner drops in, large, with a heading and a line under it.
func fanfare(heading: String, line: String) -> void:
	var clan := my_clan()
	if clan.is_empty() or not is_inside_tree() or DisplayServer.get_name() == "headless":
		Events.announcement.emit(heading, line)
		return
	var layer := CanvasLayer.new()
	layer.layer = 128
	layer.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(layer)
	# The world dims for a moment behind it.
	var dim := ColorRect.new()
	dim.color = Color(0.03, 0.02, 0.01, 0.0)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(dim)
	var shade := create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	shade.tween_property(dim, "color:a", 0.5, 0.25)
	shade.tween_interval(3.3)
	shade.tween_property(dim, "color:a", 0.0, 0.6)
	var box := VBoxContainer.new()
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_theme_constant_override("separation", 6)
	layer.add_child(box)
	var banner := BannerView.new(ClanBanner.normalize(clan), 4)
	banner.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	box.add_child(banner)
	var title := UITheme.heading(heading, 30)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_color_override("font_color", Color("f2c14e"))
	title.add_theme_constant_override("outline_size", 8)
	title.add_theme_color_override("font_outline_color", Color(0.06, 0.03, 0.02, 0.95))
	box.add_child(title)
	var words := UITheme.label(line, 17, Color("f4ece0"))
	words.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	words.add_theme_constant_override("outline_size", 6)
	words.add_theme_color_override("font_outline_color", Color(0.06, 0.03, 0.02, 0.95))
	box.add_child(words)
	box.reset_size()
	var view := box.get_viewport_rect().size
	var rest := Vector2((view.x - box.size.x) / 2.0, view.y * 0.12).round()
	box.position = rest - Vector2(0.0, 260.0)
	Audio.play("level_up", -4.0)
	var drop := create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	drop.tween_property(box, "position", rest, 0.55).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	drop.tween_interval(3.2)
	drop.tween_property(box, "modulate:a", 0.0, 0.6)
	drop.tween_callback(layer.queue_free)


# --- the invitation card

func _show_prompt(from: String) -> void:
	if _prompt:
		_prompt.queue_free()
	_prompt = CanvasLayer.new()
	_prompt.layer = 70
	_prompt.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(_prompt)
	var panel := PanelContainer.new()
	panel.theme = UITheme.get_theme()
	panel.add_theme_stylebox_override("panel", UITheme.card("card_selected", 12))
	_prompt.add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	panel.add_child(box)
	box.add_child(UITheme.heading("Party invitation", 18))
	box.add_child(UITheme.label("%s asks you to join their party." % from, 15))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	box.add_child(row)
	var prompt := _prompt
	row.add_child(UITheme.primary_button("Join", func() -> void:
		answer_invite(from, true)
		prompt.queue_free(), 110.0))
	row.add_child(UITheme.button("No thanks", func() -> void:
		answer_invite(from, false)
		prompt.queue_free(), 110.0))
	panel.reset_size()
	panel.position = Vector2((panel.get_viewport_rect().size.x - panel.size.x) / 2.0, 120.0).round()
	get_tree().create_timer(PartyLedger.INVITE_SECONDS, true, false, true).timeout.connect(func() -> void:
		if is_instance_valid(prompt):
			prompt.queue_free())

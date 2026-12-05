class_name SocietyHost
extends Node
## Keeps a world's clans and parties: carries out what players ask (found
## or join a clan, give it experience, invite someone to a party...) and
## tells everyone how things stand. Runs wherever the world is kept: the
## host's game, a dedicated server, or a lone player's game (where it
## answers only that player).

signal changed
## A request was refused (or a party invitation must be shown): for the
## local player only.
signal note_for_me(kind: String, data: Dictionary)

const TIDY_EVERY := 5.0

var clans := ClanLedger.new()
var parties := PartyLedger.new()
## The world's day, for when someone joined a clan.
var day_of: Callable
## The name of this game's own player ("" on a dedicated server).
var local_name := ""

var _tidy_left := TIDY_EVERY
var _known_names: Array = []
var _pin_sent_at: Dictionary = {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if Net.is_host() and Net.referee:
		Net.referee.society = self
	Net.asked.connect(_on_asked)
	Net.roster_changed.connect(_on_roster)


func _process(delta: float) -> void:
	_tidy_left -= delta
	if _tidy_left <= 0.0:
		_tidy_left = TIDY_EVERY
		var before := var_to_str(parties.parties) + var_to_str(parties.invites)
		parties.tidy(_now())
		if var_to_str(parties.parties) + var_to_str(parties.invites) != before:
			_broadcast()


## Everything as it stands, as sent to players.
func snapshot() -> Dictionary:
	return {"clans": clans.clans.duplicate(true), "parties": parties.parties.duplicate(true)}


## A request from a player (by name; `peer` is theirs, 0 for the local one).
func request(kind: String, op: Dictionary, who: String, peer: int = 0) -> String:
	if kind == "party_pin":
		return _share_pin(op, who, peer)
	var problem := ""
	match kind:
		"clan":
			problem = clans.handle(op, who, int(day_of.call()) if day_of.is_valid() else 1)
		"party":
			problem = parties.handle(op, who, _online_names(), _now())
			if problem == "" and str(op.get("op", "")) == "invite":
				_send_invite(str(op.get("to", "")), who)
		_:
			return ""
	# How things stand goes out first, so a "done" lands on the new state.
	# Small, frequent things (experience given, power) do not need telling
	# everyone at once; the next change carries them.
	if problem == "" and (not str(op.get("op", "")) in ["xp", "power"] or kind == "clan" and _level_changed()):
		_broadcast()
	else:
		changed.emit()
	if problem != "":
		_tell(peer, who, "refused", {"text": problem})
	elif str(op.get("op", "")) in ["create", "join", "leave", "kick", "upgrade", "accept", "banner"]:
		_tell(peer, who, "done", {"kind": kind, "op": op.get("op", "")})
	return problem


var _levels_told: Dictionary = {}


func _level_changed() -> bool:
	var changed_any := false
	for id: String in clans.clans:
		var level := int(clans.clans[id]["level"])
		if int(_levels_told.get(id, 0)) != level:
			_levels_told[id] = level
			changed_any = true
	return changed_any


func _on_asked(kind: String, data: Variant, from: int) -> void:
	if not kind in ["clan", "party", "party_pin"] or not data is Dictionary:
		return
	request(kind, data, Net.name_of(from), from)


func party_peers(who: String) -> Array[int]:
	var result: Array[int] = []
	var id := parties.party_of(who)
	if id == "":
		return result
	for member: String in parties.parties[id]["members"]:
		if member != who:
			var peer := _peer_named(member)
			if peer != 0:
				result.append(peer)
	return result


func _share_pin(data: Dictionary, who: String, peer: int) -> String:
	var tile: Variant = data.get("tile")
	var pin_name := str(data.get("name", "Party pin")).replace("\n", " ").replace("\r", " ").strip_edges().left(28)
	var recipients := party_peers(who)
	if recipients.is_empty():
		var problem := "Invite a teammate before sharing a pin."
		_tell(peer, who, "refused", {"text": problem})
		return problem
	if not tile is Vector2i or absi(tile.x) > 2000000 or absi(tile.y) > 2000000:
		return "Invalid map location."
	var now := _now()
	if now - float(_pin_sent_at.get(who, -INF)) < 1.0:
		return "Wait a moment before sharing another pin."
	_pin_sent_at[who] = now
	for recipient in recipients:
		_tell(recipient, Net.name_of(recipient), "party_pin", {"tile": tile, "name": pin_name if pin_name != "" else "Party pin", "from": who})
	_tell(peer, who, "pin_sent", {})
	return ""


func _on_roster() -> void:
	# Whoever left leaves their party; whoever came hears how things stand.
	var names := _online_names()
	for who: String in _known_names:
		if not who in names:
			parties.gone(who)
			_pin_sent_at.erase(who)
	_known_names = names
	_broadcast()


func _broadcast() -> void:
	changed.emit()
	if Net.online() and Net.is_host():
		Net.sync_all("society", snapshot())


func _send_invite(target: String, from: String) -> void:
	if target == local_name and target != "":
		note_for_me.emit("invite", {"from": from})
		return
	var peer := _peer_named(target)
	if peer != 0:
		Net.sync_to(peer, "society_note", {"kind": "invite", "from": from})


func _tell(peer: int, who: String, kind: String, data: Dictionary) -> void:
	if who == local_name and (peer == 0 or peer == Net.my_id()):
		note_for_me.emit(kind, data)
	elif peer != 0:
		var message := data.duplicate()
		message["kind"] = kind
		Net.sync_to(peer, "society_note", message)


func _peer_named(who: String) -> int:
	for peer: int in Net.roster:
		if str(Net.roster[peer].get("name", "")) == who:
			return peer
	return 0


func _online_names() -> Array:
	var names: Array = []
	for peer: int in Net.roster:
		names.append(str(Net.roster[peer].get("name", "")))
	if local_name != "" and not local_name in names:
		names.append(local_name)
	return names


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0

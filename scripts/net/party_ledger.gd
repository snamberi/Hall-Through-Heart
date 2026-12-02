class_name PartyLedger
extends RefCounted
## The parties of a shared game: small groups (up to five) who fight side
## by side. Kept by whoever runs the world; they last while their members
## are in it. Invitations wait until answered or until a minute passes.

const MAX_MEMBERS := 5
const INVITE_SECONDS := 60.0

## id -> {"id", "leader", "members": [names]}
var parties: Dictionary = {}
## invited name -> {"from", "party", "at"}
var invites: Dictionary = {}
var _next := 1


func party_of(who: String) -> String:
	for id: String in parties:
		if who in parties[id]["members"]:
			return id
	return ""


## Carries out a request from `who`. Returns "" when done, else why not.
## `online` is everyone in the world now; `now` the time in seconds.
func handle(op: Dictionary, who: String, online: Array, now: float) -> String:
	var mine := party_of(who)
	match str(op.get("op", "")):
		"invite":
			var target := str(op.get("to", ""))
			if target == who or not target in online:
				return "They are not here."
			if party_of(target) != "" and party_of(target) == mine and mine != "":
				return "They are already in your party."
			if party_of(target) != "":
				return "%s is in another party." % target
			if mine != "" and parties[mine]["leader"] != who:
				return "Only the party's leader can invite."
			if mine != "" and (parties[mine]["members"] as Array).size() >= MAX_MEMBERS:
				return "Your party is full."
			if mine == "":
				mine = str(_next)
				_next += 1
				parties[mine] = {"id": mine, "leader": who, "members": [who]}
			invites[target] = {"from": who, "party": mine, "at": now}
			return ""
		"accept":
			var invite: Dictionary = invites.get(who, {})
			invites.erase(who)
			if invite.is_empty() or now - float(invite["at"]) > INVITE_SECONDS:
				return "That invitation has lapsed."
			var id := str(invite["party"])
			if not parties.has(id):
				return "That party is gone."
			if mine != "":
				_leave(mine, who)
			if (parties[id]["members"] as Array).size() >= MAX_MEMBERS:
				return "That party is full."
			(parties[id]["members"] as Array).append(who)
			return ""
		"decline":
			invites.erase(who)
			return ""
		"leave":
			if mine == "":
				return "You are not in a party."
			_leave(mine, who)
			return ""
		"kick":
			var target := str(op.get("name", ""))
			if mine == "" or parties[mine]["leader"] != who:
				return "Only the party's leader can send someone away."
			if target == who or not target in parties[mine]["members"]:
				return "They are not in your party."
			_leave(mine, target)
			return ""
	return "Unknown request."


## Someone left the world: they leave their party, and their invitations lapse.
func gone(who: String) -> void:
	var mine := party_of(who)
	if mine != "":
		_leave(mine, who)
	invites.erase(who)
	for target: String in invites.keys():
		if invites[target]["from"] == who:
			invites.erase(target)


## Drops parties of one that nobody has joined after their invitations lapsed.
func tidy(now: float) -> void:
	for target: String in invites.keys():
		if now - float(invites[target]["at"]) > INVITE_SECONDS:
			invites.erase(target)
	for id: String in parties.keys():
		var waiting := false
		for target: String in invites:
			if str(invites[target]["party"]) == id:
				waiting = true
		if (parties[id]["members"] as Array).size() <= 1 and not waiting:
			parties.erase(id)


func _leave(id: String, who: String) -> void:
	var party: Dictionary = parties[id]
	(party["members"] as Array).erase(who)
	if (party["members"] as Array).size() <= 1:
		parties.erase(id)
		return
	if party["leader"] == who:
		party["leader"] = party["members"][0]

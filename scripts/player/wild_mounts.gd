class_name WildMounts
extends RefCounted
## The wild herds of the mounts you ride (EnemyDB entries with "tames"):
## ponies and horses on the meadows, sand striders on the dunes, frost elk in
## the snow. They shy from anyone who comes at them fast, so walk up slowly.
##
## Win one over with taming treats: use a treat within reach and it stops to
## eat, unafraid for a few seconds. Each treat builds its trust ("treats" in
## EnemyDB says how many it takes); when it trusts you fully it is yours and
## you are given its whistle, which calls it like any other mount (H).
## Striking it, or riding up to it, undoes the work.

## How close a treat must be held out.
const REACH := 120.0
## How long it stands eating a treat, unafraid of you.
const CALM_SECONDS := 6.0


## The mount (Mount.MOUNTS id) a wild species becomes, or "".
static func mount_of(enemy_id: String) -> String:
	return str(EnemyDB.ENEMIES.get(enemy_id, {}).get("tames", ""))


## Treats it takes to win one of a species over.
static func treats_needed(enemy_id: String) -> int:
	return int(EnemyDB.ENEMIES.get(enemy_id, {}).get("treats", 3))


## The wild mount within reach of the player, nearest first, or null.
static func nearest(player: Player) -> Enemy:
	var best: Enemy = null
	var best_distance := REACH
	for node in player.get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy == null or mount_of(enemy.enemy_id) == "" or enemy.health.is_dead():
			continue
		var distance := enemy.global_position.distance_to(player.global_position)
		if distance < best_distance:
			best_distance = distance
			best = enemy
	return best


## Holds out a treat to a wild mount. Returns "" when it ate the treat (the
## caller takes one from the bag), or why it would not.
static func offer(player: Player, enemy: Enemy) -> String:
	var mount := mount_of(enemy.enemy_id)
	var mount_name: String = Mount.MOUNTS[mount]["name"]
	if not Unlocks.is_open(player, "mounts"):
		return "It shies away. Riding opens at level %d." % Unlocks.level_of("mounts")
	if player.mount_id != "":
		return "It will not come near a rider. Get down first."
	var whistle := mount + "_whistle"
	if player.inventory.count_of(whistle) > 0:
		return "You already have a %s. Let this one run free." % mount_name.to_lower()
	if enemy.frightened():
		enemy.trust = 0
		return "It is too frightened to come near. Let it settle first."
	var need := treats_needed(enemy.enemy_id)
	var item := Item.create(whistle)
	if enemy.trust + 1 >= need and not player.inventory.has_room_for(item):
		return "Make room in your bag for its whistle first."
	enemy.trust += 1
	enemy.calm(CALM_SECONDS, player.global_position)
	var parent := enemy.get_parent()
	Audio.play_creature(enemy.enemy_id, "idle", enemy.global_position, -4.0)
	if enemy.trust < need:
		DamageNumber.spawn_text(parent, enemy.global_position + Vector2(0, -56), "Trust %d / %d" % [enemy.trust, need], Color(1.0, 0.8, 0.9), 12)
		return ""
	# Won over: it is yours, and comes when its whistle calls.
	RingBurst.spawn(parent, enemy.global_position + Vector2(0, -14), Color(1.0, 0.85, 0.6), 60.0)
	enemy.remove_from_group("enemies")
	enemy.queue_free()
	player.inventory.add(item, false)
	Events.announcement.emit("TAMED", "The %s is yours. Use its whistle, or press H, to ride." % mount_name.to_lower())
	Events.codex_event.emit("mounts_tamed", 1)
	SaveGame.request_save()
	return ""

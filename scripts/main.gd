extends Node2D
const GOBLIN_CAMPS := preload("res://scripts/world/goblin_camps.gd")
const BONDS := preload("res://scripts/progression/bonds.gd")
const TRADES := preload("res://scripts/progression/trades.gd")

## Loaded by path, so a game whose script cache predates these still runs.
const SharedWorld := preload("res://scripts/net/net_world.gd")
const DEV_LAB := preload("res://scripts/ui/dev_lab.gd")
const SAVE_TICK := preload("res://scripts/ui/save_tick.gd")

const START_NAME := "the Sanctuary"

## World seed. Leave at 0 to use the saved world, or a new random one if
## there is no save. Set a number to force that world.
@export var world_seed := 0

var _active_seed := 0
## Where the player wakes after dying; INF until they rest somewhere.
var _checkpoint := Vector2.INF
var _checkpoint_name := START_NAME

@onready var _world: World = $World
@onready var _player: Player = $Player
@onready var _spawner: EnemySpawner = $Enemies
@onready var _resources: ResourceSpawner = $Resources
@onready var _day_night: DayNight = $DayNight
@onready var _instances: Instances = $Instances
@onready var _structures: Structures = $Structures
@onready var _loot: Node2D = $Loot
@onready var _cinematic: CanvasLayer = $Cinematic
## Where the last boss fell, for its killing-blow shot.
var _boss_fell_at := Vector2.INF
@onready var _hud: CanvasLayer = $HUD
@onready var _menus: CanvasLayer = $Menus
@onready var _debug_hud: CanvasLayer = $DebugHUD


func _ready() -> void:
	Difficulty.hardcore = bool(SaveGame.get_section("meta").get("hardcore", false))
	Difficulty.current = "insane" if Difficulty.hardcore else str(SaveGame.get_section("meta").get("difficulty", "normal"))
	_active_seed = world_seed
	if _active_seed == 0:
		_active_seed = int(SaveGame.get_section("world").get("seed", 0))
	if _active_seed == 0:
		_active_seed = int(randi())
	var saved_world := SaveGame.get_section("world")
	var visiting: bool = Net.is_guest() and SaveGame.guest
	if visiting:
		# Someone else's world: their seed, their rules, their hour.
		_active_seed = int(Net.world.get("seed", _active_seed))
		# Never hardcore as a guest: a death in someone else's world must not
		# delete the visitor's own (a server's permadeath bars them instead).
		Difficulty.hardcore = false
		Difficulty.current = str(Net.world.get("difficulty", "normal"))
		saved_world = {"day": int(Net.world.get("day", 1)), "time": float(Net.world.get("time", 0.3))}
	_day_night.day = maxi(int(saved_world.get("day", 1)), 1)
	_day_night.time = clampf(float(saved_world.get("time", _day_night.time)), 0.0, 0.999)
	_day_night.setup(_player)
	SaveGame.register("world", self)
	# A picture of the world now and then, for the save list.
	var picture := WorldPicture.new()
	picture.name = "WorldPicture"
	add_child(picture)
	picture.setup(_player, _menus)

	var stones := Waystones.new()
	stones.name = "Waystones"
	add_child(stones)
	stones.setup(_world, _player)
	var hunts := TreasureMaps.new()
	hunts.name = "TreasureMaps"
	add_child(hunts)
	hunts.setup(_world, _player)
	_world.setup(_active_seed)
	_instances.setup(_player, _world, _spawner, _loot)
	_structures.setup(_world, _player, _spawner, _loot, _instances)
	# The Sky Shrine's trial, where flight is won.
	var trial := FlightTrial.new()
	trial.name = "FlightTrial"
	add_child(trial)
	trial.setup(_player, _instances, _world, _spawner)
	# The shrine-keepers' puzzle halls, under the hidden shrines.
	var shrines := HiddenShrines.new()
	shrines.name = "HiddenShrines"
	add_child(shrines)
	shrines.setup(_player, _instances, _world)
	# Saint Lull's House for Foundlings, out in the wheat.
	var lull := SaintLull.new()
	lull.name = "SaintLull"
	add_child(lull)
	lull.setup(_player, _world, _instances, _spawner, _day_night)
	# The monsters' factions and what they have learned of the player.
	var factions := Factions.new()
	factions.name = "Factions"
	add_child(factions)
	factions.setup(_day_night)
	# The world's memory of what was done in it (trails, clearings, scars).
	var memory := WorldMemory.new()
	memory.name = "WorldMemory"
	add_child(memory)
	memory.setup(_player, _world)
	if saved_world.has("checkpoint"):
		var point: Array = saved_world["checkpoint"]
		_checkpoint = Vector2(point[0], point[1])
		_checkpoint_name = str(saved_world.get("checkpoint_name", START_NAME))
	Events.checkpoint_set.connect(func(at: Vector2, place: String) -> void:
		_checkpoint = at
		_checkpoint_name = place
		SaveGame.request_save()
	)
	var buildings: Buildings = $Buildings
	buildings.setup(_player, _instances)
	$Builder.setup(buildings, _player)
	var pets := Pets.new()
	pets.name = "Pets"
	add_child(pets)
	pets.setup(_player)
	_player.pets = pets
	var codex := Codex.new()
	codex.name = "Codex"
	add_child(codex)
	codex.setup(_player)
	var book := QuestBook.new()
	book.name = "QuestBook"
	add_child(book)
	book.setup(_player)
	# The Handbook's pages and which have been read (its screen is a menu).
	var handbook := Handbook.new()
	handbook.name = "Handbook"
	add_child(handbook)
	handbook.setup(_player)
	var errands := Errands.new()
	errands.name = "Errands"
	add_child(errands)
	errands.setup(_player)
	var trades: Node = TRADES.new()
	trades.name = "Trades"
	_player.add_child(trades)
	_player.trades = trades
	SaveGame.register("trades", trades)
	trades.setup(_player)
	var bonds: Node = BONDS.new()
	bonds.name = "Bonds"
	add_child(bonds)
	bonds.setup(_player)
	SaveGame.register("bonds", bonds)
	var settlers := Settlers.new()
	settlers.name = "Settlers"
	add_child(settlers)
	settlers.setup(_player, buildings)
	# One upgrade track fed by everything above (see Heartline).
	var heartline := Heartline.new()
	heartline.name = "Heartline"
	add_child(heartline)
	heartline.setup(_player, codex)
	# The Museum of the Wilds: finds given at any village's hall (see Museum).
	var museum := Museum.new()
	museum.name = "Museum"
	add_child(museum)
	museum.setup(_player, codex)
	var raids := Raids.new()
	raids.name = "Raids"
	add_child(raids)
	raids.setup(_player, settlers, _spawner, _world, _day_night)
	# Your town of Named monsters, by your home.
	var town := MonsterTown.new()
	town.name = "MonsterTown"
	add_child(town)
	town.setup(_player, settlers, _day_night)
	_day_night.day_changed.connect(func(day: int) -> void:
		buildings.dry_plots(day)
		settlers.morning()
		settlers.welcome_newcomer(day)
	)
	Events.recall_requested.connect(func() -> void:
		var problem := buildings.recall_problem()
		if problem != "":
			Events.announcement.emit("", problem)
		else:
			buildings.recall()
	)
	Events.dismantle_requested.connect(func() -> void:
		var problem := buildings.dismantle_nearest()
		if problem != "" and problem != "Nothing of yours within reach.":
			Events.announcement.emit("", problem)
	)
	var bounties := Bounties.new()
	bounties.name = "Bounties"
	add_child(bounties)
	bounties.setup(_world, _player, _spawner)
	var festivals := Festivals.new()
	festivals.name = "Festivals"
	add_child(festivals)
	festivals.setup(_player, _day_night)
	# The blood moon's own hunt: the Crimson Host, and its Herald.
	var blood_hunt := BloodHunt.new()
	blood_hunt.name = "BloodHunt"
	add_child(blood_hunt)
	blood_hunt.setup(_player, _spawner, _world, _day_night, raids, _loot)
	# From 1175: the eight great bosses' echoes, and their keys (EightEchoes).
	var boss_echoes := EightEchoes.new()
	boss_echoes.name = "EightEchoes"
	add_child(boss_echoes)
	boss_echoes.setup(_player, _spawner, _world, _loot)
	var deep := HeartDeep.new()
	deep.name = "HeartDeep"
	add_child(deep)
	deep.setup(_player, _instances, _spawner)
	var projects := VillageProjects.new()
	projects.name = "VillageProjects"
	add_child(projects)
	$Villages.setup(_world)
	var camps: Node2D = GOBLIN_CAMPS.new()
	camps.name = "GoblinCamps"
	camps.y_sort_enabled = true
	add_child(camps)
	camps.setup(_world)
	var unlock_card := UnlockCard.new()
	unlock_card.name = "UnlockCard"
	add_child(unlock_card)
	unlock_card.setup(_player)
	# What was added to the game since this world was last played.
	var whats_new := WhatsNew.new()
	whats_new.name = "WhatsNew"
	add_child(whats_new)
	whats_new.setup()
	# Lighter graphics, offered once if the game keeps running slowly.
	var perf_helper := PerfHelper.new()
	perf_helper.name = "PerfHelper"
	add_child(perf_helper)
	# Big pictures not needed at once load on worker threads from here.
	Flora.warm_up()
	MenuWheel.warm_up()
	var roots := Heartroots.new()
	roots.name = "Heartroots"
	roots.y_sort_enabled = true
	add_child(roots)
	roots.setup(_world, _player, _day_night)
	var oaths := Oaths.new()
	oaths.name = "Oaths"
	add_child(oaths)
	oaths.setup(_world, _player, _day_night)
	var caravans := Caravans.new()
	caravans.name = "Caravans"
	caravans.y_sort_enabled = true
	add_child(caravans)
	caravans.setup(_world, _player, _day_night, _spawner)
	$Exploration.setup(_player, _world)
	_resources.setup(_world)
	$Atmosphere.setup(_player, _world, _day_night)
	var heart := Heartbeat.new()
	heart.name = "Heartbeat"
	add_child(heart)
	move_child(heart, $Atmosphere.get_index() + 1)
	heart.setup(_player)
	# Only the world round the player thinks and moves (graphics settings).
	var active := ActiveArea.new()
	active.name = "ActiveArea"
	add_child(active)
	active.setup(_player)
	var bloom := Bloom.new()
	bloom.name = "Bloom"
	add_child(bloom)
	var ambience := Ambience.new()
	ambience.name = "Ambience"
	add_child(ambience)
	var feel := FeelFX.new()
	add_child(feel)
	feel.setup(_player)
	# The hit streak, on the right of the screen.
	var combo := ComboMeter.new()
	combo.name = "ComboMeter"
	add_child(combo)
	combo.setup(_player)
	ambience.setup(_player, _world, _day_night)
	var life := AmbientLife.new()
	life.name = "AmbientLife"
	add_child(life)
	life.setup(_player, _world, _day_night)
	# A full stomach and an empty one.
	var hunger := Hunger.new()
	hunger.name = "Hunger"
	_player.add_child(hunger)
	_player.hunger = hunger
	hunger.setup(_player)
	# A bag nearly full, and a pinned recipe ready to make.
	var heads_up := HeadsUp.new()
	heads_up.name = "HeadsUp"
	add_child(heads_up)
	heads_up.setup(_player)
	# Rest by a fire; a grave where you fell.
	var fire_rest := FireRest.new()
	fire_rest.name = "FireRest"
	add_child(fire_rest)
	fire_rest.setup(_player, _day_night)
	var grave := DeathGrave.new()
	grave.name = "DeathGrave"
	add_child(grave)
	grave.setup(_player)
	# A small tick in the corner each time the game saves.
	var save_tick := SAVE_TICK.new()
	save_tick.name = "SaveTick"
	add_child(save_tick)
	var steps := Footsteps.new()
	steps.name = "Footsteps"
	_player.add_child(steps)
	steps.setup(_player, _world)
	var ground_fx := GroundFX.new()
	ground_fx.name = "GroundFX"
	add_child(ground_fx)
	ground_fx.setup(_player, _world, _day_night)
	# What fights leave on the ground.
	var marks := FightMarks.new()
	marks.name = "FightMarks"
	add_child(marks)
	marks.setup(_player)
	# The wind made visible, and the year turning.
	var wind_fx := WindFX.new()
	wind_fx.name = "WindFX"
	add_child(wind_fx)
	wind_fx.setup(_player, _world, _day_night)
	# What stands by still water, held upside down in it.
	var reflections := Reflections.new()
	reflections.name = "Reflections"
	add_child(reflections)
	reflections.setup(_player, _world, ground_fx)
	$Npcs.setup(_world)
	var villages: Villages = $Villages
	_world.levelled = func(cell: Vector2i) -> bool: return _structures.is_reserved(cell) or villages.is_built_up(cell)
	_world.level_to = func(cell: Vector2i) -> int: return _structures.ground_level(cell)
	_place_player_at_start()
	if saved_world.has("position"):
		# Carry on from where the game was left.
		var left: Array = saved_world["position"]
		var cell := _world.generator.find_walkable_near(_world.world_to_cell(Vector2(left[0], left[1])))
		var resume := Vector2(left[0], left[1]) if cell == _world.world_to_cell(Vector2(left[0], left[1])) else _world.cell_to_world(cell)
		_player.global_position = resume
		_player.reset_physics_interpolation()
		_player.camera.reset_smoothing()
		_world.load_around_now(resume)
	if visiting and Net.world.get("spawn") is Vector2:
		# Wake beside the host.
		var near: Vector2 = Net.world["spawn"] + Vector2(48, 24)
		var spot := _world.cell_to_world(_world.generator.find_walkable_near(_world.world_to_cell(near)))
		_player.global_position = spot
		_player.reset_physics_interpolation()
		_player.camera.reset_smoothing()
		_world.load_around_now(spot)
	_world.target = _player
	_spawner.setup(_world, _player)
	_loot.setup(_player)
	_hud.setup(_player)
	# Arrows at the screen's edge, monster cards and the damage meter.
	var overlay := OverlayHUD.new()
	overlay.name = "OverlayHUD"
	add_child(overlay)
	overlay.setup(_player)
	# Photo mode, and the log of what was said and seen.
	var photo := PhotoMode.new()
	photo.name = "PhotoMode"
	add_child(photo)
	photo.setup(_player)
	var chronicle := Chronicle.new()
	chronicle.name = "Chronicle"
	add_child(chronicle)
	# The Heart's voice and your own, over the screen.
	var voices := Voices.new()
	voices.name = "Voices"
	add_child(voices)
	voices.setup(_player)
	# The Maw: remnants to devour, and the Echoes they give.
	var echoes := Echoes.new()
	echoes.name = "Echoes"
	add_child(echoes)
	echoes.setup(_player)
	# The Pact, its gates, and a Shade Sovereign's shadows.
	var pact := ThePact.new()
	pact.name = "ThePact"
	add_child(pact)
	pact.setup(_player, _world, _instances, _spawner, _day_night)
	var gates := Gates.new()
	gates.name = "Gates"
	add_child(gates)
	gates.setup(_player, _world, _instances, _spawner, _day_night, _loot)
	var shadows := Shadows.new()
	shadows.name = "Shadows"
	add_child(shadows)
	shadows.setup(_player, pact)
	# What the player's race does that no other can.
	var race_traits := RaceTraits.new()
	race_traits.name = "RaceTraits"
	add_child(race_traits)
	race_traits.setup(_player, _day_night)
	# What a Necromancer raises and a Spellcaster conjures.
	var summons := Summons.new()
	summons.name = "Summons"
	_player.add_child(summons)
	summons.setup(_player)
	# Your presence, let loose.
	var aura := DreadAura.new()
	aura.name = "DreadAura"
	_player.add_child(aura)
	aura.setup(_player)
	# Thumbs on a phone.
	var touch := TouchControls.new()
	touch.name = "TouchControls"
	add_child(touch)
	touch.setup(_player)
	# Playing together over the network.
	var party := Party.new()
	party.name = "Party"
	add_child(party)
	party.setup(_player, _day_night, _instances)
	# Clans and parties (their keeper runs here unless this is a guest).
	var clans := Clans.new()
	clans.name = "Clans"
	add_child(clans)
	clans.setup(_player, _day_night)
	if Net.online():
		# The shared world: monsters, drops, chests and gathering in step.
		var shared := SharedWorld.new()
		shared.name = "NetWorld"
		shared.setup(_player, _spawner, _loot, _instances, _structures, _resources)
		add_child(shared)
	_menus.setup(_player)
	# The guided first minutes of a new world (after the menus, which it
	# watches).
	var tutorial := Tutorial.new()
	tutorial.name = "Tutorial"
	add_child(tutorial)
	tutorial.setup(_player)
	# Before it, a look round the screen and the Menu (after the tutorial,
	# so it can tell a new world, and so its keys come first).
	var tour := ScreenTour.new()
	tour.name = "ScreenTour"
	add_child(tour)
	tour.setup(_player)
	_debug_hud.setup(_world, _player)
	# Dev mode's command console ("/").
	var console := DevConsole.new()
	console.name = "DevConsole"
	add_child(console)
	console.setup(self)
	# Dev mode's test panel (F9): spawn, travel, animations, moves, speed
	# and balance at a click.
	var lab: CanvasLayer = DEV_LAB.new()
	lab.name = "DevLab"
	add_child(lab)
	lab.call("setup", self)
	_player.died.connect(_on_player_died)
	# Before a boss fight, a save: dying in it never costs the walk there.
	Events.boss_engaged.connect(func(_boss: Node) -> void: SaveGame.request_save())
	# A save that couldn't be read was swapped for its newest backup: say so once.
	if SaveGame.recovered_note != "":
		var recovered := SaveGame.recovered_note
		SaveGame.recovered_note = ""
		get_tree().create_timer(3.0).timeout.connect(func() -> void: Events.announcement.emit("Save recovered", recovered))
	# Bosses arrive and fall as moments: bars, slow time, a name on a card.
	Events.boss_engaged.connect(func(boss: Node) -> void:
		var enemy := boss as Enemy
		if enemy == null:
			return
		if enemy.boss_id != "":
			Enemy.begin_duel(enemy)
		var title := str(BossDB.BOSSES[enemy.boss_id]["name"]) if BossDB.BOSSES.has(enemy.boss_id) else str(EnemyDB.ENEMIES.get(enemy.enemy_id, {}).get("name", "A great foe"))
		if enemy.echo:
			title = enemy.display_name
		var words := str(BossDB.BOSSES[enemy.boss_id].get("epithet", "")) if BossDB.BOSSES.has(enemy.boss_id) else ""
		if words == "":
			words = str(Codex.LORE.get(enemy.enemy_id, "It has waited for you."))
		# Remember where it falls, so the killing blow can be framed there.
		enemy.died.connect(func(dead: Enemy) -> void: _boss_fell_at = dead.global_position, CONNECT_ONE_SHOT)
		_cinematic.play_boss_intro(_player, enemy, title, words))
	Events.boss_defeated.connect(func(boss_id: String) -> void:
		# The Heart's fall plays its own ending.
		if BossDB.BOSSES.get(boss_id, {}).get("finale", false):
			return
		var at := _boss_fell_at
		_boss_fell_at = Vector2.INF
		_cinematic.play_boss_fall(str(BossDB.BOSSES[boss_id]["name"]) if BossDB.BOSSES.has(boss_id) else boss_id.capitalize(), _player, at))
	# A new act of the story: its name and a line, set out on a card.
	Events.level_up.connect(func(level: int) -> void:
		var act := Unlocks.act_of(level)
		if level > 1 and int(act["from"]) == level:
			_cinematic.play_act_card(str(act["name"]), str(act.get("story", act.get("text", "")))))
	# The first sight of a land or a landmark: the camera lingers on it.
	Events.first_sight.connect(func(sight: String, at: Vector2) -> void:
		_cinematic.play_first_sight(_player, sight, at))


func save_data() -> Dictionary:
	var data := {"seed": _active_seed, "day": _day_night.day, "time": _day_night.time}
	if _checkpoint != Vector2.INF:
		data["checkpoint"] = [_checkpoint.x, _checkpoint.y]
		data["checkpoint_name"] = _checkpoint_name
	# Where the player stands, so they come back to the same spot; from
	# inside a cave or house, the place they went in.
	if not _player.is_dead():
		var at := _instances.return_position() if _instances.is_inside() else _player.global_position
		data["position"] = [at.x, at.y]
	return data


func load_data(_data: Dictionary) -> void:
	pass  # The seed is read in _ready, before the world is built.


## Puts the player where they wake: the last place they rested, or the
## Sanctuary. Brings them out of any cave or interior first.
func _place_player_at_start() -> void:
	var spawn := _checkpoint
	if spawn == Vector2.INF:
		spawn = _world.cell_to_world(_world.generator.find_walkable_near(Vector2i.ZERO))
	if _instances.is_inside():
		_instances.leave(spawn)
	_player.global_position = spawn
	_player.reset_physics_interpolation()
	_player.camera.reset_smoothing()
	_world.load_around_now(_player.global_position)


## Sends the player back to where they last rested (the Homeward relic).
func send_home() -> void:
	_place_player_at_start()


func _on_player_died(xp_lost: int) -> void:
	if Difficulty.hardcore:
		# One life: the world ends with it.
		var slot := SaveGame.slot_id
		# Their name goes on the memorial wall on the title screen.
		Memorial.remember(_player, _day_night.day)
		SaveGame.enabled = false
		await _cinematic.play_death(_player, _hud.show_hardcore_death.bind(_day_night.day))
		await get_tree().create_timer(2.5, true, false, true).timeout
		SaveGame.delete_slot(slot)
		SaveGame.enabled = true
		get_tree().paused = false
		get_tree().change_scene_to_file("res://scenes/menu.tscn")
		return
	await _cinematic.play_death(_player, _hud.show_death.bind(xp_lost, _checkpoint_name))
	_place_player_at_start()
	_hud.hide_death()
	await _cinematic.play_rebirth(_player)


## Everything listening to the global event hubs belongs to this scene, so
## drop those connections when the scene goes (back to the title screen, or
## a new game) rather than leave them pointing at freed nodes.
func _exit_tree() -> void:
	for hub: Object in [Events, GameSettings]:
		for signal_info in hub.get_signal_list():
			for connection in hub.get_signal_connection_list(signal_info["name"]):
				hub.disconnect(signal_info["name"], connection["callable"])

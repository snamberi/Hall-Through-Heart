class_name DayNight
extends CanvasModulate
## The passing of days. Tints the whole world through dawn, day, dusk, and
## night, and gives the player a pool of light after dark.

signal day_changed(day: int)

## Real seconds in one full day.
const DAY_SECONDS := 600.0
## Colour of the world at points through the day (0 = midnight, 0.5 = noon).
const SKY: Array[Array] = [
	[0.0, Color(0.28, 0.32, 0.52)], [0.2, Color(0.3, 0.34, 0.54)], [0.27, Color(0.85, 0.66, 0.62)],
	[0.34, Color(1.0, 0.98, 0.94)], [0.68, Color(1.0, 0.98, 0.94)], [0.76, Color(0.95, 0.62, 0.48)],
	[0.84, Color(0.34, 0.36, 0.58)], [1.0, Color(0.28, 0.32, 0.52)],
]
const PHASES: Array[Array] = [[0.22, "Night"], [0.32, "Dawn"], [0.45, "Morning"], [0.58, "Midday"], [0.7, "Afternoon"], [0.82, "Dusk"], [1.0, "Night"]]

## True through a blood moon night: more monsters, more Elites, more loot.
static var blood_moon := false
## One night in this many (after the third day) may be a blood moon.
const BLOOD_MOON_ODDS := 5
const BLOOD_SKY := Color(0.62, 0.22, 0.24)

## Days start at 1. `time` runs 0 to 1 through the day; a new game starts in the morning.
var day := 1
var time := 0.36
## Indoors the light is steady whatever the hour.
var indoors := false
## How dark the place the player is inside is: 0 for a lit house, near 1
## for a cave, where only torches and glowing things show the way.
var cave_dark := 0.0
## A torch burns this long once lit.
const TORCH_SECONDS := 240.0
## Seconds of torchlight left.
var torch_left := 0.0

var _player: Player
var _world: World
## How the land underfoot colours the light: snowfields bright and cool,
## the Ashen Waste dim and grey, cinders warm, the void violet, deep woods
## green-shaded. Multiplies the sky.
const BIOME_LIGHT := {
	TerrainTiles.Type.SNOW: Color(1.07, 1.1, 1.16), TerrainTiles.Type.FROSTPINE: Color(1.02, 1.05, 1.11),
	TerrainTiles.Type.PEAK: Color(1.08, 1.1, 1.15), TerrainTiles.Type.ASH: Color(0.86, 0.84, 0.83),
	TerrainTiles.Type.CINDER: Color(0.98, 0.84, 0.74), TerrainTiles.Type.VOIDSCAR: Color(0.86, 0.8, 0.98),
	TerrainTiles.Type.BOG: Color(0.9, 0.95, 0.86), TerrainTiles.Type.FUNGAL: Color(0.93, 0.86, 0.97),
	TerrainTiles.Type.DARK_GRASS: Color(0.88, 0.94, 0.88), TerrainTiles.Type.TAR: Color(0.82, 0.8, 0.82),
	TerrainTiles.Type.SAND: Color(1.06, 1.02, 0.94), TerrainTiles.Type.SALT: Color(1.06, 1.05, 1.03),
	TerrainTiles.Type.CRIMSON: Color(0.98, 0.86, 0.88),
}
var _biome := Color.WHITE
var _biome_target := Color.WHITE
var _biome_tile := -1
var _biome_check := 0.0

var _light: PointLight2D
## Brightness left from the last lightning strike, 0 to 1.
var _lightning := 0.0


func setup(player: Player) -> void:
	_player = player
	var gradient := Gradient.new()
	gradient.set_color(0, Color(1.0, 0.9, 0.7, 1.0))
	gradient.set_color(1, Color(1.0, 0.9, 0.7, 0.0))
	var texture := GradientTexture2D.new()
	texture.gradient = gradient
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1.0, 0.5)
	texture.width = 256
	texture.height = 256
	_light = PointLight2D.new()
	_light.texture = texture
	_light.texture_scale = 2.4
	_light.position = Vector2(0, -14)
	player.add_child(_light)
	_apply()


func _process(delta: float) -> void:
	var was_night := is_night()
	time += delta / DAY_SECONDS
	if time >= 1.0:
		time -= 1.0
		day += 1
		day_changed.emit(day)
	_lightning = maxf(_lightning - delta * 2.2, 0.0)
	_burn_torch(delta)
	_read_biome(delta)
	var night := is_night()
	if night != was_night and not indoors and not blood_moon_tonight():
		if night:
			Events.announcement.emit("NIGHT FALLS", "Monsters grow bolder. Light a torch, or sleep in a bed till dawn")
		else:
			Events.announcement.emit("DAWN", "Day %d" % day)
	if night and not was_night and not indoors:
		blood_moon = blood_moon_tonight()
		if blood_moon:
			Events.announcement.emit("A BLOOD MOON RISES", "Monsters swarm in greater numbers, and drop richer spoils")
			Audio.play("level_up", -4.0, 0.0)
	elif not night and was_night and blood_moon:
		blood_moon = false
		Events.announcement.emit("THE BLOOD MOON SETS", "")
		Events.codex_event.emit("blood_moons", 1)
	_apply()


## Whether tonight is a blood moon: decided by the day number, so it is the
## same if the game is reloaded.
func blood_moon_tonight() -> bool:
	if day < 3:
		return false
	var night_of := day if time > 0.5 else day - 1
	return posmod(hash(night_of * 7919 + 17), BLOOD_MOON_ODDS) == 0


## How dark it is around the player, wherever they are: the night outside,
## or the black of a cave.
func gloom() -> float:
	return cave_dark if indoors else darkness()


## In the dark, a torch from the bag is lit by itself and burns down.
func _burn_torch(delta: float) -> void:
	torch_left = maxf(torch_left - delta, 0.0)
	if torch_left > 0.0 or _player == null or _player.is_dead() or gloom() < 0.5:
		return
	if _player.inventory.take("torch", 1):
		torch_left = TORCH_SECONDS
		_player.buffs.add("torchlight", "Torchlight", TORCH_SECONDS, {})
		DamageNumber.spawn_text(_player.get_parent(), _player.global_position + Vector2(0, -50), "You light a torch", Color(1.0, 0.8, 0.45), 13)
		Audio.play("pickup", -10.0, 0.2)


## A lightning strike lights up the whole land for a moment.
func lightning(strength: float) -> void:
	_lightning = maxf(_lightning, strength)


## How dark it is: 0 in full daylight, 1 in the dead of night.
func darkness() -> float:
	return 0.0 if indoors else clampf(1.0 - (_sky().r - 0.28) / 0.72, 0.0, 1.0)


func is_night() -> bool:
	return darkness() > 0.6


## Whether it is night out there, even while the player is indoors.
func is_night_outside() -> bool:
	return clampf(1.0 - (_sky().r - 0.28) / 0.72, 0.0, 1.0) > 0.6


## The hour of the day as "HH:MM" (midnight at 0).
func clock() -> String:
	var minutes := int(time * 24.0 * 60.0) % (24 * 60)
	@warning_ignore("integer_division")
	return "%02d:%02d" % [minutes / 60, minutes % 60]


func phase() -> String:
	for entry in PHASES:
		if time < entry[0]:
			return entry[1]
	return "Night"


func _sky() -> Color:
	for index in SKY.size() - 1:
		if time <= SKY[index + 1][0]:
			var span: float = SKY[index + 1][0] - SKY[index][0]
			return (SKY[index][1] as Color).lerp(SKY[index + 1][1], (time - SKY[index][0]) / span)
	return SKY[0][1]


func _read_biome(delta: float) -> void:
	_biome_check -= delta
	if _biome_check <= 0.0 and _player:
		_biome_check = 0.5
		if _world == null:
			_world = _player.get_parent().get_node_or_null("World")
		if _world and not indoors:
			_biome_tile = _world.tile_type_at_position(_player.global_position)
			_biome_target = BIOME_LIGHT.get(_biome_tile, Color.WHITE)
	# Crossing into new land, the light shifts over a few seconds.
	_biome = _biome.lerp(_biome_target, minf(1.0, delta * 0.5))


func _apply() -> void:
	var sky := _sky()
	if blood_moon:
		sky = sky.lerp(BLOOD_SKY, darkness() * 0.7)
	# The land's own light, softer at night, except on snow, which holds
	# the moonlight.
	var snowy := _biome_tile in [TerrainTiles.Type.SNOW, TerrainTiles.Type.FROSTPINE, TerrainTiles.Type.PEAK]
	# In daylight, use the biome as a subtle tint rather than a dark filter.
	# Snow keeps its reflected light; night retains its existing tint.
	var biome := Color.WHITE.lerp(_biome, 1.0 if snowy else lerpf(0.35, 0.55, darkness()))
	sky = Color(sky.r * biome.r, sky.g * biome.g, sky.b * biome.b)
	color = Color(0.82, 0.8, 0.78).lerp(Color(0.07, 0.075, 0.12), cave_dark) if indoors else sky.lerp(Color(0.95, 0.97, 1.0), _lightning)
	SunShadow.update(time, darkness(), indoors, _lightning)
	if _player:
		SunShadow.update_lights(get_tree(), _player.global_position, clampf(gloom() * 1.4, 0.0, 1.0))
	if _light:
		var dark := gloom()
		if torch_left > 0.0 and dark > 0.2:
			# Torchlight: wide, warm, and never quite still.
			var t := Time.get_ticks_msec() / 1000.0
			var flicker := sin(t * 9.0) * 0.45 + sin(t * 23.0 + 1.3) * 0.25 + sin(t * 3.1) * 0.5
			# The last seconds gutter.
			var dying := clampf(torch_left / 12.0, 0.35, 1.0)
			_light.energy = (1.1 + flicker * 0.07) * dying
			_light.texture_scale = ((1.55 if indoors else 1.8) + flicker * 0.03) * (0.7 + 0.3 * dying)
			_light.color = Color(1.0, 0.8, 0.52)
		elif dark > 0.2 and _player and _player.trinkets and _player.trinkets.has_power("night_eyes"):
			# Night Eyes (the Hunter's Circlet): a wide, cool sight.
			_light.energy = 0.95
			_light.texture_scale = 2.3 if indoors else 2.6
			_light.color = Color(0.72, 0.9, 0.86)
		elif indoors:
			# Without a torch, a cave shows little more than arm's reach.
			_light.energy = lerpf(0.55, 0.5, cave_dark)
			_light.texture_scale = lerpf(2.4, 0.62, cave_dark)
			_light.color = Color(1.0, 0.9, 0.7).lerp(Color(0.7, 0.78, 1.0), cave_dark)
		else:
			# Snow throws the glow wider; ash and cinders warm it.
			_light.energy = dark * 0.6
			_light.texture_scale = 1.45 if snowy else 1.15
			_light.color = Color(0.86, 0.92, 1.0) if snowy else Color(1.0, 0.86, 0.72) if _biome_tile in [TerrainTiles.Type.ASH, TerrainTiles.Type.CINDER] else Color(0.8, 0.86, 1.0)
		_light.enabled = _light.energy > 0.02

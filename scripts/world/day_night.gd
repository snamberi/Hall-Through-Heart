class_name DayNight
extends CanvasModulate
## The passing of days. Tints the whole world through dawn, day, dusk, and
## night, and gives the player a pool of light after dark.

signal day_changed(day: int)

## Night falls at half past seven in the evening and lifts at half past
## five in the morning (as fractions of the day, 0 = midnight).
const NIGHT_START := 19.5 / 24.0
const NIGHT_END := 5.5 / 24.0
## Real seconds of daylight, dawn to dusk, and of an ordinary night.
const DAYLIGHT_SECONDS := 720.0
const NIGHT_SECONDS := 720.0
## A blood moon night is twice as long: a slow, red ordeal.
const BLOOD_NIGHT_SECONDS := 1440.0
## Real seconds in one ordinary full day (a blood moon adds twelve minutes).
const DAY_SECONDS := DAYLIGHT_SECONDS + NIGHT_SECONDS
## Colour of the world at points through the day (0 = midnight, 0.5 = noon).
## The colours are joined by a smooth curve, so there are no sudden turns:
## a deep blue night, a violet blue hour, a rosy then golden sunrise, plain
## daylight, a golden hour, an orange sunset, and a violet dusk.
const SKY: Array[Array] = [
	[0.0, Color(0.27, 0.31, 0.52)], [0.16, Color(0.29, 0.33, 0.55)], [0.205, Color(0.4, 0.41, 0.63)],
	[NIGHT_END, Color(0.57, 0.5, 0.64)], [0.26, Color(0.9, 0.7, 0.6)], [0.3, Color(1.0, 0.89, 0.77)],
	[0.36, Color(1.0, 0.98, 0.94)], [0.5, Color(1.0, 0.99, 0.96)], [0.66, Color(1.0, 0.97, 0.92)],
	[0.73, Color(1.0, 0.86, 0.7)], [0.775, Color(0.95, 0.6, 0.46)], [NIGHT_START, Color(0.57, 0.44, 0.6)],
	[0.85, Color(0.36, 0.37, 0.6)], [0.92, Color(0.29, 0.33, 0.55)], [1.0, Color(0.27, 0.31, 0.52)],
]
const PHASES: Array[Array] = [[NIGHT_END, "Night"], [0.32, "Dawn"], [0.45, "Morning"], [0.58, "Midday"], [0.7, "Afternoon"], [NIGHT_START, "Dusk"], [1.0, "Night"]]

## True through a blood moon night while the player is out under it: more
## monsters, more Elites, more loot.
static var blood_moon := false
## One night in this many (after the third day) may be a blood moon.
const BLOOD_MOON_ODDS := 5
const BLOOD_SKY := Color(0.62, 0.22, 0.24)
## Seconds for the red of a blood moon to seep in, or drain away at dawn.
const BLOOD_FADE_SECONDS := 25.0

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
## How much of the blood moon's red is in the sky, 0 to 1. Eases in and
## out, so the sky turns red slowly rather than all at once.
var _blood := 0.0
## Whether tonight's blood moon is up outside, whether or not the player is
## indoors: going into a house and out again does not end it or raise it
## anew.
var _blood_night := false
## Whether the player has been told tonight's blood moon has risen.
var _blood_told := false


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
	var next := advance(day, time, delta)
	time = next[1]
	if next[0] != day:
		day = next[0]
		day_changed.emit(day)
	_lightning = maxf(_lightning - delta * 2.2, 0.0)
	_blood = move_toward(_blood, 1.0 if blood_moon else 0.0, delta / BLOOD_FADE_SECONDS)
	_burn_torch(delta)
	_read_biome(delta)
	var night := is_night()
	if night != was_night and not indoors and not blood_moon_tonight():
		if night:
			Events.announcement.emit("NIGHT FALLS", "Monsters grow bolder. Light a torch, or sleep in a bed till dawn")
		else:
			Events.announcement.emit("DAWN", "Day %d" % day)
	_track_blood_moon()
	_apply()


## The blood moon rises at nightfall and sets at dawn, outside, whatever
## the player is doing. Its effects hold while the player is out under it;
## they are told once when it rises, and once when it sets.
func _track_blood_moon() -> void:
	var out := is_night_outside()
	if out and not _blood_night and blood_moon_tonight():
		_blood_night = true
	elif not out and _blood_night:
		_blood_night = false
		if _blood_told:
			_blood_told = false
			Events.announcement.emit("THE BLOOD MOON SETS", "")
			Events.codex_event.emit("blood_moons", 1)
	blood_moon = _blood_night and not indoors
	if blood_moon and not _blood_told:
		_blood_told = true
		Events.announcement.emit("A BLOOD MOON RISES", "Monsters swarm and drop richer spoils, and a Crimson Host gathers in the dark")
		Audio.play("level_up", -4.0, 0.0)


## Whether tonight's blood moon is up outside, even while the player is
## indoors (where its effects rest): from nightfall until it sets at dawn.
func blood_night() -> bool:
	return _blood_night


## Whether tonight is a blood moon: decided by the day number, so it is the
## same if the game is reloaded.
func blood_moon_tonight() -> bool:
	return blood_moon_on(day, time)


static func blood_moon_on(p_day: int, p_time: float) -> bool:
	if p_day < 3:
		return false
	var night_of := p_day if p_time > 0.5 else p_day - 1
	return posmod(hash(night_of * 7919 + 17), BLOOD_MOON_ODDS) == 0


## Whether the clock is in the night hours, dusk to dawn.
static func night_hours(p_time: float) -> bool:
	return p_time >= NIGHT_START or p_time < NIGHT_END


## The clock moved on by `seconds` of real time, as [day, time]. Daylight
## and night each take their own real length, whatever share of the 24
## hours they cover, and a blood moon night takes twice as long. Used by
## the game and by a hosted world's server, so both keep the same hours.
static func advance(p_day: int, p_time: float, seconds: float) -> Array:
	var guard := 0
	while seconds > 0.0 and guard < 64:
		guard += 1
		var night := night_hours(p_time)
		var span := 1.0 - NIGHT_START + NIGHT_END if night else NIGHT_START - NIGHT_END
		var length := (BLOOD_NIGHT_SECONDS if blood_moon_on(p_day, p_time) else NIGHT_SECONDS) if night else DAYLIGHT_SECONDS
		var rate := span / length
		# Where this stretch of the day ends: dawn, dusk, or midnight (where
		# the day number turns over, though the night goes on).
		var edge := NIGHT_START if not night else NIGHT_END if p_time < NIGHT_END else 1.0
		var step := minf(seconds, (edge - p_time) / rate)
		p_time += step * rate
		seconds -= step
		if seconds > 0.0 or p_time >= edge - 0.000001:
			p_time = edge
		if p_time >= 1.0:
			p_time -= 1.0
			p_day += 1
	return [p_day, p_time]


## How dark it is around the player, wherever they are: the night outside,
## or the black of a cave.
func gloom() -> float:
	return cave_dark if indoors else darkness()


## In the dark, a torch from the bag is lit by itself and burns down. When
## one burns out while it is still night (or still dim in a cave), the next
## is lit from it at once, so the light never gutters out between them; the
## last one in the bag says so, and so does running out.
func _burn_torch(delta: float) -> void:
	var was_lit: bool = torch_left > 0.0
	torch_left = maxf(torch_left - delta, 0.0)
	if torch_left > 0.0 or _player == null or _player.is_dead():
		return
	var burned_out: bool = was_lit and (is_night() or gloom() > 0.2)
	if gloom() < 0.5 and not burned_out:
		return
	if _player.inventory.take("torch", 1):
		torch_left = TORCH_SECONDS
		_player.buffs.add("torchlight", "Torchlight", TORCH_SECONDS, {})
		var left := _player.inventory.count_of("torch")
		var words := "You light a torch"
		if burned_out:
			words = "You light the next torch  (%d left)" % left if left > 0 else "You light your last torch"
		DamageNumber.spawn_text(_player.get_parent(), _player.global_position + Vector2(0, -50), words, Color(1.0, 0.8, 0.45), 13)
		Audio.play("pickup", -10.0, 0.2)
	elif burned_out:
		DamageNumber.spawn_text(_player.get_parent(), _player.global_position + Vector2(0, -50), "Your torch burns out, and there are none left in your bag", Color(1.0, 0.6, 0.45), 13)


## Moves the clock on to the next time it reads `target` (resting,
## sleeping): a new day when that passes midnight.
func skip_to(target: float) -> void:
	# In a friend's world the host keeps the clock: a guest's sleep would
	# only snap back on the host's next tick.
	if Net.is_guest():
		return
	if target <= time:
		day += 1
		time = target
		day_changed.emit(day)
	else:
		time = target


## The time the clock reads at first light, when sleep ends.
const WAKE_TIME := 0.3


## A lightning strike lights up the whole land for a moment.
func lightning(strength: float) -> void:
	_lightning = maxf(_lightning, strength)


## How dark it is: 0 in full daylight, 1 in the dead of night.
func darkness() -> float:
	return 0.0 if indoors else clampf(1.0 - (_sky().r - 0.28) / 0.72, 0.0, 1.0)


## Whether it is night where the player is (never inside, where the light
## is steady).
func is_night() -> bool:
	return not indoors and night_hours(time)


## Whether it is night out there, even while the player is indoors.
func is_night_outside() -> bool:
	return night_hours(time)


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
	return sky_at(time)


## The sky's colour at a time of day, on a smooth curve through the SKY
## colours (a curve, not straight lines, so dawn and dusk swell and fade
## rather than turning sharply at each colour).
static func sky_at(p_time: float) -> Color:
	p_time = fposmod(p_time, 1.0)
	var last := SKY.size() - 1
	for index in last:
		var t0: float = SKY[index][0]
		var t1: float = SKY[index + 1][0]
		if p_time > t1:
			continue
		var c0: Color = SKY[index][1]
		var c1: Color = SKY[index + 1][1]
		# The colours either side, the list wrapping round at midnight.
		var before: Array = SKY[index - 1] if index > 0 else [SKY[last - 1][0] - 1.0, SKY[last - 1][1]]
		var after: Array = SKY[index + 2] if index + 2 <= last else [SKY[1][0] + 1.0, SKY[1][1]]
		var span := t1 - t0
		var u := (p_time - t0) / span
		# Cubic Hermite: the slope at each colour follows its neighbours.
		var m0 := ((c1 - (before[1] as Color)) / (t1 - float(before[0]))) * span
		var m1 := (((after[1] as Color) - c0) / (float(after[0]) - t0)) * span
		var u2 := u * u
		var u3 := u2 * u
		var colour := c0 * (2.0 * u3 - 3.0 * u2 + 1.0) + m0 * (u3 - 2.0 * u2 + u) + c1 * (-2.0 * u3 + 3.0 * u2) + m1 * (u3 - u2)
		return Color(clampf(colour.r, 0.0, 1.0), clampf(colour.g, 0.0, 1.0), clampf(colour.b, 0.0, 1.0))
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
	if _blood > 0.0:
		# The red seeps in as the moon rises, breathes slowly through the
		# night, and drains away at dawn.
		var breath := 0.93 + 0.07 * sin(Time.get_ticks_msec() / 1000.0 * 0.35)
		sky = sky.lerp(BLOOD_SKY, darkness() * 0.7 * smoothstep(0.0, 1.0, _blood) * breath)
	# The land's own light, softer at night, except on snow, which holds
	# the moonlight.
	var snowy: bool = _biome_tile in [TerrainTiles.Type.SNOW, TerrainTiles.Type.FROSTPINE, TerrainTiles.Type.PEAK]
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

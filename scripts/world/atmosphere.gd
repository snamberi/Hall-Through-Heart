class_name Atmosphere
extends CanvasLayer
## Weather and mood: drifting fog over the land, a darkening at the edges of
## the view, and particles in the air that suit the ground underfoot -
## snow, ash, spores, motes from the void, fireflies after dark.

const FOG_SHADER := """
shader_type canvas_item;
uniform sampler2D noise : repeat_enable, filter_linear;
uniform vec4 tint : source_color = vec4(0.8, 0.82, 0.85, 1.0);
uniform float density = 0.15;
uniform vec2 drift = vec2(0.0);
uniform vec2 anchor = vec2(0.0);
uniform float vignette = 0.35;
// Low on health: the edges of the sight darken red in time with the heart.
uniform float danger = 0.0;

void fragment() {
	// Anchored to the land, so fog banks stay put as the player walks through them.
	vec2 uv = (UV + anchor) * vec2(1.6, 0.9);
	float a = texture(noise, uv * 0.9 + drift).r;
	float b = texture(noise, uv * 1.7 - drift * 1.4 + vec2(0.3, 0.7)).r;
	float fog = smoothstep(0.35, 0.85, a * 0.65 + b * 0.45) * density;
	float edge = smoothstep(0.45, 0.95, distance(UV, vec2(0.5)) * 1.35) * vignette;
	vec3 colour = mix(tint.rgb, vec3(0.0), edge / max(fog + edge, 0.001) * step(0.001, edge));
	float rim = smoothstep(0.55, 1.05, distance(UV, vec2(0.5)) * 1.4) * danger;
	colour = mix(colour, vec3(0.5, 0.02, 0.05), clamp(rim / max(fog + edge + rim, 0.001), 0.0, 1.0));
	COLOR = vec4(colour, clamp(fog + edge + rim, 0.0, 0.85));
}
"""
## Per terrain: fog colour, fog thickness, and the particle kind.
const WEATHER := {
	TerrainTiles.Type.BOG: [Color(0.7, 0.8, 0.65), 0.32, "spores"],
	TerrainTiles.Type.FUNGAL: [Color(0.85, 0.7, 0.9), 0.3, "spores"],
	TerrainTiles.Type.TAR: [Color(0.4, 0.38, 0.42), 0.34, ""],
	TerrainTiles.Type.VOIDSCAR: [Color(0.55, 0.42, 0.8), 0.36, "void"],
	TerrainTiles.Type.ASH: [Color(0.6, 0.58, 0.58), 0.24, "ash"],
	TerrainTiles.Type.CINDER: [Color(0.7, 0.45, 0.35), 0.22, "embers"],
	TerrainTiles.Type.SNOW: [Color(0.9, 0.93, 0.97), 0.22, "snow"],
	TerrainTiles.Type.FROSTPINE: [Color(0.85, 0.9, 0.95), 0.2, "snow"],
	TerrainTiles.Type.PEAK: [Color(0.92, 0.94, 0.98), 0.28, "snow"],
	TerrainTiles.Type.SAND: [Color(0.85, 0.75, 0.55), 0.14, "dust"],
	TerrainTiles.Type.SALT: [Color(0.92, 0.9, 0.86), 0.16, "dust"],
	TerrainTiles.Type.CRIMSON: [Color(0.75, 0.5, 0.55), 0.2, "spores"],
	TerrainTiles.Type.DARK_GRASS: [Color(0.75, 0.82, 0.75), 0.16, "leaves"],
}
## Weather fronts roll across the whole world; what a front means depends on
## the land under the player. Storminess 0 is clear, 1 is mild, 2 heavy.
##   climate -> [name at 1, name at 2]
const FRONTS := {
	"wet": ["Rain", "Thunderstorm"],
	"cold": ["Snowfall", "Blizzard"],
	"dry": ["Dust", "Sandstorm"],
	"ash": ["Ashfall", "Ash storm"],
}
## How thick the low haze lies on each kind of land (default 0.08).
const HAZE := {
	TerrainTiles.Type.BOG: 0.4, TerrainTiles.Type.FUNGAL: 0.32, TerrainTiles.Type.VOIDSCAR: 0.34, TerrainTiles.Type.TAR: 0.3,
	TerrainTiles.Type.DARK_GRASS: 0.2, TerrainTiles.Type.ASH: 0.26, TerrainTiles.Type.CINDER: 0.18, TerrainTiles.Type.CRIMSON: 0.2,
	TerrainTiles.Type.SNOW: 0.14, TerrainTiles.Type.FROSTPINE: 0.16, TerrainTiles.Type.PEAK: 0.22,
}
## The near layer: wisps that float past the camera faster than the land,
## thinning out around the middle of the view so the player stays clear.
const MIST_SHADER := """
shader_type canvas_item;
uniform sampler2D noise : repeat_enable, filter_linear;
uniform vec4 tint : source_color = vec4(0.8, 0.82, 0.85, 1.0);
uniform float density = 0.0;
uniform vec2 anchor = vec2(0.0);
// How fast the wisps travel: a lazy drift in fair weather, a driving sweep
// in a sandstorm or blizzard.
uniform vec2 flow = vec2(0.01, 0.003);

void fragment() {
	vec2 uv = (UV + anchor * 1.35) * vec2(1.1, 0.65);
	float n = texture(noise, uv * 0.55 + TIME * flow).r;
	float m = texture(noise, uv * 1.3 - TIME * flow * 0.6 + vec2(0.4, 0.2)).r;
	float wisps = smoothstep(0.58, 0.92, n * 0.7 + m * 0.4) * density;
	float clear = smoothstep(0.16, 0.42, length((UV - vec2(0.5)) * vec2(1.0, 1.25)));
	COLOR = vec4(tint.rgb, wisps * clear);
}
"""
## Fog, tint, and particles each weather brings.
const WEATHERS := {
	"Rain": {"fog": 0.12, "tint": Color(0.62, 0.68, 0.78), "particles": "rain"},
	"Thunderstorm": {"fog": 0.22, "tint": Color(0.42, 0.46, 0.58), "particles": "storm"},
	"Snowfall": {"fog": 0.12, "tint": Color(0.92, 0.95, 1.0), "particles": "snow_heavy"},
	"Blizzard": {"fog": 0.5, "tint": Color(0.94, 0.96, 1.0), "particles": "blizzard"},
	"Dust": {"fog": 0.12, "tint": Color(0.86, 0.76, 0.56), "particles": "dust"},
	"Sandstorm": {"fog": 0.48, "tint": Color(0.84, 0.7, 0.48), "particles": "sandstorm"},
	"Ashfall": {"fog": 0.14, "tint": Color(0.55, 0.52, 0.52), "particles": "ash"},
	"Ash storm": {"fog": 0.36, "tint": Color(0.5, 0.36, 0.3), "particles": "embers_heavy"},
}
## What each weather is good for, told when it turns.
const USES := {
	"Rain": "Rain: lightning strikes harder, fire burns low, fish bite.",
	"Thunderstorm": "Storm: lightning far stronger, fire weak; the storm hides you from all but the nearest eyes.",
	"Snowfall": "Snow: frost bites deeper, fire weaker; tracks show in it.",
	"Blizzard": "Blizzard: frost far stronger; the white hides you from distant eyes.",
	"Dust": "Dust: eyes water - monsters see you a little later.",
	"Sandstorm": "Sandstorm: the sand hides you from distant eyes.",
	"Ashfall": "Ash: fire burns hotter, frost weaker.",
	"Ash storm": "Ash storm: fire far stronger, frost weak; the cinders hide you.",
}
## Elemental damage by the weather: {weather: {element: multiplier}}.
const ELEMENT_WEATHER := {
	"Rain": {"lightning": 1.25, "fire": 0.8, "frost": 1.1},
	"Thunderstorm": {"lightning": 1.4, "fire": 0.7, "frost": 1.1},
	"Snowfall": {"frost": 1.2, "fire": 0.85},
	"Blizzard": {"frost": 1.35, "fire": 0.8},
	"Ashfall": {"fire": 1.2, "frost": 0.85},
	"Ash storm": {"fire": 1.35, "frost": 0.75},
}
## How far monsters notice you in each weather, as a share of clear skies.
const COVER := {"Thunderstorm": 0.7, "Blizzard": 0.6, "Sandstorm": 0.6, "Ash storm": 0.65, "Dust": 0.85}
var _told_weather := ""


## How the weather here bends an element's damage (1.0 in clear skies).
static func element_bonus(element: String) -> float:
	return float(ELEMENT_WEATHER.get(weather, {}).get(element, 1.0))


## How far monsters notice the player in this weather (1.0 when clear).
static func cover() -> float:
	return float(COVER.get(weather, 1.0))


## The weather where the player stands now ("" when clear).
static var weather := ""
static var _storminess := 0
const FRONT_SECONDS := Vector2(150.0, 320.0)
## Each day has an outlook, fixed by the world's seed and the day, so the
## village weather boards can tell tomorrow's: the chance of each front
## that day, [clear, mild, heavy].
const OUTLOOKS := {
	"Fair": {"weights": [0.85, 0.13, 0.02], "text": "Clear skies most of the day."},
	"Changeable": {"weights": [0.5, 0.35, 0.15], "text": "Sun and showers by turns."},
	"Wet": {"weights": [0.25, 0.6, 0.15], "text": "Rain for much of the day (snow in the cold lands, dust in the desert, ash by the burnt lands)."},
	"Stormy": {"weights": [0.2, 0.3, 0.5], "text": "Storms likely: thunder in the green lands, blizzards in the cold, sandstorms in the desert, ash storms by the burnt lands."},
}
## The world's seed, for the outlooks (set when the world is made).
static var world_seed := 0


## The outlook for a day: "Fair", "Changeable", "Wet" or "Stormy".
static func outlook(day: int) -> String:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([world_seed, day, "weather"])
	var roll := rng.randf()
	return "Fair" if roll < 0.35 else "Changeable" if roll < 0.65 else "Wet" if roll < 0.85 else "Stormy"


## What a village weather board says: today's outlook, tomorrow's, and the
## rare fish of the Fishing Journal tomorrow's weather may bring up.
static func board_text(today: int) -> String:
	var lines: Array[String] = []
	lines.append("Today: %s. %s" % [outlook(today), OUTLOOKS[outlook(today)]["text"]])
	lines.append("Tomorrow: %s. %s" % [outlook(today + 1), OUTLOOKS[outlook(today + 1)]["text"]])
	var likely := likely_weathers(today + 1)
	var fish: Array[String] = []
	for id: String in FishJournal.RARE:
		var wants: Array = FishJournal.RARE[id].get("weather", [])
		for kind: String in wants:
			if kind in likely:
				fish.append("%s (%s)" % [ItemDB.ITEMS[id]["name"] if ItemDB.ITEMS.has(id) else id.capitalize(), kind.to_lower()])
				break
	if fish.is_empty():
		lines.append("No weather for the rare weather fish tomorrow.")
	else:
		lines.append("Rare fish that may rise tomorrow: %s." % ", ".join(fish))
	return "\n".join(lines)


## The weathers a day's outlook makes likely in a climate's land, most
## likely first ("wet", "cold", "dry", "ash").
static func likely_weathers(day: int) -> Array[String]:
	var weights: Array = OUTLOOKS[outlook(day)]["weights"]
	var found: Array[String] = []
	for climate: String in FRONTS:
		if float(weights[2]) >= 0.3:
			found.append(FRONTS[climate][1])
		if float(weights[1]) >= 0.3:
			found.append(FRONTS[climate][0])
	return found

const PARTICLES := {
	"rain": {"color": Color(0.7, 0.8, 1.0, 0.55), "gravity": Vector2(80, 900), "speed": 420.0, "size": 1.0, "amount": 260, "streak": true},
	"storm": {"color": Color(0.7, 0.8, 1.0, 0.65), "gravity": Vector2(260, 1100), "speed": 560.0, "size": 1.0, "amount": 420, "streak": true},
	"snow_heavy": {"color": Color(1, 1, 1, 0.9), "gravity": Vector2(-20, 50), "speed": 30.0, "size": 2.5, "amount": 240},
	"blizzard": {"color": Color(1, 1, 1, 0.95), "gravity": Vector2(-260, 70), "speed": 120.0, "size": 3.0, "amount": 420},
	"sandstorm": {"color": Color(0.58, 0.44, 0.26, 0.85), "gravity": Vector2(300, 10), "speed": 160.0, "size": 2.0, "amount": 380},
	"embers_heavy": {"color": Color(1.0, 0.55, 0.25, 0.9), "gravity": Vector2(80, -30), "speed": 60.0, "size": 2.0, "amount": 200},
	"snow": {"color": Color(1, 1, 1, 0.9), "gravity": Vector2(-12, 40), "speed": 20.0, "size": 2.5, "amount": 120},
	"ash": {"color": Color(0.75, 0.72, 0.72, 0.8), "gravity": Vector2(10, 18), "speed": 15.0, "size": 2.0, "amount": 80},
	"embers": {"color": Color(1.0, 0.6, 0.25, 0.9), "gravity": Vector2(6, -30), "speed": 20.0, "size": 2.0, "amount": 60},
	"spores": {"color": Color(0.85, 0.95, 0.7, 0.7), "gravity": Vector2(4, -6), "speed": 10.0, "size": 2.0, "amount": 60},
	"void": {"color": Color(0.75, 0.55, 1.0, 0.85), "gravity": Vector2(0, -12), "speed": 12.0, "size": 2.0, "amount": 70},
	"dust": {"color": Color(0.9, 0.82, 0.62, 0.6), "gravity": Vector2(40, 2), "speed": 30.0, "size": 2.0, "amount": 50},
	"leaves": {"color": Color(0.55, 0.75, 0.4, 0.85), "gravity": Vector2(14, 22), "speed": 15.0, "size": 2.5, "amount": 30},
	"fireflies": {"color": Color(0.9, 1.0, 0.5, 1.0), "gravity": Vector2(0, 0), "speed": 18.0, "size": 2.0, "amount": 40},
	"motes": {"color": Color(0.9, 0.85, 0.7, 0.5), "gravity": Vector2(2, 3), "speed": 6.0, "size": 1.6, "amount": 46},
}

var _player: Player
var _world: World
var _day_night: DayNight
var _fog: ColorRect
var _material: ShaderMaterial
var _particles: CPUParticles2D
## Rain and storms are drawn in whole pixels (RainFX), not as particles.
const RAIN_FX := preload("res://scripts/effects/rain_fx.gd")
## The light's mood through the day (scripts/effects/color_grade.gd).
const COLOR_GRADE := preload("res://scripts/effects/color_grade.gd")
var _grade: ColorRect
## Storms that sweep across the screen in driving bands: [flow, density,
## colour]. Each band's colour stands out from its own land (a blizzard's is
## a cold blue-grey, so it shows over the snow).
const SWEEPS := {
	"Sandstorm": [Vector2(0.11, 0.014), 0.75, Color(0.72, 0.56, 0.34)], "Blizzard": [Vector2(0.085, 0.022), 0.7, Color(0.62, 0.69, 0.82)],
	"Ash storm": [Vector2(0.05, -0.012), 0.5, Color(0.34, 0.28, 0.26)], "Dust": [Vector2(0.04, 0.006), 0.22, Color(0.78, 0.66, 0.46)],
	"Ashfall": [Vector2(0.012, 0.01), 0.16, Color(0.5, 0.47, 0.47)],
}
var _rain: Node2D
var _kind := ""
var _check_left := 0.0
var _density := 0.1
var _target_density := 0.1
var _tint := Color(0.8, 0.82, 0.85)
var _target_tint := Color(0.8, 0.82, 0.85)
var _front_left := 60.0
var _strike_left := 6.0
var _chill_left := 3.0
var _flash: ColorRect
var _streak: Texture2D
var _haze: GroundHaze
var _mist: ColorRect
var _mist_material: ShaderMaterial
var _haze_density := 0.0
var _haze_target := 0.0
var _mist_density := 0.0


func setup(player: Player, world: World, day_night: DayNight) -> void:
	_player = player
	_world = world
	_day_night = day_night
	if world and world.generator:
		Atmosphere.world_seed = world.generator.world_seed
	layer = 1
	var noise := FastNoiseLite.new()
	noise.frequency = 0.012
	noise.fractal_octaves = 3
	var texture := NoiseTexture2D.new()
	texture.noise = noise
	texture.seamless = true
	texture.width = 256
	texture.height = 256
	var shader := Shader.new()
	shader.code = FOG_SHADER
	# The colour grade goes first, so it works on the world alone.
	_grade = COLOR_GRADE.new()
	add_child(_grade)
	_material = ShaderMaterial.new()
	_material.shader = shader
	_material.set_shader_parameter("noise", texture)
	_fog = ColorRect.new()
	_fog.material = _material
	_fog.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fog.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_fog)
	# Depth: haze lying on the land under everything, and a near mist.
	_haze = GroundHaze.new()
	_haze.setup(texture)
	world.add_child(_haze)
	var mist_shader := Shader.new()
	mist_shader.code = MIST_SHADER
	_mist_material = ShaderMaterial.new()
	_mist_material.shader = mist_shader
	_mist_material.set_shader_parameter("noise", texture)
	_mist = ColorRect.new()
	_mist.material = _mist_material
	_mist.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mist.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_mist)
	_flash = ColorRect.new()
	_flash.color = Color(1, 1, 1, 0)
	_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_flash.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_flash)
	var image := Image.create(1, 8, false, Image.FORMAT_RGBA8)
	for y in 8:
		image.set_pixel(0, y, Color(1, 1, 1, y / 8.0))
	_streak = ImageTexture.create_from_image(image)
	_particles = CPUParticles2D.new()
	_particles.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_particles.emission_rect_extents = Vector2(420, 260)
	_particles.lifetime = 6.0
	_particles.z_index = 40
	_particles.emitting = false
	player.add_child(_particles)
	_rain = RAIN_FX.new()
	player.add_child(_rain)


func _process(delta: float) -> void:
	if _player == null:
		return
	_check_left -= delta
	if _check_left <= 0.0:
		_check_left = 0.5
		_read_place()
	_front_left -= delta
	if _front_left <= 0.0:
		_front_left = randf_range(FRONT_SECONDS.x, FRONT_SECONDS.y)
		var roll := randf()
		var weights: Array = OUTLOOKS[outlook(_day_night.day if _day_night else 0)]["weights"]
		_storminess = 0 if roll < float(weights[0]) else 1 if roll < float(weights[0]) + float(weights[1]) else 2
	_weather_effects(delta)
	_density = lerpf(_density, _target_density, 0.6 * delta)
	_tint = _tint.lerp(_target_tint, 0.6 * delta)
	var t := Time.get_ticks_msec() / 1000.0
	# Fog and its edge darkening are full-shader effects; fog can also be
	# turned off alone (graphics settings).
	var danger := _danger(t)
	_material.set_shader_parameter("danger", danger)
	var fog_density := _density if GameSettings.fog and GameSettings.shader_level() >= 2 else 0.0
	var vignette := 0.4 if _player.indoors else 0.34 * _day_night.darkness()
	# A full-screen pass: skipped when it would show nothing at all (no fog,
	# no dark border, no danger), as on a clear day in open country.
	_fog.visible = (GameSettings.shader_level() >= 2 or danger > 0.0) and (fog_density > 0.002 or vignette > 0.002 or danger > 0.0)
	_material.set_shader_parameter("density", fog_density)
	_material.set_shader_parameter("tint", _tint)
	# The fog drifts slowly, and is pinned to the land rather than the screen.
	_material.set_shader_parameter("drift", Vector2(t * 0.006, t * 0.002))
	var camera := get_viewport().get_camera_2d()
	if camera:
		var view := get_viewport().get_visible_rect().size / camera.zoom
		_material.set_shader_parameter("anchor", camera.get_screen_center_position() / view)
	# Clear daylight has no dark screen border. Night and interiors keep theirs.
	_material.set_shader_parameter("vignette", vignette)
	# The depth layers: thicker at dawn, in storms, on marshy and blighted
	# land; none indoors.
	_haze_density = lerpf(_haze_density, _haze_target, 0.5 * delta)
	_haze.density = _haze_density
	_haze.tint = _tint
	var sweep: Array = SWEEPS.get(Atmosphere.weather, [Vector2(0.01, 0.003), 0.0])
	_mist_density = lerpf(_mist_density, maxf(_haze_density * 0.5, float(sweep[1])), 0.5 * delta)
	# Haze needs fog on; a storm's driving bands are weather, shown at any
	# shader level but off.
	var shown := _mist_density if (GameSettings.fog and GameSettings.shader_level() >= 2) else (float(sweep[1]) * minf(_mist_density / maxf(float(sweep[1]), 0.01), 1.0) if GameSettings.shader_level() >= 1 else 0.0)
	_mist_material.set_shader_parameter("density", shown)
	_mist_material.set_shader_parameter("flow", sweep[0])
	_mist_material.set_shader_parameter("tint", sweep[2] if sweep.size() > 2 else _tint.lightened(0.1))
	_grade.apply(_day_night.time, 0.0 if _player.indoors or GameSettings.shader_level() < 1 else 1.0, Atmosphere.weather, DayNight.blood_moon)
	if camera:
		var view := get_viewport().get_visible_rect().size / camera.zoom
		_mist_material.set_shader_parameter("anchor", camera.get_screen_center_position() / view)
	_mist.visible = _mist_density > 0.005


func _read_place() -> void:
	var kind := ""
	if _player.indoors:
		_target_density = 0.0
		# Dust hangs in the still air of caves and crypts.
		if _day_night.cave_dark > 0.3:
			kind = "motes"
	else:
		var tile := _world.tile_type_at_position(_player.global_position)
		var weather_data: Array = WEATHER.get(tile, [Color(0.82, 0.84, 0.86), 0.1, ""])
		_target_tint = weather_data[0]
		# The air is clear: nothing hangs over the screen in fair weather.
		# Only a real storm (blizzard, sandstorm, ash storm, thunder) thickens it.
		_target_density = 0.0
		kind = weather_data[2]
		Atmosphere.weather = _weather_for(tile)
		if Atmosphere.weather != "":
			var info: Dictionary = WEATHERS[Atmosphere.weather]
			if _storminess >= 2:
				_target_density = info["fog"] * 0.55
			_target_tint = _target_tint.lerp(info["tint"], 0.7)
			kind = info["particles"]
		if _day_night.is_night() and tile in [TerrainTiles.Type.DARK_GRASS, TerrainTiles.Type.DEAD_GRASS, TerrainTiles.Type.BOG, TerrainTiles.Type.FUNGAL]:
			kind = "fireflies"
	if _player.indoors:
		Atmosphere.weather = ""
		_haze_target = 0.0
	# Weather you can use: say what it changes when it turns.
	if Atmosphere.weather != _told_weather:
		_told_weather = Atmosphere.weather
		if USES.has(Atmosphere.weather):
			DamageNumber.spawn_text(_player.get_parent(), _player.global_position + Vector2(0, -64), USES[Atmosphere.weather], Color(0.75, 0.85, 1.0), 13)
	else:
		var land := _world.tile_type_at_position(_player.global_position)
		var dawn := 1.6 if _day_night.time > 0.17 and _day_night.time < 0.32 else 1.0
		_haze_target = minf(float(HAZE.get(land, 0.08)) * dawn + (0.1 if _storminess >= 2 else 0.0), 0.55)
	# The trees feel the weather.
	Wind.set_strength(2.0 if Atmosphere.weather == "" else 3.6 if _storminess < 2 else 6.5)
	if kind == _kind:
		return
	_kind = kind
	_particles.emitting = kind != "" and kind not in ["rain", "storm"]
	_rain.power = 2.0 if kind == "storm" else 1.0 if kind == "rain" else 0.0
	_rain.slant = 0.24 if kind == "storm" else 0.1
	if kind == "" or kind in ["rain", "storm"]:
		return
	var settings: Dictionary = PARTICLES[kind]
	_particles.amount = maxi(1, roundi(float(settings["amount"]) * GameSettings.weather_share()))
	_particles.color = settings["color"]
	_particles.gravity = settings["gravity"]
	_particles.initial_velocity_min = settings["speed"] * 0.5
	_particles.initial_velocity_max = settings["speed"]
	_particles.direction = Vector2(0.3, 1.0) if kind in ["snow", "ash", "leaves"] else Vector2(0, -1)
	_particles.spread = 180.0 if kind in ["fireflies", "spores", "void", "motes"] else 25.0
	_particles.scale_amount_min = settings["size"] * 0.7
	_particles.scale_amount_max = settings["size"]
	_particles.texture = _streak if settings.get("streak", false) else null
	_particles.lifetime = 1.0 if settings.get("streak", false) else 6.0
	_particles.particle_flag_align_y = settings.get("streak", false)
	var fade := Gradient.new()
	fade.set_color(0, Color(1, 1, 1, 0))
	fade.add_point(0.2, Color(1, 1, 1, 1))
	fade.add_point(0.8, Color(1, 1, 1, 1))
	fade.set_color(fade.get_point_count() - 1, Color(1, 1, 1, 0))
	_particles.color_ramp = fade


func _weather_for(tile: int) -> String:
	# Dev mode can set the weather ("weather" command).
	if DevConsole.forced_weather != "":
		_storminess = 0 if DevConsole.forced_weather == "clear" else 2 if DevConsole.forced_weather in ["Thunderstorm", "Blizzard", "Sandstorm", "Ash storm"] else 1
		return "" if DevConsole.forced_weather == "clear" else DevConsole.forced_weather
	if _storminess == 0:
		return ""
	var T := TerrainTiles.Type
	var climate := "wet"
	if tile in [T.SNOW, T.FROSTPINE, T.PEAK, T.SALT]:
		climate = "cold"
	elif tile in [T.SAND]:
		climate = "dry"
	elif tile in [T.ASH, T.CINDER, T.TAR]:
		climate = "ash"
	elif tile == T.VOIDSCAR:
		return ""
	return FRONTS[climate][_storminess - 1]


## What the weather does besides look: lightning in storms, cold in
## blizzards, wind in sandstorms.
func _weather_effects(delta: float) -> void:
	_flash.color.a = maxf(_flash.color.a - delta * 3.0, 0.0)
	# The lightning flash covers the screen: drawn only while it shows.
	_flash.visible = _flash.color.a > 0.0
	if _player.indoors or _player.is_dead():
		return
	match Atmosphere.weather:
		"Thunderstorm":
			_strike_left -= delta
			if _strike_left <= 0.0:
				_strike_left = randf_range(4.0, 10.0)
				var at := _player.global_position + Vector2.from_angle(randf() * TAU) * randf_range(0.0, 320.0)
				if randf() < 0.3:
					at = _player.global_position
				Lightning.strike(_player.get_parent(), at, _player, self)
		"Blizzard":
			_chill_left -= delta
			if _chill_left <= 0.0:
				_chill_left = 3.0
				if not _near_fire() and not (_player.mount_id != "" and Mount.MOUNTS[_player.mount_id].get("snow", false)):
					_player.apply_status("chill", 3.2, 0.25)
		"Sandstorm":
			if _player.state == Player.State.MOVE and not (_player.mount_id != "" and Mount.MOUNTS[_player.mount_id].get("sand", false)):
				_player.velocity += Vector2(70.0, 10.0) * delta * 6.0


func flash(strength: float = 0.6) -> void:
	if GameSettings.reduce_flashes:
		strength *= 0.3
	_flash.color.a = strength * 0.6
	_flash.visible = _flash.color.a > 0.0
	_day_night.lightning(minf(strength * 1.5, 1.0))


func _near_fire() -> bool:
	for node: Variant in Nearby.still_around(get_tree(), &"props", _player.global_position, 160.0):
		if not is_instance_valid(node):
			continue
		var prop := node as Prop
		if prop and prop.global_position.distance_to(_player.global_position) < 160.0 and prop.find_children("*", "PointLight2D", false, false).size() > 0:
			return true
	return false


## Below 30% health, a heartbeat at the edges of the screen: two beats and
## a rest, faster and stronger the closer to death.
func _danger(t: float) -> float:
	if _player == null or _player.health == null or _player.is_dead():
		return 0.0
	var share := _player.health.current / maxf(_player.health.max_health, 1.0)
	if share >= 0.3:
		return 0.0
	var fear := 1.0 - share / 0.3
	var beat := fmod(t * (1.1 + 1.2 * fear), 1.0)
	var pulse := exp(-beat * 10.0) + (0.65 * exp(-(beat - 0.2) * 10.0) if beat > 0.2 else 0.0)
	return (0.14 + 0.42 * pulse) * (0.5 + 0.5 * fear)

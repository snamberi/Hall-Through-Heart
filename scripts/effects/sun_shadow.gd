class_name SunShadow
extends AnimatedSprite2D
## Shadows cast across the ground by the sun, or faintly by the moon. Each is
## the silhouette of a sprite, laid down from its feet: they lean west in the
## morning, shrink toward noon, and stretch east toward dusk. All shadows
## share one material, so the sky moves them all at once.
##
## `cast` makes a still shadow for a tree or a prop; a SunShadow node follows
## an animated sprite (the player, monsters, villagers) frame by frame.

const SHADER := """
shader_type canvas_item;
uniform float skew = 0.5;
uniform float squash = 0.4;
uniform float strength = 0.3;
// Lamps, torches and fires near the player: xy where, z how far the light
// reaches, w how bright. By night and in caves the nearest strong one throws
// each caster's shadow straight away from itself instead of the sun.
uniform vec4 lights[8];
uniform int light_count = 0;
uniform float light_power = 0.0;
varying float shade;
// Where this point lands in the world, and how high above the feet it was
// on the caster, for snapping and thinning in fragment().
varying vec2 world;
varying float height;

void vertex() {
	// Local y = 0 is the ground line. Everything above it is laid down
	// behind the caster and leaned by the sun; flipped casters lean the same way.
	float flip = sign(MODEL_MATRIX[0].x);
	vec2 foot = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xy;
	float rise = min(VERTEX.y, 0.0);
	float below = max(VERTEX.y, 0.0) * 0.3;
	vec2 sun = vec2(VERTEX.x - rise * skew * flip, rise * squash + below);
	shade = strength;
	float best = 0.0;
	vec2 away = vec2(0.0, 1.0);
	float far = 0.0;
	for (int i = 0; i < 8; i++) {
		if (i >= light_count) {
			break;
		}
		vec2 to = foot - lights[i].xy;
		float d = length(to);
		// A light held by the caster itself throws no shadow of it.
		float w = lights[i].w * clamp(1.0 - d / lights[i].z, 0.0, 1.0) * step(10.0, d);
		if (w > best) {
			best = w;
			away = to / max(d, 0.001);
			far = d / lights[i].z;
		}
	}
	float lamp = clamp(best * 2.0, 0.0, 1.0) * light_power;
	if (lamp > 0.001) {
		// Long when the light is far off, short and dark close beside it.
		float stretch = mix(0.6, 1.6, far);
		vec2 cast = vec2(VERTEX.x + (-rise) * away.x * stretch * flip, (-rise) * away.y * stretch * 0.75 + below);
		VERTEX = mix(sun, cast, lamp);
		shade = mix(strength, 0.55 * clamp(1.2 - far, 0.3, 1.0), lamp);
	} else {
		VERTEX = sun;
	}
	world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
	height = -rise;
}

// A 4x4 ordered dither, 0..1.
float bayer(vec2 p) {
	int x = int(mod(p.x, 4.0));
	int y = int(mod(p.y, 4.0));
	int i = x + y * 4;
	int m[16] = int[16](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
	return (float(m[i]) + 0.5) / 16.0;
}

void fragment() {
	// The shadow is leaned by a shear, which would smear the caster's pixels
	// across screen pixels. Instead each world pixel takes the one texel
	// that falls on its centre, so the shadow is made of whole pixels.
	vec2 uv = UV;
	mat2 w = mat2(dFdx(world), dFdy(world));
	float det = determinant(w);
	if (abs(det) > 1e-6) {
		vec2 snapped = floor(world) + 0.5;
		uv = UV + mat2(dFdx(UV), dFdy(UV)) * inverse(w) * (snapped - world);
	}
	float inside = step(0.5, texture(TEXTURE, uv).a);
	// Dark at the feet; the far end of a long shadow thins out in an
	// ordered dither rather than a soft fade.
	float thin = clamp((height - 26.0) / 80.0, 0.0, 0.7);
	float keep = step(thin, bayer(floor(world)));
	COLOR = vec4(0.03, 0.03, 0.08, inside * keep * shade);
}
"""
static var shared: ShaderMaterial = _make_material()

## For shadows drawn on the ground rather than cast by a sprite (buildings'
## feet, walls): where a point 1 px up lands on the ground, matching the
## sprites' shadows (behind the caster, leaning with the hour), and how
## dark they are. Without sun shadows they keep a fixed afternoon lean, so
## buildings still stand in a shadow of their own.
const RESTING_LEAN := Vector2(0.6, -0.45)
## Underground and indoors, lamplight from all round: short, nearly straight back.
const INDOOR_LEAN := Vector2(0.25, -0.35)
static var lean: Vector2 = RESTING_LEAN
static var ground_strength: float = 0.22
## Whether sprites cast sun shadows now (a building then casts its own
## silhouette, and its drawn shadow only darkens round its foot).
static var sun_on: bool = false
static var _ground_key: Vector3i = Vector3i(999, 999, 999)

## The animated sprite this shadow copies.
var source: AnimatedSprite2D
var _frames_size := Vector2.ZERO


static func _make_material() -> ShaderMaterial:
	var shader := Shader.new()
	shader.code = SHADER
	var shadow_material := ShaderMaterial.new()
	shadow_material.shader = shader
	return shadow_material


## Moves every shadow to suit the hour. `time` runs 0 to 1 through the day.
static func update(time: float, darkness: float, indoors: bool, lightning: float) -> void:
	# Sun shadows come with enhanced lighting and up (graphics settings).
	if GameSettings.lighting < 2:
		shared.set_shader_parameter("strength", 0.0)
		_set_ground(INDOOR_LEAN if indoors else RESTING_LEAN, 0.18 if indoors else 0.22, false)
		return
	if indoors:
		shared.set_shader_parameter("strength", 0.0)
		_set_ground(INDOOR_LEAN, 0.18, false)
		return
	var shadow_skew := 0.45
	var squash := 0.45
	# Keep overlapping tree and prop shadows readable in full daylight.
	var strength := lerpf(0.28, 0.16, darkness)
	if time > 0.24 and time < 0.78:
		# The sun crosses from east to west: long shadows at either end of the day.
		var sun := clampf((time - 0.24) / 0.54, 0.0, 1.0)
		shadow_skew = lerpf(-1.25, 1.25, sun)
		squash = 0.3 + absf(sun - 0.5) * 0.7
	# Heavy cloud softens them.
	if Atmosphere.weather != "":
		strength *= 0.45
	# Drawn ground shadows follow the sun, but not each lightning flash.
	_set_ground(Vector2(shadow_skew, -squash), strength, true)
	strength = maxf(strength, lightning * 0.55)
	shared.set_shader_parameter("skew", shadow_skew)
	shared.set_shader_parameter("squash", squash)
	shared.set_shader_parameter("strength", strength)


## Sets the lean and darkness of drawn ground shadows, and has them redrawn
## once they have moved by a step (the sun creeps, so not every frame).
static func _set_ground(p_lean: Vector2, p_strength: float, p_sun_on: bool) -> void:
	var key := Vector3i(roundi(p_lean.x * 12.0), roundi(p_lean.y * 12.0), roundi(p_strength * 50.0))
	if key == _ground_key and p_sun_on == sun_on:
		return
	_ground_key = key
	lean = Vector2(float(key.x), float(key.y)) / 12.0
	ground_strength = float(key.z) / 50.0
	sun_on = p_sun_on
	var tree := Engine.get_main_loop() as SceneTree
	if tree != null:
		tree.call_group(GroundShade.GROUP, "queue_redraw")


## Gathers the lights nearest `centre` for the shader, and how strongly
## they cast (`power`: 0 by day in the open, 1 at night or underground).
static func update_lights(tree: SceneTree, centre: Vector2, power: float) -> void:
	# Lamps cast shadows from normal lighting up; simple lighting has none.
	if GameSettings.lighting < 1 or power <= 0.01:
		shared.set_shader_parameter("light_power", 0.0)
		return
	var near: Array = []
	for node in tree.get_nodes_in_group("shadow_lights"):
		var light := node as PointLight2D
		if light == null or not light.visible or not light.is_inside_tree() or light.texture == null:
			continue
		var at := light.global_position + Vector2(0, 30)
		var d := at.distance_squared_to(centre)
		if d < 600.0 * 600.0:
			near.append([d, Vector4(at.x, at.y, light.texture_scale * light.texture.get_width() * 0.8, clampf(light.energy, 0.0, 1.5))])
	near.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	var packed := PackedVector4Array()
	for entry: Array in near.slice(0, 8):
		packed.append(entry[1])
	while packed.size() < 8:
		packed.append(Vector4.ZERO)
	shared.set_shader_parameter("lights", packed)
	shared.set_shader_parameter("light_count", mini(near.size(), 8))
	shared.set_shader_parameter("light_power", power)


## Gives a still sprite (a centred Sprite2D whose parent's origin is its foot)
## a shadow on the ground.
static func cast(sprite: Sprite2D) -> Sprite2D:
	var shadow := Sprite2D.new()
	shadow.texture = sprite.texture
	shadow.region_enabled = sprite.region_enabled
	shadow.region_rect = sprite.region_rect
	shadow.hframes = sprite.hframes
	shadow.vframes = sprite.vframes
	shadow.frame = sprite.frame
	shadow.flip_h = sprite.flip_h
	var size := sprite.region_rect.size if sprite.region_enabled else sprite.texture.get_size() / Vector2(sprite.hframes, sprite.vframes)
	shadow.centered = false
	shadow.offset = Vector2(-size.x / 2.0, -(size.y / 2.0 - sprite.position.y / sprite.scale.y))
	shadow.position = Vector2(sprite.position.x, 0.0)
	shadow.scale = sprite.scale
	shadow.material = shared
	shadow.z_as_relative = false
	shadow.z_index = -8
	sprite.get_parent().add_child(shadow)
	return shadow


## A shadow that follows an animated sprite; added beside it.
static func follow(sprite: AnimatedSprite2D) -> SunShadow:
	var shadow := SunShadow.new()
	shadow.source = sprite
	shadow.centered = false
	shadow.material = shared
	shadow.z_as_relative = false
	shadow.z_index = -8
	sprite.get_parent().add_child.call_deferred(shadow)
	return shadow


var _source_y := INF


func _process(_delta: float) -> void:
	if not is_instance_valid(source):
		queue_free()
		return
	var shown: bool = source.visible and source.sprite_frames != null
	if shown and source.has_method("casts_shadow"):
		shown = source.casts_shadow()
	visible = shown
	if not shown:
		return
	if sprite_frames != source.sprite_frames:
		sprite_frames = source.sprite_frames
		_frames_size = Vector2.ZERO
	# Nothing to do while the source shows the same picture in the same
	# place (most creatures stand still most of the time).
	if animation == source.animation and frame == source.frame and flip_h == source.flip_h \
			and scale == source.scale and _frames_size != Vector2.ZERO and position.x == source.position.x and _source_y == source.position.y:
		return
	_source_y = source.position.y
	if not sprite_frames.has_animation(source.animation):
		return
	if animation != source.animation:
		animation = source.animation
	frame = source.frame
	flip_h = source.flip_h
	if _frames_size == Vector2.ZERO:
		var texture := sprite_frames.get_frame_texture(animation, 0)
		if texture == null:
			return
		_frames_size = texture.get_size()
	scale = source.scale
	position = Vector2(source.position.x, 0.0)
	offset = Vector2(-_frames_size.x / 2.0, -(_frames_size.y / 2.0 - source.position.y / source.scale.y))

extends CanvasLayer
## The death and rebirth sequences: slow motion, a camera push-in, the world
## draining of colour and fading to black, then light returning.
##
## The screen effect is a shader over everything below this layer; the HUD
## sits above it so messages stay readable.

const SHADER := """
shader_type canvas_item;
uniform sampler2D screen : hint_screen_texture, filter_linear;
uniform float drain : hint_range(0.0, 1.0) = 0.0;
uniform float blackout : hint_range(0.0, 1.0) = 0.0;
uniform float flash : hint_range(0.0, 1.0) = 0.0;

void fragment() {
	vec3 colour = texture(screen, SCREEN_UV).rgb;
	float grey = dot(colour, vec3(0.3, 0.59, 0.11));
	// Drain towards a cold, blood-tinted monochrome.
	colour = mix(colour, vec3(grey * 1.05, grey * 0.72, grey * 0.72), drain);
	float edge = distance(UV, vec2(0.5)) * 1.6;
	colour *= 1.0 - drain * smoothstep(0.35, 1.1, edge);
	colour = mix(colour, vec3(0.0), blackout);
	colour = mix(colour, vec3(1.0, 0.95, 0.8), flash);
	COLOR = vec4(colour, 1.0);
}
"""
const ZOOM_NORMAL := Vector2(2.0, 2.0)
const ZOOM_CLOSE := Vector2(3.0, 3.0)

var _material: ShaderMaterial
var _rect: ColorRect


func _ready() -> void:
	var shader := Shader.new()
	shader.code = SHADER
	_material = ShaderMaterial.new()
	_material.shader = shader
	_rect = ColorRect.new()
	_rect.material = _material
	_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rect.visible = false
	add_child(_rect)


## Plays the death sequence and returns once the screen is black.
## `show_message` is called part-way through, when the death text should appear.
func play_death(player: Player, show_message: Callable) -> void:
	_rect.visible = true
	_spawn_death_motes(player)
	Player.time_held = true
	Engine.time_scale = 0.35

	var tween := _tween()
	tween.set_parallel()
	tween.tween_method(_set_effect.bind("drain"), 0.0, 1.0, 1.1)
	tween.tween_property(player.camera, "zoom", ZOOM_CLOSE, 1.6).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)

	await _real_seconds(0.6)
	Engine.time_scale = 1.0
	Player.time_held = false
	await _real_seconds(0.6)
	show_message.call()
	await _real_seconds(1.6)
	var fade := _tween()
	fade.tween_method(_set_effect.bind("blackout"), 0.0, 1.0, 0.8)
	await fade.finished
	await _real_seconds(0.4)


## Plays the rebirth sequence. Call after the player has been moved; returns
## when the player is back in control.
func play_rebirth(player: Player) -> void:
	player.camera.zoom = ZOOM_CLOSE
	LightPillar.spawn(player.get_parent(), player.global_position)
	player.begin_rebirth()

	var tween := _tween()
	tween.set_parallel()
	tween.tween_method(_set_effect.bind("blackout"), 1.0, 0.0, 0.7)
	tween.tween_method(_set_effect.bind("drain"), 1.0, 0.0, 1.4)
	tween.tween_property(player.camera, "zoom", ZOOM_NORMAL, 1.5).set_ease(Tween.EASE_IN_OUT).set_trans(Tween.TRANS_CUBIC)

	await player.rebirth_finished
	RingBurst.spawn(player.get_parent(), player.global_position + Vector2(0, -16), Color(1.0, 0.92, 0.65), 130.0)
	var flash := _tween()
	flash.tween_method(_set_effect.bind("flash"), 0.08 if GameSettings.reduce_flashes else 0.25, 0.0, 0.4)
	await tween.finished
	_rect.visible = false


## A boss steps in: black bars slide over the top and bottom of the
## screen, time slows, the camera glides to the boss and holds while its
## name is set out on a card, then everything returns to the player.
## Once per boss each time it is fought. The "Cinematic moments" setting
## shortens this to the card alone ("short") or skips it ("off").
var _bars: Array[ColorRect] = []
var _card: Label
var _sub: Label
var _busy := false


## How much ceremony the player wants: "full", "short" or "off".
static func mode() -> String:
	return GameSettings.cinematics


func play_boss_intro(player: Player, boss: Node2D, title: String, words: String) -> void:
	if _busy or player == null or not is_instance_valid(boss) or mode() == "off":
		return
	if mode() == "short":
		await _quick_card(title.to_upper(), words, 1.4)
		return
	_busy = true
	_ensure_bars()
	var camera := player.camera
	var home := camera.offset
	var toward := (boss.global_position + Vector2(0, -60) - player.global_position).limit_length(360.0)
	# A boss drawn at its own size plays its own entrance (it rises, it
	# roars): time runs on for it, and the card stays up while it does.
	var entrance: bool = boss is Enemy and (boss as Enemy).brain != null and (boss as Enemy).brain.has_own_art()
	Player.time_held = true
	Engine.time_scale = 1.0 if entrance else 0.4
	var intro_tween := _bars_in(0.45)
	intro_tween.tween_property(camera, "offset", home + toward, 0.7).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await intro_tween.finished
	_show_card(title.to_upper(), words)
	Audio.play("level_up", -4.0, 0.0)
	await _real_seconds(2.0 if entrance else 1.5)
	var back := _bars_out(0.5)
	back.tween_property(camera, "offset", home, 0.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	Engine.time_scale = 1.0
	Player.time_held = false
	await back.finished
	_hide_all()
	_busy = false


## A boss falls. On "full": time all but stops on the killing blow, the
## camera leans in on where it fell, then "VANQUISHED" and its name; on
## "short" the card alone, with no slow time.
func play_boss_fall(title: String, player: Player = null, at := Vector2.INF) -> void:
	if mode() == "off":
		return
	if mode() == "short":
		await _quick_card("VANQUISHED", title, 1.2)
		return
	if not await _wait_turn(3.0):
		return
	_busy = true
	_ensure_bars()
	var camera: Camera2D = player.camera if player != null and is_instance_valid(player) else null
	var home_offset := camera.offset if camera else Vector2.ZERO
	var home_zoom := camera.zoom if camera else ZOOM_NORMAL
	Player.time_held = true
	Engine.time_scale = 0.12
	var lean := _bars_in(0.3)
	if camera and at != Vector2.INF:
		var toward := (at + Vector2(0, -30) - player.global_position).limit_length(240.0)
		lean.tween_property(camera, "offset", home_offset + toward, 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		lean.tween_property(camera, "zoom", home_zoom * 1.5, 0.55).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	Audio.play("level_up", -6.0, 0.0)
	await _real_seconds(0.8)
	Engine.time_scale = 0.35
	_show_card("VANQUISHED", title)
	await _real_seconds(1.0)
	Engine.time_scale = 1.0
	Player.time_held = false
	var back := _bars_out(0.7)
	if camera:
		back.tween_property(camera, "offset", home_offset, 0.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		back.tween_property(camera, "zoom", home_zoom, 0.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await back.finished
	_hide_all()
	_busy = false


## A new act of the story begins: bars, the act's name, a line of story.
func play_act_card(title: String, story: String) -> void:
	if mode() == "off" or not await _wait_turn(10.0):
		return
	if mode() == "short":
		await _quick_card(title.to_upper(), story, 2.4)
		return
	_busy = true
	_ensure_bars()
	await _bars_in(0.6).finished
	_show_card(title.to_upper(), story, 0.9)
	Audio.play("level_up", -2.0, 0.0)
	await _real_seconds(3.4)
	await _bars_out(0.8).finished
	_hide_all()
	_busy = false


## The first sight of a land or a landmark (its name comes up on the HUD
## as before): on "full" the bars come in and the camera lingers, drifting
## toward a landmark at `at`, or easing out over a new land when `at` is
## Vector2.INF. Time keeps running, so it never catches the player out;
## skipped in a boss fight and on the other settings.
func play_first_sight(player: Player, _title: String, at: Vector2) -> void:
	if _busy or mode() != "full" or player == null or Enemy.in_duel():
		return
	_busy = true
	_ensure_bars()
	var camera := player.camera
	var home := camera.offset
	var home_zoom := camera.zoom
	var drift := _bars_in(0.5)
	if at == Vector2.INF:
		drift.tween_property(camera, "zoom", home_zoom * 0.8, 1.4).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	else:
		drift.tween_property(camera, "offset", home + (at - player.global_position).limit_length(220.0), 1.2).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await drift.finished
	await _real_seconds(1.6)
	var back := _bars_out(0.6)
	back.tween_property(camera, "offset", home, 0.8).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	back.tween_property(camera, "zoom", home_zoom, 0.8).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await back.finished
	_hide_all()
	_busy = false


## The finale's ending: the screen goes dark and its lines come up one at a
## time, then its title. Always plays, whatever the setting: it is the end
## of the story. Returns once the last line has faded.
func play_ending(lines: Array, title: String) -> void:
	await _wait_turn(6.0)
	_busy = true
	_ensure_bars()
	Engine.time_scale = 1.0
	_rect.visible = true
	var dark := _tween()
	dark.tween_method(_set_effect.bind("blackout"), 0.0, 1.0, 1.6)
	await dark.finished
	for line in lines:
		_show_card("", str(line), 0.9)
		await _real_seconds(clampf(str(line).length() * 0.055, 2.4, 5.0))
		var out := _tween().set_parallel()
		out.tween_property(_sub, "modulate:a", 0.0, 0.7)
		await out.finished
	_show_card(title.to_upper(), "", 1.2)
	Audio.play("level_up", -2.0, 0.0)
	await _real_seconds(3.0)
	var gone := _tween()
	gone.tween_property(_card, "modulate:a", 0.0, 1.0)
	await gone.finished
	_hide_all()
	_busy = false


## Lifts the dark left by play_ending (after the credits).
func lift_dark() -> void:
	var light := _tween()
	light.tween_method(_set_effect.bind("blackout"), 1.0, 0.0, 1.2)
	await light.finished
	_rect.visible = false


## Waits for any sequence already playing to finish; false if it took
## longer than `limit` seconds (then the caller gives up).
func _wait_turn(limit: float) -> bool:
	var waited := 0.0
	while _busy:
		await _real_seconds(0.1)
		waited += 0.1
		if waited > limit:
			return false
	return true


## The card alone, for the "short" setting: no bars, no slow time.
func _quick_card(title: String, words: String, hold: float) -> void:
	if _busy:
		return
	_busy = true
	_ensure_bars()
	_show_card(title, words, 0.25)
	await _real_seconds(hold)
	var out := _tween().set_parallel()
	out.tween_property(_card, "modulate:a", 0.0, 0.35)
	out.tween_property(_sub, "modulate:a", 0.0, 0.35)
	await out.finished
	_hide_all()
	_busy = false


func _bars_in(seconds: float) -> Tween:
	var tween := _tween().set_parallel()
	var height := get_viewport().get_visible_rect().size.y
	for k in 2:
		var bar := _bars[k]
		bar.visible = true
		bar.position.y = -bar.size.y if k == 0 else height
		tween.tween_property(bar, "position:y", 0.0 if k == 0 else height - bar.size.y, seconds).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	return tween


func _bars_out(seconds: float) -> Tween:
	var tween := _tween().set_parallel()
	var height := get_viewport().get_visible_rect().size.y
	for k in 2:
		var bar := _bars[k]
		tween.tween_property(bar, "position:y", -bar.size.y if k == 0 else height, seconds)
	tween.tween_property(_card, "modulate:a", 0.0, seconds * 0.8)
	tween.tween_property(_sub, "modulate:a", 0.0, seconds * 0.8)
	return tween


func _show_card(title: String, words: String, fade := 0.35) -> void:
	_card.text = title
	_sub.text = words
	_card.visible = title != ""
	_sub.visible = words != ""
	_card.modulate.a = 0.0
	_sub.modulate.a = 0.0
	var words_in := _tween().set_parallel()
	words_in.tween_property(_card, "modulate:a", 1.0, fade)
	words_in.tween_property(_sub, "modulate:a", 1.0, fade * 1.7)


func _hide_all() -> void:
	for bar in _bars:
		bar.visible = false
	_card.visible = false
	_sub.visible = false


func _ensure_bars() -> void:
	if not _bars.is_empty():
		return
	var view := get_viewport().get_visible_rect().size
	for k in 2:
		var bar := ColorRect.new()
		bar.color = Color(0.0, 0.0, 0.0, 0.92)
		bar.size = Vector2(view.x, roundf(view.y * 0.11))
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		bar.visible = false
		add_child(bar)
		_bars.append(bar)
	_card = Label.new()
	_card.add_theme_font_override("font", UITheme.bold())
	_card.add_theme_font_size_override("font_size", 40)
	_card.add_theme_color_override("font_color", Color(0.96, 0.82, 0.5))
	_card.add_theme_color_override("font_outline_color", Color(0.1, 0.02, 0.03))
	_card.add_theme_constant_override("outline_size", 10)
	_card.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_card.size = Vector2(view.x, 56)
	_card.position = Vector2(0, view.y * 0.62)
	_card.visible = false
	add_child(_card)
	_sub = Label.new()
	_sub.add_theme_font_size_override("font_size", 17)
	_sub.add_theme_color_override("font_color", Color(0.85, 0.8, 0.86))
	_sub.add_theme_color_override("font_outline_color", Color(0, 0, 0))
	_sub.add_theme_constant_override("outline_size", 6)
	_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_sub.size = Vector2(view.x * 0.8, 28)
	_sub.position.x = view.x * 0.1
	_sub.position.y = view.y * 0.62 + 54
	_sub.visible = false
	add_child(_sub)


func _set_effect(value: float, parameter: String) -> void:
	_material.set_shader_parameter(parameter, value)


func _tween() -> Tween:
	return create_tween().set_ignore_time_scale(true)


func _real_seconds(seconds: float) -> Signal:
	return get_tree().create_timer(seconds, true, false, true).timeout


func _spawn_death_motes(player: Player) -> void:
	var motes := CPUParticles2D.new()
	motes.amount = GameSettings.particle_amount(28)
	motes.lifetime = 1.6
	motes.one_shot = true
	motes.explosiveness = 0.1
	motes.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE
	motes.emission_sphere_radius = 14.0
	motes.direction = Vector2.UP
	motes.spread = 25.0
	motes.gravity = Vector2(0, -30.0)
	motes.initial_velocity_min = 10.0
	motes.initial_velocity_max = 45.0
	motes.scale_amount_min = 2.0
	motes.scale_amount_max = 3.0
	motes.color = Color(0.55, 0.08, 0.12, 0.9)
	motes.position = player.global_position + Vector2(0, -14)
	motes.z_index = 40
	player.get_parent().add_child(motes)
	motes.emitting = true
	get_tree().create_timer(4.0).timeout.connect(motes.queue_free)

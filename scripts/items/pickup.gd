class_name Pickup
extends Node2D
## An item or pile of gold on the ground. Flies to the player when close.

const PX := preload("res://scripts/effects/pixel_draw.gd")

## Loaded by path, so a game whose script cache predates these still runs.
const SharedWorld := preload("res://scripts/net/net_world.gd")

const MAGNET_RADIUS := 110.0
const COLLECT_RADIUS := 22.0
const MAGNET_SPEED := 460.0
const LIFETIME := 180.0

var item: Item
var gold := 0

## Its id in a shared world (0 playing alone), and whether it is another
## game's drop shown here. In a shared world a drop is one drop: reaching it
## asks the host first, and whoever asks first gets it.
var net_id := 0
var net_replica := false
var net_granted := false
var _claiming := false
var recipient_peer := 0
var _reserved_until := 0
## Where it comes to rest after being tossed.
var landing := Vector2.INF

var _player: Player
var _age := 0.0
var _blocked_left := 0.0
var _sprite: Sprite2D


static func create(player: Player, p_item: Item, p_gold: int = 0) -> Pickup:
	var pickup := Pickup.new()
	pickup._player = player
	pickup.item = p_item
	pickup.gold = p_gold
	return pickup


func reserve_for(peer: int, seconds: float = WorldReferee.BOSS_LOOT_HOLD) -> void:
	recipient_peer = peer
	_reserved_until = Time.get_ticks_msec() + roundi(seconds * 1000.0)


func reserved_for_other() -> bool:
	return recipient_peer != 0 and recipient_peer != Net.my_id() and Time.get_ticks_msec() < _reserved_until


func wait_for_reservation(peer: int, remaining: float) -> void:
	_claiming = false
	visible = true
	reserve_for(peer, remaining)


## Height of the light beam over a dropped item, by rarity (common
## things have none; the rarer the taller).
static var _last_quality_cue := 0
static var _last_quality_rarity := 0

const BEAM_HEIGHT: Array[float] = [0.0, 34.0, 58.0, 92.0, 132.0, 170.0]


func _ready() -> void:
	add_to_group("pickups")
	_sprite = Sprite2D.new()
	# Everything lies at the world's own pixel size: the drawn items as
	# their 16-pixel pictures, never a big one shrunk.
	_sprite.texture = item.icon_small() if item else ItemDB.icon(ItemDB.GOLD_ICON)
	_sprite.scale = Vector2.ONE
	if item:
		_sprite.modulate = item.icon_tint()
	add_child(_sprite)
	_play_quality_cue()
	if SharedWorld.current and not net_replica:
		SharedWorld.current.share_pickup.call_deferred(self)


## Tosses the pickup a short way from where it appeared: it leaps in an
## arc (higher for finer things), bounces twice and settles, and gear
## flips end over end in the air (a mirror flip, so the pixels stay square).
## It lands with a puff of dust, and anything Rare or better shoots its
## beam up and rings out with a chime that climbs with its rarity.
const TOSS_SECONDS := 0.42
var _toss_from := Vector2.ZERO
var _toss_left := 0.0
var _toss_height := 18.0
var _bounce := 0.0
var _flash := 0.0


func scatter() -> void:
	landing = position + Vector2.from_angle(randf() * TAU) * randf_range(14.0, 44.0)
	_toss_from = position
	_toss_left = TOSS_SECONDS
	_toss_height = 16.0 + (item.rarity * 4.0 if item else 0.0)


func airborne() -> bool:
	return _toss_left > 0.0 or _bounce > 0.0


func _fly(delta: float) -> void:
	if _toss_left > 0.0:
		_toss_left = maxf(_toss_left - delta, 0.0)
		var t := 1.0 - _toss_left / TOSS_SECONDS
		position = _toss_from.lerp(landing, 1.0 - pow(1.0 - t, 2.0)).round()
		_sprite.offset.y = roundf(-sin(t * PI) * _toss_height)
		if item and item.is_equipment():
			_sprite.flip_h = int(t * 10.0) % 2 == 1
		if _toss_left <= 0.0:
			_land()
	elif _bounce > 0.0:
		# The bounces: two little hops, each half the last.
		_bounce = maxf(_bounce - delta, 0.0)
		var t := 1.0 - _bounce / 0.3
		var hop := 0.25 if t < 0.6 else 0.1
		var local := t / 0.6 if t < 0.6 else (t - 0.6) / 0.4
		_sprite.offset.y = roundf(-sin(local * PI) * _toss_height * hop)
		if _bounce <= 0.0:
			_sprite.offset.y = 0.0
			_sprite.flip_h = false


func _land() -> void:
	_bounce = 0.3
	if get_parent():
		Gore.spray(get_parent(), global_position + Vector2(0, 2), "_dust", Vector2.UP, 2, false)
	if _join_pile():
		return
	if item == null:
		return
	if item.rarity >= 2:
		_flash = 0.4
		Audio.play_note("pickup", 0.85 + item.rarity * 0.12, -9.0 + item.rarity)
	if item.rarity >= 4 and get_parent():
		# Legendary and mythic: a ring, and the name called out.
		RingBurst.spawn(get_parent(), global_position + Vector2(0, -8), item.color(), 60.0 + 20.0 * (item.rarity - 4))
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -40), "%s!" % ItemDB.RARITIES[item.rarity]["name"].to_upper(), item.color(), 15)
		Audio.play_note("level_up", 1.1 + 0.15 * (item.rarity - 4), -6.0)


## Things that land beside the same thing on the ground join it in one pile
## (gold with gold; materials, food and the like with the same kind, as they
## would stack in the bag), so a big fight leaves fewer things to draw and
## pick up. Gear, relics and anything kept for another player stay apart,
## and so does everything in a shared world. The pile lasts as long as its
## newest part would have.
const PILE_REACH := 28.0


func _join_pile() -> bool:
	if net_id != 0 or net_replica or recipient_peer != 0 or SharedWorld.current != null or not is_inside_tree():
		return false
	if item != null and not item.is_stackable():
		return false
	for node in get_tree().get_nodes_in_group("pickups"):
		var other := node as Pickup
		if other == null or other == self or other.is_queued_for_deletion() or other.airborne() or other.net_id != 0 or other.net_replica or other.recipient_peer != 0:
			continue
		if other.global_position.distance_to(global_position) > PILE_REACH or not _piles_with(other):
			continue
		if item == null:
			other.gold += gold
		else:
			other.item.count += item.count
		other._age = minf(other._age, _age)
		other.queue_redraw()
		queue_free()
		return true
	return false


func _piles_with(other: Pickup) -> bool:
	if item == null or other.item == null:
		return item == null and other.item == null
	return other.item.is_stackable() and other.item.id == item.id and other.item.rarity == item.rarity and other.item.fresh == item.fresh \
		and other.item.junk == item.junk and other.item.count + item.count <= ItemDB.MAX_STACK


## Holding Shift near loot: its name over it, and for the gear nearest the
## cursor a card comparing it with what is worn in its place.
const LOOK_REACH := 260.0
static var _card_for: Pickup
var _card: PanelContainer
var _naming := false


func _look_closer() -> void:
	var shift: bool = Input.is_key_pressed(KEY_SHIFT) and item != null and _player != null \
		and global_position.distance_to(_player.global_position) < LOOK_REACH
	if shift != _naming:
		_naming = shift
	var wants_card := false
	if shift and item.is_equipment():
		var mouse := get_global_mouse_position()
		var mine := global_position.distance_to(mouse)
		if mine < 36.0:
			if _card_for == null or not is_instance_valid(_card_for) or _card_for == self \
					or _card_for.global_position.distance_to(mouse) > mine:
				_card_for = self
		wants_card = _card_for == self and mine < 36.0
	if wants_card and _card == null:
		_card = PanelContainer.new()
		_card.add_theme_stylebox_override("panel", UITheme.card("card", 8))
		_card.z_index = 40
		_card.z_as_relative = false
		var text := RichTextLabel.new()
		text.bbcode_enabled = true
		text.fit_content = true
		text.scroll_active = false
		text.custom_minimum_size.x = 220.0
		text.add_theme_font_size_override("normal_font_size", 12)
		var title := "[color=#%s]%s[/color]" % [item.color().to_html(false), item.display_name()]
		var comparison := ItemText.compare(item, _player)
		text.text = title + ("\n" + comparison if comparison != "" else "\n[color=#%s]Nothing worn to compare with.[/color]" % UITheme.DIM.to_html(false))
		_card.add_child(text)
		add_child(_card)
		_card.position = Vector2(14, -60).round()
	elif not wants_card and _card != null:
		_card.queue_free()
		_card = null
		if _card_for == self:
			_card_for = null


func _play_quality_cue() -> void:
	if not GameSettings.loot_quality_sound or item == null or item.rarity < 4 or not is_instance_valid(_player):
		return
	if _player.global_position.distance_squared_to(global_position) > 700.0 * 700.0:
		return
	var now := Time.get_ticks_msec()
	if now - _last_quality_cue < 340 and item.rarity <= _last_quality_rarity:
		return
	_last_quality_cue = now
	_last_quality_rarity = item.rarity
	Audio.play_note("level_up", 1.3 if item.rarity >= 5 else 0.9, -22.0)


func _physics_process(delta: float) -> void:
	_age += delta
	_look_closer()
	_blocked_left = maxf(_blocked_left - delta, 0.0)
	_flash = maxf(_flash - delta, 0.0)
	_fly(delta)
	_sprite.position.y = roundf(-8.0 + sin(_age * 4.0) * 2.0) if not airborne() else -8.0
	# Its beam and pool are redrawn only while on the screen (a beam can
	# stand tall above it: the margin reaches its top, flash and all).
	if PX.on_screen(self, 48.0 + (BEAM_HEIGHT[clampi(item.rarity, 0, BEAM_HEIGHT.size() - 1)] * 2.5 if item else 0.0)):
		queue_redraw()
	if _age > LIFETIME:
		queue_free()
		return
	if _age < 0.35 or airborne() or _blocked_left > 0.0 or _player.is_dead() or reserved_for_other():
		return
	var offset := _player.global_position - global_position
	# Gear below the loot filter's rarity stays put until picked by hand.
	if filtered():
		if offset.length() < 44.0 and Input.is_action_just_pressed("interact"):
			_collect()
		return
	if offset.length() < COLLECT_RADIUS:
		_collect()
	elif offset.length() < MAGNET_RADIUS * GameSettings.pickup_radius:
		global_position += offset.normalized() * MAGNET_SPEED * delta


## Whether the loot filter leaves this on the ground.
func filtered() -> bool:
	return item != null and item.is_equipment() and item.rarity < GameSettings.loot_filter


## What lies on the ground shows what it is worth: a column of light in its
## rarity colour rising behind it (taller, wider and brighter the rarer it
## is, with motes drifting up it for Epic and better), a pool of that light
## on the ground, and a glint now and then on a pile of gold. Drawn in hard
## pixel steps to match the art.
func _draw() -> void:
	if _naming and _card == null:
		var font := UITheme.body_bold()
		var words := item.display_name() if item.count == 1 else "%s x%d" % [item.display_name(), item.count]
		var hint_width := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x
		var at := Vector2(-roundf(hint_width / 2.0), -22.0)
		draw_string_outline(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, 4, Color(0, 0, 0, 0.85))
		draw_string(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, item.color())
	var pulse := 0.8 + 0.2 * sin(_age * 3.0)
	# A small shadow on the ground under it, narrower as it bobs up.
	var lift := -8.0 - _sprite.position.y
	var half := roundf(5.0 - lift * 0.5)
	draw_rect(Rect2(-half, 1, half * 2.0, 1), Color(0, 0, 0, 0.32))
	draw_rect(Rect2(-half + 2.0, 2, half * 2.0 - 4.0, 1), Color(0, 0, 0, 0.22))
	# Filtered gear: a dim mark, and a hint when the player is beside it.
	if filtered() and _player and _player.global_position.distance_to(global_position) < 44.0:
		var font := UITheme.body_bold()
		var words := "%s: pick up" % GameSettings.describe("interact").split(" / ")[0]
		draw_string_outline(font, Vector2(-30, -26), words, HORIZONTAL_ALIGNMENT_CENTER, 60, 8, 3, Color.BLACK)
		draw_string(font, Vector2(-30, -26), words, HORIZONTAL_ALIGNMENT_CENTER, 60, 8, UITheme.DIM)
	if item == null:
		# Gold: a soft warm pool, and a star-glint that comes and goes.
		_pixel_pool(Color(1.0, 0.82, 0.3), 7.0, 0.35 * pulse)
		var glint := fmod(_age, 1.6)
		if glint < 0.25:
			var at := (Vector2(4, -12) + Vector2(0, _sprite.position.y + 8.0)).round()
			var size := 1.0 + (1.0 - absf(glint - 0.125) / 0.125) * 2.0
			draw_rect(Rect2(at - Vector2(size, 0.5), Vector2(size * 2.0 + 1.0, 1)), Color(1, 1, 0.9))
			draw_rect(Rect2(at - Vector2(0.5, size), Vector2(1, size * 2.0 + 1.0)), Color(1, 1, 0.9))
		return
	var rarity := clampi(item.rarity, 0, BEAM_HEIGHT.size() - 1)
	var color := item.color()
	var notable: bool = rarity > 0 or item.is_equipment() or item.set_id != ""
	_pixel_pool(color, 6.0 + rarity * 1.5, (0.25 + rarity * 0.08) * pulse if notable else 0.12)
	if not notable:
		return
	var height := maxf(BEAM_HEIGHT[rarity], 24.0)
	var width := 4.0 + rarity * 1.5
	if airborne():
		return
	if _flash > 0.0:
		# The beam shoots up on landing: taller and white-hot, then settles.
		var shoot := _flash / 0.4
		height *= 1.0 + shoot * 1.5
		draw_rect(Rect2(Vector2(-roundf(width * 0.5), -height), Vector2(roundf(width), height)).abs(), Color(1, 1, 1, 0.45 * shoot))
	# The beam: bands that fade as they rise, a bright core, and a lit edge.
	var bands := 8
	for band in bands:
		var t := float(band) / bands
		var y0 := 2.0 - height * (band + 1) / bands
		var alpha := (1.0 - t) * (0.32 + rarity * 0.05) * pulse
		var w := roundf(width * (1.0 - t * 0.35))
		draw_rect(Rect2(Vector2(-w, y0).round(), Vector2(w * 2.0, height / bands + 1.0).round()), Color(color, alpha))
		draw_rect(Rect2(Vector2(-1, y0).round(), Vector2(2, height / bands + 1.0).round()), Color(color.lightened(0.6), alpha * 1.6))
	if rarity >= 3:
		# Motes drifting up the beam.
		for mote in rarity:
			var phase := fmod(_age * 0.6 + mote * 0.37, 1.0)
			var x := roundf(sin(mote * 2.3 + _age * 1.5) * (width - 1.0))
			var y := roundf(-phase * height)
			draw_rect(Rect2(x, y, 2, 2), Color(color.lightened(0.5), (1.0 - phase) * 0.9))


## A flat pool of light on the ground, as a stepped pixel ellipse.
func _pixel_pool(color: Color, radius: float, alpha: float) -> void:
	for ring in 3:
		var r := radius * (1.0 - ring * 0.3)
		var rows := int(ceilf(r * 0.45))
		for row in range(-rows, rows + 1):
			var half := roundf(r * sqrt(maxf(0.0, 1.0 - pow(float(row) / (r * 0.45 + 0.01), 2.0))))
			draw_rect(Rect2(-half, 3 + row, half * 2.0, 1), Color(color, alpha * (0.5 + ring * 0.25)))


func _collect() -> void:
	if reserved_for_other() and not net_granted:
		return
	if net_id != 0 and not net_granted:
		# Shared: ask first; the answer collects it (or it was someone else's).
		if _claiming or SharedWorld.current == null:
			return
		if item and not item.is_relic() and not _player.inventory.has_room_for(item):
			_player.pickup_full_feedback()
			_blocked_left = 2.5
			return
		_claiming = true
		visible = false
		SharedWorld.current.claim_pickup(self)
		return
	var text_position := _player.global_position + Vector2(0, -20)
	if item == null:
		Audio.play("pickup", -8.0)
		_player.inventory.add_gold(gold)
		Events.pickup_noted.emit("gold", gold, Color(0.95, 0.8, 0.3))
		queue_free()
		return
	var label := item.display_name() if item.count == 1 else "%s x%d" % [item.display_name(), item.count]
	if item.is_relic() and _player.relics.store(item) == "":
		Audio.play("pickup", -8.0)
		DamageNumber.spawn_text(get_parent(), text_position, "%s  (relic bag)" % label, item.color(), 13)
		Events.announcement.emit("RELIC FOUND", "%s  -  open the relic bag to wear it" % item.display_name())
		queue_free()
		return
	var picked_count := item.count
	if _player.inventory.add(item):
		Audio.play("pickup", -8.0)
		Events.pickup_noted.emit(item.display_name(), picked_count, item.color())
		Events.item_acquired.emit(item.to_dict())
		queue_free()
	else:
		_player.pickup_full_feedback()
		_blocked_left = 2.5

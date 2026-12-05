extends Enemy
## A stationary target using the ordinary hit and stagger interfaces. It
## never belongs to the enemy population or participates in shared kills.

const STAGGER_BAR := Rect2(-16, -53, 32, 4)


func _ready() -> void:
	practice_dummy = true
	rank = Rank.MINIBOSS
	display_name = "Practice Dummy"
	health.godmode = true
	_visual.hide()
	$HealthBar.hide()
	collision_layer = 0
	collision_mask = 0
	add_to_group("practice_dummies")
	add_to_group("combat_targets")


func take_damage(
	amount: float, _knockback: Vector2, critical: bool = false, weapon_type: String = "", element: String = "",
	_source_peer: int = 0, _source_at: Vector2 = Vector2.INF, _armor_pierce: float = 0.0
) -> float:
	if amount <= 0.0:
		return 0.0
	var applied := amount * (BROKEN_DAMAGE if broken_left > 0.0 else 1.0)
	_since_hurt = 0.0
	var color := Elements.color(element) if element != "" else (UITheme.ON_WORLD_GOLD if critical else UITheme.ON_WORLD)
	DamageNumber.spawn(get_parent(), global_position, applied, color, critical, 0.0)
	HitSpark.spawn(get_parent(), global_position + Vector2(0, -16), color, critical)
	if element == "":
		_build_stagger(critical, weapon_type)
	return applied


func _physics_process(delta: float) -> void:
	_since_hurt += delta
	broken_left = maxf(broken_left - delta, 0.0)
	if broken_left == 0.0 and _since_hurt > 2.0:
		stagger_meter = maxf(stagger_meter - 12.0 * delta, 0.0)
	if _since_hurt > 6.0:
		stagger_need = 100.0
	_update_statuses(delta)
	queue_redraw()


func _draw() -> void:
	if _since_hurt > 6.0:
		return
	draw_rect(STAGGER_BAR, Color(0.09, 0.06, 0.04, 0.95))
	var share := broken_left / BROKEN_SECONDS if broken_left > 0.0 else stagger_meter / maxf(stagger_need, 1.0)
	draw_rect(Rect2(STAGGER_BAR.position + Vector2.ONE, Vector2(30.0 * share, 2)), UITheme.ON_WORLD_GOLD if broken_left > 0.0 else UITheme.ON_WORLD_INFO)

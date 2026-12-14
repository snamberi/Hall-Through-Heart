class_name Health
extends Node
## Hit points for anything that can be hurt.

signal changed(current: float, maximum: float)
signal damaged(amount: float)
signal healed(amount: float)
signal died

@export var max_health := 100.0

var current := 0.0
## Dev mode's "god": no damage is taken.
var godmode := false
## Scales every heal (the player's "healing_received" stat).
var heal_multiplier := 1.0
## A fight's phase gate (the Heart): blows cannot bring it below this, and
## only this share of each blow is taken (1.0 = all of it).
var floor_health := 0.0
var damage_taken_scale := 1.0


func _ready() -> void:
	current = max_health


func is_dead() -> bool:
	return current <= 0.0


## Returns the health actually removed.
func take_damage(amount: float) -> float:
	if is_dead() or amount <= 0.0 or godmode:
		return 0.0
	var dealt := minf(amount * damage_taken_scale, current - floor_health)
	if dealt <= 0.0:
		return 0.0
	current -= dealt
	damaged.emit(dealt)
	changed.emit(current, max_health)
	if is_dead():
		died.emit()
	return dealt


func heal(amount: float, announce: bool = true) -> void:
	amount *= heal_multiplier
	if is_dead() or amount <= 0.0 or current >= max_health:
		return
	var restored := minf(amount, max_health - current)
	current += restored
	changed.emit(current, max_health)
	if announce:
		healed.emit(restored)


## Changes the maximum. Any increase is also added to current health.
func set_max_health(value: float) -> void:
	if is_equal_approx(value, max_health):
		return
	var gained := maxf(value - max_health, 0.0)
	max_health = value
	current = clampf(current + gained, 0.0, max_health)
	changed.emit(current, max_health)


func heal_full() -> void:
	current = max_health
	changed.emit(current, max_health)

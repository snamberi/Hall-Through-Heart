extends RefCounted
## Loot and items: drops tossed and landing, the compare verdict, UI sparks.


func test_drops_are_tossed_and_land(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var item := LootGenerator.make_equipment(10, 4)
	var pickup := Pickup.create(player, item)
	pickup.position = player.global_position + Vector2(300, 0)
	main.get_node("Loot").add_child(pickup)
	pickup.scatter()
	t.check(pickup.airborne(), "a drop flies before it lands")
	for i in 40:
		pickup._physics_process(0.02)
	t.check(not pickup.airborne(), "and comes to rest")
	t.check(pickup.position.distance_to(pickup.landing) < 1.5, "where it was tossed")
	t.equal(pickup._sprite.offset.y, 0.0, "back on the ground after its bounces")
	pickup.queue_free()


func test_compare_verdict(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var worn := LootGenerator.make_equipment(5, 0, "helmet")
	player.equipment.equip_directly(worn) if player.equipment.has_method("equip_directly") else null
	var better := LootGenerator.make_equipment(40, 3, "helmet")
	var text := ItemText.compare(better, player)
	t.check("Upgrade" in text and ItemText.ARROW_UP in text, "better gear says Upgrade, with an arrow")
	t.check(PowerRating.piece_points(better) > PowerRating.piece_points(worn), "measured like a power rating")
	t.check(ResourceLoader.exists(ItemText.ARROW_UP) and ResourceLoader.exists(ItemText.ARROW_DOWN), "the arrows are drawn")


func test_ui_sparks(t: TestContext) -> void:
	var main := await t.game()
	var holder := Control.new()
	holder.size = Vector2(48, 48)
	main.get_node("HUD").add_child(holder)
	UiSparks.glint(holder)
	UiSparks.forge(holder, Color(1, 0.7, 0.3))
	t.equal(holder.get_child_count(), 2, "a glint and a forge burst lie over the piece")
	await main.get_tree().create_timer(UiSparks.FORGE_SECONDS + 0.2, true, false, true).timeout
	t.equal(holder.get_child_count(), 0, "and clear themselves away")
	holder.queue_free()

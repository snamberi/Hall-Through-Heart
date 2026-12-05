class_name PactMenu
extends GameMenu
## The Pact's window (P): three pages in its navy and bronze.
##   Trials:  the trials offered, or the one you are sworn to.
##   Shadows: your shadow soldiers (a Shade Sovereign's), called or not.
##   Gates:   your hunter's rank, the open gates, Monarchs fallen, the Vigil.
## (Your attributes are spent in the Character screen.)

const PAGES: Array[Array] = [["trials", "Trials"], ["shadows", "Shadows"], ["gates", "Gates"]]
const ICE := Color("bfe4f0")
const BRONZE := Color("c8904a")

var _page := "trials"
var _tabs: Dictionary = {}
var _body: VBoxContainer
var _message: Label


func _build() -> void:
	var title := UITheme.heading("THE PACT", 30)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_color_override("font_color", ICE)
	content.add_child(title)
	var tabs := HBoxContainer.new()
	tabs.alignment = BoxContainer.ALIGNMENT_CENTER
	tabs.add_theme_constant_override("separation", 6)
	content.add_child(tabs)
	for page: Array in PAGES:
		var button := UITheme.tab(page[1], func() -> void:
			_page = page[0]
			refresh()
		, 150.0)
		tabs.add_child(button)
		_tabs[page[0]] = button
	var panel := UITheme.inset_panel()
	content.add_child(panel)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(760, 380)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	panel.add_child(scroll)
	_body = VBoxContainer.new()
	_body.add_theme_constant_override("separation", 8)
	_body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_body)
	_message = UITheme.label("", 14, UITheme.BAD)
	_message.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(_message)


func _pact() -> ThePact:
	return player.get_parent().get_node_or_null("ThePact")


func refresh() -> void:
	for id: String in _tabs:
		_tabs[id].set_pressed_no_signal(id == _page)
	for child in _body.get_children():
		child.queue_free()
	var pact := _pact()
	if pact == null:
		return
	if not pact.awakened:
		_body.add_child(_line("The Pact is not yours.", 18, ICE))
		_body.add_child(UITheme.paragraph("It is offered only to one who survives the Drowned Chapel: a crimson-and-gold gate that opens near you once you reach level %d. Find it, endure its bell, and touch its altar." % ThePact.CHAPEL_LEVEL, 740, 15, UITheme.TEXT))
		return
	if not _page in ["trials", "shadows", "gates"]:
		_page = "trials"
	match _page:
		"trials":
			_trials(pact)
		"shadows":
			_shadows()
		"gates":
			_gates(pact)


func _line(text: String, font_size: int = 15, color: Color = UITheme.TEXT) -> Label:
	var label := UITheme.strong(text, font_size, color)
	return label


func _trials(pact: ThePact) -> void:
	_body.add_child(_line("TRIALS OF THE PACT", 18, ICE))
	_body.add_child(UITheme.paragraph("Nothing runs until you swear. Keep a sworn trial for 3 attribute points, gold, and sometimes a gate key. Let its days run out and the Pact takes you to the Pit of Atonement; renounce it and your heart is weakened for a while.", 740, 14, UITheme.DIM))
	_body.add_child(UITheme.rule(740))
	if not pact.sworn.is_empty():
		var trial := pact.sworn
		var left := pact.days_left()
		_body.add_child(_line("SWORN:  %s" % ThePact.describe(trial), 17, BRONZE))
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 10)
		_body.add_child(row)
		var bar := ProgressBar.new()
		bar.show_percentage = false
		bar.custom_minimum_size = Vector2(420, 14)
		bar.max_value = int(trial["goal"])
		bar.value = float(trial["progress"])
		row.add_child(bar)
		row.add_child(_line("%d / %d" % [int(trial["progress"]), int(trial["goal"])], 14, UITheme.TEXT))
		_body.add_child(_line("%d day%s left  ·  judged at the dawn of day %d" % [left, "" if left == 1 else "s", int(trial["until"])], 14, Color("e0805a") if left <= 1 else UITheme.TEXT))
		_body.add_child(UITheme.button("Renounce the trial (weakened heart)", func() -> void:
			pact.renounce()
			refresh()
		, 340.0))
	else:
		if pact.offers.is_empty():
			_body.add_child(_line("No trial is offered today. New ones come with the morning.", 15, UITheme.DIM))
		for index in pact.offers.size():
			var offer: Dictionary = pact.offers[index]
			var card := PanelContainer.new()
			card.add_theme_stylebox_override("panel", UITheme.card("card", 6))
			var row := HBoxContainer.new()
			row.add_theme_constant_override("separation", 12)
			card.add_child(row)
			var words := VBoxContainer.new()
			words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(words)
			words.add_child(_line(ThePact.describe(offer), 16, ICE))
			var days := ThePact.days_of(offer["kind"])
			words.add_child(UITheme.label("%d day%s to keep it, once sworn" % [days, "" if days == 1 else "s"], 13, UITheme.DIM))
			row.add_child(UITheme.primary_button("Swear", func() -> void:
				_message.text = pact.swear(index)
				refresh()
			, 120.0))
			_body.add_child(card)
	_body.add_child(UITheme.rule(740))
	_body.add_child(_line("Kept %d  ·  Broken %d" % [pact.rites_finished, pact.trials_broken], 14, UITheme.DIM))
	if ThePact.JOBS.has(pact.job):
		_body.add_child(UITheme.paragraph("%s: %s" % [pact.job_name(), ThePact.JOBS[pact.job]["text"]], 740, 14, UITheme.GOOD))


func _shadows() -> void:
	var shadows: Shadows = player.get_parent().get_node_or_null("Shadows")
	if shadows == null or not shadows.can_raise():
		_body.add_child(_line("No shadows answer you.", 17, ICE))
		_body.add_child(UITheme.paragraph("Only a Shade Sovereign raises the fallen, and only a Necromancer can become one. That job is won in the Vigil of Ashes, a hidden quest the Pact offers a Necromancer at level %d." % ThePact.VIGIL_LEVEL, 740, 15, UITheme.TEXT))
		return
	_body.add_child(_line("SHADOWS  %d / %d" % [shadows.soldiers.size(), shadows.capacity()], 18, ICE))
	_body.add_child(UITheme.paragraph("Raise a fresh-fallen monster with %s (harder the greater it was). Swap places with the shadow nearest the pointer: %s." % [GameSettings.describe("raise_shadow"), GameSettings.describe("shadow_swap")], 740, 14, UITheme.DIM))
	_body.add_child(UITheme.primary_button("Send them into your shadow" if shadows.out else "Call them out", func() -> void:
		shadows.set_out(not shadows.out)
		refresh()
	, 300.0))
	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	_body.add_child(grid)
	for index in shadows.soldiers.size():
		var soldier: Dictionary = shadows.soldiers[index]
		var card := PanelContainer.new()
		card.add_theme_stylebox_override("panel", UITheme.card("card", 6))
		card.custom_minimum_size = Vector2(240, 70)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 6)
		card.add_child(row)
		var picture := TextureRect.new()
		var atlas := AtlasTexture.new()
		atlas.atlas = EnemyDB.sheet(str(soldier["species"]))
		atlas.region = EnemyDB.cell_region(atlas.atlas, Rect2(20, 22, 56, 56))
		picture.texture = atlas
		picture.custom_minimum_size = Vector2(52, 52)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		picture.modulate = Color(0.35, 0.28, 0.5)
		row.add_child(picture)
		var words := VBoxContainer.new()
		words.add_theme_constant_override("separation", 0)
		row.add_child(words)
		words.add_child(_line(str(soldier["name"]), 14, Color("c8a8f0")))
		words.add_child(UITheme.label("%s  ·  %d damage" % [["Soldier", "Elite", "Knight", "Commander", "Marshal"][clampi(int(soldier["rank"]), 0, 4)], roundi(shadows.damage_of(soldier))], 12, UITheme.DIM))
		var free := UITheme.button("Release", func() -> void:
			shadows.dismiss(index)
			refresh()
		, 90.0)
		words.add_child(free)
		grid.add_child(card)


func _gates(pact: ThePact) -> void:
	var gates: Gates = player.get_parent().get_node_or_null("Gates")
	if gates == null:
		return
	_body.add_child(_line("GATES  ·  %d cleared" % gates.cleared, 18, ICE))
	var rank: String = Gates.ORDER[gates.hunter_rank]
	var line := "HUNTER RANK  %s" % rank
	if gates.hunter_rank < Gates.ORDER.size() - 1:
		var next: String = Gates.ORDER[gates.hunter_rank + 1]
		line += "   ·   %d / %d %s-rank gates cleared toward %s (and level %d)" % [gates.cleared_at_rank, Gates.CLEARS_TO_RISE, rank, next, int(Gates.RANKS[next]["from"])]
	_body.add_child(_line(line, 15, Gates.RANKS[rank]["color"]))
	var here := (player.get_parent().get_node("World") as World).world_to_cell(player.global_position)
	if gates.gates.is_empty():
		_body.add_child(UITheme.label("No gate is open near you. New ones open with the days.", 14, UITheme.DIM))
	for gate: Dictionary in gates.gates:
		var cell := Vector2i(gate["cell"][0], gate["cell"][1])
		var colour: Color = Gates.RANKS[gate["rank"]]["color"]
		var today: int = (player.get_parent().get_node("DayNight") as DayNight).day
		var days_left: int = int(Gates.RANKS[gate["rank"]]["days"]) - (today - int(gate["day"]))
		var text := "%s-RANK%s  ·  %d tiles %s  ·  %s" % [gate["rank"], " (RED)" if gate["red"] else "", roundi(Vector2(cell - here).length()),
			Structures.compass(Vector2(cell - here)), "BROKEN" if gate["broken"] else "breaks in %d day%s" % [days_left, "" if days_left == 1 else "s"]]
		_body.add_child(_line(text, 15, Color("e0303a") if gate["red"] else colour))
	if not gates.monarchs_fallen.is_empty():
		_body.add_child(UITheme.rule(740))
		_body.add_child(_line("MONARCHS FALLEN", 15, Color("f05a4a")))
		for title: Variant in gates.monarchs_fallen:
			_body.add_child(UITheme.label(str(title), 14, UITheme.TEXT))
	_body.add_child(UITheme.rule(740))
	_body.add_child(_line("HIDDEN QUEST: THE VIGIL OF ASHES", 15, ICE))
	var problem := pact.vigil_problem()
	if pact.job != "":
		_body.add_child(UITheme.label("Done. You are a %s." % pact.job_name(), 14, UITheme.GOOD))
	else:
		_body.add_child(UITheme.paragraph("A job change, for Necromancers alone. Hold the grave-ring through five waves of the dead and their Warden.", 740, 14, UITheme.TEXT))
		var begin := UITheme.primary_button("Begin the Vigil", func() -> void:
			player.get_parent().get_node("Menus").close()
			_message.text = pact.begin_vigil()
		, 260.0)
		begin.disabled = problem != ""
		begin.tooltip_text = problem
		_body.add_child(begin)
		if problem != "":
			_body.add_child(UITheme.reason(problem, 740))

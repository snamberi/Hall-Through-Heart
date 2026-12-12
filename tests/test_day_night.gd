extends RefCounted
## The day and night clock: twelve real minutes of daylight, twelve of
## night, twenty-four for a blood moon, and a sky that changes smoothly.


## Real seconds the clock takes from `from` until night_hours changes.
func _seconds_until_turn(day: int, from: float) -> float:
	var clock := [day, from]
	var was := DayNight.night_hours(from)
	var seconds := 0.0
	while seconds < 4000.0:
		clock = DayNight.advance(clock[0], clock[1], 1.0)
		seconds += 1.0
		if DayNight.night_hours(clock[1]) != was:
			return seconds
	return seconds


func test_daylight_and_night_last_twelve_minutes(t: TestContext) -> void:
	var day := 1
	while DayNight.blood_moon_on(day, 0.9):
		day += 1
	t.equal(_seconds_until_turn(day, DayNight.NIGHT_END), 720.0, "daylight lasts twelve minutes")
	t.equal(_seconds_until_turn(day, DayNight.NIGHT_START), 720.0, "an ordinary night lasts twelve minutes")
	t.check(DayNight.night_hours(0.9) and DayNight.night_hours(0.1), "late evening and small hours are night")
	t.check(not DayNight.night_hours(0.3) and not DayNight.night_hours(0.7), "morning and afternoon are day")


func test_blood_moon_lasts_twenty_four_minutes(t: TestContext) -> void:
	var day := 3
	while not DayNight.blood_moon_on(day, 0.9) and day < 200:
		day += 1
	t.check(DayNight.blood_moon_on(day, 0.9), "some night is a blood moon")
	t.equal(_seconds_until_turn(day, DayNight.NIGHT_START), 1440.0, "a blood moon night lasts twenty-four minutes")
	t.check(DayNight.blood_moon_on(day + 1, 0.1), "it is still the blood moon after midnight")


func test_clock_turns_the_day_at_midnight(t: TestContext) -> void:
	var clock := DayNight.advance(4, 0.99, 120.0)
	t.equal(clock[0], 5, "the day number turns over at midnight")
	t.check(float(clock[1]) > 0.0 and float(clock[1]) < DayNight.NIGHT_END, "and the night goes on")


func test_sky_changes_smoothly(t: TestContext) -> void:
	var biggest := 0.0
	var before := DayNight.sky_at(0.0)
	for step in range(1, 2001):
		var colour := DayNight.sky_at(step / 2000.0)
		biggest = maxf(biggest, maxf(absf(colour.r - before.r), maxf(absf(colour.g - before.g), absf(colour.b - before.b))))
		before = colour
	t.check(biggest < 0.03, "no sudden jumps in the sky's colour (largest step %.3f)" % biggest)
	t.check(DayNight.sky_at(0.0).is_equal_approx(DayNight.sky_at(0.9999)), "midnight meets midnight")
	t.check(DayNight.sky_at(0.5).r > 0.95 and DayNight.sky_at(0.0).r < 0.3, "bright noon, dark midnight")


func test_blood_moon_holds_through_a_house(t: TestContext) -> void:
	var main := await t.game()
	var sky: DayNight = main.get_node("DayNight")
	var day := 3
	while not DayNight.blood_moon_on(day, 0.9) and day < 200:
		day += 1
	var told: Array[String] = []
	var record := func(title: String, _detail: String) -> void: told.append(title)
	var counted := [0]
	var count := func(stat: String, amount: int) -> void:
		if stat == "blood_moons":
			counted[0] += amount
	Events.announcement.connect(record)
	Events.codex_event.connect(count)
	sky.indoors = false
	sky.day = day
	sky.time = 0.9
	sky._process(0.01)
	t.check(DayNight.blood_moon, "the blood moon is up")
	sky.indoors = true
	sky._process(0.01)
	t.check(not DayNight.blood_moon, "its effects rest while the player is inside")
	sky.indoors = false
	sky._process(0.01)
	t.check(DayNight.blood_moon, "and it is still up on the way out")
	t.equal(told.count("A BLOOD MOON RISES"), 1, "it rises once")
	t.equal(told.count("THE BLOOD MOON SETS"), 0, "going indoors does not set it")
	sky.day = day + 1
	sky.time = 0.3
	sky._process(0.01)
	t.check(not DayNight.blood_moon, "it sets at dawn")
	t.equal(told.count("THE BLOOD MOON SETS"), 1, "and says so once")
	t.equal(counted[0], 1, "one blood moon lived through")
	Events.announcement.disconnect(record)
	Events.codex_event.disconnect(count)
	t.close_game()

class_name TavernDice
extends RefCounted
## Hearth Dice, the game villagers play after work: five dice each, one
## roll and one re-roll of whatever you don't keep, and the better hand
## takes the pot. The rules and the villagers' ways of playing live here;
## the table itself is DiceMenu.
##
## Hands, best first: five of a kind, four of a kind, full house, straight
## (five in a row), three of a kind, two pairs, a pair, nothing. Equal hands
## go to the higher dice in them, then the higher dice left over.
##
## Villagers play harder the further out their village lies (its level):
## the near ones play for fun, the far ones have played all their lives.
## The stakes grow with the village too, but stay small beside an errand's
## pay, and each villager plays a few games a day at most.

const DICE := 5
## Games a villager will play with you in one day.
const GAMES_A_DAY := 3
## Wins in a row that earn a prize (and every that many after).
const PRIZE_STREAK := 3

const HANDS: Array[String] = ["Nothing", "A pair", "Two pairs", "Three of a kind", "A straight",
	"A full house", "Four of a kind", "Five of a kind"]

## How each kind of player plays, by the village's level:
## "lazy" is how often they keep their first roll whatever it is; "chance"
## how often, when still behind, they roll one more die; "rerolls" how many
## times they roll again; "reads" whether they stand once they are ahead.
## "prizes" are [item, count] a streak can earn at their table.
const TIERS: Array[Dictionary] = [
	{"from": 1, "name": "Easygoing", "title": "Plays for fun, and doesn't think too hard about it.",
		"lazy": 0.25, "reads": false, "rerolls": 1, "chance": 0.0,
		"prizes": [["bread", 2], ["sweet_roll", 2], ["bandage", 2], ["health_potion", 1], ["torch", 2]]},
	{"from": 150, "name": "Regular", "title": "A regular at the tables: keeps good hands and chases straights.",
		"lazy": 0.0, "reads": false, "rerolls": 1, "chance": 0.0,
		"prizes": [["berry_tart", 2], ["ember_ale", 1], ["health_potion", 2], ["mana_potion", 2], ["stamina_tonic", 1]]},
	{"from": 450, "name": "Sharp", "title": "A sharp player: watches your hand, and often sneaks one more die.",
		"lazy": 0.0, "reads": true, "rerolls": 1, "chance": 0.5,
		"prizes": [["hunters_brew", 1], ["swiftfoot_tea", 1], ["might_elixir", 1], ["enchanted_dust", 2], ["treasure_map", 1]]},
	{"from": 800, "name": "Old Hand", "title": "An old hand: has played all their life, and rolls twice.",
		"lazy": 0.0, "reads": true, "rerolls": 2, "chance": 0.0,
		"prizes": [["sunroot_cordial", 1], ["sages_infusion", 1], ["ironbark_tonic", 1], ["enchanted_dust", 4], ["treasure_map", 1]]},
]


## Which kind of player a village of this level has (an index into TIERS).
static func tier_for(level: int) -> int:
	var found := 0
	for index in TIERS.size():
		if level >= int(TIERS[index]["from"]):
			found = index
	return found


## The three stakes on offer at a village of this level: small, middling and
## high. A small stake is about a sixteenth of an errand's pay there, so a
## day of games at the top stake is still well short of one errand.
static func stakes(level: int) -> Array[int]:
	var base := maxi(5, roundi((5.0 + maxi(level, 1) / 2.0) / 5.0) * 5)
	var result: Array[int] = [base, base * 2, base * 3]
	return result


static func roll(count: int, random: RandomNumberGenerator) -> Array[int]:
	var dice: Array[int] = []
	for i in count:
		dice.append(random.randi_range(1, 6))
	return dice


## Rolls again every die not kept (indices in `keep`).
static func reroll(hand: Array[int], keep: Array, random: RandomNumberGenerator) -> Array[int]:
	var result: Array[int] = []
	for i in hand.size():
		result.append(hand[i] if i in keep else random.randi_range(1, 6))
	return result


## How a hand ranks: [hand (an index into HANDS), then the faces in the
## order they count]. Compare two with compare().
static func score(hand: Array[int]) -> Array[int]:
	var counts := {}
	for face in hand:
		counts[face] = int(counts.get(face, 0)) + 1
	var order: Array[int] = hand.duplicate()
	order.sort_custom(func(a: int, b: int) -> bool:
		if counts[a] != counts[b]:
			return counts[a] > counts[b]
		return a > b
	)
	var sizes: Array = counts.values()
	sizes.sort()
	sizes.reverse()
	var low: int = hand.min()
	var high: int = hand.max()
	var rank := 0
	if sizes[0] == 5:
		rank = 7
	elif sizes[0] == 4:
		rank = 6
	elif sizes[0] == 3 and sizes[1] == 2:
		rank = 5
	elif counts.size() == 5 and high - low == 4:
		rank = 4
	elif sizes[0] == 3:
		rank = 3
	elif sizes[0] == 2 and sizes[1] == 2:
		rank = 2
	elif sizes[0] == 2:
		rank = 1
	var result: Array[int] = [rank]
	result.append_array(order)
	return result


## 1 if `a` beats `b`, -1 if it loses to it, 0 for a draw.
static func compare(a: Array[int], b: Array[int]) -> int:
	for i in mini(a.size(), b.size()):
		if a[i] != b[i]:
			return 1 if a[i] > b[i] else -1
	return 0


static func hand_name(hand: Array[int]) -> String:
	return HANDS[score(hand)[0]]


## The dice of the face there is most of (the higher face on a tie).
static func _biggest(hand: Array[int]) -> Array:
	var counts := {}
	for face in hand:
		counts[face] = int(counts.get(face, 0)) + 1
	var best := 0
	for face: int in counts:
		if best == 0 or counts[face] > counts[best] or (counts[face] == counts[best] and face > best):
			best = face
	var keep: Array = []
	for i in hand.size():
		if hand[i] == best:
			keep.append(i)
	return keep


static func _highest(hand: Array[int]) -> Array:
	var at := 0
	for i in hand.size():
		if hand[i] > hand[at]:
			at = i
	return [at]


## Four dice in a row, to chase a straight with (or [] if there are none).
static func _four_in_a_row(hand: Array[int]) -> Array:
	for run: Array in [[2, 3, 4, 5, 6], [1, 2, 3, 4, 5]]:
		var keep: Array = []
		var seen := {}
		for i in hand.size():
			if hand[i] in run and not seen.has(hand[i]):
				keep.append(i)
				seen[hand[i]] = true
		if keep.size() >= 4:
			return keep.slice(0, 4) if keep.size() > 4 else keep
	return []


## The dice a player who knows the game keeps: a made hand whole, both
## pairs of two pairs, the biggest group, four in a row, or the highest die.
static func good_keeps(hand: Array[int]) -> Array:
	var rank := score(hand)[0]
	if rank >= 4:
		return range(hand.size())
	if rank == 2:
		var counts := {}
		for face in hand:
			counts[face] = int(counts.get(face, 0)) + 1
		var keep: Array = []
		for i in hand.size():
			if counts[hand[i]] == 2:
				keep.append(i)
		return keep
	if rank > 0:
		return _biggest(hand)
	var run := _four_in_a_row(hand)
	return run if not run.is_empty() else _highest(hand)


## What a villager keeps, given their kind of play and the hand to beat.
static func keeps_for(hand: Array[int], tier: int, target: Array[int]) -> Array:
	var how: Dictionary = TIERS[tier]
	if how["reads"] and compare(score(hand), target) > 0:
		return range(hand.size())
	if tier == 0:
		var group := _biggest(hand)
		return group if group.size() >= 2 else _highest(hand)
	return good_keeps(hand)


## A villager's whole turn, from their first roll to their last: returns
## {"first": dice, "hand": dice, "rolls": how many times they rolled again}.
static func villager_turn(tier: int, target: Array[int], random: RandomNumberGenerator) -> Dictionary:
	var how: Dictionary = TIERS[tier]
	var first := roll(DICE, random)
	var hand := first
	var rolls := 0
	if random.randf() >= float(how["lazy"]):
		for i in int(how["rerolls"]):
			var keep := keeps_for(hand, tier, target)
			if keep.size() >= hand.size():
				break
			hand = reroll(hand, keep, random)
			rolls += 1
		# One more die, when still behind.
		if float(how["chance"]) > 0.0 and compare(score(hand), target) <= 0 and random.randf() < float(how["chance"]):
			var keep := keeps_for(hand, tier, target)
			if keep.size() < hand.size():
				var lowest := -1
				for i in hand.size():
					if not i in keep and (lowest < 0 or hand[i] < hand[lowest]):
						lowest = i
				var held: Array = range(hand.size())
				held.erase(lowest)
				hand = reroll(hand, held, random)
				rolls += 1
	return {"first": first, "hand": hand, "rolls": rolls}


## A prize for a streak at a table of this kind: [item, count].
static func prize(tier: int, random: RandomNumberGenerator) -> Array:
	var prizes: Array = TIERS[tier]["prizes"]
	return prizes[random.randi() % prizes.size()]

class_name Catalog
extends RefCounted
## The five sets and what every card is worth. Card ids are set * 26 + slot, and slot 25 is Gold.

enum Rarity { COMMON, RARE, SHINY, FULL_BLEED, GOLD }

const PER_SET := 26
const GOLD_SLOT := 25
const ROWS := 5
const COLUMNS := 5
const RARITY_NAMES := ["Common", "Rare", "Shiny", "Full Bleed", "Gold"]
## Three rows of C C R R S, then two of C C R F S.
const LAYOUT := [0, 0, 1, 1, 2, 0, 0, 1, 1, 2, 0, 0, 1, 1, 2, 0, 0, 1, 3, 2, 0, 0, 1, 3, 2, 4]

static var _sets: Array = []


static func sets() -> Array:
	if _sets.is_empty():
		_sets = (load("res://data/cards.json") as JSON).data["sets"]
	return _sets


static func box_count() -> int:
	return sets().size()


static func price(box: int) -> int:
	return int(sets()[box]["price"])


static func box_name(box: int) -> String:
	return sets()[box]["name"]


static func box_id(box: int) -> String:
	return sets()[box]["id"]


static func row_title(box: int, row: int) -> String:
	return sets()[box]["rows"][row]["title"]


static func set_of(card: int) -> int:
	@warning_ignore("integer_division")
	return card / PER_SET


static func slot_of(card: int) -> int:
	return card % PER_SET


static func row_of(card: int) -> int:
	@warning_ignore("integer_division")
	return slot_of(card) / COLUMNS


static func rarity(card: int) -> int:
	return LAYOUT[slot_of(card)]


static func value(card: int) -> int:
	return int(sets()[set_of(card)]["sell"][rarity(card)])


static func gold_of(box: int) -> int:
	return box * PER_SET + GOLD_SLOT


static func _entry(card: int) -> Array:
	var data: Dictionary = sets()[set_of(card)]
	if slot_of(card) == GOLD_SLOT:
		return data["gold"]
	return data["rows"][row_of(card)]["cards"][slot_of(card) % COLUMNS]


static func card_name(card: int) -> String:
	return _entry(card)[0]


static func flavor(card: int) -> String:
	return _entry(card)[1]


static func of_rarity(box: int, wanted: int) -> Array[int]:
	var found: Array[int] = []
	for slot in PER_SET:
		if LAYOUT[slot] == wanted:
			found.append(box * PER_SET + slot)
	return found


## Whole dollars above $100, cents only where they matter.
static func money(cents: int) -> String:
	@warning_ignore("integer_division")
	var dollars := cents / 100
	var digits := str(dollars)
	var grouped := ""
	for i in digits.length():
		if i > 0 and (digits.length() - i) % 3 == 0:
			grouped += ","
		grouped += digits[i]
	if cents % 100 == 0:
		return "$" + grouped
	return "$%s.%02d" % [grouped, cents % 100]

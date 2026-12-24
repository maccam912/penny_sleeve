class_name Catalog
extends RefCounted
## Base card IDs are set * 26 + slot. Keep them stable when appending new sets.

enum Rarity { COMMON, RARE, SHINY, FULL_BLEED, GOLD, MISPRINT, PRISM, ALT_ART }

const GROUP_SIZE := 5
const PER_SET := 26
const GOLD_SLOT := 25
const ROWS := 5
const COLUMNS := 5
const RARITY_NAMES := ["Common", "Rare", "Shiny", "Full Bleed", "Gold", "Misprint", "Prism", "Alternate Art"]
## One fixed range per printing. Adding a set never renumbers a player's discoveries.
const PRINT_STRIDE := 10_000
## Three rows of C C R R S, then two of C C R F S.
const LAYOUT := [0, 0, 1, 1, 2, 0, 0, 1, 1, 2, 0, 0, 1, 1, 2, 0, 0, 1, 3, 2, 0, 0, 1, 3, 2, 4]

static var _sets: Array = []


static func sets() -> Array:
	if _sets.is_empty():
		for path in ["res://data/cards.json", "res://data/legends.json"]:
			_sets.append_array((load(path) as JSON).data["sets"])
	return _sets


static func box_count() -> int:
	return sets().size()


static func tier(box: int) -> int:
	return box % GROUP_SIZE


static func price(box: int) -> int:
	return int(sets()[box]["price"])


static func box_name(box: int) -> String:
	return sets()[box]["name"]


static func box_id(box: int) -> String:
	return sets()[box]["id"]


static func row_title(box: int, row: int) -> String:
	return sets()[box]["rows"][row]["title"]


static func extra(base: int, kind: int) -> int:
	return base_card(base) + (kind - Rarity.GOLD) * PRINT_STRIDE


static func is_extra(card: int) -> bool:
	return card >= PRINT_STRIDE


static func base_card(card: int) -> int:
	return card % PRINT_STRIDE


static func set_of(card: int) -> int:
	@warning_ignore("integer_division")
	return base_card(card) / PER_SET


static func slot_of(card: int) -> int:
	return base_card(card) % PER_SET


static func row_of(card: int) -> int:
	@warning_ignore("integer_division")
	return slot_of(card) / COLUMNS


static func rarity(card: int) -> int:
	if is_extra(card):
		@warning_ignore("integer_division")
		return Rarity.GOLD + card / PRINT_STRIDE
	return LAYOUT[slot_of(card)]


static func valid(card: int) -> bool:
	if card < 0 or set_of(card) >= box_count():
		return false
	var kind := rarity(card)
	if kind == Rarity.ALT_ART:
		return set_of(card) >= GROUP_SIZE and slot_of(card) == GOLD_SLOT
	return kind < Rarity.ALT_ART


static func value(card: int) -> int:
	var sell: Array = sets()[set_of(card)]["sell"]
	var price := int(sell[LAYOUT[slot_of(card)]])
	# Even a misprinted Gold should be worth more than the usual Gold.
	match rarity(card):
		Rarity.MISPRINT:
			return price + 5 * int(sell[Rarity.SHINY])
		Rarity.PRISM:
			return price + 4 * int(sell[Rarity.FULL_BLEED])
		Rarity.ALT_ART:
			return price * 2
	return price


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


## The regular card pool for dealing a box. Extra printings roll separately.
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

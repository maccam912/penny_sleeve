class_name Shop
extends RefCounted
## Pack, collection and sales rules. Nothing in here knows about screens, thumbs or sound.
##
## A pack is a Dictionary: cards (worst first, best last) and wrap, the wrapper's
## own small difference in weight. Listed hits are dealt with the box. Unlisted
## printings roll once, on purchase, and are saved with the rest of the hand.

const PACKS := 10
const JAR_SIZE := 40
const GOLD_ODDS := 1.0 / 150.0
const SECOND_RARE_ODDS := 1.0 / 12.0
const MISPRINT_ODDS := 1.0 / 38.0
const PRISM_ODDS := 1.0 / 140.0
const ALT_ART_ODDS := 1.0 / 800.0
## How much a hit weighs, measured against the ordinary spread between wrappers.
const HIT_WEIGHT := 1.0
const WRAP_SPREAD := 0.9
const SAVE_VERSION := 2

var rng := RandomNumberGenerator.new()
var cents := 0
var boxes: Array = []
var binder := {}
var jar := 0
var tickets: Array[int] = []
var rows_done := {}
var sets_done := {}
var best_box := Catalog.GROUP_SIZE
var duel := {}
## Cards from the open pack that have not been put down yet, worst first.
var hand: Array[int] = []
var hand_box := 0
var last_sale := {}
var _earlier_sales: Array[Dictionary] = []
var _reviewing := false
var stats := {"ripped": 0, "bonus": 0, "hits": 0, "golds": 0, "sold": 0, "earned": 0}


func _init(new_seed := -1) -> void:
	if new_seed < 0:
		rng.randomize()
	else:
		rng.seed = new_seed
	for box in Catalog.box_count():
		tickets.append(0)
		boxes.append(_fresh_box(box))


# --- Boxes -------------------------------------------------------------------

func _fresh_box(box: int) -> Dictionary:
	# Weather boxes vary around two Shinies. Both kinds of listed hit are
	# always obtainable from a fresh box. Keep the original Classics deal.
	var shiny_count := 2
	if box >= Catalog.GROUP_SIZE:
		shiny_count = 1 + rng.randi_range(0, 1) + rng.randi_range(0, 1)
	var hits := [Catalog.Rarity.FULL_BLEED]
	for i in shiny_count:
		hits.push_front(Catalog.Rarity.SHINY)
	while hits.size() < PACKS:
		hits.append(Catalog.Rarity.RARE)
	_shuffle(hits)
	var packs := []
	for best: int in hits:
		var cards: Array[int] = []
		var commons := Catalog.of_rarity(box, Catalog.Rarity.COMMON)
		_shuffle(commons)
		cards.assign(commons.slice(0, 4))
		cards.append(_pick(Catalog.of_rarity(box, best)))
		if rng.randf() < GOLD_ODDS:
			cards.pop_front()
			cards.append(Catalog.gold_of(box))
		packs.append({"cards": cards, "wrap": rng.randfn(0.0, WRAP_SPREAD)})
	return {"packs": packs, "helped": false}


func _shuffle(list: Array) -> void:
	for i in range(list.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var held = list[i]
		list[i] = list[j]
		list[j] = held


func _pick(list: Array[int]) -> int:
	return list[rng.randi_range(0, list.size() - 1)]


## The slot in a pack that holds its Shiny or Full Bleed, or -1 for a dud.
static func hit_slot(pack: Dictionary) -> int:
	for i in pack["cards"].size():
		var kind := Catalog.rarity(pack["cards"][i])
		if kind == Catalog.Rarity.SHINY or kind == Catalog.Rarity.FULL_BLEED:
			return i
	return -1


func present(box: int) -> Array[int]:
	var found: Array[int] = []
	for i in PACKS:
		if boxes[box]["packs"][i] != null:
			found.append(i)
	return found


func packs_left(box: int) -> int:
	return present(box).size()


func count_left(box: int, kind: int) -> int:
	var total := 0
	for i in present(box):
		for card: int in boxes[box]["packs"][i]["cards"]:
			total += int(Catalog.rarity(card) == kind)
	return total


func hits_left(box: int) -> int:
	return count_left(box, Catalog.Rarity.SHINY) + count_left(box, Catalog.Rarity.FULL_BLEED)


## Only the promised hits appear on the label.
func label(box: int) -> String:
	var parts: PackedStringArray = []
	var shiny := count_left(box, Catalog.Rarity.SHINY)
	var bleed := count_left(box, Catalog.Rarity.FULL_BLEED)
	if shiny:
		parts.append("%d shiny" % shiny)
	if bleed:
		parts.append("%d full bleed" % bleed)
	if parts.is_empty():
		parts.append("all listed hits found")
	var left := packs_left(box)
	parts.append("%d pack%s left" % [left, "" if left == 1 else "s"])
	return ", ".join(parts)


## How heavy a pack feels, roughly -1.5 to 2.5. Gold weighs nothing extra.
func weight(box: int, index: int) -> float:
	var pack: Dictionary = boxes[box]["packs"][index]
	return pack["wrap"] + (HIT_WEIGHT if hit_slot(pack) >= 0 else 0.0)


# --- Buying ------------------------------------------------------------------

## Why the next pack from this box costs nothing, or "" if it costs money.
func free_reason(box: int) -> String:
	if Catalog.price(box) == 0:
		return "free"
	if hits_left(box) == 0:
		return "found"
	if tickets[box] > 0:
		return "ticket"
	return ""


func cost(box: int) -> int:
	return Catalog.price(box) if free_reason(box) == "" else 0


func can_buy(box: int) -> bool:
	return hand.is_empty() and cents >= cost(box)


## Call when a pack leaves the box in the player's fingers, before they feel its weight.
func lift(box: int, index: int) -> float:
	_quiet_help(box, index)
	return weight(box, index)


## Your last money on a dud comes through more often than it should. Half the time a
## Shiny from elsewhere in the same box trades places into this pack. It is decided
## once per purchase, on the first pack lifted. No hit is added and no count changes.
func _quiet_help(box: int, index: int) -> void:
	var state: Dictionary = boxes[box]
	var price := cost(box)
	if state["helped"] or price == 0 or cents < price or cents - price >= price:
		return
	state["helped"] = true
	var mine: Dictionary = state["packs"][index]
	if hit_slot(mine) >= 0 or rng.randf() >= 0.5:
		return
	var givers: Array[int] = []
	for i in present(box):
		var slot := hit_slot(state["packs"][i])
		if slot >= 0 and Catalog.rarity(state["packs"][i]["cards"][slot]) == Catalog.Rarity.SHINY:
			givers.append(i)
	if givers.is_empty():
		return
	var theirs: Dictionary = state["packs"][_pick(givers)]
	var give := hit_slot(theirs)
	var take := _rare_slot(mine)
	var shiny: int = theirs["cards"][give]
	theirs["cards"][give] = mine["cards"][take]
	mine["cards"][take] = shiny


static func _rare_slot(pack: Dictionary) -> int:
	for i in pack["cards"].size():
		if Catalog.rarity(pack["cards"][i]) == Catalog.Rarity.RARE:
			return i
	return -1


## Pay for a pack and take its cards. Returns false and changes nothing if you can't.
func open(box: int, index: int) -> bool:
	if not can_buy(box) or boxes[box]["packs"][index] == null:
		return false
	var reason := free_reason(box)
	cents -= cost(box)
	if reason == "ticket":
		tickets[box] -= 1
	if reason == "ticket" or reason == "found":
		stats["bonus"] += 1
	var pack: Dictionary = boxes[box]["packs"][index]
	hand.assign(pack["cards"])
	hand_box = box
	boxes[box]["packs"][index] = null
	boxes[box]["helped"] = false
	if Catalog.tier(box) >= Catalog.tier(best_box):
		best_box = box
	last_sale = {}
	_earlier_sales.clear()
	_reviewing = false
	stats["ripped"] += 1
	stats["hits"] += int(hit_slot(pack) >= 0)
	stats["golds"] += int(Catalog.rarity(hand[-1]) == Catalog.Rarity.GOLD)
	_surprises(box)
	return true


## Neither roll depends on price, tickets, wrapper weight or the remaining hits.
func _surprises(box: int) -> void:
	if rng.randf() < SECOND_RARE_ODDS:
		# Trade a common for a different rare, preserving the usual hit and any Gold.
		hand.pop_front()
		var slot := 2 if hand[-1] == Catalog.gold_of(box) else 3
		var choices := Catalog.of_rarity(box, Catalog.Rarity.RARE)
		choices.erase(hand[slot])
		hand.insert(slot, _pick(choices))

	# The original sets have no alternate paintings, so that roll gives a Prism.
	var roll := rng.randf()
	if roll < ALT_ART_ODDS and box >= Catalog.GROUP_SIZE:
		hand.append(Catalog.extra(Catalog.gold_of(box), Catalog.Rarity.ALT_ART))
	elif roll < ALT_ART_ODDS + PRISM_ODDS + MISPRINT_ODDS:
		var kind := Catalog.Rarity.PRISM if roll < ALT_ART_ODDS + PRISM_ODDS else Catalog.Rarity.MISPRINT
		var base := box * Catalog.PER_SET + rng.randi_range(0, Catalog.PER_SET - 1)
		hand.append(Catalog.extra(base, kind))


## Put a new box out once the old one is empty. Returns true if it did.
func restock(box: int) -> bool:
	if packs_left(box) > 0:
		return false
	boxes[box] = _fresh_box(box)
	return true


# --- Putting cards down --------------------------------------------------------

func owned(card: int) -> bool:
	return binder.has(card)


## Only a card you don't have yet can go in the binder.
func can_keep(card: int) -> bool:
	return not owned(card)


func can_sell(card: int) -> bool:
	return Catalog.value(card) > 0


## Commons take care of themselves: new ones to the binder, extras to the jar.
## Returns what happened, for the table to act out.
func put_common(card: int) -> Dictionary:
	hand.erase(card)
	if can_keep(card):
		return _bind(card)
	jar += 1
	var result := {"to": "jar", "jar": jar, "ticket": -1}
	if jar >= JAR_SIZE:
		jar -= JAR_SIZE
		var prize := row_prize(best_box)
		tickets[prize] += 1
		result["ticket"] = prize
	return result


func keep(card: int) -> Dictionary:
	if not can_keep(card):
		return {}
	_reviewing = false
	hand.erase(card)
	return _bind(card)


func sell(card: int) -> int:
	var earned := Catalog.value(card)
	hand.erase(card)
	cents += earned
	stats["sold"] += 1
	stats["earned"] += earned
	# Confirming a sale during review advances to the previous card. A
	# duplicate you have to sell again must never bury the earlier sales.
	if not _reviewing:
		if not last_sale.is_empty():
			_earlier_sales.append(last_sale)
		last_sale = {"card": card, "cents": earned}
	_reviewing = false
	return earned


## Review each sale from this pack once, newest first.
func can_take_back() -> bool:
	return not last_sale.is_empty() and hand.is_empty() and cents >= last_sale["cents"]


func take_back() -> int:
	if not can_take_back():
		return -1
	var card: int = last_sale["card"]
	cents -= last_sale["cents"]
	stats["sold"] -= 1
	stats["earned"] -= last_sale["cents"]
	last_sale = _earlier_sales.pop_back() if not _earlier_sales.is_empty() else {}
	_reviewing = true
	hand_box = Catalog.set_of(card)
	hand.append(card)
	return card


func row_count(box: int, row: int) -> int:
	var total := 0
	for column in Catalog.COLUMNS:
		total += int(owned(box * Catalog.PER_SET + row * Catalog.COLUMNS + column))
	return total


func set_count(box: int) -> int:
	var total := 0
	for row in Catalog.ROWS:
		total += row_count(box, row)
	return total


## A free box pays a pack from the first paid box on the same shelf.
static func row_prize(box: int) -> int:
	return box + 1 if Catalog.tier(box) == 0 else box


func _bind(card: int) -> Dictionary:
	var box := Catalog.set_of(card)
	binder[card] = true
	var result := {"to": "binder", "row": -1, "ticket": -1, "gold": -1, "bonus": 0}
	if Catalog.is_extra(card) or Catalog.slot_of(card) == Catalog.GOLD_SLOT:
		return result
	var row := Catalog.row_of(card)
	var row_key := box * Catalog.ROWS + row
	if row_count(box, row) == Catalog.COLUMNS and not rows_done.has(row_key):
		rows_done[row_key] = true
		tickets[row_prize(box)] += 1
		result["row"] = row
		result["ticket"] = row_prize(box)
	if set_count(box) == Catalog.ROWS * Catalog.COLUMNS and not sets_done.has(box):
		sets_done[box] = true
		var gold := Catalog.gold_of(box)
		result["gold"] = gold
		if owned(gold):
			# Already pulled it the hard way, so the promised one is paid in cash.
			result["bonus"] = Catalog.value(gold)
			cents += result["bonus"]
		else:
			binder[gold] = true
	return result


# --- Saving --------------------------------------------------------------------

func to_dict() -> Dictionary:
	return {"version": SAVE_VERSION, "rng": str(rng.state), "cents": cents, "boxes": boxes,
		"binder": binder.keys(), "jar": jar, "tickets": tickets, "rows": rows_done.keys(),
		"sets": sets_done.keys(), "best": best_box, "hand": hand, "hand_box": hand_box,
		"last_sale": last_sale, "earlier_sales": _earlier_sales, "reviewing": _reviewing,
		"stats": stats, "duel": duel}


## Returns null for anything that isn't a complete, sensible save.
static func from_dict(data: Dictionary) -> Shop:
	var version := int(data.get("version", 0))
	if version != 1 and version != SAVE_VERSION:
		return null
	# Version 1 has exactly the original shelf. Deal the new shelves from the
	# player's saved state, then restore the RNG for their next pack.
	var total := Catalog.GROUP_SIZE if version == 1 else Catalog.box_count()
	for key in ["boxes", "tickets", "binder", "rows", "sets", "hand"]:
		if not data.get(key) is Array:
			return null
	if data["boxes"].size() != total or data["tickets"].size() != total:
		return null
	if not data.has_all(["rng", "cents", "jar", "best"]) or not data.get("stats") is Dictionary:
		return null
	if not data.get("duel", {}) is Dictionary or not data.get("last_sale", {}) is Dictionary:
		return null
	var shop := Shop.new(str(data["rng"]).hash())
	shop.rng.state = str(data["rng"]).to_int()
	shop.cents = maxi(0, int(data["cents"]))
	shop.jar = int(data["jar"])
	shop.best_box = int(data["best"])
	shop.hand_box = int(data.get("hand_box", 0))
	if shop.jar < 0 or shop.jar >= JAR_SIZE or shop.best_box < 0 or shop.best_box >= total:
		return null
	if shop.hand_box < 0 or shop.hand_box >= total or data["hand"].size() > 6:
		return null
	for box in total:
		if not data["boxes"][box] is Dictionary:
			return null
		var saved: Dictionary = data["boxes"][box]
		if not saved.get("packs") is Array or saved["packs"].size() != PACKS or not saved.has("helped"):
			return null
		var packs := []
		for pack in saved["packs"]:
			if pack == null:
				packs.append(null)
				continue
			if not pack is Dictionary or not pack.has("wrap") or not pack.get("cards") is Array:
				return null
			if pack["cards"].size() != 5:
				return null
			var cards: Array[int] = []
			for card in pack["cards"]:
				if not _saved_card(card, version) or Catalog.set_of(card) != box or Catalog.is_extra(card):
					return null
				cards.append(int(card))
			packs.append({"cards": cards, "wrap": float(pack["wrap"])})
		shop.boxes[box] = {"packs": packs, "helped": bool(saved["helped"])}
		shop.tickets[box] = int(data["tickets"][box])
		if shop.tickets[box] < 0:
			return null
	for card in data["binder"]:
		if not _saved_card(card, version):
			return null
		shop.binder[int(card)] = true
	for key in data["rows"]:
		shop.rows_done[int(key)] = true
	for key in data["sets"]:
		shop.sets_done[int(key)] = true
	for card in data["hand"]:
		if not _saved_card(card, version) or Catalog.set_of(card) != shop.hand_box:
			return null
		shop.hand.append(int(card))
	var earlier = data.get("earlier_sales", [])
	var last: Dictionary = data.get("last_sale", {})
	if not earlier is Array or earlier.size() > 5 or (last.is_empty() and not earlier.is_empty()):
		return null
	for sale in earlier:
		if not _saved_sale(sale, version):
			return null
		shop._earlier_sales.append({"card": int(sale["card"]), "cents": int(sale["cents"])})
	if not last.is_empty():
		if not _saved_sale(last, version):
			return null
		shop.last_sale = {"card": int(last["card"]), "cents": int(last["cents"])}
	shop._reviewing = bool(data.get("reviewing", false))
	if shop._reviewing and shop.hand.size() != 1:
		return null
	for key in shop.stats:
		shop.stats[key] = int(data["stats"].get(key, 0))
	shop.duel = data.get("duel", {}).duplicate(true)
	if shop.duel.has("wins"):
		shop.duel["wins"] = int(shop.duel["wins"])
	return shop


static func _saved_card(card: Variant, version: int) -> bool:
	if not (card is int or card is float) or card != int(card):
		return false
	if version == 1:
		return card >= 0 and card < Catalog.GROUP_SIZE * Catalog.PER_SET
	return Catalog.valid(int(card))


static func _saved_sale(sale: Variant, version: int) -> bool:
	if not sale is Dictionary or not _saved_card(sale.get("card"), version):
		return false
	var amount = sale.get("cents")
	return (amount is int or amount is float) and amount == int(amount) and amount > 0

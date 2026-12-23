class_name Shop
extends RefCounted
## Every rule in the game. Nothing in here knows about screens, thumbs or sound.
##
## A pack is a Dictionary: cards (worst first, best last) and wrap, the wrapper's
## own small difference in weight. Cards are dealt when the box is opened, so a
## label is always a plain count of what is really still inside.

const PACKS := 10
const JAR_SIZE := 40
const GOLD_ODDS := 1.0 / 150.0
## How much a hit weighs, measured against the ordinary spread between wrappers.
const HIT_WEIGHT := 1.0
const WRAP_SPREAD := 0.9
const SAVE_VERSION := 1

var rng := RandomNumberGenerator.new()
var cents := 0
var boxes: Array = []
var binder := {}
var jar := 0
var tickets: Array[int] = []
var rows_done := {}
var sets_done := {}
var best_box := 0
## Cards from the open pack that have not been put down yet, worst first.
var hand: Array[int] = []
var hand_box := 0
var last_sale := {}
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
	var hits := [Catalog.Rarity.SHINY, Catalog.Rarity.SHINY, Catalog.Rarity.FULL_BLEED]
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


## What the label on the box says. Gold is never mentioned.
func label(box: int) -> String:
	var parts: PackedStringArray = []
	var shiny := count_left(box, Catalog.Rarity.SHINY)
	var bleed := count_left(box, Catalog.Rarity.FULL_BLEED)
	if shiny:
		parts.append("%d shiny" % shiny)
	if bleed:
		parts.append("%d full bleed" % bleed)
	if parts.is_empty():
		parts.append("every hit found")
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
	best_box = maxi(best_box, box)
	last_sale = {}
	stats["ripped"] += 1
	stats["hits"] += int(hit_slot(pack) >= 0)
	stats["golds"] += int(Catalog.rarity(hand[-1]) == Catalog.Rarity.GOLD)
	return true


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
		tickets[best_box] += 1
		result["ticket"] = best_box
	return result


func keep(card: int) -> Dictionary:
	if not can_keep(card):
		return {}
	hand.erase(card)
	return _bind(card)


func sell(card: int) -> int:
	var earned := Catalog.value(card)
	hand.erase(card)
	cents += earned
	stats["sold"] += 1
	stats["earned"] += earned
	last_sale = {"card": card, "cents": earned}
	return earned


## Peel the sticker off the last card sold, as long as no other pack has been opened.
func can_take_back() -> bool:
	return not last_sale.is_empty() and hand.is_empty() and cents >= last_sale["cents"]


func take_back() -> int:
	if not can_take_back():
		return -1
	var card: int = last_sale["card"]
	cents -= last_sale["cents"]
	stats["sold"] -= 1
	stats["earned"] -= last_sale["cents"]
	last_sale = {}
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


## Which box a finished row pays out in. Around the House is already free, so its
## rows pay with a pack from The Garage. Every other row pays from its own box.
static func row_prize(box: int) -> int:
	return maxi(box, 1)


func _bind(card: int) -> Dictionary:
	var box := Catalog.set_of(card)
	binder[card] = true
	var result := {"to": "binder", "row": -1, "ticket": -1, "gold": -1, "bonus": 0}
	if Catalog.slot_of(card) == Catalog.GOLD_SLOT:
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
		"last_sale": last_sale, "stats": stats}


## Returns null for anything that isn't a complete, sensible save.
static func from_dict(data: Dictionary) -> Shop:
	if int(data.get("version", 0)) != SAVE_VERSION:
		return null
	for key in ["rng", "cents", "boxes", "binder", "jar", "tickets", "rows", "sets", "best", "hand", "stats"]:
		if not data.has(key):
			return null
	var shop := Shop.new(0)
	var total := Catalog.box_count()
	if data["boxes"].size() != total or data["tickets"].size() != total:
		return null
	shop.rng.state = str(data["rng"]).to_int()
	shop.cents = maxi(0, int(data["cents"]))
	for box in total:
		var saved: Dictionary = data["boxes"][box]
		if saved["packs"].size() != PACKS:
			return null
		var packs := []
		for pack in saved["packs"]:
			if pack == null:
				packs.append(null)
				continue
			var cards: Array[int] = []
			for card in pack["cards"]:
				cards.append(int(card))
			packs.append({"cards": cards, "wrap": float(pack["wrap"])})
		shop.boxes[box] = {"packs": packs, "helped": bool(saved["helped"])}
		shop.tickets[box] = int(data["tickets"][box])
	for card in data["binder"]:
		shop.binder[int(card)] = true
	for key in data["rows"]:
		shop.rows_done[int(key)] = true
	for key in data["sets"]:
		shop.sets_done[int(key)] = true
	shop.jar = int(data["jar"])
	shop.best_box = int(data["best"])
	for card in data["hand"]:
		shop.hand.append(int(card))
	shop.hand_box = int(data.get("hand_box", 0))
	var sale: Dictionary = data.get("last_sale", {})
	if not sale.is_empty():
		shop.last_sale = {"card": int(sale["card"]), "cents": int(sale["cents"])}
	for key in shop.stats:
		shop.stats[key] = int(data["stats"].get(key, 0))
	return shop

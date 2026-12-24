extends SceneTree
## Plays thousands of games with the real rules to check the balance.
## godot --headless --script res://tools/simulate.gd -- [players] [packs] [cushion] [type] [shelf]
## The cushion is how many packs' worth of money a player wants before moving up a box.
## Choose style 0–4 and shelf 0 (original), 1 or 2. Omit or use -1 for all.
## These players only open packs. They do not earn tickets from optional duels.

const TOP_TIER := Catalog.GROUP_SIZE - 1

const STYLES := [
	{"name": "Sells everything", "keep": "none", "feel": 0.0},
	{"name": "Sells hits on the way up, collects later", "keep": "later", "feel": 0.0},
	{"name": "Keeps one of everything", "keep": "all", "feel": 0.0},
	{"name": "Keeps nearly everything, good feel for weight", "keep": "most", "feel": 0.6},
	{"name": "Keeps nearly everything, great feel for weight", "keep": "most", "feel": 1.0},
]


var cushion := 2
var starters: Array[int] = []
var paid: Array[int] = []


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var players := int(args[0]) if args.size() > 0 else 400
	var packs := int(args[1]) if args.size() > 1 else 600
	cushion = int(args[2]) if args.size() > 2 else cushion
	var style_id := int(args[3]) if args.size() > 3 else -1
	var shelf := int(args[4]) if args.size() > 4 else -1
	@warning_ignore("integer_division")
	var count := Catalog.box_count() / Catalog.GROUP_SIZE
	if players < 1 or packs < 1 or cushion < 1 or style_id < -1 or style_id >= STYLES.size() or shelf < -1 or shelf >= count:
		printerr("Expected positive players, packs and cushion, style -1..4 and shelf -1..%d" % (count - 1))
		quit(1)
		return
	# Start on the front shelf. Prefer the most expensive affordable tier across all shelves.
	for i in count:
		var group := (i + 1) % count
		if shelf < 0 or shelf == group:
			starters.append(group * Catalog.GROUP_SIZE)
	for tier in range(TOP_TIER, 0, -1):
		for first in starters:
			paid.append(first + tier)
	print("%d players of each type, %d packs, %d sets, moving up with money for %d" % [players, packs, starters.size() + paid.size(), cushion])
	print("%-48s %6s %6s %6s %6s %6s %6s %6s" % ["player", "$250@", "binder", "hits%", "extra%", "bonus%", "dry", "last%"])
	var chosen := [STYLES[style_id]] if style_id >= 0 else STYLES
	for style: Dictionary in chosen:
		var top := []
		var full := []
		var dry := []
		var hits := 0
		var extras := 0
		var bonus := 0
		var last := [0, 0]
		for n in players:
			var run := play(Shop.new(n * 7919 + 13), style, packs, last)
			top.append(run["top"])
			full.append(run["full"])
			dry.append(run["dry"])
			hits += run["hits"]
			extras += run["extras"]
			bonus += run["bonus"]
		for list in [top, full, dry]:
			list.sort()
		@warning_ignore("integer_division")
		var mid := players / 2
		print("%-48s %6s %6s %6.1f %6.1f %6.1f %6d %6.1f" % [style["name"], _show(top[mid]), _show(full[mid]),
			100.0 * hits / (players * packs), 100.0 * extras / (players * packs), 100.0 * bonus / (players * packs), dry[mid],
			100.0 * last[0] / maxi(1, last[1])])
	quit()


func _show(value: int) -> String:
	return str(value) if value < 100000 else "never"


func play(shop: Shop, style: Dictionary, packs: int, last: Array) -> Dictionary:
	var run := {"top": 100000, "full": 100000, "dry": 0, "hits": 0, "extras": 0, "bonus": 0}
	var dry := 0
	for n in packs:
		var box := choose_box(shop, style)
		if Catalog.tier(box) == TOP_TIER:
			run["top"] = mini(run["top"], n + 1)
		var cost := shop.cost(box)
		var is_last := cost > 0 and shop.cents - cost < cost
		var index := choose_pack(shop, box, style["feel"])
		shop.lift(box, index)
		var is_hit := Shop.hit_slot(shop.boxes[box]["packs"][index]) >= 0
		if is_last:
			last[1] += 1
			last[0] += int(is_hit)
		var opened := shop.open(box, index)
		assert(opened)
		run["extras"] += int(Catalog.is_extra(shop.hand[-1]))
		dry = 0 if is_hit else dry + 1
		run["dry"] = maxi(run["dry"], dry)
		while not shop.hand.is_empty():
			var card: int = shop.hand[0]
			if Catalog.rarity(card) == Catalog.Rarity.COMMON:
				shop.put_common(card)
			elif shop.can_keep(card) and wants(shop, card, style["keep"]):
				shop.keep(card)
			else:
				shop.sell(card)
		shop.restock(box)
		if shop.sets_done.size() == starters.size() + paid.size():
			run["full"] = mini(run["full"], n + 1)
	run["hits"] = shop.stats["hits"]
	run["bonus"] = shop.stats["bonus"]
	return run


func wants(shop: Shop, card: int, keep: String) -> bool:
	var reached_top := Catalog.tier(shop.best_box) == TOP_TIER
	match keep:
		"none": return false
		"all": return true
		"later": return reached_top or Catalog.rarity(card) == Catalog.Rarity.RARE
		"most": return Catalog.rarity(card) != Catalog.Rarity.GOLD or reached_top
	return false


func choose_box(shop: Shop, style: Dictionary) -> int:
	# Free packs first, best box down. Then the best box money can buy.
	for box in paid:
		if shop.tickets[box] > 0 or (shop.packs_left(box) < Shop.PACKS and shop.hits_left(box) == 0):
			return box
	if style["keep"] == "later" and Catalog.tier(shop.best_box) == TOP_TIER and shop.cents > 100000:
		# Climbed already, so go back for whatever is unfinished.
		for box in starters + paid:
			if not shop.sets_done.has(box):
				return box
	var fallback := -1
	for box in paid:
		if shop.cents < Catalog.price(box) * cushion:
			continue
		if not shop.sets_done.has(box):
			return box
		if fallback < 0:
			fallback = box
	if fallback >= 0:
		return fallback
	# Not enough to move up. Finish the best box already started, if there's money for it.
	if shop.best_box in paid and shop.cents >= shop.cost(shop.best_box) and shop.packs_left(shop.best_box) < Shop.PACKS:
		return shop.best_box
	for box in starters:
		if not shop.sets_done.has(box):
			return box
	return starters[0]


func choose_pack(shop: Shop, box: int, feel: float) -> int:
	var options := shop.present(box)
	if feel <= 0.0:
		return options[shop.rng.randi_range(0, options.size() - 1)]
	var best := options[0]
	var heaviest := -99.0
	for index in options:
		var felt := shop.weight(box, index) + shop.rng.randfn(0.0, 1.0 / feel - 1.0 + 0.001)
		if felt > heaviest:
			heaviest = felt
			best = index
	return best

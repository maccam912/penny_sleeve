extends SceneTree
## Plays thousands of games with the real rules to check the balance.
## godot --headless --script res://tools/simulate.gd -- [players] [packs] [cushion] [type]
## The cushion is how many packs' worth of money a player wants before moving up a box.
## Give a type from 0 to 4 to run just that one, so several can run side by side.

const STYLES := [
	{"name": "Sells everything", "keep": "none", "feel": 0.0},
	{"name": "Sells hits on the way up, collects later", "keep": "later", "feel": 0.0},
	{"name": "Keeps one of everything", "keep": "all", "feel": 0.0},
	{"name": "Keeps nearly everything, good feel for weight", "keep": "most", "feel": 0.6},
	{"name": "Keeps nearly everything, great feel for weight", "keep": "most", "feel": 1.0},
]


var cushion := 2


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var players := int(args[0]) if args.size() > 0 else 400
	var packs := int(args[1]) if args.size() > 1 else 600
	cushion = int(args[2]) if args.size() > 2 else cushion
	print("%d players of each type, %d packs, moving up with money for %d" % [players, packs, cushion])
	print("%-48s %6s %6s %6s %6s %6s %6s" % ["player", "$250@", "binder", "hits%", "bonus%", "dry", "last%"])
	var chosen := [STYLES[int(args[3])]] if args.size() > 3 else STYLES
	for style: Dictionary in chosen:
		var top := []
		var full := []
		var dry := []
		var hits := 0
		var bonus := 0
		var last := [0, 0]
		for n in players:
			var run := play(Shop.new(n * 7919 + 13), style, packs, last)
			top.append(run["top"])
			full.append(run["full"])
			dry.append(run["dry"])
			hits += run["hits"]
			bonus += run["bonus"]
		for list in [top, full, dry]:
			list.sort()
		@warning_ignore("integer_division")
		var mid := players / 2
		print("%-48s %6s %6s %6.1f %6.1f %6d %6.1f" % [style["name"], _show(top[mid]), _show(full[mid]),
			100.0 * hits / (players * packs), 100.0 * bonus / (players * packs), dry[mid],
			100.0 * last[0] / maxi(1, last[1])])
	quit()


func _show(value: int) -> String:
	return str(value) if value < 100000 else "never"


func play(shop: Shop, style: Dictionary, packs: int, last: Array) -> Dictionary:
	var run := {"top": 100000, "full": 100000, "dry": 0, "hits": 0, "bonus": 0}
	var dry := 0
	for n in packs:
		var box := choose_box(shop, style)
		if box == 4:
			run["top"] = mini(run["top"], n)
		var is_last := shop.cost(box) > 0 and shop.cents - shop.cost(box) < shop.cost(box)
		var index := choose_pack(shop, box, style["feel"])
		shop.lift(box, index)
		var is_hit := Shop.hit_slot(shop.boxes[box]["packs"][index]) >= 0
		if is_last:
			last[1] += 1
			last[0] += int(is_hit)
		assert(shop.open(box, index))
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
		if shop.sets_done.size() == Catalog.box_count():
			run["full"] = mini(run["full"], n)
	run["hits"] = shop.stats["hits"]
	run["bonus"] = shop.stats["bonus"]
	return run


func wants(shop: Shop, card: int, keep: String) -> bool:
	match keep:
		"none": return false
		"all": return true
		"later": return shop.best_box == 4 or Catalog.rarity(card) == Catalog.Rarity.RARE
		"most": return Catalog.rarity(card) != Catalog.Rarity.GOLD or shop.best_box == 4
	return false


func choose_box(shop: Shop, style: Dictionary) -> int:
	# Free packs first, best box down. Then the best box money can buy.
	for box in range(4, 0, -1):
		if shop.free_reason(box) in ["ticket", "found"]:
			return box
	if style["keep"] == "later" and shop.best_box == 4 and shop.cents > 100000:
		# Climbed already, so go back for whatever is unfinished.
		for box in 5:
			if not shop.sets_done.has(box) and shop.cents >= shop.cost(box):
				return box
	for box in range(4, 0, -1):
		if shop.cents >= shop.cost(box) * cushion:
			return box
	# Not enough to move up. Finish the best box already started, if there's money for it.
	if shop.best_box > 0 and shop.cents >= shop.cost(shop.best_box) and shop.packs_left(shop.best_box) < 10:
		return shop.best_box
	return 0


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

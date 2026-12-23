extends SceneTree
## Plays thousands of packs with no screen and checks every promise the rules make.

var failures := 0


func check(ok: bool, what: String) -> void:
	if not ok:
		failures += 1
		printerr("FAILED: ", what)


func _init() -> void:
	catalog()
	fresh_boxes()
	labels_and_free_packs()
	quiet_help()
	rows_sets_and_jar()
	selling()
	saving()
	print("Rules: ", "ok" if failures == 0 else "%d failures" % failures)
	quit(mini(failures, 1))


func catalog() -> void:
	check(Catalog.box_count() == 5, "five boxes")
	var names := {}
	for box in 5:
		var count := [0, 0, 0, 0, 0]
		for slot in Catalog.PER_SET:
			var card := box * Catalog.PER_SET + slot
			count[Catalog.rarity(card)] += 1
			names[Catalog.card_name(card)] = true
			for path: String in Art.card_files(card).values():
				check(ResourceLoader.exists(path), "art exists: " + path)
		check(count == [10, 8, 5, 2, 1], "10 common, 8 rare, 5 shiny, 2 full bleed, 1 gold")
		for row in 5:
			var has_shiny := false
			for column in 5:
				has_shiny = has_shiny or Catalog.rarity(box * 26 + row * 5 + column) == Catalog.Rarity.SHINY
			check(has_shiny, "every row needs a shiny")
	check(names.size() == 130, "130 different names")
	check([0, 1, 2, 3, 4].map(Catalog.price) == [0, 200, 1000, 5000, 25000], "prices")
	check(Catalog.value(4 * 26 + 25) == 1000000 and Catalog.value(4) == 120 and Catalog.value(26 + 2) == 50, "what cards sell for")
	check(Catalog.money(1000000) == "$10,000" and Catalog.money(1250) == "$12.50" and Catalog.money(5) == "$0.05", "money reads right")


func fresh_boxes() -> void:
	var golds := 0
	var packs := 0
	for n in 1200:
		var shop := Shop.new(n)
		for box in 5:
			check(shop.count_left(box, Catalog.Rarity.SHINY) == 2 and shop.count_left(box, Catalog.Rarity.FULL_BLEED) == 1, "2 shiny and 1 full bleed in every box")
			for pack: Dictionary in shop.boxes[box]["packs"]:
				var cards: Array = pack["cards"]
				packs += 1
				check(cards.size() == 5, "five cards")
				check(cards.all(func(c: int) -> bool: return Catalog.set_of(c) == box), "cards come from their own set")
				for i in 4:
					check(Catalog.rarity(cards[i]) <= Catalog.rarity(cards[i + 1]), "the best card is always last")
				golds += int(Catalog.rarity(cards[4]) == Catalog.Rarity.GOLD)
	var odds := float(packs) / golds
	check(odds > 135.0 and odds < 168.0, "gold in about 1 pack in 150, got 1 in %.0f" % odds)


func labels_and_free_packs() -> void:
	var shop := Shop.new(3)
	check(shop.label(1) == "2 shiny, 1 full bleed, 10 packs left", "the label")
	check(not "gold" in shop.label(1).to_lower(), "gold is never on the label")
	shop.cents = 10_000_000
	while shop.hits_left(1) > 0:
		shop.open(1, shop.present(1)[0])
		shop.hand.clear()
	if shop.packs_left(1) > 0:
		var before := shop.cents
		check(shop.free_reason(1) == "found" and shop.open(1, shop.present(1)[0]) and shop.cents == before, "the rest is free once every hit is found")
	shop = Shop.new(4)
	check(shop.free_reason(0) == "free" and shop.can_buy(0), "the first box is always free")
	check(not shop.open(1, 0) and shop.boxes[1]["packs"][0] != null, "no money, no pack")
	shop.cents = 200
	check(shop.open(1, 0) and shop.cents == 0, "a pack costs what it says")
	check(not shop.open(0, 0), "finish the cards in hand first")


func quiet_help() -> void:
	var last := [0, 0]
	var rich := [0, 0]
	for n in 6000:
		for spend_all: bool in [true, false]:
			var shop := Shop.new(n)
			shop.cents = 200 if spend_all else 5000
			# A box with six packs left and one shiny among them.
			while shop.packs_left(1) > 6:
				shop.boxes[1]["packs"][shop.present(1)[0]] = null
			if shop.count_left(1, Catalog.Rarity.SHINY) == 0:
				continue
			var label := shop.label(1)
			var golds := shop.count_left(1, Catalog.Rarity.GOLD)
			var pick := shop.present(1)[n % 6]
			shop.lift(1, pick)
			check(shop.label(1) == label and shop.count_left(1, Catalog.Rarity.GOLD) == golds, "the help never changes a label or moves a gold")
			var hit := int(Shop.hit_slot(shop.boxes[1]["packs"][pick]) >= 0)
			var tally: Array = last if spend_all else rich
			tally[0] += hit
			tally[1] += 1
	var poor_rate := float(last[0]) / float(last[1])
	var rich_rate := float(rich[0]) / float(rich[1])
	check(absf(poor_rate - (rich_rate + (1.0 - rich_rate) * 0.5)) < 0.03, "your last money hits more often: %.2f against %.2f" % [poor_rate, rich_rate])
	var shop := Shop.new(8)
	shop.cents = 200
	var before := JSON.stringify(shop.boxes[1])
	shop.lift(1, 0)
	var after := JSON.stringify(shop.boxes[1])
	for i in 10:
		shop.lift(1, i)
	check(JSON.stringify(shop.boxes[1]) == after, "lifting pack after pack only helps once")
	check(before.length() > 0, "box is readable")


func rows_sets_and_jar() -> void:
	var shop := Shop.new(5)
	var last := {}
	for column in 5:
		last = shop.keep(26 + column)
	check(last["row"] == 0 and last["ticket"] == 1 and shop.tickets[1] == 1, "a row of five earns a pack from its own box")
	check(shop.free_reason(1) == "ticket" and shop.cost(1) == 0, "the ticket makes the next pack free")
	shop.open(1, 0)
	check(shop.tickets[1] == 0 and shop.cost(1) == 200, "and is used up")
	shop.hand.clear()
	for column in 5:
		last = shop.keep(column)
	check(last["ticket"] == 1, "a row from the free box pays a pack that costs something")
	for slot in range(5, 25):
		last = shop.keep(26 + slot)
	check(last["gold"] == 26 + 25 and shop.owned(26 + 25), "a finished set earns its gold card")
	shop = Shop.new(6)
	shop.keep(25)
	var before := shop.cents
	for slot in 25:
		last = shop.keep(slot)
	check(last["bonus"] == 4000 and shop.cents == before + 4000, "if you already pulled it, you get its price instead")
	shop = Shop.new(7)
	shop.best_box = 2
	shop.put_common(0)
	check(shop.owned(0) and shop.jar == 0, "a new common goes in the binder")
	for i in 40:
		last = shop.put_common(0)
	check(last["ticket"] == 2 and shop.tickets[2] == 1 and shop.jar == 0, "40 extras buy a pack from the best box opened")


func selling() -> void:
	var shop := Shop.new(9)
	shop.hand.assign([26 + 4])
	check(shop.sell(26 + 4) == 240 and shop.cents == 240 and shop.can_take_back(), "selling pays the listed price")
	check(shop.take_back() == 30 and shop.cents == 0 and shop.hand == [30] and not shop.can_take_back(), "the last sale can be undone")
	shop.sell(30)
	shop.open(0, 0)
	check(not shop.can_take_back(), "but not once another pack is open")
	shop.hand.clear()
	check(shop.keep(30).size() > 0 and shop.keep(30).is_empty(), "one of each in the binder")


func saving() -> void:
	var shop := Shop.new(11)
	shop.cents = 123456
	for i in 6:
		shop.open(2, shop.present(2)[0])
		while shop.hand.size() > 1:
			shop.put_common(shop.hand[0])
		if i < 5:
			shop.sell(shop.hand[0])
	var text := JSON.stringify(shop.to_dict())
	var again := Shop.from_dict(JSON.parse_string(text))
	check(again != null and JSON.stringify(again.to_dict()) == text, "a save comes back exactly")
	check(again.hand == shop.hand and again.rng.state == shop.rng.state, "with the cards still in hand and the same luck")
	check(Shop.from_dict({}) == null and Shop.from_dict({"version": 1}) == null, "a broken save is refused")
	Disk.path = "user://rules_test.json"
	Disk.write({"n": 1})
	Disk.write({"n": 2})
	var good := func(d: Dictionary) -> bool: return d.has("n")
	check(Disk.read(good)["n"] == 2, "the newest save is read")
	var file := FileAccess.open(Disk.path, FileAccess.WRITE)
	file.store_string("{\"n\": ")
	file.close()
	check(Disk.read(good)["n"] == 1, "a damaged save falls back to the one before")
	for path in [Disk.path, Disk.path + ".old"]:
		DirAccess.remove_absolute(path)

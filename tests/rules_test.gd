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
	discoveries()
	labels_and_free_packs()
	quiet_help()
	rows_sets_and_jar()
	selling()
	review_pack()
	saving()
	original_save()
	print("Rules: ", "ok" if failures == 0 else "%d failures" % failures)
	quit(mini(failures, 1))


func catalog() -> void:
	check(Catalog.box_count() == 15, "three shelves of five boxes")
	for variant in Art.PRINTS:
		check(ResourceLoader.exists("res://assets/art/edition_%s.webp" % variant), "edition mark exists: " + variant)
	var names := {}
	for box in Catalog.box_count():
		check(Catalog.price(box) == [0, 200, 1000, 5000, 25000][Catalog.tier(box)], "each shelf offers all prices")
		var count := [0, 0, 0, 0, 0]
		for slot in Catalog.PER_SET:
			var card := box * Catalog.PER_SET + slot
			count[Catalog.rarity(card)] += 1
			names[Catalog.card_name(card)] = true
			check_art(card)
			check_art(Catalog.extra(card, Catalog.Rarity.MISPRINT))
			check_art(Catalog.extra(card, Catalog.Rarity.PRISM))
		if box >= Catalog.GROUP_SIZE:
			var gold := Catalog.gold_of(box)
			var alternate := Catalog.extra(gold, Catalog.Rarity.ALT_ART)
			check_art(alternate)
			check(Art.card_files(alternate)["backdrop"] != Art.card_files(gold)["backdrop"], "alternate art has its own illustration")
		check(count == [10, 8, 5, 2, 1], "10 common, 8 rare, 5 shiny, 2 full bleed, 1 gold")
		for row in 5:
			var has_shiny := false
			for column in 5:
				has_shiny = has_shiny or Catalog.rarity(box * 26 + row * 5 + column) == Catalog.Rarity.SHINY
			check(has_shiny, "every row needs a shiny")
	check(names.size() == Catalog.box_count() * Catalog.PER_SET, "each base card has its own name")
	check(Catalog.value(4 * 26 + 25) == 1000000 and Catalog.value(4) == 120 and Catalog.value(26 + 2) == 50, "what cards sell for")
	check(Catalog.money(1000000) == "$10,000" and Catalog.money(1250) == "$12.50" and Catalog.money(5) == "$0.05", "money reads right")


func check_art(card: int) -> void:
	check(Catalog.valid(card), "valid card ID")
	for path: String in Art.card_files(card).values():
		check(ResourceLoader.exists(path), "art exists: " + path)


func fresh_boxes() -> void:
	var golds := 0
	var upgraded := 0
	var extras := [0, 0, 0, 0, 0, 0, 0, 0]
	var by_box := {}
	var free_tail := 0
	var ticketed := 0
	var packs := 0
	var shines := [0, 0, 0, 0]
	for n in 400:
		var shop := Shop.new(n)
		shop.cents = 10_000_000
		for box in Catalog.box_count():
			var shiny := shop.count_left(box, Catalog.Rarity.SHINY)
			if box < Catalog.GROUP_SIZE:
				check(shiny == 2, "classic boxes still have two Shinies")
			else:
				shines[shiny] += 1
				check(shop.label(box).begins_with("%d shiny, 1 full bleed" % shiny), "the printed hits match the actual box")
			check(shop.count_left(box, Catalog.Rarity.FULL_BLEED) == 1, "every box has one Full Bleed")
			if Catalog.price(box) > 0:
				shop.tickets[box] = 1
			for index in Shop.PACKS:
				var pack: Dictionary = shop.boxes[box]["packs"][index]
				var hit := Shop.hit_slot(pack)
				var reason := shop.free_reason(box)
				check(shop.open(box, index), "every pack can be opened once")
				var cards := shop.hand
				packs += 1
				check(cards.size() == 5 or cards.size() == 6, "five cards and a possible extra")
				check(cards.all(func(c: int) -> bool: return Catalog.set_of(c) == box), "cards come from their own set")
				for i in range(1, cards.size()):
					check(Catalog.rarity(cards[i - 1]) <= Catalog.rarity(cards[i]), "cards reveal in rarity order")
					check(cards.find(cards[i]) == i, "no identical cards in a pack")
				if hit >= 0:
					check(pack["cards"][hit] in cards, "a surprise never displaces a promised hit")
				golds += int(Catalog.rarity(cards[4]) == Catalog.Rarity.GOLD)
				var usual := 3 if cards[4] == Catalog.gold_of(box) else 4
				upgraded += int(Catalog.rarity(cards[usual - 1]) == Catalog.Rarity.RARE)
				if cards.size() == 6:
					var extra := cards.back() as int
					check(Catalog.is_extra(extra) and Catalog.valid(extra), "a sixth card is always an unlisted print")
					extras[Catalog.rarity(extra)] += 1
					by_box[box] = true
					free_tail += int(reason == "found" and index == Shop.PACKS - 1)
					ticketed += int(reason == "ticket")
				shop.hand.clear()
	var odds := float(packs) / golds
	check(shines[1] > 800 and shines[2] > 1750 and shines[3] > 800, "weather boxes vary around two Shinies")
	check(odds > 135.0 and odds < 168.0, "gold in about 1 pack in 150, got 1 in %.0f" % odds)
	check(upgraded > 4200 and upgraded < 5800, "occasional extra rare among the five")
	check(extras[Catalog.Rarity.MISPRINT] in range(1350, 1800), "about 1 in 38 has a misprint")
	check(extras[Catalog.Rarity.PRISM] in range(350, 550), "about 1 in 140 has a Prism")
	check(extras[Catalog.Rarity.ALT_ART] in range(25, 80), "about 1 in 800 fantasy packs has alternate art")
	check(by_box.size() == Catalog.box_count() and free_tail > 0 and ticketed > 0, "every box, even its free last pack and tickets, can surprise")
	print("  ", packs, " packs, ", golds, " Golds, ", extras.slice(Catalog.Rarity.MISPRINT), " unlisted printings by kind.")


func discoveries() -> void:
	var shop := Shop.new(35)
	var box := 10
	shop.hand_box = box
	var base := box * Catalog.PER_SET
	for i in range(1, 25):
		shop.keep(base + i)
	var before := shop.tickets.duplicate()
	for kind in [Catalog.Rarity.MISPRINT, Catalog.Rarity.PRISM, Catalog.Rarity.ALT_ART]:
		var original := Catalog.gold_of(box) if kind == Catalog.Rarity.ALT_ART else base
		var card := Catalog.extra(original, kind)
		check(Catalog.rarity(card) == kind and Catalog.base_card(card) == original, "a printing has its own ID")
		check(Catalog.card_name(card) == Catalog.card_name(original) and Catalog.value(card) > Catalog.value(original), "a printing commands a premium")
		shop.hand.assign([card])
		var cash := shop.sell(card)
		var restored := Shop.from_dict(JSON.parse_string(JSON.stringify(shop.to_dict())))
		check(restored.take_back() == card and restored.cents == 0 and cash > 0, "undo restores the very same printing after saving")
		shop = restored
		shop.keep(card)
		check(shop.owned(card) and not shop.can_keep(card) and shop.can_keep(original), "printing and original collect separately")
	check(shop.set_count(box) == 24 and shop.tickets == before and shop.sets_done.is_empty(), "no secret slots count for progress")
	var result := shop.keep(base)
	check(result["gold"] == Catalog.gold_of(box) and result["ticket"] == 11, "base card alone finishes the set and earns the Gold")
	var changed := Shop.new(79)
	changed.cents = 100_000
	for which in [4, 5, 13, 9, 10]:
		changed.open(which, 0)
		changed.hand.clear()
	check(changed.best_box == 9, "highest price wins across shelves and ties follow recent play")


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
	var luck := shop.rng.state
	for index in Shop.PACKS:
		shop.lift(5, index)
	check(not shop.open(1, 0) and shop.boxes[1]["packs"][0] != null, "no money, no pack")
	check(shop.rng.state == luck, "lifting free packs and declining a purchase cannot reroll the next surprise")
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
	shop = Shop.new(8)
	shop.open(10, 0)
	var common := shop.hand[0]
	shop.put_common(common)
	shop.jar = Shop.JAR_SIZE - 1
	last = shop.put_common(common)
	check(last["ticket"] == 11 and shop.tickets[11] == 1, "the jar always earns a paid pack even when only free packs were opened")


func selling() -> void:
	var shop := Shop.new(9)
	shop.hand.assign([26 + 4])
	check(shop.sell(26 + 4) == 240 and shop.cents == 240 and shop.can_take_back(), "selling pays the listed price")
	check(shop.take_back() == 30 and shop.cents == 0 and shop.hand == [30] and not shop.can_take_back(), "the last sale can be undone")
	shop.sell(30)
	check(not shop.can_take_back(), "confirming the same sale ends review")
	shop.hand.assign([2, 4])
	shop.sell(4)
	shop.sell(2)
	shop.open(0, 0)
	shop.hand.clear()
	check(not shop.can_take_back(), "opening a new pack closes the previous pack's sale history")
	check(shop.keep(30).size() > 0 and shop.keep(30).is_empty(), "one of each in the binder")


func review_pack() -> void:
	var shop := Shop.new(88)
	var bonus := Catalog.extra(0, Catalog.Rarity.MISPRINT)
	shop.keep(25)
	shop.hand.assign([4, 25, bonus])
	shop.sell(bonus)
	shop.sell(25)
	shop.sell(4)
	shop = Shop.from_dict(JSON.parse_string(JSON.stringify(shop.to_dict())))
	check(shop.take_back() == 4 and shop.take_back() == -1, "review most recent sale once and finish it before the next")
	shop.keep(4)
	check(shop.take_back() == 25 and not shop.can_keep(25), "the second sale was a duplicate")
	shop = Shop.from_dict(JSON.parse_string(JSON.stringify(shop.to_dict())))
	shop.sell(25)
	check(shop.take_back() == bonus, "re-selling a duplicate after a restart still lets you recover the extra")
	shop.keep(bonus)
	check(shop.take_back() == -1 and shop.owned(bonus) and shop.owned(4), "review ends after the oldest sale")
	check(shop.cents == Catalog.value(25) and shop.stats["sold"] == 1 and shop.stats["earned"] == shop.cents, "only the confirmed sale remains")


func saving() -> void:
	var shop := Shop.new(11)
	shop.cents = 123456
	shop.duel = {"wins": 2}
	for i in 6:
		shop.open(2, shop.present(2)[0])
		while shop.hand.size() > 1:
			if Catalog.rarity(shop.hand[0]) == Catalog.Rarity.COMMON:
				shop.put_common(shop.hand[0])
			else:
				shop.sell(shop.hand[0])
		if i < 5:
			shop.sell(shop.hand[0])
	var text := JSON.stringify(shop.to_dict())
	var again := Shop.from_dict(JSON.parse_string(text))
	check(again != null and JSON.stringify(again.to_dict()) == text, "a save comes back exactly")
	check(again.hand == shop.hand and again.rng.state == shop.rng.state, "with the cards still in hand and the same luck")
	check(again.rng.randi() == shop.rng.randi(), "reloading cannot change the next roll")
	shop.hand.assign([52, 53, 57, 58, 56, Catalog.extra(52, Catalog.Rarity.PRISM)])
	again = Shop.from_dict(JSON.parse_string(JSON.stringify(shop.to_dict())))
	check(again.hand == shop.hand and again.duel["wins"] == 2, "unlisted card in progress and duel wins survive reload")
	var corrupt := shop.to_dict().duplicate(true)
	corrupt["hand"][0] = Catalog.extra(0, Catalog.Rarity.ALT_ART)
	check(Shop.from_dict(corrupt) == null, "a nonexistent printing cannot enter a save")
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


func original_save() -> void:
	var original := Shop.new(42)
	original.cents = 12345
	original.jar = 28
	for slot in 25:
		original.keep(slot)
	original.open(2, 3)
	original.hand.assign([52, 53, 56])
	var old := original.to_dict()
	old["version"] = 1
	old["boxes"] = old["boxes"].slice(0, 5)
	old["tickets"] = old["tickets"].slice(0, 5)
	old.erase("duel")
	old.erase("reviewing")
	old.erase("earlier_sales")
	var migrated := Shop.from_dict(JSON.parse_string(JSON.stringify(old)))
	check(migrated != null, "the original five-set save still loads")
	if migrated == null:
		return
	check(migrated.hand == original.hand and migrated.hand_box == 2 and migrated.packs_left(2) == 9, "an open vintage pack resumes")
	check(migrated.cents == original.cents and migrated.jar == 28 and migrated.tickets[1] == 5, "currency and rewards survive")
	check(migrated.sets_done.has(0) and migrated.owned(25) and migrated.rng.state == original.rng.state, "Gold, binder and RNG survive")
	check(migrated.boxes.size() == Catalog.box_count() and migrated.packs_left(14) == 10, "new shelves are stocked")
	original.hand.assign([56])
	original.sell(56)
	old["hand"] = []
	old["cents"] = original.cents
	old["stats"] = original.stats
	old["last_sale"] = original.last_sale
	check(Shop.from_dict(old).take_back() == 56, "the old single sale can still be undone")
	old["boxes"].pop_back()
	check(Shop.from_dict(old) == null, "a truncated save is not a vintage save")

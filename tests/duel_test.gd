extends "res://tests/thumb.gd"
## Exhaust every play from sampled binders, then play a real duel with a thumb.
## For screenshots run Godot --resolution 720x1560 --script res://tests/duel_test.gd -- shots


func _init() -> void:
	save_name = "user://duel_test.json"
	run.call_deferred()


func run() -> void:
	rules()
	balance()
	await table()
	await finish("Weather Duel")


## Leave the board as found so the UI test must actually play its cards.
func solutions(duel: Duel) -> Array:
	var found := []
	var original := duel.line.duplicate()
	for a in duel.hand.size():
		for b in duel.hand.size():
			for c in duel.hand.size():
				if a == b or b == c or a == c:
					continue
				duel.line.assign([a, b, c])
				if duel.held() == 3:
					found.append([a, b, c])
	duel.line = original
	return found


func rules() -> void:
	var shop := Shop.new(472)
	var loan := Duel.new(shop, 1)
	check(loan.loan and loan.practice and solutions(loan).size() > 0, "practice before collecting")
	loan.line.assign(solutions(loan)[0])
	check(not loan.claim(shop) and shop.duel.is_empty(), "practice never pays or uses a prize")
	shop.stats["ripped"] = 6
	shop.best_box = 4
	for card in [0, 5, 10]:
		shop.keep(card)
	var puzzle := Duel.new(shop, 1)
	check(puzzle.prize == 9 and Duel.tries(shop) == 2, "bank two duels and play on this shelf at the best tier")
	check(not puzzle.claim(shop) and solutions(puzzle).size() > 0, "a tiny hand has a solution")
	puzzle.hand.assign([0, 5, 10])
	puzzle.forecast.assign([0, 1, 2])
	puzzle.place(1, 1)
	check(puzzle.score(0) == 0 and puzzle.score(1) == 6, "matching Rain 3 gains three")
	puzzle.place(0, 0)
	puzzle.place(2, 2)
	check(puzzle.score(0) == 5 and puzzle.score(1) == 8 and puzzle.score(2) == 9, "both neighbors boost the center")
	puzzle.place(2, 0)
	check(puzzle.line == [2, 1, 0] and puzzle.score(1) == 6, "swapping recalculates the whole line")
	puzzle.place(1, -1)
	check(puzzle.line == [2, -1, 0] and puzzle.score(2) == 1, "recalling removes the boost")
	var special := Catalog.extra(5, Catalog.Rarity.PRISM)
	check(Duel.power(special) == 3 and Duel.weather(special) == 1, "special prints share their card's powers")
	for card in range(130, 135):
		shop.keep(card)
	var weather := Duel.new(shop, 1)
	check(weather.hand.all(func(card: int) -> bool: return Catalog.set_of(card) == 5), "a full hand from this shelf takes priority")


func balance() -> void:
	var shop := Shop.new(29)
	shop.stats["ripped"] = 1500
	var luck := shop.rng.state
	var wins := 0
	var tricky := 0
	for n in 500:
		shop.binder.clear()
		for i in 10 + n % 53:
			shop.binder[(n * 13 + i * 7) % (Catalog.box_count() * Catalog.PER_SET)] = true
		var duel := Duel.new(shop, n % 3)
		var answers := solutions(duel)
		check(not answers.is_empty(), "a solution exists for deal %d" % n)
		if answers.is_empty():
			continue
		wins += answers.size()
		var support := true
		for play: Array in answers:
			duel.line.assign(play)
			var needed := false
			for lane in 3:
				if Duel.power(duel.hand[play[lane]]) + 3 * int(duel.matches(lane)) < duel.target[lane]:
					needed = true
			support = support and needed
		tricky += int(support)
		check(duel.claim(shop) and not duel.claim(shop), "each solved board pays exactly once")
	check(shop.rng.state == luck and Duel.tries(shop) == 0, "duels are independent of pack luck")
	check(tricky > 120 and wins < 9000, "positioning matters")
	print("  %d of 500 deals required neighbor support, %.1f%% of all plays won." % [tricky, 100.0 * wins / 30000])


func table() -> void:
	await fresh(47)
	var ui := game.duel
	tap(game.shelf.duel_rect().get_center())
	check(ui.open and ui.duel.practice, "practice opens from the shelf")
	await photo("practice")
	game.go_back()
	check(not ui.open, "Android back leaves a duel")
	var box := game.shelf.group * Catalog.GROUP_SIZE
	for pack in 3:
		game.shop.open(box, pack)
		for card: int in game.shop.hand.duplicate():
			if Catalog.rarity(card) == Catalog.Rarity.COMMON:
				game.shop.put_common(card)
			elif game.shop.owned(card):
				game.shop.sell(card)
			else:
				game.shop.keep(card)
	game.shelf.refresh(game.shop)
	tap(game.shelf.duel_rect().get_center())
	var deal := ui.duel
	check(not deal.practice and deal.prize == box + 1, "three packs earn a prize duel")
	check(deal.hand.all(game.shop.owned), "the hand comes from the binder")
	var before := game.shop.tickets[deal.prize]
	var binder := game.shop.binder.duplicate()
	var start := ui._home(0).get_center()
	game.pointer_down(start)
	game.pointer_move(ui.lane_rect(0).get_center())
	game.pointer_cancel()
	check(deal.line == [-1, -1, -1], "a canceled touch places nothing")
	tap(ui.close_rect().get_center())
	tap(game.shelf.duel_rect().get_center())
	check(deal.hand == ui.duel.hand and deal.forecast == ui.duel.forecast and deal.target == ui.duel.target, "reopening preserves the deal")
	deal = ui.duel
	await photo("start")
	var answer: Array = solutions(deal)[0]
	for lane in 3:
		var from := ui._home(answer[lane]).get_center()
		var to := ui.lane_rect(lane).get_center()
		if lane == 0:
			await drag([from, to], 0.15)
		else:
			tap(from)
			tap(to)
	check(deal.held() == 3, "dragging and tapping both play cards")
	await photo("won")
	tap(ui.action_rect().get_center())
	check(not ui.open and game.shop.binder == binder, "collecting leaves the binder intact")
	await reopen()
	check(Duel.tries(game.shop) == 0 and game.shop.tickets[deal.prize] == before + 1, "the win and prize survive a restart")


func photo(label: String) -> void:
	if "shots" in OS.get_cmdline_user_args():
		await wait(0.7)
		await RenderingServer.frame_post_draw
		DirAccess.make_dir_recursive_absolute("res://build/shots")
		root.get_texture().get_image().save_png("res://build/shots/duel_%s.png" % label)

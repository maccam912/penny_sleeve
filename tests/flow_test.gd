extends "res://tests/thumb.gd"
## Plays the real screen from the shelf to the binder with a pretend thumb.


func _init() -> void:
	save_name = "user://flow_test.json"
	run.call_deferred()


func run() -> void:
	await dud_is_quick()
	await tearing()
	await money_matters()
	await two_good_cards()
	await bonus_print()
	await finish("Flow")


func dud_is_quick() -> void:
	await fresh(21)
	await open_box(0)
	check(game.mode == Game.Mode.TRAY and game.tray.packs.size() == 10, "a tap opens the box")
	var pack := open_with(Catalog.Rarity.RARE)
	var start := Time.get_ticks_msec()
	await buy(pack)
	check(game.mode == Game.Mode.RIP and game.shop.hand.size() == 5, "dropping a pack on the table opens it")
	await rip()
	check(game.stage.step == RipStage.Step.SLIDE, "one pull across the top opens the wrapper")
	await slide()
	check(game.stage.step == RipStage.Step.STACK, "one pull brings the cards out")
	for i in 4:
		await flick()
	check(game.stage.step == RipStage.Step.HOLD and game.shop.hand.size() == 1, "four flicks leave the best card")
	await wait(0.1)
	await drag([middle(), middle() + Vector2(-190, 0)], 0.12)
	check(game.mode == Game.Mode.TRAY and game.shop.hand.is_empty(), "sold, and straight back to the box")
	var took := (Time.get_ticks_msec() - start) / 1000.0
	check(took < 5.0, "a dud is over in under five seconds, took %.1f" % took)
	print("  A dud took %.1f seconds." % took)
	await wait(0.6)
	check(game.shop.cents == 25 and game.hud.cents == 25, "the money arrives")
	tap(game.hud.undo_rect().get_center())
	check(game.shop.cents == 0 and game.mode == Game.Mode.RIP, "a sale can be taken back")
	await wait(0.4)
	await drag([middle(), middle() + Vector2(190, 0)], 0.12)
	await wait(0.7)
	check(game.shop.binder.size() == 5 or game.shop.binder.size() + game.shop.jar == 5, "and the card kept instead")


func tearing() -> void:
	var pack := PackView.new(1)
	for x in [0.4, 0.5, 0.6]:
		pack.tear_to(Vector2(x, 0.1))
	check(absf(pack.torn_amount() - 0.2) < 0.02 and not pack.opened, "a tear is only as long as the thumb went")
	pack.stop_tearing()
	pack.tear_to(Vector2(0.9, 0.7))
	pack.tear_to(Vector2(0.95, 0.7))
	check(pack.torn_amount() < 0.25, "touching the lower half doesn't tear")
	pack.stop_tearing()
	pack.tear_to(Vector2(0.6, 0.12))
	pack.tear_to(Vector2(1.02, 0.25))
	pack.stop_tearing()
	pack.tear_to(Vector2(0.4, 0.1))
	pack.tear_to(Vector2(-0.02, 0.05))
	check(pack.opened, "it can be finished in pieces, both ways")
	check(pack._line[40] > pack._line[0] + 0.05, "and stays as crooked as it was torn")
	pack.free()
	await fresh(22)
	await open_box(0)
	await buy(2)
	await rip(true)
	check(game.stage.step == RipStage.Step.SLIDE, "right to left works too")


func money_matters() -> void:
	await fresh(23, 150)
	await open_box(1)
	await buy(0)
	await wait(0.4)
	check(game.mode == Game.Mode.TRAY and game.shop.cents == 150 and game.tray.packs[0] != null, "a pack you can't afford goes back")
	await drag([pack_spot(3), pack_spot(3) + Vector2(40, 60), pack_spot(3)], 0.2)
	check(game.shop.cents == 150 and game.shop.hand.is_empty(), "feeling a pack's weight is free")
	game.shop.cents = 450
	await buy(3)
	check(game.shop.cents == 250 and game.mode == Game.Mode.RIP, "buying takes the price")
	game.go_back()
	check(game.mode == Game.Mode.RIP, "you can't walk away from an open pack")
	var hand := game.shop.hand.duplicate()
	await reopen()
	check(game.shop.hand == hand and game.mode == Game.Mode.RIP and game.stage.step == RipStage.Step.STACK, "closing the game mid-pack loses nothing")
	for i in 4:
		await flick()
	await wait(0.4)
	tap(game.hud.keep_rect().get_center())
	await wait(0.8)
	check(game.mode == Game.Mode.TRAY and game.shop.owned(hand[-1]), "the keep button works without a drag")
	game.go_back()
	await wait(0.5)
	check(game.mode == Game.Mode.SHELF, "back to the shelf")


func two_good_cards() -> void:
	await fresh(24, 100000)
	game.shop.boxes[2]["packs"][0]["cards"].assign([52, 53, 57, 52 + 4, 52 + 25])
	await open_box(2)
	await buy(0)
	await rip()
	await slide()
	for i in 4:
		await flick()
	check(game.stage.busy > 0.0, "gold stops everything")
	await wait(0.9)
	check(game.stage.ids == [77] and game.stage.aside.size() == 1, "the other good card waits at the side")
	await drag([middle(), middle() + Vector2(200, 0)], 0.12)
	await wait(0.4)
	check(game.stage.step == RipStage.Step.HOLD and game.stage.ids == [56], "and gets its turn")
	await drag([middle(), middle() + Vector2(200, 0)], 0.12)
	await wait(0.8)
	check(game.shop.owned(77) and game.shop.owned(56) and game.mode == Game.Mode.TRAY, "both end up in the binder")
	# The last pack in a box, then a new box.
	for i in range(1, 9):
		game.shop.boxes[2]["packs"][i] = null
	game.tray.fill(game.shop)
	await buy(9)
	await rip()
	await slide()
	for i in 4:
		await flick()
	await wait(0.7)
	for i in 2:
		if game.mode == Game.Mode.RIP:
			await drag([middle(), middle() + Vector2(-200, 0)], 0.12)
			await wait(0.5)
	check(game.shop.packs_left(2) == 10 and game.mode == Game.Mode.TRAY, "an empty box is replaced with a fresh one")


func bonus_print() -> void:
	# This seed produces an alternate print on the very first free pack.
	await fresh(292)
	await open_box(5)
	var base: Array = game.shop.boxes[5]["packs"][0]["cards"].duplicate()
	await buy(0)
	var extra := Catalog.extra(Catalog.gold_of(5), Catalog.Rarity.ALT_ART)
	check(game.shop.hand == base + [extra], "the surprise comes in addition to the usual five")
	await rip()
	check(game.stage.step == RipStage.Step.SLIDE, "the six-card wrapper opens")
	await slide()
	for i in 5:
		await flick()
	await wait(1.2)
	check(game.stage.ids == [extra] and game.stage.aside.size() == 1, "the unlisted card gets the last reveal")
	tap(game.hud.sell_rect().get_center())
	await wait(0.6)
	check(game.stage.ids == [base[-1]], "the usual hit still gets its own decision")
	tap(game.hud.sell_rect().get_center())
	await wait(0.7)
	check(game.shop.cents == Catalog.value(extra) + Catalog.value(base[-1]), "both sales pay their own price")
	tap(game.hud.undo_rect().get_center())
	await wait(0.4)
	check(game.shop.hand == [base[-1]], "the latest sale comes back first")
	tap(game.hud.keep_rect().get_center())
	await wait(0.7)
	check(game.shop.cents == Catalog.value(extra) and game.shop.can_take_back(), "the earlier special sale is still reversible")
	tap(game.hud.undo_rect().get_center())
	await reopen()
	check(game.shop.hand == [extra] and game.shop.cents == 0, "an undone special survives restart")
	tap(game.hud.keep_rect().get_center())
	await wait(0.7)
	check(game.shop.owned(extra) and game.shop.set_count(5) == 5, "the special stays outside the numbered set")
	await reopen()
	tap(game.table.binder_rect().get_center())
	await wait(0.3)
	tap(game.binder.prints_rect().get_center())
	await wait(0.3)
	check(game.binder.gallery_open() and game.binder._print_views[0].card == extra, "the gallery restores the real pull")

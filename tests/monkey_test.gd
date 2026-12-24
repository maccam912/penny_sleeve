extends "res://tests/thumb.gd"
## Pokes the game at random and checks it never gets stuck or loses track of anything.


func _init() -> void:
	save_name = "user://monkey_test.json"
	run.call_deferred()


func run() -> void:
	var luck := RandomNumberGenerator.new()
	luck.seed = 77
	await fresh(77, 5_000_00)
	Engine.time_scale = 2.0
	var ripped := 0
	var end := Time.get_ticks_msec() + 38000
	while Time.get_ticks_msec() < end:
		var size := game._screen
		var from := Vector2(luck.randf(), luck.randf()) * size
		var to := (from + Vector2(luck.randfn(0, 260), luck.randfn(0, 260))).clamp(Vector2.ZERO, size)
		if luck.randf() < 0.6:
			# Usually do something sensible, so it gets somewhere.
			if game.duel.open or game.binder.open:
				game.go_back()
			match game.mode:
				Game.Mode.SHELF:
					# A long horizontal drag changes shelves. Tap to choose a box.
					var tier := luck.randi_range(0, Catalog.GROUP_SIZE - 1)
					from = game.shelf.home(game.shelf.panels[tier].box).get_center()
					to = from
				Game.Mode.TRAY:
					from = pack_spot(luck.randi_range(0, 9))
					to = Vector2(size.x * 0.5, size.y * luck.randf_range(0.5, 0.8))
				Game.Mode.RIP:
					var home := game.stage.pack_home()
					match game.stage.step:
						RipStage.Step.SEALED:
							from = home + Vector2(-260, -250)
							to = home + Vector2(260, -240)
						RipStage.Step.SLIDE:
							from = home
							to = home - Vector2(0, 300)
						_:
							from = middle()
							to = middle() + Vector2(luck.randf_range(-330, 330), 20)
		if game.sheet.open:
			game.sheet.close()   # never press Start over
		if luck.randf() < 0.05:
			game.go_back() if game.mode != Game.Mode.SHELF else null
		game.pointer_down(from)
		await follow([from, to], luck.randf_range(0.03, 0.16))
		if luck.randf() < 0.06:
			game.pointer_cancel()
		else:
			game.pointer_up(to)
		if luck.randf() < 0.3:
			await wait(luck.randf_range(0.0, 0.5))
		sane()
		ripped = game.shop.stats["ripped"]
	# Whatever state it was left in, it can always be finished.
	Engine.time_scale = 1.0
	game.pointer_cancel()
	game.binder.open = false
	game.sheet.open = false
	for i in 40:
		if game.mode != Game.Mode.RIP:
			break
		match game.stage.step:
			RipStage.Step.SEALED:
				await rip()
			RipStage.Step.SLIDE:
				await slide()
			_:
				await drag([middle(), middle() + Vector2(-220, 0)], 0.1)
				if game.stage.gift or not game.hud.can_sell:
					await drag([middle(), middle() + Vector2(220, 0)], 0.1)
		await wait(0.25)
	check(game.mode != Game.Mode.RIP, "a pack can always be finished")
	check(ripped >= 8, "the monkey got through some packs, only %d" % ripped)
	print("  The monkey ripped %d packs." % ripped)
	await finish("Monkey")


func sane() -> void:
	var stage := game.stage
	var held := stage.step != RipStage.Step.IDLE
	check(held == (game.mode == Game.Mode.RIP), "a pack is open exactly when the table says so")
	check(game.shop.cents >= 0, "money never goes below zero")
	if stage.step == RipStage.Step.STACK or stage.step == RipStage.Step.HOLD:
		check(stage.gift or stage.ids.size() + stage.aside.size() == game.shop.hand.size(), "every card in hand is on the table")
	if game.mode == Game.Mode.TRAY and game._lifted < 0:
		for i in 10:
			check((game.tray.packs[i] == null) == (game.shop.boxes[game.box]["packs"][i] == null), "the tray shows what the box holds")
	if failures > 5:
		quit(1)

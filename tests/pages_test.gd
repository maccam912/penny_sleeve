extends "res://tests/thumb.gd"
## A thumb can reach every shelf and every set. Special prints never leave empty pockets.


func _init() -> void:
	save_name = "user://pages_test.json"
	run.call_deferred()


func run() -> void:
	await fresh(88)
	check(game.shelf.group == 1 and game.box == 5, "start on the first fantasy shelf")
	for group in ShelfView.GROUPS.size():
		tap(game.shelf.group_rect(group).get_center())
		await wait(0.32)
		check(game.shelf.group == group, "select the shelf by its tab")
		for panel in game.shelf.panels:
			var at := game.shelf.home(panel.box).get_center()
			check(game.shelf.box_at(at) == panel.box and panel.visible, "touch matches the displayed box")
		check(game.shop.can_buy(game.shelf.panels[0].box), "every shelf has a free starter")
	await drag([middle(), middle() + Vector2(220, 0)], 0.15)
	check(game.shelf.group == 1 and game.mode == Game.Mode.SHELF, "swiping shelves never opens a box")
	await open_box(14)
	check(game.mode == Game.Mode.TRAY and game.box == 14, "the last box is accessible")
	game.go_back()
	await wait(0.45)
	await reopen()
	check(game.shelf.group == 2 and game.box == 14, "the last shelf and set survive restart")
	tap(game.table.binder_rect().get_center())
	await wait(0.3)
	var binder := game.binder
	check(binder.open and binder.page == 14, "binder opens to the current set")
	tap(binder.prints_rect().get_center())
	check(not binder.gallery_open(), "no hidden checklist to discover before the first find")
	for group in ShelfView.GROUPS.size():
		tap(binder.group_rect(group).get_center())
		for tier in Catalog.GROUP_SIZE:
			tap(binder._tab(tier).get_center())
			check(binder.page == group * Catalog.GROUP_SIZE + tier, "binder tab selects the right set")
			await process_frame
	tap(binder.group_rect(0).get_center())
	await drag([middle(), middle() - Vector2(240, 0)], 0.12)
	check(binder.page == 5, "turning a page crosses shelves")
	game.go_back()
	for i in 5:
		game.shop.keep(Catalog.extra(i, Catalog.Rarity.MISPRINT))
	var latest := Catalog.extra(Catalog.gold_of(14), Catalog.Rarity.ALT_ART)
	game.shop.keep(latest)
	game.save()
	await reopen()
	binder = game.binder
	tap(game.table.binder_rect().get_center())
	await wait(0.3)
	tap(binder.prints_rect().get_center())
	await wait(0.25)
	check(binder.gallery_open() and binder._print_views.size() == 4, "only kept prints enter the gallery")
	tap(binder._print_cell(0).get_center())
	check(binder.looking() and binder._look.card == latest, "inspect the newest print")
	await wait(0.25)
	game.go_back()
	check(not binder.looking() and binder.gallery_open(), "back from a close-up returns to the gallery")
	await wait(0.25)
	await drag([middle(), middle() - Vector2(235, 0)], 0.12)
	check(binder._print_page == 1 and binder._print_views.size() == 2, "partial pages have no empty cards")
	tap(binder._arrow(-1).get_center())
	check(binder._print_page == 0, "go back a page by tapping")
	game.go_back()
	check(binder.open and not binder.gallery_open() and binder.page == 14, "back restores the numbered page")
	game.go_back()
	game.start_over()
	tap(game.table.binder_rect().get_center())
	check(binder.page == 5 and binder._prints.is_empty(), "reset clears the gallery and restores the first shelf")
	await finish("Pages")

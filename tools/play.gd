extends Node
## Plays the real game with a pretend thumb and takes pictures along the way.
## TAG=name tools/shot.sh play [seed] [box] [gold]   (a different TAG for each run at the same time)

var game: Game
var shots := 0
var tag := OS.get_environment("TAG") if OS.has_environment("TAG") else "play"


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	Disk.path = "user://play_%s.json" % tag
	for old in [Disk.path, Disk.path + ".old"]:
		if FileAccess.file_exists(old):
			DirAccess.remove_absolute(old)
	game = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	add_child(game)
	game.tilt.set_process(false)
	game.tilt.value = Vector2(0.25, -0.15)
	game.shop = Shop.new(int(args[0]) if args.size() else 5)
	game.shop.cents = 123450
	game.shelf.refresh(game.shop)
	game.hud.cents = game.shop.cents
	var box := int(args[1]) if args.size() > 1 else ShelfView.DEFAULT_GROUP * Catalog.GROUP_SIZE
	await play(box, args[2] if args.size() > 2 else "")
	get_tree().quit()


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	shots += 1
	get_viewport().get_texture().get_image().save_png("build/shots/%s_%02d_%s.png" % [tag, shots, name])


func drag(from: Vector2, to: Vector2, seconds: float, let_go := true, bow := 0.0) -> void:
	game.pointer_down(from)
	var frames := maxi(2, int(seconds * 60.0))
	for i in range(1, frames + 1):
		var t := float(i) / frames
		game.pointer_move(from.lerp(to, t) + Vector2(0, bow * sin(t * PI)))
		await get_tree().process_frame
	if let_go:
		game.pointer_up(to)


func pack_with(kind: int) -> int:
	for i in game.shop.present(game.box):
		for card: int in game.shop.boxes[game.box]["packs"][i]["cards"]:
			if Catalog.rarity(card) == kind:
				return i
	return -1


func play(box: int, special: String) -> void:
	@warning_ignore("integer_division")
	game.shelf.select_group(box / Catalog.GROUP_SIZE, false)
	game.shelf.refresh(game.shop)
	await wait(0.9)
	await shot("shelf")
	var middle := game._screen * 0.5
	var spot := game.shelf.home(box).get_center()
	game.pointer_down(spot)
	game.pointer_up(spot)
	await wait(0.16)
	await shot("opening")
	await wait(0.9)
	await shot("tray")
	if special == "gold":
		var pack: Dictionary = game.shop.boxes[box]["packs"][0]
		pack["cards"].pop_front()
		pack["cards"].append(Catalog.gold_of(box))
	for kind: int in ([Catalog.Rarity.GOLD] if special == "gold" else [Catalog.Rarity.RARE, Catalog.Rarity.SHINY, Catalog.Rarity.FULL_BLEED]):
		var name: String = Catalog.RARITY_NAMES[kind].to_lower().replace(" ", "_")
		var index := pack_with(kind)
		var from := game.tray.position + game.tray.slot(index) + Vector2(10, -50)
		await drag(from, Vector2(middle.x - 60, 560), 0.25, false)
		await shot(name + "_lift")
		await drag_on(Vector2(middle.x + 20, game._screen.y * 0.62), 0.25)
		await shot(name + "_over")
		game.pointer_up(Vector2(middle.x + 20, game._screen.y * 0.62))
		await wait(0.55)
		await shot(name + "_sealed")
		var home := game.stage.pack_home()
		var size := game.stage.pack_size()
		var top := home.y - size.y * 0.5 + size.y * 0.10
		await drag(Vector2(home.x - size.x * 0.6, top), Vector2(home.x + size.x * 0.12, top + 12), 0.25, false, 12)
		await shot(name + "_tear")
		await drag_on(Vector2(home.x + size.x * 0.62, top - 30), 0.22)
		await shot(name + "_torn")
		await drag_on(Vector2(home.x + size.x * 0.5, top - 130), 0.12)
		game.pointer_up(Vector2(home.x + size.x * 0.5, top - 130))
		await wait(0.1)
		await drag(home, home - Vector2(0, 230), 0.3, false)
		await shot(name + "_slide")
		await drag_on(home - Vector2(0, 420), 0.22)
		await shot(name + "_turning")
		game.pointer_up(home - Vector2(0, 430))
		await wait(0.6)
		await shot(name + "_stack")
		while game.stage.cards.size() > 2:
			await drag(middle, middle + Vector2(-220, -60), 0.12)
			await wait(0.05)
		await shot(name + "_flick")
		await wait(0.3)
		await drag(middle + Vector2(0, 100), middle + Vector2(150, 40), 0.4, false)
		await shot(name + "_peel")
		await drag_on(middle + Vector2(330, 0), 0.2)
		game.pointer_up(middle + Vector2(340, 0))
		if kind == Catalog.Rarity.GOLD:
			await wait(0.3)
			await shot(name + "_silence")
			await wait(0.40)
			await shot(name + "_boom")
		else:
			await wait(0.22)
			await shot(name + "_reveal")
		await wait(1.3)
		await shot(name + "_hold")
		if kind == Catalog.Rarity.SHINY:
			await drag(middle, middle + Vector2(-150, 60), 0.3, false)
			await shot(name + "_selling")
			game.pointer_up(middle + Vector2(-150, 60))
			await wait(0.32)
			await shot(name + "_sold")
		else:
			await drag(middle, middle + Vector2(125, 60), 0.3, false)
			await shot(name + "_keeping")
			game.pointer_up(middle + Vector2(126, 60))
			await wait(0.3)
		await wait(1.0)
		# A bonus print can be followed by the usual hit, Gold, and another rare.
		var decision := 1
		while game.stage.step == RipStage.Step.HOLD and decision < 6:
			decision += 1
			await shot(name + ("_second" if decision == 2 else "_card_%d" % decision))
			await drag(middle, middle + Vector2(200 if game.hud.can_keep else -200, 0), 0.2)
			await wait(1.0)
		await shot(name + "_after")
	game.pointer_down(game.table.binder_rect().get_center())
	game.pointer_up(game.table.binder_rect().get_center())
	await wait(0.6)
	await shot("binder")
	for slot in 26:
		if game.shop.owned(box * 26 + slot) and Catalog.LAYOUT[slot] > 0:
			game.binder.look_at_card(box * 26 + slot, game.binder._cell(slot))
			break
	await wait(0.6)
	await shot("look")
	game.binder.close()
	game.sheet.open = true
	await wait(0.6)
	await shot("settings")


func drag_on(to: Vector2, seconds: float) -> void:
	var from: Vector2 = game.stage._last if game._pressed == "stage" else game._carry.finger
	var frames := maxi(2, int(seconds * 60.0))
	for i in range(1, frames + 1):
		game.pointer_move(from.lerp(to, float(i) / frames))
		await get_tree().process_frame

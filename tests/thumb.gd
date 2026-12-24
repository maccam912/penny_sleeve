extends SceneTree
## Shared by the tests that play the real game: a scene, a save file of its own and a pretend thumb.

var game: Game
var failures := 0
var save_name := "user://test.json"


func check(ok: bool, what: String) -> void:
	if not ok:
		failures += 1
		printerr("FAILED: ", what)


func fresh(new_seed: int, cents := 0) -> void:
	Disk.path = save_name
	for path in [Disk.path, Disk.path + ".old", Disk.path + ".new"]:
		if FileAccess.file_exists(path):
			DirAccess.remove_absolute(path)
	await reopen()
	game.shop = Shop.new(new_seed)
	game.shop.cents = cents
	game.hud.cents = cents
	game.shelf.refresh(game.shop)


## Close the game and start it again from its save.
func reopen() -> void:
	if game:
		game.queue_free()
		await process_frame
	game = (load("res://scenes/main.tscn") as PackedScene).instantiate()
	root.add_child(game)
	game.sound.on = false
	await wait(0.1)


func finish(name: String) -> void:
	game.queue_free()
	# The audio thread lets go of its sounds a moment later.
	await wait(0.4)
	for path in [Disk.path, Disk.path + ".old"]:
		if FileAccess.file_exists(path):
			DirAccess.remove_absolute(path)
	print(name, ": ", "ok" if failures == 0 else "%d failures" % failures)
	quit(mini(failures, 1))


func wait(seconds: float) -> void:
	await create_timer(seconds).timeout


func tap(at: Vector2) -> void:
	game.pointer_down(at)
	game.pointer_up(at)


func drag(points: Array, seconds: float) -> void:
	game.pointer_down(points[0])
	await follow(points, seconds)
	game.pointer_up(points[-1])


func follow(points: Array, seconds: float) -> void:
	var clock := 0.0
	while clock < seconds:
		await process_frame
		clock += root.get_process_delta_time()
		var t := clampf(clock / seconds, 0.0, 1.0) * (points.size() - 1)
		var i := mini(int(t), points.size() - 2)
		game.pointer_move(points[i].lerp(points[i + 1], t - i))


func middle() -> Vector2:
	return game._screen * 0.5


func open_box(box: int) -> void:
	@warning_ignore("integer_division")
	var group := box / Catalog.GROUP_SIZE
	if group != game.shelf.group:
		tap(game.shelf.group_rect(group).get_center())
		await wait(0.3)
	tap(game.shelf.home(box).get_center())
	await wait(0.45)


func pack_spot(index: int) -> Vector2:
	return game.tray.position + game.tray.slot(index) - Vector2(0, 50)


func buy(index: int) -> void:
	await drag([pack_spot(index), Vector2(middle().x, game._screen.y * 0.68)], 0.22)


func rip(backwards := false) -> void:
	# The swipe below targets the settled wrapper. Heavy packs can still be
	# hanging below the hand as it lets go, well away from this tear line.
	await wait(0.25)
	var home := game.stage.pack_home()
	var size := game.stage.pack_size()
	var y := home.y - size.y * 0.41
	var a := Vector2(home.x - size.x * 0.58, y)
	var b := Vector2(home.x + size.x * 0.58, y + 20)
	await drag([b, a] if backwards else [a, b], 0.22)


func slide() -> void:
	await drag([game.stage.pack_home(), game.stage.pack_home() - Vector2(0, 330)], 0.2)
	for i in 120:
		if game.stage.step != RipStage.Step.SLIDE:
			break
		await process_frame


func flick(way := Vector2(-190, -30)) -> void:
	await drag([middle(), middle() + way], 0.08)


func open_with(kind: int) -> int:
	for i in game.shop.present(game.box):
		if Catalog.rarity(game.shop.boxes[game.box]["packs"][i]["cards"][-1]) == kind:
			return i
	return -1

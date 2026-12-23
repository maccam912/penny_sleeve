extends SceneTree
## Starts the game the way a phone does, looks at it, and closes it.


func _init() -> void:
	run.call_deferred()


func run() -> void:
	Disk.path = "user://start_test.json"
	var scene: String = ProjectSettings.get_setting("application/run/main_scene")
	var game: Game = (load(scene) as PackedScene).instantiate()
	root.add_child(game)
	await create_timer(1.0).timeout
	var ok := game.mode == Game.Mode.SHELF and game.shelf.panels.size() == 5 and not game._boot.visible and game.hud.hint == "Pick a box"
	game.queue_free()
	# The audio thread lets go of its sounds a moment later.
	await create_timer(0.4).timeout
	print("Start: ", "ok" if ok else "failed")
	quit(0 if ok else 1)

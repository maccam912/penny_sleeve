class_name SettingsView
extends Node2D
## Sound, vibration, gentle motion, credits and starting over.

var game: Game
var open := false
var shown := 0.0

var _screen := Vector2(720, 1280)
var _top := 0.0
var _sure := 0.0
var _pressed := ""


func layout(screen: Vector2, top: float) -> void:
	_screen = screen
	_top = top


func _sheet() -> Rect2:
	return Rect2(28, _screen.y * 0.5 - 405, _screen.x - 56, 810)


func _areas() -> Dictionary:
	var s := _sheet()
	return {
		"close": Rect2(s.end.x - 88, s.position.y + 8, 80, 80),
		"sound": Rect2(s.position.x + 28, s.position.y + 118, s.size.x - 56, 88),
		"buzz": Rect2(s.position.x + 28, s.position.y + 216, s.size.x - 56, 88),
		"gentle": Rect2(s.position.x + 28, s.position.y + 314, s.size.x - 56, 88),
		"reset": Rect2(s.position.x + 28, s.position.y + 440, s.size.x - 56, 78),
	}


func down(at: Vector2) -> void:
	_pressed = ""
	for name: String in _areas():
		if _areas()[name].has_point(at):
			_pressed = name


func up(at: Vector2) -> void:
	var was := _pressed
	_pressed = ""
	if was == "":
		if not _sheet().has_point(at):
			close()
		return
	if not _areas()[was].has_point(at):
		return
	match was:
		"close":
			close()
		"sound", "buzz", "gentle":
			game.settings[was] = not game.settings[was]
			game.apply_settings()
			game.sound.play("tap")
			game.buzz.tap(25, 0.6)
			game.save()
		"reset":
			if _sure > 0.0:
				_sure = 0.0
				close()
				game.start_over()
			else:
				_sure = 4.0
				game.sound.play("no")


func close() -> void:
	open = false
	_sure = 0.0
	game.sound.play("tap")


func update(delta: float) -> void:
	shown = move_toward(shown, 1.0 if open else 0.0, delta * 6.0)
	_sure = maxf(0.0, _sure - delta)
	visible = shown > 0.0
	if visible:
		queue_redraw()


func _draw() -> void:
	var a := shown * shown * (3.0 - 2.0 * shown)
	draw_rect(Rect2(Vector2(-60, -60), _screen + Vector2(120, 120)), Color(0.01, 0.012, 0.02, 0.78 * a))
	draw_set_transform(Vector2(0, (1.0 - a) * 70.0))
	var s := _sheet()
	draw_style_box(Look.box(Color(0.055, 0.062, 0.088, a), 34, Color(Look.COPPER, 0.55 * a), 2), s)
	Look.write(self, Look.HEAVY, s.position + Vector2(34, 58), "SETTINGS", 52, Color(Look.INK, a), HORIZONTAL_ALIGNMENT_LEFT)
	draw_texture_rect(Art.map("icon_close"), Rect2(s.end.x - 66, s.position.y + 40, 34, 34), false, Color(Look.INK, a))
	var areas := _areas()
	_switch(areas["sound"], "Sound", "", game.settings["sound"], a)
	_switch(areas["buzz"], "Vibration", "", game.settings["buzz"], a)
	_switch(areas["gentle"], "Gentle motion", "Less tilt, no shaking or bright flashes", game.settings["gentle"], a)
	var reset: Rect2 = areas["reset"]
	var hot := Color("ff6a5c")
	draw_style_box(Look.box(Color(hot, (0.30 if _sure > 0.0 else 0.07) * a), 20, Color(hot, 0.6 * a), 2), reset)
	Look.write(self, Look.LABEL, reset.get_center(), "TAP AGAIN TO ERASE EVERYTHING" if _sure > 0.0 else "START OVER", 27, Color(hot.lightened(0.45), a))
	var lines := ["Penny Sleeve %s" % ProjectSettings.get_setting("application/config/version"), "",
		"Made with Godot Engine (MIT license)",
		"Sound made with ElevenLabs",
		"Type: Big Shoulders, Barlow (SIL Open Font License)", "",
		"No ads. Nothing to buy. Works offline."]
	var y := reset.end.y + 58
	for line: String in lines:
		if line != "":
			Look.write(self, Look.BODY, Vector2(s.get_center().x, y), line, 23, Color(Look.QUIET, a))
		y += 34 if line != "" else 16
	draw_set_transform(Vector2.ZERO)


func _switch(area: Rect2, title: String, note: String, on: bool, a: float) -> void:
	draw_style_box(Look.box(Color(1, 1, 1, 0.045 * a), 20), area)
	Look.write(self, Look.BODY, Vector2(area.position.x + 26, area.get_center().y - (14 if note else 0)), title, 31, Color(Look.INK, a), HORIZONTAL_ALIGNMENT_LEFT)
	if note:
		Look.write(self, Look.BODY, Vector2(area.position.x + 26, area.get_center().y + 21), note, 20, Color(Look.QUIET, a), HORIZONTAL_ALIGNMENT_LEFT)
	var track := Rect2(area.end.x - 108, area.get_center().y - 22, 82, 44)
	draw_style_box(Look.box(Color(Look.KEEP if on else Color("39404d"), a), 22), track)
	draw_circle(Vector2(track.end.x - 22 if on else track.position.x + 22, track.get_center().y), 17, Color(Look.INK, a), true, -1.0, true)

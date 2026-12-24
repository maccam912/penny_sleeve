class_name DuelView
extends Node2D
## A weather puzzle on the table, reached only from the shelf.

const TINT := [Color("ffcc57"), Color("62c6ff"), Color("69e1be"), Color("b2deff"), Color("c696ff")]
const HELD := Color("79edbc")

var game: Game
var open := false
var shown := 0.0
var duel: Duel

var _screen := Vector2(720, 1280)
var _board := Rect2()
var _cards: Array[CardView] = []
var _badges := Node2D.new()
var _practice_round := 0
var _selected := -1
var _grabbed := -1
var _pressed := ""
var _start := Vector2.ZERO
var _finger := Vector2.ZERO
var _drag := false


func _init() -> void:
	visible = false
	_badges.z_index = 2
	_badges.draw.connect(_draw_badges)
	add_child(_badges)


func layout(screen: Vector2, top: float) -> void:
	_screen = screen
	var room := screen - Vector2(0, top)
	var size := Vector2(minf(800.0, screen.x - 36.0), minf(1470.0, room.y))
	_board = Rect2((room - size) * 0.5 + Vector2(0, top), size)
	if open:
		queue_redraw()


func show_board() -> void:
	open = true
	cancel()
	_clear_cards()
	duel = Duel.new(game.shop, game.shelf.group, _practice_round)
	for i in duel.hand.size():
		var view := CardView.new()
		Art.ask(duel.hand[i])
		add_child(view)
		_cards.append(view)
		view.visible = false
		view.position = _home(i).get_center() + Vector2.DOWN * 60.0
		view.size = _home(i).size
	game.sound.play("cards_out", -5.0)


func close() -> void:
	open = false
	cancel()
	game.sound.play("page", -4.0)


func _clear_cards() -> void:
	for view in _cards:
		view.queue_free()
	_cards.clear()


func _finish() -> void:
	if duel.held() != 3:
		return
	if duel.practice:
		_practice_round += 1
		show_board()
	elif duel.claim(game.shop):
		game.shelf.refresh(game.shop)
		game.save()
		close()
		game.sound.play("row_done")
		game.buzz.tap(50, 0.7)
		game.hud.toast("DUEL WON", "You earned a free pack of %s." % Catalog.box_name(duel.prize), Look.GOLD)


func close_rect() -> Rect2:
	return Rect2(_board.end.x - 74, _board.position.y, 92, 92)


func action_rect() -> Rect2:
	return Rect2(_board.position.x + 14, _board.end.y - 146, _board.size.x - 28, 112)


func lane_rect(lane: int) -> Rect2:
	var step := _board.size.x / 3
	var extra := _board.size.y - 1140.0
	return Rect2(_board.position.x + step * lane + 6, _board.position.y + 193 + extra * 0.14, step - 12, 438 + extra * 0.32)


func _home(i: int) -> Rect2:
	var step := _board.size.x / 5
	var extra := _board.size.y - 1140.0
	var width := minf(step - 12, 132 + extra * 0.05)
	var x := _board.get_center().x + (i - (duel.hand.size() - 1) * 0.5) * step
	return Rect2(x - width * 0.5, _board.end.y - 405 - extra * 0.19, width, width * 1.4)


func _pocket(lane: int) -> Rect2:
	var area := lane_rect(lane)
	var width := minf(area.size.x - 32, (area.size.y - 222) / 1.4)
	return Rect2(area.get_center().x - width * 0.5, area.get_center().y - width * 0.7 - 27, width, width * 1.4)


func _lane_at(at: Vector2) -> int:
	for lane in 3:
		if lane_rect(lane).grow(6).has_point(at):
			return lane
	return -1


func down(at: Vector2) -> void:
	_start = at
	_finger = at
	_pressed = ""
	_grabbed = -1
	_drag = false
	if close_rect().has_point(at):
		_pressed = "close"
	elif action_rect().has_point(at):
		_pressed = "action"
	else:
		var lane := _lane_at(at)
		if lane >= 0:
			_pressed = "lane"
			_grabbed = duel.line[lane]
		for i in duel.hand.size():
			if _home(i).grow_individual(5, 6, 5, 58).has_point(at):
				_pressed = "hand"
				_grabbed = i
	if _grabbed >= 0:
		game.buzz.tap(8, 0.3)


func move(at: Vector2) -> void:
	_finger = at
	if _grabbed >= 0 and at.distance_to(_start) > 12:
		_selected = -1
		_drag = true
		queue_redraw()


func cancel() -> void:
	_pressed = ""
	_selected = -1
	_grabbed = -1
	_drag = false
	queue_redraw()


func up(at: Vector2) -> void:
	queue_redraw()
	var lane := _lane_at(at)
	var pick := _grabbed
	var was := _pressed
	_pressed = ""
	_grabbed = -1
	if _drag:
		_drag = false
		_play(pick, lane)
	elif was == "close" and close_rect().has_point(at):
		close()
	elif was == "action" and action_rect().has_point(at):
		_finish()
	elif was == "lane" and lane >= 0 and lane == _lane_at(_start):
		if _selected >= 0:
			_play(_selected, lane)
		elif pick >= 0:
			_play(pick, -1)
	elif was == "hand" and _start.distance_to(at) < 18:
		if pick in duel.line:
			_play(pick, -1)
		else:
			_selected = -1 if _selected == pick else pick
			game.sound.play("tap", -4.0)
	else:
		_selected = -1


func _play(pick: int, lane: int) -> void:
	_selected = -1
	duel.place(pick, lane)
	game.sound.play("snap" if lane >= 0 else "flick", -4.0)
	game.buzz.tap(16, 0.4)


func update(delta: float) -> void:
	shown = move_toward(shown, 1.0 if open else 0.0, delta * 5.5)
	visible = shown > 0.0
	if not visible:
		if not _cards.is_empty():
			_clear_cards()
		return
	modulate.a = smoothstep(0, 1, shown)
	var follow := 1.0 - exp(-delta * 23)
	for i in _cards.size():
		var view := _cards[i]
		if not view.visible and Art.is_ready(duel.hand[i]):
			view.show_card(duel.hand[i])
			view.visible = true
		var lane := duel.line.find(i)
		var goal := _home(i) if lane < 0 else _pocket(lane)
		var lift := _drag and _grabbed == i
		var selected := _selected == i and not _drag
		if lift:
			goal = _pocket(0)
			goal.position = _finger - goal.size * 0.5 - Vector2(0, 42)
		if selected:
			goal.position.y -= 22
		view.z_index = 1 if lift else 0
		view.size = view.size.lerp(goal.size, follow)
		view.position = view.position.lerp(goal.get_center(), 0.8 if lift else follow)
		view.height = lerpf(view.height, 44.0 if lift or selected else 4.0, follow)
		view.tilt = game.tilt.value
		view.dim = 0.74 if _selected >= 0 and not selected and lane < 0 else 1.0
	# Only the badges follow moving cards. Redraw the board on input and layout.
	_badges.queue_redraw()


func _draw() -> void:
	draw_texture_rect(Art.art("table_shelf"), Rect2(Vector2.ZERO, _screen), false)
	draw_rect(Rect2(Vector2.ZERO, _screen), Color(Look.NIGHT, 0.66))
	var x := _board.get_center().x
	var top := _board.position.y
	Look.write(self, Look.HEAVY, _board.position + Vector2(12, 50), "WEATHER DUEL", 58, Look.INK, HORIZONTAL_ALIGNMENT_LEFT)
	var status := "PRACTICE" if duel.practice else "%d READY" % Duel.tries(game.shop)
	Look.write(self, Look.LABEL, Vector2(_board.end.x - 88, top + 52), status, 27, Look.COPPER, HORIZONTAL_ALIGNMENT_RIGHT)
	draw_texture_rect(Art.map("icon_close"), close_rect().grow(-28), false, Look.INK)
	var goal := "Reach all three targets. You keep your cards."
	if duel.loan:
		goal = "Try these loan cards. Reach all three targets."
	Look.write(self, Look.BODY, Vector2(x, top + 114), goal, 29, Look.INK)
	Look.write(self, Look.BODY, Vector2(x, top + 153), "Match the weather for +3 here and +1 on each side.", 26, Look.QUIET)
	for lane in 3:
		_draw_front(lane)
	var prompt := "Drag a card onto a front, or tap both" if duel.loan else "Drag a binder card onto a front, or tap both"
	if _selected >= 0 or _drag:
		var pick := _grabbed if _drag else _selected
		prompt = Catalog.card_name(duel.hand[pick]) + ("     •     Drop on a front" if _drag else "     •     Tap a front")
	elif duel.held() == 3:
		prompt = "All three fronts held!"
	elif duel.line.count(-1) < 3:
		prompt = "Tap to recall a card or drag to swap"
	var y := (lane_rect(0).end.y + _home(0).position.y) * 0.5 - 6
	Look.write(self, Look.LABEL, Vector2(x, y), prompt, Look.fit(Look.LABEL, prompt, 31, _board.size.x - 24), Look.GOLD if duel.held() == 3 else Look.INK)
	for i in _cards.size():
		if i in duel.line:
			draw_style_box(Look.box(Color(1, 1, 1, 0.025), 12, Color(1, 1, 1, 0.1), 2), _home(i))
			draw_texture_rect(Art.map("icon_undo"), Rect2(_home(i).get_center() - Vector2.ONE * 18, Vector2.ONE * 36), false, Color(Look.QUIET, 0.45))
	_draw_action()


func _draw_front(lane: int) -> void:
	var area := lane_rect(lane)
	var middle := area.get_center()
	var kind := duel.forecast[lane]
	var tint: Color = TINT[kind]
	var score := duel.score(lane)
	var need := duel.target[lane]
	var held := score >= need
	var hot := (_drag and _lane_at(_finger) == lane) or (_selected >= 0 and Duel.weather(duel.hand[_selected]) == kind)
	var ink := HELD if held else tint
	draw_style_box(Look.box(Color(tint, 0.16 if hot else 0.075), 24, Color(ink, 1.0 if held or hot else 0.32), 3 if held or hot else 2), area)
	var head := Vector2(middle.x, area.position.y + 35)
	_weather_icon(head - Vector2(54, 0), kind, tint)
	Look.write(self, Look.LABEL, head + Vector2(19, 0), Duel.WEATHER[kind], 32, tint)
	var pocket := _pocket(lane)
	if duel.line[lane] < 0:
		draw_style_box(Look.box(Color(Look.NIGHT, 0.4), 12, Color(tint, 0.14), 2), pocket)
		draw_texture_rect(Art.art("back"), pocket, false, Color(tint, 0.18))
		Look.write(self, Look.LABEL, pocket.get_center() - Vector2(0, 52), "TARGET", 25, Look.QUIET)
		Look.write(self, Look.HEAVY, pocket.get_center() + Vector2(0, 14), str(need), 94, tint)
	elif duel.matches(lane):
		draw_style_box(Look.box(Color(tint, 0.2), 13, tint, 3), pocket.grow(5))
	# Incoming support lines up with the card's own power, even before a drop.
	for side: int in [-1, 1]:
		var next := lane + side
		if next >= 0 and next < 3 and duel.matches(next):
			var at := Vector2(middle.x + side * 87, pocket.end.y + 28)
			Look.write(self, Look.LABEL, at, "+1", 26, TINT[duel.forecast[next]])
	var base := Vector2(middle.x, area.end.y - 55)
	var text := "%d / %d" % [score, need]
	Look.write(self, Look.HEAVY, base, text, 42, HELD if held else Look.INK)
	if held:
		draw_texture_rect(Art.map("icon_check"), Rect2(base + Vector2(52, -14), Vector2(28, 28)), false, HELD)
	var step := (area.size.x - 52) / need
	for j in need:
		draw_style_box(Look.box(ink if j < score else Color(ink, 0.2), 3), Rect2(area.position.x + 28 + j * step, area.end.y - 23, step - 4, 7))


func _draw_action() -> void:
	var area := action_rect()
	var done := duel.held() == 3
	var title := "%d OF 3 FRONTS HELD" % duel.held()
	var note := "Free pack of " + Catalog.box_name(duel.prize)
	if duel.practice:
		var left := Duel.PACKS - int(game.shop.stats["ripped"]) % Duel.PACKS
		note = "Rip %d more pack%s for a prize duel." % [left, "" if left == 1 else "s"]
		if Duel.tries(game.shop) > 0:
			note = "Keep three cards to play for a prize."
	if done:
		title = "PRACTICE AGAIN" if duel.practice else "CLAIM FREE PACK"
	var ink := Look.GOLD if done else Look.QUIET
	draw_style_box(Look.box(Color(ink, 0.17 if done else 0.06), 22, Color(ink, 1.0 if done else 0.24), 2), area)
	Look.write(self, Look.HEAVY, area.get_center() - Vector2(0, 17), title, 42, ink)
	Look.write(self, Look.BODY, area.get_center() + Vector2(0, 25), note, 24, Look.INK)


func _draw_badges() -> void:
	for i in _cards.size():
		var view := _cards[i]
		var kind := Duel.weather(duel.hand[i])
		var tint: Color = TINT[kind]
		var picked := i == _selected or (_drag and i == _grabbed)
		var center := view.position + Vector2(0, view.size.y * 0.5 + 28)
		var badge := Rect2(center - Vector2(60, 21), Vector2(120, 42))
		_badges.draw_style_box(Look.box(tint if picked else Look.NIGHT, 11, Color(tint, 0.6), 2), badge)
		var ink := Look.NIGHT if picked else tint
		var lane := duel.line.find(i)
		var bonus := lane >= 0 and duel.matches(lane)
		Look.write(_badges, Look.LABEL, center - Vector2(25 if bonus else 15, 0), Duel.WEATHER[kind], 20 if bonus else 24, ink)
		Look.write(_badges, Look.HEAVY, center + Vector2(13 if bonus else 38, 0), str(Duel.power(duel.hand[i])), 33, ink)
		if bonus:
			Look.write(_badges, Look.LABEL, center + Vector2(39, 0), "+3", 25, ink)


func _weather_icon(at: Vector2, kind: int, tint: Color) -> void:
	draw_set_transform(at)
	match Duel.WEATHER[kind]:
		"SUN":
			draw_circle(Vector2.ZERO, 8, tint, true, -1, true)
			for i in 8:
				var ray := Vector2.from_angle(TAU * i / 8)
				draw_line(12 * ray, 18 * ray, tint, 3, true)
		"RAIN":
			draw_circle(Vector2(0, 5), 10, tint, true, -1, true)
			draw_colored_polygon(PackedVector2Array([Vector2(0, -17), Vector2(9, 1), Vector2(-9, 1)]), tint)
		"GALE":
			for i in 3:
				var pos := Vector2(5 + 7 * (i % 2), 8 * i - 8)
				draw_line(pos - Vector2(20, 0), pos, tint, 3, true)
				draw_arc(pos - Vector2(0, 4), 4, -PI / 2, PI / 2, 10, tint, 3, true)
		"FROST":
			for i in 6:
				var ray := Vector2.from_angle(TAU * i / 6)
				draw_line(Vector2.ZERO, 17 * ray, tint, 2.5, true)
				for side in [-1, 1]:
					draw_line(9 * ray, 15 * ray.rotated(side * 0.36), tint, 2, true)
		"STORM":
			draw_colored_polygon(PackedVector2Array([Vector2(-2, -17), Vector2(11, -17), Vector2(2, -3), Vector2(13, -3), Vector2(-7, 18), Vector2(-2, 3), Vector2(-13, 3)]), tint)
	draw_set_transform(Vector2.ZERO)

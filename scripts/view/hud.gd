class_name Hud
extends Node2D
## Money, the way back, settings, and the two places a card can go.

var screen := Vector2(720, 1280)
var top := 0.0
var cents := 0
var shown_cents := 0.0
var back := 0.0           # how visible each thing is
var gear := 1.0
var targets := 0.0
var sell_text := ""
var keep_text := "KEEP"
var keep_note := ""
var can_keep := true
var can_sell := true
var pull := 0.0           # -1 toward selling, 1 toward keeping
var hint := ""
var undo := ""

var _hint_alpha := 0.0
var _hint_shown := ""
var _undo_alpha := 0.0
var _undo_shown := ""
var _toasts: Array = []
var _cash_bump := 0.0
var _clock := 0.0


func layout(size: Vector2, safe_top: float) -> void:
	screen = size
	top = safe_top


func height() -> float:
	return top + 88.0


func back_rect() -> Rect2:
	return Rect2(0, top, 92, 92)


func gear_rect() -> Rect2:
	return Rect2(screen.x - 92, top, 92, 92)


func cash_spot() -> Vector2:
	return Vector2(screen.x * 0.5, top + 46)


func sell_rect() -> Rect2:
	return Rect2(18, screen.y - 142, screen.x * 0.5 - 27, 112)


func keep_rect() -> Rect2:
	return Rect2(screen.x * 0.5 + 9, screen.y - 142, screen.x * 0.5 - 27, 112)


func undo_rect() -> Rect2:
	return Rect2(screen.x * 0.5 - 150, screen.y - 82, 300, 58)


func earn_bump() -> void:
	_cash_bump = 1.0


func toast(title: String, detail: String, color: Color, seconds := 3.0) -> void:
	_toasts.append({"title": title, "detail": detail, "color": color, "left": seconds, "age": 0.0})


func _process(delta: float) -> void:
	_clock += delta
	shown_cents = lerpf(shown_cents, cents, 1.0 - exp(-delta * 11.0))
	if absf(shown_cents - cents) < 1.0:
		shown_cents = cents
	_cash_bump = maxf(0.0, _cash_bump - delta * 3.0)
	if hint != _hint_shown and _hint_alpha <= 0.01:
		_hint_shown = hint
	_hint_alpha = move_toward(_hint_alpha, 1.0 if hint == _hint_shown and hint != "" else 0.0, delta * 4.0)
	if undo != "":
		_undo_shown = undo
	_undo_alpha = move_toward(_undo_alpha, 1.0 if undo != "" else 0.0, delta * 5.0)
	if not _toasts.is_empty():
		_toasts[0]["age"] += delta
		_toasts[0]["left"] -= delta
		if _toasts[0]["left"] <= 0.0:
			_toasts.pop_front()
	queue_redraw()


func _draw() -> void:
	var middle := top + 46.0
	# Money.
	var money := Catalog.money(roundi(shown_cents))
	var size := 50 + int(sin(_cash_bump * PI) * 7.0)
	Look.write(self, Look.HEAVY, Vector2(screen.x * 0.5, middle), money, size, Look.INK.lerp(Look.GOLD, _cash_bump), HORIZONTAL_ALIGNMENT_CENTER, 8)
	if back > 0.01:
		_icon("icon_back", Vector2(46, middle), back)
	if gear > 0.01:
		_icon("icon_gear", Vector2(screen.x - 46, middle), gear)
	if targets > 0.01:
		_draw_target(sell_rect(), sell_text, "SELL", Look.SELL, clampf(-pull, 0.0, 1.0), can_sell)
		_draw_target(keep_rect(), keep_text, keep_note, Look.KEEP, clampf(pull, 0.0, 1.0), can_keep)
	if _undo_alpha > 0.01:
		var area := undo_rect()
		draw_style_box(Look.box(Color(0.03, 0.035, 0.05, 0.9 * _undo_alpha), 29, Color(Look.SELL, 0.8 * _undo_alpha), 2), area)
		_icon("icon_undo", Vector2(area.position.x + 34, area.get_center().y), _undo_alpha, 26)
		Look.write(self, Look.LABEL, area.get_center() + Vector2(16, 0), _undo_shown, 24, Color(Look.INK, _undo_alpha))
	if _hint_alpha > 0.01 and _hint_shown != "":
		_draw_hint()
	if not _toasts.is_empty():
		_draw_toast(_toasts[0])


func _icon(name: String, at: Vector2, alpha: float, size := 40.0) -> void:
	draw_texture_rect(Art.map(name), Rect2(at - Vector2.ONE * size * 0.5, Vector2.ONE * size), false, Color(Look.INK, alpha * 0.92))


func _draw_target(area: Rect2, text: String, note: String, color: Color, strength: float, on: bool) -> void:
	var a := targets
	var slide := (1.0 - targets) * 60.0
	area.position.y += slide
	area = area.grow(strength * 5.0)
	if not on:
		color = Color("747c8a")
	var fill := Color(0.03, 0.035, 0.05).lerp(color.darkened(0.45), strength * 0.9)
	draw_style_box(Look.box(Color(0, 0, 0, 0.35 * a), 28), area.grow(5))
	draw_style_box(Look.box(Color(fill, 0.93 * a), 24, Color(color, (0.65 + 0.35 * strength) * a), 3), area)
	var letters := Look.fit(Look.HEAVY, text, 50, area.size.x - 30)
	Look.write(self, Look.HEAVY, area.get_center() + Vector2(0, 14), text, letters, Color(Look.INK if on else Look.QUIET, a))
	Look.write(self, Look.LABEL, area.get_center() + Vector2(0, -28), note, Look.fit(Look.LABEL, note, 22, area.size.x - 30), Color(color.lightened(0.25), a))


func _draw_hint() -> void:
	var y := screen.y - 186.0
	var alpha := _hint_alpha * (0.78 + 0.22 * sin(_clock * 3.0))
	var letters := 32
	var wide := Look.LABEL.get_string_size(_hint_shown, HORIZONTAL_ALIGNMENT_LEFT, -1, letters).x + 56
	draw_style_box(Look.box(Color(0.02, 0.025, 0.04, 0.72 * _hint_alpha), 30), Rect2(screen.x * 0.5 - wide * 0.5, y - 30, wide, 60))
	Look.write(self, Look.LABEL, Vector2(screen.x * 0.5, y), _hint_shown, letters, Color(Look.COPPER, alpha))


func _draw_toast(item: Dictionary) -> void:
	var come := clampf(item["age"] * 4.5, 0.0, 1.0)
	var go := clampf(item["left"] * 4.0, 0.0, 1.0)
	var a := minf(1.0 - pow(1.0 - come, 3.0), go)
	var title: String = item["title"]
	var detail: String = item["detail"]
	var wide := maxf(Look.HEAVY.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, 42).x, Look.BODY.get_string_size(detail, HORIZONTAL_ALIGNMENT_LEFT, -1, 23).x) + 76
	wide = minf(wide, screen.x - 40)
	var area := Rect2(screen.x * 0.5 - wide * 0.5, top + 204 - (1.0 - a) * 40.0, wide, 112)
	draw_style_box(Look.box(Color(0, 0, 0, 0.35 * a), 30), area.grow(6))
	draw_style_box(Look.box(Color(0.035, 0.04, 0.06, 0.96 * a), 24, Color(item["color"], a), 3), area)
	Look.write(self, Look.HEAVY, area.position + Vector2(wide * 0.5, 41), title, Look.fit(Look.HEAVY, title, 42, wide - 40), Color(item["color"], a))
	Look.write(self, Look.BODY, area.position + Vector2(wide * 0.5, 82), detail, Look.fit(Look.BODY, detail, 23, wide - 40), Color(Look.INK, 0.9 * a))

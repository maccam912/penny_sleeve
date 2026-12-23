class_name BinderView
extends Node2D
## The binder: a page for each box, five rows of five, and a place for its Gold card.

const CELL := Vector2(240, 336)

signal closed

var game: Game
var shown := 0.0
var open := false
var page := 0

var _screen := Vector2(720, 1280)
var _top := 0.0
var _scroll := 0.0
var _drag := 0.0
var _start := Vector2.INF
var _last := Vector2.ZERO
var _speed := 0.0
var _moved := false
var _paper := Node2D.new()
var _look: CardView
var _look_amount := 0.0
var _look_from := Rect2()
var _look_turn := Vector2.ZERO
var _look_grab := false
var _veil := Node2D.new()
var _fresh := {}


func _init() -> void:
	_paper.draw.connect(_draw_pages)
	_veil.draw.connect(func() -> void:
		_veil.draw_rect(Rect2(Vector2(-60, -60), _screen + Vector2(120, 120)), Color(0.01, 0.012, 0.02, 0.88 * _look_amount)))
	add_child(_paper)
	add_child(_veil)


func layout(screen: Vector2, top: float) -> void:
	_screen = screen
	_top = top


func show_page(which: int) -> void:
	page = which
	_scroll = which
	open = true
	game.sound.play("page")


## Mark a card so it shines the next time its page is seen.
func mark(card: int) -> void:
	_fresh[card] = 1.0


func looking() -> bool:
	return _look != null and _look_grab_open


var _look_grab_open := false


# --- Layout -------------------------------------------------------------------------------

func _metrics() -> Dictionary:
	var head := _top + 132.0
	var foot := 84.0
	var room := _screen.y - head - foot
	# Five rows with their titles, then the Gold card.
	var tall := minf((room - 6 * 38.0) / 6.0, (_screen.x - 100.0) / 5.0 * 1.4)
	var wide := tall / 1.4
	var gap := minf(16.0, (_screen.x - 60.0 - wide * 5.0) / 4.0)
	return {"head": head, "wide": wide, "tall": tall, "gap": gap, "left": (_screen.x - wide * 5.0 - gap * 4.0) * 0.5,
		"step": tall + 38.0 + maxf(0.0, (room - 6 * (tall + 38.0)) / 6.0)}


func _cell(slot: int) -> Rect2:
	var m := _metrics()
	if slot == Catalog.GOLD_SLOT:
		return Rect2(_screen.x * 0.5 - m["wide"] * 0.5, m["head"] + 5 * m["step"] + 30.0, m["wide"], m["tall"])
	@warning_ignore("integer_division")
	var row := slot / Catalog.COLUMNS
	return Rect2(m["left"] + (slot % Catalog.COLUMNS) * (m["wide"] + m["gap"]), m["head"] + row * m["step"] + 30.0, m["wide"], m["tall"])


func _tab(index: int) -> Rect2:
	return Rect2(_screen.x * 0.5 + (index - 2) * 78.0 - 39.0, _screen.y - 78.0, 78.0, 72.0)


func close_rect() -> Rect2:
	return Rect2(_screen.x - 92, _top, 92, 92)


# --- Thumb -------------------------------------------------------------------------------------

func down(at: Vector2) -> void:
	_start = at
	_last = at
	_moved = false
	_speed = 0.0
	if _look_grab_open:
		_look_grab = true


func move(at: Vector2) -> void:
	if _start == Vector2.INF:
		return
	var by := at - _last
	_last = at
	if at.distance_to(_start) > 14.0:
		_moved = true
	if _look_grab_open:
		_look_turn = (_look_turn + Vector2(-by.y, by.x) * 0.0032).limit_length(0.75)
		return
	_drag += by.x
	_speed = by.x


func up(at: Vector2) -> void:
	if _start == Vector2.INF:
		return
	_start = Vector2.INF
	_look_grab = false
	if _look_grab_open:
		if not _moved:
			stop_looking()
		return
	if _moved:
		var turn := -int(signf(_drag)) if absf(_drag) > 110.0 or absf(_speed) > 14.0 else 0
		_go(page + turn)
		return
	if close_rect().has_point(at):
		close()
		return
	for i in 5:
		if _tab(i).has_point(at):
			_go(i)
			return
	for slot in Catalog.PER_SET:
		if _cell(slot).grow(5).has_point(at) and game.shop.owned(page * Catalog.PER_SET + slot):
			look_at_card(page * Catalog.PER_SET + slot, _cell(slot))
			return


func _go(which: int) -> void:
	which = clampi(which, 0, 4)
	if which != page:
		game.sound.play("page")
	_scroll -= _drag / _screen.x
	_drag = 0.0
	page = which


func look_at_card(card: int, from: Rect2) -> void:
	if _look:
		_look.queue_free()
	_look = CardView.new(card)
	add_child(_look)
	_look_from = from
	_look_amount = 0.0
	_look_turn = Vector2.ZERO
	_look_grab_open = true
	_fresh.erase(card)
	game.sound.play("sleeve", -4.0)


func stop_looking() -> void:
	_look_grab_open = false
	game.sound.play("sleeve", -8.0, 1.15)


func close() -> void:
	open = false
	_look_grab_open = false
	game.sound.play("binder", -6.0)
	closed.emit()


# --- Every frame ---------------------------------------------------------------------------------

func update(delta: float, tilt: Vector2) -> void:
	shown = move_toward(shown, 1.0 if open else 0.0, delta * 4.6)
	visible = shown > 0.0
	if not visible:
		return
	var e := 1.0 - pow(1.0 - shown, 3.0)
	position.y = (1.0 - e) * _screen.y
	_scroll = lerpf(_scroll, page, 1.0 - exp(-delta * 13.0))
	for card: int in _fresh.keys():
		if Catalog.set_of(card) == page and shown >= 1.0:
			_fresh[card] = float(_fresh[card]) - delta * 0.8
			if _fresh[card] <= 0.0:
				_fresh.erase(card)
	_look_amount = move_toward(_look_amount, 1.0 if _look_grab_open else 0.0, delta * 4.4)
	if _look:
		if _look_amount <= 0.0 and not _look_grab_open:
			_look.queue_free()
			_look = null
		else:
			var t := 1.0 - pow(1.0 - _look_amount, 3.0)
			var wide := minf(590.0, (_screen.y - _top - 160.0) / 1.4)
			_look.position = _look_from.get_center().lerp(Vector2(_screen.x * 0.5, _top * 0.5 + _screen.y * 0.5), t)
			_look.size = _look_from.size.lerp(Vector2(wide, wide * 1.4), t)
			if not _look_grab:
				_look_turn = _look_turn.lerp(Vector2.ZERO, 1.0 - exp(-delta * 3.0))
			_look.turn = _look_turn + Vector2(-tilt.y, tilt.x) * 0.14 * t
			_look.tilt = tilt
			_look.height = 60.0 * t
	_veil.queue_redraw()
	_paper.queue_redraw()


func _draw_pages() -> void:
	_paper.draw_rect(Rect2(Vector2(-60, -60), _screen + Vector2(120, 200)), Color("0c0e14"))
	var at := _scroll - _drag / _screen.x
	for set_index in 5:
		var x := (set_index - at) * _screen.x
		if absf(x) < _screen.x:
			_draw_page(set_index, x)
	# Fixed parts stay put while pages turn.
	_paper.draw_set_transform(Vector2.ZERO)
	_paper.draw_texture_rect(Art.map("icon_close"), Rect2(_screen.x - 64, _top + 28, 36, 36), false, Look.INK)
	for i in 5:
		var spot := _tab(i).get_center()
		var on := clampf(1.0 - absf(i - at), 0.0, 1.0)
		var color := Color("505867").lerp(Look.ACCENT[i], on)
		_paper.draw_circle(spot, 7.0 + on * 4.0, color, true, -1.0, true)
		if game.shop.sets_done.has(i):
			_paper.draw_arc(spot, 17.0, 0, TAU, 32, Look.GOLD, 2.5, true)


func _draw_page(set_index: int, x: float) -> void:
	var shop := game.shop
	var accent: Color = Look.ACCENT[set_index]
	var sheet := Art.texture("res://assets/cards/sheet_%s.webp" % Catalog.box_id(set_index))
	_paper.draw_set_transform(Vector2(x, 0))
	for i in 9:
		_paper.draw_rect(Rect2(0, 0, _screen.x, 60.0 + i * 46.0), Color(accent, 0.014))
	Look.write(_paper, Look.HEAVY, Vector2(30, _top + 46), Catalog.box_name(set_index).to_upper(), 54, Look.INK, HORIZONTAL_ALIGNMENT_LEFT)
	var count := shop.set_count(set_index)
	Look.write(_paper, Look.LABEL, Vector2(32, _top + 96), "%d OF 25" % count, 27, accent.lightened(0.2), HORIZONTAL_ALIGNMENT_LEFT)
	_paper.draw_style_box(Look.box(Color(1, 1, 1, 0.09), 4), Rect2(150, _top + 92, _screen.x - 262, 8))
	if count:
		_paper.draw_style_box(Look.box(accent, 4), Rect2(150, _top + 92, (_screen.x - 262) * count / 25.0, 8))
	for row in Catalog.ROWS:
		var first := _cell(row * Catalog.COLUMNS)
		var last := _cell(row * Catalog.COLUMNS + 4)
		var have := shop.row_count(set_index, row)
		var done := have == Catalog.COLUMNS
		var tint := Look.GOLD if done else Look.QUIET
		var y := first.position.y - 15.0
		var wide := Look.write(_paper, Look.LABEL, Vector2(first.position.x + 2, y), Catalog.row_title(set_index, row).to_upper(), 22, Look.INK if have else tint, HORIZONTAL_ALIGNMENT_LEFT)
		var note := "FREE PACK EARNED" if done else ("%d OF 5" % have)
		var note_wide := Look.write(_paper, Look.LABEL, Vector2(last.end.x - 2, y), note, 20, tint, HORIZONTAL_ALIGNMENT_RIGHT)
		_paper.draw_line(Vector2(first.position.x + wide + 16, y), Vector2(last.end.x - note_wide - 16, y), Color(tint, 0.25), 1.5)
	for slot in Catalog.PER_SET:
		_draw_slot(set_index, slot, sheet)


func _draw_slot(set_index: int, slot: int, sheet: Texture2D) -> void:
	var card := set_index * Catalog.PER_SET + slot
	var area := _cell(slot)
	var rarity := Catalog.rarity(card)
	if game.shop.owned(card):
		@warning_ignore("integer_division")
		var from := Rect2(Vector2(slot % 5, slot / 5) * CELL, CELL)
		_paper.draw_style_box(Look.box(Color(0, 0, 0, 0.5), 9), Rect2(area.position + Vector2(2, 5), area.size))
		_paper.draw_texture_rect_region(sheet, area, from)
		var shine: float = _fresh.get(card, 0.0)
		if shine > 0.0:
			_paper.draw_style_box(Look.box(Color(1, 1, 1, shine * 0.32), 7), area)
		# The pocket it sits in.
		_paper.draw_style_box(Look.box(Color(1, 1, 1, 0.035), 6, Color(1, 1, 1, 0.16), 1), area.grow(3))
		return
	_paper.draw_style_box(Look.box(Color(1, 1, 1, 0.022), 8, Color(Look.RARITY[rarity], 0.17 if rarity else 0.09), 2), area)
	var ink := Color(Look.RARITY[rarity], 0.30)
	if slot == Catalog.GOLD_SLOT:
		var middle := area.get_center()
		Look.write(_paper, Look.HEAVY, middle - Vector2(0, 10), "GOLD", 38, Color(Look.GOLD, 0.5))
		Look.write(_paper, Look.LABEL, middle + Vector2(0, 24), "FINISH THE SET", 17, Color(Look.GOLD, 0.42))
		return
	Look.write(_paper, Look.HEAVY, area.get_center() - Vector2(0, 5), "%02d" % (slot + 1), 34, ink)
	var pips := rarity + 1
	for i in pips:
		var spot := area.get_center() + Vector2((i - (pips - 1) * 0.5) * 14.0, 27.0)
		_paper.draw_colored_polygon(PackedVector2Array([spot + Vector2(0, -4.5), spot + Vector2(4.5, 0), spot + Vector2(0, 4.5), spot + Vector2(-4.5, 0)]), ink)

class_name BinderView
extends Node2D
## The binder: a page for each box, five rows of five, and a place for its Gold card.

const CELL := Vector2(240, 336)
const PRINTS_PER_PAGE := 4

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
var _sheets: Dictionary[int, Texture2D] = {}
var _prints: Array[int] = []
var _new_print := false
var _print_page := -1
var _print_views: Array[CardView] = []
var _print_shift := 0.0
var _gallery := Node2D.new()


func _init() -> void:
	_paper.draw.connect(_draw_pages)
	_veil.draw.connect(func() -> void:
		_veil.draw_rect(Rect2(Vector2(-60, -60), _screen + Vector2(120, 120)), Color(0.01, 0.012, 0.02, 0.88 * _look_amount)))
	add_child(_paper)
	add_child(_gallery)
	add_child(_veil)


func layout(screen: Vector2, top: float) -> void:
	_screen = screen
	_top = top


func show_page(which: int) -> void:
	cancel()
	_clear_prints()
	_print_page = -1
	_prints.clear()
	for card: int in game.shop.binder:
		if Catalog.is_extra(card):
			_prints.append(card)
	_prints.reverse()
	page = which
	_scroll = which
	open = true
	game.sound.play("page")


## Mark a card so it shines the next time its page is seen.
func mark(card: int) -> void:
	if Catalog.is_extra(card):
		_new_print = true
	else:
		_fresh[card] = 1.0


func reset() -> void:
	close_gallery()
	_fresh.clear()
	_prints.clear()
	_new_print = false


func looking() -> bool:
	return _look != null and _look_grab_open


var _look_grab_open := false


# --- Layout -------------------------------------------------------------------------------

func _metrics() -> Dictionary:
	var head := _top + 132.0 + ShelfView.TAB_HEIGHT + 8.0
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


func _arrow(direction: int) -> Rect2:
	return Rect2(32 if direction < 0 else _screen.x - 132, _screen.y - 82, 100, 80)


func group_rect(which: int) -> Rect2:
	return ShelfView.tab_rect(_screen, _top + 124.0, which)


func close_rect() -> Rect2:
	return Rect2(_screen.x - 92, _top, 92, 92)


## Only appears once a print has actually been kept.
func prints_rect() -> Rect2:
	return Rect2(_screen.x - 302, _top + 14, 210, 66)


func gallery_open() -> bool:
	return _print_page >= 0


func _print_cell(index: int) -> Rect2:
	var count := _print_views.size()
	var rows := 1 if count <= 2 else 2
	var columns := 1 if count == 1 else 2
	var head := _top + 144.0
	var room := _screen.y - head - 100.0
	var width := minf((_screen.x - 92.0) / columns, (room / rows - 88.0) / 1.4)
	width = minf(width, 474.0)
	var size := Vector2(width, width * 1.4)
	var col := (index % columns - 0.5) if columns == 2 else 0.0
	if count == 3 and index == 2:
		col = 0.0
	@warning_ignore("integer_division")
	var center := Vector2(_screen.x * 0.5 + col * (width + 32.0), head + room * (index / columns + 0.5) / rows - 28.0)
	return Rect2(center - size * 0.5, size)


func _clear_prints() -> void:
	for view in _print_views:
		view.queue_free()
	_print_views.clear()


func close_gallery() -> void:
	if not gallery_open():
		return
	cancel()
	_print_page = -1
	_clear_prints()
	game.sound.play("page")


func _show_prints(which: int) -> void:
	@warning_ignore("integer_division")
	which = clampi(which, 0, (_prints.size() - 1) / PRINTS_PER_PAGE)
	if _print_page == which:
		_print_shift = _drag
		_drag = 0.0
		return
	_clear_prints()
	_new_print = false
	_print_shift = 0.0 if game.settings["gentle"] else signf(which - _print_page) * 90.0
	_print_page = which
	_drag = 0.0
	var start := which * PRINTS_PER_PAGE
	for card: int in _prints.slice(start, start + PRINTS_PER_PAGE):
		var view := CardView.new(card)
		_gallery.add_child(view)
		_print_views.append(view)
	game.sound.play("page")


# --- Thumb -------------------------------------------------------------------------------------

func cancel() -> void:
	_start = Vector2.INF
	_look_grab = false
	_drag = 0.0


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
		_turn_page(turn)
		return
	_drag = 0.0
	if close_rect().has_point(at):
		close()
		return
	for direction: int in [-1, 1]:
		if _arrow(direction).has_point(at):
			_turn_page(direction)
			return
	if gallery_open():
		if Rect2(0, _top, 96, 96).has_point(at):
			close_gallery()
			return
		for i in _print_views.size():
			if _print_cell(i).has_point(at):
				look_at_card(_print_views[i].card, _print_cell(i))
				return
		return
	if not _prints.is_empty() and prints_rect().has_point(at):
		_show_prints(0)
		return
	for i in ShelfView.GROUPS.size():
		if group_rect(i).has_point(at):
			_go(i * Catalog.GROUP_SIZE + Catalog.tier(page))
			return
	for i in Catalog.GROUP_SIZE:
		if _tab(i).has_point(at):
			_go(page - Catalog.tier(page) + i)
			return
	for slot in Catalog.PER_SET:
		if _cell(slot).grow(5).has_point(at) and game.shop.owned(page * Catalog.PER_SET + slot):
			look_at_card(page * Catalog.PER_SET + slot, _cell(slot))
			return


func _turn_page(direction: int) -> void:
	if gallery_open():
		_show_prints(_print_page + direction)
	else:
		_go(page + direction)


func _go(which: int) -> void:
	which = clampi(which, 0, Catalog.box_count() - 1)
	if which != page:
		game.sound.play("page")
	_scroll -= _drag / _screen.x
	_drag = 0.0
	# Jump to a different shelf without loading every intervening sheet.
	if absf(_scroll - which) > 1.1 or game.settings["gentle"]:
		_scroll = which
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
	cancel()
	open = false
	_look_grab_open = false
	game.sound.play("binder", -6.0)
	closed.emit()


# --- Every frame ---------------------------------------------------------------------------------

func update(delta: float, tilt: Vector2) -> void:
	shown = move_toward(shown, 1.0 if open else 0.0, delta * 4.6)
	visible = shown > 0.0
	if not visible:
		_sheets.clear()
		if gallery_open():
			_clear_prints()
			_print_page = -1
		return
	var e := 1.0 - pow(1.0 - shown, 3.0)
	position.y = (1.0 - e) * _screen.y
	_scroll = lerpf(_scroll, page, 1.0 - exp(-delta * 13.0))
	_print_shift = lerpf(_print_shift, 0.0, 1.0 - exp(-delta * 16.0))
	_gallery.position.x = _print_shift + _drag
	for i in _print_views.size():
		var view := _print_views[i]
		var area := _print_cell(i)
		view.position = area.get_center()
		view.size = area.size
		view.tilt = tilt
		view.turn = Vector2(-tilt.y, tilt.x) * 0.08
	for card: int in _fresh.keys():
		if Catalog.set_of(card) == page and shown >= 1.0 and not gallery_open():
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
	_paper.draw_texture_rect(Art.map("icon_close"), Rect2(_screen.x - 64, _top + 28, 36, 36), false, Look.INK)
	if gallery_open():
		_draw_gallery()
		return
	var at := _scroll - _drag / _screen.x
	for set_index in Catalog.box_count():
		var x := (set_index - at) * _screen.x
		if absf(x) < _screen.x - 0.1:
			_draw_page(set_index, x)
		else:
			_sheets.erase(set_index)
	# Fixed parts stay put while pages turn.
	_paper.draw_set_transform(Vector2.ZERO)
	@warning_ignore("integer_division")
	var group := page / Catalog.GROUP_SIZE
	ShelfView.draw_groups(_paper, _screen, _top + 124.0, group)
	if not _prints.is_empty():
		var badge := prints_rect()
		var tint := Look.GOLD if _new_print else Look.COPPER
		_paper.draw_style_box(Look.box(Color(tint, 0.12), 16, Color(tint, 0.8), 2), badge)
		Look.write(_paper, Look.LABEL, badge.get_center(), "SPECIAL PRINTS", 27, tint)
	_draw_arrows(page > 0, page < Catalog.box_count() - 1)
	for i in Catalog.GROUP_SIZE:
		var box := group * Catalog.GROUP_SIZE + i
		var spot := _tab(i).get_center()
		var on := clampf(1.0 - absf(box - at), 0.0, 1.0)
		var color := Color("505867").lerp(Look.ACCENT[box], on)
		_paper.draw_circle(spot, 7.0 + on * 4.0, color, true, -1.0, true)
		if game.shop.sets_done.has(box):
			_paper.draw_arc(spot, 17.0, 0, TAU, 32, Look.GOLD, 2.5, true)


func _draw_arrows(before: bool, after: bool) -> void:
	for direction: int in [-1, 1]:
		if (before and direction < 0) or (after and direction > 0):
			var middle := _arrow(direction).get_center()
			var dx := Vector2(direction * 8, 0)
			_paper.draw_polyline(PackedVector2Array([middle - dx - Vector2(0, 14), middle + dx,
				middle - dx + Vector2(0, 14)]), Look.INK, 4, true)


func _draw_gallery() -> void:
	_paper.draw_texture_rect(Art.map("icon_back"), Rect2(26, _top + 26, 40, 40), false, Look.INK)
	Look.write(_paper, Look.HEAVY, Vector2(_screen.x * 0.5, _top + 48), "SPECIAL PRINTS", 54, Look.INK)
	Look.write(_paper, Look.LABEL, Vector2(_screen.x * 0.5, _top + 104),
		"%d KEPT   /   NEWEST FIRST" % _prints.size(), 25, Look.COPPER)
	var more := (_print_page + 1) * PRINTS_PER_PAGE < _prints.size()
	_draw_arrows(_print_page > 0, more)
	var foot := "PAGE %d" % (_print_page + 1) if _print_page > 0 or more else "TAP A CARD TO INSPECT"
	Look.write(_paper, Look.LABEL, Vector2(_screen.x * 0.5, _screen.y - 42), foot, 24, Look.QUIET)
	_paper.draw_set_transform(_gallery.position)
	for i in _print_views.size():
		var card := _print_views[i].card
		var area := _print_cell(i)
		var pos := Vector2(area.get_center().x, area.end.y + 23.0)
		var kind := Catalog.rarity(card)
		Look.write(_paper, Look.LABEL, pos, Catalog.RARITY_NAMES[kind].to_upper(), 28, Look.RARITY[kind])
		var set_name := Catalog.box_name(Catalog.set_of(card))
		Look.write(_paper, Look.BODY, pos + Vector2(0, 30), set_name, Look.fit(Look.BODY, set_name, 21, area.size.x), Look.QUIET)
	_paper.draw_set_transform(Vector2.ZERO)


func _draw_page(set_index: int, x: float) -> void:
	var shop := game.shop
	var accent: Color = Look.ACCENT[set_index]
	_paper.draw_set_transform(Vector2(x, 0))
	for i in 9:
		_paper.draw_rect(Rect2(0, 0, _screen.x, 60.0 + i * 46.0), Color(accent, 0.014))
	var title := Catalog.box_name(set_index).to_upper()
	var room := (close_rect() if _prints.is_empty() else prints_rect()).position.x - 46
	Look.write(_paper, Look.HEAVY, Vector2(30, _top + 46), title, Look.fit(Look.HEAVY, title, 54, room), Look.INK, HORIZONTAL_ALIGNMENT_LEFT)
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
		_draw_slot(set_index, slot)


func _draw_slot(set_index: int, slot: int) -> void:
	var card := set_index * Catalog.PER_SET + slot
	var area := _cell(slot)
	var rarity := Catalog.rarity(card)
	if game.shop.owned(card):
		# Load a whole sheet only for pages with cards and release it as it leaves view.
		if not _sheets.has(set_index):
			_sheets[set_index] = load("res://assets/cards/sheet_%s.webp" % Catalog.box_id(set_index))
		@warning_ignore("integer_division")
		var from := Rect2(Vector2(slot % 5, slot / 5) * CELL, CELL)
		_paper.draw_style_box(Look.box(Color(0, 0, 0, 0.5), 9), Rect2(area.position + Vector2(2, 5), area.size))
		_paper.draw_texture_rect_region(_sheets[set_index], area, from)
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
		Look.write(_paper, Look.HEAVY, middle - Vector2(0, 10), "GOLD", Look.fit(Look.HEAVY, "GOLD", 38, area.size.x - 4), Color(Look.GOLD, 0.5))
		Look.write(_paper, Look.LABEL, middle + Vector2(0, 24), "FINISH THE SET", Look.fit(Look.LABEL, "FINISH THE SET", 17, area.size.x - 4), Color(Look.GOLD, 0.42))
		return
	Look.write(_paper, Look.HEAVY, area.get_center() - Vector2(0, 5), "%02d" % (slot + 1), 34, ink)
	var pips := rarity + 1
	for i in pips:
		var spot := area.get_center() + Vector2((i - (pips - 1) * 0.5) * 14.0, 27.0)
		_paper.draw_colored_polygon(PackedVector2Array([spot + Vector2(0, -4.5), spot + Vector2(4.5, 0), spot + Vector2(0, 4.5), spot + Vector2(-4.5, 0)]), ink)

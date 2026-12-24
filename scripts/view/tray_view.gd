class_name TrayView
extends Node2D
## An open box: ten packs standing in two rows, with the label on its front lip.

const COLUMNS := 5
const PACK := Vector2(122, 183)
const LIP := 92.0

var box := 0
var shown := 0.0          # 0 off the table, 1 in place
var raised := 1.0         # 1 shows the packs, 0 slides the box up until only its label shows
var packs: Array = []     # PackView, or null once taken
var label := ""
var price := ""
var price_color := Look.INK
var header: BoxPanel
var blink := 0.0

var _screen := Vector2(720, 1280)
var _top := 90.0
var _panel_tall := 180.0
var _between := 132.0      # from one row of packs to the next
var _well := Node2D.new()
var _rows: Array[Node2D] = [Node2D.new(), Node2D.new()]
var _front := Node2D.new()
var _heads := Node2D.new()
var _tilt := Vector2.ZERO


func _init() -> void:
	_well.draw.connect(_draw_well)
	_front.draw.connect(_draw_front)
	for part in [_heads, _well, _rows[0], _rows[1], _front]:
		add_child(part)


func layout(screen: Vector2, top: float) -> void:
	_screen = screen
	_top = top
	_panel_tall = clampf(screen.y * 0.150, 172.0, 225.0)
	_between = clampf(132.0 + (screen.y - 1280.0) * 0.21, 132.0, 176.0)


func lip_top() -> float:
	return _panel_tall - 8.0 + 24.0 + PACK.y + _between - 34.0


func lip_bottom() -> float:
	return position.y + lip_top() + LIP


## The height of the label when the box is out of the way.
func lowered_bottom() -> float:
	return _top + LIP


func slot(index: int) -> Vector2:
	@warning_ignore("integer_division")
	var row := index / COLUMNS
	var step := (_screen.x - 48.0 - 26.0) / COLUMNS
	return Vector2(24.0 + 13.0 + step * (index % COLUMNS + 0.5), _panel_tall - 8.0 + 24.0 + PACK.y * 0.5 + row * _between)


func open_box(which: int, shop: Shop) -> void:
	box = which
	if header:
		header.queue_free()
	header = BoxPanel.new(box)
	header.words = 0.0
	_heads.add_child(header)
	fill(shop)


func fill(shop: Shop) -> void:
	for pack in packs:
		if pack:
			pack.queue_free()
	packs.clear()
	for i in Shop.PACKS:
		if shop.boxes[box]["packs"][i] == null:
			packs.append(null)
			continue
		var pack := PackView.new(box)
		pack.seed = i * 1.7 + box
		seat(pack, i)
		packs.append(pack)
	refresh(shop)


## Stand a pack in its place.
func seat(pack: PackView, index: int) -> void:
	@warning_ignore("integer_division")
	var row := _rows[index / COLUMNS]
	if pack.get_parent():
		pack.reparent(row)
	else:
		row.add_child(pack)
	rest(pack, index, 1.0)


func row_of(index: int) -> Node2D:
	@warning_ignore("integer_division")
	return _rows[index / COLUMNS]


func rest(pack: PackView, index: int, amount: float) -> void:
	var lean := sin(index * 2.7 + box) * 0.022
	pack.position = pack.position.lerp(slot(index), amount)
	pack.rotation = lerp_angle(pack.rotation, lean, amount)
	pack.size = pack.size.lerp(PACK, amount)
	pack.sway = pack.sway * (1.0 - amount)
	pack.height = lerpf(pack.height, 8.0, amount)
	pack.turn = pack.turn * (1.0 - amount)
	pack.wrinkle = lerpf(pack.wrinkle, 0.25, amount)


## Bring the label up to date. Only call it once the player has seen what they pulled.
func refresh(shop: Shop) -> void:
	var fresh := shop.label(box)
	if label != "" and fresh != label:
		blink = 1.0
	label = fresh
	match shop.free_reason(box):
		"free":
			price = "FREE"
			price_color = Look.KEEP
		"found":
			price = "FREE"
			price_color = Look.GOLD
		"ticket":
			price = "FREE PACK" + (" x%d" % shop.tickets[box] if shop.tickets[box] > 1 else "")
			price_color = Look.GOLD
		_:
			price = Catalog.money(Catalog.price(box)) + " A PACK"
			price_color = Look.INK if shop.cents >= Catalog.price(box) else Color("8d95a3")


func pack_at(point: Vector2) -> int:
	var at := point - position
	if at.y > lip_top() + 20.0:
		return -1
	var best := -1
	var near := 1e9
	for i in packs.size():
		if packs[i] == null:
			continue
		var off := (at - slot(i)).abs()
		if off.x < PACK.x * 0.56 and off.y < PACK.y * 0.54:
			# The front row stands in front.
			@warning_ignore("integer_division")
			var rank := off.x - (i / COLUMNS) * 200.0
			if rank < near:
				near = rank
				best = i
	return best


func update(delta: float, tilt: Vector2) -> void:
	visible = shown > 0.005
	if not visible:
		return
	_tilt = tilt
	blink = maxf(0.0, blink - delta * 1.6)
	var ease_in := shown * shown * (3.0 - 2.0 * shown)
	var up := raised * raised * (3.0 - 2.0 * raised)
	position.y = _top - lip_top() * (1.0 - up)
	for part in [_well, _rows[0], _rows[1], _front]:
		part.position.y = (1.0 - ease_in) * 90.0
		part.modulate.a = clampf(shown * 2.0 - 0.4, 0.0, 1.0) * (1.0 if part == _front else clampf(up * 1.6, 0.0, 1.0))
	_heads.modulate.a = clampf(up * 1.6, 0.0, 1.0)
	if header:
		header.tilt = tilt
	_well.queue_redraw()
	_front.queue_redraw()
	for pack in packs:
		if pack and pack.get_parent() in _rows:
			pack.tilt = tilt


func place_header(from: Rect2, amount: float) -> void:
	var goal := Rect2(24, 0, _screen.x - 48, _panel_tall)
	header.position = (from.position - position).lerp(goal.position, amount)
	header.size = from.size.lerp(goal.size, amount)


func _draw_well() -> void:
	var well := Rect2(24, _panel_tall - 10.0, _screen.x - 48.0, lip_top() - _panel_tall + 60.0)
	var accent: Color = Look.ACCENT[box]
	_well.draw_style_box(Look.box(Color(0.018, 0.020, 0.032), 8, Color(accent.darkened(0.35), 0.8), 3), well)
	for i in 14:
		var shade := Color(0, 0, 0, 0.055)
		_well.draw_rect(Rect2(well.position.x + 3, well.position.y + 3, well.size.x - 6, 4.0 + i * 4.0), shade)


func _draw_front() -> void:
	var lip := Rect2(16, lip_top(), _screen.x - 32.0, LIP)
	var accent: Color = Look.ACCENT[box]
	for i in 5:
		_front.draw_style_box(Look.box(Color(0, 0, 0, 0.10), 14 + i * 3), lip.grow_individual(i * 3.0, i * 2.0, i * 3.0, i * 5.0))
	_front.draw_texture_rect(Art.art("lip_" + Catalog.box_id(Catalog.tier(box))), lip, false)
	_front.draw_style_box(Look.box(Color.TRANSPARENT, 5, Color(accent, 0.9), 3), lip)
	var middle := lip.get_center().y
	var tag := 24 + int(blink * 3.0)
	var wide := Look.HEAVY.get_string_size(price, HORIZONTAL_ALIGNMENT_LEFT, -1, 33).x
	var room := lip.size.x - wide - 78.0
	Look.write(_front, Look.LABEL, Vector2(lip.position.x + 24, middle), label, Look.fit(Look.LABEL, label, tag, room), Look.INK.lerp(Look.GOLD, blink), HORIZONTAL_ALIGNMENT_LEFT, 5)
	Look.write(_front, Look.HEAVY, Vector2(lip.end.x - 24, middle), price, 33, price_color, HORIZONTAL_ALIGNMENT_RIGHT, 6)

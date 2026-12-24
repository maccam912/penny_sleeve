class_name ShelfView
extends Node2D
## Five boxes at a time. Both the shelf and the binder use the same tabs.

const EDGE := 24.0
const GROUPS := ["CLASSICS", "STORMLANDS", "FAR SKIES"]
const DEFAULT_GROUP := 1
const TAB_HEIGHT := 72.0

var panels: Array[BoxPanel] = []
var group := DEFAULT_GROUP
var shown := 1.0
var pressed := -1
## The box that is on its way to the tray, and hides here.
var leaving := -1

var _screen := Vector2(720, 1280)
var _top := 0.0
var _homes: Array[Rect2] = []
var _previous: Array[BoxPanel] = []
var _slide := 0.0
var _duel_note := ""
var _ready_to_duel := false


func _init() -> void:
	_homes.resize(Catalog.GROUP_SIZE)
	select_group(DEFAULT_GROUP, false)


func layout(screen: Vector2, top: float) -> void:
	_screen = screen
	_top = top
	top += TAB_HEIGHT + 10.0
	var foot := screen.y - 222.0
	var count := Catalog.GROUP_SIZE
	var gap := 10.0
	var tall := minf(225.0, (foot - top - gap * (count - 1)) / count)
	gap = minf(34.0, (foot - top - tall * count) / (count - 1))
	for i in count:
		_homes[i] = Rect2(EDGE, top + i * (tall + gap), screen.x - EDGE * 2, tall)


func home(box: int) -> Rect2:
	return _homes[Catalog.tier(box)]


static func tab_rect(screen: Vector2, top: float, which: int) -> Rect2:
	var width := (screen.x - 2 * EDGE) / GROUPS.size()
	return Rect2(EDGE + which * width, top, width, TAB_HEIGHT)


func group_rect(which: int) -> Rect2:
	return tab_rect(_screen, _top, which)


func group_at(point: Vector2) -> int:
	for i in GROUPS.size():
		if group_rect(i).has_point(point):
			return i
	return -1


func duel_rect() -> Rect2:
	return Rect2(_screen.x * 0.5 - 136, _screen.y - 132, 272, 98)


func select_group(which: int, animate := true) -> void:
	if which == group and not panels.is_empty():
		return
	_clear_previous()
	_previous = panels
	panels = []
	_slide = signf(which - group) if animate else 0.0
	group = which
	pressed = -1
	for tier in Catalog.GROUP_SIZE:
		var panel := BoxPanel.new(group * Catalog.GROUP_SIZE + tier)
		panels.append(panel)
		add_child(panel)
	if not animate:
		_clear_previous()


func _clear_previous() -> void:
	for panel in _previous:
		panel.queue_free()
	_previous.clear()


func refresh(shop: Shop) -> void:
	var tries := Duel.tries(shop)
	_ready_to_duel = tries > 0
	_duel_note = "%d READY" % tries if _ready_to_duel else "PRACTICE"
	for panel in panels:
		panel.label = shop.label(panel.box)
		match shop.free_reason(panel.box):
			"free", "found":
				panel.price = "FREE"
				panel.price_color = Look.KEEP
			"ticket":
				panel.price = "%d FREE PACK%s" % [shop.tickets[panel.box], "" if shop.tickets[panel.box] == 1 else "S"]
				panel.price_color = Look.GOLD
			_:
				panel.price = Catalog.money(Catalog.price(panel.box))
				panel.price_color = Look.INK if shop.cents >= Catalog.price(panel.box) else Color("8d95a3")


func box_at(point: Vector2) -> int:
	for panel in panels:
		if home(panel.box).has_point(point):
			return panel.box
	return -1


func update(delta: float, tilt: Vector2) -> void:
	visible = shown > 0.005
	if not visible:
		return
	_slide = move_toward(_slide, 0.0, delta * 3.9)
	if _slide == 0.0 and not _previous.is_empty():
		_clear_previous()
	var offset := signf(_slide) * smoothstep(0.0, 1.0, absf(_slide)) * _screen.x
	for i in panels.size():
		var panel := panels[i]
		# They leave to alternate sides, the lower ones a moment later.
		var late := clampf(shown * 1.5 - i * 0.1, 0.0, 1.0)
		var away := 1.0 - late * late * (3.0 - 2.0 * late)
		panel.position = _homes[i].position + Vector2(offset + (_screen.x if i % 2 else -_screen.x) * away, 0)
		panel.size = _homes[i].size
		# The two-line titles are anchored at the bottom. Keep their tops on short screens.
		panel.size.y = maxf(180.0, panel.size.y)
		panel.scale.y = _homes[i].size.y / panel.size.y
		panel.tilt = tilt + Vector2(0, (i - 2) * 0.12)
		panel.press = lerpf(panel.press, 1.0 if pressed == panel.box else 0.0, 1.0 - exp(-delta * 20.0))
		panel.visible = panel.box != leaving
		if not _previous.is_empty():
			_previous[i].position.x = _homes[i].position.x + offset - signf(offset) * _screen.x
	queue_redraw()


static func draw_groups(canvas: CanvasItem, screen: Vector2, top: float, active: int, alpha := 1.0) -> void:
	var bar := Rect2(EDGE, top, screen.x - EDGE * 2, TAB_HEIGHT)
	canvas.draw_style_box(Look.box(Color(Look.NIGHT, 0.9 * alpha), 18, Color(Look.COPPER, 0.26 * alpha), 2), bar)
	for i in GROUPS.size():
		var tab := tab_rect(screen, top, i)
		if i == active:
			canvas.draw_style_box(Look.box(Color(Color("523423"), alpha), 14, Color(Look.COPPER, alpha), 2), tab.grow(-4))
		var ink := Color("ffd8a9") if i == active else Color("c7c8d0")
		Look.write(canvas, Look.LABEL, tab.get_center(), GROUPS[i], 30, Color(ink, alpha))


func _draw() -> void:
	draw_groups(self, _screen, _top, group, shown)
	var area := duel_rect()
	var ink := Look.GOLD if _ready_to_duel else Look.COPPER
	draw_style_box(Look.box(Color(Look.NIGHT, 0.95 * shown), 24, Color(ink, 0.8 * shown), 2), area)
	var middle := area.get_center()
	# Two crossed blades cut into the brass.
	for side: int in [-1, 1]:
		draw_set_transform(middle - Vector2(80, 0), side * PI / 4)
		draw_colored_polygon(PackedVector2Array([Vector2(0, -37), Vector2(5, -26), Vector2(4, 13),
			Vector2(-4, 13), Vector2(-5, -26)]), Color(ink, shown))
		draw_line(Vector2(-12, 15), Vector2(12, 15), Color(ink, shown), 5, true)
		draw_line(Vector2(0, 15), Vector2(0, 31), Color(ink, shown), 5, true)
	draw_set_transform(Vector2.ZERO)
	Look.write(self, Look.HEAVY, middle + Vector2(26, -14), "DUEL", 42, Color(Look.INK, shown))
	Look.write(self, Look.LABEL, middle + Vector2(26, 23), _duel_note, 23, Color(ink, shown))

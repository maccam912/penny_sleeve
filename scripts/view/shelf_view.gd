class_name ShelfView
extends Node2D
## All five boxes, out on the table at once.

const EDGE := 24.0

var panels: Array[BoxPanel] = []
var shown := 1.0
var pressed := -1
## The box that is on its way to the tray, and hides here.
var leaving := -1

var _homes: Array[Rect2] = []


func _init() -> void:
	for box in Catalog.box_count():
		var panel := BoxPanel.new(box)
		panels.append(panel)
		add_child(panel)
		_homes.append(Rect2())


func layout(screen: Vector2, top: float) -> void:
	var foot := screen.y - 226.0
	var count := panels.size()
	var gap := 14.0
	var tall := minf(225.0, (foot - top - gap * (count - 1)) / count)
	gap = minf(34.0, (foot - top - tall * count) / (count - 1))
	for i in count:
		_homes[i] = Rect2(EDGE, top + i * (tall + gap), screen.x - EDGE * 2, tall)


func home(box: int) -> Rect2:
	return _homes[box]


func refresh(shop: Shop) -> void:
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
	for i in panels.size():
		if _homes[i].has_point(point):
			return i
	return -1


func update(delta: float, tilt: Vector2) -> void:
	visible = shown > 0.005
	for i in panels.size():
		var panel := panels[i]
		# They leave to alternate sides, the lower ones a moment later.
		var late := clampf(shown * 1.5 - i * 0.1, 0.0, 1.0)
		var away := 1.0 - late * late * (3.0 - 2.0 * late)
		panel.position = _homes[i].position + Vector2((760.0 if i % 2 else -760.0) * away, 0)
		panel.size = _homes[i].size
		panel.tilt = tilt + Vector2(0, (i - 2) * 0.12)
		panel.press = lerpf(panel.press, 1.0 if pressed == i else 0.0, 1.0 - exp(-delta * 20.0))
		panel.visible = i != leaving

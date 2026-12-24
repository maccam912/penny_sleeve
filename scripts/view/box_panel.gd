class_name BoxPanel
extends Node2D
## The front of a display box: layered artwork, what is left inside and what a pack costs.

const HEIGHT := 235.0

var box := 0
var size := Vector2(672, 225)
var tilt := Vector2.ZERO
var press := 0.0
var dim := 1.0
var words := 1.0        # how visible the label and price are
var label := ""
var price := ""
var price_color := Look.INK

var _picture: ShaderMaterial
var _text := Node2D.new()


func _init(which: int) -> void:
	box = which
	_picture = Art.material("panel")
	for layer in ["scene", "hero", "title"]:
		# Let the material release these large textures when its shelf leaves.
		_picture.set_shader_parameter(layer, load("res://assets/art/panel_%s_%s.webp" % [Catalog.box_id(box), layer]))
	_picture.set_shader_parameter("accent", Look.ACCENT[box])
	add_child(SheetMesh.node(1, 1, _picture))
	_text.draw.connect(_draw_text)
	add_child(_text)


func rect() -> Rect2:
	return Rect2(position, size)


func _process(_delta: float) -> void:
	_picture.set_shader_parameter("panel_size", size)
	_picture.set_shader_parameter("tilt", tilt)
	_picture.set_shader_parameter("press", press)
	_picture.set_shader_parameter("dim", dim)
	_picture.set_shader_parameter("lift", 30.0 * words)
	_text.modulate = Color(dim, dim, dim, words)
	_text.queue_redraw()


func _draw_text() -> void:
	if words <= 0.01:
		return
	Look.write(_text, Look.LABEL, Vector2(28, size.y - 27), label, 24, Color("d5dbe6"), HORIZONTAL_ALIGNMENT_LEFT, 6)
	var letters := 38
	var wide := Look.HEAVY.get_string_size(price, HORIZONTAL_ALIGNMENT_LEFT, -1, letters).x + 34
	var tag := Rect2(size.x - wide - 16, 16, wide, 52)
	_text.draw_style_box(Look.box(Color(0.02, 0.025, 0.04, 0.82), 14, Color(price_color, 0.7), 2), tag)
	Look.write(_text, Look.HEAVY, tag.get_center(), price, letters, price_color)

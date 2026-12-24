class_name CardView
extends Node2D
## One card. Set turn, tilt and height and it draws itself; it never moves on its own.

const SIZE := Vector2(480, 672)

var card := -1
var size := SIZE
## Pitch and yaw in radians. A yaw of PI shows the back.
var turn := Vector2.ZERO
var tilt := Vector2.ZERO
var light_shift := Vector2.ZERO
var curl := 0.0
## How far off the table it is, which moves and softens its shadow.
var height := 10.0
var dim := 1.0
var flash := 0.0
var shadow_strength := 0.55
## How far the penny sleeve has slid on, 0 to 1.
var sleeve := 0.0
var sticker := 0.0
var price := ""

var _face: ShaderMaterial
var _shade: ShaderMaterial
var _shadow: MeshInstance2D
var _mesh: MeshInstance2D
var _over: Node2D


func _init(which := -1) -> void:
	_shade = Art.material("shadow")
	_shadow = SheetMesh.node(1, 1, _shade)
	add_child(_shadow)
	_face = Art.material("card")
	_mesh = SheetMesh.node(10, 14, _face)
	add_child(_mesh)
	_over = Node2D.new()
	_over.draw.connect(_draw_over)
	add_child(_over)
	_face.set_shader_parameter("reverse", Art.art("back"))
	if which >= 0:
		show_card(which)


func show_card(which: int) -> void:
	card = which
	var files := Art.card_files(card)
	for key: String in files:
		_face.set_shader_parameter(key, Art.fetch(files[key]))
	var rarity := Catalog.rarity(card)
	_face.set_shader_parameter("rarity", rarity)
	_face.set_shader_parameter("illustration", Catalog.set_of(card) >= Catalog.GROUP_SIZE)
	if Catalog.is_extra(card):
		_face.set_shader_parameter("edition", Art.art("edition_" + Art.PRINTS[rarity - Catalog.Rarity.MISPRINT]))
	_face.set_shader_parameter("frame", Art.texture("res://assets/cards/frame_%s.webp" % Art.FRAMES[rarity]))
	_face.set_shader_parameter("foil", Art.map("foil_" + Catalog.box_id(Catalog.tier(Catalog.set_of(card)))))
	apply()


func _process(_delta: float) -> void:
	if is_visible_in_tree():
		apply()


func apply() -> void:
	_face.set_shader_parameter("card_size", size)
	_face.set_shader_parameter("turn", turn)
	# Leaning the card moves the light on it as well as leaning the phone does.
	_face.set_shader_parameter("tilt", (tilt + Vector2(turn.y, -turn.x) * 1.5).limit_length(1.6))
	_face.set_shader_parameter("light_shift", light_shift)
	_face.set_shader_parameter("curl", curl)
	_face.set_shader_parameter("dim", dim)
	_face.set_shader_parameter("flash", flash)
	var narrow := Vector2(maxf(0.04, absf(cos(turn.y))), maxf(0.04, absf(cos(turn.x))))
	_shade.set_shader_parameter("half_size", size * 0.5 * narrow)
	_shade.set_shader_parameter("blur", 10.0 + height * 0.55)
	_shadow.position = Vector2(height * 0.10, height * 0.42 + 3.0).rotated(-global_rotation)
	_shadow.modulate.a = shadow_strength * clampf(1.15 - height * 0.004, 0.35, 1.0)
	_over.visible = sleeve > 0.0 or sticker > 0.0
	if _over.visible:
		_over.queue_redraw()


func _draw_over() -> void:
	if sleeve > 0.0:
		var wide := size * Vector2(800.0 / 750.0, 1110.0 / 1050.0)
		_over.draw_texture_rect(Art.art("sleeve"), Rect2(-wide * 0.5 + Vector2(0, (1.0 - sleeve) * wide.y), wide), false)
	if sticker > 0.0:
		var pop := 1.0 + (1.0 - sticker) * 1.3
		var tag := Vector2(200, 120) * size.x / SIZE.x * pop
		_over.draw_set_transform(Vector2(size.x * 0.14, -size.y * 0.20), -0.16, Vector2.ONE * (tag.x / 200.0))
		var ink := Color(0.16, 0.06, 0.02, sticker)
		_over.draw_texture_rect(Art.art("sticker"), Rect2(-100, -60, 200, 120), false, Color(1, 1, 1, sticker))
		var letters := 46
		while Look.HEAVY.get_string_size(price, HORIZONTAL_ALIGNMENT_LEFT, -1, letters).x > 164:
			letters -= 2
		_over.draw_string(Look.HEAVY, Vector2(-90, 18), price, HORIZONTAL_ALIGNMENT_CENTER, 180, letters, ink)


## Is a point, given in the parent's space, on the card?
func contains(point: Vector2, slack := 0.0) -> bool:
	var local := transform.affine_inverse() * point
	return absf(local.x) <= size.x * 0.5 + slack and absf(local.y) <= size.y * 0.5 + slack

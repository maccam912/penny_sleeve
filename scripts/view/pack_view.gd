class_name PackView
extends Node2D
## A foil wrapper. It knows how it has been torn, and draws its parts so cards can sit inside.

const SIZE := Vector2(400, 600)
const COLUMNS := 41
const TOP := 0.035
const LOWEST := 0.30
## Tear this much of the way across and the last bit gives.
const ENOUGH := 0.95

var box := 0
var size := SIZE
var turn := Vector2.ZERO
var tilt := Vector2.ZERO
var sway := Vector2.ZERO
var grab := Vector2(0.5, 0.2)
var height := 10.0
var wrinkle := 0.35
var crumple := 0.0
var empty := 0.0
var dim := 1.0
var pull := 0.0
var opened := false
var seed := 0.0
## Cards go in here, between the two walls of the wrapper.
var inside := Node2D.new()

var _line := PackedFloat32Array()
var _from := 2.0
var _to := -2.0
var _front := _part(0)
var _strip := _part(1)
var _back := _part(2)
var _shade := Art.material("shadow")
var _shadow: MeshInstance2D
var _last := Vector2.INF


func _init(which := 0) -> void:
	box = which
	seed = randf() * 10.0
	_line.resize(COLUMNS)
	_line.fill(0.11)
	_shadow = SheetMesh.node(1, 1, _shade)
	add_child(_shadow)
	for part in [_back, inside, _front, _strip]:
		add_child(part)
	_back.visible = false
	_strip.visible = false
	var wrapper := load("res://assets/art/pack_%s.webp" % Catalog.box_id(box))
	for part: MeshInstance2D in [_front, _strip, _back]:
		part.material.set_shader_parameter("print_tex", wrapper)
		part.material.set_shader_parameter("crease", Art.map("crease"))
		part.material.set_shader_parameter("seed", seed)
	apply()


static func _part(number: int) -> MeshInstance2D:
	var material := Art.material("pack")
	material.set_shader_parameter("part", number)
	return SheetMesh.node(26, 40, material)


func _process(_delta: float) -> void:
	if is_visible_in_tree():
		apply()


func apply() -> void:
	for part: MeshInstance2D in [_front, _strip, _back]:
		if not part.visible:
			continue
		var m: ShaderMaterial = part.material
		m.set_shader_parameter("pack_size", size)
		m.set_shader_parameter("turn", turn)
		m.set_shader_parameter("light", tilt)
		m.set_shader_parameter("sway", sway)
		m.set_shader_parameter("grab", grab)
		m.set_shader_parameter("wrinkle", wrinkle)
		m.set_shader_parameter("crumple", crumple)
		m.set_shader_parameter("empty", empty)
		m.set_shader_parameter("dim", dim)
		m.set_shader_parameter("pull", pull)
		m.set_shader_parameter("tear", _line)
		m.set_shader_parameter("torn", Vector2(_from, _to))
	# Nothing is left above the tear to throw a shadow.
	var gone := mouth() * size.y if opened else 0.0
	_shade.set_shader_parameter("half_size", (size - Vector2(0, gone)) * 0.5 * (1.0 - crumple * 0.6))
	_shade.set_shader_parameter("blur", 9.0 + height * 0.55)
	_shadow.position = Vector2(height * 0.10, height * 0.42 + 3.0).rotated(-global_rotation) + Vector2(0, gone * 0.5)
	_shadow.modulate.a = 0.55 * clampf(1.15 - height * 0.004, 0.3, 1.0) * modulate.a


# --- Tearing -----------------------------------------------------------------------

func torn_amount() -> float:
	return clampf(_to - _from, 0.0, 1.0)


func torn_span() -> Vector2:
	return Vector2(_from, _to)


func local_uv(point: Vector2) -> Vector2:
	return (transform.affine_inverse() * point) / size + Vector2(0.5, 0.5)


func stop_tearing() -> void:
	_last = Vector2.INF


## Follow the thumb. Points are in 0 to 1 across the wrapper. The foil only rips where the
## thumb has been, joined to what is already torn, and as crooked as it was pulled.
## Returns how much further across it tore.
func tear_to(uv: Vector2) -> float:
	var before := torn_amount()
	if _last != Vector2.INF:
		var steps := maxi(1, ceili(absf(uv.x - _last.x) * COLUMNS * 2.0))
		for i in range(1, steps + 1):
			_rip(_last.lerp(uv, float(i) / steps))
	elif uv.x > -0.02 and uv.x < 1.02:
		_rip(uv)
	_last = uv
	if torn_amount() > 0.0:
		_strip.visible = true
		_back.visible = true
	if torn_amount() >= ENOUGH and not opened:
		_finish()
	return maxf(0.0, torn_amount() - before)


func _rip(at: Vector2) -> void:
	if at.y > 0.52 or at.y < -0.25:
		return
	var x := clampf(at.x, 0.0, 1.0)
	var y := clampf(at.y, TOP, LOWEST)
	if _to < _from:
		# A rip starts at whichever edge the thumb came in from, or where it first pressed.
		_from = x
		_to = x
		_line.fill(y)
		return
	if x > _to:
		_carve(_to, x, y)
		_to = x
	elif x < _from:
		_carve(_from, x, y)
		_from = x


func _carve(start: float, end: float, y: float) -> void:
	var a := roundi(start * (COLUMNS - 1))
	var b := roundi(end * (COLUMNS - 1))
	var way := signi(b - a)
	if way == 0:
		return
	var from := _line[a]
	for i in range(a + way, b + way, way):
		# Foil resists a sudden corner, so the line eases toward the thumb.
		from = lerpf(from, y, 0.45)
		_line[i] = from
	# Whatever is still ahead starts from here.
	for i in (range(b + 1, COLUMNS) if way > 0 else range(0, b)):
		_line[i] = from


func _finish() -> void:
	_from = 0.0
	_to = 1.0
	opened = true


## Take the torn strip away as its own piece, in the same place.
func take_strip() -> PackView:
	var piece := PackView.new(box)
	piece.seed = seed
	piece.transform = transform
	piece.size = size
	piece._line = _line.duplicate()
	piece._from = 0.0
	piece._to = 1.0
	piece._front.visible = false
	piece._strip.visible = true
	piece._shadow.visible = false
	piece.wrinkle = wrinkle + 0.3
	_strip.visible = false
	return piece


## The middle of the tear, for things that belong at the mouth of the pack.
func mouth() -> float:
	return _line[COLUMNS / 2]


## Rip it open at once, for picking up a saved game.
func open_now() -> void:
	_finish()
	_back.visible = true
	_strip.visible = false

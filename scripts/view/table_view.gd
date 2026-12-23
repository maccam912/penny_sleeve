class_name TableView
extends Node2D
## The tabletop and everything left lying on it: wrappers, torn strips, the jar and the binder.

const MOST_LITTER := 90
const MOST_STRIPS := 9

var screen := Vector2(720, 1280)
var tilt := Vector2.ZERO
var litter: Array[int] = []
var jar_count := 0
var jar_shown := 0
var props := Node2D.new()
var props_alpha := 1.0
var sweep := -1.0
var sweep_color := Color.WHITE
var dim := 1.0

var _ground: ShaderMaterial
var _mess := Node2D.new()
var _strips := Node2D.new()
var _bump := {"jar": 0.0, "binder": 0.0}
var _surface := "shelf"
var _blend := 0.0
var _glow := Color("806040")
var _dust := CPUParticles2D.new()


func _init() -> void:
	_ground = Art.material("table")
	_ground.set_shader_parameter("surface", Art.art("table_shelf"))
	_ground.set_shader_parameter("surface_next", Art.art("table_shelf"))
	add_child(SheetMesh.node(1, 1, _ground))
	_mess.draw.connect(_draw_mess)
	add_child(_mess)
	add_child(_strips)
	props.draw.connect(_draw_props)
	_dust.amount = 26
	_dust.lifetime = 9.0
	_dust.preprocess = 9.0
	_dust.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_dust.gravity = Vector2(0, -3)
	_dust.direction = Vector2(1, -0.4)
	_dust.spread = 70.0
	_dust.initial_velocity_min = 4.0
	_dust.initial_velocity_max = 16.0
	_dust.scale_amount_min = 1.0
	_dust.scale_amount_max = 2.6
	_dust.color = Color(1, 0.95, 0.85, 0.30)
	var fade := Gradient.new()
	fade.offsets = [0.0, 0.3, 0.7, 1.0]
	fade.colors = [Color(1, 1, 1, 0), Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)]
	_dust.color_ramp = fade
	add_child(_dust)


func layout(size: Vector2) -> void:
	screen = size
	_ground.set_shader_parameter("screen", size)
	_dust.position = size * 0.5
	_dust.emission_rect_extents = size * 0.5
	_mess.queue_redraw()


## Swap the surface under everything. An empty name is the shelf.
func set_surface(name: String, glow: Color) -> void:
	_glow = glow
	if name == _surface:
		return
	_ground.set_shader_parameter("surface", Art.art("table_" + _surface))
	_ground.set_shader_parameter("surface_next", Art.art("table_" + name))
	_surface = name
	_blend = 0.0


func jar_mouth() -> Vector2:
	return Vector2(84, screen.y - 168)


func binder_spot() -> Vector2:
	return Vector2(screen.x - 78, screen.y - 96)


func binder_rect() -> Rect2:
	return Rect2(screen.x - 160, screen.y - 190, 160, 190)


func bump(which: String) -> void:
	_bump[which] = 1.0


func _process(delta: float) -> void:
	_blend = minf(1.0, _blend + delta * 2.6)
	_ground.set_shader_parameter("blend", _blend)
	_ground.set_shader_parameter("tilt", tilt)
	_ground.set_shader_parameter("glow", _glow)
	_ground.set_shader_parameter("dim", dim)
	_ground.set_shader_parameter("sweep", sweep)
	_ground.set_shader_parameter("sweep_color", sweep_color)
	for key: String in _bump:
		_bump[key] = maxf(0.0, _bump[key] - delta * 3.4)
	_mess.modulate = Color(dim, dim, dim)
	_strips.modulate = Color(dim, dim, dim)
	props.modulate = Color(dim, dim, dim, props_alpha)
	props.visible = props_alpha > 0.01
	props.queue_redraw()


# --- The mess ------------------------------------------------------------------------

## Where the nth wrapper came to rest. The same every time, so it never needs saving.
func litter_spot(number: int) -> Vector2:
	var pick := RandomNumberGenerator.new()
	pick.seed = number * 7919 + 13
	# Along the sides and the foot of the table, clear of the middle.
	var place := pick.randf()
	if place < 0.38:
		return Vector2(pick.randfn(46, 36), pick.randf_range(0.36, 0.84) * screen.y)
	if place < 0.76:
		return Vector2(screen.x - pick.randfn(46, 36), pick.randf_range(0.36, 0.84) * screen.y)
	return Vector2(pick.randf_range(0.26, 0.74) * screen.x, screen.y - pick.randfn(24, 26))


func add_litter(box: int) -> void:
	litter.append(box)
	if litter.size() > MOST_LITTER:
		litter.pop_front()
	_mess.queue_redraw()


func _draw_mess() -> void:
	var sheet := Art.map("litter")
	for i in litter.size():
		var pick := RandomNumberGenerator.new()
		pick.seed = i * 104729 + 5
		var cell := Rect2(litter[i] * 220, pick.randi_range(0, 2) * 220, 220, 220)
		var wide := pick.randf_range(92, 128)
		var turn := pick.randf_range(0, TAU)
		var at := litter_spot(i)
		_mess.draw_set_transform(at + Vector2(5, 12), turn, Vector2.ONE)
		_mess.draw_texture_rect_region(sheet, Rect2(-wide * 0.54, -wide * 0.54, wide * 1.08, wide * 1.08), cell, Color(0, 0, 0, 0.42))
		_mess.draw_set_transform(at, turn, Vector2.ONE)
		var shade := 0.62 + 0.25 * float(i) / maxf(1.0, litter.size())
		_mess.draw_texture_rect_region(sheet, Rect2(-wide * 0.5, -wide * 0.5, wide, wide), cell, Color(shade, shade, shade))


## The torn top of a wrapper stays where it was dropped.
func add_strip(strip: PackView) -> void:
	strip.reparent(_strips)
	strip.dim = 0.62
	strip.height = 2.0
	strip.apply()
	strip.set_process(false)
	while _strips.get_child_count() > MOST_STRIPS:
		var old := _strips.get_child(0)
		_strips.remove_child(old)
		old.queue_free()


func clear_mess() -> void:
	litter.clear()
	for strip in _strips.get_children():
		strip.queue_free()
	_mess.queue_redraw()


# --- The jar and the binder --------------------------------------------------------------

func _draw_props() -> void:
	var level := clampi(ceili(jar_shown / 8.0), 0, 5)
	var hop: float = sin(_bump["jar"] * PI) * 7.0
	var jar := Rect2(4, screen.y - 226 - hop, 168, 214)
	props.draw_texture_rect(_soft(), Rect2(6, screen.y - 66, 176, 60), false, Color(0, 0, 0, 0.75))
	props.draw_texture_rect(Art.art("jar_%d" % level), jar, false)
	Look.write(props, Look.LABEL, Vector2(84, screen.y - 22), "%d / %d" % [jar_shown, Shop.JAR_SIZE], 23, Look.INK, HORIZONTAL_ALIGNMENT_CENTER, 7)
	hop = sin(_bump["binder"] * PI) * 9.0
	var book := Rect2(screen.x - 184, screen.y - 214 - hop, 200, 221)
	props.draw_texture_rect(_soft(), Rect2(screen.x - 166, screen.y - 66, 164, 54), false, Color(0, 0, 0, 0.75))
	props.draw_texture_rect(Art.art("binder_shut"), book, false)
	Look.write(props, Look.LABEL, Vector2(screen.x - 82, screen.y - 22), "BINDER", 21, Look.INK, HORIZONTAL_ALIGNMENT_CENTER, 7)


static var _blob: GradientTexture2D

static func _soft() -> Texture2D:
	if _blob == null:
		var fade := Gradient.new()
		fade.colors = [Color.WHITE, Color(1, 1, 1, 0)]
		_blob = GradientTexture2D.new()
		_blob.gradient = fade
		_blob.fill = GradientTexture2D.FILL_RADIAL
		_blob.fill_from = Vector2(0.5, 0.5)
		_blob.fill_to = Vector2(1.0, 0.5)
	return _blob

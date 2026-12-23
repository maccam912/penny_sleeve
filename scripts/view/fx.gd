class_name Fx
extends Node2D
## Light, glitter and coins. The room layer sits behind the cards and the spark layer in front.

var room := Node2D.new()
var spark := Node2D.new()
var screen := Vector2(720, 1280)
var gentle := false
var dark := 0.0            # how far the room lights are down
var backdrop := 0.0        # how strongly the card's setting fills the room
var white := 0.0
var shake := 0.0
var tilt := Vector2.ZERO

var _veil := ColorRect.new()
var _wall := TextureRect.new()
var _rays: ShaderMaterial
var _rays_node := ColorRect.new()
var _rays_power := 0.0
var _rays_goal := 0.0
var _spin := 0.0
var _flash := ColorRect.new()
var _coins: Array = []
var _bits: Array = []
var _glints: Array = []
var _draw_layer := Node2D.new()


func _init() -> void:
	_wall.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_wall.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_wall.modulate.a = 0.0
	_veil.color = Color(0.01, 0.012, 0.02, 0.0)
	_rays = Art.material("rays")
	_rays_node.material = _rays
	_rays_node.size = Vector2(1700, 1700)
	for part in [_veil, _wall, _rays_node]:
		part.mouse_filter = Control.MOUSE_FILTER_IGNORE
		room.add_child(part)
	_flash.color = Color(1, 1, 1, 0)
	_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_draw_layer.draw.connect(_draw_sparks)
	var glow := CanvasItemMaterial.new()
	glow.blend_mode = CanvasItemMaterial.BLEND_MODE_MIX
	_draw_layer.material = glow
	spark.add_child(_draw_layer)
	spark.add_child(_flash)


func layout(size: Vector2) -> void:
	screen = size
	for part: Control in [_veil, _wall, _flash]:
		part.size = size + Vector2(120, 120)
		part.position = Vector2(-60, -60)


## Fill the room with a card's own setting, out of focus.
func show_wall(card: int) -> void:
	_wall.texture = Art.fetch(Art.card_files(card)["backdrop"])


func rays(at: Vector2, tint: Color, power: float, beams := 1.0) -> void:
	_rays_node.position = at - _rays_node.size * 0.5
	if power > 0.0:
		_rays.set_shader_parameter("tint", tint)
		_rays.set_shader_parameter("beams", beams)
	_rays_goal = power


func ray_burst(power: float) -> void:
	_rays_power = power


func calm() -> void:
	dark = 0.0
	backdrop = 0.0
	_rays_goal = 0.0


func flash(strength: float) -> void:
	white = maxf(white, strength * (0.35 if gentle else 1.0))


func quake(strength: float) -> void:
	if not gentle:
		shake = maxf(shake, strength)


func update(delta: float) -> void:
	_veil.color.a = lerpf(_veil.color.a, dark, 1.0 - exp(-delta * 9.0))
	_wall.modulate.a = lerpf(_wall.modulate.a, backdrop, 1.0 - exp(-delta * 5.0))
	_wall.visible = _wall.modulate.a > 0.01
	var swell := 1.16
	_wall.pivot_offset = _wall.size * 0.5
	_wall.scale = Vector2.ONE * swell
	_wall.position = Vector2(-60, -60) - tilt * 34.0
	_rays_power = lerpf(_rays_power, _rays_goal, 1.0 - exp(-delta * 4.0))
	_rays_node.visible = _rays_power > 0.01
	_spin += delta * (0.12 if gentle else 0.35)
	_rays.set_shader_parameter("power", _rays_power)
	_rays.set_shader_parameter("spin", _spin)
	white = maxf(0.0, white - delta * 2.4)
	_flash.color.a = white * white
	_flash.visible = white > 0.01
	shake = maxf(0.0, shake - delta * 34.0)
	_step_sparks(delta)


func shake_offset() -> Vector2:
	return Vector2(randf_range(-1, 1), randf_range(-1, 1)) * shake


# --- Loose pieces ------------------------------------------------------------------------

## Coins jump out of a sold card and into the money.
func coins(from: Vector2, to: Vector2, count: int) -> void:
	for i in count:
		_coins.append({"from": from + Vector2(randf_range(-70, 70), randf_range(-60, 60)), "to": to, "age": -i * 0.035,
			"arc": randf_range(-190, 190), "spin": randf_range(7, 15), "life": randf_range(0.42, 0.58)})


## Scraps of foil, or confetti for Gold.
func bits(from: Vector2, count: int, colors: Array, force: float, up := 0.3) -> void:
	for i in count:
		var way := Vector2.from_angle(randf() * TAU) * randf_range(0.25, 1.0) * force
		way.y -= force * up
		_bits.append({"at": from, "go": way, "turn": randf() * TAU, "spin": randf_range(-12, 12), "age": 0.0,
			"life": randf_range(0.5, 1.0) * (1.0 + force * 0.0012), "size": randf_range(3, 8), "color": colors.pick_random(), "flip": randf() * TAU})
	if _bits.size() > 260:
		_bits = _bits.slice(_bits.size() - 260)


## One bright point, for an instant.
func glint(at: Vector2, size := 60.0, color := Color(0.9, 0.96, 1.0), life := 0.28) -> void:
	_glints.append({"at": at, "size": size, "color": color, "age": 0.0, "life": life})


func _step_sparks(delta: float) -> void:
	if _coins.is_empty() and _bits.is_empty() and _glints.is_empty():
		if _draw_layer.visible:
			_draw_layer.visible = false
		return
	_draw_layer.visible = true
	for coin: Dictionary in _coins:
		coin["age"] += delta
	_coins = _coins.filter(func(c: Dictionary) -> bool: return c["age"] < c["life"])
	for bit: Dictionary in _bits:
		bit["age"] += delta
		bit["go"] = bit["go"] * exp(-delta * 2.2) + Vector2(0, 900 * delta)
		bit["at"] += bit["go"] * delta
		bit["turn"] += bit["spin"] * delta
	_bits = _bits.filter(func(b: Dictionary) -> bool: return b["age"] < b["life"])
	for one: Dictionary in _glints:
		one["age"] += delta
	_glints = _glints.filter(func(g: Dictionary) -> bool: return g["age"] < g["life"])
	_draw_layer.queue_redraw()


func _draw_sparks() -> void:
	for bit: Dictionary in _bits:
		var left := 1.0 - float(bit["age"]) / float(bit["life"])
		var thin := absf(cos(bit["flip"] + bit["age"] * 11.0)) * 0.8 + 0.2
		var size: float = bit["size"]
		_draw_layer.draw_set_transform(bit["at"], bit["turn"], Vector2(1, thin))
		_draw_layer.draw_rect(Rect2(-size * 0.5, -size * 0.8, size, size * 1.6), Color(bit["color"] * (0.6 + 0.6 * thin), minf(1.0, left * 3.0)))
	_draw_layer.draw_set_transform(Vector2.ZERO)
	var sheet := Art.art("coin")
	for coin: Dictionary in _coins:
		if coin["age"] < 0.0:
			continue
		var t: float = coin["age"] / coin["life"]
		var e := t * t * (3.0 - 2.0 * t)
		var at: Vector2 = coin["from"].lerp(coin["to"], e) + Vector2(coin["arc"], -120) * sin(t * PI) * 0.7
		var frame := posmod(int(coin["age"] * coin["spin"] * 5.0), 8)
		var size := lerpf(66, 38, t)
		_draw_layer.draw_texture_rect_region(sheet, Rect2(at - Vector2.ONE * size * 0.5, Vector2.ONE * size), Rect2(frame * 128, 0, 128, 128))
	for one: Dictionary in _glints:
		var t: float = one["age"] / one["life"]
		var size: float = one["size"] * sin(t * PI)
		if size < 1.0:
			continue
		var color := Color(one["color"], sin(t * PI))
		for k in 4:
			var way := Vector2.from_angle(k * PI * 0.5 + 0.2)
			var side := way.orthogonal() * size * 0.07
			_draw_layer.draw_colored_polygon(PackedVector2Array([one["at"] - side, one["at"] + way * size, one["at"] + side]), color)
		_draw_layer.draw_circle(one["at"], size * 0.13, color)

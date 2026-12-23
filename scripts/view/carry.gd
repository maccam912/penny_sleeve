class_name Carry
extends RefCounted
## A pack hanging from a thumb. Heavy ones trail behind, hang lower and swing slower.

var pack: PackView
var heft := 0.0          # 0 is the lightest pack there is, 1 the heaviest
var finger := Vector2.ZERO
var size := PackView.SIZE

var _pivot := Vector2.ZERO
var _speed := Vector2.ZERO
var _angle := 0.0
var _spin := 0.0
var _hold := Vector2.ZERO     # where on the pack the thumb is, -0.5 to 0.5


func start(which: PackView, at: Vector2, weight: float) -> void:
	pack = which
	heft = clampf((weight + 1.4) / 3.6, 0.0, 1.0)
	finger = at
	_pivot = at
	_speed = Vector2.ZERO
	_angle = pack.rotation
	_spin = 0.0
	size = pack.size
	_hold = (pack.transform.affine_inverse() * at / pack.size).clamp(Vector2(-0.5, -0.5), Vector2(0.5, 0.5))


func speed() -> Vector2:
	return _speed


func step(delta: float, wanted_size: Vector2, tilt: Vector2) -> void:
	# Pull the thumb's hold toward the top edge, so the pack hangs.
	_hold = _hold.lerp(Vector2(_hold.x * 0.7, -0.40), 1.0 - exp(-delta * 7.0))
	size = size.lerp(wanted_size, 1.0 - exp(-delta * 12.0))
	var quick := lerpf(36.0, 11.5, pow(heft, 0.85))
	var sag := Vector2(0, lerpf(2.0, 30.0, heft))
	var steps := maxi(1, ceili(delta / 0.004))
	var dt := delta / steps
	for i in steps:
		var pull := (finger + sag - _pivot) * quick * quick - _speed * 2.0 * 0.82 * quick
		_speed += pull * dt
		_pivot += _speed * dt
		var length := maxf(120.0, size.y * 0.8)
		var gravity := 5200.0
		_spin += (-gravity / length * sin(_angle) + pull.x / length * cos(_angle) * 0.55) * dt
		_spin *= exp(-dt * lerpf(7.5, 4.0, heft))
		_angle += _spin * dt
	_angle = clampf(_angle, -1.1, 1.1)
	pack.size = size
	pack.rotation = _angle
	pack.position = _pivot - (_hold * size).rotated(_angle)
	pack.grab = _hold + Vector2(0.5, 0.5)
	pack.sway = pack.sway.lerp((_speed * 0.055).rotated(-_angle).limit_length(130.0), 1.0 - exp(-delta * 16.0))
	pack.height = lerpf(pack.height, 90.0, 1.0 - exp(-delta * 10.0))
	pack.turn = pack.turn.lerp(Vector2(clampf(-_speed.y * 0.00016, -0.35, 0.35), clampf(_speed.x * 0.00020, -0.4, 0.4)), 1.0 - exp(-delta * 10.0))
	pack.wrinkle = lerpf(pack.wrinkle, 0.34 + minf(0.5, _speed.length() * 0.0004), 1.0 - exp(-delta * 9.0))
	pack.tilt = tilt

class_name Tilt
extends Node
## How the phone is leaning, compared with how the player has been holding it lately.
## x is right, y is toward the player, both about -1 to 1.

var value := Vector2.ZERO
## Set to 0.35 when the player asks for gentle motion.
var strength := 1.0

var _rest := Vector2.INF
var _goal := Vector2.ZERO
var _time := 0.0


func _process(delta: float) -> void:
	_time += delta
	var gravity := Input.get_gravity()
	if gravity.length() < 1.0:
		gravity = Input.get_accelerometer()
	if gravity.length() > 1.0:
		var lean := Vector2(gravity.x, -gravity.y) / gravity.length()
		if _rest == Vector2.INF:
			_rest = lean
		# However you hold it becomes level after a few seconds.
		_rest = _rest.lerp(lean, 1.0 - exp(-delta * 0.22))
		_goal = (lean - _rest) * 3.2
	elif OS.has_feature("pc"):
		var screen := get_viewport().get_visible_rect().size
		var mouse := get_viewport().get_mouse_position() / screen - Vector2(0.5, 0.5)
		_goal = mouse.clamp(Vector2(-0.5, -0.5), Vector2(0.5, 0.5)) * 1.5
	# Never quite still, like a hand.
	var breath := Vector2(sin(_time * 0.7), cos(_time * 0.53)) * 0.045
	value = value.lerp(((_goal + breath) * strength).limit_length(1.0), 1.0 - exp(-delta * 9.0))

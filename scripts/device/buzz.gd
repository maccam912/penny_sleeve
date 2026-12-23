class_name Buzz
extends Node
## Vibration. Everything it says is also said by sight and sound, since many phones do this badly.

var on := true

var _wait := 0.0
var _queue: Array = []


func tap(milliseconds: int, strength := 0.5) -> void:
	if on:
		Input.vibrate_handheld(milliseconds, clampf(strength, 0.05, 1.0))


## A run of taps: [delay in seconds, milliseconds, strength] each.
func pattern(beats: Array) -> void:
	for beat: Array in beats:
		_queue.append([beat[0], beat[1], beat[2]])


## Foil under the thumb. Call it while tearing; it paces itself.
func grind(strength: float) -> void:
	if strength > 0.04 and _wait <= 0.0:
		tap(9 + int(strength * 9.0), 0.15 + strength * 0.6)
		_wait = lerpf(0.055, 0.026, strength)


func _process(delta: float) -> void:
	_wait -= delta
	if _queue.is_empty():
		return
	_queue[0][0] -= delta
	if _queue[0][0] <= 0.0:
		var beat: Array = _queue.pop_front()
		tap(beat[1], beat[2])

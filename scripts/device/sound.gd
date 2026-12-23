class_name Sound
extends Node
## Plays every sound. A cue with several takes never plays the same one twice in a row.

const TAKES := {"crumple": 2, "flick": 3, "snap": 2, "shiny": 4, "bleed": 3, "gold": 3, "coins": 3, "jar": 2}
const VOICES := 14

var on := true:
	set(value):
		on = value
		AudioServer.set_bus_mute(0, not on)

var _levels := {}         # how much to turn each file up, from tools/levels.py
var _streams := {}
var _voices: Array[AudioStreamPlayer] = []
var _next := 0
var _last := {}
var _loops := {}
var _room: AudioStreamPlayer
var _room_name := ""
var _room_level := 0.0
var _hush := 0.0
var _duck := 0.0


func _ready() -> void:
	_levels = (load("res://data/levels.json") as JSON).data
	if AudioServer.get_bus_effect_count(0) == 0:
		# Several loud things at once should squash, not crackle.
		var limit := AudioEffectHardLimiter.new()
		limit.ceiling_db = -0.8
		AudioServer.add_bus_effect(0, limit)
	for i in VOICES:
		var voice := AudioStreamPlayer.new()
		add_child(voice)
		_voices.append(voice)
	_room = AudioStreamPlayer.new()
	_room.volume_db = -60.0
	add_child(_room)


## Sounds still playing at the end would outlive the game.
func _exit_tree() -> void:
	for player in find_children("*", "AudioStreamPlayer", true, false):
		player.stop()
		player.stream = null


func _stream(name: String) -> AudioStream:
	if not _streams.has(name):
		_streams[name] = load("res://assets/audio/%s.ogg" % name)
	return _streams[name]


## Load everything up front, so the first rip doesn't stutter.
func warm() -> void:
	for file: String in _levels:
		if file.ends_with("_loop") or file == "tease":
			_loop_player(file)
		elif not file.begins_with("amb_"):
			_stream(file)


func play(cue: String, extra_db := 0.0, pitch := 1.0) -> void:
	var name := cue
	if TAKES.has(cue):
		var take := randi_range(1, TAKES[cue])
		if take == _last.get(cue, 0):
			take = take % int(TAKES[cue]) + 1
		_last[cue] = take
		name = "%s_%d" % [cue, take]
	var voice := _voices[_next]
	_next = (_next + 1) % VOICES
	voice.stream = _stream(name)
	voice.volume_db = float(_levels[name]) + extra_db
	voice.pitch_scale = pitch * randf_range(0.97, 1.03)
	voice.play()


func last_take(cue: String) -> int:
	return _last.get(cue, 0)


func _loop_player(name: String) -> Dictionary:
	if not _loops.has(name):
		var player := AudioStreamPlayer.new()
		var stream: AudioStreamOggVorbis = _stream(name)
		stream.loop = true
		player.stream = stream
		player.volume_db = -60.0
		add_child(player)
		_loops[name] = {"player": player, "goal": 0.0, "level": 0.0, "pitch": 1.0}
	return _loops[name]


## Set how strongly a loop should sound right now, 0 to 1. It fades on its own if you stop calling.
func hold(name: String, strength: float, pitch := 1.0) -> void:
	var loop := _loop_player(name)
	loop["goal"] = clampf(strength, 0.0, 1.0)
	loop["pitch"] = pitch


func room(set_name: String) -> void:
	_room_name = set_name


## Cut everything dead for a moment.
func hush(seconds: float) -> void:
	_hush = seconds
	for voice in _voices:
		voice.stop()
	for name: String in _loops:
		_loops[name]["goal"] = 0.0
		_loops[name]["level"] = 0.0


## Quiet the room, 0 to 1, for as long as this keeps being called.
func duck(amount: float) -> void:
	_duck = amount


func _process(delta: float) -> void:
	_duck = maxf(0.0, _duck - delta * 3.0)
	_hush = maxf(0.0, _hush - delta)
	for name: String in _loops:
		var loop: Dictionary = _loops[name]
		loop["level"] = lerpf(loop["level"], loop["goal"], 1.0 - exp(-delta * (30.0 if loop["goal"] > loop["level"] else 14.0)))
		loop["goal"] = maxf(0.0, loop["goal"] - delta * 9.0)
		var player: AudioStreamPlayer = loop["player"]
		if loop["level"] > 0.012:
			if not player.playing:
				player.play(randf() * player.stream.get_length() * 0.8)
			player.volume_db = linear_to_db(loop["level"]) + float(_levels[name])
			player.pitch_scale = lerpf(player.pitch_scale, loop["pitch"], 0.2)
		elif player.playing:
			player.stop()
	var playing: String = _room.get_meta("name", "")
	var goal := 1.0 if _hush <= 0.0 and _room_name == playing else 0.0
	_room_level = move_toward(_room_level, goal, delta * (1.2 if _hush <= 0.0 else 40.0))
	if _room_level <= 0.001 and _room_name != playing:
		_room.stop()
		_room.set_meta("name", _room_name)
		if _room_name != "":
			var stream: AudioStreamOggVorbis = _stream("amb_" + _room_name)
			stream.loop = true
			_room.stream = stream
			_room.play()
	_room.volume_db = linear_to_db(maxf(_room_level * (1.0 - _duck), 0.0001)) + float(_levels.get("amb_" + playing, 0.0))

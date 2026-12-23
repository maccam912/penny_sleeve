class_name Disk
extends RefCounted
## One save file, replaced all at once so a crash can never leave half of one.

const PATH := "user://save.json"

static var path := PATH


static func write(data: Dictionary) -> bool:
	var file := FileAccess.open(path + ".new", FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify(data))
	var ok := file.get_error() == OK
	file.close()
	if not ok:
		return false
	if FileAccess.file_exists(path):
		DirAccess.rename_absolute(path, path + ".old")
	return DirAccess.rename_absolute(path + ".new", path) == OK


## The save, or the one before it if the newest can't be read.
static func read(is_good: Callable) -> Dictionary:
	for place: String in [path, path + ".old"]:
		if not FileAccess.file_exists(place):
			continue
		var json := JSON.new()
		if json.parse(FileAccess.get_file_as_string(place)) == OK and json.data is Dictionary and is_good.call(json.data):
			return json.data
	return {}

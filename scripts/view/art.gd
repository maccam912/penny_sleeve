class_name Art
extends RefCounted
## Finds and loads pictures. Card art loads in the background, from the moment a pack is lifted.

const FRAMES := ["common", "rare", "shiny", "bleed", "gold", "rare", "shiny", "gold"]
const PRINTS := ["misprint", "prism", "alt"]

## Card pictures kept ready, about four packs' worth. Older ones are let go.
const READY := 80

static var _held := {}
static var _asked := {}
static var _ready := {}


static func texture(path: String) -> Texture2D:
	if not _held.has(path):
		_held[path] = load(path)
	return _held[path]


static func art(name: String) -> Texture2D:
	return texture("res://assets/art/%s.webp" % name)


static func map(name: String) -> Texture2D:
	return texture("res://assets/art/%s.png" % name)


static func shader(name: String) -> Shader:
	var path := "res://shaders/%s.gdshader" % name
	if not _held.has(path):
		_held[path] = load(path)
	return _held[path]


static func material(name: String) -> ShaderMaterial:
	var made := ShaderMaterial.new()
	made.shader = shader(name)
	return made


static func card_files(card: int) -> Dictionary:
	var box := Catalog.set_of(card)
	var id := Catalog.box_id(box)
	var slot := Catalog.slot_of(card)
	var name := "%s_%02d" % [id, slot]
	if box >= Catalog.GROUP_SIZE:
		var image := id + "_alt" if Catalog.rarity(card) == Catalog.Rarity.ALT_ART else name
		return {
			"backdrop": "res://assets/cards/sky_%s.webp" % image,
			"title": "res://assets/cards/text_%s.webp" % name,
		}
	return {
		"backdrop": "res://assets/cards/back_%s_%d.webp" % [id, Catalog.row_of(card)],
		"object_color": "res://assets/cards/object_%s.webp" % name,
		"object_shape": "res://assets/cards/shape_%s.webp" % name,
		"title": "res://assets/cards/text_%s.webp" % name,
	}


## Start loading a card's pictures without waiting for them.
static func ask(card: int) -> void:
	for path: String in card_files(card).values():
		if not _asked.has(path) and not _ready.has(path):
			_asked[path] = true
			ResourceLoader.load_threaded_request(path)


## Collect whatever has finished loading. Call it every frame.
static func tidy() -> void:
	for path: String in _asked.keys():
		if ResourceLoader.load_threaded_get_status(path) != ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			_keep(path, ResourceLoader.load_threaded_get(path))


static func _keep(path: String, picture: Texture2D) -> void:
	_asked.erase(path)
	_ready.erase(path)
	_ready[path] = picture
	while _ready.size() > READY:
		_ready.erase(_ready.keys()[0])


static func is_ready(card: int) -> bool:
	for path: String in card_files(card).values():
		if _asked.has(path):
			return false
	return true


static func fetch(path: String) -> Texture2D:
	if _asked.has(path):
		_keep(path, ResourceLoader.load_threaded_get(path))
	elif not _ready.has(path):
		_keep(path, load(path))
	return _ready[path]


## Finish anything still loading, before the game closes.
static func close() -> void:
	for path: String in _asked.keys():
		ResourceLoader.load_threaded_get(path)
	_asked.clear()
	_ready.clear()

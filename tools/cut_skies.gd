extends SceneTree
## Split the 3x3 source atlases into independently loadable paintings.
## godot --headless --script res://tools/cut_skies.gd [-- crown wood ...]


func _init() -> void:
	var chosen := OS.get_cmdline_user_args()
	var catalog: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/legends.json"))
	for entry: Dictionary in catalog.sets:
		var id: String = entry.id
		if not chosen.is_empty() and id not in chosen:
			continue
		for sheet in 3:
			var path := "res://art/skies/%s%d.png" % [id, sheet]
			var page := Image.load_from_file(path)
			if not page or page.is_empty():
				printerr("Missing ", path)
				quit(1)
				return
			var x := _cuts(page, true)
			var y := _cuts(page, false)
			print(id, sheet, "   ", x, " x ", y)
			for i in 9:
				var slot := sheet * 9 + i
				var name := id + ("_%02d" % slot if slot < 26 else "_alt")
				var col := i % 3
				@warning_ignore("integer_division")
				var row := i / 3
				var area := Rect2i(x[col], y[row], x[col + 1] - x[col], y[row + 1] - y[row]).grow(-4)
				if page.get_region(area).save_webp("res://assets/cards/sky_%s.webp" % name, false, 0.96) != OK:
					quit(1)
					return
	quit()


## The seams are usually at the exact thirds but can shift a few pixels.
func _cuts(page: Image, vertical: bool) -> Array[int]:
	var size := page.get_width() if vertical else page.get_height()
	var length := page.get_height() if vertical else page.get_width()
	var cuts: Array[int] = [0]
	for n in [1, 2]:
		var center := roundi(n * size / 3.0)
		var best := 0.0
		var pos := center
		for p in range(center - 36, center + 37):
			var delta := 0.0
			for q in range(0, length, 3):
				var a := page.get_pixel(p, q) if vertical else page.get_pixel(q, p)
				var b := page.get_pixel(p - 1, q) if vertical else page.get_pixel(q, p - 1)
				delta += absf(a.r - b.r) + absf(a.g - b.g) + absf(a.b - b.b)
			if delta > best:
				best = delta
				pos = p
		cuts.append(pos)
	cuts.append(size)
	return cuts

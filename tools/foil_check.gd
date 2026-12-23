extends Node
## tools/shot.sh foil_check
## Hold the pictures and camera still while moving the reflected light. Render the
## same angle twice at the end to check that a stationary card stays stationary.

const PICKS := [14, 44, 25] # Shiny, Full Bleed, Gold
const CELL := Vector2i(400, 560)

func _ready() -> void:
	var view := SubViewport.new()
	view.size = CELL * Vector2i(PICKS.size(), 1)
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(view)
	var cards: Array[CardView] = []
	for i in PICKS.size():
		var card := CardView.new(PICKS[i])
		card.size = Vector2(CELL) - Vector2(8, 11.2)
		card.position = Vector2(CELL) * Vector2(i + 0.5, 0.5)
		card.shadow_strength = 0.0
		view.add_child(card)
		cards.append(card)
	var captures: Array[Image] = []
	for shift: float in [-0.45, 0.0, 0.45, 0.0, 0.0]:
		for card in cards:
			card.light_shift.x = shift
			card.apply()
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		captures.append(view.get_texture().get_image())
	var sheet := Image.create_empty(view.size.x, view.size.y * 3, false, captures[0].get_format())
	for i in 3:
		sheet.blit_rect(captures[i], Rect2i(Vector2i.ZERO, view.size), Vector2i(0, view.size.y * i))
	sheet.save_png("build/shots/foil.png")
	var ok := captures[1].get_data() == captures[3].get_data() and captures[3].get_data() == captures[4].get_data()
	for i in PICKS.size():
		# Sample inside the frame, above the title. A white gloss alone changes
		# all three channels equally, so measure the change in tint.
		var changed := 0
		for y in range(32, 350, 2):
			for x in range(32, CELL.x - 32, 2):
				var at := Vector2i(i * CELL.x + x, y)
				var diff := captures[2].get_pixelv(at) - captures[0].get_pixelv(at)
				if maxf(diff.r, maxf(diff.g, diff.b)) - minf(diff.r, minf(diff.g, diff.b)) > 0.04:
					changed += 1
		print("Card %d changed tint at %d sample points" % [PICKS[i], changed])
		ok = ok and changed > 500
	print("Foil check passed" if ok else "FAILED: light response or static repeat")
	get_tree().quit(0 if ok else 1)

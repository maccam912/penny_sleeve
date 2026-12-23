extends Node
## Photographs every card with the real card shader, for the binder pages.
## tools/shot.sh bake_sheets      writes assets/cards/sheet_<set>.png

const CELL := Vector2i(240, 336)

func _ready() -> void:
	for box in Catalog.box_count():
		var view := SubViewport.new()
		view.size = CELL * Vector2i(5, 6)
		view.transparent_bg = true
		view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		add_child(view)
		for slot in Catalog.PER_SET:
			var card := CardView.new(box * Catalog.PER_SET + slot)
			card.size = Vector2(CELL) - Vector2(4, 5.6)
			card.position = Vector2(CELL) * (Vector2(slot % 5, slot / 5) + Vector2(0.5, 0.5))
			card.shadow_strength = 0.0
			card.tilt = Vector2(0.12, -0.10)
			view.add_child(card)
		for i in 4:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		view.get_texture().get_image().save_png("build/shots/sheet_%s.png" % Catalog.box_id(box))
		view.queue_free()
	get_tree().quit()

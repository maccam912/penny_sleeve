extends Node
## A photo studio for the shaders. tools/shot.sh lab <name>

func _ready() -> void:
	var name := OS.get_cmdline_user_args()[0]
	call(name)
	for i in 4:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("build/shots/lab_%s.png" % name)
	get_tree().quit()


func table(set_name: String) -> void:
	var m := Art.material("table")
	m.set_shader_parameter("surface", Art.art("table_" + set_name))
	m.set_shader_parameter("surface_next", Art.art("table_" + set_name))
	m.set_shader_parameter("screen", get_viewport().get_visible_rect().size)
	add_child(SheetMesh.node(1, 1, m))


func cards() -> void:
	table("house")
	var tilts := [Vector2(-0.7, -0.3), Vector2.ZERO, Vector2(0.8, 0.4)]
	var picks := [14, 26 + 18, 25, 3, 78 + 14]
	for row in picks.size():
		for column in 3:
			var c := CardView.new(picks[row])
			c.position = Vector2(130 + column * 230, 170 + row * 312) if row < 99 else Vector2.ZERO
			c.size = CardView.SIZE * 0.44
			c.tilt = tilts[column]
			c.turn = Vector2(-tilts[column].y, tilts[column].x) * 0.35
			add_child(c)


func one() -> void:
	table("good")
	var c := CardView.new(int(OS.get_cmdline_user_args()[1]))
	c.position = get_viewport().get_visible_rect().size * 0.5
	c.size = CardView.SIZE * 1.3
	c.height = 60
	c.tilt = Vector2(0.35, -0.2)
	c.turn = Vector2(0.10, 0.22)
	add_child(c)


func packs() -> void:
	table("gas")
	for i in 6:
		var p := PackView.new(mini(i, 4))
		p.position = Vector2(190 + (i % 2) * 340, 260 + (i / 2) * 520)
		p.size = PackView.SIZE * 0.72
		p.tilt = Vector2(-0.5 + i * 0.2, 0.1)
		if i == 1:
			p.sway = Vector2(120, 60)
		if i >= 2 and i < 5:
			p.tear_to(Vector2(-0.1, 0.10))
			for k in 20:
				p.tear_to(Vector2(k / 20.0 * [0.45, 0.8, 1.1][i - 2], 0.10 + 0.05 * sin(k * 0.4)))
			p.pull = 0.5
			var c := CardView.new(i)
			c.size = p.size.x * 0.88 * Vector2(1, 1.4)
			c.turn.y = PI
			c.position.y = 12
			c.shadow_strength = 0.0
			p.inside.add_child(c)
		if i == 4:
			var s := p.take_strip()
			s.position += Vector2(40, -60)
			s.rotation = 0.2
			add_child(s)
		if i == 5:
			p.crumple = 0.6
		add_child(p)


func panels() -> void:
	table("shelf")
	for i in 5:
		var m := Art.material("panel")
		for layer in ["scene", "hero", "title"]:
			m.set_shader_parameter(layer, Art.art("panel_%s_%s" % [Catalog.box_id(i), layer]))
		m.set_shader_parameter("accent", Look.ACCENT[i])
		m.set_shader_parameter("tilt", Vector2(-1 + i * 0.5, 0.3))
		var n := SheetMesh.node(1, 1, m)
		n.position = Vector2(24, 120 + i * 245)
		add_child(n)

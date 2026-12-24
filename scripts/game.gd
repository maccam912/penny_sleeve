class_name Game
extends Node2D
## Puts the table together, passes the thumb to whatever it is touching, and keeps the save.

enum Mode { SHELF, TRAY, RIP }

const HINT_TIMES := 2
const HINT_AGAIN := 8.0

var shop := Shop.new()
var settings := {"sound": true, "buzz": true, "gentle": false}
var seen := {}
var mode := Mode.SHELF
var box := ShelfView.DEFAULT_GROUP * Catalog.GROUP_SIZE

var tilt := Tilt.new()
var buzz := Buzz.new()
var sound := Sound.new()
var world := Node2D.new()
var table := TableView.new()
var shelf := ShelfView.new()
var tray := TrayView.new()
var fx := Fx.new()
var stage := RipStage.new()
var hud := Hud.new()
var binder := BinderView.new()
var duel := DuelView.new()
var sheet := SettingsView.new()

var _mat := Node2D.new()
var _mat_glow := 0.0
var _carry := Carry.new()
var _lifted := -1
var _settling := {}
var _pressed := ""
var _group_pressed := -1
var _shelf_from := Vector2.ZERO
var _finger := -1
var _screen := Vector2.ZERO
var _safe := 0.0
var _idle := 0.0
var _found_before := false
var _sweep := -1.0
var _boot := ColorRect.new()
var _reaches := false


func _ready() -> void:
	if OS.has_feature("mobile"):
		DisplayServer.screen_set_orientation(DisplayServer.SCREEN_PORTRAIT)
	for part: Node in [tilt, buzz, sound, world, hud]:
		add_child(part)
	stage.game = self
	binder.game = self
	duel.game = self
	sheet.game = self
	_mat.draw.connect(_draw_mat)
	for part: Node in [table, shelf, tray, _mat, table.props, fx.room, stage, fx.spark]:
		world.add_child(part)
	add_child(fx)
	add_child(binder)
	add_child(duel)
	add_child(sheet)
	_boot.color = Color(0.027, 0.031, 0.047)
	_boot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_boot)
	stage.put_down.connect(_on_put_down)
	stage.revealed.connect(_on_revealed)
	stage.finished.connect(_on_finished)
	get_viewport().size_changed.connect(_layout)
	_load()
	_layout()
	sound.warm()
	_preload_boxes()
	shelf.refresh(shop)
	hud.cents = shop.cents
	hud.shown_cents = shop.cents
	table.jar_shown = shop.jar
	sound.room("house")
	if not shop.hand.is_empty():
		_enter_box(shop.hand_box)
		tray.shown = 1.0
		tray.raised = 0.0
		mode = Mode.RIP
		stage.resume()
	var tween := create_tween()
	tween.tween_interval(0.12)
	tween.tween_property(_boot, "color:a", 0.0, 0.45)
	tween.tween_callback(func() -> void: _boot.visible = false)
	Refresh.request_120()


## Keep the shared surfaces warm. Panels and wrappers live with their shelf or tray.
func _preload_boxes() -> void:
	for i in Catalog.GROUP_SIZE:
		var id := Catalog.box_id(i)
		for name in ["table_" + id, "lip_" + id]:
			Art.art(name)
		Art.map("foil_" + id)
	for frame: String in Art.FRAMES:
		Art.texture("res://assets/cards/frame_%s.webp" % frame)
	for i in 6:
		Art.art("jar_%d" % i)
	for name in ["back", "sleeve", "sticker", "coin", "binder_shut"]:
		Art.art(name)
	for name in ["crease", "litter"]:
		Art.map(name)


func _layout() -> void:
	_screen = get_viewport().get_visible_rect().size
	_safe = 0.0
	if OS.has_feature("mobile"):
		var window := Vector2(DisplayServer.window_get_size())
		if window.y > 0.0:
			_safe = DisplayServer.get_display_safe_area().position.y * _screen.y / window.y
	_safe = clampf(_safe, 0.0, 140.0)
	hud.layout(_screen, _safe)
	table.layout(_screen)
	shelf.layout(_screen, hud.height() + 6.0)
	tray.layout(_screen, hud.height())
	stage.layout(_screen, tray.lowered_bottom())
	fx.layout(_screen)
	binder.layout(_screen, _safe)
	duel.layout(_screen, _safe)
	sheet.layout(_screen, _safe)
	_boot.size = _screen
	for i in tray.packs.size():
		if tray.packs[i] and i != _lifted:
			_settling[i] = true


# --- Saving -------------------------------------------------------------------------------------

func save() -> void:
	Disk.write({"shop": shop.to_dict(), "settings": settings, "seen": seen, "litter": table.litter, "box": box})


func _load() -> void:
	var data := Disk.read(func(d: Dictionary) -> bool:
		return d.get("shop") is Dictionary and Shop.from_dict(d["shop"]) != null)
	if not data.is_empty():
		shop = Shop.from_dict(data["shop"])
		# First visit after upgrading opens Stormlands. An unfinished pack takes priority.
		if int(data["shop"]["version"]) >= 2:
			box = clampi(int(data.get("box", box)), 0, Catalog.box_count() - 1)
			@warning_ignore("integer_division")
			shelf.select_group(box / Catalog.GROUP_SIZE, false)
		for key: String in settings:
			settings[key] = bool(data.get("settings", {}).get(key, settings[key]))
		for key: String in data.get("seen", {}):
			seen[key] = int(data["seen"][key])
		for kind in data.get("litter", []):
			table.litter.append(clampi(int(kind), 0, 4))
	apply_settings()


func apply_settings() -> void:
	sound.on = settings["sound"]
	buzz.on = settings["buzz"]
	tilt.strength = 0.3 if settings["gentle"] else 1.0
	fx.gentle = settings["gentle"]


func start_over() -> void:
	shop = Shop.new()
	box = ShelfView.DEFAULT_GROUP * Catalog.GROUP_SIZE
	_prize = -1
	binder.reset()
	shelf.select_group(ShelfView.DEFAULT_GROUP, false)
	seen.clear()
	table.clear_mess()
	table.jar_shown = 0
	hud.cents = 0
	stage.reset()
	fx.calm()
	mode = Mode.SHELF
	tray.shown = 0.0
	shelf.leaving = -1
	table.set_surface("shelf", Color("806040"))
	shelf.refresh(shop)
	sound.play("crumple")
	save()


func _exit_tree() -> void:
	Art.close()


func _notification(what: int) -> void:
	match what:
		NOTIFICATION_WM_GO_BACK_REQUEST:
			go_back()
		NOTIFICATION_WM_CLOSE_REQUEST:
			save()
		NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT:
			if is_node_ready():
				pointer_cancel()
				save()
		NOTIFICATION_APPLICATION_RESUMED:
			Refresh.request_120()


func go_back() -> void:
	if sheet.open:
		sheet.close()
	elif duel.open:
		duel.close()
	elif binder.looking():
		binder.stop_looking()
	elif binder.open and binder.gallery_open():
		binder.close_gallery()
	elif binder.open:
		binder.close()
	elif mode == Mode.TRAY and _lifted < 0:
		_leave_box()
	elif mode == Mode.SHELF:
		save()
		get_tree().quit()


# --- Thumb ------------------------------------------------------------------------------------------

func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		if event.canceled:
			if event.index == _finger:
				pointer_cancel()
		elif event.pressed and _finger < 0:
			_finger = event.index
			pointer_down(event.position)
		elif not event.pressed and event.index == _finger:
			_finger = -1
			pointer_up(event.position)
	elif event is InputEventScreenDrag and event.index == _finger:
		pointer_move(event.position)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.device != InputEvent.DEVICE_ID_EMULATION:
		if event.pressed:
			_finger = 99
			pointer_down(event.position)
		elif _finger == 99:
			_finger = -1
			pointer_up(event.position)
	elif event is InputEventMouseMotion and _finger == 99:
		pointer_move(event.position)


func pointer_down(at: Vector2) -> void:
	_idle = 0.0
	_pressed = ""
	if sheet.open:
		_pressed = "sheet"
		sheet.down(at)
	elif duel.open:
		_pressed = "duel"
		duel.down(at)
	elif binder.open:
		_pressed = "binder"
		binder.down(at)
	elif hud.gear_rect().has_point(at):
		_pressed = "gear"
	elif mode == Mode.SHELF:
		if table.binder_rect().has_point(at):
			_pressed = "book"
			return
		if shelf.duel_rect().has_point(at):
			_pressed = "challenge"
			return
		_group_pressed = shelf.group_at(at)
		if _group_pressed >= 0:
			_pressed = "group"
			return
		_shelf_from = at
		shelf.pressed = shelf.box_at(at)
		if shelf.pressed >= 0:
			_pressed = "shelf"
			sound.play("tap")
			buzz.tap(8, 0.25)
	elif mode == Mode.TRAY:
		_tray_down(at)
	else:
		_pressed = "stage"
		stage.down(at)


func _tray_down(at: Vector2) -> void:
	if hud.back_rect().has_point(at):
		_pressed = "back"
	elif shop.can_take_back() and hud.undo_rect().has_point(at):
		_pressed = "undo"
	elif table.binder_rect().has_point(at):
		_pressed = "book"
	elif tray.shown > 0.9 and tray.raised > 0.9:
		var index := tray.pack_at(at)
		if index >= 0:
			_pressed = "pack"
			_lift(index, at)


func pointer_move(at: Vector2) -> void:
	_idle = 0.0
	match _pressed:
		"duel":
			duel.move(at)
		"binder":
			binder.move(at)
		"pack":
			_carry.finger = at
		"stage":
			stage.move(at)
		"shelf":
			if shelf.box_at(at) != shelf.pressed or at.distance_to(_shelf_from) > 36:
				shelf.pressed = -1


func pointer_up(at: Vector2) -> void:
	_idle = 0.0
	var was := _pressed
	_pressed = ""
	match was:
		"sheet":
			sheet.up(at)
		"duel":
			duel.up(at)
		"challenge":
			if shelf.duel_rect().has_point(at):
				duel.show_board()
		"group":
			if shelf.group_at(at) == _group_pressed:
				_change_group(_group_pressed)
		"binder":
			binder.up(at)
		"gear":
			if hud.gear_rect().has_point(at):
				sound.play("tap")
				sheet.open = true
		"back":
			if hud.back_rect().has_point(at):
				_leave_box()
		"book":
			if table.binder_rect().has_point(at):
				binder.show_page(box)
		"undo":
			if hud.undo_rect().has_point(at):
				_take_back()
		"shelf":
			var drag := at - _shelf_from
			if absf(drag.x) > maxf(110.0, absf(drag.y)):
				_change_group(shelf.group - int(signf(drag.x)))
			elif shelf.pressed >= 0 and shelf.box_at(at) == shelf.pressed:
				_open_box(shelf.pressed)
			shelf.pressed = -1
		"pack":
			_let_go()
		"stage":
			stage.up(at)


func pointer_cancel() -> void:
	_finger = -1
	if _pressed == "pack":
		_put_back()
	elif _pressed == "stage":
		stage.cancel()
	elif _pressed == "duel":
		duel.cancel()
	elif _pressed == "binder":
		binder.cancel()
	shelf.pressed = -1
	_pressed = ""


# --- Boxes -----------------------------------------------------------------------------------------------

func _change_group(which: int) -> void:
	if which == shelf.group or which < 0 or which >= ShelfView.GROUPS.size():
		return
	shelf.select_group(which, not settings["gentle"])
	shelf.refresh(shop)
	box = which * Catalog.GROUP_SIZE
	sound.play("page")
	save()


func _open_box(which: int) -> void:
	_enter_box(which)
	mode = Mode.TRAY
	shelf.leaving = which
	sound.play("box_slide")
	learned("box")
	if shop.restock(which):
		tray.fill(shop)
	save()


func _enter_box(which: int) -> void:
	box = which
	@warning_ignore("integer_division")
	shelf.select_group(which / Catalog.GROUP_SIZE, false)
	tray.label = ""
	tray.open_box(which, shop)
	tray.raised = 1.0
	_settling.clear()
	var glow: Color = Look.ACCENT[which]
	var room := Catalog.box_id(Catalog.tier(which))
	table.set_surface(room, glow)
	sound.room(room)
	_found_before = shop.free_reason(which) == "found"


func _leave_box() -> void:
	mode = Mode.SHELF
	shelf.refresh(shop)
	table.set_surface("shelf", Color("806040"))
	sound.room("house")
	sound.play("box_slide", -2.0, 0.92)


# --- Picking a pack ------------------------------------------------------------------------------------------

func _lift(index: int, at: Vector2) -> void:
	_lifted = index
	_settling.erase(index)
	var weight := shop.lift(box, index)
	for card: int in shop.boxes[box]["packs"][index]["cards"]:
		Art.ask(card)
	var pack: PackView = tray.packs[index]
	pack.reparent(stage)
	_carry.start(pack, at, weight)
	sound.play("pack_lift", 0.0, lerpf(1.15, 0.82, _carry.heft))
	buzz.tap(10 + int(_carry.heft * 14.0), 0.2 + _carry.heft * 0.4)
	learned("lift")


func over_mat() -> bool:
	return _lifted >= 0 and _carry.finger.y > tray.lip_bottom() + 6.0


func _let_go() -> void:
	if _lifted < 0:
		return
	if not over_mat():
		_put_back()
		return
	if not shop.can_buy(box):
		sound.play("no")
		buzz.tap(30, 0.4)
		hud.toast("NOT ENOUGH MONEY", "This pack is %s. The first box on every shelf is free." % Catalog.money(shop.cost(box)), Look.SELL, 2.6)
		_put_back()
		return
	var index := _lifted
	_lifted = -1
	var pack: PackView = tray.packs[index]
	tray.packs[index] = null
	var paid := shop.cost(box)
	shop.open(box, index)
	hud.cents = shop.cents
	if paid > 0:
		sound.play("coins", -7.0, 0.9)
	thump(_carry.heft, 1.0)
	mode = Mode.RIP
	stage.begin(pack, box, shop_weight(_carry.heft))
	learned("buy")
	save()


## Heft is 0 to 1 on screen. This is the weight it came from.
func shop_weight(heft: float) -> float:
	return heft * 3.6 - 1.4


func _put_back() -> void:
	if _lifted < 0:
		return
	var pack: PackView = tray.packs[_lifted]
	pack.reparent(tray.row_of(_lifted))
	_settling[_lifted] = true
	thump(_carry.heft, 0.75)
	_lifted = -1


## How a pack lands says as much about its weight as how it hangs.
func thump(heft: float, strength: float) -> void:
	var quiet := linear_to_db(strength)
	sound.play("thump", quiet - heft * 7.0, lerpf(1.18, 0.92, heft))
	sound.play("thump_heavy", quiet - (1.0 - heft) * 24.0, lerpf(1.1, 0.86, heft))
	buzz.tap(10 + int(heft * 38.0), (0.25 + heft * 0.7) * strength)


# --- What happens to cards --------------------------------------------------------------------------------------

func _on_revealed(card: int) -> void:
	var rarity := Catalog.rarity(card)
	if rarity == Catalog.Rarity.SHINY or rarity == Catalog.Rarity.FULL_BLEED:
		tray.refresh(shop)


func _on_put_down(result: Dictionary) -> void:
	match result["to"]:
		"jar":
			table.jar_shown = result["jar"]
			table.bump("jar")
			sound.play("jar")
			if result["ticket"] >= 0:
				sound.play("jar_full")
				hud.toast("THE JAR IS FULL", "40 extras buys a pack of %s." % Catalog.box_name(result["ticket"]), Look.KEEP)
				_jar_emptied(shop.jar)
		"binder":
			table.bump("binder")
			binder.mark(result["card"])
			if Catalog.rarity(result["card"]) == Catalog.Rarity.COMMON:
				sound.play("sleeve", -7.0, 1.1)
		"sold":
			hud.cents = shop.cents
			hud.earn_bump()
			if mode == Mode.TRAY:
				tray.refresh(shop)
	if result.get("row", -1) >= 0:
		var of := Catalog.set_of(result["card"])
		sound.play("row_done")
		buzz.pattern([[0.0, 30, 0.5], [0.09, 30, 0.6], [0.09, 60, 0.8]])
		hud.toast("%s ROW FINISHED" % Catalog.row_title(of, result["row"]).to_upper(), "That earns a free pack of %s." % Catalog.box_name(result["ticket"]), Look.GOLD, 3.6)
	if result.get("gold", -1) >= 0:
		sound.play("set_done")
		if result["bonus"] > 0:
			hud.cents = shop.cents
			hud.toast("SET FINISHED", "You already have its Gold card, so here is %s." % Catalog.money(result["bonus"]), Look.GOLD, 4.5)
		else:
			_prize = result["gold"]
			hud.toast("SET FINISHED", "All 25. The Gold card is yours.", Look.GOLD, 4.5)
			if mode == Mode.TRAY and _lifted < 0:
				_give_prize()
	if mode == Mode.TRAY:
		tray.refresh(shop)


var _prize := -1


func _jar_emptied(left: int) -> void:
	var tween := create_tween()
	tween.tween_interval(0.5)
	tween.tween_method(func(n: float) -> void: table.jar_shown = roundi(n), float(Shop.JAR_SIZE), float(left), 0.6)


func _give_prize() -> void:
	var card := _prize
	_prize = -1
	mode = Mode.RIP
	stage.present(card, true, table.binder_spot())
	stage.celebrate()


func _take_back() -> void:
	var card := shop.take_back()
	if card < 0:
		return
	hud.cents = shop.cents
	sound.play("sticker", -3.0, 1.25)
	mode = Mode.RIP
	stage.present(card, false, Vector2(-200, _screen.y * 0.45))
	save()


func _on_finished() -> void:
	if _prize >= 0:
		_give_prize()
		return
	mode = Mode.TRAY
	tray.refresh(shop)
	var left := shop.packs_left(box)
	if left == 0:
		shop.restock(box)
		tray.shown = 0.0
		tray.label = ""
		tray.fill(shop)
		tray.place_header(shelf.home(box), 1.0)
		sound.play("box_open")
		hud.toast("A FRESH BOX", "Ten new packs of %s." % Catalog.box_name(box), Look.ACCENT[box], 2.4)
	elif shop.free_reason(box) == "found" and not _found_before:
		hud.toast("BOX BONUS", "The last %d pack%s free." % [left, " is" if left == 1 else "s are"], Look.GOLD, 3.4)
		sound.play("row_done", -3.0, 1.1)
	_found_before = shop.free_reason(box) == "found"
	save()


# --- Hints -----------------------------------------------------------------------------------------------------------

func learned(what: String) -> void:
	seen[what] = int(seen.get(what, 0)) + 1
	_idle = 0.0


func _hint() -> String:
	if binder.open or duel.open or sheet.open or stage.busy > 0.0:
		return ""
	var key := ""
	var text := ""
	if mode == Mode.SHELF:
		key = "box"
		text = "Pick a box"
	elif mode == Mode.TRAY:
		if _lifted >= 0:
			key = "buy"
			text = "Drop it on the table to open it" if shop.can_buy(box) else ""
		elif tray.shown > 0.9:
			key = "lift"
			text = "Drag a pack out of the box"
	else:
		match stage.step:
			RipStage.Step.SEALED:
				key = "tear"
				text = "Rip across the top"
			RipStage.Step.SLIDE:
				key = "slide"
				text = "Pull the cards up"
			RipStage.Step.STACK:
				key = "push"
				text = "Push the top card away"
			RipStage.Step.HOLD:
				key = "hold"
				text = "Left to sell, right to keep" if hud.can_keep else "You have this one. Left to sell"
	var known := int(seen.get(key, 0)) >= HINT_TIMES
	return "" if text == "" or (known and _idle < HINT_AGAIN) else text


# --- Every frame --------------------------------------------------------------------------------------------------------

func sweep(color: Color) -> void:
	table.sweep_color = color
	_sweep = 0.0


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	Art.tidy()
	_idle += delta
	var lean := tilt.value
	table.tilt = lean
	fx.tilt = lean
	if _sweep >= 0.0:
		_sweep += delta / 1.05
		if _sweep > 1.0:
			_sweep = -1.0
	table.sweep = _sweep
	var in_box := mode != Mode.SHELF
	shelf.shown = move_toward(shelf.shown, 0.0 if in_box else 1.0, delta * (3.4 if in_box else 2.6))
	tray.shown = move_toward(tray.shown, 1.0 if in_box else 0.0, delta * 3.2)
	tray.raised = move_toward(tray.raised, 0.0 if mode == Mode.RIP else 1.0, delta * 3.6)
	if not in_box and tray.shown <= 0.0:
		shelf.leaving = -1
	shelf.update(delta, lean)
	tray.update(delta, lean)
	if tray.header and tray.visible:
		var t := tray.shown
		tray.place_header(shelf.home(box), t * t * (3.0 - 2.0 * t) if shelf.leaving == box else 1.0)
	for index: int in _settling.keys():
		var pack: PackView = tray.packs[index] if index < tray.packs.size() else null
		if pack == null or index == _lifted:
			_settling.erase(index)
			continue
		tray.rest(pack, index, 1.0 - exp(-delta * 15.0))
		if pack.position.distance_to(tray.slot(index)) < 0.3:
			tray.rest(pack, index, 1.0)
			_settling.erase(index)
	if _lifted >= 0:
		var near := smoothstep(tray.lip_bottom() - 260.0, tray.lip_bottom() + 170.0, _carry.finger.y)
		_carry.step(delta, Vector2(200, 300).lerp(stage.pack_size() * 0.86, near), lean)
		var rush := _carry.speed().length()
		sound.hold("crinkle_loop", clampf((rush - 90.0) / 1700.0, 0.0, 0.7), lerpf(1.12, 0.84, _carry.heft))
		if over_mat() != _reaches:
			_reaches = over_mat()
			buzz.tap(6, 0.2)
	else:
		_reaches = false
	_mat_glow = move_toward(_mat_glow, (1.0 if over_mat() else 0.45) if _lifted >= 0 else 0.0, delta * 5.0)
	_mat.visible = _mat_glow > 0.01
	if _mat.visible:
		_mat.queue_redraw()
	stage.update(delta, lean)
	fx.update(delta)
	world.position = fx.shake_offset()
	table.props_alpha = move_toward(table.props_alpha, 0.0 if hud.targets > 0.2 else 1.0, delta * 5.0)
	hud.back = move_toward(hud.back, 1.0 if mode == Mode.TRAY else 0.0, delta * 5.0)
	hud.undo = "TAKE IT BACK" if mode == Mode.TRAY and shop.can_take_back() and _lifted < 0 else ""
	hud.hint = _hint()
	binder.update(delta, lean)
	duel.update(delta)
	sheet.update(delta)


## Where to put a pack down to open it.
func _draw_mat() -> void:
	var foot := _screen.y - 24.0
	var top := tray.lip_bottom() + 26.0
	var area := Rect2(_screen.x * 0.5 - 172, top, 344, foot - top)
	var can := shop.can_buy(box)
	var color: Color = Look.ACCENT[box] if can else Color("8d95a3")
	_mat.draw_style_box(Look.box(Color(color, 0.05 + 0.10 * _mat_glow), 30, Color(color, 0.25 + 0.65 * _mat_glow), 3), area)
	var cost := shop.cost(box)
	var text := "OPEN IT" if cost == 0 else ("BUY FOR " + Catalog.money(cost) if can else "COSTS " + Catalog.money(cost))
	Look.write(_mat, Look.HEAVY, area.position + Vector2(area.size.x * 0.5, 54), text, Look.fit(Look.HEAVY, text, 50, 310), Color(Look.INK, _mat_glow), HORIZONTAL_ALIGNMENT_CENTER, 6)

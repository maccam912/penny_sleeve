class_name RipStage
extends Node2D
## Ripping a pack, from the first tear to the last card put down.
## Nothing here moves unless a thumb is moving it, or has just let go of it.

signal put_down(result: Dictionary)
signal revealed(card: int)
signal finished

enum Step { IDLE, SEALED, SLIDE, STACK, HOLD }

const TURN_ROOM := 150.0      # how much further to pull to turn the cards over
const PUSH_FAR := 0.34        # let go past this much of a card's width and it goes
const FLICK := 620.0
const DROP_FAR := 120.0

var game: Game
var step := Step.IDLE
var pack: PackView
var box := 0
var heft := 0.0
var cards: Array[CardView] = []
var ids: Array[int] = []
var aside: Array[CardView] = []
## Showing a card the player was given, or is only looking at. It can't be sold.
var gift := false
var busy := 0.0

var _center := Vector2.ZERO
var _hold_center := Vector2.ZERO
var _pack_size := PackView.SIZE
var _in_size := Vector2.ZERO
var _card_size := CardView.SIZE
var _carry := Carry.new()
var _act := ""
var _last := Vector2.ZERO
var _path := Vector2.ZERO
var _speed := Vector2.ZERO
var _ripped := 0.0
var _rip_level := 0.0
var _up := 0.0
var _down := 0.0
var _way := 0
var _letting_go := false
var _spin_way := 1.0
var _glinted := false
var _free := false
var _offset := Vector2.ZERO
var _press := Vector2.ZERO
var _strip: PackView
var _strip_from := Vector2.ZERO
var _moving := Node2D.new()
var _grew := 0.0
var _hold_flash := 0.0
var _target := ""


func _init() -> void:
	_moving.z_index = 2


func _ready() -> void:
	add_child(_moving)


func layout(screen: Vector2, top: float) -> void:
	var foot := screen.y - 150.0
	var wide := minf(536.0, (foot - top - 56.0) / 1.4)
	_card_size = Vector2(wide, wide * 1.4)
	_hold_center = Vector2(screen.x * 0.5, (top + foot) * 0.5 + 2.0)
	_center = Vector2(screen.x * 0.5, top + (screen.y - top) * 0.47)
	var pack_wide := clampf((screen.y - top) * 0.39, 380.0, 450.0)
	_pack_size = Vector2(pack_wide, pack_wide * 1.5)
	_in_size = Vector2(pack_wide * 0.88, pack_wide * 0.88 * 1.4)


func pack_home() -> Vector2:
	return _center


func pack_size() -> Vector2:
	return _pack_size


# --- Starting -------------------------------------------------------------------------

func begin(which: PackView, from_box: int, weight: float) -> void:
	pack = which
	box = from_box
	heft = weight
	step = Step.SEALED
	gift = false
	_act = ""
	_up = 0.0
	_down = 0.0
	_letting_go = false
	_glinted = false
	_free = false
	_offset = Vector2.ZERO
	_speed = Vector2.ZERO
	_deal(pack.inside)


## Come back to cards that were already out of their pack.
func resume() -> void:
	box = game.shop.hand_box
	_deal(self)
	_free = true
	for i in cards.size():
		_face_up(cards[i])
		cards[i].turn = Vector2.ZERO
		cards[i].size = _card_size
		cards[i].position = _hold_center
	step = Step.STACK
	if cards.size() == 1:
		_hold(false)


## Hold a single card: one just taken back from the sold pile, or a prize.
func present(card: int, is_gift: bool, from: Vector2) -> void:
	ids = [card]
	cards = [CardView.new(card)]
	add_child(cards[0])
	cards[0].position = from
	cards[0].size = _card_size * 0.4
	_offset = Vector2.ZERO
	_hold(is_gift)
	gift = is_gift
	_label_targets()


func _deal(into: Node) -> void:
	for card in cards:
		card.queue_free()
	cards.clear()
	ids.assign(game.shop.hand)
	for card in ids:
		Art.ask(card)
		cards.append(CardView.new())
	# The best card goes on the bottom of the stack.
	for i in range(cards.size() - 1, -1, -1):
		into.add_child(cards[i])
		cards[i].turn = Vector2(0, PI)
		cards[i].size = _in_size
		cards[i].shadow_strength = 0.0
		cards[i].position = _in_pack(i)


func _in_pack(index: int) -> Vector2:
	return Vector2(index * 0.7 - 1.4, -_pack_size.y * 0.5 + _pack_size.y * 0.088 + _in_size.y * 0.5 + index * 1.1)


func _face_up(view: CardView) -> void:
	if view.card < 0:
		view.show_card(ids[cards.find(view)])


# --- Thumb ------------------------------------------------------------------------------

func down(at: Vector2) -> void:
	_last = at
	_speed = Vector2.ZERO
	_path = Vector2.ZERO
	_target = ""
	if busy > 0.0:
		return
	match step:
		Step.SEALED:
			var uv := pack.local_uv(at)
			if uv.y < 0.42 or uv.x < 0.0 or uv.x > 1.0:
				_act = "tear"
				pack.stop_tearing()
				pack.tear_to(uv)
			else:
				_act = "carry"
				_carry.start(pack, at, heft)
				game.sound.play("pack_lift", -4.0, lerpf(1.1, 0.85, _carry.heft))
		Step.SLIDE:
			if not _letting_go:
				_act = "slide"
				_way = 0
				if absf(at.x - _center.x) > 4.0:
					_spin_way = signf(at.x - _center.x)
		Step.STACK:
			_act = "push"
			_press = ((at - cards[0].position) / cards[0].size).clamp(Vector2(-0.6, -0.6), Vector2(0.6, 0.6))
			if cards.size() == 2:
				game.sound.play("peel")
		Step.HOLD:
			if game.hud.sell_rect().has_point(at) and not gift:
				_target = "sell"
			elif game.hud.keep_rect().has_point(at):
				_target = "keep"
			else:
				_act = "hold"
				_press = ((at - cards[0].position) / cards[0].size).clamp(Vector2(-0.6, -0.6), Vector2(0.6, 0.6))


func move(at: Vector2) -> void:
	var step_by := at - _last
	_path += step_by
	match _act:
		"tear":
			var gained := pack.tear_to(pack.local_uv(at))
			_ripped += gained
			if gained > 0.004:
				var tip := pack.transform * ((Vector2(pack.torn_span().y if step_by.x > 0.0 else pack.torn_span().x, pack.mouth()) - Vector2(0.5, 0.5)) * pack.size)
				if randf() < 0.55:
					game.fx.bits(tip, 1, [Look.ACCENT[box], Color(0.85, 0.88, 0.93)], 190.0, 0.6)
			if pack.opened:
				_opened(at)
		"carry":
			_carry.finger = at
		"slide":
			_slide_by(step_by)
		"push", "hold":
			_offset += step_by
	_last = at


func up(at: Vector2) -> void:
	var act := _act
	_act = ""
	if _target != "":
		var area := game.hud.sell_rect() if _target == "sell" else game.hud.keep_rect()
		if area.has_point(at):
			_choose(_target)
		_target = ""
		return
	match act:
		"tear":
			pack.stop_tearing()
		"strip":
			game.table.add_strip(_strip)
			_strip = null
		"carry":
			game.thump(_carry.heft, 0.7)
		"slide":
			var out := _up + _down
			var need := _need()
			if out > need * 0.80 or (out > need * 0.22 and absf(_speed.y) > FLICK):
				_letting_go = true
		"push":
			var far := absf(_offset.x) / _card_size.x + absf(_offset.y) / _card_size.y * 0.8
			if far > PUSH_FAR or (_speed.length() > FLICK and far > 0.04):
				_push_off()
		"hold":
			if _offset.x > DROP_FAR or (_speed.x > FLICK * 1.5 and _offset.x > 30.0):
				_choose("keep")
			elif _offset.x < -DROP_FAR or (_speed.x < -FLICK * 1.5 and _offset.x < -30.0):
				_choose("sell")


## A phone call or a system gesture took the touch away. Put things back gently.
func cancel() -> void:
	if _act == "strip":
		up(_last)
	_act = ""
	_target = ""
	if pack:
		pack.stop_tearing()


# --- Opening ------------------------------------------------------------------------------

func _opened(at: Vector2) -> void:
	step = Step.SLIDE
	_strip = pack.take_strip()
	add_child(_strip)
	_strip_from = _strip.position - at
	_act = "strip"
	game.sound.play("rip_end")
	game.buzz.tap(38, 0.85)
	game.fx.bits(at, 9, [Look.ACCENT[box], Color(0.85, 0.88, 0.93), Color(0.6, 0.64, 0.7)], 330.0, 0.5)
	game.learned("tear")


func _need() -> float:
	return _in_size.y * 0.90


func _slide_by(by: Vector2) -> void:
	if _way == 0 and absf(by.y) > 0.4:
		_way = -1 if by.y < 0.0 or pack.local_uv(_last).y < 0.45 else 1
	var gain := 1.35
	if _way < 0:
		_up = maxf(0.0, _up - by.y * gain)
	else:
		_down = maxf(0.0, _down + by.y * gain)
	var out := _up + _down
	if out > 30.0 and out - absf(by.y) * gain <= 30.0:
		game.sound.play("cards_out")
		game.buzz.tap(12, 0.3)
	if not _glinted and out > _need() * 0.34:
		_glinted = true
		_maybe_glint()


## If something shiny is inside, one edge catches the light. Gold gives nothing away.
func _maybe_glint() -> void:
	for card in ids:
		if Catalog.rarity(card) == Catalog.Rarity.SHINY or Catalog.rarity(card) == Catalog.Rarity.FULL_BLEED:
			var side := -1.0 if randf() < 0.5 else 1.0
			var spot := cards[0].global_transform * Vector2(side * _in_size.x * 0.5, _in_size.y * randf_range(-0.42, -0.25))
			game.fx.glint(to_local(spot), 74.0, Color(0.92, 0.97, 1.0), 0.30)
			game.buzz.tap(8, 0.25)
			return


func _set_free() -> void:
	_free = true
	for i in range(cards.size() - 1, -1, -1):
		cards[i].reparent(self)
	for card in cards:
		_face_up(card)
	move_child(_moving, -1)


func _slide_done() -> void:
	step = Step.STACK
	_offset = Vector2.ZERO
	_grew = 1.0
	game.learned("slide")
	if cards.size() == 1:
		_reveal(true)


func _toss_wrapper() -> void:
	var old := pack
	pack = null
	old.empty = 1.0
	move_child(old, 0)
	game.sound.play("crumple")
	var number := mini(game.table.litter.size(), TableView.MOST_LITTER - 1)
	var goal := game.table.litter_spot(number)
	var from := old.position
	var turn := randf_range(-2.5, 2.5)
	var tween := create_tween()
	tween.tween_method(func(t: float) -> void:
		old.crumple = minf(1.0, t * 1.9)
		var away := clampf((t - 0.25) / 0.75, 0.0, 1.0)
		away = away * away * (3.0 - 2.0 * away)
		old.position = from.lerp(goal, away) - Vector2(0, sin(away * PI) * 60.0)
		old.rotation = turn * away
		old.size = _pack_size.lerp(_pack_size * 0.62, away)
		old.height = 10.0 + sin(away * PI) * 60.0
	, 0.0, 1.0, 0.42)
	var kind := Catalog.tier(box)
	tween.tween_callback(func() -> void:
		old.queue_free()
		game.table.add_litter(kind))


# --- Thumbing through -----------------------------------------------------------------------

func _push_off() -> void:
	var view := cards[0]
	var card := ids[0]
	cards.remove_at(0)
	ids.remove_at(0)
	game.sound.play("flick", 0.0, randf_range(0.95, 1.1))
	game.buzz.tap(10, 0.35)
	var fling := _speed.limit_length(2600.0)
	_offset = Vector2.ZERO
	view.reparent(_moving)
	if Catalog.rarity(card) == Catalog.Rarity.COMMON:
		var result := game.shop.put_common(card)
		result["card"] = card
		_fly(view, result["to"], fling, func() -> void: put_down.emit(result))
		game.learned("push")
	else:
		# Keep every sellable card within reach until the entire stack is revealed.
		aside.append(view)
		var spot := Vector2(-_card_size.x * 0.20, _hold_center.y - 45.0 + 48.0 * (aside.size() - 1))
		var tween := create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		tween.tween_property(view, "position", spot, 0.3)
		tween.tween_property(view, "rotation", -0.12, 0.3)
		tween.tween_property(view, "size", _card_size * 0.7, 0.3)
	game.save()
	if cards.is_empty():
		_next()
	elif cards.size() == 1 or Catalog.rarity(ids[0]) != Catalog.Rarity.COMMON:
		_reveal(cards.size() == 1)


## Send a card to the jar, the binder or the sold pile. It keeps the speed the thumb gave it.
func _fly(view: CardView, to: String, fling: Vector2, landed: Callable) -> void:
	var from := view.position
	var goal := {"jar": game.table.jar_mouth(), "binder": game.table.binder_spot(), "sold": Vector2(-260, from.y - 120.0)}[to] as Vector2
	var bend := from + fling * 0.16 + Vector2(0, -90)
	var turn := view.rotation
	var end_turn := turn + clampf(fling.x * 0.0012, -1.3, 1.3)
	var size := view.size
	var small := {"jar": 0.17, "binder": 0.20, "sold": 0.75}[to] as float
	view.shadow_strength = 0.5
	var tween := create_tween()
	tween.tween_method(func(t: float) -> void:
		var e := t * t * (3.0 - 2.0 * t)
		view.position = from.lerp(bend, e).lerp(bend.lerp(goal, e), e)
		view.rotation = lerpf(turn, end_turn, e)
		view.size = size.lerp(_card_size * small, e)
		view.height = 40.0 * (1.0 - e) + 60.0 * sin(e * PI)
		view.curl = view.curl * 0.9
		view.modulate.a = 1.0 if to == "sold" else clampf((1.0 - t) * 7.0, 0.0, 1.0)
	, 0.0, 1.0, 0.36)
	tween.tween_callback(func() -> void:
		view.queue_free()
		landed.call())


# --- The good card -----------------------------------------------------------------------------

func _reveal(last: bool) -> void:
	var card := ids[0]
	var rarity := Catalog.rarity(card)
	var view := cards[0]
	var fx := game.fx
	revealed.emit(card)
	match rarity:
		Catalog.Rarity.RARE:
			game.sound.play("snap")
			game.buzz.tap(16, 0.45)
			_hold_flash = 0.55
		Catalog.Rarity.SHINY:
			game.sound.play("shiny")
			game.buzz.pattern([[0.0, 30, 0.5], [0.07, 30, 0.6], [0.07, 40, 0.7], [0.08, 90, 0.9]])
			game.sweep(Color(0.80, 0.90, 1.0))
			fx.show_wall(card)
			fx.dark = 0.35
			fx.backdrop = 0.12
			fx.ray_burst(0.9)
			fx.rays(_hold_center, Color(0.70, 0.84, 1.0), 0.34, 0.6)
			_hold_flash = 1.0
		Catalog.Rarity.FULL_BLEED:
			game.sound.play("bleed")
			game.buzz.pattern([[0.0, 160, 1.0], [0.20, 60, 0.6]])
			fx.show_wall(card)
			fx.dark = 0.80
			fx.backdrop = 0.62
			fx.quake(9.0)
			fx.rays(_hold_center, Color(1, 1, 1), 0.30, 0.0)
			_hold_flash = 1.0
		Catalog.Rarity.GOLD:
			_gold(card, view)
		Catalog.Rarity.MISPRINT, Catalog.Rarity.PRISM, Catalog.Rarity.ALT_ART:
			_printing(card, view)
	if last:
		_hold(false)


## Let the unlisted card catch the light before the keep and sell targets appear.
func _printing(card: int, view: CardView) -> void:
	var rarity := Catalog.rarity(card)
	var color: Color = Look.RARITY[rarity]
	var fx := game.fx
	var special := rarity == Catalog.Rarity.ALT_ART
	busy = 0.55 if special else 0.28
	fx.calm()
	fx.show_wall(card)
	fx.dark = 0.82
	fx.backdrop = 0.36
	game.sound.hush(busy - 0.06)
	view.dim = 0.5
	var tween := create_tween()
	tween.tween_interval(busy - 0.05)
	tween.tween_callback(func() -> void:
		if not is_instance_valid(view) or not view in cards:
			return
		view.dim = 1.0
		game.sound.play("gold" if special else "bleed", -1.0, 1.12 if special else 0.82)
		game.buzz.pattern([[0.0, 50, 0.6], [0.10, 60, 0.8], [0.12, 160, 1.0]])
		fx.ray_burst(1.8 if special else 1.1)
		fx.rays(_hold_center, color, 0.68)
		fx.flash(0.55)
		for side in [-1, 1]:
			var at := _hold_center + Vector2(side * _card_size.x * 0.46, 0)
			fx.glint(at, 105, color)
			fx.bits(at, 50 if special else 20, [color, Look.INK, Look.GOLD if special else Look.KEEP], 650.0, 0.85)
		game.sweep(color)
		_hold_flash = 1.0)


## Everything stops for half a second. Then it doesn't.
func _gold(card: int, view: CardView) -> void:
	busy = 0.55
	game.sound.hush(0.55)
	game.fx.calm()
	game.fx.dark = 0.94
	view.dim = 0.30
	var tween := create_tween()
	tween.tween_interval(0.5)
	tween.tween_callback(func() -> void:
		var fx := game.fx
		game.sound.play("gold")
		game.buzz.pattern([[0.0, 260, 1.0], [0.30, 90, 0.8], [0.12, 90, 0.9], [0.12, 180, 1.0]])
		view.dim = 1.0
		fx.show_wall(card)
		fx.dark = 0.72
		fx.backdrop = 0.55
		fx.flash(0.95)
		fx.quake(20.0)
		fx.ray_burst(2.4)
		fx.rays(_hold_center, Color(1.0, 0.72, 0.25), 1.05)
		_hold_flash = 1.0
		game.sweep(Color(1.0, 0.80, 0.40))
		for i in 3:
			fx.bits(_hold_center + Vector2((i - 1) * 180, 0), 46, [Color("ffd873"), Color("ffb52e"), Color("fff2c4"), Color("d98a1c")], 1050.0, 0.9))


func _hold(is_gift: bool) -> void:
	step = Step.HOLD
	gift = is_gift
	_offset = Vector2.ZERO
	_grew = 0.0
	_label_targets()


func _label_targets() -> void:
	var card := ids[0]
	var hud := game.hud
	var box_of := Catalog.set_of(card)
	var row := Catalog.row_of(card)
	hud.can_sell = not gift
	hud.sell_text = Catalog.money(Catalog.value(card)) if not gift else "YOURS"
	hud.can_keep = gift or game.shop.can_keep(card)
	hud.keep_text = "KEEP"
	if gift:
		hud.keep_note = "SET COMPLETE"
	elif not hud.can_keep:
		hud.keep_text = "HAVE IT"
		hud.keep_note = "ALREADY IN THE BINDER"
	elif Catalog.is_extra(card):
		hud.keep_note = "NEW PRINT  ·  " + Catalog.RARITY_NAMES[Catalog.rarity(card)].to_upper()
	elif Catalog.slot_of(card) == Catalog.GOLD_SLOT:
		hud.keep_note = "GOLD"
	else:
		hud.keep_note = "%s %d OF 5" % [Catalog.row_title(box_of, row).to_upper(), game.shop.row_count(box_of, row) + 1]


func _choose(where: String) -> void:
	if step != Step.HOLD or busy > 0.0:
		return
	var card := ids[0]
	if (where == "keep" and not gift and not game.shop.can_keep(card)) or (where == "sell" and gift):
		game.sound.play("no")
		game.buzz.tap(20, 0.3)
		return
	var view := cards[0]
	cards.clear()
	ids.clear()
	view.reparent(_moving)
	view.flash = 0.0
	var fling := _speed.limit_length(1800.0)
	var tween := create_tween()
	if where == "keep":
		var result := {"to": "binder", "row": -1, "ticket": -1, "gold": -1, "bonus": 0} if gift else game.shop.keep(card)
		result["card"] = card
		game.sound.play("sleeve")
		tween.tween_property(view, "sleeve", 1.0, 0.13).set_trans(Tween.TRANS_SINE)
		tween.tween_callback(func() -> void:
			_fly(view, "binder", fling, func() -> void:
				game.sound.play("binder")
				game.buzz.tap(45, 0.8)
				put_down.emit(result)))
		game.learned("hold")
	else:
		var earned := game.shop.sell(card)
		view.price = Catalog.money(earned)
		game.sound.play("sticker")
		game.buzz.tap(22, 0.7)
		tween.tween_property(view, "sticker", 1.0, 0.10).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tween.tween_interval(0.10)
		tween.tween_callback(func() -> void:
			var rarity := Catalog.rarity(card)
			game.fx.coins(view.position, game.hud.cash_spot(), [3, 4, 9, 14, 30, 18, 24, 36][rarity])
			game.sound.play("coins", [-5.0, -4.0, 0.0, 1.0, 2.0, 1.0, 1.5, 2.0][rarity])
			_fly(view, "sold", Vector2(-900, -200), func() -> void: put_down.emit({"to": "sold", "card": card, "cents": earned})))
		game.learned("hold")
	game.save()
	_next()


func _next() -> void:
	game.fx.calm()
	_offset = Vector2.ZERO
	if not aside.is_empty():
		var view: CardView = aside.pop_back()
		cards = [view]
		ids = [view.card]
		view.reparent(self)
		_hold(false)
		return
	step = Step.IDLE
	gift = false
	finished.emit()


# --- Every frame --------------------------------------------------------------------------------

## How much of the card underneath can be seen past the one on top.
func uncovered() -> float:
	var x := clampf(1.0 - absf(_offset.x) / _card_size.x, 0.0, 1.0)
	var y := clampf(1.0 - absf(_offset.y) / _card_size.y, 0.0, 1.0)
	return 1.0 - x * y


func update(delta: float, tilt: Vector2) -> void:
	busy = maxf(0.0, busy - delta)
	var now := _path / maxf(delta, 0.001)
	_path = Vector2.ZERO
	_speed = _speed.lerp(now, 1.0 - exp(-delta * 24.0))
	var quick := 1.0 - exp(-delta * 15.0)
	_hold_flash = maxf(0.0, _hold_flash - delta * 1.15)
	for view in cards:
		view.tilt = tilt
	for view in aside:
		view.tilt = tilt
	for view: Node in _moving.get_children():
		if view is CardView:
			view.tilt = tilt
	if _strip:
		_strip.tilt = tilt
		_strip.position = _strip.position.lerp(_last + _strip_from, 1.0 - exp(-delta * 26.0))
		_strip.rotation = lerp_angle(_strip.rotation, clampf(_speed.x * 0.0004, -0.6, 0.6), quick)
		_strip.height = lerpf(_strip.height, 60.0, quick)
	_load_faces()
	if step == Step.SEALED:
		_update_sealed(delta, tilt, quick)
	elif step == Step.SLIDE:
		_update_slide(delta, tilt, quick)
	elif step == Step.STACK or step == Step.HOLD:
		_update_cards(delta, tilt, quick)
	var hud := game.hud
	hud.targets = move_toward(hud.targets, 1.0 if step == Step.HOLD and busy <= 0.0 else 0.0, delta * 5.5)
	hud.pull = _offset.x / DROP_FAR if step == Step.HOLD else 0.0
	if _target != "":
		hud.pull = -1.0 if _target == "sell" else 1.0


## Give the card faces their pictures as they finish loading, one a frame.
func _load_faces() -> void:
	if step != Step.SEALED and step != Step.SLIDE:
		return
	for i in cards.size():
		if cards[i].card < 0 and Art.is_ready(ids[i]):
			cards[i].show_card(ids[i])
			return


func _update_sealed(delta: float, tilt: Vector2, quick: float) -> void:
	pack.tilt = tilt
	if _act == "carry":
		_carry.step(delta, _pack_size, tilt)
		game.sound.hold("crinkle_loop", clampf((_carry.speed().length() - 60.0) / 1500.0, 0.0, 0.7), lerpf(1.1, 0.85, _carry.heft))
		return
	# Tension: the wrapper leans a little toward the pull, and the strip lifts with the thumb.
	var strength := clampf(_ripped / maxf(delta, 0.001) * 0.42, 0.0, 1.0)
	_ripped = 0.0
	_rip_level = lerpf(_rip_level, strength, 1.0 - exp(-delta * (34.0 if strength > _rip_level else 16.0)))
	if _rip_level > 0.03:
		game.sound.hold("tear_loop", 0.25 + _rip_level * 0.75, 0.82 + _rip_level * 0.5)
		game.buzz.grind(_rip_level)
	var pulling := Vector2.ZERO
	if _act == "tear" and pack.torn_amount() > 0.0:
		pulling = (_speed * 0.010).limit_length(16.0)
		pack.pull = lerpf(pack.pull, clampf(0.35 + pack.torn_amount() + _speed.length() * 0.0003, 0.0, 1.3), quick)
	else:
		pack.pull = lerpf(pack.pull, 0.15, quick * 0.5)
	pack.position = pack.position.lerp(_center + pulling, quick)
	pack.rotation = lerp_angle(pack.rotation, pulling.x * 0.0018, quick)
	pack.size = pack.size.lerp(_pack_size, quick)
	pack.height = lerpf(pack.height, 10.0, quick)
	pack.sway = pack.sway * (1.0 - quick)
	pack.turn = pack.turn.lerp(Vector2.ZERO, quick)
	pack.wrinkle = lerpf(pack.wrinkle, 0.32 + _rip_level * 0.5, quick)


func _update_slide(delta: float, tilt: Vector2, quick: float) -> void:
	var need := _need()
	if _letting_go:
		var rest := need + TURN_ROOM + 1.0
		var goal := rest - _down
		_up = move_toward(_up, goal, maxf(1900.0, _speed.length()) * delta)
	var out := _up + _down
	if not _free and out >= need:
		_set_free()
	if pack:
		pack.tilt = tilt
		pack.position = pack.position.lerp(_center + Vector2(0, _down + minf(_up, need) * 0.10), quick)
		pack.empty = lerpf(pack.empty, clampf(out / need, 0.0, 1.0), quick)
		pack.size = pack.size.lerp(_pack_size, quick)
		pack.rotation = lerp_angle(pack.rotation, 0.0, quick)
		pack.wrinkle = lerpf(pack.wrinkle, 0.35, quick)
	game.sound.hold("crinkle_loop", clampf(absf(_speed.y) / 2600.0, 0.0, 0.35) if _act == "slide" else 0.0)
	if not _free:
		for i in cards.size():
			cards[i].position = _in_pack(i) - Vector2(0, out)
			cards[i].tilt = tilt
		return
	var turned := clampf((out - need) / TURN_ROOM, 0.0, 1.0)
	var smooth := turned * turned * (3.0 - 2.0 * turned)
	var mouth := _center + Vector2(0, _in_pack(0).y - need + minf(need, _up) * 0.10 + _down)
	for i in cards.size():
		var view := cards[i]
		view.position = mouth.lerp(_hold_center, smooth) + Vector2(i * 0.7, i * 1.1) * (1.0 - smooth)
		view.size = _in_size.lerp(_card_size, smooth)
		view.turn = Vector2(sin(turned * PI) * 0.12, PI * (1.0 - smooth) * _spin_way)
		view.height = 30.0 + 50.0 * sin(turned * PI)
		view.shadow_strength = 0.55 if i == cards.size() - 1 else 0.0
	if turned > 0.45 and not has_meta("flipped"):
		set_meta("flipped", true)
		game.sound.play("cards_flip")
		game.buzz.tap(14, 0.4)
	if turned >= 1.0:
		remove_meta("flipped")
		_act = "" if _act == "slide" else _act
		_toss_wrapper()
		_slide_done()


func _update_cards(delta: float, tilt: Vector2, quick: float) -> void:
	if cards.is_empty():
		return
	var top := cards[0]
	var held := _act == "push" or _act == "hold"
	if not held:
		_offset = _offset.lerp(Vector2.ZERO, 1.0 - exp(-delta * 13.0))
	var holding := step == Step.HOLD
	_grew = lerpf(_grew, 1.0, quick)
	var size := _card_size * (1.0 + (0.03 if holding else 0.0))
	top.position = top.position.lerp(_hold_center + _offset, 1.0 - exp(-delta * (60.0 if held else 18.0)))
	# A slow, flat drag still takes the card through the reflected light.
	top.light_shift = ((_hold_center - top.position) / _card_size).limit_length(0.7) * game.tilt.strength
	top.size = top.size.lerp(size, quick)
	# It turns about the thumb, bends a little, and leans toward the press.
	var lever := -_press.y * 0.9 + 0.25
	var spin := clampf(_offset.x / _card_size.x * lever * 0.55, -0.5, 0.5)
	top.rotation = lerp_angle(top.rotation, spin, quick)
	var lean := Vector2.ZERO
	if held:
		lean = Vector2(_press.y * 0.16 - _speed.y * 0.00007, -_press.x * 0.22 + _speed.x * 0.00010)
	if holding:
		lean += Vector2(-tilt.y, tilt.x) * 0.16
	top.turn = top.turn.lerp(lean.limit_length(0.55), 1.0 - exp(-delta * 11.0))
	top.curl = lerpf(top.curl, clampf(_speed.x * 0.00016, -0.28, 0.28) if _act == "push" else 0.0, quick)
	top.height = lerpf(top.height, 58.0 if held or holding else 14.0, quick)
	top.shadow_strength = lerpf(top.shadow_strength, 0.6 if held or holding or cards.size() == 1 else 0.12, quick)
	top.flash = _hold_flash
	top.sleeve = clampf(_offset.x / DROP_FAR, 0.0, 1.0) * 0.55 if holding and game.hud.can_keep and _offset.x > 8.0 else 0.0
	var seen := uncovered()
	for i in range(1, cards.size()):
		var view := cards[i]
		view.position = view.position.lerp(_hold_center, quick)
		view.rotation = 0.0
		view.size = view.size.lerp(_card_size, quick)
		view.turn = Vector2.ZERO
		view.height = 12.0
		view.shadow_strength = 0.6 if i == cards.size() - 1 else 0.0
		view.dim = lerpf(0.80, 1.0, seen) if i == 1 else 0.8
	if step == Step.HOLD and busy <= 0.0:
		top.dim = lerpf(top.dim, 1.0, quick)
	elif step == Step.STACK:
		top.dim = 1.0
	if step == Step.STACK and cards.size() > 1 and held:
		_tease(seen)


## Sound for what can already be seen, and nothing more.
func _tease(seen: float) -> void:
	match Catalog.rarity(ids[1]):
		Catalog.Rarity.SHINY, Catalog.Rarity.FULL_BLEED:
			var strength := smoothstep(0.02, 0.5, seen)
			game.sound.hold("tease", strength * 0.9, 0.9 + strength * 0.35)
			if strength > 0.05:
				game.buzz.grind(strength * 0.28)
		Catalog.Rarity.GOLD, Catalog.Rarity.MISPRINT, Catalog.Rarity.PRISM, Catalog.Rarity.ALT_ART:
			game.sound.duck(smoothstep(0.02, 0.35, seen))


## A finished set's prize arrives the way a pulled Gold does, without the silence.
func celebrate() -> void:
	var card := ids[0]
	_gold(card, cards[0])


func reset() -> void:
	for view in cards + aside:
		view.queue_free()
	cards.clear()
	ids.clear()
	aside.clear()
	if pack:
		pack.queue_free()
		pack = null
	if _strip:
		_strip.queue_free()
		_strip = null
	step = Step.IDLE
	gift = false
	_act = ""

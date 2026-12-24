class_name Look
extends RefCounted
## Colors, type and the few shapes the interface is made of.

const HEAVY: Font = preload("res://assets/fonts/BigShouldersDisplay-ExtraBold.ttf")
const LABEL: Font = preload("res://assets/fonts/BarlowCondensed-Bold.ttf")
const BODY: Font = preload("res://assets/fonts/Barlow-SemiBold.ttf")

const INK := Color("f2f4f8")
const QUIET := Color("9aa3b2")
const COPPER := Color("f0b184")
const NIGHT := Color("0a0c12")
const GOLD := Color("ffcf5e")
const SELL := Color("ff7a35")
const KEEP := Color("6fd3ff")
## Border and light color of each box, matching its artwork.
const ACCENT := [
	Color("4f9dff"), Color("ffb14a"), Color("ff4fa8"), Color("9c8cff"), Color("5fd0d8"),
	Color("ff875b"), Color("acea72"), Color("55e4ee"), Color("ee6a72"), Color("ffcd5d"),
	Color("9adfff"), Color("ffa573"), Color("58e7b3"), Color("ff7146"), Color("ba92ff"),
]
const RARITY := [Color("aeb6c0"), Color("f1ece0"), Color("cfe4ff"), Color("ffffff"),
	Color("ffcf5e"), Color("ff658f"), Color("59fce3"), Color("e4a3ff")]


static func box(fill: Color, radius := 20, border := Color.TRANSPARENT, width := 0) -> StyleBoxFlat:
	var made := StyleBoxFlat.new()
	made.bg_color = fill
	made.set_corner_radius_all(radius)
	made.corner_detail = 10
	made.border_color = border
	made.set_border_width_all(width)
	made.anti_aliasing_size = 0.7
	return made


## Text centered on a point, with a soft dark edge so it reads on anything.
static func write(on: CanvasItem, font: Font, at: Vector2, text: String, size: int, color: Color, align := HORIZONTAL_ALIGNMENT_CENTER, edge := 0) -> float:
	var width := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var base := at.y + (font.get_ascent(size) - font.get_descent(size)) * 0.5
	var left := at.x
	if align == HORIZONTAL_ALIGNMENT_CENTER:
		left -= width * 0.5
	elif align == HORIZONTAL_ALIGNMENT_RIGHT:
		left -= width
	if edge > 0:
		on.draw_string_outline(font, Vector2(left, base), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, edge, Color(0, 0, 0, 0.75 * color.a))
	on.draw_string(font, Vector2(left, base), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)
	return width


static func fit(font: Font, text: String, size: int, room: float) -> int:
	while size > 10 and font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x > room:
		size -= 1
	return size

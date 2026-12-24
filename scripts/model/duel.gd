class_name Duel
extends RefCounted
## Cover three weather fronts with cards from the binder. Nothing leaves the binder.
## A match strengthens both neighbors, so the middle card can carry the whole line.

const PACKS := 3
const WEATHER := ["SUN", "RAIN", "GALE", "FROST", "STORM"]
const MATCH_BONUS := 3

var hand: Array[int] = []
var forecast: Array[int] = [-1, -1, -1]
var target: Array[int] = []
## Indices into hand. An empty front has no power, even with neighbors.
var line: Array[int] = [-1, -1, -1]
var practice: bool
var loan: bool
var prize: int
var _wins: int


static func tries(shop: Shop) -> int:
	@warning_ignore("integer_division")
	return maxi(0, int(shop.stats["ripped"]) / PACKS - int(shop.duel.get("wins", 0)))


static func weather(card: int) -> int:
	return Catalog.row_of(card) % WEATHER.size()


static func power(card: int) -> int:
	# Matches the printed number. A common can be as strong as a Gold.
	return 1 + (Catalog.slot_of(card) + 2 * Catalog.row_of(card) + Catalog.set_of(card)) % 5


func _init(shop: Shop, group: int, practice_round := 0) -> void:
	_wins = int(shop.duel.get("wins", 0))
	loan = shop.binder.size() < line.size()
	practice = loan or tries(shop) == 0
	prize = group * Catalog.GROUP_SIZE + Catalog.tier(Shop.row_prize(shop.best_box))
	# Reopening a duel deals the same puzzle without changing the next pack's luck.
	var pool: Array = shop.binder.keys()
	if loan:
		pool = Catalog.of_rarity(group * Catalog.GROUP_SIZE, Catalog.Rarity.COMMON)
	else:
		# A returning collector can leave the old objects on the Classics shelf.
		var first := group * Catalog.GROUP_SIZE
		var local := pool.filter(func(card: int) -> bool:
			var box := Catalog.set_of(card)
			return box >= first and box < first + Catalog.GROUP_SIZE)
		if local.size() >= 5:
			pool = local
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([pool, _wins, practice_round if practice else -1])
	for i in mini(5, pool.size()):
		hand.append(pool.pop_at(rng.randi_range(0, pool.size() - 1)))

	# Set targets from a legal play. Guarantee at least one matching weather
	# even for a tiny binder, then fill in the other distinct forecasts.
	var picks := range(hand.size())
	for i in line.size():
		line[i] = picks.pop_at(rng.randi_range(0, picks.size() - 1))
	var fronts := range(line.size())
	var available := range(WEATHER.size())
	for i in rng.randi_range(1, 2):
		var lane: int = fronts.pop_at(rng.randi_range(0, fronts.size() - 1))
		var kind := weather(hand[line[lane]])
		if kind in available:
			forecast[lane] = kind
			available.erase(kind)
	for lane in line.size():
		if forecast[lane] == -1:
			forecast[lane] = available.pop_at(rng.randi_range(0, available.size() - 1))
	for lane in line.size():
		target.append(maxi(1, score(lane) - rng.randi_range(0, 1)))
	line.fill(-1)


func matches(lane: int) -> bool:
	return line[lane] >= 0 and weather(hand[line[lane]]) == forecast[lane]


func score(lane: int) -> int:
	if line[lane] < 0:
		return 0
	var total := power(hand[line[lane]]) + MATCH_BONUS * int(matches(lane))
	if lane > 0 and matches(lane - 1):
		total += 1
	if lane + 1 < line.size() and matches(lane + 1):
		total += 1
	return total


## Swap two placed cards or return a displaced card to the hand. Drop outside to recall.
func place(pick: int, lane: int) -> void:
	var from := line.find(pick)
	if from >= 0:
		line[from] = line[lane] if lane >= 0 else -1
	if lane >= 0:
		line[lane] = pick


func held() -> int:
	var count := 0
	for lane in line.size():
		count += int(score(lane) >= target[lane])
	return count


func claim(shop: Shop) -> bool:
	if practice or tries(shop) == 0 or _wins != int(shop.duel.get("wins", 0)) or held() < line.size():
		return false
	shop.duel["wins"] = _wins + 1
	shop.tickets[prize] += 1
	return true

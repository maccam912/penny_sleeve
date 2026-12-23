# Art worth asking OpenAI for

The game is complete without any of this. Every card, wrapper and box already has rendered 3D art. These are the places where a painting would beat a render, best value first.

## How to add a picture

1. Save it under the exact name in the tables below, in `art/objects/` or `art/backdrops/`.
2. Run `tools/add_art.sh` (about 20 seconds). It refits the picture, gives it depth and foil lighting, and updates the card, binder, wrapper and box.
3. Commit the changes. To go back to the render, delete your picture and run `git checkout <old commit> -- assets`.

**Objects:** transparent PNG, portrait, 1024 × 1536. Size and position don't have to be exact. The object has to stand on its round black plinth, because the plinth is part of the picture.

**Settings:** any upright picture, 1024 × 1536 is ideal. No object, plinth, border or text.

The best way to keep the set matching is to upload the current picture from `assets/cards/object_<name>.webp` with the prompt and ask for a repaint in the same pose.

## Prompt for objects

Paste this and swap in the line from the table:

> Repaint this as a premium collectible trading card illustration: **[LINE FROM THE TABLE]**. Keep the same pose, camera angle and round black stone plinth with its thin glowing rim, and keep the plinth running off the bottom edge. Cinematic studio lighting, warm key light from the upper left, strong colored rim lights, rich believable materials, tiny scratches and wear, heroic and slightly larger than life, painted realism like a high-end game key art. Not cartoonish, not flat, no outlines. Fully transparent background. No text, no border, no smoke, no shadow outside the plinth. Portrait 1024 × 1536.

### 1. Soft and living things

Renders are weakest on fabric, fur and leaves, so these gain the most.

| File in `art/objects/` | Card | Line for the prompt |
| --- | --- | --- |
| `gas_22.png` | Bobblehead Dog | a glossy vintage dashboard bobblehead beagle with a red collar, big hopeful eyes, chipped enamel paint |
| `lost_22.png` | Teddy Bear in Transit | a well-loved mohair teddy bear with worn patches, glass eyes, a red bow and a paper luggage tag on its arm |
| `lost_17.png` | Photo of a Dog | an instant photo of a scruffy happy dog, tape on the top edge, slightly curled paper |
| `lost_14.png` | Jacket With $5 in It | a worn denim jacket standing as if worn by nobody, a five dollar bill peeking out of the chest pocket |
| `lost_01.png` | Right-Hand Glove | one chunky hand-knitted red wool glove, fingers spread, snowflake pattern |
| `garage_10.png` | Left Garden Glove | one cotton gardening glove with green rubber dots, dirt on the fingertips |
| `lost_11.png` | Scarf From an Aunt | a very long hand-knitted striped scarf in clashing colors, coiled and fringed |
| `house_10.png` | One Sock | one white athletic sock with red stripes standing upright, soft ribbed cotton |
| `house_23.png` | Houseplant That Won't Quit | a defiant snake plant in a terracotta pot, one leaf bent, new shoots coming up |
| `house_18.png` | The Comfy Chair | a sagging overstuffed velvet armchair with a dent in the seat and a throw pillow |
| `good_00.png` | Cloth Napkin | a white linen napkin folded into an elegant swan |
| `house_02.png` | The Big Bowl | a huge striped ceramic bowl overflowing with buttery popcorn |

### 2. The five Golds

The rarest cards in the game. Add to the prompt: *solid antique gold and brass, jewel-like highlights, reverent museum lighting.*

| File in `art/objects/` | Card | Line for the prompt |
| --- | --- | --- |
| `house_25.png` | Cookie Tin Full of Thread | an ornate gold and navy butter cookie tin, open, full of golden thread spools, needles and buttons |
| `garage_25.png` | Mower, First Pull | a gleaming gold push lawn mower, starter cord snapping back, one curl of smoke |
| `gas_25.png` | Restroom Key on a Hubcap | a battered chrome and gold hubcap with a small brass key chained to it on a red tag |
| `lost_25.png` | The Other Sock | one white athletic sock with stripes, woven from golden thread, standing upright and triumphant |
| `good_25.png` | Great Bucket | an ordinary galvanized bucket remade as a royal treasure, engraved gold with a laurel and a ruby |

### 3. Full Bleeds

These fill the whole screen when you pull one.

| File in `art/objects/` | Card | Line for the prompt |
| --- | --- | --- |
| `garage_18.png` | Ten-Speed Bike | a turquoise 1970s ten-speed road bike with taped drop handlebars and a leather saddle |
| `garage_23.png` | The Ladder | a paint-splattered wooden stepladder seen from low down, towering |
| `gas_18.png` | Pump Number Four | a red and white 1950s gas pump with a lit round number 4 globe |
| `gas_23.png` | The Big Sign | a tall roadside gas station sign with a starburst, arrow and glowing bulbs, no readable words |
| `lost_18.png` | Accordion, No Note | a red pearl accordion, bellows half open |
| `lost_23.png` | Suitcase That Hums | a battered leather suitcase with travel stickers, light leaking from the seams |
| `good_18.png` | Grandfather Clock | a tall carved walnut grandfather clock with a brass pendulum and moon dial |
| `good_23.png` | Upright Piano | a black lacquer upright piano with brass candle holders and a vase of flowers |

`house_18` and `house_23` are Full Bleeds too, and are in the first table.

## Prompt for settings

One setting is shared by a whole row, so each picture changes five cards, plus the whole screen behind a Full Bleed.

> Atmospheric background for a premium trading card: **[LINE FROM THE TABLE]**. Deep cinematic space, darker toward the bottom third where a title will sit, one strong light source behind the center, volumetric haze, floating dust and embers, painterly realism. Empty: no objects in the foreground, no people, no text, no border, no frame. Portrait 1024 × 1536.

| File in `art/backdrops/` | Row | Line for the prompt |
| --- | --- | --- |
| `house_4.png` | By the Door | a violent night thunderstorm over dark hills, forked lightning, blue and violet |
| `house_2.png` | Laundry Room | an enormous full moon over a calm midnight sea, deep blue |
| `garage_3.png` | Sports Corner | a packed night stadium under blazing floodlights, blue haze |
| `gas_3.png` | Forecourt | a synthwave sunset over an endless highway, hot pink and violet |
| `lost_0.png` | Pockets | a swirling violet nebula full of stars |
| `lost_4.png` | Night Bus | rain on a bus window at night, city lights as soft bokeh |
| `good_2.png` | Parlor | heavy crimson theater curtains with one spotlight |
| `good_3.png` | Den | a dark art deco hall of glowing gold arches |

The other rows follow the same pattern: `<set>_0` to `<set>_4` are the rows in binder order, and `<set>_5` is behind the Gold.

## For a store page, if you want one

These aren't used by the game yet, so any name works. Put them in `docs/`.

- **Feature graphic, 1024 × 500:** a hand tearing open a foil card pack on a dark table, light and holographic sparks bursting out of the opening, a copper penny in the foreground. No text.
- **Trailer still, 1920 × 1080:** a dark tabletop from above with five glowing foil packs, a clear penny sleeve, a glass jar of cards and a leather binder.

# Card art and prompts

## Stormlands and Far Skies

**Spoilers ahead.** Built-in ImageGen produced the [original atlases](../art/skies) from this [prompt set](../art/skies/prompts.json). Each sheet has three rows of three square paintings, read left to right. The first 25 paintings in each set match the order in [the catalog](../data/legends.json). The next is the Gold, and the final painting uses a style reserved for its alternate print. Keep those final paintings off packaging and regular binder sheets.

To reprint the weather sets, run `tools/add_art.sh skies` in a graphical session with Godot 4.8, Pillow, NumPy, SciPy and Playwright Chromium. The [atlas cutter](../tools/cut_skies.gd) extracts individual textures. The [printer](../tools/print/skies.py) sets names, flavor text, weather type and power, then prints the boxes, wrappers and edition marks. Godot renders the numbered binder sheets with the actual card shader. To test a single picture, run `tools/shot.sh lab one 130`.

## Classics

The five original sets use 130 object paintings, 30 settings and [one shared back](../art/back.png). Built-in OpenAI image generation repainted the original Blender renders and created the settings. The game adds the title, frame, depth and moving foil separately.

## Replacing a painting

1. Save the source PNG under its existing name. Objects use `art/objects/<set>_<slot>.png` with two digits from `00` to `25`. Settings use `art/backdrops/<set>_<row>.png` with one digit from `0` to `5`. The shared back uses `art/back.png` at a 5∶7 aspect ratio.
2. Run `tools/add_art.sh` with Godot 4.8 and a Python environment with Pillow, NumPy, SciPy and Playwright Chromium. This prints the card layers, wrappers, discarded packs, box panels and binder sheets. Set `BLENDER_BIN` to the Blender executable to also render the cards inside the glass jar.
3. Review the cards with `tools/shot.sh lab cards` and `tools/shot.sh foil_check`. The second command writes `build/shots/foil.png` and checks that the ink changes tint when the light moves and returns to its original color at rest.
4. Commit the sources and rebuilt assets together. Git LFS tracks both. The Android build uses the printed assets and excludes the source PNGs.

**Objects:** transparent PNG, portrait, 1024 × 1536. Size and position don't have to be exact. The object has to stand on its round black plinth, because the plinth is part of the picture.

**Settings:** any upright picture, 1024 × 1536 is ideal. No object, plinth, border or text.

Use the existing object as the pose and camera reference. The original renders are in `assets/cards/object_<set>_<slot>.webp` at commit `b6fd382`. Match the left and right rim lights in [looks.json](../tools/studio/looks.json) for that row. Leave a little space above the subject. Keep holographic highlights, sparkles and motion lines out of the painting so they can respond to movement in the shader.

## Prompt for objects

Paste this and swap in the line from the table:

> Repaint this as a premium collectible trading card illustration: **[LINE FROM THE TABLE]**. Keep the same pose, camera angle and round black stone plinth with its thin glowing rim, and keep the plinth running off the bottom edge. Cinematic studio lighting, warm key light from the upper left, strong colored rim lights, rich believable materials, tiny scratches and wear, heroic and slightly larger than life, painted realism like a high-end game key art. Not cartoonish, not flat, no outlines. Fully transparent background. No text, no border, no smoke, no shadow outside the plinth. Portrait 1024 × 1536.

### Soft and living things

Fabric, fur and leaves need texture that reads even in the binder.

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

### The five Golds

The rarest cards in the game. Add to the prompt: *solid antique gold and brass, jewel-like highlights, reverent museum lighting.*

| File in `art/objects/` | Card | Line for the prompt |
| --- | --- | --- |
| `house_25.png` | Cookie Tin Full of Thread | an ornate gold and navy butter cookie tin, open, full of golden thread spools, needles and buttons |
| `garage_25.png` | Mower, First Pull | a gleaming gold push lawn mower, starter cord snapping back, one curl of smoke |
| `gas_25.png` | Restroom Key on a Hubcap | a battered chrome and gold hubcap with a small brass key chained to it on a red tag |
| `lost_25.png` | The Other Sock | one white athletic sock with stripes, woven from golden thread, standing upright and triumphant |
| `good_25.png` | Great Bucket | an ordinary galvanized bucket remade as a royal treasure, engraved gold with a laurel and a ruby |

### Full Bleeds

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

### Other objects

Preserve details that identify a particular item, including the number on the gas pump, the warning on the lunchbox, Dana’s name on the calculator and RICK on the bowling ball. Leave other incidental writing off the illustration.

#### Around the House

| File in `art/objects/` | Card | Line for the prompt |
| --- | --- | --- |
| `house_00.png` | Burnt Wooden Spoon | a long wooden stirring spoon leaning diagonally, with deep wood grain and a charred black scorch up one side of its bowl |
| `house_01.png` | Lid Without a Pot | a lone domed stainless pot lid standing on edge, fine scuffs, dark bakelite knob, no pot |
| `house_03.png` | Drawer That Sticks | a stubborn ivory-painted kitchen drawer removed from its cabinet, old brass knob, wooden spoons, whisks and forks awkwardly protruding |
| `house_04.png` | Last Clean Mug | a clean cream stoneware coffee mug with a hand-dipped teal glaze on the bottom half, one tiny chip |
| `house_05.png` | Half a Roll of Tape | half a roll of clear amber packing tape, cardboard core, the glossy loose end peeled up |
| `house_06.png` | Dead Battery, Probably | a single worn black and copper household battery, tiny turquoise corrosion crystals growing around its positive end |
| `house_07.png` | Key to Something | an old-fashioned tarnished brass skeleton key with a pierced trefoil bow and rubbed teeth |
| `house_08.png` | Takeout Menu | a slightly greasy, folded red and ivory paper takeout menu with a golden emblem, rows of short typographic rules, three pleated steamed dumplings on the plinth |
| `house_09.png` | The Good Scissors | a pair of slightly open polished steel fabric shears standing tips up, two distinct black handle loops and one brass pivot |
| `house_11.png` | Clothespin | a single sun-bleached wooden clothespin with a worn galvanized coil spring |
| `house_12.png` | Mystery Spray Bottle | a translucent blue household spray bottle with a red and white trigger nozzle, tiny water beads and one blue question mark on its white paper label |
| `house_13.png` | Iron | a vintage turquoise electric clothes iron, black bakelite handle, worn chrome soleplate, little braided cord |
| `house_14.png` | Good Bucket | one humble well-used galvanized steel pail with a raised wire bail and red wooden grip, a few water spots, faithful to the original silhouette |
| `house_15.png` | Remote With No Back | a scuffed black TV remote with soft multicolored rubber keys and two loose batteries slipping out behind it |
| `house_16.png` | Couch Penny | a worn oversized copper penny standing upright amid a few lint fibers, a large embossed 1¢ and three little stars |
| `house_17.png` | Lamp With a Trick to It | a vintage emerald glazed ceramic table lamp with a softly glowing ivory fabric shade and a short brass bead pull chain |
| `house_19.png` | Last Puzzle Piece | a single chunky interlocking cardboard jigsaw puzzle piece printed with blue sky and cream clouds, softly frayed edges |
| `house_20.png` | Inside-Out Umbrella | a red fabric umbrella blown inside out by a storm, inverted canopy, visible bent metal ribs and a curved wooden handle |
| `house_21.png` | Loose Button | one glossy marbled dark green four-hole coat button with a dangling strand of tan thread, thread crossed through its center |
| `house_22.png` | Step Stool | a sturdy old two-step stool with chipped ivory paint and worn oak treads |
| `house_24.png` | Flashlight That Works | a working navy blue ridged metal flashlight with red switch, bright glass lens pointing diagonally up towards us |

#### The Garage

| File in `art/objects/` | Card | Line for the prompt |
| --- | --- | --- |
| `garage_00.png` | Bent Nail | a single long crooked steel nail with a striking bend in its shank and hammered head |
| `garage_01.png` | Stripped Screw | one close-up of a tarnished steel screw, its cross-shaped drive recess badly rounded out and stripped |
| `garage_02.png` | Tape Measure | a scratched chunky yellow and black tape measure with short extended yellow steel tape, tick marks and curled metal hook |
| `garage_03.png` | Old Vise | a heavy worn cast iron bench vise, chipped teal enamel, steel jaws, working screw and T bar |
| `garage_04.png` | Perfectly Fine Hammer | a well-used steel claw hammer with a smooth amber hickory handle, nicked head and patina |
| `garage_05.png` | Stiff Paintbrush | a stiff house painter's brush with red wood handle and brass ferrule, bristles fused with dried cream paint |
| `garage_06.png` | Can of Old Beige | a metal can of old beige house paint, dried beige drips down the sides, wire bail, vintage blue stripe and beige swatch on paper label |
| `garage_07.png` | Tangled Extension Cord | a hopelessly knotted orange extension cord with black rubber ends, a three-prong plug and a socket |
| `garage_08.png` | Spray for Squeaks | a blue and yellow vintage aerosol lubricant can with a red nozzle and thin red straw projecting to the left |
| `garage_09.png` | The Level | a carpenter's yellow metal spirit level, with three green bubble vials, worn black end caps and chips in the paint |
| `garage_11.png` | Cracked Flowerpot | a cracked weathered terracotta flowerpot with a single blooming dandelion growing from it and a small chip of clay below |
| `garage_12.png` | Kinked Hose | a coiled green garden hose with one obvious folded kink above its loops and a brass coupling |
| `garage_13.png` | Rake, Lying in Wait | a weathered garden rake standing tines up with wooden handle, red metal rake head and several dry autumn leaves at its base |
| `garage_14.png` | Borrowed Wheelbarrow | an old red metal wheelbarrow with one wheel, wooden handles, full of soil with a few daisies growing out |
| `garage_15.png` | Flat Basketball | a partially deflated orange basketball, indented at the crown, worn pebbled leather, deeply recessed black seams |
| `garage_16.png` | Dog's Tennis Ball | a very well-chewed yellow tennis ball with torn, wet, fuzzy felt, a little moisture dripping from it |
| `garage_17.png` | Bike Pump | a red metal bicycle floor pump with a wooden T-handle, round pressure gauge, and a loop of black rubber hose |
| `garage_19.png` | Cooler With Wheels | a sun-faded red wheeled picnic cooler with a white lid, small wheels and an extended metal pull handle |
| `garage_20.png` | Zip Tie | one white nylon zip tie fastened into an open round loop with its locking head and ridged free tail visible |
| `garage_21.png` | Jar of Loose Screws | a clear glass jar overflowing with small loose mismatched screws, brass lid and a few more screws on the base, a worn blank tape label |
| `garage_22.png` | Christmas Lights | a knotted string of vintage multicolored Christmas lights on dark green wire, one visibly broken bulb, glass reflections |
| `garage_24.png` | Red Toolbox | a sturdy bright red enameled steel toolbox with chrome latches and black handle, scuffed edges, socket and wrench resting beside it |

#### Gas Station

| File in `art/objects/` | Card | Line for the prompt |
| --- | --- | --- |
| `gas_00.png` | Scratched Ticket | a vintage scratch ticket with three rows of partly scratched silver circles revealing sevens and a prize, copper coin and scratch dust below |
| `gas_01.png` | Take-a-Penny Dish | a small black take-a-penny dish full of assorted gleaming and worn copper pennies, a tiny cream sign with a single raised copper cent symbol |
| `gas_02.png` | Pine Air Freshener | a single pine tree shaped green fiberboard car air freshener dangling from its thin white string |
| `gas_03.png` | Wolf Lighter | a flip-top chrome pocket lighter burning with a single small flame, airbrushed howling wolf and full moon on the case |
| `gas_04.png` | Rack Sunglasses | inexpensive black sunglasses with rosy tinted lenses and a small yellow price tag |
| `gas_05.png` | Stack of Napkins | a tall stack of cream paper napkins, with a vintage chrome diner napkin dispenser behind and one loose napkin |
| `gas_06.png` | Ketchup Packet | a single crumpled glossy red ketchup sachet, a white emblem with a tomato illustration, torn corner oozing a drop of ketchup |
| `gas_07.png` | Roller Dog, Hour Nine | wrinkled overcooked hot dogs still turning on a small convenience store stainless roller grill |
| `gas_08.png` | Nacho Cheese Pump | a stainless pump dispenser pouring thick molten orange nacho cheese onto chips in a small paper tray |
| `gas_09.png` | Blue Slush | an icy electric blue frozen slush in a clear domed plastic cup, condensation, striped red and white straw |
| `gas_10.png` | Bag of Ice | a tied crinkled transparent plastic bag full of glistening ice cubes, a blue snowflake emblem, a few escaped cubes on the plinth |
| `gas_11.png` | Dented Can | a deeply dented scarlet aluminum soda can with a white wave, glistening with condensation |
| `gas_12.png` | Pint of Chocolate Milk | a single pint brown and white paper carton of chocolate milk with a red bendy straw and a tiny splash of chocolate milk |
| `gas_13.png` | Enormous Energy Drink | an exceptionally tall black aluminum energy drink can with a lime lightning bolt graphic, cold condensation |
| `gas_14.png` | Orange Soda | a vintage open clear glass bottle of vivid orange soda with striped paper straw, blank cream paper band and crown cap on the plinth |
| `gas_15.png` | Long Receipt | an absurdly long curling thermal receipt with short gray item lines and a little barcode, one tiny pack of pink chewing gum below |
| `gas_16.png` | Squeegee | a wet gas station windshield squeegee, yellow sponge and worn black blade, orange handle, droplets clinging underneath |
| `gas_17.png` | Air Machine | a vintage red coin-operated air pump for car tires with a cream illuminated top panel, pressure gauge, and looped black rubber hose |
| `gas_19.png` | Working Pay Phone | an old brushed-steel public payphone with black handset, chrome armored cord, blue header and a metal keypad |
| `gas_20.png` | Refolded Map | a creased accordion-fold highway map, colored road lines, river, a red map pin, irregular folds |
| `gas_21.png` | Beef Stick | a long thin smoked beef snack stick half unwrapped in torn shiny red and gold packaging |
| `gas_24.png` | Large Coffee | an oversized white paper takeaway coffee cup with a black plastic lid and ribbed brown cardboard sleeve, tiny drips of coffee on the plinth |

#### Lost and Found

| File in `art/objects/` | Card | Line for the prompt |
| --- | --- | --- |
| `lost_00.png` | One Earbud | a lone pearl-white wireless earbud with soft silicone tip, dark mesh grilles, small pocket scratches |
| `lost_02.png` | Ring of Nine Keys | exactly nine different old brass and steel house keys fanning out from one steel split ring with a small stamped leather fob |
| `lost_03.png` | Stopped Watch | an antique gold pocket watch with a fine chain, ivory dial and stopped hands behind scratched glass |
| `lost_04.png` | Somebody's Glasses | large round prescription spectacles with tortoiseshell rims and clear thick lenses |
| `lost_05.png` | Chewed Pencil | a sharpened yellow pencil with obvious tooth marks in the wood near the battered pink eraser |
| `lost_06.png` | Lunchbox, Do Not Open | a battered red domed metal school lunchbox, latched shut, a little alarming green slime leaking from the seam and a paper warning label |
| `lost_07.png` | Retainer Case | a turquoise clamshell case open to show a pink acrylic dental retainer with a delicate curved metal wire |
| `lost_08.png` | Plastic Recorder | a school soprano recorder, ivory plastic with a translucent brown mouthpiece and seven small finger holes |
| `lost_09.png` | Dana's Calculator | a worn pocket calculator with small gray rubber number keys, orange function keys, LCD digits and a little strip of masking tape with the owner's name |
| `lost_10.png` | Unclaimed Hat | a soft worn tan felt fedora with an indented crown, creased brim and dark brown ribbon |
| `lost_12.png` | One Small Boot | one small child's shiny red rubber rain boot with white handles and a yellow star, droplets of rain and a dark rubber sole |
| `lost_13.png` | Duck-Head Umbrella | a furled midnight blue umbrella standing tip down with a charming carved yellow duck's head handle and orange bill |
| `lost_15.png` | Unlabeled Cassette | a vintage black compact audio cassette with two visible tape reels and a completely blank cream label with orange stripes |
| `lost_16.png` | Cat's-Eye Marble | a large transparent cat's-eye glass marble with a twisted ribbon of aqua, yellow and orange glass inside, two tiny marbles, realistic refraction |
| `lost_19.png` | Rick's Bowling Ball | a polished purple and blue marbled bowling ball with three finger holes and a single engraved gold name |
| `lost_20.png` | Bus Transfer | a long vintage paper bus transfer slip, red band, faded date grid, punched holes and worn corners |
| `lost_21.png` | Paperback, Last Page Gone | a worn red pulp mystery paperback with a small dagger motif on its cover and a torn-out last page at its foot |
| `lost_24.png` | Snow Globe | a clear glass snow globe containing a miniature snow-covered cabin with warm glowing windows, tiny pines and drifting snow, on a carved wooden foot |

#### The Good Stuff

| File in `art/objects/` | Card | Line for the prompt |
| --- | --- | --- |
| `good_01.png` | Little Fork | a tiny elegant silver three-tined dessert fork with engraved gold details, beside a single red cherry |
| `good_02.png` | Gravy Boat | a fine white porcelain gravy boat with a cobalt stripe, gold trim, slender handle and curved lip, on a matching saucer |
| `good_03.png` | Crystal Bowl | a brilliant footed cut crystal bowl with a scalloped rim holding colorful wrapped hard candies, light refracting through the glass |
| `good_04.png` | The Good Plates | a stack of the finest porcelain dinner plates, ivory with cobalt flowers and gold edging, one standing upright |
| `good_05.png` | Fountain Pen | a slim navy lacquer fountain pen with gold trim, its intricate gold nib just touching a tiny pool of blue ink |
| `good_06.png` | Brass Paper Clip | a polished brass paper clip binding a small sheaf of blank ivory paper, macro close-up |
| `good_07.png` | Letter Opener | an ornate silver letter opener with engraved blade, emerald handle, and brass guard, like a tiny ceremonial sword |
| `good_08.png` | Wax Seal | a deep red wax seal embossed with a single letter P, with its matching brass stamp with turned wooden handle and little drops of sealing wax |
| `good_09.png` | Globe With Old Countries | a vintage turquoise terrestrial globe with faded ochre continents, brass meridian and turned walnut foot |
| `good_10.png` | Coaster | an ornate round burgundy leather drink coaster with gilded sunburst motif, matching stack and small glass of amber liquid beside it |
| `good_11.png` | Matchbook From Somewhere Nice | a partly used dark green and gold matchbook standing open with just two red-tipped matches left |
| `good_12.png` | Mantel Clock | a small ornate antique walnut mantel clock with cream dial, brass trim, curved shoulders and gilt feet |
| `good_13.png` | Opera Glasses | a vintage pair of opera glasses, beautifully inlaid mother of pearl and brass with an elegant side handle and glass lenses |
| `good_14.png` | Turntable | a vintage walnut turntable with one black vinyl record, small coral label and a metal tonearm tracking its grooves |
| `good_15.png` | Cork From That Night | a single champagne cork with a loosened wire cage and a few small champagne droplets |
| `good_16.png` | Decorative Pear | a glossy painted plaster pear with a blush of red on yellow, curved gilded stem, tiny chip showing chalky white plaster |
| `good_17.png` | Undefeated Knight | a single noble black polished chess knight with sculpted horse mane, fine gold inlay and a weighted circular base |
| `good_19.png` | Typewriter | a vintage deep green mechanical typewriter with gleaming round chrome keys, a sheet of blank cream paper loaded in the carriage |
| `good_20.png` | Real Bow Tie | a burgundy silk bow tie with tiny gold polka dots, tied slightly unevenly by hand |
| `good_21.png` | Fancy Soap | a pearly shell-shaped pink soap bar on a white porcelain soap dish with gold rim, a few translucent bubbles |
| `good_22.png` | Inherited Skillet | an heirloom seasoned black cast iron skillet angled towards the viewer, one sunny-side up egg sizzling inside |
| `good_24.png` | Brass Telescope | a polished antique brass telescope with warm brown leather wrapping on a slim three-legged tripod |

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
| `house_0.png` | Kitchen | fiery orange and copper wisps of smoke unfurling against very dark umber, like the glow of a stove at dusk |
| `house_1.png` | Junk Drawer | mystical shafts of mint light penetrating deep teal atmospheric mist at the far end of a dim space with a warm amber edge |
| `house_3.png` | Living Room | a cozy, softly blurred red brick hearth with a roaring fire and golden sparks rising through dark red shadows |
| `house_5.png` | Gold | a warm antique gold starburst under concentric halos of brass filigree high in the haze of a dark, opulent round gallery |
| `garage_0.png` | Workbench | a blazing foundry furnace at the far end of a workshop, fiery sparks arcing through steel blue shadows |
| `garage_1.png` | Paint Shelf | windswept sand dunes under a dust-filled peach sunset sky, deep mauve shadows and ripples of golden light |
| `garage_2.png` | Yard | sunbeams streaming through a rich, green wooded hollow, towering trees framing an open misty clearing |
| `garage_4.png` | Rafters | strong amber afternoon light piercing the slats of a huge high timber loft with silhouetted rafters and motes of dust |
| `garage_5.png` | Gold | an opulent cavernous vaulted iron hall with concentric sunburst gold ribs around a brilliant distant amber glow |
| `gas_0.png` | Counter | an abstract swirling luminous elliptical portal of neon pink and electric cyan, deep violet night haze |
| `gas_1.png` | Hot Case | flame orange rolls of smoke over a dark crimson glow, sparks of yellow light floating upwards |
| `gas_2.png` | Cooler | intense turquoise and violet aurora borealis rolling over layers of icy dark mountains with pinprick stars |
| `gas_4.png` | Road Trip | a long empty two-lane highway disappearing into blue-black night, glowing blurred red and gold trails of passing lights |
| `gas_5.png` | Gold | a glorious concentric golden sunburst of warm luminous art deco light tubes radiating through deep amber haze |
| `lost_1.png` | School Bus | a spectacular meteor shower of long warm comets against an indigo sky above the silhouettes of rolling hills |
| `lost_2.png` | Coat Check | an endless neoclassical arcade with tall marble columns looming out of violet and bronze fog |
| `lost_3.png` | Back Shelf | a shadowy sapphire crystal cave with massive amethyst and teal crystal formations framing a glowing misty opening |
| `lost_5.png` | Gold | golden rings of light and star dust swirling concentrically through the vaulted depths of a vast dark and mysterious celestial palace |
| `good_0.png` | China Cabinet | a jade marble colonnade in an elegant palace, beams of golden morning light streaming past tall columns |
| `good_1.png` | Writing Desk | swirls of dark midnight blue ink unfurling like silk in water, fine golden tendrils and motes of light |
| `good_4.png` | Top Shelf | a high mountain summit bathed in rose and gold light rising out of dark clouds at sunrise |
| `good_5.png` | Gold | a grand gilded palace dome with ornamental golden sunburst tracery, luminous concentric arches and rays of liquid gold in dark mist |

Rows 0–4 follow binder order. Row 5 is the setting for the Gold in that set.

## Shared card back

Use the original back as the layout reference. Keep the navy paper, fine copper guilloche, narrow border and central tilted sleeve with a worn copper penny embossed with a single 1. Use warm light from the upper left, a cool edge reflection and small bevels and scratches on the metal. Preserve the two lines of widely spaced lettering, ORDINARY LEGENDS and PENNY SLEEVE.

## Store artwork

- [Feature graphic](feature.png), 1024 × 500. Show a hand tearing open a foil card pack on a dark table, light and holographic sparks bursting out of the opening, a copper penny in the foreground. No text.
- [Trailer still](trailer.png), 1920 × 1080. Show a dark tabletop from above with five glowing foil packs, a clear penny sleeve, a glass jar of cards and a leather binder.

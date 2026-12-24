# Penny Sleeve

[![Penny Sleeve APK](https://github.com/maccam912/penny_sleeve/actions/workflows/android.yml/badge.svg)](https://github.com/maccam912/penny_sleeve/actions/workflows/android.yml)

![The Stormlands and Far Skies shelves, a dragon reveal and Weather Duel](docs/forecast.webp)

Pick a box. Pick a pack from the ten inside. Rip it open, keep what you love, sell the rest, and go again.

Penny Sleeve is a portrait Android game about opening trading cards, built with Godot 4.8. Hunt dragons in a supercell, follow foxes through a sunshower and look for cryptids in the headlights. Stormlands and Far Skies add 260 cards across ten weather-themed sets. The original 130 cards live on the Classics shelf. There are no ads, purchases, timers or accounts, and it runs offline.

## Install on Android

Open the [latest release](https://github.com/maccam912/penny_sleeve/releases/latest), download the `PennySleeve-<build>.apk` file, and open it on an ARM Android device running Android 7 or later. Each release includes `SHA256SUMS.txt` for verification. To find a specific build, browse [all releases](https://github.com/maccam912/penny_sleeve/releases).

## How to play

- **Pick a shelf.** Swipe across the boxes or tap a tab. The first box on every shelf is always free.
- **Lift** a pack out of the box and feel it swing. Drop it on the table to buy it, or put it back for free.
- **Rip** across the top in either direction, as straight or as crooked as you like, then pull the cards up.
- **Thumb through** the stack. Push cards away slowly or flick them. If you hit more than one sellable card, each waits its turn at the side.
- **Hold it.** Tilt your phone to move the foil.
- **Put it down.** Drag left to sell, right to keep. Before opening another pack, you can take back each sale once, newest first.

The label tracks the Shinies and Full Bleeds still inside. Once you've found every hit it lists, the rest of the box is free. Every pack can surprise you, even the very last free one. A special print comes in addition to the five regular cards.

Kept cards go in the binder. Finish a row of five for a free pack, and all 25 numbered cards for the set's Gold. Special prints get their own gallery when you keep one. Extra commons go in the jar, and forty of them buy a pack.

Settings has switches for sound, vibration and gentle motion, which calms the tilt, shaking and flashes.

## Weather Duel

Tap **Duel** on the shelf for an optional puzzle. Place three cards from your hand to meet all three targets. A matching weather type adds 3 to the card's printed power and 1 to each neighboring card. A weak match in the middle can help both sides. Drag to swap, or tap a card and then a front. Try as many arrangements as you like. You keep every card.

Practice is free. Every three packs you open earn a prize duel, and unused duels carry over. Winning gives you a pack on the current shelf at the highest price tier you've opened, with a minimum of the first paid tier. Once you've collected five cards on a shelf, that shelf supplies the whole hand.

## Development

Install Git LFS before cloning. The repository contains all the art, fonts and audio.

```sh
git lfs install
git clone https://github.com/maccam912/penny_sleeve.git
cd penny_sleeve
git lfs pull
export GODOT_BIN=godot
python3 tools/check.py
"$GODOT_BIN" --path .
```

On a computer, the mouse is your thumb and its position tilts the cards.

The rules live in [scripts/model](scripts/model) and know nothing about the screen. [tools/check.py](tools/check.py) imports the project and runs these tests side by side:

- `start_test` opens the game the way a phone does.
- `rules_test` deals 60,000 packs and checks the odds, prices, labels, rewards and saves.
- `flow_test` plays the real screen with a pretend thumb, including a six-card pack, undoing multiple sales and closing the game mid-pack.
- `pages_test` checks shelf switching, binder navigation and the special print gallery.
- `duel_test` tries every arrangement in 500 deals, then plays a duel and checks that its prize survives a restart.
- `monkey_test` pokes at random for 40 seconds and checks that nothing gets stuck or lost.

Two more tools help when changing things:

```sh
# How fast do different kinds of player reach the $250 box?
"$GODOT_BIN" --headless --script res://tools/simulate.gd
# Play a few packs in a window and save pictures to build/shots: seed, box, optional "gold"
tools/shot.sh play 9 5
```

### Android builds

Install the matching Godot export templates and configure the Android SDK and Java paths in Godot. For a local debug build, run the following from a fresh checkout after importing.

```sh
mkdir -p build
"$GODOT_BIN" --headless --export-debug Android build/PennySleeve-debug.apk
```

[Android CI](.github/workflows/android.yml) builds every commit introduced by a push to `main`. Each job checks LFS, imports, tests, signs and verifies its APK. A manual dispatch rebuilds the selected `main` revision. Signing uses the repository secrets `ANDROID_KEYSTORE_BASE64` and `ANDROID_KEY_PASSWORD` with the alias `penny_sleeve`. Keys stay outside the project.

Each successful build gets a GitHub release tagged `build-<number>`. The build number matches the Android version code and equals the workflow run number times 1000 plus the commit's one-based position in the push. The highest published build stays **Latest** even if an older run finishes later. Rerunning a job preserves existing releases.

### Art and sound

- The new sets use original fantasy illustrations made with OpenAI image generation. Classics used the original [Blender models](tools/studio) as pose references. The [art guide](docs/art-requests.md) covers both printing workflows and contains spoilers.
- [tools/surfaces.py](tools/surfaces.py) stores the orientation of each foil facet and the distribution of glitter. The [card shader](shaders/card.gdshader) calculates the colors and reflections from phone tilt, card rotation, bend and drag. Run `tools/shot.sh foil_check` in a graphical session to test the foil finishes with the artwork held still.
- The sounds were generated with ElevenLabs. [tools/generate_sfx.py](tools/generate_sfx.py) contains the prompts and [tools/levels.py](tools/levels.py) evens out their loudness. No key is needed to play or build.
- [Big Shoulders Display](https://fonts.google.com/specimen/Big+Shoulders+Display), [Barlow](https://fonts.google.com/specimen/Barlow) and Barlow Condensed are bundled under the SIL Open Font License, as are Young Serif and Kalam, which only appear as lettering on objects. The licenses are in [assets/fonts](assets/fonts) and [tools/studio/fonts](tools/studio/fonts).
- Made with [Godot Engine](https://godotengine.org). See the [engine license](assets/Godot.txt).

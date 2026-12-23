# Penny Sleeve

[![Penny Sleeve APK](https://github.com/maccam912/penny_sleeve/actions/workflows/android.yml/badge.svg)](https://github.com/maccam912/penny_sleeve/actions/workflows/android.yml)

![The shelf, a pack being torn, a shiny card and a full bleed card](docs/screens.png)

Pick a box. Pick a pack from the ten inside. Rip it open, keep what you love, sell the rest, and go again.

Penny Sleeve is a portrait Android game about opening trading cards, built with Godot 4.8. There are 130 cards across five sets, and every one is an ordinary object treated like a legend. Nothing moves unless your thumb moves it. There are no ads, purchases, timers or accounts, and it runs offline.

## Install on Android

Open the [latest release](https://github.com/maccam912/penny_sleeve/releases/latest), download the `PennySleeve-<build>.apk` file, and open it on an ARM Android device running Android 7 or later. Each release includes `SHA256SUMS.txt` for verification. To find a specific build, browse [all releases](https://github.com/maccam912/penny_sleeve/releases).

## How to play

- **Lift** a pack out of the box and feel it swing. Drop it on the table to buy it, or put it back for free.
- **Rip** across the top in either direction, as straight or as crooked as you like, then pull the cards up.
- **Thumb through** the stack. Push cards away slowly or flick them. The best card is always last, and you can peel it as slowly as you want.
- **Hold it.** Tilt your phone to move the foil and look around the object.
- **Put it down.** Drag left to sell, right to keep. A sale can be taken back until you open the next pack.

The label on each box says what is still inside. Once you've found every hit it lists, the rest of the box is free. The first box is always free.

Kept cards go in the binder. Finish a row of five for a free pack, and a whole set for its Gold. Extra commons go in the jar, and forty of them buy a pack.

Settings has switches for sound, vibration and gentle motion, which calms the tilt, shaking and flashes.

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
- `flow_test` plays the real screen with a pretend thumb, including closing the game mid-pack.
- `monkey_test` pokes at random for 40 seconds and checks that nothing gets stuck or lost.

Two more tools help when changing things:

```sh
# How fast do different kinds of player reach the $250 box?
"$GODOT_BIN" --headless --script res://tools/simulate.gd
# Play a few packs in a window and save pictures to build/shots: seed, box, optional "gold"
tools/shot.sh play 9 3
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

- The 130 objects were painted with OpenAI image generation using the original [Blender models](tools/studio) as pose references. The [art guide](docs/art-requests.md) lists the paintings, shared settings and how to replace them. [tools/print](tools/print/print.py) makes the depth maps, card layers, wrappers and boxes.
- [tools/surfaces.py](tools/surfaces.py) stores the orientation of each foil facet and the distribution of glitter. The [card shader](shaders/card.gdshader) calculates the colors and reflections from phone tilt, card rotation, bend and drag. Run `tools/shot.sh foil_check` in a graphical session to test a Shiny, a Full Bleed and a Gold with the artwork held still.
- The sounds were generated with ElevenLabs. [tools/generate_sfx.py](tools/generate_sfx.py) contains the prompts and [tools/levels.py](tools/levels.py) evens out their loudness. No key is needed to play or build.
- [Big Shoulders Display](https://fonts.google.com/specimen/Big+Shoulders+Display), [Barlow](https://fonts.google.com/specimen/Barlow) and Barlow Condensed are bundled under the SIL Open Font License, as are Young Serif and Kalam, which only appear as lettering on objects. The licenses are in [assets/fonts](assets/fonts) and [tools/studio/fonts](tools/studio/fonts).
- Made with [Godot Engine](https://godotengine.org). See the [engine license](assets/Godot.txt).

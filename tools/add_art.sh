#!/bin/sh
# Bring new pictures from art/ into the game: cards, wrappers, boxes and binder pages.
set -e
cd "$(dirname "$0")/.."
GODOT_BIN=${GODOT_BIN:-$PWD/.tools/4.8-stable/darwin/Godot.app/Contents/MacOS/Godot}; export GODOT_BIN
if [ "${1:-}" = skies ]; then
    "$GODOT_BIN" --headless --script res://tools/cut_skies.gd
    python3 tools/print/skies.py
    "$GODOT_BIN" --headless --editor --import
    tools/shot.sh bake_sheets skies
    python3 tools/print/skies.py sheets
    "$GODOT_BIN" --headless --editor --import
    exit 0
fi
python3 tools/print/print.py art
python3 tools/surfaces.py litter
if [ -n "${BLENDER_BIN:-}" ]; then
    python3 tools/print/print.py faces
    "$BLENDER_BIN" -b --factory-startup --python-exit-code 1 -P tools/studio/props.py -- jar
    python3 tools/studio/props.py jar
fi
"$GODOT_BIN" --headless --editor --import > /dev/null 2>&1
tools/shot.sh bake_sheets
python3 tools/print/print.py sheets
"$GODOT_BIN" --headless --editor --import > /dev/null 2>&1
echo "Done. Have a look with: tools/shot.sh lab one <card number>"

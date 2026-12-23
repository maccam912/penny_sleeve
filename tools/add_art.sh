#!/bin/sh
# Bring new pictures from art/ into the game: cards, wrappers, boxes and binder pages.
set -e
cd "$(dirname "$0")/.."
GODOT_BIN=${GODOT_BIN:-$PWD/.tools/4.8-stable/darwin/Godot.app/Contents/MacOS/Godot}; export GODOT_BIN
python3 tools/print/print.py art
"$GODOT_BIN" --headless --editor --import > /dev/null 2>&1
tools/shot.sh bake_sheets
python3 tools/print/print.py sheets
"$GODOT_BIN" --headless --editor --import > /dev/null 2>&1
echo "Done. Have a look with: tools/shot.sh lab one <card number>"

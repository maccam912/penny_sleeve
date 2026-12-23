#!/bin/sh
# Run a scene script in a real window and take pictures. tools/shot.sh lab cards
set -e
cd "$(dirname "$0")/.."
mkdir -p build/shots
GODOT_BIN=${GODOT_BIN:-$PWD/.tools/4.8-stable/darwin/Godot.app/Contents/MacOS/Godot}
script=$1; shift
printf '[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://tools/%s.gd" id="1"]\n[node name="Root" type="Node"]\nscript = ExtResource("1")\n' "$script" > "scenes/_shot_$script$$.tscn"
trap 'rm -f "scenes/_shot_$script$$.tscn"' EXIT
status=0
output=$("$GODOT_BIN" --quit-after "${FRAMES:-3000}" --path . --resolution "${SIZE:-720x1560}" "res://scenes/_shot_$script$$.tscn" -- "$@" 2>&1) || status=$?
printf '%s\n' "$output" | grep -vE "^(Godot Engine|OpenGL|$)" || true
exit "$status"

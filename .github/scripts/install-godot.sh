#!/usr/bin/env bash
set -euo pipefail

version=4.8
release="https://github.com/godotengine/godot-builds/releases/download/$version-stable"
cache="$HOME/.cache/penny_sleeve/godot-$version"
mkdir -p "$cache"

fetch() {
    curl --fail --location --silent --show-error --retry 3 "$release/$1" -o "$RUNNER_TEMP/$1"
    echo "$2  $RUNNER_TEMP/$1" | sha256sum --check --status
}

if [[ ! -x "$cache/godot" ]]; then
    editor="Godot_v${version}-stable_linux.x86_64"
    fetch "$editor.zip" df6cc1aa1dab73ae61bfe9607a4cbcd8e9d8312f1c2792bc7234c2c3bb3b8893
    unzip -p "$RUNNER_TEMP/$editor.zip" "$editor" > "$cache/godot"
    chmod +x "$cache/godot"
fi

if [[ "${1:-}" == --export ]]; then
    members=(templates/version.txt templates/android_release.apk)
    for member in "${members[@]}"; do
        [[ -s "$cache/$member" ]] && continue
        archive="Godot_v${version}-stable_export_templates.tpz"
        fetch "$archive" b8469c093e25fab3b78c8e3e12474cd962550116ba363eac7bb83adc9c730c78
        unzip -qo "$RUNNER_TEMP/$archive" "${members[@]}" -d "$cache"
        rm "$RUNNER_TEMP/$archive"
        break
    done

    templates="$HOME/.local/share/godot/export_templates"
    mkdir -p "$templates" "$HOME/.config/godot"
    ln -sfnT "$cache/templates" "$templates/$version.stable"

    cat > "$HOME/.config/godot/editor_settings-4.8.tres" <<SETTINGS
[gd_resource type="EditorSettings" format=3]

[resource]
export/android/android_sdk_path = "$ANDROID_HOME"
export/android/java_sdk_path = "$JAVA_HOME"
SETTINGS
fi

"$cache/godot" --version
echo "GODOT_BIN=$cache/godot" >> "$GITHUB_ENV"

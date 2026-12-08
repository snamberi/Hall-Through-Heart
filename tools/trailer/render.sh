#!/usr/bin/env bash
# Records one trailer shot from the real game with Godot's movie maker.
#   tools/trailer/render.sh <shot> <seconds> <out_dir> [godot binary]
# Needs Xvfb (xvfb-run). The director is copied into the project for the
# run (res://_trailer) and removed afterwards, so it never ships.
set -euo pipefail
SHOT="$1"; SECONDS_LONG="$2"; OUT="$3"; GODOT="${4:-${GODOT:-godot}}"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
FPS=30
FRAMES=$(python3 -c "print(int(round($SECONDS_LONG*$FPS)))")
mkdir -p "$OUT"
rm -f "$OUT"/f*.png "$OUT"/f.wav
TMP="$ROOT/_trailer"
mkdir -p "$TMP"
cp "$ROOT/tools/trailer/director.gd" "$TMP/director.gd"
cat > "$TMP/director.tscn" <<'EOF'
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://_trailer/director.gd" id="1"]

[node name="Director" type="Node"]
script = ExtResource("1")
EOF
# A 1080p window: the game's 1280x720 canvas scales by 1.5, so a camera
# zoom of 2 draws every art pixel as exactly 3 screen pixels.
cat > "$ROOT/override.cfg" <<'EOF'
[display]
window/size/window_width_override=1920
window/size/window_height_override=1080
EOF
# A fresh world every time: no save carries over between shots.
USERDATA="$HOME/.local/share/godot/app_userdata/Hall Through Heart"
rm -rf "$USERDATA/saves"
cleanup() { rm -rf "$TMP" "$ROOT/override.cfg"; }
trap cleanup EXIT
cd "$ROOT"
xvfb-run -a -s "-screen 0 1920x1080x24" "$GODOT" --path . --rendering-driver opengl3 \
	--fixed-fps $FPS --write-movie "$OUT/f.png" --quit-after "$FRAMES" \
	res://_trailer/director.tscn -- --shot="$SHOT" 2>&1 | grep -v "^$" | grep -E "TRAILER|ERROR|SCRIPT|Parse|recording|frames at" | head -80

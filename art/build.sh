#!/usr/bin/env bash
# Render the original voxel quest locally (Blender 4.3, Inkscape, ImageMagick 7, FFmpeg).
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp "$repo/art/scene.py" "$work/scene.py"
mkdir -p "$work/composited"
blender -b -t 4 --python "$work/scene.py"
inkscape "$repo/art/hero.svg" --export-type=png --export-filename="$work/hero.png"
for i in $(seq 0 47); do
  f=$(printf '%03d' "$i")
  if (( i < 8 || i > 40 )); then x=490; elif (( i < 17 || i > 31 )); then x=690; else x=892; fi
  magick "$work/hero.png" "$work/frames/$f.png" -geometry +400-12 -composite -fill '#76F4CE' -draw "roundrectangle $((x-25)),349 $((x+25)),352 1,1" "$work/composited/$f.png"
done
ffmpeg -hide_banner -loglevel error -y -framerate 8 -i "$work/composited/%03d.png" -vf 'split[a][b];[a]palettegen=stats_mode=full:max_colors=240[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle' -loop 0 "$work/animation.gif"
magick "$work/animation.gif" -coalesce -layers OptimizePlus "$repo/assets/developer-world.gif"

#!/usr/bin/env bash
# Package rendered wallpapers into per-target ZIPs for a GitHub Release.
#
#   ./scripts/package.sh
#
# Each ZIP contains the images, CREDITS.md and LICENSE, so attribution travels
# with the download even if someone never visits the repo. Desktop packs also
# carry the live wallpaper page; the phone packs don't, since Plash and Lively
# are desktop-only.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [ ! -d wallpapers ]; then
  echo "No wallpapers/ directory. Run: python3 scripts/render.py" >&2
  exit 1
fi

mkdir -p dist
rm -f dist/*.zip

for dir in wallpapers/*/; do
  name="$(basename "$dir")"
  staging="dist/background-golf-$name"
  rm -rf "$staging"
  mkdir -p "$staging"

  cp "$dir"*.jpg "$staging"/
  cp CREDITS.md LICENSE "$staging"/

  case "$name" in
    ios|android)
      extra="phone pack"
      ;;
    *)
      mkdir -p "$staging/live"
      cp live/index.html "$staging/live"/
      # Manifest points at the images one level up from live/
      python3 scripts/make_live_manifest.py "$staging" "$staging/live/wallpapers.js" --prefix "../" >/dev/null
      extra="+ live page"
      ;;
  esac

  ( cd dist && zip -qr "background-golf-$name.zip" "background-golf-$name" )
  rm -rf "$staging"

  count=$(ls -1 "$dir"*.jpg | wc -l | tr -d ' ')
  size=$(du -h "dist/background-golf-$name.zip" | cut -f1 | tr -d ' ')
  echo "dist/background-golf-$name.zip  ($count images $extra, $size)"
done

echo
echo "Upload with:"
echo "  gh release create v1.1.0 dist/*.zip --title 'background.golf v1.1.0'"

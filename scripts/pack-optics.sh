#!/bin/sh
# Use the lossless Cycles renders as input, never a previously compressed WebP.
set -eu
src=${RENDER_DIR:-/tmp/buh-optics}
# The two icon sizes come from the same transparent Cycles master.
for name in acc hr management restore reg; do
  for size in 512 192; do
    suffix=""
    if [ "$size" = 192 ]; then suffix="-small"; fi
    target="media/$name$suffix.webp"
    for quality in 96 93 90 87 84; do
      convert "$src/$name.png" -filter Lanczos -resize "${size}x${size}" \
        -strip -define webp:method=6 -quality "$quality" "$target"
      [ "$(wc -c < "$target")" -le 80000 ] && break
    done
    [ "$(identify -format '%wx%h:%[opaque]' "$target" | tr A-Z a-z)" = "${size}x${size}:false" ] &&
      [ "$(wc -c < "$target")" -le 80000 ] || { echo "Invalid icon: $target" >&2; exit 1; }
  done
done
if [ "${1:-}" = services ]; then exit 0; fi
for pair in bars:1152 trend:1180 ruble:384 check:288 emblem:812 folder:740 loupe:520; do
  name=${pair%:*}
  convert "$src/$name.png" -resize "${pair#*:}x" -quality 92 "media/$name.webp"
done
montage "$src"/turn-????.png -background none -tile 6x5 -geometry 152x152+0+0 miff:- |
  convert - -blur 0x0.8 -quality 65 media/turn.webp
# Hero is shown at full resolution on 3x screens.
for pair in bars:800 trend:864 ruble:240 check:166 loupe:256; do
  name=${pair%:*}
  convert "$src/$name.png" -resize "${pair#*:}x" -quality 90 "media/$name-small.webp"
done

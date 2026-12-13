#!/bin/sh
# After rendering with render-crystal.py, encode small transparent stills and the 22-frame atlas.
set -eu
for pair in crystal:980 orbit:1050 badge:352; do
  name=${pair%:*}
  convert "media/$name.webp" -blur 0x0.72 -resize "${pair#*:}x" -quality 83 "/tmp/buh-crystal/$name.webp"
  cp "/tmp/buh-crystal/$name.webp" "media/$name.webp"
done
montage /tmp/buh-crystal/turn-????.webp -background none -tile 6x4 -geometry 168x168+0+0 miff:- | convert - -blur 0x0.6 -quality 69 media/turn.webp

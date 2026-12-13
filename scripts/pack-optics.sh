#!/bin/sh
# Use the lossless Cycles renders as input, never a previously compressed WebP.
set -eu
src=${RENDER_DIR:-/tmp/buh-optics}
for pair in bars:1152 trend:1180 ruble:384 check:288 emblem:812 folder:740 loupe:520 acc:576 hr:576 management:576 restore:576 reg:576; do
  name=${pair%:*}
  convert "$src/$name.png" -blur 0x0.95 -resize "${pair#*:}x" -quality 84 "media/$name.webp"
done
montage "$src"/turn-????.png -background none -tile 6x5 -geometry 152x152+0+0 miff:- |
  convert - -blur 0x0.8 -quality 65 media/turn.webp
# Hero is shown at full resolution on 3x screens. Service summaries need small icons.
for pair in bars:800 trend:864 ruble:240 check:166 loupe:256 acc:200 hr:200 management:200 restore:200 reg:200; do
  name=${pair%:*}
  convert "$src/$name.png" -blur 0x0.95 -resize "${pair#*:}x" -quality 86 "media/$name-small.webp"
done

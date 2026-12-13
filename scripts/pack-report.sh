#!/bin/sh
# Use a single 6 s RGBA sequence for both themes. Only one stream is loaded.
set -eu
src=${RENDER_DIR:-/tmp/buh-report}/final
[ "$(find "$src" -name '???.png' | wc -l)" -eq 144 ] || { echo "Expected 144 frames" >&2; exit 1; }
for frame in "$src"/???.png; do [ -s "$frame" ] || exit 1; done
convert "$src/095.png" -channel RGBA -blur 0x0.54 +channel -strip -quality 88 -define webp:method=6 media/report.webp
[ "$(wc -c < media/report.webp)" -lt 80000 ]
for theme in light dark; do
  if [ "$theme" = light ]; then
    bg='#dbedff'; shade='#598ed9'; base=media/report
  else
    bg='#163568'; shade='#030f2d'; base=media/report-dark
  fi
  convert -size 840x720 "xc:$bg" -fill "$shade" -draw 'ellipse 420,528 241,71 -9,351' \
    -blur 0x49 -depth 8 "$src/bg.png"
  # Flatten once in RGB, soften subpixel highlights before chroma subsampling.
  ffmpeg -y -v error -framerate 24 -start_number 1 -i "$src/%03d.png" -loop 1 -framerate 24 -i "$src/bg.png" \
    -filter_complex '[1:v][0:v]overlay=format=rgb:shortest=1,format=gbrp,gblur=sigma=0.54,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' \
    -frames:v 144 -f rawvideo "$src/report.yuv"
  [ "$(wc -c < "$src/report.yuv")" -eq 130636800 ]
  for type in mp4 webm; do
    target="$base.$type"
    for extra in 0 3 6; do
      if [ "$type" = mp4 ]; then
        set -- -c:v libx264 -preset medium -crf "$((19+extra))" -movflags +faststart -profile:v high
      else
        set -- -c:v libvpx-vp9 -b:v 0 -crf "$((29+extra))" -row-mt 1 -cpu-used 3 -threads 2
      fi
      ffmpeg -y -v error -f rawvideo -pix_fmt yuv420p -s 840x720 -r 24 -i "$src/report.yuv" \
        -an -color_primaries bt709 -color_trc bt709 -colorspace bt709 -g 72 "$@" "$target"
      [ "$(wc -c < "$target")" -lt 1050000 ] && break
    done
    [ "$(wc -c < "$target")" -lt 1050000 ] || exit 1
    ffprobe -v error -show_entries format=filename,duration,size -of csv "$target"
  done
  ffmpeg -y -v error -i "$base.mp4" -vf "fps=12,scale=336:288:flags=lanczos,tile=8x9" \
    -frames:v 1 -quality 76 "media/frames${base#media/report}.webp"
done

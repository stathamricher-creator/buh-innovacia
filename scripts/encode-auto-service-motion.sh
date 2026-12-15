#!/usr/bin/env bash
set -euo pipefail
if ! command -v ffmpeg >/dev/null; then sudo apt-get -qq update && sudo apt-get -qq install -y ffmpeg; fi
# These are alternate transports of existing approved 36-frame scenes, not new renders.
for key in acc hr restore reg; do
  for theme in light dark; do
    src="media/oi31-${key}-390-${theme}.mp4"
    out="media/oi31-${key}-auto-${theme}.webp"
    if [[ ! -s "$out" ]]; then
      ffmpeg -hide_banner -loglevel error -nostdin -y -i "$src" -vf "scale=w='min(640,iw)':h=-2:flags=lanczos" -an -c:v libwebp_anim -quality 88 -compression_level 4 -loop 1 -threads 2 "$out"
    fi
    # Ensure output contains actual animated WebP frames, not a single still.
    python3 -c 'import pathlib,sys; b=pathlib.Path(sys.argv[1]).read_bytes(); assert b[:4]==b"RIFF" and b[8:12]==b"WEBP"; assert b.count(b"ANMF")>=24,(sys.argv[1],b.count(b"ANMF")); print(sys.argv[1],len(b),"bytes",b.count(b"ANMF"),"frames")' "$out"
  done
done

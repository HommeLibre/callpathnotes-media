#!/usr/bin/env bash
# Brings the sound of one video to -14 LUFS, the usual level of short-video feeds.
# The picture is copied as it is. Usage: ops/loudness.sh videos/<id>.mp4
set -euo pipefail
f="$1"
target="I=-14:TP=-1.5:LRA=11"
stats="$(ffmpeg -nostdin -hide_banner -i "$f" -vn -af "loudnorm=$target:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')"
measured="$(echo "$stats" | python3 -c '
import json, sys
d = json.load(sys.stdin)
print("measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}".format(**d))')"
tmp="${f%.mp4}.loud.mp4"
ffmpeg -nostdin -v error -y -i "$f" -map 0:v -map 0:a -c:v copy \
  -af "loudnorm=$target:$measured:linear=true,aresample=48000" -c:a aac -b:a 160k -movflags +faststart "$tmp"
mv "$tmp" "$f"

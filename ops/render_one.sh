#!/usr/bin/env bash
# Renders and checks one video: ops/render_one.sh <id>. Exits non-zero on any problem.
set -euo pipefail
id="$1"
python3 ops/validate.py "scripts/$id.json"
node pipeline/render.mjs "scripts/$id.json"
bash ops/loudness.sh "videos/$id.mp4"
info="$(ffprobe -v error -show_entries stream=codec_name,width,height -show_entries format=duration -of json "videos/$id.mp4")"
echo "$info" | python3 -c '
import json, sys
d = json.load(sys.stdin)
v = [s for s in d["streams"] if s["codec_name"] == "h264"]
a = [s for s in d["streams"] if s["codec_name"] == "aac"]
dur = float(d["format"]["duration"])
assert v and (v[0]["width"], v[0]["height"]) == (1080, 1920), "video stream is not 1080x1920 h264"
assert a, "no audio stream"
low = 6 if "/pause.html" in "/" + str(json.load(open(sys.argv[1])).get("template")) else 15  # the pause game is made to loop
assert low <= dur <= 175, f"duration {dur:.1f} s is outside {low} to 175 s"
print(f"ok {dur:.1f} s")
' "scripts/$id.json"
# A silent file means the voice model did not load: never publish that.
vol="$(ffmpeg -v info -i "videos/$id.mp4" -af volumedetect -vn -f null - 2>&1 | sed -n 's/.*mean_volume: \(-\?[0-9.]*\) dB.*/\1/p')"
echo "mean volume: $vol dB"
python3 -c "import sys; sys.exit(0 if float('$vol') > -45 else 'the voice-over is silent')"
# Information only, never blocks a video.
bash ops/served_weight.sh "videos/$id.mp4" || true

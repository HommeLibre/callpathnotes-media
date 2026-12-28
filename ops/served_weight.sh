#!/usr/bin/env bash
# Estimates what a phone downloads from TikTok, which re-encodes every upload (576x1024, 30 fps, measured 28/12/2026).
# Usage: ops/served_weight.sh videos/<id>.mp4   (prints the estimate, warns when a slow mobile network would stall)
set -euo pipefail
limit=2000
rate="$(ffmpeg -nostdin -v error -i "$1" -an -vf "fps=30,scale=576:-2" -c:v libx264 -preset fast -crf 25 -f mpegts - | wc -c)"
dur="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1")"
kbps="$(python3 -c "import sys; print(round(int(sys.argv[1]) * 8 / float(sys.argv[2]) / 1000))" "$rate" "$dur")"
echo "estimated TikTok stream: $kbps kbit/s"
if [ "$kbps" -gt "$limit" ]; then
  echo "::warning::$(basename "$1"): about $kbps kbit/s once on TikTok, over $limit. It can stall on a slow phone network: fewer moving parts, or a plainer background."
fi

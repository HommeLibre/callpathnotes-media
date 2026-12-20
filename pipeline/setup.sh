#!/usr/bin/env bash
# Cloud setup (Linux container): free neural voice. sherpa-onnx is pinned: 2.0.x fails with "no frontend".
set -e
cd "$(dirname "$0")"
pip install -q "sherpa-onnx==1.12.40" numpy
mkdir -p models
if [ ! -f models/kokoro-multi-lang-v1_0/model.onnx ]; then
  curl -sSL -o /tmp/kokoro.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-multi-lang-v1_0.tar.bz2
  tar xjf /tmp/kokoro.tar.bz2 -C models && rm /tmp/kokoro.tar.bz2
fi
echo setup-ok

"""Voice-over: one WAV per scene. Uses the free Kokoro model through sherpa-onnx when the
model folder exists (see setup.sh); otherwise writes silence sized to the reading time."""
import json, os, sys, wave, struct
script, out = sys.argv[1], sys.argv[2]
model = os.environ.get("CPN_KOKORO", os.path.join(os.path.dirname(__file__), "models", "kokoro-en-v0_19"))
voice_id = int(os.environ.get("CPN_VOICE", "9"))
scenes = json.load(open(script, encoding="utf-8"))["scenes"]
os.makedirs(out, exist_ok=True)
tts = None
if os.path.exists(os.path.join(model, "model.onnx")):
    import sherpa_onnx
    cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
        kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=f"{model}/model.onnx", voices=f"{model}/voices.bin",
            tokens=f"{model}/tokens.txt", data_dir=f"{model}/espeak-ng-data"), num_threads=4))
    tts = sherpa_onnx.OfflineTts(cfg)
durs = []
for i, s in enumerate(scenes):
    path = os.path.join(out, f"s{i:02d}.wav")
    if tts:
        a = tts.generate(s["say"], sid=voice_id, speed=1.0)
        sr, pcm = a.sample_rate, [max(-1.0, min(1.0, x)) for x in a.samples]
    else:
        sr = 24000; pcm = [0.0] * int(sr * max(1.2, len(s["say"].split()) / 2.7))
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(struct.pack(f"<{len(pcm)}h", *[int(x * 32767) for x in pcm]))
    durs.append(len(pcm) / sr)
json.dump({"voice": "kokoro" if tts else "silent", "durations": durs}, open(os.path.join(out, "voice.json"), "w"))
print("voice", "kokoro" if tts else "silent", [round(d, 2) for d in durs])

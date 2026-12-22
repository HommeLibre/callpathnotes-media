"""Voice-over: one WAV per scene. Uses the free Kokoro model through sherpa-onnx when the
model folder exists (see setup.sh); otherwise writes silence sized to the reading time."""
import json, os, sys, wave, struct
script, out = sys.argv[1], sys.argv[2]
model = os.environ.get("CPN_KOKORO", os.path.join(os.path.dirname(__file__), "models", "kokoro-multi-lang-v1_0"))
voice_id = int(os.environ.get("CPN_VOICE", "3"))
# A scene may name its speaker (dialogues): caller = am_michael, ai = bf_emma, agent = bm_george.
SPEAKERS = {"caller": 16, "ai": 21, "agent": 26}
# A scene in another language ("lang": "es") gets native voices: em_alex, ef_dora.
FOREIGN = {"es": {"caller": 29, "ai": 28, "agent": 28}}
scenes = json.load(open(script, encoding="utf-8"))["scenes"]
os.makedirs(out, exist_ok=True)
has_model = os.path.exists(os.path.join(model, "model.onnx"))
engines = {}


def engine(lang=""):
    """The voice engine of one language, loaded on first use."""
    if lang not in engines:
        import sherpa_onnx
        kw = dict(model=f"{model}/model.onnx", voices=f"{model}/voices.bin", tokens=f"{model}/tokens.txt",
                  data_dir=f"{model}/espeak-ng-data")
        if lang:
            kw["lang"] = lang  # pronunciation by espeak-ng, without the English lexicon
        elif os.path.exists(f"{model}/lexicon-us-en.txt"):  # Kokoro v1.0: voice 3 = af_heart (female, US)
            kw["lexicon"] = f"{model}/lexicon-us-en.txt,{model}/lexicon-zh.txt"
        if "lexicon" in kw or lang:
            if os.path.isdir(f"{model}/dict"):
                kw["dict_dir"] = f"{model}/dict"
        cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
            kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(**kw), num_threads=4))
        engines[lang] = sherpa_onnx.OfflineTts(cfg)
    return engines[lang]


durs = []
for i, s in enumerate(scenes):
    path = os.path.join(out, f"s{i:02d}.wav")
    if has_model:
        lang = s.get("lang", "")
        a = engine(lang).generate(s["say"], sid=FOREIGN.get(lang, SPEAKERS).get(s.get("speaker"), voice_id), speed=1.0)
        sr, pcm = a.sample_rate, [max(-1.0, min(1.0, x)) for x in a.samples]
    else:
        sr = 24000; pcm = [0.0] * int(sr * max(1.2, len(s["say"].split()) / 2.7))
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(struct.pack(f"<{len(pcm)}h", *[int(x * 32767) for x in pcm]))
    durs.append(len(pcm) / sr)
json.dump({"voice": "kokoro" if has_model else "silent", "durations": durs}, open(os.path.join(out, "voice.json"), "w"))
print("voice", "kokoro" if has_model else "silent", [round(d, 2) for d in durs])

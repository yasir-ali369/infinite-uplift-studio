"""Shorts narration (runs on GitHub Actions). python shorts/make_voice.py shorts/NNN-slug CHUNK N SEED
Writes out/<line>_s<seed>.flac + .json (whisper word times, to check the words and sync the animation)."""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf
import torch
sys.path.insert(0, ".")
from studio import audio

MOOD = {
 "intense": "with a dramatic, intense and highly expressive tone, at a moderate pace",
 "story": "with a clear, engaging and expressive storytelling tone, at a moderately fast pace",
 "sad": "with a sad, heavy and emotional tone, at a slightly slow pace",
 "power": "with a powerful, energetic and inspiring tone, at a moderately fast pace",
}
CAP = ("Aman speaks with a deep, low-pitched, mature and confident voice, {}. The recording is very high quality, "
       "with the speaker's voice sounding clear and very close up, and no background noise.")
folder, k, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
st = json.load(open(f"{folder}/short.json", encoding="utf-8"))
os.makedirs("out", exist_ok=True)
P = audio._parler_model()
from faster_whisper import WhisperModel
wm = WhisperModel("medium", device="cpu", compute_type="int8")
for i, l in enumerate(st["lines"]):
    if i % n != k or (st.get("only") and l["id"] not in st["only"]):
        continue
    d = P["dt"](CAP.format(MOOD[l["mood"]]), return_tensors="pt")
    q = P["pt"](l["say"], return_tensors="pt")
    torch.manual_seed(seed)
    with torch.no_grad():
        o = P["m"].generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                            prompt_input_ids=q.input_ids, prompt_attention_mask=q.attention_mask)
    base = f"out/{l['id']}_s{seed}"
    sf.write("tmp.wav", o.cpu().numpy().squeeze().astype("float32"), P["m"].config.sampling_rate)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "tmp.wav", "-af", f"{audio.PARLER_EQ},atempo={st['speed']}",
                    "-ar", "44100", "-ac", "1", base + ".flac"], check=True)
    x = subprocess.run(["ffmpeg", "-v", "error", "-i", base + ".flac", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    segs, _ = wm.transcribe(np.frombuffer(x, np.float32).copy(), language="hi", word_timestamps=True)
    words = [[w.word.strip(), round(w.start, 2), round(w.end, 2)] for s in segs for w in (s.words or [])]
    json.dump({"say": l["say"], "heard": words}, open(base + ".json", "w"), ensure_ascii=False)
    print(l["id"], seed, " ".join(w[0] for w in words), flush=True)

import glob                       # check every kept line again with the bigger listener
for f in sorted(glob.glob(f"{folder}/voice/*_s{seed}.flac")):
    b = os.path.basename(f)[:-5]
    if int(b[:2]) % n != k or os.path.exists(f"out/{b}.json"): continue
    x = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    segs, _ = wm.transcribe(np.frombuffer(x, np.float32).copy(), language="hi", word_timestamps=True)
    w = [[q.word.strip(), round(q.start, 2), round(q.end, 2)] for s in segs for q in (s.words or [])]
    json.dump({"heard": w}, open(f"out/{b}.json", "w"), ensure_ascii=False); print("recheck", b, " ".join(q[0] for q in w), flush=True)

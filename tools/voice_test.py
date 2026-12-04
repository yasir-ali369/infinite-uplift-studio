"""Voice test: narrate one story's script with different TTS engines, output one MP3 per engine.

  python tools/voice_test.py edge   stories/011-... out/edge.mp3      (current voice: Microsoft edge-tts)
  python tools/voice_test.py parler stories/011-... out/parler.mp3    (AI4Bharat Indic Parler-TTS, Apache-2.0)
  python tools/voice_test.py f5     stories/011-... out/f5.mp3        (AI4Bharat IndicF5, MIT)

The open-source models are gated on Hugging Face: they need HF_TOKEN (GitHub secret) from an account that
accepted the model terms. IndicF5 copies the voice of a reference clip; we use AI4Bharat's own example prompt that ships with the model
(not the Microsoft voice: the model terms only allow cloning voices we have permission to use).
Open-source outputs are sped up to roughly match the channel's 1.25x pace.
"""
import json
import os
import subprocess
import sys
import time

import numpy as np
import soundfile as sf

GAP = 0.35
SPEED = float(os.environ.get("VT_SPEED", "1.18"))
LIMIT = int(os.environ.get("VT_LIMIT", "0") or 0)
CAPTION = os.environ.get("VT_CAPTION", "Rohit's voice is clear, confident and expressive, with a moderate pace, "
                                       "natural intonation and a very close recording with no background noise.")
REF_TEXT = "नमस्ते दोस्तों, आज मैं आपको एक सच्ची और बहुत दिलचस्प कहानी सुनाने वाला हूँ।"


def lines_of(story_dir):
    st = json.load(open(os.path.join(story_dir, "story.json")))
    ls = [l["say"] for sc in st["scenes"] for l in sc.get("lines", [])]
    return ls[:LIMIT] if LIMIT else ls, st


def write_mp3(parts, sr, out, speed=1.0):
    gap = np.zeros(int(GAP * sr), np.float32)
    y = np.concatenate([np.concatenate([p.astype(np.float32), gap]) for p in parts])
    y = y / (np.abs(y).max() + 1e-6) * 0.9
    wav = out + ".wav"
    sf.write(wav, y, sr)
    flt = ["-af", f"atempo={speed},loudnorm=I=-16:TP=-1.5"] if speed != 1.0 else ["-af", "loudnorm=I=-16:TP=-1.5"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, *flt, "-b:a", "160k", out], check=True)
    os.remove(wav)
    print(f"wrote {out}  ({len(y) / sr / speed / 60:.1f} min)")


def run_edge(lines, st, out):
    sys.path.insert(0, ".")
    from studio import audio
    from studio.render import DEFAULT_RATE, line_voice
    flat = [l for sc in st["scenes"] for l in sc.get("lines", [])][:len(lines)]
    parts = []
    for i, l in enumerate(flat):
        r, p = line_voice(l, st.get("rate", DEFAULT_RATE), st.get("pitch", "+0Hz"))
        parts.append(audio.speak(l["say"], st.get("voice", "hi-IN-MadhurNeural"), r, p))
        print(f"edge {i + 1}/{len(flat)}", flush=True)
    write_mp3(parts, audio.SR, out)


def load_parler():
    import torch
    from parler_tts import ParlerTTSForConditionalGeneration
    from transformers import AutoTokenizer
    torch.set_num_threads(os.cpu_count() or 4)
    m = ParlerTTSForConditionalGeneration.from_pretrained("ai4bharat/indic-parler-tts")
    pt = AutoTokenizer.from_pretrained("ai4bharat/indic-parler-tts")
    dt = AutoTokenizer.from_pretrained(m.config.text_encoder._name_or_path)
    return m, pt, dt


def parler_say(m, pt, dt, text):
    import torch
    d = dt(CAPTION, return_tensors="pt")
    p = pt(text, return_tensors="pt")
    torch.manual_seed(7)
    with torch.no_grad():
        o = m.generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                       prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask)
    return o.cpu().numpy().squeeze().astype(np.float32)


def run_parler(lines, out):
    m, pt, dt = load_parler()
    parts = []
    t0 = time.time()
    for i, text in enumerate(lines):
        parts.append(parler_say(m, pt, dt, text))
        print(f"parler {i + 1}/{len(lines)}  {(time.time() - t0) / 60:.1f} min", flush=True)
    write_mp3(parts, m.config.sampling_rate, out, SPEED)


F5_REF = ("prompts/PAN_F_HAPPY_00001.wav",
          "ਭਹੰਪੀ ਵਿੱਚ ਸਮਾਰਕਾਂ ਦੇ ਭਵਨ ਨਿਰਮਾਣ ਕਲਾ ਦੇ ਵੇਰਵੇ ਗੁੰਝਲਦਾਰ ਅਤੇ ਹੈਰਾਨ ਕਰਨ ਵਾਲੇ ਹਨ, ਜੋ ਮੈਨੂੰ ਖੁਸ਼ ਕਰਦੇ  ਹਨ।")


def run_f5(lines, out):
    # reference voice = AI4Bharat's own example prompt shipped with the model (permitted), text from the model card
    from huggingface_hub import hf_hub_download
    from transformers import AutoModel
    ref = hf_hub_download("ai4bharat/IndicF5", F5_REF[0])
    f5 = AutoModel.from_pretrained("ai4bharat/IndicF5", trust_remote_code=True)
    parts = []
    t0 = time.time()
    for i, text in enumerate(lines):
        a = f5(text, ref_audio_path=ref, ref_text=F5_REF[1])
        a = np.asarray(a)
        if a.dtype == np.int16:
            a = a.astype(np.float32) / 32768.0
        parts.append(a.astype(np.float32))
        print(f"f5 {i + 1}/{len(lines)}  {(time.time() - t0) / 60:.1f} min", flush=True)
    write_mp3(parts, 24000, out, SPEED)


if __name__ == "__main__":
    eng, story_dir, out = sys.argv[1:4]
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    lines, st = lines_of(story_dir)
    {"edge": lambda: run_edge(lines, st, out), "parler": lambda: run_parler(lines, out),
     "f5": lambda: run_f5(lines, out)}[eng]()

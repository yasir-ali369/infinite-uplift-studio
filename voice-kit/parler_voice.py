"""Portable Parler voice (Aman / Rohit) for ANY repo. Copy this one file.

  from parler_voice import speak
  speak("नमस्ते दोस्तों", "out/line1.mp3")                 # Aman
  speak("नमस्ते दोस्तों", "out/line2.mp3", speaker="Rohit")

  python parler_voice.py lines.txt out/ --speaker Aman     # one MP3 per line of lines.txt (001.mp3, 002.mp3 ...)

Needs: ffmpeg, the packages from voice.yml, and env HF_TOKEN from the Hugging Face account that accepted
the terms of ai4bharat/indic-parler-tts (Apache-2.0). Same sound as Infinite Uplift: +3 dB bass, 1.15x speed.
"""
import argparse
import os
import subprocess

MODEL = "ai4bharat/indic-parler-tts"
CAPTION = ("{speaker} speaks with a deep, low-pitched, mature and confident voice, at a moderately fast pace, with a clear, engaging "
           "and expressive tone. The recording is very high quality, with the speaker's voice sounding clear and very close up, "
           "and no background noise.")
_M = {}


def _load():
    if not _M:
        import torch
        from parler_tts import ParlerTTSForConditionalGeneration
        from transformers import AutoTokenizer
        torch.set_num_threads(os.cpu_count() or 4)
        m = ParlerTTSForConditionalGeneration.from_pretrained(MODEL)
        _M.update(m=m, text=AutoTokenizer.from_pretrained(MODEL), cap=AutoTokenizer.from_pretrained(m.config.text_encoder._name_or_path))
    return _M


def speak(text, out, speaker="Aman", speed=1.15, bass_db=3):
    import numpy as np
    import soundfile as sf
    import torch
    M = _load()
    c = M["cap"](CAPTION.format(speaker=speaker), return_tensors="pt")
    t = M["text"](text, return_tensors="pt")
    torch.manual_seed(7)   # same seed = same voice character on every line
    with torch.no_grad():
        a = M["m"].generate(input_ids=c.input_ids, attention_mask=c.attention_mask,
                            prompt_input_ids=t.input_ids, prompt_attention_mask=t.attention_mask)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    wav = out + ".wav"
    sf.write(wav, a.cpu().numpy().squeeze().astype(np.float32), M["m"].config.sampling_rate)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-af", f"bass=g={bass_db}:f=110:w=0.7,atempo={speed}", "-b:a", "192k", out], check=True)
    os.remove(wav)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("lines")
    ap.add_argument("outdir")
    ap.add_argument("--speaker", default="Aman")
    ap.add_argument("--speed", type=float, default=1.15)
    x = ap.parse_args()
    rows = [r.strip() for r in open(x.lines, encoding="utf-8") if r.strip()]
    for i, r in enumerate(rows, 1):
        print(i, "/", len(rows), speak(r, os.path.join(x.outdir, f"{i:03d}.mp3"), x.speaker, x.speed), flush=True)

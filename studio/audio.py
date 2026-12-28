"""Voice (free Microsoft neural voices via edge-tts), original procedural
background music, sound effects and mixing."""
import asyncio
import glob
import hashlib
import os
import subprocess
import time

import numpy as np

from .common import ASSETS, ROOT

SR = 44100
CACHE = os.path.join(ROOT, ".cache", "tts")
OFFLINE = os.environ.get("STUDIO_OFFLINE") == "1"


def decode(path):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).copy()


async def _tts(text, voice, rate, pitch, path):
    import edge_tts
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    await comm.save(path)


# ---- Open-source voice: AI4Bharat Indic Parler-TTS (Apache-2.0), owner's choice from 2026-12-07 ----
# voice "parler" in story.json -> `tts_caption` describes the voice; `tts_speed` speeds it up (channel pace).
# owner 2026-12-28: every new video = Aman (011-013 keep Rohit through their own tts_caption)
PARLER_CAPTION = ("Aman speaks with a deep, low-pitched, mature and confident voice, at a moderately fast pace, "
                  "with a clear, engaging and expressive tone. The recording is very high quality, with the "
                  "speaker's voice sounding clear and very close up, and no background noise.")
_PARLER = {}
# owner 2026-12-07: "thori aur base" -> a gentle low boost (+3 dB around 110 Hz), not more
PARLER_EQ = "bass=g=3:f=110:w=0.7"


def _parler_model():
    if not _PARLER:
        import torch
        from parler_tts import ParlerTTSForConditionalGeneration
        from transformers import AutoTokenizer
        torch.set_num_threads(os.cpu_count() or 4)
        m = ParlerTTSForConditionalGeneration.from_pretrained("ai4bharat/indic-parler-tts")
        _PARLER.update(m=m, pt=AutoTokenizer.from_pretrained("ai4bharat/indic-parler-tts"),
                       dt=AutoTokenizer.from_pretrained(m.config.text_encoder._name_or_path))
    return _PARLER


def _parler_tts(text, caption, speed, path):
    import torch
    import soundfile as sf
    P = _parler_model()
    d = P["dt"](caption, return_tensors="pt")
    q = P["pt"](text, return_tensors="pt")
    torch.manual_seed(7)
    with torch.no_grad():
        o = P["m"].generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                            prompt_input_ids=q.input_ids, prompt_attention_mask=q.attention_mask)
    a = o.cpu().numpy().squeeze().astype(np.float32)
    wav = path + ".wav"
    sf.write(wav, a, P["m"].config.sampling_rate)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-af", f"{PARLER_EQ},atempo={speed}", "-b:a", "192k", path], check=True)
    os.remove(wav)


def speak(text, voice, rate="+0%", pitch="+0Hz", caption=None, speed=1.15):
    """Synthesize one line, cached. Returns mono float32 at SR."""
    if OFFLINE:
        n = len(text.split())
        return np.zeros(int(SR * max(1.0, n / 2.4)), np.float32)
    os.makedirs(CACHE, exist_ok=True)
    if voice == "parler":
        cap = caption or PARLER_CAPTION
        key = hashlib.md5(f"parler|{cap}|{speed}|{PARLER_EQ}|{text}".encode()).hexdigest()
        path = os.path.join(CACHE, key + ".mp3")
        if not (os.path.exists(path) and os.path.getsize(path) > 0):
            t0 = time.time()
            _parler_tts(text, cap, speed, path)
            print(f"  parler voice: {time.time() - t0:.0f}s  {text[:40]}...", flush=True)
        a = decode(path)
        nz = np.where(np.abs(a) > 0.01)[0]
        if len(nz):
            a = a[max(0, nz[0] - int(0.03 * SR)): nz[-1] + int(0.08 * SR)]
        return level_line(a)
    key = hashlib.md5(f"{voice}|{rate}|{pitch}|{text}".encode()).hexdigest()
    path = os.path.join(CACHE, key + ".mp3")
    if not (os.path.exists(path) and os.path.getsize(path) > 0):
        last = None
        for attempt in range(8):
            try:
                asyncio.run(_tts(text, voice, rate, pitch, path))
                if os.path.getsize(path) > 0:
                    time.sleep(0.8)   # be gentle with the TTS service (it drops connections when rushed)
                    break
            except Exception as e:  # network hiccups happen; retry
                last = e
                time.sleep(5 + attempt * 10)
        else:
            raise RuntimeError(f"TTS failed for line: {text[:60]}... ({last})")
    a = decode(path)
    # trim leading/trailing silence a bit
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz):
        a = a[max(0, nz[0] - int(0.03 * SR)): nz[-1] + int(0.08 * SR)]
    return level_line(a)


def level_line(a, target_db=-20.0):
    """Same loudness for every line (TTS lines come out at different levels)."""
    voiced = a[np.abs(a) > 0.02]
    if len(voiced) < SR * 0.1:
        return a
    rms = np.sqrt(np.mean(voiced ** 2))
    g = 10 ** (target_db / 20) / (rms + 1e-9)
    return np.clip(a * min(g, 8.0), -1, 1).astype(np.float32)


def compress(x, thresh_db=-22.0, ratio=3.0, win=0.03):
    """Gentle compressor so the voice stays even (no dips or jumps)."""
    k = max(1, int(win * SR))
    env = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, mode="same")) + 1e-9
    env_db = 20 * np.log10(env)
    over = np.maximum(0, env_db - thresh_db)
    gain_db = -over * (1 - 1 / ratio)
    # smooth gain changes
    gk = max(1, int(0.08 * SR))
    gain_db = np.convolve(gain_db, np.ones(gk) / gk, mode="same")
    return (x * 10 ** (gain_db / 20)).astype(np.float32)


# --------------------------------------------------------------------------
# Procedural, fully original background music
# --------------------------------------------------------------------------
NOTE = {"C": -9, "C#": -8, "D": -7, "D#": -6, "E": -5, "F": -4, "F#": -3, "G": -2,
        "G#": -1, "A": 0, "A#": 1, "B": 2}


def hz(name, octave):
    return 440.0 * 2 ** ((NOTE[name] + 12 * (octave - 4)) / 12)


PROGRESSIONS = {
    "mystery": [("A", "m"), ("F", ""), ("D", "m"), ("E", "")],
    "epic": [("D", "m"), ("A#", ""), ("F", ""), ("C", "")],
    "sad": [("A", "m"), ("E", "m"), ("F", ""), ("C", "")],
    "hope": [("C", ""), ("G", ""), ("A", "m"), ("F", "")],
}


def chord_notes(root, kind):
    i = NOTE[root]
    third = 3 if kind == "m" else 4
    names = list(NOTE.keys())
    return [names[(i + 9) % 12], names[(i + 9 + third) % 12], names[(i + 9 + 7) % 12]]


def _onepole(x, a):
    y = np.empty_like(x)
    acc = 0.0
    # vectorised via cumulative trick is unstable; chunked loop is fine for our sizes
    for i in range(0, len(x), 4096):
        seg = x[i:i + 4096]
        out = np.empty_like(seg)
        for j, v in enumerate(seg):
            acc += a * (v - acc)
            out[j] = acc
        y[i:i + 4096] = out
    return y


def pad_music(seconds, mood="mystery", intensity=None, seed=5):
    """Warm pad + low drone + sparse bell notes + optional pulse.
    intensity: array (per second) 0..1 controlling the pulse layer."""
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    prog = PROGRESSIONS.get(mood, PROGRESSIONS["mystery"])
    bar = 8.0
    out = np.zeros(n, np.float32)
    for k in range(int(seconds // bar) + 2):
        root, kind = prog[k % len(prog)]
        names = chord_notes(root, kind)
        s0 = int(k * bar * SR)
        s1 = min(n, int((k + 1) * bar * SR + 2 * SR))
        if s0 >= n:
            break
        tt = t[s0:s1] - k * bar
        env = np.clip(tt / 2.5, 0, 1) * np.clip((bar + 2 - tt) / 2.5, 0, 1)
        seg = np.zeros(s1 - s0, np.float32)
        for j, nm in enumerate(names):
            f = hz(nm, 3 if j == 0 else 4)
            for det in (-0.6, 0.6):
                ph = rng.uniform(0, 6.28)
                seg += (np.sin(2 * np.pi * (f + det) * tt + ph)
                        + 0.3 * np.sin(2 * np.pi * 2 * (f + det) * tt + ph)) * 0.06
        bass = hz(names[0], 2)
        seg += np.sin(2 * np.pi * bass * tt) * 0.12
        out[s0:s1] += seg * env
        # sparse bell melody
        for b in range(2):
            if rng.random() < 0.7:
                bt = rng.uniform(0.5, bar - 1)
                nm = names[int(rng.integers(0, 3))]
                f = hz(nm, 5)
                b0 = s0 + int(bt * SR)
                L = int(3 * SR)
                if b0 + L < n:
                    tb = np.arange(L) / SR
                    out[b0:b0 + L] += (np.sin(2 * np.pi * f * tb) * np.exp(-tb * 1.8) * 0.05
                                       + np.sin(2 * np.pi * 2.01 * f * tb) * np.exp(-tb * 3) * 0.02)
    # pulse layer (heartbeat / tension) controlled by intensity
    if intensity is not None:
        beat = 0.75
        for k in range(int(seconds / beat)):
            sec = int(k * beat)
            lvl = intensity[min(sec, len(intensity) - 1)]
            if lvl <= 0.01:
                continue
            b0 = int(k * beat * SR)
            L = int(0.35 * SR)
            if b0 + L >= n:
                break
            tb = np.arange(L) / SR
            f = 55 * np.exp(-tb * 8) + 40
            thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tb * 9)
            out[b0:b0 + L] += thump * 0.35 * lvl * (1.0 if k % 2 == 0 else 0.6)
    out = out / (np.abs(out).max() + 1e-6)
    return out.astype(np.float32)


def user_music(seconds):
    """Loop tracks the user put in assets/music (e.g. YouTube Audio Library)."""
    files = sorted(glob.glob(os.path.join(ASSETS, "music", "*.mp3")) +
                   glob.glob(os.path.join(ASSETS, "music", "*.wav")))
    if not files:
        return None
    n = int(seconds * SR)
    out = np.zeros(n, np.float32)
    pos, i = 0, 0
    xf = int(2 * SR)
    while pos < n:
        a = decode(files[i % len(files)])
        a = a / (np.abs(a).max() + 1e-6)
        end = min(n, pos + len(a))
        seg = a[:end - pos].copy()
        if pos > 0:
            k = min(xf, len(seg))
            seg[:k] *= np.linspace(0, 1, k)
        out[pos:end] += seg
        pos = end - xf if end < n else end
        i += 1
    return out


def boom(seed=0):
    L = int(1.6 * SR)
    tb = np.arange(L) / SR
    f = 70 * np.exp(-tb * 3) + 30
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tb * 2.5)
    rng = np.random.default_rng(seed)
    y += _onepole(rng.normal(0, 1, L).astype(np.float32), 0.05) * np.exp(-tb * 4) * 2
    return (y / (np.abs(y).max() + 1e-6) * 0.8).astype(np.float32)


def envelope(x, win=0.25):
    k = int(win * SR)
    e = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, mode="same"))
    return e


SFX_DB = -3.5          # owner 2026-12-28: element sounds a little quieter
SFX_DUCK_DB = -5.0     # and lower again while the narrator speaks, so they never cover him


def mix(voice, music, sfx, music_db=-20, duck_db=-10):
    n = len(voice)
    music = music[:n] if len(music) >= n else np.pad(music, (0, n - len(music)))
    v = compress(voice)
    v = v / (np.abs(v).max() + 1e-6) * 0.89
    env = envelope(v)
    env = env / (env.max() + 1e-6)
    duck = 10 ** ((duck_db * np.clip(env * 3, 0, 1)) / 20)
    m = music * (10 ** (music_db / 20)) * duck
    fx = sfx[:n] * 10 ** ((SFX_DB + SFX_DUCK_DB * np.clip(env * 3, 0, 1)) / 20)
    out = v + m + fx
    peak = np.abs(out).max()
    if peak > 0.98:
        out = out / peak * 0.98
    return out.astype(np.float32)


def write_wav(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1",
                    "-i", "-", path], input=pcm.tobytes(), check=True)


def click():
    L = int(0.12 * SR)
    tb = np.arange(L) / SR
    y = np.sin(2 * np.pi * 1800 * tb) * np.exp(-tb * 60) + np.sin(2 * np.pi * 900 * tb) * np.exp(-tb * 40)
    return (y / np.abs(y).max() * 0.5).astype(np.float32)


# --------------------------------------------------------------------------
# Situational score: a different original track for every video, and the mood
# changes with the scene (mystery -> tension -> action -> sad -> hope ...).
# --------------------------------------------------------------------------
MOODS = {
    #           progression (root, kind)                       bpm  layers
    "mystery": ([("A", "m"), ("F", ""), ("D", "m"), ("E", "")], 70, ("pad", "bells", "drone")),
    "curious": ([("D", "m"), ("A#", ""), ("C", ""), ("A", "m")], 92, ("pad", "arp", "tick")),
    "tension": ([("E", "m"), ("F", ""), ("E", "m"), ("D#", "")], 84, ("drone", "pulse", "strings")),
    "action":  ([("D", "m"), ("A#", ""), ("C", ""), ("A", "")], 118, ("drums", "arp", "drone", "strings")),
    "sad":     ([("A", "m"), ("E", "m"), ("F", ""), ("C", "")], 62, ("pad", "piano")),
    "hope":    ([("C", ""), ("G", ""), ("A", "m"), ("F", "")], 84, ("pad", "piano", "arp")),
    "epic":    ([("D", "m"), ("A#", ""), ("F", ""), ("C", "")], 96, ("strings", "drums", "pad")),
    # neon / game theme (synthwave): driving bass, arps, drums
    "synth":   ([("A", "m"), ("F", ""), ("C", ""), ("G", "")], 104, ("bass", "arp", "drums", "pad")),
    "hype":    ([("F", "m"), ("C#", ""), ("G#", ""), ("D#", "")], 122, ("bass", "arp", "drums", "strings")),
    "cool":    ([("D", "m"), ("C", ""), ("A#", ""), ("C", "")], 92, ("bass", "pad", "tick", "bells")),
    # silent-film era (video 011): honky-tonk stride piano, playful or dark
    "ragtime": ([("C", ""), ("A", ""), ("D", ""), ("G", "")], 112, ("stride", "melody")),
    "silent_dark": ([("A", "m"), ("D", "m"), ("E", ""), ("A", "m")], 76, ("stride", "melody", "drone")),
    # Mughal moonlight (video 012): tanpura drone + santoor-like plucks on a raga scale (+ soft tabla)
    #   major root = Yaman-like scale (romantic, moonlit), minor root = Bhairavi-like scale (sad, dark)
    "raag": ([("C", "")] * 4, 84, ("tanpura", "santoor", "tabla")),
    "raag_calm": ([("C", "")] * 4, 70, ("tanpura", "santoor_slow", "pad")),
    "raag_dark": ([("C", "m")] * 4, 66, ("tanpura", "santoor_slow", "drone")),
    "raag_epic": ([("D", "")] * 4, 96, ("tanpura", "santoor", "tabla", "strings")),
}

# Himalaya ice (video 013): cold pad, breathy pahadi flute on a pentatonic scale, wind; dark/tension variants
MOODS.update({
    "frost": ([("D", "m"), ("A#", ""), ("F", ""), ("C", "")], 72, ("pad", "flute")),
    "frost_dark": ([("D", "m"), ("D", "m"), ("A#", ""), ("A", "")], 64, ("drone", "bells")),
    "frost_tension": ([("E", "m"), ("F", ""), ("E", "m"), ("D#", "")], 82, ("drone", "pulse", "strings")),
})

# Indus clay (video 014): earthy flute + tanpura + soft hand drum; dark cave version; AI version with a digital pulse
MOODS.update({
    "indus": ([("D", "m"), ("C", ""), ("A#", ""), ("C", "")], 78, ("tanpura", "flute", "tabla")),
    "indus_dark": ([("D", "m"), ("D", "m"), ("D#", ""), ("D", "m")], 66, ("tanpura", "flute", "drone", "bells")),
    "indus_ai": ([("D", "m"), ("A#", ""), ("C", ""), ("D", "m")], 100, ("bass", "arp", "drone", "tick")),
})

RAAG_SCALES = {"": [0, 2, 4, 6, 7, 9, 11], "m": [0, 1, 3, 5, 7, 8, 10]}


def _tone(f, t, rng, kind):
    if kind == "pad":
        out = 0
        for det in (-0.7, 0.0, 0.7):
            ph = rng.uniform(0, 6.28)
            out = out + np.sin(2 * np.pi * (f + det) * t + ph) + 0.25 * np.sin(4 * np.pi * (f + det) * t + ph)
        return out / 3
    if kind == "strings":
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t)
        ph = 2 * np.pi * f * np.cumsum(vib) / SR
        return sum(np.sin(ph * k) / k for k in range(1, 7))
    if kind == "piano":
        return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.2 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 2.2)
    if kind == "bass":
        ph = (f * t) % 1.0
        saw = 2 * ph - 1
        return _onepole(saw.astype(np.float32), 0.25) * np.exp(-t * 1.5) * 1.6
    if kind == "pluck":
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 7)
    if kind == "flute":    # breathy sine with vibrato and a soft attack
        vib = np.sin(2 * np.pi * 5.2 * t) * 0.004 * np.clip(t * 2, 0, 1)
        ph = 2 * np.pi * f * np.cumsum(1 + vib) / SR
        env = np.clip(t * 6, 0, 1) * np.exp(-t * 0.9)
        breath = rng.normal(0, 0.008, len(t))   # almost no air (owner 2026-12-28)
        return (np.sin(ph) + 0.18 * np.sin(2 * ph) + breath) * env
    if kind == "tanpura":   # buzzy long pluck, many harmonics (jawari)
        env = np.exp(-t * 0.7)
        return sum((1.0 / k) * (1 + 0.35 * np.sin(2 * np.pi * 0.6 * t * k)) * np.sin(2 * np.pi * f * k * t) for k in range(1, 9)) * env * 0.5
    if kind == "santoor":   # hammered metal strings: slightly inharmonic, quick decay
        return (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * 2.01 * f * t) + 0.22 * np.sin(2 * np.pi * 3.03 * f * t)
                + 0.3 * np.sin(2 * np.pi * (f + 1.2) * t)) * np.exp(-t * 3.8)
    if kind == "bell":
        return (np.sin(2 * np.pi * f * t) * np.exp(-t * 1.8) + 0.4 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 3.5))
    return np.sin(2 * np.pi * f * t)


def _note(out, start, length, f, rng, kind, gain):
    s0 = int(start * SR)
    L = int(length * SR)
    if s0 >= len(out) or L <= 0:
        return
    L = min(L, len(out) - s0)
    t = np.arange(L) / SR
    env = np.clip(t / 0.02, 0, 1) * np.clip((length - t) / 0.3, 0, 1)
    if kind in ("pad", "strings"):
        env = np.clip(t / min(1.2, length / 3), 0, 1) * np.clip((length - t) / min(1.5, length / 3), 0, 1)
    out[s0:s0 + L] += (_tone(f, t, rng, kind) * env * gain).astype(np.float32)


def _drum(out, start, kind, gain):
    s0 = int(start * SR)
    L = int(0.45 * SR)
    if s0 + L >= len(out):
        return
    t = np.arange(L) / SR
    if kind == "kick":
        f = 60 * np.exp(-t * 10) + 42
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8)
    elif kind == "tom":
        f = 110 * np.exp(-t * 6) + 70
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    elif kind in ("dha", "na", "ti", "ge", "ka"):   # tabla-like strokes
        y = 0
        if kind in ("dha", "ge"):
            f = 95 * np.exp(-t * 4) + 70
            y = y + np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)
        if kind in ("dha", "na", "ti"):
            ft = 520 if kind != "ti" else 680
            y = y + 0.7 * (np.sin(2 * np.pi * ft * t) + 0.4 * np.sin(2 * np.pi * ft * 2.1 * t)) * np.exp(-t * (14 if kind == "ti" else 9))
        if kind == "ka":
            y = np.random.default_rng(int(start * 100)).normal(0, 1, L) * np.exp(-t * 45) * 0.5
    else:  # tick / hat
        y = np.random.default_rng(int(start * 100)).normal(0, 1, L) * np.exp(-t * 60) * 0.3
    out[s0:s0 + L] += (y * gain).astype(np.float32)


def mood_music(seconds, mood, seed):
    """One continuous original piece for a mood. seed makes every video different."""
    rng = np.random.default_rng(seed)
    prog, bpm, layers = MOODS.get(mood, MOODS["mystery"])
    # each video: transpose, tempo and progression order vary with the seed
    shift = int(rng.integers(-3, 4))
    bpm = bpm * rng.uniform(0.92, 1.08)
    r = int(rng.integers(0, len(prog)))
    prog = prog[r:] + prog[:r]
    beat = 60.0 / bpm
    bar = beat * 4
    n = int(seconds * SR) + SR
    out = np.zeros(n, np.float32)
    names = list(NOTE.keys())
    deg_state = [7]
    for k in range(int(seconds / bar) + 2):
        root, kind = prog[k % len(prog)]
        idx = (NOTE[root] + 9 + shift) % 12
        third = 3 if kind == "m" else 4
        chord = [names[idx], names[(idx + third) % 12], names[(idx + 7) % 12]]
        b0 = k * bar
        if "pad" in layers:
            for j, nm in enumerate(chord):
                _note(out, b0, bar + 0.6, hz(nm, 3 if j == 0 else 4), rng, "pad", 0.05)
        if "strings" in layers:
            for j, nm in enumerate(chord[:2]):
                _note(out, b0, bar + 0.4, hz(nm, 3), rng, "strings", 0.035)
        if "drone" in layers:
            _note(out, b0, bar + 0.5, hz(chord[0], 2), rng, "pad", 0.09)
        if "piano" in layers:
            for i in range(4):
                if rng.random() < 0.8:
                    nm = chord[int(rng.integers(0, 3))]
                    _note(out, b0 + i * beat, beat * 2, hz(nm, 4 + int(rng.integers(0, 2))), rng, "piano", 0.07)
        if "arp" in layers:
            pat = [0, 1, 2, 1, 0, 2, 1, 2]
            for i in range(8):
                nm = chord[pat[(i + k) % 8]]
                _note(out, b0 + i * beat / 2, beat * 0.6, hz(nm, 4 + (i % 3 == 2)), rng, "pluck", 0.05)
        if "bells" in layers and rng.random() < 0.7:
            nm = chord[int(rng.integers(0, 3))]
            _note(out, b0 + rng.uniform(0, bar - 1), 3.0, hz(nm, 5), rng, "bell", 0.04)
        if "bass" in layers:
            for i in range(8):
                nm = chord[0] if i % 4 != 3 else chord[2]
                _note(out, b0 + i * beat / 2, beat * 0.45, hz(nm, 2), rng, "bass", 0.12)
        if "pulse" in layers:
            for i in range(4):
                _drum(out, b0 + i * beat, "kick", 0.25 if i % 2 == 0 else 0.15)
        if "drums" in layers:
            for i in range(8):
                if i % 4 == 0:
                    _drum(out, b0 + i * beat / 2, "kick", 0.35)
                if i in (3, 7):
                    _drum(out, b0 + i * beat / 2, "tom", 0.22)
                _drum(out, b0 + i * beat / 2, "tick", 0.12)
        if "tick" in layers:
            for i in range(8):
                _drum(out, b0 + i * beat / 2, "tick", 0.08)
        if "flute" in layers:
            penta = [0, 2, 3, 7, 9, 12, 14]
            for i in range(4):
                if rng.random() < 0.55:
                    semis = penta[int(rng.integers(0, len(penta)))]
                    _note(out, b0 + i * beat + rng.uniform(0, 0.08), beat * rng.choice([1.5, 2.5]), hz(names[idx], 5) * 2 ** (semis / 12), rng, "flute", 0.045)
        if "tanpura" in layers:   # Pa - Sa - Sa - Sa (low)
            sa = hz(names[idx], 2)
            for i, mult in enumerate((1.5, 2.0, 2.0, 1.0)):
                _note(out, b0 + i * bar / 4, bar * 0.9, sa * mult, rng, "tanpura", 0.06)
        if "santoor" in layers or "santoor_slow" in layers:
            sc = RAAG_SCALES.get(kind, RAAG_SCALES[""])
            slow = "santoor_slow" in layers
            steps = 4 if slow else 8
            for i in range(steps):
                if rng.random() < (0.6 if slow else 0.78):
                    deg_state[0] = int(np.clip(deg_state[0] + rng.choice([-2, -1, -1, 1, 1, 2]), 0, 13))
                    deg = deg_state[0]
                    semis = sc[deg % 7] + 12 * (deg // 7)
                    f = hz(names[idx], 4) * 2 ** (semis / 12)
                    st = b0 + i * bar / steps
                    _note(out, st, beat * (1.6 if slow else 0.9), f, rng, "santoor", 0.06)
                    if not slow and rng.random() < 0.35:   # tremolo double stroke
                        _note(out, st + beat / 6, beat * 0.6, f, rng, "santoor", 0.035)
        if "tabla" in layers:   # keherwa-ish: dha ge na ti na ka dhi na
            for i, (kd, g) in enumerate((("dha", 0.3), ("ge", 0.2), ("na", 0.18), ("ti", 0.12), ("na", 0.18), ("ka", 0.1), ("dha", 0.26), ("na", 0.16))):
                _drum(out, b0 + i * beat / 2, kd, g)
        if "stride" in layers:   # oom-pah: low bass on 1 & 3, chord on 2 & 4 (slightly detuned = old upright piano)
            for i in range(4):
                if i % 2 == 0:
                    nm = chord[0] if i == 0 else chord[2]
                    _note(out, b0 + i * beat, beat * 0.9, hz(nm, 2) * 1.003, rng, "piano", 0.11)
                else:
                    for nm in chord:
                        _note(out, b0 + i * beat, beat * 0.6, hz(nm, 4) * 0.997, rng, "piano", 0.05)
        if "melody" in layers:
            for i in range(8):
                if rng.random() < 0.7:
                    nm = chord[int(rng.integers(0, 3))]
                    _note(out, b0 + i * beat / 2 + (0.04 if i % 2 else 0), beat * 0.5, hz(nm, 5), rng, "piano", 0.045)
    return out[:int(seconds * SR)]


def score(segments, total, seed):
    """segments: [(start, end, mood)] -> one track with 2 s crossfades between moods."""
    n = int(total * SR)
    out = np.zeros(n, np.float32)
    merged = []
    for s, e, m in segments:
        if merged and merged[-1][2] == m:
            merged[-1][1] = e
        else:
            merged.append([s, e, m])
    xf = 2.0
    for i, (s, e, m) in enumerate(merged):
        a0, a1 = int(max(0, s - xf / 2) * SR), int(min(total, e + xf / 2) * SR)
        seg = mood_music((a1 - a0) / SR + 0.1, m, seed + sum(map(ord, m)) + i * 7)[:a1 - a0]
        seg = seg / (np.abs(seg).max() + 1e-6)
        L = len(seg)
        k = min(int(xf * SR), L // 2)
        if i > 0 and k:
            seg[:k] *= np.linspace(0, 1, k)
        if i < len(merged) - 1 and k:
            seg[-k:] *= np.linspace(1, 0, k)
        out[a0:a0 + L] += seg
    return out / (np.abs(out).max() + 1e-6)


# --------------------------------------------------------------------------
# Sound effects library (all procedural, original). Named sfx can be put on any line:
#   "sfx": "cash" | ["pop", {"name": "siren", "at": 0.8, "gain": 0.7}]
# --------------------------------------------------------------------------
def _t(sec):
    return np.arange(int(sec * SR)) / SR


def _norm(y, g):
    return (y / (np.abs(y).max() + 1e-6) * g).astype(np.float32)


def _hp(x, a=0.6):
    return x - _onepole(x.astype(np.float32), a)


def sfx_pop(seed=0):
    t = _t(0.18)
    f = 500 + 900 * (t / t[-1])
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 22)
    return _norm(y, 0.45)


def sfx_ding(seed=0):
    t = _t(0.9)
    y = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((1320, 4), (1980, 6), (2640, 9)))
    y[int(0.12 * SR):] += (np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 5))[:len(t) - int(0.12 * SR)]
    return _norm(y, 0.4)


def sfx_cash(seed=0):
    rng = np.random.default_rng(seed)
    t = _t(1.0)
    drawer = _onepole(rng.normal(0, 1, len(t)).astype(np.float32), 0.2) * np.exp(-((t - 0.05) / 0.06) ** 2)
    bell = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 3.5) for f in (2093, 2637, 3136))
    bell[:int(0.08 * SR)] = 0
    return _norm(drawer * 2 + bell * 0.8, 0.55)


def sfx_coins(seed=0):
    rng = np.random.default_rng(seed)
    t = _t(1.1)
    y = np.zeros(len(t))
    for k in range(14):
        s0 = int(rng.uniform(0, 0.8) * SR)
        f = rng.uniform(3000, 6200)
        L = len(t) - s0
        tt = np.arange(L) / SR
        y[s0:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * rng.uniform(18, 35)) * rng.uniform(0.4, 1)
    return _norm(y, 0.4)


def sfx_glass(seed=0):
    rng = np.random.default_rng(seed)
    t = _t(1.3)
    crash = _hp(rng.normal(0, 1, len(t)), 0.5) * np.exp(-t * 7)
    y = crash * 1.2
    for k in range(26):
        s0 = int(rng.uniform(0.02, 0.9) * SR)
        f = rng.uniform(2500, 7500)
        tt = np.arange(len(t) - s0) / SR
        y[s0:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * rng.uniform(25, 60)) * rng.uniform(0.2, 0.7)
    return _norm(y, 0.6)


def sfx_siren(seed=0, sec=2.4):
    t = _t(sec)
    f = 900 + 380 * np.sin(2 * np.pi * 1.3 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sign(np.sin(ph)) * 0.4 + np.sin(ph)
    env = np.minimum(1, t / 0.3) * np.minimum(1, (sec - t) / 0.6)
    return _norm(_onepole(y.astype(np.float32), 0.35) * env, 0.32)


def sfx_engine(seed=0, sec=1.8):
    rng = np.random.default_rng(seed)
    t = _t(sec)
    f = 55 + 120 * (1 - np.exp(-t * 2.2))
    ph = (np.cumsum(f) / SR) % 1.0
    saw = 2 * ph - 1
    y = _onepole(saw.astype(np.float32), 0.3) + 0.3 * _onepole(rng.normal(0, 1, len(t)).astype(np.float32), 0.1)
    env = np.minimum(1, t / 0.1) * np.minimum(1, (sec - t) / 0.4)
    return _norm(y * env, 0.45)


def sfx_screech(seed=0):
    rng = np.random.default_rng(seed)
    t = _t(1.0)
    n = _hp(rng.normal(0, 1, len(t)), 0.3)
    tone = np.sin(2 * np.pi * (1900 + 120 * np.sin(2 * np.pi * 9 * t)) * t)
    env = np.minimum(1, t / 0.05) * np.exp(-t * 1.8)
    return _norm((n * 0.6 + tone) * env, 0.35)


def sfx_type(seed=0, sec=1.2):
    rng = np.random.default_rng(seed)
    t = _t(sec)
    y = np.zeros(len(t))
    k = 0.0
    while k < sec - 0.05:
        s0 = int(k * SR)
        L = int(0.03 * SR)
        y[s0:s0 + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / SR * 180)
        k += rng.uniform(0.06, 0.14)
    return _norm(_hp(y, 0.4), 0.3)


def sfx_beep(seed=0):
    t = _t(0.9)
    y = np.zeros(len(t))
    for k in range(3):
        s0 = int(k * 0.28 * SR)
        L = int(0.14 * SR)
        y[s0:s0 + L] += np.sign(np.sin(2 * np.pi * 1000 * np.arange(L) / SR))
    return _norm(_onepole(y.astype(np.float32), 0.5), 0.22)


def sfx_camera(seed=0):
    rng = np.random.default_rng(seed)
    t = _t(0.25)
    y = rng.normal(0, 1, len(t)) * (np.exp(-t * 90) + 0.6 * np.exp(-((t - 0.09) * 70) ** 2))
    return _norm(_hp(y, 0.4), 0.4)


def sfx_riser(seed=0, sec=1.6):
    t = _t(sec)
    # soft rising strings-like tone, no air/noise (owner 2026-12-28)
    f = 110 * 2 ** (1.0 * t / sec)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + 0.4 * np.sin(1.5 * ph) + 0.25 * np.sin(2 * ph)
    return _norm(y * (t / sec) ** 1.5 * np.clip((sec - t) / 0.12, 0, 1), 0.22)


def sfx_glitch(seed=0):
    rng = np.random.default_rng(seed)
    t = _t(0.7)
    y = np.zeros(len(t))
    k = 0
    while k < len(t):
        L = int(rng.uniform(0.02, 0.07) * SR)
        f = rng.choice([180, 440, 1200, 2400])
        seg = np.sign(np.sin(2 * np.pi * f * np.arange(L) / SR)) if rng.random() < 0.5 else rng.normal(0, 1, L)
        y[k:k + L] = seg[:len(y[k:k + L])] * rng.uniform(0.2, 1)
        k += L + int(rng.uniform(0, 0.03) * SR)
    return _norm(y, 0.3)


def sfx_thud(seed=0):
    t = _t(0.5)
    f = 90 * np.exp(-t * 8) + 40
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    return _norm(y, 0.6)


def sfx_ring(seed=0):
    """Old rotary phone bell: fast metal clapper, two bursts."""
    t = np.arange(int(1.6 * SR)) / SR
    gate = ((t < 0.6) | ((t > 0.9) & (t < 1.5))).astype(np.float32)
    clap = (np.sin(2 * np.pi * 22 * t) > 0).astype(np.float32)
    tone = np.sin(2 * np.pi * 1180 * t) + 0.6 * np.sin(2 * np.pi * 1730 * t) + 0.3 * np.sin(2 * np.pi * 2650 * t)
    y = tone * (0.5 + 0.5 * clap) * gate
    return (y / np.abs(y).max() * 0.45).astype(np.float32)


def sfx_thunder(seed=0):
    rng = np.random.default_rng(seed + 9)
    n = int(2.6 * SR)
    t = np.arange(n) / SR
    y = rng.normal(0, 1, n).astype(np.float32)
    y = _onepole(y, 0.02)
    y = _onepole(y, 0.03)
    env = np.clip(t / 0.05, 0, 1) * np.exp(-t * 1.3) * (1 + 0.6 * np.sin(2 * np.pi * 3 * t) ** 2)
    y = y * env
    return (y / (np.abs(y).max() + 1e-6) * 0.7).astype(np.float32)


def sfx_bell(seed=0):
    """Distant church bell."""
    t = np.arange(int(3.0 * SR)) / SR
    f = 220
    y = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for a, m, d in ((1, 1, 0.9), (0.6, 2.0, 1.4), (0.4, 2.76, 2.0), (0.25, 5.4, 3.0)))
    return (y / np.abs(y).max() * 0.45).astype(np.float32)


def _hits(seed, sec, times, fn, g):
    """Several short hits in one sound."""
    rng = np.random.default_rng(seed)
    y = np.zeros(int(sec * SR))
    for k in times:
        h = fn(rng)
        s0 = int(k * SR)
        y[s0:s0 + len(h)] += h[:max(0, len(y) - s0)]
    return _norm(y, g)


def sfx_stone(seed=0):
    """A stone or clay piece put down: two short dull knocks."""
    def hit(rng):
        t = _t(0.16)
        f = rng.uniform(320, 420)
        return (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 2.3 * t)) * np.exp(-t * 45) * rng.uniform(.5, 1)
    return _hits(seed, 0.4, (0.0, 0.09), hit, 0.35)


def sfx_chisel(seed=0):
    """Small carving taps."""
    def hit(rng):
        t = _t(0.08)
        f = rng.uniform(1500, 2100)
        return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 1.7 * t)) * np.exp(-t * 90)
    return _hits(seed, 0.6, (0.0, 0.16, 0.32), hit, 0.22)


def sfx_paper(seed=0):
    """A page or card: a few tiny crackles, 0.2 s."""
    def hit(rng):
        n = int(0.012 * SR)
        return rng.normal(0, 1, n) * np.exp(-np.arange(n) / n * 5) * rng.uniform(.3, 1)
    times = np.sort(np.random.default_rng(seed).uniform(0, 0.2, 12))
    return _hits(seed, 0.26, times, hit, 0.2)


def sfx_steps(seed=0):
    """Four soft footsteps."""
    def hit(rng):
        t = _t(0.12)
        return np.sin(2 * np.pi * (95 * np.exp(-t * 10) + 60) * t) * np.exp(-t * 35) * rng.uniform(.7, 1)
    return _hits(seed, 1.6, (0.0, 0.4, 0.8, 1.2), hit, 0.35)


def sfx_water(seed=0):
    """Water drops (round, tonal)."""
    def hit(rng):
        t = _t(0.14)
        f0 = rng.uniform(500, 900)
        return np.sin(2 * np.pi * np.cumsum(f0 * (1 + 5 * t)) / SR) * np.exp(-t * 28) * rng.uniform(.4, 1)
    times = np.sort(np.random.default_rng(seed).uniform(0, 1.2, 9))
    return _hits(seed, 1.5, times, hit, 0.25)


def sfx_train(seed=0):
    """Steam train wheels: clack-clack, clack-clack, then a short two-tone whistle."""
    def hit(rng):
        t = _t(0.1)
        return (np.sin(2 * np.pi * 180 * t) + 0.5 * np.sin(2 * np.pi * 620 * t)) * np.exp(-t * 45)
    y = _hits(seed, 2.0, (0.0, 0.12, 0.5, 0.62, 1.0, 1.12, 1.5, 1.62), hit, 0.35)
    t = _t(0.7)
    w = (np.sin(2 * np.pi * 587 * t) + np.sin(2 * np.pi * 740 * t)) * np.sin(np.pi * t / 0.7) * 0.05
    y[int(0.2 * SR):int(0.2 * SR) + len(w)] += w.astype(np.float32)
    return y


def sfx_tick(seed=0):
    """Clock: tick, tock."""
    def hit(rng):
        t = _t(0.05)
        return np.sin(2 * np.pi * 1300 * t) * np.exp(-t * 110)
    return _hits(seed, 0.6, (0.0, 0.5), hit, 0.25)


def sfx_heart(seed=0):
    """Heartbeat for tense lines."""
    def hit(rng):
        t = _t(0.2)
        return np.sin(2 * np.pi * 55 * t) * np.exp(-t * 18)
    return _hits(seed, 1.8, (0.0, 0.25, 0.9, 1.15), hit, 0.45)


def sfx_knock(seed=0):
    """Knock on a wooden door."""
    def hit(rng):
        t = _t(0.12)
        return (np.sin(2 * np.pi * 210 * t) + 0.5 * np.sin(2 * np.pi * 480 * t)) * np.exp(-t * 40)
    return _hits(seed, 0.8, (0.0, 0.2, 0.4), hit, 0.45)


# Owner 2026-12-28: no air/hiss sounds (whoosh, wind, crowd noise) in any video, they do not exist here any more.
SFX = {"stone": sfx_stone, "chisel": sfx_chisel, "paper": sfx_paper, "steps": sfx_steps,
       "water": sfx_water, "train": sfx_train, "tick": sfx_tick, "heart": sfx_heart, "knock": sfx_knock,
       "pop": sfx_pop, "ding": sfx_ding, "notify": sfx_ding, "cash": sfx_cash, "coins": sfx_coins,
       "glass": sfx_glass, "siren": sfx_siren, "engine": sfx_engine, "screech": sfx_screech,
       "type": sfx_type, "keyboard": sfx_type, "beep": sfx_beep, "alarm": sfx_beep, 
       "camera": sfx_camera, "riser": sfx_riser, "glitch": sfx_glitch,
       "thud": sfx_thud, "ring": sfx_ring, "phone": sfx_ring, "thunder": sfx_thunder, "bell": sfx_bell, "click": lambda seed=0: click(), "boom": boom}


def make_sfx(name, seed=0):
    fn = SFX.get(name)
    return fn(seed) if fn else None

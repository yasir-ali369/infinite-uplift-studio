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


def speak(text, voice, rate="+0%", pitch="+0Hz"):
    """Synthesize one line, cached. Returns mono float32 at SR."""
    if OFFLINE:
        n = len(text.split())
        return np.zeros(int(SR * max(1.0, n / 2.4)), np.float32)
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.md5(f"{voice}|{rate}|{pitch}|{text}".encode()).hexdigest()
    path = os.path.join(CACHE, key + ".mp3")
    if not (os.path.exists(path) and os.path.getsize(path) > 0):
        last = None
        for attempt in range(5):
            try:
                asyncio.run(_tts(text, voice, rate, pitch, path))
                if os.path.getsize(path) > 0:
                    break
            except Exception as e:  # network hiccups happen; retry
                last = e
                time.sleep(2 + attempt * 3)
        else:
            raise RuntimeError(f"TTS failed for line: {text[:60]}... ({last})")
    a = decode(path)
    # trim leading/trailing silence a bit
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz):
        a = a[max(0, nz[0] - int(0.03 * SR)): nz[-1] + int(0.08 * SR)]
    return a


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


def whoosh(seed=0):
    rng = np.random.default_rng(seed)
    L = int(0.7 * SR)
    noise = rng.normal(0, 1, L).astype(np.float32)
    tb = np.arange(L) / SR
    env = np.sin(np.pi * np.clip(tb / 0.7, 0, 1)) ** 2
    a = 0.05 + 0.25 * env
    y = _onepole(noise, 0.18) * env
    return (y / (np.abs(y).max() + 1e-6) * 0.35).astype(np.float32) * (a / a.max())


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


def mix(voice, music, sfx, music_db=-20, duck_db=-10):
    n = len(voice)
    music = music[:n] if len(music) >= n else np.pad(music, (0, n - len(music)))
    v = voice / (np.abs(voice).max() + 1e-6) * 0.89
    env = envelope(v)
    env = env / (env.max() + 1e-6)
    duck = 10 ** ((duck_db * np.clip(env * 3, 0, 1)) / 20)
    m = music * (10 ** (music_db / 20)) * duck
    out = v + m + sfx[:n]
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

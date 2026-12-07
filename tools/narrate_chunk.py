"""Pre-make the Parler voice for part of a story (parallel jobs), into .cache/tts with the same cache keys
the renderer uses.   python tools/narrate_chunk.py stories/NNN-slug CHUNK N_CHUNKS"""
import json
import os
import sys
import time

sys.path.insert(0, ".")
from studio import audio  # noqa: E402
from studio.render import DEFAULT_RATE, line_speed, line_voice  # noqa: E402

story_dir, k, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
st = json.load(open(os.path.join(story_dir, "story.json")))
lines = [l for sc in st["scenes"] for l in sc.get("lines", [])]
mine = [(i, l) for i, l in enumerate(lines) if i % n == k]
t0 = time.time()
for j, (i, l) in enumerate(mine):
    r, p = line_voice(l, st.get("rate", DEFAULT_RATE), st.get("pitch", "+0Hz"))
    audio.speak(l["say"], l.get("voice", st.get("voice")), r, p, caption=st.get("tts_caption"), speed=line_speed(st, l))
    print(f"chunk {k}: line {i + 1} done ({j + 1}/{len(mine)}), {(time.time() - t0) / 60:.1f} min", flush=True)

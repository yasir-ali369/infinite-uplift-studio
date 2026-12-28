"""Render a story folder into a finished video + thumbnail + subtitles + upload notes.

Usage:  python -m studio.render stories/<folder>
Env:    STUDIO_SCALE=0.5 (preview), STUDIO_OFFLINE=1 (no TTS/stock), STUDIO_LIMIT=5 (first N scenes)
"""
import json
import os
import subprocess
import sys
import time

import cv2
import numpy as np

from . import styles

from . import audio, beats, stock
from .cards import (apply_punch, chunk_subs, overlay_pop_text, overlay_sub,
                    overlay_subscribe, overlay_tag, overlay_watermark, render_fact,
                    render_quote, render_title)
from .common import FPS, H, W, finish
from .maps import render_map
from .stage import render_stage

LINE_GAP = 0.22
SCENE_PAD = 0.35
DEFAULT_RATE = "+25%"          # house rule: narration at 1.25x
MIN_LEN, MAX_LEN = 240, 600    # house rule: 4-10 minutes
SUBSCRIBE_DUR = 4.6
LAST_PART = 0.75               # a subscribe line after this point is the ending: button in the centre


def load_story(folder):
    with open(os.path.join(folder, "story.json"), encoding="utf-8") as fh:
        return json.load(fh)


def build_timeline(story):
    voice = story.get("voice", "parler")
    rate = story.get("rate", DEFAULT_RATE)
    pitch = story.get("pitch", "+0Hz")
    scenes = story["scenes"]
    limit = int(os.environ.get("STUDIO_LIMIT", "0") or 0)
    if limit:
        scenes = scenes[:limit]
    t = 0.0
    voice_parts = []
    for si, sc in enumerate(scenes):
        sc["start"] = t
        sc["subs"] = []
        sc["windows"] = []
        lt = 0.12
        spoken = []
        for li, line in enumerate(sc.get("lines", [])):
            print(f"  voice {si + 1}/{len(scenes)} line {li + 1}", flush=True)
            lr, lp = line_voice(line, rate, pitch)
            a = audio.speak(line["say"], line.get("voice", voice), lr, lp, caption=story.get("tts_caption"), speed=line_speed(story, line))
            d = len(a) / audio.SR
            voice_parts.append((t + lt, a))
            spoken.append((line["say"], lt, d))
            for c0, c1, txt in chunk_subs(line.get("sub", ""), d):
                sc["subs"].append((lt + c0, lt + c1, txt))
            sc["windows"].append([0.0 if li == 0 else lt, None, line])
            lt += d + line.get("pause", LINE_GAP)
        sc["dur"] = max(lt + SCENE_PAD - LINE_GAP, sc.get("min_dur", 2.0))
        for i, w in enumerate(sc["windows"]):
            w[1] = sc["windows"][i + 1][0] if i + 1 < len(sc["windows"]) else sc["dur"]
        # "@word" times -> the moment the narrator says that word
        for w, sp in zip(sc["windows"], spoken):
            beats.resolve_line(w[2], sp, w[0], w[1])
        find = beats.make_finder(spoken or [("", 0, 1)], 0.0, sc["dur"])
        for k in [k for k in sc if k not in ("lines", "windows", "subs", "start", "dur", "chapter", "tag")]:
            sc[k] = beats.resolve(sc[k], find)
        t += sc["dur"]
    total = t
    v = np.zeros(int(total * audio.SR) + audio.SR, np.float32)
    for st, a in voice_parts:
        i = int(st * audio.SR)
        v[i:i + len(a)] += a
    return scenes, total, v


ENERGY = {  # narrator energy per line: (rate change in %, pitch change in Hz)
    "hype": (12, 6), "high": (7, 3), "normal": (0, 0), "calm": (-8, -2), "sad": (-12, -4), "whisper": (-10, -6),
}


def line_speed(story, line):
    """Speed-up for open-source (Parler) lines, same formula everywhere so cached files match."""
    return round(story.get("tts_speed", 1.15) * {"high": 1.04, "calm": 0.96}.get(line.get("energy"), 1.0), 3)


def line_voice(line, rate, pitch):
    """Line rate/pitch from the story base + the line's "energy" (owner rule: voice follows the situation)."""
    if line.get("rate"):
        return line["rate"], line.get("pitch", pitch)
    dr, dp = ENERGY.get(line.get("energy", "normal"), (0, 0))
    r = int(str(rate).replace("%", "")) + dr
    pz = int(str(pitch).replace("Hz", "")) + dp
    return f"{r:+d}%", line.get("pitch", f"{pz:+d}Hz")


def subscribe_time(story, total):
    """Corner button: when the narrator asks mid-video (30-75%), exactly then; otherwise the middle of the video."""
    for sc in story["scenes"]:
        for w0, _, line in sc.get("windows", []):
            s = sc["start"] + w0
            if asks_subscribe(line) and 0.3 * total <= s < LAST_PART * total:
                return s
    return total * story.get("subscribe_at", 0.5)


def asks_subscribe(line):
    """Centre popup when the narrator asks viewers to subscribe."""
    return line.get("subscribe", "सब्सक्राइब" in line.get("say", "") or "subscribe" in line.get("sub", "").lower())


def build_audio(story, scenes, total, voice):
    n = len(voice)
    sfx = np.zeros(n, np.float32)

    def add(sec, w):
        k = max(0, int(sec * audio.SR))
        sfx[k:k + len(w)] += w[:max(0, n - k)]

    for i, sc in enumerate(scenes):
        s = sc.get("sfx")     # no automatic "air" sound between scenes or pictures (owner 2026-12-28)
        if s == "boom":
            add(sc["start"] - 0.1, audio.boom(i))
        elif s:
            w = audio.make_sfx(s, i)
            if w is not None:
                add(sc["start"], w)
        for wi, (w0, w1, line) in enumerate(sc["windows"]):
            fx = line.get("punch", [])
            if "boom" in fx:
                add(sc["start"] + w0, audio.boom(i + 50) * 0.8)
            # owner rule: something new on screen = a sound. Pop text gets a pop unless the line names its own sfx.
            named = line.get("sfx", [])
            if isinstance(named, (str, dict)):
                named = [named]
            if line.get("text") and not named:
                add(sc["start"] + w0 + 0.02, audio.sfx_pop(i * 10 + wi) * 0.9)
            # every element that appears brings its own soft sound, at the moment it appears
            for a, b, vis in beats.parts(line, w0, w1):
                if a == w0 and (named or line.get("text")):
                    continue
                for at, nm in beats.element_sounds(vis):
                    add(sc["start"] + a + at * (b - a), audio.make_sfx(nm, i * 17 + wi) * 0.7)
            for k, nm in enumerate(named):
                spec = nm if isinstance(nm, dict) else {"name": nm}
                w = audio.make_sfx(spec["name"], i * 31 + wi * 7 + k)
                if w is not None:
                    at = spec.get("at", 0.0)
                    off = at * (w1 - w0) if at <= 1.0 else at
                    add(sc["start"] + w0 + off, w * spec.get("gain", 1.0))
    if not os.environ.get("STUDIO_LIMIT"):
        add(subscribe_time(story, total) + 1.9, audio.click())
    for sc in scenes:
        for w0, _, line in sc["windows"]:
            if asks_subscribe(line) and sc["start"] + w0 >= LAST_PART * total:
                add(sc["start"] + w0 + 1.9, audio.click())
    base_mood = story.get("music_mood", "mystery")
    segments = []
    for sc in scenes:
        lvl = sc.get("tension", 0.0)
        mood = sc.get("music") or ("action" if lvl >= 0.8 else "tension" if lvl >= 0.4 else base_mood)
        segments.append((sc["start"], sc["start"] + sc["dur"], mood))
    music = audio.user_music(total + 1)
    if music is None:
        seed = sum(ord(c) * (i + 1) for i, c in enumerate(story.get("slug", "x")))
        music = audio.score(segments, total + 1, seed)
    return audio.mix(voice, music, sfx, story.get("music_db", -18), story.get("duck_db", -6))


def make_renderer(spec, dur):
    """Returns a function t -> frame for any visual spec (scene or per-line visual)."""
    spec = dict(spec)
    spec["dur"] = dur
    kind = spec.get("type", "stage")
    if kind == "map":
        return lambda t: render_map(spec, t, dur)
    if kind == "title":
        return lambda t: render_title(spec, t, dur)
    if kind == "fact":
        return lambda t: render_fact(spec, t, dur)
    if kind == "quote":
        return lambda t: render_quote(spec, t, dur)
    if kind == "stock":
        path, k = stock.fetch(spec["query"], spec.get("kind", "video"), spec.get("pick", 0),
                              spec.get("source"))
        clip = stock.StockClip(path, k, spec.get("look", "sepia"), spec.get("from", 0)) if path else None
        fb = spec.get("fallback", {"bg": "mountains", "mood": "dusk"})
        if clip and clip.ok:
            def f(t):
                fr = clip.frame(t, t / dur)
                return fr if fr is not None else render_stage(fb, t, dur)
            f.clip = clip
            return f
        print(f"  stock '{spec['query']}' not available -> paper fallback", flush=True)
        return lambda t: render_stage(fb, t, dur)
    return lambda t: render_stage(spec, t, dur)


def camera_drift(img, p, seed):
    """Slow push-in + pan so paper scenes never feel static (Zem TV style movement)."""
    z = 1.0 + 0.07 * p
    h, w = img.shape[:2]
    cw, ch = int(w / z), int(h / z)
    dirx = (-1, 1, 0, 1, -1)[seed % 5]
    x0 = int((w - cw) / 2 + dirx * (w - cw) / 2 * (p - 0.5))
    y0 = int((h - ch) / 2)
    x0 = max(0, min(w - cw, x0))
    return cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_LINEAR)


def render_video(story, scenes, total, wav_path, out_path):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav_path,
           "-c:v", "libx264", "-preset", os.environ.get("STUDIO_PRESET", "veryfast"),
           "-crf", os.environ.get("STUDIO_CRF", "19"), "-pix_fmt", "yuv420p",
           "-af", "loudnorm=I=-14:TP=-1.5:LRA=7", "-ar", "48000",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    prev_last = None
    t0 = time.time()
    total_frames = int(round(total * FPS))
    sub_t = subscribe_time(story, total) if not os.environ.get("STUDIO_LIMIT") else -99
    done = 0
    motion = beats.Motion(FPS)
    for si, sc in enumerate(scenes):
        f0 = int(round(sc["start"] * FPS))
        f1 = int(round((sc["start"] + sc["dur"]) * FPS))
        base = make_renderer(sc, sc["dur"])
        subs = []  # per-line visuals
        for w0, w1, line in sc["windows"]:
            ps = [(a, b, v, make_renderer(v, b - a) if v else None) for a, b, v in beats.parts(line, w0, w1)]
            subs.append((w0, w1, line, ps))
        xf = int(0.3 * FPS) if prev_last is not None else 0
        last = None
        for fi in range(f0, f1):
            t = (fi - f0) / FPS
            win = None
            for w in subs:
                if w[0] <= t < w[1]:
                    win = w
                    break
            part = next((q for q in reversed(win[3]) if q[0] <= t), win[3][0]) if win else None
            if part and part[3]:
                img = part[3](t - part[0])
                vtype = part[2].get("type", "stage")
                vp = (t - part[0]) / max(1e-6, part[1] - part[0])
            else:
                img = base(t)
                vtype = sc.get("type", "stage")
                vp = t / sc["dur"]
            if img.dtype != np.uint8:
                img = np.clip(img, 0, 255).astype(np.uint8)
            motion.add((si, win and win[0], part and part[0]), img, fi / FPS, win[2].get("sub", "") if win else "")
            if vtype in ("stage", "title", "fact", "quote"):
                img = camera_drift(img, vp, si)
            if sc.get("tag") and not (part and part[3] and vtype == "stock"):
                overlay_tag(img, sc["tag"], t)
            img = finish(img)
            if story.get("style"):
                img = styles.apply(img, story["style"], fi)
            if win:
                lt = t - win[0]
                line = win[2]
                if line.get("text"):
                    overlay_pop_text(img, line["text"], lt, line.get("text_color", "red"))
                if line.get("punch"):
                    img = apply_punch(img, lt, line["punch"])
            if fi - f0 < xf:
                a = (fi - f0) / xf
                img = cv2.addWeighted(img, a, prev_last, 1 - a, 0)
            overlay_watermark(img)
            for s0, s1, txt in sc["subs"] if story.get("burn_subtitles") else ():   # owner 2026-12-28: none in the video
                if s0 <= t < s1:
                    overlay_sub(img, txt)
                    break
            overlay_subscribe(img, fi / FPS - sub_t, SUBSCRIBE_DUR, "corner")
            if win and asks_subscribe(win[2]) and sc["start"] + win[0] >= LAST_PART * total:
                overlay_subscribe(img, t - win[0], max(3.0, win[1] - win[0]), "center")
            proc.stdin.write(img.tobytes())
            last = img
            done += 1
        for f in [base] + [q[3] for w in subs for q in w[3] if q[3]]:
            if hasattr(f, "clip"):
                f.clip.close()
        prev_last = last
        el = time.time() - t0
        print(f"  scene {si + 1}/{len(scenes)} done | {done}/{total_frames} frames | "
              f"{el / 60:.1f} min elapsed", flush=True)
    motion.report()
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed")


def render_thumbnail(story, scenes, out_path):
    from .common import alpha_blit, paper_label, px, text_sprite
    th = story.get("thumbnail", {})
    if th.get("visual"):
        fn = make_renderer(th["visual"], 10.0)
        img = fn(10.0 * th.get("at", 0.7))
    else:
        sc = scenes[min(th.get("scene", 0), len(scenes) - 1)]
        fn = make_renderer(sc, sc.get("dur", 10.0))
        img = fn(sc.get("dur", 10.0) * th.get("at", 0.7))
    if img.dtype != np.uint8:
        img = np.clip(img, 0, 255).astype(np.uint8)
    img = finish(img)
    if story.get("style"):
        img = styles.apply(img, story["style"], 1)
    grad = np.clip(np.linspace(0.2, 1.4, W), 0, 1)[None, :, None]
    img = (img * grad).astype(np.uint8)
    big = text_sprite(th.get("text", story.get("title", "")), th.get("size", 150), "title",
                      fill=th.get("color", "yellow"), stroke=10, max_width=W * 0.55, align="left")
    alpha_blit(img, big, px(60), H / 2 - big.shape[0] / 2)
    if th.get("tag"):
        tg = paper_label(th["tag"], 50, bg="red", fg="white", rot=-3)
        alpha_blit(img, tg, px(70), H / 2 - big.shape[0] / 2 - tg.shape[0])
    thumb = cv2.resize(img, (1280, 720), interpolation=cv2.INTER_AREA)
    cv2.imwrite(out_path, thumb[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])


def fmt_ts(sec):
    sec = int(sec)
    return f"{sec // 60}:{sec % 60:02d}"


def srt_ts(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(scenes, path):
    rows = []
    for sc in scenes:
        for s0, s1, txt in sc["subs"]:
            rows.append((sc["start"] + s0, sc["start"] + s1, txt))
    with open(path, "w", encoding="utf-8") as fh:
        for i, (a, b, txt) in enumerate(rows, 1):
            fh.write(f"{i}\n{srt_ts(a)} --> {srt_ts(b)}\n{txt}\n\n")


SETTINGS = """- Visibility: pehle Unlisted, check karke Public (ya Schedule: shaam 7-9 baje PK time)
- Audience: "No, it's not made for kids"
- Category: Education
- Video language: Hindi | Subtitles: subtitles.srt upload karein
- Altered or synthetic content: "No" (paper animation hai, asli lagne wala insaan ya waqia nahi)
- License: Standard YouTube License | Allow embedding: On
- Comments: On | Playlist: "Tareekh Ki Ansuni Kahaniyan"
- End screen: aakhri 15-20 sec mein 1 video + Subscribe element
- Cards: beech mein kisi related video ka card
- Thumbnail: thumbnail.jpg"""


def write_upload_notes(story, scenes, total, path):
    yt = story.get("youtube", {})
    chapters = [(sc["start"], sc["chapter"]) for sc in scenes if sc.get("chapter")]
    if chapters:
        chapters[0] = (0, chapters[0][1])
    clean = []  # YouTube needs each chapter >= 10 s
    for s, c in chapters:
        if clean and s - clean[-1][0] < 10:
            continue
        clean.append((s, c))
    titles = yt.get("titles") or [yt.get("title", story.get("title", ""))]
    desc = [yt.get("description", "").strip(), ""]
    if len(clean) >= 3:
        desc.append("⏱️ Chapters:")
        desc += [f"{fmt_ts(s)} {c}" for s, c in clean]
        desc.append("")
    # Owner rule (repeated 2026-12-24): NEVER put sources / links in the description. They stay in story.json only.
    # Owner rule: the description never says how the video was made (no stock/animation/music lines).
    if yt.get("hashtags"):
        desc += [" ".join(yt["hashtags"])]
    tags = yt.get("tags", [])
    keep = []
    for tg in tags:  # YouTube tag box limit is 500 characters
        if len(", ".join(keep + [tg])) > 480:
            break
        keep.append(tg)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(youtube_md(story.get("title", ""), titles, "\n".join(desc).strip(), ", ".join(keep), SETTINGS, fmt_ts(total)))


def youtube_md(title, titles, desc, tags, settings, length):
    """Release text, same style as the MR Y repo (owner 2026-12-28): every part in its own copy box.
    Never sources, stock credits or links here."""
    md = ["# YouTube upload — " + title, "", "## Titles (koi ek chunein)"]
    for t in titles:
        md += ["```", t, "```"]
    for head, body in (("Description", desc), ("Tags", tags), ("Settings", settings)):
        md += ["", "## " + head, "```", body, "```"]
    return "\n".join(md + ["", f"Video length: {length}"])


def main(folder):
    story = load_story(folder)
    stock.set_story(story)
    slug = story.get("slug") or os.path.basename(os.path.normpath(folder))
    out_dir = os.path.join("output", slug)
    os.makedirs(out_dir, exist_ok=True)
    print(f"[1/4] Voice for '{slug}'", flush=True)
    scenes, total, voice = build_timeline(story)
    print(f"      length {fmt_ts(total)}", flush=True)
    checking = not (os.environ.get("STUDIO_LIMIT") or os.environ.get("STUDIO_OFFLINE"))
    if checking and not (MIN_LEN <= total <= MAX_LEN):
        sys.exit(f"Video length {fmt_ts(total)} is outside the 4:00-10:00 rule. "
                 f"Shorten/extend the script and push again.")
    print("[2/4] Music + mix", flush=True)
    wav = os.path.join(out_dir, "audio.wav")
    audio.write_wav(wav, build_audio(story, scenes, total, voice))
    print("[3/4] Video frames", flush=True)
    mp4 = os.path.join(out_dir, f"{slug}.mp4")
    render_video(story, scenes, total, wav, mp4)
    print("===== STOCK QA (query -> clip, key words matched) =====", flush=True)
    for q, url, hit, n in stock.QA_LOG:
        print(f"  {hit}/{n}  {q}  ->  {url}", flush=True)
    print("===== END STOCK QA =====", flush=True)
    print("===== STOCK USED (log only, never in the release) =====", flush=True)
    print("\n".join(sorted(set(stock.CREDITS))) or "-", flush=True)
    print("[4/4] Thumbnail, subtitles, upload notes", flush=True)
    render_thumbnail(story, scenes, os.path.join(out_dir, "thumbnail.jpg"))
    write_srt(scenes, os.path.join(out_dir, "subtitles.srt"))
    write_upload_notes(story, scenes, total, os.path.join(out_dir, "youtube.md"))
    os.remove(wav)
    print(f"Done -> {out_dir}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])

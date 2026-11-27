"""Render a story folder into a finished video + thumbnail + upload notes.

Usage:  python -m studio.render stories/<slug>
Env:    STUDIO_SCALE=0.5 (preview), STUDIO_OFFLINE=1 (no TTS/stock), STUDIO_LIMIT=5 (first N scenes)
"""
import json
import math
import os
import subprocess
import sys
import time

import cv2
import numpy as np

from . import audio, stock
from .cards import (chunk_subs, overlay_sub, overlay_tag, overlay_watermark,
                    render_fact, render_quote, render_title)
from .common import FPS, H, W, finish
from .maps import render_map
from .stage import render_stage

LINE_GAP = 0.28
SCENE_PAD = 0.45


def load_story(folder):
    with open(os.path.join(folder, "story.json"), encoding="utf-8") as fh:
        return json.load(fh)


def build_timeline(story):
    voice = story.get("voice", "hi-IN-MadhurNeural")
    rate = story.get("rate", "+0%")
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
        lt = 0.15
        for li, line in enumerate(sc.get("lines", [])):
            print(f"  voice {si + 1}/{len(scenes)} line {li + 1}", flush=True)
            a = audio.speak(line["say"], line.get("voice", voice), line.get("rate", rate), pitch)
            d = len(a) / audio.SR
            voice_parts.append((t + lt, a))
            for c0, c1, txt in chunk_subs(line.get("sub", ""), d):
                sc["subs"].append((lt + c0, lt + c1, txt))
            lt += d + line.get("pause", LINE_GAP)
        sc["dur"] = max(lt + SCENE_PAD - LINE_GAP, sc.get("min_dur", 2.5))
        t += sc["dur"]
    total = t
    v = np.zeros(int(total * audio.SR) + audio.SR, np.float32)
    for st, a in voice_parts:
        i = int(st * audio.SR)
        v[i:i + len(a)] += a
    return scenes, total, v


def build_audio(story, scenes, total, voice):
    n = len(voice)
    sfx = np.zeros(n, np.float32)
    for i, sc in enumerate(scenes):
        k = int(sc["start"] * audio.SR)
        s = sc.get("sfx", "whoosh" if i > 0 else None)
        if s == "whoosh":
            w = audio.whoosh(i)
        elif s == "boom":
            w = audio.boom(i)
        else:
            continue
        k = max(0, k - int(0.25 * audio.SR))
        sfx[k:k + len(w)] += w[:max(0, n - k)]
    intensity = np.zeros(int(total) + 2)
    for sc in scenes:
        lvl = sc.get("tension", 0.0)
        intensity[int(sc["start"]):int(sc["start"] + sc["dur"]) + 1] = lvl
    music = audio.user_music(total + 1)
    if music is None:
        music = audio.pad_music(total + 1, story.get("music_mood", "mystery"), intensity)
    return audio.mix(voice, music, sfx, story.get("music_db", -21))


def scene_renderer(sc):
    kind = sc.get("type", "stage")
    if kind == "map":
        return lambda t: render_map(sc, t, sc["dur"])
    if kind == "title":
        return lambda t: render_title(sc, t, sc["dur"])
    if kind == "fact":
        return lambda t: render_fact(sc, t, sc["dur"])
    if kind == "quote":
        return lambda t: render_quote(sc, t, sc["dur"])
    if kind == "stock":
        path, k = stock.fetch(sc["query"], sc.get("kind", "video"), sc.get("pick", 0))
        clip = stock.StockClip(path, k, sc.get("look", "sepia")) if path else None
        if clip and clip.ok:
            sc["_clip"] = clip

            def f(t):
                fr = clip.frame(t, t / sc["dur"])
                return fr if fr is not None else render_stage(sc.get("fallback", {}), t, sc["dur"])
            return f
        print(f"  stock '{sc['query']}' not available -> paper fallback")
        fb = sc.get("fallback", {"bg": "mountains", "mood": "day"})
        return lambda t: render_stage(fb, t, sc["dur"])
    return lambda t: render_stage(sc, t, sc["dur"])


def render_video(scenes, total, wav_path, out_path):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav_path,
           "-c:v", "libx264", "-preset", os.environ.get("STUDIO_PRESET", "veryfast"),
           "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", "-shortest", out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    prev_last = None
    t0 = time.time()
    total_frames = int(round(total * FPS))
    done = 0
    for si, sc in enumerate(scenes):
        f0 = int(round(sc["start"] * FPS))
        f1 = int(round((sc["start"] + sc["dur"]) * FPS))
        fn = scene_renderer(sc)
        xf = int(0.35 * FPS) if prev_last is not None else 0
        last = None
        for fi in range(f0, f1):
            t = (fi - f0) / FPS
            img = fn(t)
            if img.dtype != np.uint8:
                img = np.clip(img, 0, 255).astype(np.uint8)
            if sc.get("tag"):
                overlay_tag(img, sc["tag"], t)
            img = finish(img)
            if fi - f0 < xf:
                a = (fi - f0) / xf
                img = cv2.addWeighted(img, a, prev_last, 1 - a, 0)
            overlay_watermark(img)
            for s0, s1, txt in sc["subs"]:
                if s0 <= t < s1:
                    overlay_sub(img, txt)
                    break
            proc.stdin.write(img.tobytes())
            last = img
            done += 1
        if "_clip" in sc:
            sc["_clip"].close()
        prev_last = last
        el = time.time() - t0
        print(f"  scene {si + 1}/{len(scenes)} done | {done}/{total_frames} frames | "
              f"{el / 60:.1f} min elapsed", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed")


def render_thumbnail(story, scenes, out_path):
    th = story.get("thumbnail", {})
    idx = th.get("scene", 0)
    sc = scenes[min(idx, len(scenes) - 1)]
    fn = scene_renderer(sc)
    img = fn(sc["dur"] * th.get("at", 0.7))
    if img.dtype != np.uint8:
        img = np.clip(img, 0, 255).astype(np.uint8)
    img = finish(img)
    from .common import alpha_blit, text_sprite, paper_label, px
    # darken left side for text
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


def write_upload_notes(story, scenes, total, path):
    yt = story.get("youtube", {})
    chapters = [(sc["start"], sc["chapter"]) for sc in scenes if sc.get("chapter")]
    if chapters and chapters[0][0] > 0.5:
        chapters[0] = (0, chapters[0][1])
    lines = ["TITLE:", yt.get("title", story.get("title", "")), "",
             "DESCRIPTION:", yt.get("description", "").strip(), ""]
    if len(chapters) >= 3:
        lines.append("Chapters:")
        lines += [f"{fmt_ts(s)} {c}" for s, c in chapters]
        lines.append("")
    if stock.CREDITS:
        lines.append("Stock credits:")
        lines += sorted(set(stock.CREDITS))
        lines.append("")
    if story.get("sources"):
        lines.append("Sources:")
        lines += story["sources"]
        lines.append("")
    lines += ["TAGS:", ", ".join(yt.get("tags", [])), "",
              f"Length: {fmt_ts(total)}",
              "Upload tips: category Education; language Hindi/Urdu. Paper animation is clearly not real footage, "
              "so the altered/synthetic disclosure is usually not needed - check YouTube Studio wording."]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def main(folder):
    story = load_story(folder)
    slug = story.get("slug") or os.path.basename(os.path.normpath(folder))
    out_dir = os.path.join("output", slug)
    os.makedirs(out_dir, exist_ok=True)
    print(f"[1/4] Voice for '{slug}'", flush=True)
    scenes, total, voice = build_timeline(story)
    print(f"      length {fmt_ts(total)}", flush=True)
    print("[2/4] Music + mix", flush=True)
    wav = os.path.join(out_dir, "audio.wav")
    audio.write_wav(wav, build_audio(story, scenes, total, voice))
    print("[3/4] Video frames", flush=True)
    mp4 = os.path.join(out_dir, f"{slug}.mp4")
    render_video(scenes, total, wav, mp4)
    print("[4/4] Thumbnail + upload notes", flush=True)
    render_thumbnail(story, scenes, os.path.join(out_dir, "thumbnail.jpg"))
    write_upload_notes(story, scenes, total, os.path.join(out_dir, "upload.txt"))
    os.remove(wav)
    print(f"Done -> {out_dir}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
